# Evaluation settings varied on the development games (2026-12-25)

Every number is from the 18 development games or fewer (named). Nothing here decides anything. No test or held-out game was opened. Rules are written "won to lost" by V2.3. Records are in `.agents/measvar/runs/`, tools in `.agents/measvar/tools/`.

**Which method was measured.** "Final V2.3" is `lgref_v23_c3f12l`. Its commit changed while this ran, so each result names it:

| result | commit of the final V2.3 |
|---|---|
| grouping seeds, losses, V0 draws, position limit, sample of games, atom weights, equal-count rounding, review limit, cases written out | **8c4fac2** (the final commit of 2026-12-25; the method was changed again until 3a4bb62) |
| three-part verdict and the leave-one-out checks | removals and one-statement groups at 8c4fac2; rewording scores at 8c4fac2 for Homestead and at 02faf59 for the other 17 games. **Run `verdict.py` again when `.agents/pairfix/H/inv_*` is complete** |
| agreement scores for rewordings, rewording of V0 and V1 | 245fb3d |
| targeted changes, play-outs | 12k, because the final version has no such records |

**Scripts checked first.** All 108 recorded verdicts of 12k come out the same. Tic-tac-toe, Dropthree and Nim played again from nothing give every recorded rule result. Our seed-0 groups at 245fb3d equal the groups whose removals were played, on all 18 games. Of 901 rewording scores compared with records, 885 are equal; the other 16 are the final V2.3 at 245fb3d against records made at 02faf59 (14 on the two shogis, one on Homestead, one on the small trick game). The other agreement scores pass cases with known answers. Nim's targeted changes for V2.2, run again, give the recorded rows.

| setting | values tried | games | does a verdict or rule winner change? | cost | tool | record |
|---|---|---|---|---|---|---|
| **Grouping seed in the removal check (E50)** | seeds 0 to 4 | 18 against V2.2, C3F and 12k; 17 (no Homestead) against V1, V2.0 and V2.1 at seeds 1 to 4 | **YES, against V2.3.** Only at seed 0 does it lose no rule to C3F and 12k; elsewhere it loses 1 or 2. It wins more than it loses at every seed | seconds for most games (removals already played), 21 min for Homestead | `seed_groups.py`, `play.py`, `seeds_total.py`, `losses.py` | `seed_groups.json`, `seeds/`, `seeds_total.json`, `losses.json` |
| **Three-part verdict (E71)** | the recorded rule and 8 others | 18, against V0 to 12k | **YES, many game verdicts.** The recorded rule is among the harshest on V2.3 | seconds | `verdict.py` | `verdict.json` |
| **Agreement score for rewordings (E65)** | BCubed F1 (recorded); F1 over pairs; overlapping NMI; adjusted Rand index; NMI | 18 at seed 0 (17 against 12k) | Against V0, V1 and V2.2 no. **Against 12k V2.3's lead in the number of rewordings becomes a tie (34 to 34) under overlapping NMI**; its mean stays ahead under all five | about 20 s to 5 min a game and version | `groups.py`, `f1s.py`, `scores_cmp.py` | `groups/`, `groups_245fb3d/`, `scores_seed0.json` |
| **At most 8 cases written out (E64)** | 4 and 16 | the 11 games whose text changes with 4, the 7 with 16; seed 0 | No overall result changes. **With 4, V2.3's lead over 12k shrinks** | 1 s to 2 min per rewording | `case_diff.py`, `groups.py`, `case_cmp.py` | `case_diff.json`, `case_cmp.json` |
| One random draw for V0 (E51) | 5 draws | the 13 games where a draw takes minutes | Totals and some game verdicts move, the leader does not. The recorded draw is the hardest on V2.3 | 0 to 10 min a game | `play.py`, `seeds_total.py` | `draws/`, `seeds_total.json` |
| Game set (E6), one game left out | 18 | 17 at a time | No total changes sign. For 12k one did: see the text | seconds | `verdict.py` | `verdict.json`, `leave_out` |
| 17 rewordings (E63), one left out | 17 | 18 | No | seconds | `verdict.py` | same |
| Rewording of V0 and V1 (E69) | both added | 18 at seed 0 | No: V2.3 is ahead of both | under 30 s a game | `groups.py`, `scores_cmp.py` | `scores_seed0.json` |
| 10,000-position limit (E54) | 1,000; 5,000; 20,000; 100,000 | lower: tic-tac-toe and Dropthree; 20,000 changes nothing; 100,000 changes only 4x4 Othello | **No rule changes its winner** at any limit | 0.5 to 1 min a game; Othello about 2.8 h | `reach_count.py`, `play.py`, `score.py` | `limit/`, `limit.json` |
| Random games that sample a large game (E55; seeds never varied before) | seeds 100 and 101 instead of 0 and 1 | 4: Kriegspiel tic-tac-toe, small trick game, 4x4 Othello, 5x5 Breakthrough | **No rule changes its winner** in 28 comparisons | 1 to 7 min a game | `play.py`, `score.py` | `sampler/`, `sampler.json` |
| All atoms weigh the same (E42, E43) | one kind of atom left out in turn; each kind as a share of its own number | 18 | No overall result changes. Single rules do | 24 s, plus 26 s to size the references | `kinds.py`, `ref_kinds.py` | `kinds.json`, `ref_kinds.json` |
| Targeted changes for V2.0 (E82) | V2.0 added | 5 of 7 (not 5x5 Breakthrough and Homestead) | **No.** 12k and V2.0 tie on all 12 changes | 2 s to 22 min a game | `experiments.py`, `exp1_v20.py` | `exp1/`, `exp1_v20.json` |
| 20 play-outs per rule (E83) | 10, 40, 80; also 200 moves instead of 60 | 4: Nim, Corridor, Breakthrough, tic-tac-toe; V0 to 12k | **No** | 21 to 67 s a game for all five settings | `traces.py`, `traces_sum.py` | `traces/`, `traces_sum.json` |
| Rounding of link weights at an equal count (E79) | 3, 6, 12 and 15 digits instead of 9 | 18, 20 comparisons each | **No.** The merged groups are the same in all 360 | under 2 s a game, 32 s for Homestead | `rounding.py` | `rounding.json` |
| At most 12 comments in a review (E87) | how often 6, 12 or 24 would bind | 18, against V0 to 12k | Not a rerun. Against V2.2, C3F and 12k the 12 bind on Homestead only | seconds | `review_limit.py` | `review_limit.json` |

## The grouping seed (E50) on the final commit, 8c4fac2

Every method was grouped once, at seed 0. Over seeds 0 to 4 the groups of the originals change on 9 of 18 games for V1, on 5 for V2.1, V2.2, C3F and 12k, on 3 for V2.0, and on 2 for the final V2.3 (dice race: four groupings; Homestead: seed 1). Rules won to rules lost by V2.3, both sides grouped at the same seed:

| seed | V1 | V2.0 | V2.1 | V2.2 | C3F | 12k |
|---|---|---|---|---|---|---|
| 0 | 60 to 9 | 52 to 21 | 46 to 3 | 13 to 2 | 13 to 0 | 10 to 0 |
| 1 | 35 to 9* | 32 to 17* | 24 to 4* | 12 to 3 | 11 to 1 | 8 to 1 |
| 2 | 35 to 9* | 32 to 17* | 24 to 4* | 13 to 3 | 13 to 1 | 10 to 1 |
| 3 | 35 to 9* | 32 to 17* | 24 to 4* | 12 to 3 | 11 to 2 | 8 to 2 |
| 4 | 35 to 9* | 32 to 17* | 24 to 4* | 11 to 3 | 11 to 2 | 8 to 2 |

\* Without Homestead, whose V1, V2.0 and V2.1 removals at seeds 1 to 4 were not played. Seed 0 is over all 18 games, so do not compare it with the starred rows.

**The three questions.**
- Dropthree `ending` is **no longer lost**. It is a win at seed 0 and a tie at seeds 1 to 4 against V2.1, V2.2, C3F and 12k.
- Dropthree `lines` is **still lost** at seeds 1 to 4 to those four versions. V2.3 has no match for it at any seed; the others have one at 282 atoms, because at those seeds they put the full-column statements with the lines. Their removal does not leave a working game. At seed 0 nobody has a match.
- Dice race `both_dice` is **still lost** at seeds 3 and 4 to V2.2, C3F and 12k, but only just (303 atoms against 265; removing nothing scores 313). It is a tie at seed 1 and a win at seeds 0 and 2.

So "V2.3 loses no removal rule to 12k or C3F" holds at seed 0 only, and seed 0 must be named wherever it is written. Two of V2.2's rules move the other way: Homestead `loan` is lost at seeds 0 to 2 and a tie at 3 and 4, and Homestead `dog` is won at seeds 1 to 3.

**Every rule lost at any seed.** Numbers are atoms that differ from the rule's own removal (0 is perfect). "No match" means no useful removal touches the rule. For V1, V2.0 and V2.1, Homestead is known at seed 0 only. V0 is not listed (17 rules lost at seed 0).

| against | rule | seeds | V2.3 | the other | the rule itself changes |
|---|---|---|---|---|---|
| V2.2 | dropthree, `lines` | 1, 2, 3, 4 | no match | 282 | 12,412 |
| V2.2 | homestead, `loan` | 0, 1, 2 | no match | 7,984 | 29,521 |
| V2.2 | kriegtictactoe, `no_retry` | 0, 1, 2, 3, 4 | no match | 13,530 | 22,868 |
| V2.2 | race_dice, `both_dice` | 3, 4 | 303 | 265 | 313 |
| C3F | dropthree, `lines` | 1, 2, 3, 4 | no match | 282 | 12,412 |
| C3F | race_dice, `both_dice` | 3, 4 | 303 | 265 | 313 |
| 12k | dropthree, `lines` | 1, 2, 3, 4 | no match | 282 | 12,412 |
| 12k | race_dice, `both_dice` | 3, 4 | 303 | 265 | 313 |
| V2.1 | breakthrough, `far_row_win` | 0, 1, 2, 3, 4 | no match | 240 | 1,470 |
| V2.1 | corridor, `tempo` | 0, 1, 2, 3, 4 | 612 | 406 | 772 |
| V2.1 | dropthree, `lines` | 1, 2, 3, 4 | no match | 282 | 12,412 |
| V2.1 | race_dice, `using_dice` | 0, 1, 2, 3, 4 | no match | 45,850 | 126,604 |
| V2.0 | breakthrough, `far_row_win` | 0, 1, 2, 3, 4 | no match | 1,016 | 1,470 |
| V2.0 | breakthrough5, `far_row_win` | 0, 1, 2, 3, 4 | no match | 15,630 | 20,808 |
| V2.0 | connect_four, `ending` | 0, 1, 2, 3, 4 | no match | 7,659 | 11,579 |
| V2.0 | corridor, `ending` | 0, 1, 2, 3, 4 | no match | 0 | 172 |
| V2.0 | corridor, `tempo` | 0, 1, 2, 3, 4 | 612 | 406 | 772 |
| V2.0 | homestead, `ending` | 0 | no match | 6,080 | 31,059 |
| V2.0 | homestead, `feeding` | 0 | 10,747 | 10,263 | 14,531 |
| V2.0 | homestead, `festival` | 0 | no match | 0 | 4,159 |
| V2.0 | homestead, `wages` | 0 | no match | 2,472 | 4,390 |
| V2.0 | kriegmnk_5_5_4, `no_retry` | 0, 1, 2, 3, 4 | no match | 100,809 | 199,729 |
| V2.0 | kriegtictactoe, `no_retry` | 0, 1, 2, 3, 4 | no match | 13,530 | 22,868 |
| V2.0 | light_cycles_3p, `shared_end` | 0, 1, 2, 3, 4 | 564 | 342 | 790,354 |
| V2.0 | montyhall, `opening` | 0, 1, 2, 3, 4 | no match | 107 | 108 |
| V2.0 | montyhall, `switching` | 0, 1, 2, 3, 4 | no match | 0 | 26 |
| V2.0 | nim, `ending` | 0, 1, 2, 3, 4 | no match | 6 | 10 |
| V2.0 | othello4, `game_end` | 0, 1, 2, 3, 4 | no match | 0 | 1,300 |
| V2.0 | peg_solitaire, `ending` | 0, 1, 2, 3, 4 | no match | 1,270 | 2,491 |
| V2.0 | peg_solitaire, `jumping` | 0, 1, 2, 3, 4 | 14,042 | 12,821 | 89,935 |
| V2.0 | race_dice, `both_dice` | 0, 1, 2, 3, 4 | 265 / 281 / 303 | 142 | 313 |
| V2.0 | race_dice, `larger_die` | 0, 1, 2, 3, 4 | no match | 0 | 171 |
| V2.0 | tricks_mini, `following_suit` | 0, 1, 2, 3, 4 | no match | 0 | 5,450 |
| V1 | breakthrough, `far_row_win` | 0, 1, 2, 3, 4 | no match | 1,312 | 1,470 |
| V1 | breakthrough5, `far_row_win` | 0, 1, 2, 3, 4 | no match | 156 | 20,808 |
| V1 | corridor, `tempo` | 0, 1, 2, 3, 4 | 612 | 422 | 772 |
| V1 | kriegmnk_5_5_4, `lines` | 0, 1, 2, 3, 4 | no match | 3,622 | 32,748 |
| V1 | light_cycles_3p, `elimination` | 0, 1, 2, 3, 4 | 480,951 | 473,680 | 790,509 |
| V1 | light_cycles_3p, `shared_end` | 0, 1, 2, 3, 4 | 564 | 342 | 790,354 |
| V1 | peg_solitaire, `jumping` | 0, 1, 2, 3, 4 | 14,042 | 12,821 | 89,935 |
| V1 | tictactoe, `ending` | 0, 1, 2, 3, 4 | 3,094 | 156 | 5,010 |
| V1 | tricks_mini, `scoring` | 0, 1, 2, 3, 4 | 183 | 0 | 20,571 |

## One paragraph per setting

**The three-part verdict (E71).** The recorded rule calls a game lost if a single rule, a single rewording or one more one-statement group is lost. Eight other rules were computed from the same records. Games better / equal / lost for the final V2.3 (rewording scores partly at 02faf59, see the top):

| rule for the verdict | V0 | V1 | V2.0 | V2.1 | V2.2 | C3F | 12k |
|---|---|---|---|---|---|---|---|
| recorded: no part loses, one wins | 7/0/11 | 9/1/8 | 4/0/14 | 13/2/3 | 10/0/8 | 9/4/5 | 9/4/5 |
| most parts won | 15/1/2 | 9/8/1 | 15/3/0 | 14/3/1 | 18/0/0 | 13/5/0 | 14/4/0 |
| recorded with each part by its net | 15/1/2 | 9/8/1 | 15/0/3 | 14/3/1 | 18/0/0 | 13/4/1 | 14/4/0 |
| removal, then rewording, then groups of one | 15/1/2 | 9/8/1 | 15/0/3 | 14/3/1 | 18/0/0 | 14/4/0 | 14/4/0 |
| rewording, then removal, then groups of one | 15/1/2 | 9/8/1 | 15/0/3 | 14/3/1 | 18/0/0 | 13/4/1 | 14/4/0 |
| net rules won, then net rewordings (no groups of one) | 15/1/2 | 9/8/1 | 9/6/3 | 12/5/1 | 18/0/0 | 14/4/0 | 14/4/0 |
| removal alone, net rules won | 15/1/2 | 9/8/1 | 9/6/3 | 12/5/1 | 8/10/0 | 9/9/0 | 9/9/0 |
| recorded without groups of one | 7/0/11 | 9/1/8 | 4/0/14 | 11/4/3 | 10/0/8 | 9/4/5 | 9/4/5 |
| recorded without rewording | 7/0/11 | 9/1/8 | 4/0/14 | 13/2/3 | 9/7/2 | 11/7/0 | 9/9/0 |

Under every rule that weighs wins against losses, V2.3 is ahead of every version on far more games than it is behind. Under the recorded rule it is not: against V0 and V2.0 it loses more games than it wins, against V1 and V2.2 it wins only one or two more than it loses. **Against V2.2 it does worse under the recorded rule than 12k did** (12k: 14 better, 4 lost), although it wins more rewordings (155 to 7 against 133 to 4) and more removal rules (13 to 2 against 3 to 2), because its few lost rewordings are spread over more games. V0 to V2.1 have no five-seed rewording scores, so their columns rest on two parts. One-statement groups matter only against V2.0 and V2.1 and, in the row "most parts won", little else. The recorded rule was fixed before these results and stays.

**The agreement score for rewordings (E65).** BCubed F1 was the only score used. Four others were computed on the same groupings: F1 over pairs of statements that share a group; normalised mutual information for overlapping groups; and the adjusted Rand index and plain NMI. The last two need groups that do not overlap, so a statement in several groups is there given its set of groups as one label. Rewordings better to worse for V2.3, and mean difference, all games at seed 0, where any difference counts:

| score | V2.2 | 12k | V1 | V0 |
|---|---|---|---|---|
| BCubed F1 (recorded) | 167 to 16, +0.0527 | 39 to 22, +0.0025 | 182 to 30, +0.0750 | 216 to 0, +0.4043 |
| F1 over pairs | 172 to 15, +0.0670 | 47 to 19, +0.0040 | 180 to 29, +0.0806 | 215 to 0, +0.4384 |
| overlapping NMI | 162 to 26, +0.0916 | 34 to 34, +0.0035 | 194 to 18, +0.1440 | 216 to 0, +0.5730 |
| adjusted Rand index | 172 to 16, +0.0737 | 43 to 23, +0.0038 | 182 to 29, +0.1000 | 216 to 0, +0.5703 |
| NMI | 165 to 23, +0.0388 | 36 to 30, +0.0020 | 182 to 29, +0.0462 | 216 to 0, +0.3145 |

V2.3 is ahead of V2.2, V1 and V0 under every score. Its lead over 12k is small, and it depends on the score: 39 to 22 under BCubed, 36 to 30 under NMI and 34 to 34 under overlapping NMI, while the mean stays slightly positive under all. Between 13 and 18 single rewordings against 12k have the opposite winner under ARI, NMI or overlapping NMI. (Homestead is missing against 12k in this table.) Five seeds, as in the verdict, were run only on Nim, Monty Hall, tic-tac-toe and Corridor, with an earlier commit of the final version (`runs/old_code_b25cbb4`); there V2.3 kept its lead over V2.2 (four games) and 12k (the first three) under every score.

**At most 8 cases when a table or helper is written out (E64).** Two rewordings write a small table or helper out as separate cases, for at most 8 cases. With 4 cases the text changes on 11 games, with 16 on 7. Only those rewordings were grouped again; all others keep their score. Rewordings better to worse and mean difference over all 306, seed 0:

| most cases | against V2.2 | against 12k |
|---|---|---|
| 4 | 159 to 20, +0.0515 | 34 to 26, +0.0016 |
| 8 (recorded) | 165 to 17, +0.0527 | 39 to 24, +0.0027 |
| 16 | 166 to 16, +0.0528 | 39 to 23, +0.0028 |

The larger limit changes almost nothing. The smaller one costs V2.3 part of its lead over 12k. On Nim, Corridor and Connect Four this is because nothing is rewritten any more, so both versions score 1. On the two shogis V2.3 really is worse than 12k when helpers of at most 4 cases are written out (-0.044 and -0.042).

**One random draw for V0 (E51).** V0 shuffles V1's groups, and one shuffle was used. Five were played on 13 games (all but light cycles, the two shogis, dice race and Homestead). V2.3 wins 26 or 27 rules in every draw and loses 13, 9, 5, 5 and 5. The recorded draw is the first, the one with the most losses, so the recorded comparison is the least favourable of the five for V2.3. The number of games in which V2.3 loses no rule runs from 5 to 9 of 13, so the verdict on single games does depend on the draw. 12k shows the same (16, 12, 8, 7 and 7 lost).

**The game set (E6) and the 17 rewordings (E63).** Each game, then each rewording, was left out. For the final V2.3 no total changes sign: against V2.2 it keeps 8 to 11 more rules won than lost, 130 to 149 more rewordings, and a mean lead of 0.045 to 0.058; against 12k 8 to 10 rules, 12 to 19 rewordings and 0.003 to 0.004. Against V1 the recorded verdict is 9 games won to 8 lost, so leaving out any won game makes it a tie. For **12k** one result did rest on one game: without Homestead its removals against V2.2 turn from 3 won, 2 lost to 0 won, 1 lost.

**Rewording of V0 and V1 (E69).** Only V2.2 and C3F were compared on rewording. V0 and V1 were added at seed 0 on all 18 games. V2.3 is better on 216 rewordings and worse on none against V0 (mean +0.40), and 182 to 30 against V1 (mean +0.07). By the recorded one-loss rule V1 would still win rewordings on some games.

**The 10,000-position limit (E54).** A game with at most 10,000 reachable positions is examined in all of them; a larger one is sampled by random games. With a limit of 1,000 or 5,000 two development games change (tic-tac-toe with 5,478 positions and Dropthree with 7,157); both are then sampled, on 1,458 and 1,827 positions, and no rule changes its winner against any of seven versions. A limit of 20,000 changes nothing, because no development game has between 10,000 and 20,000 positions. A limit of 100,000 changes 4x4 Othello (62,789 positions); eight sampled games have more than 100,000, and small drop shogi, dice race and Homestead were counted only up to 20,000. Othello was then measured in all its reachable positions (2026-12-27, V2.3's final groups and six older versions, V0 left out): no rule changes its winner against any of the six (`limit_othello4_100000.json`).

**The random games that sample a large game (E55).** Four sampled games were measured again on other random games. No rule changed its winner in 28 comparisons.

**All atoms weigh the same (E42, E43).** The check counts every atom (a legal move, a next position, an ending, a payoff, what a player is told) as one, so many moves could drown a few endings. It was scored again from the records with each kind left out in turn, and with each kind counted as a share of its own number in the game. V2.3 stays ahead of every older version in all six. The largest effect comes from leaving next positions out: 22 to 30 of 153 rules then get another winner against V0 to V2.1, mostly from a win or loss to a tie, and V2.3's wins over 12k fall from 10 to 6. Against V2.2 the recorded 13 to 2 becomes 10 to 0 without next positions, 12 to 2 without legal moves and 11 to 2 without payoffs. A few single rules turn round completely (for example Corridor's `tempo` against V0 without legal moves), so a single rule should not be quoted without this caveat.

**Targeted changes for V2.0 (E82).** V2.0 was left out of Experiment 1 without a recorded reason. On five of the seven games its closest removal is exactly as close as 12k's on all 12 targeted changes, like those of V2.1, V2.2 and C3F; V0 loses all 12, and V1 loses 9 and ties 3. Its absence hid nothing on these games.

**20 play-outs per rule (E83).** Each version's closest removal of a targeted rule is played against the rule's own removal in 20 random games of at most 60 moves. With 10, 40 or 80 games, or 200 moves, none of 90 closest removals changes between "plays exactly the same" and "does not", and the version that plays closer is always the same.

**The rounding of link weights (E79).** When the finer of two groupings is merged down to an equal count, link weights are compared after rounding to 9 digits, so that tiny arithmetic errors do not decide. With 3, 6, 12 or 15 digits every merged grouping is the same in all 360 comparisons. A made-up case with weights 0.0000001 apart confirms that the script does react to the digits.

**At most 12 comments in a review (E87).** No review was repeated. Between the final V2.3 and V2.2, C3F or 12k more than 12 groups differ on Homestead only (53 to 58), so the limit can bind there alone. Against V0, V1 and V2.0 it binds on 13 to 16 games.

## Not varied or not finished, with the reason

| setting | what is missing | measured cost |
|---|---|---|
| Position limit upwards (E54) | V0 on 4x4 Othello at 100,000. The other sampled games have too many positions | the seven other versions together took 2.8 h |
| Grouping seed (E50) | Homestead at seeds 1 to 4 for V2.1 and V2.0 (about 15 removals) and V1 (about 42) | 21 min for 4 removals: about 80 min and 3.7 h |
| V0 draws (E51) | light cycles, the two shogis, dice race, Homestead | about 40 removals a game at 1 to 5 min each: 0.7 to 3.5 h a game |
| Agreement score at 5 seeds (E65) | all 16 games of at most 119 statements, on the final commit | V2.3 about 1.7 h (20.8 min at one seed, times 5), V2.2 and 12k under 1 h together |
| Rewording of V2.0 and V2.1 (E69) | not run | not measured; at most V2.2's cost, 5 seeds under 1 h each |
| Targeted changes for V2.0 (E82) | 5x5 Breakthrough and Homestead | recorded for V2.2 with two processes: 5.5 and 57 min; Othello took 5 times its recorded time here |
| Play-outs (E83) | 5x5 Breakthrough, Othello, Homestead | not measured |
| Sample of games (E55) | peg solitaire, Connect Four, kriegmnk and the five larger games | not measured; each needs all its removals played again |
| Comments in a review (E87) | the reviews themselves | needs new reviewers |
| Random moves, not a strong player (E61) | not tried: no strong player exists for these games | not measured |
| Reference sheets (E23) | no second sheet exists | a person's work |

**The 40 games of the working-game check.** 5, 10, 20, 40, 80 and 160 games were played on 16 of the 18 games (dobutsu_shogi and drop_shogi_mini were not
finished: too much memory). No verdict on a V2.3 removal changes. On homestead one V2.1 removal fails only in its 70th game, and a few verdicts change at 5 to 20 games.
