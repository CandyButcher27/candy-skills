import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from collections import Counter
from datetime import date, datetime
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
TEMPLATES = HERE / "templates"
START = "<!-- memory-layer:start -->"
END = "<!-- memory-layer:end -->"
SKIP = "<!-- memory-layer:skip -->"
DIR = "mimi"
MAP = f"{DIR}/MIMI.md"
STATE = f"{DIR}/STATE.md"
ISSUES = f"{DIR}/ISSUES.md"
DECISIONS = f"{DIR}/decisions.md"
AGENT_FILES = ("CLAUDE.md", "AGENTS.md", "GEMINI.md")
LOCAL_FILE = "CLAUDE.local.md"
PROFILE = ".mimi/PROFILE.md"
PROFILE_CAP = 40
PROFILE_START = "<!-- mimi:profile:start -->"
PROFILE_POINTER = f"""{PROFILE_START}
@~/{PROFILE}
If ~/{PROFILE} is not already in your context, read it before starting any task.
Before your first command in a folder that has `{MAP}`, read that file and `{STATE}`, unless they are already in your context.
<!-- mimi:profile:end -->
"""
AUTO_START = "<!-- mimi:auto:start -->"
AUTO_END = "<!-- mimi:auto:end -->"
SEARCH_RULE = ("No full answer in the file you opened? Before you move on, search all of memory for the error text, names "
               f"and other words for it: `grep -rniE \"word1|word2\" {DIR}/`")
SUB_RULE = (f"Each folder below keeps its own memory, which may not load by itself. Before your first command there, "
            f"read its `{MAP}` and `{STATE}`:")
SUB_DEPTH = 3
SKIP_DIRS = {"node_modules", "venv", "__pycache__", "site-packages"}
MAX_PROJECTS = 6
MANIFESTS = set("package.json pyproject.toml setup.py requirements.txt Cargo.toml go.mod pom.xml build.gradle "
                "composer.json Gemfile CMakeLists.txt Makefile docker-compose.yml compose.yaml".split())
SOURCE = (".py", ".js", ".ts", ".go", ".rs", ".java", ".c", ".cpp", ".ipynb", ".tex")
PARTS = set("frontend backend client server api web app apps packages libs lib src core shared common tests test "
            "docs scripts tools infra deploy mobile data examples notebooks".split())
BACKUPS = ("-backup", "_backup", "-copy", "_old", "-old", ".bak")
POINTER = f"{START}\n@{MAP}\nIf {MAP} is not already in your context, read it and {STATE} before starting any task.\n{END}\n"
SEEDED = ("MIMI.md", "STATE.md", "ISSUES.md", "decisions.md", "memory/external.md")
CAPS = {MAP: 100, STATE: 60}
MEMORY_CAP = 150
AUTOLOAD_CAP = 16_000
STALE_DAYS = 90
RULES_CAP = 80
BLOCK = re.compile(rf"{START}.*?{END}", re.S)
WRITTEN_FILE = re.compile(r"(?:--?o(?:ut(?:put)?)?[ =]|> ?)\S+")
NAMED_FILE = re.compile(r"(?<![\w./~$<>*:@\\-])((?:[\w-][\w.-]*/)+[\w.-]+\.(?:py|js|mjs|ts|tsx|jsx|sh|ps1|sql|go|rs|md))(?![\w/*])")
NPM_SCRIPT = re.compile(r"\b(?:npm|pnpm) run ([\w:-]+)")
VERIFIED = re.compile(r"Last verified:\s*(\S+)")
COMMENT = re.compile(r"<!--.*?-->", re.S)
FENCE = re.compile(r"^```.*?^```[^\n]*$", re.S | re.M)
FENCE_SPLIT = re.compile(rf"({FENCE.pattern})", re.S | re.M)
MAP_IMPORT = re.compile(rf"^@{re.escape(MAP)}\s*$", re.M)
# a block that lost its end marker must not swallow the lines up to the next one
AUTO = re.compile(rf"{AUTO_START}\n(?:(?!{AUTO_START}).)*?{AUTO_END}\n\n?", re.S)
WRITE_SECTION = re.compile(r"^### What to write", re.M)
SUPERSEDED = re.compile(r"\A#+ (?:[^\n]*\(superseded[^\n]*\)|\S+ — superseded\b[^\n]*)$|^superseded by \S+$", re.I | re.M)
STATE_IMPORT = re.compile(r"^@(mimi/)?STATE\.md\s*$", re.M)
INDEX_LINE = re.compile(r"^(- .*?→ `(mimi/memory/[^`]+\.md)`)(?: — (?:contains: .*|empty))?$", re.M)
TOP_LINE = re.compile(r"^(- .*?→ `(mimi/ISSUES\.md|mimi/decisions\.md)`.*?)(?: — (?:contains: .*|empty))?$", re.M)
HEADING = re.compile(r"^#{2,3} (.+)$", re.M)
ISSUE = re.compile(r"^#{2,3} (ISS-.*)$", re.M)
ISSUE_START = re.compile(r"^(?=#{1,2} |### ISS-)", re.M)
HANDOFF = ("Branch:", "Uncommitted:", "Stopped at:", "Tried, failed:", "Resume with:")
LAST_SESSION = re.compile(r"^## Last session[^\n]*\n(.*?)(?=^#{1,2} |\Z)", re.M | re.S)
CONFLICT = re.compile(r"^(<{7}|>{7})( |$)", re.M)
SEARCH_CMD = re.compile(r"\b(grep|rg|find|git grep|git log)\b")
SEARCHED = f"{DIR}/ (searched)"
HEREDOC = re.compile(r"<<-?\s*(['\"]?)(\w+)\1([^\n]*)\n.*?^\s*\2\s*$", re.S | re.M)
SEGMENT = re.compile(r"&&|\|\||[;|\n]")
TOKEN = re.compile(r"\"[^\"]*\"|'[^']*'|\S+")
SHELL_READERS = {"cat", "head", "tail", "sed", "awk", "less", "more", "bat", "nl", "grep", "rg", "Get-Content", "gc", "Select-String", "sls"}
BYTES_PER_TOKEN = 4
MIN_SESSIONS = 3
MIN_SUB_CALLS = 3


def load(p: Path) -> tuple[str, str]:
    if not p.exists():
        return "", "\n"
    try:
        with open(p, encoding="utf-8", newline="") as f:
            raw = f.read()
    except UnicodeDecodeError:
        raise SystemExit(f"error: {p} is not valid UTF-8, re-save it as UTF-8")
    return raw.replace("\r\n", "\n"), "\r\n" if "\r\n" in raw else "\n"


def read(p: Path) -> str:
    return load(p)[0]


def save(p: Path, text: str, eol: str = "\n") -> None:
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(text.replace("\n", eol))


def script_path() -> str:
    """A plugin's folder changes with every version, so projects get the path of a copy that stays."""
    path = HERE / "memlayer.py"
    if "/plugins/cache/" in HERE.as_posix():
        path = Path.home() / ".mimi" / "bin" / "memlayer.py"
        shutil.copytree(TEMPLATES, path.parent / "templates", dirs_exist_ok=True)
        shutil.copy2(HERE / "memlayer.py", path)
    try:
        return "$HOME/" + path.relative_to(Path.home()).as_posix()
    except ValueError:
        return path.as_posix()


def render(name: str) -> str:
    text = (TEMPLATES / name).read_text(encoding="utf-8")
    return text.replace("{today}", date.today().isoformat()).replace("{memlayer}", script_path())


def is_empty(text: str) -> bool:
    body = COMMENT.sub("", text)
    return not any(l.strip() and not l.startswith("# ") and not l.startswith("Last verified:") for l in body.splitlines())


def imports_map(text: str) -> bool:
    return bool(MAP_IMPORT.search(FENCE.sub("", text)))


def appended(text: str, block: str) -> str:
    return text.rstrip() + ("\n\n" if text.strip() else "") + block


def with_import(text: str) -> str:
    if START not in text:
        return appended(text, POINTER)
    # a damaged block may hold lines the user wants, so the import goes in and nothing comes out
    head, tail = text.split(START, 1)
    return head + (POINTER.removesuffix(f"{END}\n") + tail.removeprefix("\n") if END in tail else POINTER + tail.removeprefix("\n"))


def agent_files(root: Path) -> list[str]:
    if imports_map(read(root / LOCAL_FILE)):
        return [LOCAL_FILE, *(n for n in AGENT_FILES if START in read(root / n))]
    # a file holding SKIP is a document that happens to share the name, such as a product's own AGENTS.md
    found = [n for n in AGENT_FILES if (root / n).exists() and SKIP not in read(root / n)]
    # with none, make both: Claude Code reads CLAUDE.md, and Codex, OpenCode, Cursor and Copilot read AGENTS.md
    return found or [n for n in ("CLAUDE.md", "AGENTS.md") if not (root / n).exists()]


def autoload(root: Path) -> int:
    def size(name: str) -> int:
        return len(read(root / name).encode("utf-8"))

    files = agent_files(root)
    largest = max((size(n) for n in files if n != LOCAL_FILE), default=0)
    if LOCAL_FILE in files:
        largest = max(largest, size("CLAUDE.md") + size(LOCAL_FILE))
    return largest + size(MAP) + size(STATE)


def memory_files(root: Path) -> list[str]:
    return sorted(p.relative_to(root).as_posix() for p in (root / DIR / "memory").rglob("*.md"))


def exclude_from_git(root: Path, name: str) -> None:
    out = subprocess.run(["git", "rev-parse", "--git-path", "info/exclude"], cwd=root, capture_output=True, text=True)
    if out.returncode or not subprocess.run(["git", "check-ignore", "-q", name], cwd=root).returncode:
        return
    path = root / out.stdout.strip()
    path.parent.mkdir(parents=True, exist_ok=True)
    text, eol = load(path)
    save(path, text + ("" if not text or text.endswith("\n") else "\n") + name + "\n", eol)


def profile() -> list[str]:
    done = []
    path = Path.home() / PROFILE
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        save(path, render("PROFILE.md"))
        done.append(f"created ~/{PROFILE}")
    claude = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
    for folder, name in ((claude, "CLAUDE.md"), (Path.home() / ".codex", "AGENTS.md"),
                         (Path.home() / ".config/opencode", "AGENTS.md"), (Path.home() / ".gemini", "GEMINI.md")):
        # OpenCode reads ~/.claude/CLAUDE.md only while it has no global AGENTS.md of its own
        if folder.name == "opencode" and not (folder / name).exists() and claude.is_dir():
            continue
        if folder.is_dir():
            text, eol = load(folder / name)
            if PROFILE_START not in text:
                save(folder / name, appended(text, PROFILE_POINTER), eol)
                done.append(f"added the profile import to {folder / name}")
    return done


def init(root: Path, local: bool = False) -> list[str]:
    done = []
    for name in SEEDED:
        dst = root / DIR / name
        if not dst.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            save(dst, render(name))
            done.append(f"created {DIR}/{name}")
    ignore = root / DIR / ".gitignore"
    if not ignore.exists():
        save(ignore, "*\n")
        done.append(f"created {DIR}/.gitignore (git ignores {DIR}/; delete this file to share memory through git)")
    # ripgrep, behind most agents' search tools, skips git-ignored files; a .ignore whitelist lets it search mimi/ again
    unignore = root / DIR / ".ignore"
    if not unignore.exists():
        save(unignore, "!*\n")
        done.append(f"created {DIR}/.ignore (lets agent search tools see {DIR}/ although git ignores it)")
    if local:
        exclude_from_git(root, LOCAL_FILE)
    for name in [LOCAL_FILE] if local else agent_files(root):
        text, eol = load(root / name)
        if not imports_map(text):
            save(root / name, with_import(text), eol)
            done.append(f"added the {MAP} import to {name}")
    index(root)
    return done


def searchable(name: str) -> bool:
    return not name.startswith(".") and name not in SKIP_DIRS


def shared_parent(root: Path) -> Path | None:
    root = root.resolve()
    home = Path.home()
    if root == home or not (root / MAP).is_file():
        return None
    child = root
    for parent in root.parents[:SUB_DEPTH]:
        if parent == home or parent == parent.parent or not searchable(child.name):
            break
        if (parent / MAP).is_file():
            return parent if child != parent / DIR else None
        child = parent
    return None


def eligible(entry: os.DirEntry) -> bool:
    name = entry.name
    if not searchable(name) or name.lower().endswith(BACKUPS):
        return False
    if not entry.is_dir(follow_symlinks=False):
        return False
    if os.name == "nt":
        flags = entry.stat(follow_symlinks=False).st_file_attributes
        return not flags & (stat.FILE_ATTRIBUTE_REPARSE_POINT | stat.FILE_ATTRIBUTE_HIDDEN)
    return True


def manifest(name: str) -> bool:
    return name in MANIFESTS or name.endswith((".sln", ".csproj"))


def history(repo: Path) -> tuple[int, set[str]]:
    def git(*args: str) -> str:
        return subprocess.check_output(["git", *args], cwd=repo, stderr=subprocess.DEVNULL,
                                       env={**os.environ, "GIT_NO_LAZY_FETCH": "1"}, text=True).strip()

    try:
        roots = git("rev-list", "--max-parents=0", "HEAD").splitlines()
        return int(git("log", "-1", "--format=%ct")), set(roots)
    except (OSError, subprocess.CalledProcessError, ValueError):
        return 0, set()


def candidate(path: Path) -> tuple[int, set[str]] | None:
    with os.scandir(path) as entries:
        if (path / ".git").exists():
            return history(path)
        memory = (path / MAP).is_file()
        standalone = path.name.lower() not in PARTS
        has_manifest = readme = False
        repo = None
        for entry in entries:
            if entry.is_file(follow_symlinks=False):
                if standalone:
                    has_manifest |= manifest(entry.name)
                    readme |= entry.name.upper().startswith("README")
                continue
            try:
                if eligible(entry) and (Path(entry.path) / ".git").exists():
                    if repo:
                        return 0, set()
                    repo = Path(entry.path)
            except OSError:
                continue
        if repo:
            return history(repo)
        if memory or (has_manifest and readme):
            return 0, set()
    return None


def plan(root: Path) -> tuple[str, list[str], str]:
    root = root.resolve()
    broad = root == Path.home() or root == root.parent
    if not broad:
        if any((p / ".git").exists() for p in (root, *root.parents)):
            return "one", [], "already in a git work tree"
        if shared_parent(root):
            return "one", [], "already listed in a shared memory"
        with os.scandir(root) as entries:
            for entry in entries:
                if (manifest(entry.name) or entry.name.endswith(SOURCE)) and entry.is_file(follow_symlinks=False):
                    return "one", [], f"{entry.name} marks this folder as a project"

    candidates = []
    with os.scandir(root) as entries:
        for entry in entries:
            try:
                if eligible(entry) and (info := candidate(Path(entry.path))):
                    candidates.append((-info[0], entry.name, info[1]))
            except OSError:
                continue
    projects = []
    seen = set()
    for _, name, roots in sorted(candidates):
        if not seen.intersection(roots):
            projects.append(name)
        seen.update(roots)
    projects.sort()
    n = len(projects)
    if broad:
        return "collection", projects, "a home or drive root would load memory into every project below it"
    if n > MAX_PROJECTS:
        return "collection", projects, f"{n} projects, too many for a shared memory; set up only the ones you work in"
    if n < 2:
        return "one", [], "fewer than two separate projects"
    return "several", projects, f"{n} separate projects, so one shared memory here and one in each"


def print_plan(root: Path) -> None:
    kind, projects, reason = plan(root)
    print(f"{kind}: {reason}")
    if kind == "collection":
        for name in projects[:30]:
            print(f"project {name}")
        if len(projects) > 30:
            print(f"... and {len(projects) - 30} more")
    else:
        for name in [".", *projects]:
            print("ready" if (root / name / MAP).is_file() else "init", name)


def sub_projects(root: Path) -> list[str]:
    found = []
    for path, dirs, _ in os.walk(root):
        here = Path(path)
        if here != root and (here / MAP).exists():
            found.append(here.relative_to(root).as_posix())
            dirs.clear()
        elif len(here.relative_to(root).parts) >= SUB_DEPTH:
            dirs.clear()
        dirs[:] = [d for d in dirs if searchable(d) and here / d != root / DIR]
    return sorted(found)


def auto_block(root: Path) -> str:
    lines = [SEARCH_RULE]
    if parent := shared_parent(root):
        prefix = "../" * len(root.resolve().relative_to(parent).parts)
        lines.append(f"Shared facts live in `{prefix}{MAP}`. Read it and `{prefix}{STATE}` if not in your context.")
    if subs := sub_projects(root):
        lines += ["", SUB_RULE, *(f"- `{s}/`" for s in subs)]
    return "\n".join([AUTO_START, *lines, AUTO_END, "", ""])


def with_auto_block(root: Path, text: str) -> str:
    block, rest = auto_block(root), AUTO.sub("", text)
    if AUTO.search(text):
        at = AUTO.search(text).start()
    elif section := WRITE_SECTION.search(rest):
        at = section.start()
    else:
        rest = rest.rstrip() + "\n\n"
        at = len(rest)
    return rest[:at] + block + rest[at:]


def headings(body: str, rel: str) -> list[str]:
    if rel == DECISIONS:
        body = "".join(e for e in re.split(r"^(?=#{2,3} )", body, flags=re.M) if not SUPERSEDED.search(e))
    return HEADING.findall(body)


def indexed(root: Path, text: str) -> str:
    def fill(m: re.Match) -> str:
        body = FENCE.sub("", COMMENT.sub("", read(root / m[2])))
        heads = headings(body, m[2])
        if heads:
            return m[1] + f" — contains: {'; '.join(h.strip() for h in heads)}"
        return m[1] + (" — empty" if is_empty(read(root / m[2])) else "")

    # ISSUES.md is append-only and found by grepping the symptom, so only decisions.md lists its headings
    def top(m: re.Match) -> str:
        return fill(m) if m[2] == DECISIONS else m[1] + (" — empty" if is_empty(read(root / m[2])) else "")

    parts = FENCE_SPLIT.split(text)
    parts[::2] = [TOP_LINE.sub(top, INDEX_LINE.sub(fill, part)) for part in parts[::2]]
    return with_auto_block(root, "".join(parts))


def index(root: Path) -> bool | None:
    path = root / MAP
    if not path.exists():
        return None
    text, eol = load(path)
    new = indexed(root, text)
    if new != text:
        save(path, new, eol)
    return new != text


def project_files(root: Path) -> list[str]:
    out = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"], cwd=root, capture_output=True, text=True, encoding="utf-8")
    return out.stdout.splitlines() if not out.returncode else []


def rule_problems(root: Path, name: str, files: list[str]) -> list[str]:
    """Rules that cost tokens or point at nothing. The memory block is mimi's own and does not count."""
    rules = COMMENT.sub("", BLOCK.sub("", read(root / name)))
    problems = []
    if (n := sum(bool(line.strip()) for line in rules.splitlines())) > RULES_CAP:
        problems.append(f"{name}: {n} lines of rules load into every session, cap {RULES_CAP}; see PROJECT_RULES.md in the mimi skill")
    for path in sorted(set(NAMED_FILE.findall(WRITTEN_FILE.sub("", rules)))):
        if files and not (root / path).exists() and not any(f == path or f.endswith(f"/{path}") for f in files):
            problems.append(f"{name}: names {path}, which does not exist")
    manifests = [f for f in files if f.split("/")[-1] == "package.json"]
    if manifests:
        scripts = set()
        for f in manifests:
            try:
                scripts |= set(json.loads(read(root / f)).get("scripts", {}))
            except (ValueError, AttributeError):
                return problems
        problems += [f"{name}: names the script `{s}`, which no package.json has" for s in sorted(set(NPM_SCRIPT.findall(rules)) - scripts)]
    return problems


def check(root: Path) -> list[str]:
    problems = []
    for name, cap in CAPS.items():
        p = root / name
        if not p.exists():
            problems.append(f"{name}: missing, run init")
        elif (n := len(read(p).splitlines())) > cap:
            problems.append(f"{name}: {n} lines, cap {cap}")
    problems += [f"{name}: missing, run init" for name in (ISSUES, DECISIONS) if not (root / name).exists()]
    if (root / STATE).exists() and is_empty(read(root / STATE)):
        problems.append(f"{STATE}: empty, so a session starts without the current state")
    files = project_files(root)
    for name in agent_files(root):
        if not imports_map(read(root / name)):
            problems.append(f"{name}: does not import {MAP}, so memory never loads; run init (init --local keeps the import out of git)")
        problems += rule_problems(root, name, files)
    if (n := len(read(Path.home() / PROFILE).splitlines())) > PROFILE_CAP:
        problems.append(f"~/{PROFILE}: {n} lines, cap {PROFILE_CAP}")
    if (root / DIR / ".gitignore").exists() and read(root / DIR / ".ignore").strip() != "!*":
        problems.append(f"{DIR}/.ignore: missing, so agent search tools cannot see {DIR}/; run init")
    mapped = read(root / MAP)
    refs = {m[2] for m in INDEX_LINE.finditer(FENCE.sub("", mapped))}
    if mapped and not STATE_IMPORT.search(mapped):
        problems.append(f"{MAP}: does not import @STATE.md, so the current state never loads; add that line back")
    # the generated block is the script's own text, which nobody can shorten
    if (loaded := autoload(root) - sum(len(b.encode("utf-8")) for b in AUTO.findall(mapped))) > AUTOLOAD_CAP:
        problems.append(f"instruction file + {MAP} + {STATE}: {loaded:,} bytes load into every session, cap {AUTOLOAD_CAP:,}; merge memory files or shorten headings")
    if mapped and indexed(root, mapped) != mapped:
        problems.append(f"{MAP}: index lines are stale, run index")
    for rel in memory_files(root):
        text = read(root / rel)
        if "/" in rel[len(f"{DIR}/memory/"):]:
            problems.append(f"{rel}: in a subfolder of {DIR}/memory/; works, but a flat folder is easier to scan")
        if (n := len(text.splitlines())) > MEMORY_CAP:
            problems.append(f"{rel}: {n} lines, cap {MEMORY_CAP}, split by topic")
        if rel not in refs:
            problems.append(f"{rel}: not in the {MAP} index, so it is never read")
        dates = VERIFIED.findall(text)
        if not dates:
            problems.append(f"{rel}: no 'Last verified: YYYY-MM-DD' line")
        elif len(dates) > 1:
            problems.append(f"{rel}: {len(dates)} 'Last verified:' lines, keep one")
        else:
            try:
                age = (date.today() - date.fromisoformat(dates[0])).days
            except ValueError:
                problems.append(f"{rel}: 'Last verified: {dates[0]}' is not a YYYY-MM-DD date")
            else:
                if age < 0:
                    problems.append(f"{rel}: 'Last verified: {dates[0]}' is in the future")
                elif age > STALE_DAYS:
                    problems.append(f"{rel}: last verified {age} days ago, re-check it against reality")
    for ref in sorted(refs):
        if not (root / ref).exists():
            problems.append(f"{MAP}: points to {ref}, which does not exist")
    issues = FENCE.sub("", COMMENT.sub("", read(root / ISSUES)))
    for entry in ISSUE_START.split(issues):
        m = ISSUE.match(entry)
        if m and ("Symptom:" not in entry or "Cause:" not in entry):
            problems.append(f"{ISSUES}: '{m[1].strip()}' needs Symptom: and Cause:")
    if last := LAST_SESSION.search(COMMENT.sub("", read(root / STATE))):
        if missing := [f for f in HANDOFF if not re.search(rf"^{re.escape(f)}", last[1], re.M)]:
            problems.append(f"{STATE}: Last session handoff lacks {', '.join(missing)}; rewrite it with mimi-close")
    for rel in (MAP, STATE, ISSUES, DECISIONS, *memory_files(root)):
        if CONFLICT.search(read(root / rel)):
            problems.append(f"{rel}: contains git conflict markers")
    return problems


def transcript_dir(root: Path) -> Path:
    home = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
    return home / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(root))


def resolve(path: str, cwd: str) -> str:
    path = os.path.expanduser(path.replace("\\", "/"))
    if os.name == "nt":
        path = re.sub(r"^/(?:mnt/)?([a-zA-Z])/", r"\1:/", path)
    return os.path.normpath(os.path.join(cwd, path))


def memory_file(path: str, cwd: str, root: Path) -> str | None:
    try:
        rel = Path(resolve(path, cwd)).relative_to(root).as_posix()
    except ValueError:
        return None
    if rel in (DIR, f"{DIR}/memory") or (rel.startswith(f"{DIR}/") and "*" in rel):
        return SEARCHED
    return rel if rel in (ISSUES, DECISIONS) or (rel.startswith(f"{DIR}/memory/") and rel.endswith(".md")) else None


# ponytail: splits on shell separators without parsing quotes, so a quoted `;` or `|` can hide a read; a real parser if counts look off
def shell_reads(command: str, cwd: str, root: Path) -> set[str]:
    found = set()
    for segment in SEGMENT.split(HEREDOC.sub(r"<<\3", command)):
        words = [w.strip("\"'") for w in TOKEN.findall(segment)]
        if len(words) > 1 and words[0] in ("cd", "Set-Location"):
            cwd = resolve(words[1], cwd)
            continue
        if words[:2] == ["git", "grep"]:
            words = words[1:]
        if not words or words[0] not in SHELL_READERS or (words[0] == "sed" and any(w.startswith("-i") for w in words)):
            continue
        for i, word in enumerate(words[1:], 1):
            if ">" not in word and not words[i - 1].endswith(">") and (rel := memory_file(word, cwd, root)):
                found.add(rel)
    return found


def sub_use(name: str, args: dict, cwd: str, root: Path, subs: list[str]) -> tuple[set[str], set[str]]:
    # which sub-projects one tool call worked in, and whose memory it read
    worked, read_ = set(), set()

    def place(path: str) -> tuple[str | None, bool]:
        full = Path(resolve(path, cwd))
        sub = next((s for s in subs if full.is_relative_to(root / s)), None)
        return sub, bool(sub) and full.is_relative_to(root / sub / DIR)

    if name not in ("Bash", "PowerShell"):
        sub, in_memory = place(str(args.get("file_path") or args.get("path") or cwd))
        if sub and not in_memory:
            worked.add(sub)
        elif sub and name in ("Read", "Grep"):
            read_.add(sub)
        return worked, read_
    for segment in SEGMENT.split(HEREDOC.sub(r"<<\3", str(args.get("command", "")))):
        words = [w.strip("\"'") for w in TOKEN.findall(segment)]
        if len(words) > 1 and words[0] in ("cd", "Set-Location"):
            cwd = resolve(words[1], cwd)
            continue
        if not words:
            continue
        places = [place(w) for w in words[1:] if "/" in w or "\\" in w]
        memory = {s for s, in_memory in places if in_memory}
        if memory and words[0] in SHELL_READERS and ">" not in segment.replace("2>", ""):
            read_ |= memory
        elif not memory:
            worked |= {s for s, _ in [*places, place(".")] if s}
    return worked, read_


def session(path: Path, root: Path, subs: list[str] = []) -> dict:
    s = {"start": None, "prompts": 0, "closes": 0, "input": 0, "cached": 0, "output": 0, "tools": 0, "searches": 0, "init": False, "reads": Counter(), "subs": {}}
    usage, tools, reads, steps, failed, closing = {}, {}, {}, [], set(), False
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                ev = json.loads(line)
            except json.JSONDecodeError:
                continue
            loaded = ev.get("attachment") or {}
            if loaded.get("type") == "nested_memory" and not ev.get("isSidechain"):
                # Claude Code loads a folder's memory by itself when the Read tool opens a file there
                steps.append(("", set(), {s for s in subs if Path(str(loaded.get("path"))) == root / s / MAP}))
            if ev.get("isSidechain") or ev.get("type") not in ("user", "assistant"):
                continue
            s["start"] = s["start"] or ev.get("timestamp")
            msg = ev.get("message") or {}
            content = msg.get("content") or []
            if ev["type"] == "assistant":
                usage[msg.get("id")] = msg.get("usage") or {}
                for c in content:
                    if not isinstance(c, dict) or c.get("type") != "tool_use":
                        continue
                    tools[c["id"]] = c
                    args, cwd = c.get("input") or {}, ev.get("cwd") or str(root)
                    closing |= c.get("name") == "Skill" and args.get("skill") == "mimi-close"
                    # closing re-reads memory to update it, which says nothing about whether the work used it
                    if closing:
                        continue
                    if subs:
                        steps.append((c["id"], *sub_use(c.get("name", ""), args, cwd, root, subs)))
                    if c.get("name") in ("Read", "Grep") and (target := args.get("file_path") or args.get("path")):
                        reads[c["id"]] = {memory_file(target, cwd, root)} - {None}
                    elif c.get("name") in ("Bash", "PowerShell"):
                        reads[c["id"]] = shell_reads(str(args.get("command", "")), cwd, root)
                continue
            for c in content:
                if isinstance(c, dict) and c.get("type") == "tool_result" and c.get("is_error"):
                    reads.pop(c.get("tool_use_id"), None)
                    failed.add(c.get("tool_use_id"))
            if isinstance(content, str):
                text = content
            else:
                text = " ".join(c.get("text", "") for c in content if isinstance(c, dict) and c.get("type") == "text")
            if text.strip() and not ev.get("isMeta") and not ev.get("isCompactSummary") and not text.startswith("<local-command"):
                s["prompts"] += 1
                closing = "<command-name>/mimi-close" in text
                s["closes"] += closing
    for u in usage.values():
        s["input"] += u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0) + u.get("cache_read_input_tokens", 0)
        s["cached"] += u.get("cache_read_input_tokens", 0)
        s["output"] += u.get("output_tokens", 0)
    for t in tools.values():
        args = t.get("input") or {}
        cmd = str(args.get("command", ""))
        s["tools"] += 1
        s["searches"] += t.get("name") in ("Grep", "Glob") or (t.get("name") == "Bash" and bool(SEARCH_CMD.search(cmd)))
        s["init"] |= "memlayer.py" in cmd and " init" in cmd
        s["closes"] += t.get("name") == "Skill" and args.get("skill") == "mimi-close"
    for sub in subs:
        calls = [bool(sub in worked) for _, worked, _ in steps]
        seen = next((i for i, (tool, _, read_) in enumerate(steps) if sub in read_ and tool not in failed), None)
        if sum(calls) >= MIN_SUB_CALLS:
            s["subs"][sub] = None if seen is None else sum(calls[:seen])
    s["reads"].update(rel for found in reads.values() for rel in found)
    return s


def sessions(root: Path) -> list[dict]:
    subs = sub_projects(root)
    found = [session(p, root, subs) for p in sorted(transcript_dir(root).glob("*.jsonl"))]
    found = [s for s in found if s["start"] and s["prompts"]]
    for s in found:
        s["start"] = datetime.fromisoformat(s["start"]).astimezone()
    return sorted(found, key=lambda s: s["start"])


def adopted(root: Path, found: list[dict]) -> datetime | None:
    dates = [s["start"] for s in found if s["init"]]
    try:
        out = subprocess.run(["git", "log", "--reverse", "--format=%cI", "-S", START, "--", *AGENT_FILES],
                             cwd=root, capture_output=True, text=True).stdout.split()
    except OSError:
        out = []
    if out:
        dates.append(datetime.fromisoformat(out[0]).astimezone())
    return min(dates, default=None)


def per_prompt(group: list[dict], key: str) -> float:
    return median(s[key] / s["prompts"] for s in group)


def stats(root: Path) -> str:
    if not (root / MAP).exists():
        return f"no {MAP}, run /mimi-start first"
    layer = [n for n in (MAP, STATE, ISSUES, DECISIONS) if (root / n).exists()] + memory_files(root)
    texts = {rel: read(root / rel) for rel in layer}
    lines = sum(len(t.splitlines()) for t in texts.values())
    size = sum(len(t.encode("utf-8")) for t in texts.values())
    loaded = autoload(root) // BYTES_PER_TOKEN
    heads = {rel: len(HEADING.findall(COMMENT.sub("", t))) for rel, t in texts.items()}
    traps = sum(n for rel, n in heads.items() if rel.startswith(f"{DIR}/memory/"))
    readable = [rel for rel in layer if rel not in (MAP, STATE)]
    empty = [rel for rel in readable if is_empty(texts[rel])]
    closed = re.search(r"Last updated:\s*(\d{4}-\d{2}-\d{2})", texts.get(STATE, ""))
    out = [
        f"mimi stats for {root}",
        "",
        "Memory",
        f"  {len(layer)} files, {lines} lines, {size / 1000:.1f} KB",
        f"  loaded into every session: {'/'.join(agent_files(root))} + {MAP} + {STATE} ~ {loaded:,} tokens",
        f"  {heads.get(ISSUES, 0)} issues, {heads.get(DECISIONS, 0)} decisions, {traps} traps in {DIR}/memory/, {len(empty)} empty files",
        f"  {STATE} last updated: {closed[1] if closed else 'never'}",
    ]
    found = sessions(root)
    where = transcript_dir(root)
    if not found:
        return "\n".join(out + ["", f"No Claude Code sessions found in {where} (session numbers come from Claude Code logs only)"])
    since = adopted(root, found)
    before = [s for s in found if since and s["start"] < since]
    after = [s for s in found if not since or s["start"] >= since]

    def total(group: list[dict], key: str) -> int:
        return sum(s[key] for s in group)

    out += [
        "",
        f"Sessions ({len(found)} transcripts in {where})",
        f"  mimi adopted: {since.date() if since else 'unknown, no init in transcripts or git history'}",
        f"  since then: {len(after)} sessions, {total(after, 'prompts')} prompts, {total(after, 'closes')} /mimi-close runs",
        f"  tokens processed: {total(after, 'input'):,} input ({total(after, 'cached'):,} of them cache reads), {total(after, 'output'):,} output",
        f"  spent loading memory: ~{loaded * len(after):,} tokens ({loaded:,} x {len(after)} sessions, today's size)",
    ]
    if len(before) >= MIN_SESSIONS and len(after) >= MIN_SESSIONS:
        rows = [("input tokens", "input"), ("tool calls", "tools"), ("searches", "searches")]
        out += ["", "  median per prompt     before     after"]
        out += [f"  {label:<18}{per_prompt(before, k):>10,.1f}{per_prompt(after, k):>10,.1f}" for label, k in rows]
        out.append("  different tasks before and after, so a trend, not a saving")
    else:
        out.append(f"  before/after comparison needs {MIN_SESSIONS} sessions on each side, have {len(before)} before and {len(after)} after")
    reads = sum((s["reads"] for s in after), Counter())
    opened = sum(bool(s["reads"]) for s in after)
    out += ["", "Memory use since adoption", f"  sessions that opened a memory file: {opened} of {len(after)}"]
    if reads[SEARCHED]:
        out.append(f"  {SEARCHED:<35} {reads[SEARCHED]}x")
    for rel in readable:
        out.append(f"  {rel:<35} {f'read {reads[rel]}x' if reads[rel] else 'no read found' + (', empty' if rel in empty else '')}")
    if used := [(sub, n) for s in after for sub, n in s["subs"].items()]:
        out += ["", "Sub-project memory, in sessions started here"]
        for sub in sorted({sub for sub, _ in used}):
            counts = [n for name, n in used if name == sub]
            late = sorted(n for n in counts if n and n > 1)
            out.append(f"  {sub + '/':<35} {len(counts)} sessions: {sum(n is not None and n < 2 for n in counts)} in time, "
                       f"{len(late)} late{f' (after {late} calls)' if late else ''}, {counts.count(None)} not seen")
    return "\n".join(out)


def save_stats(root: Path, report: str) -> Path:
    path = root / DIR / "logs" / f"stats-{date.today().isoformat()}.txt"
    path.parent.mkdir(parents=True, exist_ok=True)
    save(path, report + "\n")
    return path


def selftest() -> None:
    with tempfile.TemporaryDirectory() as d:
        root = Path(d).resolve()

        def git(path: Path, *args: str, year: int = 2020) -> None:
            subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                            "-c", "commit.gpgSign=false", *args], cwd=path, check=True, capture_output=True,
                           env={**os.environ, "GIT_COMMITTER_DATE": f"{year}-01-01T00:00:00Z"})

        first = root / "First Project"
        second = root / "Second"
        for path in (first, second):
            path.mkdir()
            git(path, "init")
        assert plan(root)[:2] == ("several", ["First Project", "Second"])
        wrapper = root / "Group"
        wrapper.mkdir()
        inner = wrapper / "inside"
        first.rename(inner)
        assert plan(root)[:2] == ("several", ["Group", "Second"])
        for path in (root, wrapper, second):
            init(path)
        for path in (root, wrapper, second):
            index(path)
            assert check(path) == [], check(path)
        assert "`../mimi/MIMI.md`" in read(wrapper / MAP)
        for name in ("three", "four"):
            (wrapper / name / ".git").mkdir(parents=True)
            (second / "nested" / name / ".git").mkdir(parents=True)
        assert plan(wrapper)[0] == plan(second / "nested")[0] == "one"
        (root / "Third" / ".git").mkdir(parents=True)
        assert plan(root)[:2] == ("several", ["Group", "Second", "Third"])
        (root / MAP).unlink()
        assert check(wrapper) == [f"{MAP}: index lines are stale, run index"]
        assert index(wrapper) and check(wrapper) == []
        init(root)
        init(inner)
        assert "`../mimi/MIMI.md`" in read(inner / MAP)
        (wrapper / MAP).unlink()
        index(root)
        index(inner)
        assert "`../../mimi/MIMI.md`" in read(inner / MAP)
        assert check(inner) == check(root) == []

    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        for name in ("frontend", "Backend", "src", "tests", "docs"):
            path = root / name
            path.mkdir()
            (path / "package.json").touch()
        assert plan(root)[0] == "one"
        for path in root.iterdir():
            (path / "README.md").touch()
        assert plan(root)[0] == "one"
        for name in ("North", "South"):
            path = root / name
            path.mkdir()
            (path / "go.mod").touch()
            (path / "README").touch()
        assert plan(root)[:2] == ("several", ["North", "South"])
        (root / "pyproject.toml").touch()
        assert plan(root)[0] == "one"

    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        for i in range(12):
            (root / str(i) / ".git").mkdir(parents=True)
        before = set(root.rglob("*"))
        kind, projects, _ = plan(root)
        assert kind == "collection" and len(projects) == 12 and set(root.rglob("*")) == before

    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        old = root / "A"
        old.mkdir()
        git(old, "init")
        git(old, "commit", "--allow-empty", "-m", "first")
        new = root / "Z"
        git(root, "clone", "--no-local", "A", "Z")
        git(new, "commit", "--allow-empty", "-m", "next", year=2021)
        (root / "Z-backup" / ".git").mkdir(parents=True)
        (root / "Other" / ".git").mkdir(parents=True)
        assert plan(root)[:2] == ("several", ["Other", "Z"])

    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        (root / "CLAUDE.md").write_bytes(b"# Mine\r\n- Old note \xe2\x86\x92 `memory/external.md`\r\n")
        assert len(init(root)) == 8, init(root)
        assert init(root) == []
        assert read(root / "CLAUDE.md") == "# Mine\n- Old note → `memory/external.md`\n\n" + POINTER
        assert b"\r\n" in (root / "CLAUDE.md").read_bytes()
        assert read(root / DIR / ".gitignore") == "*\n" and read(root / DIR / ".ignore") == "!*\n"
        assert check(root) == [], check(root)
        (root / "mimi/memory/db.md").write_text("quirk\n", encoding="utf-8")
        assert len(check(root)) == 2, check(root)
        (root / "mimi/memory/db.md").write_text("Last verified: 2026-13-45\n", encoding="utf-8")
        assert any("not a YYYY-MM-DD" in p for p in check(root))
        (root / "mimi/memory/db.md").unlink()
        (root / ISSUES).write_text("# Issues\n## ISS-1 — x\nSymptom: boom\n```\n# comment\n```\nCause: y\n## ISS-2 — z\nSymptom: a\n", encoding="utf-8")
        assert f"{MAP}: index lines are stale, run index" in check(root)
        assert index(root) and "`mimi/ISSUES.md` (search the exact error text)\n" in read(root / MAP)
        assert check(root) == [f"{ISSUES}: 'ISS-2 — z' needs Symptom: and Cause:"], check(root)
        (root / ISSUES).write_text("# Issues\n", encoding="utf-8")
        assert index(root) and "(search the exact error text) — empty" in read(root / MAP)
        (root / DECISIONS).write_text("# Decisions\n## DEC-1 — Production writes use --upsert, never --replace\n", encoding="utf-8")
        assert index(root) and "`mimi/decisions.md` — contains: DEC-1 — Production writes use --upsert, never --replace\n" in read(root / MAP)
        assert not index(root) and check(root) == [], check(root)
        (root / DECISIONS).write_text("# Decisions\n", encoding="utf-8")
        assert index(root) and "`mimi/decisions.md` — empty\n" in read(root / MAP)
        ext = root / "mimi/memory/external.md"
        ext.write_text(read(ext) + "\n## stripe sends duplicate webhooks\n", encoding="utf-8")
        assert check(root) == [f"{MAP}: index lines are stale, run index"], check(root)
        assert index(root) and "— contains: stripe sends duplicate webhooks" in read(root / MAP)
        assert "- Old note → `memory/external.md`\n" in read(root / "CLAUDE.md")
        assert not index(root)
        (root / STATE).write_text("x\n" * 61, encoding="utf-8")
        assert check(root) == [f"{STATE}: 61 lines, cap 60"], check(root)
        (root / STATE).write_text("<<<<<<< HEAD\nx\n", encoding="utf-8")
        assert check(root) == [f"{STATE}: contains git conflict markers"], check(root)
        (root / STATE).write_text("# State\n## Last session\nBranch: main\nStopped at: done\n\nLast updated: 2026-10-05\n", encoding="utf-8")
        assert check(root) == [f"{STATE}: Last session handoff lacks Uncommitted:, Tried, failed:, Resume with:; rewrite it with mimi-close"], check(root)
        (root / STATE).write_text("# State\nGoal: x\n", encoding="utf-8")
        (root / "CLAUDE.md").write_text("# Mine\n", encoding="utf-8")
        assert check(root) == [f"CLAUDE.md: does not import {MAP}, so memory never loads; run init (init --local keeps the import out of git)"], check(root)
        init(root)
        (root / "AGENTS.md").write_text("# Agents\n", encoding="utf-8")
        assert check(root) == [f"AGENTS.md: does not import {MAP}, so memory never loads; run init (init --local keeps the import out of git)"], check(root)
        assert init(root) == [f"added the {MAP} import to AGENTS.md"] and check(root) == [], check(root)
        with tempfile.TemporaryDirectory() as fresh:
            new = Path(fresh)
            assert init(new)[-2:] == [f"added the {MAP} import to CLAUDE.md", f"added the {MAP} import to AGENTS.md"], init(new)
            assert read(new / "CLAUDE.md") == POINTER == read(new / "AGENTS.md") and check(new) == [], check(new)
        doc = f"{SKIP}\n# Product\n" + "x" * 20_000 + "\n"
        (root / "AGENTS.md").write_text(doc, encoding="utf-8")
        assert check(root) == [] and init(root) == [] and read(root / "AGENTS.md") == doc, check(root)
        (root / "CLAUDE.md").unlink()
        assert init(root) == [f"added the {MAP} import to CLAUDE.md"] and read(root / "AGENTS.md") == doc, init(root)
        saved_env = os.environ.get("CLAUDE_CONFIG_DIR")
        os.environ["CLAUDE_CONFIG_DIR"] = str(root / "cfg")
        try:
            tdir = transcript_dir(root)
            tdir.mkdir(parents=True)
            usage = {"input_tokens": 10, "cache_read_input_tokens": 90, "output_tokens": 5}
            grep = {"type": "tool_use", "id": "t1", "name": "Grep", "input": {}}
            init_cmd = {"type": "tool_use", "id": "t2", "name": "Bash", "input": {"command": "python memlayer.py init ."}}
            a = [
                {"type": "user", "timestamp": "2026-01-01T00:00:00Z", "message": {"content": "fix the bug"}},
                {"type": "assistant", "message": {"id": "m1", "usage": usage, "content": [grep]}},
                {"type": "assistant", "message": {"id": "m1", "usage": usage, "content": [init_cmd]}},
                {"type": "assistant", "message": {"id": "m3", "content": [{"type": "tool_use", "id": "t4", "name": "Skill", "input": {"skill": "mimi-close"}}]}},
            ]
            read_mem = {"type": "tool_use", "id": "t3", "name": "Read", "input": {"file_path": str(root / "mimi/memory/external.md")}}
            b = [
                {"type": "assistant", "message": {"id": "m2", "usage": usage, "content": [read_mem]}},
                {"type": "user", "timestamp": "2026-01-02T00:00:00Z", "message": {"content": "<command-name>/mimi-close</command-name>"}},
                {"type": "user", "message": {"content": "<local-command-stdout>x</local-command-stdout>"}},
                {"type": "user", "message": {"content": [{"type": "tool_result", "content": "..."}]}},
                {"type": "user", "isSidechain": True, "message": {"content": "subagent prompt"}},
            ]
            for name, events in (("a", a), ("b", b)):
                (tdir / f"{name}.jsonl").write_text("\n".join(map(json.dumps, events)) + "\nnot json\n", encoding="utf-8")
            first, second = sessions(root)
            assert (first["input"], first["output"], first["tools"], first["searches"], first["init"], first["prompts"]) == (100, 5, 3, 1, True, 1), first
            assert first["closes"] == 1, first
            assert (second["prompts"], second["closes"], dict(second["reads"])) == (1, 1, {"mimi/memory/external.md": 1}), second
            assert adopted(root, [first, second]) == first["start"]
            report = stats(root)
            assert "mimi/memory/external.md             read 1x" in report and "2 /mimi-close runs" in report, report
            assert read(save_stats(root, report)).startswith("mimi stats for")
        finally:
            if saved_env is None:
                os.environ.pop("CLAUDE_CONFIG_DIR")
            else:
                os.environ["CLAUDE_CONFIG_DIR"] = saved_env
    print("SELFTEST_OK")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    usage = "usage: memlayer.py plan [dir] | init [--local] [dir ...] | profile | index [dir] | check [dir] | stats [dir] | selftest"
    if len(sys.argv) < 2 or sys.argv[1] not in ("plan", "init", "profile", "index", "check", "stats", "selftest"):
        print(usage)
        return 2
    if sys.argv[1] == "selftest":
        selftest()
        return 0
    if sys.argv[1] == "profile":
        print("\n".join(profile()) or "profile already set up, nothing to do")
        return 0
    local = sys.argv[1] == "init" and "--local" in sys.argv
    args = [a for a in sys.argv[2:] if not (local and a == "--local")]
    roots = [Path(a).resolve() for a in (args or ["."])]
    for root in roots:
        if not root.is_dir():
            print(f"error: {root} is not a directory")
            return 2
    root = roots[0]
    try:
        if sys.argv[1] == "plan":
            print_plan(root)
            return 0
        script_path()
        if sys.argv[1] == "init":
            for folder in roots:
                if len(roots) > 1:
                    print(f"== {folder} ==")
                print("\n".join(init(folder, local)) or "already initialised, nothing to do")
            if len(roots) > 1:
                for folder in roots:
                    index(folder)
            return 0
        if sys.argv[1] == "index":
            result = index(root)
            if result is None:
                print(f"no {MAP}, run init first")
                return 1
            print("index lines updated" if result else "index already current")
            return 0
        if sys.argv[1] == "stats":
            report = stats(root)
            print(report)
            if (root / MAP).exists():
                print(f"\nsaved to {save_stats(root, report).relative_to(root).as_posix()}")
            return 0
        problems = check(root)
    except (OSError, UnicodeDecodeError) as e:
        print(f"error: {e}")
        return 1
    print("\n".join(problems) or "memory layer clean")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
