---
name: workflow-new
description: Makes a new workflow-<kind> skill out of a project that is finished, so that the next project of that kind starts with its stages, fixed checks and known mistakes. Use for "/workflow-new", "make a workflow from this project", or "we need a workflow for hackathons". To run a workflow that exists, use that one by its name.
---

# A new workflow

A workflow is a skill that runs one kind of project from start to end. It is called `workflow-<kind>`, and the name alone must say when to use it: `workflow-competitive-bot`, not `workflow-contest-2`.

1. **Is there a project behind it?** Make a workflow after a project of that kind has really been done. Without a run it is a guess: say so, run `../kickoff/SKILL.md` for the project, and make the workflow from what happened.
2. **Is it a kind of its own?** Read the descriptions of the other `workflow-*` skills. If one of them fits with a few changed lines, change that one. Two that could both start on the same request confuse the choice.
3. **Fill it from the project's log,** its `docs/lessons.md`, its result, and what the user says was slow or missing. Copy the shape of `../workflow-competitive-bot/SKILL.md`: the line that names `shared.md`, stages, fixed checks, known mistakes, done.
4. **Name the skill for each stage and do not repeat it.** Add only what this kind needs beyond it. What holds for every workflow goes into `shared.md`, what holds for all work into the skill itself.
5. **The description decides whether it is found.** Say which projects it is for, three sentences a user would really type, and which near case belongs to another skill.
6. **Edit a clone of the plugin's repository,** never the installed copy. Add a row to the README's **Workflows** table, and to `docs/project-instructions.md`. `python tests/test_plugin.py` tells what is missing.
7. **Try it** in fresh sessions with four requests: two that must start it, one that belongs to another workflow, one that belongs to `kickoff`.

No project, person, rival or private number goes into the skill. Those stay in `~/.candy-skills/lessons/<kind>.md`.
