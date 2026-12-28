---
name: month
description: Look back at the last 30 days of work with Claude Code and make a private page about it - what went well, what slowed the work and why, and what Claude suggests. Use for "/month", "how did my Claude do this month", "monthly report", "where are my bottlenecks", or "what should I change about how we work". For live numbers of one session use obs.
---

# The month in one page

The user runs this by hand, whenever they like. Do not schedule it.

**Private.** The logs hold everything the user wrote. They go to no other model or service, and nothing from them goes into a commit. The page is private: never share it or make it public.

## 1. Gather

```bash
python "${CLAUDE_SKILL_DIR}/month.py" gather
```

Run it in the background; the first time it can take a few minutes. `--days 90` looks further back. It prints the numbers, the failures with examples, likely corrections, what `obs` found, and where the last notes are. It stores the data in `~/.candy-skills/month/`. Without the `observation-layer` repository the parts on cost and agents stay empty: say so.

## 2. Find the causes

Numbers are not findings. For each of the three or four largest losses:

1. Open two or three real cases in the logs, and find what they share. A count without a cause does not go on the page.
2. Ask who can change it: a setting, a rule, a skill, or a habit of the user.
3. Check that it is not fixed already: read the global `CLAUDE.md`, the hooks and the settings.

The corrections come from a word search and many are false. Quote none; count only those you read. Look for the same wish in two or more projects: that is a missing rule.

With notes from an earlier month, open them first. Say for each old suggestion whether it was done and what its number did. Drop a suggestion that did not help, and say so.

## 3. Write the notes

`~/.candy-skills/month/<date>-notes.json`, with the date of the data file, in plain words for somebody who does not read logs:

```json
{"headline": "at most 10 words, the main point",
 "summary": "two or three sentences",
 "good": ["two or three things that worked, each with its number"],
 "bottlenecks": [{"title": "", "proof": "what was counted", "cause": "why it happens"}],
 "suggestions": [{"title": "", "do": "what the user says or does, or that you do it", "watch": "the number to look at next month, its value now, and what is good"}]}
```

At most four bottlenecks and four suggestions, the largest first. Name your own mistakes too. A suggestion that needs a changed setting waits for the user's yes. Leave out names of clients and people, and never copy a secret from a log.

## 4. Make the page

```bash
python "${CLAUDE_SKILL_DIR}/month.py" page <data.json> <notes.json> <scratch folder>/index.html
uv run "${CLAUDE_SKILL_DIR}/../frontend/look.py" <scratch folder>/index.html <scratch folder>/look
```

Open the screenshots. Then make a **private** artifact from the file: a new one each month, so the old months stay. Without an artifact tool, open the file in the browser.

Reply with the link, the largest bottleneck and the first suggestion, in three sentences.
