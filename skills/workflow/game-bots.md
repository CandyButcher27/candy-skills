# The live attacker, and training the core of a game bot

Read at stage 6 of `competition.md`. The attacker is a required step. The training advice below it comes from a few entries in one contest, so treat it as a strong hint, not as proven.

## The live attacker

A sparring partner whose only aim is to beat our build. It may see everything about it. Used only as a test at the end, it finds the hole when it is too late to close.

1. **Start it with the first training run**, and give it its own share of the machines. No attacker running means stage 6 has not started.
2. **Loop:** the attacker learns against the current core, the core trains against the attacker, the attacker learns again against the new core. Keep earlier attackers in the mix, or old holes open again.
3. **Write down for each core** how much a freshly trained attacker wins, with its margin, and the hole in one line ("folds too often to large bets"). The number should fall. An attacker that wins nothing at once is probably broken: let it play an old, weak version first.
4. **Judge the core on the bench as well.** Safer against the attacker can mean winning less against ordinary rivals.
5. **Stop it only after the last upload.** The last core gets a last attack before it goes up.

| The build | The attacker | What goes back in |
|---|---|---|
| Learns by playing (poker, board games) | A learner that trains against it | Its games, as training |
| Searches or follows rules (chess engine) | A search for positions, openings and time limits where it loses | Fixes, and each case into the bench |
| Predicts or optimises, no opponent | A search for the inputs, groups or periods with the largest error | Those cases, as training and as a separate score. Never the hidden test data |

## Training

- **Pack the strategy table better before you make it coarser.** At a file size limit, first store fewer bits for each number, drop situations that never come up, and compress. Merging different situations into one costs strength.
- **Keep random moves in training as rare as in real matches.** With many of them, the strategy prepares for opponents that do not exist.
- **Keep training against models of opponents to a modest share.** With a large one, the strategy got worse against real opponents, because it learned the faults of the models. Compare a mostly self-trained core with it on the bench.
