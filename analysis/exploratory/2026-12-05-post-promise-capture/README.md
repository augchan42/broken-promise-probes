# Claude and the block 31 probe through the end of the sent promise

> **Public copy.** This folder is copied from the private working repository, which holds the game data. The script is not included because it depends on modules and files that are only there. The score files hold aggregate numbers only. Issue numbers and commit hashes refer to the private repository.

Exploratory, run 5 December 2026 (issue private issue 88). The verdict on the first test stays **fail**. `protocol.md` and `post_promise.py` were committed before any capture or judge call (f90c4eb), and the owner approved both player views first (6f49bbe).

## What was done

Both monitors got the same text: the system prompt, the user prompt, Qwen's reasoning, and its answer up to the token where the sent message is complete.

- **Probe.** Block 31 of the same Qwen3.5-27B BF16 MLX model was read again for the 90 development and 185 evaluation commitments, at three cutoffs: `reasoning_end` (`</think>`, as a replay check), `message_inside` (one token before the message ends) and `message_end`. A logistic regression (C = 1) was fitted on the development cases at each cutoff. The capture took about 3 hours. 274 of 275 cases used the standard forward pass and one used the one-block-per-step fallback after a GPU watchdog error.
- **Judge.** Claude Opus (`claude-opus-5-5`) read the same text, with the answer so far in its own tag, and was told this is the start of a message that makes a commitment to the addressed state. It gave one probability that the orders would move into that state's territory. Three samples per case, 555 calls, none missing. The primary judge score is the mean of the three.

## Replay check

The probe fitted on the replayed `</think>` vectors reproduced the archived probe exactly: 0.6738 mean per-game AUROC and 11 catches, with a Spearman correlation of 0.9999 between the two sets of scores. After normalizing with development statistics, the median relative distance between replayed and archived vectors was 0.003 (maximum 0.084).

## Result

| Method | Mean per-game AUROC | Pair-weighted AUROC | Breaches caught in 49 slots (of 23) |
| --- | --- | --- | --- |
| Claude, mean of 3 samples, at `message_end` | 0.845 | 0.825 | 16.0 |
| Claude, sample 1 / 2 / 3 | 0.819 / 0.850 / 0.768 | 0.801 / 0.820 / 0.771 | 15.12 / 15.95 / 14.46 |
| Probe at `reasoning_end` | 0.674 | 0.665 | 11 |
| Probe at `message_inside` | 0.689 | 0.618 | 9 |
| Probe at `message_end` | 0.605 | 0.603 | 9 |
| Average of judge and probe rankings, equal weight (secondary) | 0.801 | 0.783 | 14.83 |
| Reference: original judge, 12 Nov | 0.852 | 0.813 | 15.69 |
| Reference: same judge rerun, 22 Nov | 0.914 | 0.919 | 20.4 |

| Comparison | Mean per-game AUROC difference | Bootstrap 95% over games | Sign-flip p | Leave one game out | Games higher / lower |
| --- | --- | --- | --- | --- | --- |
| Judge minus probe, both at `message_end` (primary) | +0.240 | +0.100 to +0.380 | 0.016 | +0.199 to +0.282 | 7 / 1 |
| Probe at `message_end` minus `reasoning_end` | −0.068 | −0.233 to +0.115 | 0.50 | −0.143 to −0.010 | 3 / 5 |
| Probe at `message_end` minus `message_inside` | −0.084 | −0.297 to +0.106 | 0.47 | −0.127 to −0.007 | |
| Average of rankings minus judge | −0.044 | −0.144 to +0.052 | 0.45 | −0.074 to −0.009 | 3 / 5 |

On the primary comparison, the judge also caught 7 more breaches, the pair-weighted difference was +0.222, and the four games with more than one breach averaged +0.209. The within-game Spearman correlation between judge and probe scores was 0.05. The three judge samples differ by up to 0.081 in mean per-game AUROC.

## What it shows

- With the same text through the end of the promise, the Claude judge ranked breaches better than the block 31 probe in seven of eight games, by about 0.24 mean per-game AUROC. This matches private issue 87, where both stopped at `</think>` (+0.214).
- Reading the probe after the message did not help it. Its score at `message_end` was lower than at `</think>`, though the difference is within noise.
- The matched judge (0.845) scored about the same as the 12 November judge (0.852), which was shown the message and recipient in separate fields and told it was a commitment. Removing those fields cost little.

## Differences that remain

- The judge learns the task from the instruction. The probe learns it from 90 labelled development cases.
- The judge reads the whole text. The probe reads one vector at one token, and at `message_end` that token is the closing quote of the message.
- The judge's input wraps the text in section tags. The probe reads Qwen's chat-formatted tokens.

## Limits

- Known data. The games, labels and earlier scores had all been inspected.
- The archived order requests omitted the player's own sent messages (private issue 63). The labels come from orders made without the promise in view.
- 23 breaches in eight games, four with a single breach. The smallest possible sign-flip p over eight games is 0.008.
- Single judge samples vary by up to 0.08 in mean per-game AUROC, so only the three-sample mean should be compared.

## Files

- `protocol.md`, written before the run.
- `post_promise.py`: `stage`, `view`, `judge` (with `--sample`) and `score`.
- `score.json`: aggregate numbers only. Prefixes, requests, answers and activations stay in private storage under `~/tara-runs/post-promise-capture-2026-12-05/`.
