"""mark.sh writes one valid line per call and never fails: python tests/test_mark.py"""
import json
import os
import subprocess
import tempfile
from pathlib import Path

from shell import find_bash

SCRIPT = Path(__file__).resolve().parents[1] / "skills/orchestrate/mark.sh"
BASH = find_bash()


def main():
    with tempfile.TemporaryDirectory() as tmp:
        env = {**os.environ, "HOME": Path(tmp).as_posix(), "CLAUDE_CODE_SESSION_ID": "abc-1", "CODEX_THREAD_ID": ""}
        mark = lambda *a, **e: subprocess.run([BASH, SCRIPT.as_posix(), *a], env={**env, **e}, capture_output=True, text=True, encoding="utf-8")
        for args in (["T1 Till", "build"], ["T1 Till", "checks", "fail"], ['T2 "Cash" \\ card\nü', "review", "pass"], ["T1 Till", "done"]):
            assert mark(*args).returncode == 0
        log = Path(tmp) / ".candy-skills/tasks/abc-1.jsonl"
        rows = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
        assert [(r["task"], r["stage"], r["result"]) for r in rows] == [
            ("T1 Till", "build", ""), ("T1 Till", "checks", "fail"), ("T2 Cash  card ü", "review", "pass"), ("T1 Till", "done", "")], rows
        assert all(r["at"] > 1.7e12 for r in rows)
        for args in ([], ["T1"], ["T1", "checks"], ["T1", "ready"], ["T1", "build", "pass"]):
            r = mark(*args)
            assert r.returncode == 0 and "not noted" in r.stdout, r
        assert mark("T1", "build", CLAUDE_CODE_SESSION_ID="").returncode == 0
        assert mark("T1", "build", CLAUDE_CODE_SESSION_ID="../../x").returncode == 0
        assert len(log.read_text(encoding="utf-8").splitlines()) == 4
        assert sorted(p.name for p in log.parent.iterdir()) == ["abc-1.jsonl", "x.jsonl"]
        assert mark("T1", "build", CLAUDE_CODE_SESSION_ID="", CODEX_THREAD_ID="codex-1").returncode == 0
        assert (log.parent / "codex-1.jsonl").is_file()
    print("mark: ok")


if __name__ == "__main__":
    main()
