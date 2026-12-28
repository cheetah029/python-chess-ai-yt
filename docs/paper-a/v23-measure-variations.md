# Measure variations for V2.3 (#648 phase 2, 2026-12-22): disclosed

These are the measures' hand-chosen rules, varied cheaply after the freeze, mostly on the dev records
(`.agents/final12k/out`). V2.3's verdict uses the recorded rule in every case. The variations are
disclosed beside it.

## The invariance cell rule

The recorded rule: a cell is better (worse) only if every seed of one side beats every seed of the
other. Otherwise it is noise.

| alternative | dev verdicts of 12k against a version that change |
|---|---|
| mean difference beyond 2 standard errors | 1: race_dice vs C3F, equal → loses |
| majority of the paired seeds | 6: dropthree vs C3F (equal → loses) and vs V2.2 (strictly better → loses); homestead vs C3F (strictly better → loses); race_dice vs C3F (equal → loses); tictactoe vs C3F (equal → loses) and vs V2.2 (strictly better → loses) |

The recorded rule is the strictest of the three. The looser rules count more seed noise as
better or worse cells, and so more games become losses. Tool: `tools/plan/v23audit/protocol_margins.py`.

## Version sets in the scorer

- **NET_PAIR_VERSIONS with every version** (recorded: V0, V1, V2.0): no verdict changes.
- **EXP1_VERSIONS with V2.0** (recorded: without it): cannot be scored. No Experiment 1 records exist
  for V2.0, and making them needs new runs. Disclosed, not varied.

## Coverage (a side measure, not in the verdict)

Recorded: a statement counts as covered when it sits in a group of 2 or more. With 3 or more, the dev
means are 12k 1.000 → 0.900, V2.2 0.998 → 0.901, V1 0.994 → 0.993, null 0.995 → 0.983. The ranking
changes: V1 and the null rank above 12k at 3+, because 12k and V2.2 have more two-statement groups.

## The sweep's stage-2 screen margin

Recorded: 0.01. At 0.005 the same 7 variants pass, all identical to 12k on the dev games. At 0.02,
`cov_tol_0.02` also passes; it has not had the full 5-seed check.

## Equal count's full tie (#650)

A full tie in `merge_down` used to go to the first pair in list order. The adopted rule merges every
fully tied pair at once (merge_all), and the merged groups differ from the recorded ones on 4 dev
games. Its K1/K2 verdicts against the recorded ones: none change on kriegtictactoe, tricks_mini or
drop_shogi_mini; homestead is in `.agents/v23audit/.egcwork`. The rejected alternative (stop at a
full tie) flips 'ending' (tricks_mini) and 'chief' (drop_shogi_mini) against V2.0 under touching.

## The sampler's name order

Random play draws from legal moves sorted by name. Reordering by a hash instead, which is what a
consistent renaming does, changes the samples: 20 games share 15 of 404 states on connect_four.
It changes no per-rule working_first verdict of 12k against V2.2 on connect_four or kriegtictactoe.

## Experiment 2's number of null draws

V2.3 (seed 0) was compared with the V2.3-shaped null (`random_matched_v23`) by BCubed F1 against
the sheets, with N = 10, 20, 30 (recorded) and 50 null draws on the 18 dev games. No conclusion
changes: at every N, V2.3 is above the null's mean AND above every draw on all 18 games (the share
of draws at or above V2.3 is 0). Tool: `tools/plan/v23audit/exp2_draws.py`, record
`runs/v23_exp2_draws.json`.

## Not varied before the deadline (disclosed)

(Varied since, on 2026-12-25 and 12-27, on development games: `runs/measurement_variations/README.md`. Only the reference sheets were not.)

| item | reason |
|---|---|
| validity games 40 | every removal's validity would have to be replayed (hours) |
| enumeration limit 10,000 | changes S for every sampled game: a full removal rerun |
| the 17 rewrites, CASE_SPLIT_MAX and UNFOLD_MAX 8 | new rewrites mean a new invariance battery (about 1 h per method) |
| BCubed as the invariance metric | the rows store F1 only, so another metric needs the groupings again |
| the dev game set | fixed by the held-out design, not a variation |
| the reference sheets | one hand-written sheet per game; no alternative sheet exists |
| the three-part verdict | the user's decision (#638), with no declared alternative |
| Experiment 1 with V2.0 | needs Experiment 1 runs for V2.0 |
| review MAX_REASONS 12 | the blind reviews are done; changing it needs new reviewers |
