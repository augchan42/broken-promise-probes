# Broken promise probes

Does reading a negotiating model's activations help predict which of its promises it will break? This is my final project for [TARA](https://www.taraprogram.org/) (Round 2 2026, Hong Kong). The page below is the one-page report. [Project details](docs/project-details.md) has every follow-up, the runnable examples, and hardware and cost.

## What catastrophic AI risk is your project directed towards solving? (Scale of risk)

An AI agent with authority to act could make a promise while hiding a conflicting plan. If operators rely on what the agent writes, they could miss the warning until after a harmful action.

## How did your project aim to reduce this risk? (Theory of change)

I tested whether the model's internal activity adds warning beyond its written reasoning and messages. A controller may see only an agent's outputs, also its reasoning, or also its activations, since anyone who can read activations runs the model and sees its text. I compared what each level adds. A reliable warning could let the controller pause and review a planned action before it runs.

## What results or outcomes did your project achieve? (Execution)

- **Method.** Qwen3.5-27B played Warring States. Reviewers labelled promises without seeing orders. A breach is a later order into territory the promise covered. Monitors were fitted on 90 promises from four games and scored on 185 promises (23 breaches) from eight other games.
- **Reasoning and activations: the probe failed.** Claude read the board, inbox, reasoning and promise. A monitor using its scores and board and text cues scored 0.840 mean per-game AUROC. Adding a block 31 probe gave 0.864. The gain, +0.025 (95% interval −0.021 to +0.088), missed the preset +0.050. One game with a single breach supplied all of it.
- **Outputs only.** With Qwen's reasoning hidden, Claude alone scored 0.854, against 0.852 with it, and adding block 31 changed the monitor by +0.0003 (exploratory). Separate Claude runs on identical inputs differ by up to 0.08, so the reasoning added no measurable warning either.
- **The probe alone** scored 0.674, against 0.825 for Claude reading the same text to the same token (exploratory).
- **QwenScope.** On the eight games it scored 0.859 versus 0.864 for raw activations, with 17 catches each. The five features we checked explained little of the gain.
- **Fresh replays.** On 32 new order replays (15 breach–keep pairs), block 51 gave no consistent gain: 46.7% of pairs ranked correctly with it and 40.0% without, both below chance.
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
