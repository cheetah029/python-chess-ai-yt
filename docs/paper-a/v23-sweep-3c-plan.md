# V2.3 sweep (finish plan 3c, #645): plan, declared 2026-12-22 before scoring

User decision (2026-12-22): run the sweep before the freeze, and finish quickly (time box
16:00 that day). Frozen-candidate V2.3 (12k, `lgref_v23_c3f12k`) is compared with variants of
itself. Each variant changes one hand-chosen setting, or replaces Louvain with another
algorithm inside the same pipeline. Only the 18 development games are used.

## 1. Hand-chosen values: varied before, and in this sweep

| setting | 12k | varied before? | this sweep |
|---|---|---|---|
| edge weights: legality / shared state / same definition / across a turn / direct use | 3 / 2.5 / 2 / 1.5 / 1 | V1 only, by BCubed (Experiment 3, `runs/exp3_dev.json`, 2026-11-27) | each ×0, ×0.5, ×2; all equal |
| ending edge | off | V1 0.5 vs off (V2.0 declaration) | 0.25, 0.5 |
| co-activation, co-use edges | off | V1 (cluster.py note; #321) | 0.5, 1 |
| hub cut | 8% | V1 (Experiment 3) | 4, 6, 10, 12, 16% |
| coverage tolerance | 3% | V1 (Experiment 3) | 0, 1, 2, 5, 10% |
| resolution bounds / steps | 0.5-64 / 10 | no | 0.25-128; 6, 14 |
| consensus runs | 16 | no | 4, 8, 32, 64 |
| consensus share | 0.9 | V2.0: 0.5-0.9 (`v2_fix_threshold_dev.json`) | 0.5, 0.6, 0.7, 0.8, 0.95, 1.0 |
| split rule | components | V2.0: equal to 'largest' | no |
| pool tie tolerance ε | 0.03 | 12j: constant on [0, 0.0625) | 0, 0.0625, 0.1 |
| `identify()` options (rounds, keys, families, pool rule…) | as frozen | each adopted as an amendment, strictly better than the one before (amendments 1-12k; V2.2 grid) | no |
| amendment 9's alternatives (connectivity, F1 parts, re-attachment, F2 test) | as declared | **no**, deferred to this sweep | **not in the time box: disclosed** |
| k in K (amendment 10) | chosen | 1, 2, 3 | no |
| algorithm | Louvain | Leiden as a whole-method baseline, V1 only | Leiden, Infomap, Walktrap, fast-greedy, label propagation, leading eigenvector (igraph), in the same pipeline |

**Measurement constants:**

| constant | value | varied before? | now |
|---|---|---|---|
| base / variant / validity games | 200 / 50 / 40 | #631 (25/6, 25/1, 25/0, 50/12); 40 checked once | no |
| variant stop / own-play stop | 2 × L / 4 × L | #627 / #630 (1-32 × L) | no |
| invariance seeds | 5 | no | 1 in screening |
| Experiment 2 draws | 30 | no | no |
| "useful removal" bound | exactness < reference size (strict) | no | **≤ as a variation**, rescored from the records |
| fewer games | 25 / 6 | #631 | no |

## 2. Stages

| stage | what | cost (measured) | continues if |
|---|---|---|---|
| 1 | group the 18 originals (seed 0); hash; count one-statement groups | 25 s per variant | no new one-statement group |
| 2 | invariance, 1 seed × 17 rewrites, cell by cell against 12k's seed 0 | about 10 min per variant (12k's 5 seeds: 3,121 s; variants 0.75-0.8×); about 100 MB | no cell more than 0.01 below 12k |
| 3a | removal check (working first), games whose groups differ, new texts only, final run's row cache | by new texts | — |
| 3b | invariance at 5 seeds × 17 rewrites | about 45-52 min | — |
| choice | strictly better than 12k under the #638 verdict, no game lost | | at most two iterations |

- **Declared:** stages 1-2 only screen; the choice is made at full settings (3a, 3b). The screen
  can miss a variant whose seed-0 cell dips more than 0.01 but is noise over 5 seeds.
- The removal cache is at the final run's sampler stage (before #627/#630), like 12k's own
  records. This is for selection only; the held-out and test runs use the new sampler.
- **Parallelism:** 1 job until the full suites end (about 10:50), then 4-5 via memguard.
- **The 64 removal losses to the four oldest versions** (audit): for every finalist, and for the
  stage-1 variants with finer groups on breakthrough, race_dice or tricks_mini, the report gives
  how many of the 64 they recover and at what cost. This is the evidence for "no fix free of
  losses elsewhere", or a fix.

## 3. Stage 1 results (54 variants, 09:00-09:08)

`.agents/sweep3c/.out/s1_summary.txt`. 12k has no one-statement group on the dev games.
- **Identical to 12k on all 18 (10):** runs 8, 32; coverage 2%; ε 0, 0.0625, 0.1; co-activation
  and co-use at 0.5 and 1.
- **Add a one-statement group, stop (6):** shared state ×2, direct use ×0 and ×2, same
  definition ×0, all equal, label propagation.
- **Differ on 1-18 games (38):** to stage 2 (Leiden on 5 games, Infomap 16, Walktrap 17,
  fast-greedy 14, leading eigenvector 16).

Code: `tools/sweep3c/` (`variants.py`, `stage1.py`, `stage2.sh`, `run_variant.py`). Results: one
file per variant in `.agents/sweep3c/.out/`, each with a status line.
