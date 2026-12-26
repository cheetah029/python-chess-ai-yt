# Every known weakness of V2.3's groups, and what was tried (2026-12-25)

For the final method code, 3d447f5. "Costs" are on the development games, the eight new games and Royal Chess.

From four sources: the author's reading of all 59 Royal Chess groups against the whole rulebook, blind reviewers, the
scores, and the audit. Royal Chess is not a development game; it was used here to find weak spots, so it is no evidence
of how V2.3 does on unseen games. Every fix was kept only if no development result got clearly worse.

## Fixed on 2026-12-25

| weakness | source | fix | cost |
|---|---|---|---|
| queen moves in two groups; ordinary piece moves filed with the queen | reading | a statement's subject is the one its own move names | none found |
| forms a promotion may take spread over four pieces' groups | reading | a table with one line per piece stays whole, unless those pieces' move uses it | none found (a first version lost homestead `successor_block` 0.032) |
| rules many moves share (royal status, queen form, captured pieces) split between moves | scores, reading | shared `next` rules come first, and take in how the fluent stays | mixed pairs, below |
| `noop` filed with manipulation | reading, reviewers | it goes with whose turn it is | none found (two versions lost othello4 cells, one lost two new games) |
| the general step `next(F)` filed with one move | reviewers | it needs more than half of the rules it passes on | it stands alone, the only one-statement group |
| groups of 30 to 58 statements holding many rules | reading | divided by the same consensus | right pairs fall too, below |
| the board state of the repetition rule in one group per flag | reviewers' main criticism | a piece only one other piece uses joins it: one group of 28 statements | none found |
| what arms the bishops filed under one piece | reading | a rule that reads a move but names no piece is about no piece | none found |
| a lone ending statement with the piles of nim | losses | it joins the endings that read the same fact | none found (two wider versions each lost something) |
| the repetition test with the ending instead of the record, both shogis | losses | a yes-or-no fact about the game joins the record it alone reads | none found (a wider version lost 0.023 on a new game) |
| homestead: wolves and lambs in the group that pays for purchases | reading | what stays unless a move or something else happens goes with the rules that set it | none found |
| the endings split over two groups in four games | losses | one group if they use the same helper | glasshouse -0.006, three rewordings under 0.007; blind reviewers against |
| helpers filed with something that does not use them (othello4's steps with scoring, drop_shogi_mini's geometry, homestead's bonuses) | losses, reading | they go to the one group that uses them | six rewordings, one removal rule (`README.md`, 7j) |
| `knows(...)` misread | code review | read as the GDL keyword it is | none; no development game uses it |
| dividing dropped 8 statements, and cut a definition | page, checks | both faults repaired | none |
| a permission linked to what players are told | audit | linked to what carries the move out | none found |

## Against the rulebook: every place the groups differ

Good or neutral:
1. Promotion is apart from pawn moves; each has its permission and effects. Good.
2. Manipulation is three groups (plain, with promotion, with jump capture). Neutral: one action in the rulebook, three
   kinds of turn in the GDL.
3. "Other pieces stay" is repeated with each kind of turn. Good: each turn is complete.
4. What the repetition rule records about each square is one group. Good.
5. Captured pieces and promotion forms are one group. Good.
6. Board geometry, numbering and arithmetic tables have groups; the rulebook does not mention them. Neutral.

Bad, still there:
7. The bishop's reactive capture: the capture is whole, but the lines that arm the bishop sit with each kind of turn.
8. Knight invulnerability: the effect sits with knight moves and queen moves, its conditions in helper groups.
9. The manipulation freeze is one line in each of the three manipulation groups.
10. Transforming is in one group; how the queen keeps her form is in another, with the test for a queen in bishop form.
11. (Fixed: the test whether a position qualifies for the tiny endgame is with the rest of that rule.)
12. Enemy squares, manipulation targets and the knight's jumped enemy share a group with who opposes whom.
13. The boulder is two groups (moving it; cooldown, memory and blocking), and its memory in the board state sits with the king's step.
14. "Occupied, ignoring one square" (for the bishop's safety) sits with which turns capture.
15. The knight's step tables are apart from the step rules.

Items 10, 12, 13 and 14 are the four mixed groups. They hold 37 of the 776 statements (5%). Six rules that would send a helper to
the group of its users were tried for them: each was worse on more development rewordings than it was better on (3/10 to 14/19).

Tried for 7 and 8 without success: judging all families of one fluent together (arming stays split and queen form breaks);
joining helper groups with the same users (joins two of the four, and also merges last-move marks with piece moves). The
arming lines differ in whose bishop is meant, so no single wording is shared by most moves.

## Large groups that remain, and why

| statements | what it is | one rule? |
|---|---|---|
| 63 | the order in which the squares are visited for counting | yes, one table |
| 41 | the starting position | yes |
| 28 | one step along a file or rank | yes, one table |
| 28 | what the repetition rule records about each square | yes |
| 26 | the tiny endgame's six-piece limit and balance test | yes, with its arithmetic |
| 26 | the tiny endgame's activation, distance counts and limit | yes |
| 25 | the manipulation action | yes: 16 cases of its permission and 9 effects |
| 24, 24 | files and ranks two apart, and the one between (knight) | yes, one table each |

Division sizes 20, 25, 30 and 40 were tried: 20 would divide the last ones but lost 0.063 on breakthrough5 `duplicate`.

## On the development games

- homestead: the price reset sits with the calendar.
- race_dice: everything about using the dice is one group of 43 statements.
- othello4: the opponent facts sit with the scoring, though placing uses them too.
- corridor: the two-square step is not apart from the ordinary step (8b).
- race_dice: the place of one line (`stray`) is a toss-up between three groups and changes with the seed (7c).
- The user decided that when the game ends and who wins are one rule. All three blind reviewers preferred two (7e). race_dice and light_cycles_3p keep two groups.

## Weaknesses in the scores and the evidence

16. V2.3 is better on average, not on every rewording or rule. The numbers are in `lgref-v23-declaration.md`, "Amendment 12l".
17. Deletion test, seed 0: 55 comparisons lost on 36 rules, 3 of them to V2.2, 1 to C3F and 12k. Each one is listed with its cause in `README.md`, section 10.
18. At seeds 1 to 4 the lead over V2.2, C3F and 12k is smaller, because their groups change with the seed on a few games.
19. Hundreds of alternatives were tried on the same 18 games; part of any small gain may be chance.
20. The fixes above were found on Royal Chess, homestead and the new games, so those are no longer independent checks.
21. Reviewers are AI models of the author's family.
22. The new games are few, small and written by AI.
23. Some measurement settings were varied only on the last day, and no one can prove that the audit found every decision.
24. Grouping takes about twice as long as 12k.
- **Royal Chess, tiny endgame rule with its arithmetic in one group of 43** (seed 0). It came with reading copied helpers as one (`helpers_written_twice/`): all three blind
  reviewers named it as a fault, two of three still preferred the new grouping. Not repaired: the group is divided, and its pieces rejoin because the arithmetic serves this rule alone, which the rulebook also states as one rule.
