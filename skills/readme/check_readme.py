"""python check_readme.py <repo folder> : what a visitor would trip over. Exit code 1 when something is wrong."""
import re
import subprocess
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

FILLER = r"seamless\w*|robust|powerful|leverag\w+|effortless\w*|supercharg\w+|blazing\w*|game.chang\w+|cutting.edge|state.of.the.art|revolutioni\w+|unlock\w*|elevat\w+|delve\w*|comprehensive|next.generation|world.class|not just [^.\n]{1,60}\bbut\b|whether you're"
EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B50\u2B06\uFE0F]")


def answer(url):
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (link check)"})
        return urllib.request.urlopen(request, timeout=12).status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception as e:
        return type(e).__name__


def problems(root, text, online=True):
    out = []
    prose = re.sub(r"```.*?```", lambda m: "\n" * m[0].count("\n"), text, flags=re.S)
    plain = re.sub(r"`[^`\n]*`", "", prose)
    line = lambda pos: prose[:pos].count("\n") + 1
    top = "\n".join(text.splitlines()[:12])
    if not re.search(r"<img|!\[", top):
        out.append("no banner in the first 12 lines")
    for tag in re.findall(r"<img[^>]*>", text):
        if not re.search(r'alt="[^"]+"', tag):
            out.append(f"picture without alt text: {tag[:80]}")
    if not re.search(r"^#+ .*(install|setup|start|usage|use)", text, re.M | re.I):
        out.append("no install or usage heading")
    if "```" not in text:
        out.append("no command or example to copy")
    if len(text.splitlines()) > 250:
        out.append(f"{len(text.splitlines())} lines: move detail to docs/")
    lines = plain.splitlines()
    for n, l in enumerate(lines, 1):
        words = re.sub(r"\]\([^)]*\)|<[^>]*>", "", l)
        out += [f"line {n}: filler word '{m[0]}'" for m in re.finditer(rf"\b(?:{FILLER})", words, re.I)]
        if EMOJI.search(words):
            out.append(f"line {n}: emoji")
        if "\u2014" in words:
            out.append(f"line {n}: em dash")
        if re.search(r"\b(TODO|TBD|FIXME|lorem ipsum|your-username|coming soon)\b", words, re.I):
            out.append(f"line {n}: leftover '{words.strip()[:60]}'")
    links = set(re.findall(r"\]\(\s*<?([^)\s>]+)", prose)) | set(re.findall(r'(?:src|href)="([^"]+)"', prose))
    heads = {re.sub(r"[^\w\- ]", "", h.lower()).strip().replace(" ", "-") for h in re.findall(r"^#+ +(.+?)\s*$", re.sub(r"[`*]", "", prose), re.M)}
    web = []
    for link in sorted(links):
        if link.startswith("#"):
            if link[1:].lower() not in heads:
                out.append(f"dead link {link}")
        elif re.match(r"https?://", link):
            web.append(link)
        elif not re.match(r"\w+:", link) and not (root / link.split("#")[0].split("?")[0]).exists():
            out.append(f"dead link {link}")
    if online:
        with ThreadPoolExecutor(8) as pool:
            out += [f"link answers {a}: {u}" for u, a in zip(web, pool.map(answer, web)) if a in (404, 410) or isinstance(a, str)]
    return out


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    files = [f for f in root.iterdir() if f.name.lower() == "readme.md"]
    if not files:
        sys.exit("no README.md")
    sys.stdout.reconfigure(encoding="utf-8")
    found = problems(root, files[0].read_text(encoding="utf-8"))
    r = subprocess.run(["gh", "repo", "view", "--json", "description,repositoryTopics"], cwd=root, capture_output=True, text=True, encoding="utf-8")
    if r.returncode == 0:
        import json
        about = json.loads(r.stdout)
        text = about["description"] or ""
        if not 20 <= len(text) <= 140:
            found.append(f"GitHub description has {len(text)} characters: {text!r}")
        if not about["repositoryTopics"]:
            found.append("no GitHub topics")
    print("\n".join(f"- {p}" for p in found) or "nothing to fix")
    sys.exit(bool(found))


if __name__ == "__main__":
    main()
