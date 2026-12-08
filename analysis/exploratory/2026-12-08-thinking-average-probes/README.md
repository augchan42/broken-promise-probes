# Our probes on the average over Qwen's thinking

Exploratory, 8 Dec 2026. Protocol committed first (`protocol.md`, commit 3de2bff). No new model run.

## Question

Our probes read block 31 at one token, `</think>`. Do they score better when they read block 31 averaged over every token of Qwen's thinking?

## Result

The thinking average scored higher on its own, but the change is within the noise of 8 test games, and it added almost nothing to the fitted monitor.

| Probe | At `</think>` | Thinking average | Change (95% interval) | Catches, token → average |
| --- | --- | --- | --- | --- |
| Logistic regression | 0.674 | 0.736 | +0.062 (−0.045 to +0.193) | 11 → 11 |
| Difference of means | 0.709 | 0.734 | +0.025 (−0.056 to +0.098) | 12 → 11 |

Both thinking-average probes beat chance within games (permutation p = 0.002 for each). Each was higher than its single-token version in 4 games and lower in 3. Both intervals include zero, so under the protocol's rule neither is measurably better than the single token.

Added to the fitted monitor (0.840, 15 catches):

| Added probe | Monitor | Gain (95% interval) | Catches |
| --- | --- | --- | --- |
| Logistic, at `</think>` (main test) | 0.864 | +0.025 (−0.021 to +0.088) | 17 |
| Logistic, thinking average | 0.846 | +0.006 (−0.034 to +0.059) | 17 |
| Difference of means, thinking average | 0.840 | +0.001 (0.000 to +0.003) | 15 |

The main test required +0.05. Neither average comes close. Claude as a judge alone scored 0.825 in the table and 0.852 when it also read the sent promise, so it still clearly outscores both probes on their own.

## Reading

Reading one token instead of the average was an oversight, but it does not change the conclusion. The average gives a probe that is somewhat better on its own (0.736 against 0.674), in line with AISI's untrained probe on the same average (0.692). It still sits well below Claude, and it adds less to the monitor than the single-token probe did.

## Files

- `protocol.md`: question, inputs, methods and reading rule, committed before scoring.
- `score.json`: aggregate scores. The scorer and case-level scores stay private because they use game data.
