"""rules_test.py <plan.json> [--runs 3] [--yes]: does a standing rule earn its place?

Runs each task with all rules and without one of them, in clean copies, and compares passes and tokens.
Without --yes it only prints what it would run. Plan:
{"rules": "CLAUDE.md", "model": "claude-sonnet-5-6",
 "remove": {"name": "exact text to take out"},
 "tasks": [{"name": "t1", "folder": "tasks/t1", "prompt": "...", "check": "python check.py"}]}
Paths are relative to the plan. A check passes with exit code 0 and runs after the agent, in its copy. Keep the check out of the folder ("files": {"check.py": "checks/t1.py"}), so that the agent does not see it.
The agents may read and edit files in their copy. "tools": "Read,Edit,Write,Bash(npm test)" in the plan allows more.
"""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


def variants(rules, remove):
    out = {"all rules": rules}
    for name, text in remove.items():
        if rules.count(text) != 1:
            sys.exit(f"'{name}': its text is {rules.count(text)} times in the rules, must be once")
        out[f"without {name}"] = rules.replace(text, "")
    return out


def verdict(base, less, runs):
    """The keep rule of prompts.md, fixed before the first run."""
    if base["passed"] >= less["passed"] + 2:
        return "keep: at least 2 more runs pass with it"
    if less["passed"] >= base["passed"] + 2:
        return "remove: it does harm"
    if base["tokens"] <= less["tokens"] * 0.9:
        return "keep: saves at least 10% of the tokens"
    return "no proof that it helps: remove it, unless it protects money, data or safety"


def one(home, plan, task, rules, budget):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        copy = Path(tmp) / "work"
        shutil.copytree(home / task["folder"], copy)
        own = copy / "CLAUDE.md"
        own.write_text(rules + "\n" + (own.read_text(encoding="utf-8") if own.exists() else ""), encoding="utf-8")
        # The global rules stay out, so that only the tested text counts.
        settings = json.dumps({"claudeMdExcludes": ["**/.claude/CLAUDE.md"]})
        run = subprocess.run([shutil.which("claude"), "-p", task["prompt"], "--model", plan["model"], "--settings", settings, "--permission-mode", "acceptEdits",
                              "--allowedTools", plan.get("tools", "Read,Edit,Write,Glob,Grep"),
                              "--max-budget-usd", str(budget), "--output-format", "json"], cwd=copy, capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL, timeout=1800)
        try:
            result = json.loads(run.stdout)
        except ValueError:
            return {"broken": (run.stdout + run.stderr)[-300:]}
        if result.get("is_error"):
            return {"broken": str(result.get("result") or result.get("subtype"))[:300]}
        if result.get("permission_denials"):
            return {"broken": "it was not allowed to use " + ", ".join(sorted({d["tool_name"] for d in result["permission_denials"]}))}
        for name, source in task.get("files", {}).items():
            shutil.copy(home / source, copy / name)
        check = subprocess.run(task["check"], shell=True, cwd=copy, capture_output=True, timeout=600)
        use = result.get("usage", {})
        return {"passed": check.returncode == 0, "tokens": use.get("output_tokens", 0) + use.get("input_tokens", 0) + use.get("cache_creation_input_tokens", 0), "cost": result.get("total_cost_usd", 0)}


def main():
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ask.add_argument("plan", type=Path)
    ask.add_argument("--runs", type=int, default=3)
    ask.add_argument("--budget", type=float, default=1, help="most dollars for one run")
    ask.add_argument("--yes", action="store_true")
    ask = ask.parse_args()
    home, plan = ask.plan.resolve().parent, json.loads(ask.plan.read_text(encoding="utf-8"))
    kinds = variants((home / plan["rules"]).read_text(encoding="utf-8"), plan["remove"])
    jobs = [(kind, task) for kind in kinds for task in plan["tasks"] for _ in range(ask.runs)]
    print(f"{len(jobs)} runs with {plan['model']}: {len(kinds)} sets of rules, {len(plan['tasks'])} tasks, {ask.runs} each. At most ${len(jobs) * ask.budget:.0f} at API prices.")
    if not ask.yes:
        return print("Nothing was run. Add --yes.")
    with ThreadPoolExecutor(3) as pool:
        results = list(pool.map(lambda j: one(home, plan, j[1], kinds[j[0]], ask.budget), jobs))
    total = {}
    for (kind, task), r in zip(jobs, results):
        t = total.setdefault(kind, {"passed": 0, "runs": 0, "tokens": 0, "cost": 0, "broken": 0})
        if "broken" in r:
            t["broken"] += 1
            print(f"did not run: {kind}, {task['name']}: {r['broken']}")
            continue
        t["runs"] += 1
        for k in ("passed", "tokens", "cost"):
            t[k] += r[k]
    for kind, t in total.items():
        print(f"{kind}: {t['passed']}/{t['runs']} passed, {t['tokens']:,} tokens, ${t['cost']:.2f}")
    if any(t["broken"] for t in total.values()):
        return print("No verdict: some runs did not happen. Run it again.")
    if not any(t["passed"] for t in total.values()):
        return print("No verdict: no run passed, so the task or its check is wrong.")
    for kind, t in list(total.items())[1:]:
        print(f"{kind.removeprefix('without ')}: {verdict(total['all rules'], t, ask.runs)}")


if __name__ == "__main__":
    main()
