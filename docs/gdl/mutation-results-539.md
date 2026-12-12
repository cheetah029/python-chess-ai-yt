# Mutation testing of the Tiny Endgame activation (#539)

Same tool and method as `docs/gdl/mutation-results-450.md`
(`tools/gdl_mutation.py --kind step11`). A step-11 statement is one first
written in step 11, plus the rules of the two relations the build adds
for fluents whose update reads the position after the turn
(`distance_count_after`, `tiny_endgame_active_after`).

- **Stage 1:** the five Tiny Endgame scenarios, 3 seeds each.
- **Stage 2:** every survivor against every scenario of
  `tests/test_gdl_lockstep.py`.
- **Then:** each remaining survivor was explained, and the tests were
  strengthened until it was killed.

Raw results: `.agents/gdl-history-runs/mutation539_s*.jsonl` (local).

## Kill rates (772 statements, 2026-12-09/11)

| | mutants | killed |
|---|---|---|
| stage 1 (Tiny Endgame scenarios) | 229 | 209 |
| stage 2 (every scenario) | 20 | 11 |
| after the strengthened tests | 9 | 7 |
| **survive** | | **2** |

## The 9 stage-2 survivors, and what killed them

- **The counter tables at high values** (`tiny_num(5)`, `tiny_num(7)`,
  `tiny_succ(6,7)`, `tiny_inc(7,7)`, 4 mutants).
  - They only matter for counts no qualifying position reaches: any
    counter of 5 or more already breaks the total or the balance.
  - So no game can show them. They are caught instead by
    `test_every_count_combination_follows_the_rulebook`, which checks all
    8^4 counter values against the rulebook's formula, and by
    `test_the_counter_tables_are_complete`.
- **`tiny_counted` with its last condition negated** (`~distinct(C,none)`,
  1 mutant).
  - It survived because the fast reasoner compiled a negated `distinct`
    as "always true". That was an old reasoner bug, fixed in its own
    change (#540).
  - It is now caught by `test_one_count_answer_per_state`.
- **The squares of a jump capture and of a reactive capture**
  (`turn_squares(jump_capture...)`, `turn_squares(reactive_capture...)`,
  2 mutants).
  - They change the royal distance only when a ROYAL piece makes the
    capture: the royal queen in knight or bishop form. The rule must also
    stay on after the capture.
  - The new scenario `tiny_rare_captures` arranges exactly that: the
    royal queen, transformed, among enemy rooks (Q vs R + R stays
    balanced after one capture), and no ordinary captures first.
  - Seeds 0 and 4 kill them.
- **Manipulated jump captures** (`turn_squares(manipulate_jump_capture...)`,
  `capture_turn(manipulate_jump_capture...)`, 2 mutants): **survive.**
  - The rulebook allows this capture only through a double manipulation
    (each player manipulating the other's piece in turn), with a knight
    left beside the moved piece. No scenario reaches it while the rule
    is on.
  - Tracked with the other rare-move gaps in #538.

## Scenarios and tests added because of mutation testing

1. `tiny_rare_captures` (lockstep, 6 seeds).
2. `test_every_count_combination_follows_the_rulebook` and
   `test_the_counter_tables_are_complete`.
3. The fast reasoner's negated `distinct` (#540).
