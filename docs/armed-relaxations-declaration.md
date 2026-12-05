# Consequences armed against a move: declared before the code (#460)

Written on 2026-12-01 and committed before `lgref/experiments/armed.py`
and before any training or race. A feasibility probe came first, and it
was not committed. It listed which rules the relaxation produces and
timed them on 48 random-play positions. Its numbers are quoted below as
the probe's. The claim, the race rule and the cost limit are fixed
here, before any weights exist.

## 1. The defect, as measurements

- **The user's game against V7.** The real losses were pins. A bishop
  teleports onto a diagonal that holds an enemy piece. In this variant a
  bishop never captures directly. But an enemy piece that **starts** its
  move on the bishop's diagonal line of sight, and moves, can be
  captured by the bishop on its next turn. So the piece is pinned, and
  pawn attacks then win it. This happened at moves 19-25 (the queen) and
  29-32 (a rook).
- **The #397 race** (GDL evaluation seed 71 against shipped V7, both at
  depth 4, 40 games): V7 lost **76** pieces to bishop captures and the
  GDL evaluation lost **27**. Bishops capture only reactively, so every
  bishop capture is a pin that was cashed.
- **What the GDL features cannot represent.** `gdl_engine.features`
  counts the state's fluents (`cell`, `reactive_armed`, ...). A pin is
  not a fluent. The description states it only as the consequence of a
  move that has not been made:

  ```
  next(reactive_armed(BF,BR,TF,TR)) :- does(MOVER,move(PIECE,FF,FR,TF,TR))
      & distinct(PIECE,boulder) & opponent(MOVER,ENEMY)
      & true(cell(BF,BR,ENEMY,bishop)) & bishop_diag_los(BF,BR,FF,FR)
      & ~turn_captures_at(BF,BR)
  ```

  `reactive_armed` becomes a fluent only after the pinned piece has
  moved, which is too late. "Bishop on X, my piece on X's clear
  diagonal" is a conjunction across squares that also needs the
  squares in between to be empty. A linear model over per-fluent
  counts cannot express it. `gdl.relaxations` does relax rule bodies,
  but only rules with at least 2 `true()` literals, and the Royal Chess
  features run with `relaxed=False` anyway.

## 2. The change

`lgref/experiments/armed.py` takes every `next` rule with exactly one
`does(R, M)` literal and every `legal` rule whose head unifies with
`legal(R, M)`, and builds one relaxed rule from the pair:

1. **GUARD.** The legal rule's positive `true(...)` literals that
   mention a variable of the move other than the role. That is where
   the move starts, for example `true(cell(FF,FR,PLAYER,king))`. Also
   any other literal of the legal rule whose variables the guard
   already binds (`queen_los(QF,QR,EF,ER)`, "not frozen"), as long as
   it does not depend on `does`. A literal that names an unbound part
   of the move is the choice not yet made, and is dropped: that is the
   destination. A literal that names only the role is dropped too
   (`true(control(P))`), because a pin matters to the side not to move.
   A pair with no guard is skipped.
2. **REST.** The next rule's other literals, minus every literal whose
   relation depends on `does` (it describes the move being made) and
   every literal that names an unbound move variable. Only literals
   **connected** to the move are kept: a chain of positive relations
   from the guard's move variables. `distinct` and `not` do not link
   anything; they are kept only as filters on variables that are
   already linked.
3. **KEPT ONLY IF IT INVOLVES SOMETHING BESIDES THE MOVER.** REST must
   read the state at a variable the guard does not bind, meaning
   another piece or another square. Otherwise the relaxation only
   re-counts a fluent the state features already count, such as a
   royal mark carried along with its queen.
4. **COUNT.** The number of distinct groundings of GUARD & REST.
5. **OWNER.** The role R, the side whose move would trigger the
   consequence.
6. **NAME.** `armed:<next fluent>|<action>[.<constant>...]`, using the
   constants of the move term. These come from the description, for
   example `armed:reactive_armed|move.king`. Rules that share a name are
   summed.

Every name gets an explicit zero for every role. **No sign and no
ordering are assumed.** Whether being pinned is bad is for the learner
to find, as `gdl.relaxations` already insists.

The relaxed rules are compiled by `ggp.fast` together with only the
rules they depend on. Every state-dependent relation they read is
evaluated **on demand**, so only the diagonals of squares a bishop
stands on are computed, not all 64. In the probe this gave the same
counts as forward evaluation on 48 of 48 positions, and it is tested.

On Royal Chess the probe finds 100 relaxed rules under 25 names. Among
them are `reactive_armed|move.<piece>` (the pins, per piece type),
`reactive_armed|manipulate` (a manipulation that would arm one's own
bishop), `invulnerable|move.knight` and `captured_friendly|...`.

**Wiring:**

- `gdl_engine.features_armed` = `gdl_engine.features` plus these
  counts. It is registered as extractor `gdl_engine+armed`.
- `tools/train_royal_chess.py --gdl --armed` trains on it.
- `gdl.features(..., armed=True)` does the same for any GDL game. It is
  off by default, so nothing that exists today changes.

## 3. Certificate class: none applies, so this is a measured claim

By `docs/strictly-better-method.md`, adding features and retraining fits
**no** certificate class. Every weight moves, so the change is not
IDENTICAL, not CONFINED, not MONOTONE and not UNSOUND. The method lists
"adding a feature and racing it" under *what this rules out*.

CONFINED was considered and rejected. The idea was to freeze the
`gdl_w71` weights and fit only the new columns, so that the evaluation
would change only where some armed count is non-zero. But the probe
found a piece-move pin in **44 of 48** random-play positions, so that
region is almost every position and the certificate would say nothing.

**So this is a research candidate with a measured claim.** The race
below can REFUSE it. Passing does **not** license shipping: shipping is
the user's decision, made after the seed replication and the per-phase
readings. Nothing is entered in `DECLARED` in
`lgref/tests/test_method.py`, because that table holds certificate
classes and this change has none.

## 4. Cost limit, checked before any training

The race and the window play at depth 4, so the extractor runs at every
leaf. The probe measured the armed counts at **3.5 ms** per position.
The GDL fluent features alone take **0.7 ms**, and the hand-written
extractor 0.23 ms.

**Declared limit:** over the same 3 benchmark positions, the median
wall time of a depth-4 move with `gdl_engine+armed` must be at most
**2.0x** that of `gdl_engine`. The benchmark uses weights that carry
zero for every armed column, so both searches visit the same tree and
the ratio measures only the extractor. If the ratio is over 2.0x, stop
before training and report the cost to the user. Make it cheaper or
drop it; do not race it.

## 5. Training

- `tools/train_royal_chess.py <seed> <out> 6 60 --gdl --armed`, the
  same 6 rounds x 60 games as `gdl_w71` / `gdl_w601`.
- Seeds 71 and 601, one at a time, through the memory guard.
- Weights are kept in the scratchpad and copied to
  `.agents/resume-2026-11-27/scratchpad/`, never overwriting anything.

## 6. The race rule (Race A), fixed now

- **ARMED** = the V7 search (`tools/race_agents.window_searcher`,
  depth 4, quiescence 2) with `armed_w71.json`.
- **GDL** = the same search with `gdl_w71.json`. That is the same
  training procedure and seed without the armed columns, so the race
  isolates the relaxation.
- **Openings:** the #397 race's 40 openings, index 0..39. Each opening
  is `Random(index).randint(4, 14)` moves by a random player seeded
  with `Random(1000 + index)`.
- **Colours** alternate by index: ARMED is White on even indices.
- **No ply cap.** Every game's full record is saved gzipped as played
  (each move, each side's root value, material, and the run settings).
  A player version is saved before the first game.
- **Score:** a win counts 1, a loss 0, and a draw (if any) 0.5.
- **After games 0..19:**
  - PASS if ARMED scores at least 60% and the Wilson 95% lower bound
    is above 50%.
  - FAIL if ARMED scores at most 40%.
  - Otherwise, play games 20..39.
- **After 40 games:**
  - PASS if the Wilson 95% lower bound is above 50%.
  - FAIL if ARMED scores at most 50%.
  - Otherwise NOT SHOWN, which is not a pass.

**Seed replication (Race B).** Only if Race A passes: the same rule
with `armed_w601.json` against `gdl_w601.json`. Both must pass before
the candidate is offered to the user.

## 7. Readings reported with the race (none of them a gate that can pass it)

- Pieces each side lost to bishop captures per game. This is the
  defect in section 1.
- **Per phase.** Ply bands 0-39, 40-119 and 120+, plus "tiny endgame
  active". Report pieces lost in each band, per side, so that a gain in
  one phase cannot hide a loss in another
  (`feedback_mnk_approved_version`: never trade the midgame for the
  opening). If ARMED loses more material than GDL in any band, summed
  over the games, that is reported as a regression in that band, and it
  blocks offering the candidate even if the race passes.
- The learned weights of the armed columns, with their support counts.

## 8. Checks on generality (tests, before training)

- **A second game.** The 22 catalog games and `lgref/identify/testgames`
  produce **no** relaxed rule (checked in the probe), so `armed=True`
  must leave their features identical. That is tested. A small second
  game written for the test, with its own names and an orthogonal
  "watcher" that arms against any move starting on its row, must give
  the hand-computed counts.
- **A modified rule.** Two changes are made to Royal Chess's
  description in a test:
  - `bishop_diag_los` defined through the orthogonal line of sight:
    the pins must follow ranks and files;
  - the arming rules removed: the `reactive_armed|...` names must
    disappear.

  No code changes in either case.
- **Hand-built positions** with known pin counts: a clear diagonal, a
  blocked diagonal, the boulder on the central intersection blocking
  the diagonal, a queen in bishop form as the pinner, and an
  invulnerable knight.
- **Mutation checks.** Each of these mutants must fail a test:
  - drop the guard;
  - let `distinct` link variables;
  - drop the "something besides the mover" test;
  - evaluate forward instead of on demand, with different answers.

## 9. What this does not license

Shipping, under any result. A pass of Races A and B, with clean
per-phase readings, makes this a candidate to show the user. The user
decides. `lgref/weights/APPROVED.md` is not touched.

## Amendment, 2026-12-01, during implementation and before any training or race

One part of the design was tightened while it was being built. The
claim, the cost limit and the race rule are unchanged.

- **Step 3 was made precise.** As first probed, a literal passed "reads
  the state at a variable the guard does not bind" when it was only the
  moving piece's own fluent read again, at its own square, with an
  attribute left open. One example: `true(queen_form(FF,FR,FORM))`
  under the guard `true(queen_form(FF,FR,base))`. That is the case the
  step was written to exclude ("a royal mark carried along with its
  queen"). So a literal of the same relation that agrees with a guard
  literal wherever both are bound now counts as the same fluent
  instance, and does not qualify. A test fails without this check.
- **The probe numbers in section 2 change.** The relaxation now yields
  **69 relaxed rules under 20 names**, not 100 under 25. The mover-only
  names `queen_form|move.queen` and `queen_form|manipulate` are gone.
  So is `invulnerable|move.knight`: once the destination-only literals
  are dropped, its rest says nothing about any other piece.
- **The pin counts are unchanged.** On the probe's 48 positions, every
  `reactive_armed|move.*` count is the same as before.
- **The cost of the armed counts** is now **3.1 ms** per position in the
  probe (it was 3.5 ms).

## Result of the cost check (section 4): FAILED, so training is stopped

Measured 2026-12-01 at depth 4, on 3 positions, with compiled engine
modules. The armed weights were all zero, so both searches visited the
same tree: the same move and the same number of evaluations at every
position.

| build | median move time | ratio | armed-count cost |
|---|---|---|---|
| first build | 69.3 s vs 14.5 s | **4.77x** | 3.3 ms per evaluation |
| join order chosen per rule (IDENTICAL speed-up) | 41.9 s vs 14.7 s | **2.85x** | about 2.1 ms per evaluation |

For comparison, the GDL fluent features cost 0.42 ms per evaluation.
The limit was 2.0x, so as declared nothing was trained or raced. Where
the cost goes, from the probe:

| subset of relaxed rules | ms per position |
|---|---|
| all 69 relaxed rules | 1.72 |
| only `reactive_armed|move.*` and `reactive_armed|promote` (the pins) | 0.34 |
| everything outside the manipulation family | 0.62 |

The manipulation family costs most, because it pairs every base-form
queen with every target through `queen_los`.

Shrinking the feature set would be a change of design, not a speed-up.
It would need its own amendment here, made before any training.
Choosing between that, more engineering, and accepting the cost is the
user's decision.

## Second cost check, after "speed up first": PASSED (1.87x)

The user chose more engineering, with the limit and the rule set
unchanged. The speed-ups are all IDENTICAL: the same counts on every
state.

1. **Remembering across states** (`armed._Remembering`). Each on-demand
   answer and each relaxed rule's groundings are kept from one state to
   the next. Every state fact a computation looks up is filed under it,
   and so is every call it makes. When the next state arrives, the
   facts that differ from the last state name the computations to
   forget, and every computation that called them. What is left read
   only unchanged facts, so it would replay step for step with the same
   answer. A search evaluates sibling positions one after another, so
   most line-of-sight rays are kept. Anything that took part in a
   tabled cycle is never kept.
2. **Each rule cut into a chain of on-demand relations**
   (`Armed._chain`). The cut goes before every stored relation that
   binds a new variable. The join and its order stay the same, but each
   piece's part of a rule is remembered for that piece, so a move
   recomputes only the pieces whose facts changed.
3. **The state indexes are updated by the changed facts** instead of
   being rebuilt for each state.

The tests check the remembered counts against each state evaluated on
its own with every relation forward:

- search-ordered sibling positions, before and after calibration;
- a blocker stepping on and off a pin;
- every reachable watchers.gdl state, with the alarm switched off and on;
- the chained rules against the uncut ones.

Two built-in mutations (a memory that never forgets, and unfiled
membership reads) must fail those checks. Three hand mutations of the
code also failed them: no forgetting by lookup, no forgetting upward
through callers, and no cuts.

The declared check was run again with the same script, positions,
depth and zero weights (`.agents/resume-2026-11-27/armed/bench3/`).
Two other heavy jobs were running on the machine, so both columns are
slower than on 2026-12-01.

| position | gdl_engine | gdl_engine+armed | evaluations (both) | same move |
|---|---|---|---|---|
| 0 | 29.1 s | 57.6 s | 22067 | yes |
| 1 | 25.1 s | 46.9 s | 18734 | yes |
| 2 | 20.5 s | 34.3 s | 12055 | yes |
| **median** | **25.1 s** | **46.9 s** | | **ratio 1.87x** |

1.87x is at most 2.0x, so the cost check passes, though with little
margin. Training and Race A now proceed exactly as declared in
sections 5 and 6.

### Confirmation on a quieter machine: 1.85x

The coordinator asked for a confirmation because the margin was thin.
It used the same declared method: the same 3 positions, depth 4 and
zero weights. This time the two builds were interleaved per position
(armed, then gdl, each on a fresh copy of the position), so that load
drift hits both. At most one other heavy job was running
(`.agents/resume-2026-11-27/armed/bench4/`, script
`cost_bench_interleaved.py`).

| position | gdl_engine | gdl_engine+armed | ratio | evaluations (both) | same move |
|---|---|---|---|---|---|
| 0 | 16.1 s | 32.4 s | 2.02x | 22067 | yes |
| 1 | 13.8 s | 25.6 s | 1.85x | 18734 | yes |
| 2 | 11.3 s | 18.7 s | 1.66x | 12055 | yes |
| **median** | **13.8 s** | **25.6 s** | **1.85x** | | |

The declared statistic is the median, and it is 1.85x, so the check
passes again. Position 0 alone is just above 2.0x. Training proceeds
as declared.

## Race A result: FAIL (4 of 20)

Race A was played as declared in section 6:
- ARMED = `armed_w71` (seed 71, `--gdl --armed`, 6x60, trained from
  ddc936a), against GDL = `gdl_w71`;
- both at depth 4 with quiescence 2 and compiled modules;
- openings 0..19, colours alternating, no ply cap;
- player version b99f40b65e70 saved before the first game.

The gzipped records are in `.agents/resume-2026-11-27/armed/raceA/`.

| | games | ARMED wins | score |
|---|---|---|---|
| ARMED as White (even indices) | 10 | 0 | 0% |
| ARMED as Black (odd indices) | 10 | 4 | 40% |
| **all** | **20** | **4** | **20%, Wilson 95% lower bound 8.1%** |

20% is at most 40%, so by the declared rule the race FAILS after 20
games. Race B is not played, and the candidate is not offered. Every
game ended by royal capture, in 49 to 256 plies. Black won 16 of the
20.

Readings (section 7). None of them is a gate; they are reported
because the declaration lists them:

- **Pieces lost to bishop (reactive) captures:** ARMED 32, GDL 17.
  The relaxation was meant to fix this defect, and it did not: the
  trained armed weights are small (from -0.06 to +0.07), and ARMED
  lost more pieces this way, not fewer.
  `armed:reactive_armed|move.pawn` was dropped by the standard
  decorrelation step as collinear.
- **Captures suffered overall:** ARMED 242, GDL 185.
- **Mean piece-count difference (ARMED minus GDL) before each move, by
  phase:**
  - plies 0-39: -0.44;
  - plies 40-119: -1.40;
  - plies 120+: -4.21;
  - tiny endgame: no positions.

  ARMED is behind in material in every band, so even a passing race
  would have been blocked from being offered.
