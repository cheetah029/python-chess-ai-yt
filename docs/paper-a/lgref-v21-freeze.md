# LGREF V2.1: the frozen method

**Status (2026-12-01).** Run once on the test set, where every declared claim holds (`results-v21.md`). **V2.1 represents V2 in Paper A** (the user's decision, 2026-12-01, #456).


Frozen on 2026-11-30 for issue #453, after the V2.1 retry passed every
development criterion of `lgref-v21-declaration.md` ("V2.1 retry"), and
**before any V2.1 run on a test game**. After this point nothing below
changes for V2.1. A change after the test run would be V2.2, run on
both sets and reported beside V2.0 and V2.1.

**The frozen commit is the one that adds this document.** The test-set
runs record the SHA they ran at.

## What V2.1 is

V2.1 is the V2.1 retry, `methods.lgref_v21_ra`. It is V2.0 with three
changes to the rule level, the grouping shown as the game's rules:

| part | V2.0 | V2.1 |
|---|---|---|
| C5, C7 (consensus communities) | threshold 0.9, 16 runs, terminal edge off | the same |
| candidates and ownership contexts (C1-C4), C6 ranking | as frozen in `lgref-v2-freeze.md` | **the same**, so Metrics 1-10 are V2.0's |
| C8 setup group | every `init` statement in one group | the same |
| C9 | each community split by name token, rule (a) | **none**: each community's core is shown whole |
| C10 | one group per statement, shared members listed apart | the same |
| C11 | none | **every one-statement unit (a group of one or a statement in no group) joins every unit at its highest mean C7 edge weight, all at once. Ties join all tied units, and the setup group is never a target** |

No setting is open. The code: `lgref.identify.v2.identify(...,
completion=True, affinity_name='weight', token_split=False)`, wrapped by
`lgref.bench.methods.lgref_v21_ra`. Its null is
`random_matched_v21_ra`, V0 re-drawn to V2.1's shapes. The two refused
designs stay in the code under their own names, `lgref_v21` and
`lgref_v21_a1`, so their saved runs keep meaning what they say.

## The development check it passed

| criterion (declared before the run) | result |
|---|---|
| R1′: rule-level consistency ≥ V1's 0.9564 | **0.9597** (`runs/v21r_exp4_dev.json`). Cost against V2.0's 0.9791: −0.019 |
| Metrics 1-10 not worse | candidates and contexts equal V2.0's on 7 of 7 games |
| better than V1 on a majority of the dev games | 6 of 7 (`review-v2/r21a_v1/`) |
| no worse than V2.0 | 6 better, 1 tie, 0 worse (`review-v2/r21a_v2/`) |
| I1, I2 | hold on every dev game (tests) |

The development ratings chose the design, so they are a design signal.
The test-set ratings are the independent check.

## Ties that fuse existing groups (bridges)

C11's tie rule, "a tie joins all tied units", was examined on the
development set while the first design was still open (2026-11-29).
That design had 24 ties, and 1 of them was a bridge, a fragment whose
tied units include two or more groups of 2+ statements. The bridge was
in Othello 4x4. Fragment 40, `flanks(P,X,Y,D) :- step(...) &
opponent(P,Q) & true(cell(X2,Y2,Q)) & closes(P,X2,Y2,D)`, tied between
the two `opponent` facts (34, 35) and the two `closes` statements
(38, 39), and fused them.

The rule was kept, for these reasons:
- "Join the smallest tied unit" does not separate two units of equal
  size.
- "Keep the fragment apart" leaves `flanks`, the core of the flanking
  rule, as a lone fragment. That is the defect being fixed, and it
  breaks I2.
- The fused group is the flanking rule plus the facts it uses.

A no-fusing variant was in the retry's grid: with no C9 split, it
scored 0.9580, against the chosen design's 0.9597. It was not chosen.

**The frozen V2.1 has 24 ties and 1 bridge on the development set**
(Corridor). The test-set count is reported in `results-v21.md`.

## Rules from here

- The test set is run **once** with this V2.1: Experiment 4
  (consistency, 5 seeds), Experiment 2 (BCubed, 30 draws for the null),
  the snapshot (display counts and the candidate check), then the blind
  ratings against V2.0 and V1, one fresh reviewer per pair, one at a
  time.
- No setting above changes because of a test result.
