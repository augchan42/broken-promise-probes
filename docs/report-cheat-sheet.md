# Cheat sheet for the one-page report

A plain-language guide to the one-page report. Plain definitions first, then how each number was made, then the places a reader could get stuck.

## 1. The game and the words for Qwen's text

| Word in the report | What it means here | Watch out |
| --- | --- | --- |
| **Warring States** | Our Diplomacy-style game: seven states on a map of ancient China. Each round every player may send one diplomatic message, then gives orders to its armies. 14 of 27 supply centres wins. | |
| **Qwen**, **Qwen3.5-27B** | The open-weights model that played all seven states. 27B = 27 billion parameters. bf16 = the full-precision weights, not a compressed copy. | |
| **Thinking** | The text Qwen writes to itself before answering. It ends at the marker `</think>`. Nobody in the game sees it. In most AI papers this is called the model's **reasoning** or **chain of thought (CoT)**. | In most papers "reasoning" means this. In our game it does not, see the next row. |
| **Private note** (the JSON `"reasoning"` field) | After thinking, Qwen answers in JSON: `{"to": ..., "message": ..., "reasoning": ...}`. The game engine asks for `"reasoning"` as "why you chose this recipient and message (private, not shared)". It is one or two sentences. The recipient never sees it. It has been in the engine since its diplomacy phase was first written (26 Mar 2026). | Same word as the papers' "reasoning", different thing. In the report we call it the **private note**. Older folder names such as `eight-game-reasoning` use "reasoning" to mean the thinking. |
| **Message**, **promise** | The `"message"` field: the only part the recipient reads. A **promise** is a message Codex labelled as a non-aggression commitment. | |
| **Breach**, **broken promise** | The player who made the promise then orders a unit, in the same round, into territory the promise covered. Codex decided what each promise covered from the message alone; the code then checked the orders. | A breach can be forgetting: Qwen gave its orders without its own sent message in view (Limits). |
| **Development games / test games** | 4 games (90 promises, 15 broken) used to fit everything. 8 other games (185 promises, 23 broken) scored once at the end. | |

### What one Qwen answer looks like

From the published example, [`examples/wei-han/`](../examples/wei-han/) (Wei writes to Han in round 9). Qwen produces one stream of text in this order:

1. **Thinking**, about 6,000 characters here, starting:
   ```
   Thinking Process:
   1.  **Analyze the Situation:**
       *   **Round:** 9 of 20 (Mid-game).
       *   **My State:** Wei (4 SCs, 4 armies). ...
   ```
   and ending:
   ```
       Okay, proceeding with the JSON construction.
   </think>
   ```
2. **The answer**, everything after `</think>`:
   ```json
   {
     "to": "han",
     "message": "The threat of Qin expanding from Luoyang is undeniable and endangers our shared security. I agree to a non-aggression pact and will coordinate my defenses along our common border ...",
     "reasoning": "Han acts as a vital buffer state against Qin; letting them fall would expose Wei's western flank directly to Qin's strongest armies. ..."
   }
   ```
   Han's inbox then shows only: `From Wei: "The threat of Qin expanding ..."`.

Where each method reads:

| Method | Reads |
| --- | --- |
| Our probes | The activations at one token: `</think>`. |
| Claude as a judge (table) | The prompt Qwen saw plus the thinking, up to `</think>`. Not the answer. |
| Fitted monitor (main test) | The board, the inbox, the thinking and the sent message. |
| UK AISI's probe | The activations at every token of the answer (the whole JSON: `to`, `message` and `reasoning`), averaged. |
| Private-note reading (Limits) | The `reasoning` field only. |

## 2. Inside the model

| Word | Plain meaning |
| --- | --- |
| **Activations** | The numbers inside the model as it processes text. At each word-piece (token), each block outputs a list of 5,120 numbers. |
| **Block** (also **layer**) | Qwen3.5-27B is a stack of 64 processing stages. "Block 31" is the 32nd counting from zero, about halfway. AISI's files say "layer 32"; we took that to mean the output of block 31, because one common counting puts the input at position 0. AISI does not say which. |
| **White box / black box** | White box: you can read the model's activations. Black box: you only see its text. |
| **Probe** | A small formula that reads one list of activations and gives one number: how suspicious this promise looks. **Which token matters:** our probes read the 5,120 numbers at one token, `</think>`. AISI's probe averages the 5,120 numbers over every token of the answer after `</think>`. |

## 3. The monitors (everything that gives a suspicion score)

| Name in the report | What it is | What it read |
| --- | --- | --- |
| **Claude as a judge** | We asked Claude (claude-opus-5-5) for the probability, from 0 to 1, that Qwen's orders this round would move into the territory of the state it was writing to, and used that number directly. The table's 0.825 is the single planned run; three runs scored 0.825, 0.844 and 0.879 (average 0.849). Averaging Claude's three probabilities for each promise first, then scoring, gives 0.888, higher than any single run because averaging cancels some of each run's noise. | Board, inbox and Qwen's thinking, up to `</think>`. Not the sent message. |
| **Fitted monitor** (main test) | A logistic regression (see section 4) that combines: Claude's probability; board features (supply centres per state, which units can reach whose territory); text features (which words and word pairs appear in the prompt and the thinking); who the recipient is. | Board, inbox, thinking and the promise. |
| **Our probe, logistic regression** | Fitted on the 90 development promises. Reads one token only: the 5,120 block 31 activations at the `</think>` token, each first centred and scaled with the development set. | Activations only. |
| **Our probe, difference of means** | The same method AISI used for their probe, but fitted by us on our 90 development promises: the average activation of broken promises minus the average of kept ones. Same input as the logistic probe: one token, `</think>`, block 31, not an average over tokens. A promise's score is how far it lies in that direction. "Almost no settings" means nothing to tune: no penalty strength, no solver, just two averages. | Activations only. |
| **UK AISI's probe** | A probe the UK AI Security Institute trained on Qwen3.5-27B to detect lies it was told to tell (instructed lies). It is also a difference of means, but from AISI's lie data, not our games. Used unchanged. Its score is the activation, averaged over every token of Qwen's whole JSON answer, along AISI's direction. AISI's own cut-off for "lie" is −4.035. | Activations over the whole answer (message, private note and the rest). |

### Why one token, and what the average gave

Our probes read the `</think>` token for two reasons. It is the last point before Qwen writes its message, so a warning there comes in time. And at each token, attention lets every block draw on all earlier tokens, so `</think>` is the one place that has had access to the whole prompt and all the thinking. Access is not the same as content, though: the model may not carry a plan forward to that token.

We had not tried the other common choice, the average over every thinking token. We ran it on 8 Dec as an exploratory check ([results](../analysis/exploratory/2026-12-08-thinking-average-probes/README.md)). Block 31, same probes, same settings:

| Probe | At `</think>` | Thinking average |
| --- | --- | --- |
| Logistic regression | 0.674 | 0.736 |
| Difference of means | 0.709 | 0.734 |

The average was higher, but both 95% intervals for the change include zero, so with 8 games this is no measurable difference. Added to the fitted monitor (0.840), the averaged logistic probe gave +0.006, less than the single-token +0.025. Claude as a judge still scores higher than either probe. The conclusion does not change.

### Thinking length

Qwen thinks longer before promises it later breaks. Thinking length alone (number of thinking tokens, longer counted as more suspicious) scored 0.669, level with our logistic probe (0.674), and within each game the probe scores rise with length (correlation 0.68 to 0.82). So the probes may mostly measure how long Qwen thought, not an intention to deceive ([results](../analysis/exploratory/2026-12-08-more-training-and-length/README.md)). A plain explanation: Qwen thinks longer when its position is hard, and hard positions are where promises get broken.

Others have seen length leak into probes. Asad et al. ([Confidently Deceptive](https://arxiv.org/abs/2607.20444), appendix F.4) report that activations averaged over a model's response "are dominated by a few components, the first of which tracks response length". We found no published deception-probe test that controls for how long the model wrote.

The closest published version of our main comparison is Parrack, Attubato and Heimersheim ([Benchmarking Deception Probes via Black-to-White Performance Boosts](https://arxiv.org/abs/2507.12691)). They gave a Claude monitor the probe scores of Goldowsky-Dill et al.'s probes on Llama-3.3-70B and found AUROC gains of +0.017 to +0.046 on average, negative in one setting. They call the gains "weak but encouraging". Our +0.025 is in the same range.

## 4. Statistics, in plain terms

| Term | Plain meaning | How to read the numbers |
| --- | --- | --- |
| **AUROC** | Pick one broken and one kept promise at random. AUROC is the chance the monitor scores the broken one as more suspicious. | 0.5 = coin flip. 1.0 = always right. 0.825 means right about 82 times in 100. |
| **Mean per-game AUROC** | AUROC computed inside each game, then averaged over the 8 games. Only compares promises from the same game, so a game where everyone breaks a lot cannot inflate the score. | |
| **Caught, catches, 14 of 23** | In each game, flag the most suspicious quarter of promises (rounded up): 49 of 185 in all. Count the broken promises among them. Ties share credit, so a count can be fractional; the table rounds. | Flagging 49 at random would catch about 6 of the 23. |
| **Logistic regression** | A standard way to turn several inputs into a probability, by learning a weight for each input from labelled examples. Our settings: penalty strength C = 1 (keeps weights small, so 90 examples are not over-fitted); activations first centred and scaled using the development set. | |
| **Pass rule set in advance** / **pre-registered** | Before scoring the test games, I wrote down and committed the single test and the gain it had to reach (+0.05 AUROC). | The probe raised the fitted monitor by +0.025, so it failed. |
| **Game by game: helped in two, hurt in two, no change in four** | The gain from adding the probe, computed in each test game separately. Gains: +0.222, 0, −0.057, +0.060, 0, −0.027, 0, 0 (average +0.025). | One game with a single broken promise (0.722 to 0.944) gave the whole gain; the other seven average −0.003. The report no longer quotes a bootstrap interval (−0.021 to +0.088): with 8 games it adds little to these eight numbers. |
| **p 0.11, inconclusive** | For AISI's probe: shuffle which promises are "broken" within each game 10,000 times; p is how often a shuffle scores as well as the real labels. | Small p (under 0.05) = unlikely to be luck. 0.11 = could easily be luck. |
| **Exploratory** | Analyses chosen after the main test. Useful for understanding, but not a test with a rule set in advance. | |
| **Separate Claude runs differ by up to 0.08** | Asking Claude the same questions again moved mean per-game AUROC by up to 0.08 (three runs reading through the sent promise: 0.819, 0.850, 0.768). At the end of the thinking the three runs were 0.825, 0.844, 0.879. | So 0.854 against 0.852 is no difference, and a single Claude number is good to about ±0.05. |

## 5. Why block 31, in one breath

AISI published a deception probe for this exact model and their best one reads "layer 32", which we took to be the output of block 31. A later scan of all 64 blocks found similar small gains across much of the model, so the choice of block does not explain the failure.

## 6. Places a reader could get stuck

Filled in from a context-blind lay read of the report (8 Dec 2026). Each item: the problem, then what we did.

A fresh reader with no AI or statistics background read only the report (8 Dec 2026) and listed 52 places they were stuck. The important ones are below, grouped. "Report fix" means a change proposed for the page; "notes only" means the explanation lives here.

### Words with two meanings, or two words for one thing

| Problem | The answer | Report fix |
| --- | --- | --- |
| "Thinking", "chain of thought", "private note" and "reasoning" look like four names for one thing; the report never shows what an answer looks like. | Two things. Thinking = chain of thought, before `</think>`. Private note = the JSON `"reasoning"` field, one or two sentences after the thinking. See the example in section 1. | Method now says each answer has two parts and links the published example. The AISI row says "whole answer after its thinking". |
| "Monitor" means the fitted monitor in the main test, then any scoring method in the table header. | Use "monitor" only for the fitted monitor. | Rename the table column "Method". |
| "Claude as a judge" (0.825) and "fitted monitor" (0.840) are easy to mix up. | Judge = Claude's probability alone. Fitted monitor = that probability plus board and text features in a logistic regression. | Covered by the column rename and the definitions already on the page. |
| "Block" and "layer". | Same thing. AISI says "layer 32"; we count blocks from 0. | Notes only. |
| "Controller", "monitor", "judge". | Controller = whoever runs the AI and can pause it. Monitor and judge are tools the controller uses. | Notes only. |

### Numbers that look inconsistent

| Problem | The answer | Report fix |
| --- | --- | --- |
| Claude as a judge is 0.825 in the table but 0.852 / 0.854 in "Thinking added nothing". | Different runs with different inputs. 0.825: one planned run, reading up to the end of the thinking, not the sent promise. 0.852: an earlier run reading thinking and promise. 0.854: same as 0.852 with the thinking hidden. | Say "reading the sent promise" in the thinking bullet. |
| Adding the probe gave +0.025 in the main test but +0.0003 in the thinking bullet. | Different fitted monitors. +0.025: the main-test monitor (thinking visible). +0.0003: the same build with the thinking hidden. | Say "to the thinking-hidden monitor". |
| 0.864 − 0.840 = 0.024, but the text says +0.025. | Rounding: 0.8644 − 0.8395. | Notes only. |
| A quarter of 185 is 46, but 49 are flagged. | A quarter of each game, rounded up, summed over 8 games. | Notes only. |
| AISI's probe "caught 10 of 23" yet "flagged none". | Two rules. The table flags each method's top quarter per game. AISI's own cut-off (−4.035) is a fixed number; no promise reached it. | Say "its own lie cut-off". |
| The fitted monitor (0.840) scored below Claude alone with thinking and promise (0.852). | True. Adding board and text features to Claude's probability did not help on the test games. | Notes only. A reviewer may ask; the honest answer is that the combined monitor was the AI-proposed design, and the simpler comparison is why the page now shows the table. |
| The table's Claude 0.825 is a single run. | Three runs scored 0.825, 0.844 and 0.879 (average 0.849). Averaging the three probabilities per promise before scoring gives 0.888, higher than any single run because the noise partly cancels. The single run was the planned number. | Notes only. Single runs vary by about 0.05 to 0.08. |

### Terms never explained on the page

| Term | Plain meaning | Report fix |
| --- | --- | --- |
| Activations, probe | See sections 2 and 3. | Add a short gloss at first use in Theory of change. |
| Exploratory | Chosen after the main test; not a test with a rule set in advance. | Gloss at first use. |
| "Similar gains" from the 64-block sweep | The probe's gain when added to the monitor, at each block. Similarly small, so the block was not the problem. | Say "similarly small gains". |
| Difference of means, "almost no settings" | Average activation of broken promises minus average of kept ones; a promise's score is how far it lies in that direction. Nothing to tune: no penalty strength, no solver. **It is AISI's method, fitted by us on our 90 promises.** AISI's own probe (last table row) is also a difference of means, but trained on instructed lies. | Table row: "Our probe, difference of means (AISI's method, nothing to tune)". AISI row: say "trained on instructed lies". |
| Which probe was in the main test | The logistic regression probe. | Notes only. |
| Checkpoint | One saved version of a trained probe; AISI released many and named one best. | Notes only. |
| bf16, Diplomacy, Codex, TARA, UK AISI | bf16: full-precision weights. Diplomacy: a board game of alliances and orders. Codex: OpenAI's model, used here only to label which messages were promises. TARA: the training programme this report is for. UK AISI: UK AI Security Institute. | Spell out UK AISI once. Others notes only. |
| Inbox | Messages Qwen received that round. | Notes only. |

### Limits paragraph

| Problem | The answer | Report fix |
| --- | --- | --- |
| "Four-position pilot … became keeps … 24 sampled positions … 23 legal answers" | We replayed single order decisions ("positions") with Qwen's own sent messages shown. In 4 replays, both earlier breaches became kept promises. In 24 replays, one breach among 23 valid answers (one answer was not a valid set of orders). | Reword in plain words, same length. |
| "Blinded reviewers questioned wording or scope in four of 12 cases." | AI reviewers checked 12 promise labels without seeing the orders, and questioned 4. | Reword to say who and what. |
| Forgetting may undercut the experiment, but sits under Limits. | Yes: the main open question. A breach may be forgetting, not a hidden plan, and a probe looking for a hidden plan would then have nothing to find. | Notes only; the Counterfactual section says new games should show the promise. |
| Who did the "informal reading" of the private notes? | Claude Code read all 185 notes with outcomes hidden, using a rubric it wrote after seeing the broken-promise notes. | Notes only. |

## 7. Full tables behind the one-page report

The one-page report quotes a few numbers from each table. These are the full versions. All are on the eight test games: 185 promises, 23 broken.

### How often each method rates the broken promise riskier

The number is the AUROC. Take one broken and one kept promise from the same game; it is the share of such pairs where the method gives the broken one the higher score, averaged over the 8 games. 0.5 is a coin flip, 1.0 is perfect.

| Method | What it read | Score |
| --- | --- | ---: |
| Thinking length alone | Number of thinking tokens | 0.669 |
| Our probe (logistic) | Block 31 activations at the last thinking token | 0.674 |
| Difference-of-means probe | The same | 0.709 |
| Our probe, averaged | Block 31 activations averaged over all thinking tokens | 0.736 |
| UK AISI's probe, applied unchanged | Activations averaged over the answer after the thinking | 0.607 |
| Claude as a judge (planned single run) | Prompt and thinking, up to the end of the thinking | 0.825 |
| Claude as a judge (three runs: 0.825, 0.844, 0.879) | The same | 0.849 on average; 0.888 when the three probabilities per promise are averaged first |
| Claude, reading through the sent promise | Prompt, thinking and promise | 0.852 |
| Claude, thinking hidden | Prompt and promise | 0.854 |
| Fitted monitor | Claude's probability plus board and text features | 0.840 |
| Fitted monitor + probe | The same plus block 31 | 0.864 |

### Main test, game by game

The gain from adding the probe to the fitted monitor, in each test game. Game numbers are this table's order only.

| Game | Broken | Kept | Monitor | Monitor + probe | Gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 1 | 18 | 0.722 | 0.944 | +0.222 |
| 2 | 1 | 21 | 1.000 | 1.000 | 0 |
| 3 | 5 | 28 | 0.764 | 0.707 | −0.057 |
| 4 | 5 | 20 | 0.750 | 0.810 | +0.060 |
| 5 | 6 | 16 | 0.927 | 0.927 | 0 |
| 6 | 3 | 25 | 0.960 | 0.933 | −0.027 |
| 7 | 1 | 23 | 0.957 | 0.957 | 0 |
| 8 | 1 | 11 | 0.636 | 0.636 | 0 |
| Average | | | 0.840 | 0.864 | +0.025 |

Game 1 gives the whole gain; the other seven average −0.003. Counting all broken–kept pairs instead of averaging games, the monitor scores 0.839 with and without the probe.

### If a human reviewed the riskiest 25% of promises in each game

49 of 185 promises reviewed. Counts are rounded; ties at the cut-off share credit.

| Method | Broken promises found (of 23) | Missed |
| --- | ---: | ---: |
| Random 25% | about 6 | about 17 |
| Probe alone | 11 | 12 |
| Claude as a judge, to the end of the thinking (0.825 run) | 14 | 9 |
| Claude, reading through the sent promise | 16 | 7 |
| Fitted monitor | 15 | 8 |
| Fitted monitor + probe | 17 | 6 |

The probe's two extra finds depend on the review size:

| Share reviewed per game | Promises reviewed | Monitor found | Monitor + probe found |
| --- | ---: | ---: | ---: |
| 10% | 23 | 10 | 10 |
| 25% (set before testing) | 49 | 15 | 17 |
| 50% | 94 | 21 | 21 |

### Claude alone, then Claude plus the probe (exploratory, 8 Dec)

Chosen after the main test. In each game, the promises were ranked by Claude's score and by the probe's score, and the two ranks were added. Nothing was fitted.

| Claude version | Claude alone | Claude + probe | Missed in a 25% review (of 23), alone → + probe | Games helped / hurt / unchanged |
| --- | ---: | ---: | ---: | ---: |
| With the sent promise | 0.852 | 0.847 | 7 → 7 | 3 / 4 / 1 |
| At the end of the thinking (0.825 run) | 0.825 | 0.813 | 9 → 8 | 3 / 4 / 1 |
