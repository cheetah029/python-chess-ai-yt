# Paper A: the grouping methods compared

Built for issue #350 (stage 2). The code is `lgref/bench/methods.py`.
Every method takes a description's statements and returns groups of
statements, which may overlap. Scoring and intervention building see
only those groups, so every method is scored and intervened on in the
same way. The protocol is `docs/paper-a/protocol.md`.

| method | what it is | overlap | seeded |
|---|---|---|---|
| `lgref` | production LGREF. Louvain on the typed, weighted statement graph at the coverage-calibrated resolution. Generic board updates are held out, then reattached to every rule they serve, and the overlap step runs (a statement joins any community that holds ≥ 25% of its edge weight) | post-processing | yes |
| `louvain_hard` | the same graph and resolution, with no hold-out, no reattachment and no overlap step | none | yes |
| `leiden` | Leiden (igraph 0.11.8) in place of Louvain. Everything else is the same: graph, modularity objective, resolution, hold-out and overlap step | post-processing | yes |
| `leiden_hard` | Leiden with no overlap, as `louvain_hard` | none | yes |
| `link_communities` | Ahn, Bagrow & Lehmann (2010) on the same weighted graph. Edges are clustered by weighted Tanimoto similarity, with single linkage, cut at maximum partition density. A statement is in the community of each of its edges | native | no |
| `dependency_louvain` | basic dependency clustering: Louvain at resolution 1.0 on the plain call graph (predicate edges only, unit weight) | none | yes |
| `components` | connected components of the typed graph: what GGP factoring finds on a single game | none | no |
| `name_tokens` | statements grouped when their head predicates share a name token (the #315 baseline) | through tokens | no |
| `singletons` | one group per statement | none | no |
| `one_group` | every statement in one group | none | no |
| `random_matched` | LGREF's grouping at the same seed, with the statements randomly permuted. The group count, the sizes and the overlap pattern are kept. Which statements go together is lost | as LGREF | yes |

How each method is checked to do what its name says
(`lgref/tests/test_paper_a_methods.py`):

- **`lgref` matches production.** Through the pluggable pipeline it equals
  production `lgref.identify.cluster.cluster` exactly, on all five dev
  games. The overlap step fires on every one of them. Disabling it makes
  all five equality tests fail, so the test does reach the overlap
  machinery.
- **Leiden** splits two cliques joined by one edge into the two cliques.
  It runs on its own seeded generator and leaves the global random state
  untouched.
- **Link communities** gives Ahn et al.'s answer on two triangles that
  share a node: two communities, the shared node in both, partition
  density 1. On a 5-clique it gives one community, and on a path it
  keeps every edge apart.
- **`random_matched`** keeps LGREF's group sizes and membership counts,
  and nothing else.
- **Coverage and determinism.** Every method covers every statement and
  repeats itself. It also gives the same groups in two processes with
  different `PYTHONHASHSEED`, which catches set-ordering bugs that
  repeating inside one interpreter cannot.

## LGREF V2 (#423)

**V2.1 represents V2 in Paper A** (the user's decision, 2026-12-01, #456). Its build differs from V2.0's only in the
rule level (table below).

`lgref_v2` is LGREF's second major version (`docs/lgref-versions.md`),
built from the proposal (`docs/paper-a/lgref-v2-proposal.md`, C1 to C10)
with the settings declared in `docs/paper-a/lgref-v2-declaration.md`.
The code is `lgref/identify/v2.py`; it is registered in
`methods.V2_METHODS`, apart from `METHODS`, so no V1 run includes it.

It has two outputs. **Candidates** become the interventions
(`interventions.build_candidates`): every statement (C1), every merge of
an average-linkage hierarchy inside each community (C2), the communities,
and the name-token groups (C3). A leaf is deleted; every other
candidate, of any size, is split by ownership against the level it comes
from, or deleted whole (C4, with the pre-test correction recorded in
`lgref-v2-freeze.md`). Identical interventions are made once. **The rule
level** is what is shown and what consistency and BCubed read: one setup
group of the `init` statements (C8), each community split along name
tokens (C9), no overlap, shared members listed apart (C10).

The communities are a consensus (C5) of 16 runs of V1's pipeline, each
with its own statement order and seed, on V1's graph with the terminal
edge off (C7). **C7 to C10 are supported by subjective evidence only**
(the proposal's labels, kept in the code).

| method | what it is | overlap | seeded |
|---|---|---|---|
| `lgref_v21_ra` | **V2.1, V2's representative in Paper A** (#453, #456): V2.0's candidates and interventions; the rule level without C9's token split, completed by C11 so every statement is in a group (`lgref-v21-freeze.md`) | as V2.0 | yes |
| `lgref_v22` | V2.2 (#499, `lgref-v22-declaration.md` with amendment 1), **frozen** 2026-12-07 at e5edb3b (`lgref-v22-freeze.md`): V2.0's candidates and interventions PLUS one candidate per displayed group (split by ownership against the rule level, or deleted whole); the rule level re-cut by C12's rule keys (one group per action and subject, read from `legal` and `does`), the rest of each community whole, the setup group apart, C13's consumer placement (a derived helper with its callers), then C11′, a completion that never fuses or overlaps (a tie goes to one group by a content hash). `info['also_used_by']` is a display-only note. Not the representative | none; each statement in exactly one group | yes |
| `lgref_v22_f1` | V2.2's withdrawn pre-decision draft, kept for its saved runs: C12 and C11′ with a tied fragment shared by each tied group, V2.0's candidates only | a tied fragment is in each tied group | yes |
| `random_matched_v22` | V0 re-drawn to V2.2's shapes: `random_matched_v2`'s permutation applied to V2.2's output | as V2.2 | yes |
| `lgref_v23` | V2.3 (`lgref-v23-freeze.md`): amendment 12l (#653) of `lgref-v23-declaration.md`. Frozen V2.2 run on V2.3's reading of the statements with every order, name and arbitrary pick taken out, 32 consensus runs combined by average agreement (.85), and the placement and dividing steps of `lgref.identify.v23_order`. The same output as `lgref_v23_c3f12l` (named once, by `methods.V23_FROZEN`). The first frozen version, 12k (`lgref_v23_c3f12k`, e3e9d35), is reported beside it. The test and held-out runs use this name | only exact ties: a statement tied between groups is shown in each (2 of the 1,529 statements of the development games at seed 0, and one in Royal Chess: a move is legal only if neither the tiny endgame rule nor the repetition rule forbids it); every other statement is in exactly one group | yes |
| `random_matched_v23` | V0 re-drawn to V2.3's shapes: `random_matched_v2`'s permutation applied to V2.3's output | as V2.3 | yes |
| `lgref_v2` | V2.0 (above), superseded by V2.1; reported in the tables' appendix "Superseded versions" (#485) | candidates nest and overlap; the rule level has none | yes |
| `random_matched_v21_ra` | V0 re-drawn to V2.1's shapes: `random_matched_v2`'s permutation applied to V2.1's output | as V2.1 | yes |
| `random_matched_v2` | V0 re-drawn to V2's shapes: V2's candidates, ownership contexts and rule level under one seeded permutation of the statements. Its leaves are V2's leaves | as V2 | yes |
| `v2_community_level` | V2's consensus communities with V1's overlap step: the level the C5 threshold is fixed on | post-processing | yes |
| `lgref_v2_top_k` | not a grouping: V2's top k interventions by focus (C6), k = V1's intervention count, from the same rows (`lgref/bench/v2_budget.py`) | n/a | n/a |

How V2 is checked (`lgref/tests/test_lgref_v2.py`): the consensus,
the hierarchy (average linkage, tied merges together, no order
dependence), both C9 split rules and the ranking on hand-built cases with
known answers; the one-rule ownership split equals `assign_ownership` on
random partitions of every development game; the community candidates
reproduce V1's interventions on those communities, the name-token
candidates reproduce the `name_tokens` method's, and the leaves reproduce
`singletons` deletion; one consensus run in the original order gives the
post-freeze variant's grouping (#394); `random_matched_v2` keeps every
shape, and with the identity permutation reproduces V2 exactly.

## The groups each method proposes on the dev games

Seed 0. Each cell is groups / statements in two or more groups /
statements in no group. These are counts, not scores. Scores against
the reference sheets are stage 4's.

| method | tictactoe | nim | corridor | breakthrough5 | othello4 |
|---|---|---|---|---|---|
| lgref | 6 / 6 / 0 | 8 / 11 / 0 | 10 / 8 / 0 | 8 / 6 / 0 | 8 / 13 / 0 |
| louvain_hard | 5 / 0 / 13 | 8 / 0 / 0 | 10 / 0 / 0 | 8 / 0 / 1 | 8 / 0 / 0 |
| leiden | 6 / 6 / 0 | 8 / 11 / 0 | 9 / 6 / 0 | 8 / 6 / 0 | 8 / 13 / 0 |
| leiden_hard | 5 / 0 / 13 | 8 / 0 / 0 | 9 / 0 / 2 | 8 / 0 / 1 | 8 / 0 / 0 |
| link_communities | 11 / 12 / 0 | 6 / 6 / 0 | 20 / 29 / 0 | 19 / 16 / 0 | 27 / 58 / 0 |
| dependency_louvain | 4 / 0 / 22 | 3 / 0 / 8 | 3 / 0 / 19 | 5 / 0 / 28 | 4 / 0 / 10 |
| components | 4 / 0 / 0 | 3 / 0 / 0 | 4 / 0 / 0 | 3 / 0 / 0 | 2 / 0 / 0 |
| name_tokens | 11 / 0 / 0 | 10 / 1 / 0 | 12 / 0 / 6 | 20 / 0 / 0 | 26 / 0 / 0 |
| singletons | 35 / 0 / 0 | 22 / 0 / 0 | 44 / 0 / 0 | 75 / 0 / 0 | 75 / 0 / 0 |
| one_group | 1 / 0 / 0 | 1 / 0 / 0 | 1 / 0 / 0 | 1 / 0 / 0 | 1 / 0 / 0 |
| random_matched | 6 / 6 / 0 | 8 / 11 / 0 | 10 / 8 / 0 | 8 / 6 / 0 | 8 / 13 / 0 |

Two observations:

- **`components` finds two to four groups on every game**, as the
  research notes predicted for GGP-style factoring of a single game.
- **The hard variants leave statements unclustered.** On tic-tac-toe, 13
  statements end up in no group. With the generic board update left in
  the partition, the board statements group differently and some fall
  out as singletons. That is a cost of switching overlap off, not a
  defect.

## The dependency

Leiden comes from `igraph==0.11.8`, with its one dependency
`texttable==1.7.3`. Both are pinned in `requirements.txt` and installed
in the project `.venv` from PyPI. Nothing outside `lgref/bench/` imports
igraph.
