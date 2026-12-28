# Doubt a big decision

For a decision that is expensive to get wrong: money, logins and permissions, data that cannot come back, a public interface, a migration. Not for names, style or anything you can undo in a minute. Do it before you build on the decision.

1. **Claim.** One sentence: "We do X, because Y, and it is safe because Z."
2. **Extract.** Collect what a stranger needs to judge it: the code, schema or plan, and what it must guarantee. Leave out your reasons and your confidence, or the reviewer repeats them.
3. **Doubt.** Give that to one fresh agent, of another maker where the repository allows it, else Claude. Ask: "Assume this is wrong. Find the input, order of events or fact that breaks it. Show it by a run or by the line. Say so when you cannot break it." A subagent that reads this does steps 1, 2 and 4 itself and hands step 3 back.
4. **Settle.** Test each objection yourself. True: change the decision. False: write down why. A matter of taste: drop it.
5. **Stop** when only small things are left, after three rounds, or when the user decides.

Tell the user the decision, the strongest objection and what became of it, in three lines. A choice that changes their goal is theirs. Record it where the project keeps decisions.

Condensed from doubt-driven-development in addyosmani/agent-skills (MIT).
