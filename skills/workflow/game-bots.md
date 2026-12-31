# Training the core of a game bot

Read at stage 6 of `competition.md` when the entry learns a strategy by playing itself. From two entries in one contest, so treat each line as a strong hint, not as proven.

- **Train against a live attacker from the first run.** A second program learns to beat the current strategy while it trains, and the strategy learns from that. An attacker used only as a test at the end finds the hole when it is too late to close.
- **Pack the strategy table better before you make it coarser.** At a file size limit, first store fewer bits for each number, drop situations that never come up, and compress. Merging different situations into one costs strength.
- **Keep random moves in training as rare as in real matches.** With many of them, the strategy prepares for opponents that do not exist.
- **Keep training against models of opponents to a modest share.** With a large one, the strategy got worse against real opponents, because it learned the faults of the models. Compare a mostly self-trained core with it on the bench.
