# V2.3 value audit (#648, 2026-12-22, updated 2026-12-23 for the final method)

**Question (user, 2026-12-22).** Was every value in V2.3's code varied, tested and measured?

**Update, 2026-12-23.** V2.3 is now the order-free amendment, `lgref_v23_c3f12l` (#653), audited at
method code 5e2a425. The first audit was of 12k (e3e9d35). Four things changed:
- The amendment's own decisions are registered (`tools/plan/v23audit/amendment.py`, keys `choice:o_...`).
- Every step of 12k that read the writing order, a name or an arbitrary pick says what replaced it.
- Older decisions now cite the sweep's result for each alternative (`evidence.py`). **Most of those
  alternatives were run on 12k, not on the final method.** Each entry says which.
- Decisions nothing had varied were run on the final method (`new_choices.py`).

**What the first audit's tests missed, found by hand-built games** (`lgref/tests/order_free_games/`,
`order_free_check.py`, `hidden_picks.py`):
- The 18 development games never reach some order-dependent steps, so the property test passed while
  the method still read the writing order: conditions of one shape in action families, the alias
  search, and rules read through two callers.
- The property test's renaming ignored its seed, so each game's 10 trials were one renaming.
- A definition tied between groups went to the smallest hash, an arbitrary pick.
- A statement several callers read differently kept the first caller's reading, hidden by the
  standard form.
All are fixed in the method (#653) or the test, and each has a test here.

**Scope.** The audit covers the lines the
method actually runs, measured rather than read:
- `tools/plan/v23audit/trace.py` traces every line under `lgref/` and `ggp/` while V2.3 normalizes
  and groups the 18 development games' originals and their 17 rewrites, at seed 0 (18 × 18 runs).
- Parsing a file and applying a rewrite are measurement code, so they are not traced.
- The consensus is traced in full on each original; on the rewrites its counts come from a cache, and
  `consensus_gaps.py` lists every consensus line no original reached.
- No game is played.

**Items.** `tools/plan/v23audit/extract.py` reads the code by syntax tree.
- The V2.3 files (`lgref/identify/` v23, v23_order, v23_lone, v2, cluster, graph, clauses, heldout_guard) are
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
| being screened | no longer used: every screen has ended |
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

Two were **bugs** in 12k, where the code differed from what was declared or documented; both are
corrected in V2.3:
- **#76:** place_alone runs on every one-statement group, though V2.2's declaration says only on
  fragments the tie keys leave alone.
- **#11:** the terminal closure merges fluent and predicate names, against its helper's
  docstring.

Of the other five suspected bugs, four work as declared (#20, #61, #79, #94). #101 was never
declared either way. Eight registry choices were found by the audit alone. The test requires
every independent item to be reconciled, and every choice to name its source.

