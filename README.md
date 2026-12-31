<img src="docs/banner.png" alt="candy-skills: ten layers for building software with coding agents" width="100%">

# candy-skills

A coding agent writes code quickly and then forgets, guesses, and says "done" too early. This plugin gives Claude Code one skill for each of those moments, from the first idea to the README.

[![Checks](https://github.com/CandyButcher27/candy-skills/actions/workflows/checks.yml/badge.svg)](https://github.com/CandyButcher27/candy-skills/actions/workflows/checks.yml)
[![Last commit](https://img.shields.io/github/last-commit/CandyButcher27/candy-skills)](https://github.com/CandyButcher27/candy-skills/commits/main)
[![Repository size](https://img.shields.io/github/repo-size/CandyButcher27/candy-skills)](https://github.com/CandyButcher27/candy-skills)
[![Licence](https://img.shields.io/github/license/CandyButcher27/candy-skills)](LICENSE)

## Install

```
/plugin marketplace add CandyButcher27/candy-skills
/plugin install candy-skills@candy-skills
```

Then type `/check` in a project with an unpushed change, or `/kickoff` with an idea.

Already have your own skills, agents and rules? Type `/move-in` first. It reads your setup and how often you use each part, then shows what stays, what merges and what gets replaced. It changes nothing before your yes, and the backup it makes puts everything back.

You need Claude Code, Git and Python 3.11 or newer. The rest is optional and each skill says when it is missing: [uv](https://docs.astral.sh/uv/) for screenshots, the Codex and Gemini command line tools for second opinions, `gh` for GitHub, Node.js for the security review. It is developed on Windows with Git Bash.

## In a Claude project or the cloud

A plugin that you install on your computer stays on your computer. Threads of a project in the Claude app that run in the cloud do not see it. Two steps bring it there:

1. Open [claude.ai/customize/plugins](https://claude.ai/customize/plugins), choose **Add**, then **Add marketplace**, enter `CandyButcher27/candy-skills`, and add the plugin. This is needed once for your account, and new threads load it.
2. Put the text from [docs/project-instructions.md](docs/project-instructions.md) into **Project settings > General > Project instructions**. It tells each thread to pick a skill before it starts, and where to read them if the plugin is missing.

## The ten layers

| Layer | Type | What you get |
|---|---|---|
| Idea | `/kickoff` | Questions in rounds, similar projects, an architecture that fits the size, then a spec and a task list |
| Whole projects | `/workflow` | One kind of project from start to end: the skills in order, fixed checks, and the mistakes of earlier runs. The first is for competitions that score a program. After each run its lessons go in, so the next one starts further |
| Build | `/orchestrate`, `/good-night` | Work split between Claude, Codex, Gemini and Copilot in separate worktrees, reviewed by a model that did not write it. `/good-night` goes on until the goal is reached |
| Memory | `/mimi-start`, `/mimi-close` | A `mimi/` folder with state, past bugs and decisions, and a short CLAUDE.md that is checked for dead paths |
| Search | `/scrappy` | Web and social lookups that come back as ten lines with links, not as page dumps |
| Testing | `/check`, `/fix-bug` | A router that picks the test your change needs. A finding counts only after a run proves it. A bug report is tried in the app before any code changes. A test that was made easier to pass is shown |
| Security | `/security-audit`, `/security-checks` | Cloudflare's audit when you ask for it, and three scans on GitHub that run on every push: leaked keys, packages with known holes, common code mistakes |
| Frontend | `/frontend`, `/pixi` | A design direction before code, then screenshots in two sizes and two themes with contrast, labels and overflow checked |
| README | `/readme` | A banner made for the project, a text without filler, and a checker for dead links |
| Observability | `/obs`, `/month` | Success, retries, time, tokens and cost for each agent, stored and compared with last time. `/month` turns your last 30 days into one private page: what went well, what slowed the work and why, and what Claude suggests |
| Upkeep | `/tune-up`, `/move-in` | Unused skills, old sources, dead hooks, and repositories that are hard for agents to read. Scans a stranger's skill before you install it, finds what you keep correcting, and tests whether a rule helps. `/move-in` brings an older setup over |

[![The workflow map: ten rings for the ten layers, with every skill as a wrapped sweet](docs/workflow-map.png)](https://claude.ai/artifact/Jn7f4gkxTnmb8AHPmoG1ZL)

[Open the interactive map](https://claude.ai/artifact/Jn7f4gkxTnmb8AHPmoG1ZL): pick a kind of task and see which skills run, in order. The same page is in [docs/workflow-map.html](docs/workflow-map.html), to open from a copy of this repository.

Testing has more tools that load only when they are needed: `/interrogate`, `/blast-radius`, `/prove`, `/verify-app` and `/no-comments`.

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

Skills that you call by name add nothing to the context until you type them.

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
