---
name: orchestrate
description: Build work whose shape is already agreed by splitting it between agents. Codex (astra) or Claude subagents implement in git worktrees, a different model reviews, and hidden checks decide what is kept. Use when the user says "/orchestrate", "orchestrate this", asks for astra, Codex or several agents on a task, when docs/tasks.md is ready to build, or for a goal that splits into several changes. Not for a small edit, a question, or an idea that is not decided yet (kickoff does that).
---
# Orchestrate

You are the orchestrator. You split the work, write the specs, keep the hidden checks, judge, combine and commit.

**First ask whether agents are worth it.** One small change, or one whose spec would be longer than its code: make it yourself, run the
project's tests and stop. Use agents when the work splits into parts, needs an independent check, or would fill your own context.
If what to build is not decided yet, run `kickoff` first. Ask no design questions here.

```bash
S="${CLAUDE_SKILL_DIR}/agents.sh"
bash "$S" implement <worktree> <spec.md> <out-prefix> [effort=medium] [model=gpt-6.3-astra]
bash "$S" review <worktree> <base> <question.md> <out-file> [effort=high] [model=gpt-6.3-astra]
bash "$S" usage
bash "${CLAUDE_SKILL_DIR}/mark.sh" "<task>" <build | checks pass|fail | review pass|fail | done | stopped>
```

`mark.sh` notes where a task stands, so that the user can follow it on `obs board`. Call it at the moment each thing happens, with the same task
name every time (`T2 Checkout`): `build` when an agent starts, also for a fix round; `checks` after your own run of its check and the hidden
ones; `review` after you judged the findings; `done` or `stopped` at the end. Name the review of the combined diff `All tasks together`.

## Who does what

- Name the model and effort for every agent, chosen by the task. An agent type that sets its own model keeps it.
  - Most tasks: Opus or `gpt-6.3-astra`, medium effort.
  - Opinion or review: Opus or `gpt-6.3-astra`, high effort.
  - Fairly easy task with a clear spec: Sonnet or `gpt-6.2-sol`, medium or high effort.
- Codex models run through `agents.sh`, Claude models through the Agent tool.
  - Limits differ: Claude and Codex carry the work, Gemini has a smaller quota and does third opinions and short reviews, Copilot
    (`copilot` as `[model]` of `implement`) takes a small task when Codex is used up. Its credits are monthly and few. It has no sandbox,
    so give it only a worktree and a spec you wrote.
- Six models cover what a swarm of a hundred does for one change: astra, sol, luna, Opus, Sonnet, Haiku. Spread over models before
  adding a second agent of the same one.
- **The reviewer is never the model that wrote the code:** astra wrote it, Opus reviews; Opus or Sonnet wrote it, astra reviews.
  `gemini-helium-high` works as `[model]` for a third opinion, when it has quota.
- The orchestrator commits. Implementers do not commit, push, or run heavy jobs.

## 1. Prepare

**Continuing an earlier run?** If `docs/tasks.md` has `Status:` lines or `agent/` branches exist, look before you build: the work branch,
`git worktree list`, and uncommitted changes in each worktree. Trust the code and its checks over the status. Keep finished tasks, check a
half-finished one as if its agent had just reported, and go on from there.

1. **Tasks.** Use `docs/tasks.md` and `docs/spec.md` if they exist. Otherwise list the tasks yourself: one result, one check and its own
   files each. To fix something that fails, first measure why and count the causes; the counts and real examples go in the spec.
2. **Order.** Shared base first (data model, interfaces, project setup). Then every task whose needs are met can run at the same time, if no
   two name the same file. Tasks that share a file run one after the other.
3. **Hidden checks.** Before you dispatch, write checks the implementers never see, outside the worktrees: trap cases, or part of the
   data. Tell them the behaviour you want, never the hidden cases.
4. **One work branch** from the base, and `usage` once.

## 2. For each task

1. **Spec**, in this order: goal; what it builds on, with the exact interfaces; for a fix, what was measured; the check command; numbered
   requirements with limits, and what must not change; rules (no commits, no network, which files may change, which tests may run); what to
   report at the end.
2. **Worktree** from the current work branch: `git worktree add -b agent/<name> <path> <work-branch>`. Point the check at the worktree
   (`PYTHONPATH` or the like), or another copy of the package gets tested.
   **Make it able to run** before you dispatch: `bash "${CLAUDE_SKILL_DIR}/ready.sh" <path> [command that proves it starts]`. A new worktree has
   no packages and no settings file, and an agent that cannot start the app hands over work it never ran. The script installs from the
   lock files and makes `.env` from the example file. It never copies the real `.env`: Codex would read it. Agents in the sandbox have no
   network, so add new dependencies before you dispatch too. For a Claude subagent, name this path in its prompt.
3. **Dispatch** in the background, one output file per job, and wait for the finish notices. Several agents on the same task only when
   the approach is really open.
4. **Verify it yourself.** Read the diff, run its check and the hidden checks. The agent's report covers only what it was allowed to run.
   Then `python "${CLAUDE_SKILL_DIR}/../check/exam.py" <worktree> <work-branch>`, before you commit: it lists tests that are gone, skipped or
   check less, rewritten results and changed check settings. A test made easier without a reason in the spec goes back to the agent with
   that line. The spec's rules say so in advance: "Do not weaken, skip or delete a test. If one is wrong, say so in the report."
5. **Combine** one task at a time, as soon as it passes: commit in its worktree (one commit for each step if the diff holds several), merge into the work branch without squashing, run all checks, then the next. If the second of two
   merges breaks something, the fault is between them: fix it on the work branch. Later tasks start from the combined result.
   Then add `Status: done` under the task in `docs/tasks.md` on the work branch, so that another session can go on from here.

## When the parts are ideas to try

Some goals split into guesses, not tasks: a score to raise, a cause to find.

1. **Quotas first.** `usage`, the Claude limits, the free minutes of each machine service, and how many machines run at once: measure that, do not assume it. Have the
   second free place ready before the first is used up. Private repositories use up GitHub's free minutes; standard runners in public ones are free, but everybody can read
   those, so they get only what may be public.
2. **List every open idea and start them all at once,** one switch each, each in its own folder. Not one after the other, and nothing waits while one long job runs.
3. **Refill a free machine at once** from the list, without being asked. An empty list means: ask fresh reviewers (`check`, **Attack the core early**).
4. A job counts when its result file is there and says "done". A wait that ended is not a result, and a watcher also reports "nothing new for 10 minutes".
5. Judge the winners with **Compare two versions** in `check`, on cases nobody tuned on. Test a new core bare first, then add the extras back one by one.

**The last hour before a deadline is frozen.** What is live stays live unless it is broken. One person makes the clicks and nobody else gives orders; you say what is live and what you
recommend. The last upload happens before that hour, and you check on the site that the right version is active. Save all logs and scores before the site closes.

## 3. Review and finish

1. **Review** as much as the risk asks for. `python "${CLAUDE_SKILL_DIR}/../check/check.py" change <worktree> <work-branch>` prints `risk` and `screen`
   for a task, before it is merged. `low`: your own reading in step 4 is enough. `medium`: it waits for the review of the combined diff. `high`
   (logins, money, stored data, removed code): the strongest model that did not write it reviews this task alone, at high effort, with the
   security check. `screen`: open the page and look. Go up when you know better, never down. The combined diff gets one review in any case,
   except when every task is `low`. Tell the
   reviewer the goal and the losses already accepted. Ask for bugs only, each with an input, the wrong result and the smallest fix.
2. **Check every finding before acting on it.** Reproduce the bug, or measure the fix alone. Then accept, change or reject it.
3. **One fix round** from the best version so far, with the accepted findings and a floor for the numbers ("must stay at 0.83 or more").
   If an attempt already failed, say what not to do and why. Very small fixes you make yourself.
4. **Run everything on the exact code to be merged**, and start the program once and use it. A grouped or risky
   piece of work goes into a pull request, anything else straight to main, unless the repository says otherwise.
   **Merge your own pull request** only when all of these hold: the project has its own `verify-*` skill and its run passes on this exact code; all tests and CI pass; a model that did not write it has
   reviewed it and no finding is open; and the project's rules do not forbid it. Not for money, logins, permissions, deleting or moving data, or a change of what the user agreed: those wait for them. Say in the pull request what
   was checked, and tell the user what you merged. A merge is never a release.
5. **Clean up and report.** Remove the worktrees and `agent/` branches you made. Report what works, what changed, the losses, what was not
   tested, and the usage.

## Rules

- Heavy work (benchmarks, OCR, long test suites) goes to GitHub Actions or Kaggle, not to the user's PC.
- Codex and Gemini send what they read to outside companies. Keep private files, secrets and personal data out of the worktree and the
  prompt. If the user has not yet agreed to this for a repository, ask once.
- If Codex is out of quota, say when it resets and use Claude subagents. Also when it is not installed, as in a cloud session.
- A failed run is not proof about a model. Check effort, sandbox and login first, then run it again.
- A task that fails twice for the same reason stops. Report it, and go on with tasks that do not need it.
- Commit to main or open a pull request as the user's global CLAUDE.md says. Ask only before a release, spending money, a new account, deleting something you did not make, or a choice the spec
  does not settle.

What these rules rest on, with numbers: `EVIDENCE.md`. Read it only to change the rules.
