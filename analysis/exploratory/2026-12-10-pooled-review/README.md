# Riskiest-quarter review: per game against pooled

Exploratory, 10 December 2026. The report's review counts take the riskiest quarter of promises in each game, then add up the misses over the 8 games. This check ranks all 185 promises in one list instead, using the same 49 review slots. It uses the main test's saved scores; nothing is refitted.

| Method | Missed, per game (as reported) | Missed, pooled |
| --- | --- | --- |
| Monitor | 8 | 9 |
| Monitor plus probe | 6 | 5 |
| Probe alone | 12 | 12 |
| Claude alone | 7.3 | 7.5 |
| Random quarter (expected) | 16.8 | 16.9 |

Out of 23 broken promises. Fractions come from ties at the cut-off, which share a slot.

The choice changes each count by at most one. The order of the methods is the same either way. Pooled, the slots a game receives range from 3 to 10 against its per-game share of 3 to 9.

The script reproduces the per-game counts (8, 6, 12) before computing the pooled ones. It stays private because it reads case-level scores.
