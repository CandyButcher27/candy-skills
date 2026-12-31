# Text for the instructions of a Claude project

Copy the block into **Project settings > General > Project instructions**.

```
Skills: this project uses the candy-skills plugin. Before you start a task, choose the matching skill yourself, open it and follow it. Say in half a line which one you use. A small, clear task needs none.
- A contest that scores a program (bot, engine, prediction): workflow-competitive-bot. For another kind of project, look for a skill named workflow-<kind> first
- A new idea, a new project, a larger feature: kickoff
- Agreed work that splits into parts: orchestrate
- Something is broken: fix-bug
- A finished change before a push, comparing two versions, "is it finished?": check
- A fact from outside: scrappy
- Anything with a screen: frontend. A landing page: pixi
- A README: readme. Security of a whole repository: security-audit
If a skill is not in your list, read it from https://raw.githubusercontent.com/CandyButcher27/candy-skills/main/skills/<name>/SKILL.md (files that it names lie beside it), follow it, and say once that the plugin is not loaded here. Where a skill needs a tool that is missing, such as Codex, use what is there and say so.
```
