# Tiny Endgame activation in the GDL: design note (#539, 2026-12-09, before code)

The rule as RULEBOOK.md states it (verbatim reading, rulebook read in full).

- **Activation.** The rule applies when ALL of these hold:
  - no pawns remain;
  - 6 or fewer non-king, non-neutral pieces (boulder excluded, kings ignored);
  - the position balances under the cancel-queens + 1-to-2 valuation.
- **The valuation.** Q_W and Q_B are the queen counts, royal or promoted, in
  any form. N_W and N_B are the non-king, non-queen counts. Let
  r = |Q_W − Q_B|; M is the side with more queens (white if equal), L the
  other. Then:
  - if r ≥ 1, balanced iff r ≤ N_L − N_M ≤ 2r;
  - if r = 0, balanced iff N_M = N_L.
- **Counts.** One count per royal distance 1..14, measured on the position
  that results from each turn.
  - On first activation, the current distance's count is 1.
  - After every non-capture turn, the resulting distance's count is
    incremented.
  - After a capture (a king taking the boulder included), all counts reset;
    if the rule still applies, the resulting distance's count is 1.
- **Limit.** A non-capture turn that would push the resulting distance's
  count above 3 is illegal. With no legal turn, the player loses.

Differences from standard chess: no such rule exists there. Standard chess
has no distance counts, no cancel-queens valuation and no draws by material.
Here there are no draws at all; the rule forces a decision.

## The engine is the reference (`src/board.py`, `src/engine.py`)

After every turn: transformation, ordinary or manipulated move, jump
capture, reactive capture, or promotion.

| state before | turn | after |
|---|---|---|
| active | non-capture | count[resulting distance] += 1 |
| active | capture (incl. king takes boulder) | all counts 0; if the RESULTING position qualifies, count[resulting distance] = 1, else inactive |
| inactive | any | if the RESULTING position qualifies: active, all counts 0, count[current distance] = 1 |

`is_tiny_endgame` counts:
- pawns: any pawn means the position does not qualify;
- kings: skipped;
- the boulder (colour none): skipped;
- queens, royal or promoted, in any form (a transformed queen is still a
  queen);
- everything else (rooks, knights, bishops) as "non-queen".

## What the GDL has now, and what is missing

- **Present (#389):** the limit (`tiny_endgame_forbids` on every legal
  rule), the non-capture count update, the capture reset, and the royal
  distance after a turn.
- **Missing:** the activation test itself. `counts_at_least_7` and
  `cancel_queens_valuation_balanced` are undefined, so
  `tiny_endgame_position` never holds. Where it is used, it reads the
  position BEFORE the turn, but the rule measures the position after it.
  The two can differ after a capture, or when the last pawn promotes.

## Design

1. **The position is a parameter.** Every new predicate takes a state S and
   reads `holds(S, cell(F, R, C, P))`. This is the same `holds` the
   Repetition Rule uses: `now`, or `after_turn(ROLE, MOVE)` for a candidate
   turn. Since #533 every transition is stated once as `after(F, ROLE, MOVE)`,
   so the position after the turn made is available with no copied rules.
2. **No pawns:** `pawn_in(S)` holds if some cell holds a pawn;
   `pawnless_in(S)` is its negation.
3. **Counting without duplicate answers** (the lesson of #533, where 65,536
   duplicate derivations came from symmetric adjacency):
   - Fold over the 64 squares in a fixed order: `id_next_square/4`, 63 facts,
     a1, b1, ..., h1, a2, ..., h8.
   - Four counters (white queens, black queens, white non-queens, black
     non-queens), each capped at 7 with a capped successor table
     `tiny_inc/2` (0→1 ... 6→7, 7→7).
   - Each square contributes through exactly one of five cases (queen
     white/black, non-queen white/black, nothing), so every fold step has
     exactly one answer.
   - A test counts the answers.
4. **Total ≤ 6, from the four counters,** with a small sum table over
   0..7. Each counter is capped, so the arithmetic stays bounded.
5. **The balance:** `tiny_minus/3` (A − B = D for 0 ≤ B ≤ A ≤ 7) and a
   comparison table, following the rulebook's two cases literally. White is
   M when Q_W ≥ Q_B.
6. **`tiny_position_in(S)`** is pawnless + total ≤ 6 + balanced.
7. **Activation and re-initialisation** read
   `tiny_position_in(after_turn(ROLE, MOVE))` for the turn actually made:
   - the generated `tiny_endgame_active_after(ROLE, MOVE)` rules;
   - `just_activated`;
   - the capture re-init.

   Each is changed from the "before" position to the "after" position,
   exactly as in the engine table above.
8. **Stay stratified.** No relation may depend on its own negation, even
   through others. The activation test reads the after-turn position with
   negations ("no pawn", "nothing counted here"), and that position comes
   from `after`. So a count update that reads it cannot itself be an
   `after` rule: `after` would depend negatively on `after`.
   - The build therefore gives every fluent whose update reads the
     after-turn position (through `holds` / `after_turn`) its own
     candidate-turn relation `<fluent>_after(..., ROLE, MOVE)`, plus one
     bridge to `next`, as it already does for the two zero-argument
     fluents.
   - The rule is mechanical, decided by dependency, never by name.
   - A test checks the integrated description is stratified.
9. **Remove the sketch's undefined placeholders.** Keep the step file
   readable, with the rulebook formula quoted beside the rules.

## Tests

- **Unit, hand-built positions with known answers:**
  - K+Q vs K+R+R balanced (r = 1, diff 2);
  - K+Q vs K+R balanced (diff 1);
  - K+Q vs K+R+R+R not balanced (diff 3 > 2);
  - K+R vs K+R balanced (r = 0);
  - K+R+N vs K+R not balanced;
  - 7 non-king pieces does not qualify;
  - any pawn does not qualify;
  - a transformed royal queen and a promoted queen each count as queens;
  - the boulder is not counted.
- **Property:** on many random piece sets, the GDL's
  `tiny_position_in(now)` equals the engine's `is_tiny_endgame()`.
- **Answer count:** exactly one fold answer per square, and one count
  tuple per state.
- **Stratification** of the integrated description (no negative cycle at
  predicate level).
- **Lockstep with the engine's Tiny Endgame ON** (`ENGINE_TINY = True`), on
  every existing scenario plus the tiny scenarios (balance, activation by
  capture, king takes boulder), plus new ones:
  - activation when the last pawn promotes;
  - activation by a promotion, the pawn's own or manipulated, that
    captures a royal: the distance is measured without the captured
    royal (added by #570, which found the GDL measured to it);
  - deactivation when a capture unbalances;
  - a limit reached, so a player has no legal turn and loses.
- **Mutation testing** with `tools/gdl_mutation.py`, extended to step-11
  statements. Every survivor is explained, as in
  `docs/gdl/mutation-results-450.md`.
- **Per-ply cost** for the fast reasoner and the resolver. The fold runs
  once per turn, for the turn made.
- **All GDL-related test files, then the full suites.** LGREF components
  that change on the new statements join #530 with reasons.

## Time (measured where possible)

- Rules and unit tests: about 1.5 h.
- Lockstep with Tiny Endgame on: minutes.
- Mutation: measured on the first 10 mutants before the full run.
- Full suites: about 65 min.
