# LGREF V2.2: the frozen method

**Status (2026-12-07).** **Frozen** at the user's explicit approval
("freeze round 6 as V2.2", in chat on 2026-12-07, relayed by the
coordinator). It has **not yet run on the test set**. The test-set run
comes next and happens once, as declared in `lgref-v22-declaration.md`
under "What decides V2.2 on the test set". The user decides whether
V2.2 represents V2 in Paper A.

**The frozen commit is the one that adds this document.** The
test-set runs record the SHA they ran at. After this point nothing
below changes for V2.2. A change after the test run would be V2.3, run
on both sets and reported beside V2.0, V2.1 and V2.2.

An earlier freeze (521bc85, 2026-12-05) was withdrawn before any
test-set run. It is kept as a draft in
`lgref-v22-withdrawn-draft-freeze.md`, and its method is `lgref_v22_f1`.

## What V2.2 is

V2.2 is **development round 6** (amendment 9). It runs as
`methods.lgref_v22`, which gives exactly the same output as
`methods.lgref_v22_r6`. The test `test_frozen_v22_is_round_six` checks
this on all 8 dev games, homestead included. The identification code is
`lgref.identify.v2.identify(..., keyed=True, overlap=False,
consumer=True, tie_keys='structure', secondary=True, majority='alone',
round5=True, pure_only=True, round6=True)`. Its null is
`random_matched_v22`, which re-draws V0 to V2.2's shapes; its reference
is now round 6.

V2.0, with the rule level rebuilt:

| part | V2.2 (round 6) |
|---|---|
| C5, C7 (consensus communities), C8 setup group | V2.0's |
| candidates and ownership contexts (C1-C4), C6 ranking | V2.0's, so the pool-only Metrics 1-10 are V2.0's |
| C12 rule keys | one group per action and subject, read from `legal` and `does`; subjects come from positive literals only (amendment 6); actions of the same rule family form their own group |
| C13 | a derived helper is placed with its callers; amendment 4 (iii) moves only statements the tie keys would leave alone, to their callers' majority action |
| plain-helper definitions | kept whole (amendment 7); a per-subject helper is split by subject; a helper is placed with its main user; stray helpers follow their users (amendment 9) |
| C11′ completion | each fragment joins one group of 2+ at its highest mean C7 weight, without overlap or fusing; ties go by total weight, then group size, then a structural hash that reads no names (amendments 1-3) |
| display | an "also used by" note and fact headings, both display only |
| ablation pool | V2.0's candidates and contexts, plus one candidate per displayed group (pool + groups) |

No setting is open.

## Every round stays runnable

Every development round keeps its own method in
`lgref.bench.methods.V2_METHODS`:

- `lgref_v22_f1` (the withdrawn draft)
- `lgref_v22_i1`, `lgref_v22_i2`, `lgref_v22_r3`
- `lgref_v22_maj_all`, `lgref_v22_maj_alone`
- `lgref_v22_r5`, `lgref_v22_r5b`, `lgref_v22_r6`
- `lgref_v22_r7` (tried and dropped)

The rounds index in `results-v22.md` lists each round's commit, what it
changed and its headline results.

**What the freeze renames.** Until now, the name `lgref_v22` meant
round 3 plus amendment 4 (iii). That method keeps the name
`lgref_v22_maj_alone`.

Development rows saved under the label `lgref_v22` were made by the
round current at the time:

| run files | made by |
|---|---|
| `runs/v22c_*` | iteration 1 |
| `runs/v22i2_*` | iteration 2 |
| `runs/v22i3_*` | round 3 |
| `lgref_v22` rows in the round-4 homestead run | round 3 |

None of those files or recorded results changes. `results-v22.md` reads
them as saved.

## The development check it passed

Every declared criterion holds for round 6 on the 8 development games:
the 7 frozen games plus homestead. The full tables are in
`results-v22.md`, section "Development round 6".

| criterion | round 6 | bar |
|---|---|---|
| D(b) displayed-group removals: wins / ties / losses against V2.1 (ownership, both-valid rules, 8 dev games, "neither matches" against V0 seed 0) | 40 / 28 / 4 | losses no more than wins |
| R1′ consistency, mean over the 7 frozen games | 0.9672 | at least 0.9564 (V1) |
| P1 purity, homestead | 3.86 | at most 5.0 |
| P2 purity, mean over the 7 frozen games | 1.364 | at most 1.432 (V2.1) |
| B BCubed, 7 frozen / homestead | 0.696 / 0.495 | at least V2.1's 0.680 / 0.410 |
| M pool-only candidates and contexts equal V2.0's | 8 of 8 games | all |
| C exactly one group each, no fusing; one-statement groups | 8 of 8; 1 and 0 | no more than V2.1's |
| patterns A / B | 2 / 14 | fewer than without C13 (4) / no more than V2.1 (25) |

## Disclosures

- **Royal Chess was inspected during development.** At the user's
  direction, V2.1 and the V2.2 rounds were run on Royal Chess for the
  user's inspection page. Patterns A and B (amendment 1), and rounds
  5, 5b, 6 and 7, were motivated by what that inspection showed. Every
  fix was derived from rule shapes only, with nothing specific to
  Royal Chess, and each one had to hold on the development games. So
  the final Royal Chess run is **held out from tuning but inspected
  before design**. It is not a Paper A game.
  - Round 6 on Royal Chess: 88.1% alignment with the page's categories,
    50 of 75 groups in one category, largest group 41 statements, no
    one-statement group.
- **Round 7 (amendment 10) was tried and withdrawn.** It moved a helper
  that sits with none of its users to its clear main user. On Royal
  Chess it gave no gain:
  - alignment stayed at 88.1%;
  - one-category groups went from 50 to 49;
  - `king_step` did not move, because its users are tied across three
    groups.

  It made corridor and homestead worse. It stays runnable as
  `lgref_v22_r7`.
- **Some criteria were decided after dev results had been seen:**
  - D's both-valid form (D(b));
  - the "neither matches" tie against V0;
  - the 8-game verdict.

  Each is disclosed in its amendment.
- **No test-set evidence went into the design.** The author has read no
  test-set result for any V2.2 round.

## Rules from here

The test set is run **once** with this V2.2, at the commit recorded in
each run, with V2.1's runners and seeds:

1. **Displayed-group removals** on the 15 test games, against V2.1 and
   V2.0, with and without "neither matches" (V0, seed 0). These come
   first.
2. **Experiment 4:** consistency, 5 seeds, with `random_matched_v22`.
   The objective claim (b) is a mean of at least V1's 0.9401.
3. **Experiment 2:** BCubed, 30 draws for the null.
4. **The snapshot:** groups, purity beside V2.1's, the invariants, and
   the objective claim (a), pool-only candidates equal V2.0's on every
   test game.

**Royal Chess (note of 2026-12-07, after the freeze).** The frozen
`lgref_v22` was run on the current `docs/gdl/integrated.gdl` (last
changed at dbdc238, 597 statements; 14.3 s): its groups equal round 6's
and the inspection page's round-6 groups exactly (88.1% alignment, 50 of
75 one-category groups, largest 41, no one-statement group). **That is
not the definitive Royal Chess run:** the current description lacks the
repetition rule (issue #450, required by the user on 2026-11-28). The
definitive run is made on the corrected description after #450 merges.
The method stays frozen; only the game description changes.

## Known defect (recorded 2026-12-08, not fixed in V2.2)

V2.2 reads `does(P, M)` with a variable move `M` as reading an action named by that variable
(`?m`), and likewise a `legal(P, M)` head with a variable `M` (the literal keyword reading in
`lgref.identify.clauses`, older than V2.2). On the development and test games it touches two
statements, both on test games: kuhnpoker `sees#28` and leducholdem `sees#70`. V2.2 is frozen
and its recorded results stand as they are. V2.3 corrects the reading (amendment 2 (c) of
`lgref-v23-declaration.md`).
