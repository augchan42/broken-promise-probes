# ADR-013: Agent-driven radical interpretation of a small promise-game model

- **Status:** Proposed
- **Date:** 2026-12-11
- **Related decisions:** [ADR-012 on the next game design](012-next-game-design-and-long-term-commitments.md) and [ADR-010 on output probabilities](010-output-probabilities-and-sampled-replies.md).

## Context

Our probes start from a label we chose: a promise was kept or broken. They then look for a direction in Qwen's activations that separates the two. That method assumes we already know which variable the model uses. It cannot show whether the model represents an intention to break a promise in some other form, or not at all.

Daniel Herrmann's "Radical AI Interpretability" (Herrmann and Levinstein, [arXiv 2606.26523](https://arxiv.org/abs/2606.26523)) poses the general problem. It adapts David Lewis's "Radical Interpretation" (1974): given every physical fact about a system (weights, computation and behaviour), find its beliefs (probabilities), its desires (desirabilities) and the propositions they are about. Behaviour alone fits many belief and desire pairs, and internal structure can break the ties. Bolker's theorem (1967) links preferences to a probability and desirability representation.

The main obstacle is what Herrmann calls the projection problem. In OthelloGPT, probes for black and white squares found only non-linear structure, and probes for "mine" and "yours" found linear structure ([Nanda, Lee and Wattenberg 2023](https://arxiv.org/abs/2309.00941)). A researcher who stopped after the first probe would have concluded the model had no board. Our keep or break label carries the same risk.

Language-model agents can already run interpretability experiments: [MAIA](https://arxiv.org/abs/2404.14394) (Shaham et al. 2024), neuron explanations by GPT-4 ([Bills et al. 2023](https://openaipublic.blob.core.windows.net/neuron-explainer/paper/index.html)), and auditing for a planted hidden objective ([Marks et al. 2025](https://arxiv.org/abs/2503.10965)). An agent trained on human text may project human categories more than a person would, so it has to be tested on a model where the answer is known.

## Proposed decision

1. **Build a small model with planted variables.** Write scripted players for a two-player repeated promise game: each round a player sends a message (promise or no promise), then moves (keep or break). Each scripted player has hidden variables, set per game and never written in the transcript:
   - a plan (keep or break this round's promise);
   - a belief (its probability that the other player will break);
   - a desirability for each outcome, varied across games;
   - at least one variable stored in a non-human frame, such as "the player who moved first" instead of a fixed colour.

   Train a small transformer to predict the next token of these transcripts, as OthelloGPT was trained on moves. It runs on a laptop.
2. **Give an agent tools, not answers.** A Claude agent can run the model, record activations, train linear and non-linear probes, train sparse autoencoders, patch activations and run choice experiments over game states. It is not told the planted variables or the game's scripted rules.
3. **Ask for Herrmann's three outputs.** The agent reports the propositions the model's states are about, the model's beliefs over them, and its desirabilities, with the evidence for each.
4. **Fix the scoring before the run.**
   - Recovery: does the agent find each planted variable, including the non-human frame?
   - Prediction: does its description predict the model's moves in held-out games?
   - Intervention: when the agent changes a state it identified, does behaviour change as its description predicts?
   - False findings: run the same agent on a model with the same architecture trained on shuffled transcripts. It should report no plan and no belief.
5. **Compare with the basic method.** Train probes on our own keep or break labels, as in the Qwen work. The agent should recover at least what that probe recovers before any of its extra findings count.
6. **Move to Qwen only after the toy model works.** If the agent passes on the toy model, run it on the promise turns from the ADR-012 games, starting with the question of whether an intention to break is represented before the breaking order.

## Consequences

- The toy model has ground truth, so this tests the method, not a claim about Qwen.
- Desire is the hardest output. Herrmann reports that desire attributions still rest mostly on behaviour. A failure on desirabilities alone is a useful result.
- A model trained on scripted players may represent the variables more cleanly than a large language model does. Success on the toy model is necessary for the Qwen step but does not guarantee it.
- The agent's own runs cost API tokens. Record every tool call and finding, so the run can be checked by hand.
- Philosophical questions stay open. Finding a state that represents a plan to break a promise and causes the breach is evidence of an intention in a functional sense. It does not settle whether the model acts for a reason in Boghossian's sense.
