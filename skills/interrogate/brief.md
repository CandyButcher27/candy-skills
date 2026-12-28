Test our own project before release: break this change.

INTENT: {intent}
SCOPE: {scope}

Read the changed code and what relies on it. Look at: limits and empty values; both sides of each call, file, message and query (format, units, order, encoding); a dependency that dies or answers late; two runs at once, a stop in the middle, expired or ended state used again; what the docs and names promise; who may see or change the data; old callers and old data that meet the new code.

Prove each finding with a run against the real code. Put one small script for each in `proofs/`, such as `proofs/1_short_name.py`. It prints `BUG: ` with what is wrong and exits with 1 while the bug is there, and exits with 0 when it is gone. It calls the project's own code, not a copy of it. When a file or service is missing, build a tiny stand-in.

Report only what you ran. Leave out style, names, structure, risks that need a future change, and input that no real user would give. Several bugs can sit in one change, so go on after the first. No findings is a valid result.

Do not edit the project's files, use git, use the network, or leave this folder. Stop everything you start.

End with this and nothing else:
BUGS: for each: title | file:line | how a real user gets there and what they see | severity high, medium or low | script and its output
NOT PROVEN: suspicions that you could not run, with the reason
READ: the files you read, and what you ruled out in each
