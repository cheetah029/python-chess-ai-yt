# What had been left alone, examined (V2.3 after its first freeze was lifted; #648, #660)

V2.3 was frozen on 2026-12-26 at 06:20 (ad43cf8) and unfrozen at 12:23 by the user, before any test or held-out result of
the runs was read. The reason: two Royal Chess groups were known to be mixed, nobody had asked why, and when asked, the
cause and a small general fix were found within an hour. Everything seen but not examined to its cause was then listed and
worked through. The rule since: a flaw is closed only with a checked cause and the fixes tried.

**Test and held-out games.** Between 12:07 and 12:17, while the freeze still stood, a trial step was asked on these games
for one thing only: do the groups change, yes or no (yes on skirmish and, for a wider form that was refused, on eight others). No
answer sheet and no result was opened, and nothing was chosen by it. After 12:23 no V2.3 was run on them.

## The steps that came out of it (pieces 14 to 18 of `lgref/identify/v23_order.py`)

| piece | what was wrong | found through |
|---|---|---|
| 14 `alike_values` | "move in any direction" written as four rules made each direction a subject of its own, and the number table went into all four groups | light_cycles_3p `case_split`, the lowest of all 306 rewording scores |
| 15 `players_with_setup` | the list of the players was in the group about how the game ends, so deleting that rule deleted the players | the recorded reasons of the lost deletion comparisons (`roles changed: [...] -> []`) |
| 16 `strangers_home` | a helper sat in a group that neither uses it nor is used by it | Royal Chess: "which pieces a queen may manipulate" with the marks of what just moved |
| 17 `serve` | "occupied, but for one square" sat with captures, though only the bishop's teleport check uses it | the user's question about the mixed groups |
| 18 `within_their_user` | conditions pulled out of a rule under a name changed what looks alike | race_dice `extract`, V2.3's largest loss to C3F |

Seeing through mere names (`_mere_names`), and counting a rule written in several statements as one (`_one_rule`), are part of 15 to 17.

## Tried and refused on the way

| form | why refused |
|---|---|
| any helper with one user goes to it | four small rewordings -.025 to -.037 |
| the same for helpers of two rules or more, denied or not | drop_shogi_mini, four rewordings to -.016 |
| a stronger link between a helper and its one user, x2, x3, x6, x12 (noted on 12-25 as "started and not finished") | race_dice `extract` +.06 at x6, but 13 small rewordings worse; at x2 5 worse, 1 better |
| pulled-out conditions always read inside | Royal Chess regrouped: the turn counter with the repetition rule, turn order with what may be manipulated |
| only the ones that drifted read inside | most of the gain lost |
| two equal pulled-out conditions kept apart | `duplicate` -.09 on drop_shogi_mini |
| the players moved before lone statements are placed | light_cycles_3p lost two deletion rules |
| players who are a group of their own left there | the gain on `share_condition` lost, and the paper's definition says setup |

## Corrections of what had been written

- "Two rules' equal pulled-out conditions: one of the two rewordings must lose" was wrong.
- "2 mixed groups on Royal Chess, 4% of the statements" rested on one reader for each group; a "0 mixed" of 12:20 on this
  day rested on one seed. The final reading has three readers and all three seeds (below).
- The deletion test of the first freeze used the old 200-move sampler on 11 of the 18 development games, for every version
  alike. `lgref-v23-freeze.md` had declared a re-measurement. It is done here.

## Reviews of the code

Two independent AI reviews: 13 faults in the first draft (a crash on a compound action value; an order-dependent pick; stale
candidates), 9 in the second. All repaired with tests (`lgref/tests/test_v23_unexamined.py`), except that near-copies are
recognised only when both list their arguments in the same order (older than these steps; open).

## Royal Chess: is any group mixed?

Rule written before the answers: mixed if two of three blind readers (Opus, Sonnet, Haiku) say so; every different group of seeds 0, 1
and 2; each reader another order; told that all effects of one kind of move are one rule, as the method is built.

| version | seed 0 | seed 1 | seed 2 |
|---|---|---|---|
| before pieces 16 and 17 took their final form | 2 | 2 | 3 |
| final (78 groups) | 0 | 0 | 0 |

In the final reading Opus and Sonnet called no group mixed; Haiku three (tiny-endgame arithmetic with its position test, twice;
the turn counter with the table of successors). Readers vary: the two groups that were mixed for two of three in one reading had one
vote each in the reading before.
