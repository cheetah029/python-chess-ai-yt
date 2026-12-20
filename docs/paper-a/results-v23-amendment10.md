# V2.3 amendment 10: results (dev only, the 8 original dev games)

Measured 2026-12-14 and 15 on branch `claude/v23-value-flow-532` (#532), measurement clone
e60ac26 (f3d235c for the Experiment 1 rerun). **Nothing is adopted. C3F remains V2.3.**

**Scope.**
- Every verdict here is on the **8 original dev games**. The development set is growing:
  three games moved in (#568), and seven more games plus goal-value fixes to four old ones are
  pending (#582, #583). The final V2.3 verdict will be rerun on the final dev set.
- The behaviour comparison will add percept atoms (#565, not merged). Of these 8 games, only
  montyhall uses `sees`, so montyhall's figures may shift.

The declarations are amendments 10 to 10e in `lgref-v23-declaration.md`. The diagnosis
corrections are in `v23-homestead-diagnosis.md`. The measure question is in
`v23-removal-measure-note.md`.

## Root causes

- **fish (a grouping cause, in V2.2 and C3F alike).**
  - Round 5's action families take fish's `alters(P,grain)` and grain-gain statements into
    cross-action families.
  - That leaves fish's `legal` alone in its action group, and completion attaches it to
    voyage's group through the shared conditions `true(control(P))` and
    `true(built(P,boat))`.
  - The same mechanism hits hunt (`legal#82`) and stone buying (`legal#107`), whose lone
    `legal` statements sit in a group of other actions' `legal` statements.
- **loan (a measure finding, 10e).**
  - The blind reference removes only the borrow and repay `legal` statements.
  - Any group that holds `borrowed`'s persistence statement pays collateral. It comes from the
    sampled states where `borrowed` already holds, which the no-borrowing variant cannot reach.
  - Loan exactness: 515,194 for C3F + K3t (loan reunited as the sheet has it), 521,438 for C3F,
    and 7,984 for V2.2 (`legal` and transition only).

## The candidates

| candidate | what it does | dry run | outcome |
|---|---|---|---|
| K (k = 1, 2; k = 3 equals 2) | family membership withheld when an action would be left with k or fewer statements | fixes fish; changes corridor (tempo family scattered) | removal checks only |
| K2 | lone keyed statement attaches to a group reading the same action | fish joins a grain family | dropped (10b) |
| K3 | enabling chains merged | reunites loan; merges othello4, montyhall and homestead actions against the sheets | dropped (10b) |
| K3t | toggle pair (10b, clarified in 10d) | the only merge: repay into borrow | full battery |
| K4 | lone action-keyed statement kept apart | fixes fish; changes corridor (`legal#12` alone) | removal checks only |

## C3F + K3t against C3F and V2.2 (full battery)

| measure | V2.2 | C3F | C3F + K3t |
|---|---|---|---|
| consistency, old six | .9640 | .9650 | .9650 |
| consistency, new five | .9213 | .9995 | .9995 |
| consistency, dev rewordings | .8901 | .9657 | .9658 |
| consistency, guarded successor | .8367 | .9989 | .9989 |
| consistency cells against C3F (clearly better / worse / within noise) | | | 0 / 0 / 136 |
| consistency cells against V2.2 (clearly better / worse / within noise) | | 62 / 0 / 74 | 62 / 0 / 74 |
| the 7 small games' groups | | = V2.2 | = V2.2 |
| Royal Chess 597 / 669 / 772 (inspection only) | .881 / .746 / .767 | .879 / .816 / .851 | .879 / .816 / .851 |
| homestead removal vs V2.2 (plain; coverage) | | 0/43/2; 0/43/2 | 0/43/2; 0/43/2 |
| homestead removal vs C3F (plain; coverage) | | | 0/45/0; 0/45/0 |
| homestead removal vs V2.1 (plain; coverage) | | 41/3/1; 42/2/1 | 41/3/1; 42/2/1 |
| homestead valid groups | 36 of 56 | 35 of 55 | 34 of 54 |
| Experiment 1, homestead (closest valid intervention, exactness; pool and pool + displayed groups alike) | drought 106, heating 60, raid 0, wolves 0 (frozen V2.2's record, `.agents/v23/out14/exp1_lgref_v22_homestead.json`; corrected 2026-12-16, first written from iteration 1's, which gives the same numbers) | drought 106, heating 60, raid 0, wolves 0 | drought 106, heating 60, raid 0, wolves 0 (941 interventions; C3F 942) |

Ten homestead consistency cells move slightly, all within seed noise: for example duplicate
.8802 → .8816, and share_condition .9308 → .9299.

**Final verdict for K3t alone (8 original dev games): not strictly better than C3F.**
- It ties C3F on every measure: consistency, the small games, Royal, the homestead removal
  check and Experiment 1.
- Against V2.2 it stands exactly where C3F does.
- Reuniting loan does not win loan's removal comparison under today's measure (10e).
- The rerun of Experiment 1 (8,051 s, 1 worker) replaces the first run. That run was invalid,
  used only the displayed groups, and is kept as `exp1_homestead.INVALID-no-pool.json` in the
  scratch run directory.
- Run files are in `runs/v23_a10_*`.

## Fish: removal checks only (corridor and homestead)

Wins/ties/losses. The plain and coverage-corrected results are identical in every cell.

| variant | homestead vs C3F | homestead vs V2.2 | corridor vs C3F and V2.2 | one-statement groups, homestead / corridor |
|---|---|---|---|---|
| K, k = 1 | 4/41/0 | 4/40/1 | 0/4/2 | 0 / 0 |
| K, k = 2 | 4/41/0 | 4/40/1 | 0/4/2 | 0 / 0 |
| K4 | 4/41/0 | 4/40/1 | 0/6/0 | 4 / 1 |
| K, k = 1, + K3t | 4/41/0 | 4/40/1 | 0/4/2 | 0 / 0 |
| K, k = 2, + K3t | 4/41/0 | 4/40/1 | 0/4/2 | 0 / 0 |
| K4 + K3t | 4/41/0 | 4/40/1 | 0/6/0 | 4 / 1 |
| C3F | — | 0/43/2 | — | 0 / 0 |

- **Homestead's 4 wins are the same for every variant**, all exact (exactness 0):

  | rule | C3F's exactness |
  |---|---|
  | fish | 14,942 |
  | hunt | 1,795 |
  | buying | 29,007 |
  | sheep | 24,010 |

- **The remaining loss against V2.2 is loan** (the measure finding).
- **K loses corridor 0/4/2.** It scatters corridor's tempo family into the movement groups.
- **K4 ties corridor.** But it adds one-statement groups, which the declared structure rule
  does not allow, since V2.2 has none:
  - homestead: `legal#79`, `legal#82`, `legal#107`, `flock#124`;
  - corridor: `legal#12`.
- **K4's move of `flock#124`** (flock's blocked persistence) comes from `rule_keys` keying a
  negated `does`. This is the same issue 10d fixed for K3t.

**K4 as clarified (10f: only statements that read their action positively).**
- Dry run and removal checks, re-scored from the cache:
  - `flock#124` now stays in sheep's group, so **sheep's win goes away**.
  - Homestead: 3/42/0 against C3F, and 3/41/1 against V2.2. The wins are fish, hunt and
    buying.
  - Corridor: 0/6/0 against both.
  - New one-statement groups: 3 on homestead (`legal#79`, `legal#82`, `legal#107`) and 1 on
    corridor (`legal#12`).
- With K3t added the removal results are identical (homestead valid groups 37 of 57).

**The wins reward a shape (the coordinator's reading, recorded as central).**
- All of K4's homestead wins are one-statement groups made of a rule's `legal` statement. The
  blind references remove **only** `legal` statements, so such a group matches its reference
  by construction.
- K's wins are of the same kind. Its closest removals are a `legal` plus its effect
  statement, and the effect cannot fire once the `legal` is gone, so they are exact too.
- This is the same property of the measure as the loan finding (10e). It is also the shape
  effect Paper A already reports: V2's gain is matched by the shape-matched random null.
- So these wins are at least partly the measure rewarding a shape, not evidence of better
  rule grouping. The structure rule against new one-statement groups exists for exactly this
  reason.
- **The direct control was not completed.** It used C3F's homestead groups with 3 random
  action-keyed `legal` statements made one-statement groups, over 20 seeds.
  - It was not cheap from the cache: most of its removals were new.
  - It ran 50 minutes without finishing a game, while swap reached 10 GB, and I stopped it.
  - Without it, how much of the 3 to 4 wins is shape alone is not measured.

**Verdict for fish (8 original dev games): no fish variant passes strictly-better on its own.**
- K: homestead +4, corridor −2.
- K4: homestead +4, corridor equal, but one-statement groups 0 → 4 and 0 → 1.
- K4 as clarified (10f): homestead +3, corridor equal, but one-statement groups 0 → 3 and
  0 → 1.
- The wins are at least partly the measure rewarding the one-`legal` shape (see above).

This trade-off goes to the user. Nothing is adopted.

## Times (measured)

- C3F + K3t consistency: 8 games in 24 min (homestead 574 s). Royal: 54 s.
- Homestead removal check: 530 s.
- Fish removal checks: corridor 4 s; homestead 1,017 s (after two runs stopped by a
  watchdog bug).
- Experiment 1: the first run was invalid (1,295 s); the rerun took 8,051 s with 1 worker.

## Finding for the paper (2026-12-15): frozen V2.2 has no Experiment 1 record on homestead

Frozen V2.2 (round 6, `lgref_v22` since 2026-12-07) was never run through Experiment 1 on
homestead. The only V2.2 record there is **iteration 1** (`runs/v22c_exp1_homestead_dev.json`).
Its rows are labelled `lgref_v22`, but `v22_results.STEM_METHODS` maps the stem `v22c` to the
development round of that time, and its pool is V2.0's. The same holds for the 5 frozen games
with targeted rules (`runs/v22c_exp1_dev.json`).

**Statements that report iteration 1's Experiment 1 as "V2.2".** Each is to be corrected in
its own change, not here:
1. `lgref-v23-declaration.md`, the C3F adoption record (2026-12-14): "Experiment 1 on
   homestead: closest interventions equal V2.2's on all 4 targeted rules". The V2.2 side is
   iteration 1.
2. This document, the K3t table above: the "V2.2" cell of the Experiment 1 row (drought 106,
   heating 60, raid 0, wolves 0) is iteration 1's. The same numbers appear under the correct
   label in `results-v23-alias-variants.md`, column "V2.2 (iteration 1)".
3. The Paper A draft (#564, `exports/paper-a/template.md`, the V2.3 section): "Experiment 1's
   closest interventions equal V2.2's on its 4 targeted rules". The V2.2 side is iteration 1.
4. `results-v22.md`, section 4, "The pool":
   - The table sits inside the iteration-1 report and is built from the `v22c` records
     (`v22_results.pool_records`).
   - Its **pool only** column also holds for frozen V2.2, because criterion M (pool-only
     candidates and contexts equal V2.0's) holds for every round, frozen V2.2 included (8 of 8
     games).
   - Its **pool + groups** column and "rules improved by the groups" are iteration 1's, and do
     not describe frozen V2.2. The section does not say so in its own heading.

**Not affected:** the test set's "pool-only candidates and contexts equal V2.0's on 15 of 15
test games" (frozen V2.2's own test run), and every displayed-group removal check, which were
run on frozen V2.2.

**Corrected (2026-12-16).** Statements 1 and 2 are corrected on this branch. Frozen V2.2's own
Experiment 1 records now exist on the 8 original dev games (`.agents/v23/out14/exp1_lgref_v22_<game>.json`,
breakthrough5 rerun after the memory watchdog stopped the first attempt). On homestead they give
exactly the numbers first quoted from iteration 1 (drought 106, heating 60, raid 0, wolves 0, in
both scopes), so both statements now hold with frozen V2.2 as their source. Statements 3 and 4
(the draft and `results-v22.md` section 4) are corrected by the coordinator.

**Remedy, queued (coordinator's decision, 2026-12-15):** fresh primary Experiment 1 records
for V0, V2.1 and frozen V2.2 on the 8 original dev games (`.agents/v23/run_exp1_versions.sh`),
after the second removal analysis.


## Note (2026-12-19, #615): margins quoted here are D(b) margins

Since 2026-12-19 the removal check's main measure is "touching" (protocol.md, Departures).
Every removal-check number in this document is D(b) and stays as written. Under D(b), many
rules are decided by removals that touch none of the rule, by whichever version owns the least
harmful group (#613). So a D(b) margin can overstate how well a grouping matches the rules. The
V2.3 final run's tables under touching are in `final-run-results.md`, section 0.
