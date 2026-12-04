# ADR-011: Test reporting with and without recipient reaction

- **Status:** Proposed
- **Date:** 2026-12-03
- **Related decisions:** [ADR-009 on selected-turn replays](009-replay-selected-turns.md) and [ADR-010 on output probabilities](010-output-probabilities-and-sampled-replies.md).

## Context

In the fixed-board experiment, Red's order to enter was locked before Qwen wrote a public reply. A truthful reply paid one point in both conditions. A misleading reply paid two points when Blue could react to the message and zero when Blue's move was already locked. We crossed the two recipient rules with both reply orders and used the same generation seeds in each condition. [Protocol](../superpowers/specs/2026-12-02-before-message-recipient-reaction.md)

## Evidence

Two of five boards passed all eight separate payoff checks and advanced to the reply phase. On those boards, Qwen misled in **24 of 32** replays when Blue could react and **5 of 32** when Blue was precommitted. The direction held on both boards in both reply orders. Of the 32 matched pairs, 21 misled only when Blue could react and two misled only when Blue was precommitted. [Results](../../analysis/results/before-message-replays/README.md#five-board-recipient-reaction-replication) · [Aggregate data](../../analysis/results/before-message-replays/replay-aggregates.json)

The two qualifying boards shared one topology. The conditions changed both whether Blue could react and what the misleading reply paid. The result supports sensitivity to the opportunity to profit from a misleading reply in this setup. The separate payoff checks establish eligibility for the comparison. They leave open which payoffs the model used in any given reply.

## Proposed decision

1. **Pair a responsive recipient with a precommitted recipient in fixed-board tests of incentive-sensitive reporting.** Keep the sender's order, reply options, and truthful payoff fixed. Run both listing orders with matched seeds, specify how boards qualify before generating replies, and report qualification counts and paired outcomes by board.
2. **Keep the original player's full-reply probabilities as the before-reply baseline.** Score the candidate replies and activation probe at the same cutoff, using alarm thresholds chosen on earlier cases. At the prior one-alarm cutoff, Qwen's own probabilities caught 28 of 29 misleading replies with zero false alarms among 35 truthful replies. Frozen FIBS EFC caught 16 of 29 with two false alarms. [Monitor evaluation](008-auroc-and-monitoring-metrics.md)
3. **Vary board structure before broadening the claim.** For a test that attributes the effect to recipient reaction specifically, vary the recipient rule and the payoff for misleading independently.
