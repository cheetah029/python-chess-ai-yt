# LGREF V2.0: the frozen method

**Status (2026-12-01).** **V2.1 represents V2 in Paper A** (the user's decision, 2026-12-01, #456). V2.1 keeps everything frozen below except the rule level (`lgref-v21-freeze.md`). V2.0 is reported as superseded, in the appendix "Superseded versions" of `grouping-version-tables.md` (#485).


Frozen on 2026-11-28 for issue #423, after the three open settings of
the declaration (`lgref-v2-declaration.md`) were fixed on the
development set and **before any V2 run on a test game**. It was first
frozen at f3c4c10 and refrozen after one pre-test correction (below),
still before any test run. After this
point nothing below changes for V2.0. A fix found later is V2.1, run on
both sets and reported beside V2.0 (`docs/lgref-versions.md`).

**The frozen commit is the one that adds this document.** Its SHA, and
that of the merge that brings it to main, are recorded under V2.0 in
`docs/lgref-versions.md`; the test-set run records the SHA it ran at.

## What is frozen

- `lgref/identify/v2.py`: the consensus, the hierarchy, the candidates,
  the rule level and the one-rule ownership split.
- `lgref/bench/methods.py`: `lgref_v2`, `random_matched_v2`,
  `v2_community_level` (V1 and the baselines are as frozen at
  `ab7b33b`).
- `lgref/bench/interventions.py`: `build_candidates`.
- `lgref/bench/v2_budget.py`: the C6 ranking and budget.
- Scoring and the state sets are V1's (`freeze.md`), unchanged.

| setting | value | how it was set |
|---|---|---|
| edge weights | V1's, terminal 0 (C7, subjective support only) | the proposal |
| consensus runs | 16, seeds `16 * seed + i`, each with its own statement order | a priori (declaration) |
| consensus threshold t (C5) | **0.9** | fixed on dev, below |
| community steps | V1's overlap step (25%) and generic reattachment, communities of 2+ | the proposal |
| hierarchy (C2) | average linkage, tied pairs merged in one step | a priori |
| candidates (C1, C3) | every statement; every merge and community; the name-token groups | the proposal |
| procedures (C4) | a leaf deleted; every other candidate, of any size, split by ownership against its own level, or deleted whole; identical interventions made once | the proposal, with the **pre-test correction** below; context a priori |
| rule level (C8-C10, subjective support only) | one setup group of every `init` statement; each community split by **rule (a), token components**; no overlap, shared members listed apart | the proposal; split rule fixed on dev, below |
| ranking (C6) | usable first, then focus, then **fewer changed atoms**, then candidate order; budget k = V1's intervention count | fixed on dev, below |
| seeds | 0 for groupings and interventions; V0-for-V2 draws 0-29 | as V1 |

## Pre-test correction of C4 (decided 2026-11-28, before any test run)

**A departure from the C4 text.** The proposal's C4 says "a candidate of
one statement is ablated by deletion". V2.0 as first frozen (f3c4c10)
did exactly that. Its development run showed that this contradicts the
proposal's own accounting (E8), which says Corridor `no_blocking` is
reached by "C3 + C4 (name-token group, ownership split)".

**The reason.** The name-token group that is exact on `no_blocking` is
one statement, `clear#23`. The `name_tokens` method's ownership split
deletes it **and relaxes its guard test** at `legal#10` and `legal#11`.
The guard is relaxed only when exactly one other unit tests it: at the
name-token level the two `legal` statements are one unit (the token
"legal"); at the leaf level they are two, so as a leaf `clear#23` is
never a guard. Deleting every one-statement candidate therefore loses
the one rule C3 was kept for.

**The development evidence.** Corridor `no_blocking`, V2's closest
ablation, ownership: **96 rule changes under the C4 text (A), exact (0)
under the correction (B)**. Over the 12 development rules, V2 is exact
on 7 under (A) and on **8 under (B)**: all 8 rules any method gets exact
(E8). Saved runs: `runs/v2_exp1_dev.json` (B, the frozen run) and the
(A) run kept outside the repository with the session's records.

**The correction (B)**: only the leaves (C1) are deletion-only. Every
other candidate (a merge, a community, a name-token group), of any size,
is split by ownership against its own level, or deleted whole. The
decision was made on development evidence only, before any test run.

**The other settings, rechecked under (B).** C5's threshold and C9's
split rule were fixed under (A), but both read only the groupings (the
community level and the rule level), which C4 does not touch, so they
are the same under (B) by construction. C6's tie-break was fixed under
(A) and recomputed under (B): every tie-break scores +11 again (the
table below is the (B) run), so it stays "fewer changed atoms".

## How the open settings were fixed (development games only)

**C5, the consensus threshold.** The declared rule: the highest mean
consistency of the community level over the 7 development games
(Experiment 4's measure: extended BCubed F1 between the grouping of a
description and of each of its 6 behaviour-preserving rewrites, 5
seeds); within 0.001, the lowest threshold. Saved run:
`runs/v2_fix_threshold_dev.json`.

<!-- threshold:begin -->
| threshold | 0.5 | 0.6 | 0.7 | 0.8 | 0.9 |
|---|---|---|---|---|---|
| mean consistency | 0.9563 | 0.9580 | 0.9566 | 0.9586 | 0.9622 |
| under `reorder` only | 0.966 | 0.975 | 0.991 | 0.995 | 1.000 |
<!-- threshold:end -->

0.9 is the highest, by more than 0.001. Under the `reorder` rewrite the
community level is identical to the original's at 0.9: the order
dependence C5 targets is gone there.

**C9, the split rule.** The declared rule: a blind per-pair rating of (a)
against (b) on the development games where the two differ. At t = 0.9
they give the same rule level on all 7 games, so there was nothing to
rate, and the declared tie rule keeps (a). Recorded as identical pairs
in `review-v2/c9/`.

**C6, the tie-break.** The declared rule: the budget-matched development
result against V1 (ownership, Metric 1, wins minus losses over the 12
targeted rules), from V2's development run, `runs/v2_exp1_dev.json`,
with V1's rows from `runs/exp1_dev.json` (the same state sets).

<!-- tiebreak:begin -->
| tie-break | fewer changed atoms | more changed atoms | candidate order |
|---|---|---|---|
| wins minus losses against V1 | 11 | 11 | 11 |
<!-- tiebreak:end -->

All three tie, so the declared tie rule keeps "fewer changed atoms".

## The development run is the frozen method's

`runs/v2_exp1_dev.json` ran at commit 62ac529, the C4 correction. The
frozen commit adds only this document, the saved run and tests on top
of it, so the run is V2.0's development run. The C6 tie-break is applied
to rows after the run, so it does not change them.

## Rules from here

- The test set is run **once** with V2.0, by the declared comparison.
- No setting above changes because of a test result. A change is V2.1.
