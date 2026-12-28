# The last screens and fixes of V2.3 (#648, #653, 2026-12-24 and 12-25)

What was tried on the order-free version (12l) before the final freeze, what was adopted, and what was refused.
Everything here is on development games, Royal Chess and the eight new games. No test or held-out result was read.

**How to read a pair such as 3/10:** rewordings where the alternative is better / worse. A quick screen uses one seed and
205 inputs: 11 development games with their 17 rewordings, and the 7 larger originals; better or worse means by more than
0.01. The full test uses 5 seeds and all 306 rewordings; better or worse means every seed of one side above every seed of the other.

## 1. All older alternatives again (`screen_6a4ee6d.json`, `removal_of_alternatives_6a4ee6d.json`)

- 188 alternatives were run at 6a4ee6d. 35 were ahead of the method, all by small margins.
- 17 of the 35 lost a removal rule and were refused, among them label propagation (11 won, 4 lost), direct-use links off
  (12 won, 7 lost) and doubled same-definition links (7 won, 6 lost).
- The other 18 were to be run again on the final groups (cdfedd8, the same groups as the final code; `screen_cdfedd8.json`): 16 were, one has been replaced since, and Leiden, which did not finish then, was run on b5e5cbc on 2026-12-27.
  None is clearly ahead. The best means are +0.0010, `o_subject5` and `i6_slot_positions`, both 1 better, 0 worse, in light_cycles_3p `case_split`. `opt_majority_all` is 6 better, 0 worse, mean +0.0006, five of
  the six in tricks_mini; refused, since on homestead it moves the number comparison and the test for enough coins away from other rules that use them.
- An earlier screen (0d94a12) with five-seed runs is in `before_screen.json`. A tool fault had applied 11 alternatives to the wrong
  line; they were rerun.

## 2. A statement's own move comes first (`own_move_first/`)

Adopted at 6a4ee6d. Before it: `before_own_move_first.json`.

## 3. Rules that most moves share (`shared_rules/`)

The change above also split rules that belong to the whole game. Three designs, each with its rule written first:

| design | result |
|---|---|
| a family most moves share stays one group | refused: 2 of 2 reviewers against, one new game worse |
| ... and it holds everything those moves do to that fluent or helper | refused: 3 of 3 reviewers for, but one new game worse |
| ... and it is made of `next` rules | **adopted** (08bd3af): 3 of 3 for, no development or new game changes |

The last condition was added after seeing that new game's score. No development game has such a rule.

## 4. Fixes from reading Royal Chess's groups (`seven_fixes/`)

Adopted at 7a62e95 and repaired in a6a5b97, bbf45a2 and 8f5551b: the move names its subject; `noop` goes with whose turn it is; a table with
one line per piece stays whole; shared rules take in how their fluent stays; a passed-on step needs most of its rules;
groups of 30 or more are divided; a permission is linked to what carries its move out. 3 of 3 blind reviewers for them.
The table rule needed three repairs, each after a rewording of Homestead got worse (-0.032, -0.039).

Refused: dividing at 20 (2/1, one of them -0.063), 25 (changes one more game) and 40 (gains nothing); two wider `noop` rules.

## 5. Two faults of the dividing step

- It dropped statements the consensus leaves out: 8 of Royal Chess's 776 were in no group. Fixed in b25cbb4.
- It cut one definition into pairs: `kriegmnk_5_5_4` under `extract` lost 0.200. Fixed in e7a9559.

## 6. The last changes (`last_changes/`)

The first three were adopted in 02faf59 after 3 of 3 reviewers preferred them; the fourth in 18456c0:
- pieces that only one other piece uses are joined, so a board state is one group again (the reviewers' main criticism);
- a rule about any piece's move is not filed under one piece;
- a lone ending statement joins the other endings if they read the same fluent: nim 0.909 to 1.000 and 0.897 to 0.963;
- a yes-or-no fact about the whole game that is the only reader of a record joins the rules that keep it (`repeated`, `over`): 2 removal rules won
  (repetition, in both shogis), 0 lost. Its first version (245fb3d) also moved helpers about a player, and the new game spice_stalls lost 0.023:
  who is ahead left the winning rules. Its commit message wrongly said the new games were unchanged. 18456c0 corrects the rule and says so.

Refused:

| idea | quick screen | why |
|---|---|---|
| a helper goes to the group of its users, six versions | 3/10 to 14/19 | worse in every version |
| joining tables too when a group is divided | 0/2 | |
| an ending statement always joins the endings | 2/0 | loses a removal rule on montyhall |
| the readers of a record join it in any group | 1/6, 1/3, 0/3 | nim and the card game |
| an ending group is split by its ways to win | 1/8 | would separate Breakthrough's two ways to win; unstable under rewording |
| a move's number or name is its own rule if its permission depends on other facts of the position (corridor) | 1/3 on corridor's 17 rewordings | see section 8b |
| a table tied between groups is its own group | 1 better, 1 worse | made the case it was meant for worse |

`prototypes_2026-12-25.json` has all 57 prototypes; their code is in `tools/plan/v23audit/` (`smaller_tradeoffs.py`, `fixes.py`, `last_fixes.py`).
Each was written against the commit before it.

## 7. An independent review of the code

A separate AI reviewer read and tested all code written since e3e9d35. Repaired in 02faf59:
- `knows(R, p(X))`, GDL-III's keyword, was read as a term, so the link to `p` was lost. No development game uses it; three test games do.
  It was found by reading code;
- dividing read the raw statements instead of the reading the grouping used;
- `next(F)` counted as a rule for one fluent; a helper passed on by two `next` rules lost its link to the permission;
- a statement in two groups was counted once when a definition was put together; display notes named groups by old numbers.

Left as it is: a helper that is a variant of another variant gets no base. No development game or Royal Chess has one that matters.

## 7b. A second independent review (e7a9559 to 18456c0)

Another separate AI reviewer found four faults, repaired in 8c4fac2 with a test each: a move inside `or` or `not` did not name its subject; a variable under
`knows` was read by its spelling; two helpers leaving a group together could strand a statement; dividing could fail on a statement tied
between two large groups. None changes a development original, a seed-0 rewording of the 11 small games, a new game or Royal Chess.
A wider first repair (every move after `not` names the subject) lost four homestead removal rules and was refused.

## 7c. More consensus runs

64 and 128 runs were tried against the groups that change with the seed. race_dice's `stray` stays a toss-up between three groups (at that commit; the final version groups race_dice alike at seeds 0 to 4). Homestead becomes steady at
seed 1 and changes at seeds 2 and 3. So 32 runs are kept, and the deletion test is reported at five seeds.

## 7d. The "more than half" cut-offs, at a third and at two thirds

187 rewordings of the 11 small games, 18 originals, 8 new games, Royal Chess: no score changes for the share of facts at which a piece stays apart when a large
group is divided, nor for the share of a helper's rules that a passed-on step needs. A half is kept.

## 7e. When the game ends and who wins: one group (`endings/`)

**What it does.** If the same event ends the game and decides the winner, both belong to one group: "three in a row ends the game, and that player wins".
Groups that are mostly endings and share a helper become one, and take in endings that sit among the definitions they use (`join_endings`, b4eb317).

**The user decided this on 2026-12-25, against the blind reviewers.** For it:
- the Royal Chess rulebook has one rule ("A player wins immediately when they capture both ..."), and V2.3 already had one group there and in seven development games;
- of the 18 development games, the sheets have one rule in all 13 where the same event ends the game and decides the winner, and two in all 5 where the game stops
  and scores are then compared. The step follows this where a helper is shared: those five stay apart. Two of the 13, race_dice and light_cycles_3p, also stay in two groups;
- the scores below.

Against it: three blind reviewers preferred two groups in all three games they saw, 9 to 0. To a player, they said, "when it ends" and "who wins" are two rules. They saw single
games, not the rulebook or the other games. The authors' keys of five of the eight new games separate the two; there the step changes only glasshouse. Claude recommended joining.

| form | rewordings | deletion test | why changed |
|---|---|---|---|
| first (8c4fac2) | seed 0: 3 better, 2 worse, mean -0.0003 | `ending` won in 2 games | taken out (95153d4). Its commit gave a wrong count: the comparison skipped rewordings whose own groups did not change |
| every mostly-ending group that shares a helper | 5 seeds, 5 games: 12 better, 4 worse | `ending` won in 4 games | kriegmnk `share_condition` -0.031: yes-or-no facts counted against the ending |
| such facts count as endings | 12 better, 3 worse | light_cycles_3p lost `winning` and `shared_end` | they joined a group with a single ending |
| **... only with two or more endings (b4eb317)** | **12 better, 70 same, 3 worse, each under 0.007** | **`ending` won in 4 games (tictactoe, kriegtictactoe, dropthree, kriegmnk_5_5_4), none lost** | adopted |

New games: glasshouse -0.006, springdash and heralds_and_lancers better. Royal Chess: no change.

## 7f. homestead's wolves and lambs: fixed at the third attempt

"The flock stays unless sheep are bought, wolves come or lambs are born" counted as a rule about buying, so the group that pays for purchases also held wolves and
lambs. Claude saw this when reading the groups; no score showed it.
1. f415368: such a statement has no move of its own. homestead's rewordings at five seeds: 1 better, 3 worse. Taken out (c775662).
2. Moving it after the grouping, to the group that uses what else it denies: 0 better, 0 worse, but the mean fell by 0.0001. Not committed.
3. **5ddc1a7, `place_stays`:** to the one group that sets the same state fact. 0 better, 0 worse, mean +0.0002; no removal rule changes; new game springdash +0.008. Adopted.

## 7g. Dividing from fewer than 30 statements, again

drop_shogi_mini's geometry is one group of 29. Dividing from 25, 27, 28 or 29 splits it into six clean groups, but its own rewordings get worse (2 better, 4 worse, mean
-0.0035 to -0.0045), and 25 and 28 also cut Royal Chess's balance rule into number tables. 30 is kept.

## 7h. Two more faults, found by the five-seed runs

- One repair of 7b counted statements that only pass something on, so the repetition fix of section 6 did nothing in the rewordings that add them: both shogis lost
  0.015 to 0.026 on three rewordings. Repaired in fbc59fc: the two games are now 7 better, 27 the same, 0 worse against 02faf59. The quick screen has no shogi rewordings,
  and two commit messages had said that the repairs change nothing.
- An old fault of every version: a condition without arguments written `p` instead of `(p)` was not seen as a use of the helper `p`. V2.3 now reads both alike
  (nim `share_condition` 0.962 to 1.000, nim `extract` 0.963 to 0.880, still above 12k's 0.851). Older versions keep it, as frozen.

## 7i. A helper with one definition and one user: refused

The rewording `extract` moves part of a rule into a helper that only this rule uses, and the helper then drifts away: the largest losses to 12k that were left. Sending such a helper
to its only user was tried in five forms. `extract` improved, but other rewordings fell as much (6 better, 5 or 6 worse), the new game kilnyard lost 0.014, and race_dice's `stray`
moved. A stronger link between the two inside the grouping was finished on 12-26 and refused (`../unexamined/README.md`).

## 7j. Helpers go where they are used: adopted (66e8539, `helpers_with_users/`)

**What it does** (`with_their_users`). A connected set of helper definitions that the rest of its group neither uses nor serves goes, with copies of those helpers, to the one group that
holds all its users, round by round until nothing changes. In othello4 "one step in a direction" sat with the scoring; now placing and flipping discs is one group and scoring another.

**How it was found.** The user asked for one more round on every loss that was left. Fifteen trial forms (S1 to S15): one helper at a time; helpers beside the number tables they use
(tables do not count as company); chains; copies; whole definitions stay; limits of 30 and 40 statements (refused: each made more rewordings worse); connected sets; idle aliases ignored. A 16th, after adoption, asked only for most of the users, not all: othello4 `duplicate` +0.086 and
race_dice +0.008 on average, no development original changed, but the new game springdash lost 0.039. Refused.

| measured on the final form, against b4eb317 | |
|---|---|
| rewordings, 18 games, 5 seeds | 33 better, 267 the same, 6 worse, mean +0.0046 |
| deletion test, seed 0 | won: alternation (drop_shogi_mini), placement (othello4). Lost: scoring (othello4). Won before, now tied: both_dice (race_dice) |
| new games | wellbeds, pearl_divers, spice_stalls, shrineraid, heralds_and_lancers +0.015 to +0.062; kilnyard -0.019 |
| Royal Chess, seeds 0 to 2 | right pairs 6,217 / 6,192 / 6,343 to 6,299 / 6,577 / 6,432; wrong pairs 1,139 / 949 / 1,259 to 1,109 / 919 / 1,229 |
| three blind reviewers, 6 games, rule written first | **16 for it, 1 tie, 1 against** (race_dice) |
| Claude's own view, written before | for it in five games, against in race_dice |

**What it costs.** Six rewordings: race_dice `duplicate` -0.073 and `extract` -0.040, othello4 `duplicate` -0.058 and `share_condition` -0.037, breakthrough5 `duplicate` -0.022,
drop_shogi_mini `duplicate` -0.013. race_dice has a group of 43 statements. othello4's `scoring` is lost to every older version except V1 and V0, although the group is the sheet's
rule with the counting it uses: with all scoring gone, no game is left.

## 7k. A third independent review (18456c0 to 66e8539)

Another separate AI reviewer found four faults in the steps of 7e, 7f and 7j, and an older one. All are repaired in 3d447f5, each with a test: moves were made one after another, so in rare
cases the order of internal ids decided (now all at once; the larger set goes, equal ones stay); a definition could land in two groups; a statement could be left alone; some copies were missed; an
explicit `and` changed the grouping. No development original, no removal and no Royal Chess group changes. Rewordings against 66e8539, five seeds: 5 better, 2 worse, mean +0.0003.
A first repair that kept both sets whenever two clashed, and one that treated a copy with users of its own as the original, each cost copied-helper rewordings and were replaced.

## 7l. Third round on the losses, and a review of 3d447f5 (`helpers_written_twice/`)

The user asked again for a fix of every loss, without a trade-off first. In 57ee862, repaired in 1ac7fa0.
- **A helper written twice is read once.** Seed 0, 11 small games against 3d447f5: every `duplicate` cell better, 1.0 in ten games, 0.976 in othello4. Three forms were run: rules only
  (6 better, 3 worse, mean +0.0018); rules and tables (11/3, +0.0052); rules and tables, but not conditions that one rule alone states through a name (11/1, +0.0062, adopted; the
  one worse is breakthrough `extract`, -0.010). No development original and no new game has copies.
- **Royal Chess has some**, so its groups change. Rulebook agreement F at seeds 0 to 2: 0.371, 0.359, 0.357 (before 0.352, 0.367, 0.357). Blind: 2 to 1 for the new grouping.
- **A mere name for one condition is no version of another helper.** A bug: othello4 `share_condition` 0.963 to 1.0. It had been closed as a trade-off.
- **Refused:** reading through mere names before grouping (3 better, 7 worse, both shogis worse).
- **Review of 3d447f5** (a separate AI reviewer): a move held back still blocked its rival; a helper could end up away from its only user; nested `and`/`or` were not taken apart. Repaired.
  None acted on the development games the reviewer ran. 39,710 random programs on the new code: no statement lost or left alone, no dependence on order or names.

**Review of 57ee862** (another separate AI reviewer), all repaired in 1ac7fa0 with tests:
- The copies were in the groups but in no candidate, so an experiment that deletes a rule left its copy alive. The record of the setup group missed them as well.
  No development game and no new game has copies, so no result was affected.
- A copied chain of names became one name with two rules. Copies that call the original, or each other, were not found (now the coarsest classes with the same rules).
- Statements written twice were read once only if the file also had a copied helper. `p(X, X)` counted as a mere name for `p`.
- Helpers whose only users are each other followed each other or not depending on the number of other moves; now they stay.
- A statement in an exact tie is in every tied group (breakthrough has one). That is decision M102, kept.
- After it, at seed 0: `duplicate` 1.0 in all 11 small games, drop_shogi_mini `duplicate` +0.119, nothing else changes. 96 random whole games, shuffled and renamed: no difference.

## 7m. Fourth round on the losses, and a review of 1ac7fa0

- **Rejoined pieces stay smaller than the group that was divided** (`rejoined_pieces/`): adopted. `gather` had rebuilt a Royal Chess group of 43 statements from ten pieces; all three reviewers of 7l had named
  it as a fault. Now the endgame rule and the test for its positions are two groups; 3 of 3 blind reviewers for it. No original, new game or small-game rewording changes; drop_shogi_mini `extract` +0.015.
- **Review of 1ac7fa0** (a separate AI reviewer): an experiment could delete a helper and leave its copy, because guards and protection were judged name by name (`v2.OwnershipIndex`); a rule written twice
  counted as two callers; two smaller ones. Repaired. `tools/plan/v23audit/copies_check.py` writes every shared helper twice, and the whole file twice, in all 18 games: the same groups and the same
  experiments in 36 of 36 cases (`copies/`). The older versions' experiments (V2.0, V2.1, V2.2, C3F, 12k and V2.3 on 18 games, 11,843 in all) are unchanged.
- **A helper with one rule and one use read inside its user before grouping** (`within_their_user/`): refused, in two forms. race_dice `extract` +0.058 and homestead better, but the first form made both shogis worse (2 of 2
  reviewers) and the second Royal Chess (3 of 3). Moving such helpers after the grouping was tried again too: no gain, shogis -0.016.

## 7n. A review of cdfedd8 (`sound_guards/`)

- `gather` could leave small pieces apart, or undo a division, when one join would make too large a piece; it now leaves out the join that brings the most statements. A copy nothing uses could decide
  whether two names stay apart. Groups merged to an equal count lost the notes on copies. All repaired in 257967e; no group and no experiment of V2.3 on the development games changes.
- **An old bug in the deletion test, for every version:** lifting two tests that only bind each other's variable left a statement without conditions, such as `level` in othello4. Now none of them is lifted.
  Scored experiments that change on the development games: one group each of V2.2, C3F and 12k (breakthrough5) and of V1 and V2.1 (othello4). Played again (`sound_guards/`): the three breakthrough5 groups turn
  from valid to invalid; no rule is won or lost.

**Final review of 257967e, code and documents** (a separate AI reviewer): two small faults, repaired in 4706df0 (a copy of a refused guard refused others too; two pieces that use only each other stayed
apart beside a large one). No group and no scored experiment changes on the development games. In the documents: records of an older commit, seven smaller losses not listed, three outdated statements; corrected.

## 8. The morning's version against the version of 13:30 (`morning_against_current/`)

Three blind reviewers compared 6a4ee6d with b25cbb4 on Royal Chess directly: 3 of 3 for b25cbb4. One reader who did not know the versions
named all 290 different groups of eight versions. Share of statements in groups it called mixed: b25cbb4 6%, 6a4ee6d 30%,
12k 31%, V2.2 38%, V2.1 46%, V1 62%; V2.0 11%, with 60 statements in no group. Smaller groups are easier to call one thing.

The final version has 13 groups on Royal Chess that b25cbb4 did not. Three more readers named them, shuffled with 42 groups already named (same kind for 38; the other four
were rule against helper): none of the 13 is mixed. For 4706df0: 71 groups, 2 mixed, holding 28 statements (4%). Pairs of statements of
different categories in one group: 1,040 (6a4ee6d: 2,584); of the same category: 6,254 (6a4ee6d: 7,448).

## 8b. The final version against the first frozen version (`final_against_first_frozen/`)

Three blind reviewers (Sonnet, Opus, Haiku) compared 245fb3d with 12k on the nine development games whose groups differ (the final 3d447f5 differs from it by 7e, 7f and 7j),
sides balanced, no names or scores. The rule was written first. For the final version / tie / for 12k:

| game | |
|---|---|
| breakthrough, nim, homestead, peg_solitaire, dobutsu_shogi | 3 / 0 / 0 each |
| breakthrough5, drop_shogi_mini | 2 / 0 / 1 each |
| race_dice | 1 / 1 / 1 |
| corridor | 1 / 0 / 2: 12k keeps the two-square step apart from the ordinary step |
| **all** | **21 / 1 / 5** |

**Corridor was tried once more after this result.** Its two-square step needs a condition of its own (`fresh`), unlike nim's "take 1 or 2". A
general rule was built from that: a number or name in a move makes a separate rule if the permissions depend on different facts. It gives
the groups the two reviewers asked for (step 1, step 2, hold, wait) and leaves nim alone. It was refused:
- it loses the removal rule `movement`, which the final version wins against V2.2, C3F and 12k. The sheet counts both steps as one rule, so
  any grouping that separates them loses it;
- three rewordings get worse (-0.015, -0.018, -0.034), one better (+0.040), mean -0.0016 at seed 0.
So the reviewers and the reference sheet disagree here, and no grouping can satisfy both.

The first order-free version had lost the same kind of review 2 to 13 on 2026-12-23. The reviewers' objections then were used to
improve the method, so this is a check that the improvement worked, not independent evidence.

## 9. Random link weights and other algorithms on the final code

Rewordings better/worse than the final version at seed 0, quick screen, mean difference (`screen_cdfedd8.json`; three algorithms were stopped after 153 of 187 cells):

| instead of Louvain | |
|---|---|
| Leiden | 0/4 (-0.0004), no original changes (b5e5cbc, 2026-12-27); at 6a4ee6d 10/6 (+0.0014). igraph's Leiden, asked to repeat until nothing changes, never ends on peg_solitaire: 200 repeats there. With 200 repeats everywhere: 3/5, four originals change |
| label propagation | 14/7 (+0.0014) ; 13 of 18 originals change, and it had lost removal rules before (section 1), so refused |
| Infomap | 5/12 (-0.0021) |
| leading eigenvector | 11/17 (-0.0022) |
| fast greedy | 7/13 (-0.0038) |
| walktrap | 7/15 (-0.0043) |
| consensus of 16, 32 or 64 runs, share 0.9 to 1.0 | r16_t0.95 1/2 (-0.0001), r16_t1.0 1/2 (-0.0001), r32_t0.9 1/1 (+0.0001), r32_t1.0 0/2 (-0.0002), r64_t1.0 1/3 (-0.0002) |

All link weights equal: 0/5 (-0.0116), stopped after 34 cells. Each weight off, halved and doubled was screened at 6a4ee6d (section 1). As an extra, 20 random draws of all weights were planned; two were partly
run before other checks went first (102 and 170 of 187 cells): 2/11 (-0.0053) and 1/6 (-0.0006), both worse than the chosen weights.

## 10. Every loss that was left at 4706df0 (what is left now: `runs/unexamined/README.md`)

V2.3 at 4706df0 (the same groups as 66e8539 on every development original) loses 55 comparisons on 36 rules: 1 to 12k, 1 to C3F, 3 to V2.2, 4 to V2.1, 22 to V2.0, 8 to V1, 16 to V0.
One of them, othello4's scoring, is lost to C3F and 12k too.

- In 29 of the 55, the older version won with a group of one or two statements.
- In 20, its closest removal leaves a game that does not work; ours was farther away or absent.
- 9 of the 36 rules are lost only to V0, one random draw.

| game | rule | lost to | where the rule is in V2.3 |
|---|---|---|---|
| nim | ending | V2.0 (2 statements) | our group is the sheet's rule plus the two role facts; with all four gone no game is left |
| tictactoe | alternation | V0 (4 statements) | our group is most of the rule, but without it nobody can move |
| corridor | tempo | V2.1 (3 statements), V2.0 (3 statements), V1 (6 statements) | the sheet's rule cuts across three moves (step, hold, wait); each move is one group here |
| corridor | ending | V2.0 (2 statements), V0 (2 statements) | our group is the sheet's rule plus the two role facts |
| corridor | alternation | V0 (2 statements) | our group is most of the rule, but without it nobody can move |
| montyhall | opening | V2.0 (4 statements), V0 (1 statement) | our group holds the host's choice; without it the game stops |
| montyhall | switching | V2.0 (1 statement) | our group is exactly the sheet's rule; removing all of it stops the game, removing one line does not |
| kriegtictactoe | no_retry | V2.2 (1 statement), V2.0 (1 statement) | marking a square and remembering the try are one move here |
| light_cycles_3p | shared_end | V2.0 (1 statement), V1 (1 statement), V0 (2 statements) | shared and sole survival are one ending group |
| light_cycles_3p | elimination | V1 (2 statements) | dying is with the move that causes it |
| breakthrough | far_row_win | V2.1 (10 statements), V2.0 (4 statements), V1 (14 statements), V0 (6 statements) | the two ways to win are one ending group; splitting them was tried: 1 rewording better, 8 worse |
| breakthrough | no_move_loss | V0 (3 statements) | same ending group |
| tricks_mini | following_suit | V2.0 (2 statements), V0 (2 statements) | following suit is part of what makes a card playable, so it is in the play group |
| tricks_mini | scoring | V1 (6 statements) | the sheet's rule spans two scoring steps that are separate groups here |
| tricks_mini | playing | V0 (2 statements) | same play group |
| breakthrough5 | far_row_win | V2.0 (4 statements), V1 (13 statements), V0 (2 statements) | the two ways to win are one ending group |
| breakthrough5 | no_move_loss | V0 (2 statements) | same ending group |
| breakthrough5 | ordinary_movement | V0 (7 statements) | ordinary steps and captures are one move and one group |
| kriegmnk_5_5_4 | no_retry | V2.0 (1 statement), V0 (4 statements) | marking a square and remembering the try are one move here |
| kriegmnk_5_5_4 | lines | V1 (38 statements) | our group is exactly the 28 lines; the better removal takes 38 statements |
| connect_four | ending | V2.0 (5 statements) | the line test and the ending are one group |
| dobutsu_shogi | alternation | V0 (3 statements) | whose turn it is sits with what a player may do |
| peg_solitaire | ending | V2.0 (1 statement) | the ending is with the state it reads; without it the game has no score |
| peg_solitaire | jumping | V2.0 (1 statement), V1 (38 statements) | the sheet's rule includes the board's holes; those are a table here |
| race_dice | using_dice | V2.1 (3 statements) | everything about using the dice is one group of 43 |
| race_dice | both_dice | V2.0 (2 statements) | same dice group |
| race_dice | larger_die | V2.0 (2 statements) | same dice group |
| drop_shogi_mini | moving | V0 (2 statements) | all movement is one group of 30 |
| othello4 | scoring | 12k (6 statements), C3F (6 statements), V2.2 (6 statements), V2.1 (5 statements), V2.0 (3 statements) | our group is the sheet's rule with the counting it uses; without all of it no game has a score |
| othello4 | game_end | V2.0 (1 statement) | the ending is with the test it reads |
| othello4 | flipping | V0 (4 statements) | flipping is one group with placing a disc |
| homestead | loan | V2.2 (2 statements) | borrowing and repaying are two whole groups here and one rule on the sheet |
| homestead | ending | V2.0 (2 statements) | the last round is with the calendar |
| homestead | feeding | V2.0 (1 statement) | the sheet's rule is spread over the goods it uses up |
| homestead | festival | V2.0 (1 statement) | our group has 9 of its 10 statements; removing all of them breaks the game, removing one does not |
| homestead | wages | V2.0 (2 statements) | wages, tax and robbery are one group of payments |

**What was tried for these.** Most have one cause: a whole idea in one group cannot be switched off without stopping the game, where a fragment can.
A fix would make smaller groups again, which every version since V2.1 was built to avoid. Attempts, all in section 6 and `prototypes_2026-12-25.json`: endings split by ways to win
(1/8); helpers with their users, six versions (3/10 to 14/19); line tests kept with or apart from the scores (`z_end`, `z_end2`, `z_end3`: one adopted); all endings in one group (section 7e, adopted by the user: four rules won);
smaller division sizes (20: 2/1, with -0.063). General fixes that came out of it: the repetition rule (5 losses), all endings in one group, and helpers with their users (section 7j).
The causes were read off the groups by hand; they explain, and are not a measurement.

## Cautions

- About 280 alternatives and prototypes were tried on the same 18 games. Small gains may be chance.
- Royal Chess, Homestead, nim, the shogis and the new games shaped these fixes. They are not independent evidence of them.
- All reviewers are AI models of the author's family.
