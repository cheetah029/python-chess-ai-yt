# LABEL_ROUNDS varied (#648, 2026-12-23)

`LABEL_ROUNDS` (6) is how many times 12l refines a statement's content label. It decides the content
ids and which statements count as interchangeable when co-assignment counts are averaged. It had no
variation record. `tools/plan/v23audit/label_rounds.py` varied it at 2c6aa35 on the 18 development
originals, seed 0, grouping only (stage 1).

**Result:** 3, 4, 6, 8, 12 and "until stable" give identical groups on all 18 games, with no
one-statement group. The rewrites and the other seeds were not run for these values.

**Six rounds is not converged.** More rounds still tell statements apart, for example 39 classes at 6
rounds against 62 at 8 on connect_four (90 statements). One round without a new class does not mean
finished: tricks_mini has 76 at both 4 and 6, then 86 at 8. "Until stable" doubles the rounds from 8
until twice as many separate no more statements; it stopped at 8 on 14 games, 16 on connect_four and
race_dice, and 32 on othello4 and peg_solitaire.

This matters for any step that orders statements by label: at 6 rounds, statements that are not
interchangeable can tie, and a tie keeps the written order.
