# #627: the removal check's random games, and streaming its reference side

## 1. Plan (written before the code, 2026-12-20)

### What changes

1. **The sampler of `v22_display.full_state_set`** (games with more than
   `behaviour.EXHAUSTIVE_LIMIT` reachable states only):
   - the 200 base random games (seed 0) play to their natural end
     (`wellformed.walk(..., max_plies=None)`);
   - L = the longest natural length, in moves, among those 200 games;
   - each full-coverage removal's 50 random games (seed 1) stop after
     m × L moves, m chosen in section 2 from development evidence. A game
     whose terminal state is at ply m × L or earlier ends naturally;
   - the `how` string names the sampler, L and the stop.
2. **Old records stay reproducible.** A dated stage `before627` is added to
   `catalog.FROZEN_COPIES` with no game files; under
   `catalog.as_of('before627')` (and so under `as_of(*ALL_STAGES)`),
   `full_state_set` uses the old sampler (every walk stopped at 200 plies).
   The reference cache key names the sampler, so a cache written by one is
   never read by the other.
3. **Streaming.** The reference side (`_Refs`) and every removal's
   evaluation (`evaluate`) read the state set in chunks instead of holding
   whole behaviours. Everything the removal check reports is a count or a
   union over atoms, and every atom starts with its state index, so it
   decomposes exactly by state. Per chunk of states, the reference side
   stores on disk: the states, the base behaviour of the chunk, and each
   full reference's changed atoms (r ^ base) of the chunk. A removal is
   evaluated by streaming those files in step and adding up the same
   counts. Memory: one chunk of each, not the whole set. Results must be
   identical to the old code on the same state set (tested on dev games).
   The state set itself is still built in memory (section 3 measures how
   much that costs on Monopoly).
4. Nothing in `lgref/identify/` changes.

### Not changed (sent back as open questions)

- `behaviour.state_set` (the targeted-variant experiments' state set) and
  `behaviour.validity`'s own-play walk (40 games of the candidate, seed 7)
  still stop at 200 plies. The validity walk plays a rule-removed
  candidate, which may never end.
- `reachable.py` and other `walk` callers keep the 200-ply default.

### Tests

- hand-built games with known natural lengths: base walks reach the
  natural end; variant walks stop at exactly m × L;
- race_dice: no base game ends by the stop;
- the old sampler under `as_of('before627')` gives the old state set;
- streaming against the old in-memory code, same states: identical rows,
  on hand-built cases and several dev games;
- a mutation check of each new test (the test fails when the code it pins
  is broken back).

### Measured time

- the multiplier survey: every dev game with more than 10,000 states,
  measured in section 2;
- the equality runs: seconds per dev game;
- Monopoly's reference side: 375 s to build the state set at the old
  sampler; the new one, measured in section 3.
