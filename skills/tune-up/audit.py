"""What the agent setup costs, what of it is used, what is old, and what points nowhere.

audit.py setup [--days 30] [--offline]
audit.py repo <path>
Reads files and local logs, asks GitHub for the newest commit of each source, changes nothing.
"""
import argparse
import collections
import json
import os
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

CLAUDE = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
PLUGIN = Path(__file__).resolve().parents[2]
CODE = {".py", ".js", ".mjs", ".ts", ".tsx", ".jsx", ".go", ".rs", ".java", ".c", ".cpp", ".cs", ".rb", ".php", ".swift", ".kt", ".sh", ".ps1"}
SKIP = re.compile(r"(^|/)(node_modules|vendor|dist|build|\.venv)/|\.min\.|(^|/)migrations/")
tokens = lambda text: len(text) // 4


def front(path):
    text = path.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
    head = re.match(r"---\n(.*?)\n---\n?", text, re.S)
    fields = dict(re.findall(r"^([\w-]+):\s*(.*(?:\n[ \t]+.*)*)", head[1], re.M)) if head else {}
    return fields, text[head.end():] if head else text


def installed():
    """Every skill that Claude Code can load: name, folder, description, whether it loads by itself."""
    places = [("", CLAUDE / "skills")]
    settings = json.loads((CLAUDE / "settings.json").read_text(encoding="utf-8")) if (CLAUDE / "settings.json").exists() else {}
    on = {k for k, v in settings.get("enabledPlugins", {}).items() if v}
    listed = CLAUDE / "plugins/installed_plugins.json"
    for name, entries in (json.loads(listed.read_text(encoding="utf-8"))["plugins"] if listed.exists() else {}).items():
        if name in on:
            places.append((name.split("@")[0] + ":", Path(entries[0]["installPath"]) / "skills"))
    out = []
    for prefix, folder in places:
        for f in sorted(folder.glob("*/SKILL.md")):
            fields, body = front(f)
            out.append({"name": prefix + f.parent.name, "file": f, "description": fields.get("description", ""), "auto": fields.get("disable-model-invocation", "") != "true", "body": body})
    return out, settings


def used(days):
    skills, agents, servers = collections.Counter(), collections.Counter(), collections.Counter()
    since = time.time() - days * 86400
    for f in (CLAUDE / "projects").rglob("*.jsonl"):
        if f.stat().st_mtime < since:
            continue
        with open(f, encoding="utf-8", errors="replace") as lines:
            for line in lines:
                if '"tool_use"' in line and '"assistant"' in line:
                    try:
                        content = json.loads(line)["message"]["content"]
                    except (ValueError, KeyError, TypeError):
                        continue
                    for c in content if isinstance(content, list) else []:
                        if c.get("type") == "tool_use":
                            name, i = c["name"], c.get("input") or {}
                            if name == "Skill":
                                skills[str(i.get("skill"))] += 1
                            elif name == "Agent":
                                agents[str(i.get("subagent_type") or "general-purpose")] += 1
                            elif name.startswith("mcp__"):
                                servers[name.split("__")[1]] += 1
                elif "<command-name>" in line:
                    for name in set(re.findall(r"<command-name>/?([\w:-]+)", line)):
                        skills[name] += 1
    return skills, agents, servers


def newest(source):
    r = subprocess.run(["gh", "api", f"repos/{source['repo']}/commits?path={source['path']}&per_page=1", "--jq", '.[0].sha + " " + .[0].commit.committer.date'], capture_output=True, text=True)
    return r.stdout.split() if r.returncode == 0 else None


def dead_paths(text):
    found = re.findall(r"~/[\w./-]+\.(?:md|py|sh|ps1|js|mjs|cjs|json|exe)\b", text)
    return sorted({p for p in found if not Path(p).expanduser().exists()})


def setup(days, offline):
    skills, settings = installed()
    count, agents, servers = used(days)
    uses = lambda s: count[s["name"]] + (count[s["name"].split(":")[-1]] if ":" in s["name"] else 0)
    print("## Loads into every session")
    parts = {f"{(CLAUDE / 'CLAUDE.md')}": (CLAUDE / "CLAUDE.md").read_text(encoding="utf-8") if (CLAUDE / "CLAUDE.md").exists() else ""}
    for ref in re.findall(r"^@(~/\S+|\S+\.md)", next(iter(parts.values())), re.M):
        p = Path(ref).expanduser() if ref.startswith("~") else CLAUDE / ref
        parts[ref] = p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""
        if not p.exists():
            print(f"- MISSING import {ref}")
    for name, text in parts.items():
        print(f"- {name}: about {tokens(text)} tokens" + (", EMPTY" if not text.strip() else ""))
        for p in dead_paths(text):
            print(f"  - names {p}, which does not exist")
    auto = [s for s in skills if s["auto"]]
    print(f"- descriptions of {len(auto)} skills: about {sum(tokens(s['description']) for s in auto)} tokens")

    print(f"\n## Skills ({days} days: uses, tokens each session, tokens when it runs)")
    for s in sorted(skills, key=lambda s: (uses(s), -len(s["description"]))):
        notes = []
        if not uses(s) and s["auto"]:
            notes.append("never used")
        if tokens(s["body"]) > 5000:
            notes.append("long body")
        twins = [t["name"] for t in skills if t is not s and t["name"].split(":")[-1] == s["name"].split(":")[-1]]
        if twins:
            notes.append("same name as " + ", ".join(twins))
        notes += [f"names {p}, which does not exist" for p in dead_paths(s["body"])]
        print(f"- {s['name']}: {uses(s)}, {tokens(s['description']) if s['auto'] else 0}, {tokens(s['body'])}" + (f" | {'; '.join(notes)}" if notes else ""))

    print("\n## Own agents")
    for f in sorted((CLAUDE / "agents").glob("*.md")):
        n = sum(v for k, v in agents.items() if k.split(":")[-1] == f.stem)
        print(f"- {f.stem}: {n} uses" + "".join(f" | names {p}, which does not exist" for p in dead_paths(f.read_text(encoding='utf-8', errors='replace'))))

    print("\n## Connectors (MCP servers)")
    main = Path.home() / ".claude.json"
    config = json.loads(main.read_text(encoding="utf-8")) if main.exists() else {}
    calls = lambda n: sum(v for k, v in servers.items() if re.sub(r"\W+", "_", n).lower() in k.lower())
    for name in [*config.get("mcpServers", {}), *config.get("claudeAiMcpEverConnected", [])]:
        print(f"- {name}: {calls(name)} calls" + (" (its calls may be listed below under an id)" if name.startswith("claude.ai") and not calls(name) else ""))
    print("- by server in the logs: " + ", ".join(f"{k} {v}" for k, v in servers.most_common(15)))

    print("\n## Hooks")
    for event, groups in settings.get("hooks", {}).items():
        for h in (h for g in groups for h in g.get("hooks", [])):
            files = [a or b for a, b in re.findall(r'"([A-Za-z]:[^"]+|/[^"]+)"|(\S+\.(?:py|js|sh|ps1))', h.get("command", ""))]
            gone = [f for f in files if not Path(os.path.expandvars(f)).expanduser().exists()]
            print(f"- {event}: {h.get('command', '')[:110]}" + (f" | MISSING {', '.join(gone)}" if gone else ""))

    print("\n## Sources of this plugin")
    listed = json.loads((PLUGIN / "sources.json").read_text(encoding="utf-8"))["sources"]
    if offline or not shutil.which("gh"):
        print("- not checked (needs gh and the network)")
    else:
        with ThreadPoolExecutor(8) as pool:
            for s, now in zip(listed, pool.map(newest, listed)):
                state = "not reachable" if not now else "current" if now[0].startswith(s["sha"]) else f"CHANGED {now[1][:10]}, https://github.com/{s['repo']}/compare/{s['sha']}...{now[0][:12]}"
                print(f"- {s['repo']}/{s['path']} ({s['used_in']}): {state}")


def repo(path):
    root = Path(path).resolve()
    r = subprocess.run(["git", "-C", str(root), "ls-files"], capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        sys.exit(f"not a git repository: {root}")
    files = r.stdout.splitlines()
    code = [f for f in files if Path(f).suffix in CODE and not SKIP.search(f) and (root / f).is_file()]
    lines, comments, dead = {}, {}, []
    for f in code:
        text = (root / f).read_text(encoding="utf-8", errors="replace").splitlines()
        mark = "#" if Path(f).suffix in {".py", ".sh", ".rb", ".ps1"} else "//"
        lines[f] = len(text)
        comments[f] = sum(t.strip().startswith(mark) and not t.startswith("#!") for t in text)
        dead += [f"{f}:{n}" for n, t in enumerate(text, 1) if re.match(rf"\s*{mark}\s*(import |def |return |const |let |if \(|for \()", t)]
    print(f"{root.name}: {len(code)} code files, {sum(lines.values())} lines, {sum(comments.values())} comment lines")
    long = sorted((f for f in code if lines[f] > 800), key=lambda f: -lines[f])
    show = lambda title, items: print(f"- {title}: " + (", ".join(items[:8]) + (f" and {len(items) - 8} more" if len(items) > 8 else "") if items else "none"))
    show("files over 800 lines", [f"{f} ({lines[f]})" for f in long])
    show("most comments", [f"{f} ({comments[f]})" for f in sorted(code, key=lambda f: -comments[f]) if comments[f] >= 15])
    show("code that is commented out", dead)
    show("same file name in several folders", [f"{n} ({c})" for n, c in collections.Counter(Path(f).name for f in code).most_common() if c > 2 and n not in {"__init__.py", "index.ts", "index.js", "index.tsx", "page.tsx", "layout.tsx", "route.ts"}])
    show("vague names", [f for f in code if re.search(r"(^|/)(utils?|helpers?|misc|common|stuff|temp|new|old|final|copy)\d*\.\w+$", f, re.I)])
    has = lambda pattern: any(re.search(pattern, f) for f in files)
    everything = "\n".join((root / f).read_text(encoding="utf-8", errors="replace") for f in files if re.search(r"(^|/)(package\.json|pyproject\.toml|Makefile|justfile|\.pre-commit-config\.yaml)$|^\.github/workflows/", f) and (root / f).is_file())
    for title, ok in (("tests", has(r"(^|/)(tests?/|test_)|\.(test|spec)\.|_test\.")), ("linter", bool(re.search(r"ruff|eslint|biome|flake8|clippy|golangci", everything))), ("type check", bool(re.search(r"mypy|pyright|tsc|\bty\b", everything)) or has(r"\.(go|rs|java|cs)$")),
                      ("CI", has(r"^\.github/workflows/|^\.gitlab-ci")), ("way to use the real app", has(r"\.claude/skills/verify-|playwright|cypress")), ("CLAUDE.md", (root / "CLAUDE.md").exists() or (root / "AGENTS.md").exists())):
        print(f"- {title}: {'yes' if ok else 'MISSING'}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="what", required=True)
    s = sub.add_parser("setup")
    s.add_argument("--days", type=int, default=30)
    s.add_argument("--offline", action="store_true")
    sub.add_parser("repo").add_argument("path")
    a = p.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    setup(a.days, a.offline) if a.what == "setup" else repo(a.path)


if __name__ == "__main__":
    main()
