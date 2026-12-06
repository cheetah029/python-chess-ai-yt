# Learning fixes for the GDL evaluation (#484): diagnosis and declaration

> "Could you try fixing the learning so that it doesn't weight pawns as zero, notices it's
> losing, and doesn't spend too many turns on unnecessary actions?" (user, 2026-12-05)

This is phase 1: diagnosis and declaration only. No training or race has been run for it.
It follows `docs/strictly-better-method.md`: the claims, the certificate argument and the
pass rules are written down **before** any code.

The ground rules:
- **The evaluation must never be made blind.** Nothing is dropped or ablated
  (`lgref/tests/test_evaluation_blindness.py`, #481).
- **Every change must be general.** It comes from the game description and the learning
  method, never from Royal Chess knowledge.

## The players and the evidence

| name | file | recipe |
|---|---|---|
| gdl_w71 | `.agents/resume-2026-11-27/scratchpad/gdl_w71.json` | `tools/train_royal_chess.py 71 OUT 6 60 --gdl` |
| gdl_w601 | `.agents/resume-2026-11-27/scratchpad/gdl_w601.json` | same, seed 601 |
| frame_w71 | `.agents/seat-474-runs/frame_w71.json` | same as gdl_w71, plus `--frame` (#474) |

The recipe is TD-root: one-ply greedy self-play with epsilon exploration, 360 games, a
250-ply cap, Adagrad, and the average of the iterates.

- **The race:** frame_w71 lost 12 of 12 games to gdl_w71 at depth 4.
- **Removal prices** (log-odds; `validate.removal_price`, 120 trials):

  | evaluation | P | N | B | R | Q |
  |---|---|---|---|---|---|
  | gdl_w71 | .162 | .381 | .332 | .759 | .629 |
  | gdl_w601 | .136 | .405 | .225 | .317 | .543 |
  | frame_w71 | .066 | .228 | .207 | .257 | .477 |

Every script cited below is in `.agents/learnfix-work/`. All of them read saved records or
run small samples.

---

## Diagnosis

### Cause 1, shared by all three problems: frame_w71 learned from fewer than half its games

`play_and_learn` (`lgref/experiments/bootstrap.py`) **discards a truncated game completely**.
`following` stays `None`, so every state takes the "last recorded state, not finished"
branch and is skipped. Each saved weight file records, in `support`, how many updates
touched each feature:
- `turn_number@0is1` is present in exactly one state of every game that was learned from,
  so its count is the number of games learned from;
- `turn_number` is present in every state, so its count is the total number of updates.

| evaluation | games learned from (of 360) | TD updates | pawn price |
|---|---|---|---|
| gdl_w71 | 331 (92%) | 32,919 | .162 |
| gdl_w601 | 316 (88%) | 38,976 | .136 |
| **frame_w71** | **154 (43%)** | **19,480** | **.066** |

**Why its games do not finish.** The cause is in self-play: two copies of one symmetric
greedy player. The sample is `selfplay_sample.py`: 12 games per row, the saved weights, the
recipe's last-round epsilon of 0.1, and the 250-ply cap.

| self-play of | finished within 250 plies | mean plies | plies at an already-seen state | largest piece-count lead per game |
|---|---|---|---|---|
| gdl_w71 | **12/12** (black wins all 12) | 81 | 0.7% | 3 to 9 |
| frame_w71 | **1/12** | 249 | **18.8%** | 1 to 4 |

- **gdl_w71's games end.** Its absolute frame makes the two colours different players.
- **frame_w71 plays both colours identically**, which is what #474 was for. Two identical
  one-ply players then **shuffle**: the last 30 plies of a typical game are the two bishops
  moving back and forth. At epsilon 0, none of 5 games finished and 37.6% of plies repeated.
- **This is a loop.** Weak material weights lead to shuffling. Shuffling hits the 250-ply
  cap. A capped game is thrown away, so the weights stay weak. frame_w71's strongest
  weights were set in round 0, when epsilon was highest and games ended most often. In
  that round they went to `turn_number@0is100`, `turn_number@0is181` and
  `boulder_last@1is6`, which are rare indicators that take a full Adagrad step on their
  first observation (`train_frame_71.log`). They stayed at the top.

**Do the capped games end if they are allowed to?** Mostly, yes. `selfplay_cap.py` played
frame_w71 the same way (epsilon 0.1) but with a cap of 1,200 plies. **All four games ended,** by royal capture, in **211, 218,
406 and 1,179 plies**. The longest ended with white's royal knight-form queen, king,
bishop and pawn against a lone black king. Even 1,179 plies of shuffling (21% of plies
repeated) ended in a real outcome.

So the 250-ply cap is binding. It throws away games that **do** end, and with them the
only outcome labels the learner gets. In the 406-ply game the side six pieces ahead won:
that is exactly the imbalance-with-outcome data (b) lacks. A small sample: n = 4. A cap of 1,000 would still have cut off one of the four.

**Random-ply starts alone are not enough with the current weights.** `selfplay_rstart.py`
played frame_w71 from the state after K uniform random plies (K on [2, 30]), epsilon 0.1,
cap 250.
- Leads of up to 8 pieces appeared.
- But only **2 of 12** games finished, and 17–19% of plies still repeated.
- Random starts supply coverage. They do not on their own end the shuffle that the cap
  then truncates.

**Seed dependence.** frame seed 601 (`.agents/frame-seeds/train_frame_601.log`, still
training) learns much stronger material: `cell@2=pawn` reaches +0.24 by round 3. A seed
whose round-0 weights are decisive escapes the loop. A seed whose round-0 weights shuffle
does not. Prediction, written before the run finishes: **frame_w601's `support['turn_number@0is1']`
will be well above 154.** If it is not, this cause is wrong for that seed and must be said so.

### (a) Pawns priced near zero

The learner is faithful to its data when it has data. On its own self-play distribution
gdl_w71 is **calibrated**, from `sp_analyse.py`:

| piece lead (own minus opponent's) | −6 | −4 | −2 | 0 | +2 | +4 | +6 |
|---|---|---|---|---|---|---|---|
| gdl_w71 mean V | .06 | .15 | .31 | .51 | .72 | .85 | .95 |
| share of those positions whose side won | .00 | .00 | .26 | .51 | .78 | 1.00 | 1.00 |

So the low frame_w71 prices are **not** a defect of the TD update itself. They come from
two places:
1. **Too little outcome-anchored data** (Cause 1).
2. **A self-play distribution in which material rarely decides.** In frame_w71's one
   finished sampled game, the side **four pieces down won**. Games between shuffling
   one-ply players are decided by a royal capture, not by attrition. A pawn, the smallest
   unit, carries the least signal there. Measured as a fraction of the knight's price,
   the pawn is worth 0.29 for frame_w71 and 0.43 and 0.34 for the two GDL seeds.

Collinearity alone does not explain it. The removal price adds up every column a pawn
touches (`cell`, `cell@2=pawn`, its file and its rank), so splitting credit among them
does not change the price. History shows the same symptom, though: in #278, 42
relational columns drove `Pawn` to +0.0007. The large rare-indicator families
(`turn_number@0isN`, `boulder_last@…`, `reactive_armed@…`) take a full ±alpha Adagrad
step on first sight and soak up TD error early. That is a contributing cause, ranked
below Cause 1. No feature is removed for it.

**The (a) defect as a measurement.** Pawn removal price: 0.066 for frame_w71, against
0.136 and 0.162 for the GDL seeds. The cross-seed spread is large even without the frame:
the rook is priced 0.759 and 0.317.

### (b) Not noticing it is losing

This is calibration in the race (`calib_race.py`, 12 saved games, each side's own root
value at depth 4):

| own piece lead | ≤ −6 | −5..−3 | −2..−1 | 0 | +1..+2 | +3..+5 | ≥ +6 |
|---|---|---|---|---|---|---|---|
| FRAME mean V (it won 0%) | **.435** | .496 | .539 | .526 | .549 | n/a | n/a |
| GDL mean V (it won 100%) | n/a | n/a | .481 | .602 | .607 | .786 | .899 |

- FRAME's value has a standard deviation of 0.103. Its correlation with the piece lead
  is 0.50, against 0.77 for GDL.
- Six or more pieces down, FRAME still reads 0.435.

**The cause is coverage plus Cause 1.**
- The largest lead in any sampled frame self-play game was 4 pieces, and that game's
  result went the "wrong" way. **In this sample no −6 position had an outcome attached**, and
  frame_w71 learned from only 154 games. So a linear value extrapolates from small leads with small weights.
- gdl_w71 saw leads of up to 9 in finished games, and its value tracks material.
- Miscalibration as such is ruled out by the gdl_w71 table above: where the data exists,
  TD-root fits it.

### (c) Too many turns on unnecessary actions

| source | measurement | FRAME | GDL |
|---|---|---|---|
| race (`race_waste.py`) | transformations | 65 | 36 |
| race | of those, transformed again within 4 of its own turns | **31 (48%)** | 12 (33%) |
| race (`race_ties.py`) | transformations chosen while another move had exactly the same root value | **22%** | 3% |
| self-play sample | plies at an already-seen state | **18.8%** (37.6% at eps 0) | 0.7% |

The race also had 47 manipulations by FRAME against 14 by GDL.

**Two causes in the learning**, one structural:
1. **The evaluation cannot see whose queen is in which form. This is an old bug: #483.**
   `gdl.features` credits a fluent with no role argument to the side to move. That covers
   `queen_form(F,R,FORM)`, `queen_royal(F,R)`, `invulnerable`, `manipulation_freeze`,
   `reactive_armed` and `spatial_move_last_turn`, though each names a square whose piece
   has an owner.
   - `owner_check.py`: "white's queen in rook form" and "black's queen in rook form" give
     **identical** differential features, with either side to move.
   - So no learner can price a transformation for the side that makes it. The evaluation's
     view of a transformation is the same as if the opponent had made it. The choice among
     transformations is then decided by side effects and ties, which fits 48% being
     re-transformed and 22% chosen at exact ties.
2. **The training target gives no reason to make progress** (Cause 1 again). A shuffled
   game is discarded, so it teaches nothing either way. The undiscounted TD target is
   indifferent to tempo. That indifference is **not** the main lever, though: shuffling
   happens at equal material with V ≈ 0.48. A discount moves values only away from 0.5,
   so it would change nothing there and would shrink every material price. Rejected below.

---

## Candidate learning changes, ranked

Expected effect is judged against the diagnosis. Cost is in training hours on top of a
normal run.

| # | change | addresses | expected effect | extra cost | general? | blindness |
|---|---|---|---|---|---|---|
| **L0** | **No move cap: every training game runs to its real end.** *Amended 2026-12-05 before any code, from "raise the cap to 1,500", by the user's rule (below).* | Cause 1, (a), (b) | **Highest.** The capped games mostly end on their own: 4 of 4 ended, the longest at 1,179 plies. Each one is an outcome label the learner now throws away. | 2–3x per frame game: per-ply cost grows with game length, so the 1,179-ply game took 776 s; ≈ 0 for gdl | Yes: removes a stop condition, nothing about the game | No change |
| **L1** | **Random-ply starts.** A declared share (50%) of training games starts after K uniformly random legal plies from the initial state, with K uniform on [2, 30]. | (a), (b) | **Medium–high.** Supplies the imbalances (b) lacks: leads of up to 8 appeared in the sample. With the current weights it did not end the shuffle on its own (2/12 finished), so it is paired with L0. | ≈ 0; games are likely shorter | Yes: needs only legal moves. `positions.py` is NOT used, because it names Royal Chess pieces. | No change |
| **L2** | **#483: ownership by co-location.** A role-less fluent that names the location of exactly one owned fluent gets an extra column under that owner. The shared column stays. | (c) | **High for (c).** A transformation, freeze or invulnerability becomes something the learner can price for its owner. | small extraction cost | Yes: a join on shared arguments in the state; nothing named | **Adds** columns, removes none |
| **L3** | **Greedy target on exploratory plies.** When the move from s_t was random, fit s_t to the one-ply greedy value that `choose` already computes, not to V(s_{t+1}). | (a), (b) | **Medium.** Stops a 10–25% random policy from diluting what a lead is worth: SARSA → Q-learning at the root. | +10–25% evaluation on exploratory plies only | Yes | No change |
| L4 | **TD-leaf at depth 2** (`run(..., searcher=)`, already built). | all | High but uncertain. Positions resemble deployment, and captures 2 plies deep convert, so games finish. | **~10x** per game | Yes | No change |
| L5 | Adagrad with an initial accumulator, so no feature takes a full ±alpha sign-step on one observation. | (a) contributing | Low to medium. Smaller early lock-in on rare indicators. | 0 | Yes | No change |
| L6 | Learn from truncated games: bootstrap every state but the last. | Cause 1 | **Uncertain, possibly negative.** It adds only consistency targets from shuffles, which say nothing about material. Discarding them currently biases the data toward decisive games, which may *help* material. | 0 | Yes | No change |
| L7 | Several seeds, choose one by a pre-declared rule | seed spread | Treats the symptom. Used inside the plan below, not as a fix on its own. | ×3 compute | Yes | No change |

**Rejected:**
- A discount, for the reasons under (c).
- Any feature removal: forbidden.
- Hand-written priors such as "pawn = X", "penalise transformations" or "boulder danger":
  forbidden.

## Declaration

**The method's limit, stated first.** Each change below has a certificate about the
**learning procedure**: what it can represent, which data it sees, which target it fits.
No class in `strictly-better-method.md` covers the **retrained player**. Retraining moves
every weight, and the method says so ("Retraining a vocabulary to fix one column. Every
weight moves; no class applies.").

So, for the player:
- the pre-race measurements M1–M5 below are **refusal gates**, declared now;
- the race is the GDL race rule, which can refuse;
- a pass is the evidence the user has accepted for retrained GDL evaluations, not a proof.

### Step 1 (its own issue and PR, first): L2, #483, old bug

- **Claim.** With the extra owner columns, the learner can represent every evaluation it
  could before, plus evaluations that tell whose queen form, freeze, invulnerability,
  royal status or arming is in play.
- **Class: MONOTONE in representable evaluations.** Every old column is kept with the same
  value, and columns are only added.
  - *Premise:* old columns are IDENTICAL on a wide sample of positions (≥ 2,000 Royal
    Chess positions from saved games).
  - *Premise:* the new columns are antisymmetric under the colour swap
    (`test_symmetry.py`, #479).
- **On m,n,k:** the feature dictionaries are IDENTICAL, since there is no role-less
  located fluent. This is checked on every m,n,k board in the test suite.
- **Tests:**
  - a unit test of the `owner_check.py` case: the two positions must now differ;
  - the blindness test (#481/#482) passes;
  - the decorrelation drops are re-read and recorded.

### Step 2: the recipe L0 + L1 + L3 (with L2 present), three frame seeds

- **Claims:**
  0. With L0, every game that finished under the old cap finishes the same way, and every
     game the old cap cut off at 250 now teaches, because it runs until the rules end it.
  1. With L1, the training set contains finished games with large material imbalances.
     Its start-state support strictly contains the old one, since the initial position is
     still used for 50% of games.
  2. With L3, no TD target is taken across a move the evaluated policy did not choose.
- **Certificate classes:**
  - **L0: MONOTONE in outcome-labelled data, per game.** The cap is only a stop
    condition. A game that ends before ply 250 is played and labelled identically under
    either cap, so the set of labelled games can only grow. *Premise:* the cap appears
    nowhere but the stop test. Checked by reading `play_and_learn` and with a test that
    replays a fixed seed under both caps.
    *Caveat:* later games consume the random stream differently, so the run as a whole is
    not identical. The certificate is per game.
  - **L1: MONOTONE in coverage.** Every start state of the old recipe keeps positive
    probability, and new ones are added. *Premise:* the initial position's share is ≥ 50%,
    a constant checked in a test.
  - **L3: UNSOUND.** It removes bootstrapping across a random move, an operation whose
    premise ("s_{t+1} follows the evaluated policy") is false on **every** exploratory ply.
    *Premise, discharged by construction:* the ply carries the exploration flag that
    `play_and_learn` already draws.
  - **L1 and L3 on m,n,k:** the learner's procedure changes there too, so M5 measures it.
- **Seeds:** 71, 601, 72, with the frame extractor. **Selection rule, declared now:** the
  seed with the lowest calibration error (ECE, M3) races. Ties go to the lower seed number.

**Pre-race measurements: refusal gates, all declared now.** Each is measured on every seed
unless marked.
- **M1, games finish.** In 12 self-play games from the initial position (epsilon 0.1),
  at least **9/12 finish within 250 plies**. The games run uncapped; 250 is only where
  their LENGTH is read, never a stop. It tests whether the new weights stopped shuffling,
  not whether the absent cap
  hides it.
  - Now: frame_w71 1/12, gdl_w71 12/12.
  - Also, in training, **≥ 90% of games end with an outcome** (are learned from).
    Random-ply starts skip turn 1, so the trainer gets an explicit counter for this in the
    payload. Now frame_w71 is at 43%.
- **M2, prices.** The pawn removal price is **≥ 0.10** on all three seeds, and all five
  prices are > 0 on all three.
  - Now: frame_w71 0.066; the GDL seeds 0.136 and 0.162.
  - Cross-seed spread: max/min **≤ 2.0** for each piece. Now the GDL seeds' rook is at 2.4.
- **M3, calibration.** In 24 self-play games (12 from the initial position, 12 from
  random-ply starts), all of these hold:
  - ECE over 10 value bins **≤ 0.10**;
  - mean V at a piece lead ≤ −4 is **≤ 0.30**;
  - mean V at a piece lead ≥ +4 is **≥ 0.70**.
  - Now: gdl_w71 on its own distribution reads .15 and .85. frame_w71 in the race read
    .435 at ≤ −6.
- **M4, waste.** In the same sample:
  - plies at an already-seen state **≤ 5%** (now frame_w71 18.8%, gdl_w71 0.7%);
  - transformations followed by another transformation by the same side within 4 of its
    own turns **≤ 25%**. This is reported if there are fewer than 10 transformations.
    Race reference: FRAME 48%, GDL 33%.
- **M5, second game.** On m,n,k (the `_make_mnk` boards of `lgref/tests/test_bootstrap.py`,
  graded by `validate` against exact play), the optimal-action rate with L0 + L1 + L3 is not
  lower than the current recipe's by more than one standard error. The mean is taken over
  the same 3 seeds. A modified-rule check: a 3x3 k=3 board.
  - Plus a chess-like GDL game through the general path: `lgref/identify/testgames/skirmish.gdl`
    via `gdl.load`, 3 seeds each recipe.
  - Its piece removal prices must not fall by more than the cross-seed standard error, and
    its self-play finish rate must not fall.

**The race**, run only if M1–M5 all hold:
- The selected seed plays gdl_w71 at depth 4 with quiescence 2. It uses the #474 opening
  scheme (4–14 random plies, seeded by game index) and alternates colours.
- **After 20 games:** PASS at ≥ 60% with a Wilson lower bound > 50%, which means
  **≥ 15/20**. FAIL at ≤ 40% (**≤ 8/20**). Otherwise extend to 40.
- **At 40 games:** PASS at **≥ 27/40** (Wilson lower bound > 50%). Otherwise FAIL.
- Every game is saved gzipped as played.

**If M1–M5 fail:**
- If M1 or M3 fails, the fallback is L4 (TD-leaf at depth 2). It gets its own declaration
  and is not started without one.
- If only M2's spread fails, L5 is the next candidate.

### Compute

- **Training per seed:** frame_w71 took 6.8 h (contended, mostly 250-ply games);
  gdl_w71 3.5 h; gdl_w601 4.9 h. L0 lengthens the games the old cap cut off: 211 to
  1,179 plies in the sample, roughly 2–3x for a seed that shuffles. L1 should shorten games.
  L3 adds at most 25% evaluation on exploratory plies.
  - Expect **5–15 h per seed**, so three seeds in parallel take **about 15 h wall** and
    **about 30 CPU-hours**.
  - If the frame seeds stop shuffling early, as L1 and L2 intend, this falls toward the
    gdl seeds' 3.5–5 h.
- **M1–M4 samples:** about 30 min per seed.
- **M5:** m,n,k under 30 min; skirmish about 1–2 h for 6 short runs.
- **Race:** about 50 min per game at depth 4, run 2 at a time. That is **about 8 h for 20
  games** and about 16 h if it extends to 40.
- **Step 1 (L2):** code and tests only, about 1 h of suites.

---

## Implementation (#484 PR) and amendments made before training

**Built:**
- `lgref/experiments/bootstrap.py`:
  - `run(..., starts=(share, low, high), greedy_targets=, stats=)`;
  - `random_starts(...)` (L1), which uses its own random stream;
  - `play_and_learn(..., greedy_targets=, stats=)` (L3, TD-root only).
- `tools/train_royal_chess.py`: no move cap (L0), `--random-starts SHARE` (L1, K on [2, 30])
  and `--greedy-targets` (L3). The payload records `recipe` and `stats` (`games`,
  `finished`, `updates`). M1's "games learned from" is read from `stats`.
- **Every option is off by default.** A test checks that the off values reproduce the
  plain run weight for weight.

**Tests** (`lgref/tests/test_bootstrap.py`), with mutation checks:
- **L3** on a hand-built two-ply game: the greedy move wins and the explored move loses.
  The plain target learns s0 is losing; the greedy target learns it is winning.
  Mutation: ignoring the greedy target fails this test.
- **L3** at epsilon 0 is identical to the plain run.
- **L0's premise:** a game that ends under a cap is learned identically under a longer cap.
  A capped game is counted and not learned from.
- **L1:** the declared share, the K range, a start is never a finished game, and the
  learner's random stream is untouched. Mutation: sharing the learner's stream fails two
  tests.

**Amendments, all decided before any training:**
1. **#483 is merged first**, so the retrained seeds carry the `Of:` ownership columns.
   - Decorrelation never drops them (`NEVER_DROPPED_PREFIXES`), and the other 25 drops
     are unchanged.
   - What Step 1 claimed still holds: columns were only added.
   - Removal prices in M2 are still taken by removing the piece. They now also include
     any `Of:` column the removed piece carried (a queen's form), which is correct.
2. **Old bug #490.** Decorrelation drops `captured_friendly@0=bishop` on a 16-game
   coincidence, and a 32-game held-out sample shows it is not redundant. If #490 is fixed
   before training starts, the seeds are trained with the fix. Otherwise the payload's
   `dropped` list is reported beside M2, and the bishop-form flag is named as a known
   blind spot of these seeds.
3. **M1's training-side measure** reads `stats['finished'] / stats['games']`. The
   `support['turn_number@0is1']` proxy undercounts once random starts skip turn 1.

**Phase 2 command, per seed**, run in a clean clone of main with the compiled build:

    tools/train_royal_chess.py SEED OUT 6 60 --gdl --frame \
        --random-starts 0.5 --greedy-targets

### Amendment: NO MOVE CAPS (user rule, 2026-12-05), made before training

> Never truncate a game unless the user says so. The only reason to pause or stop one
> without asking is preventing memory overload.

No Royal Chess game run so far has passed about 2,000 turns. Every game is finite under the
rules: the repetition rule plus the decisive endings. So **L0 is now "no cap"**, replacing
"raise the cap to 1,500".

**What changes:**
- `bootstrap.play_and_learn` and `bootstrap.run` default to `max_turns=None`, which means
  no cap. An engine that takes a cap as a number gets `bootstrap.UNCAPPED = 10 ** 9`, the
  value the races use. The Royal Chess engine needs a number (`turn_number >= max_turns`),
  so `None` cannot reach it.
- The trainer passes no cap. Its thin-position factory and the `decorrelate` sampler use
  the uncapped engine. The `--cap` option is gone.
- A cap remains possible only where a caller writes one explicitly.

**What is measured:**
- Each game's length in plies goes to the log (one line per round) and to the payload's
  `stats['game_plies']`, so very long games are visible.
- No watchdog stops a game. memguard's memory watchdog is the only stop.
- M1's "finish within 250 plies" now measures game length only. The M1, M3 and M4
  self-play samples run uncapped too.

**Certificate.** L0's class is unchanged, MONOTONE in outcome-labelled data per game, and
it is now stronger: no game goes unlabelled for length.

**Test.** `lgref/tests/test_no_move_caps.py`:
- A 5,000-ply game ends only by its rules.
- `run` and the random starts pass no cap.
- The Royal Chess trainer, captured without training, asks for no cap. Its engine, plain
  or thin, is not over at ply 5,000 with no winner.
- Mutation checks: each of four caps (the trainer's `max_turns`, both bootstrap defaults,
  and the thin-position factory) fails the test.

**Compute.** Uncapped games are as long as the rules make them. In the phase-1 sample,
frame_w71's longest game ran 1,179 plies in 776 s. A seed that shuffles can take several
times longer than under the old cap. That is accepted: accuracy comes first for training.

---

## Amendment 2 (#510): a discounted TD target pulled toward even. Declared before any code.

**Why this amendment exists.** The L0 + L1 + L3 seeds learned from every game, and their
prices and loss-awareness improved a lot. The gates still refused the race. The headline
failure is M4:
- 21.8% and 24.2% of plies were at an already-seen state;
- 85–93% of transformations were undone within 4 turns;
- a queen flipped between knight and base form dozens of times a game.

`why_transform.py` traced the cause. A transformation wins by a near-tie (0.795 against
0.793) because it works as a pass: no piece moves, so the opponent never sees
`spatial_move_last_turn`. This is cause (c2). The undiscounted TD target is indifferent to
tempo: a win in 400 plies is worth exactly as much as a win in 4, so stalling costs nothing.

The user chose this option (option 1) first. TD-leaf (option 2) follows only by the rule
below.

### The change, L4: discount toward even

Let `raw_t` be the target the learner uses today for the state `s_t` recorded before
mover `m_t` plays. It is one of three things, from `m_t`'s point of view:
- the game's outcome, if `s_t` is the last recorded state of a finished game;
- the greedy one-ply value, if the move from `s_t` was exploratory (L3);
- otherwise `1 − V(s_{t+1})`, or `V(s_{t+1})` when the same side moves again.

The new target is

    target_t = 0.5 + γ · (raw_t − 0.5)

**Each ply moves the target a factor γ closer to even (0.5).** The value of a position
then becomes the discounted value of its outcome. For a game that ends k plies after
`s_t`, with no exploration, the fixed point is

    V(s_t) = 0.5 + γ^k · (outcome − 0.5)

- **A forced win in k plies** is worth `0.5 + γ^k / 2`, so a win in 1 beats a win in 3.
- **A forced loss in k plies** is worth `0.5 − γ^k / 2`, so the losing side prefers delay.
  That is the correct value of resisting, not a reward for stalling: the winning side now
  pays for every wasted ply, so it is the one that has to make progress.
- **Terminal values** are unchanged. The engine's own result anchors the last recorded
  state, and the discount applies to it like any other target, so the state before a win
  is worth `0.5 + γ/2`. One-ply choice still reads a terminal child exactly (1, 0.5 or
  0): taking a win now is always best.
- **Draws:** an outcome of 0.5 stays 0.5 at every distance, because the pull is toward
  0.5. A draw is not made better or worse by being far away.
- **Truncation:** none. There are no caps (user rule), so every game has an outcome.
- **Nothing hand-written.** No action, piece or form gets a penalty or payoff. The
  discount is a property of the target, the same for every game, and every weight is
  still learned. No feature is removed.

### The discount value, fixed now and not tuned

**γ = 0.995 per ply.** That gives an effective horizon of 1/(1−γ) = 200 plies, close to the
mean length of the L0–L3 training games (154, 175 and 364 plies). So a game's outcome still
reaches back to its opening, and each wasted ply costs 0.5% of the distance from even.

γ will not be changed in response to M results or races. If it fails, the next step is
option 2, not a different γ.

### Certificate

**MONOTONE in tempo.** For two lines that reach the same outcome, the shorter one is worth
strictly more to the winner and strictly less to the loser, whenever the outcome ≠ 0.5 and
γ < 1. The undiscounted target scored them equal.

The premise is that the fixed point above holds for the learner's target. It is discharged
by hand-built tests:
1. A forced win in 1 scores above a forced win in 3.
2. In a winning position, a pass that loops back scores below the move that makes
   progress.
3. Both properties fail with γ = 1. That is the mutation check, and it shows the tests
   actually measure the discount.

### Generality

The code names nothing from Royal Chess. It is checked on m,n,k: the existing learned-value
test must still beat chance with γ = 0.995. M5 reruns with the discount added.

### Gates: unchanged thresholds, with M4 as the headline

The gates are M1–M5 exactly as declared above, with the same thresholds, the same
uncapped samples and the same seeds (71, 601 and 72). The recipe is L0 + L1 + L3 + L4.
**M4's repeated-state plies ≤ 5% is the headline gate.** The race against gdl_w71 runs
only if every gate passes on every seed, with the same seed-selection rule and the same
GDL race rule.

### When to move on to option 2

- **If M4's repeated-state share is above 5% on any seed,** option 1 has failed its
  purpose. Amendment 3 then declares TD-leaf targets from search (option 2), declaration
  first. Training L4 + TD-leaf follows only after that.
- **If M4 passes but another gate fails,** the results go to the user for a decision.
  Option 2 is not started automatically.
