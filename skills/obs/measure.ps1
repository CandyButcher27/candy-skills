#requires -Version 5.1
# measure.ps1 <obs.ps1> <days> [project] : the numbers behind the obs report, as JSON
param([Parameter(Mandatory)][string]$Obs, [double]$Days = 1, [string]$Project = '')
$ErrorActionPreference = 'Stop'
$m = & $Obs -Raw -Days $Days -Project $Project

function Total($rows, $name) { [double]($rows | Measure-Object $name -Sum).Sum }
function Quantile($values, $q) {
    $v = @($values | Where-Object { $null -ne $_ } | Sort-Object)
    if ($v.Count) { [math]::Round($v[[math]::Max(0, [math]::Ceiling($q * $v.Count) - 1)], 1) }
}
function Split-By($rows, $name) {
    $h = @{}
    foreach ($r in $rows) { $k = [string]$r.$name; if (-not $h.ContainsKey($k)) { $h[$k] = New-Object Collections.ArrayList }; [void]$h[$k].Add($r) }
    $h
}
$calls = Split-By $m.Calls 'Agent'; $usage = Split-By $m.Usage 'Agent'; $runs = Split-By $m.Runs 'Agent'
$agents = foreach ($name in $runs.Keys) {
    $r = @($runs[$name]); $c = @($calls[$name] | Where-Object { $_ }); $u = @($usage[$name] | Where-Object { $_ })
    [pscustomobject]@{
        name = $name; runs = $r.Count
        completed = @($r | Where-Object Outcome -eq 'completed').Count; failed = @($r | Where-Object Outcome -eq 'failed').Count
        seconds_median = Quantile $r.Seconds 0.5; seconds_p95 = Quantile $r.Seconds 0.95
        calls = $c.Count; calls_failed = @($c | Where-Object { -not $_.Ok }).Count
        retries = @($c | Where-Object Retry).Count; retries_ok = @($c | Where-Object { $_.Retry -and $_.Ok }).Count
        input = Total $u 'Input'; cache_read = Total $u 'CacheRead'; cache_write = Total $u 'CacheWrite'; output = Total $u 'Output'; usd = [math]::Round((Total $u 'Cost'), 2)
    }
}
$byTool = Split-By $m.Calls 'Tool'
$tools = foreach ($name in $byTool.Keys) {
    $c = @($byTool[$name])
    [pscustomobject]@{ name = $name; calls = $c.Count; failed = @($c | Where-Object { -not $_.Ok }).Count; retries = @($c | Where-Object Retry).Count
        seconds_total = [math]::Round((Total $c 'Seconds'), 1); seconds_median = Quantile $c.Seconds 0.5; seconds_p95 = Quantile $c.Seconds 0.95 }
}
$phases = @{}
foreach ($k in $m.Phases.Keys) { $phases[$k] = [math]::Round($m.Phases[$k]) }
[Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)
[pscustomobject]@{ agents = @($agents); tools = @($tools); phases = $phases } | ConvertTo-Json -Depth 5 -Compress
