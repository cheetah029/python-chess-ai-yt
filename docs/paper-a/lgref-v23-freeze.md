# LGREF V2.3: the frozen method

**Status (2026-12-20).** **Frozen** at the user's explicit approval. The user's decision of
2026-12-20: freeze V2.3 "AFTER PR #585 (held-out batch 3, 7 games, #584) merges, at that main
commit; then run the held-out games and the test set ('run everything together')." A second
decision of the same day put Monopoly (#584, its own PR from `claude/monopoly-heldout-584`) in
the held-out set with every measure; it merged first (PR #626, 6d9b34d), so the held-out set is
20 games. V2.3 has **not yet run** on any held-out game or on the test set.

**The frozen commit is main's merge commit of the pull request that adds this document** (its tree
is the one the full suites tested); `heldout-final-run.md` names its SHA. It sits on main after PR
#585 and Monopoly's PR #626. Its branch also adds, in the commits just before it, the
stable name `lgref_v23`, the V2.3-shaped null `random_matched_v23` and the measurement-tool
changes the run plan needs (see "Names", "The null" and "The measurement tools" below). None of these changes how any method groups,
and nothing in `lgref/identify/` changes. Every held-out and test-set run records the commit it
ran at. After this point nothing below changes for V2.3. A change after the runs would be V2.4:
it would be run on every set and reported beside V2.0 to V2.3.

**What may still change after the freeze, and why it is not a new version.** The protocol freezes
the grouping and intervention code. Two measurement changes decided by the user on 2026-12-20
(#627) land after this commit, in `lgref/bench/` only: the removal check's random sample games
play to their natural end (the undeclared 200-ply stop is removed; a declared stop applies only to
rule-removed variants that may never end), and the removal check streams its states so that
Monopoly fits in memory. Neither changes how any method groups; streaming must give byte-identical
results (tested), and race_dice, the one development game the old stop affected, is re-measured
under the new sampler for every version.

## What V2.3 is

V2.3 is **12j**, the method `lgref_v23_c3f12j` (rules `v23.RULES_C3F12J`, amendment 12a⁗ of
`lgref-v23-declaration.md`). The user adopted it on 2026-12-19, after the 18-game development
final run. It replaced 12i (adopted 2026-12-16), which had replaced C3F (adopted 2026-12-14).
See the declaration's "Adoption record (2026-12-19)".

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

**The exact configuration**, read from the code at the frozen commit:

- `lgref.identify.v23.analyse(nodes, v23.RULES_C3F12J, with_twins=True)` builds the view. The
  rules are: `stubs`, `moves`, `copies`, `plumbing`, `classes`, `varmove`, `twins`, `aliases`,
  `implied`, `fluentflow`, `p1`, `p2`, `connected`, `plumb_action`, `k_checked`,
  `pool_unkeyed`, `pool_owns`, `k_change`, `pool_frame_ender`, `pool_tie_guard`.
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

Every V2.3 development candidate keeps its own method in `lgref.bench.methods.V2_METHODS` (37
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
  `lgref_v23_c3f12e`, `lgref_v23_c3f12f`, `lgref_v23_c3f12g`, `lgref_v23_c3f12i`, and the
  frozen `lgref_v23_c3f12j`.

Frozen V2.2 (`lgref_v22`) and its rounds stay as recorded in `lgref-v22-freeze.md`.

**Names.** V2.3's own name is `lgref_v23`, as V2.2's is `lgref_v22`. One constant,
`methods.V23_FROZEN = 'lgref_v23_c3f12j'`, says which development method it is; `lgref_v23`
calls that method and relabels its output. So `methods.lgref_v23` gives exactly the same output
as `methods.lgref_v23_c3f12j` (groups, core, candidates and ownership contexts; only the label
differs). This is checked on all 18 development games by `test_frozen_v23_is_12j`
(`lgref/tests/test_lgref_v23.py`; about 40 s, homestead about 22 s of it), which calls 12j
directly, and `test_the_frozen_target_is_12j` pins the constant.
The development name stays: every record made before the freeze carries it (`runs/final_12j`).
The test and held-out runs use `lgref_v23`.

**The null.** `random_matched_v23` is V0 redrawn to V2.3's shapes, built exactly as
`random_matched_v22` is for V2.2: `random_matched_v2`'s seeded permutation of the statements
applied to V2.3's whole output (groups, every candidate, every ownership context). Its default
reference is V2.3 at seed 0. The experiments runner (`experiments.grouping_for`) matches it to
V2.3 at the run's own seed. Tests: `test_null_for_v23_permutes_v23`,
`test_null_for_v23_defaults_to_v23_at_seed_zero` and
`test_null_for_v23_is_matched_at_the_same_seed_by_the_runner`.

**The measurement tools.** `lgref.bench.final_verdict` takes `--split dev|test|heldout`.
`dev`, the default, is the dev final run exactly as scored: its committed tables
(`runs/final_12j`, `runs/final_touching`) are remade byte for byte from their scores
(`test_dev_tables_are_unchanged`). `test` and `heldout` take the split's games from the catalog,
score V2.3 as `lgref_v23`, run Experiment 1 only on games with targeted variants (15 test games,
no held-out game), and do not add 12i, which is not run there. The snapshot is the new
`lgref.bench.v23_snapshot`, on the current descriptions. These are measurement tools in
`lgref/bench/`, not grouping code.

## The development verdict it passed

The verdict is the strictly-better rule, scored by `lgref.bench.final_verdict` with the removal
check's main measure "touching" (`lgref.bench.removal_touching`; protocol.md, Departures,
2026-12-19). It covers the 18 development games of the final run (main at 3c0d3f6, 2026-12-17
to 12-19), with 12j's own runs added. Sources: the declaration's "Adoption record (2026-12-19)",
and `runs/final_12j/final_tables.md` and `final_scores.json`.

**Per game, V2.3 against each version** (strictly better / equal / loses):

| against | strictly better | equal | loses |
|---|---|---|---|
| frozen V2.2 | 14 | 0 | 4: homestead, kriegtictactoe, kriegmnk_5_5_4, race_dice |
| C3F | 1 (homestead) | 16 | 1: kriegtictactoe |
| 12i | 0 | 17 | 1: light_cycles_3p |
| V2.1 | 1 (montyhall) | 0 | 17 |
| V2.0, V1, V0 | 0 | 0 | 18 each |

**Totals over the 18 games:**

| against | removal check, touching (main) | #551 at an equal group count, K1 (main) | invariance cells: better / noise / worse | pairs: new wrong / lost right |
|---|---|---|---|---|
| frozen V2.2 | 5 / 146 / 2 | 5 / 141 / 7 | 133 / 169 / 4 | 8 / 1 |
| C3F | 4 / 149 / 0 | 4 / 145 / 4 | 3 / 302 / 1 | 0 / 0 |
| 12i | 0 / 151 / 2 | 1 / 150 / 2 | 4 / 300 / 2 | 2 / 1 |
| V2.1 | 38 / 90 / 25 | 18 / 93 / 42 | not measured | 477 / 378 |
| V2.0 | 38 / 68 / 47 | 47 / 66 / 40 | not measured | 814 / 42 |
| V1 | 74 / 66 / 13 | 51 / 81 / 21 | not measured | 1,010 / 618 |
| V0 | 71 / 45 / 37 | 49 / 53 / 51 | not measured | 1,457 / 461 |

Removal-check cells are V2.3's wins / ties / losses over the reference rules. A tie includes a
rule with no valid touching removal on either side. Invariance is 17 rewrites × 5 seeds per
game. A cell is better or worse only when the seed ranges do not overlap.

- **Experiment 1** (closest valid intervention by exactness, 19 targeted changes on 7 games,
  pool and pool + displayed groups): V0 19 / 0 / 0, V1 15 / 4 / 0, V2.1, V2.2 and C3F
  0 / 19 / 0. These are 12i's records. They are reused because 12j's groupings equal 12i's on
  all 7 games (`test_12j_equals_12i_on_every_other_dev_game`).
- **One-statement groups:** 1 on montyhall and 1 on peg_solitaire, as frozen V2.2 and C3F.
- **At an equal group count (#551, reported beside the verdict, not inside it), V2.3 wins fewer
  rules than it loses against V0 (49 / 53 / 51), V2.1 (18 / 93 / 42) and frozen V2.2
  (5 / 141 / 7).**

`final-run-results.md`, section 0, gives the same tables for 12i. 12i and 12j differ only on
light_cycles_3p (the declaration, amendment 12a⁗). That document said in two places that no game
is strictly better than V0-V2.1; montyhall is, against V2.1, in both scorings. The sentence is
corrected in PR #625 (#624). No number changes.

## Disclosures

- **The adoption departs from the declared acceptance rule.** The rule asks for V2.3 to be at
  least as good as frozen V2.2 on every measure, and clearly better on one
  (`lgref-v23-declaration.md`, "The acceptance rule"). 12j loses to V2.2 on 4 of the 18
  development games (homestead, kriegtictactoe, kriegmnk_5_5_4, race_dice). The user adopted it
  on 2026-12-19 knowing that. The losses are listed in the next item.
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
    pool.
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
  final run. 12i is not run on the test or held-out games.
- **Scoring:** `lgref.bench.final_verdict --split test` or `--split heldout`, touching as the
  main measure; touching_cov, D(b), jaccard and edit_jaccard beside it; #551 with K1 main and K2
  as the variation.
- **Sets are never pooled.** Held-out, test and development results are reported apart.
- **Nothing in `lgref/identify/` that affects grouping or intervention changes** (protocol.md,
  "The freeze"). If a bug is found, it is fixed as V2.4, run on every set and reported beside
  V2.3.
- **Every recorded number stays as written.** Old records are read under `catalog.as_of`.
- **No game has a cap.** Every game runs to its natural end.
- **A step stopped by the memory watchdog** is rerun at the same commit, and the rerun is
  recorded.
