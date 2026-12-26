# Should role facts belong to the setup group? (i52, #645, #648, 2026-12-23)

**Not adopted: it loses two removal rules.** Measured on slot value 4 and subject parts 3, under the rule of
`../slot_floor/README.md`. Tool: `tools/plan/v23audit/new_choices.py`.

| version | rewording, 5 seeds, better / worse | cells run | mean | removal, won / tied / lost |
|---|---|---|---|---|
| A: role facts always join setup, with the init statements | 14 / 6 | 238 | +0.0008 | 5 / 98 / **2** (16 games) |
| B: a finished group of only role facts joins setup | 0 / 5 | 136 | -0.0014 | 0 / 52 / 0 (9 games) |
| C: role facts in a finished group of fewer than 3 join setup | 0 / 5 | 102 | -0.0019 | 0 / 33 / 0 (7 games) |

- **A changes 17 of the 18 originals**, adds no one-statement group on them, and has no order effect
  (0 of 539 cases). At 221 cells, when it was decided, the count was already 14 / 6.
- **Won:** nim ending, corridor ending, connect_four ending and lines, light_cycles_3p elimination.
- **Lost:** light_cycles_3p crashing and moving, both also new losses to V2.2.
- **Both losses, the elimination win and every clear rewording loss come from one statement,**
  `legal(P,noop) :- role(P) & ~alive(P)`. In V2.3 it is grouped with the three role facts. Without them it
  joins the movement group, which splits differently under successor_block, duplicate and share_condition.
  Removing that group then also deletes noop: 877 atoms further from the reference change (0.3% for crashing,
  3.4% for moving). That removal breaks the game in both versions. The sheet files noop under elimination.
- **B and C** act after grouping, so under some rewrites they move the role facts and under others not.
- **Not finished when it was stopped:** the homestead removal check, 5 seeds on peg_solitaire (which A does not
  change on the original), drop_shogi_mini, dobutsu_shogi and race_dice, and Royal Chess.

**A direction for a later version:** A matches the paper's own definition, which counts role declarations as
setup, and it would make 12k's step for a lone role fact unnecessary. It needs a better place for a rule like
noop first.
