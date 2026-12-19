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

**Status.** Built from the repository's `main` branch.
**V2's representative for Paper A: @@value representative.** The user
decided (2026-12-06) that V2.1 cannot be Paper A's method while it
produces oversized catch-all groups, and that V2.2 be developed on the
development games until the user approved it, and only then frozen and
run on the test set. V2.2 status: @@value v22. The version tables show
V2's representative in V2's column; V2.0 and V2.1 are in their appendix
of superseded versions.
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

**Contributions** (as the results support them):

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

There are exactly two sets, cut by family (two encodings of one game,
or a game and its variants, are always in the same set). A game's set
never changes once written. Pinned in `lgref/bench/catalog.py` and
`lgref/tests/test_paper_a_benchmark.py`.

**Development set (7 games).** The method may be developed, tuned and
debugged on these.

@@table protocol.md 2

**Test set (15 games).** No choice is ever made on these; they were
scored only after the freeze.

@@table protocol.md 3

**A large development game added after the V2.1 freeze (2026-12-05).**
`homestead`, a two-player economy game of 303 statements with 46
reference rules, written by a fresh Claude agent that ran no grouping
method on it before committing it, checked against a plain-Python
implementation over 3,000 random games (60,507 states, 0 problems). It
was added at the user's decision because no development game was large
enough to show the oversized-group defect the user saw on a held-out
game. The frozen V1, V2.0 and V2.1 results were measured on the 7
original development games and are unchanged (`catalog.FROZEN_DEV`).

**Full-coverage reference removals (2026-12-05).** Besides the targeted
changes below, one reference removal per rule of every game (the 7 frozen
development games, homestead and the 15 test games), written BLIND by a
fresh Claude agent that never saw any grouping, run output or result
table, from each game's plain-words rules and its GDL only, with probes
and well-formedness checks; a few admissible alternatives where a rule's
granularity is ambiguous. They score the displayed-group removals
(Section 7.0). The targeted variants and every result that used them are
unchanged.

@@table reference-coverage.md 1

**Excluded (3 games)**, relatives of a development game: 3x4
Breakthrough (in the 5x5 pilot's family); Kriegspiel tic-tac-toe and
Kriegspiel 5,5,4 (in tic-tac-toe's family).

**Statements per game** (from the V2.1 display table): development:
tic-tac-toe 35, Nim 22, Corridor 44, 5x5 Breakthrough 75, 4x4 Othello
75, drop-three 45, Monty Hall 30 (326 in all); test: skirmish 63, muddy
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

@@table protocol.md 4

@@table protocol.md 5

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

@@table protocol.md 13

Test set (written 2026-11-27, after the freeze, before any grouping of
those games was seen; the 5 hidden-information test games have no
variants, as Monty Hall on dev):

@@table protocol.md 14

The first experiment is Breakthrough `no_capture`: the capture is
illegal; the ordinary diagonal move is still legal; a move onto the far
row still wins; and, most tellingly, a pawn whose only forward options
were captures now has no move, so its player loses. That probe fails
any intervention that removes the capture permission but leaves the
capture in the ending's mobility test.

**Who wrote what** (a circularity the paper must state):

@@table protocol.md 1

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

@@table ../lgref-versions.md 2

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

@@table freeze.md 1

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

@@table lgref-v2-freeze.md 1

The open settings, fixed on the development set only (consensus
threshold by mean consistency over the 7 dev games; tie-break by
wins-minus-losses against V1 on dev; split rule C9 by a blind rating,
which had nothing to rate because (a) and (b) coincided at t = 0.9):

@@table lgref-v2-freeze.md 2

@@table lgref-v2-freeze.md 3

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

@@table lgref-v21-freeze.md 1

V2.1 was reached after two designs refused by its own declared gate
(Section 9). **V2.0 is superseded**: it is reported in the appendix
"Superseded versions" of the version tables (Appendix B), never as V2.

**Royal Chess and V2.2 (disclosure).** Royal Chess is not one of Paper
A's games. Patterns A and B were hypothesised from inspecting V2.1 on it,
and at the user's explicit request V2.2's final development design
(`lgref_v22` at ea0dd43) was run on it once AFTER the design was finished,
so that the user could judge it before approving: 57 groups, the largest
of 41 statements (V2.1: 169); rule alignment by a rough categorisation,
81% (V2.1 71%, V1 53%, random 21%). The user's approval rests on these
Royal Chess groups and on the V2.2-vs-V2.1 comparison on the development
games. Royal Chess is therefore reported as "held out from tuning, but
inspected before approval", never as an unseen game.

@@if v22=frozen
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

@@table results-v22.md 1

@@table results-v22.md 2

@@table results-v22.md 3

The test-set run:

@@table results-v22.md 35

@@endif
@@if v22=developing
**V2.2, under development on the development games (not frozen).**
Its first full development check (2026-12-06) is recorded below. It is
an interim result of a method still being developed, not a final one.

@@endif
@@if v22_first_check=shown
**V2.2's first full development check (2026-12-05/06).** Motivated by the user's
inspection of V2.1 on Royal Chess, a held-out game that is not one of
Paper A's games (one displayed group of 169 of 597 statements mixing
several rules), V2.2 was designed on development evidence only, after a
large development game (homestead, 303 statements, 46 reference rules)
was added because no development game was large enough to show the
defect. On homestead V2.1's largest displayed group held 91 statements
spanning 34 of 46 reference rules: three consensus communities fused by
55 one-statement units chained by C11. V2.2 built in six decisions: no
overlap (ties broken by a content hash), an "also used by" note (display
only), the pool plus the displayed groups as extra candidates, the
framing above, displayed-group removals scored against the blind
references, and Patterns A and B (A fixed by C13, a derived helper moved
to the group of its callers; B measured). Patterns A and B were
hypothesised from the coordinator's inspection of V2.1 on Royal Chess at
the user's direction; every choice and threshold was set on development
games only. An early freeze made before all decisions were in was
withdrawn and kept as a dated draft. **This draft of V2.2 failed its declared
development criterion R1′** (rule-level consistency on the 7 frozen
development games at least V1's 0.9564): 0.9559. The loss is on Nim
under the argument-permutation rewrite (1.000 → 0.770): only the
combination of the content-hash tie rule and C13 loses consistency.
Criterion D (displayed-group removals against V2.1, ownership, Metric 1)
on the 7 frozen development games: 5 wins / 12 ties / 17 losses;
including homestead: @@value v22_homestead_d. V2.2 continues to be
developed on the development games. Nothing of V2.2 ran on the test set
or Royal Chess.

@@table results-v22.md 1

@@table results-v22.md 2

D's support per development game:

@@table results-v22.md 4

The Nim diagnosis:

@@table results-v22.md 5

@@endif
**Frozen configurations, SHAs and dates.**

| version | role | frozen | code SHA | on `main` |
|---|---|---|---|---|
| V0.0 | null (random, shape-matched) | 2026-11-26 | 379b67d | 8d8a0ed |
| V1.8 | V1's representative; the Paper A freeze | 2026-11-27 | ab7b33b | ab7b33b (merge of PR #357) |
| V2.0 | superseded by V2.1 | 2026-11-28 | 0ed85de | 7aa677b |
| V2.1 | V2's representative 2026-12-01 to 2026-12-07; superseded by V2.2 | 2026-11-30 | 048268c | fe9af9c |
| V2.2 | @@value v22 (see Status) | @@value v22_freeze_date | @@value v22_code_sha | @@value v22_main_sha |

*Source: `docs/lgref-versions.md`, `docs/paper-a/freeze.md`,
`lgref-v2-freeze.md`, `lgref-v21-freeze.md`.*

### 4.2 Baselines

The same intervention builder is used for every method, LGREF and
baselines alike: the ownership split is structural, reads no names and
no labels, and is applied to every method's groups.

@@table methods.md 1

The V2 columns (not all are versions):

@@table methods.md 2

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

@@table protocol.md 16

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

@@table_opt results-displayed-removals.md 2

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
(V0, V1, V2 = @@value representative) with V2's budget-matched result, V2's nulls, the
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

@@vt_totals main ownership dev

**Test set, ownership (primary procedure):**

@@vt_totals main ownership test

**Comparison lines, ownership** (V2 − V1, and V2 against its null):

@@vt_lines main ownership

The primary per-game table (M1, ownership):

@@vt_table main ownership 1

Every other per-game table is in `tables/vt_main_ownership_m*.csv`.

### 7.2 The declared V2 comparison (objective)

Declared before the run: on the test set, V2 has more wins than losses
against V1 on M1 (ownership), and no per-kind table (M2-M4) has more
losses than wins. V2.0 and V2.1 have the same interventions, so this
result is V2's whichever build represents it (the generated tables
label the column "V2 (V2.0)").

@@table results-v2.md 1

**The claim holds on the test set**, for V2 and for budget-matched V2,
under both procedures. On M1 under ownership V2 is closer to the
reference than V1 on all 20 test rules. Budget-matched V2 also wins all
20 but loses 5 legal-move comparisons (with more wins there).

@@table results-v2.md 2

V2 has a valid ablation for every rule on both sets; V1 for 17 of 20
test rules (ownership). V2's exact rules come from its one-statement
candidates and its name-token groups; budget-matched V2 has few exact
rules, yet is closer than V1 on every test rule under ownership.

**Against V2's null** (V0 re-drawn to V2's shapes: V2's whole output,
every candidate, ownership context and the rule level, with the
statements permuted; 30 draws):

@@table results-v2.md 3

**V2 is barely distinguishable from its own null.** Almost every rule
ties, and the null has as many exact rules as V2 on the test set under
ownership (13.03 against 13). V2's advantage over V1 therefore comes
from the shapes of its candidates (chiefly single statements, which are
the same under any permutation), not from which statements its larger
candidates put together. On the grouping metrics the null is far behind
(Section 7.4).

### 7.3 V1 and the baselines, development against test (objective)

@@table results-test.md 1

@@table results-test.md 2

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

@@table results-random-draws.md 1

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

@@table results-dev.md 10

@@table results-dev.md 11

@@table results-test.md 3

@@table results-test.md 4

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

@@table results-test.md 7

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

@@table results-v21.md 1

The R1 gate (consistency of the rule level; objective) for each design,
and the frozen V2.1's test run:

@@table results-v21.md 3

Per game:

@@table results-v21.md 4

What V2.1 does to the displayed rule level (first design and frozen
design counts are in `tables/results-v21__*.csv`):

@@table results-v21.md 5

BCubed (subjective):

@@table results-v21.md 7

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

@@table results-v2.md 5

Protocol metric 10 (ablation stability under rewrites) for V2; V2.0 and
V2.1 build identical interventions on every rewrite of every game with
reference variants, so these are both builds' numbers. Test set,
ownership (dev and delete-group: `tables/results-v2__0*.csv`):

@@table results-v2.md 8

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
- **The definitive language indicator marks real rules as language** on
  dev (Corridor's eight `inside` facts, the boundary rule; Breakthrough's
  two `goalrow` facts, the far-row win): fixed tables that are rules.
  Recorded; handled post-freeze by the fixed-table amendment.

### 7.8 Superseded version V2.0 and the delete-group procedure

Appendix A gives the delete-group totals and lines; Appendix B gives
V2.0's columns and lines for every metric.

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

@@table results-test.md 6

Dev per game:

@@table results-dev.md 19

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

V2.0 against V1:

@@table results-v2.md 4

Reviewers' recurring reason for preferring V1: V2.0's rule level leaves
core statements ungrouped and splits rules into one-statement fragments
("leaves the core take-and-shrink-pile rule ungrouped", Nim). The likely
cause is the dev-fixed threshold t = 0.9 together with C9's token
split.

V2.1 (the retry) against V1 and V2.0 (the dev ratings chose the design,
so only the test ratings are an independent check):

@@table results-v21.md 6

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
status: @@value human_check.

@@table_opt results-human-check.md 1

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

@@table results-v21.md 2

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
- The validation pass after stages 3-4 (#363) found and fixed nine
  defects in the scoring, each with a test that fails on the old code:

@@table results-dev.md 12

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
- **Few games.** 5 dev and 10 test games carry targeted rules (12 and
  20 rules); 7 and 15 games for grouping metrics. Intervals are over
  games and are wide.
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
- **Test set seen before V2.** The author of V2 had seen the published
  V0, V1 and baseline test tables; V2's own numbers were unseen until
  after its freeze.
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

@@vt_totals main delete_group dev

**Test set:**

@@vt_totals main delete_group test

@@vt_lines main delete_group

## Appendix B. Superseded versions: V2.0 and V2.1

V2.0 is V2's first frozen build, superseded by V2.1 (the user's
decision, 2026-12-01); V2.1 was superseded by V2.2 (the user's
decision, 2026-12-07). V2.0, V2.1 and V2.2 have the same candidates and
interventions, so their M1-M10 are equal by construction (checked on
every game); they differ on M11-M12, the displayed rule level.

**Ownership, development set:**

@@vt_totals superseded ownership dev

**Ownership, test set:**

@@vt_totals superseded ownership test

@@vt_lines superseded ownership

**Delete-group** (development and test sets):

(Per-game and total cells: `tables/vt_superseded_delete_group_m*.csv`.)

(The superseded builds' comparison lines under delete-group: `tables/vt_comparison_lines.csv`, part `superseded`, procedure `delete_group`.)

## Appendix C. Index of the CSV tables

Every Markdown table of the Paper A results documents is exported as one
CSV in `tables/`, named `<document>__<NN>_<heading>.csv` (NN = the
table's position in the document):

@@csv_index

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
  @@value representative; V2.0 and V2.1 are superseded.
