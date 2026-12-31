# Paper A protocol: recovering game mechanics from GDL descriptions

Recorded on 2026-11-26 for issue #347, **before any Paper A result
existed**. Later stages may add to it, but they may not change what it
says about the split, the scoring, or the freeze. Any departure is
recorded under "Departures" at the end, with its date and reason.

The paper asks five questions about automatic rule identification from
a GDL description:

1. **Rule units.** Do the groups a method finds match the rules a reader
   would name?
2. **Shared dependencies.** Are statements that serve several rules
   recognised as shared, rather than awarded to one rule?
3. **Overlapping membership.** Is overlap scored correctly, rather than
   hidden by a metric made for hard partitions?
4. **Representation invariance.** Does the grouping survive rewrites that
   keep the game the same?
5. **Intervention validity.** When a group is switched off, is the result
   a valid game, and does it change what the targeted rule governs and
   nothing else?

## Who wrote what

The person who wrote the method also wrote the references. This is a
circularity, and the user must review it.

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
| held-out games of the second batch, their simulators, reference sheets, kinds, fixed-table verdicts and full-coverage removals (#560, 2026-12-14) | written by the games' author (Claude), blind to every grouping and every result (not a second, fresh agent as for #534) | **provisional**; 44 rules: 39 coverage variants, 5 not covered; see `docs/paper-a/reference-coverage.md` |
| full-coverage reference variants and probes (`lgref/bench/variants_full/*.yaml`, #505) | a fresh Claude agent, blind to every grouping and result, from the plain words and the GDL only (2026-12-05) | one reference removal per rule of every dev and test sheet; see `docs/paper-a/reference-coverage.md` |
| reference sheets, kinds, fixed-table verdicts, targeted and full-coverage removals of the three relatives of dev games (#559) | Claude, blind to every grouping and result, from the plain words and the GDL only (2026-12-14) | **provisional**, like every sheet; mirrors the family's other dev game; 17 rules: 14 coverage variants, 3 not covered |

- **Reference groupings.** The controls' sheets are converted mechanically
  from `lgref/identify/testgames/ground_truth.py`. An earlier Claude
  session wrote those labels, and scores against them are already
  published. The pilots' sheets were written by hand for #347 before any
  grouping method was run on the pilots. All of them are provisional.
  Inter-annotator agreement is reported **only** once real human sheets
  exist: the user's, and a second annotator's. The packet asks each
  annotator to work independently, to choose their own rule names
  (BCubed compares groupings, not names), and not to open the `.gdl`
  files, whose comments group the statements.
- **Variants and probes.** They are kept in files separate from the
  method, and nothing under `lgref/identify/` reads them. The risk is
  that their author knows how the method groups statements, and could
  choose changes it handles well without meaning to. The mitigation is
  that the changes for the pilots were chosen from the plan's own
  description of each pilot ("disable diagonal captures", outflanking,
  passing) before any method was run on the pilots. The user should still
  review them.

## The benchmark: development, test and held-out sets

There were **two** sets, development and test, until 2026-12-08, when
the user added a third, **held-out** set of six new games as a clean
final test (see "The held-out games" and "Departures"). Every game is in
one of them, or is excluded with a reason (none is since 2026-12-14,
#559). Held-out results are never pooled with test results. The sets are recorded in
`lgref/bench/catalog.py` and pinned by
`lgref/tests/test_paper_a_benchmark.py`. A game's set never changes once
it is written, and every results table names its set. The one
exception, at the user's instruction, is #559 (2026-12-14): the three
excluded relatives of dev games joined development (see "Departures"). The sets are cut
by **family**: two encodings of one game, or a game and its variants,
are always in the same set.

**Development (18 games).** The method may be developed, tuned and
debugged on these. The first seven are the development set of the V1,
V2.0 and V2.1 freezes (`catalog.FROZEN_DEV`), and every result of those
versions was measured on them alone. Homestead joined on 2026-12-05
(#491), after those freezes, the three relatives of dev games on
2026-12-14 (#559), and the seven games of batch 3 on 2026-12-14 and 15
(#578); see "Departures".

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
| 3x4 Breakthrough | a relative of the 5x5 pilot, excluded until 2026-12-14; joined development then (#559) |
| Kriegspiel tic-tac-toe, Kriegspiel 5,5,4 | relatives of tic-tac-toe with hidden marks (GDL-II), excluded until 2026-12-14; joined development then (#559) |
| Connect Four, drop shogi (small), Dobutsu shogi, dice race, tricks (small), light cycles for three, peg solitaire | batch 3 (#578): kinds of game the set lacked (chance, hidden hands, three players, simultaneous moves, one player, drops and repetition draws); Connect Four is in drop-three's family, Dobutsu shogi in the small drop shogi's |

**Test (15 games).** No choice is ever made on these. They are scored
only after the freeze.

| game | why it is in test |
|---|---|
| skirmish, muddy children | run through identification before Paper A, and their scores were published (#315). Never used for any choice: only reported |
| Kuhn poker, Leduc hold'em, Russian cards, Cheryl's birthday | in the repository before Paper A. Never scored against a grouping, never used for any choice |
| kalah_mini, dotsboxes_2x2, hex_3x3, checkers_4x4, foxgeese_mini, chomp_3x3, synth_independent, synth_shared, synth_redundant | written **after** the freeze. Named now, so the list cannot be chosen after the results are seen |

**Excluded (none since 2026-12-14).** Until then three relatives of a
development game were excluded from both sets: 3x4 Breakthrough (the
5x5 pilot's family) and Kriegspiel tic-tac-toe and Kriegspiel 5,5,4
(tic-tac-toe's family). A relative of a dev game can never be a test
game, but nothing keeps it out of development, which keeps each family
in one set, so on 2026-12-14 the user moved them into development
(#559; see "The relatives of development games").

Generalisation claims rest on games, not statements: many statements
inside one game are not independent evidence. The test games seen
before Paper A were never used for a choice, which is what qualifies
them as test games. The reports still mark which test games are fresh,
because only those are unseen descriptions in the strict sense.

**Corridor** is a dev game. The plan allows tuning the method on it, and
for that reason the test set excludes every game in its family. It is
the failure-analysis game. Blocking and tempo merge into movement there,
and the reason is recorded rather than tuned away.

### The pilots

Both pilots are infix HRF. Each is checked against a plain-Python
implementation (`lgref/bench/simulators.py`) in every visited state: the
legal moves of each role, the successor of each joint move, the ending,
and the payoff. The check fails on mutated descriptions (tested). Both
implementations were written by Claude, so agreement between them rules
out encoding slips, but not a misreading of the rules that both share.

| pilot | statements | check | result |
|---|---|---|---|
| 5x5 Breakthrough | 75 | 3,000 random games, 39,044 distinct states | 0 problems |
| 4x4 Othello | 75 | **exhaustive**: all 62,789 reachable states | 0 problems |

- **5x5 Breakthrough.** The straight move, the diagonal move onto an empty
  square, and the diagonal capture are one action, `move(X,Y,X2,Y2)`, with
  one board update. Nothing in an action name or a head predicate tells
  them apart. Either kind of move can end the game on the far row. The
  ending's mobility test repeats all three. (A derived fact: a player
  with pawns off the far row always has a move, because the rearmost
  pawn's diagonal squares are empty or hold an enemy. So "no legal move"
  means "no pawns" in the unmodified game, and a variant can change
  that.)
- **4x4 Othello.** One relation, `closes`, decides both which placements
  are legal and which discs flip. Another, `canplace`, decides both when
  a player passes and when the game ends. The disc count needs a
  recursive tally, which shares the successor table with the board
  geometry. That sharing is exactly the kind that tempts a method into
  merging scoring with movement.

### The fresh test games (stage 5, #370)

The nine fresh test games were written on 2026-11-27, **after** the
freeze at `ab7b33b`, in infix HRF. Each is checked, as the pilots were,
against a plain-Python implementation (`lgref/bench/simulators.py`) in
every visited state: legal moves, successors, ending and payoff. The
check fails on mutated descriptions (tested). The three synthetic games
are generated from one template (`lgref/bench/synth.py`), so their rule
structure is known by construction; they describe one and the same
game, and a test checks that their reachable states coincide.

| game | statements | check | result |
|---|---|---|---|
| kalah_mini | 92 | exhaustive: all 113 reachable states | 0 problems |
| dotsboxes_2x2 | 55 | exhaustive: all 5,349 reachable states | 0 problems |
| hex_3x3 | 34 | exhaustive: all 5,514 reachable states | 0 problems |
| checkers_4x4 | 83 | 3,000 random games played to their end, 1,642 distinct states (since #575: threefold repetition, not a turn limit; it had 81 statements and 1,556 states) | 0 problems |
| foxgeese_mini | 72 | exhaustive: all 37,701 reachable states (since #575: no turn limit, and the traditional rule that the fox wins when the geese can no longer trap him; it had 91 statements, checked on 3,000 random games) | 0 problems |
| chomp_3x3 | 31 | exhaustive: all 38 reachable states | 0 problems |
| synth_independent | 33 | exhaustive: all 73 reachable states | 0 problems |
| synth_shared | 33 | exhaustive: all 73 reachable states | 0 problems |
| synth_redundant | 34 | exhaustive: all 73 reachable states | 0 problems |

Both implementations of each game were written by Claude. Agreement
rules out encoding slips, not a misreading of the rules both share.
Random play never traps the fox, so the geese's win is exercised only
by hand-built positions (tested) and, in stage 5, by probes.

No grouping method was run on these games before they were committed.

### Test games added after the V1-V2.2 freezes (#588)

On 2026-12-15, at the user's decision, two games joined the test set by
the family rule (a relative of a test game belongs in the test set).
They were written by Claude in infix HRF before any grouping method was
run on them, and are LABELLED as added after the V1, V2.0, V2.1 and V2.2
freezes: every recorded result covers the fifteen games of
`catalog.TEST_BEFORE_588`, and the frozen versions' results on the two
new games are reported post-freeze.

| game | statements | rules | kind | check against the simulator | result |
|---|---|---|---|---|---|
| checkers_8x8 | 142 | 9 | English draughts (checkers_4x4's family): forced capture, multiple jumps with the same piece, crowning ends the move, no move loses, a third repetition draws | 60 random games | 0 problems |
| holdem_mini | 195 | 10 | a small hold'em (Leduc's family), GDL-II: 8 cards, antes, three betting rounds of 2, 4 and 4, two public cards, pairs | 150 random games | 0 problems |

Lengths over 1,000 simulator games to their natural end (median / 95th
percentile / longest plies): draughts 62 / 139 / 211 (39 drawn by
repetition), hold'em 7 / 12 / 15 (744 folds, 256 showdowns). Draughts
has finitely many positions between captures and men's moves, so the
threefold rule ends every play; a hand of hold'em has at most three
rounds of four bets. Tests: `lgref/tests/test_paper_a_test_batch3.py`.

### The large development games (#491)

Every development game of the freezes has at most 75 statements, so none
can show whether a method lumps many rules into one group. On 2026-12-05,
after the V1, V2.0 and V2.1 freezes and after their test runs, the user
decided to add large development games (see "Departures"). Homestead was
written by Claude in infix HRF, from rules first stated in plain words,
before any grouping method was run on it. It is a two-player economy
game (no board): seven goods capped at 4, seventeen kinds of action
(gathering, a market whose grain price falls after a sale, buying,
trading, eight buildings, raids, a festival, a gift, a loan), a feeding
step with seasonal events (starving, heating, lambing, wolves, wages,
tax, bandits, forest regrowth), and an ending by round or by fame. Its
statements come from many distinct rules that share helpers (the
storage cap, the goods counters, fame), not from bulk geometry: 20 of
its 303 statements are language (arithmetic) and 26 are `init` facts.

It is checked, as the pilots were, against a plain-Python implementation
(`lgref.bench.simulators.Homestead`) in every visited state: legal moves,
successors, ending and payoff. The check fails on seven mutated
descriptions (tested), and hand-built positions cover the rules random
play rarely reaches (a chapel, a lamb, a wage on top of tax, starving
and freezing at once, a loan at the end).

| game | statements | reference rules | check | result |
|---|---|---|---|---|
| homestead | 303 | 46 | 3,000 random games, 60,507 distinct states | 0 problems |

A second large game, three-a-side football, was drafted but stopped at
151 statements, short of the 300 asked for; it was not added.

### The relatives of development games (#559)

On 2026-12-14 the user moved the three excluded games into development.
They are older descriptions (3x4 Breakthrough from #315; Kriegspiel
tic-tac-toe from #286; Kriegspiel 5,5,4 generated by
`lgref/identify/testgames/kriegmnk.py`, #294), unchanged. The two
Kriegspiel games add hidden information to development, where Monty
Hall was the only GDL-II game.

Each is checked against a plain-Python implementation
(`lgref.bench.simulators`: `BreakthroughMini`, `KriegMNK`) in every
visited state: legal moves, successors, ending and payoff (percepts are
not compared). Random games are played to their natural end; each game
ends by its rules (a turn either marks a blank cell or records a tried
one). The check fails on two mutated descriptions per game
(`lgref/tests/test_paper_a_relatives_dev.py`).

| game | statements | reference rules | check | result |
|---|---|---|---|---|
| breakthrough | 54 (52 before #603) | 5 | exhaustive: all 987 reachable states | 0 problems |
| kriegtictactoe | 44 | 6 | 3,000 random games, 18,931 distinct states | 0 problems |
| kriegmnk_5_5_4 | 81 | 6 | 3,000 random games, 71,909 distinct states | 0 problems |

**Their references** were written blind (no grouping and no result
seen), from the rules in plain words and the descriptions, before any
grouping method was run on them as development games. The sheets mirror
the family's other development game, so one family keeps one set of
decisions: Breakthrough's rules are breakthrough5's (ordinary movement,
capture, alternation, far-row win, no-move loss); the Kriegspiel games
keep tic-tac-toe's four (marking, alternation, lines, ending) and add
`seeing` (the ok/taken percepts) and `no_retry` (a cell found taken may
not be named again). 3x4 Breakthrough also has breakthrough5's two
targeted variants (`no_capture`, `no_far_row_win`); every rule has a
full-coverage removal or a reason (`docs/paper-a/reference-coverage.md`).

**A property of 3x4 Breakthrough as written**: it states only the
winner's goal value, so a losing player has none. It is recorded
(tested), not changed.
### The development games of batch 3 (#578)

On 2026-12-14 and 15, before V2.3's development verdict, the user
approved seven more development games, each written by Claude in infix
HRF from rules first stated in plain words (`annotation.RULES`), before
any grouping method was run on it. Real games keep their real names,
rules and component names (Connect Four, Dobutsu shogi, peg solitaire);
our own designs keep generic names that borrow no product's name. Every game ends by its own rules alone: no turn
cap and no limit added to force an end (the user's rule of 2026-12-14).
Where the tradition has a draw rule (shogi's fourfold repetition), it is
written in, with the record of positions in the state, as for checkers
(#575).

| game | statements | rules | kind | check against the simulator | result |
|---|---|---|---|---|---|
| connect_four | 90 | 5 | drop-three's family: 7x6 gravity, four in a line, a full board draws | 80 random games | 0 problems |
| drop_shogi_mini | 119 | 13 | our own 3x4 drop shogi: chief, runner, leaper, soldier, captain; drops; capturing the chief wins; no move loses; fourfold repetition draws | 80 random games | 0 problems |
| dobutsu_shogi | 109 | 14 | the published 3x4 shogi: lion, giraffe, elephant, chick and hen; drops; promotion; catching the lion or the try wins; no move loses; threefold repetition draws | 100 random games | 0 problems |
| race_dice | 153 | 12 | chance (GDL-II): a backgammon-like race, two dice of 1-3, blocks, hits, bearing off, both dice used if possible, else the larger | 25 random games | 0 problems |
| tricks_mini | 87 | 10 | three players, chance and hidden hands (GDL-II): follow suit, hearts trumps | 120 random games | 0 problems |
| light_cycles_3p | 45 | 6 | three players moving at once; trails become walls | the first 3,000 states (breadth first) and 300 random games | 0 problems |
| peg_solitaire | 107 | 3 | one player: jumps on the 33-hole English cross | 60 random games, and one solution replayed | 0 problems |

The check fails on two mutated descriptions per game, and hand-built
positions cover what random play rarely reaches (the try, either way,
the hen's move, a chick dropped on the far row, a diagonal four, a
full-board draw, riders swapping cells, a joint final crash, a trump, the
both-dice and larger-die rules, a hit and a block, promotion, a drop
barred from the far row, a captain returning as a soldier, and a fourth
occurrence of the start drawing the drop shogi, a third Dobutsu
shogi's) (`lgref/tests/
test_paper_a_dev_batch3.py`).

**Every game ends.** Lengths in plies, over 1,000 simulator games played
with uniformly random moves to their natural end (seeds 9000-9999):

| game | median | 95th percentile | longest | why every game ends |
|---|---|---|---|---|
| connect_four | 21 | 34 | 42 | each ply fills one of 42 cells |
| drop_shogi_mini | 12 | 37 | 90 | positions are finite; any play that goes on repeats a position a fourth time |
| dobutsu_shogi | 10 | 28 | 65 | positions are finite; any play that goes on repeats a position a third time |
| race_dice | 104 | 260 | 635 | all 379,341 reachable turn-start positions can reach an end (computed); ends with probability one |
| tricks_mini | 18 | 18 | 18 | nine deals and nine cards played |
| light_cycles_3p | 2 | 4 | 7 | each turn adds a wall per rider; 22 open cells |
| peg_solitaire | 25 | 27 | 30 | each move takes a peg off; at most 31 moves |

Endings over the same games: drop shogi 510 south and 490 north wins by
capture (no repetition draw arose in random play; the hand-built test
covers it); Dobutsu shogi 795 by catching the lion, 204 by the try, 1 by
repetition; Connect Four 566 red, 429 yellow, 5 drawn; light cycles a
shared final crash in 246 games. No number table is reached at its top:
a drop shogi hand holds at most two of a kind (the table goes to 3), the
record of a position stops at three earlier occurrences (two in Dobutsu
shogi), a race point
holds at most three checkers, and peg solitaire is solvable to one peg
in the centre (a solution, found by search, is replayed in the GDL).

**Their references.** Reference sheets, kinds, fixed-table verdicts
(`fixed-tables.md`), full-coverage removals (one per rule; see
`reference-coverage.md`) and blank annotation packets were written by
Claude from the plain words and the GDL, before any grouping method was
run on these games. Like the held-out games' references, and unlike the
earlier development games', they have no targeted variants.

### The held-out games (2026-12-08)

Every V2.x result on the 15 test games is known, so the test set can no
longer show how the method does on games nobody has looked at. On
2026-12-08 the user decided to keep tuning on development games only,
disclose that the test games were seen, and add six NEW games as a
clean final test (`finish-plan-2026-12-08.md`, decision 1.2(b)). They
form the `heldout` set in `lgref/bench/catalog.py`, chosen to widen the
kinds of game covered: a one-player puzzle, simultaneous bidding, a
two-part turn, hidden placement (GDL-II), a random role (GDL-II) and
asymmetric moves.

| game | statements | kind | check | result |
|---|---|---|---|---|
| lightsout_3x3 | 27 | one player, toggles; ends when solved (no press limit since #575) | all 512 reachable states | 0 problems |
| goofspiel_3 | 64 | simultaneous bids, scores | all 53 reachable states | 0 problems |
| pentago_lite | 72 | place then turn a quadrant | 3,000 random games, 36,981 states | 0 problems |
| battleship_mini | 42 | GDL-II, hidden ships, shots | first 200,000 states (breadth first) | 0 problems |
| snakesladders_mini | 59 | GDL-II, random die, ladder and snake (no turn limit since #575) | all 49 reachable states | 0 problems |
| domineering_4x4 | 41 | asymmetric dominoes | all 2,443 reachable states | 0 problems |

Each was written by Claude in infix HRF from rules first stated in plain
words (`annotation.RULES`), and is checked, as the other games are,
against a plain-Python implementation (`lgref.bench.simulators`) in
every visited state: legal moves, successors, ending and payoff
(percepts are not compared). Both implementations were written by the
same author, so agreement rules out encoding slips, not a shared
misreading of the rules. The check fails on two mutated descriptions
per game (`lgref/tests/test_paper_a_heldout_games.py`).

**They stay unseen until V2.3 is frozen.** No grouping method (V1 to
V2.3, or any baseline) may run on them before the declared final run:

- `lgref.identify.heldout_guard` fingerprints a game's statements by
  their shapes, independent of statement order, goal order, argument
  order and names, and every grouping entry point
  (`lgref.identify.graph.ClauseGraph` and `lgref.bench.methods.run`)
  refuses a held-out game. A renamed, reordered or argument-permuted
  copy is refused too; rewrites that change the number of statements
  are not caught (the guard prevents mistakes, not disguises).
- The final run is permitted only when
  `docs/paper-a/heldout-final-run.md` names the frozen V2.3 commit on a
  line `Frozen commit: <SHA>` AND the environment variable
  `LGREF_HELDOUT_FINAL_RUN` equals that SHA. That file is written only
  after the freeze.
- `catalog.existing()` with no set named leaves them out.
- Listing statements, simulators, the well-formedness check and the
  probes group nothing and are allowed.

**Their references.** Only full-coverage rule removals are written for
them (one removal per rule of the sheet), no targeted variants. The
reference sheets and the removals are written by a fresh Claude agent
that has seen no grouping and no result, from the plain words and the
GDL only, as for the full-coverage removals of the other games (#505).
The annotation packets (`docs/paper-a/annotation/<game>/`) are blank.

### The held-out games, second batch (#560, 2026-12-14)

At the user's instruction (include as many games as possible), six more
held-out games joined the same set, from families in no set: at least
three with hidden information or chance, and one large game.
Three men's morris was planned and replaced by Konane before it was
written: morris has no natural end (the pieces can shuffle for ever),
while in Konane every move captures, so the game always ends by its own
rules. The property-trading game is our own design (generic names, its
own board), and it has no round limit: there is no salary, so coins
only change hands or go to the bank (a mortgage brings in 1 coin and
costs 2 to redeem), and it ends by bankruptcy alone, with probability
one. Over 1,000 simulator games played to their end: median 44 plies,
95th percentile 77, longest 147. A first draft named after a commercial
game, with a ten-round limit, was replaced before merging, at the
user's decision (no artificial limits, no commercial names). Mastermind
keeps its three rows: a limited number of rows is the real game's rule
and its scoring structure.

| game | statements | kind | check | result |
|---|---|---|---|---|
| mastermind_mini | 41 | GDL-II: a secret code, black and white answer pegs | all 5,923 reachable states | 0 problems |
| pig_dice | 54 | a random die: roll or hold, a 1 busts | all 910 reachable states | 0 problems |
| liarsdice_mini | 59 | GDL-II: hidden dice, rising bids, a call | all 208 reachable states | 0 problems |
| konane_mini | 65 | an opening of removals, then jumping captures | all 3,863 reachable states | 0 problems |
| atarigo_3x3 | 44 | capture by liberties (recursive groups) | all 5,752 reachable states | 0 problems |
| property_mini | 219 | LARGE, a random die and cards: buying, rent, sets, stations, houses, mortgages, tax, chance, jail; ends by bankruptcy alone | 3,000 random games (ten seeded runs of 300, 11,582 to 12,537 distinct states each; about 4 minutes per run) | 0 problems |

Every game is played to its natural end in every check: no ply limit
is used. Each is checked against a plain-Python implementation
(`lgref.bench.simulators`) as the first batch was; the check fails on
two mutated descriptions per game
(`lgref/tests/test_paper_a_heldout_batch2.py`). The guard's
fingerprints cover all twelve held-out games. No grouping method was
run on them.

**Their references** were written by the same agent that wrote the
games, blind to every grouping and every result, from the plain words
and the descriptions (`docs/paper-a/reference-coverage.md`). Unlike the
first batch's, they are not the work of a second, fresh agent: the
author of the references knew the games' design. They are provisional
like every sheet.

### The held-out games, batch 3 (#584, 2026-12-15)

Decided with the user while batch 3 was built: real games keep their
real names, rules and component names; games too large at full size are
labelled mini versions. Each game was written by Claude in infix HRF
from rules first stated in plain words, is fingerprinted in the guard,
and was never grouped by any method. Every game ends by its own rules
alone (the user's rule of 2026-12-14); where the tradition has a draw
rule for endless play it is written in, with the record in the state.

| game | statements | rules | kind | check against the simulator | result |
|---|---|---|---|---|---|
| go_5x5 | 145 | 9 | Go (Atari Go's family): captures, no suicide, simple ko, two passes end, area scoring, no komi; a third repetition ends drawn (the Japanese "no result" tradition) | 150 random games | 0 problems |
| gardner_minichess | 300 | 14 | chess on 5x5: check, promotion, mate and stalemate, FIDE's automatic fivefold-repetition and 75-move draws (the dead-position rule is left out, disclosed in the header) | 25 random games | 0 problems |
| stratego_mini | 81 | 8 | GDL-II: hidden ranks, a hidden simultaneous setup, battles, the flag; a third repetition draws | 150 random games | 0 problems |
| colonel_blotto_mini | 39 | 5 | simultaneous allocation, three rounds | all 20 reachable states | 0 problems |
| dominoes_double3 | 131 | 8 | GDL-II, chance: the draw game with a double-three set | 150 random games | 0 problems |
| yahtzee | 262 | 16 | GDL-II, chance: the real dice game for two (rerolls, thirteen boxes, the upper and yahtzee bonuses, the joker rules); totals as decimal digits (the largest possible total, 1,575, is below the top of 9,999) | 50 random games | 0 problems |
| sealed_bid_auction | 64 | 7 | GDL-II, chance: private values, first-price sealed bids, a coin for ties | all 585 reachable states | 0 problems |

Lengths in plies over 1,000 simulator games with uniformly random moves
to their natural end (median / 95th percentile / longest): Go 34 / 71 /
114; minichess 211 / 346 / 561 (723 draws, 277 mates; most draws by the
75-move rule); Stratego 28 / 53 / 89; Blotto 3; dominoes 12 / 18 / 22;
Yahtzee 297 / 320 / 339 (26 scored turns; random play never reached the
upper bonus, so the hand-built tests cover both bonuses and the joker
rules); auction 4. Go, minichess and Stratego have finitely many positions and
a repetition rule, so every play ends; the others end by their
structure. No number table is reached at its top (tested).

The check fails on two mutated descriptions per game, and hand-built
positions cover ko, suicide, area scoring, mate, stalemate, a pin,
promotion, the 75-move rule and its reset, battles and the flag,
drawing and a blocked count, and a coin toss
(`lgref/tests/test_paper_a_heldout_batch3.py`).

**Their references** were written by the same author before any
grouping method was run on them: sheets, kinds, fixed-table verdicts
(listed by hand, then checked against the coded cut
`setup.fixed_table_candidates`, a syntactic computation, not a
grouping), full-coverage removals (`reference-coverage.md`) and blank
packets.

### Monopoly (#584, its own PR, 2026-12-15)

The eighth game of batch 3, decided with the user: the real board game
for two players, with the real square names, prices, rents, houses and
hotels (the bank's 32 and 12, building evenly), two dice with doubles
and three doubles to jail, jail with the fine, the rolls and the card,
the go salary, the taxes, mortgages (unmortgaging at 110%, rounded up),
the 2008-2021 US Chance and Community Chest cards by their usual short
names, auctions (raises of 1, 10 or 100 within one's cash, or dropping
out, in turn), the debt phase and bankruptcy. A chance move picks the
first player with even chances (the rulebook's opening roll, ties
rolled again). The rulebook's **time-limit game** ends it after 400
turns: the richer player wins, assets counted as the rulebook counts
them (cash, printed prices or mortgage values, buildings at cost);
equal assets draw. Money is six decimal digits; the header proves no
cash passes 725,845. Simplifications, disclosed in the header: no
trading; building, selling and mortgaging only on one's own turn (and
while owing or deciding to buy); a hotel sells back only to four
houses; no auction of the last houses.

| game | statements | rules | kind | check against the simulator | result |
|---|---|---|---|---|---|
| monopoly | 796 | 29 | GDL-II, chance: the real board game for two, no trading, the rulebook's time limit at 400 turns | 50 random games to their end (115,583 states, every joint move) and 67 hand-built states | 0 problems |

The 50 games drew every card of both decks and reached jail at every
attempt, the fine and the card, auctions to the last call, the
birthday, repairs, the utility throw and bankruptcy; random play never
built a hotel, so the hand-built states cover hotels, hotel sales and
the housing shortage, as do the removals' probes
(`reference-coverage.md`).

**Lengths and the time limit, in the GDL itself**: 1,000 games with uniformly random
legal moves for every role, each to its natural end: **31 (3.1%) reach
the time limit** (none drawn), 969 end in a bankruptcy (median 130
turns, 95th percentile 299, longest 398). Over all 1,000: median 133
turns / 1,991 plies, 95th percentile 339 turns / 4,652 plies, longest
400 turns / 6,012 plies; car and hat each win about half (490 / 510);
about 37 minutes in all (about 2.2 s a game), through memguard. The share
of 18.9% that chose T = 400 came from a gentler random policy in the
handoff's simulator (at most two management actions a turn, buying
half the time, 2,000 games); uniform choice among every legal move
mortgages and unmortgages constantly, paying 10% each time, and goes
bankrupt sooner. No ply limit is used anywhere: every game ends by
bankruptcy or at the 400th turn.

Tests: `lgref/tests/test_paper_a_heldout_monopoly.py` (every card, the
jail cases, the auction's paths, every bankruptcy path, building,
selling, mortgages, rents and the time limit, each against the
simulator and the rules in plain words; two random games in the default
run).

## Reference variants and probes

Each dev game has prespecified changes, written as exact text edits.
Each edit must apply exactly once, so an edit can never silently miss.
Each change also has **probes**: a state, optionally a joint move played
from it, and the legal moves, ending, payoff or facts expected
afterwards.

- A `changed` probe must hold in the variant and **fail** in the
  unmodified game. Otherwise it does not test the change.
- An `unchanged` probe must hold in both. It guards against collateral
  damage.
- A `no_effect` change has only `unchanged` probes. Its correct effect is
  none at all, so it is a negative control.

`check_references` enforces all of this, and the tests run it. Every
reference variant must itself be a well-formed game.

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

Homestead's four changes (#491) were chosen from the game's own stated
mechanisms before any grouping method was run on it. Each variant is
well-formed (500 random games each) and every probe discriminates
(tested).

**The first experiment** is Breakthrough `no_capture`, with the plan's
three probes:

- (a) `a_capture_illegal`: with an enemy pawn on the diagonal
  destination, the capture is illegal.
- (b) `b_diagonal_move_still_legal`: with that destination empty, the
  ordinary diagonal move is still legal.
- (c) `c_far_rank_still_wins`: a legal move onto the far row still wins.

It has five more probes. The most telling is
`e_capture_only_means_no_move`: a pawn whose only forward options were
captures now has no move, so its player loses. That probe fails any
intervention that removes the capture permission but leaves the capture
in the ending's mobility test. Such an intervention also produces stuck
states, and so counts as invalid.

### The test set's references (stage 5, #373)

Written on 2026-11-27, after the freeze, by Claude, under the user's
conventions of the same day: geometry and arithmetic are language, and
a piece type's starting placement belongs to its rule group. All of it
is **provisional**.

- **Sheets** for all 15 test games (`lgref/bench/references/`). The
  nine fresh games, Kuhn poker, Leduc hold'em, Russian cards and
  Cheryl's birthday were written by hand from the rules in plain words.
  Skirmish and muddy children start from their published
  head-predicate labels (`ground_truth.py`, #315), converted
  mechanically, with only the two conventions applied. On skirmish
  that moves each piece type's starting placement into its own
  movement group.
- **Kinds** (`kinds.yaml`): the language predicates of every test
  game, and, under `ambiguous`, the fixed tables that are rule content
  (Kalah's sowing ring, Hex's edges, checkers' headings and promotion
  row, the geese's directions, skirmish's guard step, the card
  rankings, Leduc's stake and payoff tables, Cheryl's dates,
  muddy children's "at least one muddy"). Whether such a table is
  language is the open decision recorded for Corridor's `inside`; the
  two lists are the one place to switch it.
- **Plain-words rules** for every test game (`annotation.RULES`), used
  by the annotation packets (`docs/paper-a/annotation/<game>/`) and
  by the blind review.
- **Variants and probes** for the ten perfect-information test games.
  The five card and puzzle games have hidden information and got none,
  as Monty Hall on the development set (until #567, 2026-12-14: see
  "Targeted changes for the hidden-information games"). Each change was chosen from the
  game's own stated mechanism (the catalog's note for it), before any
  grouping of the game was seen:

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

  Hex has only one change: removing a link between cells, or the
  chain's recursive growth, leaves full boards with no winner and no
  legal move, so those variants are not well-formed games. Three
  changes replace statements, which deleting a group cannot express
  (as four dev changes). Every variant is well-formed (exhaustively
  where the variant is small), and every probe discriminates (tested).

**A slip, recorded.** While checking `kinds.yaml`, the setup report
(`python -m lgref.bench.setup`) was run on skirmish and kalah_mini.
Its second column, the #202 cluster verdict, is computed from LGREF's
grouping. This happened after those two games' sheets were written and
before their variants were written. Only the language verdict was
printed, not the groups. The two games' changes are the ones planned
from their descriptions beforehand: skirmish's two piece types and
capture, and Kalah's capture and extra turn. Nothing else was run on
any test game before the references were committed.

### Targeted changes for the hidden-information games (#567)

**ADDED AFTER THE V1-V2.2 FREEZES** (2026-12-14), by the user's
decision: hidden-information games get targeted rule changes too, in
development and test, and so does drop-three, which never had any.
Until then none had them. That was a precedent set when Monty Hall
joined development (#358), not a limit of the machinery: Experiment 1
compares legal moves, successors, endings and payoffs over full states,
which a GDL-II or GDL-III game has like any other. Since #565 (the
user's decision of 2026-12-14) percepts are behaviour too, a fifth atom
kind (`sees`). These 18 changes were written before #565: none edits a
`sees` rule, and each changes the state behaviour (legal moves,
successors, ending or payoff), as its discriminating probe shows, so
none acts only through `sees`. Percept-only targeted changes are left
to a later issue. Probes evaluate one state without a history of
percepts, so a change whose effect depends on what a player knows is
probed by what needs no knowledge (the speaker can only pass; nature's
moves; the ending).

Written blind (no grouping and no result seen), from the rules in plain
words and the descriptions, two per game, each a rule a reader would
name. Every probe discriminates and every variant is well-formed
(exhaustively where the variant has at most 3,000 reachable states,
otherwise 40 random games played to their natural end;
`lgref/tests/test_paper_a_hidden_variants.py`).

| game | set | change | probes (changed / unchanged) |
|---|---|---|---|
| dropthree | dev | `no_diagonal_line` | 1 / 3 |
| dropthree | dev | `no_column_line` | 1 / 2 |
| montyhall | dev | `host_may_open_the_car_door` | 1 / 2 |
| montyhall | dev | `no_switching` | 1 / 2 |
| kriegtictactoe | dev | `no_diagonal_line` | 1 / 2 |
| kriegtictactoe | dev | `retry_allowed` | 2 / 2 |
| kriegmnk_5_5_4 | dev | `no_diagonal_line` | 1 / 2 |
| kriegmnk_5_5_4 | dev | `retry_allowed` | 2 / 2 |
| muddychildren | test | `none_may_be_muddy` | 1 / 2 |
| muddychildren | test | `two_rounds` | 1 / 2 |
| kuhnpoker | test | `no_fold` | 1 / 2 |
| kuhnpoker | test | `no_betting` | 2 / 1 |
| leducholdem | test | `no_raise` | 1 / 1 |
| leducholdem | test | `no_pair_rule` | 1 / 2 |
| russiancards | test | `no_sum_announcement` | 1 / 1 |
| russiancards | test | `no_hand_announcement` | 1 / 1 |
| cherylsbirthday | test | `no_albert_first_claim` | 1 / 2 |
| cherylsbirthday | test | `no_bernard_statement` | 1 / 2 |

The frozen methods' Experiment 1 on these variants is a **post-freeze
rerun**, on the new variants only, reported as such; every earlier
Experiment 1 result covers the variants of its own time.

## How a grouping becomes an intervention (stage 2 builds this)

The same procedure is used for **every** grouping method, LGREF and
baselines alike:

1. For each group of a method's grouping, build one intervention. The
   group's statements are split by `lgref.identify.cluster.assign_ownership`
   into those it owns (deleted), guards (tests relaxed at their call
   sites), and statements others need (kept). This split is structural:
   it reads no names and no labels. It is applied to the baselines'
   groups too, so no method gets a better intervention builder than
   another. A second, cruder procedure deletes the whole group; it is
   reported alongside the first.
2. **Attempted** = number of groups. **Valid** = the description loads,
   the start state is playable, and no visited state is non-terminal
   with a role that has no legal move, or terminal with two goal values.
   This is checked on the state set below plus 40 seeded random games of
   the intervention itself. On the state set, a defect counts only where
   the unmodified game does not have the same defect at the same state:
   the set holds probe states the unmodified game never reaches, and it
   can be ill-formed there. An intervention that deletes and relaxes
   nothing is **empty**. It counts as attempted but not as valid,
   because it does not intervene. Otherwise a method could raise its
   valid rate by proposing groups from which nothing can be removed.
3. **Changes behaviour** = it differs from the unmodified game on the
   state set.
4. **Reproduces** a targeted change = it is valid **and** passes every
   probe of that change. A method reproduces the change if **any** of
   its interventions does. A `no_effect` change (the redundant guard)
   is reproduced by a valid intervention that touches every statement
   the reference edit touches and changes nothing on the state set.
   Passing its probes alone does not count, because an intervention
   that leaves the guard alone passes them too. The roles must be the
   unmodified game's: deleting the role declarations is not a valid
   intervention. Since more groups mean more tries, the number of
   attempts is always reported beside the count of reproduced changes,
   and the matched-size random baseline carries the same advantage.

## Metrics

### Objective and subjective metrics

The user set this division on 2026-11-27, and it decides how every
result is read.

**Objective metrics.** A grouping is judged primarily on these:

- **behavioural intervention agreement**: precision, recall and F1 of an
  intervention's change against a reference variant's, over the state
  set;
- **valid intervention rate**;
- **grouping consistency across equivalent encodings** (Experiment 4);
- **performance on unseen games**: the same measures on the test set.

These measure behaviour, or a method's agreement with itself, so they do
not depend on anyone's opinion of what the rules are. (The reference
variants and probes are executable specifications, and their author is
recorded above.)

**Subjective metrics.** These are secondary and are reported as such,
never as the verdict:

- **extended BCubed F1 against a reference sheet.** A reference grouping
  written beforehand cannot be definitive when several groupings of a
  game are acceptable. The sheets are also provisional, and were written
  by the method's author;
- **the blind Claude review** (below). It stands in for human
  accessibility, readability and general agreement. It is not a
  factual, empirical or exact evaluation.


**Extended BCubed** (Amigó et al., 2009) is the grouping metric. It
handles overlap natively, which pair-counting ARI does not. For a
statement *e*, let *C(e)* be the method's groups that contain it and
*L(e)* the reference rules that contain it. For a pair *e, e'*:

- multiplicity precision = min(|C(e)∩C(e')|, |L(e)∩L(e')|) / |C(e)∩C(e')|
- multiplicity recall = min(|C(e)∩C(e')|, |L(e)∩L(e')|) / |L(e)∩L(e')|

Precision averages over *e* and over the *e'* that share a group with
*e*. Recall averages over the *e'* that share a reference rule with *e*.
F1 is their harmonic mean. Representation choices, fixed now:

- **Unassigned in the reference** (role declarations, for example): not
  scored, and their count is reported. A method may put them anywhere.
- **Left unclustered by the method**: each counts as its own singleton
  group. That costs recall and nothing else. Coverage (the share of
  scored statements in a group of size two or more) is reported beside
  F1.
- **Shared statements**: appear in several groups. BCubed rewards them
  only when the reference also shares them. A shared-recovery rate is
  also reported: of the statements the reference shares, the share the
  method puts in two or more groups.
- **Generic effects**: LGREF holds out board-update statements and
  reattaches them as shared members of every rule they serve. They are
  scored as ordinary multi-membership, with no special case.
- The pair-counting ARI of `lgref/identify/validate.py` is reported for
  continuity with #315. It is **not** a primary metric, because it is
  defined for hard partitions only.

**Behavioural agreement** is used in Experiments 1 and 5. Over a fixed
state set *S*, the behaviour of a description is a set of **atoms**:

- `legal(s, role, move)` for every move legal in the base, the variant or
  the candidate;
- `next(s, joint move)` as the successor state, for every joint move
  legal in all three;
- `terminal(s)`;
- `goal(s, role)` at the states that are terminal in all three.

An atom is *changed* by a description if its value there differs from
the unmodified game. A candidate's change is *correct* if the candidate's
value equals the reference variant's. Precision = correct / changed by
the candidate. Recall = correct / changed by the reference. F1 is their
harmonic mean. For a `no_effect` change recall is undefined, and it is
reported as "n/a", never as 0. Its unintended changes are counted
instead.

### Differences by kind, and play-outs (#402)

Next to exactness, every method's closest ablation is reported **by
kind**:

- legal-move differences;
- terminal differences;
- goal differences;
- successor differences.

The four add up to exactness. The same ablation is also played out:
20 seeded traces per rule in which both descriptions play the same
joint moves, comparing legal moves, endings and payoffs but never
states (`lgref.bench.traces`).

Successor atoms are sensitive to state that no rule reads, so a
successor difference can overstate a difference in the game.
`results-logic.md` gives the definitions, how moves and fluents are
mapped under each rewrite, and the results.

**The user's decision (2026-11-27): exactness stays primary.** The user
calls it **functional differences in game rules**, or **rule changes**.
It is not a legal-move count: endings and successors change legal moves
later in the game, and a payoff difference changes a rule without
changing any legal move. The per-kind breakdown is reported next to it.

### Ablation-based grouping metrics (objective)

The user set these on 2026-11-27 (#363). They are the precise,
objective measure of whether a grouping gives clean ablations, and they
are reported **first**, ahead of every subjective metric.

**Behaviour as atoms.** Over the state set *S*, a description's
behaviour is a set of atoms:

- `legal(s, role, move)`;
- `terminal(s)`;
- `goal(s, role, value)`, at terminal states;
- `next(s, joint move, s′)`.

The user's definition listed the first three. The fourth was added after
the validation pass. Without it, a rule that only changes what a move
does (Othello's `no_flip`) has a reference ablation that changes
nothing, and every inert intervention scored as exact. Successor atoms
are reported as their own kind.

**Notation.** For rule r, let `base` be the unablated game, A a method's
ablation of r and R the reference ablation of r. Then
changed(X) = atoms(X) Δ atoms(base).

1. **Exactness:** |atoms(A) Δ atoms(R)|. 0 means functionally exact.
2. **Collateral damage:** |changed(A) − changed(R)|. It is broken down
   by owner. An atom is owned by every rule whose reference ablation
   changes it, so collateral on an atom owned by r′ is damage to r′.
   "Rules broken per ablation" is the number of such r′. Atoms that no
   reference ablation changes are reported as unowned.
3. **Shortfall:** |changed(R) − changed(A)|, the part of r the ablation
   failed to remove. Exactness always equals collateral plus shortfall,
   and the tests check it.
4. **Breakage rate:** the share of ablations with collateral > 0,
   overall and per game.
5. **Fragility:** the number of other rules an ablation of r breaks,
   and its mean over rules. Each reference ablation's own reach is also
   reported, since it is the game's coupling and no grouping can go
   below it.
6. **Rejections:** every attempted intervention gets exactly one
   verdict, with counts and shares by method. The verdicts are:
   - empty (nothing removable)
   - does not compile
   - roles removed
   - unplayable at the start (including a start that is already
     terminal)
   - stuck state
   - two goal values
   - ill-formed in its own play
   - inert (no change)
   - unfocused (less than 60% of its changed atoms in one action type)
   - accepted

   For each rejected intervention, the reference rules of the
   statements it would have removed are also listed.
7. **Scatter:** for each ablation, the number of action types and of
   reference rules its changes touch, the concentration (largest share
   in one action type), and the normalised entropy of its changes over
   action types.
8. **Repair:** whether keeping other rules intact needed a guard
   relaxation or a protected statement (the #313 ownership split), and
   the exactness of repaired ablations against unrepaired ones.
9. **Endings and payoffs:** atoms for termination and payoffs are
   counted apart from legal-move atoms in every one of the counts
   above.
10. **Stability under rewrites:** metrics 1–3 recomputed for ablations
    built on each behaviour-preserving rewrite (Experiment 4), against
    the original reference ablations. Under `scramble` the comparison
    goes through the renaming.
11. **Setup/language classification:** see "Setup statements" below.

**Which ablation is scored.** Per method and rule, the scored ablation
is the closest one: the valid, non-empty intervention that changes
something and has the smallest exactness, with ties broken by smaller
collateral and then by group order. The reference picks it on purpose,
because the question is whether the grouping *contains* a clean
ablation. An inert intervention is never chosen. It would score
exactness |changed(R)| with no collateral, which is not an ablation.

Metrics 1–8 are reported per grouping method, under both intervention
procedures, because a better grouping should give exact, low-collateral,
low-scatter ablations. The earlier "differing" count in the agreement
function (stage 4) is replaced by metric 1, so that there is a single
definition of "exact". Behavioural F1 is still reported beside it, to
show how close a non-exact ablation comes.

**Conventions for reference sheets and reference ablations** (the user,
2026-11-27):

- **A piece type's starting placement belongs to that piece's rule
  group.** Ablating the group also removes the piece from the initial
  position. On the development games no rule group belongs to a single
  piece type: Breakthrough, Othello, Nim, Corridor and the line games
  each have one kind of piece or token, shared by every rule of play.
  So their `init` statements stay in a setup group, and no reference
  ablation removes a piece. The convention binds the test games that
  have piece-specific rules, for example skirmish's guard and lancer,
  whose sheets are written in stage 5.
- **Board geometry and coordinate arithmetic are language, not rules,
  and are not ablation candidates.** The development sheets were
  revised to match: 84 statements across 6 games (index, forward,
  beside, opponent, succ, delta, shift, step, after, fewer, positive,
  atleast2, plus2, below, right, door) are now unassigned and marked
  language.

**Validation pass.** Right after each implementation, the whole of it
gets a thorough pass for hidden bugs and inconsistencies, plus tests
(the user's standing rule). What each pass found is reported in that
stage's results.

**Setup statements.** Not every statement is an ablation candidate. The
reports count three kinds per game:

- (a) language: geometry, coordinate and counting arithmetic;
- (b) init: the initial position;
- (c) role/outcome: role declarations, terminal and goal statements.

(b) and (c) are read from the syntax. For (a), LGREF's language verdict
is scored against a provisional reference (`lgref/bench/references/
kinds.yaml`, written by Claude). It reports precision and recall for
"not an ablation candidate", and names every real rule statement that
gets marked language, because the user asked that this error never
happen. Two verdicts are scored:

- the definitive indicator, applied statement by statement: no state
  dependence at any depth;
- the #202 cluster verdict on LGREF's groups.

Everything else is attempted as an ablation. A failed ablation is
reported as a failed candidate and is never relabelled as setup.
**Fixed tables (post-freeze amendment, #400).** A fixed table (a
predicate with no state dependence at any depth) counts as a **rule**
when a legal, goal, terminal or next statement reads it, directly or
through helpers, *and* the board geometry does not also use it (the
user's decision 3, option (c)). `next` is included because the user's
own example, Kalah's `ahead`, reaches only `next`.

- The first half of the cut is coded:
  `lgref.bench.setup.fixed_table_candidates`.
- The second half is judged per entry, with a reason. The verdicts are
  in `lgref/bench/references/fixed_tables.yaml`, and the per-game list
  for the user to veto is `docs/paper-a/fixed-tables.md`.
- Metric 11 is reported under the frozen reference and under the
  amended one, side by side.

**The taxonomy of changes** (the user, 2026-11-27). The existing
remove / relax / replace classification applies (`lgref/ablate/
operations.py`, `docs/lgref-identification-walkthrough.md`). There is no
separate "ablation by substitution":

- **Remove** deletes a provision and what dies with it: a rule group, an
  entire mechanism (for example, the whole distance-count mechanism),
  or a piece type together with its starting placement. Removing a
  piece type from the initial position is the removal of that piece's
  rule group, under the placement convention above.
- **Relax** drops a condition, so the game becomes more permissive: the
  ownership split's guard relaxation.
- **Replace** substitutes an alternative definition: for example, a
  constant changed (a distance-count limit 3 → 2 or 4), a new payoff
  (Nim `last_taker_wins`), or a new placement condition (Othello
  `place_anywhere`). A replace needs a designer-written alternative.
- All three are scored with the same metrics against a reference
  variant.

**The state set *S*** is fixed per game before any candidate is scored,
and is the union of:

- the probe states;
- every reachable state, where exhaustive enumeration is under 10,000
  states (tic-tac-toe, Nim, Corridor);
- otherwise (Breakthrough, Othello, and larger test games), the states of
  200 seeded random games of the unmodified game, plus 50 seeded random
  games of each reference variant, so that the states only a variant
  reaches are included. These are the affected states and boundary
  cases. The bound is cost: one candidate is evaluated in every state of
  *S*, there are up to ~180 candidates per game, and Othello's 62,789
  reachable states take about two minutes per candidate.
- *Since #627 (2026-12-20), for the removal check's full-coverage set:*
  the base games are played to their natural end, and each full
  variant's games stop after 2 x L moves, L the longest base game.
  Until then every random game stopped at 200 plies, a limit that was
  never declared. See "Departures".

Negative controls are the `no_effect` change and the `unchanged` probes.

**Valid intervention rate** = valid / attempted. It is reported
separately from the share of interventions that change behaviour and
the share that reproduce a targeted reference.

**Grouping consistency across equivalent encodings** is extended BCubed
F1 between a method's grouping of the original and its grouping of the
rewrite. Statements are compared through the rewrite's provenance map,
because a rewrite that splits or merges statements changes the count.

### The blind Claude review (subjective, secondary)

Every method's actual grouping of a game is shown to a reviewer. The
reviewer never sees the reference grouping. For every group it gives a
1–5 score for how sensible and readable the group is, with a reason of
at most 20 words. It then scores each grouping as a whole, from 1 to 5.
The review is built to compare methods, and it is still only an
opinion:

- **The same prompt** (`lgref.bench.review.PROMPT`) is used for every
  game and every method.
- **Blind.** One packet per game holds all the groupings, each under a
  neutral label (`G1`, `G2`, ...) in a seeded random order. The packet
  never names a method. Methods whose groupings are identical share one
  label and so get one review. The key from labels to methods is kept
  out of the reviewer's reach until the review is in.
- **The reviewer** is a fresh Claude agent, told to read only the packet
  and nothing else in the repository. It is not the agent that wrote the
  method, but it is the same model family. Of every limitation here,
  this is the one a human review would remove.
- Packets, raw replies and keys are kept in `docs/paper-a/review/`.

## Uncertainty and replication

- **The unit is the game.** Each method is paired with LGREF game by
  game, and the paired difference is reported per game.
- **Intervals.** Means over games carry 95% bootstrap intervals, made by
  resampling games: 10,000 resamples, seeded. With five dev games these
  intervals are wide, and the reports say so rather than narrowing them
  with statements.
- **Seeds.** Louvain, Leiden and the random baselines run on 30 seeds
  (0 to 29). The per-game spread over seeds is reported. Seeds are not
  pooled with games, because more seeds do not mean more games.
- **Dev and test are never pooled.** Every table states which of the
  two sets each row belongs to.

## The experiments

| exp | question | games | stage |
|---|---|---|---|
| 1 | reproduce the prespecified changes; probes for every grouping method | dev, then test | 4, 5 |
| 2 | LGREF against name-token grouping, plain dependency clustering, Louvain with and without the overlap step, Leiden (same graph, objective and overlap step), link communities (same edges), one group per statement, matched-size random groups | dev, then test | 2 builds them, 4 runs them |
| 3 | sensitivity: edge weights, hub filtering, resolution, overlap threshold, each edge type removed; spread over seeds | dev only | 4 |
| 4 | representation invariance: scrambled names, reordered statements, helper extraction and inlining, split or combined definitions, restructured predicates; behaviour preserved, checked exhaustively on small games and by testing on larger ones | dev, then test | 5 |
| 5 | functional interventions against the reference variants over *S*: validity, targeted agreement, failures caused by shared infrastructure | dev, then test | 5 |

Experiments 1–3 on the dev games set the protocol. Then the method is
**frozen**.

## The freeze

Before any test game is written or scored, `docs/paper-a/freeze.md`
records:

- the commit SHA of the frozen method;
- the configuration it runs with: weights, resolution rule, overlap
  threshold, and intervention procedure;
- the date.

After the freeze, nothing in `lgref/identify/` that affects grouping or
intervention changes for Paper A. If a bug is found after the freeze, it
is fixed as a new version. Test games are re-run under both versions,
and both results are reported. A test-game result is never used to
choose anything.

## Results that contradict the plan

A surprising result is first treated as a possible bug: check it
against the bound the rules put on it. If it survives that check, it is
recorded in the results with its explanation. It is not tuned away.

## Reproducing stage 1

```bash
python -m lgref.bench.wellformed othello4 --exhaustive --limit 200000
python -m lgref.bench.wellformed breakthrough5 --games 3000
python -m lgref.bench.annotation          # rewrites the annotation packet
python -m pytest -q lgref/tests/test_paper_a_benchmark.py
python -m lgref.bench.synth               # rewrites the synthetic games
python -m lgref.bench.wellformed kalah_mini --exhaustive   # and so on
python -m lgref.bench.wellformed foxgeese_mini --games 3000
python -m pytest -q lgref/tests/test_paper_a_test_games.py
python -m lgref.bench.wellformed homestead --games 3000   # #491
python -m pytest -q lgref/tests/test_paper_a_large_dev_games.py
```

## Departures

- **2026-11-27 (#358), at the user's instruction.**
  - *Two sets only.* The stage 1 split had four categories: dev,
    dev_family, test_seen and test_fresh. There are now two sets,
    development and test, plus an excluded list. Drop-three and Monty
    Hall move to development, because a choice was made on each before
    Paper A. The other previously seen games move to test. The fresh
    test games are unchanged.
  - *Objective vs subjective metrics, and the blind Claude review.* Both
    sections were added under "Metrics".
  - *Exactness, collateral damage and setup statements.* The two
    counts beside the F1 were added under "Metrics", together with the
    three-kind setup report and LGREF's language verdict scored against
    a provisional reference. These are additions. No existing
    definition changed.
- **2026-11-27 (#363), at the user's instruction.**
  - The full ablation-metric list (1–11) replaces the stage 4
    exactness/collateral counts. Successor atoms were added to the atom
    set, for the `no_flip` reason given above.
  - The closest ablation now excludes inert interventions.
  - Validity now rejects a start state that is already terminal.
  - `verify` now compares GDL-II percepts.
  - Conventions: placement belongs to its piece's group; geometry and
    arithmetic are language. The development reference sheets were
    revised to match.
- **2026-11-27 (#400), at the user's instruction, after the freeze and
  after test results existed.**
  - The fixed-table amendment to metric 11's reference.
  - The remove / relax / replace taxonomy, stated for piece-type
    removal and constant changes. It replaces the "ablation by
    substitution: not built" note.
  - Both are labelled post-freeze. The frozen reference and its numbers
    are kept and reported beside the amended ones.
- No test-game result existed when any of the earlier changes was made.
  Drop-three and Monty Hall have no reference variants, so they enter
  the grouping experiments (2, 3, 4) and the review, not the
  intervention experiments (1, 5).
- **2026-11-27 (#402), at the user's instruction, after test results
  existed.**
  - The per-kind breakdown and the play-out check were added.
  - Exactness, now called "rule changes", stays primary (the user's
    decision).
  - Nothing existing changed.
- **2026-12-05 (#507), at the user's decision, after all test results: the
  human check is a fixed 18-minute check, not full annotation. This entry
  supersedes the 10-minute entry of #496 (PR #497), which no one
  answered.** Full annotation of the 22 games (1,245 statements, several
  hours per person) is not feasible. Each of two people (the user and
  their mentor) answers the same fixed items, about 18 minutes each, on
  small games only (tic-tac-toe, Nim, 3x3 Chomp, the independent
  synthetic game and 3x3 Hex). The items were generated with seed 0 by
  `lgref.bench.human_check` and committed in
  `docs/paper-a/human-check/items.json` **before anyone answered**;
  `lgref/tests/test_paper_a_human_check.py` pins them. Formats, hidden
  fields and the answer format: `docs/paper-a/human-check/README.md`.
  - *The representative V2 build is a generator parameter*
    (`--representative`). The committed items use **V2.2**
    (`lgref_v22`, frozen at the user's approval on 2026-12-07, e5edb3b),
    compared with V2.1 (`lgref_v21_ra`), with its null
    `random_matched_v22`. An earlier draw used V2.1 while V2.2 was still
    in development; nobody answered it. If the user
    adopts a later V2 build (V2.2, or a V2.3 retry), the items are
    regenerated with that representative and recommitted before anyone
    answers; `representative` and `fingerprint` in `items.json` record
    which build they come from.
  - *Part 1, LGREF's groupings (about 10 minutes).* Groups of the
    displayed rule level of the representative, the V2 build before it,
    V1 (`lgref`) and the representative's random null (its own shapes
    re-drawn at random), seed 0, shown blind and shuffled: (a) 8
    coherence ratings, 1-5 (3 representative, 1 earlier V2 build, 2 V1, 2
    random); (b) 6 membership items, yes/no, 4 true members and 2 foils
    from another group; (c) 4 odd-one-out items, 3 with a planted
    intruder and 1 representative group with none ("none" allowed); (d)
    4 pairwise preferences of the representative against V1 (2) and the
    earlier V2 build (2), the representative shown as A in exactly one
    of each pair of items (4, not 3, so that the order is
    balanced; a pair is asked only if its two groupings differ by
    partition in at least max(3 statements, 20% of the smaller
    grouping): of the statements shown in the pair, those whose
    co-members, the other statements of its group, are not the same in
    the two groupings, a statement shown on one side only counting; a
    pure re-grouping counts; a pair whose sides differ in only one or
    two statements shown on one side is named in the analysis as an
    expected harder item); (e) 3 split items, yes/no; (f) 2 optional naming items,
    never scored. A group is asked about when it has 2-11 statements, is
    not the method's setup group and holds a statement the sheet gives a
    rule; a group several methods display counts for each; no group is
    used by two formats.
  - *Part 2, ablation references (about 3 minutes),* from the blind
    full-coverage variants (#505): (g) 3 description checks, "is this a
    correct description of the game WITHOUT rule X?", 2 the variant's own
    summary and 1 foil (another rule's removal); (h) 4 probe items, one
    question each (2 legality with opposite answers, 1 ending, 1 payoff),
    on a position from a variant's own probe, the answer confirmed by the
    engine; "Not sure" is scored apart.
  - *Part 3, reference sheets (about 2 minutes):* (i) 10 items, "does
    statement S belong to rule R?", 7 of the provisional sheet's own
    assignments and 3 foils. Language, setup and `init` statements are
    not asked about.
  - Every item takes an optional free-text comment, read qualitatively
    only. Source, foil and intruder flags, answer keys and side order are
    listed in `hidden_from_annotators` and never shown.
  - *Declared analysis* (also in `items.json`, key `analysis`): foil and
    intruder accuracy as the attention check; mean coherence per source
    (the representative against the earlier V2 build, V1 and random),
    descriptive only; the share of preferences for the representative,
    per comparator, with any side-order effect;
    membership accuracy, true members (endorsement) apart from foils;
    split rate against the sheet; probe accuracy with "Not sure" apart;
    the endorsement rates of the reference sheets (i) and of the ablation
    references (g, h); agreement between the two people as raw agreement
    per format, with Cohen's kappa on the pooled yes/no items (22) and
    weighted kappa on the 8 ratings, with the caveat that so few items
    give a wide interval; naming and comments are never scored.
  - What it can support: endorsement rates of the provisional sheets and
    of the ablation references by two people, with an attention check;
    how two people rated a small sample of the representative's, the
    earlier V2 build's, V1's and random groups, and which grouping of the same rule they preferred; the
    specific groups and references they flagged. It does **not** give
    inter-annotator agreement on whole sheets (BCubed stays scored
    against the provisional sheets), nor a general claim that one method
    is more coherent (2-5 groups per source on five small games), nor
    anything about large games or the test set. The full-annotation
    packets (`docs/paper-a/annotation/`) remain for any later annotator.
  - Part 1 is drawn from the representative's groups as they stood when
    the items were generated (`fingerprint` in `items.json`). If they
    change before anyone answers, the items are regenerated with the one
    command (`python -m lgref.bench.human_check --representative
    <method>`) and recommitted; the pinning test fails until then.
- **2026-12-05 (#491), at the user's decision, after the V1, V2.0 and
  V2.1 freezes and after their test runs.**
  - *The development set grew* from 7 games to 8: Homestead, a large
    game of 303 statements, was added. The user had inspected V2.1 on a
    large held-out game (not one of Paper A's games; it stays unseen)
    and seen one displayed group of 169 of its 597 statements. No
    development game had more than 75 statements, so the development set
    had no large description on which to diagnose that. A second large
    game was drafted and dropped (151 statements, too few).
  - *No frozen number changes.* Every V1, V2.0 and V2.1 result, and
    every table built from them, was measured on the seven games of the
    freezes and stays as it was. Code and tests that reproduce or pin
    those results now name that set explicitly (`catalog.FROZEN_DEV`,
    `catalog.frozen_split`) instead of reading the grown development
    set.
  - *No grouping method was run on Homestead before it was committed.*
    Its reference sheet, kinds, fixed-table verdicts, variants and
    probes were written by Claude from its plain-words rules and are
    provisional, like every other reference.
  - *V2.2, if any, will be designed on development evidence only*,
    including Homestead; the test set is unchanged and still decides
    nothing.
- **2026-12-05 (#505), at the user's decision, after all test results.**
  - *Full reference coverage* was added for the displayed-group
    ablations: one reference removal per rule of every development and
    test game's reference sheet (175 rules: 156 coverage variants, 10
    predeclared alternatives, 19 rules not covered, each with a reason),
    in `lgref/bench/variants_full/`, read only by
    `probes.load_full_variants`.
  - *Written blind*, by a fresh Claude agent that had seen no grouping
    and no result, from the plain-words rules and the game descriptions
    only. Its authoring conditions, conventions and the rules it could
    not cover are recorded in `docs/paper-a/reference-coverage.md`.
  - *The targeted variants and every result that used them are
    unchanged.* A probe expectation `goals` (all of a role's goal
    values, possibly none) was added; no targeted probe uses it. An old
    bug was fixed: a probe could not state or test a fact of no
    arguments; no targeted probe used one, so no state set changes.
- **2026-12-07 (#513), an old bug fixed, after all test results.**
  - *GDL-III positions now carry their play history.* GDL-III answers
    `knows` against the joint moves played so far, not against the
    state, but the benchmark handled positions as bare states:
    - `wellformed.at` set only the state;
    - `walk` reused one game for all its random games, so the history
      grew across games;
    - `check`, `behaviour` and the probes evaluated knowledge at an
      empty history.
  - Knowledge in Muddy Children, Cheryl's Birthday and Russian Cards
    was therefore read against the wrong play.
  - *The fix.* A GDL-III position is now `wellformed.Position`: the
    facts plus the history, with the history counted in equality.
    `at` sets the history (the empty one for a bare state such as a
    probe's), `successor` and `walk` return positions, and each random
    game starts fresh. The rewrite check renames the history with the
    facts.
  - *GDL-I and GDL-II are unchanged.* Their positions stay plain
    frozensets, and their state sets and behaviour are byte-identical
    (checked on five games).
  - *What it touches.* Only measurements that read behaviour on the
    three GDL-III test games. They have no targeted variants, so
    Experiments 1, 5 and 10 and the play-outs never measured them. The
    displayed-group removals (full coverage, #505) did, for every
    version. The reference cache keys include these sources, so no
    stale row is reused. Groupings, consistency and BCubed do not read
    behaviour and do not change.
- **2026-12-08, six held-out games added, after every V2.x test
  result.**
  - *Why.* The 15 test games have been seen: every V2.x result on them
    is known, and V2.3 is being developed after those results. The
    paper discloses this. The user decided (finish plan, decision
    1.2(b)) to add six new games, never grouped by any method, as a
    clean final test.
  - *What.* A third set, `heldout`, of six games (see "The held-out
    games"). The development and test sets do not change.
  - *Blindness.* A guard refuses every grouping method on them until
    the declared final run after V2.3's freeze; their reference sheets
    and full-coverage removals are written by a fresh blind agent.
    Their results are reported separately, never pooled with test.
- **2026-12-08 (#526), finish plan step 3a, at the user's decision.**
  - *Five representation rewrites* were added to the behaviour-preserving
    rewrites, in their own list (`rewrites.REPRESENTATION_REWRITES`):
    - the successor-relation form (every transition as
      `after(F, ROLE, MOVE)`, with `next` bridged);
    - a duplicated successor block (the transitions kept as written,
      plus an unused candidate-turn copy);
    - `next` through a helper, and `legal` through a helper;
    - the argument order of move-reading helpers, reversed.
  - Each is checked exact by `rewrites.verify`: exhaustively on the
    small games, on played states elsewhere.
  - Plumbing (the bridge, the call stubs) is tied to no original
    statement, so it never pulls groups together.
  - *The six rewrites of Experiment 4 are unchanged*, and so is every
    saved run. Experiment 4 takes the new rewrites only when asked
    (`--rewrites representation` or `all`).
  - They measure a defect the user found on 2026-12-08: groupings that
    change when the same game is written differently. They are a
    development measurement for V2.3, not a result of any frozen
    version.
- **2026-12-08 (#535), blind rewrites for the invariance test.**
  - *Five more behaviour-preserving rewrite families* were added in their
    own list (`rewrites.BLIND_REWRITES`, table `BLIND_FUNCTIONS`):
    - `case_split`: a rule that reads a small fixed table (a predicate
      defined only by ground facts, at most 8) becomes one rule per fact;
    - `unfold_cases`: a call to a helper with two to 8 definitions is
      unfolded into one copy of the caller per definition;
    - `implied_legal`: beside every `does(R, M)`, the implied condition
      `legal(R, M)`;
    - `keyword_reads`: every `true` and `does` read goes through a
      one-line helper (`holds`, `played`);
    - `share_condition`: a condition written in two or more rules moves
      into one helper that all of them call.
  - *Written blind*, by a fresh Claude agent that had seen no grouping,
    not the method, and no result, from GDL keywords and rule shapes
    only. Only `rewrites.py` and section 3a of the finish plan were read
    for the task.
  - Each is checked exact by `rewrites.verify` on all eight development
    games: on every reachable state of tic-tac-toe, Nim, Corridor,
    drop-three and Monty Hall, and on the states of 200 seeded random
    games of Breakthrough, Othello and Homestead; also on played states
    of seven hidden-information and larger test games (behaviour only).
    A deliberately broken version of each is caught. Plumbing (the
    helpers of `keyword_reads` and `share_condition`) has empty
    provenance.
  - Two defects were found and fixed while writing them, before
    anything was committed: `unfold_cases` dropped a helper still called
    by another helper's kept definition (found on Homestead), and
    `keyword_reads` routed a fluent of no arguments through a variable,
    which the engine holds differently (found on Kuhn poker; the Leduc
    case of `_after_rule`).
  - `REWRITES`, `REPRESENTATION_REWRITES` and `FUNCTIONS` are unchanged,
    so nothing that iterates them runs the new families unasked; no
    grouping method was run with them.
- **2026-12-14 (#559), the excluded games join development, at the
  user's instruction.**
  - *What.* 3x4 Breakthrough, Kriegspiel tic-tac-toe and Kriegspiel
    5,5,4 move from `excluded` to `dev`. They had been excluded because
    each is in the family of a dev game; that keeps them out of test,
    not out of development. The test and held-out sets do not change.
  - *Recorded results are unchanged.* Every run on the development set
    before this date covers `catalog.DEV_BEFORE_559` (the eight games),
    and the tests that pin those runs say so.
  - *References.* Written blind, as above; LGREF and the other methods
    may run on these games from now on, as on any development game.
- **2026-12-14 (#567), targeted changes for the hidden-information
  games, at the user's decision.**
  - *What.* Two targeted changes each for Kriegspiel tic-tac-toe,
    Kriegspiel 5,5,4, Monty Hall and drop-three (development) and for
    muddy children, Kuhn poker, Leduc hold'em, Russian cards and
    Cheryl's birthday (test): 18 changes, ADDED AFTER THE V1-V2.2
    FREEZES and written blind (see "Targeted changes for the
    hidden-information games").
  - *Why.* As many games as possible in Experiment 1. The earlier
    absence was a precedent, not a limit. The changes were written
    before #565 made percepts behaviour; none edits a `sees` rule and
    each changes the state behaviour, so none acts only through `sees`.
    Percept-only targeted changes are left to a later issue.
  - *Results.* No method was run on them in this change. The frozen
    methods' Experiment 1 is rerun on these variants only and reported
    as post-freeze; the declaration's counts (10 test games with
    variants, 20 targeted test rules, 12 development rules) describe
    its own time and are kept.
- **2026-12-14 (#578), at the user's decision: batch 3 of development
  games, before V2.3's development verdict.**
  - *The development set grew* from 11 games to 18: connect_four,
    drop_shogi_mini, dobutsu_shogi, race_dice, tricks_mini,
    light_cycles_3p and peg_solitaire (see "The development games of
    batch 3"). Connect Four is in drop-three's family, which was already
    in development; Dobutsu shogi is in the small drop shogi's.
  - *Real games, real names (the user's decision of 2026-12-15).* A
    real game is encoded with its real rules, name and component names;
    our own designs keep generic names that borrow no product's name.
    The first drafts' names gravity_four and tron_3p became connect_four
    and light_cycles_3p before anything was committed; Dobutsu shogi was
    added then. Its threefold-repetition draw follows the published
    rules as commonly stated; the primary source could not be checked.
  - *No recorded number changes.* Records made before #559 cover
    `catalog.DEV_BEFORE_559`, and the tests that pin them name it;
    `catalog.DEV_BEFORE_578` is the set just before batch 3.
  - *No grouping method was run on these games before they were
    committed.* Their references are provisional, like every other.
  - *Design changes approved before writing:* peg solitaire uses the
    33-hole English cross, since the 21-hole cross first proposed cannot
    be reduced to one peg from any starting hole (exhaustive search).

- **2026-12-14 (#560), six more held-out games, at the user's
  instruction.**
  - *What.* A second batch of six held-out games in the same set (see
    "The held-out games, second batch"). The development and test sets
    do not change.
  - *Blindness.* The guard refuses every grouping method on all twelve
    until the declared final run. The second batch's references were
    written by the games' author, blind to groupings and results, not by
    a second agent.

- **2026-12-14 (#565), at the user's instruction: percepts are behaviour.**
  Declared before the code.
  - *The gap.* The atom set (legal, next, terminal, goal) never held
    GDL-II percepts. A change to what a player is TOLD (a `sees` rule)
    changed no atom, so it looked like no change at all. Such a change is
    a rule change: what a player knows changes how the game is played.
    It is why every hidden-information sheet marks its `seeing` rule
    "not covered".
  - *The correction.* A fifth atom kind:
    `sees(s, joint, role)` = the set of percepts `role` receives when
    `joint` is played at s. It is evaluated exactly where `next` is: at
    every non-terminal state of S, for every joint move, and compared on
    joint moves that are legal in every description compared, as `next`
    is. A description with no percept for such a move tells the
    player nothing there (the empty set), so removing a `sees` rule is
    visible. In the ablation metrics a percept atom names its action as
    a successor atom does. Nothing else in the atom set, in S or in any metric's definition
    changes. Games without `sees` get no percept atoms, so all their
    results are unchanged.
  - *Old results.* Every version (V1, the baselines, V2.0, V2.1, V2.2,
    V2.3) is rescored on the games with `sees`. Old and new numbers are
    reported side by side, labelled as a measurement correction. The old
    numbers stay in the record.
  - *What it allows.* Targeted changes may now change percepts only, and
    `seeing` rules become coverable.
  - *The remaining limit.* GDL-III `knows` depends on the play history.
    Positions reached in play carry it (#513), but probe states carry an
    empty history, so a `knows`-only change is visible only at the
    states play reaches.
- **2026-12-15 (#588), at the user's decision: two test games added
  after the V1-V2.2 freezes.**
  - *What.* checkers_8x8 (English draughts) and holdem_mini, relatives of
    checkers_4x4 and Leduc hold'em, join the test set by the family rule
    (see "Test games added after the V1-V2.2 freezes").
  - *No recorded number changes.* Every recorded test-set run covers the
    fifteen games of `catalog.TEST_BEFORE_588`; `catalog.frozen_split`
    returns them, and the tests that pin records name them.
  - *Results.* The frozen versions' results on the two games are run
    and reported post-freeze, never pooled silently with the frozen
    numbers.
- **2026-12-15 (#584), seven more held-out games (batch 3), at the
  user's decision.**
  - *What.* A third batch of seven held-out games in the same set
    (`catalog.HELDOUT_BATCH_3`; see "The held-out games, batch 3"):
    real games under their real names and rules, mini versions where
    the full game is too large. The development and test sets do not
    change.
  - *Blindness.* Each game is fingerprinted in the guard
    (`lgref/identify/heldout_fingerprints.json`), which refuses every
    grouping method on all nineteen held-out games until the declared
    final run. No grouping method was run on them. Their references
    were written by the games' author, blind to groupings and results,
    not by a second agent, as for the second batch.
  - *No recorded number changes.* No record covers a held-out game.

- **2026-12-14 (#575), no artificial limits, at the user's decision.**
  - *The rule.* A game ends only by its own natural rules. A limit added
    only to force an end is a cap: it cuts the game off. Fixed-length
    structure that IS the game (Homestead's seasons, a fixed hand of
    cards, Mastermind's rows) stays.
  - *Held-out (before any held-out run):* Lights Out loses its six-press
    budget (classic Lights Out has none; every 3x3 panel can be put out,
    so play ends with probability one); snakes and ladders loses its
    twenty-turn draw (every reachable square can still reach 9). Their
    sheets and full-coverage removals were revised by Claude, not their
    original blind author: the limit's rule and every edit and probe
    that relied on it are gone; nothing else changed.
  - *Test (measured by frozen versions):* checkers' 16-turn draw is
    replaced by draughts' threefold-repetition draw, with the record of
    positions in the state (cleared by a capture or a man's step, so
    every game is finite); skirmish loses its eight-turn draw (it has no
    draw rule; an ending is reachable from every one of its 108,992
    states); fox and geese loses the fox's 20-turn win. Without it 52 of its
    37,733 reachable states could never end (three geese on the far
    row, the fox below them), so the traditional rule "the fox wins
    when the geese can no longer trap him" was written in, as: every
    goose left stands on the far row. It holds in 106 non-terminal
    states, in none of which a geese win is reachable: the 52 dead ones,
    and 54 whose only reachable ending is a fox win anyway, so no
    outcome changes; the fox's goal values are those of any fox win
    (100, the geese 0). Every game now ends.
    The frozen versions are rerun on the changed games and reported
    next to the old numbers, labelled post-freeze.
  - *Old records stay reproducible.* No recorded number changes. Each
    changed game's description, sheet, variants, kinds and fixed-table
    entries are kept as they were, under `lgref/bench/frozen/before575/`
    (one mapping, `catalog.FROZEN_COPIES`), and code that reproduces a
    record made before #575 reads them under `catalog.as_of('before575')`:
    the V2.1 and V2.2 snapshots and the V2.0/V2.1 review groupings. The
    held-out guard refuses both the current and the frozen copies of the
    held-out games (`lgref/tests/test_paper_a_frozen_copies.py`).
  - *Measured lengths* (1,000 random games each, every game to its
    natural end): Lights Out median 385 presses, longest 4,678; snakes
    median 10 plies, longest 62; checkers median 6, longest 34;
    skirmish median 16, longest 121; fox and geese median 34, longest
    152.

- **2026-12-15 (#579), an old bug fixed, at the user's decision.**
  - *The bug.* Standard GDL requires every role to have exactly one goal
    value in every terminal state. Tic-tac-toe, Nim, Corridor and
    drop-three gave the loser no goal value (tic-tac-toe and drop-three
    also gave neither player one on a full board); the engine read a
    missing value as 0 and `wellformed.check` tolerated it, so nothing
    flagged it. Found by a scan of every game while building batch 3.
  - *The fix.* The missing goal values were added at the end of each
    description, so no earlier statement moves: tic-tac-toe
    `goal(oplayer,0) :- line(x)`, `goal(xplayer,0) :- line(o)`,
    `goal(P,50) :- role(P) & ~open & ~line(x) & ~line(o)`; Nim
    `goal(P,0) :- empty_pile & role(P) & ~true(control(P))`; Corridor
    `goal(P,0) :- home(Q) & role(P) & distinct(P,Q)`; drop-three
    `goal(yellow,0) :- line(r)`, `goal(red,0) :- line(y)`,
    `goal(P,50) :- role(P) & ~open & ~line(r) & ~line(y)`. Every score
    already given is unchanged on every reachable state (checked
    exhaustively); the new statements are in each sheet's ending rule,
    and the removals of the ending (and Nim's targeted
    `last_taker_wins`, whose loser rule is turned round with its winner
    rule) remove or change them too. No other edit.
  - *3x4 Breakthrough and skirmish* had the same defect; they were fixed
    the same way by #603, after #568 and #577 had landed (next entry).
  - *Results.* The frozen versions' results on these games are rerun on
    the fixed descriptions and reported next to the old numbers.
  - *Old records stay reproducible (stage 'before579').* No recorded
    number changes. As for #575, each fixed game's description, sheet,
    variants, kinds and fixed-table entries are kept as they were, under
    `lgref/bench/frozen/before579/` (`catalog.FROZEN_COPIES`). The code
    that reproduces a record made before both changes reads every frozen
    copy, `catalog.as_of(*catalog.ALL_STAGES)`: the V2.1 and V2.2
    snapshots, the V2.0/V2.1 review groupings and the human-check items.
    `as_of` takes several stages; a game frozen at more than one stage in
    force reads its earliest copy. The metric-11 rows of these four games
    are the same on the old and the fixed descriptions, so that table
    keeps reading 'before575' alone
    (`lgref/tests/test_paper_a_frozen_copies_579.py`).
  - *Not changed here:* `behaviour.validity`'s `_defects` checks only for
    two goal values, not for none. Adding that check would change which
    interventions count as valid, so it is a separate, declared
    measurement decision for later.

- **2026-12-16 (#603), the #579 fix for 3x4 Breakthrough and skirmish,
  at the user's decision.**
  - *The fix.* As in #579, the missing goal values are appended at the
    end of each description: 3x4 Breakthrough
    `goal(P,0) :- arrived(Q) & opponent(P,Q)` (in the far-row rule) and
    `goal(P,0) :- blocked(P)` (in the no-move rule); skirmish
    `goal(P,0) :- guardless(P)` (in the ending rule). Every score already
    given is unchanged on every reachable state (checked exhaustively, in
    `lgref/tests/test_paper_a_goal_values.py`). The full-coverage ending
    removals, and 3x4 Breakthrough's targeted `no_far_row_win`, remove
    the new statements with their rules; that variant's stuck-player
    probe now reads the loser's 0. The plain-Python simulators of both
    games give the loser 0 too. The #559 test that recorded the defect
    (the stuck 3x4 Breakthrough player had no goal value) now pins the 0
    (`test_breakthrough_the_loser_has_goal_value_0`). No other edit.
  - *Records.* 3x4 Breakthrough has no recorded number (a development
    game since #559; nothing has been run on it). Every recorded
    skirmish number (the V1-V2.2 test-set runs and the metric-11 rows)
    was made before #575 and reads the frozen copy under
    `catalog.as_of('before575')`, which keeps the old description, so no
    new frozen stage is needed and no recorded number changes (tested).
    The frozen versions' reruns on skirmish use the fixed description.
- **2026-12-19 (#615), at the user's decision: the removal check's main measure is "touching".**
  - *When.* Chosen after the development results of the V2.3 final run (`final-run-results.md`)
    were seen, before the V2.3 freeze, and before any held-out or test-set grouping was made.
  - *What.* Per reference rule, only valid displayed-group removals that touch at least one of
    the rule's statements count. A version with such a removal beats a version without one; two
    matches compare by exactness, as before. Rules with no match on either side are ties. The
    scorer is `lgref.bench.removal_touching`; the strictly-better verdict uses it through
    `lgref.bench.final_verdict`.
  - *Variations reported beside it:*
    - `touching_cov` (coverage of the rule first, then exactness), which replaces the
      coverage-corrected D(b);
    - D(b) itself, for reference;
    - `jaccard` and `edit_jaccard`.
  - *#551's equal-count check* is scored with touching too: K1 pairwise is the main result, K2
    smallest the variation.
  - *Why* (#613, `issue-613-steps-0-2.md`). Under D(b), a rule's closest valid removal often
    touches none of the rule (on homestead, for 41 of 45 rules with V0 and 40 with V2.1). Its
    value is then the rule's whole shortfall plus that removal's own collateral. So the verdict
    reduces to which version owns the least harmful group, and one small group decides whole
    blocks of rules. That is also why the equal-count check reversed against V0 and V2.1.
  - *Records.* Every recorded D(b) number stays as written and is labelled D(b). The V2.3 final
    run's tables are rescored from the same records (`runs/final_touching/`).
- **2026-12-20 (#627), at the user's decision: the removal check's random games.**
  - *What was wrong.* For a game with more than 10,000 reachable states, the removal check's
    state set (`v22_display.full_state_set`) is built from 200 random games of the game and 50
    of each full-coverage removal. All of them stopped at 200 plies, `wellformed.walk`'s
    default. The limit was never declared. On the development games it cut 16 of race_dice's
    200 base games; on the held-out games it would cut most of Yahtzee's, Monopoly's and about
    half of gardner_minichess's.
  - *The sampler now.* The 200 base games (seed 0) are played to their natural end: no limit.
    Every base game of every development game ends (checked for all 12 games built from random
    games). L is the longest of them, in moves. Each full variant's 50 games (seed 1) may never
    end, so they stop after 2 x L moves (`v22_display.VARIANT_STOP`); a game whose terminal
    state comes by then ends naturally. The state set's description (`state_set` in the
    records) names L, the stop and how many variant games ended.
  - *The stop, from development evidence* (`issue-627-sampler-streaming.md`, section 2;
    `lgref.bench.variant_stop`). Multipliers 1, 2, 4, 8 and 32 were compared on every
    development game built from random games:
    - eight games settle by 2x: a longer stop adds no state and no natural ending;
    - on homestead, drop_shogi_mini, dobutsu_shogi and light_cycles_3p the state set keeps
      growing with the stop (homestead 30,064 states at 2x, 83,238 at 32x), and a few variant
      games end very late (homestead 730 moves, about 30 L; drop_shogi_mini 2,362);
    - of the variant games that end by 32x, 2x lets 94.4% (homestead), 92.9%
      (drop_shogi_mini) and 98.7% (dobutsu_shogi) end, and all of them in the other games;
    - the removal check's verdicts did not move with the stop where it was measured:
      race_dice has the same state set at every multiplier, and on light_cycles_3p (976 to
      2,410 states from 1x to 4x, 6,667 at the old sampler) V2.3's wins, ties and losses
      against every version, and every rule's outcome, are the same at 1x, 2x and 4x and in
      the recorded run, under touching and under D(b).
    So 2x was kept: the cheapest stop at which most games settle, with no measured effect on
    a verdict. Homestead's, drop_shogi_mini's and dobutsu_shogi's verdicts were not measured
    at other stops.
  - *Streaming.* The reference side and each removal's evaluation are computed in chunks of
    2,000 states (`v22_display._StreamRefs`, `evaluate_stream`), and the state set itself is
    written to disk in sorted runs (`full_state_chunks`). Every atom is keyed by its state, and
    every number of a removal's row is a count, a union or a first element over atoms, so the
    rows are the same as before, only memory and time change. Tested equal to the in-memory
    code on hand-built removals and on development games (`issue-627-sampler-streaming.md`,
    section 3).
  - *Records.* Every recorded number stays as written. Records made before this change read the
    old sampler under `catalog.as_of('before627')` (a stage with no game files; it is in
    `ALL_STAGES`), and the reference cache key names the sampler. The new sampler changes the
    state set, against every record so far, on race_dice, homestead (47,231 states to 30,064),
    drop_shogi_mini (22,450 to 20,368), dobutsu_shogi (10,084 to 9,556), light_cycles_3p
    (6,667 to 1,551) and kriegtictactoe (2,896 to 2,895).
  - *Not changed here:* the targeted experiments' state set (`behaviour.state_set`) and the 40
    own-play games of `behaviour.validity` still stopped at 200 plies; #630 (next entry)
    removes those limits too.
- **2026-12-20 (#630), at the user's decision: no 200-ply limit left in the targeted state set
  or in the validity check's own play.**
  - *The targeted experiments' state set* (`behaviour.state_set`, Experiment 1 and the rewrite
    check) uses the removal check's sampler (#627): its 200 base games play to their natural
    end, and each targeted variant's 50 games stop after 2 x L moves.
  - *The validity check's own play.* A candidate is valid only if 40 random games of the
    candidate itself (seed 7) meet no defect. A candidate is a description with a rule
    removed, and may never end, so its games need a stop: they stop after 4 x L moves, L the
    longest of the BASE description's 200 random games played to their natural end
    (`behaviour.own_play_stop`, `OWN_PLAY_STOP = 4`). This is a variant stop, not a cap: the
    base games, the real game, are never cut. A rewritten description's candidates use the
    original description's L, so an equivalent rewrite cannot move the stop.
  - *Why 4 x L* (`issue-630-own-play-stop.md`, decided 2026-12-21 from the evidence). The
    removal check's rows were judged at own-play stops of 2, 4, 8 and 32 x L and
    max(200, 2 x L) on the development games. 4 is the smallest multiplier at which every
    measured validity verdict, and every touching and D(b) rule outcome, settled. At 2 x L,
    three of homestead's removals missed a defect that comes later in their own games, and
    one rule's outcome moved. Disclosed: race_dice was measured up to 8 x L.
    drop_shogi_mini was measured only at 2 x L and 4 x L, where its verdicts matched the old
    200 plies on all 341 rows, because higher stops ran out of memory.
  - *Records at 4 x L* (`issue-630-records.md`). Against the old 200 plies, no development
    removal-check, #551 or Experiment 1 row changes its validity. One homestead Experiment 1
    row stays invalid with a different defect named. kriegtictactoe's targeted state set
    loses one state, which no final-run record uses.
  - *A missing stop is an error.* The stop travels with the base description's behaviour;
    if no stop is known and no old stage is in force, the validity check raises instead of
    falling back to 200 plies.
  - *Records.* Every recorded number stays as written: records made before this change read
    the old limits under `catalog.as_of('before630')` (a stage with no game files, in
    `ALL_STAGES`; `'before627'` implies it). Which development records change is listed in
    `issue-630-records.md`.
- **2026-12-20 (#632), an old bug fixed, at the user's decision: the pair check counts every pair of overlapping groups.**
  - *When.* Found by the equal-count investigation, before the V2.3 freeze and before any
    held-out or test-set grouping was made.
  - *What was wrong.* `final_verdict.pair_check` gave each statement one group only, the last
    one listed. V0's and V1's groupings overlap (5 to 81 statements per game), so most of their
    co-grouped pairs were never counted. On homestead V0 was scored 61 right and 1,457 wrong
    pairs; its groups hold 183 right and 4,455 wrong. The bug dates from the scorer's first
    version.
  - *What changed.* A pair now counts, once, if its two statements share at least one group.
    The count before #632 is kept beside it as `pairs_last_group` and gets its own table.
  - *Effect on the development results* (`runs/final_12j_pairs632/`, the same records rescored).
    No strict verdict changes. One net-pairs variation changes: tictactoe against V1 goes from
    "loses" to "strictly better". Only V0's and V1's counts change. The old count reproduces
    `runs/final_12j/` exactly, and those files stay as written.
- **2026-12-21 (#631), at the user's decision: fewer whole games for removal checks that would
  take too long. Declared before any held-out or test-set removal check.**
  - *Why.* At #627's sampler (200 base games, 50 per full variant), Monopoly's removal check
    would take about six days for its reference side alone (about 3.4 million states, 5.8 ms
    per state per behaviour; measured with code that groups nothing,
    `issue-627-sampler-streaming.md`, section 4).
  - *The rule.* A game in `v22_display.FEWER_GAMES` builds its removal-check state set from
    the first 25 base games (seed 0) and the first 6 games of each full variant (seed 1)
    (`FEWER_COUNTS`), one eighth of 200 and 50: the same seeded games, fewer of them. Each
    base game is still played to its natural end and each variant game to the 2 x L stop, L
    the longest of the 25 base games. No game is cut.
  - *Evidence* (development games only, `issue-631-fewer-games.md`, section 3). On nine dev
    games (light_cycles_3p, kriegtictactoe, othello4, tricks_mini, peg_solitaire,
    breakthrough5, connect_four, kriegmnk_5_5_4 and race_dice), V2.3's removal check against
    the six versions was rerun at 200/50, 100/25, 50/12, 25/6 and 12/3 games. Under touching
    (the main measure), no rule's outcome changed on any game down to 25/6. At 12/3,
    race_dice's touching changed on one rule. Under D(b), for reference, one race_dice rule
    changed, at both 50/12 and 25/6. So 25/6 is the smallest tested count at which the main
    measure did not move.
  - *Which games: the cost bound is 24 hours* (decided 2026-12-21). A game is listed when its
    full removal check (200/50), estimated from cost probes that group nothing, would take
    more than 24 hours. That is about homestead's cost (24 h of removals in the dev final run),
    the longest development game, so no listed game would have cost less than a development
    game that was run in full. The estimates (`issue-631-fewer-games.md`, section 4):
    property_mini 46-59 h, gardner_minichess 48-63 h, yahtzee 35-46 h. **These three are
    listed** and run at 25/6. **Monopoly** (about 4,300 h; still about 550 h at 25/6) is over
    the bound too but is **not listed yet**: its treatment is held for the user's decision.
  - **User decision, 2026-12-22: 25 base games and 1 per full variant** for the three listed
    games ("You can do 25 + 1 per rule, and also run all 3 at once if possible"), so the run
    ends by the 23rd. `FEWER_COUNTS = (25, 1)`. Evidence: at 25/1 (and at 25/0) no touching
    verdict moved on any of the nine development games (`runs/games_631`, commit 712ada1).
    That evidence is under touching; it was not rechecked under working_first (#638), because
    the `runs/games_631` records keep only the scores, not the removal rows, and rerunning the
    nine games would take hours. Monopoly has no removal check (#644).

- **2026-12-21 (#638), the user's decisions: the verdict rule and the deletion test.**
  - *When.* Decided after the development results and the equal-count investigation
    (`eqcount-validity-results.md`, `eqcount-fix-candidates.md`, on branch
    `claude/eqcount-validity`). This came before the V2.3 freeze and before any held-out or
    test-set grouping was made.
  - *The deletion test (removal check), measure `working_first`.* For each reference rule, each
    version's best match is chosen and compared like this:
    - its closest removal that touches the rule and leaves a working game, if it has one;
    - otherwise its closest such removal that does not leave a working game;
    - either way, the removal must change the game closer to the rule's real change than removing
      nothing would;
    - the two versions' best matches are then compared by closeness alone.
  - *Why.* Requiring a working game rewarded many small groups for their own sake. Small groups
    leave a working game more often: 34% of one-statement removals do, against 9% for 17 or
    more statements. Arbitrary splits of the reference sheet's own grouping beat it (110 rules to
    55). On the known-answer tests, `working_first` prefers the sheet's grouping in all three
    directions:
    - against arbitrary splits, 130 runs to 13;
    - against random merges, 122 to 0;
    - against same-size reshuffles, 123 to 3.
    Ranking working matches first brought the bias back (64 runs to 84 against splits).
  - *The verdict.* "Strictly better" means winning at least one, and losing none, of the deletion
    test, invariance, and one-statement groups.
  - *Side results*, reported but outside the verdict, because they rest on how one person's
    reference sheet splits the lines into rules:
    - Experiment 1 (agreement with the sheet);
    - the pair check (net totals against V0, V1 and V2.0; the strict rule against later versions);
    - #551's equal-count check (merging damages the finer grouping even when it is the sheet's own).
    The verdict as scored before #638 is kept beside the new one.
  - *Monopoly.* Its deletion test would take about 100 hours even at 25 sample games, so it gets
    the other tests only.
  - *Records.* Records now store each reference change's size. For the 18 dev records made
    before this, `runs/reference_sizes_dev.json` holds the sizes, taken from the final run's
    cached reference sides. No recorded number changes.
  - *Effect on the development results* (V2.3 as 12k, `runs/final_12k_verdict638/`):
    - against V0, V1, V2.0 and V2.1, V2.3 is strictly better on 6, 7, 2 and 11 games (before:
      0, 0, 0 and 1);
    - against V2.2, C3F, 12i and 12j, nothing changes;
    - every remaining loss to V0, V1 and V2.0 comes from the deletion test, by 1 to 5 rules in a
      game. A single lost rule is a loss for the game.
- **2026-12-21 (#644), the user's decision: Monopoly has no removal check.** The user decided "Do
  other tests only" for Monopoly (2026-12-21). Its removal check would take about 100 hours even
  at 25 sample games (#631's cost model), so it is not run.
  - *What is skipped.* The removal check and everything built from its rows: the #551
    equal-count records and validity. `v22_display.NO_REMOVAL_GAMES = ('monopoly',)` is the one
    list. `v22_display.run`, `v22_display.game_rows` and `equal_count.run` refuse a listed game
    before any grouping, with a message naming #644.
  - *What still runs.* Invariance, the pair check (a side result), one-statement groups,
    Experiment 2 and the snapshot. `lgref.bench.run_stages` gives each test and held-out game's
    stages; Monopoly's are invariance, Experiment 2 and the snapshot.
  - *Scoring.* For a listed game `final_verdict` reads no removal, #551 or validity record. Its
    verdict is decided by invariance and one-statement groups. The removal part is not
    measured, so it neither wins nor loses. Invariance is measured only against frozen V2.2 and
    C3F, so against V0, V1, V2.0 and V2.1 Monopoly's verdict would rest on one-statement groups
    alone. **User decision, 2026-12-22, "Add the rewording test":** on Monopoly only, invariance
    (the same 17 rewrites × 5 seeds) also runs for V0, V1, V2.0 and V2.1, so its verdict against
    every version has two parts, invariance and one-statement groups
    (`final_verdict.inv_versions`, `run_stages.invariance_methods`). Other games are unchanged.
    A compared version missing from an invariance record is an error, not noise.
  - *Measured cost of the extra invariance* (`tools/plan/time_inv_644.py`,
    `runs/inv644_timing_royal776.jsonl`). Monopoly itself cannot be grouped before the freeze
    (the held-out guard), so one cell (the original and the `duplicate` rewrite, which adds
    statements, seed 0) was timed on Royal Chess's 776-statement description, the nearest in size
    to Monopoly's 796. Original / rewrite grouping: V0 1.2 s / 2.3 s, V1 1.1 / 2.2, V2.0 19.3 /
    41.9, V2.1 21.0 / 42.4; peak memory 0.12-0.19 GB. Projected to 5 seeds × (1 original + 17
    rewrites): V0 about 3 minutes, V1 about 3, V2.0 about 61, V2.1 about 62, about 2.2 hours in
    all. This is an estimate from a stand-in game, not a Monopoly measurement.
    The removal, #551 and validity cells read "not measured", Monopoly is left out of those
    totals, and a line under the verdict table says so. The invariance table has its extra
    columns ("-" for the other games) and a footnote. Any other game with no removal records
    is still an error.
  - *Effect on recorded numbers.* None. No development game is listed, and the dev tables are
    remade byte for byte (`test_dev_tables_are_unchanged`).
- **2026-12-22 to 12-25 (#653), the user's decision: V2.3 was reopened after its first freeze.** V2.3 was frozen as 12k at
  e3e9d35 on 2026-12-22. The rule was that any later change would be V2.4. The user judged that decisions depending on
  statement order were an unresolved defect of V2.3 and had to be corrected inside it.
  - *What changed.* First the decisions that depended on order, names or an arbitrary pick; then, on 12-24 and 12-25, how
    statements about one move, shared rules, endings, records and large tables are grouped. The later changes go beyond the
    defect that justified the reopening. See `lgref-v23-declaration.md`, "Amendment 12l", and `runs/final_screen/README.md`.
  - *What had been seen.* No test-set or held-out result of the runs at e3e9d35, only step names, times and row counts.
  - *What is reported.* Both versions, 12k and the final V2.3, on the development, test and held-out games. Records of
    V0 to V2.2, C3F and 12k are kept only where their groups are shown to be the same at the new commit.
  - *Seeds.* The deletion test keeps its declared seed 0. It was also run at seeds 1 to 4 on the development games, and both
    are reported, because older versions' groups change with the seed on some games (`runs/final_screen/README.md`).
- **2026-12-26 and 12-27 (#648, #660), the user's decision: the freeze of 2026-12-26 was lifted.** V2.3 was frozen a second time on
  2026-12-26 at 06:20 (ad43cf8, method 4706df0) and unfrozen at 12:23, before any test or held-out result was read, because weaknesses had been
  noted without looking for their cause.
  - *What had been seen.* On 2026-12-26, 12:07 to 12:17, while the second freeze stood, a trial step was run on the test and held-out games to ask one thing: do the groups change, yes or no. No sheet and no result was opened, and nothing was chosen by it. After 12:23 no V2.3 was
    run on them.
  - *What changed.* Pieces 12, 14 to 23 and the evidence: `runs/unexamined/README.md`; what speaks against them: `lgref-v23-declaration.md`.
  - *A fault in the rewording test*, found on 12-27: four rewordings wrote calls without arguments in a way that V1 to V2.2, C3F and 12k
    overlook, so these versions scored too low. Rewordings are now read back from their text. Development scores of the older versions were measured
    again; their test and held-out rewording runs are repeated for these four rewordings before anything is scored.
- **2026-12-27 (#663), the user's decision: nine game files repaired before the freeze.** GDL requires that every variable of a rule has a
  positive condition that gives it a value (Ruan and Thielscher 2012, Definition 1, after Love and others 2006). 13 statements of corridor, othello4,
  drop_shogi_mini, dobutsu_shogi (development), skirmish, dotsboxes_2x2 (test), liarsdice_mini, property_mini and monopoly (held-out) had a variable without
  one, and property_mini's `lines` depended on its own denial. The user found the first such rule, in Royal Chess; no check of ours had.
  - *What changed.* A range is named, or "nobody has ..." asks a helper that says "somebody has ...". Moves, successors, messages, endings and payoffs are the
    same on every state compared: all states of corridor and liarsdice_mini, random games to their end on the others. Two reference removals were repaired too.
  - *Records.* The old files, sheets and removals are kept as stage `before663` (`catalog.as_of`). Every version is measured again on the nine games; no
    test or held-out result had been read.
  - *A tenth file, pig_dice (held-out), the user's decision of the same day.* It was valid GDL, but no message announced a hold, so a player could not know
    whose turn it was. One statement was added, `sees(P,held) :- opponent(P,Q) & does(Q,hold)` (55 statements instead of 54), under the sheet's rule
    `seeing`. Moves, successors, ending and payoffs are the same in all 910 positions. Every version is measured again on it; no result of it had been
    read, and V2.3 had not been grouped on the new text. `lgref/bench/knows_moves.py` now checks that a player can always tell their own legal moves. Until 12-28 it skipped property_mini (held-out),
    which had chance and sent no message at all. By the user's decision of 12-28 it has monopoly's line, `sees(P,did(Q,M)) :- player(P) & does(Q,M)`
    (223 statements), under a new rule `seeing` of its sheet; play is the same, and every version is measured again on it, no result having been read.
    Of the 22 games with chance or messages, 20 pass it (pig_dice, race_dice and property_mini as repaired). It did not finish in 10 minutes on kriegmnk_5_5_4 and yahtzee; these
    two were cleared by reading only: whose turn it is follows from the clock (kriegmnk) or from the announced rerolls (yahtzee), and everything else
    a legal move reads is announced to that player or is their own doing.
  - *An eleventh, race_dice (development), the user's decision of the same day.* That check found that a checker move was not announced, so a player whose
    checker was hit could not know their own moves. One statement was added, `sees(P,moved(Q,I,D)) :- player(P) & does(Q,move(I,D))` (154 statements instead
    of 153), under `seeing`. Play is the same. Every version is measured again on it.
  - *From now on* the loader, the rewordings and the build of Royal Chess refuse a description that is not valid GDL (`lgref/bench/gdl_valid.py`).
- **2026-12-28 (#648, #658, #663): the measuring code reviewed before the freeze, no test or held-out result having been read.**
  - *Rewordings.* `inline` deleted a helper that `knows` still names (muddychildren, cherylsbirthday, russiancards), `extract` pulled a condition out of a recursive rule against GDL's limit on
    recursion (go_5x5, yahtzee), and `permute` did not turn the arguments inside `knows` (cherylsbirthday, russiancards). All are repaired; no development text changes. On kuhnpoker, leducholdem, holdem_mini and go_5x5 four more
    rewordings (`successor_relation`, `successor_block`, `keyword_reads`, `guarded_successor`) had the fault of 12-27. The older versions were run again on all these cells. The
    published consistency numbers of the test games are corrected in `results-test.md`.
  - *Records.* The scorer refuses a record that is not of the present text, method and groups, that is incomplete, or in which a removal failed to build (`lgref/bench/run_check.py`). Removal records of the
    older versions made before the reasoner was changed are kept because playing them again gave the same rows on every game tried (`runs/unexamined/README.md`).
  - *Scoring.* Rewording scores are compared after rounding to 9 digits; 3 to 14 digits or none give the same verdict in all 918 comparisons on the development games. Round 12k stands beside V2.3 on every
    split, as declared. A game that lacks records is named as pending.
  - *Royal Chess* was read as a whole by blind readers for the first time, and V2.3 was changed after that (`runs/unexamined/README.md`, "The whole of Royal Chess read again").
    One of these changes, joining divided pieces only below 25 statements, was adopted although one condition of the rule written beforehand failed.
- **2026-12-29, rewordings that keep the meaning, at the user's request of 2026-12-28.**
  - The user gave two examples: whose turn it is, as two cases or with an
    `opponent` table; and what stays, as two rules or as one with `~marked`.
    Neither was covered in both directions by the 17 rewrites.
  - *Seventeen rewordings* were added in a module of their own
    (`lgref/bench/meaning_rewrites.py`, list `MEANING_REWRITES`), both ways
    where both exist: `fold_table`, `split_keep`, `merge_keep`, `touch_keep`,
    `spread_keep`, `split_roles`, `reverse_facts`, `reverse_moves`,
    `value_facts`, `no_blanks`, `add_ranges`, `drop_ranges`, `distinct_table`,
    `table_distinct`, `named_not`, `turn_denied`, `turn_table`. The last two,
    "nothing to do when it is not your turn" as one rule, came later the same day, when two of the eight
    new games showed what no development game did. The 17 rewrites are unchanged.
  - Each reworded game is played against the original from the positions of
    three random games (at most 40, spread over the whole games; all of them
    for the last two, which hold only while exactly one player has the turn), with facts and moves translated where
    they look different. If anything differs, there is no such rewording of
    that game: `merge_keep` is another game in kriegtictactoe and
    kriegmnk_5_5_4 and is not measured there.
  - Statements that a rewording leaves out are not scored, for any version.
  - *Order of events.* They were written while V2.3 was still in
    development, by the author of the method, and V2.3 was then changed to do
    better on them. On the development games they are therefore no
    independent evidence for V2.3. No test or held-out game had been reworded
    with them when this entry was written.
- **2026-12-30, five more rewordings by meaning, and their run on the test and held-out games.**
  - After the user's question about other ways to write a turn: `turn_by_action`, `turn_said`, `turn_by_noop`, `each_value`, `named_does`; 22 in all.
    The method was changed for them the same day, so on the development games they are no independent evidence.
  - Declared before any freeze: they are played on the test and held-out games too (seed 0; V2.3, V2.2, V2.1, V2.0) and described; they do not enter the verdict.
- **2026-12-31, after two independent reviews (`runs/equivalent/README.md`).**
  - *Records.* An older version's rewording record made with other grouping code counts only if its groups were found unchanged on every text of the game
    (`tools/plan/v23run/older_groups.py`). Removal records are compared by the number of lifted conditions too.
  - *Pending.* On yahtzee and checkers_8x8 V1's removals never ended. There V1 and the equal-count check are pending; the other versions are scored.
    Decided before any result was opened.
  - *The freeze* may be asked for only when `tools/plan/freeze_gate.py` finds every check passed on the code as it is.
