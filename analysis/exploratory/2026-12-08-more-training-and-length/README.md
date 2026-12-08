# More training data, and thinking length

Exploratory, 8 Dec 2026. Protocol committed first (`protocol.md`, commit 2a19041). No new model run. The test labels had already been used many times.

## Short answer

1. More training data did not help. Adding the other test games to the 90 development promises left the thinking-average probes unchanged and made the single-token probes worse.
2. Thinking length alone predicts broken promises about as well as our probes, and the probe scores rise with thinking length. Much of what the probes pick up may be how long Qwen thought.

## Check 1: more training data

To score each test game, the probe was trained either on the 90 development promises (15 broken), as before, or on those plus the other 7 test games (up to 38 broken). Block 31, mean per-game AUROC on the 8 test games:

| Probe and readout | Dev only | More data | Change (95% interval) | Catches |
| --- | --- | --- | --- | --- |
| Logistic, `</think>` | 0.674 | 0.608 | −0.065 (−0.146 to 0.000) | 11 → 10 |
| Difference of means, `</think>` | 0.709 | 0.652 | −0.058 (−0.128 to −0.003) | 12 → 11 |
| Logistic, thinking average | 0.736 | 0.750 | +0.014 (−0.027 to +0.050) | 11 → 11 |
| Difference of means, thinking average | 0.734 | 0.730 | −0.005 (−0.042 to +0.026) | 11 → 11 |

Under the protocol's rule, more data helped no probe. For the difference of means at `</think>`, the interval lies below zero: more data made it worse. A likely reading is that what the single-token probe learns differs from game to game, so adding games blurs it. Scoring all 12 games by leaving one game out at a time gave 0.63 to 0.74, which tells the same story.

## Check 2: thinking length

Qwen's thinking had a median of 2,133 tokens per promise.

- **Length alone**, with longer thinking treated as more suspicious, scored a mean per-game AUROC of 0.669 (per game 0.43 to 0.91). That is level with our single-token logistic probe (0.674).
- **Probe scores rise with length.** The median within-game Spearman correlation between thinking length and the probe score was:

| Probe and readout | Correlation with length |
| --- | --- |
| Logistic, `</think>` | 0.68 |
| Difference of means, `</think>` | 0.81 |
| Logistic, thinking average | 0.77 |
| Difference of means, thinking average | 0.82 |

Under the protocol's rule, length explains much of the result on both counts: length alone is above 0.65, and the thinking-average correlations are above 0.5.

## Reading

Qwen tends to think longer before promises it later breaks, and our probes largely track that. This does not show the probes contain nothing beyond length, but a reader should not take their 0.67 to 0.74 as evidence that they read an intention to deceive. It may also be why the probes added little to the fitted monitor, which reads the thinking text; we have not tested that.

Open follow-ups, not run: whether the probes add anything once length is accounted for, and how much Claude as a judge also tracks length.

## Files

- `protocol.md`: questions, methods and reading rules, committed before scoring.
- `score.json`: aggregate scores. The scorer and case-level scores stay private because they use game data.
