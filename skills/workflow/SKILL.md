---
name: workflow
description: Runs a whole kind of project from start to end with the other skills in the right order, fixed rules, and the mistakes of earlier runs already known. First kind - competitions that score a program (poker bot, chess engine, trading or game bot, Kaggle, optimisation contest). Use for "/workflow", "we are entering a bot competition", "build a bot for this contest", "add a workflow for X", or "add the lessons from this run". For one step of a project use that step's own skill.
---

# Workflow

A workflow is a list of stages. Each stage names the skill that does it, and adds only what this kind of project needs beyond that skill.

| Kind of project | File |
|---|---|
| A contest in which a program is scored: game bots, engines, prediction, optimisation | `competition.md` |

A hackathon with a demo and judges is not in the table: `../kickoff/SKILL.md` has it. For any other kind without a row, say so in one line, run
`../kickoff/SKILL.md`, and offer at the end to make a workflow from what happened.

## Run one

1. Read the file, then `~/.candy-skills/lessons/<kind>.md` if it exists: what went wrong on this computer before, with names and numbers. Tell the user in at
   most five lines which stages come and which past mistakes matter most here.
2. Copy the stages into the project's `docs/tasks.md` as a checklist, with the clock time of each fixed check. A stage you skip gets its reason in one
   line there. Skipping silently is how earlier runs lost most of their time.
3. At each stage open the skill it names and follow it. `good-night` and other skills that only the user can type: ask for it, or read its file.
4. Look at the checklist whenever a stage ends and at each fixed check. When something goes wrong twice, stop and run `../fix-bug/SKILL.md` on the cause.
5. Write a surprise down when it happens, one line in `docs/lessons.md` of the project: what happened, what it cost, what would have prevented it.

## After a run: add the lessons

Do it on the day of the result, before the project is closed, and when the user asks for it.

1. Sources: `docs/lessons.md`, the run log, the final result, and what the user says was slow, missing or useless. Count from the log. Memory is kinder.
2. Sort the losses by hours or points lost. Keep a lesson only if it would have changed what you did, and if it can happen again in another project.
3. **Private part:** `~/.candy-skills/lessons/<kind>.md`, under a heading with the date and the project: result, the largest losses with numbers, tools and
   accounts that worked. Correct an older line that turned out wrong instead of adding a second one.
4. **General part:** the workflow file. A lesson goes into the stage where it acts, as something to do, or into the table **Known mistakes**. If it belongs to
   every kind of project, change that skill instead (`check`, `orchestrate`, `kickoff`) and leave no copy here. No project, person, rival, account or private number.
   Edit a clone of the plugin's repository, never the installed copy: the next update overwrites that. With no clone, show the user the lines.
5. A mistake that happened although the file warned of it: words were not enough. Make it a script, a fixed time in the checklist, or a check that stops the work.
6. Keep each workflow file under 1,000 words. When it is full, the least useful line leaves.

## Add a new kind

Make one after a project of that kind has really been done; a workflow without a run behind it is a guess. Copy the shape of `competition.md` (when it fits, stages,
fixed checks, known mistakes, done), fill it from that project's log, add a row to the table above and the kind to this skill's description, so that it is found.
Point to the skills and do not repeat them.
