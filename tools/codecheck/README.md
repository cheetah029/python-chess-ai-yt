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
