---
name: tune-up
description: Keep the agent setup and the code around it in shape. Finds unused skills and connectors, old versions, dead hooks and paths, prompts that cost more than they give, and repositories that are hard for agents to navigate. Use for "/tune-up", "is my setup up to date", "audit my skills", "clean up my CLAUDE.md", "make this repo easier for agents", or when the user corrects the same mistake twice.
---

# Tune up

Measure, propose, change after a yes, measure again. A smaller setup that works beats a complete one.

```bash
python "${CLAUDE_SKILL_DIR}/audit.py" setup [--days 30]    # the whole setup: size, use, versions, dead ends
python "${CLAUDE_SKILL_DIR}/audit.py" repo <path>          # one repository, as an agent sees it
```

| The question | Do |
|---|---|
| "Is my setup up to date and lean?" | `setup`, then **Judge the setup** |
| "Are my prompts and skills still good?" | read `prompts.md` |
| "Make this repo easy for agents" | `repo`, then read `repo.md` |
| The same correction for the second time, or a painful session | read `lessons.md` |
| "Which agent is slow or fails?" | the `obs` skill |

## Judge the setup

The script counts. You decide, with these rules:

1. **Unused is a question, not a verdict.** A skill for a yearly task may stay, if its description does not load every session: `disable-model-invocation: true` makes it cost nothing until it is typed.
2. **Always-loaded text** (global CLAUDE.md, descriptions, hook output) pays in every session. For each large part ask what goes wrong without it.
3. **A connector nobody called** still adds tool names and instructions. List it. The user switches it off.
4. **A newer source:** read what changed upstream before you take it. Take what fixes a problem we have. After an update run the tests that cover the part, and write the new `sha` into `sources.json`.
5. **Look outward** once a month: send one `scout` to find what changed in Claude Code, Codex and the sources in `sources.json`. A new idea goes on a list for the user. It is not installed on the spot.

**Report:** what costs the most, what is dead, what is old, and one proposed change for each, with its saving. Change hooks, permissions, connectors and global files only after a yes. Move removed skills to `~/.claude/skills/.trash/`, so that they can come back.
