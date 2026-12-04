# Saved game records

Where Royal Chess game records are saved, how a record says which engine
made it, and which records predate the #406 fix.

## Where records are saved

| Where | Written by | Tracked by git |
|---|---|---|
| `results/game-records/version-tables/<game>/<A>_vs_<B>/game<i>.json.gz` | `lgref.experiments.versions` (`--records` / `VERSIONS_RECORDS`) | no; bundled to GitHub Releases by `lgref/core/release.py` |
| `results/game-records/depth4-phase/<phase>/game<i>.json.gz` | the depth-4 per-phase check | no; bundled as above |
| `data/variant_*_50_games.json` | `src/collect_variant_data.py` (April 2026) | yes |
| run folders under `.agents/` and the session scratchpad | experiments, races, version-table cells | no (local only) |

The window's own saves (Copy, PGN dialog) store moves, not distance
counts, and replay through the notation code, which always reset the
counts on a boulder capture. They are not affected by #406.

## Which engine made a record

Every record from `GameEngine.get_game_record().to_dict()` carries an
`engine` field (added 2026-12-03):

```json
"engine": {"fixes": ["406-king-boulder-resets-counts"],
           "commit": "<git HEAD of the engine's tree>", "dirty": false}
```

`fixes` lists the rule fixes the engine carries (`ENGINE_FIXES` in
`src/engine.py`); a record without an id was made before that fix.
`commit` is the HEAD of the tree the engine was loaded from (null outside
git), `dirty` whether its tracked files differed from HEAD. Version-table
records hold the referee's record under `engine_record`, so the stamp
there names the referee.

## Records saved before the #406 fix

Commit 05b9347 (PR #407, merged 2026-11-27 15:18 PST) made a king
capturing the boulder **reset** the Tiny Endgame distance counts, as
RULEBOOK.md says. Before it `GameEngine` **incremented** them on that
turn. Records saved by the engine before the fix store higher counts in
the turns after such a capture, but only when the Tiny Endgame was
already active. Every move in an old record stays legal on replay,
because the old counts were only more restrictive. A record in which no
king took the boulder inside an active Tiny Endgame stores exactly the
counts the fixed engine would.

`tools/records_before_406.py` finds and marks them. It never changes a
record: each folder holding pre-fix records gets a sidecar note,
`RECORDS-BEFORE-406-FIX.md`, listing them.

```bash
python3 tools/records_before_406.py scan results/game-records data --mark
```

It dates a record by, in order: the `engine` stamp; the record's own
counts after a boulder capture in the Tiny Endgame (reset or
incremented, which is exact); for a version-table game, its referee,
pinned at 591414c / 14fb281, both before the fix (see
`docs/experiments/version-win-rates.md`), so every Royal Chess
version-table record is pre-fix whenever it was saved; otherwise the
time it was saved (the commit time for a file git tracks, or for a byte
copy of one, else the file's modification time). The boulder capture is
found without a replay: the boulder starts on the intersection, moves
only by boulder turns, and only a king may take it.

### Count on 2026-12-03 (23:41)

| Folder | Engine records | Pre-fix (dated by) | A king took the boulder | ...inside an active Tiny Endgame |
|---|---|---|---|---|
| `results/game-records/version-tables/royal` | 497 | 497 (referee) | 56 | 0 |
| `results/game-records/depth4-phase` | 21 | 21 (file time) | 5 | 0 |
| `data/` | 200 | 200 (commit time) | 4 | 0 |

The same scan of the local copies and logs under `.agents/` (version-table
cell logs, archived scratchpads, clones' copies of `data/`: 7,601 records)
and of the session scratchpad (600) found every record pre-fix and again
none with a boulder capture inside the Tiny Endgame. The version-table
folder grows while its jobs run; rerun the scan for a current count.

**No saved record contains a king capturing the boulder inside an active
Tiny Endgame, so no saved record's stored counts differ from what the
fixed engine would store.** Kings took the boulder in 65 of the 718
original records, always before the Tiny Endgame was active. The marks
are provenance: these records were made by an engine without the fix.

Checked against a replay: on a sample of 19 records that the current
engine can replay (version-table and depth-4 records; the April
`data/` games use older rule variants and diverge), the boulder captures
the tool finds are exactly the turns where the replayed king lands on
the boulder.
