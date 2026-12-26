# V2.3 (12k): audit of the remaining losses (#645), 2026-12-22

V2.3 here is amendment 12k (`lgref_v23_c3f12k`), the version due to be frozen. The losses are
those of `runs/final_12k_verdict638`, scored under the #638 verdict. That verdict has three
parts:
- the deletion test, scored by "working first": for each reference rule, a version's best
  removal is the closest one that leaves a working game, or the closest one if none does;
- invariance: the same groups when the game is written in an equivalent way;
- the count of one-statement groups.

This audit asks one question per loss: was it examined, and was it shown to have no fix free
of losses elsewhere? Where it was not examined, the cause is read from the records. No fix is
designed here.

The records are the final 12k records (`.agents/final12k/out`, the final run's measuring code
and row cache), with reference sizes from `runs/reference_sizes_dev.json`. Scripts:
`tools/sweep3c/losses.py` (per-rule losses), `why_none.py` and an inline listing of the rules
that share 12k's group.

## 1. Losses against V2.2 and C3F (the two newest earlier versions)

| game | against | part | examined? | where | cause |
|---|---|---|---|---|---|
| homestead | V2.2 | deletion test, loan rule | yes, no loss-free fix found | declaration, 12j adoption record, "Disclosed losses that date from C3F" (F2); amendment 10's diagnosis of loan | the two loan frames join the borrow and repay groups (6 right pairs gained, 1 lost); no group's removal is then close enough to loan's reference change |
| kriegtictactoe | V2.2 | invariance (duplicate, unfold_cases), deletion test (no_retry) | yes, no loss-free fix found | same record (F1, connected pieces); time box ended 2026-12-20 | the `tried` frame joins its producer's marking/seeing group; no_retry then shares a 7-statement group with marking and seeing |
| kriegtictactoe | C3F | invariance (unfold_cases) | yes | same record | the pooled goal statements tie exactly (gap 0), so the tie guard cannot separate them |
| kriegmnk_5_5_4 | V2.2 | invariance (duplicate) | yes | same record (F1) | as kriegtictactoe |
| race_dice | V2.2 | invariance (inline, 0.8317 vs 0.8425) | recorded in `final-run-results.md`; **diagnosed here** (2026-12-22) | dates from C3F (equal to it). Under the inline rewrite, 12k groups rolling statement #88 with #90-#92 and puts #89 and #93-#95 with using_dice #134: 7 pairs that are apart on the original. V2.2 keeps them apart; both versions share the other 540 merges inline causes. |

## 2. Losses against V0, V1, V2.0 and V2.1: 64 rule losses on 17 games, not examined

V0 is the random grouping with V2.3's group sizes, V1 the first method, V2.0 the first consensus
version and V2.1 the version before V2.2. These losses come from the "working first" scoring
adopted on 2026-12-21 (#638). **No per-rule examination of them is recorded.** The
equal-count investigation (`eqcount-validity-results.md`) showed, on known-answer tests, that
this family of measures favours finer groupings. It did not examine these rules.

There are 66 rule losses in all: V0 20, V1 12, V2.0 25, V2.1 7, plus the 2 against V2.2 (homestead
loan and kriegtictactoe no_retry). From the records they fall into four kinds:

| kind | count | what happens |
|---|---|---|
| A | 38 | V2.3 has **no useful removal** for the rule: every group that holds the rule's statements, removed, changes at least as much as the reference change itself (the bound "closer than the reference change's size", strictly). The other version has a smaller group, or one that isolates part of the rule. |
| B | 5 | V2.3's removal **keeps the game working**; the other version's breaks it but changes fewer atoms, and because it has no working removal its broken one is used. |
| C | 16 | both keep the game working; the other version's removal is closer |
| D | 7 | neither keeps the game working; the other version's is closer |

**Kind A, by cause** (12k's groups holding the rule, with the reference rules each one contains):
- *The rule shares a group with other rules* (coarser than the reference):
  - breakthrough and breakthrough5: far_row_win and no_move_loss share a 14-15 statement group
    with capture and ordinary_movement (lost to V0, V1, V2.0, V2.1);
  - tricks_mini: following_suit and playing share a 12-statement group with seeing,
    trick_winning and turns;
  - race_dice: larger_die and using_dice share a 24-statement group with six other rules;
  - kriegtictactoe and kriegmnk_5_5_4 no_retry, in the marking/seeing group (as section 1);
  - homestead ending, festival, sheep, wages: inside groups that mix 4-9 rules;
  - othello4 flipping (with placement and scoring) and game_end (with passing and placement);
  - connect_four ending (with lines); peg_solitaire ending (with jumping); corridor
    alternation (with movement and tempo); tictactoe alternation (a 10-statement group with
    marking); montyhall opening (with sequence).
- *The rule has its own group, but removing it by ownership changes more than the reference
  change*: nim ending (6 statements, 58 atoms against 10), corridor ending (1,204 against 172),
  montyhall switching (62 against 26). This is a property of the removal procedure, not of the
  grouping.
- *The removal touches none of the rule's statements*: kriegmnk_5_5_4 lines (28 statements;
  the group's removal is fully protected, so nothing is removed).
- *Exactly at the bound*: in several rows V2.3's removal changes exactly as many atoms as the
  reference change (tictactoe alternation 32,334 = 32,334; corridor alternation 686 = 686;
  race_dice using_dice; tricks_mini playing). The bound is strict, so these count as no match.
  The bound itself (strict "<" rather than "≤") is a hand-chosen value: see the sweep plan.

**Kind B, the measure rule chosen by the user on 2026-12-21** ("safeguard on, closer wins").
These are nim taking (against V0, V1, V2.1), tictactoe ending (V1) and kriegtictactoe ending
(V1). In each, V2.3 alone has a removal that keeps the game working, and the other version
wins with a closer removal that breaks it. This follows the decision as written: a version
with no working removal is scored by its closest broken one. It is reported, not changed.

**Kinds C and D** (corridor tempo and movement; dobutsu_shogi and drop_shogi_mini repetition;
light_cycles_3p shared_end; race_dice both_dice; tricks_mini scoring; the alternation, moving,
elimination, feeding and jumping rows of kind D). V2.3's closest removal is a larger group than
the other version's: for example, dobutsu_shogi repetition is 10,037 atoms in a 5-statement
group against 301 in a 4-statement group.

## 3. What this means

- The losses to V2.2 and C3F were examined, apart from race_dice's one invariance cell. A time
  box found no fix free of losses elsewhere.
- The 64 losses to the four oldest versions were not examined one by one. Most (kind A and
  much of C and D) come from V2.3's groups holding more than one reference rule. An older,
  finer or random grouping then has a smaller group whose removal comes closer to the rule's
  reference change. Whether a change in V2.3 can remove some of these without losing elsewhere
  is open. The sweep (`v23-sweep-3c-plan.md`) is the systematic way to look for one; a targeted
  fix would be designed only after it.
- Kind B is the scoring rule as the user chose it. Five rules are lost because the other
  version's only candidate breaks the game but changes fewer atoms.

## 4. The strict bound, as a variation (coordinator decision 2026-12-22)

"Useful removal" asks for a removal closer than the reference change's size (strict "<"). This
was rescored with "≤" from the same records, with no play (`tools/sweep3c/rescore_le.py`). The
"<" rescore reproduces the recorded totals exactly.

| against | "<" (main) W/T/L | "≤" W/T/L |
|---|---|---|
| V0 | 64/69/20 | 64/63/26 |
| V1 | 58/83/12 | 58/80/15 |
| V2.0 | 48/80/25 | 46/77/30 |
| V2.1 | 41/105/7 | 40/103/10 |
| V2.2 | 3/148/2 | 4/147/2 |
| C3F | 3/150/0 | 3/150/0 |

Six game-level verdicts change under "≤":
- five strictly better become losses: drop_shogi_mini against V1, homestead against V0 and
  V2.1, kriegtictactoe against V2.1, race_dice against V0;
- one loss becomes strictly better: peg_solitaire against V1.

"≤" counts a removal that shares nothing with the rule's change as a match, and older,
finer or random groupings have more of those. The main measure stays "<".
