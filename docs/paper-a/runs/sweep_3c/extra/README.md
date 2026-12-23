# Extra screen (#645, 2026-12-22, after the freeze): choices the 3c sweep never varied

These use the sweep's staged method on the 18 dev games, against 12k (`lgref_v23_c3f12k`, frozen at
e3e9d35):
- **Stage 1:** group the originals at seed 0, hash the groups, count one-statement groups. A
  variant that adds one is dropped.
- **Stage 2:** 1 seed × 17 rewrites, on the games whose groups differ (all other games are
  identical to 12k). A variant passes if no cell is more than 0.01 below 12k.
- **Full settings, for a finalist:** 5 seeds, plus the removal check (working first).

The variants are in `tools/sweep3c/variants.py`, all as monkeypatches; nothing in `lgref/` changes.

| variant | what it changes | groups differ (dev games) | result |
|---|---|---|---|
| overlap_0.1 / 0.5 / 0.75 | `cluster.DEFAULT_OVERLAP_THRESHOLD` (0.25) | none | identical to 12k |
| ubiq_min_10 | `graph.MIN_CLAUSES_FOR_UBIQUITY_CUT` (20) | none | identical |
| ubiq_min_30 | the same | nim | stage 2: 1 better / 3 worse cells, mean −0.012; fails the screen |
| ubiq_min_40 | the same | tictactoe, nim, montyhall | stage 2: 3 better / 6 worse, mean −0.005; fails |
| split_largest | `v2.SPLIT_RULE` = 'largest' | none | identical (C9 is not on V2.2+'s keyed path) |
| a9_f1_positive | F1 connectivity: positive-C7-weight edges only | none | identical (the patch is reached: 3,848 neighbour links dropped on 5 games, same pieces) |
| a9_f1_final | F1 splits every final group (after C11′), then C11′ again | 9 games | adds a one-statement group (homestead); dropped at stage 1 |
| a9_f1_piece_unit | a 2+ piece (not the largest) is re-attached as a unit | homestead, kriegmnk_5_5_4, race_dice | stage 2: 0 better / 2 worse (kriegmnk); fails |
| a9_f1_strongest | a 1-statement F1 piece goes to its strongest single edge's group | homestead | passed the screen; full settings: invariance 0/17/0 (mean −0.0017), removal 0 W / 43 T / 2 L, 1 new rule loss each to V2.0, V2.1 and V2.2: worse |
| a9_f2_all | F2: not plumbing only if every `does` move is a term | none | identical (no dev stub mixes variable and term moves) |

**Notes:**
- The declaration's F2 alternative ("not plumbing if any move is a term") is the declared rule
  itself, so the distinct alternative screened here is "all".
- **Not screened: amendment 2 (a)'s plumbing tie, "keep the stub in the grouping".** It needs a
  second grouping pass with the stub returned to the view, which is not a clean monkeypatch.
- **Not interpreted further:** in a9_f1_piece_unit, the largest piece of a split remainder stays
  in place. That choice is this screen's reading of the declaration.
