---
name: blast-radius
description: Find what a change breaks somewhere else, beyond the diff, and prove the one fact that makes it safe by running real code. Use for "blast radius of X", "what could this break", or a small diff you do not trust.
disable-model-invocation: true
---

# Blast radius

Adapted from pstack's `blast-radius` (Lauren Tan, MIT).

A list of callers is one grep. The job is the breakage that grep does not show. A writeup that sounds right is worth nothing until a run backs it.

1. **Read the change:** what it adds, changes and deletes, and what now behaves differently without the diff saying so.
2. **Find the one fact it is safe because of**, such as "this call only drops entries that are already dead". Spend your time here. If the fact holds, most risks fall together.
3. **Look where grep stops:** the source of the library it calls, at the pinned version; when things run (startup, teardown, retry, async order); JSON, a database column, a file format or a config key that other code reads; other languages and repositories that read the same bytes; stored old data; feature flags; code three calls away.
4. **Prove the fact.** Get as far down this list as is cheap, and say where you stopped:
   1. you said so
   2. you pointed at the line
   3. you walked the failure step by step and it does not reach
   4. a script or test calls the real code and fails if you are wrong
   5. you reproduced it in the running app

   Level 4 is usually one small script. Run it and paste the output.
5. **Rate each risk** by how likely and how bad, with `file:line`. A search that finds nothing is an answer too.
6. For a wide change go on with `interrogate`.

**Hand back:** what changed; the one fact, its level and its proof, or `unproven`; the risks that stand; what you cleared and why; the cheapest test that would catch the real bug before the merge.
