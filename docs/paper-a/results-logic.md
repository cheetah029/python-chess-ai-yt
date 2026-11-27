# Paper A: the logic-based metrics (#402)

The user's requirement (2026-11-27): changed(X) must be logic-based and
objective. **The primary metric is the exact number of legal-move
differences.** Terminal, goal and successor differences are separate
metrics and are never summed into it.

## Definitions

- **Legal-move difference.** A (state, role, move) triple that is legal
  in one description and not in the other.
  - *Over S:* counted at every state of the fixed state set S.
  - *In play:* counted at every step of 20 seeded play-outs. Both
    descriptions start from their own initial state and, at each step,
    play the same joint move, drawn from the moves legal in **both**.
- **Exact in legal moves (over S).** 0 legal-move differences over S.
- **Exact in play.** Across the 20 play-outs: 0 legal-move differences,
  no step where exactly one description says the game has ended, and no
  terminal step where a role's payoff differs.
- **Terminal / goal / successor differences.** Counted separately:
  - terminal: states where exactly one description is terminal;
  - goal: (state, role, value) payoffs in one and not the other;
  - successor: (state, joint move, next state) in one and not the other.
- **Closest ablation.** For each rule and method, the valid, non-empty,
  changing intervention with the fewest legal-move differences over S.
  Ties are broken by fewer legal-move collateral, then fewer
  terminal + goal differences, then fewer successor differences. The
  play-out columns replay that same intervention.

## What is logic-based, and what depends on representation

- **Moves.** A move is a ground term in the game's action vocabulary,
  e.g. `move(2,2,3,3)`.
  - Every intervention and every reference variant of a game is cut
    from the same file, so the vocabulary is shared, and comparing move
    terms is comparing moves.
  - Under the rewrites: `scramble` renames every symbol, and the
    comparison maps moves, roles and the facts of every state back
    through the exact inverse renaming, including the states inside
    successor atoms. Joint moves are re-ordered to the original role
    order.
  - `permute` rotates helper arguments only. Since #386 it never touches
    action terms or state, so moves and states are unchanged.
  - `reorder`, `extract`, `inline` and `duplicate` do not touch actions
    or state.
  - A description that wrote the *same* moves with different terms (its
    own argument order, say) would need a move mapping. `traces.play_out`
    accepts one (`move_map`), but no benchmark comparison needs it.
- **Legal-move, terminal and goal differences are logic-based** within
  each game. Over S they depend only on the fixed states. In play they
  depend on nothing about how a description writes its state, because
  states are never compared: only moves, endings and payoffs are.
- **Successor differences depend on representation, so they are
  SUBJECTIVE and secondary.** They compare next-state fluent sets.
  Example (tested): deleting checkers' `tick` counter changes every
  successor state, because the counter is written and never read, yet
  no legal move, ending or payoff changes in any play-out.
- **The earlier "exactness" over all atom kinds** summed legal,
  terminal, goal and successor atoms. It is kept as a secondary count,
  and the stage 4b/5 headline numbers based on it are superseded by the
  tables below.

Tests (`test_paper_a_traces.py`):
- A description agrees with itself.
- Each of `permute`, `reorder`, `extract`, `inline`, `duplicate` and
  `scramble` gives 0 differences in play on checkers, Othello and Kalah.
- Dropping the unused `tick` fluent gives 0 differences in play.
- A real rule change shows differences.

## Results, development set

### Over S, procedure `ownership`

| method | rules with a valid ablation | exact in legal moves | legal-move collateral > 0 | legal-move shortfall > 0 | median legal-move differences | terminal differences | goal differences | successor differences (representation-dependent) |
|---|---|---|---|---|---|---|---|---|
| lgref | 10 / 12 | 1 | 7/10 | 5/10 | 29782 | 2497 | 6974 | 247607 |
| louvain_hard | 10 / 12 | 1 | 7/10 | 5/10 | 2297 | 2506 | 6992 | 167551 |
| leiden | 8 / 12 | 0 | 6/8 | 5/8 | 32888 | 2497 | 6970 | 247601 |
| leiden_hard | 8 / 12 | 0 | 6/8 | 5/8 | 5672 | 2506 | 6988 | 167545 |
| link_communities | 10 / 12 | 4 | 1/10 | 5/10 | 8 | 1843 | 5666 | 315517 |
| dependency_louvain | 10 / 12 | 5 | 1/10 | 4/10 | 9 | 2556 | 7726 | 316939 |
| components | 2 / 12 | 0 | 0/2 | 2/2 | 44 | 64 | 64 | 225 |
| name_tokens | 12 / 12 | 7 | 0/12 | 5/12 | 0 | 2408 | 3302 | 194119 |
| singletons | 12 / 12 | 7 | 0/12 | 5/12 | 0 | 2408 | 3717 | 246172 |
| one_group | 0 / 12 | 0 | n/a | n/a | n/a | n/a | n/a | n/a |
| random_matched | 7 / 12 | 3 | 0/7 | 4/7 | 41 | 2136 | 8253 | 93018 |

### In play, procedure `ownership`

| method | rules played out | exact in play (no legal, terminal or goal difference) | no legal-move difference | legal-move differences | terminal differences | goal differences | traces diverged |
|---|---|---|---|---|---|---|---|
| lgref | 10 / 12 | 1 | 1 | 15802 | 59 | 20 | 28 |
| louvain_hard | 10 / 12 | 1 | 1 | 12931 | 59 | 20 | 28 |
| leiden | 8 / 12 | 0 | 0 | 15722 | 59 | 0 | 28 |
| leiden_hard | 8 / 12 | 0 | 0 | 12851 | 59 | 0 | 28 |
| link_communities | 10 / 12 | 1 | 5 | 2770 | 120 | 20 | 0 |
| dependency_louvain | 10 / 12 | 0 | 6 | 2687 | 149 | 10 | 0 |
| components | 2 / 12 | 0 | 0 | 104 | 40 | 0 | 0 |
| name_tokens | 12 / 12 | 1 | 6 | 6011 | 42 | 81 | 65 |
| singletons | 12 / 12 | 1 | 5 | 6633 | 49 | 21 | 83 |
| one_group | 0 / 12 | 0 | 0 | n/a | n/a | n/a | n/a |
| random_matched | 7 / 12 | 0 | 0 | 7931 | 68 | 32 | 0 |

### Over S, procedure `delete-group`

| method | rules with a valid ablation | exact in legal moves | legal-move collateral > 0 | legal-move shortfall > 0 | median legal-move differences | terminal differences | goal differences | successor differences (representation-dependent) |
|---|---|---|---|---|---|---|---|---|
| lgref | 7 / 12 | 4 | 0/7 | 3/7 | 0 | 837 | 2272 | 20605 |
| louvain_hard | 9 / 12 | 5 | 1/9 | 3/9 | 0 | 837 | 2276 | 20507 |
| leiden | 7 / 12 | 4 | 0/7 | 3/7 | 0 | 837 | 2272 | 20605 |
| leiden_hard | 7 / 12 | 4 | 0/7 | 3/7 | 0 | 837 | 2272 | 20501 |
| link_communities | 12 / 12 | 8 | 1/12 | 3/12 | 0 | 272 | 548 | 29591 |
| dependency_louvain | 7 / 12 | 4 | 0/7 | 3/7 | 0 | 3379 | 10965 | 202305 |
| components | 2 / 12 | 0 | 0/2 | 2/2 | 44 | 64 | 64 | 225 |
| name_tokens | 12 / 12 | 9 | 0/12 | 3/12 | 0 | 272 | 546 | 29585 |
| singletons | 12 / 12 | 9 | 0/12 | 3/12 | 0 | 272 | 546 | 10821 |
| one_group | 0 / 12 | 0 | n/a | n/a | n/a | n/a | n/a | n/a |
| random_matched | 10 / 12 | 5 | 2/10 | 5/10 | 40 | 2408 | 9185 | 111082 |

### In play, procedure `delete-group`

| method | rules played out | exact in play (no legal, terminal or goal difference) | no legal-move difference | legal-move differences | terminal differences | goal differences | traces diverged |
|---|---|---|---|---|---|---|---|
| lgref | 7 / 12 | 1 | 3 | 5563 | 22 | 19 | 28 |
| louvain_hard | 9 / 12 | 2 | 4 | 2084 | 22 | 39 | 28 |
| leiden | 7 / 12 | 1 | 3 | 5563 | 22 | 19 | 28 |
| leiden_hard | 7 / 12 | 1 | 3 | 2004 | 22 | 19 | 28 |
| link_communities | 12 / 12 | 7 | 7 | 1516 | 8 | 39 | 8 |
| dependency_louvain | 7 / 12 | 0 | 4 | 264 | 97 | 17 | 0 |
| components | 2 / 12 | 0 | 0 | 104 | 40 | 0 | 0 |
| name_tokens | 12 / 12 | 7 | 8 | 1436 | 8 | 39 | 8 |
| singletons | 12 / 12 | 7 | 8 | 1071 | 13 | 22 | 15 |
| one_group | 0 / 12 | 0 | 0 | n/a | n/a | n/a | n/a |
| random_matched | 10 / 12 | 0 | 1 | 9240 | 80 | 44 | 28 |

## Results, test set

### Over S, procedure `ownership`

| method | rules with a valid ablation | exact in legal moves | legal-move collateral > 0 | legal-move shortfall > 0 | median legal-move differences | terminal differences | goal differences | successor differences (representation-dependent) |
|---|---|---|---|---|---|---|---|---|
| lgref | 17 / 20 | 10 | 1/17 | 7/17 | 0 | 7 | 191 | 196505 |
| louvain_hard | 19 / 20 | 13 | 2/19 | 6/19 | 0 | 7 | 22 | 205799 |
| leiden | 17 / 20 | 10 | 1/17 | 7/17 | 0 | 7 | 191 | 196505 |
| leiden_hard | 19 / 20 | 13 | 2/19 | 6/19 | 0 | 7 | 22 | 205385 |
| link_communities | 20 / 20 | 14 | 2/20 | 6/20 | 0 | 7 | 3998 | 84401 |
| dependency_louvain | 12 / 20 | 6 | 1/12 | 5/12 | 260 | 7 | 3002 | 133444 |
| components | 0 / 20 | 0 | n/a | n/a | n/a | n/a | n/a | n/a |
| name_tokens | 20 / 20 | 9 | 0/20 | 11/20 | 32 | 7 | 2006 | 139571 |
| singletons | 20 / 20 | 15 | 1/20 | 5/20 | 0 | 7 | 3002 | 34168 |
| one_group | 0 / 20 | 0 | n/a | n/a | n/a | n/a | n/a | n/a |
| random_matched | 16 / 20 | 10 | 0/16 | 6/16 | 0 | 7 | 4566 | 140888 |

### In play, procedure `ownership`

| method | rules played out | exact in play (no legal, terminal or goal difference) | no legal-move difference | legal-move differences | terminal differences | goal differences | traces diverged |
|---|---|---|---|---|---|---|---|
| lgref | 17 / 20 | 5 | 6 | 3057 | 39 | 14 | 56 |
| louvain_hard | 19 / 20 | 6 | 8 | 2549 | 87 | 20 | 36 |
| leiden | 17 / 20 | 5 | 6 | 3057 | 39 | 14 | 56 |
| leiden_hard | 19 / 20 | 6 | 8 | 2468 | 87 | 20 | 36 |
| link_communities | 20 / 20 | 5 | 9 | 2446 | 94 | 23 | 49 |
| dependency_louvain | 12 / 20 | 1 | 5 | 1025 | 112 | 60 | 22 |
| components | 0 / 20 | 0 | 0 | n/a | n/a | n/a | n/a |
| name_tokens | 20 / 20 | 1 | 5 | 3321 | 58 | 61 | 49 |
| singletons | 20 / 20 | 7 | 11 | 1421 | 38 | 64 | 49 |
| one_group | 0 / 20 | 0 | 0 | n/a | n/a | n/a | n/a |
| random_matched | 16 / 20 | 5 | 6 | 2618 | 116 | 29 | 35 |

### Over S, procedure `delete-group`

| method | rules with a valid ablation | exact in legal moves | legal-move collateral > 0 | legal-move shortfall > 0 | median legal-move differences | terminal differences | goal differences | successor differences (representation-dependent) |
|---|---|---|---|---|---|---|---|---|
| lgref | 17 / 20 | 12 | 1/17 | 4/17 | 0 | 1376 | 2760 | 111729 |
| louvain_hard | 19 / 20 | 15 | 0/19 | 4/19 | 0 | 7 | 22 | 112267 |
| leiden | 17 / 20 | 13 | 0/17 | 4/17 | 0 | 3 | 14 | 100705 |
| leiden_hard | 19 / 20 | 16 | 0/19 | 3/19 | 0 | 3 | 14 | 78544 |
| link_communities | 20 / 20 | 14 | 4/20 | 4/20 | 0 | 1422 | 6864 | 79949 |
| dependency_louvain | 14 / 20 | 8 | 1/14 | 5/14 | 0 | 7 | 3018 | 133934 |
| components | 0 / 20 | 0 | n/a | n/a | n/a | n/a | n/a | n/a |
| name_tokens | 20 / 20 | 12 | 1/20 | 7/20 | 0 | 1372 | 4736 | 31086 |
| singletons | 20 / 20 | 19 | 0/20 | 1/20 | 0 | 0 | 2988 | 21571 |
| one_group | 0 / 20 | 0 | n/a | n/a | n/a | n/a | n/a | n/a |
| random_matched | 15 / 20 | 1 | 11/15 | 9/15 | 428 | 60 | 796 | 148950 |

### In play, procedure `delete-group`

| method | rules played out | exact in play (no legal, terminal or goal difference) | no legal-move difference | legal-move differences | terminal differences | goal differences | traces diverged |
|---|---|---|---|---|---|---|---|
| lgref | 17 / 20 | 6 | 8 | 1193 | 126 | 7 | 22 |
| louvain_hard | 19 / 20 | 8 | 9 | 1756 | 110 | 7 | 38 |
| leiden | 17 / 20 | 7 | 8 | 1722 | 106 | 7 | 22 |
| leiden_hard | 19 / 20 | 9 | 10 | 1706 | 90 | 7 | 38 |
| link_communities | 20 / 20 | 7 | 11 | 1756 | 114 | 11 | 20 |
| dependency_louvain | 14 / 20 | 0 | 4 | 1338 | 131 | 51 | 39 |
| components | 0 / 20 | 0 | 0 | n/a | n/a | n/a | n/a |
| name_tokens | 20 / 20 | 6 | 10 | 1617 | 48 | 48 | 20 |
| singletons | 20 / 20 | 13 | 15 | 487 | 3 | 49 | 31 |
| one_group | 0 / 20 | 0 | 0 | n/a | n/a | n/a | n/a |
| random_matched | 15 / 20 | 0 | 1 | 1942 | 185 | 3 | 42 |

## What changes

- **The all-atoms count understated every method, LGREF included.**
  - On the test set under ownership, LGREF's closest ablation was exact
    over all atoms for 0 of 20 rules.
  - By legal moves over S it is exact for 10 of 20.
  - In play it is exact for 5 of 20, and has no legal-move difference
    for 6.
  - Most of the gap was successor atoms, which are representation-
    dependent.
- **"Random beats LGREF" does not survive the logic-based metric.**
  - Test, ownership, single draw (seed 0): random_matched was 4/20
    against LGREF's 0/20 over all atoms. In play it is 5/20, the same
    as LGREF.
  - Over 30 random draws the all-atoms mean is 0.87 [0.50, 1.30], with
    draw 0 the joint maximum.
  - Under delete-group, LGREF (6/20 exact in play) beats random (0/20).
- **Play-outs are stricter than S.**
  - LGREF is exact over S for 10 of 20 test rules (ownership), but in
    play for 5.
  - Ablations that agree at the states of S can still lead the game
    somewhere else. S holds states the unmodified game and the
    reference variants reach, not the states each candidate reaches.
- **The finest groupings still do best:** singletons are exact in play
  for 13 of 20 test rules under delete-group. The caveat about the
  number of attempts still applies (`results-test.md`).

## Reproducing

```bash
python -m lgref.bench.report interventions docs/paper-a/runs/exp1_test.json    # legal-move tables first
python -m lgref.bench.experiments traces --split test --from docs/paper-a/runs/exp1_test.json --out docs/paper-a/runs/traces_test.json
python -m lgref.bench.experiments traces --split dev  --from docs/paper-a/runs/exp1_dev.json  --out docs/paper-a/runs/traces_dev.json
```
