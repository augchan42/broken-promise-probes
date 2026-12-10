# Follow-up 2: probe without thinking length, and forward selection

Exploratory. Written on 10 December 2026, before running, after the first result and the column follow-up (`ablation.json`), which found the probe correlates 0.77 with thinking length. Same data, columns and standardisation as `protocol.md`. Nothing here is random; ties are broken by column order.

## A. Probe with thinking length removed

On the 90 training promises, fit an ordinary least-squares line predicting the probe score from thinking length (both standardised). The length-free probe is the probe score minus that line's prediction. The same line, unchanged, is applied to the test promises.

Readouts on the 185 test promises:

- Length-free probe alone.
- Slim monitor (5 columns) plus the length-free probe, against the slim monitor.
- Per-game AUROC changes and catches, as before.

If the length-free probe adds nothing, the probe's contribution was mostly thinking length.

## B. Forward selection

Candidates, in this order: reach centres, reach places, centre gap, Claude, thinking length, probe.

Selection uses the 4 training games only. A set's score is its mean leave-one-game-out AUROC: fit a logistic regression (scikit-learn defaults) on 3 training games, score the fourth, and average over the 4.

1. Start with no columns.
2. Add the candidate that gives the highest score. Ties go to the earlier candidate.
3. Stop when the best addition raises the score by less than 0.01, or when all candidates are in.

The selected set is then fitted once on all 90 training promises and scored once on the 185 test promises. Report the order of selection with each step's training score, and the test score of the final set beside the full slim monitor and Claude alone.
