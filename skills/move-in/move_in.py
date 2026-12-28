"""Look at an existing Claude Code setup, back it up, retire parts of it, and put it back.

move_in.py look [--days 30]        what is there and what of it is used; changes nothing
move_in.py backup                  copy the setup to backups/before-candy-skills-<time>
move_in.py retire skills/a agents/b.md ...   move parts to skills/.trash; needs a backup first
move_in.py restore <backup>        put back every file and part of the backup; deletes nothing
"""
import argparse
import json
import os
import re
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tune-up"))
from audit import CLAUDE, dead_paths, front, installed, tokens, used

PARTS = ["CLAUDE.md", "settings.json", "settings.local.json", "keybindings.json", "skills", "agents", "commands", "hooks", "rules", "output-styles"]
MOVABLE = {"skills", "agents", "commands", "hooks", "rules", "output-styles"}
BACKUPS = CLAUDE / "backups"
TRASH = CLAUDE / "skills" / ".trash"
OTHERS = ["~/.codex/AGENTS.md", "~/.codex/config.toml", "~/.agents/skills", "~/.gemini/GEMINI.md", "~/.cursor/rules", "~/.config/opencode/AGENTS.md"]


def stamp():
    return time.strftime("%Y-%m-%d-%H%M%S")


def look(days):
    skills, settings = installed()
    count, agents, servers = used(days)
    sessions = sum(1 for _ in (CLAUDE / "projects").rglob("*.jsonl")) if (CLAUDE / "projects").exists() else 0
    print(f"Setup in {CLAUDE}, {sessions} session logs. Uses are from the last {days} days.")
    rules = CLAUDE / "CLAUDE.md"
    text = rules.read_text(encoding="utf-8", errors="replace") if rules.exists() else ""
    print(f"\n## Global rules: CLAUDE.md, about {tokens(text)} tokens")
    for line in re.findall(r"^(?:#+ .+|@\S+)", text, re.M):
        print("-", line)
    for p in dead_paths(text):
        print(f"- names {p}, which does not exist")
    print("\n## Skills")
    for s in sorted(skills, key=lambda s: -count[s["name"]]):
        if s["name"].startswith("candy-skills:"):
            continue
        n = count[s["name"]] + (count[s["name"].split(":")[-1]] if ":" in s["name"] else 0)
        print(f"- {s['name']}: {n} uses. {' '.join(s['description'].split())[:200]}")
    for kind in ("agents", "commands"):
        print(f"\n## {kind.capitalize()}")
        for f in sorted((CLAUDE / kind).rglob("*.md")):
            fields, body = front(f)
            n = agents[f.stem] if kind == "agents" else count[f.stem]
            print(f"- {f.relative_to(CLAUDE).as_posix()}: {n} uses. {' '.join((fields.get('description') or body).split())[:160]}")
    print("\n## Hooks")
    for event, groups in settings.get("hooks", {}).items():
        for g in groups:
            for h in g.get("hooks", []):
                print(f"- {event}{' on ' + g['matcher'] if g.get('matcher') else ''}: {hide(h.get('command') or h.get('type', ''))[:160]}")
    print("\n## Plugins switched on")
    for name, on in settings.get("enabledPlugins", {}).items():
        if on and not name.startswith("candy-skills@"):
            print("-", name)
    print("\n## Connectors (names only)")
    main = Path.home() / ".claude.json"
    config = json.loads(main.read_text(encoding="utf-8")) if main.exists() else {}
    for name in config.get("mcpServers", {}):
        key = re.sub(r"\W+", "_", name).lower()
        print(f"- {name}: {sum(v for k, v in servers.items() if key in k.lower())} calls")
    print("\n## Other settings")
    known = {"hooks", "enabledPlugins", "extraKnownMarketplaces", "env"}
    print("- settings.json also sets: " + (", ".join(k for k in settings if k not in known) or "nothing"))
    print(f"- {len(settings.get('env', {}))} environment variables, values not shown")
    for p in PARTS[7:] + ["statusline.js", "statusline.sh"]:
        if (CLAUDE / p).exists():
            print(f"- {p} exists")
    for p in OTHERS:
        if Path(p).expanduser().exists():
            print(f"- other tool: {p}")


def hide(command):
    return re.sub(r"(?i)((?:key|token|secret|password)\w*[=:\s]+)\S+", r"\1<hidden>", command)


def backup(label="before-candy-skills"):
    target = BACKUPS / f"{label}-{stamp()}"
    target.mkdir(parents=True)
    there = [p for p in PARTS if (CLAUDE / p).exists()]
    for p in there:
        source = CLAUDE / p
        if source.is_dir():
            shutil.copytree(source, target / p, ignore=shutil.ignore_patterns(".trash", "node_modules", ".venv", "__pycache__"))
        else:
            shutil.copy2(source, target / p)
    (target / "manifest.json").write_text(json.dumps({"had": there}), encoding="utf-8")
    print(f"backup: {target} ({', '.join(there) or 'nothing was there'})")
    return target


def retire(names):
    if not any(BACKUPS.glob("before-candy-skills-*/manifest.json")):
        sys.exit("no backup yet: run backup first")
    trash = TRASH / f"move-in-{stamp()}"
    home = Path(os.path.abspath(CLAUDE))
    paths = []
    for name in names:
        p = Path(os.path.abspath(CLAUDE / name))
        inside = p.is_relative_to(home) and p.relative_to(home).parts
        if not inside or len(inside) < 2 or inside[0] not in MOVABLE or ".trash" in inside or not p.exists():
            sys.exit(f"nothing moved. Not a part that can be retired: {name}")
        paths.append((p, trash.joinpath(*inside)))
    for p, to in paths:
        to.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(p, to)
        print(f"moved {p.relative_to(home).as_posix()} to {to}")


def restore(folder):
    source = Path(folder).expanduser()
    if not (source / "manifest.json").exists():
        sys.exit(f"not a backup made by this script: {source}")
    had = json.loads((source / "manifest.json").read_text(encoding="utf-8"))["had"]
    backup("before-going-back")
    back = []
    for p in had:
        if (source / p).is_file():
            shutil.copy2(source / p, CLAUDE / p)
            back.append(p)
            continue
        for child in (source / p).iterdir():
            to = CLAUDE / p / child.name
            if to.exists():
                continue
            to.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(child, to) if child.is_dir() else shutil.copy2(child, to)
            back.append(f"{p}/{child.name}")
    print(f"put back: {', '.join(back)}\nNow run: claude plugin disable candy-skills@candy-skills")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="what", required=True)
    sub.add_parser("look").add_argument("--days", type=int, default=30)
    sub.add_parser("backup")
    sub.add_parser("retire").add_argument("names", nargs="+")
    sub.add_parser("restore").add_argument("folder")
    a = p.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    if a.what == "look":
        look(a.days)
    elif a.what == "backup":
        backup()
    elif a.what == "retire":
        retire(a.names)
    else:
        restore(a.folder)


if __name__ == "__main__":
    main()
