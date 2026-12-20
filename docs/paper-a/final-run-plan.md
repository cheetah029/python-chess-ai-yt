# Final measurement run: the V2.3 verdict on the 18 dev games, and #551 (plan, not started)

**Status:** revised 2026-12-17 after the coordinator's review. **Nothing is started.** The run
starts only when the coordinator says so, after **#601, #602, #582, #604, #592, #605, #583, #603 and
#589 (PR #609)** have merged. Everything runs once, on that final code, with one fresh cache
directory. Each step goes through memguard and `isolated.sh`.

## 1. Scope

- **Games:** the 18 development games.
  - The 11 on main: tictactoe, nim, corridor, breakthrough5, othello4, dropthree, montyhall,
    homestead, breakthrough, kriegtictactoe, kriegmnk_5_5_4.
  - The 7 from #582: connect_four, dobutsu_shogi, drop_shogi_mini, light_cycles_3p,
    peg_solitaire, race_dice, tricks_mini.
  - **No test games.**
  - Every one of the 18 has a reference sheet and full reference variants.
- **The verdict is the strictly-better rule,** V2.3 = 12i against frozen V2.2 and C3F, made
  of:
  1. the displayed-group **removal check**, plain and coverage-corrected, 7 versions (V0, V1,
     V2.0, V2.1, frozen V2.2, C3F, V2.3), with validity;
  2. the **equal-group-count check** (#551): K1 pairwise (main), K2 smallest (variation);
  3. the **invariance battery:** Experiment 4 consistency under all 17 dev rewrites (the six
     old ones, the five new, the five dev rewordings, guarded successor), 5 seeds, 12i against
     frozen V2.2 and C3F, scored as in `out16`;
  4. the **pair check** against the reference sheets: no new wrong pair and no lost right pair
     against frozen V2.2 and against C3F;
  5. **one-statement groups and validity** per game;
  6. **Experiment 1 primary** on every dev game with targeted variants. These are 7 games:
     tictactoe, nim, corridor, breakthrough5, othello4, homestead, breakthrough. The other 11
     have none (the tool skips them). Versions 12i, frozen V2.2 and C3F.
- **Optional:** the reachable-positions analysis, run only for a homestead-like loss (a loss
  that comes from unreachable states).
- **Folded-in code check:** every removal text that also has a row from the old code
  (94e5500) in `.agents/v23/cache` is compared under `tools/codecheck/final_compare.py`'s
  rules (zero `sees` ignored, `scatter.entropy` below 1e-12 ignored). The first real
  difference stops the run and is reported.

## 2. Measured cost per game

**Code and method:** `.agents/plan18h` = claude/games-batch3-dev-578 + the V2.3 branch + #551
+ #589 (PR #609), one job at a time, through memguard. Scripts in `tools/plan/`, records in
`docs/paper-a/runs/plan18/`.

**Columns:**
- *texts*: distinct removal texts of the plain check and the equal-count check together.
- *removal s*: the mean of 3 fixed-seed removals.
- *peak*: maxrss of the removal-check process.
- *inv* and *Exp 1*: for one method (12i).

| game | texts | reference s | removal s | removals total s | peak GB | inv s (1 method) | Exp 1 s (1 method) |
|---|---|---|---|---|---|---|---|
| nim | 40 | 0 | 0.0 | 0 | 0.05 | 14 | 0 |
| tictactoe | 33 | 8 | 1.1 | 35 | 0.23 | 26 | 47 |
| corridor | 70 | 0 | 0.1 | 7 | 0.06 | 32 | 5 |
| montyhall | 32 | 0 | 0.0 | 0 | 0.05 | 17 | — |
| dropthree | 38 | 13 | 1.6 | 62 | 0.30 | 37 | — |
| breakthrough5 | 67 | 39 | 2.1 | 143 | 0.89 | 92 | 339 |
| othello4 | 74 | 31 | 2.5 | 183 | 0.18 | 96 | 255 |
| kriegtictactoe | 55 | 9 | 0.9 | 48 | 0.24 | 34 | — |
| race_dice | 153 | 618 | 41.2 | 6,304 | 2.05 | 247 | — |
| tricks_mini | 106 | 20 | 1.9 | 205 | 0.27 | 75 | — |
| peg_solitaire | 51 | 20 | 3.9 | 201 | 0.87 | 202 | — |
| connect_four | 36 | 82 | 5.9 | 212 | 1.23 | 171 | — |
| light_cycles_3p | 75 | 299 | 38.2 | 2,865 | 1.18 | 36 | — |
| drop_shogi_mini | 137 | 1,653 | 70.8 | 9,700 | 3.17 | 158 | — |
| dobutsu_shogi | 135 | 193 | 11.8 | 1,598 | 0.93 | 126 | — |
| breakthrough | 55 | 1 | 0.2 | 11 | 0.08 | 45 | 11 |
| kriegmnk_5_5_4 | 46 | 98 | 9.1 | 417 | 1.25 | 167 | — |
| **homestead** | **388** | **5,387** | **220.8** | **85,657** | **5.07** | 577 | 4,056 (old code) |

**Notes:**
- Invariance peaks are about 0.1 GB per game. Experiment 1 peaks are at most 1.2 GB on the
  small games.
- Homestead's Experiment 1 time is the out14 run on the old code; it was not remeasured, to
  avoid a second large job next to the homestead build.
- **Homestead's removal time rests on 3 samples** (236 / 217 / 209 s). Amendment 11's run gave
  about 170 s. The plan uses 221 s; 170 s would save about 5.5 h.

**#589's effect** (the same build without and with #589):

| game | peak without #589 | peak with #589 |
|---|---|---|
| race_dice | 3.39 GB | 2.05 GB |
| light_cycles_3p | 6.19 GB | 1.18 GB |
| connect_four | 2.33 GB | 1.23 GB |
| kriegmnk_5_5_4 | 2.83 GB | 1.25 GB |
| dobutsu_shogi | 1.72 GB | 0.93 GB |
| drop_shogi_mini | at least 6.7 GB (stopped by the watchdog) | 3.17 GB |
| homestead | about 7 GB | 5.07 GB |

- Reference-side times are unchanged by #589.
- Homestead's build took 5,387 s on this tree. The old record (24,372 s) is from an earlier code
  and machine state.
- **No game's reference side is too large to fit.**

## 3. Totals (measured, rounded)

| part | one method | for the verdict | hours |
|---|---|---|---|
| reference sides, 18 games | | once | 2.4 |
| removals, plain + #551, 18 games | | once (all versions share the cache) | 29.9 |
| — of which homestead | | | 23.8 |
| — of which the other 17 games | | | 6.1 |
| invariance, 18 games | 0.6 h | 3 methods (12i, V2.2, C3F) | 1.8 |
| Experiment 1, 7 games | 0.2 h small + 1.1 h homestead | 3 methods | 4.0 |
| pair check, singletons, scoring | | | under 0.2 |
| **sum if run one after another** | | | **about 38 h** |

## 4. Order and overlap

**Stream A, the only homestead process (as the coordinator decided, one by default):**
1. Homestead reference side: 1.5 h, peak about 4.3 GB.
2. Homestead removals (plain + #551): 23.8 h, peak about 5.1 GB. The code check compares
   against the old rows as it goes.

**Stream B,** running next to stream A only while memguard shows at least 6 GB free, and never
next to a full test suite:
1. The 17 other games: reference sides and removals, about 7 h. drop_shogi_mini (3.2 GB peak)
   and race_dice (2.1 GB) run one at a time.
2. Invariance, 3 methods × 18 games: 1.8 h, about 0.1 GB.
3. Experiment 1 on the 6 small games with variants, 3 methods: 0.6 h.
4. Homestead's Experiment 1, 3 methods: 3.4 h. Its memory is unmeasured on the new code, so it
   runs only once homestead's removals have finished, or next to them only if memguard shows
   room.

Stream B is about 13 h, so it finishes well inside stream A.

**Wall clock:** about **25–26 h** with the two streams (bounded by homestead's removals), or
about 38 h strictly one after another. Using the 170 s homestead rate instead: about 20 h.

**Memory:**
- Stream A peaks at 5.1 GB; stream B at 3.2 GB (drop_shogi_mini), usually under 1.3 GB.
- Together at most about 8.3 GB, so stream B waits while free memory is below 6 GB.

**Progress lines:**
- One status line per (game, method) and per stage.
- Homestead removals go in a per-version loop, so each version's part writes a line (7 lines,
  about 3.4 h each).
- The reference builds print nothing while working; they are checked every 10 minutes against
  the 1.5 h homestead figure.

## 5. Decisions (user, 2026-12-17)

1. **Experiment 1 covers 6 methods:** 12i, frozen V2.2, C3F, V0 (`random_matched`), V1
   (`lgref`) and V2.1 (`lgref_v21_ra`). The three extra ones run in stream B. This adds
   about 3.4 h of homestead Experiment 1 and 0.6 h on the small games, so stream B becomes
   about 17 h, still inside stream A.
2. **The calendar uses 221 s per homestead removal** (an estimate only): about 25–26 h wall
   clock.
3. **"Start when ready".** Ready means:
   - #583, #604 (pr594b, test fix ad40eee), #606 (#605), #607 (#603) and #609 (#589) are
     merged into main;
   - the coordinator says so;
   - nothing starts before that message.

   The run then uses main's code exactly: a fresh clone of main at that SHA and one fresh
   cache directory. Stream A is homestead only. Stream B is gated by memguard at 6 GB or more
   free, and never runs next to a full suite (#576's suite is held until stream B's large
   games are done).
4. **Reporting:**
   - a progress line per (game, method, stage);
   - an immediate report on the first code-check difference, or on anything that could change
     a number.

## 6. Code check during the run (2026-12-17)

See `tools/codecheck/README.md`.

- **Where it runs:** only where a game's description and reference variants are byte-identical
  to 94e5500's, and on evaluated fields only.
  - Not comparable (changed by #583 / #603): tictactoe, nim, corridor, dropthree, breakthrough.
  - Compared: breakthrough5, othello4, montyhall, homestead, kriegtictactoe, kriegmnk_5_5_4.
    The two Krieg games and #582's games have no old rows.
- **Games with percepts:** accepted only when proven by percept removal (#565).
- **Montyhall:**
  - 22 shared texts;
  - unpatched, 22 rows differ (49 cells, 9 n_changed_atoms, 8 scatter);
  - with `behaviour.has_percepts` patched to False, 0 rows differ.
  - So its new-code numbers are final, and earlier montyhall numbers in V2.3 documents get a note.
- **Homestead has no percepts:** stream A's check is the strict one.
