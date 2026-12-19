# #613: why V2.3 loses at an equal group count. Steps 0–2 (no runs)

**Data:** the final run's records only (`.agents/final/out`, main at 3c0d3f6). Dev games only.

**Scripts:**
- `tools/i613/step0.py`: group sizes, validity and the causes of lost rules.
- `tools/i613/coverage0.py`: how often a closest removal touches none of its rule.
- `tools/i613/step2.py`: D(b) with the "neither matches" control.
- `tools/i613/test_db_size_bias.py`: hand-built cases.

## Step 0: where the reversal comes from

Comparing V2.3's plain removal check with K1 (merged pairwise to the smaller count), the change
sits in a few games:

| against | game | plain | K1 | groups (V2.3 → k) |
|---|---|---|---|---|
| V0 | homestead | 44/0/1 | 8/0/37 | 57 → 28 |
| V0 | drop_shogi_mini | 11/0/2 | 3/0/10 | 15 → 14 (one merge) |
| V0 | breakthrough5 | 1/0/4 | 0/0/5 | 9 → 8 |
| V0 | dobutsu_shogi | 4/0/10 | 3/0/11 | 16 → 15 |
| V0 | tricks_mini | 5/2/1 | 4/3/1 | 17 → 16 |
| V2.1 | homestead | 41/3/1 | 6/2/37 | 57 → 26 |
| V2.1 | dobutsu_shogi | 2/1/11 | 1/1/12 | 16 → 14 |
| V2.1 | corridor | 3/1/2 | 3/0/3 | 9 → 8 |

The other V2.1 differences are small: montyhall 0/5/0 → 0/3/2, kriegtictactoe 1/3/1 → 0/0/0,
tictactoe 0/2/2 → 0/4/0, tricks_mini 0/8/0 → 3/4/1.

**Homestead's lost rules (K1):**
- 35 of 37 are lost on collateral, not on shortfall.
- V2.3's closest removal for a lost rule touches a median 8 (against V0) or 9 (against V2.1)
  statements more than the opponent's.
- After M1, V2.3's largest groups are 31/24/22/20 statements (median 7). V0's are 59/45/32/30
  (median 13.5).
- Validity is 14 of 28 against V0's 13 of 28.
- So M1 does not build one giant group. The loss is not about validity.

**dobutsu_shogi's losses to V0** are already in the plain check (4/0/10 against 3/0/11 at
K1): they do not come from merging.

## Step 1: D(b) favours owning a small, harmless group, by construction

For each rule, D(b) uses each version's closest valid removal, the smallest exactness.

- If that removal touches none of the rule's statements, its exactness is the rule's whole
  shortfall plus the removal's own collateral.
- The shortfall is the same for both versions, so the comparison reduces to **which version owns
  the least harmful group**.
- That one group decides every such rule at once.

The hand-built tests show it:
- 3 unmatched rules, all won by the version with a collateral-1 group: 3/0/0;
- the same rules after that group is merged into a collateral-5 group: 0/0/3;
- a real match (exactness 0) is still decided rule by rule.

How often this is the case, measured (closest removal touching none of the rule's statements):

| | V2.3 | V0 | V2.1 | V2.3 merged to V0's count | V2.3 merged to V2.1's count |
|---|---|---|---|---|---|
| homestead (45 rules) | 22 | 41 | 40 | 35 | 35 |
| drop_shogi_mini (13 rules) | 9 | 9 | 11 | 9 | 9 |
| dobutsu_shogi (14 rules) | 11 | 10 | 10 | 10 | 10 |

So most of D(b)'s verdicts against V0 and V2.1 compare harmless removals, not rule matches.
- Merging removes V2.3's small harmless groups. Unmerged, V2.3 owns many more small groups (57),
  so it nearly always has one.
- The equal-count check therefore mostly measures that size effect, not grouping quality.
- The coverage correction does not remove it: when both coverages are 0 it falls back to the
  same exactness comparison.

## Step 2: the "neither matches" control (scoring only)

Totals over the 18 dev games, V2.3's wins/ties/losses. The control is V0's own removals:
- plain: V0's displayed groups;
- K1: V0 merged to min(V0, V2.3);
- K2: V0 at the smallest count.

| | V0 | V1 | V2.0 | V2.1 | V2.2 | C3F |
|---|---|---|---|---|---|---|
| plain | 85/40/0 | 76/43/6 | 46/61/41 | 46/75/24 | 4/142/2 | 3/145/0 |
| K1 | 38/87/0 | 30/85/10 | 58/60/27 | 12/101/27 | 4/141/3 | 3/144/1 |
| K2 | 36/84/0 | 30/84/11 | 22/89/29 | 11/106/23 | 1/140/2 | 0/141/2 |

- Against V0 the control is circular: V0 is the control, so V2.3 cannot lose (see the note in
  `final-run-results.md`).
- With the control, V2.3 still loses more rules than it wins against V2.1 at equal count
  (12/101/27) and at K2.
- **Not proven yet:** whether a random merge does better or worse than M1. That is step 3, the
  null for M1, and it waits for the coordinator.

## Follow-up (2026-12-19): how much of the plain check is decided by removals that never touch the rule

**Script:** `tools/i613/touching.py` (scoring only, the final run's records). **Tests:**
`tools/i613/test_touching.py`, hand-built cases for each scorer.

**Part 1.** Each rule's D(b) verdict is split by whether each side's closest valid removal
touches at least one of the rule's statements. Cells are V2.3's wins/ties/losses. Each row sums
to the D(b) totals reported before (for example, plain against V0: 85/8/32).

**Part 2.** Candidate measures, scored per rule on the same records. "none" is the number of
rules where neither side has a match; those count as ties.

- **touching:** the closest valid removal among those that touch the rule. A match beats no
  match; two matches compare by exactness.
- **touching_cov:** the same candidates, compared by coverage of the rule first, then by
  exactness.
- **jaccard:** the best structural overlap |R ∩ T| / |R ∪ T| between the rule's statements R and
  a valid removal's touched statements T. Higher wins; 0 means no match.
- **edit_jaccard:** the best stored `edit_jaccard` of a valid removal, which is the overlap with
  the reference's own edit.
- **normalised exactness** (exactness divided by the rule's own changed-atom count) is not
  tabled. Per rule it orders the two sides exactly as exactness does, so it cannot change any
  win, tie or loss; it only changes aggregate sizes.

**Known weaknesses:**

| measure | weakness |
|---|---|
| touching | One touched statement counts as a match, so small groups that clip a rule are still favoured. Rules with no touching removal on either side become uninformative ties. |
| touching_cov | Coverage first favours coarse groups: a group holding the whole rule plus much else beats an exact small one. |
| jaccard | Purely structural, so it ignores behaviour: an overlapping removal that changes nothing still scores. It depends on how the sheet assigns statements to rules. |
| edit_jaccard | Uses the stored reference-edit overlap: it is missing or zero more often (the most "none" rules), and it depends on how the reference variants are built. |
| normalised exactness | No effect on wins, ties or losses. |


### 18 games, plain: D(b) per-rule verdicts by whether each closest removal touches the rule (W/T/L of V2.3)

| against | both touch | only V2.3 touches | only the other touches | neither touches |
|---|---|---|---|---|
| V0 | 8/4/3 | 34/0/3 | 5/1/12 | 38/3/14 |
| V1 | 9/4/6 | 31/1/0 | 5/1/1 | 44/9/14 |
| V2.0 | 8/17/7 | 16/5/4 | 0/0/24 | 22/19/26 |
| V2.1 | 2/23/6 | 20/2/3 | 1/0/6 | 30/31/21 |
| V2.2 | 1/51/0 | 3/2/0 | 0/0/2 | 0/89/0 |
| C3F | 1/53/0 | 2/1/0 | 0/0/0 | 0/91/0 |
| V0 (coverage-corrected) | 9/3/3 | 37/0/0 | 0/0/18 | 38/3/14 |
| V1 (coverage-corrected) | 11/2/6 | 32/0/0 | 0/0/7 | 44/9/14 |
| V2.0 (coverage-corrected) | 15/13/4 | 25/0/0 | 0/0/24 | 22/19/26 |
| V2.1 (coverage-corrected) | 8/19/4 | 25/0/0 | 0/0/7 | 30/31/21 |
| V2.2 (coverage-corrected) | 2/50/0 | 5/0/0 | 0/0/2 | 0/89/0 |
| C3F (coverage-corrected) | 2/52/0 | 3/0/0 | 0/0/0 | 0/91/0 |

### 18 games, plain: candidate measures (W/T/L of V2.3; rules with no match on either side)

| against | touching | touching_cov | jaccard | edit_jaccard |
|---|---|---|---|---|
| V0 | 73/45/35 (none 41) | 76/44/33 (none 41) | 82/43/28 (none 41) | 71/57/25 (none 55) |
| V1 | 76/64/13 (none 56) | 76/59/18 (none 56) | 76/59/18 (none 56) | 67/71/15 (none 67) |
| V2.0 | 38/70/45 (none 37) | 56/60/37 (none 37) | 51/65/37 (none 37) | 38/76/39 (none 53) |
| V2.1 | 38/92/23 (none 52) | 45/84/24 (none 52) | 46/83/24 (none 52) | 44/84/25 (none 61) |
| V2.2 | 7/144/2 (none 61) | 8/144/1 (none 61) | 12/140/1 (none 61) | 6/143/4 (none 72) |
| C3F | 6/147/0 (none 62) | 7/146/0 (none 62) | 7/146/0 (none 62) | 4/148/1 (none 73) |

### 18 games, K1: D(b) per-rule verdicts by whether each closest removal touches the rule (W/T/L of V2.3)

| against | both touch | only V2.3 touches | only the other touches | neither touches |
|---|---|---|---|---|
| V0 | 5/4/3 | 18/0/9 | 2/1/18 | 13/4/48 |
| V1 | 5/5/7 | 19/1/1 | 7/0/2 | 54/8/16 |
| V2.0 | 5/17/7 | 23/2/2 | 0/0/18 | 31/19/21 |
| V2.1 | 0/20/8 | 6/2/6 | 1/0/7 | 12/25/53 |
| V2.2 | 1/50/1 | 3/2/0 | 0/0/2 | 0/89/0 |
| C3F | 1/52/1 | 2/1/0 | 0/0/0 | 0/91/0 |
| V0 (coverage-corrected) | 6/3/3 | 27/0/0 | 0/0/21 | 13/4/48 |
| V1 (coverage-corrected) | 8/2/7 | 21/0/0 | 0/0/9 | 54/8/16 |
| V2.0 (coverage-corrected) | 11/14/4 | 27/0/0 | 0/0/18 | 31/19/21 |
| V2.1 (coverage-corrected) | 7/16/5 | 14/0/0 | 0/0/8 | 12/25/53 |
| V2.2 (coverage-corrected) | 2/49/1 | 5/0/0 | 0/0/2 | 0/89/0 |
| C3F (coverage-corrected) | 2/51/1 | 3/0/0 | 0/0/0 | 0/91/0 |

### 18 games, K1: candidate measures (W/T/L of V2.3; rules with no match on either side)

| against | touching | touching_cov | jaccard | edit_jaccard |
|---|---|---|---|---|
| V0 | 51/52/50 (none 48) | 61/51/41 (none 48) | 65/50/38 (none 48) | 53/66/34 (none 64) |
| V1 | 53/79/21 (none 70) | 60/73/20 (none 70) | 59/73/21 (none 70) | 49/83/21 (none 80) |
| V2.0 | 47/68/38 (none 41) | 57/60/36 (none 41) | 57/62/34 (none 41) | 47/71/35 (none 55) |
| V2.1 | 18/95/40 (none 58) | 31/87/35 (none 58) | 27/87/39 (none 58) | 24/87/42 (none 69) |
| V2.2 | 7/138/8 (none 61) | 8/138/7 (none 61) | 11/135/7 (none 61) | 5/138/10 (none 72) |
| C3F | 6/142/5 (none 62) | 7/141/5 (none 62) | 7/141/5 (none 62) | 4/143/6 (none 73) |

### homestead, plain: D(b) per-rule verdicts by whether each closest removal touches the rule (W/T/L of V2.3)

| against | both touch | only V2.3 touches | only the other touches | neither touches |
|---|---|---|---|---|
| V0 | 2/0/0 | 21/0/0 | 1/0/1 | 20/0/0 |
| V1 | 2/0/0 | 21/0/0 | 1/0/0 | 21/0/0 |
| V2.0 | 7/3/0 | 13/0/0 | 0/0/4 | 18/0/0 |
| V2.1 | 1/3/0 | 19/0/0 | 0/0/1 | 21/0/0 |
| V2.2 | 1/20/0 | 2/0/0 | 0/0/1 | 0/21/0 |
| C3F | 1/20/0 | 2/0/0 | 0/0/0 | 0/22/0 |
| V0 (coverage-corrected) | 2/0/0 | 21/0/0 | 0/0/2 | 20/0/0 |
| V1 (coverage-corrected) | 1/0/1 | 21/0/0 | 0/0/1 | 21/0/0 |
| V2.0 (coverage-corrected) | 8/1/1 | 13/0/0 | 0/0/4 | 18/0/0 |
| V2.1 (coverage-corrected) | 2/2/0 | 19/0/0 | 0/0/1 | 21/0/0 |
| V2.2 (coverage-corrected) | 2/19/0 | 2/0/0 | 0/0/1 | 0/21/0 |
| C3F (coverage-corrected) | 2/19/0 | 2/0/0 | 0/0/0 | 0/22/0 |

### homestead, plain: candidate measures (W/T/L of V2.3; rules with no match on either side)

| against | touching | touching_cov | jaccard | edit_jaccard |
|---|---|---|---|---|
| V0 | 34/2/9 (none 2) | 36/2/7 (none 2) | 38/3/4 (none 2) | 33/9/3 (none 9) |
| V1 | 41/4/0 (none 4) | 39/4/2 (none 4) | 39/4/2 (none 4) | 34/10/1 (none 9) |
| V2.0 | 28/8/9 (none 2) | 31/5/9 (none 2) | 27/9/9 (none 2) | 20/14/11 (none 9) |
| V2.1 | 29/12/4 (none 3) | 30/8/7 (none 3) | 31/7/7 (none 3) | 29/10/6 (none 9) |
| V2.2 | 4/40/1 (none 4) | 5/40/0 (none 4) | 8/37/0 (none 4) | 3/39/3 (none 9) |
| C3F | 4/41/0 (none 4) | 5/40/0 (none 4) | 5/40/0 (none 4) | 3/41/1 (none 9) |

### homestead, K1: D(b) per-rule verdicts by whether each closest removal touches the rule (W/T/L of V2.3)

| against | both touch | only V2.3 touches | only the other touches | neither touches |
|---|---|---|---|---|
| V0 | 0/0/0 | 7/0/3 | 0/0/4 | 1/0/30 |
| V1 | 1/0/0 | 9/0/0 | 2/0/0 | 33/0/0 |
| V2.0 | 4/3/0 | 16/0/0 | 0/0/1 | 21/0/0 |
| V2.1 | 0/2/0 | 5/0/3 | 0/0/3 | 1/0/31 |
| V2.2 | 1/20/0 | 2/0/0 | 0/0/1 | 0/21/0 |
| C3F | 1/20/0 | 2/0/0 | 0/0/0 | 0/22/0 |
| V0 (coverage-corrected) | 0/0/0 | 10/0/0 | 0/0/4 | 1/0/30 |
| V1 (coverage-corrected) | 0/0/1 | 9/0/0 | 0/0/2 | 33/0/0 |
| V2.0 (coverage-corrected) | 5/2/0 | 16/0/0 | 0/0/1 | 21/0/0 |
| V2.1 (coverage-corrected) | 1/1/0 | 8/0/0 | 0/0/3 | 1/0/31 |
| V2.2 (coverage-corrected) | 2/19/0 | 2/0/0 | 0/0/1 | 0/21/0 |
| C3F (coverage-corrected) | 2/19/0 | 2/0/0 | 0/0/0 | 0/22/0 |

### homestead, K1: candidate measures (W/T/L of V2.3; rules with no match on either side)

| against | touching | touching_cov | jaccard | edit_jaccard |
|---|---|---|---|---|
| V0 | 17/7/21 (none 7) | 24/7/14 (none 7) | 24/8/13 (none 7) | 17/16/12 (none 16) |
| V1 | 22/19/4 (none 17) | 26/17/2 (none 17) | 25/17/3 (none 17) | 18/22/5 (none 22) |
| V2.0 | 30/8/7 (none 1) | 30/5/10 (none 1) | 30/6/9 (none 1) | 26/9/10 (none 7) |
| V2.1 | 11/17/17 (none 7) | 17/12/16 (none 7) | 13/12/20 (none 7) | 10/15/20 (none 15) |
| V2.2 | 4/36/5 (none 4) | 5/36/4 (none 4) | 8/33/4 (none 4) | 3/35/7 (none 9) |
| C3F | 4/37/4 (none 4) | 5/36/4 (none 4) | 5/36/4 (none 4) | 3/37/5 (none 9) |

## Steps 3 and 4: not run (2026-12-19)

The two remaining experiments were dropped by the coordinator's decision, because the user
chose the "touching" removal check as the paper's main measure (#615), and that answers the
question:
- step 3: random merges of V2.3 down to the same group count, as a null for merge rule M1;
- step 4: V0 split up to V2.3's count.

They would have cost about 2.3 h per seed on homestead and 5 h per seed on race_dice.
