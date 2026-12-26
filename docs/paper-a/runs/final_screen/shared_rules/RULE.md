# Decision rule for "a family shared by most moves keeps its group" (t_shared), written 2026-12-25 before any blind review
A family (statements that say the same thing for different moves) comes before a statement's own move only when at least 3 moves,
and more than half of the game's moves, share it. Compared with 6a4ee6d (no family comes first).
Known already: no family is kept in any of 972 groupings of the 18 development games and their 17 rewordings, so no development
result can change. Royal Chess, seeds 0-2: right pairs +10 each, wrong pairs -463 each; one statement (the general step
next(F) :- does & after(F)) ends alone, an exact tie. The threshold was found by reading Royal Chess and homestead: the development
games do not support or oppose it.
Adopt only if ALL hold:
1. Order test of the committed code 0 of 900, and Royal Chess unchanged when its statements are reordered.
2. The eight new games: no game worse.
3. Three blind reviewers on Royal Chess (A/B at random, no names or scores): at most 1 of 3 prefers 6a4ee6d.
If any fails, 6a4ee6d stays and both results are disclosed.

## Result of round 1 (t_shared): NOT ADOPTED
Condition 3 failed (2 of 2 reviewers preferred 6a4ee6d; the third was not asked) and so did condition 2 (kilnyard -0.0128).
Reviewers' reason: the lines that keep other squares unchanged end in three mixed groups. The tidy groups were the ones about one state.

## Round 2: t_owned, written before its new-games scores and its review
As t_shared, and the family holds EVERYTHING each of its moves says about that fluent. Known already: it keeps a subset of t_shared's
families, so nothing changes on the development games; Royal Chess seeds 0-2: right -1 each, wrong -283 each, one statement alone.
Same conditions as above, with three new reviewers. This is the second design after seeing a review, so a narrow win is weak evidence:
no third design will be tried on these reviewers' reasons. If it fails, 6a4ee6d stays.

## Result of round 2 (t_owned): review 3 of 3 for it, but condition 2 FAILED (kilnyard -0.0128), so not adopted as it stood
kilnyard's family is changes(P,R), a helper that says what a move does not leave alone (homestead's alters is the same kind).

## Round 3: t_rule = t_owned, and the family sets the state (its statements are `next` rules)
Written before running it. The reason is the kind of statement, seen on homestead before any new-games score, but it was added after seeing
kilnyard's score, so the new games are no longer an independent check of it. Adopted if Royal Chess gives exactly t_owned's groups at
seeds 0-2 (then round 2's reviews hold for it), the eight new games equal 6a4ee6d's, no development input changes, and the order tests pass.
