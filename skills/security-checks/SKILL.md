---
name: security-checks
description: Give a repository security checks that run by themselves on GitHub - leaked keys (Gitleaks), known holes in packages (Dependabot) and common code mistakes (Semgrep). Use for "/security-checks", "add the security checks", "scan every push", "watch my dependencies", or when a new project gets its GitHub repository. For a review by an agent use security-audit.
---

# Security checks

`security-audit` thinks, but only when someone calls it. These three check every push with fixed rules and no model.

| Check | Finds | When |
|---|---|---|
| Gitleaks | keys and passwords in commits | each push |
| Semgrep | common mistakes, such as SQL built from input | each push |
| Dependabot | packages with a known hole, and opens a pull request with the fix | all the time, by GitHub |

Only the repository in front of you gets them. Never go through the user's other repositories unless they name them.

## Add them

1. ```bash
   python "${CLAUDE_SKILL_DIR}/add.py" <repo> --alerts
   ```
   It writes one workflow, looks for old leaks in the history, and switches Dependabot on. `--alerts` changes settings on GitHub, so use it when the user asked for these checks or agreed to them. Without a GitHub remote leave it out.
2. Commit and push the workflow as the project's rules say.
3. Scan the old code once: `gh workflow run security.yml`, then read the result with `gh run list --workflow security.yml`. A push only fails for what it brings itself, so old findings do not block daily work.
4. Sort the old findings: real ones go to `../fix-bug/SKILL.md`, the rest get a reason beside them.

**A real key was found:** the user must make a new one at the service and switch the old one off. Say this first. Removing the line does not help, because the key stays in the history. Never print the key.

**"Mutable action tag":** the scan wants workflow actions pinned to a commit, because a tag can be moved to bad code. `gh api repos/<owner>/<action>/git/refs/tags/<tag> --jq .object.sha` gives it. Write the tag as a comment behind it.

**A false alarm:** `# nosemgrep: <rule id>` with a reason on that line, or the fingerprint in `.gitleaksignore`. Do not switch a whole rule off for one line.

## What it costs

One or two minutes for each push. Public repositories run free. Private ones use the account's free Actions minutes, so start with the active ones. No key or licence is needed.

## What it does not find

Missing permission checks, wrong business rules, and anything that needs an understanding of the project. That is what `security-audit` and `../check/SKILL.md` are for.

Raise the pinned versions in `security.yml` now and then: `tune-up` names the tools, their releases page has the rest.
