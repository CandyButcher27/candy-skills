"""python tests/test_plugin.py: every skill loads, and every path a skill names exists."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
bad = []
for f in [*ROOT.glob("skills/*/SKILL.md"), *ROOT.glob("agents/*.md")]:
    text = f.read_text(encoding="utf-8")
    where = f.relative_to(ROOT).as_posix()
    head = re.match(r"---\r?\n(.*?)\r?\n---", text, re.S)
    if not head or not re.search(r"^description: \S", head[1], re.M):
        bad.append(f"{where}: no description")
        continue
    name = re.search(r"^name: (\S+)", head[1], re.M)
    if not name or name[1] != (f.parent.name if f.name == "SKILL.md" else f.stem):
        bad.append(f"{where}: name does not match its folder or file")
    if re.search(r"~/\.claude/skills/(?!\.trash)|[A-Z]:[\\/]Users", text) and "mimi" not in where:
        bad.append(f"{where}: names a path that exists only on one machine")
for f in ROOT.glob("skills/*/*.md"):
    if f.parent.name in ("security-audit", "mimi"):
        continue
    text = re.sub(r"^```.*?^```", lambda m: m[0] if "SKILL_DIR" in m[0] else "", f.read_text(encoding="utf-8"), flags=re.S | re.M)
    named = re.findall(r"`(\.\./[\w./-]+)`", text) + [p.replace("${CLAUDE_SKILL_DIR}/", "") for p in re.findall(r"\$\{CLAUDE_SKILL_DIR\}/[\w./-]+", text)]
    bad += [f"{f.relative_to(ROOT).as_posix()}: names {p}, which does not exist" for p in named if not (f.parent / p).exists()]
for f in ROOT.glob("agents/*.md"):
    bad += [f"{f.name}: names {p}" for p in re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([\w./-]+)", f.read_text(encoding="utf-8")) if not (ROOT / p).exists()]
for f in (".claude-plugin/plugin.json", ".claude-plugin/marketplace.json", "sources.json"):
    json.loads((ROOT / f).read_text(encoding="utf-8"))
readme = (ROOT / "README.md").read_text(encoding="utf-8")
typed = {d.parent.name for d in ROOT.glob("skills/*/SKILL.md") if re.search(r"^disable-model-invocation: *true", d.read_text(encoding="utf-8").split("---")[1], re.M)}
listed = set(re.findall(r"`/([\w-]+)`", readme.split("start only when you type them:")[1].split("\n")[0]))
bad += [f"README.md: typed-only skills are {sorted(typed)}, the list says {sorted(listed)}"] if typed != listed else []
codex = {f.parents[1].name for f in ROOT.glob("skills/*/agents/openai.yaml") if "allow_implicit_invocation: false" in f.read_text(encoding="utf-8")}
bad += [f"agents/openai.yaml: Codex treats {sorted(codex)} as typed-only, Claude {sorted(typed)}"] if typed != codex else []
bad += [f"README.md: the skill {d.parent.name} is not in the list" for d in ROOT.glob("skills/*/SKILL.md") if f"| [`/{d.parent.name}`](skills/{d.parent.name}/SKILL.md) |" not in readme]
part = readme.split("## Workflows")[1].split("\n### ")[0]
guide = (ROOT / "docs/project-instructions.md").read_text(encoding="utf-8")
for d in ROOT.glob("skills/workflow-*/SKILL.md"):
    name = d.parent.name
    if name not in part:
        bad.append(f"README.md: {name} is not in the Workflows table")
    if name != "workflow-new" and (name not in guide or "../workflow-new/shared.md" not in d.read_text(encoding="utf-8")):
        bad.append(f"{name}: not in docs/project-instructions.md, or it does not name ../workflow-new/shared.md")
sys.exit("\n".join(bad) or print("ok"))
