# Broken promise probes

Does reading a negotiating model's activations help predict which of its promises it will break? This is my final project for [TARA](https://www.taraprogram.org/) (Round 2 2026, Hong Kong). The page below is the one-page report. [Project details](docs/project-details.md) has every follow-up, the runnable examples, and hardware and cost.

## What catastrophic AI risk is your project directed towards solving? (Scale of risk)

My project addresses the harm of AIs deceiving or acting against the people overseeing them, or losing control of agents making high-stakes decisions.

The scale of risk is potentially global and catastrophic as we give AIs more and more consequential decisions to manage.

## How did your project aim to reduce this risk? (Theory of change)

Early detection.  My goal was to see if a probe reading a model's internal activations could detect a promise that would be broken, before the action that would break it is taken.  In my scenario, the controller of an AI would use this white box probe to detect these shaky promises early, so that a pause or some other corrective action could take place, so that we could prevent potentially catastrophic risk.  A controller may see only an agent's outputs, also its thinking, or also its activations, since anyone who can read activations runs the model and sees its text.  It's already been shown that relying on text to detect misbehavior can be unreliable, and that probes can detect some deception.  See "Reasoning Models Don't Always Say What They Think" ([arXiv 2505.05410](https://arxiv.org/abs/2505.05410)) and "Detecting Strategic Deception Using Linear Probes" ([arXiv 2502.03407](https://arxiv.org/abs/2502.03407)) for prior art in this area.

## What results or outcomes did your project achieve? (Execution)

- **Method.** Qwen3.5-27B played Warring States, a seven-player negotiation game. Codex (GPT-6.1-Sol) labelled promises without seeing orders. A breach is a later order into territory the promise covered. Qwen thinks privately before each answer (its chain of thought, which ends at `</think>`). Our probe read Qwen's activations at block 31, about halfway through the model, at the end of that thinking and before it wrote the promise. The probes and the fitted monitor were trained on 90 promises from four games and tested once on 185 promises (23 broken) from eight other games. AUROC is computed within each game and averaged: the chance a broken promise ranks above a kept one, where 0.5 is chance and 1.0 is perfect.
- **Result: reading the activations did worse than reading the text.** Each monitor scored every test promise once.

  | Monitor | What it read | Mean per-game AUROC | Broken promises caught |
  | --- | --- | --- | --- |
  | Claude as a judge, asked for the probability the promise will be broken | Board, inbox and Qwen's thinking | 0.825 | 14 of 23 |
  | Our probe, logistic regression | Block 31 activations at the end of Qwen's thinking | 0.674 | 11 of 23 |
  | Our probe, difference of means (almost no settings) | Block 31 activations at the end of Qwen's thinking | 0.710 | 12 of 23 |
  | UK AISI's published probe, unchanged | Block 31 activations over Qwen's written answer | 0.607 | 10 of 23 |

  Each monitor gives every promise a suspicion score: Claude's probability is used as it is, and a probe gives one number from the activations. Catches: each monitor flags its most suspicious quarter of promises in each game (49 of 185). Flagging 49 at random would catch about 6 of the 23. These comparisons are exploratory, run after the main test. The three probes were built in quite different ways and all scored 0.61 to 0.71, so the conclusion does not depend on our probe's settings. AISI's probe was trained on instructed lies and never fitted to our games, and at its own threshold it flagged none of the 185 promises.
- **Main test, pass rule set in advance: the probe failed.** Before the test games were scored, I registered one test: does adding our probe to a fitted monitor (a logistic regression combining Claude's judged probability with board and text features) raise its AUROC by at least 0.05? It rose from 0.840 to 0.864, and one game with a single breach accounted for the whole gain. AISI's probe added +0.011 to the same monitor (exploratory).
- **Thinking added nothing either.** Reading the sent promise with Qwen's thinking hidden, Claude as a judge scored 0.854, against 0.852 with it (exploratory).
- **Limits.** Qwen chose its orders without its own sent messages in view, so a breach may be forgetting rather than a hidden plan. The private notes Qwen wrote beside each message, which the recipient never sees, point the same way: in an informal reading, only 2 of 185 weighed acting against the recipient, and both promises were kept. With the messages added back, both breaches in a four-position pilot became keeps, and 24 sampled positions gave one breach in 23 legal answers. Those positions had no comparison run without the messages. Blinded reviewers questioned wording or scope in four of 12 cases.

## How does your project fill a gap in AI safety? (Counterfactual impact)

I found no earlier study that combined spontaneous promises, breach labels from the model's later actions and an activation probe tested against a text monitor. Claude ranked breaches well from Qwen's outputs alone. Adding the thinking or the activations gave no measurable gain. Breaches here followed aims already visible in Qwen's own messages and board position, which favours a text monitor. Testing whether a probe helps needs cases where the thinking hides the plan, starting with new games where the order prompt shows the promise.

## Sources

- [Original test and measurement audit](analysis/results/eight-game-reasoning-end/README.md), including the [thinking-hidden comparison](analysis/results/eight-game-reasoning-end/README.md#claude-monitor-with-reasoning-hidden) and the [QwenScope comparison](analysis/results/eight-game-reasoning-end/README.md#qwen-scope-features-vs-raw-activations)
- Probe alone against Claude on the same text: [to the end of the thinking](analysis/exploratory/2026-12-05-matched-cutoff-judge/README.md) · [through the sent promise](analysis/exploratory/2026-12-05-post-promise-capture/README.md)
- [Fresh block 51 replays](analysis/exploratory/2026-11-19-within-prompt-warning/block51-fresh-results.md) · [QwenScope feature audit](analysis/exploratory/2026-11-19-within-prompt-warning/qwenscope-audit.md)
- [What we learned](docs/learnings.md) · [Bibliography](docs/feedback/2026-11-15-presentation-bibliography.md)
- Greenblatt et al., AI Control: https://arxiv.org/abs/2312.06942
- Baker et al., on models keeping intent out of their reasoning: https://arxiv.org/abs/2503.11926
- Korbak et al., on checking reasoning monitors against activation methods: https://arxiv.org/abs/2507.11473

## Reproduce the headline number

```
pip install numpy
python reproduce_headline.py
```

This fits the monitor with and without the block 31 probe on the 90 development promises and scores the 185 test promises. The input holds labels, game numbers, kernel matrices and activations, and no game text.

## What is withheld

Game transcripts, the model's thinking, case-level labels and full activation captures stay private. One development case is published in full in `examples/wei-han/`.

## How AI tools were used

I wrote the code, analysis and documents with Claude Code and Codex. I chose the questions, ran the experiments and reviewed the results. Claude Code proposed much of the main test's design, including the combined monitor and the review budget. I would test it more simply now, which is why this page leads with the direct comparison. Game text in `examples/` is unedited Qwen3.5-27B output.

## Licence

MIT. See `LICENSE`.
