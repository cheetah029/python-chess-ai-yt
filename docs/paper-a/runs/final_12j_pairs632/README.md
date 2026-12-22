# 12j development results, rescored with the corrected pair check (#632)

These are the records behind `runs/final_12j/` (`.agents/final12j/out`), rescored by
`lgref.bench.final_verdict --version lgref_v23_c3f12j` after #632. The pair check now
counts every pair of statements that share a group, so the overlapping groupings of V0 and
V1 keep all their pairs. `pairs_last_group` in `final_scores.json` is the count before #632,
and it equals `runs/final_12j/` exactly.

- No strict verdict changes.
- One net-pairs variation changes: tictactoe against V1, from "loses" to "strictly better".
- Only V0's and V1's pair counts change.

`runs/final_12j/` stays as written. See the Departures entry dated 2026-12-20 (#632) in
`protocol.md`.
