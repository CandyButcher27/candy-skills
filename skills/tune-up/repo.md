# A repository that agents can work in

An agent sees the files it opened, copies the nearest example, and takes the shortest way that runs. Arrange the code so that this leads to the right change.

Go through the output of `audit.py repo`, then in this order. Stop where the gain gets small.

1. **One command checks everything:** tests, types, lint. It runs locally and in CI, and its errors say what to do instead. Without it no other step can be verified.
   A repository on GitHub also gets the scans from `security-checks`, when the user agrees.
2. **A way to use the real app:** the `verify-app` skill.
3. **Names lead to code.** One folder for each feature, file names that say what is inside, one word for each thing. Search for three user-facing words: the first hit should be the right file.
4. **One way to do each thing.** Delete the old way, dead code, commented-out code and copies. The nearest example must be a good one.
5. **Files that fit in one read.** Split a file over about 800 lines by feature, not by size, and only when you work in it anyway.
6. **Wrong imports fail:** a rule for which part may use which, in the linter.
7. **Comments** that only tell a story go: the `no-comments` skill. Follow the repository's own rule where it wants reasons written down.
8. **CLAUDE.md** holds what is left: `mimi-start` writes it, `memlayer.py check` looks for dead paths.

Large moves happen one folder at a time, each in its own commit, with the tests green in between.

Source: Lauren Tan's talks and pstack's `correct` (MIT), sized for one person with limited tokens.
