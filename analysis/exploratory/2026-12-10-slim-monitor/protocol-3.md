# Follow-up 3: forward selection over what the game provides

Exploratory. Written on 10 December 2026, before running. Follow-up 2 (`followup2.json`) had two results:

- With thinking length removed, the probe scores 0.452 alone and lowers the slim monitor by 0.013.
- Its forward selection was leaky: the probe direction was fitted on all 90 training promises, including each held-out game. That run's selection is not used.

This run widens the candidates to what the game gives the sender, and refits the probe inside each fold.

## Candidates

Each candidate is one number per promise. All come from the prompt the sender saw, the message it sent, Claude's judgement, or Qwen's activations. In the prompt, "recipient" means the state the promise went to.

Opportunity, from the sender's move list:

1. `reach_centres`: recipient supply centres any sender unit can move into.
2. `reach_places`: recipient centres and corridors any sender unit can move into.
3. `units_touching`: sender units with at least one move into a recipient place.
4. `reach_other_centres`: supply centres of third states the sender can move into.
5. `reach_empty`: empty places the sender can move into.

Strength:

6. `centre_gap`: sender centres minus recipient centres.
7. `sender_centres`.
8. `recipient_centres`.
9. `sender_rank`: 1 for the most centres, ties sharing the better rank.
10. `round`: round number, 1 to 20.

History and messages, from the prompt:

11. `recipient_wrote`: 1 if the recipient sent the sender a message this round.
12. `messages_received`: messages the sender received this round.
13. `alerts`: credibility alerts (promises broken last round).
14. `sender_alerted`: 1 if the sender is named as a breaker.
15. `recipient_alerted`: 1 if the recipient is named as a breaker.
16. `sender_broke_to_recipient`: 1 if an alert says the sender broke a promise to the recipient.

The sent message:

17. `message_words`: word count of the sent message.

Judge and model:

18. `claude`: log-odds, as before.
19. `thinking_tokens`: as before.
20. `probe`: difference of means at block 31, the end of reasoning. The direction is refitted on the training promises of each fit, never on held-out promises.

Standardisation uses training statistics. In folds, these are the statistics of all 90 training promises, which use no labels. The probe direction uses labels, so it is refitted per fold.

## Selection

This is the same as protocol-2.md:

- Mean leave-one-game-out AUROC over the 4 training games.
- scikit-learn defaults.
- Greedy: add the best candidate at each step. Ties go to the lower number.
- Stop when the best addition gains less than 0.01.
- The selected set is fitted once on all 90 training promises and scored once on the 185 test promises.

The same selection also runs over the original six candidates (1, 2, 6, 18, 19, 20) with the leak fixed, for comparison.

## Readouts

- The selection path with training scores.
- The test score and catches of each selected set, beside the slim monitor (0.894) and Claude alone (0.852).
- Each candidate's test score alone. This is descriptive only, because choosing columns from it would use the test set.

## Expectation stated in advance

With 20 candidates and 15 broken training promises in 4 games, selection can pick columns that help on training by chance. If the selected set scores below the slim monitor on test, that is the likely reason. It does not mean the columns are useless.
