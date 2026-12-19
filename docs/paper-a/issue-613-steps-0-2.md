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
