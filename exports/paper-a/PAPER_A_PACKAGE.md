# Paper A: recovering game mechanics from GDL descriptions — the complete results package

**What this is.** One self-contained document from which a writer with
no access to the repository can write Paper A. It gives the research
question, the definitions, the benchmark, the methods, every metric's
exact definition, the protocol and its freeze, all results (with their
intervals and comparison lines), the subjective reviews (labelled as
such), the refused designs and departures, the limitations, and how to
reproduce everything.

**How it was made.** `exports/paper-a/build.py` generated this file
from `exports/paper-a/template.md` and the repository's generated
result documents. Every table is copied with its exact numbers, and its
source file is cited under it. Do not edit numbers by hand: the test
`lgref/tests/test_paper_a_export.py` rebuilds this file and fails if it
differs. Per-game rows that are too bulky for this file are in
`tables/*.csv`; their index is in Appendix C.

**Status (2026-12-14).** Built from the repository's `main` branch.
**V2's representative in the tables: V2.2** (V2.2
status: frozen; the user's decision of 2026-12-07). V2.0 and V2.1
are in the appendix of superseded versions. **V2.3** (Section 4.3) is
V2.2 plus changes judged by the user's strictly-better rule; its design
(C3F) was adopted by the user on 2026-12-14, with two losses disclosed,
and is **not frozen**: amendment 10 is in progress. Its declaration and results are
on the unmerged branch of #532 (`claude/v23-value-flow-532`, at
09ccc2c); numbers from there are copied by hand with their file named.
Not yet measured: **TO FILL AFTER THE V2.3 FREEZE** (V2.3's test and
held-out runs, whether it replaces V2.2 as representative, the final
tables, the human check, the final Royal Chess run). In progress: #559,
#560 and hidden-information targeted changes (Section 3).
The working title keeps the word "mechanics" as given. Everywhere else
the project's terminology is used (Section 2).

---

## 1. Research question and contributions

**Question.** Given only a game's rules written in the Game Description
Language (GDL), can a program find which **computer-readable
statements** together make up each **identified game rule**, in a form
that can be switched off cleanly to measure that rule's effect?

The protocol asks five questions:

1. **Rule units.** Do the groups a method finds match the rules a
   reader would name?
2. **Shared dependencies.** Are statements that serve several rules
   recognised as shared, rather than awarded to one rule?
3. **Overlapping membership.** Is overlap scored correctly, rather than
   hidden by a metric made for hard partitions?
4. **Representation invariance.** Does the grouping survive rewrites
   that keep the game the same?
5. **Intervention validity.** When a group is switched off, is the
   result a valid game, and does it change what the targeted rule
   governs and nothing else?

**Contributions** (as the results support them now; the earlier
headline, built on V2.0, is kept in Appendix E):

1. **A benchmark with development, test and held-out sets cut by
   family** (Section 3): 8 development games (homestead, 303 statements,
   added in #491; three more joining under #559, in progress), 15 test
   games (seen: V1, V2.0, V2.1 and V2.2 were each run on them once,
   after their freezes) and 6 held-out games no method has grouped
   (6 more being added under #560, in progress). Each game has a
   provisional reference sheet and blind reference removals of its rules
   (a few rules not covered); targeted rule changes with executable
   probes exist for 12 rules of the 7 frozen development games, 4 of
   homestead and 20 of the test games, and are being extended to the
   hidden-information games (Section 3; counts TO FILL).
2. **Objective, behaviour-based metrics for a rule grouping**: the
   primary measure removes each DISPLAYED group and compares the result
   atom by atom (legal moves, endings, payoffs, successors) with the
   blind reference removal of the closest rule (Section 7.0); the pool
   metrics (rule changes of the closest ablation, 0 = exact) measure
   ablation capability.
3. **A controlled comparison** of LGREF's versions (V1 static statement
   graph, V2 hierarchy of candidates) with nine baselines and a
   shape-matched random null (V0), development then test.
4. **LGREF V2.2**, declared, developed on development games only,
   frozen (2026-12-07) and run once on the test set (Section 4.1).
5. **Representation invariance** (question 4): every version's grouping
   changes when the same game is written differently (Section 7.9).
   **V2.3** reads statements through how values flow into the GDL
   keywords; on the development games its consistency under the five
   representation rewrites is 0.999 against V2.2's 0.921. Its test-set
   and held-out results: TO FILL AFTER THE V2.3 FREEZE.
6. **Royal Chess as an inspected case study** (Section 7.10), never a
   tuning target and not a Paper A game.
7. **Negative findings, reported as results** (Section 7.7): V2's pool
   ties its own shape-matched null; V1 almost never gives a clean
   ablation; removing a whole displayed group mostly leaves an invalid
   game; on the test set's displayed-group removals under ownership V2.2
   does not beat V2.1 and loses to V2.0; V2.3 does not pass the strictly-better
   rule against V2.2 on homestead's removal check (0 / 43 / 2).

## 2. Definitions and terminology

The project's terminology (authoritative: `docs/spec/project-overview.md`)
is a chain:

**computer-readable statements → identified game rules → gameplay
roles → measured gameplay effects.**

Paper A covers the first arrow. Use these words in the paper; do not
call statements "clauses" and do not call rules "mechanics" (the working
title is the one exception).

- **Statement**: one GDL rule or fact of the description, in infix HRF
  (the Stanford/Epilog dialect), for example
  `legal(P, mark(M,N)) :- true(control(P)) & true(cell(M,N,b))`. A
  prefix `or` body is split into one statement per branch.
- **Identified game rule** (here **rule**, or **group**): a set of
  statements a method proposes as one rule of the game. Groups may
  overlap: a statement may serve several rules.
- **Grouping**: a method's set of groups for one game.
- **Reference sheet** (provisional): a hand-written grouping of a game's
  statements into rules, written by Claude, the method's author. Used
  only by the subjective metric BCubed.
- **Reference variant** (targeted rule change): a prespecified edit of
  the game's text that removes or changes one rule, with **probes**
  (states and expected legal moves, endings, payoffs or facts). Each
  variant is an executable specification of what "this rule switched
  off" means.
- **Intervention / ablation**: the description with one group switched
  off. Two procedures build it from a group:
  - **ownership** (primary): the group's statements are split
    structurally into those it owns (deleted), guards (tests relaxed at
    their call sites) and statements others need (kept);
  - **delete-group**: every statement of the group is deleted.
- **Valid intervention**: the description loads, the start state is
  playable and not already terminal, and no visited state is
  non-terminal with a role that has no legal move, or terminal with two
  goal values (checked on the state set S and 40 seeded random games of
  the intervention). An intervention that deletes and relaxes nothing
  is **empty**: attempted, never valid.
- **State set S**: fixed per game before scoring. All reachable states
  when there are fewer than 10,000; otherwise the states of 200 seeded
  random games of the game plus 50 of each reference variant; plus the
  probe states.
- **Atoms** of a description over S: `legal(s, role, move)`,
  `terminal(s)`, `goal(s, role, value)` at terminal states, and
  `next(s, joint move, s')`. changed(X) = atoms(X) Δ atoms(base).
- **Closest ablation** of a rule for a method: among the method's valid,
  non-empty interventions that change something, the one with the
  smallest exactness against that rule's reference ablation; ties by
  smaller collateral, then group order. The question is whether the
  grouping *contains* a clean ablation of the rule.
- **Language** statements: board geometry and coordinate or counting
  arithmetic (for example `succ`, `index`, `opponent`). By the user's
  convention these are not rules and not ablation candidates.
- **Setup statements**: language, the initial position (`init`), and
  role and outcome declarations. A piece type's starting placement
  belongs to that piece's rule group.
- **Development set** (dev) and **test set** (test): see Section 3.
  They are never pooled.
- **Objective** metrics measure behaviour or a method's agreement with
  itself. **Subjective** metrics (BCubed against the provisional
  sheets, blind Claude reviews) are secondary and never the verdict.

## 3. The benchmark

There were two sets, development and test, until 2026-12-08, when the
user added a third, **held-out** set. The sets are cut by family (two
encodings of one game, or a game and its variants, are always in the
same set) and are never pooled. Pinned in `lgref/bench/catalog.py` and
`lgref/tests/test_paper_a_benchmark.py`.

**Development set (8 games).** The method may be developed, tuned and
debugged on these. The first seven are the development set of the V1,
V2.0 and V2.1 freezes (`catalog.FROZEN_DEV`); homestead joined on
2026-12-05 (#491).

| game | why it is in development |
|---|---|
| tic-tac-toe | the plan's control: placement vs line detection vs ending |
| Nim | the plan's control: taking objects vs turn alternation vs ending |
| Corridor | the plan's failure-analysis game: blocking and tempo merge into movement |
| 5x5 Breakthrough | a pilot that establishes the protocol |
| 4x4 Othello | a pilot that establishes the protocol |
| drop-three | used before Paper A to make a choice: a #315 tuning game. A game a choice was made on cannot be a test game |
| Monty Hall | used before Paper A to make a choice: the #315 adoption decision was decided on it |
| Homestead | a LARGE game (303 statements, 46 reference rules), added after the V2.1 freeze so that the development set has a description large enough to show oversized groups (#491) |

*Source: `docs/paper-a/protocol.md`, table 2 (under "The benchmark: development, test and held-out sets"); CSV `tables/protocol__02_the-benchmark-development-test-and-held-out-sets.csv`.*

**Test set (15 games).** No choice is ever made on these; each
version is scored on them only after its freeze. **Disclosed: the test
set has been seen.** V1, V2.0, V2.1 and V2.2 were each run on it once,
after their freezes, so every V2.x result on it was known before V2.3's
development began (`finish-plan-2026-12-08.md`, decision 1.2). V2.3 is
developed on development games only; its single test-set run will be
reported, but the held-out games are the unseen test.

| game | why it is in test |
|---|---|
| skirmish, muddy children | run through identification before Paper A, and their scores were published (#315). Never used for any choice: only reported |
| Kuhn poker, Leduc hold'em, Russian cards, Cheryl's birthday | in the repository before Paper A. Never scored against a grouping, never used for any choice |
| kalah_mini, dotsboxes_2x2, hex_3x3, checkers_4x4, foxgeese_mini, chomp_3x3, synth_independent, synth_shared, synth_redundant | written **after** the freeze. Named now, so the list cannot be chosen after the results are seen |

*Source: `docs/paper-a/protocol.md`, table 3 (under "The benchmark: development, test and held-out sets"); CSV `tables/protocol__03_the-benchmark-development-test-and-held-out-sets.csv`.*

**A large development game added after the V2.1 freeze (2026-12-05).**
`homestead`, a two-player economy game of 303 statements with 46
reference rules, written by a fresh Claude agent that ran no grouping
method on it before committing it, checked against a plain-Python
implementation over 3,000 random games (60,507 states, 0 problems). It
was added at the user's decision because no development game was large
enough to show the oversized-group defect the user saw on Royal Chess
(not a Paper A game; Section 7.10). The frozen V1, V2.0 and V2.1 results were measured on the 7
original development games and are unchanged (`catalog.FROZEN_DEV`).

**Full-coverage reference removals (2026-12-05).** Besides the targeted
changes below, one reference removal per rule of every game (the 7 frozen
development games, homestead and the 15 test games; the six held-out
games followed in #534), written BLIND by a
fresh Claude agent that never saw any grouping, run output or result
table, from each game's plain-words rules and its GDL only, with probes
and well-formedness checks; a few admissible alternatives where a rule's
granularity is ambiguous. They score the displayed-group removals
(Section 7.0). The targeted variants and every result that used them are
unchanged.

| game | set | rules | coverage | alternatives | not covered | reused |
|---|---|---|---|---|---|---|
| tictactoe | dev | 4 | 4 | — | — | — |
| nim | dev | 3 | 3 | — | — | — |
| corridor | dev | 6 | 6 (1 no_effect) | — | — | no_boundary, no_blocking |
| breakthrough5 | dev | 5 | 4 | 2 for ordinary_movement (`alt_no_straight_move`, `no_diagonal_move`) | ordinary_movement | no_capture, no_far_row_win, no_diagonal_move |
| othello4 | dev | 6 | 5 | 1 for placement (`place_anywhere`) | placement | no_flip, end_on_pass, place_anywhere |
| dropthree | dev | 5 | 5 | — | — | — |
| montyhall | dev | 6 | 5 | — | sequence | — |
| homestead | dev | 45 | 45 | 5: calendar (`alt_no_seasons`), turns (`alt_turns_red_only`), buying (`alt_no_buying_stone`), ending (`alt_no_fame_end`, `alt_no_round_end`) | — | no_raid, no_wolves, no_drought, no_heating |
| skirmish | test | 6 | 6 | 2 for ending (`alt_no_guard_capture_win`, `alt_no_turn_limit`) | — | no_lancer, no_capture |
| muddychildren | test | 6 | 3 | — | rounds, observing, knowledge | — |
| kuhnpoker | test | 7 | 5 | — | nature, seeing | — |
| leducholdem | test | 10 | 9 | — | seeing | — |
| russiancards | test | 6 | 3 | — | sequence, seeing, bob_announcement | — |
| cherylsbirthday | test | 9 | 5 | — | sequence, nature, telling, knowledge | — |
| kalah_mini | test | 6 | 6 | — | — | no_extra_turn, no_capture |
| dotsboxes_2x2 | test | 6 | 6 | — | — | no_extra_turn, no_scoring |
| hex_3x3 | test | 4 | 4 | — | — | — |
| checkers_4x4 | test | 8 | 6 | — | stepping, man_movement | no_forced_capture, no_promotion |
| foxgeese_mini | test | 7 | 6 | — | geese_movement | no_fox_capture |
| chomp_3x3 | test | 4 | 4 | — | — | single_square |
| synth_independent | test | 5 | 5 | — | — | no_jump, no_light |
| synth_shared | test | 5 | 5 | — | — | no_jump, no_light |
| synth_redundant | test | 6 | 6 (1 no_effect) | — | — | no_jump, no_light, no_lit_step |
| **total** | | **175** | **156** | **10** | **19** | **29** |

*Source: `docs/paper-a/reference-coverage.md`, table 1 (under "Per game"); CSV `tables/reference-coverage__01_per-game.csv`.*

**Held-out set (6 games, 2026-12-08).** Written after every grouping
method's runs, to widen the kinds of game covered; no grouping method
(V1 to V2.3, or any baseline) may run on them before V2.3 is frozen.
`lgref.identify.heldout_guard` fingerprints their statements by shape
(independent of order, argument order and names) and every grouping
entry point refuses them; the one final run is unlocked only by a file
naming the frozen V2.3 commit plus a matching environment variable.
Their sheets and full-coverage removals (no targeted variants) were
written by a fresh Claude agent blind to every grouping and result
(#534). **Six more held-out games are being added under #560**, 12 in
all (in progress: at least 3 with hidden information or chance, one of
200+ statements; same procedure).

| game | statements | kind | check | result |
|---|---|---|---|---|
| lightsout_3x3 | 37 | one player, toggles, six presses | all 769 reachable states | 0 problems |
| goofspiel_3 | 64 | simultaneous bids, scores | all 53 reachable states | 0 problems |
| pentago_lite | 72 | place then turn a quadrant | 3,000 random games, 36,981 states | 0 problems |
| battleship_mini | 42 | GDL-II, hidden ships, shots | first 200,000 states (breadth first) | 0 problems |
| snakesladders_mini | 83 | GDL-II, random die, ladder and snake | all 337 reachable states | 0 problems |
| domineering_4x4 | 41 | asymmetric dominoes | all 2,443 reachable states | 0 problems |

*Source: `docs/paper-a/protocol.md`, table 7 (under "The held-out games (2026-12-08)"); CSV `tables/protocol__07_the-held-out-games-2026-12-08.csv`.*

**Joining development (in progress, #559; user's decision
2026-12-14).** 3x4 Breakthrough (the 5x5 pilot's family), Kriegspiel
tic-tac-toe and Kriegspiel 5,5,4 (tic-tac-toe's family) were excluded:
a relative is in development, so they could not be test games. Joining
development keeps each family in one set. Until #559 merges the catalog
lists them as excluded; their sheets, removals and checks are being
written, for V2.3's battery. They add two hidden-information games to
development (Monty Hall is the only one today). TO FILL when #559
merges: their statement counts and results.

**Statements per game** (from the V2.1 display table): development:
tic-tac-toe 35, Nim 22, Corridor 44, 5x5 Breakthrough 75, 4x4 Othello
75, drop-three 45, Monty Hall 30 (326 in all), and homestead 303
(`protocol.md`); held-out: in the table above; test: skirmish 63, muddy
children 32, Kuhn poker 51, Leduc hold'em 110, Russian cards 133,
Cheryl's birthday 46, kalah_mini 92, dotsboxes_2x2 55, hex_3x3 34,
checkers_4x4 81, foxgeese_mini 91, chomp_3x3 31, synth_independent 33,
synth_shared 33, synth_redundant 34 (919 in all).

**How the new games were written and checked.** The two pilots (5x5
Breakthrough, 4x4 Othello) and the nine fresh test games were written
by Claude in infix HRF. The nine fresh test games were written on
2026-11-27, after the freeze at `ab7b33b`, and no grouping method was
run on them before they were committed. Each game is checked against an
independent plain-Python implementation (`lgref/bench/simulators.py`) in
every visited state: the legal moves of each role, the successor of
each joint move, the ending and the payoff. The check fails on mutated
descriptions (tested). Both implementations were written by Claude, so
agreement rules out encoding slips but not a shared misreading of the
rules. The three synthetic games come from one template
(`lgref/bench/synth.py`): they describe one and the same game with
independent, shared and redundant rule structure, and a test checks
that their reachable states coincide.

| pilot | statements | check | result |
|---|---|---|---|
| 5x5 Breakthrough | 75 | 3,000 random games, 39,044 distinct states | 0 problems |
| 4x4 Othello | 75 | **exhaustive**: all 62,789 reachable states | 0 problems |

*Source: `docs/paper-a/protocol.md`, table 4 (under "The pilots"); CSV `tables/protocol__04_the-pilots.csv`.*

| game | statements | check | result |
|---|---|---|---|
| kalah_mini | 92 | exhaustive: all 113 reachable states | 0 problems |
| dotsboxes_2x2 | 55 | exhaustive: all 5,349 reachable states | 0 problems |
| hex_3x3 | 34 | exhaustive: all 5,514 reachable states | 0 problems |
| checkers_4x4 | 81 | exhaustive: all 1,556 reachable states | 0 problems |
| foxgeese_mini | 91 | 3,000 random games, 21,866 distinct states | 0 problems |
| chomp_3x3 | 31 | exhaustive: all 38 reachable states | 0 problems |
| synth_independent | 33 | exhaustive: all 73 reachable states | 0 problems |
| synth_shared | 33 | exhaustive: all 73 reachable states | 0 problems |
| synth_redundant | 34 | exhaustive: all 73 reachable states | 0 problems |

*Source: `docs/paper-a/protocol.md`, table 5 (under "The fresh test games (stage 5, #370)"); CSV `tables/protocol__05_the-fresh-test-games-stage-5-370.csv`.*

The 5x5 Breakthrough pilot is built so that the straight move, the
diagonal move and the diagonal capture are one action with one board
update, and the ending's mobility test repeats all three; 4x4 Othello
has one relation (`closes`) deciding both legal placements and flips,
and another (`canplace`) deciding both passing and the ending. These
couplings are deliberate tests of shared dependencies. Random play never
traps the fox in foxgeese_mini, so the geese's win is exercised only by
hand-built positions and probes.

**Reference variants and probes.** A `changed` probe must hold in the
variant and fail in the unmodified game; an `unchanged` probe must hold
in both; a `no_effect` change has only `unchanged` probes and is a
negative control. Every reference variant must itself be a well-formed
game. `check_references` enforces all of this.

Development set:

| game | change | kind | probes (changed / unchanged) |
|---|---|---|---|
| breakthrough5 | `no_capture`: diagonal captures disabled | targeted | 3 / 5 |
| breakthrough5 | `no_diagonal_move`: no diagonal move onto an empty square | targeted | 2 / 3 |
| breakthrough5 | `no_far_row_win`: reaching the far row does not end the game | targeted | 2 / 3 |
| othello4 | `no_flip`: nothing flips; placements must still outflank | targeted | 1 / 3 |
| othello4 | `place_anywhere`: outflanking no longer required to place | targeted | 4 / 2 |
| othello4 | `end_on_pass`: the game ends when the player to move cannot place | targeted | 1 / 3 |
| tictactoe | `no_diagonal_line` | targeted | 1 / 3 |
| tictactoe | `no_column_line` | targeted | 1 / 2 |
| nim | `take_one_only` | targeted | 1 / 2 |
| nim | `last_taker_wins` | targeted | 1 / 2 |
| corridor | `no_blocking` | targeted | 2 / 1 |
| corridor | `no_tempo` | targeted | 1 / 2 |
| corridor | `no_boundary`: the redundant guard lifted | **no_effect** | 0 / 2 |
| homestead | `no_raid`: no settler may raid | targeted | 2 / 2 |
| homestead | `no_wolves`: wolves never take a sheep | targeted | 2 / 2 |
| homestead | `no_drought`: no round-3 drought | targeted; **replaces** a statement | 2 / 2 |
| homestead | `no_heating`: no winter heating or freezing | targeted | 2 / 2 |

*Source: `docs/paper-a/protocol.md`, table 8 (under "Reference variants and probes"); CSV `tables/protocol__08_reference-variants-and-probes.csv`.*

Test set (written 2026-11-27, after the freeze, before any grouping of
those games was seen; until now the 5 hidden-information test games had
no variants, as Monty Hall on dev):

| game | change | kind | probes (changed / unchanged) |
|---|---|---|---|
| skirmish | `no_lancer`: no lancer moves; lancers leave the start (placement convention) | targeted | 2 / 2 |
| skirmish | `no_capture`: no piece lands on an enemy | targeted | 2 / 2 |
| skirmish | `guard_orthogonal`: the guard never steps diagonally | targeted | 2 / 2 |
| kalah_mini | `no_extra_turn` | targeted; drops a conjunct | 2 / 2 |
| kalah_mini | `no_capture` | targeted | 2 / 2 |
| dotsboxes_2x2 | `no_extra_turn` | targeted; drops a conjunct | 2 / 1 |
| dotsboxes_2x2 | `no_scoring` | targeted; drops a conjunct | 2 / 2 |
| hex_3x3 | `misere`: joining your edges loses | targeted; **replaces** statements | 2 / 2 |
| checkers_4x4 | `no_forced_capture` | targeted; drops a conjunct | 2 / 2 |
| checkers_4x4 | `no_promotion` | targeted; drops a conjunct | 2 / 2 |
| foxgeese_mini | `no_fox_capture` | targeted | 2 / 2 |
| foxgeese_mini | `geese_no_sideways` | targeted | 2 / 2 |
| chomp_3x3 | `single_square`: a bite eats one square | targeted; **replaces** a statement | 2 / 1 |
| chomp_3x3 | `poison_wins` | targeted; **replaces** statements | 1 / 1 |
| synth_* (each) | `no_jump`, `no_light` | targeted | 2 / 1 each |
| synth_redundant | `no_lit_step`: the redundant rule removed | **no_effect** | 0 / 2 |

*Source: `docs/paper-a/protocol.md`, table 9 (under "The test set's references (stage 5, #373)"); CSV `tables/protocol__09_the-test-set-s-references-stage-5-373.csv`.*

The first experiment is Breakthrough `no_capture`: the capture is
illegal; the ordinary diagonal move is still legal; a move onto the far
row still wins; and, most tellingly, a pawn whose only forward options
were captures now has no move, so its player loses. That probe fails
any intervention that removes the capture permission but leaves the
capture in the ending's mobility test.

**Targeted changes for the hidden-information games (in progress; the
user's decision of 2026-12-14).** Experiments 1 and 5 are being extended
to dev: kriegtictactoe, kriegmnk_5_5_4, montyhall, plus dropthree; test:
muddychildren, kuhnpoker, leducholdem, russiancards, cherylsbirthday.
They are written blind, after the V1-V2.2 freezes, and the frozen
methods will be rerun on them, labelled post-freeze. A change that only
affects what a player sees (`sees`) is invisible to the behaviour
comparison, so none is written. TO FILL when the games agent's PR
merges: the changes, their counts and the reruns.

**Who wrote what** (a circularity the paper must state):

| artefact | author | status |
|---|---|---|
| LGREF (`lgref/identify/`) | Claude, across earlier sessions | the method under test |
| pilot games (`lgref/bench/games/`) | Claude, #347 | checked against a second implementation (below) |
| large development games (`lgref/bench/games/`) | Claude, #491 (2026-12-05) | checked against a second implementation (below) |
| reference groupings (`lgref/bench/references/*.csv`) | Claude | **provisional**. Not human annotations |
| reference variants and probes (`lgref/bench/variants/*.yaml`) | Claude | executable specifications, derived from each game's stated rules |
| annotation packet (`docs/paper-a/annotation/`) | Claude | blank; for human annotators |
| held-out games and their simulators (`lgref/bench/games/`, `lgref/bench/simulators.py`, 2026-12-08) | Claude | checked against a second implementation; no grouping method has seen them (see "The held-out games") |
| held-out reference sheets, kinds, fixed-table verdicts and full-coverage removals (`lgref/bench/references/`, `lgref/bench/variants_full/`, #534) | a fresh Claude agent, blind to every grouping, to the method and to every result, from the plain words and the GDL only (2026-12-08) | **provisional**, like every sheet; 33 rules: 29 coverage variants (1 no_effect), 4 alternatives, 4 not covered; see `docs/paper-a/reference-coverage.md` |
| full-coverage reference variants and probes (`lgref/bench/variants_full/*.yaml`, #505) | a fresh Claude agent, blind to every grouping and result, from the plain words and the GDL only (2026-12-05) | one reference removal per rule of every dev and test sheet; see `docs/paper-a/reference-coverage.md` |

*Source: `docs/paper-a/protocol.md`, table 1 (under "Who wrote what"); CSV `tables/protocol__01_who-wrote-what.csv`.*

The reference sheets of the controls (tic-tac-toe, Nim, Corridor,
skirmish, muddy children) were converted mechanically from labels an
earlier Claude session wrote (`ground_truth.py`, issue #315). The pilot
sheets were written by hand before any grouping method ran on the
pilots. The test sheets were written after the freeze, under the user's
conventions (geometry and arithmetic are language; a piece type's
starting placement is in its rule group). All are **provisional**: no
human annotation exists yet (Section 11).

**A slip, recorded.** While checking the language reference, the setup
report was run on skirmish and kalah_mini after their sheets and before
their variants were written. Its second column is computed from LGREF's
grouping; only the language verdict was printed, not the groups. The two
games' changes are those planned from their descriptions beforehand.

## 4. Methods

### 4.1 LGREF identification versions

One numbering covers every build of LGREF's rule identification
(`docs/lgref-versions.md`). A **major version** changes what information
decides which statements go together; a **minor version** changes the
groups or interventions within that source of information. The
**representative** of a major version is its latest sub-version.

| Version | Representative | How it groups statements | Run it today |
|---|---|---|---|
| **V0** | V0.0 (8d8a0ed) | at random, matched to V1's group sizes and overlap pattern | `lgref.bench.methods.METHODS['random_matched']`; `lgref identify --compare random` |
| **V1** | V1.8 (ab7b33b) | modularity community detection on the typed statement graph, with an overlap step and the ownership split | `lgref.bench.methods.METHODS['lgref']`; `lgref identify` |
| **V2** | V2.2 (99d89c4) | a hierarchy of candidate groups from single statements up (consensus communities, average-linkage merges, name-token groups), each ablated against its own level; a separate rule level for display, one group per rule as far as possible (rule keys from `legal` and `does`, helpers placed with their users), every statement in exactly one group | `lgref.bench.methods.V2_METHODS['lgref_v22']` |

*Source: `docs/lgref-versions.md`, table 2 (under "Summary: major versions only"); CSV `tables/lgref-versions__02_summary-major-versions-only.csv`.*

**V0 (random null).** `random_matched`: V1's grouping at the same seed
with the statements randomly permuted. The group count, sizes, overlap
pattern and number of ungrouped statements are kept; which statements
go together is lost. Measured as the mean over **30 draws**
(permutation seeds 0-29), never one draw.

**V1 (LGREF V1.8, the Paper A freeze).** Statements are normalised into
typed nodes of a statement graph with typed, weighted edges. Louvain
modularity clustering runs at a resolution chosen by the coverage rule.
Generic board-update statements are held out and reattached to every
rule they serve, and an overlap step lets a statement join any
community holding at least 25% of its edge weight. Groups with no state
dependence at any depth get the language verdict.

V1's history: V1.0 (2026-09-22, 6d65258) the pipeline at fixed
resolution 1.0; V1.1 (259a78d) infix input and order-independent
insertion; V1.2 (30d1879) calibrated resolution; V1.3 (ca4f5a0) the
coverage rule and the language verdict; V1.4 (e483a1e) GDL-III `knows`;
V1.5 (d34aa7c) the ownership split; V1.6 (733eb9c) the action subject
slot discovered and position-based visiting (renaming no longer changes
the partition); V1.7 (a951ac1) predicate aliases detected by structure;
V1.8 (ab7b33b, 2026-11-27) the Paper A freeze, adding whole-group
deletion as a second procedure, groups identical to V1.7's on all 25
fingerprinted games. Full table with what changed and the fingerprint
check: `tables/lgref-versions__04_*.csv` and `__06_*.csv`.

**The frozen V1 configuration** (`docs/paper-a/freeze.md`; frozen
commit `ab7b33b2adcddd64ba2a03cd30ed7929b76dc306`, 2026-11-27, merge of
PR #357):

| setting | value |
|---|---|
| edge weights | legality 3.0, shared_state 2.5, same_head 2.0, temporal 1.5, predicate 1.0, terminal 0.5, co_activation 0, co_use 0 |
| hub filter | fluents read by ≥ 8% of statements (games of ≥ 20 statements) give no shared_state edges |
| resolution | the coverage rule, tolerance 0.03 |
| overlap step | a statement joins any community holding ≥ 25% of its edge weight; generic board updates are held out and reattached to every rule they serve |
| minimum group size | 2 |
| intervention | primary: the ownership split (`ownership`). Also reported: deleting the whole group (`delete_group`) |
| seeds | 0–29 for groupings; 0 for interventions |

*Source: `docs/paper-a/freeze.md`, table 1 (under "What is frozen"); CSV `tables/freeze__01_what-is-frozen.csv`.*

Nothing was tuned at the freeze. Experiment 3 found no setting that
beat production by more than its interval on the original sheets; none
was adopted because the references are provisional and author-written,
BCubed favours coarse groupings on these references (`one_group` scores
0.494 and connected components 0.659 against LGREF's 0.664 on the
original sheets; on Othello `one_group` beats LGREF, 0.667 against
0.432), and there are only seven games. After the freeze, on the
revised sheets, turning off the terminal edge beat production beyond
its interval (+0.045 [0.003, 0.090] BCubed); the freeze stood, and the
setting was run only as a labelled post-freeze variant (Section 7.6).

**V2 (a hierarchy of candidate groups).** V2 changes what decides which
statements go together: not one partition but a hierarchy of candidates.
It was proposed from development evidence only
(`lgref-v2-proposal.md`, components C1 to C10), declared before any
code or run (`lgref-v2-declaration.md`), its three open settings fixed
on the development set only, and frozen before its test run. It has two
outputs:

- **Candidates**, which become the interventions: every single
  statement (C1); every merge of an average-linkage hierarchy inside
  each community (C2); the communities themselves; and the name-token
  groups (C3). A one-statement candidate (a leaf) is deleted; every
  other candidate, of any size, is split by ownership against the level
  it comes from, or deleted whole (C4, with a pre-test correction).
  Identical interventions are made once. The communities are a
  **consensus** (C5) of 16 runs of V1's pipeline, each with its own
  statement order and seed, on V1's graph with the terminal edge off
  (C7); a pair stays together if it is co-assigned in at least a
  fraction t = 0.9 of the runs.
- **The rule level**, which is what is shown as the game's rules and
  what consistency and BCubed read: one setup group of the `init`
  statements (C8), each community split along name tokens (C9), no
  overlap, shared members listed apart (C10). C7 to C10 are supported
  by subjective evidence only.
- **The ranking (C6)**: interventions ordered usable first, then by
  focus, then fewer changed atoms, then candidate order; it reads no
  reference. "V2 top-k" scores only the top k interventions, k = V1's
  intervention count on the game (the budget-matched result).

| setting | value | how it was set |
|---|---|---|
| edge weights | V1's, terminal 0 (C7, subjective support only) | the proposal |
| consensus runs | 16, seeds `16 * seed + i`, each with its own statement order | a priori (declaration) |
| consensus threshold t (C5) | **0.9** | fixed on dev, below |
| community steps | V1's overlap step (25%) and generic reattachment, communities of 2+ | the proposal |
| hierarchy (C2) | average linkage, tied pairs merged in one step | a priori |
| candidates (C1, C3) | every statement; every merge and community; the name-token groups | the proposal |
| procedures (C4) | a leaf deleted; every other candidate, of any size, split by ownership against its own level, or deleted whole; identical interventions made once | the proposal, with the **pre-test correction** below; context a priori |
| rule level (C8-C10, subjective support only) | one setup group of every `init` statement; each community split by **rule (a), token components**; no overlap, shared members listed apart | the proposal; split rule fixed on dev, below |
| ranking (C6) | usable first, then focus, then **fewer changed atoms**, then candidate order; budget k = V1's intervention count | fixed on dev, below |
| seeds | 0 for groupings and interventions; V0-for-V2 draws 0-29 | as V1 |

*Source: `docs/paper-a/lgref-v2-freeze.md`, table 1 (under "What is frozen"); CSV `tables/lgref-v2-freeze__01_what-is-frozen.csv`.*

The open settings, fixed on the development set only (consensus
threshold by mean consistency over the 7 dev games; tie-break by
wins-minus-losses against V1 on dev; split rule C9 by a blind rating,
which had nothing to rate because (a) and (b) coincided at t = 0.9):

| threshold | 0.5 | 0.6 | 0.7 | 0.8 | 0.9 |
|---|---|---|---|---|---|
| mean consistency | 0.9563 | 0.9580 | 0.9566 | 0.9586 | 0.9622 |
| under `reorder` only | 0.966 | 0.975 | 0.991 | 0.995 | 1.000 |

*Source: `docs/paper-a/lgref-v2-freeze.md`, table 2 (under "How the open settings were fixed (development games only)"); CSV `tables/lgref-v2-freeze__02_how-the-open-settings-were-fixed-development-gam.csv`.*

| tie-break | fewer changed atoms | more changed atoms | candidate order |
|---|---|---|---|
| wins minus losses against V1 | 11 | 11 | 11 |

*Source: `docs/paper-a/lgref-v2-freeze.md`, table 3 (under "How the open settings were fixed (development games only)"); CSV `tables/lgref-v2-freeze__03_how-the-open-settings-were-fixed-development-gam.csv`.*

**The pre-test correction of C4 (V2.0, 2026-11-28, before any test
run).** The proposal's C4 text deleted every one-statement candidate.
V2.0 as first frozen (f3c4c10) did so, and its development run
contradicted the proposal's own accounting: Corridor `no_blocking` is
reached only by the name-token group `clear#23` split by ownership
(which relaxes its guard at `legal#10` and `legal#11`); as a leaf it is
never a guard. Under the C4 text Corridor `no_blocking` had 96 rule
changes; under the correction, 0. Over the 12 dev rules V2 was exact on
7 under the text and 8 under the correction (all 8 that any method gets
exact). The correction: only the leaves (C1) are deletion-only. The
other settings were rechecked under the correction (C5 and C9 read only
groupings, untouched by C4; C6's tie-breaks all score +11 again).

**V2.1 (V2's representative from 2026-12-01, the user's decision;
superseded by V2.2 on 2026-12-07).** V2.0's candidates, interventions and settings, so its
Metrics 1-10 equal V2.0's on every game. Only the rule level changes:
no C9 token split (each consensus community shown whole), and a
completion step C11: every one-statement unit (a group of one, or a
statement in no group) joins every unit with which it has the highest
mean C7 edge weight, all at once; ties join all tied units; the setup
group is never a target. Code: `lgref.identify.v2.identify(...,
completion=True, affinity_name='weight', token_split=False)`, wrapped
by `lgref.bench.methods.lgref_v21_ra`. Its null is
`random_matched_v21_ra`.

| part | V2.0 | V2.1 |
|---|---|---|
| C5, C7 (consensus communities) | threshold 0.9, 16 runs, terminal edge off | the same |
| candidates and ownership contexts (C1-C4), C6 ranking | as frozen in `lgref-v2-freeze.md` | **the same**, so Metrics 1-10 are V2.0's |
| C8 setup group | every `init` statement in one group | the same |
| C9 | each community split by name token, rule (a) | **none**: each community's core is shown whole |
| C10 | one group per statement, shared members listed apart | the same |
| C11 | none | **every one-statement unit (a group of one or a statement in no group) joins every unit at its highest mean C7 edge weight, all at once. Ties join all tied units, and the setup group is never a target** |

*Source: `docs/paper-a/lgref-v21-freeze.md`, table 1 (under "What V2.1 is"); CSV `tables/lgref-v21-freeze__01_what-v2-1-is.csv`.*

V2.1 was reached after two designs refused by its own declared gate
(Section 9). **V2.0 is superseded**: it is reported in the appendix
"Superseded versions" of the version tables (Appendix B), never as V2.

**Royal Chess and V2.2 (disclosure).** Royal Chess is not one of Paper
A's games. Patterns A and B were hypothesised from inspecting V2.1 on it,
and at the user's explicit request the round-4 design (ea0dd43; the
declaration called it the final design at the time) was run on it after
that design was finished, so that the user could judge it: 57 groups,
the largest of 41 statements (V2.1: 169); rule alignment by a rough
categorisation, 81% (V2.1 71%, V1 53%, random 21%)
(`lgref-v22-declaration.md`, note of 2026-12-06). Rounds 5, 5b, 6 and 7
were also motivated by what that inspection showed; every fix was
derived from rule shapes and had to hold on the development games. The
frozen V2.2 (round 6) on the 597-statement description: 88.1%
alignment, 50 of 75 groups in one category, largest group 41, no
one-statement group (`lgref-v22-freeze.md`). Royal Chess is therefore
"held out from tuning, but inspected before design", never an unseen
game (Section 7.10).

**V2.2, frozen (2026-12-07) and run once on the test set.** After seven
development rounds, each declared before its code (`results-v22.md`,
rounds index below), the user approved development round 6 and it was
frozen at e5edb3b (`lgref-v22-freeze.md`; method `lgref_v22`). It was
then run ONCE on the test set at that commit. On the 15 test games, by
the primary measure (removing each displayed group; ownership; only
rules where both versions have a valid removal), V2.2 slightly loses to
V2.1 (17 / 27 / 20 wins / ties / losses) and ties it (9 / 46 / 9) when
a rule that neither version removes better than the random control
counts as a tie; it loses to V2.0, whose many smaller groups give more
and closer valid removals. Its consistency on the test set is 0.961
(V1 0.940, V2.1 0.948, V2.0 0.976). The three knowledge games (Muddy
children, Cheryl's birthday, Russian cards) were measured after the
GDL-III play-history fix (issue #513, merged 2026-12-07), for every
version alike; before it, on 14 games, the first tally was 17 / 27 / 17
(13 / 41 / 7).

| round | method | code | what it changed | headline |
|---|---|---|---|---|
| draft (withdrawn) | `lgref_v22_f1` | 5c42553 | rule keys per action and subject; completion that never fuses | consistency 0.9675; withdrawn, decisions not final |
| 1 | `lgref_v22_i1` | d447c59 | no overlap (text tie hash), "also used by", groups in the pool, consumer placement | consistency 0.9559, below the bar; removal check over 8 games 17 / 42 / 13 |
| 2 | `lgref_v22_i2` | d253a43 | tie key from statement structure, not text | consistency 0.9620; one homestead statement alone |
| 3 | `lgref_v22_r3` | 48ee0f0 | secondary tie keys (weight, size) | consistency 0.9618; homestead statement still alone |
| 4 (i) | `lgref_v22_maj_all` | 3b5c3de | majority action for every helper | all but the 7-game removal check (measured alternative) |
| 4 (iii) | `lgref_v22_maj_alone` (`lgref_v22` until the freeze) | 3b5c3de | majority action only for stranded statements (the user's pick) | all but the 7-game removal check |
| 5 | `lgref_v22_r5` | 5bf2acd | same-rule families, whole definitions, exclusion mentions | homestead purity 6.27, above the bar |
| 5b | `lgref_v22_r5b` | 1201ad3 | whole definitions only for plain helpers (adopted by the user) | all but the 7-game removal check; Royal Chess 86.9% |
| 6 | `lgref_v22_r6` | e2a1865 | per-subject helpers split; helper with its main user; stray helpers follow users | **every criterion holds** (8-game removal check 40 / 28 / 4); Royal Chess 88.1%, 50 of 75 one-category groups; **frozen as V2.2 (2026-12-07), `lgref_v22`** |
| 7 | `lgref_v22_r7` | 5466119 | a helper sitting with none of its users moves to a clear main user | **dropped**: no Royal Chess gain (88.1%, one-category 50 to 49), corridor and homestead worse |

*Source: `docs/paper-a/results-v22.md`, table 1 (under "Every round of V2.2 (all kept and runnable)"); CSV `tables/results-v22__01_every-round-of-v2-2-all-kept-and-runnable.csv`.*

| # | decision | handled |
|---|---|---|
| 1 | no overlap | built (d447c59): a tie between groups goes to the smallest SHA-256 of the statements' text; every statement in exactly one group on 8 of 8 games |
| 2 | "also used by" note | built: display only, tested to change no intervention; shown in `docs/paper-a/groupings-v22/` for the 8 dev games (test games not rendered) |
| 3 | pool + displayed groups | built: failures recorded, never raised (tested); pool-only results equal V2.0's saved run on all 13 targeted rules, both procedures |
| 4 | framing | declared in amendment 1 with the user's wording and reporting order, used here |
| 5 | displayed-group removals against the #505 references | built (`lgref/bench/v22_display.py`); criterion D |
| 6 | patterns A and B | measured; dev shows both; A fixed by C13 (consumer placement), B measured, not fixed; the Royal Chess disclosure is in the declaration |

*Source: `docs/paper-a/results-v22.md`, table 2 (under "The decisions, and how each was handled"); CSV `tables/results-v22__02_the-decisions-and-how-each-was-handled.csv`.*

| criterion | V2.2 | bar | holds |
|---|---|---|---|
| D(b) displayed-group removals, Metric 1, ownership, both-valid rules only: V2.2 against V2.1 (wins / ties / losses; 72 both-valid rules of 8 dev games; 39 neither matches) | 15 / 52 / 5 | losses <= wins | yes |
| R1' consistency, 7 frozen mean (at least V1) | 0.9559 | 0.9564 | **no** |
| P1 purity, homestead (at most 5.0) | 3.9703 | 5.0000 | yes |
| P2 purity, 7 frozen mean (no higher than V2.1) | 1.3985 | 1.4323 | yes |
| B BCubed, 7 frozen mean (no lower than V2.1) | 0.6971 | 0.6803 | yes |
| B BCubed, homestead (no lower than V2.1) | 0.6041 | 0.4097 | yes |
| M pool-only candidates and contexts equal V2.0 (games) | 8 | 8 | yes |
| C exactly one group each, no fusing, I4 (games) | 8 | 8 | yes |
| C one-statement groups, 7 frozen (no more than V2.1) | 1 | 1 | yes |
| C one-statement groups, large (no more than V2.1) | 0 | 0 | yes |
| A pattern A, 8 dev games (fewer than without C13) | 2 | 5 | yes |
| B pattern B, 8 dev games (no more than V2.1) | 16 | 25 | yes |

*Source: `docs/paper-a/results-v22.md`, table 3 (under "The criteria, in the declared order"); CSV `tables/results-v22__03_the-criteria-in-the-declared-order.csv`.*

The test-set run:

| procedure | against | both-valid rules | D(b) | with "neither matches" |
|---|---|---|---|---|
| ownership | V2.1 | 64 | **17 / 27 / 20** | **9 / 46 / 9** (30 neither) |
| ownership | V2.0 | 64 | 4 / 27 / 33 | 4 / 35 / 25 (20 neither) |
| delete group | V2.1 | 70 | 14 / 37 / 19 | 12 / 50 / 8 (23 neither) |
| delete group | V2.0 | 74 | 1 / 29 / 44 | 1 / 33 / 40 (6 neither) |

*Source: `docs/paper-a/results-v22.md`, table 35 (under "1. Displayed-group removals (15 test games)"); CSV `tables/results-v22__35_1-displayed-group-removals-15-test-games.csv`.*

**Frozen configurations, SHAs and dates.**

| version | role | frozen | code SHA | on `main` |
|---|---|---|---|---|
| V0.0 | null (random, shape-matched) | 2026-11-26 | 379b67d | 8d8a0ed |
| V1.8 | V1's representative; the Paper A freeze | 2026-11-27 | ab7b33b | ab7b33b (merge of PR #357) |
| V2.0 | superseded by V2.1 | 2026-11-28 | 0ed85de | 7aa677b |
| V2.1 | V2's representative 2026-12-01 to 2026-12-07; superseded by V2.2 | 2026-11-30 | 048268c | fe9af9c |
| V2.2 | frozen (see Status) | 2026-12-07 | e5edb3b | 99d89c4 |
| V2.3 | design C3F adopted 2026-12-14 (measured at 84388cc); amendment 10 in progress | TO FILL AFTER THE V2.3 FREEZE | TO FILL AFTER THE V2.3 FREEZE | TO FILL AFTER THE V2.3 FREEZE |

*Source: `docs/lgref-versions.md`, `docs/paper-a/freeze.md`,
`lgref-v2-freeze.md`, `lgref-v21-freeze.md`; V2.3: the "Adoption
(2026-12-14)" section of `lgref-v23-declaration.md` (branch of #532).*

### 4.2 Baselines

The same intervention builder is used for every method, LGREF and
baselines alike: the ownership split is structural, reads no names and
no labels, and is applied to every method's groups.

| method | what it is | overlap | seeded |
|---|---|---|---|
| `lgref` | production LGREF. Louvain on the typed, weighted statement graph at the coverage-calibrated resolution. Generic board updates are held out, then reattached to every rule they serve, and the overlap step runs (a statement joins any community that holds ≥ 25% of its edge weight) | post-processing | yes |
| `louvain_hard` | the same graph and resolution, with no hold-out, no reattachment and no overlap step | none | yes |
| `leiden` | Leiden (igraph 0.11.8) in place of Louvain. Everything else is the same: graph, modularity objective, resolution, hold-out and overlap step | post-processing | yes |
| `leiden_hard` | Leiden with no overlap, as `louvain_hard` | none | yes |
| `link_communities` | Ahn, Bagrow & Lehmann (2010) on the same weighted graph. Edges are clustered by weighted Tanimoto similarity, with single linkage, cut at maximum partition density. A statement is in the community of each of its edges | native | no |
| `dependency_louvain` | basic dependency clustering: Louvain at resolution 1.0 on the plain call graph (predicate edges only, unit weight) | none | yes |
| `components` | connected components of the typed graph: what GGP factoring finds on a single game | none | no |
| `name_tokens` | statements grouped when their head predicates share a name token (the #315 baseline) | through tokens | no |
| `singletons` | one group per statement | none | no |
| `one_group` | every statement in one group | none | no |
| `random_matched` | LGREF's grouping at the same seed, with the statements randomly permuted. The group count, the sizes and the overlap pattern are kept. Which statements go together is lost | as LGREF | yes |

*Source: `docs/paper-a/methods.md`, table 1 (under "Paper A: the grouping methods compared"); CSV `tables/methods__01_paper-a-the-grouping-methods-compared.csv`.*

The V2 columns (not all are versions):

| method | what it is | overlap | seeded |
|---|---|---|---|
| `lgref_v21_ra` | **V2.1, V2's representative in Paper A** (#453, #456): V2.0's candidates and interventions; the rule level without C9's token split, completed by C11 so every statement is in a group (`lgref-v21-freeze.md`) | as V2.0 | yes |
| `lgref_v22` | V2.2 (#499, `lgref-v22-declaration.md` with amendment 1), **not frozen**: V2.0's candidates and interventions PLUS one candidate per displayed group (split by ownership against the rule level, or deleted whole); the rule level re-cut by C12's rule keys (one group per action and subject, read from `legal` and `does`), the rest of each community whole, the setup group apart, C13's consumer placement (a derived helper with its callers), then C11′, a completion that never fuses or overlaps (a tie goes to one group by a content hash). `info['also_used_by']` is a display-only note. Not the representative | none; each statement in exactly one group | yes |
| `lgref_v22_f1` | V2.2's withdrawn pre-decision draft, kept for its saved runs: C12 and C11′ with a tied fragment shared by each tied group, V2.0's candidates only | a tied fragment is in each tied group | yes |
| `random_matched_v22` | V0 re-drawn to V2.2's shapes: `random_matched_v2`'s permutation applied to V2.2's output | as V2.2 | yes |
| `lgref_v2` | V2.0 (above), superseded by V2.1; reported in the tables' appendix "Superseded versions" (#485) | candidates nest and overlap; the rule level has none | yes |
| `random_matched_v21_ra` | V0 re-drawn to V2.1's shapes: `random_matched_v2`'s permutation applied to V2.1's output | as V2.1 | yes |
| `random_matched_v2` | V0 re-drawn to V2's shapes: V2's candidates, ownership contexts and rule level under one seeded permutation of the statements. Its leaves are V2's leaves | as V2 | yes |
| `v2_community_level` | V2's consensus communities with V1's overlap step: the level the C5 threshold is fixed on | post-processing | yes |
| `lgref_v2_top_k` | not a grouping: V2's top k interventions by focus (C6), k = V1's intervention count, from the same rows (`lgref/bench/v2_budget.py`) | n/a | n/a |

*Source: `docs/paper-a/methods.md`, table 2 (under "LGREF V2 (#423)"); CSV `tables/methods__02_lgref-v2-423.csv`.*

How each method is checked to do what its name says
(`lgref/tests/test_paper_a_methods.py`): `lgref` equals production
clustering on all five dev games with variants, and the test fails with
the overlap step disabled; Leiden splits two cliques joined by one edge;
link communities give Ahn et al.'s answers on hand-built graphs;
`random_matched` keeps sizes and membership counts only; every method
covers every statement, repeats itself, and gives the same groups under
different `PYTHONHASHSEED` values. Leiden comes from `igraph==0.11.8`.

Groups proposed on the dev games (seed 0; groups / statements in two or
more groups / statements in no group):

(Counts per dev game: `tables/methods__03_*.csv`.)

### 4.3 LGREF V2.3: representation invariance (adopted design, not frozen)

*Source for this section: `docs/paper-a/lgref-v23-declaration.md`,
`results-v23-alias-variants.md` and `v23-homestead-diagnosis.md` on the
branch of #532 (at 09ccc2c), and `results-invariance-baseline.md`.*

**Why.** On five new behaviour-preserving **representation rewrites**
(Section 7.9) frozen V2.2's consistency is 0.921, against 0.964 over
Experiment 4's six (worst: form A, 0.833; 8 dev games): every V2.x
feature comes from the literal keywords (`next`, `legal`, `does`),
which the rewrites move. The user ruled this a defect of the method, to
be fixed in the method, never by writing the GDL to suit it.

**The adoption rule (the user's, 2026-12-08, revised): strictly better,
no weights, no priority order.** A change to V2.2 is adopted only if, on
the development games, it is at least as good as frozen V2.2 on every
measure, within seed noise (the range of the 5 seeds' per-game means),
and clearly better on at least one. The measures: consistency under
every rewrite (the old six, the new five, the development rewordings,
the guarded successor rewrite); the displayed-group removal check
against V2.1 and V2.2; no one-statement groups, no ungrouped statements,
no merged rules; the pool equal to V2.0's. Purity and BCubed against the
reference sheets break ties only. A candidate that trades off is shown
to the user, never adopted on the spot.

**The design** (amendments 1-9, each declared before its code; V2.2
stays runnable). V2.2's pipeline runs on a **semantic view**: each
statement keeps its identity, but its features are read from a
keyword-shaped form derived from how values flow into the keywords
(with no view, V2.3 is V2.2): pass-through stubs, move-carrying
relations and unused transition copies (1); plumbing set aside, copies
grouped with their twins (2-3); one-condition aliases read as their
condition and an implied `legal` beside the same `does` not read (4-6);
the fluent-flow reading of `next(F)` bridges (7); aliases kept when all
callers are ending conditions (P1) or the aliased relation has other
callers (P2) (8: `lgref_v23_c3`, the user's design choice of
2026-12-12); F1, a group's statements that read no action split into
connected pieces, and F2, a stub naming an action is not plumbing (9:
**`lgref_v23_c3f`, adopted as V2.3 by the user on 2026-12-14**). All
read keywords and call structure, never names.

**C3F against frozen V2.2** (development games; consistency is the mean
over the 8 games, 5 seeds):

| | old six | new five | development rewordings | guarded successor |
|---|---|---|---|---|
| C3F | 0.965 | 0.999 | 0.966 | 0.999 |
| V2.2 | 0.964 | 0.921 | 0.890 | 0.837 |

*Source: `lgref-v23-declaration.md`, "Adoption (2026-12-14)" (branch of #532).*

No consistency cell is clearly worse; 62 are clearly better. The 7 small
dev games' groups equal V2.2's. Homestead: no one-statement group,
ungrouped statement or merged rule; BCubed 0.499 (V2.2 0.495);
Experiment 1's closest interventions equal V2.2's on its 4 targeted
rules. Homestead's removal check (ownership, wins / ties
/ losses for C3F):

| against | plain | coverage-corrected |
|---|---|---|
| V2.2 | 0 / 43 / 2 | 0 / 43 / 2 |
| V2.1 | 41 / 3 / 1 | 42 / 2 / 1 |

*Source: `lgref-v23-declaration.md`, "Adoption (2026-12-14)" (branch of #532).*

**C3F does not pass the strictly-better rule** (verdict table of
`results-v23-alias-variants.md`: "homestead: removal check vs V2.2
0/43/2"). The user adopted it with the two losses disclosed. **fish**: fish's
`legal` sits in voyage's group in V2.2 and C3F alike (action families
take fish's other statements; completion attaches the lone `legal` to
voyage), and C3F adds voyage's persistence statement there, as the
sheet does, so the removal costs more collateral. **loan**: C3F's
borrow group gains the loan rule's persistence statement, as the sheet
does; the removal is valid but less exact than an unrelated one, so
C3F's closest removal for loan covers none of the rule; whether loan is
a grouping cause or a property of the measure is open. The coverage
correction as declared settles neither.

**Amendment 10 (in progress, NOT adopted).** A fix attempt declared
before code on 2026-12-14: K (an action's own statements not all taken
by families; k = 1, 2), K3t (a toggle pair, for loan) and K4 (a lone
action-keyed statement stays its own group). K2 and K3 were dropped on
dry runs (merges against the sheets). K changes corridor's groups: a
corridor-versus-fish trade-off goes to the user. C3F stays
V2.3 unless a candidate is at least as good on every measure and better
on one. TO FILL AFTER THE V2.3 FREEZE: the outcome.

**Still to come before the freeze**: a second blind rewording set by a
fresh agent (brief prepared, 09ccc2c; the first set, PR #537, became
development data on 2026-12-08); #559's games in the battery; the
user's approval. Then, once each: test, held-out, Royal Chess, the
human check.

## 5. Metrics (exact definitions)

**Primary vs secondary** (the user's division, 2026-11-27). Objective
metrics decide; subjective ones are reported as such, never as the
verdict.

**Two numberings exist; do not mix them.** The protocol numbers its
ablation metrics 1-11 (`protocol.md`); the version tables
(`grouping-version-tables.md`) number their per-metric tables 1-12.
In particular, "Metric 10" in `results-dev.md` and `results-test.md`
is the protocol's *stability under rewrites*, while Metric 10 of the
version tables is the *valid intervention rate*. This package uses the
version-table numbering (M1-M12) unless it says "protocol metric".

### 5.1 The version-table metrics (M1-M12)

For a rule r: base = the unablated game, A = a method's closest
ablation of r, R = the reference ablation of r, and
changed(X) = atoms(X) Δ atoms(base) over S.

| M | name | per-rule value (lower is better unless stated) | a game's cell |
|---|---|---|---|
| M1 | **rule changes (exactness), primary** | \|atoms(A) Δ atoms(R)\| over all four kinds; 0 = functionally exact | rules with 0 / the game's targeted rules |
| M2 | rule changes in legal moves | (state, role, move) triples legal in exactly one of A and R | rules with 0 / n |
| M3 | rule changes in endings | states terminal in exactly one of A and R | rules with 0 / n |
| M4 | rule changes in payoffs | (state, role, value) payoffs in exactly one of A and R | rules with 0 / n |
| M5 | rule changes in successors (representation-dependent) | (state, joint move, next state) triples in exactly one; sensitive to state no rule reads | rules with 0 / n |
| M6 | breakage | 1 if collateral \|changed(A) − changed(R)\| > 0 | rules with breakage / rules with a valid ablation |
| M7 | fragility | number of other rules whose reference-owned atoms A changes | mean over rules with a valid ablation (count in brackets) |
| M8 | shortfall | \|changed(R) − changed(A)\| > 0: part of the rule not removed | rules with shortfall / rules with a valid ablation |
| M9 | play-out differences | in 20 seeded play-outs of up to 60 plies where A and R play the same joint moves: legal-move differences + terminal disagreements + payoff disagreements; states never compared | rules with 0 / n |
| M10 | valid intervention rate (higher is better) | valid / attempted interventions | mean over units |
| M11 | consistency across equivalent encodings (higher is better) | extended BCubed F1 between the grouping of the original and of each behaviour-preserving rewrite (scramble, reorder, extract, inline, duplicate, permute), averaged over rewrites and 5 seeds; for V2, the rule level | mean |
| M12 | **SUBJECTIVE**: BCubed F1 against the provisional reference sheets (higher is better) | extended BCubed F1 of the grouping against the author-written sheet; seed 0 for seeded methods, mean over draws for V0; for V2, the rule level | mean |

*Source: `lgref/bench/version_tables.py` (the definitions printed under
each metric in `grouping-version-tables.md`).*

Exactness = collateral + shortfall, and the four kinds M2-M5 add up to
M1 (both checked by tests). An atom is **owned** by every rule whose
reference ablation changes it; collateral on an atom owned by r′ is
damage to r′. A rule with no valid ablation counts as worse than any
value in a comparison, and two such rules tie.

**Comparison lines.** For rule metrics (M1-M9): wins / ties / losses
over the targeted rules (a win is a smaller per-rule value); against a
drawn null, the mean over draws. For rates and scores (M10-M12): the
mean over games of the per-game difference, with a 95% bootstrap
interval over games.

### 5.2 The protocol's other ablation metrics

Reported in `results-dev.md`, `results-test.md` and
`results-test-tables.md` for V1 and the baselines:

- **Rejections**: every attempted intervention gets exactly one
  verdict: empty, does not compile, roles removed, unplayable at the
  start (including a start that is already terminal), stuck state, two
  goal values, ill-formed in its own play, inert (no change), unfocused
  (less than 60% of its changed atoms in one action type), or accepted.
- **Scatter**: per ablation, the number of action types and reference
  rules its changes touch, the concentration (largest share in one
  action type) and the normalised entropy over action types.
- **Repair**: whether keeping other rules intact needed a guard
  relaxation or a protected statement, and the exactness of repaired
  against unrepaired ablations.
- **Stability under rewrites** (protocol metric 10): metrics 1-3
  recomputed for ablations built on each behaviour-preserving rewrite,
  against the original reference ablations (through the renaming under
  `scramble`).
- **Setup/language classification** (protocol metric 11): LGREF's
  language verdict scored as precision and recall for "not an ablation
  candidate" against a provisional reference (`kinds.yaml`), naming
  every real rule statement marked language. Two verdicts: the
  definitive indicator (no state dependence at any depth, per
  statement), and the #202 cluster verdict on LGREF's groups.
- **Reproduction by probes** (Experiment 1): a change is reproduced
  when a valid intervention passes every probe. A `no_effect` change is
  reproduced only by a valid intervention that touches every statement
  the reference edit touches and changes nothing on S.
- **Behavioural agreement**: precision = correct / changed by the
  candidate, recall = correct / changed by the reference, F1; a
  candidate's change is correct if its value equals the reference
  variant's. For a `no_effect` change recall is "n/a", never 0.
- **Extended BCubed** (Amigó et al., 2009), subjective: for statements
  e, e′ with method groups C(·) and reference rules L(·),
  multiplicity precision = min(|C(e)∩C(e′)|, |L(e)∩L(e′)|) / |C(e)∩C(e′)|
  and multiplicity recall = min(...) / |L(e)∩L(e′)|; precision averages
  over e and the e′ sharing a group with e, recall over the e′ sharing
  a reference rule; F1 is their harmonic mean. Statements unassigned in
  the reference are not scored; statements the method leaves
  unclustered count as singletons. Coverage, shared-statement recovery
  and the pair-counting ARI (continuity with #315 only, not primary)
  are reported beside it.

### 5.3 Uncertainty and replication

- **The unit is the game.** Each method is paired with LGREF game by
  game. Means over games carry 95% percentile bootstrap intervals,
  resampling games (seed 0, 10,000 resamples, including the version
  tables' comparison lines; V0's intervals over its 30 draws in the
  version-table cells use 2,000 resamples). With 5 dev games (10 test) with variants, the
  intervals are wide, and are reported as such.
- **Seeds.** Louvain, Leiden and the random baselines run on 30 seeds
  (0-29) for groupings (Experiment 2); the consistency runs use 5 seeds;
  interventions use seed 0. Seeds are never pooled with games.
- **V0 is measured over its 30 draws** (since #396): a cell is the mean
  over draws with a 95% bootstrap interval over draws.
- **Dev and test are never pooled.**

## 6. Experimental protocol, freeze and post-freeze rules

The protocol (`docs/paper-a/protocol.md`) was recorded on 2026-11-26,
before any Paper A result existed. Later stages may add to it but not
change what it says about the split, the scoring or the freeze.

| exp | question | games | stage |
|---|---|---|---|
| 1 | reproduce the prespecified changes; probes for every grouping method | dev, then test | 4, 5 |
| 2 | LGREF against name-token grouping, plain dependency clustering, Louvain with and without the overlap step, Leiden (same graph, objective and overlap step), link communities (same edges), one group per statement, matched-size random groups | dev, then test | 2 builds them, 4 runs them |
| 3 | sensitivity: edge weights, hub filtering, resolution, overlap threshold, each edge type removed; spread over seeds | dev only | 4 |
| 4 | representation invariance: scrambled names, reordered statements, helper extraction and inlining, split or combined definitions, restructured predicates; behaviour preserved, checked exhaustively on small games and by testing on larger ones | dev, then test | 5 |
| 5 | functional interventions against the reference variants over *S*: validity, targeted agreement, failures caused by shared infrastructure | dev, then test | 5 |

*Source: `docs/paper-a/protocol.md`, table 10 (under "The experiments"); CSV `tables/protocol__10_the-experiments.csv`.*

**Order.** Experiments 1-3 on the development games set the protocol.
Then the method was frozen (2026-11-27, `ab7b33b`), and only then were
the nine fresh test games written (2026-11-27) and the test set scored.

**The freeze rules.** After the freeze nothing in `lgref/identify/` that
affects grouping or intervention changes for Paper A. A bug found after
the freeze is fixed as a new version; test games are re-run under both
versions and both are reported. **A test-game result is never used to
choose anything.**

**How these rules were kept** (from the record):

- V1's test results were produced with the frozen code; the only
  post-freeze changes on the measurement path are the user's #363
  decisions (successor atoms, inert exclusion, rejecting a start state
  that is already terminal), which the dev results also use.
- V2.0 and V2.1 were each declared before code, their open settings
  fixed on dev only, and frozen before their single test run. The one
  correction to V2.0 (C4) was decided on dev evidence before any test
  run.
- The V2.1 retry's bar was changed after two refusals, on the
  development set, before any V2.1 test run; this is recorded as a
  departure (Section 9), not hidden.
- The author of V2 had seen the published test tables of V0, V1 and the
  baselines before building V2 (disclosed in the V2 declaration). No V2
  number was seen before V2's freeze.
- V2.2 was declared before code, developed in rounds on the
  development games only (each declared before its code), frozen at the
  user's approval and run once on the test set; its author read no
  test-set result of any V2.2 round (`lgref-v22-freeze.md`). Some of its
  criteria (D's both-valid form, the "neither matches" tie, the 8-game
  verdict) were decided after development results were seen; each is
  disclosed in its amendment.
- V2.3 is developed on development games only, with every amendment
  declared before its code; the test set was seen (Section 3), so the
  held-out set, guarded in code, is the unseen test. TO FILL AFTER THE
  V2.3 FREEZE: the freeze commit and the record of the single test-set
  and held-out runs.
- The post-freeze variant (terminal edge off) and the fixed-table
  amendment were run after test results existed, at the user's
  request, and are labelled post-freeze and reported beside the frozen
  numbers, never in their place.

**Results that contradict the plan.** A surprising result is first
treated as a possible bug: checked against the bound the rules put on
it. If it survives, it is recorded with its explanation and not tuned
away. Section 7.7 lists them.

## 7. Results

**How grouping effectiveness is judged (the user's framing, use it
exactly).** Evidence of rule-grouping effectiveness = (a) removals of
the DISPLAYED groups only (Section 7.0), plus (b) supporting evidence:
consistency (M11), the reference-sheet match (M12) and the human check
(Section 8.3). The pool metrics M1-M10 of the version tables measure
**ablation capability** (whether a method's candidate pool can cut out
each rule), the like-for-like baseline between versions. Neither pool
result may be presented as a measure of grouping effectiveness. Report in
this order: displayed-group removals, then M11, M12 and the human check,
then the pool metrics.

### 7.0 Displayed-group removals: the primary measure of grouping effectiveness

Each group a method DISPLAYS as one of the game's rules is removed with
the existing machinery (the ownership split against the displayed rule
level, and whole-group deletion), and scored against the closest rule of
the **blind full-coverage references** (Section 3: one reference removal
per rule of every game, written by a fresh agent that never saw any
grouping or result; admissible alternatives where a rule's granularity is
ambiguous). Scores: validity, then for the closest valid removal of each
rule, exactness (rule changes), collateral, breakage, fragility, shortfall
and play-outs, as Metrics 1-9. For V1, V2.0 and V2.1 this is a
**post-freeze analysis**: all three were frozen before it existed, and it
changes no frozen result.

**V1, V2.0 and V2.1 on the development and test sets** (post-freeze
analysis; per version and game: displayed groups, valid and invalid
removals with reasons, and the comparison):

(Validity per game and method: `docs/paper-a/results-displayed-removals.md`, first table; CSV `tables/results-displayed-removals__01_*.csv`.)

| set | procedure | comparison | both-valid rules (of covered) | D(b): wins / ties / losses | D(b) with "neither matches": wins / ties / losses (neither) | games with no both-valid rule |
|---|---|---|---|---|---|---|
| dev | ownership | V2.1 vs V1 (V1.8) | 61 of 79 | 54 / 5 / 2 | 11 / 50 / 0 (48) | dropthree, nim, othello4, tictactoe |
| dev | ownership | V2.1 vs V2.0 | 76 of 79 | 2 / 51 / 23 | 2 / 54 / 20 (40) | nim |
| dev | ownership | V2.0 vs V1 (V1.8) | 61 of 79 | 58 / 3 / 0 | 24 / 37 / 0 (35) | dropthree, nim, othello4, tictactoe |
| dev | deletion | V2.1 vs V1 (V1.8) | 71 of 79 | 55 / 16 / 0 | 53 / 18 / 0 (4) | breakthrough5, nim |
| dev | deletion | V2.1 vs V2.0 | 76 of 79 | 1 / 18 / 57 | 1 / 19 / 56 (1) | nim |
| dev | deletion | V2.0 vs V1 (V1.8) | 71 of 79 | 65 / 6 / 0 | 65 / 6 / 0 (0) | breakthrough5, nim |
| test | ownership | V2.1 vs V1 (V1.8) | 66 of 79 | 29 / 17 / 20 | 20 / 31 / 15 (23) | chomp_3x3, hex_3x3, synth_shared |
| test | ownership | V2.1 vs V2.0 | 75 of 79 | 7 / 22 / 46 | 3 / 37 / 35 (23) | chomp_3x3 |
| test | ownership | V2.0 vs V1 (V1.8) | 70 of 79 | 47 / 16 / 7 | 38 / 25 / 7 (16) | hex_3x3, synth_shared |
| test | deletion | V2.1 vs V1 (V1.8) | 66 of 79 | 25 / 31 / 10 | 20 / 38 / 8 (22) | chomp_3x3, hex_3x3, synth_shared |
| test | deletion | V2.1 vs V2.0 | 75 of 79 | 3 / 22 / 50 | 3 / 25 / 47 (6) | chomp_3x3 |
| test | deletion | V2.0 vs V1 (V1.8) | 70 of 79 | 49 / 19 / 2 | 47 / 21 / 2 (6) | hex_3x3, synth_shared |

*Source: `docs/paper-a/results-displayed-removals.md`, table 2 (under "D(b): pairwise comparisons"); CSV `tables/results-displayed-removals__02_d-b-pairwise-comparisons.csv`.*

**The finding so far** (development set, V2.1 and V2.2,
`results-v22.md`): removing a whole displayed group mostly leaves an
INVALID game (a role removed, no legal move at the start, a stuck state,
or ill-formed in its own play), for V2.1 as for V2.2. On tic-tac-toe,
Nim and drop-three only 0 or 1 displayed group per method gives a valid
removal, so a comparison there rests on a single group. Before this
measure was added, the displayed grouping was judged only by its
stability (M11) and by references Claude made (M12, blind ratings).

All numbers below are copied from the generated documents named under
each table. "Objective" results come first.

### 7.1 Ablation capability: the version tables (pool metrics), totals per set

These tables measure ablation capability (the candidate pool), not
grouping effectiveness (see the framing above); M11 and M12 are the
supporting grouping evidence.

The version tables compare LGREF's versions by their representatives
(V0, V1, V2 = V2.2) with V2's budget-matched result, V2's nulls, the
labelled post-freeze variant (†) and the nine baselines. Each total is
the set's total row: for M1-M5 and M9, **k/n = rules with 0
differences of n targeted rules** (12 dev, 20 test); for M6 and M8,
**k/m = rules whose value is above 0 of the m rules with a valid
ablation**; for M7 the mean (m in brackets); for M10-M12 the mean over
games. V0 cells are means over 30 draws with a 95% interval over draws.
"same as V0 (V2 shapes)" (in the source: "same interventions as V0
(V2 shapes)") marks the representative's null, which shares V2's null's
interventions; "not a grouping" marks the
budget-matched column on grouping metrics.

**Development set, ownership (primary procedure):**

| method | M1 | M2 | M3 | M4 | M5 | M6 | M7 | M8 | M9 | M10 | M11 | M12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V0 (V0.0) | 0.33 [0.17, 0.50]/12 | 4.20 [3.63, 4.73]/12 | 3.20 [2.67, 3.70]/12 | 1.77 [1.33, 2.20]/12 | 0.50 [0.30, 0.70]/12 | 8.87 [8.23, 9.47]/9.6 | 0.47 [0.39, 0.54] (9.6) | 9.23 [8.57, 9.87]/9.6 | 0.30 [0.13, 0.47]/12 | 0.262 | 0.622 | 0.358 |
| V1 (V1.8) | 1/12 | 1/12 | 3/12 | 2/12 | 1/12 | 9/10 | 0.40 (10) | 9/10 | 1/12 | 0.225 | 0.956 | 0.702 |
| V2 (V2.2) | 8/12 | 10/12 | 10/12 | 9/12 | 9/12 | 3/12 | 0.00 (12) | 4/12 | 8/12 | 0.565 | 0.967 | 0.696 |
| V2 top-k | 1/12 | 7/12 | 5/12 | 1/12 | 2/12 | 10/12 | 0.25 (12) | 11/12 | 1/12 | 0.875 | not a grouping | not a grouping |
| V0 (V2 shapes) | 7.03 [7.00, 7.10]/12 | 9.03 [9.00, 9.10]/12 | 10.00 [10.00, 10.00]/12 | 9.00 [9.00, 9.00]/12 | 8.03 [8.00, 8.10]/12 | 3.97 [3.90, 4.00]/12.0 | 0.00 [0.00, 0.00] (12.0) | 4.97 [4.90, 5.00]/12.0 | 7.03 [7.00, 7.10]/12 | 0.562 | 0.721 | 0.326 |
| V0 (V2.2 shapes) | same as V0 (V2 shapes) | same as V0 (V2 shapes) | same as V0 (V2 shapes) | same as V0 (V2 shapes) | same as V0 (V2 shapes) | same as V0 (V2 shapes) | same as V0 (V2 shapes) | same as V0 (V2 shapes) | same as V0 (V2 shapes) | same as V0 (V2 shapes) | 0.628 | 0.353 |
| lgref_postfreeze_noterminal † | 1/12 | 3/12 | 4/12 | 2/12 | 1/12 | 9/10 | 0.30 (10) | 9/10 | 1/12 | 0.242 | 0.965 | 0.746 |
| singletons | 1/12 | 7/12 | 5/12 | 2/12 | 2/12 | 9/12 | 0.17 (12) | 11/12 | 1/12 | 0.312 | 0.976 | 0.276 |
| name_tokens | 1/12 | 7/12 | 5/12 | 1/12 | 2/12 | 10/12 | 0.58 (12) | 11/12 | 1/12 | 0.199 | 0.963 | 0.671 |
| link_communities | 1/12 | 2/12 | 3/12 | 2/12 | 1/12 | 9/10 | 0.40 (10) | 9/10 | 1/12 | 0.225 | 0.955 | 0.692 |
| louvain_hard | 1/12 | 1/12 | 3/12 | 2/12 | 1/12 | 9/10 | 0.30 (10) | 9/10 | 1/12 | 0.250 | 0.941 | 0.653 |
| leiden | 0/12 | 0/12 | 1/12 | 1/12 | 0/12 | 8/8 | 0.38 (8) | 8/8 | 0/12 | 0.189 | 0.954 | 0.705 |
| leiden_hard | 0/12 | 0/12 | 1/12 | 1/12 | 0/12 | 8/8 | 0.25 (8) | 8/8 | 0/12 | 0.214 | 0.937 | 0.651 |
| dependency_louvain | 0/12 | 4/12 | 1/12 | 0/12 | 0/12 | 10/10 | 0.90 (10) | 9/10 | 0/12 | 0.520 | 0.948 | 0.481 |
| components | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 2/2 | 0.00 (2) | 2/2 | 0/12 | 0.050 | 0.990 | 0.637 |
| one_group | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 0/0 | n/a (0) | 0/0 | 0/12 | 0.000 | 1.000 | 0.440 |

Columns: M1 = Rule changes (exactness), primary; M2 = Rule changes in legal moves; M3 = Rule changes in endings; M4 = Rule changes in payoffs; M5 = Rule changes in successors (representation-dependent); M6 = Breakage (collateral > 0); M7 = Fragility (other rules broken); M8 = Shortfall (atoms of the rule not removed); M9 = Play-out differences; M10 = Valid intervention rate; M11 = Consistency across equivalent encodings; M12 = BCubed F1 against the provisional reference sheets (SUBJECTIVE, kind a).

*Source: `docs/paper-a/grouping-version-tables.md`, the "dev total" rows of every main ownership table; per-game rows in `tables/vt_main_ownership_m*.csv`.*

**Test set, ownership (primary procedure):**

| method | M1 | M2 | M3 | M4 | M5 | M6 | M7 | M8 | M9 | M10 | M11 | M12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V0 (V0.0) | 0.87 [0.50, 1.30]/20 | 7.10 [6.43, 7.77]/20 | 14.80 [14.00, 15.53]/20 | 8.40 [7.37, 9.43]/20 | 1.83 [1.30, 2.40]/20 | 14.73 [13.73, 15.70]/17.2 | 0.38 [0.34, 0.42] (17.2) | 15.70 [14.73, 16.67]/17.2 | 0.83 [0.47, 1.27]/20 | 0.247 | 0.608 | 0.352 |
| V1 (V1.8) | 0/20 | 10/20 | 15/20 | 12/20 | 0/20 | 17/17 | 0.59 (17) | 12/17 | 5/20 | 0.148 | 0.940 | 0.609 |
| V2 (V2.2) | 13/20 | 19/20 | 20/20 | 18/20 | 15/20 | 3/20 | 0.00 (20) | 7/20 | 13/20 | 0.583 | 0.961 | 0.627 |
| V2 top-k | 1/20 | 9/20 | 18/20 | 15/20 | 3/20 | 11/20 | 0.15 (20) | 19/20 | 1/20 | 1.000 | not a grouping | not a grouping |
| V0 (V2 shapes) | 13.03 [13.00, 13.10]/20 | 19.03 [19.00, 19.10]/20 | 20.00 [20.00, 20.00]/20 | 17.97 [17.90, 18.00]/20 | 15.07 [15.00, 15.17]/20 | 3.00 [3.00, 3.00]/20.0 | 0.00 [0.00, 0.00] (20.0) | 6.93 [6.83, 7.00]/20.0 | 13.03 [13.00, 13.13]/20 | 0.565 | 0.727 | 0.335 |
| V0 (V2.2 shapes) | same as V0 (V2 shapes) | same as V0 (V2 shapes) | same as V0 (V2 shapes) | same as V0 (V2 shapes) | same as V0 (V2 shapes) | same as V0 (V2 shapes) | same as V0 (V2 shapes) | same as V0 (V2 shapes) | same as V0 (V2 shapes) | same as V0 (V2 shapes) | 0.615 | 0.343 |
| lgref_postfreeze_noterminal † | 0/20 | 8/20 | 11/20 | 10/20 | 0/20 | 13/13 | 0.46 (13) | 9/13 | 4/20 | 0.138 | 0.948 | 0.628 |
| singletons | 7/20 | 15/20 | 18/20 | 13/20 | 9/20 | 9/20 | 0.10 (20) | 13/20 | 7/20 | 0.244 | 0.976 | 0.295 |
| name_tokens | 1/20 | 9/20 | 18/20 | 4/20 | 3/20 | 17/20 | 0.05 (20) | 19/20 | 1/20 | 0.257 | 0.961 | 0.504 |
| link_communities | 5/20 | 13/20 | 17/20 | 15/20 | 5/20 | 15/20 | 0.45 (20) | 14/20 | 5/20 | 0.228 | 0.947 | 0.576 |
| louvain_hard | 0/20 | 13/20 | 17/20 | 16/20 | 0/20 | 19/19 | 0.68 (19) | 13/19 | 6/20 | 0.161 | 0.924 | 0.605 |
| leiden | 0/20 | 10/20 | 15/20 | 12/20 | 0/20 | 17/17 | 0.59 (17) | 12/17 | 5/20 | 0.138 | 0.936 | 0.604 |
| leiden_hard | 0/20 | 13/20 | 17/20 | 16/20 | 0/20 | 19/19 | 0.74 (19) | 13/19 | 6/20 | 0.159 | 0.926 | 0.601 |
| dependency_louvain | 0/20 | 6/20 | 10/20 | 7/20 | 2/20 | 10/12 | 0.58 (12) | 11/12 | 1/20 | 0.212 | 0.940 | 0.518 |
| components | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0/0 | n/a (0) | 0/0 | 0/20 | 0.000 | 0.996 | 0.448 |
| one_group | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0/0 | n/a (0) | 0/0 | 0/20 | 0.000 | 0.999 | 0.405 |

Columns: M1 = Rule changes (exactness), primary; M2 = Rule changes in legal moves; M3 = Rule changes in endings; M4 = Rule changes in payoffs; M5 = Rule changes in successors (representation-dependent); M6 = Breakage (collateral > 0); M7 = Fragility (other rules broken); M8 = Shortfall (atoms of the rule not removed); M9 = Play-out differences; M10 = Valid intervention rate; M11 = Consistency across equivalent encodings; M12 = BCubed F1 against the provisional reference sheets (SUBJECTIVE, kind a).

*Source: `docs/paper-a/grouping-version-tables.md`, the "test total" rows of every main ownership table; per-game rows in `tables/vt_main_ownership_m*.csv`.*

**Comparison lines, ownership** (V2 − V1, and V2 against its null):

| metric | set | comparison | value |
|---|---|---|---|
| M1 | dev | V2 − V1 | 11 / 1 / 0 |
| M1 | dev | V2 − V0 (V2 shapes) | 1.0 / 11.0 / 0.0 |
| M1 | test | V2 − V1 | 20 / 0 / 0 |
| M1 | test | V2 − V0 (V2 shapes) | 1.9 / 18.0 / 0.1 |
| M2 | dev | V2 − V1 | 10 / 1 / 1 |
| M2 | dev | V2 − V0 (V2 shapes) | 1.0 / 11.0 / 0.0 |
| M2 | test | V2 − V1 | 10 / 10 / 0 |
| M2 | test | V2 − V0 (V2 shapes) | 0.0 / 20.0 / 0.0 |
| M3 | dev | V2 − V1 | 9 / 3 / 0 |
| M3 | dev | V2 − V0 (V2 shapes) | 0.0 / 12.0 / 0.0 |
| M3 | test | V2 − V1 | 5 / 15 / 0 |
| M3 | test | V2 − V0 (V2 shapes) | 0.0 / 20.0 / 0.0 |
| M4 | dev | V2 − V1 | 10 / 2 / 0 |
| M4 | dev | V2 − V0 (V2 shapes) | 0.0 / 12.0 / 0.0 |
| M4 | test | V2 − V1 | 8 / 12 / 0 |
| M4 | test | V2 − V0 (V2 shapes) | 2.0 / 18.0 / 0.0 |
| M5 | dev | V2 − V1 | 11 / 1 / 0 |
| M5 | dev | V2 − V0 (V2 shapes) | 1.0 / 11.0 / 0.0 |
| M5 | test | V2 − V1 | 20 / 0 / 0 |
| M5 | test | V2 − V0 (V2 shapes) | 0.0 / 19.9 / 0.1 |
| M6 | dev | V2 − V1 | 8 / 4 / 0 |
| M6 | dev | V2 − V0 (V2 shapes) | 1.0 / 11.0 / 0.0 |
| M6 | test | V2 − V1 | 18 / 2 / 0 |
| M6 | test | V2 − V0 (V2 shapes) | 0.0 / 20.0 / 0.0 |
| M7 | dev | V2 − V1 | 5 / 7 / 0 |
| M7 | dev | V2 − V0 (V2 shapes) | 0.0 / 12.0 / 0.0 |
| M7 | test | V2 − V1 | 13 / 7 / 0 |
| M7 | test | V2 − V0 (V2 shapes) | 0.0 / 20.0 / 0.0 |
| M8 | dev | V2 − V1 | 8 / 2 / 2 |
| M8 | dev | V2 − V0 (V2 shapes) | 1.0 / 11.0 / 0.0 |
| M8 | test | V2 − V1 | 13 / 5 / 2 |
| M8 | test | V2 − V0 (V2 shapes) | 1.9 / 18.0 / 0.1 |
| M9 | dev | V2 − V1 | 10 / 1 / 1 |
| M9 | dev | V2 − V0 (V2 shapes) | 1.0 / 11.0 / 0.0 |
| M9 | test | V2 − V1 | 15 / 5 / 0 |
| M9 | test | V2 − V0 (V2 shapes) | 0.0 / 19.9 / 0.1 |
| M10 | dev | V2 − V1 | +0.340 [+0.147, +0.520] |
| M10 | dev | V2 − V0 (V2 shapes) | +0.003 [-0.012, +0.023] |
| M10 | test | V2 − V1 | +0.435 [+0.353, +0.519] |
| M10 | test | V2 − V0 (V2 shapes) | +0.018 [-0.012, +0.045] |
| M11 | dev | V2 − V1 | +0.011 [-0.008, +0.028] |
| M11 | dev | V2 − V0 (V2.2 shapes) | +0.339 [+0.276, +0.389] |
| M11 | test | V2 − V1 | +0.021 [+0.007, +0.035] |
| M11 | test | V2 − V0 (V2.2 shapes) | +0.346 [+0.321, +0.369] |
| M12 | dev | V2 − V1 | -0.005 [-0.098, +0.102] |
| M12 | dev | V2 − V0 (V2.2 shapes) | +0.343 [+0.280, +0.409] |
| M12 | test | V2 − V1 | +0.018 [-0.034, +0.077] |
| M12 | test | V2 − V0 (V2.2 shapes) | +0.284 [+0.247, +0.326] |

Values: for M1-M9, wins / ties / losses of the first column against the second over the targeted rules (a win is a smaller per-rule value; against a drawn null, the mean over its 30 draws); for M10-M12, the mean over games of the per-game difference, with a 95% bootstrap interval over games in brackets.

*Source: `docs/paper-a/grouping-version-tables.md`, the lines under each main ownership table; also `tables/vt_comparison_lines.csv`.*

The primary per-game table (M1, ownership):

| game | V0 (V0.0) | V1 (V1.8) | V2 (V2.2) | V2 top-k | V0 (V2 shapes) | V0 (V2.2 shapes) | ‖ | lgref_postfreeze_noterminal † | singletons | name_tokens | link_communities | louvain_hard | leiden | leiden_hard | dependency_louvain | components | one_group |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Development games** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tictactoe | 0.00 [0.00, 0.00]/2 | 0/2 | 2/2 | 0/2 | 2.00 [2.00, 2.00]/2 | same interventions as V0 (V2 shapes) |  | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| nim | 0.30 [0.13, 0.47]/2 | 1/2 | 1/2 | 1/2 | 1.00 [1.00, 1.00]/2 | same interventions as V0 (V2 shapes) |  | 1/2 | 1/2 | 0/2 | 1/2 | 1/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| corridor | 0.00 [0.00, 0.00]/2 | 0/2 | 1/2 | 0/2 | 0.03 [0.00, 0.10]/2 | same interventions as V0 (V2 shapes) |  | 0/2 | 0/2 | 1/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| breakthrough5 | 0.00 [0.00, 0.00]/3 | 0/3 | 3/3 | 0/3 | 3.00 [3.00, 3.00]/3 | same interventions as V0 (V2 shapes) |  | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| othello4 | 0.03 [0.00, 0.10]/3 | 0/3 | 1/3 | 0/3 | 1.00 [1.00, 1.00]/3 | same interventions as V0 (V2 shapes) |  | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| **dev total** | 0.33 [0.17, 0.50]/12 | 1/12 | 8/12 | 1/12 | 7.03 [7.00, 7.10]/12 | same interventions as V0 (V2 shapes) |  | 1/12 | 1/12 | 1/12 | 1/12 | 1/12 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 |
| **Test games** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| skirmish | 0.07 [0.00, 0.17]/3 | 0/3 | 2/3 | 1/3 | 2.03 [2.00, 2.10]/3 | same interventions as V0 (V2 shapes) |  | 0/3 | 0/3 | 0/3 | 2/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| kalah_mini | 0.03 [0.00, 0.10]/2 | 0/2 | 2/2 | 0/2 | 2.00 [2.00, 2.00]/2 | same interventions as V0 (V2 shapes) |  | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| dotsboxes_2x2 | 0.00 [0.00, 0.00]/2 | 0/2 | 0/2 | 0/2 | 0.00 [0.00, 0.00]/2 | same interventions as V0 (V2 shapes) |  | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| hex_3x3 | 0.00 [0.00, 0.00]/1 | 0/1 | 0/1 | 0/1 | 0.00 [0.00, 0.00]/1 | same interventions as V0 (V2 shapes) |  | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 |
| checkers_4x4 | 0.17 [0.03, 0.30]/2 | 0/2 | 1/2 | 0/2 | 1.00 [1.00, 1.00]/2 | same interventions as V0 (V2 shapes) |  | 0/2 | 1/2 | 1/2 | 1/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| foxgeese_mini | 0.00 [0.00, 0.00]/2 | 0/2 | 2/2 | 0/2 | 2.00 [2.00, 2.00]/2 | same interventions as V0 (V2 shapes) |  | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| chomp_3x3 | 0.00 [0.00, 0.00]/2 | 0/2 | 0/2 | 0/2 | 0.00 [0.00, 0.00]/2 | same interventions as V0 (V2 shapes) |  | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| synth_independent | 0.27 [0.13, 0.43]/2 | 0/2 | 2/2 | 0/2 | 2.00 [2.00, 2.00]/2 | same interventions as V0 (V2 shapes) |  | 0/2 | 2/2 | 0/2 | 1/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| synth_shared | 0.20 [0.07, 0.40]/2 | 0/2 | 2/2 | 0/2 | 2.00 [2.00, 2.00]/2 | same interventions as V0 (V2 shapes) |  | 0/2 | 2/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| synth_redundant | 0.13 [0.03, 0.27]/2 | 0/2 | 2/2 | 0/2 | 2.00 [2.00, 2.00]/2 | same interventions as V0 (V2 shapes) |  | 0/2 | 2/2 | 0/2 | 1/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| **test total** | 0.87 [0.50, 1.30]/20 | 0/20 | 13/20 | 1/20 | 13.03 [13.00, 13.10]/20 | same interventions as V0 (V2 shapes) |  | 0/20 | 7/20 | 1/20 | 5/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 |

*Source: `docs/paper-a/grouping-version-tables.md`, Metric 1 (main, ownership); CSV `tables/vt_main_ownership_m01_rule-changes-exactness-primary.csv`.*

Every other per-game table is in `tables/vt_main_ownership_m*.csv`.

### 7.2 The declared V2 comparison (objective; V2.0's pool, the earlier headline)

Declared before the run: on the test set, V2 has more wins than losses
against V1 on M1 (ownership), and no per-kind table (M2-M4) has more
losses than wins. V2.0 and V2.1 have the same interventions, so this
result is V2's whichever build represents it (the generated tables
label the column "V2 (V2.0)").

| set | column | procedure | Metric 1: rule changes | Metric 2: legal moves | Metric 3: endings | Metric 4: payoffs | claim |
|---|---|---|---|---|---|---|---|
| test | V2 (V2.0) | ownership | 20 / 0 / 0 | 10 / 10 / 0 | 5 / 15 / 0 | 8 / 12 / 0 | holds |
| test | V2 (V2.0) | delete-group | 16 / 4 / 0 | 8 / 12 / 0 | 5 / 15 / 0 | 6 / 14 / 0 | holds |
| test | V2 top-k (budget-matched) | ownership | 20 / 0 / 0 | 8 / 7 / 5 | 3 / 17 / 0 | 6 / 14 / 0 | holds |
| test | V2 top-k (budget-matched) | delete-group | 15 / 2 / 3 | 7 / 7 / 6 | 5 / 15 / 0 | 6 / 13 / 1 | holds |
| dev | V2 (V2.0) | ownership | 11 / 1 / 0 | 10 / 1 / 1 | 9 / 3 / 0 | 10 / 2 / 0 | holds |
| dev | V2 (V2.0) | delete-group | 11 / 1 / 0 | 5 / 5 / 2 | 8 / 4 / 0 | 11 / 1 / 0 | holds |
| dev | V2 top-k (budget-matched) | ownership | 11 / 1 / 0 | 10 / 2 / 0 | 6 / 6 / 0 | 7 / 3 / 2 | holds |
| dev | V2 top-k (budget-matched) | delete-group | 11 / 0 / 1 | 5 / 7 / 0 | 8 / 3 / 1 | 9 / 2 / 1 | holds |

*Source: `docs/paper-a/results-v2.md`, table 1 (under "The declared comparison"); CSV `tables/results-v2__01_the-declared-comparison.csv`.*

**The claim holds on the test set**, for V2 and for budget-matched V2,
under both procedures. On M1 under ownership V2 is closer to the
reference than V1 on all 20 test rules. Budget-matched V2 also wins all
20 but loses 5 legal-move comparisons (with more wins there).

| set | procedure | V1 (V1.8) | V2 (V2.0) | V2 top-k (budget-matched) |
|---|---|---|---|---|
| test | ownership | 0 exact, 17 valid, of 20 | 13 exact, 20 valid, of 20 | 1 exact, 20 valid, of 20 |
| test | delete-group | 2 exact, 17 valid, of 20 | 15 exact, 20 valid, of 20 | 2 exact, 20 valid, of 20 |
| dev | ownership | 1 exact, 10 valid, of 12 | 8 exact, 12 valid, of 12 | 1 exact, 12 valid, of 12 |
| dev | delete-group | 1 exact, 7 valid, of 12 | 7 exact, 12 valid, of 12 | 1 exact, 12 valid, of 12 |

*Source: `docs/paper-a/results-v2.md`, table 2 (under "Exact rules"); CSV `tables/results-v2__02_exact-rules.csv`.*

V2 has a valid ablation for every rule on both sets; V1 for 17 of 20
test rules (ownership). V2's exact rules come from its one-statement
candidates and its name-token groups; budget-matched V2 has few exact
rules, yet is closer than V1 on every test rule under ownership.

**Against V2's null** (V0 re-drawn to V2's shapes: V2's whole output,
every candidate, ownership context and the rule level, with the
statements permuted; 30 draws):

| set | procedure | Metric 1 | Metric 2 | Metric 3 | Metric 4 | exact rules: V2 / V0 (V2 shapes), mean over draws |
|---|---|---|---|---|---|---|
| test | ownership | 1.9 / 18.0 / 0.1 | 0.0 / 20.0 / 0.0 | 0.0 / 20.0 / 0.0 | 2.0 / 18.0 / 0.0 | 13 / 13.03 of 20 |
| test | delete-group | 3.9 / 16.0 / 0.1 | 1.0 / 19.0 / 0.0 | 0.0 / 20.0 / 0.0 | 2.1 / 17.9 / 0.0 | 15 / 13.03 of 20 |
| dev | ownership | 1.0 / 11.0 / 0.0 | 1.0 / 11.0 / 0.0 | 0.0 / 12.0 / 0.0 | 0.0 / 12.0 / 0.0 | 8 / 7.03 of 12 |
| dev | delete-group | 0.0 / 12.0 / 0.0 | 0.0 / 12.0 / 0.0 | 0.0 / 12.0 / 0.0 | 0.0 / 12.0 / 0.0 | 7 / 7.00 of 12 |

*Source: `docs/paper-a/results-v2.md`, table 3 (under "Against V0 re-drawn to V2's shapes (the null for V2)"); CSV `tables/results-v2__03_against-v0-re-drawn-to-v2-s-shapes-the-null-for.csv`.*

**V2 is barely distinguishable from its own null.** Almost every rule
ties, and the null has as many exact rules as V2 on the test set under
ownership (13.03 against 13). V2's advantage over V1 therefore comes
from the shapes of its candidates (chiefly single statements, which are
the same under any permutation), not from which statements its larger
candidates put together. On the grouping metrics the null is far behind
(Section 7.4).

### 7.3 V1 and the baselines, development against test (objective)

| method | exact, ownership: dev / test | exact, delete-group: dev / test | breakage, ownership: dev / test | breakage, delete-group: dev / test | fragility, ownership: dev / test |
|---|---|---|---|---|---|
| lgref | 1/12 / 0/20 | 1/12 / 2/20 | 9/10 / 17/17 | 6/7 / 15/17 | 0.40 / 0.59 |
| louvain_hard | 1/12 / 0/20 | 2/12 / 3/20 | 9/10 / 19/19 | 7/9 / 16/19 | 0.30 / 0.68 |
| leiden | 0/12 / 0/20 | 1/12 / 3/20 | 8/8 / 17/17 | 6/7 / 14/17 | 0.38 / 0.59 |
| leiden_hard | 0/12 / 0/20 | 1/12 / 6/20 | 8/8 / 19/19 | 6/7 / 13/19 | 0.25 / 0.74 |
| link_communities | 1/12 / 5/20 | 7/12 / 7/20 | 9/10 / 15/20 | 5/12 / 13/20 | 0.40 / 0.45 |
| dependency_louvain | 0/12 / 0/20 | 0/12 / 0/20 | 10/10 / 10/12 | 7/7 / 12/14 | 0.90 / 0.58 |
| components | 0/12 / 0/20 | 0/12 / 0/20 | 2/2 / n/a | 2/2 / n/a | 0.00 / n/a |
| name_tokens | 1/12 / 1/20 | 7/12 / 7/20 | 10/12 / 17/20 | 4/12 / 11/20 | 0.58 / 0.05 |
| singletons | 1/12 / 7/20 | 7/12 / 13/20 | 9/12 / 9/20 | 4/12 / 3/20 | 0.17 / 0.10 |
| one_group | 0/12 / 0/20 | 0/12 / 0/20 | n/a | n/a | n/a |
| random_matched | 0/12 / 4/20 | 0/12 / 0/20 | 6/7 / 10/16 | 9/10 / 14/15 | 0.29 / 0.25 |

*Source: `docs/paper-a/results-test.md`, table 1 (under "Primary (1): ablation metrics, development against test"); CSV `tables/results-test__01_primary-1-ablation-metrics-development-against-t.csv`.*

| method | reproduced by probes, ownership: dev / test | reproduced, delete-group: dev / test | valid rate, ownership: dev / test | valid rate, delete-group: dev / test | consistency over rewrites, mean BCubed F1 [95% CI]: dev / test |
|---|---|---|---|---|---|
| lgref | 1/12 / 5/20 | 1/12 / 7/20 | 0.28 / 0.16 | 0.33 / 0.27 | 0.96 [0.93, 0.98] / 0.94 [0.93, 0.95] |
| louvain_hard | 1/12 / 6/20 | 2/12 / 9/20 | 0.28 / 0.15 | 0.36 / 0.32 | 0.94 [0.91, 0.96] / 0.92 [0.91, 0.94] |
| leiden | 0/12 / 5/20 | 1/12 / 7/20 | 0.23 / 0.14 | 0.31 / 0.27 | 0.95 [0.93, 0.98] / 0.94 [0.92, 0.95] |
| leiden_hard | 0/12 / 6/20 | 1/12 / 10/20 | 0.24 / 0.15 | 0.32 / 0.34 | 0.94 [0.91, 0.96] / 0.93 [0.91, 0.94] |
| link_communities | 1/12 / 6/20 | 7/12 / 9/20 | 0.27 / 0.25 | 0.52 / 0.43 | 0.95 [0.93, 0.98] / 0.95 [0.94, 0.96] |
| dependency_louvain | 2/12 / 1/20 | 1/12 / 0/20 | 0.53 / 0.24 | 0.53 / 0.36 | 0.95 [0.92, 0.98] / 0.94 [0.92, 0.96] |
| components | 0/12 / 0/20 | 0/12 / 0/20 | 0.06 / 0.00 | 0.06 / 0.00 | 0.99 [0.98, 1.00] / 1.00 [0.99, 1.00] |
| name_tokens | 1/12 / 1/20 | 7/12 / 8/20 | 0.20 / 0.25 | 0.62 / 0.50 | 0.96 [0.95, 0.98] / 0.96 [0.95, 0.97] |
| singletons | 2/12 / 7/20 | 7/12 / 15/20 | 0.31 / 0.23 | 0.76 / 0.70 | 0.98 [0.97, 0.98] / 0.98 [0.97, 0.98] |
| one_group | 0/12 / 0/20 | 0/12 / 0/20 | 0.00 / 0.00 | 0.00 / 0.00 | 1.00 / 1.00 |
| random_matched | 0/12 / 4/20 | 1/12 / 2/20 | 0.12 / 0.26 | 0.23 / 0.14 | 0.62 [0.57, 0.69] / 0.61 [0.58, 0.64] |

*Source: `docs/paper-a/results-test.md`, table 2 (under "Primary (2): reproduction, validity, consistency, development against test"); CSV `tables/results-test__02_primary-2-reproduction-validity-consistency-deve.csv`.*

What the test set says (from `results-test.md`):

- V1's closest ablation is never exact under ownership on the test set
  (0 of 20); 2 of 20 under delete-group (Kalah `no_capture`, by deleting
  a group that holds the `opposite` table together with `capture`, and
  skirmish `no_lancer`). Every closest ownership ablation does
  collateral damage (17 of 17).
- The finest grouping does best, as on dev: singletons are exact for 13
  of 20 under delete-group; name tokens and link communities for 7 each.
  Singletons attempt 547 interventions on test, LGREF 90.
- The no-effect control (synth_redundant's redundant rule) is reproduced
  only by singletons.
- Probes overstate: V1 reproduces 5 of 20 changes by probes under
  ownership, none exactly. On dev, 8 interventions passed every probe
  without being exact; one (Breakthrough `no_far_row_win`) has a
  shortfall of 12,363 atoms because it removes the far-row win for one
  side only.
- Four dev rules no method reaches, because they need a statement
  replaced, not removed: Nim `last_taker_wins`, Corridor `no_tempo`,
  Othello `place_anywhere` and `end_on_pass`. The ceiling for removal
  interventions on dev is 8 of 12.
- V1's rejection profile on test (ownership): 33% empty, 26% unplayable
  at the start, 11% roles removed, 16% accepted.
- The test set's reference ablations are less coupled than dev's: only
  skirmish's and dots-and-boxes' rules reach one another.

Development detail (ownership, then delete-group):

(Dev ownership summary: `tables/results-dev__01_*.csv`.)

(Dev delete-group summary: `tables/results-dev__05_*.csv`.)

Rejections, scatter and per-game breakage for both sets and both
procedures are in `tables/results-dev__*.csv` and
`tables/results-test-tables__*.csv`. The reference ablations' own
reach (the fragility floor; dev: only Othello's `end_on_pass` and
`place_anywhere` reach each other):

(Fragility floor per rule: `tables/results-dev__09_*.csv`.)

**Random draws (#396).** The test-set "random beats LGREF" result was
one draw, and the maximum of 30:

| set | procedure | LGREF | random, mean over 30 draws [95% CI] | draws matching or beating LGREF | draws beating LGREF | min–max over draws |
|---|---|---|---|---|---|---|
| dev (12 rules) | ownership | 1 | 0.33 [0.17, 0.50] | 33% | 0% | 0–1 |
| dev (12 rules) | delete-group | 1 | 0.27 [0.13, 0.43] | 27% | 0% | 0–1 |
| test (20 rules) | ownership | 0 | 0.87 [0.50, 1.30] | 100% | 47% | 0–4 |
| test (20 rules) | delete-group | 2 | 0.13 [0.00, 0.30] | 3% | 0% | 0–2 |

*Source: `docs/paper-a/results-random-draws.md`, table 1 (under "Thirty draws"); CSV `tables/results-random-draws__01_thirty-draws.csv`.*

**Per-kind breakdown and play-outs (#402).** Most of every method's
inexactness is in successor atoms. On the test set under ownership,
V1's closest ablation has no difference of any kind in play for 5 of 20
rules, and no legal-move difference in play for 6. Under delete-group,
V1 has no difference in play for 6 of 20 test rules, the random draw 0,
singletons 13. Full tables: `tables/results-logic__*.csv`.

### 7.4 Grouping metrics: consistency (objective) and BCubed (subjective)

Consistency and BCubed per game for every method, and V2.1 against V2.0,
are in the totals above (M11, M12), with their comparison lines. Per
rewrite on dev (V1 and baselines; identical-run counts in brackets):

(Per rewrite, dev: `tables/results-dev__18_*.csv`.)

Reordering statements changes V1's grouping in 11 of 35 runs (Louvain
breaks ties by position); extracting, inlining and duplicating helpers
cost 0.05-0.11 F1. `components` and `one_group` are trivially
consistent; the random baseline is the floor (0.62).

**Stability of V1's ablations under rewrites** (protocol metric 10).
Dev, ownership then delete-group; test, ownership then delete-group:

| rewrite | changes with an ablation (original -> rewritten) | same exactness/collateral/shortfall | exact: original -> rewritten |
|---|---|---|---|
| scramble | 10 -> 10 of 12 | 10 | 1 -> 1 |
| reorder | 10 -> 8 of 12 | 8 | 1 -> 0 |
| extract | 10 -> 8 of 12 | 3 | 1 -> 0 |
| inline | 10 -> 4 of 12 | 2 | 1 -> 1 |
| duplicate | 10 -> 12 of 12 | 1 | 1 -> 0 |
| permute | 10 -> 10 of 12 | 10 | 1 -> 1 |

*Source: `docs/paper-a/results-dev.md`, table 10 (under "Metric 10: stability of the ablation metrics under rewrites"); CSV `tables/results-dev__10_metric-10-stability-of-the-ablation-metrics-unde.csv`.*

| rewrite | changes with an ablation (original -> rewritten) | same exactness/collateral/shortfall | exact: original -> rewritten |
|---|---|---|---|
| scramble | 7 -> 7 of 12 | 7 | 1 -> 1 |
| reorder | 7 -> 7 of 12 | 7 | 1 -> 1 |
| extract | 7 -> 7 of 12 | 6 | 1 -> 2 |
| inline | 7 -> 7 of 12 | 5 | 1 -> 1 |
| duplicate | 7 -> 7 of 12 | 4 | 1 -> 1 |
| permute | 7 -> 7 of 12 | 7 | 1 -> 1 |

*Source: `docs/paper-a/results-dev.md`, table 11 (under "Metric 10: stability of the ablation metrics under rewrites"); CSV `tables/results-dev__11_metric-10-stability-of-the-ablation-metrics-unde.csv`.*

| rewrite | changes with an ablation (original -> rewritten) | same exactness/collateral/shortfall | exact: original -> rewritten |
|---|---|---|---|
| scramble | 17 -> 17 of 20 | 17 | 0 -> 0 |
| reorder | 17 -> 17 of 20 | 17 | 0 -> 0 |
| extract | 17 -> 17 of 20 | 12 | 0 -> 0 |
| inline | 17 -> 15 of 20 | 7 | 0 -> 0 |
| duplicate | 17 -> 15 of 20 | 6 | 0 -> 0 |
| permute | 17 -> 17 of 20 | 17 | 0 -> 0 |

*Source: `docs/paper-a/results-test.md`, table 3 (under "Metric 10 on the test set"); CSV `tables/results-test__03_metric-10-on-the-test-set.csv`.*

| rewrite | changes with an ablation (original -> rewritten) | same exactness/collateral/shortfall | exact: original -> rewritten |
|---|---|---|---|
| scramble | 17 -> 17 of 20 | 17 | 2 -> 2 |
| reorder | 17 -> 17 of 20 | 17 | 2 -> 2 |
| extract | 17 -> 17 of 20 | 10 | 2 -> 1 |
| inline | 17 -> 19 of 20 | 13 | 2 -> 3 |
| duplicate | 17 -> 17 of 20 | 9 | 2 -> 1 |
| permute | 17 -> 17 of 20 | 17 | 2 -> 2 |

*Source: `docs/paper-a/results-test.md`, table 4 (under "Metric 10 on the test set"); CSV `tables/results-test__04_metric-10-on-the-test-set.csv`.*

On test, renaming, reordering and argument permutation leave every
number unchanged under both procedures. The `permute` row was corrected
after a bug in the **benchmark rewrite** (#386), not the method: it had
rotated action terms that share names with helpers (checkers' `jump`,
`step`). No frozen-method number changed; Experiment 4 was re-run on
both sets and is unchanged in all 4,620 rows.

**BCubed against the provisional sheets (SUBJECTIVE)**, V1 and
baselines, mean over the 30 seeds (the version tables' M12 uses seed 0,
so cells can differ in the third decimal; LGREF test: 0.603 here, 0.609
there, from the same run):

| method | dev, mean [95% CI] | test, mean [95% CI] | test, paired vs lgref [95% CI] |
|---|---|---|---|
| lgref | 0.702 [0.614, 0.780] | 0.603 [0.568, 0.639] | - |
| louvain_hard | 0.653 [0.578, 0.724] | 0.599 [0.543, 0.658] | -0.004 [-0.043, 0.037] |
| leiden | 0.704 [0.615, 0.783] | 0.604 [0.569, 0.642] | 0.002 [-0.001, 0.006] |
| leiden_hard | 0.655 [0.579, 0.727] | 0.601 [0.543, 0.662] | -0.002 [-0.042, 0.040] |
| link_communities | 0.692 [0.589, 0.784] | 0.576 [0.535, 0.621] | -0.027 [-0.071, 0.012] |
| dependency_louvain | 0.481 [0.398, 0.563] | 0.520 [0.481, 0.558] | -0.083 [-0.123, -0.039] |
| components | 0.637 [0.493, 0.780] | 0.448 [0.394, 0.509] | -0.154 [-0.215, -0.095] |
| name_tokens | 0.671 [0.591, 0.740] | 0.504 [0.449, 0.561] | -0.098 [-0.151, -0.046] |
| singletons | 0.276 [0.220, 0.334] | 0.295 [0.241, 0.351] | -0.308 [-0.354, -0.260] |
| one_group | 0.440 [0.386, 0.500] | 0.405 [0.373, 0.437] | -0.198 [-0.244, -0.154] |
| random_matched | 0.358 [0.328, 0.389] | 0.352 [0.323, 0.380] | -0.251 [-0.279, -0.218] |

*Source: `docs/paper-a/results-test.md`, table 7 (under "BCubed F1 against the provisional test sheets"); CSV `tables/results-test__07_bcubed-f1-against-the-provisional-test-sheets.csv`.*

LGREF drops from 0.702 (dev) to 0.603 (test); it stays above name
tokens (paired +0.098), components and the trivial groupings; its
advantage over Louvain without overlap vanishes on test (−0.004
[−0.043, 0.037]; +0.049 on dev).

**Experiment 3, sensitivity of V1 (dev only, BCubed, subjective;
30 seeds; one factor at a time).** Removing the same-head edge or the
hub filter costs 0.14-0.17; removing the legality edge 0.02; a raw
resolution of 2-4 costs 0.08-0.10. One setting beats production beyond
its interval on the revised sheets: the terminal edge off, +0.045
[0.003, 0.090] (on the original sheets +0.031 [−0.000, 0.066]). Not
adopted (Section 4.1). All 35 variants: `tables/results-dev__26_*.csv`.

### 7.5 V2.1's display (V2's representative 2026-12-01 to 2026-12-07)

| | V2.0 | V2.1 (representative) |
|---|---|---|
| statements in no displayed group | 116 | 0 |
| one-statement groups | 162 of 328 | 12 of 172 |
| rated better than V1 (blind, of 15) | 4 | 12 |
| rated better than the other V2 build (of 15) | 0 | 15 |
| consistency (Metric 11) | 0.976 | 0.948 (V1: 0.940) |
| BCubed against the provisional sheets (Metric 12, subjective) | 0.471 | 0.574 (V1: 0.609) |

*Source: `docs/paper-a/results-v21.md`, table 1 (under "Paper A: LGREF V2.1 beside V2.0 (#453)"); CSV `tables/results-v21__01_paper-a-lgref-v2-1-beside-v2-0-453.csv`.*

V2.1 is superseded; these tables are in the CSVs, not inline:

- `tables/results-v21__03_r1-consistency-across-equivalent-encodings-objec.csv`:
  the R1 gate (rule-level consistency) for each V2.1 design and the
  frozen V2.1's test run, against V2.0 and V1's floor.
- `tables/results-v21__04_r1-consistency-across-equivalent-encodings-objec.csv`:
  that consistency per game, for V2.0 and each V2.1 design.
- `tables/results-v21__05_amendment-1-the-edge-weight-affinity-refused-aga.csv`:
  groups, one-statement groups, ungrouped statements, C11 ties and
  bridges per design.
- `tables/results-v21__07_the-frozen-v2-1-on-the-test-set-run-once.csv`:
  BCubed (subjective) of V1, V2.0, V2.1 and V2.1's null, dev and test.

**Costs, stated plainly.** Consistency: −0.028 against V2.0 on test
([−0.038, −0.017]), −0.019 on dev; still above V1's floor (+0.008 on
test). Over-merging: on test, 20 of C11's 62 ties fuse existing groups
("bridges"; Cheryl's birthday 7, the synthetic games 3, 3 and 5, Kuhn
poker and chomp 1 each), against 1 of 24 on dev; the largest group grows
on 9 of 15 test games (Cheryl's birthday 10 → 17, hex 3 → 7, Kuhn poker
5 → 9, the synthetic games 4 → 11 or 12). This was reported rather than
corrected, since a test result cannot change V2.1. Each of V2.1's 12
remaining one-statement groups on test has edge weight 0 with every
statement outside the setup group.

**Runs added after the freeze that measure the frozen V2 builds** (#498,
approved by the user; they change no frozen result). V2's community
level on the test set, which the V2 declaration promised beside the rule
level:

| set | games | V2 community level | V1 (V1.8) | V2.0 rule level | V2.1 rule level | community level − V1 [95%] |
|---|---|---|---|---|---|---|
| test | 15 | 0.952 | 0.940 | 0.976 | 0.948 | +0.012 [+0.005, +0.019] |

*Source: `docs/paper-a/results-v2.md`, table 5 (under "Runs added after the freeze (#498, 2026-12-05)"); CSV `tables/results-v2__05_runs-added-after-the-freeze-498-2026-12-05.csv`.*

Protocol metric 10 (ablation stability under rewrites) for V2; V2.0 and
V2.1 build identical interventions on every rewrite of every game with
reference variants, so these are both builds' numbers. Test set,
ownership (dev and delete-group: `tables/results-v2__0*.csv`):

| rewrite | changes with an ablation (original -> rewritten) | same exactness/collateral/shortfall | exact: original -> rewritten |
|---|---|---|---|
| scramble | 20 -> 20 of 20 | 20 | 13 -> 13 |
| reorder | 20 -> 20 of 20 | 20 | 13 -> 13 |
| extract | 20 -> 20 of 20 | 20 | 13 -> 13 |
| inline | 20 -> 20 of 20 | 18 | 13 -> 13 |
| duplicate | 20 -> 20 of 20 | 12 | 13 -> 8 |
| permute | 20 -> 20 of 20 | 20 | 13 -> 13 |

*Source: `docs/paper-a/results-v2.md`, table 8 (under "Runs added after the freeze (#498, 2026-12-05)"); CSV `tables/results-v2__08_runs-added-after-the-freeze-498-2026-12-05.csv`.*

### 7.6 Post-freeze variant and amendments (labelled POST-FREEZE)

**Terminal edge off (#394)**, `lgref_postfreeze_noterminal`, V1.8 with
the terminal edge weight 0. Objective metrics: no better (exact counts
equal on both sets and procedures; fewer rules with a valid ablation on
test: 13 against 17 under ownership, 15 against 17 under delete-group).
BCubed (subjective): +0.045 [0.003, 0.090] on dev, where it was chosen,
and +0.023 [0.004, 0.043] on test. Not adopted.

(Dev table: `tables/results-postfreeze__01_*.csv`.)

(Test table: `tables/results-postfreeze__06_*.csv`.)

**Fixed tables (#400), the user's decision 3 option (c).** A fixed table
(a predicate with no state dependence at any depth) counts as a rule
when a legal, goal, terminal or next statement reads it and the board
geometry does not also use it. Only Kalah changes (`ahead` and
`opposite` become rules): the definitive indicator's language
precision / recall on kalah_mini goes from 0.67 / 1.00 (frozen) to
0.55 / 1.00 (amended), and the #202 cluster verdict's from 0.36 / 0.24
to 0.09 / 0.07; every other game is unchanged. Per game (protocol
metric 11 under both references): the last `tables/fixed-tables__*.csv`.

**Setup/language verdict on the test set** (frozen reference): the
definitive indicator's recall is 1.00 on every test game; it marks as
language only the fixed tables that `kinds.yaml` lists as ambiguous,
plus Kalah's `ahead`. The #202 cluster verdict under-calls language
(recall 0.00-0.89). Per game: `tables/results-test__05_*.csv`.

### 7.7 Results that contradict the plan

Each was checked as a possible bug first, and survived:

- **Matched random groups beat V1 under ownership on test** (4/20
  exact against 0/20 in the published single draw). Re-derived by an
  independent script; it was the maximum of 30 draws; the mean is 0.87
  [0.50, 1.30]. Random wins when a group happens to hold a rule's one
  key statement and the ownership split does the rest (checkers'
  `canjump`; synth's `light` or `add(2)`). Elsewhere V1 beats random.
- **V2 ties its own null** on rule changes (Section 7.2).
- **`one_group` beats V1 on Othello's BCubed** (0.667 against 0.432,
  original sheets): the metric rewards coarse groupings on these
  references.
- **V2.0's display was rated worse than V1** by blind reviewers (4 of 15
  test games better), which led to V2.1 (Section 8).
- **Corridor**, the failure-analysis game: blocking and tempo merge
  into movement; recorded, not tuned away.
- **V2.2 does not improve on V2.1 on the test set's displayed-group
  removals** (ownership: 17 / 27 / 20; 9 / 46 / 9 with "neither
  matches"), and its no-fusing safeguard (I4) fails on 2 test games,
  kuhnpoker and leducholdem (`results-v22.md`). Reported, not changed.
- **V2.3 (C3F) fails its own strictly-better rule** on homestead's
  removal check against V2.2 (0 / 43 / 2) and was adopted by the user
  with the losses disclosed (Section 4.3).
- **The definitive language indicator marks real rules as language** on
  dev (Corridor's eight `inside` facts, the boundary rule; Breakthrough's
  two `goalrow` facts, the far-row win): fixed tables that are rules.
  Recorded; handled post-freeze by the fixed-table amendment.

### 7.8 Superseded version V2.0 and the delete-group procedure

Appendix A gives the delete-group totals and lines; Appendix B gives
V2.0's columns and lines for every metric.

### 7.9 Representation invariance (development; V2.3's question)

Consistency (Experiment 4: BCubed F1 between the grouping of a
rewritten description, read back through its provenance, and that of
the original; 5 seeds) on the 8 development games, frozen versions,
under the six old rewrites and the five new **representation
rewrites**, each verified exact: A, every transition as `after(F, ROLE,
MOVE)` with `next` bridged; B, an unused duplicated successor block;
next-h / legal-h, each `next` / `legal` body moved into a helper;
perm-does, the arguments of move-reading helpers reversed.

| version | A | B | next-h | legal-h | perm-does | old six | new five |
|---|---|---|---|---|---|---|---|
| V1 | 0.771 | 0.874 | 0.861 | 0.879 | 1.000 | 0.9509 | 0.8769 |
| V2.0 | 0.897 | 0.910 | 0.933 | 0.971 | 1.000 | 0.9777 | 0.9421 |
| V2.1 | 0.832 | 0.864 | 0.870 | 0.906 | 1.000 | 0.9493 | 0.8944 |
| V2.2 | 0.833 | 0.915 | 0.929 | 0.929 | 1.000 | 0.9640 | 0.9213 |

*Source: `docs/paper-a/results-invariance-baseline.md` (8 development games; the 7 frozen games, homestead and every old rewrite are there).*

Every version loses consistency when the same game is written
differently; homestead most (V2.2: old six 0.9419, new five 0.8654).
V2.3 against V2.2: Section 4.3. The final blind check, a second
rewording set: TO FILL AFTER THE V2.3 FREEZE.

### 7.10 Royal Chess: an inspected case study (not a Paper A game)

Royal Chess (the project's chess variant in GDL) is never a tuning
target and in no set, but it was **inspected**: V2.1's 169-statement
group on it motivated V2.2, V2.2's rounds were inspected on it (Section
4.1), and V2.3's amendment 7 followed a diagnosis on it (a general
shape; the development rewrite `guarded_successor` was added for it).
Score: approximate alignment with the inspection page's rough
categories (`categorise_669.py`). Three
descriptions: 597 statements (dbdc238); 669, the complete description
with every transition stated once as `after(F, ROLE, MOVE)` and the
repetition rule (#533); 772, with the Tiny Endgame activation (#539
branch, caaec57, not merged).

| description | method | approximate alignment | one-category groups | groups | largest | one-statement |
|---|---|---|---|---|---|---|
| 597 statements | V2.2 | 0.881 | 50 | 75 | 41 | 0 |
| 597 statements | V2.3 (C3F) | 0.879 | 50 | 74 | 41 | 0 |
| 772 statements | V2.2 | 0.767 | 30 | 49 | 127 | 0 |
| 772 statements | V2.3 (C3F) | 0.851 | 41 | 68 | 65 | 0 |

*Source: `results-v23-alias-variants.md`, "Royal Chess (inspection only, never a target)" (branch of #532); rows copied for V2.2 and c3f.*

On 669 statements: V2.2 0.746, C3F 0.816 (same source). On 597, V2.3
is slightly below V2.2. Frozen V2.2 falls from 0.881 to 0.635 under form A
(`results-invariance-baseline.md`). TO FILL AFTER THE V2.3 FREEZE: the
definitive Royal Chess run of the frozen V2.3 (on the description
current at the freeze).

### 7.11 V2.3 on the test and held-out sets

TO FILL AFTER THE V2.3 FREEZE: displayed-group removals, consistency,
BCubed and the snapshot on the 15 test games (run once) and on the
held-out games (run once, through the guard); which earlier versions
and baselines run beside V2.3 on the held-out games; the final version
tables. Nothing has been run.

## 8. Subjective reviews (labelled SUBJECTIVE)

These stand in for human readability and agreement. They are opinions
of Claude reviewer agents, the same model family as the method's
author, not factual or exact evaluations.

### 8.1 Blind review of every method's grouping (V1 and baselines)

Procedure: one fresh reviewer agent per game; the same prompt
(`lgref.bench.review.PROMPT`) for every game and method; each method's
grouping under a neutral label (`G1`, `G2`, ...) in a seeded random
order; identical groupings share a label; the reference sheet is never
shown; the key is kept out of the reviewer's reach until the review is
in. For every group a 1-5 score with a reason of at most 20 words, then
a 1-5 score for the grouping as a whole. Packets, raw replies and keys
are in `docs/paper-a/review/<game>/`.

| method | overall, dev [95% CI] | overall, test [95% CI] | group score, dev | group score, test |
|---|---|---|---|---|
| lgref | 3.57 [3.14, 3.86] | 3.00 [2.80, 3.20] | 4.15 | 3.88 |
| louvain_hard | 3.29 [3.00, 3.57] | 3.47 [3.20, 3.80] | 4.01 | 4.17 |
| leiden | 3.43 [3.14, 3.86] | 3.00 [2.80, 3.20] | 4.14 | 3.86 |
| leiden_hard | 2.71 [2.43, 3.00] | 3.53 [3.20, 3.87] | 4.02 | 4.21 |
| link_communities | 3.14 [3.00, 3.43] | 2.80 [2.40, 3.20] | 4.17 | 3.85 |
| dependency_louvain | 2.14 [2.00, 2.43] | 2.27 [2.00, 2.60] | 3.66 | 3.57 |
| components | 2.29 [1.43, 3.29] | 1.27 [1.00, 1.60] | 3.90 | 3.13 |
| name_tokens | 3.71 [3.43, 4.00] | 3.47 [3.13, 3.73] | 4.24 | 4.14 |
| singletons | 1.29 [1.00, 1.57] | 1.33 [1.13, 1.60] | 2.49 | 2.42 |
| one_group | 1.00 | 1.00 | 1.29 | 1.07 |
| random_matched | 1.00 | 1.00 | 1.11 | 1.15 |

*Source: `docs/paper-a/results-test.md`, table 6 (under "Blind Claude review (15 fresh reviewer agents, same prompt, neutral labels)"); CSV `tables/results-test__06_blind-claude-review-15-fresh-reviewer-agents-sam.csv`.*

Dev per game:

| method | tictactoe | nim | corridor | breakthrough5 | othello4 | dropthree | montyhall | overall, mean over games [95% CI] | group score, mean over games [95% CI] |
|---|---|---|---|---|---|---|---|---|---|
| lgref | 4 (4.7) | 3 (4.0) | 4 (4.3) | 4 (4.2) | 3 (3.6) | 4 (4.3) | 3 (3.9) | 3.57 [3.14, 3.86] | 4.15 [3.91, 4.39] |
| louvain_hard | 3 (4.4) | 3 (3.4) | 4 (4.1) | 3 (4.2) | 3 (4.0) | 3 (3.8) | 4 (4.1) | 3.29 [3.00, 3.57] | 4.01 [3.76, 4.21] |
| leiden | 4 (4.7) | 3 (4.0) | 3 (4.2) | 4 (4.2) | 3 (3.6) | 4 (4.3) | 3 (3.9) | 3.43 [3.14, 3.86] | 4.14 [3.90, 4.37] |
| leiden_hard | 2 (4.2) | 2 (3.0) | 3 (4.3) | 3 (4.2) | 3 (4.0) | 3 (4.2) | 3 (4.2) | 2.71 [2.43, 3.00] | 4.02 [3.66, 4.25] |
| link_communities | 3 (4.6) | 3 (4.0) | 3 (4.1) | 3 (4.2) | 3 (3.6) | 4 (4.3) | 3 (4.3) | 3.14 [3.00, 3.43] | 4.17 [3.94, 4.38] |
| dependency_louvain | 2 (3.2) | 2 (3.3) | 2 (4.3) | 3 (4.2) | 2 (2.5) | 2 (4.0) | 2 (4.0) | 2.14 [2.00, 2.43] | 3.66 [3.18, 4.08] |
| components | 4 (4.8) | 3 (3.7) | 2 (4.2) | 1 (3.7) | 1 (3.0) | 4 (4.5) | 1 (3.5) | 2.29 [1.43, 3.29] | 3.90 [3.49, 4.33] |
| name_tokens | 4 (4.6) | 4 (4.2) | 3 (4.0) | 4 (4.5) | 3 (3.9) | 4 (4.1) | 4 (4.3) | 3.71 [3.43, 4.00] | 4.24 [4.07, 4.41] |
| singletons | 1 (2.7) | 2 (2.9) | 1 (2.2) | 2 (2.6) | 1 (2.3) | 1 (2.4) | 1 (2.4) | 1.29 [1.00, 1.57] | 2.49 [2.34, 2.66] |
| one_group | 1 (2.0) | 1 (1.0) | 1 (1.0) | 1 (1.0) | 1 (1.0) | 1 (1.0) | 1 (2.0) | 1.00 [1.00, 1.00] | 1.29 [1.00, 1.71] |
| random_matched | 1 (1.0) | 1 (1.6) | 1 (1.0) | 1 (1.0) | 1 (1.1) | 1 (1.0) | 1 (1.0) | 1.00 [1.00, 1.00] | 1.11 [1.00, 1.29] |

*Source: `docs/paper-a/results-dev.md`, table 19 (under "Blind Claude review of each method's grouping"); CSV `tables/results-dev__19_blind-claude-review-of-each-method-s-grouping.csv`.*

Test per game: `tables/results-test-tables__20_*.csv`. On test, V1
(3.00) scores below Louvain without overlap (3.47) and name tokens
(3.47); on dev it was 3.57. Recurring criticisms of V1: "two end rules
merged", "setup merged with the board update", and on Othello "one huge
group swallows most of the actual rules". Two procedural departures:
the Russian cards reviewer wrote its long reply with a shell command
instead of the Write tool (it reports reading no other file); the
Cheryl's birthday reviewer made 7 tool calls where 2 were expected, and
nothing shows it read more, but this is not verified.

### 8.2 Blind per-pair ratings of V2's displayed rule level

Procedure (S3, declared): for each game, the two groupings shown as A
and B, the side drawn from a seeded hash, method names hidden, shared
groups listed once and V2's shared members listed apart; one fresh
reviewer per pair, which sees only its packet, run one at a time;
identical pairs counted apart, never as ties. Records in
`docs/paper-a/review-v2/`.

V2.0 against V1 (superseded; in the CSV, not inline):
`tables/results-v2__04_blind-per-pair-rating-v2-against-v1-kind-b.csv`,
the blind per-pair preferences per set and game (test: V2.0 better on 4
of 15 games, V1 on 11).

Reviewers' recurring reason for preferring V1: V2.0's rule level leaves
core statements ungrouped and splits rules into one-statement fragments
("leaves the core take-and-shrink-pile rule ungrouped", Nim). The likely
cause is the dev-fixed threshold t = 0.9 together with C9's token
split.

V2.1 (the retry) against V1 and V2.0 (superseded; in the CSV, not
inline): `tables/results-v21__06_the-v2-1-retry-2026-11-30.csv`, the
blind per-pair preferences per set and game (test: V2.1 better than V1
on 12 of 15 games, than V2.0 on 15 of 15). The dev ratings chose the
design, so only the test ratings are an independent check.

### 8.3 The human check (user and mentor; about 18 minutes each)

Fixed before anyone answers (`docs/paper-a/human-check/items.json`,
generated with a seed and pinned by a test; declared in `protocol.md`
Departures). About 18 minutes per person; the main weight is on LGREF's
groupings, drawn blind from V2's representative, V1 and a random control
with the representative's shapes. Formats: (a) coherence ratings 1-5,
(b) membership yes/no with foils, (c) odd-one-out with planted intruders
and one item with none, (d) blind A/B preference between two groupings of
the same rule (sides order-balanced; a pair must differ in at least
max(3, 20% of the smaller grouping) statements by partition), (e) split
yes/no, (f) optional naming; then ablation references: (g) "is this a
correct description of the game without rule X?" and (h) probes with ONE
question each (Legal / Illegal / Not sure; Game ends / Game continues /
Not sure; who wins); then (i) reference-sheet membership yes/no. Wrong
answers planted on purpose are just under a third of each membership
set. Every item has an optional comment, read only qualitatively. It can
support endorsement rates with an attention check, small-sample ratings
and preferences, and agreement between the two people on these items; it
does NOT give inter-annotator agreement on whole sheets. Human check
status: pending. Its items were drawn from V2.2's groups;
since the method is changing, they are rebuilt from the frozen V2.3
before anyone answers (`finish-plan-2026-12-08.md`, 3d). TO FILL AFTER
THE V2.3 FREEZE: the items and the answers.

**[PENDING: `docs/paper-a/results-human-check.md` is not written yet]**

## 9. Refused designs and departures (reported honestly)

**Refused or not adopted:**

- **V2.1 first design** (C11 affinity: the C5 co-assignment share, then
  the C7 edge weight): refused by its declared gate R1 on dev, 0.951
  against V2.0's 0.979 (lower on all 7 dev games). The raw
  co-assignment share depends on statement order (`reorder` 1.000 →
  0.969). Not frozen, never run on test.
- **V2.1 amendment 1** (C11 by the C7 edge weight alone): refused by R1
  on dev, 0.964 against 0.979. It also over-merged (Othello: 41 of 75
  statements in one group; 5 bridges among 45 ties). Never run on test.
- **The V2.1 retry** was then declared with a **changed bar**: V1's
  consistency (0.9564) instead of V2.0's (0.9791), because V2.0's score
  is partly earned by leaving statements ungrouped; the difference from
  V2.0 is reported as a cost. It passed every dev criterion and was
  frozen and run once on test, where every declared claim holds.
- **Experiment 3 settings**: none adopted at the freeze; the
  terminal-edge-off setting was run as a labelled post-freeze variant
  and not adopted.
- **`lgref_plus_overlap`** (#411): built only to be rated, to isolate
  overlap from fragmentation; never a candidate.
- **The C4 text** (V2.0 as first frozen at f3c4c10): replaced before any
  test run by the pre-test correction (Section 4.1).
- **V2.2's withdrawn draft freeze** (521bc85) and **round 7**
  (amendment 10, no Royal Chess gain, corridor and homestead worse):
  kept runnable, never frozen (`results-v22.md`, rounds index).
- **V2.3 candidates refused by the strictly-better rule**
  (`results-v23-alias-variants.md`): full, narrow and keyword-only
  aliases with and without the safeguard and the fluent-flow reading
  (r4-r7d), C1 and C2 (P1 or P2 alone) and C3: each loses homestead's
  removal check against V2.2 (1 / 41 / 3), and all but C3 are also
  clearly worse elsewhere (a one-statement group on nim or corridor, a
  consistency cell, or othello4's removal check 0 / 0 / 6). In amendment 10, K2 and K3 were dropped on dry-run
  evidence.

(V2.1 is superseded. What its completion step C11 did to the rule level, per development game, groups, one-statement groups, ungrouped statements, largest group, ties and bridges before and after: `tables/results-v21__02_what-c11-does-to-the-rule-level-development-set.csv`.)

**Departures from the protocol** (all dated in `protocol.md`):

- 2026-11-27 (#358), at the user's instruction, before any test result:
  four set categories became two sets (dev, test) plus an excluded
  list; drop-three and Monty Hall moved to dev because a choice was made
  on each before Paper A; the objective/subjective division and the
  blind Claude review were added; exactness, collateral and the setup
  report were added. No existing definition changed.
- 2026-11-27 (#363), at the user's instruction, before any test result:
  the full ablation-metric list replaced the stage-4 counts; successor
  atoms were added (without them Othello `no_flip`'s reference changes
  nothing and every inert intervention scores as exact); the closest
  ablation excludes inert interventions; validity rejects a start state
  that is already terminal; `verify` compares GDL-II percepts; the
  placement and language conventions; the dev sheets revised (84
  statements across 6 games became unassigned language).
- 2026-11-27 (#400), after the freeze and after test results: the
  fixed-table amendment and the remove/relax/replace taxonomy, both
  labelled post-freeze, the frozen reference kept beside the amended.
- 2026-11-27 (#402), after test results: the per-kind breakdown and the
  play-out check added; exactness ("rule changes") stays primary.
- V2's layout (#446, 2026-11-28): the declaration promised V2 as a
  column of the #410 tables plus a baseline-V1 table; the user replaced
  that layout with one table per metric and comparison lines. Every
  declared comparison is still reported.
- V2.0 moved to an appendix of superseded versions (#485, 2026-12-05,
  the user's approval). No number moved.
- The V2.1 runs `v21r_exp2_*` and `v21_rule_level_test` record
  "+uncommitted": the uncommitted edits were the table layout and a new
  test file; identification and benchmark code was the frozen commit's,
  byte for byte.
- 2026-12-05 (#491), after the V2.1 freeze: homestead joined
  development; the frozen V1, V2.0 and V2.1 results stay on the 7
  original games.
- 2026-12-08: the held-out set was added and the test set disclosed as
  seen (decision 1.2(b)); V2.3's rule became strictly better, no
  weights (decision 1.3, revised); the first blind rewording set became
  development data.
- 2026-12-14 (in progress): #559, #560, hidden-information targeted
  changes (Section 3).
- The validation pass after stages 3-4 (#363) found and fixed nine
  defects in the scoring, each with a test that fails on the old code:

| found | effect | fix |
|---|---|---|
| The atom set had no successor atoms | Othello `no_flip` changes only `next`, so its reference changed nothing and every inert intervention scored as **exact** | successor atoms added as a fourth kind |
| The closest ablation could be inert | an inert intervention (exactness \|changed(R)\|, no collateral) beat every real attempt, biasing breakage and fragility down | inert and empty interventions excluded |
| Two definitions of "exact" (agreement's differing count vs the atom-set count) | the same report could call different interventions closest | one definition, the atom set; the agreement function keeps only P/R/F1 |
| A start state that is already terminal passed validity | an unplayable game counted as valid | rejected as unplayable at the start |
| "Relaxing and exact" counted inert rows and the no-effect control | overstated repair | targeted changes only, valid and changing |
| Methods never run printed as measured zeros | looked like results | tables list only the methods in the record |
| `verify` ignored GDL-II percepts | a rewrite dropping `sees` passed | percepts compared |
| Successor states were not un-renamed under `scramble`, and joint moves stayed in scrambled role order | metric 10 first showed 0 of 10 rules stable under scramble, against an identical grouping | both mapped back; scramble is now 10 of 10 |
| A weak test (`n/a` anywhere in a table) | would pass on a wrong cell | now checks the cell |

*Source: `docs/paper-a/results-dev.md`, table 12 (under "Validation pass (#363)"); CSV `tables/results-dev__12_validation-pass-363.csv`.*

## 10. Limitations and threats to validity

- **Circularity.** Claude wrote the method, the pilot and fresh test
  games, the reference sheets, the variants and probes, and the
  language reference. The variants are executable specifications chosen
  from each game's stated mechanism before any grouping of the game was
  seen, but their author knows how the method groups statements.
- **No human annotation.** The annotation packets
  (`docs/paper-a/annotation/`) are blank. Inter-annotator agreement is
  reported only when real human sheets exist (the user's and a second
  annotator's); none do. BCubed is against provisional, author-written
  sheets and is subjective.
- **Reviewers are Claude agents** of the same model family as the
  method's author; one reviewer per game or per pair.
- **Few games.** On the 7 frozen dev games, 5 carry targeted rules (12
  rules), and homestead adds 4; 10 test games carry 20 (hidden-
  information games being added, Section 3; a change to what a player
  sees alone is invisible to the behaviour comparison). Grouping metrics
  use 8 dev and 15 test games; 6 held-out (6 more in progress).
  Intervals are over games and are wide.
- **Rules span few statements** on both sets, so V2's upper levels (C2
  merges) are untested on rules that span many statements.
- **Attempts.** More groups mean more tries. Attempts are reported beside
  every count; the matched-size null carries the same advantage; a
  budget-matched comparison exists only for V2 (V2 top-k), not for the
  baselines.
- **Successor atoms are representation-dependent**: they can overstate a
  difference; the per-kind breakdown and play-outs are reported beside
  exactness.
- **State sets are sampled** for larger games (200 random games plus 50
  per variant), so an ablation's difference outside S is unseen.
- **Removal cannot express replacements.** Four dev rules need a
  statement replaced; no grouping-based ablation reaches them.
- **Test set seen.** The author of V2 had seen the published V0, V1 and
  baseline test tables; every V2.x result on the test set was known
  before V2.3's development, so only the held-out games are unseen.
- **Royal Chess was inspected** during design (Section 7.10); it is
  not unseen evidence.
- **The rewrites and V2.3 have one author**; the second blind set is
  still to come.
- **The removal check can penalise agreement with the sheet**: for fish
  and loan the blind references remove only `legal` statements, so a
  group pays for persistence statements the sheet puts in that rule.
- **The V2.1 bar was changed** after two refusals (recorded).
- **Removing a whole displayed group mostly leaves an invalid game**
  (Section 7.0), so the primary measure often rests on few groups per
  game.
- **Before the displayed-group removal measure,** the displayed grouping
  was judged only by stability (M11) and by references Claude made (M12,
  blind ratings).

## 11. Reproducibility

**Environment.** Python with the project's `.venv`;
`igraph==0.11.8` and `texttable==1.7.3` pinned in `requirements.txt`.
Runs are deterministic across processes (groupings are tested under
different `PYTHONHASHSEED` values; interventions are seeded).

**Commands** (development; replace `dev` by `test` for the test set):

```bash
python -m lgref.bench.experiments interventions --split dev --workers 3 --out docs/paper-a/runs/exp1_dev.json
python -m lgref.bench.experiments groupings   --split dev --seeds 30 --out docs/paper-a/runs/exp2_dev.json
python -m lgref.bench.experiments sensitivity --split dev --seeds 30 --out docs/paper-a/runs/exp3_dev.json
python -m lgref.bench.experiments invariance  --split dev --seeds 5  --out docs/paper-a/runs/exp4_dev.json
python -m lgref.bench.experiments rewrite_ablations --split dev --workers 3 --out docs/paper-a/runs/exp10_dev.json
python -m lgref.bench.experiments interventions --split test --methods random_matched --draws 30 --workers 2 --out docs/paper-a/runs/draws_exp1_test.json
python -m lgref.bench.experiments traces --split test --from docs/paper-a/runs/exp1_test.json --out docs/paper-a/runs/traces_test.json
python -m lgref.bench.experiments interventions --split test --methods lgref_v2 --dedupe --workers 2 --out docs/paper-a/runs/v2_exp1_test.json
python -m lgref.bench.experiments invariance --split test --methods lgref_v21_ra,random_matched_v21_ra --seeds 5 --out docs/paper-a/runs/v21r_exp4_test.json
python -m lgref.bench.experiments groupings --split test --methods lgref_v21_ra,random_matched_v21_ra --seeds 30 --out docs/paper-a/runs/v21r_exp2_test.json
python -m lgref.bench.report interventions docs/paper-a/runs/exp1_test.json
python -m lgref.bench.review --table <games>          # review tables
python -m lgref.bench.setup <games>                   # setup/language report
python -m lgref.bench.version_tables > docs/paper-a/grouping-version-tables.md
python exports/paper-a/build.py                       # this package
```

**Game checks.** `python -m lgref.bench.wellformed othello4 --exhaustive
--limit 200000`, `... breakthrough5 --games 3000`, `... kalah_mini
--exhaustive` (and so on), `python -m pytest -q
lgref/tests/test_paper_a_benchmark.py lgref/tests/test_paper_a_test_games.py`.

**Run files** (`docs/paper-a/runs/`; each records the command and the
commit it ran at): `exp1_*` (Experiments 1 and 5: interventions,
probes, agreement, ablation metrics), `exp2_*` (groupings and BCubed),
`exp3_dev` (sensitivity), `exp4_*` (consistency), `exp10_*` (ablation
stability under rewrites), `draws_exp1_*` and `traces_draws_*` (V0 over
30 draws), `traces_*` (play-outs), `pf_*` (post-freeze variant),
`po_*` (`lgref_plus_overlap`, dev), `v2_*` (V2.0), `v2_fix_threshold_dev`
(C5), `v21_*`, `v21a1_*`, `v21r_*` (V2.1 designs; `v21r` is the frozen
retry), `v21_rule_level_*` (display snapshots). Every random game a
measurement played is saved, gzipped, under `results/game-records/`
in the checkout (local, not in git).

**Recorded commits.** Runs at `d244ba4`, `f8dd1f9`, `0d812b1`,
`0ed85de`, `62ac529`, `048268c`, `3327171` (V2.1 dev), `6ae7847`,
`b220a34`, `17fea4b` and `618cd69` are on `main`. Some runs record a
commit that is **not on `main`**, because its branch was merged by a
merge that rewrote it (the problem of issue #195):

- `22a83aa` (`exp4_dev`, `exp4_test`, `exp10_dev`, `exp10_test`) and
  `7e08c2c` (`po_exp1_dev`, `po_exp4_dev`) no longer exist. All six runs
  were **re-run on `main` (5824a28) and are identical row for row**
  (timing, the last digit of the scatter entropy and how an invalid state
  prints excepted; `docs/paper-a/runs/reproduced-2026-12-05.json`).
- `6a659b9`, `b3f7f95`, `4935333`, `d452253`, `594e0a1` and `bc99428`
  (the `pf_*`, `traces_*`, `draws_*` and `v2_fix_threshold_dev` runs) are
  kept by tags pushed to GitHub: `paper-a-run-<sha>`.

## Appendix A. The delete-group procedure (version-table totals)

**Development set:**

| method | M1 | M2 | M3 | M4 | M5 | M6 | M7 | M8 | M9 | M10 |
|---|---|---|---|---|---|---|---|---|---|---|
| V0 (V0.0) | 0.27 [0.10, 0.43]/12 | 2.77 [2.27, 3.33]/12 | 2.43 [2.00, 2.87]/12 | 1.63 [1.23, 2.03]/12 | 0.30 [0.13, 0.47]/12 | 8.57 [8.03, 9.10]/9.1 | 0.92 [0.82, 1.02] (9.1) | 8.60 [8.07, 9.13]/9.1 | 0.10 [0.00, 0.23]/12 | 0.195 |
| V1 (V1.8) | 1/12 | 4/12 | 2/12 | 1/12 | 1/12 | 6/7 | 0.43 (7) | 6/7 | 1/12 | 0.198 |
| V2 (V2.2) | 7/12 | 9/12 | 10/12 | 9/12 | 8/12 | 4/12 | 0.00 (12) | 5/12 | 7/12 | 0.546 |
| V2 top-k | 1/12 | 7/12 | 5/12 | 1/12 | 2/12 | 10/12 | 0.25 (12) | 11/12 | 1/12 | 0.875 |
| V0 (V2 shapes) | 7.00 [7.00, 7.00]/12 | 9.00 [9.00, 9.00]/12 | 10.00 [10.00, 10.00]/12 | 9.00 [9.00, 9.00]/12 | 8.00 [8.00, 8.00]/12 | 4.00 [4.00, 4.00]/12.0 | 0.00 [0.00, 0.00] (12.0) | 5.00 [5.00, 5.00]/12.0 | 7.00 [7.00, 7.00]/12 | 0.527 |
| V0 (V2.2 shapes) | same as V0 (V2 shapes) | same as V0 (V2 shapes) | same as V0 (V2 shapes) | same as V0 (V2 shapes) | same as V0 (V2 shapes) | same as V0 (V2 shapes) | same as V0 (V2 shapes) | same as V0 (V2 shapes) | same as V0 (V2 shapes) | same as V0 (V2 shapes) |
| lgref_postfreeze_noterminal † | 1/12 | 4/12 | 2/12 | 1/12 | 1/12 | 6/7 | 0.43 (7) | 6/7 | 1/12 | 0.196 |
| singletons | 7/12 | 9/12 | 10/12 | 9/12 | 8/12 | 4/12 | 0.00 (12) | 5/12 | 7/12 | 0.640 |
| name_tokens | 7/12 | 9/12 | 10/12 | 7/12 | 8/12 | 4/12 | 0.00 (12) | 5/12 | 7/12 | 0.456 |
| link_communities | 7/12 | 8/12 | 8/12 | 7/12 | 7/12 | 5/12 | 0.17 (12) | 5/12 | 7/12 | 0.344 |
| louvain_hard | 2/12 | 5/12 | 4/12 | 2/12 | 2/12 | 7/9 | 0.44 (9) | 7/9 | 2/12 | 0.255 |
| leiden | 1/12 | 4/12 | 2/12 | 1/12 | 1/12 | 6/7 | 0.43 (7) | 6/7 | 1/12 | 0.192 |
| leiden_hard | 1/12 | 4/12 | 2/12 | 1/12 | 1/12 | 6/7 | 0.43 (7) | 6/7 | 1/12 | 0.223 |
| dependency_louvain | 0/12 | 3/12 | 1/12 | 0/12 | 1/12 | 7/7 | 0.86 (7) | 5/7 | 0/12 | 0.430 |
| components | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 2/2 | 0.00 (2) | 2/2 | 0/12 | 0.050 |
| one_group | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 0/0 | n/a (0) | 0/0 | 0/12 | 0.000 |

Columns: M1 = Rule changes (exactness), primary; M2 = Rule changes in legal moves; M3 = Rule changes in endings; M4 = Rule changes in payoffs; M5 = Rule changes in successors (representation-dependent); M6 = Breakage (collateral > 0); M7 = Fragility (other rules broken); M8 = Shortfall (atoms of the rule not removed); M9 = Play-out differences; M10 = Valid intervention rate.

*Source: `docs/paper-a/grouping-version-tables.md`, the "dev total" rows of every main delete_group table; per-game rows in `tables/vt_main_delete_group_m*.csv`.*

**Test set:**

| method | M1 | M2 | M3 | M4 | M5 | M6 | M7 | M8 | M9 | M10 |
|---|---|---|---|---|---|---|---|---|---|---|
| V0 (V0.0) | 0.13 [0.00, 0.30]/20 | 3.30 [2.63, 3.97]/20 | 8.47 [7.33, 9.57]/20 | 5.20 [4.33, 6.13]/20 | 0.47 [0.23, 0.77]/20 | 12.93 [12.03, 13.83]/13.9 | 0.81 [0.74, 0.88] (13.9) | 13.03 [12.17, 13.93]/13.9 | 0.17 [0.03, 0.33]/20 | 0.130 |
| V1 (V1.8) | 2/20 | 12/20 | 15/20 | 14/20 | 2/20 | 15/17 | 0.65 (17) | 10/17 | 6/20 | 0.238 |
| V2 (V2.2) | 15/20 | 20/20 | 20/20 | 18/20 | 17/20 | 3/20 | 0.00 (20) | 5/20 | 14/20 | 0.557 |
| V2 top-k | 2/20 | 10/20 | 18/20 | 15/20 | 4/20 | 10/20 | 0.15 (20) | 18/20 | 2/20 | 1.000 |
| V0 (V2 shapes) | 13.03 [13.00, 13.10]/20 | 19.00 [18.90, 19.10]/20 | 19.97 [19.90, 20.00]/20 | 17.87 [17.73, 17.97]/20 | 15.03 [15.00, 15.10]/20 | 3.03 [3.00, 3.10]/20.0 | 0.00 [0.00, 0.00] (20.0) | 6.97 [6.90, 7.00]/20.0 | 13.00 [13.00, 13.00]/20 | 0.495 |
| V0 (V2.2 shapes) | same as V0 (V2 shapes) | same as V0 (V2 shapes) | same as V0 (V2 shapes) | same as V0 (V2 shapes) | same as V0 (V2 shapes) | same as V0 (V2 shapes) | same as V0 (V2 shapes) | same as V0 (V2 shapes) | same as V0 (V2 shapes) | same as V0 (V2 shapes) |
| lgref_postfreeze_noterminal † | 2/20 | 9/20 | 11/20 | 10/20 | 2/20 | 13/15 | 0.67 (15) | 9/15 | 4/20 | 0.235 |
| singletons | 13/20 | 19/20 | 20/20 | 18/20 | 15/20 | 3/20 | 0.00 (20) | 7/20 | 13/20 | 0.635 |
| name_tokens | 7/20 | 12/20 | 19/20 | 9/20 | 9/20 | 11/20 | 0.05 (20) | 12/20 | 6/20 | 0.443 |
| link_communities | 7/20 | 14/20 | 18/20 | 16/20 | 7/20 | 13/20 | 0.45 (20) | 9/20 | 7/20 | 0.336 |
| louvain_hard | 3/20 | 15/20 | 17/20 | 16/20 | 3/20 | 16/19 | 0.68 (19) | 10/19 | 8/20 | 0.288 |
| leiden | 3/20 | 13/20 | 16/20 | 15/20 | 3/20 | 14/17 | 0.65 (17) | 10/17 | 7/20 | 0.238 |
| leiden_hard | 6/20 | 16/20 | 18/20 | 17/20 | 6/20 | 13/19 | 0.53 (19) | 9/19 | 9/20 | 0.320 |
| dependency_louvain | 0/20 | 8/20 | 12/20 | 7/20 | 2/20 | 12/14 | 0.79 (14) | 12/14 | 0/20 | 0.302 |
| components | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0/0 | n/a (0) | 0/0 | 0/20 | 0.000 |
| one_group | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 0/0 | n/a (0) | 0/0 | 0/20 | 0.000 |

Columns: M1 = Rule changes (exactness), primary; M2 = Rule changes in legal moves; M3 = Rule changes in endings; M4 = Rule changes in payoffs; M5 = Rule changes in successors (representation-dependent); M6 = Breakage (collateral > 0); M7 = Fragility (other rules broken); M8 = Shortfall (atoms of the rule not removed); M9 = Play-out differences; M10 = Valid intervention rate.

*Source: `docs/paper-a/grouping-version-tables.md`, the "test total" rows of every main delete_group table; per-game rows in `tables/vt_main_delete_group_m*.csv`.*

| metric | set | comparison | value |
|---|---|---|---|
| M1 | dev | V2 − V1 | 11 / 1 / 0 |
| M1 | dev | V2 − V0 (V2 shapes) | 0.0 / 12.0 / 0.0 |
| M1 | test | V2 − V1 | 16 / 4 / 0 |
| M1 | test | V2 − V0 (V2 shapes) | 3.9 / 16.0 / 0.1 |
| M2 | dev | V2 − V1 | 5 / 5 / 2 |
| M2 | dev | V2 − V0 (V2 shapes) | 0.0 / 12.0 / 0.0 |
| M2 | test | V2 − V1 | 8 / 12 / 0 |
| M2 | test | V2 − V0 (V2 shapes) | 1.0 / 19.0 / 0.0 |
| M3 | dev | V2 − V1 | 8 / 4 / 0 |
| M3 | dev | V2 − V0 (V2 shapes) | 0.0 / 12.0 / 0.0 |
| M3 | test | V2 − V1 | 5 / 15 / 0 |
| M3 | test | V2 − V0 (V2 shapes) | 0.0 / 20.0 / 0.0 |
| M4 | dev | V2 − V1 | 11 / 1 / 0 |
| M4 | dev | V2 − V0 (V2 shapes) | 0.0 / 12.0 / 0.0 |
| M4 | test | V2 − V1 | 6 / 14 / 0 |
| M4 | test | V2 − V0 (V2 shapes) | 2.1 / 17.9 / 0.0 |
| M5 | dev | V2 − V1 | 9 / 3 / 0 |
| M5 | dev | V2 − V0 (V2 shapes) | 0.0 / 12.0 / 0.0 |
| M5 | test | V2 − V1 | 16 / 4 / 0 |
| M5 | test | V2 − V0 (V2 shapes) | 2.0 / 17.9 / 0.1 |
| M6 | dev | V2 − V1 | 7 / 5 / 0 |
| M6 | dev | V2 − V0 (V2 shapes) | 0.0 / 12.0 / 0.0 |
| M6 | test | V2 − V1 | 15 / 5 / 0 |
| M6 | test | V2 − V0 (V2 shapes) | 0.0 / 20.0 / 0.0 |
| M7 | dev | V2 − V1 | 8 / 4 / 0 |
| M7 | dev | V2 − V0 (V2 shapes) | 0.0 / 12.0 / 0.0 |
| M7 | test | V2 − V1 | 13 / 7 / 0 |
| M7 | test | V2 − V0 (V2 shapes) | 0.0 / 20.0 / 0.0 |
| M8 | dev | V2 − V1 | 7 / 4 / 1 |
| M8 | dev | V2 − V0 (V2 shapes) | 0.0 / 12.0 / 0.0 |
| M8 | test | V2 − V1 | 10 / 7 / 3 |
| M8 | test | V2 − V0 (V2 shapes) | 3.9 / 16.0 / 0.1 |
| M9 | dev | V2 − V1 | 9 / 1 / 2 |
| M9 | dev | V2 − V0 (V2 shapes) | 0.0 / 12.0 / 0.0 |
| M9 | test | V2 − V1 | 12 / 8 / 0 |
| M9 | test | V2 − V0 (V2 shapes) | 2.1 / 17.9 / 0.0 |
| M10 | dev | V2 − V1 | +0.348 [+0.159, +0.537] |
| M10 | dev | V2 − V0 (V2 shapes) | +0.019 [-0.006, +0.057] |
| M10 | test | V2 − V1 | +0.319 [+0.265, +0.377] |
| M10 | test | V2 − V0 (V2 shapes) | +0.062 [+0.044, +0.080] |
| M10 | V2.0 |  | V2's first frozen build (`lgref-v2-freeze.md`), superseded by V2.1 (the user's decision, 2026-12-01, #456). |
| M10 | V2.1 |  | its 169-statement catch-all group on Royal Chess). |

Values: for M1-M9, wins / ties / losses of the first column against the second over the targeted rules (a win is a smaller per-rule value; against a drawn null, the mean over its 30 draws); for M10-M12, the mean over games of the per-game difference, with a 95% bootstrap interval over games in brackets.

*Source: `docs/paper-a/grouping-version-tables.md`, the lines under each main delete_group table; also `tables/vt_comparison_lines.csv`.*

## Appendix B. Superseded versions: V2.0 and V2.1

V2.0 is V2's first frozen build, superseded by V2.1 (the user's
decision, 2026-12-01); V2.1 was superseded by V2.2 (the user's
decision, 2026-12-07). V2.0, V2.1 and V2.2 have the same candidates and
interventions, so their M1-M10 are equal by construction (checked on
every game); they differ on M11-M12, the displayed rule level.

**Ownership, development set:**

| method | M1 | M2 | M3 | M4 | M5 | M6 | M7 | M8 | M9 | M10 | M11 | M12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V1 (V1.8) | 1/12 | 1/12 | 3/12 | 2/12 | 1/12 | 9/10 | 0.40 (10) | 9/10 | 1/12 | 0.225 | 0.956 | 0.702 |
| V2 (V2.2) | 8/12 | 10/12 | 10/12 | 9/12 | 9/12 | 3/12 | 0.00 (12) | 4/12 | 8/12 | 0.565 | 0.967 | 0.696 |
| V2.0 | 8/12 | 10/12 | 10/12 | 9/12 | 9/12 | 3/12 | 0.00 (12) | 4/12 | 8/12 | 0.565 | 0.979 | 0.562 |
| V2.1 | 8/12 | 10/12 | 10/12 | 9/12 | 9/12 | 3/12 | 0.00 (12) | 4/12 | 8/12 | 0.565 | 0.960 | 0.680 |

Columns: M1 = Rule changes (exactness), primary; M2 = Rule changes in legal moves; M3 = Rule changes in endings; M4 = Rule changes in payoffs; M5 = Rule changes in successors (representation-dependent); M6 = Breakage (collateral > 0); M7 = Fragility (other rules broken); M8 = Shortfall (atoms of the rule not removed); M9 = Play-out differences; M10 = Valid intervention rate; M11 = Consistency across equivalent encodings; M12 = BCubed F1 against the provisional reference sheets (SUBJECTIVE, kind a).

*Source: `docs/paper-a/grouping-version-tables.md`, the "dev total" rows of every superseded ownership table; per-game rows in `tables/vt_superseded_ownership_m*.csv`.*

**Ownership, test set:**

| method | M1 | M2 | M3 | M4 | M5 | M6 | M7 | M8 | M9 | M10 | M11 | M12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V1 (V1.8) | 0/20 | 10/20 | 15/20 | 12/20 | 0/20 | 17/17 | 0.59 (17) | 12/17 | 5/20 | 0.148 | 0.940 | 0.609 |
| V2 (V2.2) | 13/20 | 19/20 | 20/20 | 18/20 | 15/20 | 3/20 | 0.00 (20) | 7/20 | 13/20 | 0.583 | 0.961 | 0.627 |
| V2.0 | 13/20 | 19/20 | 20/20 | 18/20 | 15/20 | 3/20 | 0.00 (20) | 7/20 | 13/20 | 0.583 | 0.976 | 0.471 |
| V2.1 | 13/20 | 19/20 | 20/20 | 18/20 | 15/20 | 3/20 | 0.00 (20) | 7/20 | 13/20 | 0.583 | 0.948 | 0.574 |

Columns: M1 = Rule changes (exactness), primary; M2 = Rule changes in legal moves; M3 = Rule changes in endings; M4 = Rule changes in payoffs; M5 = Rule changes in successors (representation-dependent); M6 = Breakage (collateral > 0); M7 = Fragility (other rules broken); M8 = Shortfall (atoms of the rule not removed); M9 = Play-out differences; M10 = Valid intervention rate; M11 = Consistency across equivalent encodings; M12 = BCubed F1 against the provisional reference sheets (SUBJECTIVE, kind a).

*Source: `docs/paper-a/grouping-version-tables.md`, the "test total" rows of every superseded ownership table; per-game rows in `tables/vt_superseded_ownership_m*.csv`.*

(The superseded builds' comparison lines under ownership, every metric and set: `tables/vt_comparison_lines.csv`, part `superseded`, procedure `ownership`.)

**Delete-group** (development and test sets):

(Per-game and total cells: `tables/vt_superseded_delete_group_m*.csv`.)

(The superseded builds' comparison lines under delete-group: `tables/vt_comparison_lines.csv`, part `superseded`, procedure `delete_group`.)

## Appendix C. Index of the CSV tables

Every Markdown table of the Paper A results documents is exported as one
CSV in `tables/`, named `<document>__<NN>_<heading>.csv` (NN = the
table's position in the document):

- `docs/paper-a/protocol.md`: 10 tables, `tables/protocol__01_who-wrote-what.csv` to `tables/protocol__10_the-experiments.csv`
- `docs/paper-a/methods.md`: 3 tables, `tables/methods__01_paper-a-the-grouping-methods-compared.csv` to `tables/methods__03_the-groups-each-method-proposes-on-the-dev-games.csv`
- `docs/paper-a/freeze.md`: 1 tables, `tables/freeze__01_what-is-frozen.csv` to `tables/freeze__01_what-is-frozen.csv`
- `docs/paper-a/results-dev.md`: 26 tables, `tables/results-dev__01_procedure-ownership-delete-what-a-group-owns-rel.csv` to `tables/results-dev__26_experiment-3-sensitivity-of-lgref-development-se.csv`
- `docs/paper-a/results-test.md`: 7 tables, `tables/results-test__01_primary-1-ablation-metrics-development-against-t.csv` to `tables/results-test__07_bcubed-f1-against-the-provisional-test-sheets.csv`
- `docs/paper-a/results-test-tables.md`: 20 tables, `tables/results-test-tables__01_procedure-ownership.csv` to `tables/results-test-tables__20_blind-review-per-game-subjective.csv`
- `docs/paper-a/results-logic.md`: 9 tables, `tables/results-logic__01_how-moves-and-fluents-are-mapped.csv` to `tables/results-logic__09_test-set-procedure-delete-group.csv`
- `docs/paper-a/results-postfreeze.md`: 10 tables, `tables/results-postfreeze__01_development-set.csv` to `tables/results-postfreeze__10_test-set.csv`
- `docs/paper-a/results-random-draws.md`: 1 tables, `tables/results-random-draws__01_thirty-draws.csv` to `tables/results-random-draws__01_thirty-draws.csv`
- `docs/paper-a/fixed-tables.md`: 29 tables, `tables/fixed-tables__01_nim.csv` to `tables/fixed-tables__29_effect-on-metric-11-setup-language-classificatio.csv`
- `docs/paper-a/lgref-v2-proposal.md`: 8 tables, `tables/lgref-v2-proposal__01_development-set-evidence.csv` to `tables/lgref-v2-proposal__08_evidence-deliberately-not-used.csv`
- `docs/paper-a/lgref-v2-declaration.md`: 1 tables, `tables/lgref-v2-declaration__01_open-settings-and-how-each-is-fixed-development.csv` to `tables/lgref-v2-declaration__01_open-settings-and-how-each-is-fixed-development.csv`
- `docs/paper-a/lgref-v2-freeze.md`: 3 tables, `tables/lgref-v2-freeze__01_what-is-frozen.csv` to `tables/lgref-v2-freeze__03_how-the-open-settings-were-fixed-development-gam.csv`
- `docs/paper-a/results-v2.md`: 9 tables, `tables/results-v2__01_the-declared-comparison.csv` to `tables/results-v2__09_runs-added-after-the-freeze-498-2026-12-05.csv`
- `docs/paper-a/lgref-v21-declaration.md`: 4 tables, `tables/lgref-v21-declaration__01_the-defect-as-a-measurement.csv` to `tables/lgref-v21-declaration__04_the-dev-evidence-that-chose-the-design.csv`
- `docs/paper-a/lgref-v21-freeze.md`: 2 tables, `tables/lgref-v21-freeze__01_what-v2-1-is.csv` to `tables/lgref-v21-freeze__02_the-development-check-it-passed.csv`
- `docs/paper-a/results-v21.md`: 7 tables, `tables/results-v21__01_paper-a-lgref-v2-1-beside-v2-0-453.csv` to `tables/results-v21__07_the-frozen-v2-1-on-the-test-set-run-once.csv`
- `docs/paper-a/results-v22.md`: 36 tables, `tables/results-v22__01_every-round-of-v2-2-all-kept-and-runnable.csv` to `tables/results-v22__36_1-displayed-group-removals-15-test-games.csv`
- `docs/paper-a/reference-coverage.md`: 2 tables, `tables/reference-coverage__01_per-game.csv` to `tables/reference-coverage__02_per-game.csv`
- `docs/lgref-versions.md`: 7 tables, `tables/lgref-versions__01_baselines-are-not-versions.csv` to `tables/lgref-versions__07_v2-a-hierarchy-of-candidate-groups-423.csv`
- `docs/paper-a/results-displayed-removals.md`: 3 tables, `tables/results-displayed-removals__01_validity-of-the-displayed-group-removals.csv` to `tables/results-displayed-removals__03_sensitivity-to-the-control-draw-7-frozen-develop.csv`
- `docs/paper-a/grouping-version-tables.md`: one CSV per metric table, `tables/vt_<part>_<procedure>_m<NN>_<metric>.csv` (44 files), and `tables/vt_comparison_lines.csv`

## Appendix D. Glossary

- **Ablation / intervention**: the game description with one group
  switched off (ownership split or whole-group deletion).
- **Atom**: one fact of a description's behaviour over S: a legal move,
  an ending, a payoff, or a successor.
- **Bridge**: a C11 tie whose tied units include two or more groups of
  two or more statements, so the tie fuses them.
- **Candidate** (V2): a group V2 tries as an intervention (a statement,
  a hierarchy merge, a community, a name-token group).
- **Closest ablation**: a method's valid, changing intervention with the
  fewest rule changes for a given rule.
- **Collateral**: atoms the ablation changes that the reference ablation
  does not. **Shortfall**: the reverse.
- **Consensus community** (V2, C5): statements co-assigned in at least
  90% of 16 seeded, reordered runs of V1's pipeline.
- **Development / test set**: the games a method may be tuned on / the
  games scored only after the freeze, never used for a choice.
- **Exact**: zero rule changes against the reference ablation.
- **Fragility**: other rules an ablation damages.
- **Freeze**: the recorded commit and configuration after which the
  method does not change for Paper A.
- **GDL**: Game Description Language; infix HRF is the dialect used.
- **Identified game rule**: a group of statements proposed as one rule.
- **Language**: geometry and arithmetic statements, not rules.
- **Null**: a random grouping with the method's exact shapes (V0).
- **Ownership split**: delete what a group owns, relax the guards it
  defines, keep what other rules need.
- **Probe**: an executable check (state, optional joint move, expected
  legal moves, ending, payoff or facts) attached to a reference change.
- **Reference ablation / variant**: the prespecified text edit that
  switches one rule off.
- **Rule changes**: exactness, |atoms(A) Δ atoms(R)|; the primary metric.
- **Rule level** (V2): the grouping V2 displays as the game's rules.
- **Statement**: one computer-readable GDL rule or fact.
- **V0, V1, V2**: LGREF's identification versions (random null; static
  statement graph; hierarchy of candidates). V2's representative is
  V2.2; V2.0 and V2.1 are superseded; V2.3 is adopted,
  not frozen.
- **Held-out set**: games no grouping method may run on before the V2.3
  freeze, refused in code by a shape fingerprint.
- **Representation rewrite**: a behaviour-preserving rewrite that moves
  the GDL keywords (`next`, `legal`, `does`) away from the statements
  they describe (Section 7.9).
- **Strictly better**: at least as good on every measure, within seed
  noise, and clearly better on one; no weights, no priority order.

## Appendix E. History: the earlier headline (superseded)

Written when V2.0 represented V2 and the benchmark had 22 games; the
headline until #561. The numbers still hold for what they describe
(V2.0's pool, V2.1's display), but the primary measure is now the
removal of displayed groups (Section 7.0).

1. **A benchmark with a development/test split by family**: 22 GDL
   games (7 development, 15 test, 9 of the test games written after the
   method was frozen), each with a provisional reference grouping, and,
   for the 15 perfect-information games with targeted rules, 32
   prespecified rule changes (12 development, 20 test) written as exact
   text edits with executable probes, plus 2 no-effect controls.
2. **Objective, behaviour-based metrics for a rule grouping.** A
   grouping is judged by the ablations it yields: the closest ablation
   of each rule is compared atom by atom (legal moves, endings, payoffs,
   successors) with a reference ablation over a fixed state set. The
   primary count is **rule changes** (exactness): 0 means the ablation
   removes exactly that rule.
3. **A controlled comparison** of LGREF's static-structure method (V1)
   with nine baseline groupings and a size-matched random null (V0),
   development then test, under two intervention procedures.
4. **LGREF V2**, a hierarchy of candidate groups declared and frozen
   before its test run. On the test set its closest ablation is exact
   for **13 of 20** targeted rules (V1: **0 of 20**), and it is closer
   to the reference than V1 on **all 20** test rules under the primary
   procedure, including when restricted to V1's number of attempts.
5. **Two honest negative findings**, reported as results:
   - V2's advantage over V1 is matched by its own null (V0 re-drawn to
     V2's shapes: 13.03 exact rules of 20, mean over 30 draws). The gain
     comes from the **shapes** of V2's candidates, chiefly single
     statements, not from which statements its larger candidates put
     together.
   - V1's groupings (static structure, modularity) almost never give a
     clean ablation of a rule (0 of 20 exact on test under ownership),
     and the finest baselines (one statement per group, name tokens)
     do better on rule changes.
6. **A display level (V2.1)** that blind reviewers preferred to V1 on
   12 of 15 test games and to V2.0 on 15 of 15 (subjective, Claude
   reviewers), at a measured cost in consistency against V2.0.
