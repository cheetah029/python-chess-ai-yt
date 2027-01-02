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
| `FEW` = .025 | a rule about the players only is read as its cases only from this share of the rules on (until 12-30 also for `without_sure_ranges`) | .01, .02: 4/75/0 against .03; .05: 5/70/4; .025: 6/34/0. Royal Chess has 0.5 % and 2.1 % of such rules |
| `agreeing`, `AGREE` = .85 | the consensus runs are combined by average agreement | see below |
| `fitting` | no move of helpers makes a group that would be divided again | Royal Chess, turn rules as cases: a group of 52 right after dividing; homestead, race_dice, drop_shogi unchanged |
| `join_endings` | what the endings rest on stays apart also where the consensus had them together | dropthree came out as 7 + 9 or as 16; of 15 originals only dropthree changes, back to the committed groups |
| `place_kept` | what simply stays, or stays unless something happens, goes with what makes it true | homestead: borrowing, repaying and hiring whole; tricks_mini; readers 3 of 3 |
| `strangers_home`, chains | helpers nothing in their group uses keep no other there | Royal Chess `holds`; homestead's storage limit, readers 3 of 3 |
| `turn_records` | a fact that never stays, made by most moves, is one rule of the game | Royal Chess: what arms the bishops, 14 rules from seven groups into one of 23 with their helpers; readers 3 of 3; no development original |
| `place_effects` | an effect that no move makes goes to its cause, unless only its own group reads it | homestead, dobutsu, drop_shogi, peg_solitaire; readers 4, 4 and 3 of 4. The exception: light_cycles_3p `inline` had lost .035 |
| players left out (`join_endings`) | the list of the players does not go along with what the endings rest on | dropthree `no_blanks` .869 -> 1.0; price: tictactoe -.005 and dropthree -.004 in `unfold_cases` |
| `one_state` | what decides a fact that only holds until the next turn and only ever forbids something is one rule with its tests | Royal Chess: when a leap makes a piece invulnerable, 10 rules from four groups; readers 3 of 3; the rulebook has a paragraph for it; no development original |
| `turn_rules`, `join_turns` | "the turn passes" and "nothing to do meanwhile" are one rule, for any number of players, in every wording of the turn that the reviews tried but those under "Known limits" | see "Whose turn it is"; of the originals only othello4 changes, Royal Chess does not |
| `turn_by_table`, `one_for_both` | "it is not your turn" and "it is the other player's turn" are one condition; in a large game a rule written for each player is one rule | see "The turn in a large game"; no original touched |
| `shared_helpers` | a statement shown in two groups is deleted with neither | reviews 31 and 34: deleting one group changed the other; one helper of homestead and breakthrough's "what is not touched stays", both removals replayed: no result changes |
| `whole_endings` | when the game ends and who wins are one group if they share a helper only endings use, or if only two groups of nothing but endings are left | race_dice: 2 + 4 statements become one group of 6, the sheet's rule `winning` has five of them; removal unchanged; no other original |
| `one_per_memory`, `records_home` (12-30) | a group that only keeps several facts is one group for each; a fact most moves record alike is one rule | the user on Royal Chess's boulder: first move, last square and cooldown are three rules; readers 3 of 3; no development original |
| `bans_apart` (12-30) | what was moved, noted only in some case and only to forbid it later, is a rule of its own (a square that turned out to be taken). What every such move does stays with it: a stone that is taken is gone | "no retry" of both Kriegspiel games, as on their sheets: two rules won at the removal; nothing lost |
| plain bans in `one_state` (12-30) | a ban that several moves leave behind for one turn is one rule | Royal Chess: the freeze after manipulation; no development original |
| `without_sure_ranges`, always (12-30) | no limit any more | Royal Chess: leaving such conditions out changes no group (before: 3); the endgame's three groups become eight, which readers prefer 3 of 3; no development original |
| `won_as_it_ends` (12-31) | an ending on the very condition that wins the game stands with who wins, also if the clock had taken it | an escape room and a maze (`maze1p`, 15 wordings); no original |
| `endings_meet` (12-31) | endings go to the endings, with the helpers only they use (one that is a group of its own, told by several rules, stays one), also from the group of what they ask; not the ending a clock brings where it stood apart, nor if a single rule would be left; endings that stand together with a clock stay together (review 43) | 500 random games: apart in 147 before, in none after; in the 650 of review 44, with more clocks and names, 37, now 19; no original |
| `keeps_home`, `nobody_alone` (12-31) | what stays stands with what changes it, not with the ending that reads it; two rules that set each other, or a definition alone, are no group of one | an auction in four wordings, a treasure hunt in six; no original |
| `tables_leave` (12-31) | a table that nothing in the group of the endings asks leaves it | a game of heaps (nine lines of subtraction); no original |
| `two_moves` (12-31) | a rule that asks two moves stands with the move the rest of its fact stands with (two such rules of one fact do not change places): "go as many squares as the die shows" with going, not with the throw | 16 of 22 random race games; no original |
| `endings_again` (12-30) | endings meet once the definition both rest on has found its place | drop_shogi_mini `inline` .935 -> .968; no original |
| `definition_home` (12-30) | a split definition comes together where everything that uses it is; not the bookkeeping of the moves, also through a helper, nor what each move leaves behind | tricks_mini `inplay`; removal unchanged; no other original |
| `shared_by_two` (12-30) | a helper two other groups use equally often does not stay where it happens to stand: a group of its own, or, as one statement, with the smaller of the two, helpers not counted; it stays if a statement asks it together with a neighbour of it and the smaller group has a rule of its own (shrineraid, a new game: .643 without this, .648 with it) | Royal Chess: the choice of promotion form, `turn_made`, the two groups 3 of 3 readers called mixed; no development original |
| `settled` (12-30) | a last look: a widely used definition and its copies are a group for each name (12-31; on 12-30 a copy went to the one group that asks it); a rule that two bans need equally stands alone; a table leaves a single rule or definition if two other groups need it | Royal Chess: 0 groups mixed for two of three readers (6 before 12-30); no development original; helpers written twice change nothing in 18 games |
| `turns_apart` (12-30) | whose turn it is, where the move or the position decides who is next, is one group with "nothing to do" and what only they use | extra-turn Nim in 96 wordings alike (before .78 to 1.0); race_dice towards its sheet; 750 random turn games: torn in 135 before 12-31, in none now |
| `moves_as_turn` (12-30) | in plain alternation "who made a move" is read as "whose turn it was" | `turn_by_action`, `turn_said`, `turn_by_noop`: 1.0 in 12 games; no original |
| `fold_cases` with `values_of` (12-30) | a rule about a move written for each value is one rule also where the game does not list the values | `each_value`: tictactoe .884, dropthree .861 to 1.0; no original |
| `carried` (12-30) | an effect and the one helper that says when it happens are one rule | the steps above had cost `next_helper` .006 to .050 in four games; all exact again |
| `never_kept` (12-30) | a fact that is always gone is not kept by "whatever is not gone stays" | hand-made example .816 -> 1.0 |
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

A group of one statement: at b407c61 in 2 of 20 cells, now in 1, V2.0 in 20 of 20. The one is corridor's turn change written as one rule: it stands alone in the original too, there as two statements. (Corrected on 12-31: corridor does have a "nothing to do", `wait`. It did not count, because three
rules say what stays while a player waits. Since 12-31 it stands with the turn change.)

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

**On 67218d74, all 18 development games, seed 0, rules won / lost by V2.3:** 5f116e0 **9 / 1** (won: tictactoe, nim and othello4 `alternation`, othello4 `game_end`, homestead `woodcutter`, peg_solitaire `ending`,
`no_retry` in both Kriegspiel games, corridor `alternation`; lost: corridor `tempo`), V2.2 **28 / 3** (lost: homestead `loan`, race_dice `both_dice`, corridor `tempo`), C3F **28 / 2**, 12k **25 / 2** (both `both_dice` and `tempo`), V2.1 61 / 3, V2.0 63 / 14, V1 72 / 8, V0 78 / 11.

What decides `loan` and `both_dice` (12-30; `tempo` is under "Known limits"): for `loan` the reference only forbids the two moves, so removing the whole rule counts its stored marks as damage (251,898); V2.2 wins with a fragment of two statements (5,045). A trial
version whose group was exactly the loan lost it as well. For `both_dice`, 653 effects, V2.2's best removal misses 553 and V2.3's 633, one stray statement each: no version finds the rule.

Five seeds, on the final code (only homestead's groups depend on the seed, at 1, 3 and 4):

| against | seed 0 | 1 | 2 | 3 | 4 | 5f116e0 at seed 0 |
|---|---|---|---|---|---|---|
| V2.2 | 28 / 3 | 28 / 4 | 27 / 4 | 28 / 3 | 27 / 2 | 20 / 3 |
| C3F | 28 / 2 | 27 / 3 | 26 / 3 | 27 / 3 | 27 / 2 | 20 / 1 |
| 12k | 25 / 2 | 24 / 3 | 23 / 3 | 24 / 3 | 24 / 2 | 17 / 1 |
| V2.1 | 61 / 3 | 61 / 4 | 59 / 4 | 61 / 4 | 59 / 4 | 53 / 3 |
| V2.0 | 63 / 14 | 63 / 14 | 63 / 14 | 62 / 16 | 63 / 14 | 57 / 17 |
| V1 | 72 / 8 | 71 / 8 | 72 / 8 | 72 / 8 | 72 / 8 | 65 / 8 |
| V0 | 78 / 11 | | | | | 73 / 14 |

The rules lost to V2.2, C3F and 12k at any seed: homestead `loan`, race_dice `both_dice` and, at seeds 1 to 4, dropthree `lines`.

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

Thirteen adversarial reviews (22 to 34) attacked the steps of up to 12-29; the last three of these found nothing serious, the last of them on the whole change with 34 games of other kinds and 475 texts: no crash, no lost statement, no effect of order or names. It found that
`fold_values` made every subset of the special cases of one rule (12 cases 30 seconds, 20 half a day), repaired, 40 cases .01 seconds. All faults they called serious are repaired, each
with its example as a test (`lgref/tests/test_v23_readings.py`). Reviews 25 and 26 are described under "Whose turn it is". The third found that paying and earning left their moves when a game names its
subtraction as a helper; `turn_records` had the same gap, which the first two had missed. Random games searched again after the first two rounds of repairs: 86 and 66,
no statement lost, no effect of order or names. Blind readers (Opus, Sonnet, Haiku; the rule written first): first round, new
preferred in 6, 6 and 5 of 10 changed places, four lost to all three and repaired; second round 6, 6 and 5 of 6; third
round 4, 4 and 3 of 4. Haiku prefers Royal Chess's old endgame groups in both rounds. In Opus's second packet the new
grouping happened to be B in all six items; the other packets were mixed.

**Reviews 38 to 47 (12-30 to 01-01) did find serious faults, reviews 48 and 49 only moderate ones, and reviews 50 and 51 old serious ones, two of which stay as limits**, in games of kinds that the earlier ones had not written: bonus turns, turns after a phase, turns of a side, clocks, remembered facts, turns after a deal or a toss (reviews 46 and 47, which also found a crash each). Each fault is repaired with the
reviewer's game as a test, or listed under "Known limits" (M192 to M205 in the list of decisions). None of them changed a group of Royal Chess, and few a development game.

**All of Royal Chess read again** (12-29; three readers, whole groupings side by side, X and Y drawn per reader): 3 of 3 prefer the new version to 5f116e0 (marks 7, 8, 7 against 6,
6, 5). Groups called mixed by two or three: 4 of 71 against 11 of 72. The fourth, the knight's move with what makes it invulnerable, was repaired after that (`one_state`; a short round, 3 of 3 for it, no group
called mixed). The final groupings were read as a whole on 12-30, see "The last pass before the freeze".

## The last pass before the freeze (2026-12-30)

The user asked for one more look at everything instead of the freeze. What had never been run on this version:

- **All rewordings on the eight new games**, seed 0, 178 reworded games, agreement of each version with its own groups: V2.3 0.981 (123 exact), 5f116e0 0.976 (110), V2.2 0.912 (40). No crash, no lost statement. One game is less stable than on 28 December, wellbeds 0.965 for 0.980: whether the four
  rules for neighbouring squares join the rules that use them is a close call of the 32 runs, which the seed tips too.
- **Two rewordings one after the other**, ten development games, 150 pairs of six forms, repeated on the final code: mean .969 as on 12-29; lowest light_cycles_3p with `case_split` and then `legal_helper`, .65 (.67 on 12-29): four rules, one for each direction, each through a helper, are not folded back. One pair had fallen from 1.0 to .928 (breakthrough, `extract` and `next_helper`) and is repaired.
- **The older versions on the final code**: 280 cases (8 games, 5 texts, 7 methods), groups and removal candidates the same as with the code of 5f116e0.
- **Royal Chess, the final 70 groups read as a whole**, by three blind readers who saw no other sorting: marks 8 (Opus), 7 (Sonnet), 5 (Haiku), 59, 55 and 54 groups called clean. Nine groups are mixed for two of the three, none for all: three with a copy of a helper, `legal` shown in the endgame and in the repetition
  rule (an exact tie), two moves that keep a stray rule about remembering captured pieces, that record with the choice of promotion forms, and the boulder's three memories. This is a stricter question than the side-by-side reading below, where 4 of 71 were mixed. The author's own mark, given before the answers and not blind: 8.

## What an independent review found on 12-30

The steps of 12-30 change almost nothing on the development games, so those games could not show their faults. A reviewer who wrote valid games against them found no crash, no lost statement and no effect of order or names,
but four steps that went wrong: `bans_apart` took "the stone is gone" out of taking a stone, `definition_home` gathered every move's "the piece leaves its square" in one move, `one_per_memory` depended on a rule being
written in one statement or two, and `shared_by_two` on conditions that have nothing to do with it. All are repaired, each with a test. On 521 rewordings of 34 hand-made games the version of 12-30 is better than the one of
12-29 in 3 and worse in none. No development game and no group of Royal Chess changed by the repairs.

The full round after it found three more, each repaired with a test: `shared_by_two` parted `occupied` from `moved` (shrineraid .648 to .643), `endings_again` counted a definition as a second rule (light_cycles_3p `named_not` .916 to
.864), and `one_per_memory` left a definition behind (homestead `inline` .906 to .901). The last two were first missed, because only the rewordings declared for the experiments had been compared with the version before.

**Values varied on 12-30**, on the 18 originals, Royal Chess and the 521 rewordings (540 texts): the share of a fact's rules that makes a group its home, 1/3 (nothing changes), 1/2 (taken), 2/3 (homestead changes); the share in
`one_state` for a ban several moves leave behind, 1/3, 1/2, 2/3 (nothing changes); how many statements `shared_by_two` lets stand alone, 1 (Royal Chess and three texts change; single statements would stand alone), 2 (taken), 3 and 4 (nothing changes).
How many values of a move must be written out to be read as one rule (`fold_cases` without a list), ten games: 2 and 3 (taken) alike, 4 leaves tictactoe `each_value` at .884, breakthrough .988, kriegtictactoe .972; no original changes.

## The turn written from the action (the user's question of 12-30)

Nim in which taking two gives another turn can be written from the action (`next(control(P)) :- does(P,remove(I,2))`), with an auxiliary proposition (`extraturn`), or with every case written out. None of the rewordings wrote a
turn so. In 96 wordings of that game (16 ways to pass the turn, 3 of "nothing to do", 2 of the moves), all the same game by play, the turn stood with the moves in the first and third form and alone in the second. V2.2 and 12k
differed as much (.69 to 1.0), V2.0 least (.94 to 1.0). After the three steps above all 96 are alike, and so are plain alternation in 7 ways, an extra turn that the position decides, three players, and the turn told by `waiting` (where the move decides who is next; not where the turn just passes, see "Known limits"), by a fact for each player (where the move decides, not if stages that are nobody's turn are such facts too, see "Known limits"), by a
definition or by a switch. An independent reviewer then wrote 40 families of games and found eight faults, among them one that let the order of statements matter; all are repaired, and 134 texts were shuffled and renamed without a change.
With a dice player the turn is found if the rules prove that this player never has it.
Of 120 random two-player games in 12 wordings of the turn, 118 have one grouping (117 on 12-29, 20 before that), none depends on the order of statements.

## Known limits

- Games of fewer than 17 statements are sensitive to rewording: F1 .63 to .81 in single cases. In the 40 ordinary games of review 41 (20 to 58 statements) 113 of 623 reworded cells are below 1, the lowest .80, the mean .989 (146 before the repairs of 12-31). In the 56 games of review 42 (20 to 48 statements): 146 of 826 below 1, the mean .989 (158 and .986 before the repairs). In 26 games of review 44: 82 of 517 below 1, the mean .986, the lowest .748. In 24 games of review 45: 100 of 483 below 1, the mean .988, the lowest .814. In the games of review 46, every rewording of each: 230 of 1,568 below 1, the mean .991, the lowest .715. The lowest of all, .684, writes a board of four columns as four facts and gets a group of moves for each column.
- One table of 120 facts makes grouping slow: 82 seconds for 174 statements (53 at 5f116e0). It is the ordinary cost of 32 clustering runs. (Twenty facts that point to each other in rings took 52 seconds, now 2.5.)

- homestead `fold_table` (.75 to .77): sixteen rules for ten moves become one statement with a table; it has no single right place.
- Rewordings that write helpers out still cost dobutsu and drop_shogi up to .031.
- homestead: how goods are kept stands with how fruit ripens.
- Royal Chess, 82 groups read as a whole by three new blind readers in the evening of 12-30: marks 8, 8 and 7; 75, 72 and 72 groups called clean; none mixed for two of three (Haiku alone named six). The six groups marked before were
  repaired after readers had named them, so the readers cannot confirm the method on material it has not seen.
- Royal Chess on the final code in five other wordings of its two turn rules and without redundant conditions: 0 of 82 groups change.
- A definition that serves three groups and six rules or more and is written twice makes one group more, for the copy; no other group changes (all 18 games). The scores count such a second group, not a change of the first.
- A table beside two rules that have nothing to do with each other stays with them, also if other groups need it (review 38).
- When the only other thing beside the list of the players is one unrelated rule, the list stays with it (light_cycles_3p, and 3 of 30 ordinary games of review 40): removing that group removes the players too. Moving the list
  to the start would leave that rule alone.
- corridor's `tempo` is lost at the removal against every older version since 12-31, and its `alternation` won: the removal of the waiting move, which leaves no working game, had touched two statements of `tempo` and now touches the turn
  change. Two ways to win both back were tried (what stays while a player waits goes to where its facts are changed, or along with the turn): `tempo` stays lost and `movement`, exact before, misses 302 effects of 428.
- A puzzle in which nearly every rule reads one fact (Lights Out) can come out with its move and its endings in one group (1 of 30 games of review 40).
- When the game ends stands apart from who wins where a clock ends the game ("after four steps") and the score is counted from something else. This is common in ordinary games: 61 of 200 random games of review 43's generator, which gives about half of them a clock. Joining these too was tried on 12-31: montyhall's `payoff` and peg_solitaire's `scoring` are then lost at the
  removal. "Who wins", told by several rules, is a rule of its own beside the endings: on purpose, as "a line" in tictactoe, and not rare (4 of the 54 games of review 45, 283 of its 760 random ones). Without a clock an ending that only asks the position, "the well is empty", can stay with the move that empties it if "who wins" is told by several rules (1 of the 54); repairing that cost othello4 .02. A turn whose last stage ends the game ("the showdown") keeps that ending, as a clock does. The clock also holds an ending that is not its own if all endings go through one name, `over` (15 of the 650 random games of review 44). A round
  that goes on by itself is such a clock; one that goes on when the last player has moved is not, and its ending goes to the endings.
- The turn stands apart by one of the limits that follow in 7 of the 60 ordinary games of review 47 (12 %). Whose turn it is, where a counter or a stage says so and no fact names the player (a draft in rounds, two who divide a cake, "first throw, then move"), can stand apart from "nothing to do" (3 of the 56 games of review 42, 5 of the 52 of review 44). So can a turn told by a fact that names who waits, if it just passes: without the names it is the same text as a game in which only the player who does not have the turn may dig. And a turn whose move decides who is next, if that would leave another move alone whose effects are spread over several facts (one game of review 45 with a fact for each rank of the cards). So can a turn that the move decides, if every stage is a fact of its own (`stage_tia`, `stage_show`; `value_facts` of a poker game and of Liar's Dice of review 46, F1 .779 and .913): linking them by who hands on was tried and left the turn torn. So can the turn of a colour if no table says who plays it and every colour is written out (`case_split` of one game of review 45), and a turn with a second value told by one fact for each player (`value_facts` of one). So can a turn that two facts tell together (`control(P)` beside `step(1)`, `step(2)`) or by turns (`turn(P)`, then `rolling(P)`), or the whole order of the players turning round. Only a "nothing to do" that stood with the players now goes to the stage (review 43).
- Who may move as far as the die shows can stand with the throw, if both do nothing but feed one definition (snakes and ladders, review 42): in form the two moves are alike.
- A single rule that changes its fact every turn stands alone: the boat that crosses the river (review 42), Royal Chess's turn counter. Sending it to the moves that need it put the turn counter with the boulder.
- A rule of the game that would be left alone stays with the endings that ask it, and who wins is then apart from them: the oil that burns down in a crossing by night (review 42), a fight that goes on until someone quits (review 43, 2 of 61 games).
- A message about every move, sent to all players, or "who is out of the game does nothing" stands with the list of the players, and the players then not with the starting position (light_cycles_3p; 5 of 200 random games of review 43's generator). In games in which all act at once, such a rule ("anyone may pass") is usual: 136 of 152 random sealed-bid and voting games of review 45.
- A rule of one statement with nothing else of its kind stands alone: "the secret word stays" (about one in ten of the random games of review 44), "the kicker alternates" where nobody waits, a message to a player, the count of a clock whose ending stands with the others, what stays of a fact that two moves change which stand apart ("the depth stays", review 46); also a definition that two groups use equally (5 of the 87 games of review 43).
- Facts that stay while a player waits are one rule if one condition covers them all (corridor: position, first move and freshness); with conditions that never meet each goes to what changes it (review 46).
- A table that two rules share can also be copied to the endings, which do not ask it (who plays after whom: 3 of 900 random games), and one move can come out as two groups, going and staying (1 of 200; in games where a throw decides how far one goes, 6 of 10): nothing is mixed in either.
- Three shares came with the repairs after review 46 (where "unlucky", "the piece stays" and facts that only stay go) and were varied together (any, more than half, all): the same groups in 18 originals, 85 hand-made texts, 240 random games and 94 games of the review; one reworded game, for which one of them was made, needs "more than half".
- In `players_with_setup`, the share of a move's effects that a group must hold to get its permission back was varied (any, more than half, all): the same groups in 18 originals, 85 hand-made texts and 200 random games.
- Permissions of moves that have nothing to do with each other can stand in one group where each has little else (attack, roll and rest: 3 of the 52 games of review 44).
- In games in which two sides act at once (5 of the 45 ordinary games of review 49): what allows a move can stand apart from what it brings, with another move of the same player or beside the one rule that says what stays during it (3 of 45); a move told through a definition that another move's rule denies, or scoring that depends on a shot and on chance, can come out in three groups (1 of 45 each); "push" can stand with "brace" that prevents it, and "go" with "leave" where the rule for going also says that the player does not leave (1 of 45 each).
- "The tackler may tackle", a permission without a condition, can be shown with the other player's moves besides its own group, and "nothing to do if no move is left", told by a definition, can stand with a move of the other player (1 of 45 each).
- Endings can still stand with what a move brings (`endings_leave` does not act): if only one rule would be left ("the load grows"), if the move is asked only through a definition in another group or the effects are told through `after`, or if the group says only who wins. One of the 24 ordinary games of review 51 (who overloads the truck loses), 9 of 100 random race games made for this step (10 before it), and 3 of 22 wordings of the goose game of review 50.
- Players written `player(1)`, `player(2)`: if some rule has a variable inside the term (`goal(player(N), 0) :- role(player(N)) & ...`) and the turn change is written out for each player, it stands apart from "nothing to do" (14 of 25 games written so; with a table of the players, or names only, 0 of 60).
- "May stab" can stand with the one rule that says what stays unless one stabs, apart from what the move brings, also in games in turns (2 of the 24 games of review 51).
- What stays of a fact that the other player's move can end ("the white rook stays, unless the black king takes it") can stand with that other move (1 of the 36 ordinary games of review 50); two players who each have one move on the same thing, one cuts an edge, one secures it, can come out in one group (1 of 36); a move that only costs something, told through a definition, can stand apart from its cost (1 of 36); a clock that also does something else, "the heat rises" and floods the tiles, stands with the endings it brings (1 of 36).
- A player written as a term, `p(ann)`, is not read as a name if the game also has a relation or a fact called `p`; the turn can then stand apart (1 of 36 games written so). One fact for each player without a table can stand apart from "nothing to do" where each player has one move only (1 of 29 games reworded so).
- When the turn ends, told by two rules ("he stops, or throws a farkle"), can be in two groups, each half with its move, if more asks it than the turn (1 of the 60 games of review 48); so it is in race_dice itself. The turn change and "nothing to do" are whole.
- Two numbers that are kept alike, `outs(N)` and `runs(N)`, are read as one fact with two values and share a group (1 of 206 hand-written games): this keeps `count(outs, N)` alike.
- A table of neighbours under a second name can part "has it" from grabbing (review 40, rare).
- Naming "who has not won" by a definition of its own can part it from the endings; a word for `true` (`holds`) can scatter a move without effect (review 38, rare).
- Royal Chess: readers would join small groups of definitions, such as the two that say what a capture turn is (three of three) and the two halves of the queen's line of sight (two of three). Each part serves another rule too, so they stand apart. Joining a
  group of definitions with its only user was tried and refused: six development games agree less with their sheets (-.008 to -.096), and limited to groups of definitions it does not reach the first two pairs.
- Two moves that share a named condition can be sorted otherwise than with the condition written out (3 of 30 hand-made pairs, with or without a rule for "nothing to do").
- race_dice `unfold_cases` is .006 lower than on 12-29 (.956; .879 on 12-28): the definition of a hit is one statement in the original and three with its cases written out, and `shared_by_two` lets only two or more stand alone.
- drop_shogi_mini `case_split` -.028 against 5f116e0, .008 of it from the last changes: the table of the two players goes with the turn there.
- `legal` handed on twice, two moves of doing nothing under one name, and other longer chains of names can part "nothing to do" from the turn.
- `one_state`, `turn_records`, `fitting`, `one_per_memory` and `shared_by_two` rest on Royal Chess alone: they change no development original. `records_home` also changes homestead (one rule of the grain price).
- light_cycles_3p: of three ways to crash, one stands with the move and two with the trails. Joining them where most of them are cost two rewordings .045 and .015 and put them below every older version.
- When the game ends stands apart from who wins in 6 of the 18 development games (montyhall, light_cycles_3p, othello4, tricks_mini, peg_solitaire, homestead), mostly where a counter or "nobody can move" ends the game and something else is
  counted for the score. In five of the six the answer sheets have two rules too; the sixth is light_cycles_3p.
- light_cycles_3p: when the game ends stands apart from who wins, because "has fallen" would be left alone. Joining all of them loses two rules at the removal: no game is left without its endings.
- Generated games with several memories: written with split cases, the sorting before `one_per_memory` differs already and the step does not act (up to .04 lower than on 12-29, which left those memories together in both texts).
- A helper that three rules share equally, or that one of two rules uses once per player, stays where it stands.
- Counted by the answer sheets, 46 of 165 groups of the 17 development games other than homestead hold statements of two rules (V2.2 63 of 182, before the changes of 12-30 49 of 163). About 25 come from three choices: the
  setup is one group, endings are joined, "nothing to do" goes with the turn. Each was read; one had a general remedy (`definition_home`).
- othello4 `table_distinct` -.054 against V2.2: traced (two rules leave the placing rule), not repaired.
- Over the 157 cells of the first 17 rewordings by meaning V2.0's mean is nearly as high as V2.3's (.9881, .9899); V2.3 is better in 49 and worse in 22. With the five of 12-30 it is .9860 and .9928 (223 cells, 94 better, 22 worse). V2.0 is better at `fold_table` above all. A mean near 1 says only that a version
  groups the two texts alike, not that the groups are good: V2.0 loses the rule removal 16 to 60.

## Which steps the tests protect (2026-12-31)

An independent reviewer broke 25 places in the steps of 12-30, one at a time; the four test files noticed 7. Each step had been tested alone, but not that the whole method uses it. For every breakage that went unnoticed about 1,100 texts
were grouped with and without it (the development games in 30 rewordings, 521 hand-made texts, 476 games of three reviewers). Eleven change some text and have a test now (`test_v23_steps_matter.py`, `test_v23_review38.py`,
`test_v23_memories.py`). Seven change none, so no example exists to test; they are kept as safeguards and are no evidence for anything: `with_carriers` around `one_per_memory` and `definition_home` (all placing steps have it), one mapping of
rules read as whose turn it was, one of copies where many helpers are read inside, the condition of `one_per_memory` that a common end must be the only one, the exception of `bans_apart` for a ban that has its group already, and
three written values instead of two for `values_of`. One more, the symmetry of rings, only saves time.

## The final table

One complete run on one commit, 67218d74 (2027-01-01, the code of the milestone): 20 rewordings of form, five seeds, and the rewordings by meaning, seed 0. Written by `tools/plan/equivalent/table.py` from
`rows.json`. Of the 22 rewordings by meaning, `drop_ranges` finds nothing to do in the development games, so 21 are listed. The last five (`each_value`, `named_does`, `turn_by_action`, `turn_by_noop`, `turn_said`) were
added on 12-30 after the user had named the forms, and the method was changed for them the same day.

**The gain is in `fold_table`, `split_keep`, `unfold_cases` and the rewordings by meaning.** On the 17 rewordings declared for the experiments (306 cells) this version and 5f116e0 are nearly level: 12 clearly better,
288 no clear difference, 6 clearly worse, mean .9950 and .9943. Against the older versions there: V2.2 193 / 113 / 0 (+.0775), C3F 86 / 220 / 0 (+.0274), 12k 87 / 219 / 0 (+.0273);
5f116e0 had 192 / 114 / 0, 87 / 219 / 0 and 87 / 219 / 0. "Clearly" is the rule of the experiments; the table below counts every difference. Against the last complete run, 0c664446 (2026-12-30), five of the 360 cells of form are higher and
none lower; of the 223 by meaning four are higher and one lower, race_dice `value_facts` (-.0073).

**Two rewordings one after the other** (270 pairs of six forms, all 18 games, seed 0): mean .970; of the 150 pairs also run before, one is lower, montyhall with `next_helper` and then `legal_helper` (1.0 to .95): "the game ends at step 4" then stands with who wins instead of with the clock (`endings_meet`). Not repaired.

**What stays is no effect of a move** (`only_keeps`, `effect_moves`, used by several steps): counted as an effect, the groups of 39 of 207 texts change (18 development originals, of which corridor, and 189 hand-made texts).

**Breaking the steps on purpose:** of 25 places in the steps added since 12-31, broken one at a time, the tests notice 24. The one they do not notice (`_home_of_a_move`, where an option without any condition goes) changes none of 465 hand-made texts; it is kept as a safeguard and is no evidence for anything.

V2.3 at 67218d74 against 5f116e0, mean of seeds 0 to 4

| Rewording | better | same | worse | V2.3 | committed |
|---|---|---|---|---|---|
| case_split | 2 | 14 | 2 | 0.9853 | 0.9858 |
| duplicate | 0 | 18 | 0 | 1.0000 | 1.0000 |
| extract | 1 | 16 | 1 | 0.9984 | 0.9981 |
| fold_table | 13 | 4 | 1 | 0.9629 | 0.9359 |
| guarded_successor | 1 | 16 | 1 | 0.9997 | 0.9997 |
| implied_legal | 0 | 18 | 0 | 1.0000 | 1.0000 |
| inline | 4 | 13 | 1 | 0.9826 | 0.9808 |
| keyword_reads | 0 | 18 | 0 | 1.0000 | 1.0000 |
| legal_helper | 0 | 18 | 0 | 1.0000 | 1.0000 |
| next_helper | 0 | 17 | 1 | 0.9999 | 1.0000 |
| permute | 0 | 18 | 0 | 1.0000 | 1.0000 |
| permute_does | 0 | 18 | 0 | 1.0000 | 1.0000 |
| reorder | 0 | 18 | 0 | 1.0000 | 1.0000 |
| scramble | 0 | 18 | 0 | 1.0000 | 1.0000 |
| share_condition | 0 | 18 | 0 | 1.0000 | 1.0000 |
| split_keep | 12 | 6 | 0 | 1.0000 | 0.9787 |
| split_roles | 2 | 15 | 1 | 0.9927 | 0.9914 |
| successor_block | 0 | 18 | 0 | 1.0000 | 1.0000 |
| successor_relation | 1 | 16 | 1 | 0.9997 | 0.9997 |
| unfold_cases | 7 | 7 | 4 | 0.9493 | 0.9389 |
| all | 43 | 304 | 13 | 0.9935 | 0.9905 |

Rewordings by meaning, seed 0 (better/same/worse for V2.3)

| Rewording | games | V2.3 | V2.2 | V2.1 | V2.0 | against V2.2 | V2.1 | V2.0 |
|---|---|---|---|---|---|---|---|---|
| add_ranges | 10 | 1.0000 | 0.9420 | 0.8976 | 0.9913 | 9/1/0 | 10/0/0 | 4/6/0 |
| distinct_table | 7 | 0.9992 | 0.9853 | 0.9763 | 0.9981 | 2/4/1 | 4/3/0 | 1/6/0 |
| each_value | 12 | 0.9996 | 0.8799 | 0.8245 | 0.9671 | 11/1/0 | 12/0/0 | 12/0/0 |
| fold_table | 15 | 0.9553 | 0.9013 | 0.8927 | 0.9779 | 12/1/2 | 14/0/1 | 3/5/7 |
| merge_keep | 3 | 1.0000 | 1.0000 | 0.9800 | 0.9981 | 0/3/0 | 2/1/0 | 1/2/0 |
| named_does | 18 | 1.0000 | 0.8757 | 0.9042 | 0.9654 | 18/0/0 | 17/1/0 | 18/0/0 |
| named_not | 12 | 0.9930 | 0.9562 | 0.9459 | 0.9847 | 7/4/1 | 11/0/1 | 11/0/1 |
| no_blanks | 5 | 0.9971 | 0.9661 | 0.9448 | 0.9956 | 3/1/1 | 5/0/0 | 1/3/1 |
| reverse_facts | 16 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0/16/0 | 0/16/0 | 0/16/0 |
| reverse_moves | 12 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0/12/0 | 0/12/0 | 0/12/0 |
| split_keep | 17 | 1.0000 | 0.9705 | 0.9562 | 0.9940 | 12/5/0 | 9/8/0 | 6/11/0 |
| split_roles | 10 | 0.9869 | 0.9426 | 0.9274 | 0.9873 | 9/1/0 | 9/1/0 | 2/4/4 |
| spread_keep | 3 | 0.9878 | 0.9784 | 0.9683 | 0.9940 | 3/0/0 | 1/1/1 | 0/1/2 |
| table_distinct | 7 | 0.9765 | 0.9634 | 0.9620 | 0.9915 | 6/0/1 | 6/0/1 | 2/3/2 |
| touch_keep | 3 | 1.0000 | 0.9723 | 0.9398 | 0.9838 | 1/2/0 | 2/1/0 | 3/0/0 |
| turn_by_action | 12 | 1.0000 | 0.9709 | 0.9707 | 0.9863 | 11/1/0 | 7/5/0 | 11/1/0 |
| turn_by_noop | 12 | 1.0000 | 0.9641 | 0.9611 | 0.9972 | 12/0/0 | 10/2/0 | 2/10/0 |
| turn_denied | 10 | 1.0000 | 0.9213 | 0.9090 | 0.9906 | 10/0/0 | 10/0/0 | 3/7/0 |
| turn_said | 12 | 1.0000 | 0.9764 | 0.9713 | 0.9973 | 6/6/0 | 6/6/0 | 2/10/0 |
| turn_table | 10 | 1.0000 | 0.9319 | 0.9190 | 0.9933 | 10/0/0 | 10/0/0 | 2/8/0 |
| value_facts | 17 | 0.9715 | 0.8979 | 0.8548 | 0.9584 | 14/3/0 | 16/1/0 | 10/2/5 |
| all | 223 | 0.9928 | 0.9449 | 0.9328 | 0.9860 | 156/61/6 | 161/58/4 | 94/107/22 |
