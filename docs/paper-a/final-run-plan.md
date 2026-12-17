# Final measurement run: V2.3 verdict and #551 (plan, not started)

**Starts only when the coordinator says so,** after #601, #592, #605, #583, #603 and #589 have
merged. Everything runs once, on that final code, with one fresh cache directory. Each step
goes through memguard and `isolated.sh`.

## 1. What runs, in order

1. **Code check against the old rows (folded in).** Every removal text the final run evaluates
   that also exists in `.agents/v23/cache` (rows of 94e5500's code) is compared under
   `tools/codecheck/final_compare.py`'s rules: zero `sees` ignored, `scatter.entropy` below
   1e-12 ignored. The first real difference stops the run and is reported. On the four small
   dev games this already holds: 0 differing rows.
   - #583 / #603 change some dev game descriptions; texts of a changed game have no old row
     and are not compared.
2. **Reference sides,** one per game, built fresh:
   - homestead first: about 6.8 h (24,372 s, `out9/disp_homestead.json`, the only uncached
     build on record);
   - othello4 35 s, tictactoe 8 s, corridor and nim under 1 s (measured 2026-12-17);
   - the verdict's other games are measured at their first build.
3. **The displayed-group removal check** (`v22_display`) for the 7 versions: V0, V1, V2.0,
   V2.1, frozen V2.2, C3F, V2.3 = 12i. Reported plain and coverage-corrected.
4. **The equal-group-count check (#551)** (`lgref.bench.equal_count`): K1 pairwise with V2.3
   against each version, and K2 (all versions at the smallest count). It shares the same row
   cache, so texts already evaluated in step 3 are reused.
5. **Scoring:** D(b) and the coverage correction for both checks; validity per game.
6. **Optional, if the verdict includes them:**
   - the second removal analysis on reachable positions (`v22_reach`), about 127 s per new
     homestead removal (out13);
   - Experiment 1 (about 70 min per version on homestead).

## 2. Size and time (measured)

Distinct removal texts on the dev games (`tools/codecheck/plan_count.py`, 7 versions; K1
focus V2.3):

| game | plain check | equal-count | union (to evaluate) |
|---|---|---|---|
| homestead | 327 | 347 | 388 |
| othello4 | 68 | 54 | 74 |
| breakthrough5 | 60 | 54 | 67 |
| corridor | 59 | 60 | 70 |

**Per new removal:**
- homestead about 170 s: amendment 11's run evaluated 14 in 2,570 s, against 3 in 685 s, so
  the difference gives about 171 s each plus about 170 s fixed;
- othello4 about 4 s; tictactoe about 1 s; corridor and nim under 0.1 s.

**Homestead, one process:** 6.8 h reference side + 388 × 170 s ≈ 18.3 h of removals, so
**about 25 h**. The small dev games together take under 15 minutes.

**Option to halve homestead's removals:** two processes after the reference side is built,
splitting the versions between them and sharing the row cache. That is about 9 h instead of
18 h, but needs about 14 GB (see memory), so only when memguard shows room. It is one more
heavy job and needs the coordinator's go.

## 3. Memory (measured)

- Homestead reference-side build: about 6.6 GB RSS after 25 minutes, still slowly rising.
- Homestead removal run: about 7 GB. A run of this kind was once stopped by the watchdog for
  swap growth (2026-12-15, `~/memguard.log`).
- Small games: under 1 GB.
- So **one homestead job at a time** unless at least 14 GB is free, and never next to a full
  test suite.

## 4. Progress lines

- `v22_display` prints one line per game. The homestead run needs a progress line per unit, so
  the run wraps it in a per-method loop: one record per (game, method), each with its own
  status line.
- `_load_refs` prints nothing while building. Its elapsed time and RSS are checked every
  10 minutes against the 6.8 h figure.

## 5. Still to settle before the start

- The verdict's 18-game list, and which of steps 6's analyses it includes. Test games run only
  if the coordinator says the verdict is the test run.
- Whether to use the two-process option for homestead.
