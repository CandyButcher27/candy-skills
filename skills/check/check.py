"""Decides how deep to check, sends Codex finders, and remembers which code was read.

check.py change <repo> [base]            how deep to check (none | small | large), the risk (low | medium | high), and why
check.py look <repo> change [base]       finders read the changed files (astra)
check.py look <repo> next [n]            finders read the n most risky batches not read yet (default 3)
check.py look <repo> again [n]           second reading of the most risky third, by sol
check.py look <repo> rules <file>...     state what must always hold in these files and try to break it (astra)
check.py interrogate <repo> --intent <text> [--base <ref>] [--models astra,sol,luna]
                                         each model tries to break the change, with its own copy and brief
check.py secure <repo> [base]            security check of the change (Cloudflare's security-audit, astra)
check.py status <repo>                   how much is read
Reports land in ~/.candy-skills/check/runs/. Nothing is written into the repo.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1]
HOME = Path.home() / ".candy-skills/check"
AGENTS = (SKILLS / "orchestrate/agents.sh").as_posix()
BASH = "C:/Program Files/Git/bin/bash.exe" if os.name == "nt" else "bash"
MODELS = {"astra": "gpt-6.3-astra", "sol": "gpt-6.2-sol", "luna": "gpt-6-luna"}
STOP_AT = 95  # percent of the 5-hour or weekly Codex limit
CODE = {".py", ".js", ".mjs", ".ts", ".tsx", ".jsx", ".sql", ".sh", ".ps1", ".c", ".cpp", ".h", ".go", ".rs", ".java"}
NEVER = re.compile(r"(^|/)\.env|\.(pem|key|p12|db|sqlite3?|pdf|docx?|png|jpe?g|gif|mp4|zip|xlsx?|parquet|pkl|pt|onnx)$|(^|/)uv\.lock$", re.I)
SKIP = re.compile(r"(^|/)(tests?|node_modules|vendor|dist|build|\.venv|\.claude|mimi)/|(^|/)(test_|conftest)|\.(test|spec|min)\.|_test\.", re.I)
RISK = ("login auth session password token cookie permission admin delete drop update insert commit rollback payment "
        "upload subprocess eval exec pickle unlink rmtree write thread lock async cache retry timeout request").split()
# words that make a change dangerous even when it is short
DANGER = re.compile(r"(?<![a-z])(login|logout|auth\w*|oauth|sessions?|passwords?|tokens?|cookies?|permissions?|roles?|current_user|depends|secrets?|cors|csrf|admin|delete|drop|truncate|update|insert|rollback|payment|upload|subprocess|eval|exec|pickle|unlink|rmtree)(?![a-z])", re.I)
# not code, but it can break or open the running program
SETUP = re.compile(r"(^|/)(dockerfile[^/]*|requirements[^/]*\.txt|procfile|\.env\.example)$|\.(html?|jinja2?|ya?ml|toml|ini|cfg|conf|json|lock)$", re.I)
FILES, LINES = 12, 2500
SCREEN = re.compile(r"\.(tsx|jsx|vue|svelte|astro|css|scss|html?|jinja2?)$", re.I)
STORED = re.compile(r"(^|/)(migrations?|alembic)/|\.sql$|(^|/)schema\.", re.I)
LOCK = threading.Lock()
PYTHON = None  # set this when the interpreter is not in .venv of the project or its parent
RISKY_FILES, RISKY_LINES = 6, 700  # a finder with less to read missed less


def git(repo, *args):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout


def words(text):
    return {w for w in RISK if re.search(rf"(?<![a-z]){w}", text, re.I)}


class Repo:
    def __init__(self, path):
        self.root = Path(git(path, "rev-parse", "--show-toplevel").strip())
        tag = hashlib.sha1(str(self.root).lower().encode()).hexdigest()[:6]
        self.name = f"{self.root.name.replace(' ', '-')}-{tag}"
        self.store = HOME / f"{self.name}.json"
        self.read = json.loads(self.store.read_text()) if self.store.exists() else {}
        listed = git(self.root, "ls-files", "-z", "--cached", "--others", "--exclude-standard").split("\0")
        self.all = sorted({f for f in listed if f and (self.root / f).is_file()})
        self.code = {}
        for f in self.all:
            if Path(f).suffix.lower() in CODE and not SKIP.search(f):
                raw = (self.root / f).read_bytes()
                text = raw.decode("utf-8", "replace")
                if text.strip():
                    self.code[f] = {"text": text, "lines": text.count("\n") + 1, "id": hashlib.sha1(raw.replace(b"\r\n", b"\n")).hexdigest()}
        history = git(self.root, "log", "-500", "--format=>%s", "--name-only")
        touched, fixes, subject = {}, {}, ""
        for line in history.splitlines():
            if line.startswith(">"):
                subject = line
            elif line:
                touched[line] = touched.get(line, 0) + 1
                fixes[line] = fixes.get(line, 0) + bool(re.match(r">\s*fix", subject, re.I))
        for f, c in self.code.items():
            c["risk"] = 3 * len(words(c["text"])) + min(touched.get(f, 0), 10) + 2 * min(fixes.get(f, 0), 10) + min(c["lines"] // 100, 10)

    def readers(self, f):
        """Models that read this exact content. A changed file counts as unread."""
        return self.read.get(f, {}).get(self.code[f]["id"], [])

    def risky(self):
        ranked = sorted(self.code, key=lambda f: -self.code[f]["risk"])
        return ranked[: -(-len(ranked) // 3)]

    def batches(self, files):
        """Most risky file first, filled up with files from the same folder, then with the next most risky."""
        left, out, risky = sorted(files, key=lambda f: -self.code[f]["risk"]), [], set(self.risky())
        while left:
            first = left[0]
            batch, size = [], 0
            files_max, lines_max = (RISKY_FILES, RISKY_LINES) if first in risky else (FILES, LINES)
            for f in sorted(left, key=lambda f: (f != first, Path(f).parent != Path(first).parent)):
                if not batch or (len(batch) < files_max and size + self.code[f]["lines"] <= lines_max):
                    batch.append(f)
                    size += self.code[f]["lines"]
            out.append(batch)
            left = [f for f in left if f not in batch]
        if len(out) > 1 and sum(self.code[f]["lines"] for f in out[-1]) < 200:
            last = out.pop()  # a run for one small file costs as much as a full one
            out[-1] += last
        return out

    def mark(self, files, model):
        with LOCK:  # finders finish at the same time
            self._mark(files, model)

    def _mark(self, files, model):
        fresh = json.loads(self.store.read_text()) if self.store.exists() else {}
        for f in files:
            old = fresh.get(f, {}).get(self.code[f]["id"], [])
            fresh[f] = {self.code[f]["id"]: sorted({*old, model})}
        HOME.mkdir(parents=True, exist_ok=True)
        self.store.write_text(json.dumps(fresh, indent=1))
        self.read = fresh


def base_of(repo, base):
    if base:
        return git(repo.root, "merge-base", base, "HEAD").strip()
    for ref in ("origin/HEAD", "origin/main", "origin/master", "main", "master"):
        r = subprocess.run(["git", "-C", str(repo.root), "merge-base", ref, "HEAD"], capture_output=True, text=True)
        if r.returncode == 0:
            return r.stdout.strip()
    return "HEAD"


def change(repo, base):
    base = base_of(repo, base)
    diff = git(repo.root, "diff", "--unified=0", base)
    new = [f for f in git(repo.root, "ls-files", "-z", "--others", "--exclude-standard").split("\0") if f in repo.code]
    files = [f for f in git(repo.root, "diff", "--name-only", "-z", base).split("\0") if f] + new
    code = [f for f in files if f in repo.code]
    gone = [f for f in files if Path(f).suffix.lower() in CODE and f not in repo.all]
    tests = [f for f in files if Path(f).suffix.lower() in CODE and f in repo.all and f not in repo.code]
    lines, current = [], ""
    for line in diff.splitlines():
        if line.startswith(("--- a/", "+++ b/")):
            current = line[6:]
        elif line[:1] in "+-" and current in {*code, *gone}:
            lines.append(line[1:])
    for f in new:
        lines += repo.code[f]["text"].splitlines()
    why = []
    if danger := {w.lower() for w in DANGER.findall("\n".join(lines))}:
        why.append("touches " + ", ".join(sorted(danger)))
    for f in code:
        users = sum(bool(re.search(rf"(import|from|require).*\b{re.escape(Path(f).stem)}\b", c["text"])) for g, c in repo.code.items() if g != f)
        if users >= 5:
            why.append(f"{f} is used by {users} files")
    if len(lines) > 60:
        why.append(f"{len(lines)} changed code lines")
    if gone:
        why.append("removes " + ", ".join(gone[:3]))
    setup = [f for f in files if SETUP.search(f)]
    if setup:
        why.append("changes setup or pages: " + ", ".join(setup[:3]))
    level = "none" if not code and not gone and not tests and not setup else "large" if gone or len(lines) > 60 or why and len(lines) > 15 else "small"
    stored = [f for f in files if STORED.search(f)]
    if stored:
        why.append("changes how data is stored: " + ", ".join(stored[:3]))
    # in doubt the higher one: a needless review costs a few minutes, a missed bug costs a client
    risk = "high" if danger or stored or gone else "medium" if level == "large" or why else "low"
    return {"level": level, "risk": risk, "screen": any(SCREEN.search(f) for f in files), "why": why, "base": base, "secure": bool(danger or setup or gone), "code": code, "files": files, "new": new, "tests": tests, "lines": len(lines)}


def used():
    r = subprocess.run([BASH, AGENTS, "usage"], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    hits = re.findall(r"codex (?:5-hour|week) used %: (\d+)", r)
    return max(map(int, hits)) if hits else None


SPEC = """You test our own project before release. Read the code listed below and find where it does something wrong for a real user.

Read every listed file completely, and the code it calls or is called by when you need it. The rest of the project is there too.

FILES
{files}
{change}
For each function, state to yourself what it assumes about its input and its surroundings, then look for a case that breaks it:
1. Limits: the largest, smallest, empty and missing value of each field. What happens one step past what a format, type, column or buffer can hold?
2. Borders: does each side of a call, message, file or query agree on format, units, order, encoding and names? Try each way a caller may call it, not only the one the project uses itself.
3. Failure: a process, connection, file, download or other service dies or answers late. Does the program recover, and what state is left behind?
4. Order and time: run twice, run at the same time, stop in the middle, expired or old data, time zones. After something has ended (signed out, withdrawn, expired), use the old cookie, link or form again from a second client.
5. Rules: compare with the README, docs, comments, names, and with what the real world or the outside system does. Who may see or change this data?
6. Special cases in the code (each `if`, `except`, default, clamp): is the excluded case really impossible or harmless?

Prove each suspicion by running the real code. Put one small script for each bug in `proofs/`, such as `proofs/1_short_name.py`, that prints `BUG: ` with what is wrong and exits with 1 while the bug is there, and exits with 0 when it is gone. It must
call the project's own code, not a copy of it. A suspicion you could not run goes under NOT PROVEN with the reason.
A missing file, weight or service is no reason to stop: build a tiny stand-in for it.

{python}
Rules: do not edit the project's files. No git commands, no network, nothing outside this folder. No style remarks, no risks that need a future change. Leave out input that nobody would give: a developer who passes a nonsense flag, a broken client of a tool that only runs locally, an attacker where there is nothing to gain. Finding nothing is a valid result. Stop everything you start.

End with this report and nothing else:
BUGS: for each: title | file:line | how a real user gets there and what they see | severity high, medium or low | script and its output
NOT PROVEN: the same, with why it could not be run
READ: each listed file with the numbers (1 to 6) you checked, and what you ruled out in a few words
"""


RULES = """You test our own project before release. Another tester already read this code for mistakes. You work the other way round: state what must always be true, then try to break it.

FILES
{files}
{change}
1. Read the README, the docs, the names and the listed files, and find out who and what uses this part: each kind of person, each other program, each scheduled job.
2. Write 8 to 15 rules that must hold for them, before you judge the code. Take each from the purpose, the docs, a name, or the standard that the outside side follows, not from what the code happens to do. Cover:
   - each action from start to end, for each kind of user, the very first time included: where do they land, and is it what they need?
   - what must stop working, everywhere, after something is ended, withdrawn, replaced, removed or expired, and what must survive when a step is repeated
   - what must stay equal: there and back again, two ways to the same answer, order of input, totals, two pages that show the same thing
   - what callers may rightly expect from an interface under the standard it follows
3. Try to break each rule by running the real code. Use the strongest method that fits:
   - few possible inputs (up to some millions): try every one. That is a complete proof for this scope.
   - many inputs: Hypothesis, with inputs a real user could give, at least 500 examples.
   - sequences of actions: a Hypothesis state machine, or all orders of up to 4 actions, compared with a simple model of what should happen.
   Make sure that a check can fail: break the rule on purpose once, in the check, not in the project.

For each broken rule put one small script in `proofs/`, such as `proofs/1_short_name.py`, that prints `BUG: ` with what is wrong and exits with 1 while the bug is there, and exits with 0 when it is gone. It must call the project's own code, not a copy of it, and use the smallest failing example.
A missing file, weight or service is no reason to stop: build a tiny stand-in for it.

{python} Hypothesis is in `{tools}`: add that folder to PYTHONPATH.
Rules for you: do not edit the project's files. No git commands, no network, nothing outside this folder. No style remarks. Leave out what no real user would run into. Finding nothing is a valid result. Stop everything you start.

End with this report and nothing else:
BUGS: for each: title | file:line | the rule, and how a real user gets there | severity high, medium or low | script and its output
HELD: each rule that held | every value tried, or how many examples | what the check does not cover
NOT PROVEN: suspicions you could not run, with the reason
READ: the listed files
"""


def copy_of(repo, copy):
    """The repo without secrets and data, so that a model cannot read them."""
    for f in repo.all:
        if not NEVER.search(f) and (repo.root / f).stat().st_size < 2_000_000:
            (copy / f).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(repo.root / f, copy / f)
    git(copy, "init", "-q")
    git(copy, "add", "-A", "-f")
    git(copy, "-c", "user.name=check", "-c", "user.email=check@localhost", "commit", "-qm", "state under test")
    return copy


def python_note(repo):
    found = [p for d in (repo.root, repo.root.parent) for p in (d / ".venv/Scripts/python.exe", d / ".venv/bin/python") if p.exists()]
    found = [Path(PYTHON)] if PYTHON else found
    return f'Run Python as `"{found[0].as_posix()}"` with PYTHONPATH set to this folder (and its `src`, if there is one), so that this copy is tested.' if found else ""


def look(repo, batch, home, model, diff, spec=SPEC):
    copy = copy_of(repo, home / "repo")
    python = python_note(repo)
    note = f"\nThe change under test is in `{(home / 'change.diff').as_posix()}`. Look first at what it changed and at what relies on that.\n" if diff else ""
    if diff:
        (home / "change.diff").write_text(diff, encoding="utf-8")
    (home / "spec.md").write_text(spec.format(files="\n".join(f"- {f}" for f in batch), change=note, python=python, tools=(HOME / "tools").as_posix()), encoding="utf-8")
    start = time.time()
    subprocess.run([BASH, AGENTS, "implement", copy.as_posix(), (home / "spec.md").as_posix(), (home / "out").as_posix(), "medium", MODELS[model]], capture_output=True)
    report = home / "out.last"
    text = report.read_text(encoding="utf-8") if report.exists() else ""
    good = "READ:" in text or "READ\n" in text
    if good and spec is SPEC:  # the rules check does not replace a reading
        repo.mark(batch, model)
    proofs = sorted(p.name for p in (copy / "proofs").glob("*")) if (copy / "proofs").exists() else []
    return f"{'read' if good else 'FAILED, not counted as read'} | {model} | {time.time() - start:.0f} s | {len(batch)} files | proofs {len(proofs)} | {report}"


def interrogate(repo, args):
    ask = argparse.ArgumentParser(prog="check.py interrogate")
    ask.add_argument("--intent", required=True)
    ask.add_argument("--base")
    ask.add_argument("--models", default="sol")
    ask = ask.parse_args(args)
    models = ask.models.split(",")
    if unknown := set(models) - set(MODELS):
        sys.exit(f"unknown model: {', '.join(unknown)}. Known: {', '.join(MODELS)}")
    now = used()
    if now is None or now >= STOP_AT:
        sys.exit(f"stopped: Codex use is {now}%")
    c = change(repo, ask.base)
    diff = git(repo.root, "diff", c["base"]) + "".join(f"\nNEW FILE {f}\n" for f in c["new"])
    if not diff.strip():
        sys.exit("no change to check")
    run = HOME / "runs" / f"{time.strftime('%Y%m%d-%H%M%S')}-{repo.name}-interrogate"

    def one(model):
        home = run / model
        copy = copy_of(repo, home / "repo")
        (home / "change.diff").write_text(diff, encoding="utf-8")
        scope = f"the change in `{(home / 'change.diff').as_posix()}`. This folder holds the code after the change. Files: {', '.join(c['files'][:60])}"
        brief = (SKILLS / "interrogate/brief.md").read_text(encoding="utf-8").replace("{intent}", ask.intent).replace("{scope}", scope)
        (home / "spec.md").write_text(brief + "\n" + python_note(repo), encoding="utf-8")
        start = time.time()
        subprocess.run([BASH, AGENTS, "implement", copy.as_posix(), (home / "spec.md").as_posix(), (home / "out").as_posix(), "medium", MODELS[model]], capture_output=True)
        report = home / "out.last"
        done = report.exists() and "READ" in report.read_text(encoding="utf-8")
        return f"{'done' if done else 'FAILED, counts as not run'} | {model} | {time.time() - start:.0f} s | {report}"

    with ThreadPoolExecutor(len(models)) as pool:
        for line in pool.map(one, models):
            print(line, flush=True)


def secure(repo, base):
    skill = SKILLS / "security-audit/diff-review"
    out = HOME / "runs" / f"{time.strftime('%Y%m%d-%H%M%S')}-{repo.name}-security"
    out.mkdir(parents=True)
    packet, meta, reply, comment = (out / n for n in ("packet.md", "meta.json", "reply.txt", "report.md"))
    r = subprocess.run(["node", skill / "build-packet.cjs", "--repo", repo.root, "--base", base_of(repo, base), "--head", "WORKTREE", "--out", packet, "--meta", meta],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode == 10:
        return print("nothing to check for security")
    if r.returncode:
        sys.exit(r.stdout + r.stderr)
    now = used()
    if now is None or now >= STOP_AT:
        sys.exit(f"stopped: Codex use is {now}%")
    codex = shutil.which("codex.cmd") or shutil.which("codex")
    with open(packet, "rb") as question, open(out / "log.jsonl", "wb") as log:
        subprocess.run([codex, "exec", "--ignore-user-config", "-m", MODELS["astra"], "-c", "model_reasoning_effort=medium", "-c", 'windows.sandbox="elevated"', "-c", 'approval_policy="never"',
                        "-s", "read-only", "-C", str(copy_of(repo, out / "repo")), "-o", str(reply), "--json", "-"], stdin=question, stdout=log, stderr=subprocess.STDOUT, timeout=900)
    gate = subprocess.run(["node", skill / "gate.cjs", "--input", reply, "--meta", meta, "--repo", repo.root, "--markdown", comment, "--json", out / "result.json"],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    print({0: "no blocking finding", 1: "blocking findings", 4: "part of the change was too big to read: not a pass"}.get(gate.returncode, "the check did not run: not a pass"), "|", gate.stdout.strip(), "|", comment)


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    what, repo, args = sys.argv[1], Repo(sys.argv[2]), sys.argv[3:]
    if what == "change":
        print(json.dumps(change(repo, args[0] if args else None), indent=1))
    elif what == "interrogate":
        interrogate(repo, args)
    elif what == "secure":
        secure(repo, args[0] if args else None)
    elif what == "status":
        total, lines = len(repo.code), sum(c["lines"] for c in repo.code.values())
        once = [f for f in repo.code if repo.readers(f)]
        print(f"{repo.name}: {len(once)} of {total} files read ({sum(repo.code[f]['lines'] for f in once)} of {lines} lines), "
              f"{sum(len(repo.readers(f)) > 1 for f in repo.risky())} of {len(repo.risky())} risky files read twice, "
              f"{len(repo.batches([f for f in repo.code if not repo.readers(f)]))} batches left")
    elif what == "look" and args:
        mode, diff, model, spec = args[0], "", "astra", SPEC
        if mode == "change":
            c = change(repo, args[1] if len(args) > 1 else None)
            batches, diff = repo.batches(c["code"]), git(repo.root, "diff", c["base"])
        elif mode == "again":
            model, n = "sol", int(args[1]) if len(args) > 1 else 3
            batches = repo.batches([f for f in repo.risky() if len(repo.readers(f)) == 1 and "sol" not in repo.readers(f)])[:n]
        elif mode == "rules":
            unknown = [f for f in args[1:] if f not in repo.code]
            if unknown:
                sys.exit(f"not a code file of this repository: {', '.join(unknown)}")
            spec, batches = RULES, repo.batches(args[1:])
        else:
            batches = repo.batches([f for f in repo.code if not repo.readers(f)])[: int(args[1]) if len(args) > 1 else 3]
        if not batches:
            return print("nothing to read (removed code is not read by finders: check its callers yourself)")
        run = HOME / "runs" / f"{time.strftime('%Y%m%d-%H%M%S')}-{repo.name}"
        # shortcut: use is checked between groups of 3, so a group can pass STOP_AT by a few percent
        for i in range(0, len(batches), 3):
            now = used()
            if now is None or now >= STOP_AT:
                print(f"stopped: Codex use is {now}%, {len(batches) - i} batches not started")
                break
            with ThreadPoolExecutor(3) as pool:
                jobs = [pool.submit(look, repo, b, run / str(i + k + 1), model, diff, spec) for k, b in enumerate(batches[i:i + 3])]
                for j in jobs:
                    print(j.result(), flush=True)
        print(f"Codex use now {used()}%")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
