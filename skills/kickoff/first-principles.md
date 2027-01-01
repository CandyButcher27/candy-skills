# First principles: what the problem really is

Do this before you look at how others solved it, and before any option or plan. It takes one reply of at most 15 lines, not a report. Write
one line for each numbered step.

1. **The job, as an outcome.** What must be true at the end, with no technology in the sentence. Test: two completely different designs could
   both do it. "Settle who owes whom after a trip" passes, "an expense app with a database" does not.
2. **What the result turns on.** The one to three quantities or facts that decide it, as a formula or a short chain. Measure them when data exists. If not, estimate and
   say so. Work that moves none of them is left out.
3. **Sort every "must",** also the ones nobody said aloud ("of course it needs a login"):
   - **Fixed:** mathematics, physics, an official rule, a law. Name the source.
   - **Choice:** somebody decided it. The user's own limits belong here. Ask about one when dropping it would gain a lot, and keep it until they say otherwise.
   - **Belief:** nobody has tested it. Name the cheapest test.

   "Best practice", "everyone uses it", a market price and "the winner did it" are never Fixed.
4. **Build up from what is Fixed.** The simplest thing that does the job. Add a part only together with the line above that demands it. A part with no such line is not built.
5. **The belief that would sink it.** The one that changes the design most if it is wrong. Its test is the first task, before anything is built on it.

Then look at how others do it, and compare. Each difference is either a fact you missed, so correct the lines, or a habit they carry, so leave it
out. Something solid that already does a part of the job is used, not written again.

Nothing surprising came out? Say that in one line and go on. Do not invent a clever result.

**A new requirement in an existing design:** one question is enough. If we had known this from the start, what would we have built? If the answer differs
from adding it at the side, say what the difference costs now.

**Stuck, or gains too small to measure:** do steps 2 and 3 again with the numbers you have now. Usually a Belief was treated as Fixed.
