---
name: verify-app
description: Give a project its own scripted way to start the real app, use it like a user, and keep the evidence. Use for "/verify-app", "teach agents to use my app", or when nobody can prove that a feature works except by hand.
---

# Verify the app

Adapted from pstack's `create-verification-skill` (Lauren Tan, MIT). You write `.claude/skills/verify-<app>/SKILL.md` in the project, for an agent that has never seen the app.

## 1. Ask the repository, not the user

- **Surface:** what does a user touch: web page, command line, desktop app, API, library?
- **Run:** the documented start command, ports, settings, test data, login.
- **Drive:** what exists already, such as Playwright tests or HTTP endpoints. Only then a browser, a terminal session or plain HTTP.
- **Observe:** screenshots, output, response bodies, logs, exit codes, database rows.
- **Isolate:** can two copies run side by side? If not, say so in the skill.

If the app does not start as it is, fix or report that first.

## 2. Write the skill

Frontmatter with a name and a description that says when to use it. Then, with real commands and no placeholders:

- **Launch:** the exact command, from an empty data folder, and the sign that it is usable, not only running. How to stop it.
- **Doctor:** one read-only check that this copy is worth testing: right version, our port, login valid.
- **Drive:** stable handles: labels, routes, prompts. No coordinates.
- **Evidence:** the action and the state after it, plus side effects such as files and rows. Where it is kept.
- **Cleanup:** stop what the run started, by process id. Keep the evidence.
- **Features:** the 3 to 5 most important ones: what it is, how a user gets there, how to drive it, what proves it works, what goes wrong.

End the features part with this rule, so that it reaches every agent that opens the skill: "Changed what a user sees or does? Update that feature's lines in the same commit. New important feature: add it. Removed: delete it."

Test accounts and test data only. No real passwords in the file.

### Practice mode, when the app calls something paid, slow or live

Agents stop testing when each run costs money. Give the app a second way to run, on saved answers:

- **One switch**, such as `PRACTICE=1`, read at the one place where the app talks to that service. Off by default. In practice mode a call without a saved answer fails with a clear message. It never falls through to the real service.
- **Saved answers** come from real calls, kept in the repository's test data. Make few, and take out keys, names and personal data. Include an empty answer, an error and a slow one: real runs seldom show them.
- **The screen says so** ("practice data"), so that nobody takes it for a real result. It must be impossible to switch on in production.
- **Prove it:** run one feature in practice mode with the key removed. It works, and the bill does not move.
- **One real run at the end** of a piece of work, because saved answers grow old. When it differs from the saved answer, save the new one.

An app that already has test doubles or a provider's own test mode: use those and add nothing.

## 3. Prove the skill

Follow its own text once from start to end: launch, doctor, one feature, evidence, cleanup. The evidence must still be there afterwards. A skill that never ran is a draft. Put anything heavy on GitHub Actions.

## 4. Keep it right

A map that is wrong sends every later agent the wrong way. When the skill exists already, compare it with the app: `git log -1 --format=%h -- .claude/skills/verify-<app>` gives its last change, `git log --oneline <that>..HEAD` what came after. Drive only the features those commits touch, correct their lines, and say which ones were wrong.

With a proven skill, agents may merge their own pull requests here, under the conditions in `../orchestrate/SKILL.md`, section 3. Tell the user that.
