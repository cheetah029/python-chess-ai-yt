# A helper with one rule and one use is read inside its user: rule, written before the review and the five-seed run

- **What changed.** A helper with one rule, used once as one condition beside others, is read inside the rule that uses it before grouping, and is put in that rule's group.
- **Why.** The rewording `extract` pulls conditions out under a name; race_dice lost 0.041 by it against 12k, the largest loss left. Moving such helpers after the grouping had failed five times.
- **Known before.** Seed 0 against the version without it: 7 better, 3 worse of 187 small-game rewordings, mean +0.0010; race_dice `extract` +0.069; homestead, both shogis and race_dice better on
  average (+0.006, +0.007, +0.002, +0.004); new game kilnyard +0.007. Four development originals change: tricks_mini, dobutsu_shogi, drop_shogi_mini, homestead. Removal: no change on the first three.
  Royal Chess against the rulebook, seeds 0 to 2: F 0.357, 0.354, 0.357 (before 0.350, 0.359, 0.357).
- **Rule.** Adopted if (a) over the 12 verdicts (four games, three reviewers) at least as many are for the new grouping as against it, (b) no removal rule is lost that was won or tied against
  V2.2, C3F or 12k beyond as many gained, and (c) over five seeds on all 18 games more rewordings are better than worse, with a mean of at least 0. Otherwise taken out.

## My own evaluation, not blind, written before the answers

- **homestead: new, clearly.** Harvesting is one group with its permission, its bonuses and its effects; before, they were with the round and season tables.
- **tricks_mini: new, slightly.** Ranks and suits are two tables.
- **dobutsu_shogi and drop_shogi_mini: old, slightly.** What a capture adds to the hand belongs with the hand; now it is with the moves, in a group of 20 and 31.

## First form: failed the rule

The first two reviewers (Sonnet, Opus) agreed on every game: new on homestead, old on both shogis and on tricks_mini: 2 for, 6 against, so (a) could no longer be met. The third was not asked.
The author's evaluation was the same but for tricks_mini. Removal: no rule won or lost against any version changes on the four games.
The causes: in the shogis a helper that reads the move ("what a capture takes") was read inside "what a capture gains", which so became part of the move; in tricks_mini "a card is a rank and a suit"
is a table, not a condition of its user.

## Second form, and its rule, written before its review

- A helper that reads the move stays, and so does one that depends on neither the position nor the turn. Only homestead changes now, exactly as in the first form.
- Seed 0 against the version without the step: small games 3 better, 2 worse of 187 (breakthrough `extract` -0.044, othello4 `share_condition` -0.024), mean +0.0002; race_dice `extract` +0.058; homestead mean
  +0.006, shogis +0.003 and +0.001; kilnyard +0.007. Royal Chess changes at all three seeds: F 0.354, 0.353, 0.354 (before 0.350, 0.359, 0.357).
- **Rule.** Adopted if at least two of three reviewers prefer the new Royal Chess groups or call them equal, homestead keeps its majority, and (b) and (c) above hold.

### My own evaluation of Royal Chess, not blind, written before the answers

**New, slightly.** Better: which square a knight jumps over, the knight's step, and which pieces a knight's jump can capture are each one group, no longer mixed with half of the distance tables; what counts as a tiny
endgame is complete, with the count of pieces; "the queen in royal form is alive" is with losing the game. Worse: the number table has gone to the repetition rule; the squares' ids and the list of other pieces are
one group; two permissions are with "an enemy can reach this square".

## Result: refused

All three reviewers prefer the old Royal Chess groups; the author had slightly preferred the new ones. They name the same faults: the turn counter in the repetition rule, the royal queen among the bookkeeping of
touched squares, ids of squares with piece lists. The five-seed run was stopped and nothing of this step is in the method. race_dice `extract` stays below 12k: this fix would cost Royal Chess.
