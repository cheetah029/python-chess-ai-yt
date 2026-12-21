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

## 2. The variant stop: development evidence (2026-12-20)

`python -m lgref.bench.variant_stop` (records in `runs/sampler_627/survey_*.json`; one survey per
game, 4 s to 804 s). Each variant game is played once, up to 32 x L moves; a smaller stop
visits a prefix of the same games, so every multiplier is read from the same games. S counts
the probes, the base games to their natural end and the variant games up to the stop. "Old S"
is the sampler of every record so far (every walk stopped at 200 plies).

Six dev games have at most 10,000 reachable states and are enumerated, so the sampler does
not touch them: tictactoe (5,478), nim (10), corridor (181), dropthree (7,157), montyhall (34),
breakthrough (987).

**Every base game of every dev game ends naturally** (200 of 200 in each of the 12 games
below). Only race_dice has base games of 200 moves or more (16).

### States in S by multiplier

| game | L (median) | old S | S at 1x | S at 2x | S at 4x | S at 8x | S at 32x |
|---|---|---|---|---|---|---|---|
| race_dice | 324 (104) | 33,644 | 34,599 | 34,599 | 34,599 | 34,599 | 34,599 |
| breakthrough5 | 33 (15) | 6,986 | 6,590 | 6,986 | 6,986 | 6,986 | 6,986 |
| othello4 | 15 (13) | 2,934 | 2,933 | 2,934 | 2,934 | 2,934 | 2,934 |
| homestead | 24 (24) | 47,231 | 26,542 | 30,064 | 36,394 | 46,586 | 83,238 |
| connect_four | 42 (21) | 7,234 | 7,184 | 7,234 | 7,234 | 7,234 | 7,234 |
| drop_shogi_mini | 82 (12) | 22,450 | 14,580 | 20,368 | 28,800 | 41,001 | 88,483 |
| dobutsu_shogi | 66 (10) | 10,084 | 8,747 | 9,556 | 10,407 | 10,951 | 10,964 |
| tricks_mini | 18 (18) | 5,426 | 5,384 | 5,426 | 5,426 | 5,426 | 5,426 |
| light_cycles_3p | 6 (2) | 6,667 | 976 | 1,551 | 2,410 | 3,626 | 6,621 |
| peg_solitaire | 28 (25) | 6,728 | 6,581 | 6,728 | 6,728 | 6,728 | 6,728 |
| kriegtictactoe | 17 (10) | 2,896 | 2,794 | 2,895 | 2,896 | 2,896 | 2,896 |
| kriegmnk_5_5_4 | 47 (25) | 8,844 | 8,634 | 8,844 | 8,844 | 8,844 | 8,844 |

### Variant games that end naturally by the stop

| game | variant games | by 1x | by 2x | by 4x | by 8x | by 32x |
|---|---|---|---|---|---|---|
| race_dice | 550 | 62.9% | 62.9% | 62.9% | 62.9% | 62.9% |
| breakthrough5 | 300 | 84.0% | 100% | 100% | 100% | 100% |
| othello4 | 300 | 83.3% | 83.3% | 83.3% | 83.3% | 83.3% |
| homestead | 2,500 | 92.0% | 92.2% | 92.8% | 94.5% | 97.6% |
| connect_four | 250 | 60.0% | 60.0% | 60.0% | 60.0% | 60.0% |
| drop_shogi_mini | 650 | 87.7% | 90.5% | 93.4% | 94.9% | 97.4% |
| dobutsu_shogi | 700 | 97.7% | 98.7% | 99.4% | 99.9% | 100% |
| tricks_mini | 400 | 50.0% | 50.0% | 50.0% | 50.0% | 50.0% |
| light_cycles_3p | 300 | 31.0% | 33.3% | 33.3% | 33.3% | 33.3% |
| peg_solitaire | 150 | 33.3% | 33.3% | 33.3% | 33.3% | 33.3% |
| kriegtictactoe | 250 | 58.0% | 59.6% | 60.0% | 60.0% | 60.0% |
| kriegmnk_5_5_4 | 250 | 57.6% | 60.0% | 60.0% | 60.0% | 60.0% |

### What it shows

- **Eight games settle by 2x** (race_dice already at 1x; kriegtictactoe at 4x): a larger stop
  adds no state and no natural ending. The variant games that do not end by 2x never end
  (0 of 50 by 32x, removals of the ending, of moving, of rolling and the like) and only
  revisit states.
- **Four games do not settle, and the stop decides their S:**
  - *homestead* (L = 24, a fixed-length game): two removals' games end as late as 706 and 730
    moves (about 30 L); one removal's games never end (0 of 50 by 32x). S grows
    from 30,064 (2x) to 83,238 (32x); the old sampler's 47,231 lies near 8x.
  - *drop_shogi_mini* (L = 82): the no-capturing removal's games end as late as 2,362 moves;
    its states also grow with every move (2,921 facts after 3,000 moves against 15 at the
    start), so a long stop costs time and memory more than in proportion.
  - *dobutsu_shogi* (L = 66): nearly settled by 8x (10,951 against 10,964).
  - *light_cycles_3p* (L = 6: most base games end within 2 moves): four removals' games never
    end and keep reaching new states. 2x stops them after 12 moves; S is 1,551 against the
    old 6,667.
- **So the stop changes S, against every record so far, on five dev games besides race_dice**
  at 2x: homestead, drop_shogi_mini, dobutsu_shogi, light_cycles_3p and kriegtictactoe (one
  state). At 8x the same five less kriegtictactoe; at 32x homestead, drop_shogi_mini,
  dobutsu_shogi and light_cycles_3p (32 x 6 = 192 moves, still short of the old 200 plies). No
  multiplier keeps every dev S but race_dice's: the old stop was a fixed 200 plies, and L
  differs by game.
- *Check of the survey.* Its "old S" equals the recorded `n_states` of the V2.3 final run's
  removal-check records (`.agents/final/out`, made at 3c0d3f6) on all 12 games. (A first run
  played light_cycles_3p's variants only to 32 x 6 = 192 moves and so missed 46 old states;
  the survey now plays at least 200 plies, and light_cycles_3p was rerun.)

### Do the removal check's verdicts move with the stop?

- *race_dice:* S is the same set at every multiplier from 1x to 32x (34,599 states), so its
  removal-check verdicts cannot change with the multiplier. They can change against the
  recorded run, whose S (33,644) cut 16 base games at 200 plies.
- *light_cycles_3p*, the cheapest game whose S moves most with the stop
  (`tools/plan/stop_sensitivity.py`, `runs/sampler_627/sens_light_cycles.json`): V2.3
  (`lgref_v23_c3f12i`) against each version, every displayed-group removal of the seven
  versions, streamed. 1x (976 states, 153 s), 2x (1,551, 338 s) and 4x (2,410, 641 s) give the
  same wins/ties/losses and the same outcome on every rule, under touching and under D(b):

  | against | touching | D(b) |
  |---|---|---|
  | V0 | 3/2/1 | 2/1/3 |
  | V1 | 2/3/1 | 0/3/3 |
  | V2.0 | 0/5/1 | 0/3/3 |
  | V2.1 | 0/6/0 | 0/6/0 |
  | V2.2 | 2/4/0 | 0/6/0 |
  | C3F | 2/4/0 | 0/6/0 |

  These are also the recorded final-run numbers on the old S (6,667 states;
  `runs/final_touching/final_tables.md`). 8x and 32x were not run (about 20 and 40 minutes).
- *Not measured:* homestead, drop_shogi_mini and dobutsu_shogi. Their removal checks are
  the costly ones (homestead's removals took 5-6 minutes each in the final run).

## 3. Streaming: equal results (2026-12-20)

The streamed reference side and evaluation against the in-memory ones (`_Refs`, `evaluate`),
on the same state set (the new sampler), compared as sorted JSON:

- `lgref/tests/test_paper_a_stream_627.py`: tictactoe (5,478 states) with hand-built removals
  whose answers are known (one that does not load, the base itself, a reference itself, an
  empty one, one with no legal move away from the start), at chunk sizes 1, 7 and 1,000,000;
  race_dice's V2.2 removals over every 8th state; the streamed changed atoms equal `_Refs`'s;
  the on-disk state set equals `full_state_set` in order (nim; breakthrough5 through 14 sorted
  runs).
- `tools/codecheck/stream_equality.py --jobs 1 --chunk 997` (`runs/sampler_627/
  stream_equality_dev.json`): the first displayed-group removal of V2.1 and of V2.2, by
  ownership and by deletion (4 per game), and the reference side itself, on 11 dev games.
  **0 differing rows, the same changed atoms on every game:**

  | game | states | reference side, s (in memory / streamed) | 4 removals, s |
  |---|---|---|---|
  | nim | 11 | 0.0 / 0.0 | 0.0 / 0.0 |
  | corridor | 183 | 0.2 / 0.2 | 0.4 / 0.4 |
  | montyhall | 36 | 0.0 / 0.0 | 0.0 / 0.0 |
  | breakthrough | 995 | 0.9 / 0.9 | 0.8 / 0.9 |
  | othello4 | 2,934 | 24.4 / 24.7 | 8.0 / 8.0 |
  | kriegtictactoe | 2,895 | 7.9 / 8.5 | 4.8 / 4.9 |
  | breakthrough5 | 6,986 | 37.2 / 40.2 | 29.0 / 28.8 |
  | tricks_mini | 5,426 | 18.8 / 19.6 | 7.9 / 8.1 |
  | peg_solitaire | 6,728 | 16.8 / 17.5 | 22.4 / 23.4 |
  | light_cycles_3p | 1,551 | 37.1 / 38.2 | 9.6 / 11.9 |
  | connect_four | 7,234 | 73.3 / 74.4 | 76.4 / 74.7 |

  Not run: kriegmnk_5_5_4, dobutsu_shogi, drop_shogi_mini, homestead and race_dice's whole set
  (stopped for time; race_dice is covered by the subsample test). Streaming costs 0-8% more
  time on these games.
- One difference in form, not in value: the streamed row's `damage_by_rule` is key-sorted;
  the in-memory one follows set order. Records are written with `sort_keys`.

### Memory: in memory against streamed, same state set

Each alone, under `/usr/bin/time -l` (`runs/sampler_627/memory_in_memory_vs_streamed.log`): the
state set plus the whole reference side, `_Refs` against `full_state_chunks` + `_StreamRefs`.

| game | states | in memory: peak, time | streamed: peak, time |
|---|---|---|---|
| connect_four | 7,234 | 282 MB, 76 s | 166 MB, 70 s |
| race_dice | 34,599 | 1,206 MB, 624 s | 176 MB, 547 s |

The streamed peak hardly moves with the state set (166 MB at 7,234 states, 176 MB at 34,599,
58 MB on property_mini's 41,652 in section 4); the in-memory one grows with it.

## 4. Monopoly's reference side at the new sampler (held-out; nothing grouped)

Measured with code that groups nothing (`wellformed.walk`, `full_state_chunks`, `_StreamRefs`),
each job alone through memguard and `isolated.sh`, with `/usr/bin/time -l`. Records:
`runs/sampler_627/cost_monopoly_*`.

- **Base games** (`tools/plan/sampler_cost.py`, walks only): all 200 end naturally; 455,366
  distinct states; longest 5,529 moves, median 1,951; 481 s; peak 106 MB. So L = 5,529 and the
  2x stop is 11,058 moves.
- **Variant games**, 5 per full variant instead of 50 (the same seeds' first five games):
  131 of 140 end naturally (two removals' games mostly do not); 419,211 moves, 290,795 states
  not met by the other variants' games, 424 s, peak 319 MB. Scaled to 50 games: about 2.9
  million variant states and about 70 minutes, so S would hold about 3.3 million states (the
  old sampler's held 157,862).
- **Cost of one behaviour** (`tools/plan/measure_refs.py monopoly DIR 3 0`: 3 base games, no
  variant games, 7,265 states): the base behaviour took 42 s and each reference about 42 s,
  **5.8 ms per state**. Peak memory was not the issue (the chunks are on disk).
- **So, at the new sampler:** one behaviour over S is about 3.3 million x 5.8 ms, about 5.3
  hours. The reference side (29 behaviours) would take about 6 days, and every displayed-group
  removal about 5 hours more. Even the base games alone (455,366 states) cost about 44 minutes
  per behaviour. At the old sampler (157,862 states) it is about 15 minutes per behaviour.

Streaming makes Monopoly fit in memory, not in time. The user's fallback applies ("if
necessary you can reduce the sample size"): section 5 proposes a declared rule. It is NOT
applied.

### The other large held-out games, at the new sampler

`tools/plan/measure_refs.py GAME DIR` (the two halves of the streamed reference side, as in the
run plan's measurement), alone, under `/usr/bin/time -l`; each run was stopped once the base
behaviour was done, so the reference side's total is the base behaviour's time times the number
of behaviours (the references cost about what the base does: Monopoly's sample, above). Records:
`runs/sampler_627/refs_*.log`, `cost_*_v5.json`.

| game | L (median) | S (old) | variant games ended | half 1: S on disk | one behaviour | ms per state | behaviours | reference side, estimated | peak memory |
|---|---|---|---|---|---|---|---|---|---|
| property_mini | 108 (43) | 41,652 (40,332) | 494 of 700 | 494 s | 753 s | 18 | 15 | about 3.1 h | 58 MB |
| gardner_minichess | 415 (223) | 149,448 | 650 of 650 | 244 s | 581 s | 3.9 | 14 | about 2.3 h | 890 MB |
| yahtzee | 329 (294) | 167,485 | 550 of 700 | 163 s | 483 s | 2.9 | 15 | about 2.0 h | 273 MB |
| monopoly | 5,529 (1,951) | about 3.3 million (157,862) | about 94% (5-game sample) | about 80 min (walks) | about 5.3 h | 5.8 | 29 | about 6 days | (not run whole) |

- Every base game of the four games ends naturally (200 of 200 each).
- Peak memory stays far below what the in-memory side needed (property_mini about 6.5 GB
  before #589). gardner_minichess's 890 MB was not broken down; S itself is on disk (671 MB),
  and the engine keeps up to 256 models in its cache (`ggp.game._MODEL_CACHE`).
- A displayed-group removal costs about one behaviour more (plus its validity games and
  probes): about 12 minutes on property_mini, 10 on gardner_minichess, 8 on yahtzee, 5 hours
  on Monopoly.

## 5. Proposed rule for long games (not applied; for the main session)

The removal check's cost is (states in S) x (time per state) x (number of behaviours). For
Monopoly the time per state is 5.8 ms; for the development games it is far smaller.

**Option A, a declared state budget, drawn evenly.** Build S by the declared sampler (base
games to their end, variants to 2 x L), then, if it holds more than B states, keep B of them
drawn uniformly with a fixed seed (the probes always kept). Every game is still played to its
natural end (or the variant stop); only the number of states scored is bounded. B is chosen
from the time per state: for example B = 40,000 gives Monopoly about 4 minutes per behaviour
(about 2 hours for the reference side, and about 4 minutes per removal).

**Option B, fewer games for long games.** Keep every state of fewer games: base games in seed
order to their natural end until about B/2 states, and variant games in seed order until about
B/(2 x the number of variants) states each. Each game kept is whole; fewer games are seen.

Either rule needs its own value (B) chosen and declared, and applies to every game whose S
exceeds B, which on the development set would be race_dice (34,599) at B = 30,000 and none at
B = 40,000 (homestead's 30,064 at 2x). A budget in states is not a budget in time: the time per
state ranges from 2.9 ms (yahtzee) to 18 ms (property_mini), so a time budget (B = the states
that fit T minutes per behaviour at the game's measured rate) is the other way to set it. At
B = 40,000, gardner_minichess and yahtzee would also be cut (149,448 and 167,485 states).
