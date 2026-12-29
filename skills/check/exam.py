"""Shows where a change made its own tests easier.

exam.py <repo> [base]      compares every test with its version at base (default: the merge base with main)

weakened  tests or test files that are gone, newly skipped, or check fewer things. Exit code 1.
changed   the expected result was rewritten. Right when the wanted behaviour changed, wrong when it hides a bug: read each one.
muted     new "ignore this" marks for linters, type checks or failing commands
checks    changed files that decide which checks run and how
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import CODE, base_of, git

TEST = re.compile(r"(^|/)(tests?|__tests__|specs?)/|(^|/)(test_|conftest)|\.(test|spec)\.|_test\.|Tests?\.java$")
NOT_OURS = re.compile(r"(^|/)(node_modules|vendor|dist|build|\.venv)/")
NAME = re.compile(
    r"^[ \t]*(?:async[ \t]+)?def[ \t]+(test\w*)"
    r"|^[ \t]*x?(?:it|test)(?:\.\w+)*\([ \t]*(['\"`])(.+?)\2"
    r"|^func[ \t]+(Test\w+)"
    r"|#\[(?:\w+::)?test\]\s*(?:#\[.*\]\s*)*(?:async[ \t]+)?fn[ \t]+(\w+)"
    r"|@Test\b[^{;]*?\bvoid[ \t]+(\w+)", re.M)
ASSERT = re.compile(r"\bassert\w*\b|\bexpect\w*[ \t]*\(|\brequire\.\w+\(|\bt\.(?:Error|Fatal)\w*\(|\bpytest\.raises\b")
SKIPPED = re.compile(r"\bmark\.(?:skip|xfail)\w*|\bpytest\.(?:skip|xfail)\(|\bunittest\.(?:skip|expectedFailure)\w*|\bskipTest\(|\b(?:it|test|describe)\.(?:skip|only|todo|fixme)\b"
                     r"|\b(?:xit|xtest|xdescribe|fit|fdescribe)\(|\bt\.Skip\w*\(|@Disabled\b|@Ignore\b|#\[ignore")
MUTED = re.compile(r"#\s*noqa|#\s*type:\s*ignore|#\s*nosec|nosemgrep|pragma:\s*no cover|eslint-disable|@ts-(?:ignore|expect-error|nocheck)|\|\|\s*true\b|continue-on-error:\s*true|--no-verify|//\s*nolint|@SuppressWarnings|#\[allow\(")
CHECKS = re.compile(r"^\.github/workflows/|(^|/)(conftest\.py|pytest\.ini|tox\.ini|setup\.cfg|pyproject\.toml|package\.json|Makefile|\.pre-commit-config\.yaml|\.gitleaks\.toml|\.semgrepignore|tsconfig[^/]*\.json"
                    r"|\.?(?:eslint|vitest|jest|playwright|mypy|ruff|coverage)[^/]*)$")


def parts(text):
    """Each test of a file with the text up to the next one."""
    hits = list(NAME.finditer(text))
    out = {}
    for i, m in enumerate(hits):
        name = next(g for g in (m[1], m[3], m[4], m[5], m[6]) if g)
        out[name] = out.get(name, "") + text[m.start(): hits[i + 1].start() if i + 1 < len(hits) else len(text)]
    return out


def asserts(text):
    return Counter(" ".join(line.split()) for line in text.splitlines() if ASSERT.search(line) and not line.lstrip().startswith(("#", "//", "import ", "from ")))


def exam(repo, base=None):
    root = Path(git(repo, "rev-parse", "--show-toplevel").strip())
    base = base_of(SimpleNamespace(root=root), base)
    old_files = {f for f in git(root, "ls-tree", "-r", "-z", "--name-only", base).split("\0") if f}
    now_files = {f for f in git(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard").split("\0") if f and (root / f).is_file()}
    touched = {f for f in git(root, "diff", "--name-only", "--no-renames", "-z", base).split("\0") if f} | (now_files - old_files)
    touched = {f for f in touched if not NOT_OURS.search(f)}
    is_test = lambda f: Path(f).suffix.lower() in CODE and TEST.search(f)
    was = {f: git(root, "show", f"{base}:{f}") for f in sorted(touched & old_files) if is_test(f)}
    now = {f: (root / f).read_text(encoding="utf-8", errors="replace") for f in sorted(touched & now_files) if is_test(f)}
    new_tests = {f: parts(t) for f, t in now.items()}
    weakened, changed = [], []
    for f, old in was.items():
        text = now.get(f, "")
        here = new_tests.get(f, {})
        elsewhere = {n: b for g, tests in new_tests.items() if g not in was for n, b in tests.items()}
        old_tests = parts(old)
        if f not in now and not (old_tests and set(old_tests) <= set(elsewhere)):
            weakened.append(f"{f}: file removed" + (f" with {len(old_tests)} tests" if old_tests else ""))
            continue
        for name, body in old_tests.items() or [("", old)]:
            label, after = f"{f}: {name}".rstrip(": "), here.get(name) or elsewhere.get(name) if name else text
            if after is None:
                weakened.append(f"{label}: test removed or renamed")
                continue
            a, b = asserts(body), asserts(after)
            if sum(b.values()) < sum(a.values()):
                weakened.append(f"{label}: {sum(a.values())} checks before, {sum(b.values())} now")
            if gone := list((a - b).elements()):
                changed.append({"test": label, "before": gone[:5], "after": list((b - a).elements())[:5]})
        skips = Counter(SKIPPED.findall(text)) - Counter(SKIPPED.findall(old))
        if skips:
            weakened.append(f"{f}: new " + ", ".join(sorted(skips)))
    muted, current = [], ""
    for line in git(root, "diff", "--unified=0", "--no-renames", base).splitlines():
        if line.startswith("+++ "):
            current = line[6:]
        elif line.startswith("+") and MUTED.search(line) and Path(current).suffix.lower() not in {".md", ".txt"} and not NOT_OURS.search(current):
            muted.append(f"{current}: {line[1:].strip()[:140]}")
    return {"base": base, "weakened": weakened, "changed": changed, "muted": muted, "checks": sorted(f for f in touched if CHECKS.search(f) and f in old_files)}


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] in {"-h", "--help"}:
        sys.exit(__doc__)
    result = exam(*sys.argv[1:3])
    print(json.dumps(result, indent=1, ensure_ascii=True))
    sys.exit(bool(result["weakened"]))
