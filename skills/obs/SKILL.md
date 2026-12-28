---
name: obs
description: Measure how the agents perform and what to improve. Stores time for each kind of action, success, failure and retry rates, tokens, cost, tool use and agent performance, and compares with last time. Use for "/obs", "how are my agents doing", "what is slow", "which agent underperforms", or "optimise the workflow".
---

# Observability

The `obs` terminal shows what runs now. This skill keeps the numbers and turns them into one improvement at a time.

```bash
python "${CLAUDE_SKILL_DIR}/obs.py" report --days 7 [--project name]
python "${CLAUDE_SKILL_DIR}/obs.py" history
```

A week of logs can take several minutes, so run it in the background. It reads the local logs of Claude, Codex and Gemini, and sends nothing. The logs hold private work: never give them to an outside model.

## From numbers to a change

1. Run `report`. The findings are what crossed a limit, worst first. Costs are at API prices, not the subscription bill.
2. Take the top finding. Open two or three of the failed runs or calls behind it and name the cause: a wrong path in a prompt, a tool the agent lacks, a task too large, the wrong model, a limit that ran out. A rate alone is not a cause.
3. Propose one change and the number that should move: a clearer agent prompt, a cheaper or stronger model, a script in place of repeated steps, a narrower tool list. Make it after the user agrees, or when they asked you to optimise.
4. Measure again after a week of normal work. Keep the change if the number moved. Undo it if not.

Groups with fewer than 5 runs or 20 calls are too small to judge. An agent that failed because the user stopped it did not underperform.

For setup problems (unused skills, old versions, stale prompts) use `tune-up`.
