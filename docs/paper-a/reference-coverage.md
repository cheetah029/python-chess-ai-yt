# Paper A: full reference coverage (#505)

Paper A scores each group a rule-identification method displays by
removing the group and comparing the result with a **reference removal**
of the closest rule. Until #505, reference removals existed only for a
few targeted rules per game (`lgref/bench/variants/`). This document
records the **full-coverage set**: one reference removal for every rule
of every development and test game's reference sheet.

- Files: `lgref/bench/variants_full/<game>.yaml`, one per game (23
  development and test games, #505; and the six held-out games, #534,
  below).
- Loader: `probes.load_full_variants(game)`; checker:
  `probes.check_full_references(game)`. Nothing that reads
  `lgref/bench/variants/` reads these files, so every existing runner
  and saved result is unchanged.
- Tests: `lgref/tests/test_paper_a_full_references.py`.

## Authoring conditions

Written on **2026-12-05** by a **fresh Claude agent** (claude-opus-5-5),
started for this task alone, with no exposure to any method's grouping
or to any result. The author read only:

- each game's description (`.gdl`, including its comments),
- the plain-words rules (`lgref/bench/annotation.py` `RULES`),
- the reference sheets (`lgref/bench/references/<game>.csv`), for the
  rule names,
- the targeted variants (`lgref/bench/variants/*.yaml`),
- `lgref/bench/probes.py`, `wellformed.py`, `behaviour.py`,
  `catalog.py`, `annotation.py`,
- `docs/paper-a/protocol.md`, sections "Who wrote what", "Reference
  variants and probes", "The test set's references", "The taxonomy of
  changes" and "Departures", and the existing reference and probe
  tests.

The author **never opened, searched or ran**: any `docs/paper-a/results*`
file, `grouping-version-tables.md`, `fixed-tables.md`, `methods.md`,
`freeze.md`, any `lgref-v2*` document, `docs/lgref-versions.md`,
`docs/paper-a/groupings/`, `review*/`, `runs/`, `human-check/`,
`exports/`, `results/`, `lgref/bench/references/fixed_tables.yaml` and
`kinds.yaml`, any other agent's folder under `.agents/`, any grouping or
identification code path (`lgref identify`, `lgref.bench.methods`,
`experiments`, `show_groups`, `review`, `setup`, `lgref.identify` beyond
listing statements), nor anything of Royal Chess (`docs/gdl/`,
`RULEBOOK.md`, `src/`). One command that also searched `src/` for the
word `knows` was refused by the permission system before it ran; nothing
from `src/` was read. Behaviour was established only by running the
engine on states, through `lgref.bench.wellformed`.

Every variant was fixed, with its probes, before anything was scored.
The alternatives were declared in the same files, at the same time.

## What a reference removal is

"The game without rule X", as a rulebook reader would understand it,
written as exact text edits that each apply exactly once (the format of
the targeted variants), using the protocol's remove / relax / replace
taxonomy. Each variant has `changed` probes (hold in the variant, fail
in the unmodified game) and `unchanged` probes (hold in both).

Kinds: `coverage` (the reference removal of a rule), `alternative` (a
predeclared second reading of the same rule), `no_effect` (a coverage
variant whose correct effect is none: Corridor's redundant boundary
guard and synth_redundant's lit step, both reused from the targeted set).

Conventions, applied in every game:

- **PASS.** Where a removal would leave a role with no legal move in a
  state the game has no rule for, that role passes (`noop`), and, where
  the move would otherwise vanish, the pass hands the move on and the
  position persists. Without this, removing a game's only action, its
  ending, or its no-move rule is not a well-formed game. Several such
  variants never end (no action, or no ending); the well-formedness
  checks do not require termination, and random walks stop at a ply
  limit.
- **STATE.** A rule's own bookkeeping facts go with it ("what dies with
  it"; Corridor's fresh/stale record).
- **Placement.** By the sheets' convention a piece's starting placement
  belongs to its movement rule. Where the piece is also what another rule
  is about (Skirmish's guard, the fox), its placement is kept and only
  its movement removed; otherwise the start would already be over.
- **Turn order.** "Without alternation" is read the same way everywhere:
  the player who has the move keeps it.
- **Number range.** Homestead's number table ends at 11. Its no-cap
  variant extends the table (language, so that counts above 11 exist),
  and its no-round-end variants keep round 11 for ever, so that the
  round fact (which every round-dependent yield reads) does not vanish.
- **Payoff rules.** A removed payoff leaves the roles with **no** goal
  value (not a draw). A new probe expectation, `goals`, lists all of a
  role's goal values, possibly none.
- **Hidden information.** A rule is covered where a behaviour-level
  probe (legal moves, facts of the state, ending, payoff) can tell it
  apart. The probe language checks no percepts, and a probe state
  carries no history of percepts.
- **Reuse.** A targeted variant that removes exactly the rule is reused
  as the coverage variant, copied exactly (tested).

## Per game

`rules` counts the sheet's rules, `setup` excluded. "Reused" lists
targeted variants reused exactly.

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
| skirmish | test | 6 | 6 | — (two for ending until #575, when the turn limit was removed) | — | no_lancer, no_capture |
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
| **total** | | **175** | **156** | **8** | **19** | **29** |

### Alternatives, and why

- **Breakthrough, ordinary movement**: the plain words list the straight
  step and the diagonal step onto an empty square as two options, so a
  player could name them as one rule or two. The whole removal is not
  well-formed (below), so the rule is covered only by these two.
- **Othello, placement**: the whole removal is not well-formed; the
  natural partial reading is placement without the outflanking
  condition (the targeted `place_anywhere`).
- **Homestead, calendar**: the seasons alone, or the seasons with the
  round count (the round count also ends the game).
- **Homestead, turns**: "the turn never passes" (as everywhere) also
  stops the feeding step and the rounds; the alternative keeps each
  round's feeding step with blue never acting.
- **Homestead, buying**: buying as one rule (stone, sheep, woodcutter,
  dog), or each purchase as part of its good's own rule, leaving
  buying stone.
- **Homestead, ending**: it states two separate endings; the
  alternatives remove one each. (Skirmish had the same pair until #575
  removed its turn limit, leaving one ending.)

### Not covered, and why

- **Whole removal not well-formed** (the start is already terminal,
  because the game's own no-move rule ends it at once; tested):
  Breakthrough `ordinary_movement`, Othello `placement`, checkers
  `stepping` and `man_movement`, fox and geese `geese_movement`.
- **The game's clock** (Monty Hall and Russian cards `sequence`, muddy
  children `rounds`, Cheryl `sequence`): without the stage counter no
  move has a stage in which it is legal; any repair is a different game.
- **Percepts only** (muddy children `observing`, Kuhn and Leduc
  `seeing`, Russian cards `seeing`, Cheryl `telling`): the probe
  language checks no percepts.
- **Role bookkeeping** (Kuhn and Cheryl `nature`): the random role's
  wait move; its removal leaves that role with no move, and the PASS
  repair restores exactly the removed statement.
- **Epistemic vocabulary** (muddy children and Cheryl `knowledge`): see
  the sheet notes below.
- **Russian cards `bob_announcement`**: Bob may name Cath's card only
  when he KNOWS it, which he learns from the history of percepts. A
  probe, like the benchmark's behaviour atoms, evaluates one state
  without that history, and there the engine never grants the move
  (checked on states with a full deal at round 2). So removing it
  changes nothing a probe, or the behaviour comparison, can see.

## Problems with the sheets and the plain words

No plain-words rule is missing from a sheet. Observations for the sheet
authors (the sheets were not changed):

- **`knowledge`** (muddy children, Cheryl) is not a rule a player would
  name: it defines what being muddy or clean, or knowing the date,
  means, in which the announcements and the payoff are stated. It has
  no effect of its own to remove.
- **`nature`** (Kuhn, Cheryl) is the random role's wait move after the
  deal: role bookkeeping rather than a rule.
- **Hex `connection` and `ending`** have the same removal behaviour: in
  this game a chain does nothing but end and win the game. A method
  that merges them loses nothing behaviourally.
- **Muddy children `observing`** groups two different percepts (seeing
  the other's forehead, hearing the answers); Russian cards and Cheryl
  split the same kind of statement between `dealing`/`choosing` and
  `seeing`/`telling`.

## A measurement limitation found

In the epistemic games (muddy children, Russian cards, Cheryl), legality
and payoffs that depend on `knows` are evaluated by the engine in a
single state, with no history of percepts. The engine then grants some
answers that depend on knowledge (for example "yes" at Cheryl's round 1)
and never grants others (Bob's naming in Russian cards). The behaviour
atoms of `lgref.bench.behaviour` are evaluated the same way, so in these
games they may not reflect what a player who has seen the history may
do. No probe in the full set depends on that reading: removed claims are
probed by "the speaker can only pass", which fails in the unmodified
game whatever the speaker knows, and removed payoffs by "no goal value".
How the engine reads `knows` was not examined (its code is under
`src/`, outside what this author could open).

## An old bug found and fixed

`probes._term` unwraps a bare word to a string, which is right for moves
(`noop`) but not for a state fact of no arguments: the engine holds
Kuhn poker's `dealing` as `('dealing',)`. A probe state `dealing`
therefore described a different state, and `holds: dealing` could never
hold. Fixed in its own commit (`probes._fact`), with a test that fails
when the fix is reverted. No targeted probe uses such a fact (tested),
so no state set and no recorded result changes.

## The held-out games (#534)

The six held-out games (`catalog.in_split('heldout')`, added on
2026-12-08) got their reference sheets, kinds, fixed-table verdicts and
full-coverage removals from a second blind author, under the same
conventions as above.

### Authoring conditions

Written on **2026-12-08** by a **fresh Claude agent** (claude-opus-5-5),
started for this task alone, with no exposure to any method's grouping,
to the method itself, or to any result. The held-out games had never
been grouped by any method (the bench refuses them). The author read
only:

- the six descriptions (`lgref/bench/games/<game>.gdl`, with their
  header comments), and their statements as listed by
  `annotation.statements` (`lgref.identify.clauses.load`, used only to
  list and number statements);
- the plain-words rules (`annotation.RULES`) and the blank packets
  (`docs/paper-a/annotation/<game>/`);
- `lgref/bench/probes.py`, `wellformed.py`, `catalog.py`,
  `annotation.py`, and in `simulators.py` the snakes-and-ladders
  simulator and the held-out registry;
- this document's "Authoring conditions" and conventions (above);
  `docs/paper-a/protocol.md` sections "Who wrote what", "Reference
  variants and probes", "The test set's references", "The taxonomy of
  changes" and "Departures";
- the reference tests (`test_paper_a_full_references.py`,
  `test_paper_a_test_references.py`, `test_paper_a_fixed_tables.py`,
  and the parts of `test_paper_a_heldout_games.py` about the games'
  sets and packets);
- for FORMAT only: `lgref/bench/references/chomp_3x3.csv`,
  `lgref/bench/variants_full/chomp_3x3.yaml`, the header and first
  entries of `kinds.yaml` and `fixed_tables.yaml`, and the head of
  `docs/paper-a/fixed-tables.md` (its last section was not read).

The author **never opened, searched or ran**: any `docs/paper-a/results*`
file, `grouping-version-tables.md`, `methods.md`, `freeze*.md`, any
`lgref-v2*` document, `docs/lgref-versions.md`, `docs/paper-a/groupings*`,
`review*/`, `runs/`, `human-check/`, `exports/`, `results/`, the finish
plan (beyond its section 3a, for the separate rewrite task), any other
agent's folder under `.agents/`, any grouping or identification code
path (`lgref identify`, `lgref.bench.methods`, `experiments`,
`show_groups`, `review`, `setup`, `v22_display`, `displayed_removals`,
`lgref.identify` beyond listing statements; the held-out guard was not
read), nor anything of Royal Chess. The repository's own test files, some of
which call `setup` or the guard on development and test games, were run
for pass or fail only. One command that compared this
author's fixed-table candidate rule with the other games' keys in
`fixed_tables.yaml` was refused by the permission system before it ran;
nothing was read. Behaviour was established only by running the engine
on states (`lgref.bench.wellformed`, probes).

### Sheets, kinds and fixed tables

`lgref/bench/references/<game>.csv` (issue `#534`). Role declarations
and the `language` predicates are unassigned; the fixed tables that are
a rule's content (`ambiguous` in `kinds.yaml`: Goofspiel's prizes,
Pentago's quadrant tables, Battleship's ship fits, the die, ladder,
snake and their derived tests in snakes and ladders) are in their rule.
Starting cards and starting squares follow the placement convention
(bidding, moving). The one non-language statement left unassigned is
snakes and ladders' `goal(random,0)`, the random role's fixed payoff.

The fixed-table candidates were listed **by hand** from the cut's
definition (`docs/paper-a/fixed-tables.md`), not by running
`lgref.bench.setup`, which this author did not open: derived predicates
that are free of state (`fits`, `inquadrant`, `jumps`, `plain`, `moves`)
are included. **`setup.check_fixed_tables` has not been run on the
held-out games**; whoever runs it should check that the coded cut lists
the same predicates (`FIXED_TABLES` in
`lgref/tests/test_paper_a_heldout_references.py`).

### Per game

| game | rules | coverage | alternatives | not covered |
|---|---|---|---|---|
| lightsout_3x3 | 3 | 3 | — | — |
| goofspiel_3 | 5 | 5 | — | — |
| pentago_lite | 6 | 6 | 2 for ending (`alt_no_line_end`, `alt_no_full_end`) | — |
| battleship_mini | 5 | 3 | — | ship_placement, seeing |
| snakesladders_mini | 8 | 7 (1 no_effect) | — | seeing |
| domineering_4x4 | 4 | 3 | 2: `alt_upright_passes`, `alt_across_passes` | upright_move |
| **total** | **31** | **27** | **4** | **4** |

Reading of each rule:

- **Lights Out**: pressing (the choice), toggling (what a press does),
  solving (an
  empty panel ends and wins).
- **Goofspiel**: bidding (with the starting hands), spending, scoring
  (with the prize schedule), rounds (count and end), payoff. Without
  rounds, the round count is kept, because scoring reads it for the
  prize (as Homestead's no-round-end variant).
- **Pentago-lite**: placing, turning (with its tables), turn order (the
  two parts and the alternation; removed as "the mover keeps the
  move"), lines, ending (a line or a full board), payoff. The ending
  states two endings, so each gets an alternative.
- **Battleship-mini**: ship placement, shooting, seeing (percepts), turn
  order (phases and alternation), sinking (end and payoff).
- **Snakes and ladders**: rolling (go and the die), moving (with the
  starting squares), overshoot, ladder, snake, alternation, seeing
  (percept), winning. (Both games lost their artificial limits on
  2026-12-14, #575: the press limit and the turn limit, with their
  removals, are gone.)
- **Domineering**: each player's move, alternation, the no-move loss.

### Not covered, alternatives and a no-effect rule

- **Battleship `ship_placement`**: without ships, both seas have no cell
  afloat, so both players are sunk once play starts, and that terminal
  state gives each player 0 and 100 (tested).
- **Domineering `upright_move`**: upright moves first and could never
  move, so under the game's own no-move rule the start is terminal
  (tested). The alternative `alt_upright_passes` reads the removal with
  PASS (a pass is a move, so upright is never stuck). Across's whole
  removal IS well-formed (across loses at its first turn) and is its
  coverage variant; `alt_across_passes` is the symmetric alternative.
- **`seeing`** (Battleship, snakes and ladders): percepts only.
- **Snakes and ladders `overshoot` is a no-effect rule.** A roll can
  pass square 9 only from square 8, and nobody ever stands on 8 (the
  snake moves them to 4). An exhaustive walk finds no reachable state
  with a player on 8 (or 3), and the removal agrees with the game's
  simulator on all 337 reachable states (tested). This is a property of
  the game as written, reported to the game's author; the description
  was not changed.

## The relatives of development games (#559)

On 2026-12-14 the three games excluded until then (3x4 Breakthrough,
Kriegspiel tic-tac-toe, Kriegspiel 5,5,4) joined development, at the
user's instruction. Their sheets, kinds, fixed-table verdicts and
full-coverage removals were written on 2026-12-14 by Claude
(claude-opus-5-5), blind to every grouping and every result, under the
conventions above, before any grouping method was run on them as
development games. The author read the descriptions, the plain words
(`annotation.RULES`, written for these games first), the family's other
development sheet and variants (`breakthrough5`, `tictactoe`) for
consistency, and the code and tests the #534 author read; never any
grouping, result, run or method code path. The fixed tables were listed
by hand from the cut's definition.

| game | rules | coverage | alternatives | not covered | reused |
|---|---|---|---|---|---|
| breakthrough | 5 | 4 | — | ordinary_movement | no_capture, no_far_row_win |
| kriegtictactoe | 6 | 5 | — | seeing | — |
| kriegmnk_5_5_4 | 6 | 5 | — | seeing | — |

- **Mirroring the family.** Breakthrough's rules and splits are
  breakthrough5's; the Kriegspiel games keep tic-tac-toe's (the waiting
  move and the blank grid in `marking`, as tic-tac-toe's sheet has
  them) and add `seeing` and `no_retry`. The permission to mark carries
  the retry ban as a conjunct, so it is in both `marking` and
  `no_retry` (ambiguous).
- **Breakthrough `ordinary_movement`** is not covered: without the
  advance, white has no move at the start (no capture is possible
  there), so the start is terminal (tested). Unlike breakthrough5 it is
  one option only, so no partial reading is offered.
- **`seeing`**: percepts only, as everywhere.
- **The Kriegspiel ending removal** lets a player who has nothing left
  to name pass (PASS): on a full grid a player may still name the
  opponent's cells until each is found taken.

## The development games of batch 3 (#578)

The seven development games of batch 3 (`catalog.BATCH3_DEV`, added on
2026-12-14 and 15) got their reference sheets, kinds, fixed-table verdicts and
full-coverage removals from the author of the games (Claude), under the
same conventions as above, before any grouping method was run on them.

### Authoring conditions

Written on **2026-12-14** by the Claude agent that wrote the games
(claude-opus-5-5), blind to every grouping and result: it never opened,
searched or ran any `docs/paper-a/results*` or `groupings*` file,
`runs/`, any other agent's results folder, or any grouping method. It
read the descriptions, the plain-words rules, this document, the
protocol, `probes.py`, `wellformed.py`, `catalog.py`, `annotation.py`,
`simulators.py`, earlier sheets and removals for format (drop-three's
removals are mirrored by Connect Four's), and the open games PRs of
the previous games agent (#568, #571, #577). The fixed-table candidates
were listed by hand, then checked against
`setup.fixed_table_candidates` (a syntactic computation of the cut, not
a grouping). Behaviour was established only by running the engine on
states (`lgref.bench.wellformed`, probes) and the simulators.

### Per game

| game | rules | coverage | alternatives | not covered |
|---|---|---|---|---|
| connect_four | 5 | 5 | — | — |
| drop_shogi_mini | 13 | 13 | — | — |
| dobutsu_shogi | 14 | 14 | — | — |
| race_dice | 12 | 11 | — | seeing |
| tricks_mini | 10 | 8 | — | dealing, seeing |
| light_cycles_3p | 6 | 6 | — | — |
| peg_solitaire | 3 | 3 | — | — |
| **total** | **63** | **60** | **0** | **3** |

Reading of each rule:

- **Connect Four**: as drop-three (dropping with the empty board,
  gravity, alternation, lines, ending with the draw).
- **Drop shogi**: one rule per piece's move (chief, runner, leaper,
  soldier; the captain's move with promotion), moving (onto an empty
  or enemy square), capturing (the piece removed), the hand (captures
  kept, a captain as a soldier), dropping, alternation, repetition (the
  record of positions and the fourfold draw), the chief-capture win and
  the no-move loss. Removing a piece's move removes its starting
  placement too, except the chief's, which the chief-capture rule is
  about (the placement convention).
- **Dobutsu shogi**: as the small drop shogi: one rule per piece's
  move (lion, giraffe, elephant, chick; the hen's move with promotion),
  moving, capturing, the hand, dropping, alternation, repetition, the
  lion-capture win, the try and the no-move loss. The lion keeps its
  placement when its move is removed.
- **Dice race**: rolling, seeing (percepts), moving (with the starting
  checkers), blocking, hitting, bearing off (with the last three
  points), both dice (play both if possible), the larger die, passing
  (a die that cannot be played is lost), using dice (each die once, the
  turn ends with the last), turns, winning.
- **Tricks**: dealing (deck and order), seeing (percepts), playing,
  following suit, trumps, trick winning (rank order), leading (north
  first, then the winner), turns, scoring, ending.
- **Light cycles**: moving (with the starting cells), trails (walls),
  crashing, elimination (a crashed rider is out), winning (the last
  rider), the shared end (the last riders crashing together).
- **Peg solitaire**: jumping (with the starting board), ending, scoring
  (the peg count and the payoff table).

### Not covered

- **Tricks `dealing`**: without the deal no hand ever holds a card, and
  under the game's own ending the start is terminal (tested).
- **`seeing`** (dice race, tricks): percepts only.

Several removals never end (no rolling, no moving, no winning, and so
on); the well-formedness checks do not require termination, as above.
Without their moves the two drop shogis' starts repeat until the
repetition draw, so those removals do end.

## The held-out games of batch 3 (#584)

Written on **2026-12-15** by the Claude agent that wrote the games,
under the conventions above and the authoring conditions of the batch-3
development games (no grouping, groupings document or result opened or
run; the guard was read, the guard's fingerprints computed).

| game | rules | coverage | alternatives | not covered |
|---|---|---|---|---|
| go_5x5 | 9 | 9 | — | — |
| gardner_minichess | 14 | 13 | — | moving |
| stratego_mini | 8 | 7 | — | seeing |
| colonel_blotto_mini | 5 | 5 | — | — |
| dominoes_double3 | 8 | 6 | — | dealing, seeing |
| yahtzee | 16 | 14 | — | seeing, scorecard |
| sealed_bid_auction | 7 | 6 | — | seeing |
| **total** | **67** | **60** | **0** | **7** |

- **Minichess `moving`**: without ordinary moves white has none at the
  start (no pawn can promote), while the no-move test (which reads the
  safety test, not the legal moves) still sees moves, so the start is a
  non-terminal state with no legal move: not a game (tested). A piece's removal removes its starting
  placement and its attacks; the king keeps its placement (check is
  about it).
- **Yahtzee `scorecard`**: without the scorecard there is no box to
  fill, and under the game's own ending (no empty box left) the start
  is terminal (tested). Each kind of box is its own rule, and its
  removal takes the box off the card.
- **Dominoes `dealing`**: without the deal both hands are empty and both
  players are out at the start, terminal (tested).
- **`seeing`** (Stratego, dominoes, Yahtzee, auction): percepts only.
- Several removals never end (no placing in Go ends by two passes; no
  arranging in Stratego, no passing in dominoes and others stall); the
  well-formedness checks do not require termination.

## The held-out games, second batch (#560)

Six more held-out games (`catalog.HELDOUT_BATCH_2`), written on
2026-12-14. Their sheets, kinds, fixed-table verdicts and full-coverage
removals were written by **the same Claude agent that wrote the games**
(claude-opus-5-5), blind to every grouping and every result, under the
conventions above. The author read, besides the games it wrote, the
format references the #534 author read (this document, the protocol
sections named above, `probes.py`, `wellformed.py`, `catalog.py`,
`annotation.py`, the reference tests) and the existing sheets and
variants of the development and held-out games for their conventions;
never any grouping, result, run, or method code path (`lgref identify`,
`lgref.bench.methods`, `setup`, `experiments`, `lgref.identify` beyond
listing statements). The fixed tables were listed by hand from the
cut's definition. Behaviour was established only by running the engine
and the simulators.

| game | rules | coverage | alternatives | not covered |
|---|---|---|---|---|
| mastermind_mini | 7 | 6 | — | seeing |
| pig_dice | 7 | 6 | — | seeing |
| liarsdice_mini | 7 | 5 | — | seeing, alternation |
| konane_mini | 4 | 3 | — | opening |
| atarigo_3x3 | 5 | 5 | — | — |
| property_mini | 15 | 14 | — | seeing |
| **total** | **44** | **39** | **0** | **5** |

- **Konane `opening`**: without the opening (its phases and both
  removals) play starts on a full board, where no jump exists, so the
  start is terminal (tested).
- **Liar's dice `alternation`**: if left keeps the move, left may call
  its own bid, and that ending gives left two goal values (tested).
- **`seeing`**: percepts only.
- **Shared bookkeeping kept.** Pig's score (banked by holding, read by
  winning) and whether a property-game player can pay (read by buying,
  building, redeeming, bail and bankruptcy) stay where a removal would
  otherwise destroy what another rule reads; each summary says so. The
  property game's `payments` rule is the coin accounting itself: its
  removal freezes every player's coins.
- **Property `turns`** removes only the alternation (the player who has
  the move keeps it); the phases of a turn stay, as they are what every
  square's rule acts in.

## Test games added after the V1-V2.2 freezes (#588)

Written on **2026-12-15** by the Claude agent that wrote the games,
blind to every grouping and result, mirroring the families' own
full-coverage variants (checkers_4x4 and Leduc hold'em).

| game | rules | coverage | alternatives | not covered |
|---|---|---|---|---|
| checkers_8x8 | 9 | 7 | — | stepping, man_movement |
| holdem_mini | 10 | 9 | — | seeing |
| **total** | **19** | **16** | **0** | **3** |

- **Draughts `stepping` and `man_movement`**: as for checkers_4x4, the
  whole removal leaves black with no move at the start, which is
  terminal (tested). The new rule, `multiple_jumps`, is removed as "a
  capture is always a single jump"; `repetition` as "no record, no
  draw".
- **Hold'em `seeing`**: percepts only.

## Revisions for #575 (2026-12-14): no artificial limits

At the user's decision, five games lost limits that were added only to
force an end, and their references were revised by Claude (not their
original authors), changing only what the limit touched:

- **Lights Out, snakes and ladders** (held-out): the press limit and the
  turn limit, with their removals, are gone; probe states no longer
  carry a count; probes that tested a limit were replaced by probes of
  the same rule's other behaviour.
- **Checkers** (test): `turn_limit` became `repetition`, draughts'
  threefold-repetition draw; its coverage removal lets kings move round
  for ever.
- **Fox and geese** (test): `turn_limit` became `geese_cannot_trap`, the
  traditional "the fox wins when the geese can no longer trap him";
  `full_no_trap` lost one probe (trapped geese can now only stand all on
  the far row, where the new rule already ends the game).
- **Skirmish** (test): the eight-turn draw went, and with it the two
  alternatives for its ending.
- The references as they were before #575 are kept, with the games'
  old descriptions, under `lgref/bench/frozen/before575/`, for every
  record made before the change (`catalog.as_of('before575')`).
- The targeted variants keep their ids; three probes that tested a
  limit were replaced (skirmish `no_capture`, fox and geese
  `no_fox_capture`), and the copies reused in the full-coverage set
  were updated with them.

### Monopoly (#584, its own PR)

Written on **2026-12-15** by the Claude agent that wrote the game, under
the same conditions (no grouping, groupings document or result opened
or run; the guard read and the fingerprint computed).

| game | rules | coverage | alternatives | not covered |
|---|---|---|---|---|
| monopoly | 29 | 28 | — | seeing |

- **`seeing`**: percepts only (both players see every move).
- Random play never builds a hotel (50 random games compared with the
  simulator: 617 houses built, no hotel), so the removal check's random
  states would never show hotels. The probes of the `building`,
  `selling` and `rent` removals therefore include positions with a
  hotel, with a hotel sale due, and with a housing shortage (no house in
  the bank to build; too few to break a hotel back into four houses).
- The `bankruptcy` removal leaves a player who cannot pay with a pass
  (PASS): the debt stays, and that play never ends. The `money` removal
  freezes both players' cash. Neither needs to end to be well-formed.
- The `selling` and `mortgaging` removals take the move away also as a
  way to raise money for a debt, so a debtor with nothing else left may
  declare bankruptcy (a first draft removed only the moves and left a
  debtor with no legal move; the well-formedness walk caught it).
- The removal check holds every description's successors at once, which
  for a game this size needs more memory than the machine has (#589's
  estimate, from property_mini's measured 11.5 KB a state); Monopoly is
  held-out, so its removal check runs only in the final declared run,
  after #589 (successors as hashes, or streaming).

## Checks

`lgref/tests/test_paper_a_full_references.py` (186 tests, about two
minutes; the Homestead random walk is marked `slow`) and
`lgref/tests/test_paper_a_heldout_references.py` (40 tests, the
held-out sheets, kinds and fixed tables):

- one file per development, test and held-out game; rule lists equal
  the sheets;
- every rule has exactly one coverage variant or a reasoned
  not-covered entry; at most two alternatives per rule;
- `check_full_references`: edits apply once; every changed probe holds
  in its variant and fails in the base; every unchanged probe holds in
  both;
- well-formedness: start not terminal and every role can move;
  exhaustive walks up to 3,000 states, else 20 seeded random games
  (Homestead: 10, in the slow test; checked once with 40 games per
  variant, no problem);
- reused variants are exact copies; the not-covered whole removals
  really start terminal (Battleship's reaches two goal values); the
  held-out no-effect removal changes no reachable play; the targeted
  set is untouched.
