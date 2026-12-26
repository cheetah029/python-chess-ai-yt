# The two removal choices nothing had varied (#648, 2026-12-25)

They decide what a removal deletes, not any group, and they act on every version alike.
- `split_guard_one_unit`: a restriction is lifted only if exactly one other group or statement tests it.
- `split_test_site`: which conditions count as a pure test that can be lifted.

Tool: `tools/plan/v23audit/split_variants.py`. V2.3's groups at 6a4ee6d (10 of the 17 games: made at 0d94a12, whose groups are
the same there), seed 0, no cap on any game. **17 of the 18 development games**: in othello4 one removal played for hours and
had not finished.

Removals that work, and wins / ties / losses of V2.3 in rules:

| definition | V2.3 works | V2.2 works | against V2.2 | against V2.1 | against random groups |
|---|---|---|---|---|---|
| **as declared** | 73 of 198 | 82 of 212 | 8 / 137 / 2 | 42 / 100 / 5 | 66 / 65 / 16 |
| one or two others test it (units_2) | 77 of 198 | 87 of 212 | 8 / 137 / 2 | 41 / 102 / 4 | 65 / 65 / 17 |
| any number test it (units_any) | 78 of 198 | 87 of 212 | 7 / 137 / 3 | 39 / 103 / 5 | 62 / 68 / 17 |
| only a negated condition is a test (only_not) | 68 of 198 | 77 of 212 | 8 / 137 / 2 | 43 / 101 / 3 | 66 / 66 / 15 |
| every condition that calls a relation is a test (any_call) | 86 of 198 | 95 of 212 | 8 / 137 / 2 | 43 / 96 / 8 | 65 / 65 / 17 |

Single verdicts that move, over the three comparisons: units_2 8, units_any 14, only_not 7, any_call 11 (`score.json`,
`rules_that_change`), in both directions. V2.3 stays ahead in every comparison under every definition; the narrowest is
7 to 3 against V2.2 under units_any. The declared definition stays: any_call makes more removals work, but for every
version alike, and changing the measure after seeing the scores would be a choice made on its results.
