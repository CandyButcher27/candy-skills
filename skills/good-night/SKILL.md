---
name: good-night
description: Work without the user until the agreed goal is reached. Builds a whole project from its task list, or improves a measured number round by round. It does not end at a time of day. Use when the user types /good-night, optionally with a goal.
disable-model-invocation: true
---

# good-night

The user is leaving. Work without them until the goal is reached. Typing this command approves the agreed goal and plan, and nothing beyond them.

**The goal ends the work, not the clock.** It may take one hour or three days. Never stop, cut or skip work because of the time, and never treat a finished list of
steps as the end. The work ends only when:
1. the goal is reached and checked, or
2. every idea worth trying was tried and failed its check, or
3. everything left needs the user (a decision, a login, money, a release), or
4. the user says stop.

An empty quota is a pause, not an end.

## 1. Before they leave (a few minutes)

1. **Find the goal:** the arguments, else what was agreed in this conversation, else `docs/tasks.md`, else `Next 3` in `mimi/STATE.md`. An idea that is not designed yet
   needs `kickoff` first, while the user is still here: say so and stop.
2. **Say which kind it is:**
   - **Build:** every task in `docs/tasks.md` is done, and the finished program does everything in `docs/spec.md`. If there is a spec but no task list, write the list now.
   - **Improve:** a number that a test can refute ("captions F1 at least 0.90 on the hidden papers, search not worse"), with today's value beside it.
3. **Read the standing rules:** `CLAUDE.md`, `CLAUDE.local.md` and the memory. They say where heavy work runs and what may be merged.
4. **Check what can stop the work:**
   - Limits: `~/.claude/usage-limits.json` (5-hour and 7-day) and `bash "${CLAUDE_SKILL_DIR}/../orchestrate/agents.sh" usage`. Tell the user if the weekly limit will probably not be
     enough, and when it resets.
   - Sleep: on Windows start `powershell -NoProfile -ExecutionPolicy Bypass -File "${CLAUDE_SKILL_DIR}/awake.ps1"` in the background and stop it at the end. It cannot help
     against a closed lid or an empty battery: ask the user to leave the lid open and the charger in.
   - Logins the work needs (`gh auth status`, Kaggle), a clean start in git, free disk space.
5. **Ask everything only the user can decide**, at once, in one message. With no answer, take the choice that can be undone, and write it down.
6. **Write the run file** `mimi/logs/good-night-<date>.md` (run `mimi-start` first if there is no `mimi/`): goal, kind, first steps, keep rule and stop rule, assumptions, then an empty
   `## Log`. Put its path under `Open threads` in `mimi/STATE.md`, so that any new session finds it.
7. **Tell the user** in a few lines: the goal, the first steps, and what could block the work. Then start.

If a run file with an unfinished goal exists, continue it: read its log, check what is really there, and go on.

## 2. Work

Tasks, agents, worktrees, hidden checks, review and commits: follow the `orchestrate` skill. Only what differs when nobody is watching is written here.

**Build**
1. Build all tasks as `orchestrate` says.
2. When the last one is done, go through `docs/spec.md` line by line and use the finished program like a user would. Tests alone do not count.
3. Whatever is missing, wrong or breaks becomes a new task in `docs/tasks.md`. Build it and check again.
4. The goal is reached when one full pass over the spec finds nothing. Add no features that the spec does not name.

**Improve**, repeat:
1. Measure where it stands against the goal.
2. Find the largest cause of the gap, from counted failures, not from a guess.
3. Try the open ideas for it at once, one change in each (`orchestrate`, **When the parts are ideas to try**), with a keep rule and a stop rule fixed before the run.
4. Judge it on data the change was not tuned on. Keep it, or drop it and log why. A result that misses its keep rule is not kept, however close, and the rule does not move
   afterwards.
5. Plan the next round from what was learned.

Do not score the same hidden data every round, or it stops being hidden: tune on other data and use the hidden data only for a change that is ready. Two rounds in a row that gain
only on tuning data mean: change the approach or get new data.

**Always**
- After each step add one line to the log: result, branch, run id, next action. A new session must be able to go on from the log alone.
- Smoke test on one item and read its output before scaling. Look for failed or lost items before reading any score.
- Commit each finished piece on its own, on the work branch, as soon as it is done. Never leave finished work uncommitted over a long wait.
- Start long jobs in the background and go on with the next independent step.
- A step that fails twice for the same reason is logged and left. Go on with what does not need it.
- **Limits:** look after each step. Above 80% of the 5-hour limit or 95% of the weekly one, commit, log, and wait for the reset with a scheduled wake-up that repeats until then. Only
  cloud jobs and agents with quota left go on. If the weekly reset is more than a day away, still wait, and say so in the log.

## 3. Never without a yes from the user in this conversation

Releases and publishing, spending money, deleting what you did not make, sending private files or data to a new service, changing accounts or permissions, messages to other people,
merging into main unless the standing rules allow it. A denied action stays denied: log it and do other work.

## 4. When the user returns, or the work ends

If the user comes back before the goal is reached, report where it stands in a few lines and keep going. At the real end:

1. Finish or save what still runs. Stop `awake.ps1` and everything else you started. Remove only worktrees and files you made.
2. Run every step of the `mimi-close` skill (read `${CLAUDE_SKILL_DIR}/../mimi-close/SKILL.md` if it cannot be called) until its check is clean. The run file stays, its line under `Open threads` goes.
3. Report in under a page: is the goal reached, and how that was checked; what was built or changed; what failed; what was not tested; mistakes; and the decisions that wait for the
   user. Use the `progress` skill only when the user wants a longer record.
