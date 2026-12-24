# The subject slot's floor: 2, 3, 4 and 5 (#645, #648, 2026-12-23)

An action's argument names its subject when the legal rules give it enough different constants
(`clauses.discover_subject_slots`). V2.3 at 5e2a425 asks for 2. Tool: `tools/plan/v23audit/slot_floor.py`.

**Rule for adopting, fixed by the main session before the runs:** no removal loss; more rewording cells
better than worse at 5 seeds with a mean of at least 0; no new one-statement group; no order effect. Among
values that pass, the best rewording mean; on an exact tie the smallest value.

| value | originals that change | rewording, 5 seeds, better / worse | mean over 306 cells | removal against V2.3 | new one-statement groups | order effects |
|---|---|---|---|---|---|---|
| 3 | nim, corridor | 7 / 1 | +0.0020 | nim 1/2/0, corridor 1/5/0, homestead 0/45/0 | 0 | 0 of 468 |
| 4 | the same groups as 3 | 9 / 1 | +0.0025 | as 3 | 0 | 0 of 468 |
| 5 | nim, corridor, homestead | not run | - | homestead 0/42/3 (buying, dog, hunt lost) | 0 | not run |

**Value 4 passes and beats 3; value 5 fails.**

- `census.json`: the value can matter on 41 of the 324 inputs. Every other cell is equal by construction
  and counts as 0 in the mean.
- The worse cell at 3 and 4 is nim share_condition (-0.034).
- Only nim and corridor reach the value in the order check (44 of its 468 cases).
- Two originals change, so the evidence comes from few games.
- Royal Chess, seed 0, inspection only: the same numbers at 2, 3 and 4.
