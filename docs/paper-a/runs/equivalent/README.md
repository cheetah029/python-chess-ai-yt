# V2.3 on descriptions that say the same in another way (2026-12-28 and 12-29)

The user asked whether the rewording test covers descriptions that MEAN the same, with two examples: whose turn it is, as
two cases or with an `opponent` table; and what stays, as two rules or as one with `~marked`. It did not, in both
directions. Seventeen rewordings were added (`lgref/bench/meaning_rewrites.py`), and V2.3 was changed where it did badly on
them. All measurements here are on the 18 development games; Royal Chess was used to look, not to choose, except
where said. "Committed" is 5f116e0. Numbers are better/same/worse over reworded games, BCubed F1.

**These rewordings are no independent evidence on development games:** the method was improved on them.

## What was adopted

| Step | What it does | Evidence |
|---|---|---|
| `fold_values` | a rule written for one value and for all others is one rule | exact logic; the 18 games come back to their own text; no original and not Royal Chess touched; `split_keep` .979 -> 1.0 on average |
| `named_denials` | a helper that only repeats a condition of its users and denies something is the denial | exact; no original touched; breakthrough5 `named_not` .934 -> 1.0 |
| `without_sure_ranges` | a condition `index(X)` that the rules prove is not read | proof by fixpoint; race_dice 2 rules, corridor 2, Royal Chess 8; played without them, race_dice and corridor are the same games |
| `players_facts` | a fact for each player is one fact about a player | the same game whatever the facts are; no original touched; tricks_mini `value_facts` .867 -> 1.0 |
| `player_cases`, `lone_cases` | a rule about the players only is read as its two cases; "nothing to do" and "the turn passes" are one group in every wording | three readers, 2 to 1 (one clear dissent); older idea "read both as one rule" made nim's `inline` fall from 1.0 to .75 |
| `FEW` = .025 | both readings only from this share of the rules on | .01, .02: 4/75/0 against .03; .05: 5/70/4; .025: 6/34/0. Royal Chess has 0.5 % and 2.1 % of such rules |
| `agreeing`, `AGREE` = .85 | the consensus runs are combined by average agreement | see below |
| `fitting` | no move of helpers makes a group that would be divided again | Royal Chess, turn rules as cases: a group of 52 right after dividing; homestead, race_dice, drop_shogi unchanged |
| `join_endings` | what the endings rest on stays apart also where the consensus had them together | dropthree came out as 7 + 9 or as 16; of 15 originals only dropthree changes, back to the committed groups |
| `place_kept` | what simply stays, or stays unless something happens, goes with what makes it true | homestead: borrowing, repaying and hiring whole; tricks_mini; readers 3 of 3 |
| `strangers_home`, chains | helpers nothing in their group uses keep no other there | Royal Chess `holds`; homestead's storage limit, readers 3 of 3 |
| `turn_records` | a fact that never stays, made by most moves, is one rule of the game | Royal Chess: what arms the bishops, 14 rules from seven groups into one of 23 with their helpers; readers 3 of 3; no development original |
| `place_effects` | an effect that no move makes goes to its cause, unless only its own group reads it | homestead, dobutsu, drop_shogi, peg_solitaire; readers 4, 4 and 3 of 4. The exception: light_cycles_3p `inline` had lost .035 |
| players left out (`join_endings`) | the list of the players does not go along with what the endings rest on | dropthree `no_blanks` .869 -> 1.0; price: tictactoe -.005 and dropthree -.004 in `unfold_cases` |
| `one_state` | what decides a fact that only holds until the next turn and only ever forbids something is one rule with its tests | Royal Chess: when a leap makes a piece invulnerable, 10 rules from four groups; readers 3 of 3; the rulebook has a paragraph for it; no development original |
| `turn_rules`, `join_turns` | "the turn passes" and "nothing to do meanwhile" are one rule in every wording and for any number of players | see "Whose turn it is"; of the originals only othello4 changes, Royal Chess does not |
| `turn_by_table`, `one_for_both` | "it is not your turn" and "it is the other player's turn" are one condition; in a large game a rule written for each player is one rule | see "The turn in a large game"; no original touched |
| `shared_helpers` | a statement shown in two groups is deleted with neither | reviews 31 and 34: deleting one group changed the other; one helper of homestead and breakthrough's "what is not touched stays", both removals replayed: no result changes |
| `whole_endings` | when the game ends and who wins are one group if they share a helper only endings use, or if only two groups of nothing but endings are left | race_dice: 2 + 4 statements become one group of 6, the sheet's rule `winning` has five of them; removal unchanged; no other original |
| ranges after folding | a rule read from its cases does not repeat what it says of a variable | light_cycles_3p `value_facts` .907 -> 1.0 |

## The share of agreement

One rule changed in an equivalent way, up to six times a game, raw clusters of ten development games: chains of pairs
together in .95 of the runs (until now) stay .964 alike, average agreement at .6 .977. On whole groupings: .65 to .8 lost
three rewordings of dropthree (the cause was `join_endings`, repaired); .7: 31/182/9; .85: 27/165/18 on a slightly other set
of rewordings, of which two were repaired. .85 was taken over .7 although it is no better on the development games:
in Royal Chess it keeps three groups that 3 of 3 blind readers preferred and .7 loses. .9 gives the same there.

## Royal Chess and small changes

Final groups that change when one rule is written in another way (the committed version / the new one at .7 / at .85):

| Change | committed | .7 | .85 |
|---|---|---|---|
| the two turn rules as cases | 15 of 72 | 11 of 70 | 17 of 71 |
| four other edits | 7, 7, 2, 8 | 5, 3, 3, 2 | 6, 4, 2, 3 |
| nothing but the random seed | 5 | 3 | - |

The committed version was more fragile than had been known. Three causes were found: the chains of the consensus; a
fluent that is "infrastructure" from 8 % of the statements on (`control` has 59 readers under a limit of 61, and two more take
1,261 links away); and helpers that made large groups again. The second was not solved by calming the
clustering (17 groups still changed); it was solved by reading the rules alike, see "The turn in a large game".

## The shares in `turn_records` and `one_state`

Every call of the two steps was repeated with other values (seed 0): .25, .33, .4, .5, .6, .67, .75 and .9 for each share, 1 to 6 moves,
and more than 0 to 3 helpers. On the 18 development games no value changes anything, so they cannot choose one. On Royal Chess:

| Value | in use | same result with | what changes outside |
|---|---|---|---|
| `turn_records`: share of the game's moves that make the fact | more than .5 | .33 to .75 | .25: three more rules are taken; .9: none is |
| `turn_records`: share of those moves that start from the fact | less than .5 | .33 to .9 | .25: no rule is taken |
| `turn_records`: number of moves (`FAMILY_MOVES`) | 3 | 1 to 6 | - |
| `one_state`: a helper stays where this share of its users is | more than .5 | .5 to .9 | .4 and less: the step does nothing |
| `one_state`: number of helpers | 2 or more | 1 or more | 3 or more: the step does nothing |

.5, "more than half", is the majority every other placing step uses. For `one_state` it is the lowest tested value that works.

**The numbers in `join_turns` and `whole_endings`** were varied in the same way on the 18 development games in every rewording by meaning, the eight new games and Royal Chess: how many statements must stay
with the endings when the turn rules leave them (more than 0, 1, 2, 3; in use: 1), of how many rules a helper of the endings may consist (1, 2, 3, any; in use: 1), how many groups of endings must be left (2, 3, any; in use: 2) and how many
endings one of them may have (none, 1, 2, 3, any; in use since review 34: any). Only "more than 3" changes anything, in othello4 `turn_denied`. So these games cannot choose the numbers; they are the narrowest that do what the step is for, on the hand-made games of the
tests. The numbers of the last step were varied too. How many variables a turn change may have for the proof (`one_has_the_turn`; in use: 4):
2, 3 and 6 give the same, 1 is too few everywhere. The share below which rules for each player are read as one (`FEW`, .025) for this step alone: 0, .01, .02 and .03 give the same, .05 changes othello4 `value_facts`, .1 the originals of
breakthrough, breakthrough5 and othello4.

## Whose turn it is

The last round was first run without two standing checks: the eight new games (`runs/sweep_3c/new_games`) and the removals at other seeds. When they were run,
two of the new games (shrineraid, heralds_and_lancers) had "the turn passes" alone in a group. Cause: "nothing to do when it is not
your turn" is written there as one rule, `legal(P,noop) :- role(P) & ~true(control(P))`; it stood with the list of the players, and the turn change, whose table had been read away, had
no company left. All two-player development games write a rule for each player instead, and no rewording changed that. So
two rewordings were added first, `turn_denied` and `turn_table` (ten games have them), then the method was repaired. Means, seed 0:

| V2.3 at b407c61 | V2.3 now | 5f116e0 | V2.2 | V2.1 | V2.0 |
|---|---|---|---|---|---|
| .9641 | 1.0000 | .9475 | .9266 | .9140 | .9919 |

A group of one statement: at b407c61 in 2 of 20 cells, now in 1, V2.0 in 20 of 20. The one is corridor's turn change written as one rule: it stands alone in the original too, there as two statements, since corridor has no
"nothing to do".

The eight new games, mean F1 against their authors' keys, five seeds: 5f116e0 .5802, now .5832. Lower: springdash -.012 and kilnyard -.007, where the table of the two players
stands alone, as it does in othello4 in every version (several rules share it); wellbeds -.023 (see "The turn in a large game"). A rule that sends the table to the turn change was refused: its place would then
depend on how the turn change is written. These games have been development evidence since they were first used so.

**The first two reviews, and any number of players.** The first form of the step went by where the rules stood. Review 25 showed that it joined a fire that breaks out with a move
for selling, that it tore the turn apart where who wins depends on it, and that with three players it depended on the wording. It was
rebuilt on what the rules say (`turn_rules`). Review 26 then found a move with an effect, digging for gold when it is not your turn, taken for "nothing to do", and
one branch that worked only if a single rule passes the turn. Both are repaired. The user asked whether games with more than two players are needed: four small
games (`race`, `mark`, `hand`, `pile_last`) with 2, 3 and 4 players, the turn in a circle, in every combination of 2 or 3 ways to pass the turn and 4 ways to say "nothing to do",
112 in all: the turn is one group in each, and the rest is grouped alike (one of them is in the tests). In about 80 random games of the reviewer the step makes the grouping depend less on the
wording in about 14 and more in one, which has two separate turn facts.

**The turn in a large game.** In a game as large as Royal Chess rules about the players are too few to be read as their cases (`FEW`), so the general rule stayed as written, and an author who writes it for each player
changed 17 of 70 groups. Three attempts to calm the clustering had failed (below); that the reading could go the other way had not been tried, and was noticed only when the last losses were gone through before the question of the freeze.
Now rules written for each player are read as the one rule with the game's own table where there are few (`one_for_both`), and "not P's turn" is read as "the other player's turn" where two play and
the rules prove that exactly one has the turn (`turn_by_table`). Royal Chess, really rewritten, groups of 70 that change:

| the two turn rules | before | now |
|---|---|---|
| a rule for each player | 17 | 0 |
| "nothing to do" as `role(P) & ~true(control(P))` | - | 0 |
| both rules so | - | 0 |
| both with `distinct` in place of the table | - | 0 |
| the table the other way round | - | 0 |

With `turn_by_table` left out, the second to fourth change 7, 9 and 10 groups. Random games of review 26 with two players, the turn and "nothing to do" in 12 wordings, the table of the players left out of the comparison: 117 of 120 games are grouped alike in all, before 20 of 120. In the other three only the wording
that never uses the table differs. No original is touched. In the proof one thing is taken for granted: that a condition of the turn change on what was moved, which shares no variable with the turn, is always fulfilled.

Reviews 27 to 31 found eight serious faults in the first forms of these steps, all in what happens around "nothing to do"; review 32 found none. "Nothing to do" was read alike everywhere, but often stood with another small move, such as swimming when one's boat has sunk, and could not leave it. Now it
always leaves for the turn change; moves that nothing else held together part, and each goes to the one group with a definition it cannot do without ("there is no square where P can place"), or to the one group that changes a fact it reads, or stands alone. A condition that could
stand in the rule itself moves nothing, whether it has a name or not (8 of 9 pairs of games had differed). And between 40 and 79 rules the wording still
mattered, because two steps counted "few" differently. Measured on the reviewers' random games, whose rules are known:

| games | | f441b92 | now |
|---|---|---|---|
| 45 of review 27 | agreement, pair F1 | .72 | .83 |
| | "nothing to do" stands with the turn | 72% | 100% |
| | rules alone in a game | .41 | .27 |
| 43 of review 28, each with a move that has no single place | agreement, pair F1 | .63 | .74 |
| | "nothing to do" stands with the turn | 51% | 100% |
| | rules alone in a game | .40 | 1.02 |

The price is in the last line: a move that belongs nowhere stands alone. No original and none of the eight new games has a group of one for it. A game without a table of the two players is read as the cases at every size: up to nine readings before, now one, tried from 20 to
125 rules.

One original changes, othello4: its four turn rules are now exactly the rule `alternation` of its sheet, and "pass if you cannot place" stands with "nobody can place: the game is over", which defines what it asks. V2.3 now wins `alternation` and `game_end` at the removal. Blind readers
judged it twice, by a rule written first. With pass still among the 17 rules of placing: two of three preferred it to 5f116e0, and all three objected to the place of pass. The last form: two of three (Sonnet and Opus prefer it, Haiku the old one; all of medium confidence). What
they object to now is that forced pass and end of the game are two rules, linked by what both ask. shrineraid .635 -> .648. wellbeds .568 -> .545: its old score hung on one wording; written as cases or with the table the version
before had .541 as well.

**A turn told through helpers (2026-12-30).** The first complete run after these changes showed a loss they had made: othello4 fell from 1.0 to .969 in five of the project's own rewordings, whose turn is told through helpers, once below V2.2. The step had
read the rules as they are written; now it takes them as the method understands them, and a statement that only hands something on goes along (`followed`). All five are 1.0 again. The reviews had tried wordings of the turn, not these rewordings; the table found it. Two readings were added: a rule
that repeats one case of a name says nothing new (`holds(day)` beside `holds(F) :- true(F)`), and what a word for `true` is asked of is a fact. Random games told through helpers, 45, agreement with their own groups:

| Rewording | f441b92 | before this repair | now |
|---|---|---|---|
| `next_helper` | .94 | .89 | .98 |
| `legal_helper` | .93 | .89 | .98 |
| `successor_relation` | .93 | .88 | .97 |
| `guarded_successor` | .92 | .87 | .96 |
| `keyword_reads` | .83 | .78 | .96 |

Review 33 of this change found nothing serious. Its one moderate fault, a name for the player to move told through another word for `true`, is repaired (40 random games: .92 -> .98).

Not seen: a turn told through longer chains of names, two separate turns, a turn that something else decides (that is a rule of its own). Not exact: games whose only move has no effect.

**Of the 55 scored games three have three players (light_cycles_3p, tricks_mini, russiancards) and none has more.** The sets were not changed. The results are mostly evidence about one and two players.

## Rule removal

All 18 development games, seed 0, rules won / lost by V2.3: against 5f116e0 **6 / 0** (tictactoe, nim and othello4 `alternation`, othello4 `game_end`, homestead `woodcutter`, peg_solitaire `ending`).

| against | seed 0 | 1 | 2 | 3 | 4 | 5f116e0 at seed 0 |
|---|---|---|---|---|---|---|
| V2.2 | 26 / 3 | 26 / 4 | 25 / 4 | 26 / 3 | 25 / 2 | 20 / 3 |
| C3F | 26 / 1 | 25 / 2 | 24 / 2 | 25 / 2 | 25 / 1 | 20 / 1 |
| 12k | 23 / 1 | 22 / 2 | 21 / 2 | 22 / 2 | 22 / 1 | 17 / 1 |
| V2.1 | 58 / 3 | 58 / 4 | 56 / 4 | 58 / 4 | 56 / 4 | 53 / 3 |
| V2.0 | 60 / 16 | 60 / 16 | 60 / 16 | 59 / 18 | 60 / 16 | 57 / 17 |
| V1 | 69 / 8 | 68 / 8 | 69 / 8 | 69 / 8 | 69 / 8 | 65 / 8 |
| V0 | 77 / 12 | | | | | 73 / 14 |

The rules lost to V2.2, C3F and 12k are the ones lost before: homestead `loan`, race_dice `both_dice`, kriegtictactoe `no_retry`, and at other seeds dropthree `lines`. V2.3's groups depend on the
seed on homestead only (seeds 1, 3 and 4: what a hired hand adds stands alone instead of with the wood).

## What was tried and refused

| Idea | Why refused |
|---|---|
| reading the players' two cases as one rule (`either_player`) | nim `inline` 1.0 -> .752 |
| a smooth rule for the resolution instead of the .03 limit | 10 losses on six small games; nothing calmer on development games |
| 128 consensus runs instead of 32 | no gain on eight games |
| links that fade out below the infrastructure limit | against no fading 5/200/11, race_dice up to -.064 |
| the infrastructure limit in the widest gap of the reader counts | breakthrough5 four times about -.04, one gain |
| a limit of its own for each run, .07 to .09 | Royal Chess: ordinary edits .94-.96 alike instead of .98-.99 |
| the old rule inside `divide` only | no effect |
| a copied helper goes to its own users instead of staying with its original | tears copies apart in 3 of 9 games as soon as a definition is written twice (`duplicate`); no original gains |
| the turn rules left out of the sorting, as a group known beforehand | five originals change; nim: "the player to move wins" goes to the taking, agreement with its sheet .590 -> .528; harder random games .707 against .742 |
| a second sorting without the turn, asked only where "nothing to do" had drawn other rules to itself | harder random games .698 against .742; shrineraid .635 against .648; a name for a condition changes 4 of 30 pairs against 3 |
| parting every group of endings and what they rest on | splits only tables off; changes four originals |

## Reviews and readers

Thirteen adversarial reviews (22 to 34) attacked the new steps; the last three found nothing serious, the last of them on the whole change with 34 games of other kinds and 475 texts: no crash, no lost statement, no effect of order or names. It found that
`fold_values` made every subset of the special cases of one rule (12 cases 30 seconds, 20 half a day), repaired, 40 cases .01 seconds. All faults they called serious are repaired, each
with its example as a test (`lgref/tests/test_v23_readings.py`). Reviews 25 and 26 are described under "Whose turn it is". The third found that paying and earning left their moves when a game names its
subtraction as a helper; `turn_records` had the same gap, which the first two had missed. Random games searched again after the first two rounds of repairs: 86 and 66,
no statement lost, no effect of order or names. Blind readers (Opus, Sonnet, Haiku; the rule written first): first round, new
preferred in 6, 6 and 5 of 10 changed places, four lost to all three and repaired; second round 6, 6 and 5 of 6; third
round 4, 4 and 3 of 4. Haiku prefers Royal Chess's old endgame groups in both rounds. In Opus's second packet the new
grouping happened to be B in all six items; the other packets were mixed.

**All of Royal Chess read again** (12-29; three readers, whole groupings side by side, X and Y drawn per reader): 3 of 3 prefer the new version to 5f116e0 (marks 7, 8, 7 against 6,
6, 5). Groups called mixed by two or three: 4 of 71 against 11 of 72. The fourth, the knight's move with what makes it invulnerable, was repaired after that (`one_state`; a short round, 3 of 3 for it, no group
called mixed). The final groupings were read as a whole on 12-30, see "The last pass before the freeze".

## The last pass before the freeze (2026-12-30)

The user asked for one more look at everything instead of the freeze. What had never been run on this version:

- **All rewordings on the eight new games**, seed 0, 178 reworded games, agreement of each version with its own groups: V2.3 0.981 (123 exact), 5f116e0 0.976 (110), V2.2 0.912 (40). No crash, no lost statement. One game is less stable than on 28 December, wellbeds 0.965 for 0.980: whether the four
  rules for neighbouring squares join the rules that use them is a close call of the 32 runs, which the seed tips too.
- **Two rewordings one after the other**, ten development games, 135 pairs: .978 for both versions. The weakest, light_cycles_3p with `case_split` and then `legal_helper`, is .67 in both: four rules, one for each direction, each through a helper, are not folded back.
- **The older versions on the final code**: 280 cases (8 games, 5 texts, 7 methods), groups and removal candidates the same as with the code of 5f116e0.
- **Royal Chess, the final 70 groups read as a whole**, by three blind readers who saw no other sorting: marks 8 (Opus), 7 (Sonnet), 5 (Haiku), 59, 55 and 54 groups called clean. Nine groups are mixed for two of the three, none for all: three with a copy of a helper, `legal` shown in the endgame and in the repetition
  rule (an exact tie), two moves that keep a stray rule about remembering captured pieces, that record with the choice of promotion forms, and the boulder's three memories. This is a stricter question than the side-by-side reading below, where 4 of 71 were mixed. The author's own mark, given before the answers and not blind: 8.

## Known limits

- A rule `next(F) :- true(F) & ~gone(F)`, which may set any fact, switches the turn steps off: nothing is then proved about the turn.
- Games of fewer than 17 statements are sensitive to rewording: F1 .63 to .81 in single cases.
- One table of 120 facts makes grouping slow: 82 seconds for 174 statements (53 at 5f116e0).

- homestead `fold_table` (.75 to .77): sixteen rules for ten moves become one statement with a table; it has no single right place.
- Rewordings that write helpers out still cost dobutsu and drop_shogi up to .031.
- homestead: how goods are kept stands with how fruit ripens.
- Royal Chess: three groups of four statements stay mixed for two of three readers. Each holds two helpers that are word for word the same under two names (`friend_at` and `jumped_is_friend_or_boulder`, `enemy_at` and
  `jumped_is_enemy`, `sweep_path` and `los_orth_ray`). The method reads such copies as one definition, because a game may write a definition once or twice. The readers were not told that they are the same.
- Two moves that share a named condition can be sorted otherwise than with the condition written out (3 of 30 hand-made pairs, with or without a rule for "nothing to do").
- drop_shogi_mini `case_split` -.028 against 5f116e0, .008 of it from the last changes: the table of the two players goes with the turn there.
- `legal` handed on twice, two moves of doing nothing under one name, and other longer chains of names can part "nothing to do" from the turn.
- `one_state`, `turn_records` and `fitting` rest on Royal Chess alone.
- Royal Chess: eight conditions that only repeat what a variable can be, left out: 3 of 70 groups change.
- othello4 `table_distinct` -.054 against V2.2: traced (two rules leave the placing rule), not repaired.
- Over all rewordings by meaning V2.0's mean is as high as V2.3's (.9881, .9889); V2.3 is better in 48 games and worse in 24. V2.0 is better at `fold_table` above all. A mean near 1 says only that a version
  groups the two texts alike, not that the groups are good: V2.0 loses the rule removal 16 to 60.

## The final table

One complete run on one commit, 8b2ef3b1: 20 rewordings of form, five seeds, and the rewordings by meaning, seed 0. Written by `tools/plan/equivalent/table.py` from
`rows.json`. Of the seventeen rewordings by meaning, `drop_ranges` finds nothing to do in the development games, so sixteen are listed. Earlier tables of these two
days were put together from partial runs, and one loss was hidden so for some hours (light_cycles_3p `inline`).

**The gain is in `fold_table`, `split_keep` and the rewordings by meaning.** On the 17 rewordings declared for the experiments (306 cells) the new version and 5f116e0 are level: 6 clearly better,
292 no clear difference, 8 clearly worse, mean .9946 and .9943. Against the older versions there: V2.2 192 / 114 / 0 (+.0771), C3F 85 / 221 / 0 (+.0270), 12k 85 / 221 / 0 (+.0269);
5f116e0 had 192 / 114 / 0, 87 / 219 / 0 and 87 / 219 / 0. "Clearly" is the rule of the experiments; the table below counts every difference.

V2.3 at 8b2ef3b1 against 5f116e0, mean of seeds 0 to 4

| Rewording | better | same | worse | V2.3 | committed |
|---|---|---|---|---|---|
| case_split | 2 | 14 | 2 | 0.9853 | 0.9858 |
| duplicate | 0 | 18 | 0 | 1.0000 | 1.0000 |
| extract | 1 | 16 | 1 | 0.9984 | 0.9981 |
| fold_table | 12 | 5 | 1 | 0.9590 | 0.9359 |
| guarded_successor | 1 | 16 | 1 | 0.9997 | 0.9997 |
| implied_legal | 0 | 18 | 0 | 1.0000 | 1.0000 |
| inline | 1 | 14 | 3 | 0.9794 | 0.9808 |
| keyword_reads | 0 | 18 | 0 | 1.0000 | 1.0000 |
| legal_helper | 0 | 18 | 0 | 1.0000 | 1.0000 |
| next_helper | 0 | 17 | 1 | 0.9999 | 1.0000 |
| permute | 0 | 18 | 0 | 1.0000 | 1.0000 |
| permute_does | 0 | 18 | 0 | 1.0000 | 1.0000 |
| reorder | 0 | 18 | 0 | 1.0000 | 1.0000 |
| scramble | 0 | 18 | 0 | 1.0000 | 1.0000 |
| share_condition | 0 | 18 | 0 | 1.0000 | 1.0000 |
| split_keep | 12 | 6 | 0 | 1.0000 | 0.9787 |
| split_roles | 1 | 15 | 2 | 0.9919 | 0.9914 |
| successor_block | 0 | 18 | 0 | 1.0000 | 1.0000 |
| successor_relation | 1 | 16 | 1 | 0.9997 | 0.9997 |
| unfold_cases | 4 | 9 | 5 | 0.9453 | 0.9389 |
| all | 35 | 308 | 17 | 0.9929 | 0.9905 |

Rewordings by meaning, seed 0 (better/same/worse for V2.3)

| Rewording | games | V2.3 | V2.2 | V2.1 | V2.0 | against V2.2 | V2.1 | V2.0 |
|---|---|---|---|---|---|---|---|---|
| add_ranges | 10 | 0.9976 | 0.9420 | 0.8976 | 0.9913 | 9/0/1 | 10/0/0 | 4/5/1 |
| distinct_table | 7 | 0.9992 | 0.9853 | 0.9763 | 0.9981 | 2/4/1 | 4/3/0 | 1/6/0 |
| fold_table | 15 | 0.9506 | 0.9013 | 0.8927 | 0.9779 | 12/1/2 | 14/0/1 | 2/5/8 |
| merge_keep | 3 | 1.0000 | 1.0000 | 0.9800 | 0.9981 | 0/3/0 | 2/1/0 | 1/2/0 |
| named_not | 12 | 0.9930 | 0.9562 | 0.9459 | 0.9847 | 7/4/1 | 11/0/1 | 11/0/1 |
| no_blanks | 5 | 0.9971 | 0.9661 | 0.9448 | 0.9956 | 3/1/1 | 5/0/0 | 1/3/1 |
| reverse_facts | 16 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0/16/0 | 0/16/0 | 0/16/0 |
| reverse_moves | 12 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0/12/0 | 0/12/0 | 0/12/0 |
| split_keep | 17 | 1.0000 | 0.9705 | 0.9562 | 0.9940 | 12/5/0 | 9/8/0 | 6/11/0 |
| split_roles | 10 | 0.9855 | 0.9426 | 0.9274 | 0.9873 | 9/1/0 | 9/1/0 | 2/4/4 |
| spread_keep | 3 | 0.9837 | 0.9784 | 0.9683 | 0.9940 | 3/0/0 | 1/1/1 | 0/1/2 |
| table_distinct | 7 | 0.9765 | 0.9634 | 0.9620 | 0.9915 | 6/0/1 | 6/0/1 | 2/3/2 |
| touch_keep | 3 | 1.0000 | 0.9723 | 0.9398 | 0.9838 | 1/2/0 | 2/1/0 | 3/0/0 |
| turn_denied | 10 | 1.0000 | 0.9213 | 0.9090 | 0.9906 | 10/0/0 | 10/0/0 | 3/7/0 |
| turn_table | 10 | 1.0000 | 0.9319 | 0.9190 | 0.9933 | 10/0/0 | 10/0/0 | 2/8/0 |
| value_facts | 17 | 0.9695 | 0.8979 | 0.8548 | 0.9584 | 13/3/1 | 16/1/0 | 10/2/5 |
| all | 157 | 0.9889 | 0.9520 | 0.9364 | 0.9881 | 97/52/8 | 109/44/4 | 48/85/24 |
