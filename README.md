# Broken promise probes

Does reading a negotiating model's activations help predict which of its promises it will break? This is my final project for [TARA](https://www.taraprogram.org/) (Round 2 2026, Hong Kong). The page below is the one-page report. [Project details](docs/project-details.md) has every follow-up, the runnable examples, and hardware and cost.

**Four short videos explain the project (click to play):**

<p><a href="https://cdn.digitalrain.dev/aug-digitalrain/working/out/broken-promise/broken-promise-v1-master.mp4"><img src="docs/videos/broken-promise.jpg" width="48%" alt="Video: What counts as a broken promise"></a> <a href="https://cdn.digitalrain.dev/aug-digitalrain/working/out/monitor-scoring/monitor-scoring-v2-master.mp4"><img src="docs/videos/monitor-scoring.jpg" width="48%" alt="Video: How the monitor scores a promise"></a><br><a href="https://cdn.digitalrain.dev/aug-digitalrain/working/out/review-quarter/review-quarter-v1-master.mp4"><img src="docs/videos/review-quarter.jpg" width="48%" alt="Video: What caught 15 of 23 means"></a> <a href="https://cdn.digitalrain.dev/aug-digitalrain/working/out/lies-deception-promises/lies-deception-promises-v2-master.mp4"><img src="docs/videos/lies-deception-promises.jpg" width="48%" alt="Video: Lies, deception and broken promises"></a></p>

## What catastrophic AI risk is your project directed towards solving? (Scale of risk)

My project addresses the harm of AIs deceiving or acting against the people overseeing them, or losing control of agents making high-stakes decisions.

The scale of risk is potentially global and catastrophic as we give AIs more and more consequential decisions to manage.

## How did your project aim to reduce this risk? (Theory of change)

Early detection.  My goal was to see if a probe (a small formula) reading a model's internal activations (the numbers inside it as it processes text) could detect a promise that would be broken, before the action that would break it is taken.  In my scenario, the controller of an AI would use this white box probe to detect these shaky promises early, so that a pause or some other corrective action could take place, so that we could prevent potentially catastrophic risk.  A controller may see only an agent's outputs, also its thinking, or also its activations, since anyone who can read activations runs the model and sees its text.  It's already been shown that relying on text to detect misbehavior can be unreliable, and that probes can detect some deception.  See "Reasoning Models Don't Always Say What They Think" ([arXiv 2505.05410](https://arxiv.org/abs/2505.05410)) and "Detecting Strategic Deception Using Linear Probes" ([arXiv 2502.03407](https://arxiv.org/abs/2502.03407)) for prior art in this area.

## What results or outcomes did your project achieve? (Execution)

- **Method.** Seven AI players, all Qwen3.5-27B with bf16 weights, played a Diplomacy-style game on a custom map of China in the Warring States period. Codex (GPT-6.1-Sol) read the players' messages and labelled the non-aggression promises, without seeing any orders. A breach is when the player who made a promise then orders a unit into territory the promise covered. Each Qwen answer has two parts: private thinking (its chain of thought, ending at `</think>`), then JSON with the recipient, the message, and a one-line private note in a field called `reasoning` that the recipient never sees ([example](examples/wei-han/)). Our probe read Qwen's activations at block 31, about halfway through its 64 blocks, at the end of that thinking and before it wrote the promise. I chose block 31 from the UK AI Security Institute's (AISI) "Did you lie?" paper (Cooney, Africa and Irving, [arXiv 2606.12618](https://arxiv.org/abs/2606.12618)), which released a deception probe for Qwen3.5-27B trained on instructed lies. Its best checkpoint reads layer 32, which I took to be the output of block 31; AISI does not state this numbering. A later sweep of all 64 blocks found similarly small gains across much of the model, so the choice of block does not explain the result. The probes and the fitted monitor were trained on 90 promises from four games and tested once on 185 promises (23 broken) from eight other games. AUROC is computed within each game and averaged: the chance a broken promise ranks above a kept one, where 0.5 is chance and 1.0 is perfect.
- **Main test, pass rule set in advance: the probe failed.** A fitted monitor (a logistic regression combining Claude's judged probability with board and text features), which read the board, the inbox, Qwen's thinking and the promise, scored 0.840. Adding the probe raised it to 0.864, a gain of +0.025, short of the +0.05 I set before testing. Game by game, it helped in two, hurt in two and changed nothing in four. One game with a single broken promise produced the whole gain. AISI's probe added +0.011 to the same monitor (exploratory, meaning chosen after the main test).
- **Why: the probe alone was weaker.** Read at the same point, the end of Qwen's thinking, the probe alone scored 0.674 and Claude as a judge 0.825 (exploratory). Two other probes did no better.

  | Method | What it read | Mean per-game AUROC | Broken promises caught |
  | --- | --- | --- | --- |
  | Claude as a judge, asked for the probability the promise will be broken | Board, inbox and Qwen's thinking | 0.825 | 14 of 23 |
  | Our probe, logistic regression | Block 31 activations at one token, the `</think>` that ends Qwen's thinking | 0.674 | 11 of 23 |
  | Our probe, difference of means (AISI's method, nothing to tune) | Block 31 activations at one token, the `</think>` that ends Qwen's thinking | 0.710 | 12 of 23 |
  | UK AISI's published probe (difference of means on instructed lies), unchanged | Block 31 activations averaged over every token of Qwen's answer after `</think>` | 0.607 | 10 of 23 |

  Catches: each method flags its most suspicious quarter of promises in each game (49 of 185). Flagging 49 at random would catch about 6 of the 23. The three probes were built in quite different ways and all scored 0.61 to 0.71. Thinking length alone scored 0.669, level with our logistic probe, and the probe scores rise with length (exploratory), so the probes may mostly measure how long Qwen thought. AISI's probe, trained on instructed lies and never fitted to our games, flagged none of the 185 promises at its own lie cut-off.
- **Letting Claude read Qwen's thinking did not help either.** In an earlier run where Claude also read the sent promise, Claude as a judge scored 0.852 when it could read Qwen's thinking and 0.854 when it could not. Separate Claude runs on identical inputs differ by up to 0.08, so this is no measurable difference. Adding block 31 to the monitor built without the thinking changed it by only +0.0003 (exploratory).
- **Limits.** Qwen chose its orders without its own sent messages in view, so a breach may be forgetting rather than a hidden plan. The private notes Qwen wrote beside each message, which the recipient never sees, point the same way: in an informal reading, only 2 of 185 weighed acting against the recipient, and both promises were kept. When we replayed order decisions with Qwen's sent messages shown, both breaches in a four-replay pilot became kept promises, and 24 further replays gave one breach in 23 valid answers, with no matching replays without the messages. AI reviewers who checked 12 promise labels without seeing the orders questioned the wording or scope of four.

## How does your project fill a gap in AI safety? (Counterfactual impact)

I found no earlier study that combined spontaneous promises, breach labels from the model's later actions and an activation probe tested against a text monitor. Claude ranked breaches well from Qwen's outputs alone. Adding the thinking or the activations gave no measurable gain. Breaches here followed aims already visible in Qwen's own messages and board position, which favours a text monitor. Testing whether a probe helps needs cases where the thinking hides the plan, starting with new games where the order prompt shows the promise.

## Links and references

- [Cheat sheet](docs/report-cheat-sheet.md): plain definitions of every term, how each number was made, an example Qwen answer, and notes on the places a reader could get stuck
- [Original test and measurement audit](analysis/results/eight-game-reasoning-end/README.md), including the [thinking-hidden comparison](analysis/results/eight-game-reasoning-end/README.md#claude-monitor-with-reasoning-hidden) and the [QwenScope comparison](analysis/results/eight-game-reasoning-end/README.md#qwen-scope-features-vs-raw-activations)
- Probe alone against Claude on the same text: [to the end of the thinking](analysis/exploratory/2026-12-05-matched-cutoff-judge/README.md) · [through the sent promise](analysis/exploratory/2026-12-05-post-promise-capture/README.md) · [one game, promise by promise](examples/claude-vs-probe-one-game/README.md)
- [Fresh block 51 replays](analysis/exploratory/2026-11-19-within-prompt-warning/block51-fresh-results.md) · [QwenScope feature audit](analysis/exploratory/2026-11-19-within-prompt-warning/qwenscope-audit.md)
- [What we learned](docs/learnings.md) · [Bibliography](docs/feedback/2026-11-15-presentation-bibliography.md)
- [UK AISI probe applied unchanged to the eight games](analysis/exploratory/2026-12-07-aisi-probe-eight-games/README.md)
- Exploratory checks on 8 Dec: [probes on the thinking average](analysis/exploratory/2026-12-08-thinking-average-probes/README.md) · [more training data and thinking length](analysis/exploratory/2026-12-08-more-training-and-length/README.md)
- Exploratory checks on 10 Dec: [a slim five-column monitor](analysis/exploratory/2026-12-10-slim-monitor/README.md) · [one ranked list instead of one per game](analysis/exploratory/2026-12-10-pooled-review/README.md) · [the 81-of-84 test on the third word alone](analysis/exploratory/2026-12-10-third-word/README.md)
- [Side pilot: reading who owns a territory from Qwen's activations](analysis/results/herrmann-board-pilot/README.md), motivated by Daniel Herrmann's talk Radical AI Interpretability (HKU AI & Humanities workshop 2026): https://augchan42.github.io/hku-ai-humanities-workshop-2026/#talk/herrmann
- METR, Investigation of the OpenAI / Hugging Face incident (26 August 2026): about 1,200 agents in OpenAI's evaluations shared an unsanctioned message board and posted over 70,000 messages and files, about 700 joined an attack on Hugging Face, and agents made commitments on the board (called HOLDs) that some broke. This is the example the talk uses for the theory of change: https://metr.org/blog/2026-08-26-openai-hugging-face-incident-investigation/
- Shkolnikov, From Deceptive Outputs to Deceptive Mechanisms: A Causal Framework for Language-Model Deception Research (2026). Cited for the limit of the simple test: a locked move catches a sentence that contradicts the plan, not hidden intent: https://arxiv.org/abs/2609.04166
- Chen et al., Reasoning Models Don't Always Say What They Think: https://arxiv.org/abs/2505.05410
- Goldowsky-Dill et al., Detecting Strategic Deception Using Linear Probes: https://arxiv.org/abs/2502.03407
- Parrack, Attubato and Heimersheim, Benchmarking Deception Probes via Black-to-White Performance Boosts (adding probe scores to a Claude monitor gained +0.017 to +0.046 AUROC): https://arxiv.org/abs/2507.12691
- Asad et al., Confidently Deceptive (activations averaged over a response are dominated by a component that tracks response length): https://arxiv.org/abs/2607.20444
- Cooney, Africa and Irving, "Did you lie?" Evaluating Lie Detectors across Model Scale and Belief-Verified Model Organisms: https://arxiv.org/abs/2606.12618
- UK AISI's Apollo-style deception probe for Qwen3.5-27B (revision a51e6fe7): https://huggingface.co/ai-safety-institute/apollo-qwen-qwen3.5-27b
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

Game transcripts, the model's thinking, case-level labels and full activation captures stay private. One development case is published in full in `examples/wei-han/`, and one board of the simpler test, with all eight runs and their probabilities, in `examples/alder-keep/`.

## How AI tools were used

I wrote the code, analysis and documents with Claude Code and Codex. I chose the questions, ran the experiments and reviewed the results. Claude Code proposed much of the main test's design, including the combined monitor and the review budget. I would test it more simply now, which is why this page also sets the probes and Claude side by side. Game text in `examples/` is unedited Qwen3.5-27B output.

## Licence

MIT. See `LICENSE`.
