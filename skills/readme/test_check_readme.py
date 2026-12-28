"""python test_check_readme.py"""
import tempfile
from pathlib import Path

from check_readme import problems

with tempfile.TemporaryDirectory() as d:
    root = Path(d)
    (root / "b.png").write_text("x")
    good = '<img src="b.png" alt="Demo">\n\n# Demo\n\nCounts things. See [install](#install).\n\n## Install\n\n```\npip install demo  # powerful \u2014\n```\n'
    assert problems(root, good, online=False) == []
    bad = problems(root, "# X\n\nA seamless tool \u2014 for you \U0001F680. [a](gone.md) [b](#no) TODO\n", online=False)
    for part in ("no banner", "no install", "no command", "seamless", "em dash", "emoji", "gone.md", "#no", "leftover"):
        assert any(part in p for p in bad), part
print("ok")
