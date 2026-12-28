---
name: readme
description: Write or refresh a GitHub README that makes people stay - a cover banner made for this project, one line on why it exists, install, a real example, and live repository numbers, in plain words. Also writes the one-line GitHub description and topics. Use for "/readme", "write a README", "make the repo look good", "update the README", "write the repo description", or before a repository goes public.
---

# README

A visitor decides in about ten seconds: what is this, is it for me, does it work? Answer in that order.

## 1. Find out what is true

Read the code, the manifest, the tests, the old README and `mimi/`. Install the project as a stranger would, in an empty folder, and run the example you will print. Keep its real output. Note numbers with their source. Ask the user only what the repository cannot tell: who it is for, and what they are proud of.

**A README never claims what you did not see run.** No invented users, quotes, speed or "production-ready".

## 2. Order

1. **Cover banner,** always. See step 3.
2. **One line:** what it does and why someone needs it. "Find out which agent burns your tokens, while it runs." No list of technologies here.
3. **Numbers in one row:** version, tests, licence, stars or downloads, last commit, as shields.io badges that read live values. Four or five. Leave out one that makes the project look empty, such as 0 stars.
4. **Proof:** a screenshot, a short recording or real output. Within the first two screens.
5. **Install:** one block to copy, then the smallest use that shows a result, with that result. State what it needs first (system, versions, keys).
6. **What it does:** 3 to 6 points, each one a thing a user can do. A table when there are options or commands.
7. **How it works:** a few sentences or one diagram, for readers who stayed.
8. **Limits:** what it does not do and where it fails. This is what makes the rest believable.
9. Links to longer docs, contributing, licence.

A library needs an example of its API early. A research repository needs its result, how to repeat it, and a citation. A private project needs setup, layout and the deploy. Leave out what has no content. Under 200 lines; the rest goes to `docs/`.

## 3. The banner

Make one for this project: `docs/banner.html`, 1280 by 400, then a picture of it.

```bash
uv run "${CLAUDE_SKILL_DIR}/banner.py" docs/banner.html docs/banner.png
```

- Show the thing itself: its output, its data, its shape, drawn in SVG or set in type. The name large, one short line under it at most.
- Read `../frontend/direction.md` first. The banner is where the default look shows most.
- It works on GitHub's white and on its dark background: give it its own ground from edge to edge. Text stays readable at 400 pixels wide, as on a phone.
- Open the picture and look at it. Put it first: `<img src="docs/banner.png" alt="<name>: <what it does>" width="100%">`.

If the user's old banner is good, keep it.

## 4. Words

Short sentences, plain words, "you". Say what it does, not how great it is. A number or an example in place of an adjective. No emojis, no exclamation marks, no em dashes, no "seamless", "powerful", "robust", "leverage", "effortless", "supercharge", "blazingly", "game-changer". No "not just X, but Y", no groups of three for their sound, no closing line that sums up. Headings say what is below them.

## 5. The one-line description

At most 120 characters: what it does, for whom, without the project's name, without a full stop. It must make sense in a search result. Add 5 to 10 topics that people really search for.

```bash
gh repo edit <owner>/<repo> --description "<line>" --add-topic <topic>
```

This is public at once. Show the line to the user first, unless they asked you to set it.

## 6. Check

```bash
python "${CLAUDE_SKILL_DIR}/check_readme.py" <repo folder>
```

It finds dead links and pictures, a missing banner or install block, filler words, emojis and leftovers. Run every command the README prints once more, from top to bottom. Then look at the page on GitHub after the push.

Sources: section choice after softaworks' `crafting-effective-readmes`, plain-language rules after blader's `humanizer` (both MIT), in our own words.
