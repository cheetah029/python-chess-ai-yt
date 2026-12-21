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
