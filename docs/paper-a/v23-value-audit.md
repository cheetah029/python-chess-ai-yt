# V2.3 value audit (#648, 2026-12-22): every hand-chosen value on the frozen method's path

**Question (user, 2026-12-22).** Was every value in V2.3's code varied, tested and measured?

**Scope.** The method is `lgref_v23_c3f12k`, frozen at e3e9d35. The audit covers the lines the
method actually runs, measured rather than read:
- `tools/plan/v23audit/trace.py` traces every line under `lgref/` and `ggp/` while V2.3 normalizes
  and groups the 18 development games' originals and their 17 rewrites, at seed 0 (18 × 18 runs).
- Parsing a file and applying a rewrite are measurement code, so they are not traced.
- No game is played.

**Items.** `tools/plan/v23audit/extract.py` reads the code by syntax tree.
- The V2.3 files (`lgref/identify/` v23, v23_lone, v2, cluster, graph, clauses, heldout_guard) are
  read **statically, every line, run or not**. That is a superset of the executed path, so a branch
  the traced inputs never took, which a held-out game might take, cannot be missed. Each item
  records whether its line ran and whether its function was entered.
- `lgref/bench/methods.py` and `experiments.py` are read on their traced lines only, because their
  other functions are other methods.

It lists:
- every literal (number, string, bool, None);
- every default of a function whose body ran;
- every module constant that a traced line reads, followed across modules;
- every sort, min or max with a key (an ordering or tie-break choice);
- every call into `random`.

Choices that are not literals were added by reading the traced functions, each as a `choice:`
entry: the community detector, the linkage, the minimum group size, amendment 9's alternatives,
12k's steps, and Louvain's library default.

**Classes.** `tools/plan/v23audit/classify.py` gives every item exactly one class:

| class | meaning |
|---|---|
| varied | a record shows the value varied on V2.3's own path (the 3c sweep, or a V2.3 amendment compared on and off) |
| structural | cannot change without changing what is computed (an index, an arity, a name, a uniqueness test, a default every call overrides) |
| moot | on a path V2.3 turns off |
| being screened | in the post-freeze screen of 2026-12-22 |
| NOT VARIED | a real choice with no V2.3 record; `earlier` names the record when an older version varied it |

The registry is `docs/paper-a/v23-value-registry.json`: one entry per file, line, kind and
value, with the source text and the traced line set.

**The test.** `lgref/tests/test_v23_value_registry.py` fails if any of these holds:
- a literal on a traced line has no entry;
- an entry's line no longer reads as recorded;
- a `varied` entry names a record or sweep variant that does not exist;
- a `NOT VARIED` entry has no disclosure;
- a fixed `choice:` entry is missing;
- tracing one game now reaches a line outside the stored set.

Hand-built cases on a fake module check that the test catches what it should:
- a new constant, a new default and a new literal are each caught;
- a changed line is caught;
- an unexecuted function is not audited.

**Rebuild** (after a code change, which would make a new version anyway):

```bash
python tools/plan/v23audit/trace.py .trace.json --rewrites <the 17 rewrites>
python tools/plan/v23audit/classify.py .trace.json > docs/paper-a/v23-value-registry.json
```

**Classification rules for trivial items** (`autoclass.py`), stated once:
- None;
- truth values that are computed;
- 0 in emptiness tests;
- 0-3 and -1 as positions in a term;
- adding 1 as counting;
- GDL keywords;
- record field names;
- message text;
- punctuation.

Items in a function V2.3 never enters on the 324 runs are moot: every such function was checked to
be behind an option V2.3 leaves off, or to be diagnostics or measurement code. Every other item
was judged one by one (`decisions.py`).

## Results (`tools/plan/v23audit/summary.py`)

Traced: 324 runs (18 games x original and 17 rewrites); 2636 executed lines in 9 files; 1409 items.

| class | items |
|---|---|
| varied | 49 |
| structural | 1081 |
| moot | 225 |
| being screened | 9 |
| NOT VARIED | 45 |

### NOT VARIED

- V1's overlap step inside community_rules (generic statements served by several communities, members shared above the overlap threshold) is on; never switched off for V2.3 (V2.2 removes overlap later by its tie rule, so this may have no effect). At methods.py:150.
- the minimum size 2 of a group, family or community: one-statement units are fragments, dropped or re-placed; a minimum of 3 was never tried (methods.detect: communities below 2 dropped). At methods.py:152.
- the no-overlap tie rule hashes the statements' structure, not their text (tie_keys). At methods.py:656. Varied for an older version: `docs/paper-a/lgref-v22-declaration.md### Amendment 2`.
- V2.2's secondary, order-free tie key for C11' is on. At methods.py:657. Varied for an older version: `docs/paper-a/lgref-v22-declaration.md### Amendment 3`.
- V2.2's round 7 (one narrow try at helper placement) is off. At methods.py:659. Varied for an older version: `docs/paper-a/lgref-v22-declaration.md### Amendment 10`.
- V2.2's C12 rule keys are on (keyed=True). At methods.py:681. Varied for an older version: `docs/paper-a/lgref-v22-declaration.md### Amendment 1`.
- no overlap in the final grouping (the pre-test correction #499, the user's choice for V2.2). At methods.py:682. Varied for an older version: `docs/paper-a/lgref-v22-declaration.md### Amendment 1`.
- V2.2's consumer placement (C13) is on. At methods.py:682. Varied for an older version: `docs/paper-a/lgref-v22-declaration.md### Amendment 1`.
- V2.2 amendment 4's majority placement applies to statements the tie keys leave alone ('alone'). At methods.py:890. Varied for an older version: `docs/paper-a/lgref-v22-declaration.md### Amendment 4`.
- V2.2's round 5, pure-only and round 6 rules are on. At methods.py:891. Varied for an older version: `docs/paper-a/lgref-v22-declaration.md### Amendment 8`.
- as line 890 (the set-aside path). At methods.py:899. Varied for an older version: `docs/paper-a/lgref-v22-declaration.md### Amendment 4`.
- V2.2's round 5 and pure-only rules are on (set-aside path). At methods.py:899. Varied for an older version: `docs/paper-a/lgref-v22-declaration.md### Amendment 8`.
- V2.2's round 6 is on (set-aside path). At methods.py:900. Varied for an older version: `docs/paper-a/lgref-v22-declaration.md### Amendment 9`.
- a subject slot needs a class of at least 2 places. At clauses.py:626.
- the terminal closure's default depth 1 (how far terminal's helpers are followed). At clauses.py:713.
- the resolution search bisects in log space (geometric mean); a linear midpoint was never tried. At cluster.py:355.
- the minimum size 2 of a group, family or community: one-statement units are fragments, dropped or re-placed; a minimum of 3 was never tried (cluster.cluster: communities below 2 dropped in each run). At cluster.py:364.
- generic board updates held out of the partition and reattached to every community they serve (hold_out_generic). At cluster.py:365.
- the hub cut never removes a fluent read by fewer than 3 statements (a floor under the 8% fraction). At graph.py:207.
- similarities are rounded to 12 digits before ties are found (expected to make no difference unless two weights differ below 1e-12). At v2.py:79.
- the minimum size 2 of a group, family or community: one-statement units are fragments, dropped or re-placed; a minimum of 3 was never tried (consensus parts of 2+). At v2.py:168.
- a name token must be longer than 2 characters (C3/C9 name tokens). At v2.py:243.
- the minimum size 2 of a group, family or community: one-statement units are fragments, dropped or re-placed; a minimum of 3 was never tried (an action family needs 2+ statements of one shape). At v2.py:470.
- the minimum size 2 of a group, family or community: one-statement units are fragments, dropped or re-placed; a minimum of 3 was never tried (a family of one dissolves). At v2.py:540.
- subject parts need at least 2 different subjects. At v2.py:623.
- majority action means a strict majority (more than half) of keyed callers. At v2.py:734. Varied for an older version: `docs/paper-a/lgref-v22-declaration.md### Amendment 4`.
- part of the minimum group size 2 (choice:min_group_size). At v2.py:1127, v2.py:1128, v2.py:743, v2.py:769, v2.py:809, v23_lone.py:148, v23_lone.py:165, v23_lone.py:173.
- round 6 reads C12's keys with exclusions and parts. At v2.py:883. Varied for an older version: `docs/paper-a/lgref-v22-declaration.md### Amendment 9`.
- the C2 affinity is 'share_weight' (V2.1's alternative 'weight'). At v2.py:1474. Varied for an older version: `docs/paper-a/lgref-v21-freeze.md#**Status`.
- C11 completion is off (V2.1's alternative completion=True). At v2.py:1474. Varied for an older version: `docs/paper-a/lgref-v21-freeze.md#**Status`.
- token split and bridges are on (V2.1 compared token_split=False). At v2.py:1475. Varied for an older version: `docs/paper-a/lgref-v21-freeze.md#**Status`.
- 12k step 1's 'all users in one group' (choice:12k_users_all_one_group). At v23_lone.py:163.
- 12k step 3: a lone role fact joins the setup group (staying alone was the 12j behaviour, compared as 12j against 12k only together with steps 1-2). At choice:12k_role_to_setup.
- 12k tries the users step before the writer step (the reverse order changes results: its mutation test fails 2 tests); never measured on the dev games. At choice:12k_step_order.
- 12k step 1: a lone helper joins its users' group only when ALL its users sit in one group (a majority of users was never tried). At choice:12k_users_all_one_group.
- groups are compared by the MEAN edge weight over their statement pairs (average linkage) in C2's hierarchy, C11's affinity and C11′ placement; single or complete linkage was never tried. At choice:linkage.
- networkx's Louvain stops when a pass gains less than 1e-07 modularity (the library default, networkx 3.2.1; never set or varied). At choice:louvain_threshold.
- the minimum size 2 of a group, family or community: one-statement units are fragments, dropped or re-placed; a minimum of 3 was never tried. One setting used in many places: methods.detect and cluster.cluster min_size, consensus parts, families, C11' groups of 2+ against fragments, 12k's lone placement. At choice:min_group_size.

### being screened

- a statement is also shared with a second community when 25% of its edge weight goes there. At cluster.py:125.
- below 20 statements the hub cut is skipped. At graph.py:65.
- the split rule 'components'. At v2.py:74.
- amendment 2 (a): plumbing re-attaches to the most callee rules, ties to the lowest position (alternative: keep the stub). At choice:a2_plumbing_tie.
- amendment 9 F1's connectivity: any typed edge (alternative: positive C7 weight only). At choice:a9_connectivity.
- amendment 9 F2: a stub is plumbing only if every does move is a variable (alternative: if any). At choice:a9_f2_test.
- amendment 9: a connected piece of 2+ stays a group (alternative: re-attached through C11' as a unit). At choice:a9_piece_2plus.
- amendment 9: re-attachment by C11' mean weight (alternative: the piece's strongest single edge). At choice:a9_reattach.
- amendment 9 F1 splits the unkeyed remainder of each community (alternative: every final group). At choice:a9_split_scope.
