---
name: check
description: Testing layer. Picks the right check for the situation and runs it - a finished change before a push, a risky small diff, a bug report, rules that must always hold, a daily read of unread code. Use for "/check", "check this before I push", "is this safe to push", "find bugs in this", "test this properly", "is this finished", "doubt this decision", "adversarial review", "get a second opinion", or "what could this break".
---

# Check

You choose the check. Take the first row that fits and read only that skill's file. Every path below is relative to this folder.

| Situation | Skill |
|---|---|
| Something is broken: an error, a failing test, a wrong result, a client report | `../fix-bug/SKILL.md` |
| A finished change, before a push | the steps under **Before a push** |
| "What could this break", or a small diff in shared code | `../blast-radius/SKILL.md` |
| "Tear this apart", "adversarial review", a second opinion, or a design or plan to challenge | `../interrogate/SKILL.md` |
| A decision that is expensive to get wrong: money, logins, data that cannot come back, a migration | `doubt.md`, before you build on it |
| "Is it finished?", or the last task of a product is done | `../kickoff/finished.md`, line by line, in the real app |
| "Is the new version better", or any test that compares two versions by a score | **Compare two versions** |
| Long work that rests on one core part: a model, a strategy, a data source, an algorithm | **Attack the core early** |
| Logic where every input or order of actions matters: parsing, scoring, permissions, money, sessions, concurrency | `../prove/SKILL.md` |
| The project has no scripted way to use the real app | `../verify-app/SKILL.md`, once, then use what it made |
| "Check my repo a bit every day" | **Daily read** |
| "Scan every push", leaked keys, packages with known holes | `../security-checks/SKILL.md` |
| "Security audit" of a whole repository | `../security-audit/SKILL.md`, after the user agrees to its estimate |

## Before a push

```bash
C="${CLAUDE_SKILL_DIR}/check.py"
python "$C" change <repo> [base]
```

1. **Free checks.** The project's own tests and type checks, then `gitleaks git --redact` on the new commits and `semgrep scan --config p/default --metrics=off --baseline-commit <base>`, where those tools exist. A failing test is the first bug.
2. **Is the exam still honest?** `python "${CLAUDE_SKILL_DIR}/exam.py" <repo> [base]` compares every test with its version before the change.
   - `weakened` (a test gone, skipped, or checking less): not safe to push until you have read it. Fine when the request itself removes that behaviour, or when the new check is as strict (four checks merged into one). Say which.
   - `changed`: read each pair. Did the wanted behaviour change, or was the answer fitted to the code? When you cannot tell, run the old test on the new code: `git checkout <base> -- <test file>`, run it, `git checkout HEAD -- <test file>`. Commit first, or your version of the test is lost.
   - `muted` and `checks`: each one needs a reason. Judge the change by the checks as they were at the base.
3. **Depth.** `change` prints a level, the risk, the reasons, and whether security matters.
   - `none`: read the diff for a wrong setting or link. Done.
   - `small`: read the diff and its callers. For each reason it names, do `blast-radius` on that one point.
   - `large`: `interrogate`. Meanwhile use the real program the way a user does and compare it with `docs/spec.md`, `docs/PRODUCT.md` or the request.
   The `risk` decides who reviews. `interrogate` uses this table too:

   | `risk` | Reviewer |
   |---|---|
   | `low` | You, once. No agent |
   | `medium` | One, of another model than the one that wrote it, at medium effort |
   | `high`: logins, money, stored data, removed code | The strongest model that did not write it, at high effort, and the security check |
   | `high` and `large` | Three: astra, sol and Claude Opus, and the security check |
   | "Deep", or before a release | Six: astra, sol, luna, and Claude Opus, Sonnet and Haiku |

   `"screen": true`: also open the page and look, at a wide and a narrow size. A script guesses the risk from words and file names. When you know better, go up, never down.
4. **Security.** When it prints `"secure": true`, also run `python "$C" secure <repo> [base]` in the background, even for one line. It is Cloudflare's diff review with one agent. "Not a pass" means not checked.
   No `.github/workflows/security.yml` in a repository on GitHub: offer `security-checks` in one line of the report. Add nothing unasked.
5. **Verdict:** `safe to push`, or `not yet` with the bugs that block. Fix accepted bugs with `fix-bug`, then check the fixes once more. Two rounds at most.

## Compare two versions

1. **Can this test show a change that small?** Do it before the first run. Take the spread of one result (`sd`) and the change you hope for (`d`). Two separate
   groups need about `8 * (sd / d)^2` results each; the same cases played by both versions need about `4 * (sd / d)^2`, with `sd` of the
   differences, which is usually much smaller. More than you can run: do not run it. Test several small changes together, look for a larger one, or measure
   the changed decision itself on real cases.
2. **Same conditions for both:** the same inputs, seeds or cards, swapped sides, the same hours. A score from this morning is no yardstick for tonight.
3. **Many different opponents or cases,** from real data where there is any, and never only the version before. Cases you wrote yourself share your habits and
   miss what you missed. Show the result for each kind: an average hides a new hole.
4. **Keep a set nobody tuned on,** and use it only for the winner. Fix the number that decides before the run. Old recordings may rank ideas; only a new run accepts one.
5. Report the change with its margin. "Level" is a result. An early peak is not.

## Attack the core early

Everything built later stands on the core, so it is tested first, not last.

- As soon as the core runs: build the cheapest thing that beats it on purpose (an attacker, the worst inputs, the simplest rival) and write down by how much. Ask "which simple opponent
  farms this?" and play that one.
- **Keep the attacker until the release.** Run it again after each change to the core, feed what it finds back into the build, and keep each case as a test. A contest entry needs more: an attacker
  that keeps learning, `../workflow-competitive-bot/live-attacker.md`.
- **Fresh reviewers at fixed times:** at the first working version, at each third of the time, and before the last release. They get the goal and the data, not your ideas so far.
  Ask for bugs and for the largest thing not tried.
- A finding counts after a run shows it, and so does a "no": answer a reviewer's no with the measurement and ask once more. Models find bugs well and
  predict scores badly, so no vote decides what ships.

## Daily read

One reading finds some bugs and misses others, so the script remembers which model read which version of each file.

```bash
python "$C" status <repo>
python "$C" look <repo> next 6     # the most risky files nobody has read
python "$C" look <repo> again 3    # second reading by another model
```

Judge the reports with the rules in `../interrogate/SKILL.md`. Report bugs; fix those the user picks.

## Limits

Commands that start agents run in the background. They stop at 95% of a Codex limit. Then let a Claude agent do that part with `../interrogate/brief.md`, or for security with `../security-audit/SKILL.md`, and say so. Codex sends what it reads to OpenAI. The script leaves out `.env`, keys, databases and documents; still ask once per repository before the first run, and remember the answer.

## Report

For each bug: what was wrong, `file:line`, and the run that proves it. Then what is still open and what was not checked. "Nothing found" covers only what ran.
