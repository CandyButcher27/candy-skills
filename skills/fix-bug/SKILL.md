---
name: fix-bug
description: Find the root cause of a bug and fix it, with a run that shows the bug before and its absence after. Use for "debug this", "why does this fail", a pasted error, a failing or flaky test, wrong output, slowness, a client report, or a fix that did not hold.
---

# Fix a bug

Built on pstack's bug-fix playbook and `tdd`, and on the talk about a bot that checks reports first (Lauren Tan, MIT). Every line that ships traces to something you saw happen. A change that "might help" is a guess and does not ship.

If `mimi/ISSUES.md` exists, search it for the symptom first.

## 0. Somebody else's report: try it before you believe it

For a client message, a screenshot, a user's sentence, or an old issue. Change no code in this step.

1. Take from the report what they did, with which file or record, what they saw, when, and on which version. A screenshot or log beats the sentence beside it. Mark what is missing.
2. Repeat exactly that in the running app: through the project's `verify-*` skill if there is one, else through the same entry a user takes, with **their** file. Go all the way to what they looked at: a part below the screen can pass while the screen says it failed. Look at the result yourself, not at the app's own "done". Only a made-up file: say so, it proves less. Test data and test accounts, never the client's live system.
3. Try the version they had, then the newest one. For every item they name, not one of them: "47 files fail" is 47 checks.
4. Say one verdict for each item, with the output that shows it:

| Verdict | It means | Next |
|---|---|---|
| **Still broken** | fails on the newest version | step 1; you hold the command already |
| **Already fixed** | failed on theirs, works on the newest | name the commit that fixed it; they need the update, not a fix |
| **Works as built** | same on both, and the code means it | tell the user; changing it is a decision, not a bug |
| **Their setup** | fails only without something their machine lacks: hide that program or setting here to show it | say what to install or change there |
| **Cannot repeat** | works on both, or their file is missing | list what you tried and the one thing to ask for |

A run on their version that does not fail means "already fixed" is unproven: that is "cannot repeat".

## 1. Get one command that fails

This is most of the work. Read the whole error, then take the cheapest command that shows the user's exact symptom with the same answer every time, in seconds: a failing test, a script against the real code, a replayed request, old version against new, `git bisect run`. For a bug that comes and goes, repeat it or add load until it fails often. For slowness the command measures time. `find-polluter.sh` finds the test that breaks another one; `condition-based-waiting.md` is for tests that fail on timing.

No such command after real attempts: stop. Say what you tried and ask for exactly what is missing. Do not guess a fix.

## 2. Find the cause

- Cut input and settings one at a time while it still fails.
- Write 3 to 5 possible causes, each with what you would see if it were true. Take the split that rules out the most, run it, and go on. Change one thing at a time.
- Between components print what goes in and what comes out. A part that "does nothing" may hide an error. Mark temporary lines `DEBUG-TMP` and remove them.
- When this means reading many files, send the `debugger` agent.

The cause is the first place where the code did something wrong, not the place where it showed. May the bad state exist at all? If not, a check, a retry or a default there only hides the bug.

## 3. Fix it

1. Turn the small case into a test where the real bug happens, and watch it fail. If a test would mostly test mocks or need a large setup, keep the script instead and say so.
2. Make one fix at the cause, with no other cleanup. If evidence rules out an idea, revert what it led to.
3. Search for the same fault in every caller and every copy of the pattern. Fix those that are the same bug. List the rest.

## 4. Check it

Run the command from step 1 on the original case, the new test, one normal use, and the project's tests. Then `../blast-radius/SKILL.md` on the fix. When a mistake there could lose data, leak data, cost money or lock people out, let **one** adversary from another model try to break the fix, with `../interrogate/brief.md`. One, not a panel: the change is small, and you already hold its repro.

Two failed fixes: write down what both assumed, and test that. Three: the design is probably wrong. Stop and say so.

For several accepted findings send one `patcher` agent for each. Read every diff.

## Report

What was broken, the cause with `file:line`, the fix, and the failing and passing output. For a client report start with the verdict, and add two or three sentences they can forward. With `mimi/`, add the bug to `mimi/ISSUES.md`. If the same kind of mistake has now happened twice, propose the lint, type or test that makes it impossible.
