# LGREF V2.0: the frozen method

Frozen on 2026-11-28 for issue #423, after the three open settings of
the declaration (`lgref-v2-declaration.md`) were fixed on the
development set and **before any V2 run on a test game**. After this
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
| procedures (C4) | one statement deleted; larger split by ownership against its own level, or deleted whole; identical interventions made once | the proposal; context a priori |
| rule level (C8-C10, subjective support only) | one setup group of every `init` statement; each community split by **rule (a), token components**; no overlap, shared members listed apart | the proposal; split rule fixed on dev, below |
| ranking (C6) | usable first, then focus, then **fewer changed atoms**, then candidate order; budget k = V1's intervention count | fixed on dev, below |
| seeds | 0 for groupings and interventions; V0-for-V2 draws 0-29 | as V1 |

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

`runs/v2_exp1_dev.json` ran at commit 9a2cea2, before the stack was
rebased onto main. Between 9a2cea2 and the frozen commit, the
identification and scoring code (`lgref/identify/`, `methods.py`,
`interventions.py`, `behaviour.py`, `metrics.py`, `ablation_metrics.py`,
`probes.py`, `wellformed.py`) differs only by a comment in
`lgref/identify/language.py`, brought in from main. The C6 tie-break is
applied to rows after the run, so it does not change them. The run is
therefore V2.0's development run, and is reported as such.

## Rules from here

- The test set is run **once** with V2.0, by the declared comparison.
- No setting above changes because of a test result. A change is V2.1.
