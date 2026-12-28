"""Give one repository its automatic security checks.

add.py <repo>             write .github/workflows/security.yml and look for old leaks
add.py <repo> --alerts    also switch on Dependabot alerts and fixes on GitHub (changes the repository's settings)
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(*cmd, cwd=None):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def write(repo):
    folder = repo / ".github" / "workflows"
    target, wanted = folder / "security.yml", (HERE / "security.yml").read_text(encoding="utf-8")
    if target.exists():
        same = target.read_text(encoding="utf-8").replace("\r\n", "\n") == wanted
        return "already there and current" if same else "KEPT: .github/workflows/security.yml exists and is different. Compare the two and ask before replacing it."
    twins = [f.name for f in folder.glob("*.y*ml") if any(w in f.read_text(encoding="utf-8", errors="replace") for w in ("gitleaks", "semgrep"))]
    folder.mkdir(parents=True, exist_ok=True)
    target.write_text(wanted, encoding="utf-8", newline="\n")
    return "written: .github/workflows/security.yml" + (f". These already scan too, so one may be double: {', '.join(twins)}" if twins else "")


def old_leaks(repo):
    if not shutil.which("gitleaks"):
        return "history not checked here (gitleaks is not installed). The first run by hand on GitHub does it."
    r = run("gitleaks", "git", "--redact", "--no-banner", "--verbose", str(repo))
    return "no leaked keys in the history" if r.returncode == 0 else "OLD LEAKS, or gitleaks failed:\n" + (r.stdout + r.stderr).strip()[-3000:]


def alerts(repo):
    name = run("gh", "repo", "view", "--json", "nameWithOwner", "--jq", ".nameWithOwner", cwd=repo)
    if name.returncode:
        return "Dependabot not switched on: " + name.stderr.strip()
    out = []
    for what in ("vulnerability-alerts", "automated-security-fixes"):
        r = run("gh", "api", "-X", "PUT", f"repos/{name.stdout.strip()}/{what}")
        out.append(f"{what}: {'on' if r.returncode == 0 else 'FAILED ' + r.stderr.strip()}")
    return "Dependabot, " + ", ".join(out)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("repo", type=Path)
    p.add_argument("--alerts", action="store_true")
    a = p.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    repo = a.repo.resolve()
    if not (repo / ".git").exists():
        sys.exit(f"not the top folder of a git repository: {repo}")
    print("- " + write(repo))
    print("- " + old_leaks(repo))
    if a.alerts:
        print("- " + alerts(repo))


if __name__ == "__main__":
    main()
