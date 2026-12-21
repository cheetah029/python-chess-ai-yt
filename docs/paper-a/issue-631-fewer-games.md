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
