# #631: fewer whole games for long games' removal check

## 1. Plan (2026-12-20, before any result)

**The user's decision (2026-12-20).** Monopoly's removal check would take about 6 days at the
#627 sampler (200 base games of about 2,000 moves each, and 50 games of each of 28 full
variants). Use fewer whole games, each played to its natural end (variant games to the 2 x L
stop), sized so the check takes about 2-3 hours. First test on development games that fewer
games do not change the verdicts. Declare the rule in protocol.md before any held-out run. Do
not run Monopoly's removal check: cost probes only, nothing grouped.

**What fewer games means here.** BASE_GAMES = b and VARIANT_GAMES = v, the first b (seed 0)
and v (seed 1) of the same seeded games, so each smaller setting is a subset of the larger
one. L is the longest of the b base games kept, so the variant stop can shrink with b.

**The development test** (`tools/plan/count_sensitivity.py`): settings (b, v) = (200, 50),
(100, 25), (50, 12), (25, 6), (12, 3) on light_cycles_3p, kriegtictactoe, othello4,
tricks_mini, peg_solitaire, breakthrough5, connect_four, kriegmnk_5_5_4 and race_dice (the
long one). For each, the removal check of the V2.3 candidate and the six versions (streamed,
no cache), scored by touching and D(b): wins/ties/losses against each version, and every rule
whose outcome differs from (200, 50). Homestead, drop_shogi_mini and dobutsu_shogi are left out
for time and memory (another agent runs homestead until about 01:30).

**The cost model** (for choosing b and v): the check's time is about
(references + removals) x |S| x (time per state) + removals x (own-play time), and |S| is
about b x (states per base game) + v x (variants) x (states per variant game). Each term is
measured by a cost probe that groups nothing.

## 2. What a removal check on Monopoly costs, by game count (cost probes, nothing grouped)

Measured on #627's branch (`docs/paper-a/issue-627-sampler-streaming.md` section 4; walks and
reference code only):

| quantity | value | source |
|---|---|---|
| states per base game | 2,277 (455,366 over 200 games) | `cost_monopoly_base.txt` |
| states per variant game | about 2,077 (290,795 over 140 games, 5 per variant) | `cost_monopoly_variants_5games.json` |
| full variants | 28 (29 behaviours with the base) | |
| time per state of one behaviour | 5.8 ms | `measure_refs.py monopoly DIR 3 0` |
| moves per variant game | about 2,994 (419,211 over 140), at about 990 moves/s | the same sample |
| removal texts | not measured (grouping is not allowed); dev games have 1.0 to 1.3 texts per statement (`final-run-plan.md`, section 2), so about 800 to 1,000 for Monopoly's 796 statements | |

So with b base games and v games per variant:

- |S| is about 2,277 b + 28 x 2,077 v = 2,277 b + 58,156 v (plus probes);
- one behaviour takes about |S| x 5.8 ms;
- the reference side takes 29 behaviours; each removal takes one more, plus its own-play games.
  Under #630 those stop at 2 x L, and a candidate's own play is about 40 x 2,994 moves, about
  2 minutes, if candidates play like the reference removals (it was 40 x 200 plies, about 8 s,
  before #630).

| b, v | S | one behaviour | reference side | 800 removals |
|---|---|---|---|---|
| 200, 50 (now) | about 3.36 M | 5.4 h | 6.5 days | far beyond |
| 25, 6 | about 406 k | 39 min | 19 h | about 550 h |
| 25, 1 | about 115 k | 11 min | 5.4 h | about 175 h |
| 20, 0 | about 46 k | 4.4 min | 2.1 h | about 85 h (60 h of it behaviours, 27 h own play) |
| 5, 0 | about 11 k | 1.1 min | 32 min | about 42 h |

**So "about 2-3 hours" fits Monopoly's reference side at about 20 base games and no variant
games, not its removal check.** With 800 to 1,000 removal texts, no game count gives a check of
2-3 hours: even with almost no states, own play alone (40 games of a candidate up to
11,058 moves, #630) costs about 27 hours. This is sent back as a trade-off (section 4).

## 3. Development evidence: do fewer games change the verdicts? (2026-12-21)

`tools/plan/count_sensitivity.py` (records: `runs/games_631/*.json`). For each setting, the
removal check of V2.3 against the six versions, streamed, scored by touching (the main
measure) and D(b). The cells count rule outcomes that differ from (200, 50), over the 12
comparisons (six versions x two measures). Seconds are wall clock; two cells (peg_solitaire
200:50, race_dice 25:6) include a stretch when the machine slept.

| game | 200:50 | 100:25 | 50:12 | 25:6 | 12:3 |
|---|---|---|---|---|---|
| light_cycles_3p | 1,551 states | 821: 0 of 72 differ | 414: 0 | 159: 0 | 88: 0 |
| kriegtictactoe | 2,895 | 1,528: 0 of 55 | 795: 0 | 414: 0 | 186: 0 |
| othello4 | 2,934 | 1,601: 0 of 60 | 860: 0 | 462: 0 | 246: 0 |
| tricks_mini | 5,426 | 2,829: 0 of 96 | 1,436: 0 | 737: 0 | 386: 0 |
| peg_solitaire | 6,728 | 3,409: 0 of 36 | 1,730: 0 | 880: 0 | 437: 0 |
| breakthrough5 | 6,986 | 3,526: 0 of 60 | 1,813: 0 | 909: 0 | 457: 0 |
| connect_four | 7,234 | 3,692: 0 of 30 | 1,810: 0 | 937: 0 | 504: 0 |
| kriegmnk_5_5_4 | 8,844 | 4,413: 0 of 60 | 2,221: 0 | 1,123: 0 | 545: 0 |
| race_dice | 34,599 | 17,345: 0 of 132 | 8,623: 1 of 132 | 4,349: 1 of 132 | 1,886: 11 of 132 |

- **Touching, the main measure: no rule outcome changes down to (25, 6) on any of the nine
  games.** At (12, 3), race_dice's touching against V2.1 changes on one rule (`both_dice`:
  wins/ties/losses 1/4/6 become 2/3/6).
- **D(b):** at (50, 12) and (25, 6) the same race_dice rule changes (`using_dice` against
  V2.2: 1/10/0 becomes 0/11/0). At (12, 3) race_dice's D(b) changes on 10 rules (against V2.0, V2.1 and V2.2; against
  V2.1, 2/7/2 becomes 8/1/2).
- So (25, 6), one eighth of the games, is the smallest tested setting at which the main
  measure never moves. D(b), reported for reference, moves on one rule there.

## 4. Which held-out games would need fewer games, and the open trade-offs

Estimates from cost probes that group nothing (`issue-627-sampler-streaming.md`, section 4).
Removal texts are not counted, because counting them would mean grouping. Development games
have 1.0 to 1.3 texts per statement. One behaviour costs |S| x (time per state); a removal
costs one behaviour plus its own play. Own play is a few seconds except on Monopoly (about
2 minutes under #630). At 25/6, |S| is about one eighth of 200/50.

| game | statements, texts | 200/50: one behaviour | reference side | removals | 25/6: one behaviour | reference side | removals |
|---|---|---|---|---|---|---|---|
| property_mini | 219, 220-285 | 12.5 min | 3.1 h | 46-59 h | 1.6 min | 24 min | 6-8 h |
| gardner_minichess | 300, 300-390 | 9.7 min | 2.3 h | 48-63 h | 1.2 min | 17 min | 6-8 h |
| yahtzee | 262, 262-340 | 8.1 min | 2.0 h | 35-46 h | 1.0 min | 15 min | 4.4-5.7 h |
| monopoly | 796, 800-1,000 | 5.4 h | 6.5 days | about 4,300 h or more | 39 min | 19 h | 550-680 h |

For scale, the dev final run's most costly game, homestead, took 24 h of removals (85,657 s,
`final-run-plan.md`), and race_dice 1.75 h.

**Trade-offs sent back to the main session (not settled here):**

1. **The cost bound.** With a bound near homestead's 24 hours, property_mini, gardner_minichess,
   yahtzee and Monopoly would all be listed. With a bound of about 100 hours, only Monopoly
   would be.
2. **Monopoly is still too costly at 25/6** (19 h of reference side, about 550 h of removals). A
   check of about 2 to 3 hours is out of reach at any game count, because Monopoly has about
   800 to 1,000 removal texts. The options:
   - fewer variant games than 6 for Monopoly; 25/1 and 25/0 are being tested on the dev games
     (section 5);
   - fewer base games than 25, where race_dice's verdict already moved at 12/3;
   - leave Monopoly's removal check out of the held-out results and report its other
     measures;
   - run it over several days.
3. **#630's own play on Monopoly.** 40 candidate games of up to 11,058 moves each, about 2
   minutes per removal, about 27 hours over 800 removals. Fewer own-play games for long games
   would be a separate declared rule.

## 5. Fewer variant games: 25/1 and 25/0 (2026-12-21)

The same nine games, the same scoring, with 25 base games and 1 or 0 games per full variant
(0: the probes and the base games only). States at 25/1 and 25/0: light_cycles_3p 66 and 41,
kriegtictactoe 275 and 252, othello4 304 and 266, tricks_mini 477 and 413, peg_solitaire 623
and 569, breakthrough5 465 and 375, connect_four 572 and 489, kriegmnk_5_5_4 735 and 658,
race_dice 3,002 and 2,719.

- **Touching: no rule's outcome changed on any of the nine games**, at 25/1 or at 25/0.
- D(b): only the same race_dice rule as at 50/12 and 25/6 changed (`using_dice` against V2.2).
- So on the development games, the base-game count is what matters: 25 base games kept every
  touching verdict, with or without variant games. At 12/3, race_dice moved; 12/0 was not
  tested.

For Monopoly, 25/0 is about 57,000 states, about 5.5 minutes per behaviour: about 2.7 h of
reference side, and about 100 h of removals at 800 texts (about 73 h of behaviours and 27 h of
own play). It is still far over 2-3 hours. 25/0 is not declared: dropping the variant games is
a further choice for the main session (section 4).

## 6. Decided (2026-12-21, main session, from sections 3-5)

The cost bound is 24 hours: about homestead's removal-check cost, the longest dev game. Every
game whose full removal check is estimated over it is listed. **property_mini,
gardner_minichess and yahtzee** go on `FEWER_GAMES` at 25/6. **Monopoly** is over the bound but
is held for the user's decision and is not listed.
