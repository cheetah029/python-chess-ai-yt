# Five fixes from reading Royal Chess's groups (2026-12-25). Written before removal, new games, seeds 1-2 and any review
x_move, x_frame, x_legal3, x_single, x_split30 (fixes.py says what each does). Compared with 08bd3af.
Known already, one seed: development rewordings 3 better, 0 worse; only homestead's original groups change (x_single); Royal Chess wrong
pairs 2301 -> 1193, right 7447 -> 5914 (large same-category groups are divided on purpose: the user wants one rule per group).
Two versions of x_legal lost 2 rewordings each and were narrowed; sizes 20, 25, 30, 40 were tried for x_split (20 lost one rewording,
25 changes one more original, 40 gains nothing).
Adopt the set if: no removal lost; new games not more worse than better; five seeds not more worse than better and mean >= 0; order tests 0;
at most 1 of 3 blind reviewers prefers 08bd3af on Royal Chess. If x_single alone causes a loss, adopt the other four.
