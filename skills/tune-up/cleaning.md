# Weekly cleaning

A scheduled agent does small upkeep in one project, so that it does not pile up. Start with one project that has good tests. Add the next one when the pull requests of the first were worth reading.

**Set up.** Agree on the project, the day and the jobs. Then create a scheduled task (the app's scheduled tasks, or `/schedule`) whose prompt names the folder and says: "Read `cleaning.md` of the tune-up skill and do one run."

**One run**

1. Stop when the folder has uncommitted work, when a pull request from an earlier cleaning is still open, or when the tests fail before you start. Say which. Work in a worktree from the newest main.
2. Take **one** job, the one that was done longest ago (look at merged `chore/cleaning-*` pull requests):
   - **Dead code:** functions, files, settings and packages that nothing uses. Prove it by a search for the name, also in strings and settings, and by the tests.
   - **Tests:** one that sometimes fails, or an important rule that has none. See that a new test fails when the rule is broken.
   - **Strange input:** throw random and extreme input at one parser or endpoint for a few minutes. A crash becomes a test and a fix.
   - **Documents:** run every command and open every path in the README and `docs/`. Fix what is wrong.
   - **Speed of the checks:** the slowest step in CI or the tests.
3. Change at most about 200 lines, with no change in behaviour except a fixed bug. Nothing worth changing is a good result: report it and open nothing.
4. Run the tests, push `chore/cleaning-<date>` and open one pull request: what, why, the proof. Never merge it, release, or delete data. Remove the worktree.

Heavy work goes to GitHub Actions. The job list follows Boris Cherny's tips on weekly routines.
