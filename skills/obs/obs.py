"""Stores what the agents did, compares it with last time, and names what to improve.

obs.py report [--days 7] [--project name]   measure, store, print the numbers and the findings
obs.py history                              one line for each stored measurement
Stored in ~/.candy-skills/obs/ as JSON. Reads only local logs, sends nothing.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

STORE = Path.home() / ".candy-skills/obs"
MIN_RUNS, MIN_CALLS = 5, 20
SUCCESS, CALL_FAILURES, TOOL_FAILURES, WORSE = 0.8, 0.1, 0.15, 1.5


def find_obs():
    for name in ("obs.cmd", "obs"):
        if not (hit := shutil.which(name)):
            continue
        folder = Path(hit).resolve().parent
        for f in (folder / "obs.ps1", folder / "node_modules/obs-agents/obs.ps1"):
            if f.exists():
                return f
        if m := re.search(r'"([^"]*obs)\.(?:ps1|cmd)"', Path(hit).read_text(encoding="utf-8", errors="replace")):
            f = Path(m[1].replace("%~dp0", f"{folder}/") + ".ps1")
            if f.exists():
                return f
    for f in (Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft/Windows Terminal/Fragments/obs/obs.json", Path.home() / ".claude/settings.json"):
        if f.exists():
            for m in re.finditer(r'([A-Za-z]:[^"<>|*?]*?)[\\/]+(?:obs-start\.ps1|statusline\.js)', f.read_text(encoding="utf-8", errors="replace")):
                if (hit := Path(m[1].replace("\\\\", "/")) / "obs.ps1").exists():
                    return hit
    sys.exit("obs is not installed. Install it with: npm install -g obs-agents (Windows, https://github.com/CandyButcher27/agent-obs)")


def rate(part, whole):
    return part / whole if whole else 0


def key(agent):
    return rate(agent["completed"], agent["completed"] + agent["failed"])


def findings(now, before):
    out = []
    old = {a["name"]: a for a in before["agents"]} if before else {}
    for a in now["agents"]:
        ended = a["completed"] + a["failed"]
        if ended >= MIN_RUNS and key(a) < SUCCESS:
            out.append((a["failed"] * 10, f"{a['name']}: {a['failed']} of {ended} runs failed"))
        if a["calls"] >= MIN_CALLS and rate(a["calls_failed"], a["calls"]) > CALL_FAILURES:
            out.append((a["calls_failed"], f"{a['name']}: {rate(a['calls_failed'], a['calls']):.0%} of {a['calls']} tool calls failed"))
        if a["retries"] >= 5 and rate(a["retries_ok"], a["retries"]) < 0.5:
            out.append((a["retries"], f"{a['name']}: {a['retries']} retries, only {a['retries_ok']} worked"))
        o = old.get(a["name"])
        if o and min(ended, o["completed"] + o["failed"]) >= MIN_RUNS:
            for label, x, y in (("slower", a["seconds_median"], o["seconds_median"]), ("more output tokens for each run", rate(a["output"], a["runs"]), rate(o["output"], o["runs"])),
                                ("dearer for each run", rate(a["usd"], a["runs"]), rate(o["usd"], o["runs"]))):
                if x and y and x > WORSE * y:
                    out.append((x / y, f"{a['name']}: {x / y:.1f} times {label} than in the last measurement"))
    for t in now["tools"]:
        if t["calls"] >= MIN_CALLS and rate(t["failed"], t["calls"]) > TOOL_FAILURES:
            out.append((t["failed"], f"tool {t['name']}: {rate(t['failed'], t['calls']):.0%} of {t['calls']} calls failed"))
    return [text for _, text in sorted(out, key=lambda x: -x[0])]


def span(s):
    return "-" if s is None else f"{s:.0f} s" if s < 90 else f"{s / 60:.0f} min" if s < 5400 else f"{s / 3600:.1f} h"


def show(m):
    total = {k: sum(a[k] for a in m["agents"]) for k in ("runs", "completed", "failed", "calls", "calls_failed", "retries", "retries_ok", "output", "usd")}
    print(f"{m['days']:g} days to {m['time']}" + (f", project {m['project']}" if m["project"] else ""))
    print(f"runs {total['runs']} | success {rate(total['completed'], total['completed'] + total['failed']):.0%} | tool calls {total['calls']}, failed {rate(total['calls_failed'], total['calls']):.1%} | "
          f"retries {total['retries']}, worked {rate(total['retries_ok'], total['retries']):.0%} | output {total['output'] / 1e6:.2f}M | {total['usd']:.0f} USD at API prices")
    time = sum(m["phases"].values()) or 1
    print("time: " + ", ".join(f"{k} {v / time:.0%}" for k, v in sorted(m["phases"].items(), key=lambda x: -x[1]) if v / time >= 0.01))
    print("\nagent | runs | success | median | calls | failed | retries | output | USD")
    for a in sorted(m["agents"], key=lambda a: -a["usd"])[:15]:
        print(f"{a['name']} | {a['runs']} | {key(a):.0%} | {span(a['seconds_median'])} | {a['calls']} | {rate(a['calls_failed'], a['calls']):.0%} | {a['retries']} | {a['output'] / 1000:.0f}k | {a['usd']:.2f}")
    print("\ntool | calls | failed | retries | total time | p95")
    for t in sorted(m["tools"], key=lambda t: -(t["seconds_total"] or 0))[:12]:
        print(f"{t['name']} | {t['calls']} | {rate(t['failed'], t['calls']):.0%} | {t['retries']} | {span(t['seconds_total'])} | {span(t['seconds_p95'])}")


def stored(days=None, project=None):
    found = [json.loads(f.read_text(encoding="utf-8")) for f in sorted(STORE.glob("*.json"))]
    return [m for m in found if (days is None or m["days"] == days) and (project is None or m["project"] == project)]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("what", choices=["report", "history"])
    p.add_argument("--days", type=float, default=7)
    p.add_argument("--project", default="")
    a = p.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    if a.what == "history":
        for m in stored():
            done, failed = (sum(x[k] for x in m["agents"]) for k in ("completed", "failed"))
            print(f"{m['time']} | {m['days']:g} days | {m['project'] or 'all'} | runs {done + failed} | success {rate(done, done + failed):.0%} | {sum(x['usd'] for x in m['agents']):.0f} USD")
        return
    r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(Path(__file__).with_name("measure.ps1")), str(find_obs()), str(a.days), a.project],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode or not r.stdout.strip():
        sys.exit(f"measuring failed: {r.stderr.strip()[-600:]}")
    now = {"time": datetime.now().isoformat(timespec="minutes"), "days": a.days, "project": a.project, **json.loads(r.stdout)}
    before = stored(a.days, a.project)
    STORE.mkdir(parents=True, exist_ok=True)
    (STORE / f"{datetime.now():%Y%m%d-%H%M%S}.json").write_text(json.dumps(now), encoding="utf-8")
    show(now)
    found = findings(now, before[-1] if before else None)
    print("\nfindings" + (f" (compared with {before[-1]['time']})" if before else " (first measurement, nothing to compare with)"))
    print("\n".join(f"- {f}" for f in found) or "- none above the limits")


if __name__ == "__main__":
    main()
