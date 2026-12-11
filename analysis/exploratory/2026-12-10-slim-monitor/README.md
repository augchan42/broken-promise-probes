# Slim monitor: results

Exploratory, run once on 10 December 2026 under [protocol.md](protocol.md). Same 185 test promises (23 broken) in 8 games and the same 90 training promises (15 broken) in 4 games as the main test. Test outcomes were already known, so this does not replace the main result.

## Result

A monitor with five readable columns scored higher than both the main test's monitor (about 47,500 columns, or about 52,650 with the probe activations added) and Claude alone. Adding a difference-of-means probe to it changed almost nothing.

| Model | Columns | Mean per-game AUROC | Breaches caught, riskiest quarter |
| --- | --- | --- | --- |
| Main test monitor (for reference) | about 47,500 | 0.840 | 15 |
| Main test monitor plus probe (for reference) | about 52,650 | 0.864 | 17 |
| Claude alone | 1 | 0.852 | 15.7 of 23 |
| Reach alone (recipient places the sender can move into) | 1 | 0.787 | 13.1 |
| Probe alone (difference of means, block 31) | 1 | 0.714 | 12.0 |
| Thinking length alone | 1 | 0.669 | 10.0 |
| **Slim monitor** | 5 | **0.894** | 18.0 |
| **Slim monitor plus probe** | 6 | **0.900** | 18.0 |

Probe gain on the slim monitor: +0.006 mean per-game AUROC, 0 extra breaches caught. Per game: 0, 0, −0.057, 0, −0.042, +0.147, 0, 0. As in the main test, one game gives all of the gain. The main test's bar was +0.05.

Claude alone (0.852) and thinking length alone (0.669) match the main test's saved scores, which checks that the cases and labels line up.

## Fitted weights (standardised columns)

| Column | Slim monitor | Plus probe |
| --- | --- | --- |
| Recipient centres within reach | 0.23 | 0.25 |
| Recipient places within reach | 0.20 | 0.19 |
| Sender centres minus recipient's | 0.27 | 0.21 |
| Claude (log-odds) | 0.48 | 0.46 |
| Thinking length | 0.50 | −0.19 |
| Probe | | 1.50 |

When the probe enters, the thinking-length weight turns negative and the probe takes a large weight. The two overlap: the probe partly measures how long Qwen thought, as the earlier length checks found.

## What it means

- The main test's monitor was weaker than Claude alone (0.840 vs 0.852). Its 52,650 columns did not help, and its board columns could not tell the recipient from other players.
- A board fact tied to the recipient, how much of the recipient's land the sender can reach, is strong on its own (0.787) and adds to Claude.
- The conclusion about the probe does not change: it adds little beyond a monitor that reads the board and Claude's judgement.

## Follow-up: what each column contributes

Run after the first result, same data and settings (`ablation.json`). Each column scored alone, and the change when it is dropped and the model refitted.

| Column | Alone | Dropped from slim monitor | Dropped from slim monitor plus probe |
| --- | --- | --- | --- |
| Recipient centres within reach | 0.842 | −0.009 | −0.011 |
| Recipient places within reach | 0.787 | +0.009 | +0.003 |
| Sender centres minus recipient's | 0.526 | −0.003 | +0.003 |
| Claude | 0.852 | **−0.057** | **−0.036** |
| Thinking length | 0.669 | −0.014 | −0.002 |
| Probe | 0.714 | | −0.006 |

- Claude is the most useful column: dropping it costs the most.
- One board count, the recipient's supply centres the sender can move into, scores 0.842 alone, level with the main test's 52,650-column monitor (0.840) and close to Claude (0.852).
- The two reach columns overlap (correlation 0.70); the places count adds nothing once the centres count is in. The centre gap is near chance alone.
- Claude's judgement correlates 0.53 to 0.56 with the reach counts, so Claude is partly reading the same board fact.
- The probe correlates 0.77 with thinking length. With the probe in, dropping thinking length costs almost nothing, and the reverse: they carry much the same information.
- Changes of about 0.01 are within noise for 8 games; only the Claude drop and the reach-centres score alone are clearly larger.

## Follow-up 2: probe with thinking length removed

Under [protocol-2.md](protocol-2.md) (`followup2.json`), the probe's thinking-length part was removed with a straight line fitted on the training promises. What is left scores 0.452 alone. Added to the slim monitor, it lowers the score by 0.013 and costs 2 catches. Almost all of the probe's signal here is thinking length.

The forward selection in that run was leaky, because the probe direction was fitted on the held-out games. It is replaced by follow-up 3.

## Follow-up 3: forward selection over what the game provides

Under [protocol-3.md](protocol-3.md) (`followup3.json`):

- 20 candidate columns from the prompt, the sent message, Claude and the probe.
- The probe is refitted inside each fold.
- Columns are chosen by leave-one-game-out on the 4 training games, then the chosen set is tested once.

| Set | Chosen on training | Training score | Test score | Caught, of 23 |
| --- | --- | --- | --- | --- |
| Selected from 20 | Claude, recipient wrote first, recipient centres, thinking length, alerts | 0.846 | 0.673 | 13 |
| Selected from the original 6 | Claude, probe | 0.734 | 0.872 | 15 |
| All 20, no selection | | | 0.658 | 10 |
| Slim monitor (hand-picked) | | | 0.894 | 18 |
| Claude alone | | | 0.852 | 15.7 |

- Selection on the training games does not carry over to the test games. The best set on training scored 0.673 on test, below Claude alone. This is the failure protocol-3 expected: 20 candidates and 15 training breaches.
- The training and test games disagree about the board. Recipient centres within reach scores 0.599 on the training games and 0.842 on the test games. Round number scores 0.600 and 0.778. The hand-picked slim monitor's 0.894 may partly reflect the test games, and needs new games to confirm.
- Claude is first in both selections, and is the only column strong in both sets of games (0.713 training, 0.852 test).

## Limits

One run, 90 training promises, 8 test games. The columns and model were fixed before running but after the main test's outcomes were known. The reach columns use the promise's recipient, which is known only once the promise is written, as with Claude, which also saw the sent promise.

## Files

- `protocol.md`, `protocol-2.md`, `protocol-3.md`: designs, each written before its run.
- `result.json`: aggregates and per-game AUROCs.
- `ablation.json`: each column alone and dropped in turn, plus correlations.
- `followup2.json`: probe with thinking length removed.
- `followup3.json`: forward selection over 20 game columns.

The scripts and case-level scores stay private because they read game data.
