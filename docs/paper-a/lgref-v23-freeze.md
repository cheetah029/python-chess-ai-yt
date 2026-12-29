# LGREF V2.3: the frozen method

**Amended freeze (2026-12-25, #653). This paragraph replaces the status below where they differ.** V2.3 was
frozen as 12k at e3e9d35 on 2026-12-22. Its decisions that depended on statement order, on names or on an
arbitrary pick were then corrected as part of V2.3 (user decision, 2026-12-22). On 2026-12-24 and 12-25 faults of that
correction were repaired and the remaining weaknesses were tried once more, all before any test-set or held-out result was read. **V2.3 is now 12l,
`lgref_v23_c3f12l`:** 12k inside `lgref.identify.v23_order.scope()`, which puts every game in one standard form first,
with 32 consensus runs combined by average agreement (.85; share 0.95 until 2026-12-29) and the changed settings listed there. See the declaration's "Amendment 12l" for
the changes, the evidence and what speaks against it, and `runs/final_screen/README.md` for what was tried and refused. The frozen commit is the one `heldout-final-run.md` names. The
records of V0 to V2.2 and C3F made at e3e9d35 are kept where the older methods' groups are shown to be the same at the
frozen commit; 12k's are kept and reported beside V2.3.
The sections below describe 12k and its results, as they stood on 2026-12-22. 12l keeps 12k's reading of the statements and
replaces the settings and steps named in the amendment, so "the exact configuration" and the tables below are 12k's, not V2.3's.

**Status (2026-12-21).** **Not yet frozen.** On 2026-12-20 the user approved freezing V2.3 once
their decisions are built in. The freeze is the merge commit of this PR, made only after the
user's explicit go. The user's decision of 2026-12-20: freeze V2.3 "AFTER PR #585 (held-out batch 3, 7 games, #584) merges, at that main
commit; then run the held-out games and the test set ('run everything together')." A second
decision of the same day put Monopoly (#584, its own PR from `claude/monopoly-heldout-584`) in
the held-out set with every measure; it merged first (PR #626, 6d9b34d), so the held-out set is
20 games. V2.3 has **not yet run** on any held-out game or on the test set.

**Update (2026-12-21), before the freeze commit.** Two more user decisions of 2026-12-21 are
built in, so this record now describes them:
- **12k is V2.3**, replacing 12j: a statement left alone in a group joins the group of the
  statements that use it, or else the one group that changes what it reads (amendment 12k, #634,
  merged in PR #635). See "What V2.3 is".
- **The verdict has three parts** (#638): the removal check by *working_first*, invariance, and
  one-statement groups. The pair check and Experiment 1 are reported beside the verdict, not
  inside it: the user judged that agreement with one reference grouping cannot decide "strictly
  better", because a game's rules can be grouped in more than one reasonable way. See "The
  development verdict it passed".
The freeze itself, and the held-out and test runs, still wait for the user's explicit go.

**The frozen commit is main's merge commit of the pull request that adds this document** (its tree
is the one the full suites tested); `heldout-final-run.md` names its SHA. It sits on main after PR
#585 and Monopoly's PR #626. Its branch also adds, in the commits just before it, the
stable name `lgref_v23`, the V2.3-shaped null `random_matched_v23` and the measurement-tool
changes the run plan needs (see "Names", "The null" and "The measurement tools" below). None of these changes how any method groups,
and nothing in `lgref/identify/` changes. Every held-out and test-set run records the commit it
ran at. After this point nothing below changes for V2.3. A change after the runs would be V2.4:
it would be run on every set and reported beside V2.0 to V2.3.

**Measurement changes made before the freeze, and why none is a new version.** The protocol
freezes the grouping and intervention code. These changes are in `lgref/bench/` and the game
engine only, and none changes how any method groups:
- **#627 (merged, PR #629):** the removal check's random sample games play to their natural end
  (the undeclared 200-ply stop is removed); a game with a rule removed stops at 2 × L, L being
  the longest base game. The removal check streams its states so that Monopoly fits in memory;
  streaming gives byte-identical results (tested).
- **#630 (PR #641):** no 200-ply stop in the targeted state set or in the validity check's own
  play. Own play of a game with a rule removed stops at 4 × L, chosen from a test of 2, 4, 8 and
  32 × L and max(200, 2 × L) on the dev games: from 4 × L on, every row equals the longest stop.
  Recomputed at 4 × L, no dev removal-check, equal-count or Experiment 1 verdict changes.
  drop_shogi_mini could be measured only at 2 × and 4 × L (all 341 rows match); 8 × and 32 × ran
  out of the allowed memory.
- **#631 (PR #642):** property_mini, gardner_minichess and yahtzee, whose removal check would
  cost more than 24 hours, use fewer whole games: 25 base games and 1 per removed rule (user
  decision 2026-12-22; first set at 6), never a
  move cap.
- **#644 (this branch):** **Monopoly has no removal check** (user decision, 2026-12-21, "Do
  other tests only"). `v22_display.NO_REMOVAL_GAMES = ('monopoly',)`; the removal and #551
  builders refuse it; `lgref.bench.run_stages` gives it only invariance, Experiment 2 and the
  snapshot; the scorer decides its verdict from invariance and one-statement groups and shows
  "not measured" in its removal, #551 and validity cells. On Monopoly only, invariance is also
  run for V0, V1, V2.0 and V2.1 (user decision 2026-12-22), about 2.2 hours more, estimated from
  Royal Chess's 776 statements.
- **#636 (PR #643):** the engine keeps at most 8 compiled rule texts in memory; rows are
  byte-identical with the cache at 1, 8 and unbounded, on three dev games.
The dev games the new sampler affects (race_dice, homestead, drop_shogi_mini, dobutsu_shogi,
light_cycles_3p, kriegtictactoe) are re-measured under it for every version before the
held-out and test runs, and re-scored; the tables below are from before that re-measurement.

## What V2.3 is

V2.3 is **12k**, the method `lgref_v23_c3f12k` (rules `v23.RULES_C3F12K`, amendment 12k of
`lgref-v23-declaration.md`). The user adopted it on 2026-12-21. It is 12j (adopted 2026-12-19,
after the 18-game development final run) plus one step after grouping. 12j replaced 12i
(adopted 2026-12-16), which had replaced C3F (adopted 2026-12-14). See the declaration's
"Adoption record (2026-12-21, #634)".

V2.3 is frozen V2.2 (round 6) run on a rewritten reading of the statements, plus later changes
to how the rule level is built. Each layer is one declared amendment:

| layer | what it does | amendment |
|---|---|---|
| frozen V2.2, round 6 | the rule level: one group per action and subject, consensus communities, the setup group, helpers with their callers, C11′ completion | V2.2's amendments 1-9 |
| value-flow reading | pass-through stubs, move-carrying relations and unused transition copies are read in the standard keyword shape | 1 |
| plumbing, classes, variable moves | plumbing statements leave the grouping and rejoin their callee's group; relations equal up to name are guarded alike; a variable move is never an action name | 2 |
| twins | an unused transition copy joins its twin's group | 3 |
| aliases and implied `legal` | a one-condition alias is read as its condition; an implied `legal(R, M)` beside `does(R, M)` is not read | 4 |
| fluent flow | the fluent-flow reading | 7 |
| P1, P2 | an alias called only by endings, or naming a shared helper, is kept as written | 8 (C3, adopted 2026-12-12) |
| F1, F2 | no-action pieces must be connected; a stub that names an action is not plumbing | 9 (C3F, adopted 2026-12-14) |
| checked K | an action's own statements are withheld from families only after a reader check | 12a |
| pooling | unkeyed fragments that are closer to each other than to any group form their own group | 12b |
| a pooled group must own something | | 12a′ (12d) |
| K withholds only state changes | | 12a″ (12f) |
| a frame statement stays with what ends it | | 12a‴ (12i) |
| the tie guard | a pooled component is kept only if at least one member's placement is a tie | 12a⁗ (12j) |
| lone placement | a statement alone in a group joins its users' group if they share one, else the one group changing a fluent it reads; a lone role fact joins the setup group; all decided from 12j's grouping, never into another lone statement | 12k (#634) |

**The exact configuration**, read from the code at the frozen commit:

- `lgref.identify.v23.analyse(nodes, v23.RULES_C3F12K, with_twins=True)` builds the view. The
  rules are: `stubs`, `moves`, `copies`, `plumbing`, `classes`, `varmove`, `twins`, `aliases`,
  `implied`, `fluentflow`, `p1`, `p2`, `connected`, `plumb_action`, `k_checked`,
  `pool_unkeyed`, `pool_owns`, `k_change`, `pool_frame_ender`, `pool_tie_guard`, and
  `lone_placement` (12k).
- `lone_placement` runs after grouping, in `lgref.bench.methods` (`lgref.identify.v23_lone.place_lone`).
  It keeps the ablation pool and rebuilds the displayed candidates and the rule-level context from
  the changed groups, as V2.2 does. Its moves are recorded in `info['lone_moves']`.
- The grouping is `lgref.identify.v2.identify(..., keyed=True, overlap=False, consumer=True,
  tie_keys='structure', secondary=True, majority='alone', round5=True, pure_only=True,
  round6=True, round7=False, connected=True, family_floor=1, family_shape='own_change',
  no_cross_attach=False, checked_k=True, pool_unkeyed='owns_frame_tie',
  family_positive=False)`. These settings were read from a live call on tictactoe and homestead.
- The tie guard's tolerance is `v2.POOL_TIE_EPS = 0.03`. It is defined in
  `lgref/identify/v2.py`, not in `v23.py`.
- The rest is V2.2's and V2.0's: the graph weights `v2.WEIGHTS` (V1's edge weights with the
  terminal edge off), 16 consensus runs (`CONSENSUS_RUNS`) at threshold 0.9
  (`CONSENSUS_THRESHOLD`), split rule `components`, and no overlap at the rule level.
- **Interventions:** each displayed group is removed by ownership against the rule level
  (`cluster.assign_ownership`), which is the scored procedure, and by deleting the whole group,
  which is reported beside it.
- **The ablation pool** is V2.0's candidates and contexts plus one candidate per displayed group.
  Unlike V2.2, V2.3's pool is not V2.0's on every game, because the view changes the statements
  the pool is built from (amendment 2).

No setting is open.

## Every development candidate stays runnable

Every V2.3 development candidate keeps its own method in `lgref.bench.methods.V2_METHODS` (38
in all, besides the frozen name `lgref_v23` and its null):

- amendments 1-3: `lgref_v23_r1`, `lgref_v23_r2`, `lgref_v23_r3`;
- amendments 4-6, the alias variants: `lgref_v23_r4`, `lgref_v23_r4n`, `lgref_v23_r5`,
  `lgref_v23_r6k`;
- amendment 7: `lgref_v23_r7a`, `lgref_v23_r7b`, `lgref_v23_r7c`, `lgref_v23_r7d`;
- amendment 8: `lgref_v23_c1`, `lgref_v23_c2`, `lgref_v23_c3`;
- amendment 9: `lgref_v23_c3f`;
- amendment 10 (tried, not adopted): `lgref_v23_c3fk`, `lgref_v23_c3fk2`, `lgref_v23_c3ft`,
  `lgref_v23_c3fkt`, `lgref_v23_c3fk2t`, `lgref_v23_c3f4`, `lgref_v23_c3f4t`, `lgref_v23_c3f4p`,
  `lgref_v23_c3f4pt`;
- amendment 11 (tried, not adopted): `lgref_v23_c3f11a`, `lgref_v23_c3f11b`,
  `lgref_v23_c3f11bp`, `lgref_v23_c3f11c`;
- amendment 12: `lgref_v23_c3f12a`, `lgref_v23_c3f12b`, `lgref_v23_c3f12c`, `lgref_v23_c3f12d`,
  `lgref_v23_c3f12e`, `lgref_v23_c3f12f`, `lgref_v23_c3f12g`, `lgref_v23_c3f12i`,
  `lgref_v23_c3f12j`, and the frozen `lgref_v23_c3f12k`.

Frozen V2.2 (`lgref_v22`) and its rounds stay as recorded in `lgref-v22-freeze.md`.

**Names.** V2.3's own name is `lgref_v23`, as V2.2's is `lgref_v22`. One constant,
`methods.V23_FROZEN = 'lgref_v23_c3f12k'`, says which development method it is; `lgref_v23`
calls that method and relabels its output. So `methods.lgref_v23` gives exactly the same output
as `methods.lgref_v23_c3f12k` (groups, core, candidates and ownership contexts; only the label
differs). This is checked on all 18 development games by `test_frozen_v23_is_12k`
(`lgref/tests/test_lgref_v23.py`; about 40 s), which calls 12k directly, and
`test_the_frozen_target_is_12k` pins the constant. With the constant set back to 12j, 18 of the
20 frozen tests fail.
The development name stays: every record made before the freeze carries it (`runs/final_12k`,
`runs/final_12k_verdict638`).
The test and held-out runs use `lgref_v23`.

**The null.** `random_matched_v23` is V0 redrawn to V2.3's shapes, built exactly as
`random_matched_v22` is for V2.2: `random_matched_v2`'s seeded permutation of the statements
applied to V2.3's whole output (groups, every candidate, every ownership context). Its default
reference is V2.3 at seed 0. The experiments runner (`experiments.grouping_for`) matches it to
V2.3 at the run's own seed. Tests: `test_null_for_v23_permutes_v23`,
`test_null_for_v23_defaults_to_v23_at_seed_zero` and
`test_null_for_v23_is_matched_at_the_same_seed_by_the_runner`.

**The measurement tools.** `lgref.bench.final_verdict` takes `--split dev|test|heldout` and
`--sizes FILE` (the size of each reference change, which working_first needs where the records
do not carry it). `dev`, the default, scores the dev games with the earlier V2.3 versions as
comparisons: 12i for 12j's run, 12i and 12j for 12k's (and for `lgref_v23`). Its committed
12k tables (`runs/final_12k_verdict638`) are remade byte for byte from their scores
(`test_dev_tables_are_unchanged`). The runs scored before #638 (`runs/final_12j`,
`final_touching`, `final_12k`, `final_12j_pairs632`) have no working_first rows, so the current
tables cannot be remade from them; they stay as written. `test` and `heldout` take the split's
games from the catalog, score V2.3 as `lgref_v23`, run Experiment 1 only on games with targeted
variants (15 test games, no held-out game), and add no earlier V2.3: asking for 12i or 12j there
is refused. The snapshot is the new
`lgref.bench.v23_snapshot`, on the current descriptions. These are measurement tools in
`lgref/bench/`, not grouping code.

## The development verdict it passed

**The verdict** (#638, user decisions of 2026-12-21; protocol.md, Departures). V2.3 is strictly
better than a version on a game when it wins at least one of three parts and loses none:
- **the removal check, measured by working_first** (`lgref.bench.removal_touching`): for each
  reference rule, each version's best removal is its closest one that touches the rule,
  differs from the real change by less than the real change's own size, and leaves a working game; if none leaves a working game, the
  closest one that does not. The closer best removal wins the rule.
- **invariance**: the same game written in 17 logically equivalent ways, 5 seeds each.
- **one-statement groups**: fewer is better.

The pair check (agreement with the reference sheet's pairs: net totals for V0, V1 and V2.0, the
strict count for the later versions) and Experiment 1 are **side results**, reported beside the
verdict. The verdict as scored before #638 is kept in the tables (`verdict_615`).

Scored by `lgref.bench.final_verdict` on the 18 development games: the final run's records (main
at 3c0d3f6, 2026-12-17 to 12-19), with 12j's runs and 12k's new records on montyhall and
peg_solitaire added (12k's groups equal 12j's on the other 16 games). Sources:
`runs/final_12k_verdict638/final_tables.md` and `final_scores.json`.

**Per game, V2.3 against each version** (strictly better / equal / loses):

| against | strictly better | equal | loses |
|---|---|---|---|
| frozen V2.2 | 14 | 0 | 4: homestead (removal 1), kriegtictactoe (invariance 2, removal 1), kriegmnk_5_5_4 (invariance 1), race_dice (invariance 1) |
| C3F | 3: montyhall, homestead, peg_solitaire | 14 | 1: kriegtictactoe (invariance 1) |
| 12i | 2: montyhall, peg_solitaire | 15 | 1: light_cycles_3p (invariance 2) |
| 12j | 2: montyhall, peg_solitaire | 16 | 0 |
| V2.1 | 11 | 1: tricks_mini | 6: nim, corridor, breakthrough, dobutsu_shogi, drop_shogi_mini, race_dice |
| V2.0 | 2: tictactoe, dropthree | 0 | 16 |
| V1 | 7 | 0 | 11 |
| V0 | 6 | 0 | 12 |

Every loss to V0, V1, V2.0 and V2.1 is a removal-check loss of 1 to 5 rules on that game.

**Totals over the 18 games:**

| against | removal check, working_first (main) | invariance cells: better / noise / worse | pairs: new wrong / lost right (side) |
|---|---|---|---|
| frozen V2.2 | 3 / 148 / 2 | 133 / 169 / 4 | 8 / 1 |
| C3F | 3 / 150 / 0 | 3 / 302 / 1 | 0 / 0 |
| 12i | 1 / 152 / 0 | 4 / 300 / 2 | 2 / 1 |
| 12j | 0 / 153 / 0 | 0 / 306 / 0 | 0 / 0 |
| V2.1 | 41 / 105 / 7 | not measured | 477 / 376 |
| V2.0 | 48 / 80 / 25 | not measured | 814 / 40 |
| V1 | 58 / 83 / 12 | not measured | 729 / 1,511 |
| V0 | 64 / 69 / 20 | not measured | 1,344 / 688 |

Removal-check cells are V2.3's wins / ties / losses over the reference rules; a tie includes a
rule with no useful removal on either side. A cell of invariance is better or worse only when the
seed ranges do not overlap. Pairs are counted over every pair of overlapping groups (#632); for
V0, V1 and V2.0, whose groups overlap, the side result reads their net totals.

- **One-statement groups:** none on any development game. 12j, 12i, C3F and frozen V2.2 each have
  one on montyhall and one on peg_solitaire.
- **Experiment 1** (side result; closest valid intervention by exactness, 19 targeted changes on
  7 games, pool and pool + displayed groups): V0 19 / 0 / 0, V1 15 / 4 / 0, V2.1, V2.2, C3F, 12i
  and 12j 0 / 19 / 0. 12k's groups equal 12j's on all 7 games.
- **Other removal measures and the equal-count records** (#551) are in the same tables as
  variations, outside the verdict. Under touching, the main measure before #638, V2.3 is
  5 / 146 / 2 against V2.2 and 71 / 45 / 37 against V0. At an equal group count (#551, K1,
  touching) it wins fewer rules than it loses against V0 (49 / 53 / 51), V2.1 (18 / 94 / 41) and
  frozen V2.2 (6 / 140 / 7).

**12j's verdict, for the record** (as adopted on 2026-12-19, touching and strict pairs, before
#638): `runs/final_12j/final_tables.md`; its tables are summarised in the declaration's
"Adoption record (2026-12-19)" and in `final-run-results.md`, section 0.

## Disclosures

- **The adoption departs from the declared acceptance rule.** The rule asks for V2.3 to be at
  least as good as frozen V2.2 on every measure, and clearly better on one
  (`lgref-v23-declaration.md`, "The acceptance rule"). V2.3 loses to V2.2 on 4 of the 18
  development games (homestead, kriegtictactoe, kriegmnk_5_5_4, race_dice), as 12j did. The user
  adopted 12j on 2026-12-19 and 12k on 2026-12-21 knowing that. The losses are listed in the next
  item.
- **The verdict rule changed after development results were seen** (#638, 2026-12-21): working_first
  replaced touching as the removal check's measure, and the pair check and Experiment 1 left the
  verdict. Against V2.2 and C3F the game counts are unchanged; against V0-V2.1 V2.3 now wins some
  games it lost before (for example 6 against V0 instead of 0), because the strict pair check had
  decided those games. Both verdicts are in the tables.
- **Losses that date from C3F (amendment 9).** A time box ending 2026-12-20 found no general fix
  that has no loss elsewhere.
  - *kriegtictactoe and kriegmnk_5_5_4 (F1):* the `tried` frame moves to its producer's group.
    That gives 4 new wrong pairs and 2 gained right pairs on each game. On kriegtictactoe it
    also loses the `no_retry` rule under touching.
  - *homestead, the loan rule (F2):* two frames join the borrow and repay groups. That costs 1
    right pair and the loan rule under touching against V2.2 (4 / 40 / 1).
  - *kriegtictactoe under the unfold_cases rewrite, against C3F:* 0.8190 against 0.8211. The
    pooled goal statements are exactly tied, which is the case pooling is for.
  - Invariance cells worse than V2.2: kriegtictactoe duplicate (0.8739 vs 0.8771) and
    unfold_cases (0.8190 vs 0.8211); kriegmnk_5_5_4 duplicate (0.8980 vs 0.9024); race_dice
    inline (0.8317 vs 0.8425).
- **The trade against 12i, on light_cycles_3p only.** On that game 12j equals C3F in every
  invariance cell and every pair. Against 12i it has:
  - 4 invariance cells better and 2 worse (duplicate 0.8493 vs 0.8564; successor_block 0.9353
    vs 0.9433);
  - 6 right pairs gained, 1 lost, 2 new wrong;
  - in the removal check under touching, 0 / 4 / 2: crashing and moving are lost to 12i's small
    pool. Under working_first (#638) it is 1 / 5 / 0 instead, and the pairs are a side result, so
    under the new verdict the trade is the 2 worse invariance cells alone.
  - Amendment 12a⁗′ (2026-12-20) proved that no grouping can remove this trade, because the
    strict pair check counted any lost pair as a loss. Since #638 pairs no longer decide the
    verdict; the proof stands as written for the rule it was made under.
- **Royal Chess was inspected during development**, as for V2.2. Its descriptions of 597, 669,
  772 and 776 statements were scored against the inspection page's categories. Royal 597's
  trade-off under 12f motivated 12i (amendment 12a‴). Royal 776 was in 12j's tolerance listing
  (amendment 12a⁗). Every change reads rule shapes only and had to hold on the development
  games. Royal Chess is not a Paper A game.
- **Criteria decided after development results were seen:**
  - the removal check's main measure, touching (#615, 2026-12-19), chosen after the final
    run's dev results;
  - 12j itself (amendment 12a⁗), chosen after the final run showed 12i's loss on
    light_cycles_3p, with its tolerance 0.03 picked from a constant interval;
  - 12k (amendment 12k, #634), found by the equal-count investigation on the dev games;
  - the three-part verdict and working_first (#638, 2026-12-21);
  - the own-play stop of 4 × L (#630) and fewer whole games for three costly held-out games (#631);
  - earlier, as for V2.2: D's both-valid form and the coverage correction.

  Each is disclosed in its amendment or departure. Every recorded D(b) number stays as written.
- **What V2.3's design saw of the test set.** Every V1-V2.2 test-set result was known before
  V2.3's development began (protocol.md, "The held-out games"). Amendment 2 (c), the
  variable-move reading, fixes a defect that occurs in only two statements, both in test games
  (kuhnpoker `sees#28`, leducholdem `sees#70`). A unit test reads those two statements' views
  (`test_a_variable_is_not_an_action_in_v23_only`). The declaration records no V2.3 grouping
  scored on a test game. On 2026-12-20 the main session checked that no file in
  `docs/paper-a/runs/*test*` contains any `lgref_v23` row.
- **No held-out evidence.** The guard (`lgref.identify.heldout_guard`) refuses every grouping
  method on the held-out games until the declared final run.
- **Blind rewordings.** The first set (#537) became development data on 2026-12-08. The second
  set (#547) became development data on 2026-12-19, because the coordinator read its family
  summary. The third set (#614) has been seen by nobody working on V2.3. It is measured once,
  after this freeze, with no further design change.
- **Montyhall:** its numbers in the declaration predate #565 (percepts as behaviour). The final
  run's numbers include percepts.
- **Experiment 1 on the new development changes.** The 8 targeted changes added by #567 to
  dropthree, montyhall, kriegtictactoe and kriegmnk_5_5_4 were merged after the final run. No
  version of V2.3 has been measured on them.

## Rules from here

- **The held-out games and the test set are each run once,** with this V2.3, at the commit
  each run records. The plan is `v23-heldout-and-test-run-plan.md`.
- **Held-out:** 20 games: the 12 of batches 1 and 2, the 7 of batch 3 (#585) and Monopoly
  (#584, its own PR), all with every measure. They run only once
  `docs/paper-a/heldout-final-run.md` names this commit on a line `Frozen commit: <SHA>` and
  `LGREF_HELDOUT_FINAL_RUN` equals that SHA (`lgref/identify/heldout_guard.py`).
- **Test:** the 17 games of `catalog.in_split('test')`. checkers_8x8 and holdem_mini are labelled
  as added after the V1-V2.2 freezes (#588).
- **Versions:** V2.3 (`lgref_v23`) with V0, V1, V2.0, V2.1, frozen V2.2 and C3F, as in the dev
  final run. 12i and 12j are not run on the test or held-out games.
- **Scoring:** `lgref.bench.final_verdict --split test` or `--split heldout`, with the three-part
  verdict (#638): working_first as the removal check's measure; touching, touching_cov, D(b),
  jaccard and edit_jaccard beside it; pairs, Experiment 1 and #551 (K1 and K2) as side results.
  Monopoly has no removal check (#644): its verdict against every version has two parts,
  invariance and one-statement groups. Its invariance compares all six versions; every other
  game's compares frozen V2.2 and C3F.
  Each game's stages come from `lgref.bench.run_stages`.
- **Sets are never pooled.** Held-out, test and development results are reported apart.
- **Nothing in `lgref/identify/` that affects grouping or intervention changes** (protocol.md,
  "The freeze"). If a bug is found, it is fixed as V2.4, run on every set and reported beside
  V2.3.
- **Every recorded number stays as written.** Old records are read under `catalog.as_of`.
- **No game has a cap.** Every game runs to its natural end.
- **A step stopped by the memory watchdog** is rerun at the same commit, and the rerun is
  recorded.
