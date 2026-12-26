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

## Order-free amendment candidates (2026-12-22 evening)

The acceptance test is the audit's invariance property test (`tools/sweep3c/property_variant.py`,
which wraps `.agents/v23audit/tools/plan/v23audit/invariance_property.py`): 18 dev games ×
5 transforms (order, conjuncts, variables, names, all) × 10 trials, with 0 changed group-mates
required.

**Correction, 2026-12-23:** every "/900" below overstates what was tried. The renaming ignored its seed, so each
game's 10 renaming trials were one renaming, also inside "all". The test was repaired and rerun on the final
method: `runs/final_12l/README.md`.

| candidate | property differences | notes |
|---|---|---|
| 12k | many (drop_shogi order 6 of 10 trials, …) | file-order start, order-dependent ties |
| co_content_order (structural-signature WL, global sort + shuffle) | not run in full | 5 seeds: 0/306/0 cells, reorder perfect 86/90 vs 77/90; removal race_dice 1 W / 1 L |
| combo_qual2 (path-free content ids + family sort + qualitative ties) | 10/900 (drop_shogi order, all) | the audit's own `patch='all'` fails the same way |
| combo_a: (a) slot labels (functor/index paths, no conjunct position) as ids and start order | 0/900 | +1 one-statement group (breakthrough; C11′ alone) |
| combo_ab: (a) + (b′) co-assignment symmetrized over residual tie classes | 0/900 | 5 seeds: 8/292/6, mean +0.0009; removal 1/40/0; +1 one-statement group; helper rewrites 73-78/90 perfect vs 90 |
| combo_ab_c11both (C11′ tie: join every tied group) | 0/900, also with the fixed ids | +0 one-statement groups; 1 seed: 10/23, mean −0.0022 |
| combo_localR_alone: per-statement start key sha256(seed, label after R rounds) | R=1 fails (drop_shogi); R=2, 3, 6 pass on drop_shogi | helper rewrites restored at R=2 (17-18/18) |

Notes:
- **R is a hand-chosen value**, varied over 1, 2, 3 and 6. R=2 was chosen: it is the smallest
  value that passes the property test, and the best on the local-edit rewrites.
- **The sha256 per-run key** replaces `random.Random(s).shuffle`. It is the run's seeded
  randomness, not an arbitrary pick. Statements with equal labels get equal keys, and (b′) makes
  the outcome independent of their order.
- **Content ids** are `n<rank>#<index>`. The rank is unique and decides every comparison; the
  `#index` is kept only because the measurement code (experiments.py:795/797,
  v22_display.py:779/780, final_verdict.py:215) reads a position from it. For the final build,
  pad the rank to the width of `len(nodes)`.
- **The C11′ 'writes the fluent' key** does not split breakthrough's frame-axiom tie: both tied
  groups (the two sides' moves) write `cell`, so it is a true symmetry.
