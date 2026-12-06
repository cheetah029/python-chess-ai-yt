# Seat-symmetric GDL evaluation (#474): declaration

Declared 2026-12-04, BEFORE any code, per `docs/strictly-better-method.md`.

## 1. The defect, as a measurement

`.agents/analysis/seat_symmetry.py`, 200 random-playout Royal Chess
positions. sigma = rotate the board 180 degrees and swap white and black
everywhere, including the side to move.

- The rules are symmetric under sigma: legal moves map exactly in 200 of
  200 positions.
- The GDL evaluations are not. For the player to move, V(s) should equal
  V(sigma(s)). The measured gap for `gdl_w71` is 0.19 win probability
  on average (max 0.32), and 0 of 200 positions are symmetric. For
  `armed_w71` (#460) the gap is 0.48. Both favour the black seat.
- Cause: the general extractor names coordinates by absolute value
  (`cell@1`, `cell@1isN`, `cell@0=x`), and `differentials` pools white's
  and black's counts under one name. So one weight means "advance" for
  one colour and "stay home" for the other.

Pass mark for the fix: the same check gives a gap of 0, to float
precision, on every position outside the exception region (section 3).

## 2. The change

1. **Role symmetries are derived from the description.** A candidate is
   a permutation of the roles plus, for each argument TYPE, a
   permutation of its constants. Types come from the rules: two
   argument positions have the same type when one variable occupies
   both. Candidates per type are the identity and, where a static
   binary relation orders the type as a chain, its reversal (files,
   ranks). The rest of each permutation is forced by the rules
   (propagation: an image a rule can only match one way). Nothing is
   listed per game.
2. **A candidate is accepted only if**
   - the static relations' full extensions map onto themselves;
   - every other rule maps onto a rule of the description, up to
     variable renaming, except a set D of rules each guarded by a
     positive `true(...)` literal. D defines the EXCEPTION REGION: the
     states where a rule of D can fire. Outside it, the program and its
     image agree, so sigma is a symmetry there by the argument in
     section 4;
   - sampled reachable states outside the exception region map
     exactly: every role's legal moves, terminal, goals, and the
     successor state under the played joint move;
   - it is an involution and swaps the two roles.
   `init` is not part of the check: the value of a position does not
   depend on where the game started. Corridor (the second player wins
   77%) is the case that needs this: its dynamics are symmetric and its
   start is not. Games with other than two roles get no symmetry.
   The result is cached per description.
3. **Canonicalisation.** The REFERENCE role is the one to move in the
   initial state. When a symmetry is verified, the mover is not the
   reference role, and the state is outside the exception region, the
   features are extracted from sigma(state) with the reference role to
   move, and each owner is mapped back through the role swap. Otherwise
   the features are exactly the old ones.
4. **A new extractor name**, `gdl_engine+frame`, recorded in the
   payload. `gdl_engine` and every other name keep their code path
   untouched, so every existing payload loads and evaluates as before.
   The shipped V7 (legacy extractor) is untouched. The same canonical
   frame is offered for any GDL game as `gdl.frame_features`.

Armed features (#460, not on main) compose with this: canonicalisation
maps the FACTS before any feature is counted, so any counting done
from the facts inherits the frame.

## 3. Certificate: CONFINED

Region R = the states of a description with a verified role symmetry,
where the mover is not the reference role and no rule of D can fire.

- **Outside R, the new extractor returns exactly the old features**:
  every description with no verified symmetry, every state where the
  reference role is to move, every state in the exception region.
  Discharged with `certificate.confined` against `gdl_engine.features`
  and `gdl.features` on sampled states: Royal Chess (reference-role
  states and the initial state, which is in the exception region),
  corridor, nim, tic-tac-toe, m,n,k, and a hand-built asymmetric game
  (every state).
- **Inside R the claim is correctness, by construction, not a gain.**
  features(s) = relabel(features(sigma(s))) with sigma an involution,
  so V(s) = V(sigma(s)) for ANY weights. The permanent test checks this
  for every symmetric game the repository has a GDL for.
- **Mutation check:** with canonicalisation disabled, the symmetry test
  must fail.

Why the region is correct (section 2, the D rule): let P be the program
and sigma(P) its image. At a state t where no rule of D can fire, P and
sigma(P) derive the same atoms, so the model of P at sigma(s) is sigma
applied to the model of P at s. Hence legal, next, terminal and goal
commute with sigma, the game trees from s and sigma(s) are isomorphic
with the roles swapped, and their values are equal. A value that must
be equal is now computed equal.

NOT CLAIMED: that weights retrained on the new extractor play better.
They are a new player. The race below is a gate. It may refuse; it
cannot licence. Shipping needs the user's approval.

## 4. Measurements, after the suites pass

1. Rerun the seat check with the canonicalised extractor: the gap must
   be 0 to float precision outside the exception region.
2. Retrain seed 71 exactly as `gdl_w71` was trained
   (`tools/train_royal_chess.py 71 OUT 6 60 --gdl`), adding `--frame`.
   Save a player version before racing.
3. Race FRAME (the new weights) against `gdl_w71` (biased). Both play
   the V7 search at depth 4. The race uses the 40 race openings, with
   colours alternating by index, no ply cap, and every game recorded in
   full, gzipped, as played.

**Pass rule, declared before the first game** (the GDL race's rule):
after 20 games FRAME PASSES if it scores >= 60% and the Wilson lower
bound is > 50%. It FAILS if it scores <= 40%. Otherwise extend to all
40 games and apply the same test. Draws count half. The score is also
reported split by FRAME's colour.

Out of scope, kept on #474's list as a follow-up: breaking exact root
ties neutrally (seeded) instead of by move-generation order.

## 5. What the detector finds (implementation, after the declaration)

`lgref/experiments/symmetry.py`; pinned by `lgref/tests/test_symmetry.py`.

| game | symmetry | constants that move | exception region |
|---|---|---|---|
| Royal Chess (`integrated.gdl`) | white <-> black | files a<->h, ranks 1<->8, directions n<->s, e<->w, ne<->sw, nw<->se | `turn_number(1)` (the initial position) |
| tic-tac-toe, m,n,k (3,3,3), (4,6,3), (5,5,4) | xplayer <-> oplayer | x <-> o | none |
| corridor | white <-> black | none | none |
| nim, chomp | first <-> second | none | none |
| breakthrough (4 and 5 ranks), checkers 4x4 | white <-> black | the ranks reversed | none |
| kalah | north <-> south | n1, n2, n3, nstore <-> s1, s2, s3, sstore | none |
| dropthree | red <-> yellow | r <-> y | none |
| othello 4x4, skirmish, dots and boxes, the synth games | the roles | none | none |
| fox and geese | none (asymmetric) | | |
| hex 3x3 | none: its symmetry is a transpose, which is not a candidate | | |
| GDL-II/III games | none is used | | |

Corridor is symmetric although the second player wins 77%: the rules
treat the roles alike and only the start differs. "White on a, black on
b, white to move" is the same position as "black on a, white on b, black
to move", and the frame reads them alike while still seeing who is
ahead. Nim and m,n,k get a swap with nothing else moving, or only the
marks moving.

Two refinements were needed beyond the declared design, and both only
widen what can be PROVED, never what is accepted without proof:
- Only the static relations the game CONSULTS must map onto themselves
  (those a non-static rule reads, plus the keywords). Royal Chess orders
  its ranks with `rank_upward`, which the reversal turns into its
  inverse, but only `rank_gap` and `diag_step` read it, and their
  extensions do map.
- A rule's image may match a rule of the description up to an argument
  symmetry of a static relation it reads, read from that relation's
  extension: `manhattan(F1,R1,F2,R2,D)` is the same with the two squares
  exchanged.

## Both sides are scored consistently (#479)

The search turns one side's value into the other's as `1 - value`. TD
training with a searcher reads the principal-variation leaf from the
root mover's perspective, whoever is to move there. Both are exact only
if the evaluation is antisymmetric in the perspective:
V(s, white) + V(s, black) == 1 for every position, with either side to
move.

The frame keeps this property because it is chosen from the position
(the side to move), never from the side being scored, so both
perspectives read the same features. #478 proposed choosing it by the
scored side and was closed as not a defect: the agent only ever scores
the side to move, where the two designs coincide (300 of 300 positions
identical). Where they differ, the scored-side design breaks the
property (mean error 0.055, max 0.227).

`lgref/tests/test_symmetry.py` now checks the property through the real
player evaluation (`load_royal_chess_searcher`) and through the
trainer's feature path (`bootstrap._features`), for `gdl_engine` and
`gdl_engine+frame`, on positions with both colours to move. Mutation
check: making either path choose the frame by the scored side fails
its test, and an in-file test shows that design breaks the property.
