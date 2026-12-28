# Plan: every game file valid GDL, before the freeze (#663)

Decided by the user on 2026-12-27: "repair all nine games and Royal Chess before the freeze". Standard: Ruan and Thielscher 2012, Definition 1 (which
restates Love and others 2006), GDL-III (2017), and the two courses the user supplied. Checker: `lgref/bench/gdl_valid.py`.

## What was found (55 games, 470 reference removals, 17 rewordings, Royal Chess)

| what | faults |
|---|---|
| nine games | 13 unsafe statements; property_mini `lines` also depends on its own denial |
| reference removals | battleship_mini `full_no_sinking`, liarsdice_mini (a copy of its faulty line) |
| hand-made test files | `alias_chain`, `stub_chain_by_name`; also 129 of the first 200 random test games of `order_free_check.py`. All repaired |
| rewordings | none of the 17 adds a fault |
| Royal Chess | 245 of 776 statements unsafe |
| play (8 to 60 random games each, all to their end) | every player always has a move, exactly one payoff from 0 to 100 at each end |
| race_dice (valid GDL) | the opponent's checker moves are not announced, so a player whose checker was hit cannot know their own moves. Found by `knows_moves.py`; the user's decision, 2026-12-27: add the message and measure every version again |
| pig_dice (valid GDL) | a hold is not announced, so a player cannot tell whose turn it is. Asked; the user's decision, 2026-12-27: add the message and repeat the runs |

## Rules for every repair

1. Same game: same moves, successors, messages, ending and payoffs on every state reached, old file against new.
2. The smallest honest repair: name the range of the variable (a condition), or, for "nobody ..." and "nothing ...", a helper that says "somebody ...".
3. No grouping is looked at to choose between two repairs. Test and held-out games are not grouped.
4. The old files stay readable as stage `before663` (`catalog.as_of`), so that recorded numbers can be reproduced.
5. A new helper goes on the reference sheet with the rule of the statement it was taken from. Removals name the new lines.

## The nine games

| game | repair | statements |
|---|---|---|
| corridor | `clear(P,S)`: `role(P)` and `succ(R,S)` (a square that a step can reach) | 0 |
| othello4 | `goal(P,50)`: `role(P)` | 0 |
| skirmish | `enemy_at(P,X,Y)`: `role(P)` | 0 |
| dotsboxes_2x2 | `gap(L,B)`: `bounds(L,B)` | 0 |
| drop_shogi_mini, dobutsu_shogi | `haschief(P)`, `haslion(P)` | +1 each |
| liarsdice_mini | `bidmade`, `doubted` | +2 |
| property_mini | `selling(X)`, `redeeming(X)`, `bothstations(Q)` | +3 |
| monopoly | `threw`, `sellinghotel(S)`, `redeeming(S)` | +3 |

pig_dice, a tenth file, was valid; it gained one statement, `sees(P,held) :- opponent(P,Q) & does(Q,hold)`: the other player is told of a hold. Its form
and its rule on the sheet (`seeing`) are those of liarsdice_mini's `sees(P,called)`; no grouping was looked at.

race_dice, an eleventh file, was valid too; it gained `sees(P,moved(Q,I,D)) :- player(P) & does(Q,move(I,D))`: both players see each move. The form is that of
tricks_mini's `sees(P,played(Q,S,R))`, the sheet's rule `seeing`; no grouping was looked at.

corridor: `inside(S)` would also bind S, but it is the redundant boundary rule, which a removal takes away; `succ` is shared arithmetic.

## Royal Chess

- `possible(PLAYER,TURN)`: the turns that the pieces allow, before the repetition and endgame rules. `legal` is `possible` and not forbidden.
- Every relation about a turn or the position after it starts from `possible` (not from `legal`: that would depend on its own denial).
- The other unbound variables are players, files, ranks and squares: name them.
- Edited in the step files, both integrated files rebuilt; no rule changes (RULEBOOK.md). Checked against the old file and the game engine.

## What must run again

| what | why |
|---|---|
| all versions, all measures, on the nine games | the text changed |
| V2.3's registry traces, order and seed checks on the four development games | the same |
| Royal Chess groups, their names, three blind readers, the page | the same |
| the blind rewording sets, if they contain one of the nine | the texts they reword changed (by their keeper, not opened here) |

pig_dice and race_dice are measured again too. The other 44 games keep their results. V2.3's method is not changed by this plan; if a repaired game shows a loss, it is examined like any other.

## So that it cannot come back

The loader of the experiment games, the Royal Chess builders and the rewordings refuse a description with a fault.
