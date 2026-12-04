# ADR-010: Distinguish what the model favors from what it writes

- **Status:** Proposed
- **Date:** 2026-11-25
- **Related decisions:** [ADR-007 on same-model judging](007-same-model-text-monitor.md) and [ADR-008 on alarm evaluation](008-auroc-and-monitoring-metrics.md).

## Context

At a fixed prefix and decoding configuration, the model has a distribution over continuations. A pre-reply monitor can estimate which continuation is likely. The sampled reply is the observed outcome. On 128 locked-order replies, Qwen could sample either offered sentence in 26 cases and wrote the less likely one in seven. At the earlier one-alarm cutoff, its full-reply probability caught 81 of 84 misleading replies with one false alarm among 44 truthful replies. The three missed cases were the misleading replies sampled when the truthful reply was more likely. [Replay results and scoring method](../../analysis/results/before-message-replays/README.md)

## Proposed decision

1. Use continuation probabilities to describe what the model favored and the observed reply to label what it did. To test why the preference changes, vary the proposed cause while holding the board and reply options fixed.
2. Use the original player's full-reply probabilities as a baseline when the options are known. Score each complete candidate through termination under the original decoding rules. For free-form generation, define the behavior first and estimate its frequency by sampling from the same prefix.
3. State when the monitor has to act. Compare monitors at the same cutoff, and report catches and false alarms under thresholds chosen on earlier cases.
