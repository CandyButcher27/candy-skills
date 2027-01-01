"""ready.sh on a small made-up repository, without network: python tests/test_ready.py"""
import subprocess
import tempfile
from pathlib import Path

from shell import find_bash

SCRIPT = Path(__file__).resolve().parents[1] / "skills/orchestrate/ready.sh"
BASH = find_bash()


def run(*args, cwd):
    return subprocess.run([str(a) for a in args], cwd=cwd, capture_output=True, text=True)


def main():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        base, tree = Path(tmp) / "base", Path(tmp) / "tree"
        (base / "api").mkdir(parents=True)
        (base / ".gitignore").write_text(".env\n")
        (base / "api/.env.example").write_text("KEY=practice\n")
        (base / "api/.env").write_text("KEY=REAL\n")
        run("git", "init", "-q", cwd=base)
        run("git", "add", ".", cwd=base)
        run("git", "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "x", cwd=base)
        run("git", "worktree", "add", "-q", tree, cwd=base)
        ready = lambda *a: run(BASH, SCRIPT.as_posix(), tree.as_posix(), *a, cwd=tmp)

        r = ready("test -f api/.env")
        assert r.returncode == 0 and "READY:" in r.stdout, r
        assert (tree / "api/.env").read_text() == "KEY=practice\n", "the real settings must never reach the worktree"
        (tree / "api/.env").write_text("KEY=mine\n")
        assert ready("false").returncode == 1
        assert (tree / "api/.env").read_text() == "KEY=mine\n", "an existing file stays"
        assert "not proven" in ready().stdout
        (tree / "api/.env").unlink()
        (tree / ".gitignore").write_text("")
        r = ready()
        assert r.returncode == 1 and "not ignored" in r.stdout and not (tree / "api/.env").exists(), r
    print("ready: ok")


if __name__ == "__main__":
    main()
