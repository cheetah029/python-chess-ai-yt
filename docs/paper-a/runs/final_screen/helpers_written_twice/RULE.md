# A helper written twice is read once: rule for the review of Royal Chess, written before any answer

- **What changed.** Helpers whose definitions say the same are read as one before grouping (`without_copies`). None of the 18 development
  originals and none of the 8 new games has such helpers. Royal Chess has some: `same_file`/`same_rank` of a square with itself,
  `sweep_path`/`los_orth_ray`, `friend_at`/`jumped_is_friend_or_boulder`, `enemy_at`/`jumped_is_enemy`.
- **Question.** Which of the two groupings of Royal Chess (seed 0, only the groups that differ) better has one human-level rule per group?
- **Reviewers.** Three models (Sonnet, Opus, Haiku), blind to which is which and to why they differ; sides drawn at random.
- **Rule.** Adopted if at least two of three prefer the new grouping or call it equal. Otherwise the step is limited or taken out.

## My own evaluation, not blind, written before the answers

**New is better, not everywhere.**
- Better: a friend or boulder on a square is one idea, now one group; the same for an enemy on a square; the path of a sweep with its
  "except" version and the rook's line of sight; the king's step without a statement about the bishop's memory; that statement with
  the rest of the memory; the tiny endgame rule with its own arithmetic in one group of 43 (large, but one rule of the rulebook).
- Worse: the knight's step joins the table of rank distances but not of file distances (before, both tables stood apart from it); `manipulable_target`
  joins the squares after a move; three facts on which pieces count in the tiny endgame stand apart from the squares they count.
- Against the rulebook's headings, seeds 0 to 2: F 0.371, 0.359, 0.357 against 0.352, 0.367, 0.357: one seed better, one worse, one the same.

## Result

A was the old grouping, B the new one. Sonnet: old. Opus: new ("narrowly"). Haiku: new. **Two of three, so adopted by the rule above.** The step stays disputed, not settled:
all three name the same fault, which my own evaluation had counted as a gain: the tiny endgame rule and its arithmetic are now one large group (43 statements)
where they were two of 26. Listed in `../weaknesses.md`.
