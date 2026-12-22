# Sweep 3c decision (#645), 2026-12-22: V2.3 stays 12k

Every variant of every hand-chosen value and every alternative algorithm was grouped on the 18 dev
originals (stage 1). The ones that changed any grouping went through one-seed invariance (stage 2).
None passed. The two nearest went through the full settings: 5 seeds, all 17 rewrites, and the
removal check, working first. See `finalists/`.

| variant | games better / worse or mixed vs 12k | removal W/T/L | invariance cells better/noise/worse | rule losses to V0-V2.2 recovered / newly lost | blind review variant / 12k / tie |
|---|---|---|---|---|---|
| hub cut 6% | 1 / 5 | 2/72/4 | 17/282/7 | 2 / 7 | 2 / 1 / 1 |
| shared state x0.5 | 3 / 4 | 2/89/3 | 14/283/9 | 2 / 5 | 2 / 3 / 1 |

**Neither is strictly better.** Under the user's rule of 2026-12-22, a variant that is not
strictly better may be adopted if it is considerably better. Neither is:
- each one loses more removal rules to 12k than it wins;
- each one adds more new rule losses to the older versions than it recovers;
- the invariance gains are within noise (mean F1 +0.002 and +0.001);
- the blind reviews are split.

12k (`lgref_v23_c3f12k`) is frozen as V2.3 at e3e9d35.

**Caveat.** 12k was tuned on the same dev rewrites that the sweep measures. That favours 12k
in this comparison. The held-out and test runs are the unbiased check.
