# V2.3 on the held-out games and the test set (plan, not started)

**Update (2026-12-31; supersedes everything below where they differ).** V2.3 is `lgref_v23` = 12l at the commit that `heldout-final-run.md` names, with 12k
beside it: eight versions. The steps are the scripts in `tools/plan/v23run`, in this order: `records.py older` (the older versions' kept records),
`older_groups.py` for each game (their groups are still the same), `start_all.sh` with only V2.3 played afresh, `merge_rewordings.py`, `score.sh`.
yahtzee and checkers_8x8 are scored against every version but V1, whose removals never ended there. Monopoly's rewordings run in four parts, three at a
time; one grouping of a game of its size (Royal Chess, 793 statements) takes about 150 to 225 seconds, so its Experiment 2 alone needs about 4 hours.

**Update (2026-12-21; supersedes this plan where they differ).**
- **V2.3 is 12k** (`lgref_v23_c3f12k`, amendment 12k, #634, merged in PR #635), adopted by the
  user on 2026-12-21. `lgref_v23` gives exactly its groups (`test_frozen_v23_is_12k`). 12i and
  12j are not run on the test or held-out games, and the scorer refuses them there.
- **The verdict has three parts** (#638): the removal check measured by working_first,
  invariance, and one-statement groups. Pairs and Experiment 1 are side results. touching,
  touching_cov, D(b), jaccard and edit_jaccard stay beside working_first as variations, and #551
  (K1 and K2) is a side result. `final_verdict` takes `--sizes FILE` for working_first.
- **Sampler and validity (#627, #630):** random sample games play to their natural end; a game
  with a rule removed stops at 2 × L in the state sets and at 4 × L in the validity check's own
  play (L is the game's longest base game). No 200-ply stop is left.
- **Fewer whole games (#631):** property_mini, gardner_minichess and yahtzee run the removal
  check at 25 base games and 1 per removed rule (user decision 2026-12-22; first set at 6; cost
  bound 24 hours). **Monopoly has no removal
  check** (user decision, 2026-12-21), so it has no #551 records and no validity column; it gets
  invariance, one-statement groups (counted from its groupings), the pair check, Experiment 2 and
  the snapshot. Its verdict has two parts. **Built (#644):** `v22_display.NO_REMOVAL_GAMES`,
  refusals in the removal and #551 builders, `lgref.bench.run_stages` (each game's stages, for
  the drivers), and the scorer's "not measured" handling. **Monopoly's invariance also runs for
  V0, V1, V2.0 and V2.1** (user decision 2026-12-22, "Add the rewording test"): its invariance
  stage is `invariance:lgref_v23,random_matched,lgref,lgref_v2,lgref_v21_ra,lgref_v22,lgref_v23_c3f`
  (`run_stages.invariance_methods`). *Time budget:* about 2.2 hours more (V0 and V1 about 3
  minutes each, V2.0 and V2.1 about an hour each), estimated from one timed cell per version on
  Royal Chess's 776 statements (Monopoly cannot be grouped before the freeze); peak memory under
  0.2 GB.
- **Scorer, dev setting:** for 12k and `lgref_v23` it adds 12i and 12j as comparisons, so it
  remakes 12k's committed tables; this was a change the plan had said the scorer would not need.
- **Scorer, test and held-out:** asking for 12j (as for 12i) is refused there.
- **Engine memory (#636):** at most 8 compiled rule texts are cached.
- The dev games the new sampler affects are re-measured and re-scored before these runs.

**Update (2026-12-20, evening; supersedes this plan where they differ).**
- Monopoly merged (PR #626, 6d9b34d), so the held-out set is 20 games.
- The frozen commit is main's merge commit of the freeze pull request, not a rebased commit "F"
  (question 16 is settled that way).
- Question 15 is decided (#627, the user): random sample games play to their natural end; a
  declared stop, chosen from evidence on dev data, applies only to rule-removed variants that may
  never end; the removal check streams its states so Monopoly fits in memory, reducing the sample
  only if necessary; race_dice's dev removal check is re-measured for every version.
- No 12k can remove the light_cycles trade (declaration, amendment 12a⁗′).
The plan's sections are brought up to date in the follow-up pull request that adds
`heldout-final-run.md`.

**Status:** 2026-12-20. **Nothing is started.** The user decided on 2026-12-20 to freeze V2.3
after PR #585 (held-out batch 3, #584) merges, and then to "run everything together": the
held-out games and the test set. #585 merged on 2026-12-15 (c35e6ed). The user's decisions of
2026-12-20 (section 9) add Monopoly to the held-out set, so its PR merges before the freeze too.
This plan covers what runs, what it costs, in what order, and what still needs a decision. Every
step goes through memguard and `isolated.sh`, on AC power. Low Power Mode on battery doubles run
times. No game has a cap (but see question 15 on the removal check's 200-ply state sampling).

The freeze itself is recorded in `lgref-v23-freeze.md`.

## 1. Scope

### Games

| set | games | count |
|---|---|---|
| test | skirmish, muddychildren, kuhnpoker, leducholdem, russiancards, cherylsbirthday, kalah_mini, dotsboxes_2x2, hex_3x3, checkers_4x4, foxgeese_mini, chomp_3x3, synth_independent, synth_shared, synth_redundant; and checkers_8x8, holdem_mini (#588, labelled as added after the V1-V2.2 freezes) | 17 |
| held-out, batches 1 and 2 | lightsout_3x3, goofspiel_3, pentago_lite, battleship_mini, snakesladders_mini, domineering_4x4; mastermind_mini, pig_dice, liarsdice_mini, konane_mini, atarigo_3x3, property_mini | 12 |
| held-out, batch 3 (PR #585, merged) | go_5x5, gardner_minichess, stratego_mini, colonel_blotto_mini, dominoes_double3, yahtzee, sealed_bid_auction | 7 |
| held-out, Monopoly (#584, its own PR, **must merge before the freeze**) | monopoly | 1 |
| **held-out in all** | | **20** |

- The test count and the first 19 held-out games match `lgref/bench/catalog.py` on main
  (00c55d4). Monopoly is on branch `claude/monopoly-heldout-584` (PR #591 was closed; it is
  being merged again as a new PR). Its branch adds it to `catalog.HELDOUT_BATCH_3`, so
  `catalog.in_split('heldout')` lists 20 games once it merges. The tools below read that list;
  nothing names 19.
- Monopoly has **every measure** that the other held-out games have (user decision, 2026-12-20).
- Held-out statement counts (protocol.md): batch 1: 27, 64, 72, 42, 59, 41; batch 2: 41, 54, 59,
  65, 44, 219 (property_mini); batch 3: 145, 300 (gardner_minichess), 81, 39, 131, 262
  (yahtzee), 64; **Monopoly 796** (29 rules; protocol.md on its branch). Three held-out games
  (property_mini, yahtzee, gardner_minichess) are close to the size of homestead (303), the dev
  game whose removals took about 33 h in the final run. Monopoly is 2.6 times homestead's size.

### Versions

The dev final run used 7 versions: V0 (`random_matched`), V1 (`lgref`), V2.0 (`lgref_v2`),
V2.1 (`lgref_v21_ra`), frozen V2.2 (`lgref_v22`), C3F (`lgref_v23_c3f`) and V2.3. Here V2.3 is
**`lgref_v23`**, the frozen name, which gives exactly the groups of `lgref_v23_c3f12k`
(`test_frozen_v23_is_12k`, all 18 dev games). **12i and 12j are not run** on the test or
held-out games (decided, question 3, carried over to 12k).

The test set needs all 7 versions anyway. The protocol promises reruns of the frozen versions
on test games whose behaviour changed: percepts (#565, the five hidden-information games),
descriptions without caps (#575 and #603: skirmish, checkers_4x4, foxgeese_mini), and the two
new games (#588). Those reruns are labelled post-freeze. The old records stay as written.

### What is measured, and what each measurement needs

| measurement | needs | test | held-out |
|---|---|---|---|
| removal check (working_first main since #638; touching, touching_cov, D(b), jaccard, edit_jaccard), 7 versions | full-coverage reference removals (`variants_full`) | all 17 have them | 19: every held-out game but Monopoly (#631); property_mini, gardner_minichess and yahtzee at 25 / 1 games |
| #551 at an equal group count (K1 main, K2 variation) | the same | yes | yes |
| invariance (Experiment 4, projected BCubed), 17 rewrites × 5 seeds | the description only | yes | yes |
| pair check against the reference sheets (side result since #638) | sheets | yes | yes |
| one-statement groups, validity | removal records | yes | yes |
| Experiment 1 primary (targeted changes) | targeted variants | 15 games: the 10 perfect-information games and the 5 hidden-information games (#567); none for checkers_8x8 or holdem_mini | **none**: held-out games have no targeted variants (protocol.md) |
| Experiment 2 (BCubed against the sheets, 30 seeds for the nulls V0 and `random_matched_v23`) | sheets | yes, as V2.2's test run did | yes |
| snapshot (`v23_snapshot`): groups saved, purity, BCubed, one group per statement, pool size (no fusing check, question 17) | sheets | yes | yes |
| blind set 3 (#614): Experiment 4 of frozen V2.3 and V2.2 under the new families | the set's code merged into the run tree after the freeze | question 9 | question 9 |

V2.2's test run did, in order: displayed-group removals first, then Experiment 4 (5 seeds, with
its own null), Experiment 2 (30 draws), then the snapshot (`lgref-v22-freeze.md`, "Rules from
here"). This plan keeps that order inside each stream, with the dev final run's additions
(#551, the pair check and the verdict).

V2.2's objective claim (a), "pool-only candidates equal V2.0's", does not hold for V2.3 by
design: the view changes the pool (declaration, amendment 2). The snapshot reports the pool as
measured, not as a claim.

## 2. Before the freeze (allowed now; groups nothing on a held-out game)

1. **Tooling, merged with the freeze** (question 6, decided). Done on branch
   `claude/v23-freeze-plan`; the changes are listed in section 7.
2. **Monopoly's PR merges** (decision 1).
3. **Timing runs.** None of these group a held-out game, so the guard does not apply. The
   reference side (`v22_display._load_refs`: `full_state_set` and `_Refs`) uses only the GDL
   player, `wellformed.walk`, `behaviour` and `probes`. None of them calls the guard or a grouping
   method (checked by reading the code, 2026-12-20; the guard's own docstring says the same).
   They run one at a time, through memguard:
   - the reference side (`v22_display._load_refs`: state set and reference removals) of every
     held-out game, smallest first, and of the 3 changed test games (skirmish, foxgeese_mini,
     checkers_4x4) and the 9 small test games not yet timed;
   - for the held-out games, one reference removal's behaviour and validity as a stand-in for
     one displayed-group removal (the same code path, minus the grouping);
   - for the test games, 5 sampled removals of V0 and V2.2, as `.agents/perf610-tools/test_cost.py`
     does. V2.3 is not run on a test game before the freeze.
4. **Rewrite check.** `rewrites.verify` for the 17 rewrites on every test and held-out game.
   It checks that each rewrite keeps the game's behaviour. It groups nothing. The rewrites were
   proven on the dev games; on test and held-out games they were not, or only partly. A rewrite
   that changes a game's behaviour would make its invariance cell meaningless.

## 3. The freeze and the held-out guard

1. Once #585 (merged) and Monopoly's PR have merged, bring branch `claude/v23-freeze-plan` up to
   main so that its last commit, the one adding `lgref-v23-freeze.md`, sits on top of every
   other change (question 16). That branch commit is the frozen commit F, as for V2.2 (e5edb3b
   is the branch commit, not the merge). F's tree holds the alias `lgref_v23`, the null
   `random_matched_v23` and the tool changes of section 7. Merge with `--merge`, then check that
   main's `lgref/` equals F's.
2. **The declaration, in its own follow-up PR, after F has merged** (not before: it must name
   F's SHA). Exactly:
   - add `docs/paper-a/heldout-final-run.md`, with a line `Frozen commit: <F, 40 characters>`
     and one sentence saying that this file permits the held-out run (`heldout_guard`);
   - replace `test_no_declaration_is_committed_yet` (`lgref/tests/test_paper_a_heldout_games.py`,
     which asserts that the file does not exist and so fails once it is committed) with a test
     that the file names a 40-character SHA, that the SHA is an ancestor of HEAD, and that its
     tree holds `docs/paper-a/lgref-v23-freeze.md` and `lgref_v23` in `lgref/bench/methods.py`;
   - nothing else. That PR runs the full suites and merges as usual.
   - The guard reads the file from the run tree (`heldout_guard.DECLARATION` =
     `<tree>/docs/paper-a/heldout-final-run.md`).
3. **The run tree:** a `git clone --shared` checked out at F, with the declaration file copied
   in, untracked. It is outside `lgref/`, so the records' commit check (`experiments.commit`) is
   clean, and every record names F. The alternative is to run at the later declaration commit
   and check that its `lgref/` differs from F's only in that test (question 5).
4. `export LGREF_HELDOUT_FINAL_RUN=<F>` in `common.sh`. memguard and `isolated.sh` pass the
   environment through unchanged.
5. **Each stream checks before its first step:**
   `python -c "from lgref.identify import heldout_guard as g; assert g.final_run_permitted()"`,
   and that `git rev-parse HEAD` equals F. If either fails, the stream stops.
6. The scorer (`final_verdict`) also groups the held-out games (pair check, singletons), so it
   runs in the same tree with the same variable.

## 4. Measured cost per game

### Test set

**Measured on the current code** (`.agents/perf610/cost_out/`, 2026-12-19, AC power, V2.2's
removal path). *Texts* is the number of distinct removals of one method. *Removal s* covers 5
sampled removals.

| game | states | reference s | removal s (5 samples) | texts per method | peak |
|---|---|---|---|---|---|
| kalah_mini | 120 (all reachable) | 0.2 | 0.0-0.1 | 21-23 | 0.09 GiB |
| leducholdem | 4,833 (all reachable) | 10.3 | 0.8-1.5 | 33-43 | 0.16 GiB |
| russiancards | 1,265 (all reachable) | 26.3 | 0.5-11.3 | 12-16 | 0.11 GiB |
| holdem_mini | 2,726 (random games) | 16.6 | 0.8-1.8 | 10-23 | 0.43 GiB |
| **checkers_8x8** | 37,927 (random games) | **392.3** | 8.6-54.1 (V2.2 mean 36.7, V0 mean 28.2) | 21-22 | 0.87 GiB (0.94 GB) |

checkers_8x8's removals for one method: 21 × 36.7 s ≈ 13 min, up to 21 × 54.1 s ≈ 19 min.

**Not measured on the current code:**
- *The 9 small unchanged games* (dotsboxes_2x2, hex_3x3, chomp_3x3, the three synthetic games,
  kuhnpoker, muddychildren, cherylsbirthday). In V2.2's recorded test run (e5edb3b, older code)
  each took at most 75 s for V2.2 alone; in the V2.0 + V2.1 run (48ee0f0), at most 217 s.
- *skirmish and foxgeese_mini.* #575 removed their caps. They now have 108,992 and 37,701
  reachable states, above `behaviour.EXHAUSTIVE_LIMIT` (10,000), so their state sets now come
  from random games, as checkers_8x8's do. Their cost could move towards checkers_8x8's. Timing
  run needed (section 2).
- *checkers_4x4*, changed by #575. Timing run needed.
- *#551's equal-count removals.* In the dev run they were the surprise: race_dice's took 29,081 s
  (8.1 h), unplanned.
- *The number of distinct removal texts over all 7 versions plus #551.* On the dev games it was
  0.4 to 1.3 per statement (`final-run-plan.md`, section 2). It is counted exactly in the first
  step of the run (section 6).

### Held-out games

**Nothing is measured on the removal code.** No held-out game has been run through it. The 3 large
games (gardner_minichess 300 statements, median game 211 plies; yahtzee 262, about 300 plies;
property_mini 219, median 44 plies) might cost as much as homestead or more. The timing runs of
section 2 give the reference side and a per-removal stand-in for each game. Until then, no
duration can be given for the held-out games.

**Monopoly, what is measured** (none of it on the removal code):
- 796 statements, 29 rules, 28 of them with a full-coverage removal (`seeing` is percepts only).
- In the GDL itself, 1,000 games with uniformly random moves to their end: about 37 minutes in
  all, about 2.2 s a game; median 133 turns / 1,991 plies, longest 6,012 plies (protocol.md on
  its branch). 50 random games against the simulator met 115,583 states.
- Memory before #589 (b81fa46, merged in PR #609): one description's behaviour over
  property_mini's 40,332 states took about 464 MB, about 11.5 KB a state, almost all of it the
  stored successor states. property_mini's removal check needed about 6.5 GB, and Monopoly's was
  estimated at tens of GB. #589 stores each successor as a 128-bit digest. **Nobody has measured
  the per-state memory after #589**, on any game. Monopoly's coverage note
  (`reference-coverage.md` on its branch) says its removal check needs #589; #589 is merged, but
  whether it is enough is not measured.

**No time or memory figure for Monopoly can be given from these numbers.** The removal check's
cost is a behaviour (every joint move of every state in S) per removal, and none of the numbers
above measures that. **Proposed measurement (groups nothing):** after Monopoly's PR merges, in a
scratch clone of main, through memguard and `isolated.sh`, with `/usr/bin/time -l`:

```
python -u -c "import time; from lgref.bench import catalog, v22_display as vd; \
t = open(catalog.game_path('monopoly')).read(); s = time.time(); \
st, how = vd.full_state_set('monopoly', t); w = time.time() - s; \
r = vd._Refs('monopoly', t, st); \
print(len(st), how, round(w, 1), round(time.time() - s - w, 1), len(r.changes))"
```

These are the two halves of `_load_refs`. The first builds Monopoly's state set (its probes, 200
random games of the base description and 50 of each full-coverage removal); the second computes
the base's behaviour and each of the 28 removals' over those states. It prints the number of
states, the seconds of each half and the number of removals; `time -l` gives the peak memory.
A displayed-group removal costs one more behaviour over the same states, so the second half's
seconds divided by 29 is a per-removal stand-in, and the peak is close to what one removal
process holds. Run it alone, with the watchdog on, and stop it if memguard shows less than 4 GB
available. If its peak is above about 10 GB, Monopoly runs alone (no stream B beside it). The
same command, with the game's name, times every other held-out game's reference side.

### The other measurements (dev final run, current code, measured)

From `.agents/final/out/status_B` (main at 3c0d3f6):
- **Invariance**, 17 rewrites × 5 seeds, 3 methods: 6,469 s over the 18 dev games, from 48 s
  (nim) to 1,812 s (homestead).
- **Experiment 1 on the 6 small dev games:** about 11 min per V2-family method (V2.3 666 s), and
  about 2 min for V0 and V1.
- **Experiment 1 on homestead:** about 1 h per V2-family method, about 6 min for V0 and V1.
- **Experiment 2 on test** (V2.2's run, older code, 2 methods × 30 seeds): 606 s.

The dev run ran over its plan. Stream A was planned at about 25 h (1.5 h of reference side, 23.8 h of removals) and took about 33 h. Homestead's
removals took 5-6 min each against 221 s planned.

## 5. Totals

| part | test (17) | held-out (20) |
|---|---|---|
| reference sides | about 7 min measured on 5 games (checkers_8x8 392 s); the other 12 not measured | not measured |
| removals, 7 versions + #551 | not totalled: the text count is unknown. checkers_8x8 is about 13-19 min per method | not measured |
| invariance, 3 methods | not measured; the dev games took 1.8 h | not measured |
| Experiment 1, 15 games × 6 methods | not measured on the current code | none |
| Experiment 2, scoring, snapshot | V2.2's Experiment 2 took 10 min | not measured |

The user's working figure for the test set, "under a day with at most 2 streams", fits what is
measured: every measured test game except checkers_8x8 costs seconds per removal. It is not
yet a measured total. **No figure exists for the held-out games.** The section 2 timing runs
close both gaps before the freeze.

## 6′. The run for the 23rd (2026-12-22; supersedes section 6 where they differ)

User decisions of 2026-12-22: freeze when ready; property_mini, gardner_minichess and yahtzee at
25 base games and 1 per removed rule (#631), all three at once if memory allows; everything,
export included, by the 23rd.

**Drivers:** `tools/plan/v23run/` (`common.sh`, `stream.sh`, `start_all.sh`, `score.sh`). Each
game's stages and invariance methods come from `python -m lgref.bench.run_stages`. Every job
goes through memguard (`--max-jobs 5 --min-free-gb 6`) and `isolated.sh`. A stream starts only
at the frozen commit, with `heldout-final-run.md` naming it and `LGREF_HELDOUT_FINAL_RUN` set.
Steps are resumable: a finished step is never rerun.

| stream | games | stages | estimate (not measured on these games) |
|---|---|---|---|
| property_mini | 1 held-out | removal × 7, #551, invariance, Exp 2, snapshot | a few hours: about 6-8 h of removals at 25/6, less at 25/1 |
| gardner_minichess | 1 held-out | the same | the same |
| yahtzee | 1 held-out | the same | 4.4-5.7 h at 25/6, less at 25/1 |
| heldout | the other 17 held-out, Monopoly last | the same; Monopoly: invariance (6 versions, about 2.2 h), Exp 2, snapshot | unknown; small games, seconds per removal |
| test | 17 test games | the same, plus Experiment 1 on 15 | under a day (user's working figure); checkers_8x8 about 13-19 min per method |

**Memory.** property_mini's removal check needed about 6.5 GB before #589 and before streaming
(#627); the streamed check holds one chunk of states at a time, and 25/1 makes the state set
smaller still, so its peak should be lower, but it is not measured. Three at 6.5 GB need about
20 GB beside the rest. On 32 GB with the 6 GB gate this fits only when no suite is running.
memguard starts a job only with 6 GB free, so the order decides who waits: the three large
games are started first, largest state set first (property_mini, gardner_minichess, yahtzee),
then the held-out and test streams fill the free slots. The watchdog stops the newest job if
less than 2 GB is free; a stopped step is rerun at the same commit.

**Scoring:** `score.sh` after every stream reports ALLDONE: `final_verdict --split test` and
`--split heldout`, into separate result directories.

## 6. Order and overlap (at most 2 streams, never next to a full test suite)

**Step 0, quick, in one stream:** group every game with every version once and count the
distinct removal texts (plain and #551). This is the first held-out grouping, so it runs only
after section 3. Combined with the per-removal timings, it gives the run's real length before
anything long starts. Report it, then go on.

**Stream A, the large games, one at a time:**
1. checkers_8x8: reference side (392 s), then 7 versions' removals and #551.
2. The large held-out games (gardner_minichess, yahtzee, property_mini, Monopoly), in the order
   of their measured reference cost, smallest first; Monopoly last, and alone if its measured
   peak says so (section 4). A progress line per (game, version).

**Stream B, everything else,** only while memguard shows at least 6 GB free:
1. The 16 other test games: removals, 7 versions, and #551. Smallest first. skirmish and
   foxgeese_mini last.
2. The 16 other held-out games: the same.
3. Invariance: 3 methods × 17 rewrites × 5 seeds, on test, then on held-out.
4. Experiment 1 on the 15 test games with targeted variants, 6 methods.
5. Experiment 2, 30 seeds, and the snapshot, both sets.
6. Blind set 3 (question 9).

**Scoring:** `final_verdict` per set (test, held-out), into separate result directories, never
pooled. One table document per set.

**Memory.** Measured peaks are 0.87 GiB on test (checkers_8x8). Held-out peaks are unknown;
Monopoly's is the one most likely to be large (section 4). homestead peaked at 5.07 GB. memguard
holds stream B while less than 6 GB is free.

**Progress and checks.** One status line per (game, version, stage), as `common.sh`'s `step`
writes. Every job over 20 minutes is checked against its measured rate.

## 7. Runners: what can be reused and what changes

**In the repository, done on branch `claude/v23-freeze-plan` (merged with the freeze, so every
record is made at F).** None of it changes how any method groups; nothing in `lgref/identify/`
changes.

- **`methods.lgref_v23`**, frozen V2.3: the method named by `methods.V23_FROZEN`
  (`lgref_v23_c3f12k`) under V2.3's own name, registered in `V2_METHODS`. Tests:
  `test_frozen_v23_is_12k` (groups, core, candidates and contexts equal `lgref_v23_c3f12k`'s on
  all 18 dev games; about 40 s) and `test_the_frozen_target_is_12k`.
- **`methods.random_matched_v23`**, the V2.3-shaped null, built as `random_matched_v22` is:
  `random_matched_v2`'s seeded permutation applied to V2.3's output, default reference V2.3 at
  seed 0; `experiments.grouping_for` matches it to V2.3 at the run's own seed. Tests:
  `test_null_for_v23_permutes_v23`, `test_null_for_v23_is_matched_at_the_same_seed_by_the_runner`.
- **`lgref/bench/final_verdict.py`** (the official scorer) takes `--split dev|test|heldout`:
  - `dev` (the default): `GAMES`, `EXP1_GAMES`, and the earlier V2.3 versions as comparisons
    (12i for 12j; 12i and 12j for 12k and `lgref_v23`; 12i for any other version).
    `test_dev_tables_are_unchanged` remakes the committed `runs/final_12k_verdict638` tables from
    their scores, byte for byte. Runs scored before #638 have no working_first rows and stay as
    written.
  - `test` and `heldout`: the games from `catalog.in_split`, V2.3 as `lgref_v23` by default,
    Experiment 1 only on the split's games with a targeted-variants file (15 test games; no
    held-out game), and no 12i or 12j (asking for either there is refused).
  - Its invariance families (`FAMILIES`) are the dev battery's. They stay unless question 10
    adds set 2.
- **`lgref/bench/v23_snapshot.py`** (new): per game and method (default `lgref_v23` and
  `lgref_v22`), on the current descriptions: the groups, the counts, purity, BCubed,
  `exactly_one`, one-statement groups and the pool size. `v22_results snapshot` stays as it is:
  it reads the games as they were before #575 and #579 and checks V2.2's own claims, which do
  not apply to V2.3 (question 17).
- **The other runners need no change.** `v22_display run`, `equal_count`, and `experiments`
  (`invariance`, `interventions`, `groupings`) take any games by name and any registered method.
  None of them names the dev games.

**`.agents/final/common.sh`, `stream_a.sh`, `stream_b.sh` (local, not in the repository) can be
reused.** The `step` function, the memguard line (`--max-jobs 3 --min-free-gb 6`), the
per-version loops and the status files stay. They need these changes:
- `F`, `CODE`, `CACHE`, `OUT`: a new run directory (for example `.agents/v23run/`), a fresh
  cache, and `CODE` checked out at F.
- `V7`: `lgref_v23_c3f12i` becomes `lgref_v23`. The same in `EXP1_M` and `INV_M`, and in
  `--focus` for `equal_count`. 12i and 12j are not run.
- `--split dev` becomes `--split test` or `--split heldout`, for every runner and for
  `final_verdict`.
- `EXP1_GAMES`: the 15 test games with targeted variants (`final_verdict.exp1_games('test')`).
- `SMALL` and the stream A games: the lists of section 6.
- Each game's stages from `python -m lgref.bench.run_stages --split test|heldout` (#644): no
  removal or #551 stage for Monopoly, Experiment 1 only where targeted variants exist, and the
  invariance stage's methods (`INV_M`) per game: six versions for Monopoly, V2.2 and C3F for the
  others.
- `export LGREF_HELDOUT_FINAL_RUN` and the start-of-stream checks of section 3.
- The code check step (`cache_compare.py`) compares with 94e5500's dev cache, which has no test
  or held-out rows. It is replaced by the test-set check of section 8, or dropped.
- Stream B's wait for stream A (`until grep -q ALLDONE status_A`) only existed for homestead's
  Experiment 1. It is dropped.

**If the frozen method changes before the freeze** (a time-boxed attempt to remove 12j's
light_cycles_3p trade against 12i was started on 2026-12-20; if it succeeds and the user adopts
it, a successor of 12j is frozen instead). Then change only the items below. *This happened on
2026-12-21: 12k replaced 12j, and every item below was changed. The scorer also needed one
change, so that its dev setting remakes 12k's committed tables (12i and 12j as comparisons).*
- `methods.V23_FROZEN` (the one place naming the target; `lgref_v23` and `random_matched_v23`
  follow it);
- the two tests that pin it: `test_the_frozen_target_is_12j` and `test_frozen_v23_is_12j`
  (renamed for the successor, calling the successor directly);
- in `lgref-v23-freeze.md`: "What V2.3 is", the exact configuration, "Names", the development
  verdict tables (from the successor's scored run) and the disclosures on 12j's trades;
- the `lgref_v23` row of `methods.md`, and this plan's mentions of 12j.
The scorer, the snapshot tool and the runners name only `lgref_v23` and need no change.

**Not done:** the code-check comparator of section 8 (a small script, outside `lgref/`). It can
be written after the freeze without changing F's `lgref/`.

## 8. Code check during the run

- **Test games:** on the 7 test games with no percepts whose description, sheet and
  full-coverage removals are unchanged since e5edb3b (kalah_mini, dotsboxes_2x2, hex_3x3,
  chomp_3x3, synth_independent, synth_shared, synth_redundant), V2.2's new removal rows are
  compared with `runs/v22_display_test.json`. V2.0's and V2.1's are compared with
  `runs/disp_test.json.gz`. The comparison uses `tools/codecheck/final_compare.py`'s rules (zero
  `sees` ignored, `scatter.entropy` below 1e-12 ignored).
  - The other test games changed (#575, #603) or have percepts (#565), so their rows are not
    expected to match.
  - The comparator is a small new script. What happens on a difference is question 11.
- **Held-out games:** no old rows exist, so there is nothing to compare.

## 9. Decisions

### Decided (2026-12-20)

- **1.** **Monopoly is in the held-out set**, with every measure: 20 held-out games. Its PR (from
  `claude/monopoly-heldout-584`) merges before the freeze.
- **2.** **The stable name `lgref_v23`** is added with the freeze, with the equality test on all 18
  dev games, as V2.2's `lgref_v22` was. The test and held-out records use `lgref_v23`; the dev
  records keep `lgref_v23_c3f12j` (12k's dev records keep `lgref_v23_c3f12k`).
- **3.** **12i is not run** on the test or held-out games. The frozen version is 12j. 12i and 12j
  differ only where pooling without a tie occurs. The scorer does not add 12i there. *Since
  2026-12-21 the frozen version is 12k, and 12j is not run there either.*
- **4.** **A V2.3-shaped null** (`random_matched_v23`) is added with the freeze, so Experiment 2 can be
  compared with V2.2's test run.
- **6.** **Tooling with the freeze:** the scorer change, the snapshot tool and the null are in F, so
  every record is made at F.
- The **declaration file** `heldout-final-run.md` is written only after F merges, in the
  follow-up PR of section 3.

### Open (each with a recommendation)

- **5.** **The run tree.** At F, with the declaration file copied in untracked (records name F)? Or at
  the later declaration commit (records name that commit, and a check shows that only the
  guard test differs)? *Recommendation:* at F.
- **7.** **Invariance methods and rewrites on test and held-out.** The dev battery is 12j (12k since 2026-12-21) against
  V2.2 and C3F, with 17 rewrites. V2.2's test claim (b) was a mean over the old six rewrites,
  at least V1's 0.9401. *Recommendation:* the dev battery, plus V1 and V2.1 on the old six
  rewrites, for continuity with V2.2's claim (b). V1 and V2.1 group quickly.
- **8.** **Experiment 1 methods.** *Recommendation:* the dev run's six (V2.3, V2.2, C3F, V0, V1, V2.1)
  on the 15 test games. Also run V2.3 on the 8 new dev changes (#567) that no V2.3 version has
  been measured on, labelled development and after adoption. These are small games.
- **9.** **Blind set 3: which games?** Its writer proved the families only on the 18 dev games.
  *Recommendation:* the 18 dev games, 5 seeds, frozen V2.3 and V2.2, as the brief says. Add the
  test and held-out games only if `verify` passes on them first. Estimate from the dev battery's
  measured rate: 2 methods × 3-5 families ≈ 13-21 min on the dev games. That is an estimate,
  not a measurement. The set's code is merged into the run tree after the freeze. It changes
  `lgref/bench/rewrites.py`, not the method.
- **10.** **Blind set 2's rewrites.** Set 2 became development data on 2026-12-19, but its code is on
  an unmerged branch. Merge it into main before the freeze, so it joins the test and held-out
  invariance battery? *Recommendation:* the main session decides. This plan's author is blind
  to set 2 and has not read it.
- **11.** **A code-check difference on a test game:** stop the run, or report it at once and go on?
  *Recommendation:* report at once and pause stream B until it is explained, as in the dev run.
- **12.** **The timing runs of section 2,** Monopoly's included: approve them before the freeze?
  *Recommendation:* yes. They group nothing, and they are the only way to give the held-out
  cost before starting.
- **13.** **Saved groupings.** Write every V2.3 grouping of the test and held-out games as documents
  (like `groupings-v22/`)? *Recommendation:* yes, after scoring. The held-out groupings are the
  first anyone sees.
- **14.** **Royal Chess.** Run frozen V2.3 on Royal Chess for the inspection page (not a Paper A
  game)? *Recommendation:* yes, after the Paper A runs, labelled inspection only.
- **15.** **The removal check samples states from random games of at most 200 plies.** When a game has
  more than 10,000 reachable states, `v22_display.full_state_set` takes its states from 200
  random games of the base description and 50 of each full-coverage removal, through
  `wellformed.walk`, whose default `max_plies` is 200. Each game stops being sampled after 200
  plies. That is not a cap on any game's rules, but it means the states come only from the
  first 200 plies. It was so in the dev final run (homestead, checkers_8x8 and others), and the
  protocol does not mention it. It matters most for Monopoly (median game 1,991 plies), yahtzee
  (about 300) and gardner_minichess (median 211): late-game positions (hotels, bankruptcy,
  endgames) would be rare or missing from their state sets. *Recommendation:* ask the user
  before the freeze. Keeping the limit measures every set the same way as the dev run; removing
  it is closer to the no-caps rule but changes the state sets, so the dev numbers would no
  longer be comparable. Either way, it is disclosed in protocol.md.
- **16.** **One freeze commit, or small commits with the freeze record last?** V2.2's freeze was one
  commit (e5edb3b) that also changed `lgref_v22`. This branch has small commits (the name and
  null, the scorer, the snapshot tool, the plan) and then the commit that adds
  `lgref-v23-freeze.md`. *Recommendation:* keep the small commits, rebase the branch onto main
  after Monopoly's PR merges so the freeze-record commit is last, and call that commit F. F's
  tree holds everything; the commits before it carry their own tests. If one commit is wanted,
  squash before the merge.
- **17.** **What the V2.3 snapshot checks.** V2.2's snapshot also checked its invariants I3 and I4
  (no fusing of the keyed level's parts) and claim (a) (pool-only candidates equal V2.0's). V2.3
  changes the statements through its view and forms pooled groups of fragments by design, so
  those checks do not carry over as written. `v23_snapshot` records the groups, counts, purity,
  BCubed, one group per statement and the pool size, but no fusing check. *Recommendation:*
  report the pool as measured, as section 1 says, and add no new claim after the freeze.
