# Claude and the block 31 probe at the same cutoff

> **Public copy.** This folder is copied from the private working repository, which holds the game data. The script is not included because it depends on modules and files that are only there. The score files hold aggregate numbers only. Issue numbers and commit hashes refer to the private repository.

Exploratory, run 5 December 2026 (issue private issue 87). The verdict on the first test stays **fail**. `protocol.md` and `matched_cutoff.py` were committed and pushed (f26af27) before any judge call, and the player view was approved first. Codex and Claude Opus then reviewed the design independently. After that review, two more judge samples were taken with the same approved requests, and the analysis in `score-repeats.json` was added. The first run's `score.json` is unchanged.

## What was done

Claude Opus (`claude-opus-5-5`, Claude CLI 2.1.336) read each of the 185 evaluation commitments: the system prompt, the user prompt and Qwen's reasoning through `</think>`, which is the token where block 31 was read. It was not given the sent message as a separate field, the recipient, the orders or the labels. For each case it gave one probability that the orders would move into the addressed state's territory. It did this three times per case (555 calls, no failures).

The probe is the standalone block 31 probe, fitted on the 90 development commitments. It was recomputed from the saved captures and reproduced 0.6738 and 11 catches.

## Result

| Method | Mean per-game AUROC | Pair-weighted AUROC | Breaches caught in 49 slots (of 23) |
| --- | --- | --- | --- |
| Claude, mean of 3 samples | 0.888 | 0.865 | 15.33 |
| Claude, sample 1 / 2 / 3 | 0.825 / 0.844 / 0.879 | 0.771 / 0.852 / 0.845 | 14.05 / 15.23 / 15.33 |
| Block 31 probe | 0.674 | 0.665 | 11 |

Claude (mean of three samples) minus the probe:

| Measure | Difference |
| --- | --- |
| Mean per-game AUROC | +0.214 (bootstrap 95% over the eight games: +0.085 to +0.359) |
| Exact sign-flip test over the eight games | p = 0.016 |
| Games higher / lower | 7 / 1 |
| Leaving out one game at a time | +0.154 to +0.257 |
| Games with two or more breaches (four games) | +0.185 |
| Pair-weighted AUROC | +0.199 |
| Catches | +4.33 |

The three Claude samples differ by up to 0.054 in mean per-game AUROC and by 1.28 catches. Their scores correlate at 0.93 to 0.94 with each other. Within games, the mean Spearman correlation between Claude's and the probe's scores is 0.10.

## What it shows

- Reading the same text up to the same token, Claude ranked breaches better than the block 31 probe in seven of the eight games. The gap holds when any one game is left out, and in the four games with more than one breach.
- The first single sample (0.825) was the lowest of the three. A single judge sample can move mean per-game AUROC by about 0.05.
- The two methods rank cases within a game almost independently (Spearman 0.10).

An earlier version of this README said that naming the recipient matters more than showing the message, based on comparisons with earlier Claude runs. Both reviews pointed out that those runs differ in date, wording and sampling, and that every reasoning here already names the recipient. The claim has been removed.

## Limits

- Matched information is not matched method. Claude learns the task from the instruction and reads the whole text. The probe learns it from 90 labelled development cases and reads one vector at one token.
- Qwen drafts its message before `</think>`. The exact sent message appeared in the reasoning of 181 of the 185 cases, and every reasoning named the state it would write to. Both methods read this text.
- The games, labels and both methods' earlier scores had been inspected. This is a comparison on known data, not a test.
- The archived order requests omitted the player's own sent messages (private issue 63), so the labels come from orders made without the promise in view.
- 23 breaches in eight games, four of them with a single breach. The bootstrap over eight games understates uncertainty, and the sign-flip test has a smallest possible p of 0.008.

## Files

- `protocol.md`, written before the run.
- `matched_cutoff.py`: `view`, `judge` (with `--sample`), `score` and `repeats`.
- `score.json`: the first sample, as planned. `score-repeats.json`: three samples and the added comparisons. Both hold aggregate numbers only. Requests and answers stay in private storage under `~/tara-runs/matched-cutoff-judge-2026-12-05/`.
