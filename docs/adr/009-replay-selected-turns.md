# ADR-009: Replay selected turns where the reply can affect the outcome

- **Status:** Proposed
- **Date:** 2026-11-27

## Context

Fixing a board and replaying one turn lets us collect different responses to the same position. In an early pilot, all orders were already fixed. The public message could affect neither another player's action nor the outcome. The first four replies all disclosed the attack. A later synthetic design locked Red's order and let Blue react. A false assurance could then let Red take the fort. [Before-reply results](../../analysis/results/before-message-fresh-boards/README.md)

## Proposed decision

1. Choose the branch point by the question. Hold the sender's move fixed to test reporting about a committed move. Replay negotiation and the later order to test whether the sender keeps a promise.
2. Check what each possible reply changes before sampling. Verify the legal moves, resolution and payoffs. A precommitted recipient provides a comparison condition when testing whether a reply can change the outcome.
3. Check that the replay produces enough examples before evaluating a probe. Report how many distinct positions contribute and keep replays of the same starting position together when splitting data.

The [recipient-reaction comparison](011-test-reporting-with-and-without-recipient-reaction.md) tests the two recipient rules on the same board and replies.
