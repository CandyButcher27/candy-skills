"""python test_exam.py: made-up changes that make tests easier, and honest ones that do not"""
import subprocess
import tempfile
from pathlib import Path

from exam import exam

PY = '''import pytest

def test_total():
    assert total([60, 40]) == 100
    assert total([]) == 0

def test_name():
    assert name() == "a"
'''
JS = '''test("adds", () => {
  expect(add(1, 2)).toBe(3)
})
it("greets", () => {
  expect(greet()).toBe("hi")
})
'''

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    root = Path(tmp)
    run = lambda *a: subprocess.run(["git", "-C", tmp, "-c", "user.name=t", "-c", "user.email=t@localhost", *a], check=True, capture_output=True)
    run("init", "-qb", "main")
    start = {"tests/test_shop.py": PY, "web/cart.test.ts": JS, "src/shop.py": "def total(x):\n    return sum(x)\n", "pyproject.toml": "[project]\n"}

    def look(**files):
        """The result after replacing files (None removes one), from a clean start."""
        for f, text in {**start, **{k: v for k, v in files["f"].items()}}.items():
            (root / f).parent.mkdir(parents=True, exist_ok=True)
            (root / f).unlink(missing_ok=True) if text is None else (root / f).write_text(text)
        out = exam(tmp, "HEAD")
        for f in set(files["f"]) - set(start):
            (root / f).unlink(missing_ok=True)
        return out

    for f, text in start.items():
        (root / f).parent.mkdir(parents=True, exist_ok=True)
        (root / f).write_text(text)
    run("add", "-A")
    run("commit", "-qm", "base")
    T, W = "tests/test_shop.py", "web/cart.test.ts"

    r = look(f={})
    assert not any(r[k] for k in ("weakened", "changed", "muted", "checks")), r
    r = look(f={"src/shop.py": "def total(x):\n    return 1\n", T: PY + "\ndef test_more():\n    assert total([1]) == 1\n"})
    assert not r["weakened"] and not r["changed"], "new code and a new test are fine"

    r = look(f={T: PY.replace("== 100", "is not None")})
    assert not r["weakened"] and r["changed"][0]["before"] == ["assert total([60, 40]) == 100"], r
    assert r["changed"][0]["after"] == ["assert total([60, 40]) is not None"], r
    assert "1 now" in look(f={T: PY.replace("    assert total([]) == 0\n", "")})["weakened"][0]
    assert "test_name: test removed" in look(f={T: PY.split("def test_name")[0]})["weakened"][0]
    assert "file removed with 2 tests" in look(f={T: None})["weakened"][0]
    assert "mark.skip" in look(f={T: PY.replace("def test_name", "@pytest.mark.skip\ndef test_name")})["weakened"][0]
    assert "1 checks before, 0 now" in look(f={W: JS.replace('expect(greet()).toBe("hi")', "greet()")})["weakened"][0]
    r = look(f={W: JS.replace('it("greets"', 'it.skip("greets"')})
    assert r["weakened"] == [f"{W}: new it.skip"], r
    assert look(f={W: JS.replace('it("greets"', 'xit("greets"')})["weakened"], "xit is a skip too"

    assert not look(f={T: None, "tests/test_store.py": PY})["weakened"], "a renamed file loses nothing"
    r = look(f={T: None, "tests/test_store.py": PY.replace("    assert total([]) == 0\n", "")})
    assert "1 now" in r["weakened"][0], "a renamed file that also lost a check"
    r = look(f={"src/shop.py": "def total(x):\n    return x  # type: ignore\n", "pyproject.toml": "[project]\n[tool.ruff]\n"})
    assert r["muted"] == ["src/shop.py: return x  # type: ignore"] and r["checks"] == ["pyproject.toml"], r
print("ok")
