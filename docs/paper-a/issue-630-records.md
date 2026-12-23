# #630: which development records change

**Since 2026-12-21 the own-play stop is 4 x L** (`issue-630-own-play-stop.md`). Section "At 4 x
L" below is the current answer. The 2 x L sections are kept as first measured.

## At 4 x L (current; `runs/validity_630/records_630_4x.json`)

Every row of all 18 development games was judged again with the 4 x L stop. Every row's text
was rebuilt, and every old verdict reproduced the recorded one.

- **No row changes its validity**, in the removal check, #551 or Experiment 1. Homestead's 40
  rows that changed at 2 x L are back to their recorded verdicts.
- One homestead Experiment 1 row (V0, ownership, group 17) stays invalid, but the defect it
  names is a different state. No score reads the reason, so no number changes.
- kriegtictactoe's targeted state set still loses one state (2,353 -> 2,352). No final-run
  record uses it.
- **So no development record needs rerunning for #630's own-play stop.** Own play now runs
  from 13 moves (montyhall) to 1,297 (race_dice), against 200 before.

## At 2 x L (first measured, superseded)

`tools/plan/records_630.py` (record: `runs/validity_630/records_630.json`), on the V2.3 final run's
records (`.agents/final/out`, made at 3c0d3f6 with the 200-ply limits).

## What #630 changes

1. **The targeted experiments' state set** (`behaviour.state_set`): base games to their natural
   end, targeted variants' games stopped at 2 x L. It is used by Experiment 1 and by the
   rewrite-ablation check. The invariance battery groups only and does not use it.
2. **The validity check's own play**: a candidate's 40 own-play games stop at 2 x L moves of
   the base game, not at 200 plies. Only rows whose candidate reached that step can change:
   valid rows, and rows invalid "by own play". Each such row's candidate was rebuilt from the
   same grouping (every text was found), and its own-play games were played once and judged at
   both stops. A stop only cuts each game's end, so both verdicts come from the same games. The
   old verdict reproduced the recorded one on every row.

## Results, all 18 development games

| game | L | own play: old, new (plies) | rows checked | texts | rows that change | targeted S, old -> new |
|---|---|---|---|---|---|---|
| tictactoe | 9 | 200, 19 | 407 | 47 | 0 | 5,478 -> 5,478 |
| nim | 5 | 200, 11 | 200 | 17 | 0 | 10 -> 10 |
| corridor | 21 | 200, 43 | 734 | 82 | 0 | 182 -> 182 |
| breakthrough5 | 33 | 200, 67 | 699 | 82 | 0 | 5,884 -> 5,884 |
| othello4 | 15 | 200, 31 | 695 | 79 | 0 | 2,777 -> 2,777 |
| dropthree | 12 | 200, 25 | 115 | 15 | 0 | 7,159 -> 7,159 |
| montyhall | 3 | 200, 7 | 128 | 9 | 0 | 34 -> 34 |
| **homestead** | 24 | 200, 49 | 4,840 | 669 | **40** | 6,289 -> 6,289 |
| connect_four | 42 | 200, 85 | 43 | 10 | 0 | (no targeted variants) |
| drop_shogi_mini | 82 | 200, 165 | 341 | 68 | 0 | (none) |
| dobutsu_shogi | 66 | 200, 133 | 336 | 65 | 0 | (none) |
| race_dice | 324 | 200, 649 | 387 | 100 | 0 | (none) |
| tricks_mini | 18 | 200, 37 | 432 | 53 | 0 | (none) |
| light_cycles_3p | 6 | 200, 13 | 230 | 35 | 0 | (none) |
| peg_solitaire | 28 | 200, 57 | 103 | 19 | 0 | (none) |
| breakthrough | 11 | 200, 23 | 578 | 64 | 0 | 994 -> 994 |
| kriegtictactoe | 17 | 200, 35 | 128 | 15 | 0 | **2,353 -> 2,352** |
| kriegmnk_5_5_4 | 47 | 200, 95 | 138 | 14 | 0 | 7,158 -> 7,158 |

## The records that change, and need rerunning

- **Homestead, 40 rows** (every one through own play: the 48-move stop no longer reaches a
  defect that the 200-ply games met, or meets a different one first). 23 rows go from invalid
  to valid. 17 stay invalid with another reason.
  - Removal check (`disp_homestead_*`): V1 (`lgref`) 1 row and V2.0 (`lgref_v2`) 2 rows. The
    removal check's verdicts against V1 and V2.0 on homestead need rescoring.
  - #551 (`egc_homestead`): 4 rows (`lgref|lgref_v23_c3f12i`, `lgref@min`,
    `lgref_v2|lgref_v23_c3f12i` x 2).
  - Experiment 1 (`exp1_homestead_*`): 33 rows (8 each for V2.3, V2.1, V2.2 and C3F, 1 for V0).
- **kriegtictactoe's targeted state set** loses one state (2,353 -> 2,352). No final-run record
  uses it: Experiment 1 runs on 7 games that do not include kriegtictactoe.
- Nothing else changes on the development games. Experiment 1's other games (tictactoe, nim,
  corridor, breakthrough5, othello4, breakthrough) have the same targeted state set and no
  changed row.
- Records made before #627 (V1 to V2.2) read the old limits under `catalog.as_of` and are
  unaffected.

## A trade-off this shows (sent back)

On games with short base games, 2 x L is much shorter than the old 200 plies (homestead 48,
light_cycles_3p 12, montyhall 6). A defect that a candidate meets only later in its own games
is then missed. On homestead, 23 removals become valid that were invalid by such a late
defect. Only race_dice's own play gets longer (649). Whether validity should use a longer stop
than the state set's 2 x L is a decision for the main session.

## Note: memory of long runs of many texts

The engine keeps every compiled description, with up to 256 models each, for the whole process
(`ggp.game._PROGRAMS`). A process that opens hundreds of candidate texts grows with every
text. This run reached 4-5 GB on homestead and drop_shogi_mini until it dropped the programs
after each text. The removal check's own processes have the same pattern. This is reported,
not changed (it is in the engine, `src/ggp/game.py`).
