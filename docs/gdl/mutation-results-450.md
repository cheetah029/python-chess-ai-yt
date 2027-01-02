# Mutation testing of the Repetition Rule's lockstep check (#450)

Requirement (user, 2026-11-28): the engine-vs-GDL lockstep check must be
shown to CATCH a broken rule, with a kill rate per area, the Repetition
Rule and the Tiny Endgame especially.

Tool: `tools/gdl_mutation.py`. Each mutant is a copy of
`docs/gdl/integrated.gdl` with one statement deleted, one body literal
negated, or one legal rule's `~repetition_forbids` guard dropped. Each is
played against the engine in a fresh worker (900 s and 3.5 GB caps).
- **Stage 1:** the repetition scenarios.
- **Stage 2:** every survivor against every scenario of
  `tests/test_gdl_lockstep.py`, plus the static guard check.
- **Later stages:** the remaining repetition survivors against scenarios
  added for them.

Raw results: `.agents/gdl-history-runs/mutationA*.jsonl`.

## Kill rates (encoding A, 669 statements, 2026-12-08/09)

| area | mutants | killed | survived | timed out |
|---|---|---|---|---|
| repetition guard on every legal rule | 50 | 50 | 0 | 0 |
| Repetition Rule statements (step 10) | 119 | 102 | 12 | 5 |
| transitions (`after` rules) | 231 | 140 | 91 | 0 |

## Every Repetition Rule survivor, explained

**Redundant by construction (7): cannot change any legal-move set.**
- `irreversible(...)` for captures, pawn rank changes (moved or
  manipulated), promotions (plain or manipulated), and the boulder leaving
  the intersection (6 statements). They only EMPTY the counts after a turn
  whose earlier states can never recur, because a piece left the board, a
  pawn advanced, a queen appeared, or the boulder left the intersection for
  good. Keeping counts that can never reach 2 again changes no
  `repetition_forbids`.
- `seen_before(ID)` deleted: a state already counted also gets a fresh
  count of 1. The highest count still grows as before, and
  `repetition_limit_reached` reads it, so no limit is reached earlier or
  later.

**The description cannot be played (5 timeouts).** Negating
`frozen_in(...,yes)`, `invulnerable_in(...,yes)`, `armed_in(...,yes)`,
`orth_ray_in` or `diag_ray_in` gives a square two identity values, or
makes a ray relation depend on its own negation. Every state identity then
has thousands of answers and no turn completes. A description broken this
way is not silently wrong: it cannot be used at all.

**Not exercised (5, tracked in #538): the same board reached two ways.**
- `crossing_blocked_in` deleted. Its negation is killed.
- `is_armed_in` deleted / negated.
- The armed-bishop clause of `moved_consulted_in` deleted / negated. (Caught since #664, by `tests/test_moved_flag_exact.py`.)

Each changes a state's identity only when the same board is reached once
with the field set and once without, while every other identity field
agrees. The arming and the moved flag carry overlapping information, so
deleting one is masked by the other unless a third source also consults
the moved flag.

## Scenarios added because of mutation testing

1. **Repetition, every reversible kind of turn:** base-form queen steps,
   knights, bishops, the boulder, sideways pawns, transformations,
   manipulations. The guard on most legal rules was never exercised before
   these.
2. **Identity fields, each with a fixed-cycle policy that STARTS in the
   state white's turn produces:** a frozen piece, an invulnerable knight,
   an armed bishop, a moved flag consulted by a queen and by a knight, the
   boulder's no-return memory, the boulder on the intersection.
   - First design: the cycle started from the initial position, so a black
     king shuffle was always the turn forbidden.
   - The fix: start in the state white's first cycle turn produces (black
     to move), so that state's third occurrence is forbidden for white's
     turn. The design flaw itself was found by debugging a surviving
     mutant.
3. **The same board two ways:** a queen in knight form beside the piece;
   a queen line blocked at the intersection.

## The transition survivors (91)

- **Tiny Endgame `distance_count` and `tiny_endgame_active` (16):** the
  lockstep plays the engine without its Tiny Endgame until the GDL states
  the activation, so these are covered by the activation work.
- **The rest (75):** rare-move transitions (jump captures, promotions,
  manipulated promotions and jump captures, reactive captures and the
  arming they leave), an older coverage gap of the general lockstep check,
  tracked in #538 as its own change.
