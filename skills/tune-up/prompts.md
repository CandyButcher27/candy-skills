# Are the prompts still good?

For CLAUDE.md files, skills and agent prompts. Sort every sentence:

| It | Then |
|---|---|
| says what the code, `--help` or the layout already says | delete it |
| can be enforced by a type, lint, test or hook | build that, prove that it fails on a real mistake, then delete the sentence |
| is what the model does anyway | delete it |
| names a path, flag or model that is gone | fix it |
| is a judgement, a taste, a limit or a fact nobody can look up | keep it, once, in the place where it is used |

Keep every safety and money rule until something else enforces it.

**Shape of a good skill**
- The description says what it does and when to use it, with the words the user really types. One trigger for each case.
- `SKILL.md` holds the steps and what every run needs. What only some runs need goes into a file beside it, with one line that says when to read it.
- Each step ends with something that can be checked. "Every changed function has a caller you read", not "understand the change".
- Say what to do. A ban needs the wanted behaviour beside it.
- What a script can do, a script does.

**Prove a doubtful part.** For text that loads in every session: take one or two real tasks with an automatic check, run each 3 times with and 3 times without the text, in clean copies, and fix the rule before the first run ("it stays if at least 2 more runs pass, or tokens fall by 10%"). Then follow the rule. `rules_test.py` does the runs and the count. Take tasks where the rule should matter, and test a rule only after it has been in use for some weeks. Skip this for a skill that is only typed now and then.

Sources: pstack's `no-prose` and Matt Pocock's `writing-for-agents` (both MIT), condensed.
