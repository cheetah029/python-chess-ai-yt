# Does V2.3 give the same groups however a game is written? (#648, #653, 2026-12-23)

Tools: `tools/plan/v23audit/order_free_check.py` (nine hand-built games, a generator of random ones),
`hidden_picks.py` (the same with the standard form replaced by the game as written, which shows a step
that takes the first of several equals), `scope_check.py` (nothing order-free runs with the scope closed).
A case is one regrouping after shuffling statements, conditions, or-branches or the arguments of
distinct, or renaming variables or names. "Different" means some statement's group-mates change.

| method code | games | cases | different |
|---|---|---|---|
| 2c6aa35, no standard form | 9 hand-built | 287 | 16, on 3 games (same_shape_conditions, distinct_arguments, stub_chain_by_name) |
| 2c6aa35 | random 0-28, partly run | - | random_21, random_24 and random_28 differ |
| ff60e5a | 9 hand-built, 40 random | 287 + 473 | 0 |
| 4a7499b | 9 hand-built, 40 random | 287 + 473 | 0 |
| 3b27ba6, standard form off | 9 hand-built, 14 random | 314 | 2, on stub_chain_by_name (a first caller's reading) |
| 5e2a425 | 9 hand-built, 15 random | 535 | 0 |
| 5e2a425, standard form off | 9 hand-built, 40 random | 698 | 0 |
| 5e2a425 with slot value 3, and with 4 | 9 hand-built, 10 random, nim, corridor | 468 each | 0 |

The property test on the development games (18 games, 5 changes, 10 trials) is rerun on the final commit.
Its first result, "0 of 900" at 1e1d07c, overstated what it tried: the renaming ignored its seed, so each
game's 10 renaming trials were one renaming, also inside "all". It is not quoted any more.
