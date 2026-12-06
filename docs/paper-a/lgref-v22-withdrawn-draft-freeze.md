# LGREF V2.2: a WITHDRAWN pre-decision draft freeze

**WITHDRAWN (2026-12-05).** This document and its commit 521bc85 do
**not** count as V2.2's freeze. They were written before the user had
made all the decisions V2.2 must build in (amendment 1 of
`lgref-v22-declaration.md`). At the user's decision, V2.2 is frozen
once, only after all of those decisions are built in and the
coordinator confirms they are final. The text below is kept unchanged
as the record of that draft (it was `lgref-v22-freeze.md`); its method
is `lgref_v22_f1` and its runs are `runs/v22_exp4_dev.json` and
`runs/v22_rule_level_dev.json`.

---

# (draft) LGREF V2.2: the frozen method

**Status (2026-12-05).** Frozen on development evidence only. **Not yet
run on the test set**, and **not the representative**: V2.1 represents
V2 in Paper A until the user decides.

Frozen on 2026-12-05 for issue #499, after V2.2 passed every
development criterion of `lgref-v22-declaration.md` (declared in
72fbf3e, before any V2.2 code), and **before any V2.2 run on a test
game or on Royal Chess**. After this point nothing below changes for
V2.2. A change after its test run would be V2.3, run on both sets and
reported beside V2.0, V2.1 and V2.2.

**The frozen code is 5c42553**; the official development runs were made
at that commit (`runs/v22_exp4_dev.json`, `runs/v22_rule_level_dev.json`
record it). The frozen commit is the one that adds this document; it
changes no identification code.

## What V2.2 is

`methods.lgref_v22`, the code `lgref.identify.v2.identify(...,
keyed=True)`. V2.0 with the rule level rebuilt:

| part | V2.0 | V2.1 | V2.2 |
|---|---|---|---|
| C5, C7 (consensus communities) | threshold 0.9, 16 runs, terminal edge off | the same | the same |
| candidates and ownership contexts (C1-C4), C6 ranking | as frozen in `lgref-v2-freeze.md` | the same | **the same**, so Metrics 1-10 are V2.0's |
| C8 setup group | every `init` statement in one group | the same | the same |
| C9 | each community split by name token | none | none |
| C12 rule keys | none | none | **a statement about exactly one action (a `legal` statement for it, or reading it through `does`) is grouped with every statement of the same action and the same discovered subject; each community keeps its unkeyed statements** |
| completion | none | C11: every one-statement unit joins every unit at its highest mean C7 edge weight; ties join all | **C11′: each fragment joins every group of 2+ at its highest mean C7 edge weight; a tie makes it a shared member of each tied group, never a fusion; fragments with weight 0 to every group of 2+ join only each other** |
| C10 | one group per statement, shared members listed apart | the same | the same, and a tie-shared fragment is listed apart too |

No setting is open. Its null is `random_matched_v22`, V0 re-drawn to
V2.2's shapes.

## The development check it passed

Every criterion as declared, from the saved runs, by
`python -m lgref.bench.v22_results print` (tests:
`lgref/tests/test_lgref_v22_results.py`):

<!-- criteria:begin -->
| criterion | V2.2 | bar | holds |
|---|---|---|---|
| P1 purity, homestead (at most 5.0) | 4.3891 | 5.0000 | yes |
| P2 purity, 7 frozen mean (no higher than V2.1) | 1.3548 | 1.4323 | yes |
| R1' consistency, 7 frozen mean (at least V1) | 0.9675 | 0.9564 | yes |
| M candidates and contexts equal V2.0 (games) | 8 | 8 | yes |
| C invariants I1, I3, I4 (games) | 8 | 8 | yes |
| C one-statement groups, 7 frozen (no more than V2.1) | 1 | 1 | yes |
| C one-statement groups, large (no more than V2.1) | 0 | 0 | yes |
| B BCubed, 7 frozen mean (no lower than V2.1) | 0.6821 | 0.6803 | yes |
| B BCubed, homestead (no lower than V2.1) | 0.5346 | 0.4097 | yes |
<!-- criteria:end -->

Every number equals the declaration's diagnosis. Per game:

<!-- games:begin -->
| game | statements | purity V2.1 -> V2.2 | largest group | groups | one-statement groups | in no group | BCubed V2.1 -> V2.2 | consistency V2.2 | keyed statements | tie-shared | orphans |
|---|---|---|---|---|---|---|---|---|---|---|---|
| breakthrough5 | 75 | 2.173 -> 2.080 | 21 -> 21 | 10 -> 9 | 0 -> 0 | 0 -> 0 | 0.741 -> 0.790 | 0.9712 | 8 | 0 | 0 |
| corridor | 44 | 1.318 -> 1.533 | 8 -> 8 | 10 -> 10 | 0 -> 0 | 0 -> 0 | 0.663 -> 0.599 | 0.9643 | 14 | 1 | 0 |
| dropthree | 45 | 1.778 -> 1.467 | 13 -> 13 | 7 -> 8 | 0 -> 0 | 0 -> 0 | 0.663 -> 0.705 | 0.9935 | 7 | 0 | 0 |
| homestead | 303 | 14.066 -> 4.389 | 91 -> 26 | 27 -> 47 | 0 -> 0 | 0 -> 0 | 0.410 -> 0.535 | 0.9417 | 114 | 2 | 0 |
| montyhall | 30 | 1.172 -> 0.966 | 6 -> 4 | 10 -> 11 | 1 -> 1 | 0 -> 0 | 0.731 -> 0.775 | 0.9957 | 13 | 0 | 1 |
| nim | 22 | 0.682 -> 0.682 | 5 -> 7 | 8 -> 8 | 0 -> 0 | 0 -> 0 | 0.720 -> 0.650 | 0.9345 | 6 | 0 | 0 |
| othello4 | 75 | 1.360 -> 1.213 | 16 -> 16 | 10 -> 11 | 0 -> 0 | 0 -> 0 | 0.590 -> 0.594 | 0.9390 | 7 | 0 | 0 |
| tictactoe | 35 | 1.543 -> 1.543 | 11 -> 11 | 7 -> 7 | 0 -> 0 | 0 -> 0 | 0.654 -> 0.661 | 0.9741 | 7 | 0 | 0 |
<!-- games:end -->

Homestead's largest group (26) is the setup group (C8); its largest
other group has 24 statements. Homestead's consistency, reported and not
a criterion: V2.2 0.9417, V1 0.9122, V2.0 0.9674, V2.1 0.8762.

**Costs, as declared:** consistency −0.012 against V2.0 on the 7 frozen
games (0.9675 against 0.9791), but +0.008 against V2.1; purity worse
than V2.1 on Corridor and BCubed lower on Nim and Corridor, where an
action's subject is a number (`step(1)`, `take(N)`); the 7-game BCubed
margin over V2.1 is 0.002; statements about no action stay in their
(horizontal) communities. Purity and BCubed read sheets written by
Claude, and V2.2 was chosen on the development sheets.

## Rules from here (for the caller)

- The test set is run **once** with this V2.2, by the declared
  comparison: the candidate check and Experiment 4 (consistency, 5
  seeds; the claim holds at V1's 0.9401 or above), purity and BCubed
  beside V2.1's, and V0 re-drawn to V2.2's shapes (30 draws).
- Afterwards, outside Paper A, one run on Royal Chess, reporting group
  sizes beside V2.1's.
- No setting above changes because of a test or Royal Chess result.
- Whether V2.2 replaces V2.1 as the representative is the user's
  decision. Whether to dissolve the setup group (reported in the
  declaration) is also the user's.
