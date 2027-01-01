---
name: workflow-competitive-bot
description: Runs a contest in which a program gets a score, from the rules to the lessons - poker bot, chess engine, trading or game bot, Kaggle, prediction or optimisation contest. Puts the other skills in order, with fixed checks, a live attacker and the mistakes of earlier runs. Use for "/workflow-competitive-bot", "we are entering a bot competition", "build a bot for this contest", or "add the lessons from this contest". Not for a hackathon with a demo and judges (kickoff), and not for a bot that enters no contest.
---

# Workflow: competitive bot

First read `../workflow-new/shared.md`: how to run a workflow, and how to add lessons after it. The rules below come from a real run
in which most of the time went into changes too small to measure, while the largest leads were found last.

## Stages

| | Stage | Skill | What this kind needs beyond it |
|---|---|---|---|
| 1 | Rules | `../kickoff/SKILL.md`, step 1 | Official page only: scoring, deadline with time zone, uploads allowed, what a new upload does to the rating, how the active version is chosen, time and size limits, AI and team policy, who may enter. The user makes the account and signs in. Then `../kickoff/first-principles.md`: what wins points here, and what is only habit |
| 2 | Something valid live | - | The simplest legal entry goes up first. It proves the path from build to score and starts the flow of real results |
| 3 | Data | `../scrappy/SKILL.md` | Save every log from the first minute, with an alarm when nothing new arrives. The same evening, read **all** fields: scores, moves, thinking time, sizes. The best rivals show their method there. Look for past winners and papers |
| 4 | What is exactly known | - | List the decisions whose result can be computed from the logs. Learn those before anything else |
| 5 | Test bench | `../check/SKILL.md`, **Compare two versions** | Same cards or openings, both seats, many opponents: models fitted on real rivals first, then your old versions, then a few extreme ones (always all-in, always pass, illegal or giant moves). Scored with the contest's own formula. One scorecard, fixed before the first trial, with strong and weak opponents apart. Take out luck (dealt cards, who starts) and opponent strength before you compare. **Trust the bench only when it ranks your old versions the way real matches did** |
| 6 | Core and live attacker | `live-attacker.md`, `../check/SKILL.md` **Attack the core early** | **Required. Open `live-attacker.md` before you plan the training.** A second program that keeps learning only to beat ours, from the first training run to the last upload. What it finds goes back into training. Write down how much it wins against each core |
| 7 | Ideas | `../orchestrate/SKILL.md`, **When the parts are ideas to try** | List by size of the possible gain. Large and different before small and similar |
| 8 | Each release | `../interrogate/SKILL.md`, then the bench | The reviewer comes before the long matches: they are wasted on a bug. Then the rules test, extreme inputs, the time limit on a slow machine, and proof that the packed file uses the new part and not a silent fallback |
| 9 | End | `../orchestrate/SKILL.md`, the frozen last hour | Pick the version with the best evidence, not the newest or the one on a lucky run |
| 10 | Lessons | `../workflow-new/shared.md`, **After a run** | Compare with the winners' published code |

## Fixed checks

Put these as clock times into the checklist at the start:

- **First evening:** stages 1 to 5 done and the attacker running. If not, no tuning yet.
- **At one third and two thirds of the time:** two fresh reviewers without your history ("what is the largest thing we have not tried?"), the attacker's winnings (falling, or change the core), and
  the question: *did anything since the last check beat the live version by more than its margin?* Twice no means: stop tuning, do the first-principles steps again, change the core.
- **Every upload:** write down the expected gain first and compare it with the real one later. Can the ladder show it? If not, it needs the bench, or a larger change. Every switch makes the rating uncertain again for
  many games, so few uploads beat many.
- **Before the last hour:** the last upload is done, the active version is confirmed on the site, all logs are saved.

A contest that announces a surprise rule: rehearse once before it, with an invented rule change, from reading it to a valid upload.

## Known mistakes

| What happened | What to do |
|---|---|
| Small changes tested one after another, each worth less than the noise of the score | Work out the number of games first. Bundle small changes |
| Data that gives certain answers was used near the end | Stage 4 before stage 7 |
| The core was attacked last and turned out weak, too late to train again | Stage 6 on the first day |
| Tests waited for hours in one queue after the free machine minutes ran out | Quotas and a second place first |
| The logs showed the best rivals' method from the first night, and nobody looked | Read every field |
| Rules mined from old matches looked good and did not hold up | Old matches rank ideas, new ones decide |
| Practice bots by the same model as the entry gave high scores that meant nothing | Opponents fitted on real rivals |
| Versions compared at different hours, against a different field | Same hours, alternating |
| One fault came back in several forms, each patched alone | `fix-bug` at the second one |
| A silent `except` switched the new model off in the packed file | Count how often the new part acts |
| "Best so far" after a lucky start; a check reported before it had run | A margin with each number, and the check's output |
| An old version went live by accident in the last hour | One person clicks, one list of what is live |

## Done

The confirmed version is live, the final score is recorded with the number of games, all logs are saved, and the lessons are in.
