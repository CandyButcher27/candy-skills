---
name: prove
description: State what must always hold in a piece of code and try to break it with every input, generated inputs, or a model checker. Use for "/prove", "prove this", "model-check this", and for logic with money, permissions, sessions, parsers, scoring or concurrency.
disable-model-invocation: true
---

# Prove

For the small part of a program where a bug costs the most and example tests reach the least.

1. **Write 5 to 15 rules before you judge the code.** Take each from the purpose, the docs, a name, or the outside standard, not from what the code does. Look for: what must stop working after something ends or is revoked; what must survive a repeated step; what must stay equal there and back, in another order, or on two pages that show the same thing; totals; what each kind of user may see.
2. **Take the strongest method that fits:**

| The code | Method | What "held" means |
|---|---|---|
| Up to some millions of inputs | try every one | proof, for that scope |
| Many inputs | property tests: Hypothesis, fast-check, proptest | strong evidence |
| Sequences of actions on state | all orders of up to 4 actions, or a Hypothesis state machine against a simple model | strong evidence |
| Several actors, retries, crashes, message order | a TLA+ model checked with TLC | proof for the model, not for the code |
| A pure function that must be right for all inputs | Lean 4, Dafny or Kani | proof, if the statement is right |

   Use the last two only when the tool is installed or the user agrees to install it, and the part is under about 200 lines. Bind the model to the code: replay the traces of the model against the real code, or say that nothing binds them.
3. **Check the check.** Break each rule once on purpose, in the check and not in the project, and see it fail.
4. Keep what proved useful as a normal test, with a time limit. Long runs go to GitHub Actions.

**Report:** each broken rule with the smallest failing input and its output; each rule that held, with how many inputs were tried and what that leaves out.

The method table follows ideas from pstack's `create-formal-verification-skill` (Lauren Tan, MIT).
