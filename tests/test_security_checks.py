"""Runs the steps of security.yml on a small repository with planted faults. Needs docker, so it runs in CI.

uv run --with pyyaml tests/test_security_checks.py
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
STEPS = yaml.safe_load((ROOT / "skills/security-checks/security.yml").read_text(encoding="utf-8"))["jobs"]["scan"]["steps"]
FIND, LEAKS, CODE = (s["run"] for s in STEPS if "run" in s)
BAD = "import sqlite3\nfrom flask import Flask, request\napp = Flask(__name__)\n\n\n@app.route('/{0}')\ndef {0}():\n    db = sqlite3.connect('x')\n    return str(db.execute(\"SELECT * FROM t WHERE n = '\" + request.args['n'] + \"'\").fetchall())\n"
KEY = "ghp_" + "x7Kq2LmZ9RtVb4NcW8sYpD3fHgJ6aEuT1oQi"


def git(*args):
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@localhost", *args], check=True, capture_output=True, text=True).stdout.strip()


def commit(name, text):
    Path(name).write_text(text, encoding="utf-8")
    git("add", "-A")
    git("commit", "-qm", name)
    return git("rev-parse", "HEAD")


def scan(event, before):
    env_file = Path(tempfile.mkstemp()[1])
    env = {**os.environ, "EVENT": event, "BEFORE": before, "DEFAULT": "main", "GITHUB_ENV": str(env_file)}
    subprocess.run(["bash", "-e", "-c", FIND], check=True, env=env)
    env["BASE"] = env_file.read_text().strip().removeprefix("BASE=")
    result = [subprocess.run(["bash", "-e", "-c", s], env=env, capture_output=True, text=True) for s in (LEAKS, CODE)]
    for r in result:
        if r.returncode not in (0, 1):
            sys.exit(f"a scanner broke with {r.returncode}:\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")
        assert KEY not in r.stdout + r.stderr, "the key was printed"
    return tuple(r.returncode for r in result)


with tempfile.TemporaryDirectory() as folder:
    os.chdir(folder)
    git("init", "-qb", "main")
    old = commit("old.py", BAD.format("old"))
    clean = commit("clean.py", "print('hello')\n")
    git("update-ref", "refs/remotes/origin/main", clean)
    cases = {"clean push, old fault stays quiet": (scan("push", old), (0, 0)), "scan by hand finds the old fault": (scan("workflow_dispatch", ""), (0, 1))}
    git("checkout", "-qb", "work")
    leak = commit("settings.py", f'GITHUB_TOKEN = "{KEY}"\n')
    cases["push with a key"] = (scan("push", clean), (1, 0))
    commit("new.py", BAD.format("new"))
    cases["push with bad code"] = (scan("push", leak), (0, 1))
    cases["first push of a branch"] = (scan("push", "0" * 40), (1, 1))
    os.chdir("/")
for name, (got, want) in cases.items():
    print("ok  " if got == want else "BAD ", name, "leaks, code =", got, "expected", want)
sys.exit(any(got != want for got, want in cases.values()))
