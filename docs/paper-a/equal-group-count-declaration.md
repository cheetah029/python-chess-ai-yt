# The removal check at an equal group count (#551): declaration, before code

**Status:** draft for the coordinator and the user. No code yet.

## 1. Why

The user's decision of 2026-12-08 asked for two corrections to the displayed-group removal
check (`v22_display`, D(b)), reported next to the plain check:
- the **coverage correction**, built in amendment 9;
- a version in which **every method is held to the same number of groups**, so that cutting
  rules into many pieces cannot win on its own. This one was never built.

A method with more displayed groups has more candidate removals, so it is more likely to have
one close to each reference rule, whatever its quality. The coverage correction penalises
pieces that touch too little of a rule. The equal-count version removes the advantage of
having more pieces at all.

**Versions:** V0 (`random_matched`), V1 (`lgref`), V2.0 (`lgref_v2`), V2.1
(`lgref_v21_ra`), frozen V2.2 (`lgref_v22`), C3F (`lgref_v23_c3f`) and V2.3 (`lgref_v23_c3f12i`).
**Games:** the 8 development games only.

## 2. The group counts today

Displayed groups per game, setup group excluded (from the current code):

| game | V0 | V1 | V2.0 | V2.1 | V2.2 | C3F | V2.3 | sheet rules |
|---|---|---|---|---|---|---|---|---|
| tictactoe | 6 | 6 | 11 | 6 | 5 | 5 | 5 | 4 |
| nim | 8 | 8 | 8 | 7 | 6 | 6 | 6 | 3 |
| corridor | 10 | 10 | 18 | 9 | 10 | 10 | 10 | 6 |
| breakthrough5 | 8 | 8 | 17 | 9 | 9 | 9 | 9 | 6 |
| othello4 | 8 | 8 | 25 | 9 | 9 | 9 | 9 | 7 |
| dropthree | 6 | 6 | 14 | 6 | 7 | 7 | 7 | 5 |
| montyhall | 7 | 7 | 7 | 9 | 10 | 10 | 10 | 6 |
| homestead | 28 | 28 | 85 | 26 | 56 | 55 | 57 | 46 |

Two points stand out:
- V2.0's counts are far above the others.
- On homestead, V2.2 / C3F / V2.3 have about twice V0's and V1's count. That is exactly where
  the equal-count version can change a verdict.

## 3. How a method is brought down to a count k

Groups can only be **merged**. Splitting a group has no method-neutral rule.

**Merge rule (M1, proposed).** Agglomerative merging of the method's displayed groups (setup
group untouched): repeatedly merge the two groups with the highest **mean C7 edge weight**
between them (C11′'s `affinity_weight`, the same statement graph for every method), until
k groups remain.
- **Ties:** the highest total weight, then the smallest merged size, then the smallest pair of
  structural hashes (`structural_keys`; name- and order-invariant).
- A pair with weight 0 can still be merged (the ties decide), so k is always reached.

**Alternatives:**
- **M2, the method's own hierarchy.** For example V2.x's consensus co-assignment or its
  candidate merges. Rejected as the main rule: V0 and V1 have none, so the methods would be
  brought down by different rules.
- **M3, merge by co-assignment share** (C5's consensus at the method's seed). Same objection
  as M2, plus it is seed-dependent.
- **M4, no merging: count-limited scoring.** Score only k of each method's removals, for example
  the k largest groups. Rejected: which k groups to keep is itself a choice that favours
  someone.

## 4. Which k

| option | k | trade-off |
|---|---|---|
| **K1, pairwise (proposed)** | in each comparison A vs B, the finer method is merged down to the coarser one's count | Each comparison is exactly equal-count, and each method is distorted only as much as that pair needs. But a version has a different grouping in each comparison, so there is no single "equal-count V2.3" table. |
| K2, common minimum | per game, the smallest count among all compared versions (e.g. homestead 26, tictactoe 5) | One grouping per version and one table. Harsh: on homestead, V2.2 / C3F / V2.3 lose about 30 groups, so they are judged mostly on the merge rule, not on themselves. |
| K3, the sheet's rule count | per game, the reference sheet's number of rules (homestead 46) | Aligned to the ground truth's granularity. But methods with fewer groups cannot be split, so the counts stay unequal (V0 / V1 at 28 against 46 on homestead). As a cap (min of the method's count and the sheet's) it becomes a partial K2. Uses the sheet to set the method, which the blind references avoid. |
| K4, relative | each method merged by the same fraction | Does not equalise counts. Rejected. |

## 5. Scoring

- For each merged grouping, the displayed-group removals are rebuilt (ownership and
  whole-group deletion, split against the merged rule level, exactly as `v22_display` does).
- The closest valid removal per reference rule, D(b) (with "neither matches" and the
  random-legal control), and the coverage correction are unchanged.
- **Cost:** a merged group is a new intervention text, so it needs a new removal run. Removals
  of groups that the merging leaves untouched are reused from the shared row cache (keyed by
  text). Homestead is the expensive game (about 2 minutes per new removal). It is measured on
  one game first, before the rest are scheduled.
- **Reported next to the plain and coverage-corrected checks:** wins / ties / losses equal-count
  (plain and coverage-corrected), the k used, and the number of merges each method needed.

## 6. Tests (before any measurement)

- Hand-built cases with a known answer:
  - three groups, one pair clearly heaviest: merged first;
  - a weight tie resolved by total weight;
  - a full tie resolved by the hash, the same result after renaming and reordering;
  - k equal to the current count changes nothing;
  - the setup group is never merged.
- **Pairwise K1:** the coarser method is untouched and the finer reaches exactly its count.
- A mutation check: merge by the lowest weight instead and a test fails.

## 7. Open choices for the user (the proposal in bold)

1. **Merge rule:** **M1, mean C7 weight**, the same for every method (M2 / M3 rejected as
   method-dependent).
2. **k:** **K1, pairwise**, with K2 (common minimum) reported as the variation. K3 is listed but
   not proposed.
3. **Ties:** **mean weight, then total weight, then smaller merged size, then structural hash.**
4. **Code base:** V2.3's methods are not on main until PR #601 merges. This branch starts from
   main, so V2.3 / C3F are measured after #601 merges, or from a clone with both branches
   merged.

## 8. Decision (user, 2026-12-16) and implementation

- **The user's decision:** "Pairwise plus smallest". K1 (pairwise) is the main check; K2 (every
  version merged to the game's smallest count) is the variation.
- **Accepted:** merge rule M1 (mean C7 weight) and the tie order (mean, total, smaller merged
  size, structural keys).
- **Code:** `lgref/bench/equal_count.py`. It contains:
  - `merge_down`, `merged_grouping`, `pairwise` (K1), `smallest` (K2);
  - `run`: one game, one record, rows as `v22_display.game_rows`, with the shared row cache;
  - `score`: D(b) plus the coverage correction. The coverage correction is copied from
    `v23_alias_variants.coverage_d`, which is not on main.
- **Labels in a record:** `A|B` is A merged for its comparison with B; `A@min` is A at the
  K2 count.
- **Tests:** `lgref/tests/test_equal_count.py`, 8 hand-built cases:
  - the heaviest pair first;
  - mean, not total;
  - a mean tie decided by total;
  - a full tie decided by structure, the same under renaming and reordering;
  - k at the current count changes nothing;
  - the setup group never merged;
  - K1 merges only the finer method;
  - K2 brings every version to the minimum.
- **Mutation:** merging the lowest mean first fails 3 tests.
- **Measurement:** one game first, with the rate reported before the rest are scheduled.
  V2.3 and C3F are measured after PR #601 merges.
