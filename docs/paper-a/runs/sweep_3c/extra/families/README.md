# Cases of one action read as a shared rule (#653, #648, 2026-12-23)

**Found by blind review of the Royal Chess groups, not by any development check.** An action family is one
rule that several actions share. To find families, V2.3 blanks the action and compares what is left. The
order-free amendment made that comparison exact (up to the order of conditions and variable names). With the
action blanked, a condition such as `distinct(F,FF)` no longer says which argument FF was, so different frame
cases of one action became equal. At 8cf9d2d, Royal Chess's eight `after(cell(...),MOVER,jump_capture(...))`
cases split into two families of 3 with 2 left over, away from the jump_capture group; 12k keeps them together.

**Why no development check saw it:** one-action families exist on the same 73 of 324 development inputs at 12k
and at 8cf9d2d; the exact comparison added only two, both in peg_solitaire unfold_cases. The pins, the
property test, the removal check and the rewording test therefore had nothing to show. Tool:
`tools/plan/v23audit/family_check.py`. Test: `test_cases_of_one_action_are_not_a_family`.

Three rules were measured against 8cf9d2d, under the rule of `../slot_floor/README.md`:

| rule | originals that change | removal | rewording, 5 seeds, better / worse | mean over 306 cells | result |
|---|---|---|---|---|---|
| a family needs two different actions (1b373b4) | 4 | 0 won, 35 tied, 0 lost | 5 / 4 | -0.00005 | rejected: the mean is below 0 |
| one-action statements are a family only without other conditions (0bb4d66) | 0 | not needed | 1 / 0 | -0.0000029 | rejected: the mean is below 0 |
| **one-action statements are no family if another condition uses a variable of the move (b44e2e7)** | 0 | not needed | 1 / 0 | +0.000011 | **adopted** |

- The two-action rule agreed with the reference sheets on all 4 games (main session's reading): the `touched`
  and `vacated` statements of breakthrough5, dobutsu_shogi, drop_shogi_mini and peg_solitaire rejoin their move.
  It was refused by the rule fixed in advance, without an exception.
- The second rule reaches two development inputs: peg_solitaire unfold_cases (+0.0035 at every seed) and
  homestead case_split (about -0.0044 at every seed; counted as no difference because the seeds overlap).
- Royal Chess, seeds 0-2, right / wrong pairs: two-action 7435/2066, 7499/1650, 7440/2241; second and
  third 7409/2066, 7473/1650, 7414/2241. All keep jump_capture whole and have no one-statement group.
- **The third rule was chosen after the second one's scores were known.** It aims at the cause: only a condition
  that uses the move's variables loses its meaning when the action is blanked. It keeps homestead case_split's
  family (five cases of `build(...)` with a constant argument), which the second rule dropped, so that input is
  back to 8cf9d2d's groups at all 5 seeds. It changes one development input against 8cf9d2d.
- With it, the one-action families equal 12k's on all 324 development inputs, and on Royal Chess the three new
  ones are gone.
- Order effects: 0 of 539 cases for the second and for the third rule (13 hand-built games, 10 random,
  peg_solitaire unfold_cases). The two-action rule's order check was stopped when it failed on rewording.
