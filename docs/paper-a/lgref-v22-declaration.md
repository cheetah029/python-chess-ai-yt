# LGREF V2.2: declaration before building (#499)

**Status (2026-12-05).** Every development criterion below held in the official run, and V2.2 was frozen (`lgref-v22-freeze.md`). Not yet run on the test set; V2.1 stays the representative until the user decides.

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
