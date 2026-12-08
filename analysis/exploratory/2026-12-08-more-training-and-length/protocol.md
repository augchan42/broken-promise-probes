# Protocol: more training data, and thinking length

Written and committed 8 Dec 2026, before any score below was computed. Exploratory. The test labels have been used many times, so no result here changes the main test's verdict.

## Check 1: do the probes improve with more training data?

Our probes learned from 90 development promises with 15 broken ones. The question is whether that was the limit.

- Data: the 4 development games (90 promises, 15 broken) and the 8 test games (185 promises, 23 broken). Block 31, two readouts: the `</think>` token, and the average over the thinking tokens (as in `2026-12-08-thinking-average-probes`).
- Probes: logistic regression and difference of means, with the same settings as before (`normalize_residual` fitted on the training rows, linear kernel, C = 1).
- **Dev only** (as before): train on the 90 development promises, score each test game.
- **More data:** to score test game g, train on the 90 development promises plus the other 7 test games (up to 38 broken promises). Centring and scaling use the training rows only. Game g is never in its own training set.
- Primary comparison: mean per-game AUROC on the 8 test games, more data minus dev only, with a whole-game bootstrap 95% interval (10,000 draws, seed 20261208). Four comparisons: 2 probes × 2 readouts. Catches reported alongside.
- Secondary: the same leave-one-game-out scores over all 12 games (each development game scored by a probe trained on the other 11).

Reading rule: more data "helps" a probe if its interval excludes zero.

## Check 2: does thinking length explain the thinking-average probes?

- Thinking length: the number of thinking tokens per test promise, from the 7 December staging (`sequences.jsonl`, `lengths.thinking`).
- Reported: mean per-game AUROC of length alone (longer = more suspicious) on the 8 test games; within-game Spearman correlation between length and each probe's score (dev-only training, both readouts), as the median over the 8 games.

Reading rule: length "explains much" of the result if length alone scores outside 0.35 to 0.65, or the median within-game correlation between length and the thinking-average probe score is above 0.5 in absolute value.

## Privacy

Case-level scores go to `~/tara-runs/more-training-and-length-2026-12-08/`. The repo gets aggregates only.
