---
name: interrogate
description: Adversaries on different models try to break a change or a design. Only findings that a run proves survive. Use for "/interrogate", "adversarial review", "challenge this", "stress test this", "tear this apart".
disable-model-invocation: true
---

# Interrogate

Adapted from pstack's `interrogate` (Lauren Tan, MIT), sized for Claude, Codex and Gemini subscriptions. Report the findings. Apply no fixes here.

## 1. Frame

The scope is what the user names, else the branch diff from its merge base through the working tree. State the intent in one or two sentences from the request, the commits and the docs. Ask when it is unclear: a finding counts only against an intent.

## 2. Fan out

Different models find different bugs, so spread over models before you add a second agent of one model.

| Size | Adversaries |
|---|---|
| One fix, or under about 60 changed lines | one: sol, or Claude Opus when Codex wrote the code |
| Normal | two, of different makers: sol and Claude Opus |
| Money, login or data that cannot come back, in a large change | three: astra, sol, Claude Opus |
| "Deep", or before a release | six: astra, sol, luna, and Claude Opus, Sonnet, Haiku |

One adversary with this brief found all 8 planted bugs in a small shop. More of them mostly find the same bugs again, and small complaints beside them.

Start the Codex ones together, in the background:

```bash
python "${CLAUDE_SKILL_DIR}/../check/check.py" interrogate <repo> --intent "<intent>" [--base <ref>] [--models sol,astra]
```

Start each Claude one with the Agent tool: `general-purpose`, `isolation: "worktree"`, a named model, and the text of `brief.md` with the intent and the scope filled in. When Codex is above 90% of a limit, a Claude agent takes its place: a change never goes without an adversary because one limit is used up. Say so in the report. Keep at least two vendors where you can.

For a design or a plan, use only the Claude agents, with the plan as the scope. They must prototype or probe the current code.

## 3. Verify

- Read each repro before you run it: a model wrote it. Then run it yourself.
- Keep a finding when the script calls the project's real code, the output shows the failure, the failure breaks the intent, and a real user can get there. Drop the rest and count them.
- Merge findings with one root cause.
- "Not proven" is a question. Settle it with one short run or list it as open.
- A bug that was there before the change is reported apart.

## 4. Report

- **Intent**
- **Findings**, worst first: the command, its output, how it breaks the intent, `file:line`, who found it
- **Open**, **Dropped** (count and why), and which adversaries did not run
