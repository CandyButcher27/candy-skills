# What "finished" means

Read this when you write the features and tasks, and again before you call the product done. For each line that applies, put a check in the spec, or write "not needed, because ...". The user sees the ones you leave out.

**Always**
- The main job works from start to end with real input, and the result is still there after a restart.
- A stranger gets to the first useful result without help. An empty screen says what to do next.
- Wrong input, a lost connection and doing it twice each end in a clear message and no damage.
- The README works from a fresh copy. All settings are listed. The real build runs, not only the development one.
- One test goes through the main job from start to end.
- A paid key or service that is missing has a stand-in, and the user hears about it first, not at the end.

**With accounts**
- Sign up, sign in, sign out, forgotten password and deleting the account all work.
- Nobody sees another person's data. Test it with two accounts, also by changing the id in the address.
- Two tabs, an expired session and the back button do no harm.

**With a screen**
- It works at 390 pixels wide, with the keyboard alone, and with readable contrast.
- Loading, empty and error states exist. Slow actions show that they run.

**Command line or library**
- `--help` or the README shows one real example. Errors go to stderr with a non-zero exit code and say how to fix it.
- It installs from a clean machine or a clean environment.

**Website**
- Title, description, share picture, icon and a page for wrong addresses. No dead links, no placeholder text.

**Game**
- Start, pause, lose and play again work. It is clear within ten seconds what to do.

Own short version of the product list in DeadInternetStudios/100x-engineer-skill (MIT).
