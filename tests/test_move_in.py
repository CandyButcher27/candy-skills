"""python tests/test_move_in.py: a made-up old setup goes through look, backup, retire and restore."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/move-in/move_in.py"

with tempfile.TemporaryDirectory() as folder:
    home = Path(folder)
    claude = home / ".claude"
    files = {
        "CLAUDE.md": "# My rules\nAlways answer in Hindi.\n",
        "settings.json": json.dumps({"env": {"MY_KEY": "sk-secret-1"}, "hooks": {"Stop": [{"hooks": [{"type": "command", "command": "notify --token=sk-secret-2"}]}]}}),
        "skills/old-test/SKILL.md": "---\nname: old-test\ndescription: Runs my tests\n---\nbody\n",
        "skills/taxes/SKILL.md": "---\nname: taxes\ndescription: Files my taxes\n---\nbody\n",
        "agents/reviewer.md": "---\nname: reviewer\ndescription: Reviews code\n---\nbody\n",
        "commands/ship.md": "Ship it\n",
        "projects/p/a.jsonl": json.dumps({"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Skill", "input": {"skill": "old-test"}}]}}) + "\n",
    }
    for name, text in files.items():
        (claude / name).parent.mkdir(parents=True, exist_ok=True)
        (claude / name).write_text(text, encoding="utf-8")
    env = {**os.environ, "CLAUDE_CONFIG_DIR": str(claude), "HOME": folder, "USERPROFILE": folder, "PYTHONDONTWRITEBYTECODE": "1"}

    def run(*args):
        r = subprocess.run([sys.executable, str(SCRIPT), *args], env=env, capture_output=True, text=True, encoding="utf-8")
        return r.returncode, r.stdout + r.stderr

    def state():
        return {f.relative_to(claude).as_posix(): f.read_text(encoding="utf-8") for f in claude.rglob("*") if f.is_file() and not {"backups", ".trash"} & set(f.parts)}

    before = state()
    code, out = run("look")
    assert code == 0 and "old-test: 1 uses" in out and "taxes: 0 uses" in out and "reviewer.md" in out and "ship.md" in out, out
    assert "sk-secret" not in out, "look printed a key"
    assert state() == before, "look changed something"
    assert run("retire", "skills/old-test")[0] == 1, "retire ran without a backup"
    code, out = run("backup")
    assert code == 0, out
    kept = next((claude / "backups").iterdir())
    for wrong in ("../outside", "skills", "settings.json", "skills/none", "projects/p", "skills/../../x"):
        assert run("retire", "skills/taxes", wrong)[0] == 1 and state() == before, wrong
    code, out = run("retire", "skills/old-test", "agents/reviewer.md")
    assert code == 0 and not (claude / "skills/old-test").exists() and not (claude / "agents/reviewer.md").exists(), out
    (claude / "CLAUDE.md").write_text("new rules\n", encoding="utf-8")
    (claude / "skills/added-later").mkdir()
    (claude / "skills/added-later/SKILL.md").write_text("mine\n", encoding="utf-8")
    code, out = run("restore", str(kept))
    assert code == 0, out
    after = state()
    assert after.pop("skills/added-later/SKILL.md") == "mine\n", "restore removed something new"
    assert after == before, "restore did not bring everything back"
    assert any((b / "CLAUDE.md").read_text(encoding="utf-8") == "new rules\n" for b in (claude / "backups").iterdir()), "newer rules were lost"
    assert run("restore", folder)[0] == 1
print("ok")
