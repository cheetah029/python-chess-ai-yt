# LGREF V2.2: declaration before building (#499)

**Status (2026-12-06).** **In development** on the development games (the user's decision): V2.2 keeps being developed, without new version numbers, until the user approves it. Iteration 1 (amendment 1) did not meet R1′ (0.9559 < 0.9564; `results-v22.md`); iteration 2 is amendment 2. Not frozen; no test-set or Royal Chess run. An early freeze (521bc85) is withdrawn as a pre-decision draft (`lgref-v22-withdrawn-draft-freeze.md`). V2.1 stays the representative until the user decides.

Written **before any V2.2 method code is committed and before the
official V2.2 run**, as `docs/strictly-better-method.md` asks: the
defect measured on the development set, the change, the development
evidence that chose it, the criteria that can refuse it, what decides
it on the test set, what counts as failure, and what it does not
licence. It follows the V2.1 declaration (`lgref-v21-declaration.md`)
and changes nothing in V2.0 or V2.1.

Numbering (`docs/lgref-versions.md`): V2.0 and V2.1 are frozen and were
each run once on the test set. A change after V2.1's test run is
**V2.2, run on both sets and reported beside V2.0 and V2.1, never in
their place**. V2.0's and V2.1's code paths, runs and published tables
are not changed; V2.2 is a new method (`lgref_v22`) and a new column.
V2.1 stays V2's representative in Paper A until the user decides.

## The goal (the user's)

LGREF's displayed rule groups should be analogous to the rules a
rulebook names: **each group holds ONE rule as far as possible.** Each
piece's (or unit's) movement is its own group, rather than all movement
in one. Related but distinct rules are kept apart: two different kinds
of capture; an action and a status it grants. Mixing is acceptable only
where it is a natural part of the rule.

The development criterion follows from it: **minimise the number of
distinct reference rules per displayed group (rule purity), weighted by
group size, without losing consistency (R1′) or Metrics 1-10.**

## Disclosure: where the motivation came from, and what was seen

**The motivation came from the user inspecting V2.1 on Royal Chess**, a
held-out game that is not one of Paper A's games: the user saw one
displayed group of 169 of Royal Chess's 597 statements mixing several
rules. Royal Chess stays **unseen** by this design. The author of this
declaration did not open Royal Chess's description, its rulebook, its
groupings or any code that plays it, and ran nothing on it. Its one
number above is the user's report, not a measurement made here.

**No test-set evidence is in this design.** The author did not read any
test-set result, test-set run, test-set rating or test-set reference
sheet, and ran nothing on a test game. Every number below is from the
development set: the 7 games frozen at the V1, V2.0 and V2.1 freezes
(`catalog.FROZEN_DEV`) and the large development game `homestead`
(303 statements, 46 reference rules; #491, `catalog.LARGE_DEV`).

**Purity is a subjective metric** by the protocol's division
(`protocol.md`, "Objective and subjective metrics"): it reads the
reference sheets, which are provisional and were written by Claude, the
same model family as the method's author. Homestead's sheet was written
before any grouping method was run on homestead, but this design was
then **chosen on it**, so the development purity is not evidence that the
design generalises. The objective criteria (consistency, Metrics 1-10)
and the test-set purity are the independent checks.

## Purity, defined

For one displayed grouping of one game: for every displayed group of
**two or more** statements, the number of distinct reference rules among
its statements (`annotation.reference(game).membership()`; a statement
in several rules adds each, an unassigned statement adds none); the
mean of those counts weighted by group size. One-statement groups do not
enter it, so purity alone rewards splitting; the completeness and
BCubed guards below stop that. Seed 0, as every displayed grouping in
Paper A. The reference sheet itself, read as a grouping, scores **4.11**
on homestead (one group per reference rule, overlapping) or 2.78 (each
statement in its first rule only), because 62 of homestead's statements
serve two or more rules. A method that agreed with the sheet exactly
would therefore score about 4.1, not 1.

## The defect, as a measurement on the development set

V2.1 (`lgref_v21_ra`) on homestead, seed 0: purity **14.07**; its
largest displayed group holds **91 of 303 statements spanning 34 of the
46 reference rules**. On the 7 frozen development games its purity is
0.68 to 2.17, mean **1.432**. Over seeds 0-4 homestead's purity is 13.7
to 14.8 (`runs/v22_grid_dev.json.gz`, `purity_seeds`).

Two causes, both measured on homestead at seed 0 (the first by the
coordinator's diagnosis before this work, the second here):

1. **C11 chains fragments across communities.** The 91-statement group
   is three consensus communities (23, 10 and 3 statements) fused by 55
   one-statement fragments that C11 joined: a fragment may join another
   fragment, and a chain of fragments links two communities (30 ties,
   0 bridges: the fusing is by chains, not by ties).
2. **The communities themselves are horizontal.** On homestead V1's
   statement graph groups statements by their head predicate (C7's
   same_head edges form cliques): all 23 `alters` statements, one per
   action, are one community (19 rules); the 15 `cost` facts are
   another (9 rules); 12 statements, 11 of them `legal` statements
   of different actions, another (12 rules). The consensus
   communities are complete graphs at t = 0.9 on every development
   game, so there is no chaining inside C5; the mixing is in the graph.

V2.0's display scores 5.61 on homestead, but leaves 66 of 303
statements in no group and shows 38 one-statement groups. V1 scores
13.83.

## The dev evidence that chose the design

A grid of rule-level designs, all general (no game-specific setting),
all keeping V2.0's candidates and ownership contexts, so Metrics 1-10
are V2.0's for every row. Each is built on V2.0's own consensus at every
description and seed, and scored by Experiment 4 (6 rewrites, 5 seeds,
the same computation as the experiments runner), seed-0 display counts,
purity and BCubed. Saved with its scripts in
`runs/v22_grid_dev.json.gz`. Its V2.0 and V2.1 rows reproduce the saved
runs (7 frozen: 0.9791, 0.9597), and its homestead V2.0 and V2.1 rows
reproduce the experiments runner on homestead (0.9674, 0.8762; V1:
0.9122, all in the same record).

The ideas tried:

- **(a) C11′, a completion that never fuses.** A fragment joins only
  groups of 2+, at its highest mean C7 edge weight; on a tie it becomes a
  member of each tied group instead of fusing them; fragments with
  weight 0 to every group of 2+ join only each other.
- **(b) (a) plus a split of each community**, along C9's name tokens or
  along C2's average-linkage hierarchy (cut where the next merge's mean
  weight would fall below 2.0 or 1.0).
- **(c) the setup group (C8) dissolved**, so each starting placement is
  a fragment that joins the group it belongs with (the reference
  sheets' placement convention). Reported, not adopted: see below.
- **(d) C12, rule keys** (added after (a)-(b) were measured, because
  neither touched cause 2). Each statement that is about exactly one
  action, read from the GDL keywords `legal` and `does`, is keyed by
  that action; with **subjects**, also by the one subject of that action
  it mentions (V1.6's discovered discriminator constants, #314). One
  group per key; the rest of each community stays whole. With "facts by
  subject", a statement about no action is also keyed when it mentions
  exactly one subject that belongs to exactly one action.

<!-- grid:begin -->
| design | consistency, 7 frozen | consistency, homestead | purity, homestead | purity, 7 frozen (mean) | largest group, homestead | one-statement groups (7 / homestead) | in no group (7 / homestead) | BCubed, 7 frozen | BCubed, homestead |
|---|---|---|---|---|---|---|---|---|---|
| V1 (V1.8) | 0.9564 | 0.9122 | 13.83 | 1.944 | 59 | 0 / 0 | 0 / 16 | 0.702 | 0.355 |
| V2.0: token split, no completion | 0.9791 | 0.9674 | 5.61 | 1.086 | 26 | 42 / 38 | 34 / 66 | 0.562 | 0.378 |
| V2.1: no split, C11 | 0.9597 | 0.8762 | 14.07 | 1.432 | 91 | 1 / 0 | 0 / 0 | 0.680 | 0.410 |
| (a) no split, C11′ (never fuses) | 0.9574 | 0.8983 | 9.01 | 1.589 | 32 | 7 / 14 | 0 / 0 | 0.659 | 0.394 |
| (b) token split, C11′ | 0.9667 | 0.9004 | 8.67 | 1.452 | 31 | 12 / 15 | 0 / 0 | 0.651 | 0.389 |
| (b) C2 cut at weight 2.0, C11′ | 0.9651 | 0.9176 | 8.94 | 1.437 | 31 | 9 / 17 | 0 / 0 | 0.644 | 0.379 |
| (b) C2 cut at weight 1.0, C11′ | 0.9571 | 0.9054 | 8.81 | 1.409 | 32 | 7 / 14 | 0 / 0 | 0.643 | 0.387 |
| (d) action keys, C11 | 0.9703 | 0.9410 | 5.00 | 1.350 | 32 | 1 / 0 | 0 / 0 | 0.695 | 0.555 |
| (d) action keys, C11′ | 0.9698 | 0.9420 | 4.99 | 1.350 | 32 | 1 / 0 | 0 / 0 | 0.695 | 0.543 |
| (d) action and subject keys, C11 | 0.9681 | 0.9408 | 4.46 | 1.350 | 26 | 1 / 0 | 0 / 0 | 0.685 | 0.544 |
| **(d) action and subject keys, C11′ (chosen)** | 0.9675 | 0.9417 | 4.39 | 1.355 | 26 | 1 / 0 | 0 / 0 | 0.682 | 0.535 |
| (d) keys + facts by subject, C11 | 0.9683 | 0.9437 | 3.47 | 1.431 | 26 | 1 / 0 | 0 / 0 | 0.674 | 0.596 |
| (d) keys + facts by subject, C11′ | 0.9659 | 0.9443 | 3.44 | 1.445 | 26 | 1 / 0 | 0 / 0 | 0.670 | 0.588 |
| (c) no split, C11′, no setup group | 0.9583 | 0.8909 | 9.47 | 1.499 | 42 | 1 / 14 | 0 / 0 | 0.710 | 0.420 |
| (c) action keys, C11′, no setup group | 0.9693 | 0.9369 | 4.83 | 1.297 | 36 | 1 / 0 | 0 / 0 | 0.769 | 0.557 |
| (c) action and subject keys, C11′, no setup group | 0.9667 | 0.9403 | 4.03 | 1.314 | 24 | 1 / 0 | 0 / 0 | 0.758 | 0.568 |
| (c) keys + facts, C11′, no setup group | 0.9660 | 0.9428 | 3.07 | 1.391 | 22 | 1 / 0 | 0 / 0 | 0.744 | 0.627 |
<!-- grid:end -->

What the grid shows:

- **Stopping the chains (a) is not enough.** It takes homestead from
  14.07 to 9.01, but the horizontal communities remain, and it is less
  consistent than V2.1 on the 7 frozen games (0.9574).
- **Splitting the communities by name or by C2 (b) does not reach the
  horizontal mixing.** An `alters` community is a clique of equal
  same_head edges and one name token, so neither splits it: homestead
  stays at 8.7 to 8.9.
- **The keys (d) reach it, and they are more consistent, not less.**
  Every (d) row is above V2.1 and V1 on consistency, on the 7 frozen
  games (0.966 to 0.970) and on homestead (0.941 to 0.944 against
  V1's 0.912 and V2.1's 0.876), and has the fewest fragments. A key is
  read from a statement's own content, and no rewrite moves a `does` or
  a `legal` head, so it is stable under the rewrites.
- **Action keys alone keep every unit of one action together**: on
  homestead the `build(B)` action is one group of 32 statements spanning
  12 rules (all eight buildings). The user's goal asks for each unit its
  own group, so the **subject** refinement is chosen: it splits that
  group by building, and homestead's largest non-setup group falls to 24.
- **Facts by subject** go further on homestead (3.44) but fail the
  7-game purity bar below (1.445 > 1.432) and lower BCubed on the 7
  (0.670), because a subject can be a number (Corridor's `step(1)`,
  Nim's `take(N)`) that many facts mention. Not chosen.
- **C11 against C11′** inside (d): almost the same numbers. C11′ is
  chosen because it cannot fuse two groups by a chain of fragments, the
  homestead defect, on any game; C11 can.

**The costs of the chosen design, stated now.** Purity is worse than
V2.1's on Corridor (1.53 against 1.32: `step(1)` and `step(2)` are
different subjects, so the movement rule is shown in two keyed groups)
and BCubed is lower on Nim (0.650 against 0.720: `take` is split by its
numeric subject) and Corridor (0.599 against 0.663). Its 7-game BCubed
(0.682) is above V2.1's (0.680) by only 0.002. Statements about no
action stay in their communities, so homestead still shows horizontal
groups of facts (the 15 `cost` facts, 9 rules; a 24-statement group of
the generic `build` statements and the `renown` facts, 10 rules). Its
homestead consistency (0.9417) is below V2.0's (0.9674).

### (c) the setup group: reported, not changed

Dissolving the setup group improves every (d) row on the 7 frozen games
(purity 1.314 against 1.355, BCubed 0.758 against 0.682) and homestead's
purity (4.03 against 4.39). It would follow the reference sheets'
placement convention ("a starting placement belongs to its rule"). But
C8 (one setup group of every `init` statement) is a convention of V2.0's
display that the user accepted, and the V2.1 declaration kept it on
purpose. **V2.2 keeps C8 unchanged.** Whether to dissolve it is the
user's decision, and would be a later version.

## The change: V2.2

V2.2 (`methods.lgref_v22`) is V2.0 with the rule level rebuilt; nothing
before the rule level changes:

1. **No C9.** As V2.1, no community is split by name token.
2. **C8 and C10 as V2.0.** One setup group of every `init` statement;
   shared members of communities listed apart.
3. **C12, the rule keys (new).** A statement is *about* an action when
   it is a `legal` statement for that action or reads it through `does`.
   A statement about exactly one action has the key (action, subject),
   where the subject is the one constant it mentions from that action's
   discovered subjects (V1.6, #314), or none. Setup statements are never
   keyed. Every key is one group; each consensus community keeps its
   statements that have no key. C12 compares action names and subject
   constants for equality only; it reads no predicate's name and no
   statement order.
4. **C11′, the completion that never fuses (new, replaces C11).**
   Fragments are the one-statement groups and every statement (outside
   the setup group) in no group. Each fragment joins, all at once, every
   group of 2+ at its highest mean C7 edge weight, if positive. **On a
   tie it becomes a member of each tied group** (listed apart as shared),
   so no two groups ever merge and no fragment joins a fragment while a
   group of 2+ is available. A fragment with weight 0 to every group of
   2+ (an orphan) joins the orphans at its highest positive weight (the
   connected components); an orphan with weight 0 to every orphan stays
   alone. The setup group is never a target.

No setting is open: the design has no threshold.

### What V2.2 guarantees, by construction (the certificate)

**CONFINED, as V2.1.** C12 and C11′ change only the rule level. The
candidates (C1-C3), their ownership contexts (C4), the C6 ranking and
budget and every intervention are V2.0's, so **Metrics 1-10 are
V2.0's**. The premise to discharge: V2.2's candidates and contexts equal
V2.0's on every game (a test compares fingerprints).

Invariants, checked on every development game and on hand-built cases
whose answer is known:

- **I1, nothing in no group.** Every statement is in at least one
  displayed group; a statement is in two or more only when it is a
  fragment tied between groups (and is then listed apart as shared).
- **I3, no fusing.** No displayed group contains two groups of 2+ of the
  keyed level (C12); each of them is inside exactly one displayed group.
- **I4, no fragment chains while a group is available.** A fragment
  joins another fragment only when both have weight 0 to every group of
  2+.
- **Order independence.** The keys, the keyed level and C11′ depend on
  no order of statements, groups or ties.

## The criteria, declared before the official dev run

The official dev run is made after this declaration is committed, with
the committed `lgref_v22`: the experiments runner for consistency
(`python -m lgref.bench.experiments invariance --split dev --methods
lgref_v22 --seeds 5`, saved as `runs/v22_exp4_dev.json`) and a snapshot
of the rule level, counts, purity, BCubed and the candidate check on the
8 dev games (`runs/v22_rule_level_dev.json`), both read by
`lgref/bench/v22_results.py`.

**On the development set; any failure refuses V2.2 before any test
run:**

- **P1, purity on homestead: at most X = 5.0** size-weighted reference
  rules per group (seed 0). Why 5.0: the reference sheet itself scores
  4.11, so a bar near 4 would demand agreement with the sheet; V2.0's
  5.61 is the lowest a frozen V2 build reached, and only by leaving 66
  statements ungrouped; the grid shows that designs which group every
  statement reach 4.4 to 5.0. 5.0 is below V2.0's display and about a
  third of V2.1's 14.07. The diagnosed number of the chosen design is
  **4.39** (4.38 to 4.39 over seeds 0-4).
- **P2, purity on the 7 frozen dev games: mean no higher than V2.1's
  1.432.** Diagnosed: **1.355**.
- **R1′, consistency (objective, Metric 11): the mean over the 7 frozen
  dev games at least V1's 0.9564** (`runs/exp4_dev.json`). Diagnosed:
  **0.9675** (V2.1: 0.9597). Homestead's consistency is reported beside
  it, with V1's 0.9122 and V2.1's 0.8762; it is not a criterion.
- **M, Metrics 1-10: the candidates and contexts equal V2.0's on all 8
  dev games.**
- **C, completeness:** I1, I3 and I4 hold on all 8 dev games, and the
  one-statement groups are no more than V2.1's (1 on the 7 frozen games,
  0 on homestead). Diagnosed: 1 and 0.
- **B, no purity bought by splitting:** BCubed F1 against the sheets
  (Metric 12, subjective) no lower than V2.1's, as the mean over the 7
  frozen games (0.680, `runs/v21r_exp2_dev.json`) and on homestead
  (0.410). Diagnosed: 0.682 and 0.535. This guard is needed because
  purity ignores one-statement groups and does not penalise splitting
  one rule into several groups.

**What counts as failure.** Any criterion above fails: V2.2 is **not
frozen**, the refusal is recorded in `docs/paper-a/results-v22.md`, and
the question goes back to the user. Nothing is retuned on the spot.

## What decides V2.2 on the test set (declared now)

Run once, after the freeze, by the caller, on the 15 test games, with
the runners and seeds of V2.1's test runs:

- **Objective claim.** (a) V2.2's candidates and contexts equal V2.0's on
  every test game (so Metrics 1-10 are V2.0's), and (b) the test set's
  mean rule-level consistency is at least **V1's 0.9401**
  (`runs/exp4_test.json`). If either fails, it is reported as failed and
  V2.2 is not adopted over V2.1.
- **Purity on the test set** (subjective: the sheets are the author's),
  reported beside V2.1's, per game and as the mean, with the largest
  group and the counts. It decides nothing by itself.
- Reported beside them: BCubed (Metric 12) and V0 re-drawn to V2.2's
  shapes (`random_matched_v22`, 30 draws) on Metrics 11 and 12.
- **Afterwards, outside Paper A, one held-out check on Royal Chess:** one
  run of V2.2, reporting its displayed group sizes beside V2.1's (whose
  largest group the user saw at 169 of 597). Royal Chess is not a Paper
  A game; this run cannot change V2.2.

A change after the test run would be V2.3, run on both sets and reported
beside V2.2.

## What this does not licence

- It does not change any V2.0 or V2.1 number, table, run or verdict, and
  does not make V2.2 the representative: that is the user's decision.
- It does not change C5, C7, C8 or the candidates. The setup group is
  kept although the grid shows dissolving it would score better (above).
- It does not show the displayed groups are the game's true rules:
  purity and BCubed read sheets written by Claude, and this design was
  chosen on the development sheets.
- Statements about no action keep their community; V2.2 does not claim
  to separate horizontal groups of facts (homestead's `cost` facts).
- A subject is whatever constant the description puts in an action's
  discriminator slot. When that constant is a parameter (a number of
  steps, a count), V2.2 splits the action by it, as on Corridor and Nim.

---

## Amendment 1 (2026-12-05): pre-test corrections, declared before their code

Written **after the early freeze (521bc85), now withdrawn, and before
any V2.2 run on a test game or on Royal Chess**, and committed **before
any code of these decisions**. It folds in the decisions the user made
after that freeze, relayed by the coordinator.

**The early freeze is withdrawn.** At the user's decision, V2.2 is
frozen **once**, only after all of the user's decisions are built in, a
design that was not final is not "frozen then amended". 521bc85 and its
document (now `lgref-v22-withdrawn-draft-freeze.md`, marked withdrawn,
history not rewritten) are a **pre-decision draft**. Its runs
(`runs/v22_exp4_dev.json`, `runs/v22_rule_level_dev.json`) and its
method (kept as `lgref_v22_f1`) stay on record. `lgref_v22` becomes the
method with every decision built in. **It is not frozen** until (1)
every criterion below holds on the development set, and (2) the
coordinator relays the user's confirmation that the decisions are final.
No test-set or Royal Chess run happens before that.

### Disclosure for this amendment

Two of the items below (patterns A and B, item 6) were **hypothesised
from the coordinator's inspection of V2.1 on Royal Chess**, at the
user's direction. The author of this amendment did not open anything
about Royal Chess; every choice and threshold here is set on the
development games only. Royal Chess's later run will therefore be
labelled **"held out from tuning, but inspected before design"**.

The new scoring (item 5) uses the blind full-coverage references of
#505 (PR #506, merged into this branch at a1526c8 before this
amendment): `lgref/bench/variants_full/<game>.yaml`, loaded by
`probes.load_full_variants`. The author did not read or change those
files; only their loader and their rule names are used. The official
development numbers will be taken after #506 is merged into main.

### The decisions, one by one

| # | decision | status |
|---|---|---|
| 1 | no overlap in membership | folded in now |
| 2 | an "also used by" note, display only | folded in now |
| 3 | the displayed groups as extra ablation candidates | folded in now |
| 4 | the framing, and the order of criteria and reporting | folded in now |
| 5 | the displayed-group removal measure, scored against the full references, with a dev criterion | folded in now |
| 6 | patterns A and B: dev shows both; A is fixed by C13 (below); B is measured, and no general fix tried reduced it, so B is not fixed | folded in now (A); measured, not fixed (B) |

**1. No overlap.** C11′ as first frozen made a fragment tied between
groups of 2+ a shared member of each. Corrected: it joins **one** of
them, the one whose **tie hash** is smallest: SHA-256 of the fragment's
text followed by the sorted texts of the group's statements (the infix
text of each statement, as the description states it). The rule reads
content only, never a position or an id, so it does not depend on the
order of statements, groups or ties (tested on hand-built and random
cases). Every statement is then in **exactly one** displayed group; C10
is unchanged (community shared members are listed apart, as before).

**2. The "also used by" note (display only).** Beside a statement in
its group, the other displayed groups that **directly** depend on it:
a group depends on statement s when one of its statements calls the
predicate s defines (s a derived statement or a fact: V1's `predicate`
edge), or when s is shared infrastructure that V1's overlap step would
have duplicated (s is a shared member of a consensus community, and the
group holds part of that community's core). Direct dependents only,
from the description's dependency structure; no name is read. It
changes no membership, candidate, intervention or metric: a test checks
that the groups, candidates, contexts and every intervention text are
identical with and without it, so Metrics 1-12 are identical. It is
shown by `show_groups` (the line "(also used by G03, G07)"), and the
development games' V2.2 groupings are written to
`docs/paper-a/groupings-v22/<game>.md` (the test games are not rendered:
that would be a test-set run).

**3. The ablation pool.** The pool is V2.0's candidates (C1-C4) and
their ownership contexts, **plus one candidate per displayed group**
(the setup group excepted), split by ownership against the rule level
(every displayed group a unit) or deleted whole: the existing machinery
(`interventions.build_candidates`). A displayed-group candidate whose
build fails is recorded as an empty intervention that names the error,
which is invalid and never a closest ablation, and the run goes on; a
test injects a failure and checks nothing raises. An evaluation that
raises in the displayed-group measure is recorded as invalid ("build
failed: ..."), also tested.

*Ties with an existing candidate.* The closest-ablation choice keeps its
rule (`report.closest_ablation`: smallest exactness, then collateral,
then group order). The displayed-group candidates come after the whole
pool, so a displayed group that ties an existing candidate loses the
tie, and one whose intervention is identical to an existing one is not
made again (the existing one stands for both).

*Reported both ways.* Metrics 1-10 **pool only** (the candidates before
the displayed groups: V2.0's, like for like with V2.0 and V2.1) and
**pool plus groups** (what the displayed groups ADD to ablation). Pool
plus groups differs from V2.0 by construction; the criterion
"candidates and contexts equal V2.0's" applies to the pool-only part.

**4. Framing (exact wording, used in every V2.2 document from here).**
- *Evidence of rule-grouping effectiveness* = (a) the removals of the
  displayed groups only, plus (b) supporting evidence: consistency
  (Metric 11), the reference-sheet match (Metric 12) and the human
  check.
- *Pool-only Metrics 1-10* = the baseline: ablation capability, like
  for like with V2.0 and V2.1.
- *Pool plus groups* = what the groups ADD to ablation.
- Neither pool result is presented as a measure of grouping
  effectiveness.
- Order of the criteria and of all reporting: displayed-group removals
  first; then Metric 11, Metric 12 and the human check; then the pool
  metrics.
- *Limitation:* before this addition, the displayed grouping was judged
  only by its stability (Metric 11) and by references Claude made
  (Metric 12, and the blind ratings).

**5. The displayed-group removal measure** (`lgref/bench/v22_display.py`).
Each displayed group (the setup group excepted) is removed by ownership
against the rule level and by deletion. Each removal is scored against
every full reference removal of the game on the full references' own
state set (the probes of every full variant, plus every reachable state
up to 10,000, else 200 random games of the game and 50 of each full
variant): validity, exactness (Metric 1, and Metrics 2-4 by kind),
collateral and breakage (Metric 6), fragility (Metric 7), shortfall
(Metric 8), and play-outs (Metric 9, 20 games of at most 60 plies,
`traces.play_out`, at each rule's closest removal; no-effect readings
are not played). Rule by rule, a method's **closest displayed-group
removal** is the valid, non-empty, changing one with the smallest
exactness against ANY admissible reading of the rule (its coverage
variant, its predeclared alternatives, or its no-effect variant), ties
broken by collateral, then group order. A rule with no valid removal is
worse than any value; two missing values tie.

**6. Patterns A and B, measured on the development games against the
reference sheets** (seed 0, `runs/v22_amendment_dev.json.gz` with its
scripts). Definitions, applied to the displayed groups (the setup group
excepted):

- *Pattern A* (a derived predicate placed with the relations it is
  built from, rather than with the rule that consumes it): a derived
  statement d with at least one reference rule, whose displayed group
  holds a statement defining a predicate d calls, shares no reference
  rule with any other member of that group, and shares a reference rule
  with some statement that calls d.
- *Pattern B* (an odd single-statement attachment): a statement with at
  least one reference rule, added to a group of 2+ by the completion or
  by C13 (not in that group's part of the keyed level), that shares no
  reference rule with that part.

Counted as distinct statements over the 8 dev games:

| design | pattern A | pattern B | purity, homestead | purity, 7 frozen | BCubed, 7 frozen | BCubed, homestead |
|---|---|---|---|---|---|---|
| V2.1 | 6 | 25 | 14.07 | 1.432 | 0.680 | 0.410 |
| withdrawn draft (C12, C11′ with overlap) | 5 | 15 | 4.39 | 1.355 | 0.682 | 0.535 |
| C12, C11′ with no overlap | 5 | 15 | 4.36 | 1.340 | 0.683 | 0.542 |
| + C13, callers in one group (statements in groups only) | 4 | 18 | 3.83 | 1.431 | 0.690 | 0.611 |
| + C13, keyed callers first (in groups only) | 4 | 16 | 3.81 | 1.418 | 0.696 | 0.610 |
| **+ C13, keyed callers first, fragments too (chosen)** | **2** | **16** | **3.97** | **1.399** | **0.697** | **0.604** |
| + the same, facts too | 1 | 18 | 4.08 | 1.447 | 0.697 | 0.615 |

**Dev shows both patterns.** A: Breakthrough's `straight`, `diagonal`
and `capture` (step helpers placed with the board relations, not with
the moves that use them) and homestead's `cut` and `short`. B: mostly
homestead's `once(B)` facts attached to the generic `build` group, and
`gain` / `has` helpers.

**C13, consumer placement (new, fixes A).** Before C11′, on the keyed
level: a statement with no key, outside the setup group, that defines a
derived predicate moves to the group of its direct callers (the
statements whose body calls its predicate) when, among the groups of 2+,
those callers lie in exactly one; when they lie in several but its
KEYED callers lie in exactly one, it moves there. Every move is decided
on the keyed level as given, at once (one pass, no order). A group left
with one statement becomes a fragment for C11′. It reads the call
structure and C12's keys only. Of its 58 moves on the dev games, 46
put the statement with a group sharing one of its reference rules, 10
move statements the sheets give no rule, and 2 go to a group sharing
none of their rules. It halves pattern
A (5 to 2) and costs one pattern B instance (15 to 16).

**B is not fixed.** No general change tried reduces it: consumer
placement moves the `once(B)` facts nowhere (their caller is the
generic `built` statement), and keying facts by subject (the first
grid's "facts by subject") fails the 7-game purity bar. A blind fix
would fit the sheets; B is reported, with a bar only against V2.1.

The consistency of C13 is not yet measured (the grid run is queued);
R1′ below decides it.

### The criteria of V2.2 with every decision built in (declared now; any failure refuses)

On the 8 development games, in the declared order:

- **D, displayed-group removals (first; not yet diagnosed).** Ownership procedure, Metric 1
  at the closest displayed-group removal of each covered rule of the 8
  dev games: V2.2 against V2.1, **no more losses than wins**.
  Reported beside it, deciding nothing: the same for Metrics 2-4, 6-8
  and for deletion; rules with an exact closest removal; the validity of
  the removals; play-outs.
- **R1′ (Metric 11):** consistency on the 7 frozen dev games at least
  V1's 0.9564.
- **P1, P2, B (Metric 12 and purity, subjective):** homestead purity at
  most 5.0; 7-frozen mean purity at most V2.1's 1.432; BCubed no lower
  than V2.1's (7-frozen mean 0.680, homestead 0.410). As first declared.
  Diagnosed: 3.97, 1.399, 0.697 and 0.604.
- **M (pool):** the pool-only candidates and contexts equal V2.0's on
  all 8 dev games.
- **C:** every statement in exactly one displayed group; no two groups
  of 2+ of the level C11′ receives (after C13) fused; one-statement
  groups no more than V2.1's.
- **A/B (patterns, subjective):** pattern A on the 8 dev games fewer
  than without C13 (the same design with C13 off; diagnosed 2 against
  5); pattern B no more than V2.1's (diagnosed 16 against 25).
- The human check is the user's, after the refreeze; it is not run here.

Pool metrics (Metrics 1-10 both ways, on the dev games with targeted
reference variants) are reported, not criteria.

**What counts as failure.** Any criterion above fails: V2.2 is not
frozen; the result is reported to the coordinator and goes back to the
user. Nothing is retuned on the spot. All pass: the decision-by-decision
table and the development results go to the coordinator, and V2.2 is
frozen (one freeze document) only after the explicit go.

What decides V2.2 on the test set is as declared above, with the
displayed-group removals added first: the same comparison D against
V2.1 on the test games, reported first; then consistency (at least V1's
0.9401), purity and BCubed beside V2.1's; then the pool metrics both
ways, the pool-only candidates equal to V2.0's on every test game.


---

## Amendment 2 (2026-12-06): development iteration 2, a tie rule that reads no text

**Process, the user's decision (2026-12-06).** V2.2 was never frozen and
never ran on test data, so it keeps being developed **as V2.2** on the
development games until the user approves it; dev iterations get no new
version number. Each iteration gets a short dated amendment here before
its code, and its dev results are committed. The criteria stay as
declared: they are the design targets on dev. Paper A will report these
iterations. Iteration 1 (amendment 1, d447c59) did not meet R1′ (0.9559
< 0.9564; `results-v22.md`). No freeze, test-set run or Royal Chess run
before the user approves V2.2 and the coordinator gives an explicit go.

**Disclosure.** This change was designed **after** iteration 1's
development results, from its Nim diagnosis
(`runs/v22c_nim_diagnosis_dev.json`): under `permute` only the content-hash
tie rule together with C13 lost consistency (1.000 to 0.770), because
`permute` rotates helper arguments and so changes the text the hash reads.

**The change (C11′'s tie rule only).** A fragment tied between groups of
2+ still joins exactly one of them, but the key it hashes reads **no
text**: each statement's **structural signature**: its head kind and
form, the number of body literals and of negated ones, the counts of
predicates called, fluents read and written, actions read and subjects,
and the shape of its head and of each body literal with every name
dropped, variables anonymised and arguments sorted. So the key is the
same under renaming (`scramble`), statement order (`reorder`) and
argument order (`permute`) by construction. Of the tied groups, the
fragment joins the one whose SHA-256 of (its signature, the sorted
signatures of the group) is smallest; if two or more tied groups share
that smallest value (structurally identical candidates), it joins none
and stays a group of its own. Nothing else changes: C12, C13, the pool,
the note, and every criterion.

**The dev diagnosis that motivates it** (seed 0, the Experiment 4
computation, 6 rewrites; `runs/v22_iteration2_diagnosis_dev.json.gz`,
with its scripts):

| game | content hash (iteration 1) | name-free key (iteration 2) |
|---|---|---|
| tictactoe | 0.9760 | 0.9718 |
| nim | 0.8660 | 0.9117 |
| corridor | 0.9766 | 0.9766 |
| breakthrough5 | 0.9657 | 0.9657 |
| othello4 | 0.9161 | 0.9161 |
| dropthree | 0.9955 | 0.9955 |
| montyhall | 0.9957 | 0.9957 |
| **mean** | **0.9560** | **0.9619** |

Nim under `permute`: 0.770 to 1.000; 5 ties on Nim at seed 0, none left
alone. The 7-game mean at seed 0 rises from 0.9559 to 0.9619. The
official check is the declared one (5 seeds).

**Order of the iteration's runs (cost).** R1′ on the 7 frozen games
first; then D on the 7 frozen games; the homestead D run (6-8 hours) only
if those look acceptable, and only after telling the coordinator.

---

## Amendment 3 (2026-12-06): D compared on both-valid rules; round 3, a secondary tie key

Both changes were **decided by the user after seeing the development
results** of iterations 1 and 2 (`results-v22.md`), and are declared here
before their code.

**1. Criterion D becomes D(b).** Why: D as first declared was mostly
measuring how often a whole displayed group can be removed and leave a
playable game, not how well a group matches a rule. Removing a whole
displayed group usually gives an invalid game: 13 of 54 of V2.2's and
15 of 55 of V2.1's removals (ownership, 7 frozen games) were valid, and
a rule's closest removal must be valid, so on a game where a method has
0 or 1 valid removals one group decided every rule (tic-tac-toe: V2.2
had none valid and lost all 4 rules without any exactness compared).

D(b): V2.2 against V2.1 is compared **only on the covered rules where
both methods have a valid closest displayed-group removal** (displayed
groups only, as before), Metric 1 at the closest removal, ownership;
it holds when V2.2 has no more losses than wins there. Reported beside
it, each as its own number: each method's **validity rate** (valid
removals / displayed groups, the setup group excepted) per game and in
total, and the **count of both-valid rules per game**, so a thin
comparison is visible. The same D(b) is applied to every version (V1,
V2.0, V2.1, V2.2) wherever displayed-group removals are reported, and
iterations 1 and 2 are recomputed under it from their saved runs.

**2. Round 3: an order-free secondary tie key for C11′.** Iteration 2
left a fragment alone when two tied groups were structurally identical
(homestead's `purse`), which broke criterion C. Round 3: among the
groups of 2+ tied at the highest mean C7 edge weight, the fragment joins
the one with the **largest total C7 edge weight** to it; then the
**largest group**; then the smallest structural hash (amendment 2);
only if all three tie does it stay alone. Total weight and group size
read no text and no order, so the rule stays invariant under renaming,
reordering and argument permutation; tests check that, and that
homestead has no one-statement group.

Round 3 runs R1′, D(b), purity, BCubed, the patterns and C (homestead
through the snapshot) on the development games; homestead's D only after
the coordinator agrees. The other criteria are unchanged.

---

## Amendment 4 (2026-12-06): round 4, two alternatives for C

Declared before any code; decided after round 3's development results
(C still failed on homestead: `purse`, tied between the structurally
identical (buy, woodcutter) and (buy, dog) groups, stayed alone, and no
name-free, order-free key can separate two groups that differ only in
names). **Both alternatives are built behind one switch; the user picks
one after seeing their development results, and the paper reports
both.** The criteria are unchanged.

A helper's **action** is read from C12's keys: for a statement with no
key, the actions of its KEYED direct callers (statements whose body
calls its predicate). Its **majority action** is the action that a
strict majority of those keyed callers are about, if there is one.

- **(i) majority, for every helper.** In C13, after its existing rules,
  every unkeyed derived statement outside the setup group whose callers
  lie in two or more groups, and that has a majority action with a
  subject-free key group (action, None) of 2+ statements, moves to that
  group. `purse` has keyed callers (buy, stone), (buy, sheep), (buy,
  woodcutter), (buy, dog) and (festival, None): buy is the majority (4
  of 5), so it joins the generic buy group (`alters#111`, `has#112`).
- **(iii) majority, only for fragments the tie keys leave alone.** The
  same rule, applied only to a fragment that C11′'s tie keys (amendment
  3) could not place; every other statement is placed as in round 3.

Both read only C12's keys and the call structure, so they are invariant
to renaming, statement order and argument order; tests check that, and
that homestead has no one-statement group under each. Each is run on the
development games with every criterion, side by side, with the list of
displayed groups that change against round 3 on each game. The D(b)
diagnosis of round 3 (`runs/v22i3_db_diagnosis_dev.txt`) is reported
with them.

---

## Amendment 5 (2026-12-06): "neither matches" in D(b)

Decided by the user **after the development diagnosis of round 3**
(`runs/v22i3_db_diagnosis_dev.txt`): 8 of V2.2's 13 D(b) losses were on
breakthrough5 and drop-three rules whose own groups cannot be removed
validly by either method, so both methods' closest valid removals were
unrelated helper groups more than 20,000 atoms from the reference. Such
a rule says nothing about either grouping. Declared before its code.

**The rule.** For a both-valid rule, if NEITHER method's closest valid
displayed-group removal has a smaller Metric 1 than the random-grouping
control's closest valid displayed-group removal (same procedure, same
rule, same readings), the rule scores as a **tie, "neither matches"**.
When the control has no valid removal for the rule, the comparison is as
before. The count of "neither matches" rules is reported per game.

**The control** is V0, `random_matched`: V1's grouping at seed 0 under
its seeded permutation (seed 0), the Paper A null; its displayed groups
are removed by the same procedure and scored by the same measure. One
version-independent control is used for every comparison, so the rule
applies the same way to every version (V1, V2.0, V2.1, V2.2) and to item
8. (One draw, not the 30-draw mean, because each draw costs a full
displayed-group run; this is stated wherever the rule is reported.)

Rounds 1-4 are recomputed under it from their saved runs, on the 7
frozen games and on all 8 (homestead) where homestead was measured. The
round-4 homestead D is run for both (i) and (iii) with the documented
reuse: homestead's references are computed once and cached, and only
removals new since iteration 1 are evaluated (the evaluator is unchanged
since d0cd9d8; iteration 1's 108 evaluated rows are seeded into the row
cache by their texts, recomputed from iteration 1's groupings).

---

## Note (2026-12-06): the user's choices after round 4

- **Amendment 4: the user picked (iii)**, the majority-action rule only
  for fragments C11′'s tie keys leave alone. It is V2.2's setting from
  here (`lgref_v22`). Alternative (i)'s results stay in the record as the
  measured alternative (`lgref_v22_maj_all`, runs `v22r4i_*`), and the
  paper reports both. Round 3 stays available as `lgref_v22_r3`.
- **Amendment 5's details are confirmed:** one V0 control draw at seed 0,
  the same for every version; a removal that only equals the control does
  not beat it. Because one draw can be unrepresentative, a sensitivity
  check is reported (not a criterion): on the 7 small dev games, D(b) is
  rescored with control draws 1-4 (permutation seeds 1-4 of V1's seed-0
  grouping, as Paper A's draws are defined), and any change of verdict
  or of the win / tie / loss counts is reported.
- Design changes 1 and 2 (scratch grid only) are not declared; the user
  decides.

---

## Note (2026-12-06): Royal Chess was inspected before approval

At the user's explicit request, the coordinator ran V2.2 (`lgref_v22` at
ea0dd43, the round-4 design with (iii)) on Royal Chess, after that design
was finished, so the user could judge it before approving. The user saw
57 groups, the largest 41 (V2.1's largest: 169), grouping in 20.8 s, and
an alignment with the rulebook's rough categories of 81% (V2.1 71%, V1
53%, random 21%). The author of this declaration did not open the Royal
Chess output. The user's approval rests on those Royal Chess groups and
on the V2.2-against-V2.1 comparison. **Later reports label Royal Chess
"inspected before approval (and patterns A/B hypothesised from V2.1 on
it), held out from tuning".**

---

## Amendment 6 (2026-12-06): round 5, three general changes

**Disclosure: these changes were motivated by the user's inspection of
Royal Chess groupings** (note above). They are general, read only the
GDL structure, and **nothing in them is tunable**: no threshold, no
setting. Declared before any code. The criteria are unchanged.

**Change 1, same rule for different actions (C14).** Two statements are
**the same rule** when they are identical after (a) every action term
inside `does(R, A)` is replaced by one placeholder, the whole term A,
whatever its arity and arguments, so differing arities and argument
positions do not matter, and (b) variables are renamed canonically by
first occurrence in the statement as written. Only statements that read
an action through `does` are compared. Every class of two or more such
statements is a **family**, and a family **becomes its own group**: its
statements leave their C12 key groups and community parts and form one
unit on the keyed level, before C13 and C11′. Why its own group rather
than "the group of the fact it updates": the group of a fact is not
defined before placement (a fact's statements are spread over action
groups and communities), and choosing one would depend on the order of
placement; a family as its own unit needs no choice. Dev families (seed
independent): corridor 2, breakthrough5 1, homestead 10, the other four
games 0.

**Change 2, one definition stays whole.** All statements with the same
head predicate, except `legal`, `next`, `init`, `goal` and `terminal`
statements (which stay grouped by action or fact as now), always end in
one displayed group. As the last step, a definition split across groups
moves whole to the group holding the most of its statements; on a tie,
the existing tie rules decide, applied to the definition as a whole: the
largest total C7 weight from the definition's statements, then the
largest group, then the smallest structural hash; if all tie, the
definition becomes its own group. Moves are decided on the groups as
given, at once.

**Change 3, exclusion mentions don't count.** A constant that appears in
a statement only inside `distinct(...)` or inside a negated literal does
not make the statement about that constant: C12's subject of a statement
is read only from its positive, non-`distinct` literals (and its head).

Tests for each: invariance under renaming, reordering and argument
permutation; a small hand-built description with a known answer; and a
mutation check (with the change switched off, its test fails).

The round is run on the 7 small dev games (consistency, purity, BCubed,
patterns A/B, one-statement groups, pool equality, the displayed-group
removal check with "neither matches", both procedures, validity rates,
and the groups that change on each game); homestead's removal check
after the round-4 homestead run ends, with the cache.

**Amendment 6, addition (2026-12-06, before its code): fact headings,
display only.** When two or more displayed groups update the same fact,
that is, contain statements with the same head predicate among their
`next(...)` statements or their derived statements that read an action
through `does`, the display lists those groups together under one
heading named after the fact, for example "has (6 cases)". Like the
"also used by" note, it changes no group, intervention, ablation pool,
removal check or metric (tested: every grouping and intervention is
identical with and without it). The number of headings per dev game,
and of groups under each, is reported; no "merge near-identical groups"
step is built.

---

## Amendment 7 (2026-12-06): round 5b, change 2 only for pure helpers

Declared before its code. Found because round 5's change 2 merged all 23
`alters` statements on homestead (one per action) into one group
(homestead purity 6.27, `results-v22.md`): the user meant "one
definition stays whole" for pure helper definitions (for example a step
relation whose clauses are different directions), not for helpers
written once per action, which are action-linked bookkeeping like
`next` and `legal`.

**The fix.** Change 2 applies only to head predicates that are not
**action-linked**. A predicate is action-linked when any of its clauses
reads an action through `does` directly, or calls a predicate all of
whose clauses are action-linked (computed to a fixpoint, so an
action-only helper body counts). Action-linked predicates keep the
action and fact rules, including change 1's families. Nothing else
changes; nothing is tunable. Round 5b also checks whether this removes
round 5's conflict with amendment 1's no-fusing invariant (I3/I4); any
pure-helper case that still conflicts is reported, not resolved.

---

## Amendment 8 (2026-12-06): the user's decisions after round 5b; round 6

Declared before any round-6 code. **Decisions, direct from the user:**

- **V2.2 goes forward with round 5b** (amendment 6 with amendment 7's
  restriction): `lgref_v22_r5b` is V2.2's design from here.
- **The othello4 conflict is decided:** for plain helper definitions
  (predicates that are not action-linked, amendment 7) "one definition
  stays whole" (change 2) **wins over** amendment 1's no-fusing
  safeguard (I3/I4). I3/I4 are checked for every other statement; a
  plain helper definition moved whole is not counted as a fusion.

**Round 6 (still V2.2, no new number), motivated by the user's
inspection of Royal Chess groupings under round 5b** (disclosed): two
problems the user saw there are investigated, (a) a plain helper
definition kept whole but placed with a rule that does not use it most,
and (b) one attack-map group mixing every piece's rules. Any fix must be
**general** (read from the rule shapes, never from Royal Chess's names),
is declared in a further dated amendment before its code, and is adopted
only if it makes none of the 8 dev games worse (consistency, purity, no
one-statement groups, no merging of two different rules); a fix that
cannot meet that is reported, not forced. Each candidate is also run on
Royal Chess (alignment with the inspection page's rough categories,
one-category groups, largest group, one-statement groups), reported
beside round 5b's.

---

## Amendment 9 (2026-12-06): round 6, three rules (before code)

**Motivated by the user's inspection of Royal Chess groupings under
round 5b** (disclosed); prototyped on Royal Chess and the dev games in
scratch before this declaration (`amend/royal6.py`), so the rules below
were chosen with that evidence. Each reads only rule shapes; nothing is
tunable.

**(b) A helper defined per subject is split by subject.** A plain helper
definition (change 2's unit: not action-linked, not legal / next / init
/ goal / terminal) whose **every** clause names exactly one discovered
action subject (C12's subjects) among the constants of its **head**,
with at least two different subjects across its clauses, is split by
that subject. Each part is keyed to (action, subject) when the subject
is a subject of exactly one action, so it joins that action-subject's
group; otherwise the part is a unit of its own. Change 2 then keeps each
part whole instead of the whole predicate. (The "every clause" condition
keeps out definitions where a subject constant appears only by chance,
such as numbers in an arithmetic table.)

**(a) A whole helper definition goes with the rule that uses it most.**
In change 2, a plain helper definition (or part) that already sits in a
group holding at least one of its keyed direct callers moves whole to
the group holding the most **distinct (action, subject) keys** among its
keyed direct callers; ties go to the group already holding most of the
definition, then the largest total C7 weight, then the larger group, then
the smallest structural hash; if all tie it becomes a group of its own.
Definitions with no keyed caller in their own group follow change 2 as
before.

**(a′) A plain helper left alone follows its users.** After change 2, a
plain helper statement left as a one-statement group joins the group
holding most of its direct callers (ties: the larger group; otherwise it
stays). All decided at once.

**Prototype evidence (seed 0).** Royal Chess (inspection page): round
5b 86.9% alignment, 49 of 75 one-category groups, largest 41, no
one-statement group; with (b) alone 88.6%, 51 of 76, largest 41, **1**
one-statement group; with (a), (a′) and (b) **88.1%, 50 of 75, largest
41, none**. Dev games: only homestead's groups change (9 groups; purity
4.41 to 3.86, BCubed 0.492 to 0.495, no one-statement group); the other
7 games are unchanged at seed 0. (a) alone over every definition, not
only those already with a user, was tried and rejected (Royal Chess
72%, largest 92; dev purity worse on corridor, breakthrough5,
drop-three).

Round 6 is checked like every round (consistency, purity, BCubed,
patterns, one-statement groups, pool equality, the removal check with
"neither matches"), and homestead's removal check through memguard.

---

## Amendment 10 (2026-12-07): round 7, one narrow try at helper placement

Declared before its code, at the user's request ("run that try"),
motivated by the user's inspection of Royal Chess (disclosed): under
round 6 a plain helper definition can sit with none of the rules that
use it (on Royal Chess, `king_step` sits with board-geometry facts).
Still V2.2 (`lgref_v22_r7`, built on round 6); nothing is tunable.

**The rule.** After round 6's placement of whole definitions and before
round 6's stray rule, every plain helper definition (change 2's unit,
including round 6's per-subject parts) whose groups hold **none** of its
direct users (statements whose body calls it) is considered. Its users
are counted per group by **distinct (action, subject) keys** of its
keyed users, as in round 6. It moves whole to the group with the most,
**only if that group has strictly more than every other group**, and the
move is **refused if it would leave a one-statement group** behind. All
decisions are made on the groups as given, at once.

**Gates (all must hold, else round 7 is dropped and round 6 stays the
freeze candidate):** Royal Chess alignment on the inspection page better
than round 6's 88.1% (and not fewer one-category groups, not a larger
largest group, no one-statement group); and no dev game worse:
consistency, purity, reference-sheet match, one-statement groups, the
no-fusing safeguard, and the 7 small games' removal results unchanged or
better. Homestead's removal check is run only if homestead's groups
change and everything else holds.
