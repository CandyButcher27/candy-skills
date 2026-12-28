"""python test_obs.py: the findings on made-up numbers"""
import obs

base = dict(name="scout", runs=10, completed=10, failed=0, seconds_median=60, seconds_p95=90, calls=40, calls_failed=0, retries=0, retries_ok=0, input=0, cache_read=0, cache_write=0, output=1000, usd=1.0)
tool = dict(name="Bash", calls=40, failed=0, retries=0, seconds_total=5, seconds_median=1, seconds_p95=2)
m = lambda agent={}, t={}: {"agents": [{**base, **agent}], "tools": [{**tool, **t}], "phases": {}}
assert obs.findings(m(), None) == [] and obs.findings(m(), m()) == []
assert "3 of 10 runs failed" in obs.findings(m({"completed": 7, "failed": 3}), None)[0]
assert obs.findings(m({"runs": 4, "completed": 1, "failed": 3}), None) == [], "too few runs to judge"
assert "tool calls failed" in obs.findings(m({"calls_failed": 8}), None)[0]
assert "slower" in obs.findings(m({"seconds_median": 100}), m())[0]
assert "tool Bash" in obs.findings(m(t={"failed": 10}), None)[0]
print("ok")
