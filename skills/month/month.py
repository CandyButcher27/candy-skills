"""One month of work with Claude Code, as numbers and as a private page.

month.py gather [--days 30]                    measure, store in ~/.candy-skills/month/, print a summary for the writer
month.py page <data.json> <notes.json> <out>   put the numbers and Claude's notes into page.html
Reads only local logs and sends nothing. The stored files hold project names and the user's own words: keep them private.
"""
import argparse
import collections
import html
import json
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "obs"), str(HERE.parent / "tune-up")]
import corrections as corrections_module  # noqa: E402
import obs  # noqa: E402

STORE = Path.home() / ".candy-skills/month"
LOGS = Path.home() / ".claude/projects"
TEMP = "Test runs in temporary folders"
WAIT = re.compile(r"\bsleep +\d|Start-Sleep|\bgh run watch|\buntil +[\[!a-z]")
LONG = 200_000
REFUSED = (
    ("Auto mode gave no verdict, the call had to be repeated", r"gave no verdict|not a judgement against"),
    ("Blocked by a permission or a safety check", r"requested permissions|permission for this|denied|not allowed|auto mode|requires approval"),
    ("You stopped it", r"user (doesn't want|rejected|declined|interrupted)|request interrupted"),
)
CAUSES = (
    ("A command ran into its time limit", r"exit code 124|timed out|timeout of|timeouterror"),
    ("File changed or was not read before the edit", r"has not been read|modified since|file has been (changed|modified|unexpectedly)"),
    ("The text to replace was not in the file", r"string to replace not found|found \d+ matches of the string|must be unique|occur exactly once"),
    ("A program or package was missing", r"command not found|modulenotfound|no module named|is not recognized|cannot find module"),
    ("A file or folder that does not exist", r"no such file|does not exist|enoent|cannot find (the )?(path|file)|filenotfound|not a directory|cannot open"),
    ("Quotes or special characters broke the command", r"unexpected eof|syntaxerror|unterminated|unicode(en|de)codeerror|charmap"),
    ("Output too large to read", r"exceeds (the )?maximum|too large|maximum allowed"),
    ("Network or outside service", r"econn|getaddrinfo|http (error )?[45]\d\d|status code [45]|rate.?limit|connection (was )?(reset|refused)|failed to fetch"),
    ("Tests or checks that failed", r"\b[1-9]\d* failed|assertionerror|tests? failed|error\[|short test summary"),
    ("Another error in a script", r"traceback|error:|exception"),
)


def project_of(cwd):
    p = cwd.replace("\\", "/").rstrip("/")
    if re.search(r"/(AppData/Local/Temp|tmp|var/folders)(/|$)", p, re.I):
        return TEMP
    return re.split(r"/\.(?:claude|git|worktrees)(?:/|$)", p)[0].rsplit("/", 1)[-1] or p


def cause_of(text):
    """Refusals open with their reason. A failed command prints its output first, so its reason is at the end."""
    ran = text.startswith("Exit code")
    if not ran and (hit := next((name for name, pattern in REFUSED if re.search(pattern, text[:300], re.I)), None)):
        return hit
    place = text[:40] + "\n" + text[-500:]
    return next((name for name, pattern in CAUSES if re.search(pattern, place, re.I)), "Ended with an error code, often only no match" if ran else "Another reason")


def words(content):
    return content if isinstance(content, str) else "\n".join(str(p.get("text", "")) for p in content or [] if isinstance(p, dict))


def scan(root, days, now=None):
    """Counts over the Claude Code logs. A row counts by its own time, so a long session is split at the border."""
    end = now or datetime.now(timezone.utc)
    start = (end - timedelta(days=days)).isoformat()[:19]
    slots, projects, models = collections.defaultdict(set), collections.defaultdict(collections.Counter), collections.Counter()
    skills, agents, causes, examples, sessions = collections.Counter(), collections.Counter(), collections.Counter(), collections.defaultdict(list), {}
    reads, waits = [], [0, 0.0]
    total, seen_messages, folders, names = collections.Counter(), set(), {}, {}
    for log in Path(root).rglob("*.jsonl"):
        if log.stat().st_mtime < (end - timedelta(days=days)).timestamp():
            continue
        calls = {}
        for line in log.open(encoding="utf-8", errors="replace"):
            if '"timestamp"' not in line:
                continue
            try:
                row = json.loads(line)
            except ValueError:
                continue
            stamp, kind = str(row.get("timestamp", ""))[:19], row.get("type")
            if stamp < start or stamp > end.isoformat()[:19] or kind not in ("assistant", "user", "system"):
                continue
            if kind == "system":
                total["compactions"] += row.get("subtype") == "compact_boundary"
                continue
            message = row.get("message") if isinstance(row.get("message"), dict) else {}
            content = message.get("content")
            project, session = project_of(row.get("cwd", "")), str(row.get("sessionId"))
            project = names.setdefault(project.lower(), project)
            real = project != TEMP
            folders.setdefault(project, row.get("cwd", ""))
            parts = [p for p in content if isinstance(p, dict)] if isinstance(content, list) else []
            if kind == "assistant":
                if row.get("isApiErrorMessage"):
                    text = words(content)
                    total["limit stops" if re.search(r"limit|resets", text, re.I) else "api errors"] += 1
                    continue
                local = datetime.fromisoformat(stamp + "+00:00").astimezone()
                slot = (local.date().isoformat(), local.hour * 12 + local.minute // 5)
                slots[slot[0]].add(slot[1])
                sessions.setdefault((project, session), set()).add(slot)
                if message.get("id") not in seen_messages:
                    seen_messages.add(message.get("id"))
                    use = message.get("usage") or {}
                    models[str(message.get("model"))] += use.get("output_tokens") or 0
                    projects[project]["output"] += use.get("output_tokens") or 0
                    read = sum(use.get(k) or 0 for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
                    projects[project]["read"] += read
                    if read and real and not row.get("isSidechain"):
                        reads.append(read)
                for p in parts:
                    if p.get("type") == "tool_use":
                        total["calls"] += real
                        projects[project]["calls"] += 1
                        given = p.get("input") if isinstance(p.get("input"), dict) else {}
                        calls[p.get("id")] = (p.get("name"), str(given.get("command") or given.get("file_path") or ""), stamp)
                        if p.get("name") == "Skill":
                            skills[str(given.get("skill"))] += 1
                        elif p.get("name") == "Agent":
                            agents[str(given.get("subagent_type") or "general-purpose")] += 1
            else:
                text = words(content)
                if "[Request interrupted" in text:
                    total["interruptions"] += real
                    projects[project]["interruptions"] += 1
                elif text.strip() and not parts_of(parts, "tool_result") and not row.get("isSidechain") and not row.get("isMeta") and not text.lstrip().startswith("<"):
                    total["messages"] += real
                    projects[project]["messages"] += 1
                for name in set(re.findall(r"<command-name>/?([\w:-]+)", text)):
                    skills[name] += 1
                for p in parts_of(parts, "tool_result"):
                    tool, what, asked = calls.get(p.get("tool_use_id"), ("?", "", stamp))
                    if real and tool in ("Bash", "PowerShell") and WAIT.search(what):
                        waits[0] += 1
                        waits[1] += (datetime.fromisoformat(stamp) - datetime.fromisoformat(asked)).total_seconds()
                    if p.get("is_error") and real:
                        said = words(p.get("content"))
                        cause = cause_of(said)
                        total["failed"] += 1
                        causes[cause] += 1
                        projects[project]["failed"] += 1
                        examples[cause].append({"project": project, "session": session, "tool": tool, "input": what[:160], "error": " ".join(said.split())[:240]})
    for (project, _), used in sessions.items():
        projects[project]["sessions"] += 1
        projects[project]["minutes"] += 5 * len(used)
    step = lambda items: items[:: max(1, len(items) // 6)][:6]
    reads.sort()
    context = {"median": reads[len(reads) // 2], "long calls": round(100 * sum(x > LONG for x in reads) / len(reads)), "long tokens": round(100 * sum(x for x in reads if x > LONG) / sum(reads))} if reads else None
    return {
        "context": context, "waits": {"commands": waits[0], "hours": round(waits[1] / 3600, 1)},
        "days": {d: 5 * len(s) for d, s in sorted(slots.items())}, "total": dict(total) | {"sessions": sum(p != TEMP for p, _ in sessions)},
        "projects": {k: dict(v) for k, v in sorted(projects.items(), key=lambda x: -x[1]["minutes"])}, "models": dict(models.most_common()),
        "skills": dict(skills.most_common()), "agents": dict(agents.most_common()), "causes": dict(causes.most_common()),
        "examples": {k: step(v) for k, v in examples.items()}, "folders": folders,
    }


def parts_of(parts, kind):
    return [p for p in parts if p.get("type") == kind]


def commits(folders, days):
    """What came out of it: commits in the last days, for each project folder that is a git repository."""
    out, roots = {}, set()
    git = lambda folder, *a: subprocess.run(["git", "-C", folder, *a], capture_output=True, text=True, encoding="utf-8", errors="replace")
    for name, folder in folders.items():
        if name == TEMP or not Path(folder).is_dir():
            continue
        root, me = git(folder, "rev-parse", "--show-toplevel").stdout.strip(), git(folder, "config", "user.email").stdout.strip()
        if not root or root in roots:
            continue
        roots.add(root)
        lines = git(root, "log", "--all", "--no-merges", f"--since={days} days ago", "--format=%s", *([f"--author={me}"] if me else [])).stdout.splitlines()
        if lines:
            out[name] = {"commits": len(lines), "fixes": sum(bool(re.match(r"(fix|revert)\b", s, re.I)) for s in lines)}
    return dict(sorted(out.items(), key=lambda x: -x[1]["commits"]))


def stored():
    return [json.loads(f.read_text(encoding="utf-8")) for f in sorted(STORE.glob("*-data.json"))]


def gather(days):
    now = datetime.now()
    measured = [m for m in obs.stored(days, "") if (now - datetime.fromisoformat(m["time"])).total_seconds() < 86400]
    if not measured:
        print("measuring the agents, this can take many minutes", file=sys.stderr)
        r = subprocess.run([sys.executable, str(HERE.parent / "obs/obs.py"), "report", "--days", str(days)], capture_output=True, text=True, encoding="utf-8")
        if r.returncode:
            print("no agent numbers: " + (r.stderr.strip() or "obs failed")[-300:], file=sys.stderr)
        measured = obs.stored(days, "") if r.returncode == 0 else []
    data = {"time": now.isoformat(timespec="minutes"), "length": days, **scan(LOGS, days)}
    data["measured"] = measured[-1] if measured else None
    data["findings"] = obs.findings(measured[-1], None) if measured else []
    data["commits"] = commits(data.pop("folders"), days)
    data["corrections"] = sorted(corrections_module.corrections(LOGS, days), key=lambda c: c["when"], reverse=True)
    old = [d for d in stored() if d["length"] == days and (now - datetime.fromisoformat(d["time"])).days >= days * 0.7]
    data["before"] = old[-1]["summary"] if old else None
    data["summary"] = summary(data)
    STORE.mkdir(parents=True, exist_ok=True)
    out = STORE / f"{now:%Y-%m-%d}-data.json"
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    notes = sorted(STORE.glob("*-notes.json"))
    show(data)
    print(f"\nstored: {out}\nlast notes: {notes[-1] if notes else 'none, this is the first report'}")


def summary(d):
    t, m = d["total"], d["measured"]
    s = {"hours": round(sum(d["days"].values()) / 60), "sessions": t["sessions"], "messages": t.get("messages", 0), "commits": sum(c["commits"] for c in d["commits"].values()),
         "failed calls": round(100 * t.get("failed", 0) / max(1, t.get("calls", 0)), 1), "corrections": len(d["corrections"]), "interruptions": t.get("interruptions", 0)}
    if d["context"]:
        s["median context"] = d["context"]["median"]
    s["hours of waiting commands"] = d["waits"]["hours"]
    if m:
        s["cost"] = round(sum(a["usd"] for a in m["agents"]))
        done, failed = sum(a["completed"] for a in m["agents"]), sum(a["failed"] for a in m["agents"])
        s["finished runs"] = round(100 * done / max(1, done + failed), 1)
    return s


def show(d):
    print(f"# {d['length']} days to {d['time']}\n" + "\n".join(f"- {k}: {v}" + (f" (last time {d['before'][k]})" if d["before"] and k in d["before"] else "") for k, v in d["summary"].items()))
    print("- also: " + ", ".join(f"{k} {v}" for k, v in d["total"].items()))
    print(f"- commands that only wait (sleep, polling): {d['waits']['commands']}, {d['waits']['hours']} h")
    if d["context"]:
        print(f"- context read for each model call: median {d['context']['median']:,} tokens; {d['context']['long calls']}% of calls read more than {LONG:,}, and these are {d['context']['long tokens']}% of all tokens read")
    print("\n## Projects\n" + "\n".join(f"- {k}: {v.get('minutes', 0) / 60:.1f} h, {v.get('messages', 0)} messages, {v.get('calls', 0)} calls, {v.get('failed', 0)} failed, {v.get('output', 0) / 1000:.0f}k output, commits {d['commits'].get(k, {}).get('commits', 0)}" for k, v in list(d["projects"].items())[:20]))
    print("\n## Why calls failed")
    for cause, n in d["causes"].items():
        print(f"- {cause}: {n}")
        for e in d["examples"][cause][:3]:
            print(f"    {e['project']} | {e['tool']} | {e['input'][:90]!r} -> {e['error'][:150]}")
    if d["measured"]:
        phases, agents = d["measured"]["phases"], d["measured"]["agents"]
        print("\n## Time\n- " + ", ".join(f"{k} {100 * v / max(1, sum(phases.values())):.0f}%" for k, v in sorted(phases.items(), key=lambda x: -x[1])))
        print("\n## Agents\n" + "\n".join(f"- {a['name']}: {a['runs']} runs, {a['failed']} failed, median {obs.span(a['seconds_median'])}, {a['usd']:.0f} USD" for a in sorted(agents, key=lambda a: -a["usd"])[:12]))
        print("\n## Limits crossed\n" + "\n".join(f"- {f}" for f in d["findings"]))
    print("\n## Skills used\n- " + ", ".join(f"{k} {v}" for k, v in list(d["skills"].items())[:30]))
    print(f"\n## Possible corrections: {len(d['corrections'])} (rough, read them)")
    for c in d["corrections"][:40]:
        print(f"- {c['when'][:10]} {c['project']}: {c['user said'][:220]}")


NOTES = {"headline": str, "summary": str, "good": list, "bottlenecks": list, "suggestions": list}


def page(data, notes, out):
    d, n = (json.loads(Path(p).read_text(encoding="utf-8")) for p in (data, notes))
    for key, kind in NOTES.items():
        if not isinstance(n.get(key), kind) or not n[key]:
            sys.exit(f"notes: '{key}' is missing or has the wrong type")
    for b in n["bottlenecks"]:
        if missing := {"title", "proof", "cause"} - set(b):
            sys.exit(f"notes: bottleneck {b.get('title', '?')!r} has no {', '.join(sorted(missing))}")
    for s in n["suggestions"]:
        if missing := {"title", "do", "watch"} - set(s):
            sys.exit(f"notes: suggestion {s.get('title', '?')!r} has no {', '.join(sorted(missing))}")
    end = datetime.fromisoformat(d["time"])
    phases = {k: round(v / 3600, 1) for k, v in sorted(d["measured"]["phases"].items(), key=lambda x: -x[1])} if d["measured"] else {}
    days = {(end - timedelta(days=i)).date().isoformat(): 0 for i in range(d["length"] - 1, -1, -1)}
    days |= {k: round(v / 60, 1) for k, v in d["days"].items() if k in days}
    keep = {"from": (end - timedelta(days=d["length"] - 1)).date().isoformat(), "to": end.date().isoformat(), "days": days, "summary": d["summary"], "before": d["before"],
            "projects": [{"name": k, "hours": round(v.get("minutes", 0) / 60, 1), "commits": d["commits"].get(k, {}).get("commits", 0)} for k, v in d["projects"].items()],
            "causes": d["causes"], "context": d["context"], "waits": d["waits"], "phases": phases, "skills": d["skills"],
            "agents": [{k: a[k] for k in ("name", "runs", "completed", "failed", "seconds_median", "usd")} for a in (d["measured"] or {"agents": []})["agents"]], "notes": n}
    text = json.dumps(keep, ensure_ascii=False).replace("</", "<\\/")
    title = html.escape(f"{end:%B %Y} with Claude")
    Path(out).write_text((HERE / "page.html").read_text(encoding="utf-8").replace("__TITLE__", title).replace("/*DATA*/null", text), encoding="utf-8", newline="\n")
    print(out)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="what", required=True)
    sub.add_parser("gather").add_argument("--days", type=int, default=30)
    q = sub.add_parser("page")
    for name in ("data", "notes", "out"):
        q.add_argument(name)
    a = p.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    gather(a.days) if a.what == "gather" else page(a.data, a.notes, a.out)


if __name__ == "__main__":
    main()
