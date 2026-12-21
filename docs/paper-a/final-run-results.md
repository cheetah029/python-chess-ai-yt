# Final measurement run: results (V2.3 = `lgref_v23_c3f12i`, 18 dev games)

**Run:** main at 3c0d3f6, one fresh cache (`.agents/final`), 2026-12-17 to 12-19, as
`final-run-plan.md` lays it out. Stream A finished at 03:32 on 12-19 and stream B at 07:27.

**Scoring:**
- `tools/final/score_final.py` reads `.agents/final/out` and writes
  `docs/paper-a/runs/final/final_scores.json`.
- `tools/final/tables_final.py` turns that into `docs/paper-a/runs/final/final_tables.md`, which
  holds every table this document quotes.
- Rules are tested on hand-built cases in `tools/final/test_score_final.py`. Mutations (a tied
  invariance cell counted as better; the pool boundary moved) each fail a test.
- Dev games only; no test-set run, no freeze.

**Versions:** V0 = `random_matched`, V1 = `lgref`, V2.0 = `lgref_v2`, V2.1 = `lgref_v21_ra`,
V2.2 = frozen `lgref_v22`, C3F = `lgref_v23_c3f`.

## 0. Rescored under the main measure "touching" (2026-12-19, #615)

**Since 2026-12-19 the removal check's main measure is "touching"** (protocol.md, Departures).
Per rule, only valid removals that touch the rule count; a match beats no match; two matches
compare by exactness.
- The tables are regenerated from the same run records by the official scorer
  `lgref.bench.final_verdict` (with `lgref.bench.removal_touching`), in
  `runs/final_touching/final_tables.md`.
- **Sections 1–4 below are the D(b) scoring as first reported.** They are kept for reference;
  their removal-check margins are D(b) margins, not margins under the main measure.

**Removal check over the 18 games, V2.3's wins/ties/losses** (in brackets: rules with no match
on either side):

| against | touching (main) | touching_cov | D(b) (reference) |
|---|---|---|---|
| V0 | 73/45/35 (41) | 76/44/33 (41) | 85/8/32 |
| V1 | 76/64/13 (56) | 76/59/18 (56) | 89/15/21 |
| V2.0 | 38/70/45 (37) | 56/60/37 (37) | 46/41/61 |
| V2.1 | 38/92/23 (52) | 45/84/24 (52) | 53/56/36 |
| V2.2 | 7/144/2 (61) | 8/144/1 (61) | 4/142/2 |
| C3F | 6/147/0 (62) | 7/146/0 (62) | 3/145/0 |

**#551 at an equal group count, touching:**

| against | K1 pairwise (main) | K2 smallest |
|---|---|---|
| V0 | 51/52/50 | 51/52/50 |
| V1 | 53/79/21 | 51/81/21 |
| V2.0 | 47/68/38 | 37/80/36 |
| V2.1 | 18/95/40 | 20/97/36 |
| V2.2 | 7/138/8 | 10/134/9 |
| C3F | 6/142/5 | 7/138/8 |

**The verdict under touching:**
- **Against frozen V2.2:** strictly better on 13 games. Loses on 5:
  - homestead: loan (touching 4/40/1), plus 1 lost right pair;
  - kriegtictactoe: no_retry, 4 new wrong pairs, 2 invariance cells;
  - kriegmnk_5_5_4: 1 invariance cell, 4 new wrong pairs;
  - light_cycles_3p: 3 invariance cells, 6 lost right pairs;
  - race_dice: 1 invariance cell.
- **Against C3F:** strictly better on homestead (touching 4/41/0); equal on 15; loses on 2:
  - kriegtictactoe: 1 invariance cell;
  - light_cycles_3p: 4 invariance cells and 6 lost right pairs, though touching wins 2 rules
    there (2/4/0).
- **Against V0, V1, V2.0 and V2.1:** under the strict rule, strictly better only on montyhall
  against V2.1; on no game against V0, V1 or V2.0 (corrected 2026-12-20, #624).

## 1. How the verdict is scored

For each game and each opponent, V2.3 "loses" if any part loses, is "strictly better" if none
loses and one wins, and is "equal" otherwise. The parts:

- **Removal check:** D(b) wins/ties/losses over the rules where both versions have a valid
  closest displayed-group removal, plain and coverage-corrected. Like every V2.3 amendment
  table, this is the plain D(b): the "neither matches" random-legal control was not part of the
  decided run.
- **Invariance** (V2.2 and C3F only, as decided): 17 rewrites × 5 seeds. A cell is better or
  worse only when the seed ranges do not overlap.
- **Pair check against the reference sheets:** any new wrong pair or lost right pair is a loss;
  any gained right or removed wrong pair is a win. This is the strict rule of the V2.3
  amendments. Against the older versions it flags any different partition, so a variation with
  net pair counts is given too.
- **One-statement groups:** more than the opponent is a loss.
- **Experiment 1 primary:** on the 7 games with targeted variants, against V0, V1, V2.1, V2.2 and
  C3F (V2.0 was not in the decided set). Closest valid intervention by exactness, pool and
  pool + displayed groups.

The #551 equal-group-count check is reported beside the verdict, not inside it: K1 pairwise is
the main result, K2 smallest the variation.

## 2. Verdict against V2.2 and C3F

| | strictly better | equal | loses |
|---|---|---|---|
| vs frozen V2.2 | 13 games | 0 | 5: homestead, kriegtictactoe, kriegmnk_5_5_4, light_cycles_3p, race_dice |
| vs C3F | 1 (homestead) | 15 | 2: kriegtictactoe, light_cycles_3p |

### Every loss against V2.2 and C3F, with its size

- **homestead vs V2.2:**
  - removal check 3/41/1 plain, 4/40/1 coverage-corrected. The loss is loan: closest exactness
    29,576 against 7,984, amendment 10e's measure finding.
  - 1 lost right pair: loan's two persistence statements (#199 borrowed, #205 repaid).
  - Against C3F, homestead is strictly better: 3/42/0 (4/41/0), 12 right pairs gained, 24 wrong
    removed.
- **kriegtictactoe vs V2.2:**
  - removal check 0/4/1 plain, 1/3/1 coverage. The loss is `no_retry`: 24,578 against 13,530.
  - 4 new wrong pairs: the `tried` persistence statement joins the seeing/marking group.
  - 2 invariance cells worse: duplicate 0.8739 vs 0.8771; unfold_cases 0.8190 vs 0.8211.
  - V2.3 has the same groups as C3F here, so these are C3F-era differences.
- **kriegtictactoe vs C3F:** 1 invariance cell worse, unfold_cases 0.8190 vs 0.8211. Nothing else.
- **kriegmnk_5_5_4 vs V2.2:** 1 invariance cell worse (duplicate 0.8980 vs 0.9024); 4 new wrong
  pairs. Equal to C3F.
- **light_cycles_3p, against both:**
  - 6 lost right pairs, with 1 right pair gained and 2 wrong removed.
  - 4 invariance cells worse than C3F (case_split 0.6894 vs 0.7160, inline 0.9119 vs 0.9322,
    share_condition 0.9413 vs 0.9631, unfold_cases 0.8741 vs 0.9181), and 3 worse than V2.2.
  - It wins one rule in the coverage-corrected removal check (1/5/0).
  - **Mechanism:** pooling (12b). It pools the two fragments `crash(P) :- target(P,X,Y) &
    target(Q,X,Y) & distinct(P,Q)` (#33) and `next(at(P,X,Y)) :- target(P,X,Y) & ~crash(P)`
    (#34). That pulls them out of C3F's crashing and moving groups. This is the pattern seen on
    Royal 597 before 12i, here on a dev game. #34 is not a frame statement, so 12i's rule does
    not catch it.
- **race_dice vs V2.2:** 1 invariance cell worse (inline 0.8317 vs 0.8425). Against V2.2 it wins
  1 removal rule and removes 10 wrong pairs. Equal to C3F.

### Totals over the 18 games

| measure | vs frozen V2.2 | vs C3F |
|---|---|---|
| removal check, plain | 4/142/2 | 3/145/0 |
| removal check, coverage-corrected | 7/139/2 | 5/143/0 |
| invariance cells (better/noise/worse) | 134/165/7 | 5/296/5 |
| Experiment 1 (19 targeted changes, both scopes) | 0/19/0 | 0/19/0 |

## 3. Against V0, V1, V2.0, V2.1

| measure | V0 | V1 | V2.0 | V2.1 |
|---|---|---|---|---|
| removal check, plain | 85/8/32 | 89/15/21 | 46/41/61 | 53/56/36 |
| removal check, coverage-corrected | 84/6/35 | 87/11/27 | 62/32/54 | 63/50/32 |
| Experiment 1 | 19/0/0 | 15/4/0 | — | 0/19/0 |

- **Removal-check losses concentrate on a few games:**
  - dobutsu_shogi: 4/0/10 against V0, 3/0/11 against V1, 2/1/11 against V2.0 and V2.1;
  - drop_shogi_mini: 2/1/10 against V2.0 and V2.1;
  - homestead: 38/3/4 against V2.0;
  - race_dice: 1/5/5 against V2.0;
  - corridor: 2/0/4 against V0, 0/1/5 against V2.0.
- On dobutsu_shogi, drop_shogi_mini, race_dice and corridor, V2.3 ties V2.2 and C3F on every
  removal rule, so these losses are shared with V2.2 and C3F, not new in V2.3.
- Under the strict rule V2.3 is strictly better than V2.1 on montyhall only, and on no game
  against V0, V1 or V2.0. Per game, with the strict and net pair rules, see `final_tables.md`.
  (Corrected 2026-12-20, #624: this line said "on no game", reasoning from a removal loss to
  *some* older version; montyhall has none against V2.1.)
- **One-statement groups:** V2.3 has 1 on montyhall and 1 on peg_solitaire, 0 elsewhere. V0 and
  V1 have none. V2.0 has many (up to 38 on homestead).

## 4. #551: the removal check at an equal group count

Totals over the 18 games, V2.3's wins/ties/losses, plain then coverage-corrected:

| against | K1 pairwise (main) | K2 smallest (variation) |
|---|---|---|
| V0 | 38/9/78, 46/7/72 | 36/7/77, 44/6/70 |
| V1 | 85/14/26, 83/10/32 | 85/12/28, 83/9/33 |
| V2.0 | 59/38/48, 69/33/43 | 32/65/43, 43/59/38 |
| V2.1 | 19/47/74, 33/41/66 | 19/50/71, 32/46/62 |
| V2.2 | 4/141/3, 7/138/3 | 1/140/2, 2/139/2 |
| C3F | 3/144/1, 5/142/1 | 0/141/2, 1/140/2 |

- **At an equal group count, V2.3 loses to V0 (random) and to V2.1 on more rules than it wins.**
  Without the equal-count correction it beats V0 85/8/32 and V2.1 53/56/36.
- The largest drop is on homestead. V2.3's 57 groups merged down to V0's 28 give 8/0/37
  against V0, against 44/0/1 unmerged. Against V2.1, merged to 26: 6/2/37, against 41/3/1.
- dobutsu_shogi, drop_shogi_mini and race_dice also lose to V0 and V2.1 at equal counts.
- Against V1 (also 28 groups on homestead), V2.3 stays far ahead: 45/0/0 on homestead.
- **Against C3F at equal counts, V2.3 loses:** K1 one rule on light_cycles_3p; K2 one rule each
  on homestead and light_cycles_3p.

## 5. The run's code check

As recorded in `tools/codecheck/README.md`, every comparable game matched 94e5500's rows:
- breakthrough5: 38 rows;
- othello4: 42 rows;
- homestead: 196 rows over all its stages, 0 differences;
- montyhall: proven by percept removal (#565).

The other games were not comparable (their descriptions changed, or they have no old rows).

## 6. Notes

- **Montyhall:** its numbers here include percepts (#565). Earlier V2.3 documents' montyhall
  numbers predate #565 and are left as written; see the note in `lgref-v23-declaration.md`.
- **connect_four:** V2.3 (like V2.2 and C3F) has 0 valid displayed-group removals of 5, so its
  removal check compares 0 rules against every version.
- **Run timings:** in line with the slowdown reported during the run (possibly #610):
  - homestead's removals ran about 5–6 minutes each, against 221 s planned;
  - stream A finished about 33 h after its start.

## Note (2026-12-19): the "neither matches" control is V0 itself

In `v22_display`, D(b)'s "neither matches" control is `CONTROL = 'random_matched'`, the same
grouping as V0. So against V0 the control comparison is circular: with that control a rule only
counts if V2.3 or V0 beats V0's own closest removal. V2.3 can therefore never lose a rule to V0,
by construction. Any D(b) "with neither matches" result against V0 must be read with this in
mind. The tables above use the plain D(b), without the control.
