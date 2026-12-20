# V2.3: the alias candidates against frozen V2.2 (#532)

The evidence the user chooses on. Each candidate is V2.3 amendments 1-3
(the value-flow reading, plumbing and copies set aside) plus one way of
reading one-condition aliases, and B (an implied `legal(R, M)` beside
the same `does(R, M)` not read): `lgref-v23-declaration.md`, amendments
4-6. The r7 rows add amendment 7 (the fluent-flow reading of a relation
`next(F)` passes the whole fluent into); the c rows are r7a plus
amendment 8, which keeps two kinds of alias as written: P1, an alias
whose callers (through chains of aliases) are all `terminal` or `goal`
statements; P2, an alias of a rule-defined relation another statement
also calls.

| candidate | aliases read through |
|---|---|
| r4, full A | every one-condition alias |
| r5, full A + safeguard | as r4, except an alias whose read-through leaves a caller alone in its group |
| r4n, narrow A | only aliases whose condition has no constant |
| r6k, keyword-only A | only aliases of `true`, `does` or `legal` |
| r7a-d | as r4, r5, r4n, r6k, with amendment 7 |
| c1 | as r7a, except P1 aliases |
| c2 | as r7a, except P2 aliases |
| c3 | as r7a, except P1 and P2 aliases |

**Measures (development games only).**
- Consistency (Experiment 4): 5 seeds, the six old rewrites, the five
  representation rewrites (#526) and the five development rewordings
  (PR #537's set, development data since 2026-12-08).
- Each original game's groups, one-statement groups, ungrouped
  statements, merged rules (V2.2's no-fusing invariants I3/I4), purity
  and BCubed (reference sheets: tie-break only).
- The removal check (ownership, both-valid rules) against V2.2 and V2.1
  on every original game whose groups change.

**Strictly better** (finish plan 1.3, revised): at least as good as
V2.2 on every measure and clearly better on one. Here "clearly worse" on
consistency means the candidate's best seed is below V2.2's worst seed
for that game and rewrite; on the removal check, more losses than wins
against V2.2.

## Consistency, mean over the 8 development games

| method | old six | new five | development rewordings | guarded successor |
|---|---|---|---|---|
| V2.2 | 0.964 | 0.921 | 0.890 | 0.837 |
| r4, full A | 0.967 | 0.999 | 0.975 | 0.838 |
| r5, full A + safeguard | 0.967 | 0.999 | 0.966 | 0.839 |
| r4n, narrow A | 0.965 | 0.999 | 0.953 | 0.839 |
| r6k, keyword-only A | 0.964 | 0.999 | 0.953 | 0.838 |
| r7a, r4 + fluent flow | 0.967 | 0.999 | 0.975 | 0.999 |
| r7b, r5 + fluent flow | 0.967 | 0.999 | 0.966 | 0.999 |
| r7c, r4n + fluent flow | 0.965 | 0.999 | 0.953 | 0.999 |
| r7d, r6k + fluent flow | 0.964 | 0.999 | 0.953 | 0.999 |
| c1, r7a + ending-condition aliases kept | 0.967 | 0.999 | 0.966 | 0.999 |
| c2, r7a + shared-helper aliases kept | 0.964 | 0.999 | 0.965 | 0.999 |
| c3, r7a + both kept | 0.965 | 0.999 | 0.965 | 0.999 |
| c3f, c3 + F1 + F2 | 0.965 | 0.999 | 0.966 | 0.999 |

## Consistency per rewrite

| method | scramble | reorder | extract | inline | duplicate | permute | successor_relation | successor_block | next_helper | legal_helper | permute_does | case_split | unfold_cases | implied_legal | keyword_reads | share_condition | guarded_successor |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V2.2 | 1.000 | 0.999 | 0.941 | 0.948 | 0.896 | 1.000 | 0.833 | 0.915 | 0.929 | 0.929 | 1.000 | 0.930 | 0.942 | 0.941 | 0.818 | 0.820 | 0.837 |
| r4, full A | 1.000 | 0.998 | 0.949 | 0.960 | 0.893 | 1.000 | 1.000 | 0.997 | 1.000 | 1.000 | 1.000 | 0.935 | 0.943 | 1.000 | 1.000 | 0.997 | 0.838 |
| r5, full A + safeguard | 1.000 | 0.998 | 0.949 | 0.960 | 0.893 | 1.000 | 1.000 | 0.997 | 1.000 | 1.000 | 1.000 | 0.935 | 0.943 | 1.000 | 0.979 | 0.973 | 0.839 |
| r4n, narrow A | 1.000 | 0.998 | 0.945 | 0.950 | 0.895 | 1.000 | 1.000 | 0.997 | 1.000 | 1.000 | 1.000 | 0.930 | 0.942 | 1.000 | 1.000 | 0.893 | 0.839 |
| r6k, keyword-only A | 1.000 | 0.998 | 0.945 | 0.949 | 0.895 | 1.000 | 1.000 | 0.997 | 1.000 | 1.000 | 1.000 | 0.930 | 0.942 | 1.000 | 0.994 | 0.901 | 0.838 |
| r7a, r4 + fluent flow | 1.000 | 0.998 | 0.949 | 0.960 | 0.893 | 1.000 | 1.000 | 0.997 | 1.000 | 1.000 | 1.000 | 0.935 | 0.943 | 1.000 | 1.000 | 0.997 | 0.999 |
| r7b, r5 + fluent flow | 1.000 | 0.998 | 0.949 | 0.960 | 0.893 | 1.000 | 1.000 | 0.997 | 1.000 | 1.000 | 1.000 | 0.935 | 0.943 | 1.000 | 0.979 | 0.973 | 0.999 |
| r7c, r4n + fluent flow | 1.000 | 0.998 | 0.945 | 0.950 | 0.895 | 1.000 | 1.000 | 0.997 | 1.000 | 1.000 | 1.000 | 0.930 | 0.942 | 1.000 | 1.000 | 0.893 | 0.999 |
| r7d, r6k + fluent flow | 1.000 | 0.998 | 0.945 | 0.949 | 0.895 | 1.000 | 1.000 | 0.997 | 1.000 | 1.000 | 1.000 | 0.930 | 0.942 | 1.000 | 0.994 | 0.901 | 0.999 |
| c1, r7a + ending-condition aliases kept | 1.000 | 0.998 | 0.949 | 0.960 | 0.893 | 1.000 | 1.000 | 0.997 | 1.000 | 1.000 | 1.000 | 0.935 | 0.943 | 1.000 | 1.000 | 0.953 | 0.999 |
| c2, r7a + shared-helper aliases kept | 1.000 | 0.998 | 0.945 | 0.949 | 0.895 | 1.000 | 1.000 | 0.997 | 1.000 | 1.000 | 1.000 | 0.930 | 0.942 | 1.000 | 0.994 | 0.961 | 0.999 |
| c3, r7a + both kept | 1.000 | 0.998 | 0.945 | 0.950 | 0.895 | 1.000 | 1.000 | 0.997 | 1.000 | 1.000 | 1.000 | 0.930 | 0.942 | 1.000 | 1.000 | 0.954 | 0.999 |
| c3f, c3 + F1 + F2 | 1.000 | 1.000 | 0.945 | 0.950 | 0.895 | 1.000 | 0.999 | 0.998 | 1.000 | 1.000 | 1.000 | 0.930 | 0.944 | 1.000 | 1.000 | 0.954 | 0.999 |

## The original development games

| game | method | groups changed | groups | one-statement | ungrouped | merged rules (I3 and I4 fail) | purity | BCubed |
|---|---|---|---|---|---|---|---|---|
| tictactoe | V2.2 |  | 6 | 0 | 0 | no | 1.600 | 0.702 |
| tictactoe | r4, full A | no | 6 | 0 | 0 | no | 1.600 | 0.702 |
| tictactoe | r5, full A + safeguard | no | 6 | 0 | 0 | no | 1.600 | 0.702 |
| tictactoe | r4n, narrow A | no | 6 | 0 | 0 | no | 1.600 | 0.702 |
| tictactoe | r6k, keyword-only A | no | 6 | 0 | 0 | no | 1.600 | 0.702 |
| tictactoe | r7a, r4 + fluent flow | no | 6 | 0 | 0 | no | 1.600 | 0.702 |
| tictactoe | r7b, r5 + fluent flow | no | 6 | 0 | 0 | no | 1.600 | 0.702 |
| tictactoe | r7c, r4n + fluent flow | no | 6 | 0 | 0 | no | 1.600 | 0.702 |
| tictactoe | r7d, r6k + fluent flow | no | 6 | 0 | 0 | no | 1.600 | 0.702 |
| tictactoe | c1, r7a + ending-condition aliases kept | no | 6 | 0 | 0 | no | 1.600 | 0.702 |
| tictactoe | c2, r7a + shared-helper aliases kept | no | 6 | 0 | 0 | no | 1.600 | 0.702 |
| tictactoe | c3, r7a + both kept | no | 6 | 0 | 0 | no | 1.600 | 0.702 |
| tictactoe | c3f, c3 + F1 + F2 | no | 6 | 0 | 0 | no | 1.600 | 0.702 |
| nim | V2.2 |  | 7 | 0 | 0 | no | 1.000 | 0.650 |
| nim | r4, full A | yes | 8 | 1 | 0 | no | 1.000 | 0.557 |
| nim | r5, full A + safeguard | no | 7 | 0 | 0 | no | 1.000 | 0.650 |
| nim | r4n, narrow A | no | 7 | 0 | 0 | no | 1.000 | 0.650 |
| nim | r6k, keyword-only A | yes | 8 | 1 | 0 | no | 1.000 | 0.557 |
| nim | r7a, r4 + fluent flow | yes | 8 | 1 | 0 | no | 1.000 | 0.557 |
| nim | r7b, r5 + fluent flow | no | 7 | 0 | 0 | no | 1.000 | 0.650 |
| nim | r7c, r4n + fluent flow | no | 7 | 0 | 0 | no | 1.000 | 0.650 |
| nim | r7d, r6k + fluent flow | yes | 8 | 1 | 0 | no | 1.000 | 0.557 |
| nim | c1, r7a + ending-condition aliases kept | no | 7 | 0 | 0 | no | 1.000 | 0.650 |
| nim | c2, r7a + shared-helper aliases kept | yes | 8 | 1 | 0 | no | 1.000 | 0.557 |
| nim | c3, r7a + both kept | no | 7 | 0 | 0 | no | 1.000 | 0.650 |
| nim | c3f, c3 + F1 + F2 | no | 7 | 0 | 0 | no | 1.000 | 0.650 |
| corridor | V2.2 |  | 11 | 0 | 0 | no | 1.273 | 0.643 |
| corridor | r4, full A | yes | 12 | 1 | 0 | no | 1.279 | 0.612 |
| corridor | r5, full A + safeguard | no | 11 | 0 | 0 | no | 1.273 | 0.643 |
| corridor | r4n, narrow A | no | 11 | 0 | 0 | no | 1.273 | 0.643 |
| corridor | r6k, keyword-only A | yes | 12 | 1 | 0 | no | 1.279 | 0.612 |
| corridor | r7a, r4 + fluent flow | yes | 12 | 1 | 0 | no | 1.279 | 0.612 |
| corridor | r7b, r5 + fluent flow | no | 11 | 0 | 0 | no | 1.273 | 0.643 |
| corridor | r7c, r4n + fluent flow | no | 11 | 0 | 0 | no | 1.273 | 0.643 |
| corridor | r7d, r6k + fluent flow | yes | 12 | 1 | 0 | no | 1.279 | 0.612 |
| corridor | c1, r7a + ending-condition aliases kept | no | 11 | 0 | 0 | no | 1.273 | 0.643 |
| corridor | c2, r7a + shared-helper aliases kept | yes | 12 | 1 | 0 | no | 1.279 | 0.612 |
| corridor | c3, r7a + both kept | no | 11 | 0 | 0 | no | 1.273 | 0.643 |
| corridor | c3f, c3 + F1 + F2 | no | 11 | 0 | 0 | no | 1.273 | 0.643 |
| breakthrough5 | V2.2 |  | 10 | 0 | 0 | no | 1.880 | 0.781 |
| breakthrough5 | r4, full A | no | 10 | 0 | 0 | no | 1.880 | 0.781 |
| breakthrough5 | r5, full A + safeguard | no | 10 | 0 | 0 | no | 1.880 | 0.781 |
| breakthrough5 | r4n, narrow A | no | 10 | 0 | 0 | no | 1.880 | 0.781 |
| breakthrough5 | r6k, keyword-only A | no | 10 | 0 | 0 | no | 1.880 | 0.781 |
| breakthrough5 | r7a, r4 + fluent flow | no | 10 | 0 | 0 | no | 1.880 | 0.781 |
| breakthrough5 | r7b, r5 + fluent flow | no | 10 | 0 | 0 | no | 1.880 | 0.781 |
| breakthrough5 | r7c, r4n + fluent flow | no | 10 | 0 | 0 | no | 1.880 | 0.781 |
| breakthrough5 | r7d, r6k + fluent flow | no | 10 | 0 | 0 | no | 1.880 | 0.781 |
| breakthrough5 | c1, r7a + ending-condition aliases kept | no | 10 | 0 | 0 | no | 1.880 | 0.781 |
| breakthrough5 | c2, r7a + shared-helper aliases kept | no | 10 | 0 | 0 | no | 1.880 | 0.781 |
| breakthrough5 | c3, r7a + both kept | no | 10 | 0 | 0 | no | 1.880 | 0.781 |
| breakthrough5 | c3f, c3 + F1 + F2 | no | 10 | 0 | 0 | no | 1.880 | 0.781 |
| othello4 | V2.2 |  | 10 | 0 | 0 | no | 1.227 | 0.620 |
| othello4 | r4, full A | yes | 10 | 0 | 0 | no | 1.000 | 0.739 |
| othello4 | r5, full A + safeguard | yes | 10 | 0 | 0 | no | 1.000 | 0.739 |
| othello4 | r4n, narrow A | no | 10 | 0 | 0 | no | 1.227 | 0.620 |
| othello4 | r6k, keyword-only A | no | 10 | 0 | 0 | no | 1.227 | 0.620 |
| othello4 | r7a, r4 + fluent flow | yes | 10 | 0 | 0 | no | 1.000 | 0.739 |
| othello4 | r7b, r5 + fluent flow | yes | 10 | 0 | 0 | no | 1.000 | 0.739 |
| othello4 | r7c, r4n + fluent flow | no | 10 | 0 | 0 | no | 1.227 | 0.620 |
| othello4 | r7d, r6k + fluent flow | no | 10 | 0 | 0 | no | 1.227 | 0.620 |
| othello4 | c1, r7a + ending-condition aliases kept | yes | 10 | 0 | 0 | no | 1.000 | 0.739 |
| othello4 | c2, r7a + shared-helper aliases kept | no | 10 | 0 | 0 | no | 1.227 | 0.620 |
| othello4 | c3, r7a + both kept | no | 10 | 0 | 0 | no | 1.227 | 0.620 |
| othello4 | c3f, c3 + F1 + F2 | no | 10 | 0 | 0 | no | 1.227 | 0.620 |
| dropthree | V2.2 |  | 8 | 0 | 0 | no | 1.600 | 0.704 |
| dropthree | r4, full A | no | 8 | 0 | 0 | no | 1.600 | 0.704 |
| dropthree | r5, full A + safeguard | no | 8 | 0 | 0 | no | 1.600 | 0.704 |
| dropthree | r4n, narrow A | no | 8 | 0 | 0 | no | 1.600 | 0.704 |
| dropthree | r6k, keyword-only A | no | 8 | 0 | 0 | no | 1.600 | 0.704 |
| dropthree | r7a, r4 + fluent flow | no | 8 | 0 | 0 | no | 1.600 | 0.704 |
| dropthree | r7b, r5 + fluent flow | no | 8 | 0 | 0 | no | 1.600 | 0.704 |
| dropthree | r7c, r4n + fluent flow | no | 8 | 0 | 0 | no | 1.600 | 0.704 |
| dropthree | r7d, r6k + fluent flow | no | 8 | 0 | 0 | no | 1.600 | 0.704 |
| dropthree | c1, r7a + ending-condition aliases kept | no | 8 | 0 | 0 | no | 1.600 | 0.704 |
| dropthree | c2, r7a + shared-helper aliases kept | no | 8 | 0 | 0 | no | 1.600 | 0.704 |
| dropthree | c3, r7a + both kept | no | 8 | 0 | 0 | no | 1.600 | 0.704 |
| dropthree | c3f, c3 + F1 + F2 | no | 8 | 0 | 0 | no | 1.600 | 0.704 |
| montyhall | V2.2 |  | 11 | 1 | 0 | no | 0.966 | 0.775 |
| montyhall | r4, full A | no | 11 | 1 | 0 | no | 0.966 | 0.775 |
| montyhall | r5, full A + safeguard | no | 11 | 1 | 0 | no | 0.966 | 0.775 |
| montyhall | r4n, narrow A | no | 11 | 1 | 0 | no | 0.966 | 0.775 |
| montyhall | r6k, keyword-only A | no | 11 | 1 | 0 | no | 0.966 | 0.775 |
| montyhall | r7a, r4 + fluent flow | no | 11 | 1 | 0 | no | 0.966 | 0.775 |
| montyhall | r7b, r5 + fluent flow | no | 11 | 1 | 0 | no | 0.966 | 0.775 |
| montyhall | r7c, r4n + fluent flow | no | 11 | 1 | 0 | no | 0.966 | 0.775 |
| montyhall | r7d, r6k + fluent flow | no | 11 | 1 | 0 | no | 0.966 | 0.775 |
| montyhall | c1, r7a + ending-condition aliases kept | no | 11 | 1 | 0 | no | 0.966 | 0.775 |
| montyhall | c2, r7a + shared-helper aliases kept | no | 11 | 1 | 0 | no | 0.966 | 0.775 |
| montyhall | c3, r7a + both kept | no | 11 | 1 | 0 | no | 0.966 | 0.775 |
| montyhall | c3f, c3 + F1 + F2 | no | 11 | 1 | 0 | no | 0.966 | 0.775 |
| homestead | V2.2 |  | 57 | 0 | 0 | no | 3.858 | 0.495 |
| homestead | r4, full A | yes | 58 | 0 | 0 | no | 3.828 | 0.490 |
| homestead | r5, full A + safeguard | yes | 58 | 0 | 0 | no | 3.828 | 0.490 |
| homestead | r4n, narrow A | yes | 58 | 0 | 0 | no | 3.828 | 0.490 |
| homestead | r6k, keyword-only A | yes | 58 | 0 | 0 | no | 3.828 | 0.490 |
| homestead | r7a, r4 + fluent flow | yes | 58 | 0 | 0 | no | 3.828 | 0.490 |
| homestead | r7b, r5 + fluent flow | yes | 58 | 0 | 0 | no | 3.828 | 0.490 |
| homestead | r7c, r4n + fluent flow | yes | 58 | 0 | 0 | no | 3.828 | 0.490 |
| homestead | r7d, r6k + fluent flow | yes | 58 | 0 | 0 | no | 3.828 | 0.490 |
| homestead | c1, r7a + ending-condition aliases kept | yes | 58 | 0 | 0 | no | 3.828 | 0.490 |
| homestead | c2, r7a + shared-helper aliases kept | yes | 58 | 0 | 0 | no | 3.828 | 0.490 |
| homestead | c3, r7a + both kept | yes | 58 | 0 | 0 | no | 3.828 | 0.490 |
| homestead | c3f, c3 + F1 + F2 | yes | 56 | 0 | 0 | no | 3.832 | 0.499 |

## Removal check where the groups change

| candidate | game | vs V2.2 (w/t/l) | vs V2.1 (w/t/l) | valid removals / groups, candidate | V2.2 | coverage-corrected vs V2.2 | coverage-corrected vs V2.1 |
|---|---|---|---|---|---|---|---|
| c1, r7a + ending-condition aliases kept | homestead | 1 / 41 / 3 | 41 / 2 / 2 | 37 / 57 | 36 / 56 | 1 / 41 / 3 | 42 / 1 / 2 |
| c1, r7a + ending-condition aliases kept | othello4 | 0 / 0 / 6 | 0 / 0 / 6 | 2 / 9 | 3 / 9 | 1 / 0 / 5 | 1 / 0 / 5 |
| c2, r7a + shared-helper aliases kept | corridor | 2 / 4 / 0 | 2 / 2 / 2 | 5 / 11 | 4 / 10 | 2 / 3 / 1 | 2 / 1 / 3 |
| c2, r7a + shared-helper aliases kept | homestead | 1 / 41 / 3 | 41 / 2 / 2 | 37 / 57 | 36 / 56 | 1 / 41 / 3 | 42 / 1 / 2 |
| c2, r7a + shared-helper aliases kept | nim | 1 / 2 / 0 | 0 / 0 / 0 | 2 / 7 | 1 / 6 | 1 / 2 / 0 | 0 / 0 / 0 |
| c3, r7a + both kept | homestead | 1 / 41 / 3 | 41 / 2 / 2 | 37 / 57 | 36 / 56 | 1 / 41 / 3 | 42 / 1 / 2 |
| c3f, c3 + F1 + F2 | homestead | 0 / 43 / 2 | 41 / 3 / 1 | 35 / 55 | 36 / 56 | 0 / 43 / 2 | 42 / 2 / 1 |
| r4, full A | corridor | 2 / 4 / 0 | 2 / 2 / 2 | 5 / 11 | 4 / 10 | 2 / 3 / 1 | 2 / 1 / 3 |
| r4, full A | homestead | 1 / 41 / 3 | 41 / 2 / 2 | 37 / 57 | 36 / 56 | 1 / 41 / 3 | 42 / 1 / 2 |
| r4, full A | nim | 1 / 2 / 0 | 0 / 0 / 0 | 2 / 7 | 1 / 6 | 1 / 2 / 0 | 0 / 0 / 0 |
| r4, full A | othello4 | 0 / 0 / 6 | 0 / 0 / 6 | 2 / 9 | 3 / 9 | 1 / 0 / 5 | 1 / 0 / 5 |
| r4n, narrow A | homestead | 1 / 41 / 3 | 41 / 2 / 2 | 37 / 57 | 36 / 56 | 1 / 41 / 3 | 42 / 1 / 2 |
| r5, full A + safeguard | homestead | 1 / 41 / 3 | 41 / 2 / 2 | 37 / 57 | 36 / 56 | 1 / 41 / 3 | 42 / 1 / 2 |
| r5, full A + safeguard | othello4 | 0 / 0 / 6 | 0 / 0 / 6 | 2 / 9 | 3 / 9 | 1 / 0 / 5 | 1 / 0 / 5 |
| r6k, keyword-only A | corridor | 2 / 4 / 0 | 2 / 2 / 2 | 5 / 11 | 4 / 10 | 2 / 3 / 1 | 2 / 1 / 3 |
| r6k, keyword-only A | homestead | 1 / 41 / 3 | 41 / 2 / 2 | 37 / 57 | 36 / 56 | 1 / 41 / 3 | 42 / 1 / 2 |
| r6k, keyword-only A | nim | 1 / 2 / 0 | 0 / 0 / 0 | 2 / 7 | 1 / 6 | 1 / 2 / 0 | 0 / 0 / 0 |
| r7a, r4 + fluent flow | corridor | 2 / 4 / 0 | 2 / 2 / 2 | 5 / 11 | 4 / 10 | 2 / 3 / 1 | 2 / 1 / 3 |
| r7a, r4 + fluent flow | homestead | 1 / 41 / 3 | 41 / 2 / 2 | 37 / 57 | 36 / 56 | 1 / 41 / 3 | 42 / 1 / 2 |
| r7a, r4 + fluent flow | nim | 1 / 2 / 0 | 0 / 0 / 0 | 2 / 7 | 1 / 6 | 1 / 2 / 0 | 0 / 0 / 0 |
| r7a, r4 + fluent flow | othello4 | 0 / 0 / 6 | 0 / 0 / 6 | 2 / 9 | 3 / 9 | 1 / 0 / 5 | 1 / 0 / 5 |
| r7b, r5 + fluent flow | homestead | 1 / 41 / 3 | 41 / 2 / 2 | 37 / 57 | 36 / 56 | 1 / 41 / 3 | 42 / 1 / 2 |
| r7b, r5 + fluent flow | othello4 | 0 / 0 / 6 | 0 / 0 / 6 | 2 / 9 | 3 / 9 | 1 / 0 / 5 | 1 / 0 / 5 |
| r7c, r4n + fluent flow | homestead | 1 / 41 / 3 | 41 / 2 / 2 | 37 / 57 | 36 / 56 | 1 / 41 / 3 | 42 / 1 / 2 |
| r7d, r6k + fluent flow | corridor | 2 / 4 / 0 | 2 / 2 / 2 | 5 / 11 | 4 / 10 | 2 / 3 / 1 | 2 / 1 / 3 |
| r7d, r6k + fluent flow | homestead | 1 / 41 / 3 | 41 / 2 / 2 | 37 / 57 | 36 / 56 | 1 / 41 / 3 | 42 / 1 / 2 |
| r7d, r6k + fluent flow | nim | 1 / 2 / 0 | 0 / 0 / 0 | 2 / 7 | 1 / 6 | 1 / 2 / 0 | 0 / 0 / 0 |

## Experiment 1 on homestead (pool metrics), C3

C3's and C3F's pools differ from V2.0's on homestead, so their pool metrics are recomputed (C3F: `runs/v23_c3f_exp1_homestead_dev.json.gz`, at 85fc2f0). C3: (`runs/v23_c3_exp1_homestead_dev.json.gz`, 944 rows, at 296d1ec; summary `runs/v23_c3_exp1_summary_dev.json`). Beside it, V2.2's only homestead Experiment 1 (`runs/v22c_exp1_homestead_dev.json`, iteration 1, pool = V2.0's). The removal check and Experiment 1 on homestead ran 56,321 s and 4,140 s of wall time, including about 5 h with the machine asleep; they are not compute times.

| targeted rule | scope | C3 exactness / collateral / F1 | C3F | V2.2 (iteration 1) |
|---|---|---|---|---|
| no_drought | pool | 106 / 53 / 0.000 | 106 / 53 / 0.000 | 106 / 53 / 0.000 |
| no_heating | pool | 60 / 0 / 0.694 | 60 / 0 / 0.694 | 60 / 0 / 0.694 |
| no_raid | pool | 0 / 0 / 1.000 | 0 / 0 / 1.000 | 0 / 0 / 1.000 |
| no_wolves | pool | 0 / 0 / 1.000 | 0 / 0 / 1.000 | 0 / 0 / 1.000 |
| no_drought | pool+groups | 106 / 53 / 0.000 | 106 / 53 / 0.000 | 106 / 53 / 0.000 |
| no_heating | pool+groups | 60 / 0 / 0.694 | 60 / 0 / 0.694 | 60 / 0 / 0.694 |
| no_raid | pool+groups | 0 / 0 / 1.000 | 0 / 0 / 1.000 | 0 / 0 / 1.000 |
| no_wolves | pool+groups | 0 / 0 / 1.000 | 0 / 0 / 1.000 | 0 / 0 / 1.000 |


## Royal Chess (inspection only, never a target)

Three descriptions: 597 statements (dbdc238); the complete 669 (5c75fbb, #533: every transition stated once as `after(F, ROLE, MOVE)`, and the repetition rule); 772 with the Tiny Endgame activation (#539 branch, caaec57, not merged). Scored against the inspection pages' rough categories (`categorise_669.py`; on 772, a statement whose head relation is first defined in step 11 (10) is "Tiny endgame rule" ("Repetition rule"), whatever arguments the build threaded onto it; no statement is left uncategorised). The five `capture_turn(...)` facts are defined in step 11 and used by both the Tiny Endgame and the repetition rule (`irreversible`), so their category is a convention; their effect on alignment is at most 5 / 772. `runs/v23_alias_royal_inspection.json`.

| description | method | approximate alignment | one-category groups | groups | largest | one-statement |
|---|---|---|---|---|---|---|
| 597 statements | V2.2 | 0.881 | 50 | 75 | 41 | 0 |
| 597 statements | r4, full A | 0.886 | 49 | 75 | 41 | 0 |
| 597 statements | r5, full A + safeguard | 0.886 | 49 | 75 | 41 | 0 |
| 597 statements | r4n, narrow A | 0.884 | 50 | 74 | 41 | 0 |
| 597 statements | r6k, keyword-only A | 0.884 | 50 | 75 | 41 | 0 |
| 597 statements | r7a, r4 + fluent flow | 0.886 | 49 | 75 | 41 | 0 |
| 597 statements | r7b, r5 + fluent flow | 0.886 | 49 | 75 | 41 | 0 |
| 597 statements | r7c, r4n + fluent flow | 0.884 | 50 | 74 | 41 | 0 |
| 597 statements | r7d, r6k + fluent flow | 0.884 | 50 | 75 | 41 | 0 |
| 597 statements | c1, r7a + ending-condition aliases kept | 0.886 | 49 | 75 | 41 | 0 |
| 597 statements | c2, r7a + shared-helper aliases kept | 0.883 | 50 | 74 | 41 | 0 |
| 597 statements | c3, r7a + both kept | 0.883 | 50 | 74 | 41 | 0 |
| 597 statements | c3f, c3 + F1 + F2 | 0.879 | 50 | 74 | 41 | 0 |
| 669 statements | V2.2 | 0.746 | 27 | 46 | 126 | 0 |
| 669 statements | r4, full A | 0.698 | 23 | 42 | 150 | 0 |
| 669 statements | r5, full A + safeguard | 0.698 | 23 | 42 | 150 | 0 |
| 669 statements | r4n, narrow A | 0.677 | 22 | 40 | 154 | 0 |
| 669 statements | r6k, keyword-only A | 0.686 | 22 | 40 | 152 | 0 |
| 669 statements | r7a, r4 + fluent flow | 0.842 | 42 | 66 | 54 | 0 |
| 669 statements | r7b, r5 + fluent flow | 0.842 | 42 | 66 | 54 | 0 |
| 669 statements | r7c, r4n + fluent flow | 0.834 | 40 | 66 | 53 | 0 |
| 669 statements | r7d, r6k + fluent flow | 0.816 | 37 | 64 | 54 | 0 |
| 669 statements | c1, r7a + ending-condition aliases kept | 0.842 | 42 | 66 | 54 | 0 |
| 669 statements | c2, r7a + shared-helper aliases kept | 0.816 | 37 | 64 | 54 | 0 |
| 669 statements | c3, r7a + both kept | 0.816 | 37 | 64 | 54 | 0 |
| 669 statements | c3f, c3 + F1 + F2 | 0.816 | 37 | 64 | 54 | 0 |
| 772 statements | V2.2 | 0.767 | 30 | 49 | 127 | 0 |
| 772 statements | r4, full A | 0.731 | 24 | 42 | 156 | 0 |
| 772 statements | r5, full A + safeguard | 0.731 | 24 | 42 | 156 | 0 |
| 772 statements | r4n, narrow A | 0.723 | 26 | 44 | 160 | 0 |
| 772 statements | r6k, keyword-only A | 0.724 | 25 | 43 | 157 | 0 |
| 772 statements | r7a, r4 + fluent flow | 0.851 | 39 | 65 | 65 | 0 |
| 772 statements | r7b, r5 + fluent flow | 0.851 | 39 | 65 | 65 | 0 |
| 772 statements | r7c, r4n + fluent flow | 0.828 | 40 | 67 | 65 | 0 |
| 772 statements | r7d, r6k + fluent flow | 0.851 | 40 | 67 | 65 | 0 |
| 772 statements | c1, r7a + ending-condition aliases kept | 0.851 | 39 | 65 | 65 | 0 |
| 772 statements | c2, r7a + shared-helper aliases kept | 0.851 | 40 | 67 | 65 | 0 |
| 772 statements | c3, r7a + both kept | 0.851 | 40 | 67 | 65 | 0 |
| 772 statements | c3f, c3 + F1 + F2 | 0.851 | 41 | 68 | 65 | 0 |


## The strictly-better verdict

| candidate | passes | clearly better cells | why not |
|---|---|---|---|
| r4, full A | no | 57 | consistency clearly worse: nim inline 0.957 -> 0.951; nim: one-statement groups 0 -> 1; corridor: one-statement groups 0 -> 1; othello4: removal check vs V2.2 0/0/6; homestead: removal check vs V2.2 1/41/3 |
| r5, full A + safeguard | no | 55 | consistency clearly worse: nim share_condition 0.834 -> 0.781; othello4: removal check vs V2.2 0/0/6; homestead: removal check vs V2.2 1/41/3 |
| r4n, narrow A | no | 51 | consistency clearly worse: corridor share_condition 0.832 -> 0.798; consistency clearly worse: montyhall share_condition 0.953 -> 0.909; homestead: removal check vs V2.2 1/41/3 |
| r6k, keyword-only A | no | 54 | consistency clearly worse: nim inline 0.957 -> 0.951; nim: one-statement groups 0 -> 1; corridor: one-statement groups 0 -> 1; homestead: removal check vs V2.2 1/41/3 |
| r7a, r4 + fluent flow | no | 65 | consistency clearly worse: nim inline 0.957 -> 0.951; nim: one-statement groups 0 -> 1; corridor: one-statement groups 0 -> 1; othello4: removal check vs V2.2 0/0/6; homestead: removal check vs V2.2 1/41/3 |
| r7b, r5 + fluent flow | no | 63 | consistency clearly worse: nim share_condition 0.834 -> 0.781; othello4: removal check vs V2.2 0/0/6; homestead: removal check vs V2.2 1/41/3 |
| r7c, r4n + fluent flow | no | 59 | consistency clearly worse: corridor share_condition 0.832 -> 0.798; consistency clearly worse: montyhall share_condition 0.953 -> 0.909; homestead: removal check vs V2.2 1/41/3 |
| r7d, r6k + fluent flow | no | 62 | consistency clearly worse: nim inline 0.957 -> 0.951; nim: one-statement groups 0 -> 1; corridor: one-statement groups 0 -> 1; homestead: removal check vs V2.2 1/41/3 |
| c1, r7a + ending-condition aliases kept | no | 64 | othello4: removal check vs V2.2 0/0/6; homestead: removal check vs V2.2 1/41/3 |
| c2, r7a + shared-helper aliases kept | no | 62 | consistency clearly worse: nim inline 0.957 -> 0.951; nim: one-statement groups 0 -> 1; corridor: one-statement groups 0 -> 1; homestead: removal check vs V2.2 1/41/3 |
| c3, r7a + both kept | no | 61 | homestead: removal check vs V2.2 1/41/3 |
| c3f, c3 + F1 + F2 | no | 62 | homestead: removal check vs V2.2 0/43/2 |


## Note (2026-12-19, #615): margins quoted here are D(b) margins

Since 2026-12-19 the removal check's main measure is "touching" (protocol.md, Departures).
Every removal-check number in this document is D(b) and stays as written. Under D(b), many
rules are decided by removals that touch none of the rule, by whichever version owns the least
harmful group (#613). So a D(b) margin can overstate how well a grouping matches the rules. The
V2.3 final run's tables under touching are in `final-run-results.md`, section 0.
