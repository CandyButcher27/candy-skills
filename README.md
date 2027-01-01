<img src="docs/banner.png" alt="candy-skills: ten layers for building software with coding agents" width="100%">

# candy-skills

A coding agent writes code quickly and then forgets, guesses, and says "done" too early. This plugin gives Claude Code one skill for each of those moments, from the first idea to the README.

[![Checks](https://github.com/CandyButcher27/candy-skills/actions/workflows/checks.yml/badge.svg)](https://github.com/CandyButcher27/candy-skills/actions/workflows/checks.yml)
[![Last commit](https://img.shields.io/github/last-commit/CandyButcher27/candy-skills)](https://github.com/CandyButcher27/candy-skills/commits/main)
[![Repository size](https://img.shields.io/github/repo-size/CandyButcher27/candy-skills)](https://github.com/CandyButcher27/candy-skills)
[![Licence](https://img.shields.io/github/license/CandyButcher27/candy-skills)](LICENSE)

**[Skills](#skills)** do one job each. **[Workflows](#workflows)** run a whole project with them.

## Install

```
/plugin marketplace add CandyButcher27/candy-skills
/plugin install candy-skills@candy-skills
```

Then type `/check` in a project with an unpushed change, or `/kickoff` with an idea.

Already have your own skills, agents and rules? Type `/move-in` first. It reads your setup and how often you use each part, then shows what stays, what merges and what gets replaced. It changes nothing before your yes, and the backup it makes puts everything back.

You need Claude Code, Git and Python 3.11 or newer. The rest is optional and each skill says when it is missing: [uv](https://docs.astral.sh/uv/) for screenshots, the Codex and Gemini command line tools for second opinions, `gh` for GitHub, Node.js for the security review. It is developed on Windows with Git Bash.

## Skills

A skill does one job. There are 24. Type its name, or describe the job and Claude picks one. Five start only when you type them: `/good-night`, `/interrogate`, `/blast-radius`, `/prove` and `/no-comments`.

| For | Type | What it does |
|---|---|---|
| Idea | [`/kickoff`](skills/kickoff/SKILL.md) | Asks what you really want, finds the core of the problem from first principles, looks at similar projects, then writes a spec and a task list |
| Build | [`/orchestrate`](skills/orchestrate/SKILL.md) | Splits agreed work between Claude, Codex, Gemini and Copilot. A model that did not write a part reviews it |
|  | [`/good-night`](skills/good-night/SKILL.md) | Works without you until the agreed goal is reached |
| Memory | [`/mimi-start`](skills/mimi-start/SKILL.md) | Gives a project a memory: state, past bugs, decisions, and a short CLAUDE.md. A folder with several projects gets one for each and a shared one |
|  | [`/mimi-close`](skills/mimi-close/SKILL.md) | Ends a session by writing down what it learned, in the memory of the project it is about |
|  | [`/mimi`](skills/mimi/SKILL.md) | Checks the memory for wrong lines and dead paths |
|  | [`/mimi-logging`](skills/mimi-logging/SKILL.md) | Shows what the memory costs and saves |
| Search | [`/scrappy`](skills/scrappy/SKILL.md) | Looks things up on the web and social sites, and brings back ten lines with links |
| Testing | [`/check`](skills/check/SKILL.md) | Picks the test that your change needs. Start here before a push |
|  | [`/fix-bug`](skills/fix-bug/SKILL.md) | Finds the cause of a bug, fixes it, and shows it before and after |
|  | [`/interrogate`](skills/interrogate/SKILL.md) | Several models try to break a change. Only what a run proves counts |
|  | [`/blast-radius`](skills/blast-radius/SKILL.md) | Finds what a small change breaks somewhere else |
|  | [`/prove`](skills/prove/SKILL.md) | Tries to break a rule that must always hold, with generated inputs |
|  | [`/verify-app`](skills/verify-app/SKILL.md) | Gives a project a script that uses the real app like a person would |
|  | [`/no-comments`](skills/no-comments/SKILL.md) | Removes comments that only repeat the code |
| Security | [`/security-audit`](skills/security-audit/SKILL.md) | Cloudflare's security review of a repository or a change |
|  | [`/security-checks`](skills/security-checks/SKILL.md) | Three scans on GitHub at every push: leaked keys, packages with known holes, common code mistakes |
| Design | [`/frontend`](skills/frontend/SKILL.md) | Sets a design direction before code, then checks the page in a real browser |
|  | [`/pixi`](skills/pixi/SKILL.md) | Builds a landing page, starting from a screenshot of a real site |
| README | [`/readme`](skills/readme/SKILL.md) | Writes a GitHub README with its own banner, a tested example and no dead links. It wrote this one |
| Numbers | [`/obs`](skills/obs/SKILL.md) | Measures success, retries, time and cost for each agent |
|  | [`/month`](skills/month/SKILL.md) | Turns your last 30 days into one private page: what went well and what slowed you down |
| Upkeep | [`/tune-up`](skills/tune-up/SKILL.md) | Finds unused skills, dead hooks and rules that do not help. Scans a skill from a stranger before you install it |
|  | [`/move-in`](skills/move-in/SKILL.md) | Brings the setup you already have over to this one, with a backup |

[![The workflow map: ten rings for the ten layers, with every skill as a wrapped sweet](docs/workflow-map.png)](https://claude.ai/artifact/Jn7f4gkxTnmb8AHPmoG1ZL)

[Open the interactive map](https://claude.ai/artifact/Jn7f4gkxTnmb8AHPmoG1ZL): pick a kind of task and see which skills run, in order. The same page is in [docs/workflow-map.html](docs/workflow-map.html), to open from a copy of this repository.

## Workflows

A workflow runs a whole project. It puts the skills in order, adds fixed checks at set times, and knows the mistakes of earlier runs. Each one has its own command, `/workflow-` and the kind of project. Type it, or say what you are doing: "we are entering a chess engine contest".

| Type | Use it for |
|---|---|
| [`/workflow-competitive-bot`](skills/workflow-competitive-bot/SKILL.md) | A contest that scores a program: poker bots, chess engines, trading bots, Kaggle, optimisation |
| [`/workflow-new`](skills/workflow-new/SKILL.md) | Making the next workflow from a project you finished |

### `/workflow-competitive-bot`, stage by stage

| | Stage | Skill | What happens |
|---|---|---|---|
| 1 | Rules | [`/kickoff`](skills/kickoff/SKILL.md) | Reads scoring, deadline and upload limits on the official page |
| 2 | First entry | | Uploads the simplest legal program, so real results start to arrive |
| 3 | Data | [`/scrappy`](skills/scrappy/SKILL.md) | Saves every log, and looks at the best rivals and at past winners |
| 4 | Exact answers | | Lists what can be computed from the logs, and uses that first |
| 5 | Test bench | [`/check`](skills/check/SKILL.md) | Compares versions on the same conditions against many opponents |
| 6 | Core and live attacker | [`/check`](skills/check/SKILL.md) | A second program keeps learning only to beat yours, and [what it finds](skills/workflow-competitive-bot/live-attacker.md) goes back into training |
| 7 | Ideas | [`/orchestrate`](skills/orchestrate/SKILL.md) | Tries the open ideas at once, the largest first |
| 8 | Each release | [`/interrogate`](skills/interrogate/SKILL.md) | Other models look for bugs before the long matches run |
| 9 | Last hour | [`/orchestrate`](skills/orchestrate/SKILL.md) | Nothing changes any more. The version with the best evidence stays live |
| 10 | Lessons | [`/workflow-competitive-bot`](skills/workflow-new/shared.md) | Writes down what cost the most, for the next run |

### Add your own

Finish a project first, then type `/workflow-new`. It reads the project's log and writes a new command, such as `/workflow-hackathon`, with the stages, the fixed checks and the known mistakes. After each later run, say "add the lessons from this run". General lessons go into the file. Names and numbers stay on your computer, in `~/.candy-skills/lessons/`.

## What it looks like

The layers that count things are plain scripts, so they cost no tokens to think. This is `/frontend` looking at a page:

```
contrast 1.9 | p.g "Pale text" | everywhere
link goes nowhere | a "x" | everywhere
moves although reduced motion is on | 1 endless animations | 1440
scrolls sideways | div.w "wide" | everywhere
text stays invisible | p.h "Hidden" | everywhere
```

And this is one adversary of `/check` on a small shop with 8 planted bugs. It found all 8, each with a script that proves it. Three of its lines:

```
proofs/1_logout.py       BUG: the token still authenticates immediately after logout
proofs/5_cancel_owner.py BUG: bob cancelled alice's order and restored stock
proofs/2_pagination.py   BUG: page sizes are [1, 1], expected [2, 1]
```

## Sized for a subscription

The best public workflows assume a company's token budget. These skills keep the method and change the size: six different models instead of a hundred copies of one. A low-risk change gets no extra reviewer, a normal one gets one, a large and risky one three, a release six.

The five skills that start only when typed add nothing to the context until then.

## In a Claude project or the cloud

A plugin that you install on your computer stays on your computer. Threads of a project in the Claude app that run in the cloud do not see it. Two steps bring it there:

1. Open [claude.ai/customize/plugins](https://claude.ai/customize/plugins), choose **Add**, then **Add marketplace**, enter `CandyButcher27/candy-skills`, and add the plugin. This is needed once for your account, and new threads load it.
2. Put the text from [docs/project-instructions.md](docs/project-instructions.md) into **Project settings > General > Project instructions**. It tells each thread to pick a skill before it starts, and where to read them if the plugin is missing.

## Add the lookups

`/scrappy` needs the [scrappy](https://github.com/CandyButcher27/scrappy) server, added once:

```
uvx --from git+https://github.com/CandyButcher27/scrappy scrappy setup
claude mcp add --scope user scrappy -- uvx --from git+https://github.com/CandyButcher27/scrappy scrappy mcp
```

`/obs` reads the logs through [agent-obs](https://github.com/CandyButcher27/agent-obs), which runs on Windows: `npm install -g obs-agents`.

## Limits

- `/orchestrate` and the deep checks spend real quota. They stop at 95% of a Codex limit, but they do not know your Claude limit in advance.
- Codex, Gemini and Copilot send the code they read to their makers. The skills ask before the first run in a repository.
- The three scans go only into a repository where you ask for them, or into a new project that `/kickoff` sets up. In a private one they use your GitHub Actions minutes.
- "Nothing found" covers what ran, not the whole program.
- `/pixi` works best with a gallery of references that is not public. Without it, it searches for new ones.

## Credits

Much of this stands on public work, above all pstack by Lauren Tan and Cloudflare's security skill. [NOTICE.md](NOTICE.md) lists every source and its licence. `sources.json` pins the versions, and `/tune-up` tells you when one of them changed.

Earlier versions of this repository were four plugins (`mimi`, `vera`, `scrappy`, `pixi`). Remove those before you install this one. `/check` and `/fix-bug` replace `vera`.

MIT, see [LICENSE](LICENSE).
