# Code check: removal rows under two code trees

Used on 2026-12-17 to check that the main branch's code (after #565 and #575) gives the same
removal-check rows as the code that made every V2.3 number (94e5500). Run each script from
the root of the tree being tested.

- `make_texts.py GAME OUT [N SEED]`: the displayed-group removal texts of V2.3 (12i), frozen
  V2.2 and V0. With N and SEED, a fixed-seed sample of N. Needs the V2.3 methods.
- `eval_texts.py TEXTS OUT`: evaluates the texts under this tree, with the reference side built
  fresh and no cache. It also times the reference-side build.
- `final_compare.py OLD NEW`: the accepted comparison (coordinator, 2026-12-17). It ignores
  zero `sees` entries and `scatter.entropy` differences below 1e-12 (#605). Any nonzero `sees`
  or any other differing field fails.
- `plan_count.py GAME`: counts the distinct removal texts for the plain check and the
  equal-count check (#551), and their union, for planning.

**Result:** corridor, nim, tictactoe and othello4 show 0 differing rows (9 entropy last-digit
cases). Homestead is checked in the final run against the cached old rows.

## The code check folded into the final run (2026-12-17)

`cache_compare.py NEW_CACHE GAME` compares every row in the final run's cache with the old
(94e5500) row of the same removal text.

**Where it runs.** Only where the game's description and its reference variants are
byte-identical in both trees. A cached row is keyed by its removal text alone, so on a changed
game an equal text means something else. The first version of the script did not check this
and stopped wrongly on nim; that stop is recorded in `status_B`.
- **Skipped, not comparable** (changed by #583 / #603): tictactoe, nim, corridor, dropthree,
  breakthrough.
- **Compared:** breakthrough5, othello4, montyhall, homestead, kriegtictactoe, kriegmnk_5_5_4.
  Of these, the two Krieg games have no old rows.
- **#582's 7 new games:** no old rows.

**What it compares.** Evaluated fields only. The labels (game, method, procedure, group,
touched, empty, n_relaxed, n_protected) depend on which grouping first produced the text.

**Rules:**
- Zero `sees` entries are ignored; `scatter.entropy` differences below 1e-12 are ignored (#605).
- On a game **without percepts**, any other difference stops the run.
- On a game **with percepts**, #565 makes percepts part of behaviour, so every number may change.
  Such a game is accepted only when it is **proven by percept removal**:
  - `percept_check.py` re-evaluates every shared text on the run's code (3c0d3f6) with the
    percept atoms dropped;
  - the runtime patch is `behaviour.has_percepts = lambda text: False`, so no `sees` is collected
    for the base, the references or any candidate;
  - the reference side is built fresh, with no cache;
  - the result must be byte-identical to the old rows on every evaluated field (exact, all kinds,
    damage_by_rule, rules_broken, n_changed_atoms, scatter, probes, edit_jaccard, validity),
    entropy aside;
  - the same texts evaluated unpatched serve as the positive control.

**Proof for montyhall** (`docs/paper-a/runs/pc_montyhall.json`):
- 22 old rows, all 22 found among the run's texts.
- **Unpatched:** 22 rows differ, 66 field differences (49 (rule × removal) cells, 9
  `n_changed_atoms`, 8 `scatter`; 12 percept atoms in the base). Under the stricter sees-arithmetic
  rule this was 13 cells explained and 45 unexplained (36 `damage_by_rule` / `rules_broken`
  cells, 9 `n_changed_atoms` rows).
- **Patched:** 0 rows differ.

So the montyhall difference is the percept atoms and nothing else.

The two Krieg games have no shared old rows, so there was nothing to compare; kriegtictactoe's
record is `pc_kriegtictactoe.json`.
