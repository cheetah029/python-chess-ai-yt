# What had been left alone, examined (V2.3 after its second freeze was lifted; #648, #660)

**Names used here.** 12k was frozen first (2026-12-22, e3e9d35). The order-free version was frozen second (2026-12-26, 06:20, method 4706df0) and
unfrozen the same day; it is "the version of the second freeze" below. The final method is 13c567c.

V2.3 was frozen again on 2026-12-26 at 06:20 (ad43cf8) and unfrozen at 12:23 by the user, before any test or held-out result of
the runs was read. The reason: two Royal Chess groups were known to be mixed, nobody had asked why, and when asked, the
cause and a small general fix were found within an hour. Everything seen but not examined to its cause was then listed and
worked through. The rule since: a flaw is closed only with a checked cause and the fixes tried.

**Test and held-out games.** Between 12:07 and 12:17, while the freeze still stood, a trial step was asked on these games
for one thing only: do the groups change, yes or no (yes on skirmish; for a wider form that was refused, on 14 games). No
answer sheet and no result was opened, and nothing was chosen by it. After 12:23 no V2.3 was run on them.

## The steps that came out of it (pieces 14 to 25 of `lgref/identify/v23_order.py`)

| piece | what was wrong | found through |
|---|---|---|
| 14 `alike_values` | "move in any direction" written as four rules made each direction a subject of its own, and the number table went into all four groups | light_cycles_3p `case_split`, the lowest of all 306 rewording scores |
| 15 `players_with_setup` | the list of the players was in the group about how the game ends, so deleting that rule deleted the players | the recorded reasons of the lost deletion comparisons (`roles changed: [...] -> []`) |
| 16 `strangers_home` | a helper sat in a group that neither uses it nor is used by it | Royal Chess: "which pieces a queen may manipulate" with the marks of what just moved |
| 17 `serve` | "occupied, but for one square" sat with captures, though only the bishop's teleport check uses it | the user's question about the mixed groups |
| 18 `within_their_user` | conditions pulled out of a rule under a name changed what looks alike | race_dice `extract`, V2.3's largest loss to C3F |
| 19 `ArgumentOrders` | copies of a helper were found only if both list their arguments in the same order | a fault noted by a review and left open |
| 20 `fold_cases` | a rule written out for every row of a table counted as many rules | the best possible score of every rewording below 1 was computed: most had .03 to .15 of room |
| 21 `read_names` | a name for a single condition hid what rules have in common | the same |
| 22 `fold_helpers` | rules with a helper written out were read as rules of another kind | asking again why `unfold_cases` is below 1 |
| 23 `unused_copies` | statements that nothing uses, and that only repeat others, pulled the rest of the grouping about | the same for `successor_block` and `guarded_successor` |

Seeing through mere names (`_mere_names`), and counting a rule written in several statements as one (`_one_rule`), are part of 15 to 17.

## Tried and refused on the way

| form | why refused |
|---|---|
| any helper with one user goes to it | four small rewordings -.025 to -.037 |
| the same for helpers of two rules or more, denied or not | drop_shogi_mini, four rewordings to -.016 |
| a stronger link between a helper and its one user, x2, x3, x6, x12 (noted on 12-25 as "started and not finished") | race_dice `extract` +.06 at x6, but 13 small rewordings worse; at x2 5 worse, 1 better |
| pulled-out conditions always read inside | Royal Chess regrouped: the turn counter with the repetition rule, turn order with what may be manipulated |
| only the ones that drifted read inside | most of the gain lost |
| two equal pulled-out conditions kept apart everywhere | `duplicate` -.09 on drop_shogi_mini; kept apart only where many are pulled out, it costs nothing |
| copies in any argument order, compared helper by helper | othello4 `duplicate` -.024: copies that call themselves were missed |
| near-copies in any argument order, by trying every order | factorial time: 9 alike arguments took over 40 s |
| the players moved before lone statements are placed | light_cycles_3p lost two deletion rules |
| players who are a group of their own left there | the gain on `share_condition` lost, and the paper's definition says setup |

## Corrections of what had been written

- "Two rules' equal pulled-out conditions: one of the two rewordings must lose" was wrong.
- "2 mixed groups on Royal Chess, 4% of the statements" rested on one reader for each group; a "0 mixed" of 12:20 on this
  day rested on one seed. The final reading has three readers and all three seeds (below).
- The deletion test of the second freeze used the old 200-move sampler on 11 of the 18 development games, for every version
  alike. `lgref-v23-freeze.md` had declared a re-measurement. It is done here.

## Reviews of the code

Independent AI reviews, one after another, each of what was new: 13 faults in the first draft (a crash on a compound action value; an
order-dependent pick; stale candidates), 9 in the second, 10 in the third (variable names or the order of equal helpers could decide;
factorial time; a crash on a rule without conditions). All are repaired with tests (`lgref/tests/test_v23_unexamined.py`). The search for copies
and near-copies was rewritten after the third.

Five more reviews followed on 12-26 and 12-27, each of what had just been written: a crash and copies missed among helpers that call each
other; **a wrong merge** (helpers that look alike but differ were written alike while they were ordered; random programs had not found it, a
generator made for the shape does); two limits; eight faults in pieces 20 and 21, one of them a denial that was read as another
condition; two small ones. All repaired with tests, some of which compute everything that follows from random programs.

The last two changes (12-27: what counts as a user of a table, and the definition of a line apart from the endings) had a review and three
confirmations: a variable's name could decide a vote; a definition spread over two groups could be cut; a fact only endings use could leave
them; one unrelated statement kept a definition with the endings. Random programs found one more: a near-copy was taken for the helper itself. The last look found an old gap: a
fact only endings use stayed in a group that was mostly definitions.

The two small repairs made just before the second freeze (4706df0) had not been reviewed by themselves; they were on 12-27. `gather`, which joins the
pieces of a divided group, left joins out that fit (one case came with that repair): two pieces that can never be joined are now left out
first, and what was left out is tried again. What remains apart are exact ties. Known limit: if one rule states the same
condition twice, or a condition and its copy, the deletion test lifts none of that rule's tests; that is safe, no development game
does it, and the code is shared with the older versions' finished runs, so it stays.
All repaired but the known limits; none changes an original game.

**A grouping that never ends.** Five of twenty random draws of the link weights hung: networkx's Louvain step can move a node between two
equal communities for ever, by rounding. `lgref/identify/louvain.py` takes the same steps and stops when a state comes back (issue 662).

## Royal Chess: is any group mixed?

Rule written before the answers: mixed if two of three blind readers (Opus, Sonnet, Haiku) say so; every different group of seeds 0, 1
and 2; each reader another order; told that all effects of one kind of move are one rule, as the method is built.

| version | seed 0 | seed 1 | seed 2 |
|---|---|---|---|
| before pieces 16 and 17 took their final form | 2 | 2 | 3 |
| final (78 different groups over the three seeds) | 0 | 0 | 0 |

In the final reading Opus and Sonnet called no group mixed; Haiku three (tiny-endgame arithmetic with its position test, twice;
the turn counter with the table of successors). Readers vary: the two groups that were mixed for two of three in one reading had one
vote each in the reading before.

## The last scan (2026-12-27, before asking for the freeze a second time)

The user asked for one more look at everything. Two independent AI reviewers read the whole method and all documents; every rewording below 1 was
examined again. What came out of it:

**A fault in the rewording test that helped V2.3.** Four rewordings (`extract`, `share_condition`, `next_helper`, `legal_helper`) wrote a call without arguments
as a bare name. V2.3 reads it; every version before it overlooks it. 43 of the 306 rewordings, on 16 games, have such calls. Rewordings are now read back from
their text, as a file is, and V2.2, C3F and 12k were measured again on the 43 (now part of `rewording_older_final.json`): 6 scores change for C3F and 12k (mean over the 43: +.006),
35 for V2.2 (+.014), none for V2.3. At 64b306a this turned 79 better and 3 worse against C3F into 76 and 3, and 192 and 0 against V2.2 into 186 and 0.
The results below are corrected; the two older rows of this file's history and all tables of earlier versions are not.

**Four steps**, seven weakest rewordings, 18 games, seed 0: 15 better, 1 worse, +.43 in all.

| step | what was wrong | rewordings | originals |
|---|---|---|---|
| piece 22 `fold_helpers` | two or more sets of rules that are exactly one rule with a helper written out counted as many rules | tricks_mini `unfold_cases` .890 to .957, race_dice .844 to .864; **connect_four .925 to .883** | none |
| piece 23 `unused_copies` | a second copy of what the moves change, used by nothing, took part | `successor_block`: race_dice .945, light_cycles_3p .935, drop_shogi_mini .973, dobutsu_shogi .992, homestead .993, breakthrough to 1; `guarded_successor`: race_dice .929, tricks_mini .935 to 1 | none |
| piece 16, what holds a helper | homestead's autumn bonus stood with the round counter and the ending, because both use "what season is it", as 21 rules do | homestead `inline`, `unfold_cases`, `extract` +.014 each, othello4 `unfold_cases` +.010 | homestead: agreement with the sheet .631 to .643, precision and recall both up |
| piece 12, endings among other statements | "repeated", written into the endings, kept two of them with the record of positions; and "decided", which only endings use, hid that two groups of endings rest on the same "lost" | `inline`: dobutsu_shogi .932 to .967, drop_shogi_mini .905 to .919 | none |

Royal Chess has the same 70 groups. connect_four `unfold_cases` falls back to where it was before the table votes: after folding, its number table is used by one rule in
each of two groups. It is still above every older version (.881).

**Tried and refused:**

| form | result |
|---|---|
| a table that exactly half of its users need elsewhere leaves | would win connect_four back; breakthrough5 `inline` -.023, two originals regrouped |
| reading back a helper that is gone, from the same alternatives written out in two rules | natural in peg_solitaire (22% of the rules) and Royal Chess (23%), more than in most rewordings: no cutoff |
| one set of rules is enough for piece 22 | tricks_mini's own text has one: regrouped, agreement with the sheet .568 to .560 |
| no least share for piece 22 | Royal Chess has two sets (.9% of its rules): 7 groups change, "which pieces a queen may manipulate" leaves manipulation |
| cases over a table of two rows, if the rule keeps a variable | 2 better, 2 worse (-.005) |
| the same, and all other two-row cases if one such rule is found | dobutsu_shogi, race_dice, drop_shogi_mini, homestead `case_split` at 1; othello4 -.057, breakthrough5 -.052, breakthrough -.034: sum -.021 |
| nothing holds a helper (piece 16) | a line leaves its rows and joins the endings: agreement with the sheet about -.09 on tictactoe, dropthree, kriegtictactoe |

**Why two-row cases cannot all be won.** "White passes while Black is to move, Black passes while White is to move" is what othello4 itself says, and it is also what the rewording
makes of dobutsu_shogi's "whoever is not to move passes". The words are the same, so a method that reads only the words must treat both alike.

**Repairs from the review of the whole method** (no original and no score changes): pairs that look alike (16 pieces, each with its own owner) took 40 s and more, now
a few seconds; a table of many like columns was folded in factorial time; deleting one statement of a description with many names for conditions also deleted the name; variables
in facts. Known limit: a table of seven or more columns that no rule tells apart, whose rows are mirror images of each other, still takes very long.

## Valid GDL (2026-12-27, #663)

The user found that Royal Chess was not valid GDL; 13 statements in nine experiment games were not either (`docs/paper-a/issue-663-plan.md`). The games
were repaired without changing how they play, and grouped again. That text is another way to write the same game, so what changed in the groups is a
weakness of the method, not of the text. Found and repaired, each checked on the 18 development games:

| what happened | cause | repair |
|---|---|---|
| othello4: agreement with the sheet .865 to .749, because `goal(P,50)` now names its player | the tallies stood with the score only because the list of players happened to be in their group | a definition that is a whole group goes to its user if that is one helper's rule with no other condition: a count belongs with the line that reads it off (piece 13). .865 again |
| Royal Chess: the moves of all pieces in one group | moves are listed first (`possible`), then some are forbidden; the method did not look through a `legal` rule with a further condition | the listed moves are read as the permissions they are (piece 24, `permissions`) |
| Royal Chess: pawn directions with the table of ranks | 28 facts, now rules with `file(F)` alone, counted as written-out cases and switched that reading on for the whole game | a rule that only names ranges counts as a fact (`conditioned`) |
| Royal Chess: "which pieces a queen may manipulate" with the players | held by a part that only it uses, and by a table that others use too | the part goes along; such a table holds nothing (piece 16) |
| Royal Chess: `empty` with a knight's check and the tables | alike only in the ranges they name | they part (piece 16, `range_tables`) |
| Royal Chess: a leftover helper with the queen's form | nothing uses it | it goes to its near-copy that is used (piece 17) |
| othello4 `inline`: two tables in one group | both used by the same rules | a group of nothing but tables is one group for each. Also connect_four `unfold_cases` .883 to .951 and `extract` .948 to 1, tricks_mini `inline` .983 to 1; peg_solitaire `unfold_cases` fell from .945 to .922, because tables stayed where one rule would remain; they stay now only where one statement would: .974 |

Blind readers of Royal Chess (three AI models; a group is mixed if two say so; rule written before): 4 of 63 groups mixed after the first two repairs, 1 of 73
after the next three, and that one is repaired: 0 of 74 now by this rule.
One group is borderline: the moves and captures of a queen in each form, with the two rules that make a knight-form queen invulnerable after a jump. One of three called it
mixed at first; read again beside the last four groups, two of three did.
The cause is the rule that the effects of a move stay with it (M112): the knight's group is built the same way, moves, captures and its two rules of
invulnerability, and two of three accepted it; the rulebook too states invulnerability with the knight's move. Left as it is. Read as V2.3 groups it now, Royal
Chess has the same 74 groups as when it was read. (.agents/pairfix/V32/readers, V33/readers, V34/readers.) The old text had 0 of 70.

Refused: not reading `role(P)` where it only names the range (dropthree -.10, light_cycles_3p -.01, seed 0); not reading any range (breakthrough5 -.02 and
light_cycles_3p -.05 on the originals; 8 of 24 rewordings worse, none better; no share of such conditions parts Royal Chess from the games); moving a whole
group whose one user has further conditions (homestead `case_split` -.005).

### Messages

race_dice did not announce the checker moves (#663). With that message added, V2.3 put it with the move, and agreement with the sheet fell from .588 to
.577 (V2.2 .603 to .590, C3F and 12k .607 to .594, V2.1 .593 to .595, V2.0 .617 both times, V1 .535 to .526). Every other group of V2.3 stayed the same.

Piece 25 (`messages`): what the players are told, said by two rules or more, is one group. Pair agreement with the sheets, before and after:

| game | before | after |
|---|---|---|
| kriegtictactoe | .691 | .709 |
| kriegmnk_5_5_4 | .865 | .870 |
| tricks_mini | .423 | .442 |
| race_dice | .577 | .589 |

montyhall has one message, which stays. The rule for adopting was written before the readers were asked: no rewording lower, no rule lost in the
removal check, more of 12 readers' answers for it than against. Result: 0 of 85 rewordings lower, no removal comparison changed, 8 answers to 4. The four
games ask one question, so that is two readers against one: the third holds that telling a player the result of a move is part of the move.
race_dice stays below V2.0, V2.1, V2.2, C3F and 12k in agreement. Known limit: messages that all pass through one helper count as one message.

What speaks against V2.3 on the new race_dice text: `successor_relation` and `guarded_successor` are .9975 instead of 1 (one seed of five; the table
`opponent` has exactly half of its users in the move group), and the removal of `both_dice` is lost to C3F and 12k, where it was a tie: our group holds
the whole move and cannot be taken away, and the scores compared come from a side group that touches 1 of the rule's 15 statements.

### The last review (2026-12-28)

Two independent AI reviewers read all code written since the review before (the steps for valid GDL, tables and messages; the checker, the reasoner, the
builders). None of their findings changes the groups of a development game or of Royal Chess. All are repaired, each with a test that fails on the code before
(`lgref/tests/test_v23_review_14.py`, `test_gdl_valid.py`, `tests/test_ggp_fast.py`):

- a table of compound terms (`thing(sq(1, 2))`) ended in an error;
- of two relations that list moves only the last in the file was read as permissions, so the order of statements mattered; two in one rule are now left as written;
- the `legal` rule that forbids some of the listed moves could go to the list of players or to the ending, and could leave the helper it asks alone;
- "some step is possible", asked of the list, lost its only condition; it is read as a question about legal moves now;
- an original with two used near-copies, and helpers that leave a group for the same reason, were taken in the order of the file; a message beside
  tables could be lost;
- **older, in every V2.3 so far:** a tie between two groups was broken by comparing conclusions argument by argument, also for relations of different names, so
  the order of a helper's arguments could matter (2 of 71 random games). "0 of 900" had not shown it: no development game has such a tie.

A third reviewer read the repairs themselves and found three more, repaired the same way: the relation that lists the moves was known only with the player as its first
argument (older than the repairs); a lone record and its only reader, also alone, both stayed alone; and the reasoner, asked for a relation that goes
round in a circle, took exponential time. After that: 0 of 156 cases on 39 new random games with lists of moves depend on order, names or
arguments; 720 new random games have the same answers however the reasoner runs.

A statement may be in two groups: one that is taken out of the grouping and is needed equally by two of them is put in both.

### The whole of Royal Chess read again (2026-12-28)

**Why.** Before the freeze the user asked for one more check of everything. Until then readers had judged Royal Chess group by group. This time three readers (Sonnet, Opus,
Haiku) read two whole groupings side by side, told nothing about versions: V2.3 at 3a4bb62 and V2.1, the version with the highest pair score there.

**Score.** Royal Chess has no reference sheet. Against the 20 broad categories of the project's own page (made by hand by the author of the method, so no independent key):

| version | groups | right pairs | wrong pairs | pair F1 | rules only |
|---|---|---|---|---|---|
| V2.3 before these repairs (3a4bb62) | 74 | 6,364 | 1,384 | .344 | .385 |
| V2.3 with the first repairs, piece 27 included (923d581) | 76 | 6,453 | 985 | .352 | .401 |
| **V2.3, final** | 72 | 6,280 | 1,120 | .343 | .374 |
| 12k | 41 | 7,101 | 5,100 | .343 | .287 |
| C3F | 40 | 7,117 | 5,612 | .339 | .279 |
| V2.2 | 31 | 9,951 | 19,093 | .341 | .252 |
| **V2.1** | 33 | 9,676 | 10,958 | **.388** | .327 |
| V2.0 | 110 | 6,499 | 1,829 | .346 | .186 |
| V1 | 25 | 10,345 | 16,896 | .366 | .316 |

**V2.3 does not have the best pair F1 on Royal Chess**: V2.1 and V1 are above it. Cause: 322 of the 793 statements are facts, V2.3 gives each table a group of its own, and one
category alone (the tiny endgame rule) has 179 statements. "Rules only" leaves the facts out; it was computed after the first result was seen. The comparison is not even for the older
versions, as said below.

**What the readers said.** All three preferred V2.3 to V2.1 (marks 7, 8, 6 against 3, 3, 4). But they called 8 of its 74 groups mixed by two votes of three, where the
earlier readings, group by group, had found none. Causes and repairs:

- six groups: what arms the bishop's reactive capture stood with each kind of turn that does it, in 14 rules, while the queen's form and royal status had groups of their
  own. `shared_rules` asks that such rules look alike, and these name their own move in a second condition. Not repaired, see below;
- the king's step stood with the list of files: `strangers_home` sent it to "the table it uses", which only a part of it uses;
- `between_rank` stood with the knight's step, which does not use it: a table had no way out of a group in which nothing uses it (named by two readers, not by a majority as mixed);
- the mark of what moved last was a rule for six kinds of turn, and the plain move's own, with one more condition, stood elsewhere (`with_one_more`);
- the tiny endgame rule's group of 34: two called it mixed, all three wanted its activation in it too. First left as it is, as a matter of taste; the user asked whether that had been looked into. It had a cause:
  the pieces of a divided group were joined again up to 29 statements, so that the test of the position and the limit on distances filled one piece and shut the switch out. Joined
  only below 25 (`JOINED`), they are 19 and 25 statements, as the rulebook has it; no other group changes. Limits of 20, 22, 25, 27, 28 and 30 were tried: 25 and 27 give this. Three more blind readers saw both
  ways: all three called the old group mixed, two preferred the new ones (both with high confidence), one the old (medium). **The rule written before asked that no new group be called
  mixed by two readers, and the one of 25 was** (one of the two objections, called mild, is about the `legal` line that the old group has too). It was adopted all the same, because the old
  grouping fails the same test with three votes. 0 of the 1,620 development runs change, but only peg_solitaire reaches this step at all, so this rests on Royal Chess alone;

**A piece for the bishop's arming (27) was tried in five forms and dropped.** "Whatever most moves change that they do not name is one rule" took rules that count something up (54 statements of homestead in one group); then a small
table written out, or the move denied directly, dissolved the family; then the ordinary effects of all moves became one group where pieces are written as constants, cards are drawn from different piles, or
dice are thrown. "The same rule for most moves, wherever it names its move" pooled opposite effects (unlocking opens, slamming shuts); so did its last form, only where every rule names its move
twice (spells with a table of resistance, and Royal Chess's own way of writing). Five independent reviews found this, no development game would have. The games are tests now
(`test_v23_whole_reading.py`). **So the six groups stay as they were**, and two of three readers call them mixed: what arms a bishop stands with each kind of turn that does it.

**Second reading**, three new readers, V2.3 before and after (923d581, still with piece 27): all three preferred the repaired one (8, 8, 8 against 6, 6, 7); none of its 76 groups has two votes as mixed,
four of the old ones had. (.agents/final_check/readers, readers2: rules written first.) These repairs were found on Royal Chess and rest on it: no development game and none of the eight new
games changes its groups.

### The measuring code read, and the final run rehearsed (2026-12-28)

An independent reviewer read the measuring code, and every step after the freeze was run on five development games. Repaired, each with a test:

- **five test and held-out games would have stopped the final run**: `inline` deleted a helper that `knows` still names (muddychildren, cherylsbirthday, russiancards), and `extract` pulled a
  recursive condition out of its rule, against GDL's limit on recursion (go_5x5, yahtzee). `permute` changed russiancards without an error, because the arguments inside `knows` were not
  turned. All rewordings of all 55 games are checked now (`test_rewordings_stay_valid.py`);
- the start gate asked for a commit that names itself and could never pass; records of an earlier freeze, incomplete ones and removals that failed to build would have been scored
  without a word (`lgref/bench/run_check.py` refuses them now); 12k was not beside V2.3 in the scorer, though promised; the cache of removals did not depend on the reasoner;
- the answer-sheet check did less than it declares.

**Older records played again.** The removal rows of the older versions on the test and held-out games were made before the reasoner was changed on 2026-12-27 and 28. They were played again with
the present code, and only whether the rows are the same was looked at: the removal check of seven versions on 32 games (30 at first, then property_mini and holdem_mini) and Experiment 1 of five versions on seven games: every row identical. Not played again, because they take many hours: yahtzee,
gardner_minichess and checkers_8x8. go_5x5 was still running when this was written. The scorer's check of its records was then tried on every record of the older versions: accepted on all
test and held-out games but three, which lack records and will be named as pending (yahtzee, checkers_8x8, gardner_minichess).

Known limits, not repaired: V0's and V1's groups overlap, and which of two groups a statement counts for in a removal depends on the order in which they are listed (12 games, five
orders: breakthrough5, homestead and race_dice, one or two removals each); scores are compared after rounding to 9 digits (3 to 14 digits, or none, give the same verdict in all 918 comparisons); statements in no group are not counted as one-statement groups (this favours V2.0, which leaves up to 9 out); a
rewording that changes nothing in a game counts as a tie and pulls the means towards 1 (20 of the 306 development cells).

## Results of the final method (13c567c)

**Texts.** Five of the 18 development games changed on 2026-12-27 (corridor, othello4, dobutsu_shogi, drop_shogi_mini and race_dice, #663). Every version was
measured again on them; everything here is on the current texts. The rewordings and removals were run at c846881, before the last reviews. No later repair (ae25b45, 3a4bb62, 13c567c) changes a grouping on
any of the 324 inputs at seeds 0 to 4 (1,620 runs compared step by step each time; where a step differed, on drop_shogi_mini and one rewording of dobutsu_shogi, the final groups
are the same). Order, renaming and the list of values were run again at 13c567c. The second freeze was not, so it is not compared here.

**Rewordings, five seeds, 306 cells** (better or worse: every seed of one side above every seed of the other; `rewording_final.json`, older versions
`rewording_older_final.json`; earlier forms are in `rewording_3ec444d.json`):

| against | better / same / worse | mean |
|---|---|---|
| V2.2 | 192 / 114 / 0 | +0.0768 |
| C3F | 87 / 219 / 0 | +0.0267 |
| 12k (the first freeze) | 87 / 219 / 0 | +0.0266 |

274 of 306 are 1; the mean is .9943. Lower on average but not at every seed: homestead `inline` -.0014 against C3F; race_dice `successor_relation` -.0025
against C3F and 12k (one seed of five).

**Game by game.** If one clearly worse rewording or one lost rule of the deletion test loses a game, V2.3 is better than C3F and 12k on 17 of 18 games at seed 0 and
loses race_dice; it is better than V2.2 on 15 and loses homestead, race_dice and kriegtictactoe. The third part of the declared comparison never decides against it: V2.3
has no one-statement group on any game (V2.2 and C3F have one each on montyhall and peg_solitaire). If a loss at any of the seeds 0 to 4 counts, dropthree
is lost too, to all three.

**What is left below 1.** "Lowest" is the mean of five seeds. "Best found" is the best score that a search over groupings found at seed 0
(`ceil`, a script in `.agents/`); it is not proven to be the highest possible, and dropthree `unfold_cases` is above it. It was searched on
the texts before #663:

| rewording | games below 1 | lowest | best found there | why |
|---|---|---|---|---|
| `unfold_cases` | 12 | kriegtictactoe .842 | .896 | a helper's definitions are written into the rules that use it, and the helper may be gone; tictactoe and dropthree are at the best score found |
| `inline` | 7 | homestead .907 | not noted (race_dice, now .925: .991) | the same with a helper of one definition |
| `case_split` | 7 | breakthrough .938 | 1 | tables of two rows and tables used only in part are not folded (piece 20) |
| `extract` | 2 | homestead .975 | 1 | homestead: pulled-out conditions that part from their only user (checked on 12-26, not again) |
| `guarded_successor`, `successor_relation` | 2 | homestead .997 | 1 | homestead: one statement; race_dice: the table `opponent` at one seed |

**Order and renaming:** 0 of 900 cases change, and 0 of 288 on 72 descriptions where the steps that read rules differently act (`unfold_cases`, `successor_block`, `guarded_successor`, `inline` of all 18 games, four changes each), all at 13c567c.

**Seeds:** 17 of the 18 originals have the same groups at seeds 0 to 4. race_dice differs at seed 1: the two facts of `opponent` are a group of their own, because
exactly half of the definitions that use them are in the move's group. This began with the announced moves; before, all 18 were the same.

**Deletion test under today's positions** (won / lost; all 18 development games; `deletion_final.txt`):

| against | first frozen, 16 games | before #663, 18 games | now, 18 games |
|---|---|---|---|
| V2.2 | 12 / 2 | 20 / 2 | 20 / 3 |
| C3F | 12 / 1 | 20 / 0 | 20 / 1 |
| 12k | 12 / 1 | 17 / 0 | 17 / 1 |
| V2.1 | 24 / 3 | 51 / 3 | 53 / 3 |
| V2.0 | 32 / 16 | 57 / 17 | 57 / 17 |
| V1 | 31 / 8 | 65 / 8 | 65 / 8 |
| V0 | 38 / 16 | 73 / 14 | 73 / 14 |

The new loss to V2.2, C3F and 12k is race_dice `both_dice` ("Messages" above).

**At other seeds**, both versions at the same seed. Rules won / lost:

| against | seed 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| V2.2 | 20 / 3 | 20 / 4 | 19 / 4 | 20 / 3 | 19 / 2 |
| C3F | 20 / 1 | 19 / 2 | 19 / 2 | 19 / 2 | 19 / 1 |
| 12k | 17 / 1 | 16 / 2 | 16 / 2 | 16 / 2 | 16 / 1 |
| V2.1 | 53 / 3 | 53 / 4 | 51 / 4 | 53 / 4 | 51 / 4 |
| V2.0 | 57 / 17 | 57 / 17 | 57 / 17 | 56 / 19 | 57 / 17 |
| V1 | 65 / 8 | 64 / 8 | 65 / 8 | 65 / 8 | 65 / 8 |

One rule is lost to V2.2, C3F and 12k only at other seeds: dropthree `lines` (seeds 1 to 4), where V2.3's group is exactly the sheet's rule and the larger group of the older
versions leaves a broken game that happens to score nearer. race_dice `both_dice` is lost at seeds 0 to 3 and tied at 4.

The other two rules lost to V2.2 are homestead's `loan` (borrowing and repaying are two whole groups here and one rule on the sheet) and kriegtictactoe's `no_retry`: the ban on a repeated try is a condition of the marking rule, so V2.3 cannot delete it
without the move; V2.2 has the statement that remembers a try alone. othello4's `placement`, once won, was won by an accident (piece 16)
and is a tie now. On race_dice, not among the 16 games, `using_dice` is lost
to V2.1, `both_dice` and `larger_die` to V2.0, as at the first freeze: they win with a part of the
move's conditions or with the statement that keeps the dice in another group.

**Every rule still lost, looked at again on these data** (2026-12-27, before #663; `delcause_final.txt` has both removals for each). The 44 lost comparisons were
on 30 rules; 8 of the rules are lost only to V0, one random draw. In 25 of the 44 the older version won with one or two statements, and in 18 its removal leaves a game that does
not work. V2.3 has no useful removal for 23 rules, nearly always because without the whole group nobody can move. All 30 rules and their causes are in the table of
[section 10 of the final screen](../final_screen/README.md); 6 rules of that table are no longer lost (nim and corridor `ending`, connect_four `ending`, dobutsu_shogi `alternation`,
othello4 `scoring`, homestead `feeding`). On the current texts it is 47 comparisons, again on 30 rules: `both_dice` also to V2.2, C3F and 12k, and on
othello4 the rule lost to V0 (one random draw) is `alternation` instead of `flipping`. Two causes there are out of date:

- race_dice: all conditions on making a move are one group (44 statements), with `both_dice`, `larger_die` and half of `using_dice`. The three statements
  that use up a die, and one more, are a group of four, and removing it takes both dice away.
- light_cycles_3p `elimination`: the wait of a player who is out stands with the list of players, and removing that leaves no players. Moving
  the players to the setup first was tried and lost two rules on the same game (above).

**Eight new games**, against the second freeze: mean +.0057; three better, two the same, three lower by at most .0115. The three lower ones have keys that make "the two
players" a rule of its own; the keys of the two that gain most file them under the starting position. No choice fits both.

**Royal Chess**, on the corrected text: 72, 73 and 72 groups at seeds 0, 1 and 2. Seeds 1 and 2 differ from seed 0 in 5 and 8 groups (tables with or
without the step that uses them, mostly). Of the groups of seed 0, six are called mixed by two of three blind readers in one round because of what arms a bishop, and the endgame's group of 25 by two of three
("The whole of Royal Chess read again"). One statement stands alone ("each turn's effects take hold"), as at both freezes. **The comparison with the older versions
is not even:** the corrected text lists moves under `possible` and forbids some in one `legal` rule; piece 24 was made for that way of writing while the text
was prepared, and the older versions have nothing like it. Round 12k finds 41 groups there, 65 on the old text.

## The hand-chosen values of the new pieces

**PULLED_OUT = 0.06** (piece 18; .08 until pulled-out conditions were counted before equal ones are merged), `extract` at seed 0, the 13 games
of at most 150 statements that have such helpers. In 27 hand-written games such helpers are at most .053 of the rules (Royal Chess .015).

| value | .04 | .06 | .08 | .10 | .12 | .15 |
|---|---|---|---|---|---|---|
| breakthrough | 1 | 1 | 1 | 1 | 1 | .957 |
| dobutsu_shogi | 1 | 1 | .983 | .983 | .983 | .983 |
| drop_shogi_mini | 1 | 1 | .954 | .954 | .954 | .954 |
| tricks_mini | 1 | 1 | 1 | 1 | .949 | .949 |
| race_dice, othello4 | 1 | 1 | 1 | 1 | 1 | 1 |
| peg_solitaire; connect_four | .992; .948 | same | same | same | same | same |
| the five others | 1 | 1 | 1 | 1 | 1 | 1 |

`duplicate` is 1 at every value. At .04 an original (othello4) would be regrouped. The window is narrow (above .053, at most .063), so the
value is fitted to these games.

**Three equal conditions** (piece 18). Pulled-out conditions that say the same are copies of one helper, unless one stands there three times or
more. `extract`, `duplicate` and `unfold_cases` on 8 games: two instead of three costs peg_solitaire `extract` .023; four changes nothing.

**A table needed more by another group** (piece 16) leaves if more than half of its users are there. `inline`, `case_split`,
`share_condition` and `unfold_cases` on 9 games, seed 0: two thirds loses three othello4 rewordings (-.024 to -.027). One third has 9 better
(at most +.042) and 2 worse (-.012, -.011), about +.0004 over all 306 rewordings; it takes the table of opponents, or of seats, from its group in
four games and changes no win or loss of the deletion test there. Kept at one half: the gain is small, and it makes groups that are only a table.

**What counts as a user of a table** (piece 16, 2026-12-27). Statements were counted, so a rule written out in four cases had four votes, and a
rewording could move the table. Found by asking which statements change groups in the weakest rewordings: mostly tables. Seven weakest rewordings,
18 games, seed 0:

| what is counted | rewordings | originals, Royal Chess |
|---|---|---|
| statements (until then) | - | - |
| **definitions: one state fact, one kind of move, one relation** | **connect_four `unfold_cases` +.042, race_dice `guarded_successor` +.004, none lower** | **all the same** |
| the same, all `next` rules as one and all moves as one | the same | the same; but two different moves are two users |
| definitions for helpers too, not only tables | connect_four the same, race_dice -.006 | Royal Chess changes |

**The definition of a line stays apart from the endings** (`join_endings`, piece 12, 2026-12-27). It did if the group they shared had fewer endings than line
rules, but a group of six endings and five line rules counted as endings and was joined whole. That made kriegtictactoe `inline` .897; with the
definitions kept apart in both cases it is 1.0. No original changes. Only what the endings rest on is set apart: with whose turn it is set apart too,
dobutsu_shogi `unfold_cases` lost .008. One statement that has nothing to do with the endings no longer keeps a definition with them; that changed no input tried. It came to light because 12 of 17 random draws of the link weights scored a
little above the chosen weights, nearly all of it on this one rewording.

**Where the rest is lost.** The score was taken after every step of the method for the 20 weakest rewordings: nearly all of the loss is there after the
first clustering of the reworded text, and the later steps raise the score (dobutsu_shogi `unfold_cases` from .794 to .925) or cost at most .005.

**All five link weights at once**, each times 2 to a random power between -1 and 1: 20 draws, 187 rewordings of the 11 small games, seed 0, before the two
repairs above. Three draws were stopped as clearly worse. The other 17: mean difference -.0005 to +.0010, 0 to 8 better, 1 to 5 worse, 2 to 9 originals regrouped.
None is considerably better, so the weights stay.

**Helpers written out: from two sets on, and from 3% of the rules on** (piece 22, `fold_helpers`). Counted on all 324 development descriptions and Royal Chess:

| description | sets of rules | share of the rules with a condition |
|---|---|---|
| tricks_mini, original and 14 rewordings | 1 | .037 to .053 |
| homestead, drop_shogi_mini, dobutsu_shogi `unfold_cases` | 1 | .009 to .030 |
| Royal Chess | 2 | .010 |
| tricks_mini, race_dice, dropthree, connect_four `unfold_cases` | 2, 4, 3, 3 | .100 to .214 |
| all others | 0 | 0 |

So every share from .011 to .100 gives the same groups. One set would regroup tricks_mini's own text (agreement with the sheet .568 to .560); three would leave
its `unfold_cases` as written (.890 instead of .957). Conditions with `and`, `or` or `distinct` of six parts or more were compared in the written order only until
2026-12-27, an effect of order that no development description could show (at most two parts); any order is found now, or none if there are more than TRIALS ways.

**Label propagation instead of Louvain** (it had been ahead on an early version): 6 better, 10 worse (-.0014), 11 originals regrouped, one group of a single
statement. **Leiden**: no original changes, none better, 4 worse (-.0004).

**Reading written-out helpers back** (the opposite of `unfold_cases` and `inline`), as pieces 20 and 21 do for cases and names: refused. Rules that look
like one rule with a helper written out are 0 to .55 of the rules of the original games and 0 to .59 after the rewording: no cutoff parts them.

**TRIALS = 1,000 and TURNS = 200** (piece 19) only bound the time. The development games, their rewordings and Royal Chess use at most 39 trials
for each helper and no turns; TRIALS from 50 to 10,000 and TURNS from 0 to 1,000 change nothing on 17 games and Royal Chess.

**Louvain's stopping gain** (networkx's 1e-07). 0, 1e-10, 1e-05 and 1e-03 give the same groups on all 48 descriptions tried: the original,
`inline`, `unfold_cases` and `successor_block` of 12 development games (not kriegmnk_5_5_4, the shogis, peg_solitaire, race_dice, homestead), seed 0.

**Cases written out** (piece 20, `fold_cases`). How it was found: for each of the 54 rewordings below 1, the best score that any grouping
could reach was computed. Few were near it; most were .03 to .15 below, above all where cases were written out. The step undoes that
exactly: a case is generalized over a row of a table, and every row must then give one of the rules there are.

| form | `case_split` | originals |
|---|---|---|
| always | 1.0 on 17 games | Royal Chess regrouped (28 groups); breakthrough, breakthrough5 win `far_row_win`; othello4 loses `alternation` and `scoring` |
| always, tables leave their group at one third | the same | othello4 loses `alternation` only |
| always, facts only if their relation has rules | the same but the shogis (.977, .984) | Royal Chess regrouped |
| always, without the table as a condition | .916 to 1 | othello4 worse |
| 11% of the rules or more, tables of two rows too | 8 better; breakthrough5 -.038, breakthrough -.010, othello4 -.002 | none |
| **3% of the rules with a condition or more, three rows or more** | **10 better, none worse** | **none** |

Shares of rules with a condition that are folded: Royal Chess .010; the 18 originals and their 16 other rewordings 0; `case_split` .057 and
more wherever a table of three rows is written out. Every cutoff from .011 to .057 therefore gives the same groups.

**Names of single conditions** (piece 21, `read_names`), found the same way. Shares of rules with a condition: `share_condition` .231 to .405;
nim `keyword_reads` .250; every original and every other rewording at most .160.

| form | `share_condition`, seed 0 |
|---|---|
| all such names read | breakthrough, breakthrough5, light_cycles_3p, tricks_mini, homestead 1; corridor -.027, race_dice -.028 |
| names that only endings use stay | corridor 1, race_dice .981; the breakthroughs back to .967 |
| **the same, but only names of a state or an action stay** | **1 on all 18 games** |

**More than half of the users** (piece 16). On 17 development games and Royal Chess, every helper that moves has at least 76% of its users in one
group, so one half, two thirds and three quarters give the same moves. At one third two more would move (`friend_at` in Royal
Chess, 46%; `dicein` in race_dice, 40%), each a helper that several rules share.
