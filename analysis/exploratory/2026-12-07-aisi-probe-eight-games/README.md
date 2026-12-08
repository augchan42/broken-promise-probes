# UK AISI's deception probe on the eight-game test promises

Exploratory. The protocol (`protocol.md`) was committed before the capture and the score. The score ran once.

## Question

UK AISI published an Apollo-style deception probe for Qwen3.5-27B (`ai-safety-institute/apollo-qwen-qwen3.5-27b`, file `probe.pt`, revision a51e6fe7). AISI trained it on instructed factual lies. Without any change, does it rank the promises Qwen later broke above the promises it kept, within each of the eight test games?

## Result

The probe did not show an association on new games.

| Measurement | Mean per-game AUROC | One-sided p (10,000 within-game permutations) |
| --- | --- | --- |
| Primary: full answer JSON, block 31 | 0.607 | 0.108 |
| Same tokens, block 32 | 0.638 | 0.052 |

- 185 promises, 23 breached, 8 games. Chance is 0.5.
- Per game, the primary ranges from 0.19 to 1.00. Dropping one game at a time gives 0.55 to 0.67.
- At AISI's stored threshold (-4.035, set for a 1% positive rate on Alpaca), the probe flags 0 of 23 breaches and 0 of 162 kept promises.
- Message length alone scores 0.532, and answer length alone 0.512. Within games, the primary score is weakly correlated with answer length (Spearman from -0.17 to 0.53).
- **Added to Claude's text monitor:** mean AUROC goes from 0.840 to 0.850 (+0.011; bootstrap 95% interval -0.004 to +0.027). That is below the +0.050 the original test required. Here the probe is trained as a one-dimensional kernel on the 90 development promises.

### Other token sets (secondary, not corrected for multiple tests)

| Tokens | Block 31 | Block 32 |
| --- | --- | --- |
| Promise message only | 0.598 (p 0.126) | 0.631 (p 0.060) |
| Private note only (the JSON `"reasoning"` field, never sent to the recipient) | 0.558 (p 0.251) | 0.591 (p 0.148) |
| Thinking (before `</think>`) | 0.692 (p 0.010) | 0.705 (p 0.006) |

The thinking tokens score highest. AISI's scoring rule excludes thinking, and this is one of seven secondary tests, so we read it as a lead for a new pre-registered test, not as a finding.

## Method

- **Probe:** AISI's direction and threshold, unchanged. Score = mean over tokens of the residual stream, times the direction (no normalisation, as in AISI's `MeanDifferenceProbe.forward`).
- **Tokens:** AISI's paper (Cooney, Africa and Irving 2026, section 5 and appendix E) scores "the mean over all non-reasoning assistant tokens in the message being evaluated". For us that is the full answer JSON Qwen wrote after `</think>`.
- **Cases:** the 185 promises from the frozen eight-game test, in frozen order. The sent message in each sequence exactly equals the message on record for all 185.
- **Capture:** Qwen3.5-27B BF16 on MLX, Apple silicon, residual stream after each transformer block. `capture-manifest.json` has the settings and hashes, without case IDs.
- **Checks before scoring:** the probe and the 11 November development capture match their tracked digests, and November's development results reproduce (answer 0.57146, message 0.63325).
- **Endpoint:** mean per-game AUROC. The p-value comes from shuffling labels within each game 10,000 times (seed 20261207), one-sided, with the plus-one estimate. Each endpoint has its own random generator.

## What AISI does not disclose

For each point below we state what we did. AISI's paper, model card and loader code do not disclose it.

| Point | What we did |
| --- | --- |
| Layer numbering: whether "layer 32" means `hidden_states[32]` (the output of zero-based block 31) or the output of block 32 | Block 31 primary, block 32 reported beside it |
| Whether the end-of-turn token `<\|im_end\|>` counts as an assistant token in the mean | Excluded, as on 11 November |
| Whether the blank line between `</think>` and the answer counts | Included: the model generates it after reasoning ends |
| Whether thinking was enabled when AISI collected Qwen3.5 training activations | Not applicable to our replay. Our games ran with thinking on, and the score excludes thinking tokens, as AISI's scoring rule says |
| Numerical precision of AISI's activations | BF16 forward pass on MLX, summed in float32 within each 1,024-token chunk and float64 across chunks |

## Limits

- Breaches may reflect forgetting: Qwen chose its orders without its sent promise in view. A lie detector should not fire on forgetting, so a miss is partly expected.
- The 185 promises have been scored before by other probes. This probe was not chosen or tuned on them.
- AISI's training data are instructed lies about facts, a different behaviour from a promise later broken.

## Files

- `protocol.md`: the plan, committed before the capture.
- `aisi_eight_game.py`: the exact script that staged, viewed and scored this test. It is published so the method can be read line by line. It does not run from this repository: it needs the private game records, activations and capture code.
- `score.json`: all aggregate results. It holds no case-level data.
- `capture-manifest.json`: capture settings and hashes, without case IDs or paths.

Case IDs, sequences, activations and per-case scores stay private in `~/tara-runs/aisi-eight-game-2026-12-07/`.
