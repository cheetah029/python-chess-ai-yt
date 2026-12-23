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

**Non-numeric decisions** (user, 2026-12-22 17:05). Every tie-break, aggregation, "which side
wins" rule, on/off switch and seed derivation is a `choice:` entry, counted once. Each entry gives:
- where it is and what it decides;
- whether it can depend on statement order or names, and which rewrites would expose that;
- whether it was ever varied;
- the order-independent alternatives, the principled content-based one first.

Position-dependent ties have priority 1. The on/off switches are the registry's own items (12k's
rule chain and V2.2's flags).

**Reconciliation with an independent reader.** A reader who had not seen the registry listed 108
non-numeric decisions (`v23-independent-decisions.md`). `tools/plan/v23audit/independent.py` maps
every one:
- 34 matched an existing entry;
- 68 are new `choice:` entries, with every field;
- 6 are disputed, each with its reason.

Two are **bugs**, where the code differs from what was declared or documented:
- **#76:** place_alone runs on every one-statement group, though V2.2's declaration says only on
  fragments the tie keys leave alone.
- **#11:** the terminal closure merges fluent and predicate names, against its helper's
  docstring.

Of the other five suspected bugs, four work as declared (#20, #61, #79, #94). #101 was never
declared either way. Eight registry choices were found by the audit alone. The test requires
every independent item to be reconciled, and every choice to name its source.

## Results (`tools/plan/v23audit/summary.py`)

Traced: 324 runs (18 games x original and 17 rewrites); 2636 executed lines in 9 files; 1491 items.

| class | items |
|---|---|
| varied | 58 |
| structural | 1083 |
| moot | 225 |
| being screened | 9 |
| NOT VARIED | 116 |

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
- a predicate that is an argument-dropping variant of several base predicates takes the FIRST base in the order the description defines them. At choice:alias_first_base.
- each consensus run shuffles the statements with Random(seed) starting from the INPUT order, and Louvain visits nodes in that order: a reordered description gives different runs. At choice:consensus_shuffle_from_input_order.
- a helper used from several groups goes to the one keyed caller group when exactly one exists. At choice:consumer_keyed_wins. Varied for an older version: `docs/paper-a/lgref-v22-declaration.md### Amendment 1`.
- a helper's definitions go to the group whose keyed users name the most distinct actions, then the group with the most of its definitions, then total weight, then size, then a content hash. At choice:definitions_whole_order. Varied for an older version: `docs/paper-a/lgref-v22-declaration.md### Amendment 9`.
- a helper moves to the FIRST group of 2+ holding the action's subject-free keyed statements; between two such groups of equal size, the one whose statements come first. At choice:first_group_found.
- groups are compared by the MEAN edge weight over their statement pairs (average linkage) in C2's hierarchy, C11's affinity and C11′ placement; single or complete linkage was never tried. At choice:linkage.
- networkx's Louvain stops when a pass gains less than 1e-07 modularity (the library default, networkx 3.2.1; never set or varied). At choice:louvain_threshold.
- the minimum size 2 of a group, family or community: one-statement units are fragments, dropped or re-placed; a minimum of 3 was never tried. One setting used in many places: methods.detect and cluster.cluster min_size, consensus parts, families, C11' groups of 2+ against fragments, 12k's lone placement. At choice:min_group_size.
- the reading rules visit relation names in ALPHABETICAL order and act on the first match. At choice:name_sorted_rewriting.
- a stub's home is chosen by the COUNT of callee statements in a group. At choice:plumbing_count_aggregation.
- a fragment whose best link to another fragment EQUALS its best link to a group is pooled with fragments (>=). At choice:pool_ties_go_to_pool.
- among tied groups, the largest TOTAL edge weight wins, then the LARGER group. At choice:secondary_tie_total_then_size. Varied for an older version: `docs/paper-a/lgref-v22-declaration.md### Amendment 3`.
- a stray statement moves to the group holding most of its callers, then the larger group; still tied, it stays. At choice:strays_count_then_size. Varied for an older version: `docs/paper-a/lgref-v22-declaration.md### Amendment 9`.
- a set-aside pass-through stub (or twin, or alias) joins the group holding most of its callee's statements; on a tie, the group holding the callee statement that comes FIRST in the description. At choice:tie_plumbing_lowest_callee.
- a fragment tied between groups (after weight, total weight and size) joins the group with the smallest SHA-256 of the statements' structural signatures; an exact hash tie leaves it alone. At choice:tie_structural_hash. Varied for an older version: `docs/paper-a/lgref-v22-declaration.md### Amendment 2`.
- node id = canonical head predicate + "#" + file index; every later "sorted(ids)" sorts by name, then by index as a STRING ("p#10" < "p#2"). At choice:ind_001.
- a variant may not take a base that is itself a variant of it (mutual-variant guard), else any base. At choice:ind_003.
- a `next(f(...))` / `init(f(...))` statement's head predicate is the FLUENT name (so `same_head` links all writers of one fluent and node ids carry the fluent name). At choice:ind_004.
- `legal` action type = functor of the move term; subject = constants at the discovered subject slot. At choice:ind_005.
- subject slot = the constant class with the MOST distinct constants; at least two; a tie between the top two gives no slot. At choice:ind_006.
- "generic effect" if ANY subject-slot position holds a variable (or, with no slot, no constant at all). At choice:ind_007.
- `or` / `and` bodies read as positive; `not` marks everything under it negated. At choice:ind_008.
- a fluent read both positively and negatively in one statement goes into negated_goals, and `graph._shared_state_edges` then treats it as negative only. At choice:ind_009.
- piece_types = any subject constant anywhere in the statement, negated parts included. At choice:ind_010.
- terminal predicates = keywords + their DIRECT callees (depth 1); `_collect_body_predicates` (292-312) adds fluent names from `true(...)`, so a fluent and a same-named predicate are merged in this closure. At choice:ind_011.
- which amendments run and in what order: preprocess (aliases, implied) -> fluent flow -> rules 1/2 alternating to a fixed point -> rule 3 once -> plumb_action filter -> alias callers -> twins. At choice:ind_012.
- alias calls are unfolded inside connectives too, repeatedly (chains). At choice:ind_015.
- fluent flow (amendment 7) runs FIRST, before rules 1/2. At choice:ind_018.
- a fluent-flow bridge = `next(F)` passing variable F whole into a call, or ground `next(c)` calling with move variables only. At choice:ind_019.
- fluent flow composes only the bridge's head and `does` into the callee's rules; the bridge's other conditions (guards) are NOT copied. At choice:ind_020.
- a bridge that passes the fluent into SEVERAL relations is recorded as plumbing of the alphabetically first one (`plumbing.setdefault` inside `for name in sorted(bridges)`); `attacher` then sends it to that relation's group. At choice:ind_021.
- when a rule is reached through several bridges/stubs, the FIRST composition (stub order = occurrence order, i.e. file position) becomes the statement's `raw`; the others only add their features by union (660-670, `action_type` from the first). At choice:ind_022.
- rule 1 needs EVERY occurrence of the relation (class) to be the single call of a pass-through stub at its call position. At choice:ind_024.
- a stub = next/legal head, only `does` literals plus exactly one call, call arguments all variables, head variables covered by call + does. At choice:ind_025.
- a composed `does(R, M)` whose move variable occurs nowhere else is dropped. At choice:ind_026.
- rule 2 applies only when exactly one (role position, move position) pair is consistent over ALL calls; the `does` is put first in the body. At choice:ind_027.
- rule 3 (copies): an unreachable relation with exactly ONE fluent-shaped head position becomes a `next`; move position chosen before role, "so an all-variable position is a role"; a does only if exactly one of each. At choice:ind_028.
- "reachable" = called, at any depth, from statements headed by legal/next/terminal/goal/sees/init. At choice:ind_029.
- a copy is set aside with its twin only if its canonical view equals EXACTLY ONE live statement (several matches: not set aside). At choice:ind_030.
- the vocabulary (aliases #320, subject slots, terminal closure) of a viewed game is re-derived from the FIRST view form of each statement, not from the original text. At choice:ind_033.
- the six edge types and their SUM into one weight (edge kinds added, directed predicate edges both ways => a mutual call counts twice). At choice:ind_035.
- same_head edges skipped between statements whose subject sets are both non-empty and disjoint. At choice:ind_036.
- temporal edges skip a statement's own read-then-write and ubiquitous fluents. At choice:ind_037.
- shared_state edges only between POSITIVE readers. At choice:ind_039.
- legality edge: legal(action) <-> ANY statement reading that action via does (not only next statements). At choice:ind_040.
- co-assignment counts only CORE members of each run's communities (shared members ignored). At choice:ind_048.
- consensus communities = connected components (single linkage) of pairs at or above the share (`>= threshold - 1e-12`). At choice:ind_049.
- a held-out generic statement is shared into EVERY community it has an edge to. At choice:ind_051.
- setup group (C8) = the `init` statements only (role facts join only via 12k). At choice:ind_052.
- k_needed: a key is needed if ANY statement left with it sits in a group where no OTHER statement reads that action. At choice:ind_054.
- rule key = the ONE action a statement is about (legal head or does); subject only when exactly one subject constant is mentioned (positive literals and head, exclusions=True), else None. At choice:ind_055.
- subject parts (amendment 9b): helper definitions whose every clause names exactly one subject in its head constants, >= 2 subjects; key (action, subject) if one action else a hash of predicate name + subject. At choice:ind_056.
- action family = 2+ statements reading `does` that are identical after the action term is replaced by a placeholder and variables are numbered by FIRST OCCURRENCE in BODY ORDER (body NOT sorted). At choice:ind_057.
- a family key OVERRIDES the statement's action key (`keys.update(families)`). At choice:ind_058.
- key_level: one group per key (setup excluded); a community's unkeyed rest kept together. At choice:ind_060.
- attach fragments = one-statement groups plus unplaced statements (incl. consensus-shared members), groups of 2+ only as targets. At choice:ind_063.
- orphans (no positive weight to a group) join each other by best mean weight, connected components. At choice:ind_067.
- pooling (12b) is decided BEFORE ordinary attachment, on the same fragment set. At choice:ind_068.
- frame enders = definitions of relations the frame reads under negation (not true/does/distinct) + other non-frame `next` writers of its fluent. At choice:ind_071.
- pooled fragments join ALL partners at their best positive weight; components become groups. At choice:ind_072.
- placement_gap: a fragment whose best group weight is 0 (or tied) counts as gap 0, i.e. tie-placed. At choice:ind_075.
- majority 'alone' (iii): EVERY one-statement group (not only hash-tie leftovers, despite the docstring at 1498-1500) with a strict-majority action among its keyed direct callers joins that action's subject-free key group of 2+. At choice:ind_076. Varied for an older version: `docs/paper-a/lgref-v22-declaration.md### Amendment 4`.
- definitions kept whole: definitions are statements with one head predicate, EXCEPT legal/next/init/goal/terminal; `role` and `sees` heads are NOT excluded (all role facts are one definition). At choice:ind_079. Varied for an older version: `docs/paper-a/lgref-v22-declaration.md### Amendment 6`.
- pure_only: action-linked predicates are skipped by definitions-whole. At choice:ind_080. Varied for an older version: `docs/paper-a/lgref-v22-declaration.md### Amendment 7`.
- step order on the keyed level: key_level -> consumer placement -> pooling -> attachment -> place_alone -> definitions-whole -> strays. At choice:ind_086.
- plumbing, twins and aliases are re-attached AFTER definitions-whole and strays, BEFORE 12k. At choice:ind_088.
- a set-aside statement with no member in any group becomes a group of its own (then 12k may move it). At choice:ind_092.
- users = statements whose body calls the lone statement's head predicate (by raw name, not canonical alias), keywords excluded. At choice:ind_095.
- any user in the setup group blocks the move. At choice:ind_096.
- fluent rule: join the ONE group (of 2+) changing a fluent the statement reads; several writer groups -> stays. At choice:ind_098.
- Flow reads `not` and `or` bodies as reads (a negated `true` counts), `and` is not flattened. At choice:ind_099.
- 12k reads the ORIGINAL statements (`nodes`), not the V2.3 view forms everything else used. At choice:ind_101.
- lone statements only join groups of 2+ (never another lone one); all decided on the input grouping. At choice:ind_102.
- ownership split: a test site = a non-only conjunct whose variables are bound elsewhere; guards = predicates tested by exactly one other unit; protected = called from outside. At choice:ind_108.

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

### Non-numeric decisions (priority 1 = position-dependent tie)

| priority | decision | where | depends on order? | exposed by | varied? | alternatives (principled first) |
|---|---|---|---|---|---|---|
| 1 | a predicate that is an argument-dropping variant of several base predicates takes the FIRST base in the order the description defines them | lgref/identify/clauses.py:180-200 (detect_predicate_aliases) | yes: dictionary order is first-definition order | reorder, only when a variant matches two bases | NOT VARIED | no alias when the base is ambiguous; the base with the most uses; the base with the smallest structural hash |
| 1 | each consensus run shuffles the statements with Random(seed) starting from the INPUT order, and Louvain visits nodes in that order: a reordered description gives different runs | lgref/identify/v2.py:128-130 (co_assignment); cluster.weighted_graph adds edges in position order (cluster.py:238) | yes: the same seed gives a different shuffle of a reordered description | reorder, permute, scramble (measured: the invariance cells are exactly this effect, damped by the 16-run consensus) | NOT VARIED | sort the statements by structural hash before shuffling (order-free start); more runs (varied: runs_4 to runs_64) |
| 1 | a helper moves to the FIRST group of 2+ holding the action's subject-free keyed statements; between two such groups of equal size, the one whose statements come first | lgref/identify/v2.py:742 (generic_group, used by C13 majority placement) over the level in ordered() order (size, then statement position, v2.py:1527-1530) | yes: position decides between equal-size groups | reorder, only when two such groups exist | NOT VARIED | the group with the strongest total edge weight to the helper; no move when the group is not unique; the larger group, then the structural hash |
| 1 | a variant may not take a base that is itself a variant of it (mutual-variant guard), else any base | clauses.py:184-186 | yes: which of a mutual pair becomes the base follows file order | reorder (statement order); permute where literal order matters | NOT VARIED | neither (no alias for a mutual pair); the one with the smaller structural hash |
| 1 | when a rule is reached through several bridges/stubs, the FIRST composition (stub order = occurrence order, i.e. file position) becomes the statement's `raw`; the others only add their features by union (660-670, `action_type` from the first) | v23.py:442-444, 383-386 | yes: the first composition (stub occurrence order = file position) becomes raw | reorder (statement order); permute where literal order matters | NOT VARIED | read the union of all views in every reader; pick the composition with the smallest structural hash |
| 1 | the vocabulary (aliases #320, subject slots, terminal closure) of a viewed game is re-derived from the FIRST view form of each statement, not from the original text | v23.py:686-688 | yes, through #22 (the first view form) | reorder (statement order); permute where literal order matters | NOT VARIED | derive the vocabulary from the original statements; from all views |
| 1 | action family = 2+ statements reading `does` that are identical after the action term is replaced by a placeholder and variables are numbered by FIRST OCCURRENCE in BODY ORDER (body NOT sorted) | v2.py:458-475 + 428-443 | yes: the ORDER OF LITERALS inside one statement changes its canonical form | permute (literal order inside a statement); reorder only if it reorders literals | NOT VARIED | canonicalise with the body sorted by shape, as v23._canonical_form does |
| 1 | a set-aside pass-through stub (or twin, or alias) joins the group holding most of its callee's statements; on a tie, the group holding the callee statement that comes FIRST in the description | lgref/identify/v23.py:1001-1012 (attacher, amendment 2 (a), also twins and aliases) | yes: position-based tie (members are in statement order) | reorder and permute, only on games where a stub ties between two groups | NOT VARIED | the group with the strongest total edge weight to the callee statements it holds; the structural-hash tie rule C11' uses (order- and name-free), alone on an exact tie; the larger group; keep the stub in the grouping (amendment 2 (a) alternative, being screened); leave the stub apart |
| 2 | node id = canonical head predicate + "#" + file index; every later "sorted(ids)" sorts by name, then by index as a STRING ("p#10" < "p#2") | clauses.py:549-556 | names and positions: node ids are name#index and some sorts read them as strings | reorder (statement order); permute where literal order matters; scramble (renaming) (only where a sort on ids feeds a step that is not order-free) | NOT VARIED | sort by structural signature, then content hash; sort by position explicitly |
| 2 | terminal predicates = keywords + their DIRECT callees (depth 1); `_collect_body_predicates` (292-312) adds fluent names from `true(...)`, so a fluent and a same-named predicate are merged in this closure | clauses.py:712-758 | names: a fluent sharing a name with a predicate | scramble (renaming) | NOT VARIED | separate fluent and predicate namespaces; unbounded closure |
| 2 | which amendments run and in what order: preprocess (aliases, implied) -> fluent flow -> rules 1/2 alternating to a fixed point -> rule 3 once -> plumb_action filter -> alias callers -> twins | v23.py:927-965 | possibly: each step reads the previous one | none expected | NOT VARIED | rule 3 inside the fixed-point loop; fluent flow after rules 1/2 |
| 2 | fluent flow (amendment 7) runs FIRST, before rules 1/2 | v23.py:631-632, 394-449 | possibly: fluent flow runs first | none expected | NOT VARIED | after rules 1/2; inside the loop |
| 2 | a bridge that passes the fluent into SEVERAL relations is recorded as plumbing of the alphabetically first one (`plumbing.setdefault` inside `for name in sorted(bridges)`); `attacher` then sends it to that relation's group | v23.py:430, 446-448 | names: the alphabetically first relation | scramble (renaming) | NOT VARIED | the group holding most of all callees' rules (content); leave the bridge grouped; refuse when several |
| 2 | step order on the keyed level: key_level -> consumer placement -> pooling -> attachment -> place_alone -> definitions-whole -> strays | v2.py:1614-1621 | possibly: each step reads the previous grouping | none expected | NOT VARIED | definitions-whole before attachment; strays before definitions-whole |
| 2 | plumbing, twins and aliases are re-attached AFTER definitions-whole and strays, BEFORE 12k | methods.py:906-907 / v23.py:975-1015 | possibly | none expected | NOT VARIED | attach set-aside statements before the rule level is final |
| 2 | users = statements whose body calls the lone statement's head predicate (by raw name, not canonical alias), keywords excluded | v23_lone.py:158 | names only in the sense of matching a predicate name, no order | scramble (renaming) | NOT VARIED | read through #320 aliases |
| 2 | the reading rules visit relation names in ALPHABETICAL order and act on the first match | lgref/identify/v23.py:360 and 457 (stub and class rules: `for name in sorted(defined)`, first-found loops) | names: renaming can change the visiting order; outcome changes only if two rules interact | scramble (renaming) | NOT VARIED | apply all matches of one pass at once (order-free fixed point); visit by structural hash |
| 2 | a fragment tied between groups (after weight, total weight and size) joins the group with the smallest SHA-256 of the statements' structural signatures; an exact hash tie leaves it alone | lgref/identify/v2.py:1052-1060, 1165-1176 (C11' tie_hash with tie_keys='structure', strict) | no: structural signatures read no position and no name | none (order- and name-free), but the pick is arbitrary among truly tied groups | NOT VARIED (older: docs/paper-a/lgref-v22-declaration.md### Amendment 2) | leave the fragment alone on any tie; keep it in every tied group (overlap); the group with the most statements of the same action key |
| 3 | a class of relations identical up to name is labelled by its alphabetically first member | lgref/identify/v23.py:256 and 908 (rep = min of a same-up-to-name class) | names, but only as a label: equality between canonical forms is the same for any choice | none expected | structural | any fixed label (no effect expected) |
| 3 | a helper used from several groups goes to the one keyed caller group when exactly one exists | lgref/identify/v2.py:781 (consumer_place, C13) | no | none | NOT VARIED (older: docs/paper-a/lgref-v22-declaration.md### Amendment 1) | majority of all callers; strongest total edge weight |
| 3 | a helper's definitions go to the group whose keyed users name the most distinct actions, then the group with the most of its definitions, then total weight, then size, then a content hash | lgref/identify/v2.py:886-925 (round 6, definitions_whole) | no (the last key is a content hash) | scramble only if the hash reads names | NOT VARIED (older: docs/paper-a/lgref-v22-declaration.md### Amendment 9) | homes count first; leave in place on a tie |
| 3 | a `next(f(...))` / `init(f(...))` statement's head predicate is the FLUENT name (so `same_head` links all writers of one fluent and node ids carry the fluent name) | clauses.py:390-404 | no | none | NOT VARIED | head predicate 'next' for all, or (fluent, kind) |
| 3 | `legal` action type = functor of the move term; subject = constants at the discovered subject slot | clauses.py:405-425 | no | none | NOT VARIED | read subject from every constant |
| 3 | subject slot = the constant class with the MOST distinct constants; at least two; a tie between the top two gives no slot | clauses.py:621-628 | no (sorted) | none | NOT VARIED | most positions; union of tied classes |
| 3 | "generic effect" if ANY subject-slot position holds a variable (or, with no slot, no constant at all) | clauses.py:671-687 | no | none | NOT VARIED | ALL positions variable |
| 3 | `or` / `and` bodies read as positive; `not` marks everything under it negated | clauses.py:443-450 | no | none | NOT VARIED | treat disjunction branches separately |
| 3 | a fluent read both positively and negatively in one statement goes into negated_goals, and `graph._shared_state_edges` then treats it as negative only | clauses.py:451-458 | no | none | NOT VARIED | positive if any positive read |
| 3 | piece_types = any subject constant anywhere in the statement, negated parts included | clauses.py:509-529 | no | none | NOT VARIED | positive literals only (as rule_keys does with exclusions) |
| 3 | P1 keeps an alias whose every caller has a terminal/goal head; P2 keeps one whose literal calls a derived relation used elsewhere | v23.py:781-822 | no | none | varied | either alone (C1/C2), neither |
| 3 | alias calls are unfolded inside connectives too, repeatedly (chains) | v23.py:831-850 | no | none | NOT VARIED | top-level only |
| 3 | `legal(R, M)` beside a positive `does(R, M)` with identical arguments is dropped ("implied") | v23.py:853-864 + 315-319 | no | none | varied | keep; drop also when unifiable |
| 3 | a fluent-flow bridge = `next(F)` passing variable F whole into a call, or ground `next(c)` calling with move variables only | v23.py:421-428 | no | none | NOT VARIED | any shared variable |
| 3 | fluent flow composes only the bridge's head and `does` into the callee's rules; the bridge's other conditions (guards) are NOT copied | v23.py:437 + 336-351 | no | none | NOT VARIED | copy guards (full composition, as rule 1 does via stub) |
| 3 | rule 1 needs EVERY occurrence of the relation (class) to be the single call of a pass-through stub at its call position | v23.py:366-372 | no | none | NOT VARIED | majority of occurrences; any occurrence |
| 3 | a stub = next/legal head, only `does` literals plus exactly one call, call arguments all variables, head variables covered by call + does | v23.py:301-311 | no | none | NOT VARIED | allow other guard literals |
| 3 | a composed `does(R, M)` whose move variable occurs nowhere else is dropped | v23.py:322-333 | no | none | NOT VARIED | keep |
| 3 | rule 2 applies only when exactly one (role position, move position) pair is consistent over ALL calls; the `does` is put first in the body | v23.py:478-483 | no (body position of does is only read by order-sensitive readers, see 31) | none | NOT VARIED | majority of calls; append last |
| 3 | rule 3 (copies): an unreachable relation with exactly ONE fluent-shaped head position becomes a `next`; move position chosen before role, "so an all-variable position is a role"; a does only if exactly one of each | v23.py:575-617 | no | none | NOT VARIED | allow several fluent positions; role first |
| 3 | "reachable" = called, at any depth, from statements headed by legal/next/terminal/goal/sees/init | v23.py:530-546 | no | none | NOT VARIED | include role/base/input heads |
| 3 | a copy is set aside with its twin only if its canonical view equals EXACTLY ONE live statement (several matches: not set aside) | v23.py:902-924 | no | none | NOT VARIED | attach to the majority group of all matches |
| 3 | varmove: a variable is never an action name (removed from actions_read / action_type) | v23.py:962-964 + 709-718 | no | none | varied | keep as a wildcard action |
| 3 | set-aside statements (plumbing, twins, aliases) are removed BEFORE the consensus, graph and grouping (they change edge weights, the ubiquity cut and coverage calibration) and re-attached afterwards | methods.py:897-907 | no | none | varied | group them normally; attach before definitions_whole |
| 3 | the six edge types and their SUM into one weight (edge kinds added, directed predicate edges both ways => a mutual call counts twice) | graph.py:97-116, cluster.py:206-243 | no | none | NOT VARIED | max over edge kinds; count a mutual call once |
| 3 | same_head edges skipped between statements whose subject sets are both non-empty and disjoint | graph.py:148-156 | no | none | NOT VARIED | always link; link only identical subjects |
| 3 | temporal edges skip a statement's own read-then-write and ubiquitous fluents | graph.py:165-196 | no | none | NOT VARIED | keep |
| 3 | shared_state edges only between POSITIVE readers | graph.py:234-235 | no | none | NOT VARIED | all readers |
| 3 | legality edge: legal(action) <-> ANY statement reading that action via does (not only next statements) | graph.py:245-255 | no | none | NOT VARIED | next statements only |
| 3 | co-assignment counts only CORE members of each run's communities (shared members ignored) | v2.py:136-140 | no | none | NOT VARIED | include shared |
| 3 | consensus communities = connected components (single linkage) of pairs at or above the share (`>= threshold - 1e-12`) | v2.py:158-169 | no | none | NOT VARIED | average linkage of the share; cliques; > instead of >= |
| 3 | a held-out generic statement is shared into EVERY community it has an edge to | cluster.py:616-636 | no | none | NOT VARIED | strongest community only |
| 3 | setup group (C8) = the `init` statements only (role facts join only via 12k) | v2.py:1566-1567 | no | none | NOT VARIED | init + role + static facts |
| 3 | checked K: the method runs `identify` twice, the second with K limited to the keys `k_needed` finds in the first pass's grouping | v2.py:1510-1525 | no | none | varied | K always; K never |
| 3 | k_needed: a key is needed if ANY statement left with it sits in a group where no OTHER statement reads that action | v2.py:565-574 | no (set loop with break) | none | NOT VARIED | ALL left statements |
| 3 | rule key = the ONE action a statement is about (legal head or does); subject only when exactly one subject constant is mentioned (positive literals and head, exclusions=True), else None | v2.py:629-656 | no | none | NOT VARIED | multi-action keys; subject from any constant |
| 3 | subject parts (amendment 9b): helper definitions whose every clause names exactly one subject in its head constants, >= 2 subjects; key (action, subject) if one action else a hash of predicate name + subject | v2.py:657-665 | no for membership (the hash is only an identity) | none | NOT VARIED | split also with one subject |
| 3 | a family key OVERRIDES the statement's action key (`keys.update(families)`) | v2.py:1590 | no | none | NOT VARIED | keep action key, families as subgroups |
| 3 | K withholds family members of a key whose own group would keep 1..floor statements; with 'own_change' only members that read their own fluent positively and do not merely persist it; a family left with < 2 dissolves | v2.py:520-541 | no | none | varied | withhold all members; 'own'; 'any' |
| 3 | key_level: one group per key (setup excluded); a community's unkeyed rest kept together | v2.py:688-707 | no (part order sorted by key incl. action names, but order unused for membership) | none | NOT VARIED | merge keys with the same action |
| 3 | attach fragments = one-statement groups plus unplaced statements (incl. consensus-shared members), groups of 2+ only as targets | v2.py:1124-1131 | no | none | NOT VARIED | let fragments join fragments first |
| 3 | orphans (no positive weight to a group) join each other by best mean weight, connected components | v2.py:1183-1200 | no | none | NOT VARIED | leave orphans alone |
| 3 | pooling (12b) is decided BEFORE ordinary attachment, on the same fragment set | v2.py:1156-1160 | no | none | NOT VARIED | after attachment |
| 3 | frame guard (12i): a frame fragment whose enders all lie in ONE group of 2+ (none unplaced) is treated as keyed, never pooled | v2.py:1322-1329 | no | none | varied | any enders in one group (majority) |
| 3 | frame enders = definitions of relations the frame reads under negation (not true/does/distinct) + other non-frame `next` writers of its fluent | v2.py:1253-1274 | no | none | NOT VARIED | include positive guards |
| 3 | pooled fragments join ALL partners at their best positive weight; components become groups | v2.py:1352-1363 | no | none | NOT VARIED | best partner only |
| 3 | owns guard (12d): a pooled component every member of which is called from outside it is dropped | v2.py:1368-1370, 1277-1288 | no | none | varied | require only one member unowned |
| 3 | tie guard (12j): a component is kept if ANY member is tie-placed | v2.py:1371-1374 | no | none | varied | ALL members; majority |
| 3 | placement_gap: a fragment whose best group weight is 0 (or tied) counts as gap 0, i.e. tie-placed | v2.py:1300-1308 | no | none | NOT VARIED | treat "no positive group" separately |
| 3 | majority 'alone' (iii): EVERY one-statement group (not only hash-tie leftovers, despite the docstring at 1498-1500) with a strict-majority action among its keyed direct callers joins that action's subject-free key group of 2+ | v2.py:1614-1615, 799-819 | no | none | NOT VARIED (older: docs/paper-a/lgref-v22-declaration.md### Amendment 4) | only strict-tie leftovers (as declared); plurality |
| 3 | definitions kept whole: definitions are statements with one head predicate, EXCEPT legal/next/init/goal/terminal; `role` and `sees` heads are NOT excluded (all role facts are one definition) | v2.py:1616-1621 + 876-882 | no | none | NOT VARIED (older: docs/paper-a/lgref-v22-declaration.md### Amendment 6) | exclude role/sees too |
| 3 | pure_only: action-linked predicates are skipped by definitions-whole | v2.py:874 | no | none | NOT VARIED (older: docs/paper-a/lgref-v22-declaration.md### Amendment 7) | include them |
| 3 | a set-aside statement with no member in any group becomes a group of its own (then 12k may move it) | v23.py:1008-1010 | no | none | NOT VARIED | setup group |
| 3 | any user in the setup group blocks the move | v23_lone.py:160-161 | no | none | NOT VARIED | ignore setup users |
| 3 | fluent rule: join the ONE group (of 2+) changing a fluent the statement reads; several writer groups -> stays | v23_lone.py:168-174 | no | none | NOT VARIED | most writers; weight |
| 3 | Flow reads `not` and `or` bodies as reads (a negated `true` counts), `and` is not flattened | v23_lone.py:46-53, 85-86 | no | none | NOT VARIED | positive reads only; flatten `and` |
| 3 | 12k reads the ORIGINAL statements (`nodes`), not the V2.3 view forms everything else used | methods.py:953 | no | none | NOT VARIED | read the V2.3 view forms, as every other step does |
| 3 | lone statements only join groups of 2+ (never another lone one); all decided on the input grouping | v23_lone.py:178-186 | no | none | NOT VARIED | chain lone placements |
| 3 | ownership split: a test site = a non-only conjunct whose variables are bound elsewhere; guards = predicates tested by exactly one other unit; protected = called from outside | cluster.py:451-496, 499-613 | no | none | NOT VARIED | none proposed |
| 3 | a stub's home is chosen by the COUNT of callee statements in a group | lgref/identify/v23.py:1001 (attacher) | no | none | NOT VARIED | total edge weight; share of the group |
| 3 | a fragment whose best link to another fragment EQUALS its best link to a group is pooled with fragments (>=) | lgref/identify/v2.py:1338-1341 (pool_fragments, amendment 12b) | no | none | NOT VARIED | the group wins a tie (>); leave apart on a tie |
| 3 | among tied groups, the largest TOTAL edge weight wins, then the LARGER group | lgref/identify/v2.py:1065-1078 (_secondary, amendment 3) and 908-917 (definitions_whole) | no | none | NOT VARIED (older: docs/paper-a/lgref-v22-declaration.md### Amendment 3) | the smaller group second; mean instead of total weight; no secondary key |
| 3 | the consensus runs of seed s use seeds 16s..16s+15, so the 5 measured seeds never share a run | lgref/identify/v2.py:117-118 (run_seeds: runs x seed + i) | no | none | structural | any disjoint derivation (no effect expected beyond the seed variation already measured) |
| 3 | a stray statement moves to the group holding most of its callers, then the larger group; still tied, it stays | lgref/identify/v2.py:996-1012 (_strays, round 6) | no | none | NOT VARIED (older: docs/paper-a/lgref-v22-declaration.md### Amendment 9) | strongest total edge weight instead of caller count; stay on any tie |

### The independent reader's 108 decisions, reconciled (bugs, then order-dependent first)

| # | status | registry entry | bug? | priority | order or names | varied? | first alternative |
|---|---|---|---|---|---|---|---|
| 11 | new | choice:ind_011 | BUG | 2 | names: a fluent sharing a name with a predicate | NOT VARIED | separate fluent and predicate namespaces |
| 76 | new | choice:ind_076 | BUG | 3 | no | NOT VARIED (older: docs/paper-a/lgref-v22-declaration.md### Amendment 4) | only strict-tie leftovers (as declared) |
| 2 | matched | choice:alias_first_base |  | 1 | yes (order): a predicate that is a variant of two bases takes the base defined first in th | see entry | refuse when two bases fit |
| 3 | new | choice:ind_003 |  | 1 | yes: which of a mutual pair becomes the base follows file order | NOT VARIED | neither (no alias for a mutual pair) |
| 22 | new | choice:ind_022 |  | 1 | yes: the first composition (stub occurrence order = file position) becomes raw | NOT VARIED | read the union of all views in every reader |
| 33 | new | choice:ind_033 |  | 1 | yes, through #22 (the first view form) | NOT VARIED | derive the vocabulary from the original statements |
| 42 | matched | choice:community_detector |  | 1 | yes (order): Louvain's result depends on node insertion order; the consensus averages it o | see entry | Leiden (already wired, `leiden_detector`), Infomap, label propagation |
| 47 | matched | choice:consensus_shuffle_from_input_order |  | 1 | yes (order): a reordered file gives different shuffled orders, hence different counts | see entry | sort by a content key first, then shuffle |
| 57 | new | choice:ind_057 |  | 1 | yes: the ORDER OF LITERALS inside one statement changes its canonical form | NOT VARIED | canonicalise with the body sorted by shape, as v23._canonical_form does |
| 78 | matched | choice:first_group_found |  | 1 | maybe (names/order): only matters if two groups hold such statements, which key_level norm | see entry | refuse when two |
| 90 | matched | choice:tie_plumbing_lowest_callee |  | 1 | yes (order) | see entry | weight, then structural hash |
| 1 | new | choice:ind_001 |  | 2 | names and positions: node ids are name#index and some sorts read them as strings | NOT VARIED | sort by structural signature, then content hash |
| 12 | new | choice:ind_012 |  | 2 | possibly: each step reads the previous one | NOT VARIED | rule 3 inside the fixed-point loop |
| 18 | new | choice:ind_018 |  | 2 | possibly: fluent flow runs first | NOT VARIED | after rules 1/2 |
| 21 | new | choice:ind_021 |  | 2 | names: the alphabetically first relation | NOT VARIED | the group holding most of all callees' rules (content) |
| 23 | matched | choice:name_sorted_rewriting |  | 2 | maybe (names): the first composition to reach a rule is final | see entry | compute all compositions on the unmodified forms, then iterate |
| 66 | matched | choice:tie_structural_hash |  | 2 | no for order/names, but an arbitrary pick (hash order is a fixed pseudo-random choice) | see entry | leave every remaining tie alone |
| 86 | new | choice:ind_086 |  | 2 | possibly: each step reads the previous grouping | NOT VARIED | definitions-whole before attachment |
| 88 | new | choice:ind_088 |  | 2 | possibly | NOT VARIED | attach set-aside statements before the rule level is final |
| 95 | new | choice:ind_095 |  | 2 | names only in the sense of matching a predicate name, no order | NOT VARIED | read through #320 aliases |
| 105 | matched | lgref/identify/v2.py:243:literal:2 |  | 2 | names, by design | see entry | other tokenisers |
| 4 | new | choice:ind_004 |  | 3 | no | NOT VARIED | head predicate 'next' for all, or (fluent, kind) |
| 5 | new | choice:ind_005 |  | 3 | no | NOT VARIED | read subject from every constant |
| 6 | new | choice:ind_006 |  | 3 | no (sorted) | NOT VARIED | most positions |
| 7 | new | choice:ind_007 |  | 3 | no | NOT VARIED | ALL positions variable |
| 8 | new | choice:ind_008 |  | 3 | no | NOT VARIED | treat disjunction branches separately |
| 9 | new | choice:ind_009 |  | 3 | no | NOT VARIED | positive if any positive read |
| 10 | new | choice:ind_010 |  | 3 | no | NOT VARIED | positive literals only (as rule_keys does with exclusions) |
| 13 | matched | lgref/identify/v23.py:749:default:False |  | 3 | no | see entry | allow several-literal aliases |
| 14 | new | choice:ind_014 |  | 3 | no | varied | either alone (C1/C2), neither |
| 15 | new | choice:ind_015 |  | 3 | no | NOT VARIED | top-level only |
| 16 | new | choice:ind_016 |  | 3 | no | varied | keep |
| 17 | matched | choice:class_representative |  | 3 | no in practice (rep only used for equality tests) | see entry | no classes |
| 19 | new | choice:ind_019 |  | 3 | no | NOT VARIED | any shared variable |
| 20 | new | choice:ind_020 | as declared (amendment 7: "Other conditions in the bridge (guards) are not copied") | 3 | no | NOT VARIED | copy guards (full composition, as rule 1 does via stub) |
| 24 | new | choice:ind_024 |  | 3 | no | NOT VARIED | majority of occurrences |
| 25 | new | choice:ind_025 |  | 3 | no | NOT VARIED | allow other guard literals |
| 26 | new | choice:ind_026 |  | 3 | no | NOT VARIED | keep |
| 27 | new | choice:ind_027 |  | 3 | no (body position of does is only read by order-sensitive readers, see 31) | NOT VARIED | majority of calls |
| 28 | new | choice:ind_028 |  | 3 | no | NOT VARIED | allow several fluent positions |
| 29 | new | choice:ind_029 |  | 3 | no | NOT VARIED | include role/base/input heads |
| 30 | new | choice:ind_030 |  | 3 | no | NOT VARIED | attach to the majority group of all matches |
| 31 | matched | choice:a9_f2_test |  | 3 | no | see entry | all stubs plumbing |
| 32 | new | choice:ind_032 |  | 3 | no | varied | keep as a wildcard action |
| 34 | new | choice:ind_034 |  | 3 | no | varied | group them normally |
| 35 | new | choice:ind_035 |  | 3 | no | NOT VARIED | max over edge kinds |
| 36 | new | choice:ind_036 |  | 3 | no | NOT VARIED | always link |
| 37 | new | choice:ind_037 |  | 3 | no | NOT VARIED | keep |
| 38 | matched | lgref/identify/graph.py:65:constant:20 |  | 3 | no | see entry | `>` |
| 39 | new | choice:ind_039 |  | 3 | no | NOT VARIED | all readers |
| 40 | new | choice:ind_040 |  | 3 | no | NOT VARIED | next statements only |
| 41 | matched | lgref/identify/v2.py:55:constant:0.0 |  | 3 | no | see entry | keep at V1's 0.5 |
| 43 | matched | lgref/identify/cluster.py:355:literal:0.5 |  | 3 | maybe (coverage is from order-dependent Louvain) | see entry | modularity-optimal resolution |
| 44 | matched | lgref/identify/cluster.py:365:default:True |  | 3 | no | see entry | partition everything (`detect(overlap=False)`) |
| 45 | matched | choice:min_group_size |  | 3 | no | see entry | keep singletons |
| 46 | matched | choice:seed_derivation |  | 3 | no | see entry | independent streams |
| 48 | new | choice:ind_048 |  | 3 | no | NOT VARIED | include shared |
| 49 | new | choice:ind_049 |  | 3 | no | NOT VARIED | average linkage of the share |
| 50 | matched | lgref/identify/cluster.py:125:constant:0.25 |  | 3 | no | see entry | `>` |
| 51 | new | choice:ind_051 |  | 3 | no | NOT VARIED | strongest community only |
| 52 | new | choice:ind_052 |  | 3 | no | NOT VARIED | init + role + static facts |
| 53 | new | choice:ind_053 |  | 3 | no | varied | K always |
| 54 | new | choice:ind_054 |  | 3 | no (set loop with break) | NOT VARIED | ALL left statements |
| 55 | new | choice:ind_055 |  | 3 | no | NOT VARIED | multi-action keys |
| 56 | new | choice:ind_056 |  | 3 | no for membership (the hash is only an identity) | NOT VARIED | split also with one subject |
| 58 | new | choice:ind_058 |  | 3 | no | NOT VARIED | keep action key, families as subgroups |
| 59 | new | choice:ind_059 |  | 3 | no | varied | withhold all members |
| 60 | new | choice:ind_060 |  | 3 | no (part order sorted by key incl. action names, but order unused for membership) | NOT VARIED | merge keys with the same action |
| 61 | matched | choice:a9_connectivity | as declared (amendment 9: "any edge, of any type") | 3 | no | see entry | use only edges with positive C7 weight |
| 62 | matched | choice:consumer_keyed_wins |  | 3 | no | see entry | facts too |
| 63 | new | choice:ind_063 |  | 3 | no | NOT VARIED | let fragments join fragments first |
| 64 | matched | choice:linkage |  | 3 | no | see entry | total weight |
| 65 | matched | choice:secondary_tie_total_then_size |  | 3 | no | see entry | smallest group |
| 67 | new | choice:ind_067 |  | 3 | no | NOT VARIED | leave orphans alone |
| 68 | new | choice:ind_068 |  | 3 | no | NOT VARIED | after attachment |
| 69 | matched | choice:pool_ties_go_to_pool |  | 3 | no | see entry | `>` |
| 70 | new | choice:ind_070 |  | 3 | no | varied | any enders in one group (majority) |
| 71 | new | choice:ind_071 |  | 3 | no | NOT VARIED | include positive guards |
| 72 | new | choice:ind_072 |  | 3 | no | NOT VARIED | best partner only |
| 73 | new | choice:ind_073 |  | 3 | no | varied | require only one member unowned |
| 74 | new | choice:ind_074 |  | 3 | no | varied | ALL members |
| 75 | new | choice:ind_075 |  | 3 | no | NOT VARIED | treat "no positive group" separately |
| 77 | matched | lgref/identify/v2.py:734:literal:2 |  | 3 | no | see entry | plurality |
| 79 | new | choice:ind_079 | as declared (V2.2 amendment 6 change 2 excepts only legal, next, init, goal and terminal; role and sees definitions are included) | 3 | no | NOT VARIED (older: docs/paper-a/lgref-v22-declaration.md### Amendment 6) | exclude role/sees too |
| 80 | new | choice:ind_080 |  | 3 | no | NOT VARIED (older: docs/paper-a/lgref-v22-declaration.md### Amendment 7) | include them |
| 81 | matched | choice:definitions_whole_order |  | 3 | no | see entry | most callers |
| 82 | matched | choice:definitions_whole_order |  | 3 | no | see entry | heaviest group |
| 83 | matched | choice:definitions_whole_order |  | 3 | no | see entry | smallest group |
| 84 | matched | choice:definitions_whole_order |  | 3 | no for order/names; arbitrary pick | see entry | stay split |
| 85 | matched | choice:strays_count_then_size |  | 3 | no | see entry | stay on any tie |
| 89 | matched | choice:plumbing_count_aggregation |  | 3 | no | see entry | weight |
| 92 | new | choice:ind_092 |  | 3 | no | NOT VARIED | setup group |
| 93 | matched | choice:12k_role_to_setup |  | 3 | no | see entry | leave alone |
| 94 | matched | choice:12k_step_order | as declared (amendment 12k: step 2 only when nothing uses it; step 4 "otherwise it stays alone") | 3 | no | see entry | fall back to the fluent rule |
| 96 | new | choice:ind_096 |  | 3 | no | NOT VARIED | ignore setup users |
| 97 | matched | choice:12k_users_all_one_group |  | 3 | no | see entry | majority of users |
| 98 | new | choice:ind_098 |  | 3 | no | NOT VARIED | most writers |
| 99 | new | choice:ind_099 |  | 3 | no | NOT VARIED | positive reads only |
| 101 | new | choice:ind_101 | not declared either way: the 12k declaration does not say which statements it reads; a choice that was never stated | 3 | no | NOT VARIED | read the V2.3 view forms, as every other step does |
| 102 | new | choice:ind_102 |  | 3 | no | NOT VARIED | chain lone placements |
| 104 | matched | choice:linkage |  | 3 | no | see entry | complete / single linkage |
| 108 | new | choice:ind_108 |  | 3 | no | NOT VARIED | none proposed |
| 87 | disputed | display order only: group membership does not depend on it (the index space it gives is read for listing and move records) |  | - | yes (order) but membership unaffected | see entry | - |
| 91 | disputed | no alternative: a twin is by definition grouped with its live twin |  | - | no | see entry | - |
| 100 | disputed | a fixed point of shared-variable tracing: not a choice (no alternative computes the same reading differently) |  | - | no | see entry | - |
| 103 | disputed | a consistency check that raises; it decides nothing |  | - | no | see entry | - |
| 106 | disputed | candidate listing order only (the ablation pool), no membership |  | - | yes (order), listing only | see entry | - |
| 107 | disputed | bookkeeping of display candidates; decides no group |  | - | no | see entry | - |
