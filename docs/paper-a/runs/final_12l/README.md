# The final checks of V2.3 (12l) before the freeze (#653, #648, 2026-12-23)

Method code b44e2e7 on claude/v23-combined. Tools: `tools/plan/v23audit/`. The consensus counts were cached by
their exact input, so a count was reused only for an identical input.

| check | result |
|---|---|
| removal, working first, against 12k (`removal.json`) | 4 originals have other groups than 12k's: nim 1/2/0, corridor 2/4/0, homestead 0/45/0, drop_shogi_mini 0/13/0 (won/tied/lost); the other 14 have 12k's groups. No new loss to any older version |
| rewording, 5 seeds, 306 cells (`rewording.json`) | against 12k 17 better / 284 no difference / **5 worse**, mean +0.0030; V2.2 148 / 154 / 4, +0.0534; C3F 19 / 282 / 5, +0.0032 |
| property test (`prop.json.gz`) | 0 of 900 cases differ (18 games, 5 changes, 10 trials, a new renaming in each); 0 of 36 without the cache |
| reversed order of the standard form (`reversed_order.json.gz`) | 0 of 324 inputs change with statements and names both reversed |
| older methods against e3e9d35 (`older_methods.json`) | 0 of 9,720 cases differ (6 methods, 324 inputs, 5 seeds) |
| value registry | every decision on the traced lines has an entry; 9 are disclosed as never varied |

**V2.3 is better than 12k on average, not on every cell.** The 5 worse cells: light_cycles_3p duplicate -0.099,
nim inline -0.037, nim share_condition -0.034, corridor legal_helper -0.025, homestead extract -0.014. By the
strict verdict (one worse cell loses the game) it is better than 12k on 6 games, equal on 8 and loses 4.

**Which code each run used.** Removal at 8cf9d2d and the property test, rewording and older methods at 0bb4d66.
They hold for b44e2e7: the action families of every original are the same in all three commits; the one input
whose families differ from 0bb4d66's, homestead case_split, was run again at b44e2e7; and the older methods never
enter the amendment's scope. The reversed order ran at b1c8e1a for 234 inputs and on the later code for the rest.

**Tests on this tree:** the V2.3 test files (value registry, order, adversarial, order-free games, measures
registry): 305 passed and 3 failed in the first run. The 3 were the measures registry, which still described
`equal_count.py` before #650; it was updated, and both registries and the equal-count tests then passed (53).
