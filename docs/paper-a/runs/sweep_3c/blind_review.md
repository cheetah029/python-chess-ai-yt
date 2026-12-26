# Blind pairwise review of the two sweep near-misses (#645), 2026-12-22

**Packets:** lgref.bench.v2_review's mechanism, written by `tools/sweep3c/packets.py`:
- study `sweep_<variant>`, under `docs/paper-a/review-v2/`;
- A and B drawn per game by seed;
- folder names are hashes;
- keys kept apart, in `review_keys/`.

They cover the dev games where the variant's groups differ from 12k's, at most 8 per variant.

**Departure, made for speed and disclosed:** v2_review asks for one fresh reviewer per packet.
Here there was one fresh reviewer per variant. It saw a single combined file of that variant's
packets, labelled P1..Pn (`blind/2289c2ab.md`, `blind/f9ea86e7.md`; `blind/map.txt` maps each P
to its packet). The reviewer model was Claude Sonnet, the same model family as the method's
author. The main session decoded the answers with the keys.

| variant | game | preferred | reviewer's main reason |
|---|---|---|---|
| hub cut 6% | dobutsu_shogi | variant | separates turn-taking, the board, repetition and the ending cleanly |
| hub cut 6% | homestead | variant | |
| hub cut 6% | race_dice | tie | |
| hub cut 6% | tricks_mini | 12k | 12k keeps the led-suit persistence with card play |
| shared state ×0.5 | dobutsu_shogi | 12k | |
| shared state ×0.5 | drop_shogi_mini | 12k | |
| shared state ×0.5 | homestead | 12k | 12k keeps borrowing whole |
| shared state ×0.5 | peg_solitaire | variant | the variant puts the unchanged-cells statement with the jump |
| shared state ×0.5 | race_dice | tie | |
| shared state ×0.5 | tricks_mini | variant | the variant keeps the score table with the goals |

**Tally:** hub cut 6%: variant 2, 12k 1, tie 1. Shared state ×0.5: variant 2, 12k 3, tie 1.

My own reading, written before the answers, is in `own_judgement.md`. It agrees with the reviewers
on 6 of the 10 games:
- shared state ×0.5: peg_solitaire and tricks_mini (variant better); homestead and dobutsu_shogi
  (12k better);
- hub cut 6%: dobutsu_shogi (variant better) and tricks_mini (12k better).

It differs on hub homestead (I read it as mostly worse; the reviewer preferred the variant) and
on hub race_dice (I read it as worse; the reviewer called it a tie). It also differs on shared
state ×0.5's drop_shogi_mini and race_dice, which I left undecided.

## Two more reviewers (added 2026-12-22 after the freeze, at the user's question on reviewer count)

These are fresh reviewers on the same combined files: Claude Opus (r2) and Claude Haiku (r3).
Answers are in `blind_answers/`, decoded by `tools/sweep3c/decode_blind.py`.

| game | hub 6%: r1 / r2 / r3 | shared ×0.5: r1 / r2 / r3 |
|---|---|---|
| dobutsu_shogi | variant / variant / variant | 12k / variant / variant |
| drop_shogi_mini | — | 12k / 12k / variant |
| homestead | variant / variant / 12k | 12k / 12k / 12k |
| peg_solitaire | — | variant / variant / variant |
| race_dice | tie / 12k / variant | tie / tie / variant |
| tricks_mini | 12k / 12k / tie | variant / variant / variant |

**All three reviewers together:**
- hub 6%: variant 6, 12k 4, tie 2. By majority, the variant wins 2 games, 12k 1, and 1 has no majority.
- shared ×0.5: variant 10, 12k 6, tie 2. By majority, the variant wins 3 games, 12k 2, and 1 is a tie.

The smallest model, Haiku, gives the variants most of their lead: 5 to 1 on shared ×0.5. Opus alone
gives hub 2-2 and shared 3-2-1.
