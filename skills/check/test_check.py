"""python test_check.py: batching, read list and depth on a throwaway repo"""
import subprocess
import tempfile
from pathlib import Path

import check

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    check.HOME = Path(tmp) / "home"
    root = Path(tmp) / "r"
    (root / "src").mkdir(parents=True)
    run = lambda *a: subprocess.run(["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@localhost", *a], check=True, capture_output=True)
    run("init", "-qb", "main")
    for i in range(29):
        (root / "src" / f"m{i}.py").write_text(f"x = {i}\n" * (1300 if i < 3 else 30))
    (root / ".env").write_text("KEY=1")
    run("add", "-A", "-f")
    run("commit", "-qm", "base")
    r = check.Repo(root)
    batches = r.batches(r.code)
    assert sorted(f for b in batches for f in b) == sorted(r.code) and len(r.code) == 29, "every file in exactly one batch"
    assert all(sum(r.code[f]["lines"] for f in b) <= check.RISKY_LINES or len(b) == 1 for b in batches[:-1] if b[0] in r.risky()), "risky files go in small batches"
    r.mark(batches[0], "astra")
    r = check.Repo(root)
    assert all(r.readers(f) == ["astra"] for f in batches[0])
    (root / batches[0][0]).write_text("x = 'changed'\n")
    r = check.Repo(root)
    assert not r.readers(batches[0][0]), "a changed file counts as unread"
    assert check.change(r, "main")["level"] == "large", "1300 removed lines"
    run("commit", "-qam", "second")
    level = lambda text: ((root / "src/m9.py").write_text("x = 9\n" * 30 + text), check.change(check.Repo(root), "HEAD")["level"])[1]
    assert level("") == "none" and level("y = 1\n") == "small" and level("password = check()\n") == "small"
    assert level("password = check()\n" * 20) == "large" and level("y = 1\n" * 61) == "large"
    (root / "src/m9.py").write_text("x = 9\n" * 30 + "def page(user=Depends(get_current_user)): pass\n")
    assert check.change(check.Repo(root), "HEAD")["secure"], "a short change to who may enter needs the security check"
    (root / "render.yaml").write_text("a: 1")
    run("add", "render.yaml")
    assert "setup" in " ".join(check.change(check.Repo(root), "HEAD")["why"])
    risk = lambda f, text: ((root / f).parent.mkdir(exist_ok=True), (root / f).write_text(text), check.change(check.Repo(root), "HEAD"))[2]
    run("add", "-A")
    run("commit", "-qm", "third")
    r = risk("src/m9.py", "x = 9\n" * 30 + "y = 2\n")
    assert r["risk"] == "high", "it removes a line that decided who may enter"
    run("commit", "-qam", "fourth")
    r = risk("src/m9.py", "x = 9\n" * 30 + "y = 3\n")
    assert r["risk"] == "low" and not r["screen"], r
    r = risk("src/page.css", "a{}")
    run("add", "-A")
    assert check.change(check.Repo(root), "HEAD")["screen"]
    r = risk("migrations/1.sql", "alter table t add c int;")
    assert r["risk"] == "high" and "stored" in " ".join(r["why"]), r
    copied = check.copy_of(check.Repo(root), Path(tmp) / "copy")
    assert (copied / "src/m9.py").exists() and not (copied / ".env").exists(), "a model never gets .env"
    assert check.NEVER.search(".env") and check.NEVER.search("a/b.db") and not check.NEVER.search("src/env.py")
print("ok")
