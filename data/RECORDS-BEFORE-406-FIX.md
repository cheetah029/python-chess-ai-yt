# Records saved before the #406 fix

Written by `tools/records_before_406.py`; the records themselves are unchanged.

Commit 05b9347 (PR #407, merged 2026-11-27 15:18 PST) made a king capturing the boulder reset the Tiny Endgame distance counts. Before it the engine incremented them, so the turn records after such a capture, inside an active Tiny Endgame, store higher counts than the rule gives. Every move stays legal on replay: the old counts were only more restrictive. Records with no such capture store the same counts the fixed engine would.

| file | saved | dated by | engine records | with differing counts |
|---|---|---|---|---|
| variant_exclusion_zone_50_games.json | 2026-04-11 18:05 | commit time | 50 | 0 |
| variant_freeze_50_games.json | 2026-04-11 18:05 | commit time | 50 | 0 |
| variant_freeze_v2_50_games.json | 2026-04-11 19:46 | commit time | 50 | 0 |
| variant_original_50_games.json | 2026-04-11 18:05 | commit time | 50 | 0 |

200 pre-fix engine records in 4 files; 0 of them contain a king capturing the boulder inside an active Tiny Endgame, the only case whose stored counts differ.
