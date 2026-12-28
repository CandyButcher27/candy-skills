"""corrections.py [--days 7] [--project name] [--max 40]: messages in which the user corrected an agent, from the local Claude Code logs.

Sends nothing. The output is private: it holds the user's own words."""
import argparse
import json
import re
import sys
import time
from pathlib import Path

SIGNS = re.compile(
    r"not what i (meant|wanted|asked|said)|i (meant|wanted you to|asked (you )?(for|to)|said|told you)\b|"
    r"^(no+|nope|wrong)\b(?! need| problem| worries)|\bno wait\b|why (did|are|would) (you|u)\b|(you|u) (forgot|missed|ignored|didn'?t|did not|should(n'?t| not)? have)\b|"
    r"(don'?t|dont|do not|never|stop) (do|use|add|ask|run|push|touch|change|make|write|delete)\b|\bagain\b.*\b(wrong|broken|same)\b|"
    r"still (not|doesn'?t|broken|wrong|failing)|(that'?s|this is|thats) (wrong|not right|not it)|\binstead of\b|\b(undo|revert) (that|this|it)\b", re.I)
SKIP = ("<", "[Request interrupted", "Caveat:", "This session is being continued", "Base directory for this skill")


def text_of(content):
    if isinstance(content, str):
        return content
    return "\n".join(p.get("text", "") for p in content or [] if isinstance(p, dict) and p.get("type") == "text")


def corrections(root, days, project=""):
    since, seen = time.time() - days * 86400, set()
    for log in Path(root).glob("*/*.jsonl"):
        if log.stat().st_mtime < since or "AppData-Local-Temp" in log.parent.name:
            continue
        before = ""
        for line in log.open(encoding="utf-8", errors="replace"):
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if not isinstance(row, dict) or row.get("isSidechain") or row.get("isMeta"):
                continue
            message = row.get("message")
            text = text_of(message.get("content")).strip() if isinstance(message, dict) else ""
            if row.get("type") == "assistant":
                before = text or before
            elif row.get("type") == "user" and text and not text.startswith(SKIP) and row.get("origin", {}).get("kind", "human") == "human":
                stamp, where = row.get("timestamp", ""), Path(row.get("cwd", "?")).name
                fresh = stamp >= time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(since))
                # Long texts are briefs or pastes: a correction is short, or opens the message.
                if fresh and before and project.lower() in where.lower() and SIGNS.search(text[:300]) and (stamp, text) not in seen:
                    seen.add((stamp, text))
                    yield {"when": stamp[:16], "project": where, "session": log.stem, "agent said": " ".join(before.split())[-200:], "user said": " ".join(text.split())[:400]}


if __name__ == "__main__":
    ask = argparse.ArgumentParser(description=__doc__)
    ask.add_argument("--days", type=float, default=7)
    ask.add_argument("--project", default="")
    ask.add_argument("--max", type=int, default=40)
    ask.add_argument("--root", default=Path.home() / ".claude/projects")
    ask = ask.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    found = sorted(corrections(ask.root, ask.days, ask.project), key=lambda c: c["when"], reverse=True)
    for c in found[:ask.max]:
        print(f"{c['when']}  {c['project']}  {c['session']}\n  agent: ...{c['agent said']}\n  user:  {c['user said']}\n")
    print(f"{len(found)} possible corrections in {ask.days:g} days" + (f", newest {ask.max} shown" if len(found) > ask.max else ""))
