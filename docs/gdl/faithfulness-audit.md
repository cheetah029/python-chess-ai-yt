# GDL faithfulness audit: `integrated.gdl` against RULEBOOK.md

> **Correction, 2026-12-27 (#663).** Until that day `integrated.gdl` was not valid GDL: 245 of its 776 statements had a variable that no
> positive condition gave a value, so a standard GDL reasoner would have refused it. This audit compared the meaning of the rules with the
> rulebook in our own reasoner, which accepts such rules; it never compared the text with the GDL specification. The file was repaired
> without changing a rule of the game (793 statements; `docs/paper-a/issue-663-plan.md`), and the build now refuses an invalid description.

**Goal (user, 2026-11-28).** `docs/gdl/integrated.gdl` must be a COMPLETE
and EXACT statement of the rules. Someone given only that file, an outside
GGP player for instance, must play exactly the rulebook's game.

**How this audit was made.**

- I read RULEBOOK.md and docs/key-rule-differences.md in full and read
  every statement family in `integrated.gdl`.
- Where the engine is the doubtful side, I read the engine code too.
- Each row names the statements by their head (the infix file's line
  numbers move with every rebuild).

**Verdicts.**

| Verdict | Meaning |
|---|---|
| **exact** | the statements say what the rulebook says |
| **wrong** | they say something else |
| **missing** | nothing states the rule |
| **sketched** | a placeholder stands in for the rule |
| **unproven** | it reads correctly but no test exercises it from the GDL's own `init` |

**What the evidence column means.** "XV" is the injected-state
cross-validation (`tests/test_ggp_cross_validation*.py`, 100% legal-set
agreement on sampled positions). It injects ENGINE facts, so it never
tests the GDL's own `next` rules. That gap is closed by the
self-evolving check in Part B (see the plan at the end).

Status: DRAFT 2, 2026-11-28. Updated as each fix lands. The Part B
check will fill the evidence column.

## Turn structure, win and loss

| Rule | GDL statements | Verdict | Evidence |
|---|---|---|---|
| Players alternate; one move or one action per turn | `init(control(white))`, `after(control(..))` (flip), `legal(P,noop)` for the waiting role, `true(control(P))` in every turn rule | exact | XV; GGP play |
| Win: capture both royals (king + royal queen); promoted queens do not count | `lost(P) :- dead(P,king) & royal_queen_dead(P)` (and the redundant `dead(P,queen)` clause), `royal_queen_alive` via `queen_royal`; `terminal`, `goal` | exact | gap-closure royalty-transfer tests |
| A player with no legal turn at the start of the turn loses | `lost(P) :- true(control(P)) & ~has_any_legal_turn(P)` | exact | test_gdl_tiny_endgame_filter loss test |
| Loss by repetition | none (host only, #421) | **missing** | Fix 1 (option D) |
| Loss by the Tiny Endgame limit | the no-legal-turn loss on the filtered `legal` | exact given activation | test_gdl_tiny_endgame_filter |
| White may not move the boulder on turn 1 | `and_white_and_turn_1`, `turn_number` counter | exact | XV at init |

## Pieces

| Rule | GDL statements | Verdict | Evidence |
|---|---|---|---|
| Pawn: 1 forward, 1 left/right (empty), never backward | `legal(P,move(pawn,..))` forward / sideways clauses, `pawn_forward`, `file_adj` | exact | XV |
| Pawn capture: forward, forward-diagonals; not across the centre while the boulder is on the intersection | the forward-capture clause; the diagonal clause with `~center_crossing_blocked` | exact | XV; boulder-diagonal tests |
| Promotion is forced on the last rank; form is base, or rook/bishop/knight if a friendly piece of that type was captured | `~last_rank` on plain pawn moves; `legal(P,promote(..))`; `promo_form_available`; `after(queen_form)` from promote; not royal | exact | gap-closure promotion tests |
| A pawn promoted to a BASE-form queen gets the base form | `after(queen_form(TF,TR,base))` from `promote(..,queen)` / `manipulate_promote(..,queen)` | exact since #432 (was **wrong**: the choice `queen` was copied into `queen_form`, a value no rule reads, so the new queen could not move) | tests/test_gdl_promoted_base_form.py |
| King: 1 square; may capture enemy, friendly and the boulder; not an invulnerable piece | `legal(P,move(king,..))` (no friend check, `~invulnerable`, centre guard) | exact | XV |
| Queen base form: 1 square, captures adjacent enemies, not the boulder | `legal(P,move(queen,..))` base clause, `~friend_at` (the boulder counts as friend) | exact | XV |
| Queen transformed forms move as rook / knight / bishop | the `queen_form` rook / knight / bishop clauses | exact | XV |
| Rook: 1 orthogonal step, then 90° turn and any distance including 0; stops on or captures the first enemy; no jumping; invulnerable pieces block | `legal(P,move(rook,..))` two clauses, `rook_step`, `perpendicular`, `sweep_path` | exact | XV; gap-closure invulnerable test |
| Knight: 16 radius-2 squares, jumps; standard capture | `knight_step`, `legal(P,move(knight,..))` | exact | XV |
| Knight jump-capture of a piece that moved last turn; landing empty; at most one capture; may be declined | `legal(P,jump_capture(..))` (knight, queen-as-knight), `knight_jumped_square`; the decline is the plain knight move | exact | XV with jump translation |
| Knight jump-capture when the KNIGHT is manipulated (double manipulation: B manipulates A's knight to jump B's moved piece; offered to B) | `legal(P,manipulate_jump_capture(..))` (knight, queen-as-knight) and its `after` transitions; the decline is `manipulate` | exact since #429 (was **missing**; the translator dropped `jump_choice` and `promo_choice` on manipulation turns, which hid it, now fixed too) | tests/test_gdl_manipulated_jump_capture.py, engine agreement on legal sets and successor state |
| Invulnerability after a non-capturing leap between friend and foe (both pairings, boulder as friend in both roles, presence not capturability) | `after(invulnerable(..))` four clauses, `jumped_is_friend_or_boulder`, `jumped_is_enemy`, `adjacent_*_other_than_jumped` | exact | XV |
| ... not after a capture, not after an accepted jump-capture, not when manipulated | only `move(knight / queen-as-knight)` with `empty(TF,TR)` produces it | exact | unproven from init |
| No piece, king included, captures an invulnerable piece | `~true(invulnerable(..))` on every capture clause | exact | gap-closure test |
| Bishop teleport: any empty square no enemy piece can move to or capture, enemy bishops / queens-as-bishop / boulder excluded, knight jump-capture squares included, own origin vacated | `legal(P,move(bishop,..))`, `enemy_can_reach`, `can_capture_to_except`, `can_move_to_only` (pawn sideways), `jump_capturable_by_knight_except`, `bishop_like` | exact | XV; boulder-diagonal teleport tests. Settled (user, 2026-11-28): an enemy piece is NEVER frozen on a player's turn, because a freeze lasts only for its owner's immediate next turn. So the safety check always sees unfrozen enemies. Enforced as an INVARIANT in the lockstep check and in unit tests: at the start of every turn no opponent piece carries a freeze, on either side. The first lockstep games found the ENGINE keeping a stale freeze flag into the manipulator's turn (cleared only when move generation starts, after the state hash is recorded); that engine bug gets its own fix |
| Bishop reactive capture: enemy moves from a square on the bishop's unblocked diagonal, at begin time; capture on the immediate next turn; no safety check | `after(reactive_armed(..))` clauses (move, manipulate, jump, reactive, promote, manipulate_promote; bishop and queen-as-bishop), `legal(P,reactive_capture(..))` | exact | first-class-flag tests |
| A bishop the turn CAPTURES is not left armed | `turn_captures_at` guard on every `after(reactive_armed(..))` clause | exact since #431 (was **wrong**: a captured armed bishop left a false `reactive_armed` fact; found by the lockstep check) | tests/test_gdl_armed_captured_bishop.py |
| Double-manipulation reactive capture (A manipulates B's piece off A's bishop's line; B manipulates A's bishop onto it) | the manipulate clauses with `true(reactive_armed(EF,ER,TF,TR))` | exact (GDL) | gap-closure test. The ENGINE supports it too (`tests/test_first_class_flags.py::test_double_manipulation_reactive_capture_offered`): **docs/key-rule-differences.md's "Current code does NOT support this — a known gap" is stale** and will be corrected |

## Boulder

| Rule | GDL statements | Verdict | Evidence |
|---|---|---|---|
| First move: from the intersection to d4/d5/e4/e5, empty or a pawn there | `legal(P,move(boulder,intersection,..))` with `(empty or pawn_at)`, `boulder_first_dest` | exact since #425 (was **wrong**: empty only) | tests/test_gdl_boulder_transitions.py, and the engine agrees |
| A boulder move's TRANSITION: every other piece stays, the boulder moves, a captured pawn goes; first move leaves the intersection | `after(cell(..))` boulder-move frame clauses, the first-move placement and `boulder_moved_this_turn` clauses | exact since #425 (was **wrong**: the GDL's own `next` emptied the board on any boulder move, found by the lockstep check) | tests/test_gdl_boulder_transitions.py (evolves from `init`) |
| Later moves: king-like | `legal(P,move(boulder,FF,FR,..))` empty / pawn-capture clauses | exact | XV |
| Captures pawns only, of either colour | the pawn-capture clause (`pawn_at`) | exact | XV |
| Only a king may capture the boulder | the king clause has no friend check; every other piece has `~friend_at` (the boulder counts as friend) | exact | XV |
| Neutral: friendly to both sides for most purposes; cannot be manipulated | `friend_at(M,F,R) :- true(cell(F,R,none,boulder))`, `manipulable_target ... distinct(PIECE,boulder)` | exact | XV |
| On the intersection it blocks diagonals only | `center_crossing_blocked` on every diagonal clause, LoS rays | exact | test_boulder_blocks_diagonal_los |
| Cooldown: both players move once before it may move again | `after(boulder_cooldown(2))` on a boulder move, counting down to 0; `true(boulder_cooldown(0))` on its legal rules | exact | XV |
| When a king takes the boulder, its cooldown and memory go with it | `boulder_taken_this_turn` on the cooldown / memory persistence clauses | exact since #430 (was **wrong**: they outlived the boulder) | tests/test_gdl_transitions_430.py |
| No-return memory, waived for a pawn capture | `after(boulder_last(..))` (not set from the intersection), `~true(boulder_last(TF,TR))` on the non-capture clause only | exact | XV |

## Manipulation and transformation

| Rule | GDL statements | Verdict | Evidence |
|---|---|---|---|
| Base-form queen moves an enemy piece in its unblocked rank/file/diagonal line of sight, exactly as its owner would, captures allowed | `legal(P,manipulate(..))` per piece type, `queen_los`, `manipulable_target` | exact except the knight jump-capture row above | XV |
| R1: the manipulated piece may not move spatially on its next turn; actions remain | `after(manipulation_freeze(..))`; `~true(manipulation_freeze(..))` on every spatial clause, not on transform | exact | gap-closure frozen test |
| R2: no manipulation of a piece that moved spatially on the immediately preceding turn | `~true(spatial_move_last_turn(EF,ER))` | exact | XV |
| R3: not the king, not the boulder, not a base-form queen | `manipulable_target`, `target_is_base_queen` | exact | XV |
| A manipulated pawn reaching the last rank promotes (owner's choice of form) and stays frozen | `legal(P,manipulate_promote(..))`, `after(manipulation_freeze)` | exact | gap-closure test |
| A transformation's TRANSITION: nothing moves; every piece stays | `after(cell(..))` transform frame clause | exact since #430 (was **wrong**: no cell frame rule matched a transform, so the GDL's own `next` emptied the board; found by the lockstep check) | tests/test_gdl_transitions_430.py |
| Transformation: to rook/bishop/knight if a friendly piece of that type was captured; back to base; no movement | `legal(P,transform(..))`, `allowed_form`, `after(queen_form)` | exact | XV |
| "A friendly piece of that type was captured", by ANY capturer | `after(captured_friendly(..))` with `role(OWNER)` | exact since #427 (was **wrong**: the move clause required `opponent(MOVER,OWNER)`, so a king taking its own rook/bishop/knight unlocked nothing) | tests/test_gdl_captured_friendly.py; the engine records the same |

## Repetition Rule

| Rule | GDL statements | Verdict | Evidence |
|---|---|---|---|
| A turn may not cause a board state's third occurrence; if every turn would, the player loses; the state's fields as the rulebook lists them | none (#421 left it to the host) | **missing** | Fix 1: option D (the canonical identity of each resulting state, a count fluent, a guard on `legal`) |

## Tiny Endgame Rule

| Rule | GDL statements | Verdict | Evidence |
|---|---|---|---|
| Activation: no pawns, at most 6 non-king non-neutral pieces, cancel-queens + 1-to-2 balance | `tiny_endgame_position` over the undefined `counts_at_least_7` and `cancel_queens_valuation_balanced`; read BEFORE the turn | **sketched / wrong timing** | Fix 5 |
| Counts: activation sets the resulting distance to 1; a non-capture adds 1; a capture resets all, then 1 if the rule still applies | non-capture: `after(distance_count)` increment / first / carry (exact, cross-validated); activation and post-capture re-init rest on the sketch | partly **sketched** | test_gdl_tiny_endgame_filter; Fix 5 |
| A king capturing the boulder is a capture here | `capture_turn(move(..)) :- occupied(..)` | exact | test_gdl_tiny_endgame_filter |
| Limit: a non-capture turn may not push the resulting distance's count above 3; all captures exempt | `tiny_endgame_forbids` on every move / transform / manipulate legal rule; `resulting_royal_distance`; `capture_turn` | exact | test_gdl_tiny_endgame_filter (hand-built cases, engine cross-validation, mutations) |
| Deactivation when a capture leaves the position unqualified | `after(tiny_endgame_active)` capture clause rests on the sketch | **sketched** | Fix 5 |
| The royal distance is measured in the resulting position, a royal captured by the turn left out | `turn_squares`, `royal_after`, `resulting_royal_distance` | exact since #570 (was **wrong**: `turn_squares` listed no promotion, so a promotion that captured a royal and switched the rule on recorded the distance to the captured royal) | tests/test_gdl_lockstep.py (`tiny_promotion_takes_royal`, `tiny_manipulated_promotion_takes_royal`, hand-built distances) |

## Fixes, in order (one issue and PR each)

1. **Repetition, option D.** Move-parameterised transitions (`after/3`,
   generated by `build_integrated_prefix.py`); a canonical identity of
   the resulting state (pieces, queen markers, freeze, invulnerability,
   the moved / armed flags where consulted, boulder with its conditional
   memory, side to move); a `seen` count fluent; a guard on `legal`.
2. **Boulder moves: the GDL's own transitions, and a first move that
   captures a pawn.** Done in #425.
3. **Manipulated knight (and queen-as-knight) jump-capture.** Also fix
   the cross-validation translator, which dropped `jump_choice` (and
   `promo_choice`) on manipulation turns. Done in #429.
4. **`captured_friendly` counts every capture**, a king taking its own
   piece included. Done in #427.
5. **Tiny Endgame activation, re-initialisation and deactivation**,
   judged on the RESULTING position (via `after`).
6. **Docs:** the stale double-manipulation note in key-rule-differences.

## Part B (the robust check) — plan

The GDL evolves its own state from `init`, using only its own `next`. The
engine plays the same game. At every ply the check compares:

- the canonical legal-move sets;
- the converter-mapped full state;
- terminal and goals.

It runs on:

- seeded random games to the end, with no cap;
- scenario games for every row above;
- statement coverage, recording which statements fired.

It runs as a single background job, under memguard, and saves its
progress. Any new disagreement is added here as a row.
