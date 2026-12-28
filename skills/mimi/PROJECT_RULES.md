# How to write a project's CLAUDE.md

`CLAUDE.md` loads into every session, so each line costs something every time. It holds only what an agent needs in almost
every task and cannot see by looking. Everything else goes to `mimi/` or stays in the code.

## What goes in

```markdown
# <Project>

<One or two sentences: what it is, for whom, and the one thing that must never break.>

## Commands
<Only commands you ran and saw work. The one for a single test, and anything unusual about running the project.>

## Rules
<Decisions and habits the code does not show, each as what to do, with the reason in a few words.>

## Where things are
<Only what a search would not find quickly: a hidden dependency between two files, the real entry point, a generated folder.>

<!-- memory-layer:start --> the block mimi added, unchanged <!-- memory-layer:end -->
```

Leave out a section that has nothing in it. A small project may need 5 lines.

## The test for each line

1. Would an agent do it wrong without this line? If not, delete it.
2. Can a lint rule, a type, a test or a hook enforce it? Then propose that, and leave the line out.
3. Does `package.json`, `--help` or the folder layout already say it? Then leave it out.
4. Does it hold in every project of this user? Then it belongs in the global file.
5. Is it a bug, a measurement, a date or the story behind a choice? Then it belongs in `mimi/`.

Say what to do, not only what to avoid: "write to `data/processed/`; `data/raw/` stays untouched, it cannot be downloaded again".
Keep it under 80 lines. Name a file only when the path is right: `memlayer.py check` reports paths and npm scripts that do not exist.

## One source

The rules live in `CLAUDE.md`. Other agents read `AGENTS.md`: give it one line above its block,
`Project rules are in CLAUDE.md. Read it before you start.`, and no copy of the rules. If the project already keeps its rules in
`AGENTS.md`, leave them there and give `CLAUDE.md` the line `@AGENTS.md`, without a second memory block.

Never overwrite rules a person wrote. Add what is missing, and show the user which lines fail the test.
