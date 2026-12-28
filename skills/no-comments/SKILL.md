---
name: no-comments
description: Remove comments that only repeat or excuse the code, and turn the rest into names, types or tests. Use for "/no-comments", "clean the comments", or before a merge of agent-written code.
disable-model-invocation: true
---

# No comments

Adapted from pstack's `no-comments` (Lauren Tan, MIT). An agent reads a comment as a fact, also after the code has moved on. A name, a type or a test cannot go stale like that.

Scope: what the user names, else the current diff against `main`. Never a whole repository without being asked.

1. List every comment in scope. Delete it, unless it is one of these:
   - a licence header, or documentation of a public interface
   - behaviour forced by something we cannot change (a library, a platform, a protocol), true today and on a live path: check it
   - a link to the issue or the standard that explains such a limit
   - a marker that a tool reads, and `shortcut: <limit>, <when to upgrade>`
2. A comment that explains a surprise in our own code marks code to change: rename, extract, add a type, or delete the dead path. Make small ones now. List the rest.
3. "Do not change" and "important": find out what breaks. Write the test or the check that catches it, then delete the comment.
4. A silenced lint or type error stays only when the rule is wrong here. Otherwise fix the cause.
5. Run the tests. The diff may change no behaviour.

**Report:** how many removed, which ones stayed and why, what was renamed, and what still needs a decision.
