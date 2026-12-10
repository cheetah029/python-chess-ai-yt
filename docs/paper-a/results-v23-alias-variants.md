# V2.3: the four alias candidates against frozen V2.2 (#532)

The evidence the user chooses on. Each candidate is V2.3 amendments 1-3
(the value-flow reading, plumbing and copies set aside) plus one way of
reading one-condition aliases, and B (an implied `legal(R, M)` beside
the same `does(R, M)` not read): `lgref-v23-declaration.md`, amendments
4-6.

| candidate | aliases read through |
|---|---|
| r4, full A | every one-condition alias |
| r5, full A + safeguard | as r4, except an alias whose read-through leaves a caller alone in its group |
| r4n, narrow A | only aliases whose condition has no constant |
| r6k, keyword-only A | only aliases of `true`, `does` or `legal` |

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

| method | old six | new five | development rewordings |
|---|---|---|---|
| V2.2 | 0.964 | 0.921 | 0.890 |
| r4, full A | 0.967 | 0.999 | 0.975 |
| r5, full A + safeguard | 0.967 | 0.999 | 0.966 |
| r4n, narrow A | 0.965 | 0.999 | 0.953 |
| r6k, keyword-only A | 0.964 | 0.999 | 0.953 |

## Consistency per rewrite

| method | scramble | reorder | extract | inline | duplicate | permute | successor_relation | successor_block | next_helper | legal_helper | permute_does | case_split | unfold_cases | implied_legal | keyword_reads | share_condition |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V2.2 | 1.000 | 0.999 | 0.941 | 0.948 | 0.896 | 1.000 | 0.833 | 0.915 | 0.929 | 0.929 | 1.000 | 0.930 | 0.942 | 0.941 | 0.818 | 0.820 |
| r4, full A | 1.000 | 0.998 | 0.949 | 0.960 | 0.893 | 1.000 | 1.000 | 0.997 | 1.000 | 1.000 | 1.000 | 0.935 | 0.943 | 1.000 | 1.000 | 0.997 |
| r5, full A + safeguard | 1.000 | 0.998 | 0.949 | 0.960 | 0.893 | 1.000 | 1.000 | 0.997 | 1.000 | 1.000 | 1.000 | 0.935 | 0.943 | 1.000 | 0.979 | 0.973 |
| r4n, narrow A | 1.000 | 0.998 | 0.945 | 0.950 | 0.895 | 1.000 | 1.000 | 0.997 | 1.000 | 1.000 | 1.000 | 0.930 | 0.942 | 1.000 | 1.000 | 0.893 |
| r6k, keyword-only A | 1.000 | 0.998 | 0.945 | 0.949 | 0.895 | 1.000 | 1.000 | 0.997 | 1.000 | 1.000 | 1.000 | 0.930 | 0.942 | 1.000 | 0.994 | 0.901 |

## The original development games

| game | method | groups changed | groups | one-statement | ungrouped | merged rules (I3 and I4 fail) | purity | BCubed |
|---|---|---|---|---|---|---|---|---|
| tictactoe | V2.2 |  | 6 | 0 | 0 | no | 1.600 | 0.702 |
| tictactoe | r4, full A | no | 6 | 0 | 0 | no | 1.600 | 0.702 |
| tictactoe | r5, full A + safeguard | no | 6 | 0 | 0 | no | 1.600 | 0.702 |
| tictactoe | r4n, narrow A | no | 6 | 0 | 0 | no | 1.600 | 0.702 |
| tictactoe | r6k, keyword-only A | no | 6 | 0 | 0 | no | 1.600 | 0.702 |
| nim | V2.2 |  | 7 | 0 | 0 | no | 1.000 | 0.650 |
| nim | r4, full A | yes | 8 | 1 | 0 | no | 1.000 | 0.557 |
| nim | r5, full A + safeguard | no | 7 | 0 | 0 | no | 1.000 | 0.650 |
| nim | r4n, narrow A | no | 7 | 0 | 0 | no | 1.000 | 0.650 |
| nim | r6k, keyword-only A | yes | 8 | 1 | 0 | no | 1.000 | 0.557 |
| corridor | V2.2 |  | 11 | 0 | 0 | no | 1.273 | 0.643 |
| corridor | r4, full A | yes | 12 | 1 | 0 | no | 1.279 | 0.612 |
| corridor | r5, full A + safeguard | no | 11 | 0 | 0 | no | 1.273 | 0.643 |
| corridor | r4n, narrow A | no | 11 | 0 | 0 | no | 1.273 | 0.643 |
| corridor | r6k, keyword-only A | yes | 12 | 1 | 0 | no | 1.279 | 0.612 |
| breakthrough5 | V2.2 |  | 10 | 0 | 0 | no | 1.880 | 0.781 |
| breakthrough5 | r4, full A | no | 10 | 0 | 0 | no | 1.880 | 0.781 |
| breakthrough5 | r5, full A + safeguard | no | 10 | 0 | 0 | no | 1.880 | 0.781 |
| breakthrough5 | r4n, narrow A | no | 10 | 0 | 0 | no | 1.880 | 0.781 |
| breakthrough5 | r6k, keyword-only A | no | 10 | 0 | 0 | no | 1.880 | 0.781 |
| othello4 | V2.2 |  | 10 | 0 | 0 | no | 1.227 | 0.620 |
| othello4 | r4, full A | yes | 10 | 0 | 0 | no | 1.000 | 0.739 |
| othello4 | r5, full A + safeguard | yes | 10 | 0 | 0 | no | 1.000 | 0.739 |
| othello4 | r4n, narrow A | no | 10 | 0 | 0 | no | 1.227 | 0.620 |
| othello4 | r6k, keyword-only A | no | 10 | 0 | 0 | no | 1.227 | 0.620 |
| dropthree | V2.2 |  | 8 | 0 | 0 | no | 1.600 | 0.704 |
| dropthree | r4, full A | no | 8 | 0 | 0 | no | 1.600 | 0.704 |
| dropthree | r5, full A + safeguard | no | 8 | 0 | 0 | no | 1.600 | 0.704 |
| dropthree | r4n, narrow A | no | 8 | 0 | 0 | no | 1.600 | 0.704 |
| dropthree | r6k, keyword-only A | no | 8 | 0 | 0 | no | 1.600 | 0.704 |
| montyhall | V2.2 |  | 11 | 1 | 0 | no | 0.966 | 0.775 |
| montyhall | r4, full A | no | 11 | 1 | 0 | no | 0.966 | 0.775 |
| montyhall | r5, full A + safeguard | no | 11 | 1 | 0 | no | 0.966 | 0.775 |
| montyhall | r4n, narrow A | no | 11 | 1 | 0 | no | 0.966 | 0.775 |
| montyhall | r6k, keyword-only A | no | 11 | 1 | 0 | no | 0.966 | 0.775 |
| homestead | V2.2 |  | 57 | 0 | 0 | no | 3.858 | 0.495 |
| homestead | r4, full A | yes | 58 | 0 | 0 | no | 3.828 | 0.490 |
| homestead | r5, full A + safeguard | yes | 58 | 0 | 0 | no | 3.828 | 0.490 |
| homestead | r4n, narrow A | yes | 58 | 0 | 0 | no | 3.828 | 0.490 |
| homestead | r6k, keyword-only A | yes | 58 | 0 | 0 | no | 3.828 | 0.490 |

## Removal check where the groups change

| candidate | game | vs V2.2 (w/t/l) | vs V2.1 (w/t/l) | valid removals / groups, candidate | V2.2 |
|---|---|---|---|---|---|
| r4, full A | corridor | 2 / 4 / 0 | 2 / 2 / 2 | 5 / 11 | 4 / 10 |
| r4, full A | homestead | not yet measured (held until the design is final) | | | |
| r4, full A | nim | 1 / 2 / 0 | 0 / 0 / 0 | 2 / 7 | 1 / 6 |
| r4, full A | othello4 | 0 / 0 / 6 | 0 / 0 / 6 | 2 / 9 | 3 / 9 |
| r4n, narrow A | homestead | not yet measured (held until the design is final) | | | |
| r5, full A + safeguard | homestead | not yet measured (held until the design is final) | | | |
| r5, full A + safeguard | othello4 | 0 / 0 / 6 | 0 / 0 / 6 | 2 / 9 | 3 / 9 |
| r6k, keyword-only A | corridor | 2 / 4 / 0 | 2 / 2 / 2 | 5 / 11 | 4 / 10 |
| r6k, keyword-only A | homestead | not yet measured (held until the design is final) | | | |
| r6k, keyword-only A | nim | 1 / 2 / 0 | 0 / 0 / 0 | 2 / 7 | 1 / 6 |

## The strictly-better verdict

| candidate | passes | clearly better cells | why not |
|---|---|---|---|
| r4, full A | no | 57 | consistency clearly worse: nim inline 0.957 -> 0.951; nim: one-statement groups 0 -> 1; corridor: one-statement groups 0 -> 1; othello4: removal check vs V2.2 0/0/6 |
| r5, full A + safeguard | no | 55 | consistency clearly worse: nim share_condition 0.834 -> 0.781; othello4: removal check vs V2.2 0/0/6 |
| r4n, narrow A | no | 51 | consistency clearly worse: corridor share_condition 0.832 -> 0.798; consistency clearly worse: montyhall share_condition 0.953 -> 0.909 |
| r6k, keyword-only A | no | 54 | consistency clearly worse: nim inline 0.957 -> 0.951; nim: one-statement groups 0 -> 1; corridor: one-statement groups 0 -> 1 |
