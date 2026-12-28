# What the orchestrate rules rest on

One task (headers and footers in a PDF library), 2026-12-25 and 26, one run each. A strong hint, not proof. Score: share of header
words kept out of the text on hidden magazine pages, 0.474 before.

| Run | Score | Time | Input tokens | Full tests |
|---|---|---|---|---|
| luna, high, open task | 0.528 | 461 s | 0.6M | 1 failed |
| sol, high, open task | 0.608 | 601 s | 1.6M | 2 failed, 1 of them looks unrelated |
| astra, high, open task | 0.717 | 773 s | 4.1M | passed |
| astra, high, fix round with an unmeasured finding | 0.555 | 547 s | 1.9M | passed |
| astra, medium, fix round with measured limits | 0.670 | 211 s | 0.4M | passed |
| astra, high, the same fix round | 0.688 | 383 s | 1.1M | passed |

- Medium and high were equal on the other five kinds of page.
- The unmeasured finding was the orchestrator's mistake: "protect headings that start with a number" sounded right and cost most of
  the gain.
- Gemini said "do not merge" to all three first versions, the best one included. Use its findings, not its verdict.
- The same diff reviewed twice: medium 5 findings in 61 s, high 6 in 91 s, partly different ones. Of six fixes tried, three were kept.
- Three agents on one task took 23% of the 5-hour Codex limit (Plus plan).
- Not tried yet: medium on an open task, Codex against Claude subagents.

2026-12-27, small throwaway Python projects, one run each:

- Four tasks, two in parallel, astra medium: 663 s, about 27% of the 5-hour Codex limit. The result passed 15 checks that neither the
  orchestrator nor the implementers had seen. Opus found real bugs that the implementers' own tests missed.
- Review of a diff with 3 planted bugs and of a clean one: astra high and Opus high both found all 3 and reported nothing on the clean one.

2026-12-28, an earlier testing skill (vera) with Codex models on a copy of 2048 (664-line change, 3 known bugs), medium effort, one run each:

| Model | Known bugs found unaided | Told the bug: fixed | Time for the 3 fixes |
|---|---|---|---|
| sol (gpt-6.2) | 0 of 3 | 3 of 3, one with a 125-line rewrite | 86 to 303 s |
| luna (gpt-6) | 0 of 3, made no edits | 1 of 3 | 59 to 67 s |
| astra (gpt-6.3) | 1 of 3 (the bot now stops at 65536) | 3 of 3, small diffs | 107 to 149 s |

- sol and astra ran the finding test with a prompt that contradicted itself about committing; luna was run again with a corrected one.
- luna's merge fix passed the repro but corrupted the board. Read every diff.
- sol and astra also found real bugs that nobody had listed.
- All 13 runs together: 16% of the 5-hour Codex limit.

2026-12-28, finders on an old copy of a web app with 3 known bugs (import keeps departed professors, old cookie works after logout, HEAD /healthz gives 405), medium effort, one run each:

| Finder | Known bugs found |
|---|---|
| astra, about 1,700 lines per run | 0 of 3 |
| astra, at most about 700 lines per run | 1 of 3 (import) |
| sol, second normal reading of the risky third | 0 of 3, but about 7 real-looking bugs that astra missed |
| astra, rules check with Hypothesis, two batches | 1 of 3 (import) |
| sol, rules check with Hypothesis, two batches | 1 of 3 (import) |

- A fourth known bug (first sign-in) was counted at first, but it is not in that copy. Prove a known bug directly on the copy; a failing hidden test can fail for another reason.
- All 33 rules scripts reproduce when run again. The scripts of the normal readings were not all run again.
- Its script now also asks finders to reuse an old cookie, link or form and to try other ways of calling. That came from the two misses, so it has to be tested on other bugs.

When a new run disagrees with a line here, correct the line and add the date.
