# Keeps Windows from going to sleep while this script runs. Changes no power setting.
Add-Type -Namespace Win -Name Power -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint flags);'
$continuousSystemRequired = [uint32]2147483649
while ($true) {
    if ([Win.Power]::SetThreadExecutionState($continuousSystemRequired) -eq 0) { Write-Output "could not keep the PC awake"; exit 1 }
    Start-Sleep -Seconds 60
}
