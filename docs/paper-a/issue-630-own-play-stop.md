# #630: which own-play stop do the validity verdicts settle at?

`tools/plan/own_play_stop.py` (record: `runs/validity_630/own_play_stop.json`), 2026-12-21.
**Measured only; nothing is applied.** The code still uses 2 x L, pending the user's decision.

## What was measured

- **Rows:** every removal-check row of the V2.3 final run's records (`disp_<game>_<method>.json`:
  V2.3 and the six versions) whose candidate reached the own-play step. Those are the valid
  rows, and the rows invalid "by own play". No other row can change with the stop.
- **Stops:** each candidate's 40 own-play games (seed 7) are played once, to the longest stop.
  The verdict is read at six stops: the old 200 plies; 2, 4, 8 and 32 x L (L the base game's
  longest of 200 random games); and max(200, 2 x L).
- **Check:** the old 200-ply verdict reproduced the recorded one on every row.
- **Rescoring:** the rows were rescored with each stop's validity, by touching and by D(b), V2.3
  against each version. The table compares them with the longest stop.

## Results (16 of the 18 development games)

| game | L | rows | changes at 2x | changes at 4x / 8x / max(200, 2x) / old 200 |
|---|---|---|---|---|
| homestead | 24 | 495 | **3 validity verdicts; 2 rule outcomes** (rule "ending" against V2.0, under touching 28/8/9 -> 27/8/10 and D(b) 38/3/4 -> 37/3/5) | none |
| light_cycles_3p | 6 | 69 | none | none |
| montyhall | 3 | 38 | none | none |
| nim, tictactoe, corridor, breakthrough, dropthree, othello4, kriegtictactoe, tricks_mini, breakthrough5, peg_solitaire, kriegmnk_5_5_4, connect_four, dobutsu_shogi | 5-66 | 20-131 each | none | none |
| race_dice (longest stop 8x: 32 x 324 moves was too long) | 324 | 139 | none | none |

- **Not measured: drop_shogi_mini.** Its candidates' states grow with every move. At 8x (656
  moves) the run reached 5.5 GB, and at 4x the memory watchdog stopped it (5.7 GB, swap +1.3
  GB). In the #630 records survey its 2x verdicts equalled the old 200-ply ones on all 341
  rows.
- Only the removal-check records were rescored. On homestead, 2x also changes 4 rows of #551
  and 33 of Experiment 1 (`issue-630-records.md`).

## Recommendation (not applied)

**4 x L.** It is the smallest multiplier at which the validity verdicts settle on every
measured game. At 4x, every verdict and every touching and D(b) rule outcome equals the
longest stop's (32x, or 8x for race_dice) and the old 200 plies'. 2x is not enough: on
homestead it misses defects that appear late in three candidates' own games, and that moves
one rule's outcome. max(200, 2 x L) also settles, but its 200 is the hand-picked number #627
removed.
