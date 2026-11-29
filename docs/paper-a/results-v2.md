# Paper A: LGREF V2.0 against V1, development and test sets

Issue #423. V2.0 is the method of `lgref-v2-proposal.md`, declared in
`lgref-v2-declaration.md` before any code or run, with its three open
settings fixed on the development set only and frozen in
`lgref-v2-freeze.md` (frozen code 0ed85de, on main in 7aa677b). It was
then run **once** on the test set (`runs/v2_exp1_test.json`). Every
table below is generated from the saved runs by `lgref.bench.v2_results`
and checked by `lgref/tests/test_lgref_v2_results.py`; the full tables,
every metric for every column, are in `grouping-version-tables.md`.

**Definitions.** For each targeted rule, a method's **closest ablation**
A is its valid, non-empty intervention that changes something and has
the fewest **rule changes**: |atoms(A) Δ atoms(R)| over legal moves,
endings, payoffs and successors on the state set S, against the
reference ablation R (0 = functionally **exact**). Metrics 2-4 are the
same count restricted to legal moves, endings or payoffs. A comparison
of two methods counts, over the rules, **wins / ties / losses**: a win
is a smaller value; a rule with no valid ablation loses to any value,
and two such rules tie. **V2 top-k** is V2 scored on its top k
interventions by focus (the C6 ranking, which reads no reference), k =
V1's intervention count on the game, so that V2 cannot win by trying
more.

## Objective results

### The declared comparison

The claim, declared before the run: on the test set, V2 has more wins
than losses against V1 on Metric 1 (ownership), and no per-kind table
(Metrics 2-4) has more losses than wins. Wins / ties / losses of the
column against V1 (V1.8):

<!-- claim:begin -->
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
<!-- claim:end -->

**The claim holds on the test set**, for V2 and for the budget-matched
V2, under both procedures. On Metric 1 under ownership, V2 is closer to
the reference than V1 on all 20 test rules. The budget-matched V2 also
wins all 20, but loses 5 legal-move comparisons (it has more wins
there, so the claim's condition still holds).

### Exact rules

<!-- exact:begin -->
| set | procedure | V1 (V1.8) | V2 (V2.0) | V2 top-k (budget-matched) |
|---|---|---|---|---|
| test | ownership | 0 exact, 17 valid, of 20 | 13 exact, 20 valid, of 20 | 1 exact, 20 valid, of 20 |
| test | delete-group | 2 exact, 17 valid, of 20 | 15 exact, 20 valid, of 20 | 2 exact, 20 valid, of 20 |
| dev | ownership | 1 exact, 10 valid, of 12 | 8 exact, 12 valid, of 12 | 1 exact, 12 valid, of 12 |
| dev | delete-group | 1 exact, 7 valid, of 12 | 7 exact, 12 valid, of 12 | 1 exact, 12 valid, of 12 |
<!-- exact:end -->

V2 has a valid ablation for every rule on both sets; V1 for 17 of 20
test rules (ownership). V2's exact rules come from its candidates of one
statement and its name-token groups; the budget-matched V2 has few exact
rules (the most focused interventions are rarely the exact ones), yet
is closer than V1 on every test rule under ownership.

### Every other metric

Breakage, fragility, shortfall, the valid rate, play-outs and
consistency are in `grouping-version-tables.md`, each with its V2 − V1
line for both sets. One caution there: the budget-matched V2's valid
rate is 1.000 by construction, since its ranking puts valid
interventions first.

**V0 re-drawn to V2's shapes** (30 draws, the null for V2): see the
`V0 (V2 shapes)` column of `grouping-version-tables.md`. Its leaves are
V2's leaves under any permutation, so it shares every exact rule a
single statement gives; it measures what V2's larger candidates add over
random ones of the same shapes.

## Subjective results (labelled)

### Blind per-pair rating, V2 against V1 (kind b)

The protocol declared in `lgref-v2-declaration.md` (S3's): for each
game, V2's rule level and V1's grouping shown as A and B, the side drawn
per game from a seeded hash, method names hidden, shared groups listed
once and V2's shared members listed apart; **one fresh Claude reviewer
per game**, which saw only its packet (`review-v2/v2_v1/<game>/`). The
development ratings were made after the freeze, so they shaped nothing.

<!-- rating:begin -->
| set | games | V2 better | tie | V1 better | identical | per game |
|---|---|---|---|---|---|---|
| dev | 7 | 3 | 0 | 4 | 0 | tictactoe V2, nim V1, corridor V1, breakthrough5 V1, othello4 V2, dropthree V1, montyhall V2 |
| test | 15 | 4 | 0 | 11 | 0 | skirmish V1, muddychildren V1, kuhnpoker V1, leducholdem V2, russiancards V1, cherylsbirthday V2, kalah_mini V1, dotsboxes_2x2 V1, hex_3x3 V1, checkers_4x4 V1, foxgeese_mini V1, chomp_3x3 V2, synth_independent V1, synth_shared V2, synth_redundant V1 |
<!-- rating:end -->

**V1's grouping is preferred**, on 4 of 7 development games and 11 of 15
test games. The reviewers' recurring reason is that V2's rule level
leaves core statements **ungrouped** and splits rules into
**one-statement fragments**: "leaves the core take-and-shrink-pile rule
ungrouped" (Nim), "shatters these into single-statement fragments by
predicate" (checkers). The likely cause is the C5 threshold fixed on
the development set, 0.9: only pairs together in at least 90% of the 16
consensus runs stay together, so many statements fall out of every
community, and C9 then splits what remains by name token. The objective
results are not affected, since the candidates include every statement
and every name-token group; what is shown as the game's rules is. Any
change would be V2.1, run on both sets and reported beside V2.0.

BCubed F1 against the provisional reference sheets (kind a) is Metric 12
of `grouping-version-tables.md`.

## Caveats

- **The test set was run once**, with the frozen V2.0. One correction
  was made before that run, from development evidence only (the C4
  correction, `lgref-v2-freeze.md`).
- The author of V2 had seen the published test tables of V0, V1 and the
  baselines before building it (disclosed in the declaration); no V2
  number was seen before the freeze.
- The reviewers are Claude agents, the same model family as the method's
  author; one reviewer per game; 7 and 15 games.
- The test set's targeted rules span few statements, like the
  development set's, so V2's upper levels (C2) are still untested on
  rules that span many statements.
