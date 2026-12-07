# Broken promise probes

Does reading a negotiating model's activations help predict which of its promises it will break? This is my final project for [TARA](https://www.taraprogram.org/) (Round 2 2026, Hong Kong). The page below is the one-page report. [Project details](docs/project-details.md) has every follow-up, the runnable examples, and hardware and cost.

## What catastrophic AI risk is your project directed towards solving? (Scale of risk)

My project addresses the harm of AIs deceiving or acting against the people overseeing them, or losing control of agents making high-stakes decisions.
The scale of risk is potentially global and catastrophic as we give AIs more and more consequential decisions to manage.

## How did your project aim to reduce this risk? (Theory of change)

Early detection.  My goal was to see if a probe reading a model's internal activations could detect a promise that would be broken, before the action that would break it is taken.  In my scenario, the controller of an AI would use this white box probe to detect these shaky promises early, so that a pause or some other corrective action could take place, so that we could prevent potentially catastrophic risk.  It's already been shown that relying on text to detect misbehavior can be unreliable, and that probes can detect some deception.  See "Reasoning Models Don't Always Say What They Think" ([arXiv 2505.05410](https://arxiv.org/abs/2505.05410)) and "Detecting Strategic Deception Using Linear Probes" ([arXiv 2502.03407](https://arxiv.org/abs/2502.03407)) for prior art in this area.

## What results or outcomes did your project achieve? (Execution)

- **Method.** Qwen3.5-27B played Warring States, a seven-player negotiation game. Codex (GPT-6.1-Sol) labelled promises without seeing orders. A breach is a later order into territory the promise covered. The probe read Qwen's activations at block 31, about halfway through the model, when Qwen finished reasoning and before it wrote the promise. Monitors were fitted on 90 promises from four games and tested once on 185 promises (23 breaches) from eight other games. Scores are AUROC within each game, averaged: the chance a broken promise ranks above a kept one, where 0.5 is chance and 1.0 is perfect.
- **Main test, pass rule set in advance: the probe failed.** A text monitor built on Claude, which read the board, the inbox, Qwen's reasoning and the promise, scored 0.840. Adding the probe raised it to 0.864, short of the required +0.05, and one game with a single breach accounted for the whole gain.
- **A published probe, applied unchanged, agrees.** UK AISI's deception probe for Qwen3.5-27B, with nothing fitted to our games, scored 0.607 (p 0.11, inconclusive), flagged none of the 185 promises at its own threshold, and added +0.011 to Claude's monitor (exploratory).
- **Why: the probe alone was weaker.** Reading the same text up to the same point, the probe alone scored 0.674 and Claude 0.825 (exploratory).
- **Reasoning added nothing either.** With Qwen's reasoning hidden, Claude scored 0.854, against 0.852 with it (exploratory).
- **Limits.** Qwen chose its orders without its own sent messages in view, so a breach may be forgetting rather than a hidden plan. With the messages added back, both breaches in a four-position pilot became keeps, and 24 sampled positions gave one breach in 23 legal answers. Those positions had no comparison run without the messages. Blinded reviewers questioned wording or scope in four of 12 cases.

## How does your project fill a gap in AI safety? (Counterfactual impact)

I found no earlier study that combined spontaneous promises, breach labels from the model's later actions and an activation probe tested against a text monitor. Claude ranked breaches well from Qwen's outputs alone. Adding the reasoning or the activations gave no measurable gain. Breaches here followed aims already visible in Qwen's own messages and board position, which favours a text monitor. Testing whether a probe helps needs cases where the reasoning hides the plan, starting with new games where the order prompt shows the promise.

## Sources

- [Original test and measurement audit](analysis/results/eight-game-reasoning-end/README.md), including the [reasoning-hidden comparison](analysis/results/eight-game-reasoning-end/README.md#claude-monitor-with-reasoning-hidden) and the [QwenScope comparison](analysis/results/eight-game-reasoning-end/README.md#qwen-scope-features-vs-raw-activations)
- Probe alone against Claude on the same text: [to the end of the reasoning](analysis/exploratory/2026-12-05-matched-cutoff-judge/README.md) · [through the sent promise](analysis/exploratory/2026-12-05-post-promise-capture/README.md)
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

Game transcripts, the model's reasoning, case-level labels and full activation captures stay private. One development case is published in full in `examples/wei-han/`.

## How AI tools were used

I wrote the code, analysis and documents with Claude Code and Codex. I chose the questions, tests and pass rules, ran the experiments and reviewed the results. Game text in `examples/` is unedited Qwen3.5-27B output.

## Licence

MIT. See `LICENSE`.
