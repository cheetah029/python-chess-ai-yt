# LGREF V2.2 with every decision built in: the development check (#499)

**Iteration 1 (amendment 1): did not meet R1′ (0.9559 < 0.9564).**
Criterion D is now D(b) (amendment 3, decided by the user **after**
these results were seen; every D below is recomputed under it from the
saved runs, and the first-declared D is kept beside it). V2.2
is **in development** (the user's decision, 2026-12-06): it keeps being
developed on the dev games until the user approves it; iteration 2 is
amendment 2 of the declaration. Nothing was run on the test set or Royal
Chess. V2.1 stays V2's representative.

The design and its criteria are declared in `lgref-v22-declaration.md`
(amendment 1, f0ae8af, committed before the code d447c59). An early
freeze made before the user's later decisions (521bc85) is withdrawn as a
pre-decision draft (`lgref-v22-withdrawn-draft-freeze.md`).

Runs (all on the 8 development games: the 7 frozen ones and homestead):
`runs/v22c_exp4_dev.json` (consistency, at ee82250),
`runs/v22c_rule_level_dev.json` (snapshot, at ee82250),
`runs/v22c_display_dev.json` (displayed-group removals, at d0cd9d8),
`runs/v22c_exp1_dev.json` and `runs/v22c_exp1_homestead_dev.json` (the
pool, at ee82250), `runs/v22c_nim_diagnosis_dev.json` (diagnosis). The
tables below are printed by `python -m lgref.bench.v22_results print`
and checked against it by `lgref/tests/test_lgref_v22_results.py`.

**Homestead's part of D is now in** (its displayed-group removal run
finished after about 15 hours, `runs/v22c_display_dev.json`, at d0cd9d8).
Over the 8 dev games, **D(b) holds for iteration 1: 17 / 42 / 13 on 72
both-valid rules** (ownership; homestead alone: 15 / 30 / 0 on 45 rules,
validity 30/44 for V2.2 against 17/26 for V2.1). The first-declared D
over all covered rules is 20 / 42 / 17. Iteration 1 still did not meet
R1′ (0.9559), which is why iteration 2 followed.


## Every round of V2.2 (all kept and runnable)

V2.2 keeps one version number through its development; each round is a
method in `lgref.bench.methods.V2_METHODS`. Consistency is on the 7
frozen dev games (bar 0.9564); the removal check is V2.2 against V2.1,
own removals, with "neither matches", over the dev games measured.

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

## The decisions, and how each was handled

| # | decision | handled |
|---|---|---|
| 1 | no overlap | built (d447c59): a tie between groups goes to the smallest SHA-256 of the statements' text; every statement in exactly one group on 8 of 8 games |
| 2 | "also used by" note | built: display only, tested to change no intervention; shown in `docs/paper-a/groupings-v22/` for the 8 dev games (test games not rendered) |
| 3 | pool + displayed groups | built: failures recorded, never raised (tested); pool-only results equal V2.0's saved run on all 13 targeted rules, both procedures |
| 4 | framing | declared in amendment 1 with the user's wording and reporting order, used here |
| 5 | displayed-group removals against the #505 references | built (`lgref/bench/v22_display.py`); criterion D |
| 6 | patterns A and B | measured; dev shows both; A fixed by C13 (consumer placement), B measured, not fixed; the Royal Chess disclosure is in the declaration |

## The criteria, in the declared order

Evidence of rule-grouping effectiveness is (a) the removals of the
displayed groups, plus (b) consistency (Metric 11), the reference-sheet
match (Metric 12) and the human check. The pool metrics are the
ablation baseline and what the groups add, never a measure of grouping
effectiveness.

<!-- criteria_all:begin -->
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
<!-- criteria_all:end -->

## 1. Displayed-group removals (criterion D)

Closest displayed-group removal per covered rule (best over the rule's
admissible readings), V2.2 against V2.1:

**D(b)** (amendment 3, decided by the user after these results were seen, because D was mostly measuring validity): only rules where both methods have a valid closest removal are compared; validity rates and the both-valid rules per game beside it.

<!-- d_b:begin -->
| procedure | game | covered rules | both-valid rules | neither matches | V2.2 valid / groups | V2.1 valid / groups | D(b) V2.2 vs V2.1 |
|---|---|---|---|---|---|---|---|
| ownership | tictactoe | 4 | 0 | 0 | 0/5 | 1/6 | nothing to compare |
| ownership | nim | 3 | 0 | 0 | 1/6 | 0/7 | nothing to compare |
| ownership | corridor | 6 | 6 | 3 | 3/9 | 5/9 | 0 / 4 / 2 |
| ownership | breakthrough5 | 5 | 5 | 4 | 3/8 | 3/9 | 0 / 4 / 1 |
| ownership | othello4 | 6 | 6 | 0 | 3/9 | 3/9 | 0 / 4 / 2 |
| ownership | dropthree | 5 | 5 | 5 | 1/7 | 1/6 | 0 / 5 / 0 |
| ownership | montyhall | 5 | 5 | 0 | 2/10 | 2/9 | 0 / 5 / 0 |
| ownership | homestead | 45 | 45 | 27 | 30/44 | 17/26 | 15 / 30 / 0 |
| ownership | **total** | 79 | 72 | 39 | 43/98 (44%) | 32/81 (40%) | **15 / 52 / 5** |
| delete_group | tictactoe | 4 | 0 | 0 | 0/5 | 2/6 | nothing to compare |
| delete_group | nim | 3 | 0 | 0 | 0/6 | 0/7 | nothing to compare |
| delete_group | corridor | 6 | 6 | 0 | 5/9 | 6/9 | 0 / 4 / 2 |
| delete_group | breakthrough5 | 5 | 0 | 0 | 0/8 | 2/9 | nothing to compare |
| delete_group | othello4 | 6 | 6 | 3 | 1/9 | 2/9 | 0 / 3 / 3 |
| delete_group | dropthree | 5 | 5 | 0 | 1/7 | 2/6 | 0 / 2 / 3 |
| delete_group | montyhall | 5 | 5 | 0 | 2/10 | 2/9 | 0 / 5 / 0 |
| delete_group | homestead | 45 | 45 | 0 | 33/44 | 18/26 | 39 / 6 / 0 |
| delete_group | **total** | 79 | 67 | 3 | 42/98 (43%) | 34/81 (42%) | **39 / 20 / 8** |

Control for "neither matches": V0 (random_matched, seed 0), one draw.
<!-- d_b:end -->

The first-declared D, over all covered rules (reported, superseded):

<!-- display:begin -->
| procedure | rule changes (Metric 1) | in legal moves (Metric 2) | in endings (Metric 3) | in payoffs (Metric 4) | breakage (Metric 6) | fragility (Metric 7) | shortfall (Metric 8) | exact rules V2.2 / V2.1 | valid removals V2.2 / V2.1 |
|---|---|---|---|---|---|---|---|---|---|
| ownership | 20 / 42 / 17 | 18 / 22 / 39 | 3 / 67 / 9 | 3 / 65 / 11 | 17 / 57 / 5 | 19 / 53 / 7 | 18 / 46 / 15 | 17 / 6 | 43/98 / 32/81 |
| delete_group | 39 / 20 / 20 | 12 / 23 / 44 | 1 / 61 / 17 | 35 / 28 / 16 | 10 / 58 / 11 | 16 / 22 / 41 | 14 / 43 / 22 | 17 / 8 | 42/98 / 34/81 |

Cells: V2.2 wins / ties / losses against V2.1, over 79 covered rules of 8 games.
<!-- display:end -->

### D's support per game (ownership)

<!-- support:begin -->
| game | V2.2 groups | V2.2 valid | V2.2 invalid: why | V2.1 groups | V2.1 valid | V2.1 invalid: why | D here |
|---|---|---|---|---|---|---|---|
| tictactoe | 5 | 0 | ill-formed in its own play 1, roles removed 1, stuck state 1, unplayable at the start 2 | 6 | 1 | empty (nothing removable) 1, ill-formed in its own play 1, roles removed 1, stuck state 1, unplayable at the start 1 | weak: one method has 0 valid |
| nim | 6 | 1 | ill-formed in its own play 2, roles removed 1, stuck state 1, unplayable at the start 1 | 7 | 0 | empty (nothing removable) 1, ill-formed in its own play 2, roles removed 1, stuck state 1, unplayable at the start 2 | weak: one method has 0 valid |
| corridor | 9 | 3 | empty (nothing removable) 2, ill-formed in its own play 1, roles removed 1, stuck state 1, unplayable at the start 1 | 9 | 5 | empty (nothing removable) 1, ill-formed in its own play 1, roles removed 1, unplayable at the start 1 | supported |
| breakthrough5 | 8 | 3 | ill-formed in its own play 1, roles removed 1, stuck state 1, unplayable at the start 2 | 9 | 3 | empty (nothing removable) 2, ill-formed in its own play 1, roles removed 1, stuck state 1, unplayable at the start 1 | supported |
| othello4 | 9 | 3 | empty (nothing removable) 2, ill-formed in its own play 1, roles removed 1, unplayable at the start 2 | 9 | 3 | empty (nothing removable) 2, ill-formed in its own play 1, roles removed 1, two goal values 1, unplayable at the start 1 | supported |
| dropthree | 7 | 1 | empty (nothing removable) 1, ill-formed in its own play 1, roles removed 1, stuck state 1, unplayable at the start 2 | 6 | 1 | empty (nothing removable) 1, ill-formed in its own play 1, roles removed 1, stuck state 1, unplayable at the start 1 | weak: one method has 1 valid |
| montyhall | 10 | 2 | empty (nothing removable) 1, ill-formed in its own play 1, roles removed 1, stuck state 3, unplayable at the start 2 | 9 | 2 | empty (nothing removable) 1, ill-formed in its own play 1, roles removed 1, stuck state 2, unplayable at the start 2 | supported |
| homestead | 44 | 30 | empty (nothing removable) 6, ill-formed in its own play 2, roles removed 1, stuck state 2, two goal values 2, unplayable at the start 1 | 26 | 17 | empty (nothing removable) 3, roles removed 1, stuck state 3, two goal values 1, unplayable at the start 1 | supported |
<!-- support:end -->

Most removals of a whole displayed group leave an invalid game: a role
removed, no legal move at the start, a stuck state, ill-formed play.
**D is weak on tic-tac-toe, Nim and drop-three**: one method has at most
one valid removal there, so a single group decides every rule of the
game (on tic-tac-toe V2.2 has none, and loses all 4 rules). D was not
changed because of this.

## 2. Consistency (Metric 11): why R1′ fails

The 7-game mean is 0.9559 against V1's 0.9564; the drop is on Nim
(0.866; the withdrawn draft had 0.935). Diagnosis on Nim (5 seeds, the
same computation as Experiment 4), the content-hash tie rule × C13:

| rewrite | no C13, ties shared | no C13, content hash | C13, ties shared | C13, content hash (V2.2) |
|---|---|---|---|---|
| scramble | 1.000 | 1.000 | 1.000 | 1.000 |
| reorder | 1.000 | 1.000 | 1.000 | 1.000 |
| extract | 0.854 | 0.829 | 0.931 | 0.793 |
| inline | 0.838 | 0.838 | 0.849 | 0.835 |
| duplicate | 0.915 | 0.917 | 0.846 | 0.798 |
| permute | 1.000 | 1.000 | 1.000 | 0.770 |

Only the combination loses under `permute` (1.000 to 0.770): C13 creates
ties on Nim (5 of them), and `permute` rotates helper arguments, which
changes the statements' text, so the content hash breaks the ties
differently. Under `extract` and `duplicate` the combination is also the
lowest. The tie rule reads text by the user's choice (a seeded hash of
content); a tie rule invariant to these rewrites would be a design
change for the user to decide, not made here.

## 3. Groups, purity, BCubed, patterns, per game

<!-- games_all:begin -->
| game | statements | purity V2.1 -> V2.2 | largest group | groups | one-statement groups | BCubed V2.1 -> V2.2 | consistency V2.2 | pattern A V2.1 / without C13 / V2.2 | pattern B V2.1 / V2.2 | C13 moves | ties | displayed candidates |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| breakthrough5 | 75 | 2.173 -> 1.880 | 21 -> 21 | 10 -> 9 | 0 -> 0 | 0.741 -> 0.822 | 0.9657 | 3 / 3 / 0 | 2 / 0 | 4 | 0 | 8 |
| corridor | 44 | 1.318 -> 1.477 | 8 -> 8 | 10 -> 10 | 0 -> 0 | 0.663 -> 0.606 | 0.9766 | 0 / 0 / 0 | 0 / 1 | 1 | 0 | 9 |
| dropthree | 45 | 1.778 -> 1.600 | 13 -> 13 | 7 -> 8 | 0 -> 0 | 0.663 -> 0.704 | 0.9955 | 0 / 0 / 0 | 0 / 2 | 5 | 0 | 7 |
| homestead | 303 | 14.066 -> 3.970 | 91 -> 26 | 27 -> 45 | 0 -> 0 | 0.410 -> 0.604 | 0.9422 | 3 / 2 / 2 | 23 / 12 | 31 | 3 | 44 |
| montyhall | 30 | 1.172 -> 0.966 | 6 -> 4 | 10 -> 11 | 1 -> 1 | 0.731 -> 0.775 | 0.9957 | 0 / 0 / 0 | 0 / 0 | 0 | 0 | 10 |
| nim | 22 | 0.682 -> 1.000 | 5 -> 6 | 8 -> 7 | 0 -> 0 | 0.720 -> 0.650 | 0.8660 | 0 / 0 / 0 | 0 / 0 | 2 | 5 | 6 |
| othello4 | 75 | 1.360 -> 1.267 | 16 -> 17 | 10 -> 10 | 0 -> 0 | 0.590 -> 0.620 | 0.9159 | 0 / 0 / 0 | 0 / 1 | 13 | 0 | 9 |
| tictactoe | 35 | 1.543 -> 1.600 | 11 -> 13 | 7 -> 6 | 0 -> 0 | 0.654 -> 0.702 | 0.9760 | 0 / 0 / 0 | 0 / 0 | 2 | 0 | 5 |
<!-- games_all:end -->

## 4. The pool (baseline, not grouping effectiveness)

Targeted rules of the 5 frozen games with targeted references, and
homestead (V1 has no homestead run, so the V1 columns cover the 5):

<!-- pool:begin -->
| procedure | metric | pool only vs V1 | pool + groups vs V1 | rules improved by the groups |
|---|---|---|---|---|
| ownership | Metric 1: rule changes (all kinds) | 11 / 1 / 0 | 11 / 1 / 0 | 0 of 16 |
| ownership | Metric 2: in legal moves | 10 / 1 / 1 | 10 / 1 / 1 | 0 of 16 |
| ownership | Metric 3: in endings | 9 / 3 / 0 | 9 / 3 / 0 | 0 of 16 |
| ownership | Metric 4: in payoffs | 10 / 2 / 0 | 10 / 2 / 0 | 0 of 16 |
| ownership | Metric 5: in successors (representation-dependent) | 11 / 1 / 0 | 11 / 1 / 0 | 0 of 16 |
| ownership | Metric 6: breakage (collateral > 0) | 8 / 4 / 0 | 8 / 4 / 0 | 0 of 16 |
| ownership | Metric 7: fragility (other rules broken) | 5 / 7 / 0 | 5 / 7 / 0 | 0 of 16 |
| ownership | Metric 8: shortfall | 8 / 2 / 2 | 8 / 2 / 2 | 0 of 16 |
| delete_group | Metric 1: rule changes (all kinds) | 11 / 1 / 0 | 11 / 1 / 0 | 0 of 16 |
| delete_group | Metric 2: in legal moves | 5 / 5 / 2 | 5 / 5 / 2 | 0 of 16 |
| delete_group | Metric 3: in endings | 8 / 4 / 0 | 8 / 4 / 0 | 0 of 16 |
| delete_group | Metric 4: in payoffs | 11 / 1 / 0 | 11 / 1 / 0 | 0 of 16 |
| delete_group | Metric 5: in successors (representation-dependent) | 9 / 3 / 0 | 9 / 3 / 0 | 0 of 16 |
| delete_group | Metric 6: breakage (collateral > 0) | 7 / 5 / 0 | 7 / 5 / 0 | 0 of 16 |
| delete_group | Metric 7: fragility (other rules broken) | 8 / 4 / 0 | 8 / 4 / 0 | 0 of 16 |
| delete_group | Metric 8: shortfall | 7 / 4 / 1 | 7 / 4 / 1 | 0 of 16 |
<!-- pool:end -->

The displayed groups improve the closest ablation of no targeted rule:
what they ADD to ablation on the development set is nothing.

## Limitation

Before the displayed-group removals were added, the displayed grouping
was judged only by its stability (Metric 11) and by references Claude
made (Metric 12, and the blind ratings). Purity, BCubed and the patterns
read sheets written by Claude; the full references (#505) were written
blind, by a fresh Claude agent.

## Old bug found during the run

The first displayed-group runner held all 50 homestead reference
behaviours at once; the memory watchdog stopped it at 7.5 GB and its 7
finished games were lost (it wrote only at the end). Fixed in d0cd9d8:
only each reference's changed atoms are kept (tested equal to
Experiment 1's metrics), and the record is written after each game. The
homestead run still reaches about 10 GB, from the candidate behaviours
over its large state set.


---

# Development iteration 2 (amendment 2): a tie rule that reads no text

**Result: meets R1′ (0.9620), but D on the 7 frozen games is unchanged
(first-declared D 5 / 12 / 17; D(b) 2 / 12 / 13 on 27 both-valid rules) and C fails on homestead (one one-statement group against
V2.1's none).** Homestead's D was not run for this iteration (6-8 hours;
only after the coordinator agrees), so D covers 7 of 8 games. Runs:
`runs/v22i2_exp4_dev.json` (7 frozen games), `runs/v22i2_display_dev.json`
(7 frozen games, one process per game, merged),
`runs/v22i2_rule_level_dev.json` (8 games). Printed by
`python -m lgref.bench.v22_results print --iteration 2`.

**D(b)** (amendment 3, decided by the user after these results were seen, because D was mostly measuring validity): only rules where both methods have a valid closest removal are compared; validity rates and the both-valid rules per game beside it.

<!-- d_b:begin -->
| procedure | game | covered rules | both-valid rules | neither matches | V2.2 valid / groups | V2.1 valid / groups | D(b) V2.2 vs V2.1 |
|---|---|---|---|---|---|---|---|
| ownership | tictactoe | 4 | 0 | 0 | 0/5 | 1/6 | nothing to compare |
| ownership | nim | 3 | 0 | 0 | 1/6 | 0/7 | nothing to compare |
| ownership | corridor | 6 | 6 | 3 | 3/9 | 5/9 | 0 / 4 / 2 |
| ownership | breakthrough5 | 5 | 5 | 4 | 3/8 | 3/9 | 0 / 4 / 1 |
| ownership | othello4 | 6 | 6 | 0 | 3/9 | 3/9 | 0 / 4 / 2 |
| ownership | dropthree | 5 | 5 | 5 | 1/7 | 1/6 | 0 / 5 / 0 |
| ownership | montyhall | 5 | 5 | 0 | 2/10 | 2/9 | 0 / 5 / 0 |
| ownership | **total** | 34 | 27 | 12 | 13/54 (24%) | 15/55 (27%) | **0 / 22 / 5** |
| delete_group | tictactoe | 4 | 0 | 0 | 0/5 | 2/6 | nothing to compare |
| delete_group | nim | 3 | 0 | 0 | 0/6 | 0/7 | nothing to compare |
| delete_group | corridor | 6 | 6 | 0 | 5/9 | 6/9 | 0 / 4 / 2 |
| delete_group | breakthrough5 | 5 | 0 | 0 | 0/8 | 2/9 | nothing to compare |
| delete_group | othello4 | 6 | 6 | 3 | 1/9 | 2/9 | 0 / 3 / 3 |
| delete_group | dropthree | 5 | 5 | 0 | 1/7 | 2/6 | 0 / 2 / 3 |
| delete_group | montyhall | 5 | 5 | 0 | 2/10 | 2/9 | 0 / 5 / 0 |
| delete_group | **total** | 34 | 22 | 3 | 9/54 (17%) | 16/55 (29%) | **0 / 14 / 8** |

Control for "neither matches": V0 (random_matched, seed 0), one draw.
<!-- d_b:end -->

The first-declared D, over all covered rules (reported, superseded):

<!-- display:begin -->
| procedure | rule changes (Metric 1) | in legal moves (Metric 2) | in endings (Metric 3) | in payoffs (Metric 4) | breakage (Metric 6) | fragility (Metric 7) | shortfall (Metric 8) | exact rules V2.2 / V2.1 | valid removals V2.2 / V2.1 |
|---|---|---|---|---|---|---|---|---|---|
| ownership | 5 / 12 / 17 | 3 / 19 / 12 | 3 / 22 / 9 | 3 / 20 / 11 | 3 / 26 / 5 | 7 / 20 / 7 | 3 / 16 / 15 | 3 / 4 | 13/54 / 15/55 |
| delete_group | 0 / 14 / 20 | 0 / 17 / 17 | 1 / 16 / 17 | 2 / 16 / 16 | 0 / 23 / 11 | 0 / 16 / 18 | 3 / 16 / 15 | 3 / 3 | 9/54 / 16/55 |

Cells: V2.2 wins / ties / losses against V2.1, over 34 covered rules of 7 games.
<!-- display:end -->
<!-- criteria_all:begin -->
| criterion | V2.2 | bar | holds |
|---|---|---|---|
| D(b) displayed-group removals, Metric 1, ownership, both-valid rules only: V2.2 against V2.1 (wins / ties / losses; 27 both-valid rules of 7 dev games; 12 neither matches) | 0 / 22 / 5 | losses <= wins | **no** |
| R1' consistency, 7 frozen mean (at least V1) | 0.9620 | 0.9564 | yes |
| P1 purity, homestead (at most 5.0) | 3.9669 | 5.0000 | yes |
| P2 purity, 7 frozen mean (no higher than V2.1) | 1.3985 | 1.4323 | yes |
| B BCubed, 7 frozen mean (no lower than V2.1) | 0.6971 | 0.6803 | yes |
| B BCubed, homestead (no lower than V2.1) | 0.6047 | 0.4097 | yes |
| M pool-only candidates and contexts equal V2.0 (games) | 8 | 8 | yes |
| C exactly one group each, no fusing, I4 (games) | 8 | 8 | yes |
| C one-statement groups, 7 frozen (no more than V2.1) | 1 | 1 | yes |
| C one-statement groups, large (no more than V2.1) | 1 | 0 | **no** |
| A pattern A, 8 dev games (fewer than without C13) | 2 | 5 | yes |
| B pattern B, 8 dev games (no more than V2.1) | 16 | 25 | yes |
<!-- criteria_all:end -->
<!-- games_all:begin -->
| game | statements | purity V2.1 -> V2.2 | largest group | groups | one-statement groups | BCubed V2.1 -> V2.2 | consistency V2.2 | pattern A V2.1 / without C13 / V2.2 | pattern B V2.1 / V2.2 | C13 moves | ties | displayed candidates |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| breakthrough5 | 75 | 2.173 -> 1.880 | 21 -> 21 | 10 -> 9 | 0 -> 0 | 0.741 -> 0.822 | 0.9657 | 3 / 3 / 0 | 2 / 0 | 4 | 0 | 8 |
| corridor | 44 | 1.318 -> 1.477 | 8 -> 8 | 10 -> 10 | 0 -> 0 | 0.663 -> 0.606 | 0.9766 | 0 / 0 / 0 | 0 / 1 | 1 | 0 | 9 |
| dropthree | 45 | 1.778 -> 1.600 | 13 -> 13 | 7 -> 8 | 0 -> 0 | 0.663 -> 0.704 | 0.9955 | 0 / 0 / 0 | 0 / 2 | 5 | 0 | 7 |
| homestead | 303 | 14.066 -> 3.967 | 91 -> 26 | 27 -> 46 | 0 -> 1 | 0.410 -> 0.605 | not run | 3 / 2 / 2 | 23 / 12 | 31 | 3 | 45 |
| montyhall | 30 | 1.172 -> 0.966 | 6 -> 4 | 10 -> 11 | 1 -> 1 | 0.731 -> 0.775 | 0.9957 | 0 / 0 / 0 | 0 / 0 | 0 | 0 | 10 |
| nim | 22 | 0.682 -> 1.000 | 5 -> 6 | 8 -> 7 | 0 -> 0 | 0.720 -> 0.650 | 0.9121 | 0 / 0 / 0 | 0 / 0 | 2 | 5 | 6 |
| othello4 | 75 | 1.360 -> 1.267 | 16 -> 17 | 10 -> 10 | 0 -> 0 | 0.590 -> 0.620 | 0.9164 | 0 / 0 / 0 | 0 / 1 | 13 | 0 | 9 |
| tictactoe | 35 | 1.543 -> 1.600 | 11 -> 13 | 7 -> 6 | 0 -> 0 | 0.654 -> 0.702 | 0.9718 | 0 / 0 / 0 | 0 / 0 | 2 | 0 | 5 |
<!-- games_all:end -->
<!-- support:begin -->
| game | V2.2 groups | V2.2 valid | V2.2 invalid: why | V2.1 groups | V2.1 valid | V2.1 invalid: why | D here |
|---|---|---|---|---|---|---|---|
| tictactoe | 5 | 0 | ill-formed in its own play 1, roles removed 1, stuck state 1, unplayable at the start 2 | 6 | 1 | empty (nothing removable) 1, ill-formed in its own play 1, roles removed 1, stuck state 1, unplayable at the start 1 | weak: one method has 0 valid |
| nim | 6 | 1 | ill-formed in its own play 2, roles removed 1, stuck state 1, unplayable at the start 1 | 7 | 0 | empty (nothing removable) 1, ill-formed in its own play 2, roles removed 1, stuck state 1, unplayable at the start 2 | weak: one method has 0 valid |
| corridor | 9 | 3 | empty (nothing removable) 2, ill-formed in its own play 1, roles removed 1, stuck state 1, unplayable at the start 1 | 9 | 5 | empty (nothing removable) 1, ill-formed in its own play 1, roles removed 1, unplayable at the start 1 | supported |
| breakthrough5 | 8 | 3 | ill-formed in its own play 1, roles removed 1, stuck state 1, unplayable at the start 2 | 9 | 3 | empty (nothing removable) 2, ill-formed in its own play 1, roles removed 1, stuck state 1, unplayable at the start 1 | supported |
| othello4 | 9 | 3 | empty (nothing removable) 2, ill-formed in its own play 1, roles removed 1, unplayable at the start 2 | 9 | 3 | empty (nothing removable) 2, ill-formed in its own play 1, roles removed 1, two goal values 1, unplayable at the start 1 | supported |
| dropthree | 7 | 1 | empty (nothing removable) 1, ill-formed in its own play 1, roles removed 1, stuck state 1, unplayable at the start 2 | 6 | 1 | empty (nothing removable) 1, ill-formed in its own play 1, roles removed 1, stuck state 1, unplayable at the start 1 | weak: one method has 1 valid |
| montyhall | 10 | 2 | empty (nothing removable) 1, ill-formed in its own play 1, roles removed 1, stuck state 3, unplayable at the start 2 | 9 | 2 | empty (nothing removable) 1, ill-formed in its own play 1, roles removed 1, stuck state 2, unplayable at the start 2 | supported |
<!-- support:end -->

**Why C fails.** The structural tie rule leaves a fragment alone when
two tied groups are structurally identical. On homestead that is
`purse(P) :- true(has(P,coin,N)) & atleast(N,2)`, tied between the
`(buy, subject)` groups, which have the same structure. Iteration 1's
text hash put it in one of them arbitrarily.

**Why D did not move.** The 7 frozen games' displayed groups are the
same as iteration 1's at seed 0 (the tie rule changes groups only where
there are ties: Nim's 5, broken the same way at seed 0 by both keys), so
the removals, and D, are the same.

**Time per step** (wall clock, this round; the 7 games' D in parallel;
cache cold):

```
display_nim 0 2s
display_montyhall 0 2s
display_corridor 0 6s
display_tictactoe 0 41s
display_dropthree 0 74s
exp4 0 283s
display_othello4 0 246s
display_breakthrough5 0 300s
snapshot 12s
```


---

# Development iteration 3 (amendment 3): a secondary tie key

**Result: R1′ met (0.9618); D(b) on the 7 frozen games 2 / 12 / 13 (27
both-valid rules): not met; C still fails on homestead.** The declared
secondary key (total C7 weight, then group size) does not resolve
homestead's `purse`: its two tied groups, (buy, woodcutter) and (buy,
dog), have the same mean and total weight, the same size and the same
structure, so by the declared rule it stays alone. A name-free,
order-free key cannot separate two groups that differ only in names. The
7 frozen games' groupings are unchanged, so D(b) is too. Homestead's D
not run. Runs: `runs/v22i3_exp4_dev.json`, `runs/v22i3_display_dev.json`,
`runs/v22i3_rule_level_dev.json`; printed by
`python -m lgref.bench.v22_results print --iteration 3`.

<!-- d_b:begin -->
| procedure | game | covered rules | both-valid rules | neither matches | V2.2 valid / groups | V2.1 valid / groups | D(b) V2.2 vs V2.1 |
|---|---|---|---|---|---|---|---|
| ownership | tictactoe | 4 | 0 | 0 | 0/5 | 1/6 | nothing to compare |
| ownership | nim | 3 | 0 | 0 | 1/6 | 0/7 | nothing to compare |
| ownership | corridor | 6 | 6 | 3 | 3/9 | 5/9 | 0 / 4 / 2 |
| ownership | breakthrough5 | 5 | 5 | 4 | 3/8 | 3/9 | 0 / 4 / 1 |
| ownership | othello4 | 6 | 6 | 0 | 3/9 | 3/9 | 0 / 4 / 2 |
| ownership | dropthree | 5 | 5 | 5 | 1/7 | 1/6 | 0 / 5 / 0 |
| ownership | montyhall | 5 | 5 | 0 | 2/10 | 2/9 | 0 / 5 / 0 |
| ownership | **total** | 34 | 27 | 12 | 13/54 (24%) | 15/55 (27%) | **0 / 22 / 5** |
| delete_group | tictactoe | 4 | 0 | 0 | 0/5 | 2/6 | nothing to compare |
| delete_group | nim | 3 | 0 | 0 | 0/6 | 0/7 | nothing to compare |
| delete_group | corridor | 6 | 6 | 0 | 5/9 | 6/9 | 0 / 4 / 2 |
| delete_group | breakthrough5 | 5 | 0 | 0 | 0/8 | 2/9 | nothing to compare |
| delete_group | othello4 | 6 | 6 | 3 | 1/9 | 2/9 | 0 / 3 / 3 |
| delete_group | dropthree | 5 | 5 | 0 | 1/7 | 2/6 | 0 / 2 / 3 |
| delete_group | montyhall | 5 | 5 | 0 | 2/10 | 2/9 | 0 / 5 / 0 |
| delete_group | **total** | 34 | 22 | 3 | 9/54 (17%) | 16/55 (29%) | **0 / 14 / 8** |

Control for "neither matches": V0 (random_matched, seed 0), one draw.
<!-- d_b:end -->

<!-- display:begin -->
| procedure | rule changes (Metric 1) | in legal moves (Metric 2) | in endings (Metric 3) | in payoffs (Metric 4) | breakage (Metric 6) | fragility (Metric 7) | shortfall (Metric 8) | exact rules V2.2 / V2.1 | valid removals V2.2 / V2.1 |
|---|---|---|---|---|---|---|---|---|---|
| ownership | 5 / 12 / 17 | 3 / 19 / 12 | 3 / 22 / 9 | 3 / 20 / 11 | 3 / 26 / 5 | 7 / 20 / 7 | 3 / 16 / 15 | 3 / 4 | 13/54 / 15/55 |
| delete_group | 0 / 14 / 20 | 0 / 17 / 17 | 1 / 16 / 17 | 2 / 16 / 16 | 0 / 23 / 11 | 0 / 16 / 18 | 3 / 16 / 15 | 3 / 3 | 9/54 / 16/55 |

Cells: V2.2 wins / ties / losses against V2.1, over 34 covered rules of 7 games.
<!-- display:end -->

<!-- criteria_all:begin -->
| criterion | V2.2 | bar | holds |
|---|---|---|---|
| D(b) displayed-group removals, Metric 1, ownership, both-valid rules only: V2.2 against V2.1 (wins / ties / losses; 27 both-valid rules of 7 dev games; 12 neither matches) | 0 / 22 / 5 | losses <= wins | **no** |
| R1' consistency, 7 frozen mean (at least V1) | 0.9618 | 0.9564 | yes |
| P1 purity, homestead (at most 5.0) | 3.9768 | 5.0000 | yes |
| P2 purity, 7 frozen mean (no higher than V2.1) | 1.3985 | 1.4323 | yes |
| B BCubed, 7 frozen mean (no lower than V2.1) | 0.6971 | 0.6803 | yes |
| B BCubed, homestead (no lower than V2.1) | 0.6044 | 0.4097 | yes |
| M pool-only candidates and contexts equal V2.0 (games) | 8 | 8 | yes |
| C exactly one group each, no fusing, I4 (games) | 8 | 8 | yes |
| C one-statement groups, 7 frozen (no more than V2.1) | 1 | 1 | yes |
| C one-statement groups, large (no more than V2.1) | 1 | 0 | **no** |
| A pattern A, 8 dev games (fewer than without C13) | 2 | 5 | yes |
| B pattern B, 8 dev games (no more than V2.1) | 16 | 25 | yes |
<!-- criteria_all:end -->

<!-- games_all:begin -->
| game | statements | purity V2.1 -> V2.2 | largest group | groups | one-statement groups | BCubed V2.1 -> V2.2 | consistency V2.2 | pattern A V2.1 / without C13 / V2.2 | pattern B V2.1 / V2.2 | C13 moves | ties | displayed candidates |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| breakthrough5 | 75 | 2.173 -> 1.880 | 21 -> 21 | 10 -> 9 | 0 -> 0 | 0.741 -> 0.822 | 0.9657 | 3 / 3 / 0 | 2 / 0 | 4 | 0 | 8 |
| corridor | 44 | 1.318 -> 1.477 | 8 -> 8 | 10 -> 10 | 0 -> 0 | 0.663 -> 0.606 | 0.9766 | 0 / 0 / 0 | 0 / 1 | 1 | 0 | 9 |
| dropthree | 45 | 1.778 -> 1.600 | 13 -> 13 | 7 -> 8 | 0 -> 0 | 0.663 -> 0.704 | 0.9955 | 0 / 0 / 0 | 0 / 2 | 5 | 0 | 7 |
| homestead | 303 | 14.066 -> 3.977 | 91 -> 26 | 27 -> 46 | 0 -> 1 | 0.410 -> 0.604 | not run | 3 / 2 / 2 | 23 / 12 | 31 | 3 | 45 |
| montyhall | 30 | 1.172 -> 0.966 | 6 -> 4 | 10 -> 11 | 1 -> 1 | 0.731 -> 0.775 | 0.9957 | 0 / 0 / 0 | 0 / 0 | 0 | 0 | 10 |
| nim | 22 | 0.682 -> 1.000 | 5 -> 6 | 8 -> 7 | 0 -> 0 | 0.720 -> 0.650 | 0.9118 | 0 / 0 / 0 | 0 / 0 | 2 | 5 | 6 |
| othello4 | 75 | 1.360 -> 1.267 | 16 -> 17 | 10 -> 10 | 0 -> 0 | 0.590 -> 0.620 | 0.9157 | 0 / 0 / 0 | 0 / 1 | 13 | 0 | 9 |
| tictactoe | 35 | 1.543 -> 1.600 | 11 -> 13 | 7 -> 6 | 0 -> 0 | 0.654 -> 0.702 | 0.9718 | 0 / 0 / 0 | 0 / 0 | 2 | 0 | 5 |
<!-- games_all:end -->

<!-- support:begin -->
| game | V2.2 groups | V2.2 valid | V2.2 invalid: why | V2.1 groups | V2.1 valid | V2.1 invalid: why | D here |
|---|---|---|---|---|---|---|---|
| tictactoe | 5 | 0 | ill-formed in its own play 1, roles removed 1, stuck state 1, unplayable at the start 2 | 6 | 1 | empty (nothing removable) 1, ill-formed in its own play 1, roles removed 1, stuck state 1, unplayable at the start 1 | weak: one method has 0 valid |
| nim | 6 | 1 | ill-formed in its own play 2, roles removed 1, stuck state 1, unplayable at the start 1 | 7 | 0 | empty (nothing removable) 1, ill-formed in its own play 2, roles removed 1, stuck state 1, unplayable at the start 2 | weak: one method has 0 valid |
| corridor | 9 | 3 | empty (nothing removable) 2, ill-formed in its own play 1, roles removed 1, stuck state 1, unplayable at the start 1 | 9 | 5 | empty (nothing removable) 1, ill-formed in its own play 1, roles removed 1, unplayable at the start 1 | supported |
| breakthrough5 | 8 | 3 | ill-formed in its own play 1, roles removed 1, stuck state 1, unplayable at the start 2 | 9 | 3 | empty (nothing removable) 2, ill-formed in its own play 1, roles removed 1, stuck state 1, unplayable at the start 1 | supported |
| othello4 | 9 | 3 | empty (nothing removable) 2, ill-formed in its own play 1, roles removed 1, unplayable at the start 2 | 9 | 3 | empty (nothing removable) 2, ill-formed in its own play 1, roles removed 1, two goal values 1, unplayable at the start 1 | supported |
| dropthree | 7 | 1 | empty (nothing removable) 1, ill-formed in its own play 1, roles removed 1, stuck state 1, unplayable at the start 2 | 6 | 1 | empty (nothing removable) 1, ill-formed in its own play 1, roles removed 1, stuck state 1, unplayable at the start 1 | weak: one method has 1 valid |
| montyhall | 10 | 2 | empty (nothing removable) 1, ill-formed in its own play 1, roles removed 1, stuck state 3, unplayable at the start 2 | 9 | 2 | empty (nothing removable) 1, ill-formed in its own play 1, roles removed 1, stuck state 2, unplayable at the start 2 | supported |
<!-- support:end -->

**Time per step** (wall clock; the 7 games' D in parallel, reference
cache cold because the measuring module changed; R1′ and the snapshot
alongside):

```
display_nim 0 2s
display_montyhall 0 2s
display_corridor 0 6s
snapshot 0 19s
display_tictactoe 0 42s
display_dropthree 0 75s
display_othello4 0 301s
exp4 0 358s
display_breakthrough5 0 372s
```


---

# Development iteration 4 (amendment 4): two alternatives for C, (i) and (iii)

Both are built behind one switch (`identify(majority='all' | 'alone')`;
methods `lgref_v22_maj_all`, `lgref_v22_maj_alone`); **the user picks one
after these results, and the paper reports both.** Against round 3, only
homestead's groups change on the 8 dev games at seed 0:

- **(i), majority for every helper:** 6 groups change; the statements
  moved are `less#17`, `less#18` (arithmetic helpers), `short#149`,
  `has#40`, `has#224` and `purse#106`.
- **(iii), majority only for fragments the tie keys leave alone:** 1
  group changes: `purse#106` joins the generic buy group.

**Both meet C (no one-statement group on homestead) and every other
criterion except D(b), which is unchanged: 2 / 12 / 13 on 27 both-valid
rules** (the 7 frozen games' groups do not change). Homestead's D not
run. Runs: `runs/v22r4i_*_dev.json`, `runs/v22r4iii_*_dev.json`.

## (i) majority for every helper

<!-- d_b:begin -->
| procedure | game | covered rules | both-valid rules | neither matches | V2.2 valid / groups | V2.1 valid / groups | D(b) V2.2 vs V2.1 |
|---|---|---|---|---|---|---|---|
| ownership | tictactoe | 4 | 0 | 0 | 0/5 | 1/6 | nothing to compare |
| ownership | nim | 3 | 0 | 0 | 1/6 | 0/7 | nothing to compare |
| ownership | corridor | 6 | 6 | 3 | 3/9 | 5/9 | 0 / 4 / 2 |
| ownership | breakthrough5 | 5 | 5 | 4 | 3/8 | 3/9 | 0 / 4 / 1 |
| ownership | othello4 | 6 | 6 | 0 | 3/9 | 3/9 | 0 / 4 / 2 |
| ownership | dropthree | 5 | 5 | 5 | 1/7 | 1/6 | 0 / 5 / 0 |
| ownership | montyhall | 5 | 5 | 0 | 2/10 | 2/9 | 0 / 5 / 0 |
| ownership | **total** | 34 | 27 | 12 | 13/54 (24%) | 15/55 (27%) | **0 / 22 / 5** |
| delete_group | tictactoe | 4 | 0 | 0 | 0/5 | 2/6 | nothing to compare |
| delete_group | nim | 3 | 0 | 0 | 0/6 | 0/7 | nothing to compare |
| delete_group | corridor | 6 | 6 | 0 | 5/9 | 6/9 | 0 / 4 / 2 |
| delete_group | breakthrough5 | 5 | 0 | 0 | 0/8 | 2/9 | nothing to compare |
| delete_group | othello4 | 6 | 6 | 3 | 1/9 | 2/9 | 0 / 3 / 3 |
| delete_group | dropthree | 5 | 5 | 0 | 1/7 | 2/6 | 0 / 2 / 3 |
| delete_group | montyhall | 5 | 5 | 0 | 2/10 | 2/9 | 0 / 5 / 0 |
| delete_group | **total** | 34 | 22 | 3 | 9/54 (17%) | 16/55 (29%) | **0 / 14 / 8** |

Control for "neither matches": V0 (random_matched, seed 0), one draw.
<!-- d_b:end -->

<!-- criteria_all:begin -->
| criterion | V2.2 | bar | holds |
|---|---|---|---|
| D(b) displayed-group removals, Metric 1, ownership, both-valid rules only: V2.2 against V2.1 (wins / ties / losses; 27 both-valid rules of 7 dev games; 12 neither matches) | 0 / 22 / 5 | losses <= wins | **no** |
| R1' consistency, 7 frozen mean (at least V1) | 0.9618 | 0.9564 | yes |
| P1 purity, homestead (at most 5.0) | 4.0066 | 5.0000 | yes |
| P2 purity, 7 frozen mean (no higher than V2.1) | 1.3985 | 1.4323 | yes |
| B BCubed, 7 frozen mean (no lower than V2.1) | 0.6971 | 0.6803 | yes |
| B BCubed, homestead (no lower than V2.1) | 0.6073 | 0.4097 | yes |
| M pool-only candidates and contexts equal V2.0 (games) | 8 | 8 | yes |
| C exactly one group each, no fusing, I4 (games) | 8 | 8 | yes |
| C one-statement groups, 7 frozen (no more than V2.1) | 1 | 1 | yes |
| C one-statement groups, large (no more than V2.1) | 0 | 0 | yes |
| A pattern A, 8 dev games (fewer than without C13) | 1 | 5 | yes |
| B pattern B, 8 dev games (no more than V2.1) | 16 | 25 | yes |
<!-- criteria_all:end -->

<!-- games_all:begin -->
| game | statements | purity V2.1 -> V2.2 | largest group | groups | one-statement groups | BCubed V2.1 -> V2.2 | consistency V2.2 | pattern A V2.1 / without C13 / V2.2 | pattern B V2.1 / V2.2 | C13 moves | ties | displayed candidates |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| breakthrough5 | 75 | 2.173 -> 1.880 | 21 -> 21 | 10 -> 9 | 0 -> 0 | 0.741 -> 0.822 | 0.9657 | 3 / 3 / 0 | 2 / 0 | 4 | 0 | 8 |
| corridor | 44 | 1.318 -> 1.477 | 8 -> 8 | 10 -> 10 | 0 -> 0 | 0.663 -> 0.606 | 0.9766 | 0 / 0 / 0 | 0 / 1 | 1 | 0 | 9 |
| dropthree | 45 | 1.778 -> 1.600 | 13 -> 13 | 7 -> 8 | 0 -> 0 | 0.663 -> 0.704 | 0.9955 | 0 / 0 / 0 | 0 / 2 | 5 | 0 | 7 |
| homestead | 303 | 14.066 -> 4.007 | 91 -> 27 | 27 -> 45 | 0 -> 0 | 0.410 -> 0.607 | not run | 3 / 2 / 1 | 23 / 12 | 35 | 4 | 44 |
| montyhall | 30 | 1.172 -> 0.966 | 6 -> 4 | 10 -> 11 | 1 -> 1 | 0.731 -> 0.775 | 0.9957 | 0 / 0 / 0 | 0 / 0 | 0 | 0 | 10 |
| nim | 22 | 0.682 -> 1.000 | 5 -> 6 | 8 -> 7 | 0 -> 0 | 0.720 -> 0.650 | 0.9118 | 0 / 0 / 0 | 0 / 0 | 2 | 5 | 6 |
| othello4 | 75 | 1.360 -> 1.267 | 16 -> 17 | 10 -> 10 | 0 -> 0 | 0.590 -> 0.620 | 0.9157 | 0 / 0 / 0 | 0 / 1 | 13 | 0 | 9 |
| tictactoe | 35 | 1.543 -> 1.600 | 11 -> 13 | 7 -> 6 | 0 -> 0 | 0.654 -> 0.702 | 0.9718 | 0 / 0 / 0 | 0 / 0 | 2 | 0 | 5 |
<!-- games_all:end -->

Time per step (warm reference cache; runs in parallel):

```
display_nim 0 2s
display_montyhall 0 3s
display_corridor 0 3s
display_tictactoe 0 4s
display_dropthree 0 5s
display_othello4 0 7s
display_breakthrough5 0 8s
snapshot 0 19s
exp4 0 286s
```

# Development iteration 4 (iii): majority only for fragments left alone

<!-- d_b:begin -->
| procedure | game | covered rules | both-valid rules | neither matches | V2.2 valid / groups | V2.1 valid / groups | D(b) V2.2 vs V2.1 |
|---|---|---|---|---|---|---|---|
| ownership | tictactoe | 4 | 0 | 0 | 0/5 | 1/6 | nothing to compare |
| ownership | nim | 3 | 0 | 0 | 1/6 | 0/7 | nothing to compare |
| ownership | corridor | 6 | 6 | 3 | 3/9 | 5/9 | 0 / 4 / 2 |
| ownership | breakthrough5 | 5 | 5 | 4 | 3/8 | 3/9 | 0 / 4 / 1 |
| ownership | othello4 | 6 | 6 | 0 | 3/9 | 3/9 | 0 / 4 / 2 |
| ownership | dropthree | 5 | 5 | 5 | 1/7 | 1/6 | 0 / 5 / 0 |
| ownership | montyhall | 5 | 5 | 0 | 2/10 | 2/9 | 0 / 5 / 0 |
| ownership | **total** | 34 | 27 | 12 | 13/54 (24%) | 15/55 (27%) | **0 / 22 / 5** |
| delete_group | tictactoe | 4 | 0 | 0 | 0/5 | 2/6 | nothing to compare |
| delete_group | nim | 3 | 0 | 0 | 0/6 | 0/7 | nothing to compare |
| delete_group | corridor | 6 | 6 | 0 | 5/9 | 6/9 | 0 / 4 / 2 |
| delete_group | breakthrough5 | 5 | 0 | 0 | 0/8 | 2/9 | nothing to compare |
| delete_group | othello4 | 6 | 6 | 3 | 1/9 | 2/9 | 0 / 3 / 3 |
| delete_group | dropthree | 5 | 5 | 0 | 1/7 | 2/6 | 0 / 2 / 3 |
| delete_group | montyhall | 5 | 5 | 0 | 2/10 | 2/9 | 0 / 5 / 0 |
| delete_group | **total** | 34 | 22 | 3 | 9/54 (17%) | 16/55 (29%) | **0 / 14 / 8** |

Control for "neither matches": V0 (random_matched, seed 0), one draw.
<!-- d_b:end -->

<!-- criteria_all:begin -->
| criterion | V2.2 | bar | holds |
|---|---|---|---|
| D(b) displayed-group removals, Metric 1, ownership, both-valid rules only: V2.2 against V2.1 (wins / ties / losses; 27 both-valid rules of 7 dev games; 12 neither matches) | 0 / 22 / 5 | losses <= wins | **no** |
| R1' consistency, 7 frozen mean (at least V1) | 0.9618 | 0.9564 | yes |
| P1 purity, homestead (at most 5.0) | 3.9901 | 5.0000 | yes |
| P2 purity, 7 frozen mean (no higher than V2.1) | 1.3985 | 1.4323 | yes |
| B BCubed, 7 frozen mean (no lower than V2.1) | 0.6971 | 0.6803 | yes |
| B BCubed, homestead (no lower than V2.1) | 0.6047 | 0.4097 | yes |
| M pool-only candidates and contexts equal V2.0 (games) | 8 | 8 | yes |
| C exactly one group each, no fusing, I4 (games) | 8 | 8 | yes |
| C one-statement groups, 7 frozen (no more than V2.1) | 1 | 1 | yes |
| C one-statement groups, large (no more than V2.1) | 0 | 0 | yes |
| A pattern A, 8 dev games (fewer than without C13) | 2 | 5 | yes |
| B pattern B, 8 dev games (no more than V2.1) | 16 | 25 | yes |
<!-- criteria_all:end -->

<!-- games_all:begin -->
| game | statements | purity V2.1 -> V2.2 | largest group | groups | one-statement groups | BCubed V2.1 -> V2.2 | consistency V2.2 | pattern A V2.1 / without C13 / V2.2 | pattern B V2.1 / V2.2 | C13 moves | ties | displayed candidates |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| breakthrough5 | 75 | 2.173 -> 1.880 | 21 -> 21 | 10 -> 9 | 0 -> 0 | 0.741 -> 0.822 | 0.9657 | 3 / 3 / 0 | 2 / 0 | 4 | 0 | 8 |
| corridor | 44 | 1.318 -> 1.477 | 8 -> 8 | 10 -> 10 | 0 -> 0 | 0.663 -> 0.606 | 0.9766 | 0 / 0 / 0 | 0 / 1 | 1 | 0 | 9 |
| dropthree | 45 | 1.778 -> 1.600 | 13 -> 13 | 7 -> 8 | 0 -> 0 | 0.663 -> 0.704 | 0.9955 | 0 / 0 / 0 | 0 / 2 | 5 | 0 | 7 |
| homestead | 303 | 14.066 -> 3.990 | 91 -> 26 | 27 -> 45 | 0 -> 0 | 0.410 -> 0.605 | not run | 3 / 2 / 2 | 23 / 12 | 31 | 3 | 44 |
| montyhall | 30 | 1.172 -> 0.966 | 6 -> 4 | 10 -> 11 | 1 -> 1 | 0.731 -> 0.775 | 0.9957 | 0 / 0 / 0 | 0 / 0 | 0 | 0 | 10 |
| nim | 22 | 0.682 -> 1.000 | 5 -> 6 | 8 -> 7 | 0 -> 0 | 0.720 -> 0.650 | 0.9118 | 0 / 0 / 0 | 0 / 0 | 2 | 5 | 6 |
| othello4 | 75 | 1.360 -> 1.267 | 16 -> 17 | 10 -> 10 | 0 -> 0 | 0.590 -> 0.620 | 0.9157 | 0 / 0 / 0 | 0 / 1 | 13 | 0 | 9 |
| tictactoe | 35 | 1.543 -> 1.600 | 11 -> 13 | 7 -> 6 | 0 -> 0 | 0.654 -> 0.702 | 0.9718 | 0 / 0 / 0 | 0 / 0 | 2 | 0 | 5 |
<!-- games_all:end -->

Time per step:

```
display_nim 0 2s
display_montyhall 0 2s
display_corridor 0 3s
display_tictactoe 0 4s
display_dropthree 0 4s
display_othello4 0 6s
display_breakthrough5 0 8s
snapshot 0 19s
exp4 0 286s
```


---

# Development round 5 (amendment 6): families, whole definitions, exclusions

Method `lgref_v22_r5` (V2.2, that is round 3 + (iii), plus amendment 6's
three changes). Runs: `runs/v22r5_*_dev.json` (consistency and removals
on the 7 frozen games; snapshot on 8). **Not met: D(b), P1 (homestead
purity 6.27 > 5.0), and C on homestead (a one-statement group, `heats`;
and the no-fusing invariant I3/I4 fails on 2 games, because change 2
moves whole definitions out of the keyed level's groups, which I3 as
declared in amendment 1 does not allow).** R1′ rises to 0.9672.

<!-- d_b:begin -->
| procedure | game | covered rules | both-valid rules | neither matches | V2.2 valid / groups | V2.1 valid / groups | D(b) V2.2 vs V2.1 |
|---|---|---|---|---|---|---|---|
| ownership | tictactoe | 4 | 0 | 0 | 0/5 | 1/6 | nothing to compare |
| ownership | nim | 3 | 0 | 0 | 1/6 | 0/7 | nothing to compare |
| ownership | corridor | 6 | 6 | 3 | 4/10 | 5/9 | 0 / 4 / 2 |
| ownership | breakthrough5 | 5 | 5 | 4 | 4/9 | 3/9 | 0 / 5 / 0 |
| ownership | othello4 | 6 | 6 | 0 | 3/9 | 3/9 | 0 / 4 / 2 |
| ownership | dropthree | 5 | 5 | 5 | 1/7 | 1/6 | 0 / 5 / 0 |
| ownership | montyhall | 5 | 5 | 0 | 2/10 | 2/9 | 0 / 5 / 0 |
| ownership | **total** | 34 | 27 | 12 | 15/56 (27%) | 15/55 (27%) | **0 / 23 / 4** |
| delete_group | tictactoe | 4 | 0 | 0 | 0/5 | 2/6 | nothing to compare |
| delete_group | nim | 3 | 0 | 0 | 1/6 | 0/7 | nothing to compare |
| delete_group | corridor | 6 | 6 | 0 | 6/10 | 6/9 | 0 / 5 / 1 |
| delete_group | breakthrough5 | 5 | 5 | 4 | 1/9 | 2/9 | 0 / 5 / 0 |
| delete_group | othello4 | 6 | 6 | 3 | 1/9 | 2/9 | 0 / 3 / 3 |
| delete_group | dropthree | 5 | 5 | 0 | 1/7 | 2/6 | 0 / 2 / 3 |
| delete_group | montyhall | 5 | 5 | 0 | 2/10 | 2/9 | 0 / 5 / 0 |
| delete_group | **total** | 34 | 27 | 7 | 12/56 (21%) | 16/55 (29%) | **0 / 20 / 7** |

Control for "neither matches": V0 (random_matched, seed 0), one draw.
<!-- d_b:end -->

<!-- criteria_all:begin -->
| criterion | V2.2 | bar | holds |
|---|---|---|---|
| D(b) displayed-group removals, Metric 1, ownership, both-valid rules only: V2.2 against V2.1 (wins / ties / losses; 27 both-valid rules of 7 dev games; 12 neither matches) | 0 / 23 / 4 | losses <= wins | **no** |
| R1' consistency, 7 frozen mean (at least V1) | 0.9672 | 0.9564 | yes |
| P1 purity, homestead (at most 5.0) | 6.2715 | 5.0000 | **no** |
| P2 purity, 7 frozen mean (no higher than V2.1) | 1.3636 | 1.4323 | yes |
| B BCubed, 7 frozen mean (no lower than V2.1) | 0.6964 | 0.6803 | yes |
| B BCubed, homestead (no lower than V2.1) | 0.4692 | 0.4097 | yes |
| M pool-only candidates and contexts equal V2.0 (games) | 8 | 8 | yes |
| C exactly one group each, no fusing, I4 (games) | 6 | 8 | **no** |
| C one-statement groups, 7 frozen (no more than V2.1) | 1 | 1 | yes |
| C one-statement groups, large (no more than V2.1) | 1 | 0 | **no** |
| A pattern A, 8 dev games (fewer than without C13) | 2 | 4 | yes |
| B pattern B, 8 dev games (no more than V2.1) | 16 | 25 | yes |
<!-- criteria_all:end -->

<!-- games_all:begin -->
| game | statements | purity V2.1 -> V2.2 | largest group | groups | one-statement groups | BCubed V2.1 -> V2.2 | consistency V2.2 | pattern A V2.1 / without C13 / V2.2 | pattern B V2.1 / V2.2 | C13 moves | ties | displayed candidates |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| breakthrough5 | 75 | 2.173 -> 1.880 | 21 -> 21 | 10 -> 10 | 0 -> 0 | 0.741 -> 0.781 | 0.9651 | 3 / 3 / 0 | 2 / 0 | 4 | 0 | 9 |
| corridor | 44 | 1.318 -> 1.273 | 8 -> 8 | 10 -> 11 | 0 -> 0 | 0.663 -> 0.643 | 0.9763 | 0 / 0 / 0 | 0 / 1 | 1 | 1 | 10 |
| dropthree | 45 | 1.778 -> 1.600 | 13 -> 13 | 7 -> 8 | 0 -> 0 | 0.663 -> 0.704 | 0.9955 | 0 / 0 / 0 | 0 / 2 | 5 | 0 | 7 |
| homestead | 303 | 14.066 -> 6.272 | 91 -> 31 | 27 -> 48 | 0 -> 1 | 0.410 -> 0.469 | not run | 3 / 1 / 2 | 23 / 12 | 29 | 5 | 47 |
| montyhall | 30 | 1.172 -> 0.966 | 6 -> 4 | 10 -> 11 | 1 -> 1 | 0.731 -> 0.775 | 0.9957 | 0 / 0 / 0 | 0 / 0 | 0 | 0 | 10 |
| nim | 22 | 0.682 -> 1.000 | 5 -> 8 | 8 -> 7 | 0 -> 0 | 0.720 -> 0.650 | 0.9493 | 0 / 0 / 0 | 0 / 0 | 2 | 5 | 6 |
| othello4 | 75 | 1.360 -> 1.227 | 16 -> 18 | 10 -> 10 | 0 -> 0 | 0.590 -> 0.620 | 0.9166 | 0 / 0 / 0 | 0 / 1 | 13 | 0 | 9 |
| tictactoe | 35 | 1.543 -> 1.600 | 11 -> 13 | 7 -> 6 | 0 -> 0 | 0.654 -> 0.702 | 0.9718 | 0 / 0 / 0 | 0 / 0 | 2 | 0 | 5 |
<!-- games_all:end -->

Measured times (the 7 games' removal checks in parallel, warm cache):

```
display_nim 0 2s
display_montyhall 0 2s
display_dropthree 0 3s
display_corridor 0 6s
display_othello4 0 15s
snapshot 0 18s
display_breakthrough5 0 22s
display_tictactoe 0 22s
exp4 0 258s
```


---

# Development round 5b (amendment 7): definitions whole only for plain helpers

Method `lgref_v22_r5b`; **the user adopted round 5b as V2.2's design**
(amendment 8), and decided that for plain helper definitions "one
definition stays whole" wins over the no-fusing safeguard (the snapshot
leaves those statements out of I3/I4). Everything holds on the dev games
except D(b) on the 7 frozen games, whose verdict is over all 8 games
(homestead's removal check is run for round 6). Royal Chess, inspected
by the user (coordinator's run): 86.9% alignment, 49 of 75 one-category
groups, largest 41, no one-statement group.

<!-- d_b:begin -->
| procedure | game | covered rules | both-valid rules | neither matches | V2.2 valid / groups | V2.1 valid / groups | D(b) V2.2 vs V2.1 |
|---|---|---|---|---|---|---|---|
| ownership | tictactoe | 4 | 0 | 0 | 0/5 | 1/6 | nothing to compare |
| ownership | nim | 3 | 0 | 0 | 1/6 | 0/7 | nothing to compare |
| ownership | corridor | 6 | 6 | 3 | 4/10 | 5/9 | 0 / 4 / 2 |
| ownership | breakthrough5 | 5 | 5 | 4 | 4/9 | 3/9 | 0 / 5 / 0 |
| ownership | othello4 | 6 | 6 | 0 | 3/9 | 3/9 | 0 / 4 / 2 |
| ownership | dropthree | 5 | 5 | 5 | 1/7 | 1/6 | 0 / 5 / 0 |
| ownership | montyhall | 5 | 5 | 0 | 2/10 | 2/9 | 0 / 5 / 0 |
| ownership | **total** | 34 | 27 | 12 | 15/56 (27%) | 15/55 (27%) | **0 / 23 / 4** |
| delete_group | tictactoe | 4 | 0 | 0 | 0/5 | 2/6 | nothing to compare |
| delete_group | nim | 3 | 0 | 0 | 1/6 | 0/7 | nothing to compare |
| delete_group | corridor | 6 | 6 | 0 | 6/10 | 6/9 | 0 / 5 / 1 |
| delete_group | breakthrough5 | 5 | 5 | 4 | 1/9 | 2/9 | 0 / 5 / 0 |
| delete_group | othello4 | 6 | 6 | 3 | 1/9 | 2/9 | 0 / 3 / 3 |
| delete_group | dropthree | 5 | 5 | 0 | 1/7 | 2/6 | 0 / 2 / 3 |
| delete_group | montyhall | 5 | 5 | 0 | 2/10 | 2/9 | 0 / 5 / 0 |
| delete_group | **total** | 34 | 27 | 7 | 12/56 (21%) | 16/55 (29%) | **0 / 20 / 7** |

Control for "neither matches": V0 (random_matched, seed 0), one draw.
<!-- d_b:end -->

<!-- criteria_all:begin -->
| criterion | V2.2 | bar | holds |
|---|---|---|---|
| D(b) displayed-group removals, Metric 1, ownership, both-valid rules only: V2.2 against V2.1 (wins / ties / losses; 27 both-valid rules of 7 dev games; 12 neither matches) | 0 / 23 / 4 | losses <= wins | **no** |
| R1' consistency, 7 frozen mean (at least V1) | 0.9672 | 0.9564 | yes |
| P1 purity, homestead (at most 5.0) | 4.4092 | 5.0000 | yes |
| P2 purity, 7 frozen mean (no higher than V2.1) | 1.3636 | 1.4323 | yes |
| B BCubed, 7 frozen mean (no lower than V2.1) | 0.6964 | 0.6803 | yes |
| B BCubed, homestead (no lower than V2.1) | 0.4919 | 0.4097 | yes |
| M pool-only candidates and contexts equal V2.0 (games) | 8 | 8 | yes |
| C exactly one group each, no fusing, I4 (games) | 8 | 8 | yes |
| C one-statement groups, 7 frozen (no more than V2.1) | 1 | 1 | yes |
| C one-statement groups, large (no more than V2.1) | 0 | 0 | yes |
| A pattern A, 8 dev games (fewer than without C13) | 2 | 4 | yes |
| B pattern B, 8 dev games (no more than V2.1) | 20 | 25 | yes |
<!-- criteria_all:end -->

<!-- games_all:begin -->
| game | statements | purity V2.1 -> V2.2 | largest group | groups | one-statement groups | BCubed V2.1 -> V2.2 | consistency V2.2 | pattern A V2.1 / without C13 / V2.2 | pattern B V2.1 / V2.2 | C13 moves | ties | displayed candidates |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| breakthrough5 | 75 | 2.173 -> 1.880 | 21 -> 21 | 10 -> 10 | 0 -> 0 | 0.741 -> 0.781 | 0.9651 | 3 / 3 / 0 | 2 / 0 | 4 | 0 | 9 |
| corridor | 44 | 1.318 -> 1.273 | 8 -> 8 | 10 -> 11 | 0 -> 0 | 0.663 -> 0.643 | 0.9763 | 0 / 0 / 0 | 0 / 1 | 1 | 1 | 10 |
| dropthree | 45 | 1.778 -> 1.600 | 13 -> 13 | 7 -> 8 | 0 -> 0 | 0.663 -> 0.704 | 0.9955 | 0 / 0 / 0 | 0 / 2 | 5 | 0 | 7 |
| homestead | 303 | 14.066 -> 4.409 | 91 -> 26 | 27 -> 51 | 0 -> 0 | 0.410 -> 0.492 | not run | 3 / 1 / 2 | 23 / 16 | 29 | 5 | 50 |
| montyhall | 30 | 1.172 -> 0.966 | 6 -> 4 | 10 -> 11 | 1 -> 1 | 0.731 -> 0.775 | 0.9957 | 0 / 0 / 0 | 0 / 0 | 0 | 0 | 10 |
| nim | 22 | 0.682 -> 1.000 | 5 -> 8 | 8 -> 7 | 0 -> 0 | 0.720 -> 0.650 | 0.9493 | 0 / 0 / 0 | 0 / 0 | 2 | 5 | 6 |
| othello4 | 75 | 1.360 -> 1.227 | 16 -> 18 | 10 -> 10 | 0 -> 0 | 0.590 -> 0.620 | 0.9166 | 0 / 0 / 0 | 0 / 1 | 13 | 0 | 9 |
| tictactoe | 35 | 1.543 -> 1.600 | 11 -> 13 | 7 -> 6 | 0 -> 0 | 0.654 -> 0.702 | 0.9718 | 0 / 0 / 0 | 0 / 0 | 2 | 0 | 5 |
<!-- games_all:end -->

Measured times:

```
snapshot 0 12s (direct)
display_tictactoe 0 1s (direct)
display_nim 0 0s (direct)
display_corridor 0 1s (direct)
display_breakthrough5 0 4s (direct)
display_othello4 0 2s (direct)
display_dropthree 0 2s (direct)
display_montyhall 0 1s (direct)
exp4 0 7728s
```


---

# Development round 6 (amendment 9): per-subject helpers split, helpers with their main user

Method `lgref_v22_r6`, motivated by the user's inspection of Royal
Chess under round 5b (disclosed). On the 7 frozen games nothing changes
at seed 0; on homestead 9 groups change (purity 4.41 to 3.86, pattern B
16 to 10). Royal Chess (the user's inspection page, my run, 13.8 s):
**88.1% alignment, 50 of 75 one-category groups, largest 41, no
one-statement group** (round 5b: 86.9%, 49 of 75, 41, none). Everything
holds on the dev games. **Homestead's removal check finished (14,270 s,
220 removals, `runs/v22r6_display_homestead_dev.json`), and over all 8
dev games the removal check holds:** ownership, V2.2 against V2.1,
43 / 19 / 10 on 72 both-valid rules; with "neither matches" 40 / 28 / 4
(14 neither); deletion 39 / 23 / 10, with "neither matches" 39 / 26 / 7.
Homestead alone: 41 / 3 / 1 (with "neither matches" 40 / 5 / 0), valid
removals 36 of 56 for V2.2 against 17 of 26 for V2.1. On the 7 small
games alone it is still 2 / 16 / 9 (0 / 23 / 4 with "neither matches");
the declared verdict is the 8-game one. **Every declared development
criterion holds for round 6.** Nothing is frozen: the user's approval is
pending.

<!-- d_b:begin -->
| procedure | game | covered rules | both-valid rules | neither matches | V2.2 valid / groups | V2.1 valid / groups | D(b) V2.2 vs V2.1 |
|---|---|---|---|---|---|---|---|
| ownership | tictactoe | 4 | 0 | 0 | 0/5 | 1/6 | nothing to compare |
| ownership | nim | 3 | 0 | 0 | 1/6 | 0/7 | nothing to compare |
| ownership | corridor | 6 | 6 | 3 | 4/10 | 5/9 | 0 / 4 / 2 |
| ownership | breakthrough5 | 5 | 5 | 4 | 4/9 | 3/9 | 0 / 5 / 0 |
| ownership | othello4 | 6 | 6 | 0 | 3/9 | 3/9 | 0 / 4 / 2 |
| ownership | dropthree | 5 | 5 | 5 | 1/7 | 1/6 | 0 / 5 / 0 |
| ownership | montyhall | 5 | 5 | 0 | 2/10 | 2/9 | 0 / 5 / 0 |
| ownership | homestead | 45 | 45 | 2 | 36/56 | 17/26 | 40 / 5 / 0 |
| ownership | **total** | 79 | 72 | 14 | 51/112 (46%) | 32/81 (40%) | **40 / 28 / 4** |
| delete_group | tictactoe | 4 | 0 | 0 | 0/5 | 2/6 | nothing to compare |
| delete_group | nim | 3 | 0 | 0 | 1/6 | 0/7 | nothing to compare |
| delete_group | corridor | 6 | 6 | 0 | 6/10 | 6/9 | 0 / 5 / 1 |
| delete_group | breakthrough5 | 5 | 5 | 4 | 1/9 | 2/9 | 0 / 5 / 0 |
| delete_group | othello4 | 6 | 6 | 3 | 1/9 | 2/9 | 0 / 3 / 3 |
| delete_group | dropthree | 5 | 5 | 0 | 1/7 | 2/6 | 0 / 2 / 3 |
| delete_group | montyhall | 5 | 5 | 0 | 2/10 | 2/9 | 0 / 5 / 0 |
| delete_group | homestead | 45 | 45 | 0 | 42/56 | 18/26 | 39 / 6 / 0 |
| delete_group | **total** | 79 | 72 | 7 | 54/112 (48%) | 34/81 (42%) | **39 / 26 / 7** |

Control for "neither matches": V0 (random_matched, seed 0), one draw.
<!-- d_b:end -->

<!-- criteria_all:begin -->
| criterion | V2.2 | bar | holds |
|---|---|---|---|
| D(b) displayed-group removals, Metric 1, ownership, both-valid rules only: V2.2 against V2.1 (wins / ties / losses; 72 both-valid rules of 8 dev games; 14 neither matches) | 40 / 28 / 4 | losses <= wins | yes |
| R1' consistency, 7 frozen mean (at least V1) | 0.9672 | 0.9564 | yes |
| P1 purity, homestead (at most 5.0) | 3.8581 | 5.0000 | yes |
| P2 purity, 7 frozen mean (no higher than V2.1) | 1.3636 | 1.4323 | yes |
| B BCubed, 7 frozen mean (no lower than V2.1) | 0.6964 | 0.6803 | yes |
| B BCubed, homestead (no lower than V2.1) | 0.4946 | 0.4097 | yes |
| M pool-only candidates and contexts equal V2.0 (games) | 8 | 8 | yes |
| C exactly one group each, no fusing, I4 (games) | 8 | 8 | yes |
| C one-statement groups, 7 frozen (no more than V2.1) | 1 | 1 | yes |
| C one-statement groups, large (no more than V2.1) | 0 | 0 | yes |
| A pattern A, 8 dev games (fewer than without C13) | 2 | 4 | yes |
| B pattern B, 8 dev games (no more than V2.1) | 14 | 25 | yes |
<!-- criteria_all:end -->

<!-- games_all:begin -->
| game | statements | purity V2.1 -> V2.2 | largest group | groups | one-statement groups | BCubed V2.1 -> V2.2 | consistency V2.2 | pattern A V2.1 / without C13 / V2.2 | pattern B V2.1 / V2.2 | C13 moves | ties | displayed candidates |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| breakthrough5 | 75 | 2.173 -> 1.880 | 21 -> 21 | 10 -> 10 | 0 -> 0 | 0.741 -> 0.781 | 0.9651 | 3 / 3 / 0 | 2 / 0 | 4 | 0 | 9 |
| corridor | 44 | 1.318 -> 1.273 | 8 -> 8 | 10 -> 11 | 0 -> 0 | 0.663 -> 0.643 | 0.9763 | 0 / 0 / 0 | 0 / 1 | 1 | 1 | 10 |
| dropthree | 45 | 1.778 -> 1.600 | 13 -> 13 | 7 -> 8 | 0 -> 0 | 0.663 -> 0.704 | 0.9955 | 0 / 0 / 0 | 0 / 2 | 5 | 0 | 7 |
| homestead | 303 | 14.066 -> 3.858 | 91 -> 26 | 27 -> 57 | 0 -> 0 | 0.410 -> 0.495 | not run | 3 / 1 / 2 | 23 / 10 | 29 | 5 | 56 |
| montyhall | 30 | 1.172 -> 0.966 | 6 -> 4 | 10 -> 11 | 1 -> 1 | 0.731 -> 0.775 | 0.9957 | 0 / 0 / 0 | 0 / 0 | 0 | 0 | 10 |
| nim | 22 | 0.682 -> 1.000 | 5 -> 8 | 8 -> 7 | 0 -> 0 | 0.720 -> 0.650 | 0.9493 | 0 / 0 / 0 | 0 / 0 | 2 | 5 | 6 |
| othello4 | 75 | 1.360 -> 1.227 | 16 -> 18 | 10 -> 10 | 0 -> 0 | 0.590 -> 0.620 | 0.9166 | 0 / 0 / 0 | 0 / 1 | 13 | 0 | 9 |
| tictactoe | 35 | 1.543 -> 1.600 | 11 -> 13 | 7 -> 6 | 0 -> 0 | 0.654 -> 0.702 | 0.9718 | 0 / 0 / 0 | 0 / 0 | 2 | 0 | 5 |
<!-- games_all:end -->

Measured times:

```
display_tictactoe 0 1s
display_nim 0 0s
display_corridor 0 1s
display_breakthrough5 0 3s
display_othello4 0 2s
display_dropthree 0 1s
display_montyhall 0 1s
snapshot 0 9s
exp4 0 188s
```


---

# Development round 7 (amendment 10): dropped

Method `lgref_v22_r7` (round 6 plus amendment 10: a plain helper
definition sitting with none of its users moves to the group with
strictly the most distinct keyed users, unless that leaves a statement
alone). Checked cheaply first (seed 0); it fails the declared gates, so
it is **dropped and round 6 stays the freeze candidate**:

- Royal Chess (inspection page, 14.2 s): alignment 88.1%, unchanged;
  one-category groups 49 of 74 (round 6: 50 of 75); largest 41; none
  alone. `king_step` does not move: its users are the king's, the
  queen's and the boulder's moves, one each in three groups, so no group
  is a clear majority.
- Dev games: corridor's purity worsens 1.27 to 1.59 (1 group changes);
  homestead's purity worsens 3.86 to 4.31 with 6 one-statement groups
  (12 groups change); the other six games do not change.
Homestead's removal check was therefore not run.

---

# The test-set run of frozen V2.2 (2026-12-07)

Run **once**, after the freeze (`lgref-v22-freeze.md`), at the frozen
commit e5edb3b (every run records its commit), one step at a time under the
memory guard. Runs: `runs/v22_rule_level_test.json` (snapshot),
`runs/v22_display_test.json` (displayed-group removals),
`runs/v22_exp4_test.json` (consistency, 5 seeds, 1,354 s),
`runs/v22_exp2_test.json` (BCubed, 30 draws, 606 s).

**The displayed-group removals cover all 15 test games.**
- foxgeese_mini was held with muddychildren, then run (77 s, at
  3a0b289, whose code equals the frozen commit's: only documents
  differ) once it was found to have been stopped only by the memory
  watchdog.
- Issue #513, found after the first run: for the three GDL-III games
  (muddychildren, cherylsbirthday, russiancards) the measurement code
  read knowledge against the wrong play history, for every version. It
  was fixed by #516. The three games were then rerun for every version
  and the control at 10028fe, with a fresh reference cache (#518, 11
  min in all; V2.2's method code is unchanged since the freeze), and
  their rows replace the earlier ones. Groupings, consistency and BCubed
  do not read behaviour and were unaffected.

## 1. Displayed-group removals (15 test games)

V2.2's removals are this run's; V2.0's and V2.1's rows and the V0
control (`random_matched`, seed 0) for "neither matches" are item 8's
(`runs/disp_test.json.gz`, `runs/disp_ctl_test.json.gz`), measured
with the same code. Where both made the same intervention (same game,
procedure, statements, protected and relaxed counts), all **173 rows
are equal**, and the reference side (changes, state counts) is equal on
every game. Scored by `runs/v22_display_test_score.py` into
`runs/v22_display_test_scored.json`. Wins / ties / losses for V2.2 on
the both-valid rules (D(b)):

| procedure | against | both-valid rules | D(b) | with "neither matches" |
|---|---|---|---|---|
| ownership | V2.1 | 64 | **17 / 27 / 20** | **9 / 46 / 9** (30 neither) |
| ownership | V2.0 | 64 | 4 / 27 / 33 | 4 / 35 / 25 (20 neither) |
| delete group | V2.1 | 70 | 14 / 37 / 19 | 12 / 50 / 8 (23 neither) |
| delete group | V2.0 | 74 | 1 / 29 / 44 | 1 / 33 / 40 (6 neither) |

Valid removals / displayed groups: ownership V2.2 52 / 165, V2.1
56 / 157, V2.0 103 / 313; delete group V2.2 69 / 165, V2.1 73 / 157,
V2.0 197 / 313.

Before #513's fix, on 14 games (muddychildren held), ownership against
V2.1 was 17 / 27 / 17, with "neither matches" 13 / 41 / 7. The three
GDL-III games, ownership against V2.1, before and after:

| game | before | after | "neither matches", before | "neither matches", after |
|---|---|---|---|---|
| cherylsbirthday | 5 / 0 / 0 | 4 / 0 / 1 | 5 / 0 / 0 | 0 / 5 / 0 |
| russiancards | 0 / 3 / 0 | 1 / 2 / 0 | 0 / 3 / 0 | 1 / 2 / 0 |
| muddychildren | held | 0 / 1 / 2 | held | 0 / 1 / 2 |

So on the test games, under ownership (the declared procedure), V2.2
loses to V2.1 slightly without the control (17 wins, 20 losses) and
ties it with "neither matches" (9 and 9). Under whole-group deletion it
loses to V2.1 without the control (14 / 19) and beats it with it
(12 / 8). Against V2.0, whose many smaller groups give more and closer
valid removals, V2.2 loses on both procedures.

## 2. The objective claim

- **(a) Pool-only candidates and contexts equal V2.0's on 15 of 15 test
  games: holds.**
- **(b) Mean rule-level consistency 0.9608, at least V1's 0.9401:
  holds.** V2.1 0.9478, V2.0 0.9755; V2.2's null 0.6151. V2.2 is below
  V2.1 on 4 games (muddychildren, cherylsbirthday, checkers_4x4,
  chomp_3x3).

## 3. Purity, BCubed, the groups (15 games)

- Purity (subjective; lower is better): mean 1.569 against V2.1's
  1.835, lower on 11 of 15 games.
- BCubed (Metric 12, 30 draws): mean 0.629 against V2.1's 0.576; higher
  on 11 of 15. V0 re-drawn to V2.2's shapes 0.343 (to V2.1's, 0.341).
- Largest group 49 for both (russiancards); one-statement groups 12 for
  both; pattern A 1 (V2.1 9), pattern B 13 (V2.1 29).
- Exactly one group per statement on 15 of 15. **The no-fusing
  safeguard (I4) does not hold on 2 test games, kuhnpoker and
  leducholdem** (I1 and I3 hold on all 15). Reported as measured; it
  changes nothing (frozen).


## Note (2026-12-19, #615): margins quoted here are D(b) margins

Since 2026-12-19 the removal check's main measure is "touching" (protocol.md, Departures).
Every removal-check number in this document is D(b) and stays as written. Under D(b), many
rules are decided by removals that touch none of the rule, by whichever version owns the least
harmful group (#613). So a D(b) margin can overstate how well a grouping matches the rules. The
V2.3 final run's tables under touching are in `final-run-results.md`, section 0.
