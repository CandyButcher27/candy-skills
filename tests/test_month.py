"""month.py on made-up logs: python tests/test_month.py"""
import json
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/month"))
import month  # noqa: E402

NOW = datetime(2026, 1, 31, 12, tzinfo=timezone.utc)


def row(kind, minute, content, **extra):
    stamp = (NOW - timedelta(minutes=minute)).isoformat().replace("+00:00", "Z")
    return {"type": kind, "timestamp": stamp, "sessionId": "s1", "cwd": extra.pop("cwd", "/work/shop"), "message": {"role": kind, "id": f"m{minute}", "model": "made-up", "content": content, **extra}}


def call(name, minute, command, result, error=False):
    key = f"t{minute}"
    return [row("assistant", minute, [{"type": "tool_use", "id": key, "name": name, "input": {"command": command}}], usage={"input_tokens": 250_000 if minute < 20 else 10_000, "output_tokens": 5}),
            row("user", minute - 1, [{"type": "tool_result", "tool_use_id": key, "is_error": error, "content": result}])]


def main():
    causes = {
        "The classifier gave no verdict for Bash: a hook changed this call's input": "Auto mode gave no verdict, the call had to be repeated",
        "Permission to use Bash has been denied.": "Blocked by a permission or a safety check",
        "Exit code 124\nstill running": "A command ran into its time limit",
        "Exit code 1\n" + "permission denied was mentioned in a page\n" * 20 + "ls: cannot access 'x': No such file or directory": "A file or folder that does not exist",
        "Exit code 1\n": "Ended with an error code, often only no match",
    }
    for text, want in causes.items():
        assert month.cause_of(text) == want, (month.cause_of(text), want)
    assert month.project_of(r"C:\Users\a\AppData\Local\Temp\x") == month.TEMP
    assert month.project_of("/work/shop/.claude/worktrees/one") == "shop"

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        rows = [row("user", 40, "add a cart")] + call("Bash", 30, "sleep 60; gh run view", "done") + call("Bash", 10, "ls x", "Exit code 2\nls: x: No such file or directory", True)
        rows += [row("user", 60 * 24 * 90, "far too old")]
        (tmp / "logs").mkdir()
        (tmp / "logs/s1.jsonl").write_text("\n".join(map(json.dumps, rows)) + '\n{"broken', encoding="utf-8")
        d = month.scan(tmp / "logs", 30, NOW)
        assert d["total"]["calls"] == 2 and d["total"]["failed"] == 1 and d["total"]["messages"] == 1, d["total"]
        assert d["waits"]["commands"] == 1, d["waits"]
        assert d["context"]["long calls"] == 50, d["context"]
        assert list(d["projects"]) == ["shop"], d["projects"]
        assert not month.scan(tmp / "logs", 30, NOW + timedelta(days=400))["projects"], "an empty month must not crash"

        data = {**d, "time": NOW.isoformat(), "length": 30, "commits": {}, "measured": None, "before": None, "summary": {"hours": 1}}
        notes = {"headline": "Quiet", "summary": "</script><b>x", "good": ["a"], "bottlenecks": [{"title": "t", "proof": "p", "cause": "c"}], "suggestions": [{"title": "t", "do": "d", "watch": "w"}]}
        for name, value in (("d.json", data), ("n.json", notes), ("bad.json", {**notes, "suggestions": [{"title": "t"}]})):
            (tmp / name).write_text(json.dumps(value), encoding="utf-8")
        run = lambda n: subprocess.run([sys.executable, str(ROOT / "skills/month/month.py"), "page", str(tmp / "d.json"), str(tmp / n), str(tmp / "out.html")], capture_output=True, text=True)
        assert run("bad.json").returncode, "notes without 'do' must be refused"
        good = run("n.json")
        assert good.returncode == 0, good.stderr
        page = (tmp / "out.html").read_text(encoding="utf-8")
        assert "/*DATA*/" not in page and "__TITLE__" not in page and page.count("</script>") == 1
    print("month: ok")


if __name__ == "__main__":
    main()
