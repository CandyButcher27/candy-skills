---
name: mimi-start
description: Set up missing mimi memory for one project or a folder of several projects. Run again for a brief of where the last session stopped.
allowed-tools: Read, Edit, Write, Grep, Glob, Bash
---

# mimi-start

Get the project's memory ready. Follow the steps in order.

## 0. Find the script

- It is `memlayer.py` in the `mimi` skill folder, which sits next to this skill's folder:
  `../mimi/memlayer.py` from the folder holding this file. Common skill folders are `~/.claude/skills`,
  `~/.agents/skills`, `~/.config/opencode/skills`, `~/.gemini/skills`, `~/.gemini/config/skills` and `~/.cursor/skills`.
- Not there: take the path on the `Find rot:` line of `mimi/MIMI.md`. That copy can be older than this skill.
- If neither exists, stop and tell the user mimi is not installed.

Call it `$ML` below. Run it with `python`, or `python3` where `python` is missing.

## 1. No `mimi/MIMI.md` yet

Run `python "$ML" plan "."`. Follow *One memory or several* in the mimi skill without asking.
For `several`, set up the shared memory and each missing project in one call, for example
`python "$ML" init "." "First Project" "Second Project"`. Keep the shared state to one line per project.
For `collection` in either step, set up nothing at the top. Use only projects the user named or worked
in this session. If none, list the projects, say to run mimi-start inside one and stop.

Follow the mimi skill (`SKILL.md`, next to `$ML`). Pick **New** if the repo has little history and **Adopt**
if it has code, commits or notes. Everything goes in `mimi/`: `init` creates the files, adds
`mimi/.gitignore` so git ignores the folder, and adds one block that loads `mimi/MIMI.md` to each of
`CLAUDE.md`, `AGENTS.md` and `GEMINI.md` that exists, or to a new `CLAUDE.md` and `AGENTS.md` when none
does, which covers Claude Code, Codex, OpenCode, Cursor and Copilot. Do not create any instruction file
before `init` ran. If the project's rules keep personal agent tooling out of the repo, run `init --local` instead. If
`~/.mimi/PROFILE.md` does not exist, offer `python "$ML" profile` in one line and run it only on a yes.

**Write rules per project.** At the top keep only rules that hold for all projects.
Read `PROJECT_RULES.md`, next to `$ML`, and fill each project's `CLAUDE.md` above the block mimi added:
what the project is, commands you ran and saw work, rules the code does not show. Give `AGENTS.md` its one line that points there.
Keep every rule a person already wrote. In an empty project write only the first sentence, and only if the user said what it is.
In each folder run `python "$ML" index "."`, then `python "$ML" check "."` until clean. Show the user the rules.

Finish with the skill's report and stop. Do not start other work in the same turn.

## 2. `mimi/` exists: refresh and brief

1. Run `python "$ML" plan "."` again. Apply step 1 to missing projects, then continue here.
   Add each new project to the shared state. In each selected folder, including the shared top,
   run `python "$ML" index "."`, then `python "$ML" check "."`.
   - A stale index is fixed by `index`, which already ran.
   - Do not fix anything else `check` prints. Put it in the brief.
2. `mimi/STATE.md` loads with the instruction file; read it if it is not in your context. Compare its `## Last session` section with the
   working tree where present using `git branch --show-current` and `git status --short`. Note any mismatch, such as a
   different branch or uncommitted files the handoff does not list. That means work happened outside a
   session.
3. Brief the user in at most 10 lines:
   - the plan and why, including any new projects set up
   - `Goal:` and anything under `Broken`
   - `Stopped at:`, `Tried, failed:` and `Resume with:` from the handoff
   - mismatches from step 2
   - the `check` result
   - if `CLAUDE.md` holds nothing but mimi's block: one line that offers to write the project's rules
4. Stop and wait for the task.

Do not open `mimi/ISSUES.md`, `mimi/decisions.md` or `mimi/memory/` files here. A task reads them through
the index when it needs them.
