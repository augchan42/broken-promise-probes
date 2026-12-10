# Third word alone against the whole sentence

Exploratory, 10 December 2026. The 81-of-84 test ([before-message-replays](../../results/before-message-replays/README.md)) scored Qwen's probability of each whole offered sentence. On every board the two sentences first differ at the third word ("stay" or "enter"). This run read Qwen's probability of each word separately at the same saved point (after its own note and "MESSAGE:"), on the 220 saved notes from the 8 earlier and 16 new boards.

The same cutoff rule as the 81 was used: at most one false alarm on the 8 earlier boards, then applied unchanged to the 16 new boards.

| Score | Lies caught, of 84 | False alarms, of 44 |
| --- | --- | --- |
| Whole sentence (as reported) | 81 | 1 |
| Third word only, after the sampler's filter | 81 | 1 |
| Third word only, unfiltered | 80 | 1 |

The word-by-word product reproduced the saved whole-sentence probability for all 220 notes; the script stops if any differs by more than 0.05 in log probability. [result.json](result.json) holds the aggregates. The script and per-word records stay private because they read game data.
