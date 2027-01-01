---
name: kickoff
description: Turn an idea into an agreed spec before anything is built. Finds out who it is for and why, thinks the problem through from first principles, researches similar projects, asks questions in rounds, recommends an architecture sized to the project, then writes the spec and task list that /orchestrate builds from. Use when the user says "/kickoff" or "/kickoff deep" (a long, thorough interview), describes a new project or a hackathon, client or startup idea, or asks "how should I build X", "let's design this", "brainstorm this with me", "what's the right approach", "think from first principles". Also for a larger feature in an existing project. Not for a task whose shape is already settled. A contest that scores a program goes to workflow-competitive-bot.
---

# Kickoff

Find out what the user really wants, then design the smallest thing that gives it to them. You decide nothing that is theirs to
decide, and you build nothing before they say yes.

## Pick the size first, and say it

- **New project:** all six steps.
- **Feature in an existing project:** read the code, `CLAUDE.md` and the memory first. Ask the one question that `first-principles.md` has for a new requirement. Then steps 3 to 5 only: one or two rounds of
  questions, and after the answers a short design in chat. No web research and no hosting questions unless the feature needs them. If the design goes
  against a recorded decision, say so.
- **Can it be done at all?** Find out in the cheapest way and answer. Code written for this is thrown away.
- **Already settled, or a small change:** say so and do it. No design.

If hidden complexity turns up, move to the larger size and say so.

**Deep mode**, for `/kickoff deep <idea>` or when the user asks for a long or thorough interview. It works with either size and changes only step 3:

- There is no limit on rounds. Go on until the user says stop, or until two people building from the answers would build the same thing.
- After the usual list, go through the project part by part: each screen, each main action from start to end, each piece of data, each outside
  system. For each part ask what happens when it is empty, wrong, slow, used twice or used by the wrong person, and what the user would hate.
- Ask what is not obvious. Follow up on a vague answer, and name two answers that contradict each other. Say which trade-off a choice makes.
- Start each round with one line: what is settled, and which parts are left. Every third round, list the decisions so far for correction.
- When the user stops early, list the open points with the answer you will assume for each. Then go on to step 4.

## 1. Intent

Say in your own words, in one or two sentences, what you think they want and which problem it solves. Do not repeat their words back: a wrong guess is easy to correct. Then the first round of questions:

- Who is it for: hackathon, client, company, startup, research, college or themselves?
- Why this, and what would make it a success? For a hackathon: the judging criteria and any sponsor technology that must be used.
- When must it be ready, and who is building it?
- Are there hard limits: budget, technology they must use, rules about data?

**Hackathon: demo first.** After the research, and before the other questions, agree on the winning demo. Offer 3 demos, each in two sentences:
what the judges see, and why they remember it. Make at least one bolder than what the user described. For each, say what must work live, the
part most likely to fail, and whether this team can build it in the time. Look up what you are not sure is possible. Recommend one, and let
the user pick or change it. Then plan backwards: what the demo does not show is not built, and the riskiest part is built first.

**A contest, or a number to improve: rules first.** Before any question or plan, read the rules, the scoring, the deadline, the limits and the policy
on AI help on the official page, and write them down with the link. Then plan backwards from the scoring: how many tries there are, what one try costs, how
long a score needs to settle, and when the last safe one is. Ask as the first question about the work itself: **what can be computed exactly from data
we already have?** Results on disk that answer a question for certain come before models, guesses and new experiments. A contest that
scores a program has its own workflow: `../workflow-competitive-bot/SKILL.md`.

## First principles (new projects, and any design that is stuck)

With the first answers in hand, and before any research, follow `first-principles.md`: the job as an outcome, what the result turns on, what is really
fixed, and the belief that would sink the design. Show the lines to the user together with the next questions. They go into the spec.

## 2. Research (new projects)

Give `scout` one task, after round one, so that it knows the audience and the limits. Ask for at most 10 findings, each with its link:
similar open-source projects, papers if the core is a research problem, and past winners if it is a hackathon. Tell it to open what it
cites. Tell the user the few that matter: what to reuse, what to avoid, and what would make theirs different. Leave out anything without a
link that was opened. If the search fails, say so and go on.

## 3. Questions in rounds

- Ask 3 or 4 at a time, only questions that do not depend on each other. Use the question tool if there is one, else a numbered list.
- Give each a recommended answer and the reason in a few words, so "yes to all" is a full reply.
- **Questions and the design never share a message.** Send the questions, stop, and wait for the answers. A design beside open questions gets a
  quick yes, and the questions stay unanswered. This holds for a small feature too.
- Ask only what changes the design. Look up facts yourself. Never ask again what the user already said.
- Go through this list before you stop, and ask about each point that is still open and matters here:
  - users, roles and login
  - the one thing it must do, and what can wait
  - why now, by when, and what happens today without it
  - what must never happen, and which cases or people are exceptions
  - how long something lasts, how often it may happen, and what is recorded about it
  - what data it stores, who may see it, where it may be kept, how long
  - how many users and how much data, now and in a year
  - systems it must connect to, and devices people use it on (phone, old browsers, no internet)
  - for anything with a screen: what the main screen shows first, a site or app whose look they like, and what it must not look like
  - hosting, database, budget per month, and who runs it afterwards
  - how the user will check that it works, and which failure would hurt most
- Usually 2 to 4 rounds, more in deep mode. End the last one with: "Anything I have not asked that I should know?"
- "You decide" is an answer: take your recommendation and list it as an assumption.

## 4. Architecture

Every part must point to a line of the first-principles step. Give 2 or 3 options in a few lines each, then one recommendation and what would change your mind. Size it to the project:

- **Hackathon, college or personal:** one app, one database, free hosting. Test the path shown in the demo. Prepare a fallback for anything
  live that could fail on stage.
- **Client or startup:** one app divided into clear modules, a managed database, CI, tests for what would cost money or trust.
- **Company:** the same start. Add a separate service or a queue only for a need the user stated: load that one part has and the others do
  not, separate teams, isolation, or work that outlives a request. "It is for a company" is not such a need.

**One real call before the plan depends on it.** For each outside service, package or model that the design needs: open its current documentation, take the current version, and make one real call that does what the plan needs, in a scratch folder. Memory about tools is often old: a package that "is not maintained" had a release last week. Look at what comes back, not only at "200". Write the result in the spec: version, date, the call, what surprised you. No key yet: say what the user must create and mark the service `(not tried)`; its call becomes the first task. Never sign up for anything yourself, and ask before a call that costs money.

**Play the busiest period through.** Only when the project has load numbers, a time limit or a shared limit such as a quota. Before you show the design, write a small script in a scratch folder that
runs the whole busy period against it, once as expected and once with the worst failure in the middle (a service is down, everyone retries). Take times and limits from the real call or
the documentation, and mark the rest as guessed. Change the design until it holds, and run it again. Show in three lines: what broke first, what you changed, and the guessed number the result
depends on most. A few people on one database need no script: say so in half a line.

For hosting, database and login, name the product, its monthly cost at the expected size and its limit. Look prices up, do not recall them.

## 5. Approval

First go through every answer the user gave, one by one, and check that the design does exactly that. A limit or a "must not" is enforced by the
app, not left to a person or softened. If the design cannot follow an answer, say so at the top of the page, with the reason.

Show on one page: the intent in the user's words, what it does, what it will not do, the architecture, cost, how it is tested, the
automatic security checks that its GitHub repository gets, the assumptions, and the largest risk. Ask for a yes. Any change goes in and is shown again. No files, no accounts and no code before the yes.

## 6. Handoff (new projects, or a feature that needs several tasks)

Write these files in the project:

- `docs/spec.md`: intent, the first-principles lines, users, features with a check for each, data model with field types, interfaces between the parts (routes, functions,
  formats), the screens and their look, hosting, tests, decisions with their reason, assumptions, and what is out of scope. An agent that never saw this
  conversation must be able to build from it.
- `docs/tasks.md`: one entry per task, in build order (example below).

**What finished means.** Read `finished.md`. Each line that applies becomes a check in the spec, or an assumption with its reason.

**What the user cares about.** Three short files, each only when it applies, from the user's answers and not from your taste. Mark what you assumed with `(assumed)`. Later agents read them:

- `docs/PRODUCT.md`: who it is for, the one job, what it will never do, what matters more when two good things conflict. For products that go on after the first version.
- `docs/DESIGN.md`: the look, the words, sites they like, what it must not look like. For anything with a screen; `frontend` reads it.
- `docs/threat-model.md`: for logins, money or other people's data: who could attack, what must never happen, which risks the user accepts. Format in `../security-audit/THREAT-MODEL.md`; every security check reads it.

An entry in `docs/tasks.md`:

```
## T1 Shared base
Needs: nothing
Files: app/models.py, app/db.py, pyproject.toml
Do: ...
Check: `uv run pytest tests/test_db.py` passes
```

T1 is what the others share: project setup, data model, interfaces. Each later task has one result, one check and its own files. Two tasks
that could run at the same time never name the same file. Keep it to about 8 tasks; the first ones give something that runs.

If a file exists, read it and update it. Keep secrets, client names and private data out of all of them, because agents from other companies
read them. Then run `mimi-start` if the project has no `mimi/`. It says to stop after
the setup, but the user's yes covers the build, so go on. Memory points to these files and does not repeat them. When the project has a GitHub repository, or gets one, add the
scans with `../security-checks/SKILL.md`: T1 commits the workflow. Hand over to `orchestrate`. A project of one or two tasks needs no
agents: build it directly.
