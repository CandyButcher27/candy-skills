"""Finds a bash that can run the scripts. On Windows, plain `bash` is often WSL, which sees neither the same paths nor the same HOME."""
import os
import shutil
import subprocess
import sys
from pathlib import Path


def find_bash():
    git = shutil.which("git")
    roots = [p for p in Path(git).resolve().parents] if os.name == "nt" and git else []
    found = next((str(r / "bin/bash.exe") for r in roots if (r / "bin/bash.exe").is_file()), None) or shutil.which("bash")
    if not found:
        sys.exit("cannot test here: no bash found")
    r = subprocess.run([found, "-c", "echo ok"], capture_output=True, text=True, errors="replace")
    if r.stdout.strip() != "ok":
        sys.exit(f"cannot test here: {found} does not start, run this outside the sandbox\n{(r.stderr or r.stdout)[:300]}")
    return found
