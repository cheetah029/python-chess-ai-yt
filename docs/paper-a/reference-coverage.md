# Paper A: full reference coverage (#505)

Paper A scores each group a rule-identification method displays by
removing the group and comparing the result with a **reference removal**
of the closest rule. Until #505, reference removals existed only for a
few targeted rules per game (`lgref/bench/variants/`). This document
records the **full-coverage set**: one reference removal for every rule
of every development and test game's reference sheet.

- Files: `lgref/bench/variants_full/<game>.yaml`, one per game (23).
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
- **Homestead and Skirmish, ending**: each states two separate endings;
  the alternatives remove one each.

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

## Checks

`lgref/tests/test_paper_a_full_references.py` (149 tests, about two
minutes; the Homestead random walk is marked `slow`):

- one file per development and test game; rule lists equal the sheets;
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
  really start terminal; the targeted set is untouched.
