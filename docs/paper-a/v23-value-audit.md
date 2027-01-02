# V2.3 value audit (#648, 2026-12-22, updated 2026-12-23 for the final method)

**Question (user, 2026-12-22).** Was every value in V2.3's code varied, tested and measured?

**Update, 2026-12-23.** V2.3 is now the order-free amendment, `lgref_v23_c3f12l` (#653), audited at
method code b44e2e7. The first audit was of 12k (e3e9d35). What changed:
- The amendment's own decisions are registered (`tools/plan/v23audit/amendment.py`, keys `choice:o_...`).
- Every step of 12k that read the writing order, a name or an arbitrary pick says what replaced it.
- Older decisions now cite the sweep's result for each alternative (`evidence.py`). **Most of those
  alternatives were run on 12k, not on the final method.** Each entry says which.
- Decisions nothing had varied were run on the final method (`new_choices.py`).

**Update, 2026-12-25.** Audited again at the final method code, 3d447f5: 2,019 items, 259 varied, 1,475 structural, 284 on paths V2.3 never uses, 1 never varied (the reference sheets).
- The steps added on 12-24 and 12-25 are in `amendment.py`; their items are keyed by the line's own text in `table_12_25.py`.
- Six measurement settings listed as never varied were varied on 12-25 (`runs/measurement_variations/`).
- Counts and lines quoted further down are those of the audit at b44e2e7.
- What this audit could not see and independent code reviews found: a misread `knows`, an order-dependent pick in a step written the same day, copies missed, `p` and `(p)` read
  differently. A complete list of decisions is no proof that the code makes them as described.

**Update, 2026-12-26.** Audited again at the final method code, 4706df0: 2,094 items, 261 varied, 1,545 structural, 287 on paths V2.3 never uses, 1 never varied (the reference sheets). The measuring
functions' registry is at the same code; its lines were moved from the trace of 657a21e and checked by a new trace.

**Second update, 2026-12-26.** Audited again at 3ec444d, after pieces 14 to 18: 2,259 items, 268 varied, 1,703 structural, 287 on paths V2.3 never uses, 1 never varied (the reference sheets).

**Third update, 2026-12-26.** Audited again at 905219e, after copies are found in any argument order: 2,449 items, 273 varied, 1,878 structural,
297 on paths V2.3 never uses, 1 never varied (the reference sheets).

**Fourth update, 2026-12-27.** Audited again at b5e5cbc, after pieces 20 and 21 and the certain end of the Louvain step: 2,599 items, 280
varied, 2,021 structural, 297 on paths V2.3 never uses, 1 never varied (the reference sheets).

**Fifth update, 2026-12-27.** Audited again at 64b306a, after a table's users are counted by definition and the endings step was repaired: 2,621 items,
280 varied, 2,043 structural, 297 on paths V2.3 never uses, 1 never varied (the reference sheets).

**Sixth update, 2026-12-27.** Audited again at c846881, after the texts became valid GDL, tables and messages: 2,835 items, 289 varied, 2,248 structural,
297 on paths V2.3 never uses, 1 never varied (the reference sheets). The measures were traced again too: 2,730 items, 9 never varied.

**Seventh update, 2026-12-28.** Audited again at ae25b45, after the repairs of the last review: 2,872 items, 290 varied, 2,273 structural, 308 on paths V2.3 never uses,
1 never varied (the reference sheets). The measures: 2,742 items, 9 never varied.

**Eighth update, 2026-12-28.** Audited again at 3a4bb62, after the review of those repairs: 2,880 items, 290 varied, 2,280 structural, 309 on paths V2.3 never uses,
1 never varied (the reference sheets). The measures: 2,742 items, 9 never varied.

**Ninth update, 2026-12-28.** Audited again at 13c567c, after the whole of Royal Chess was read again and the measuring code reviewed: 2,909 items, 292 varied, 2,306 structural, 310 on
paths V2.3 never uses, 1 never varied (the reference sheets). The measures: 2,995 items, 9 never varied (the rewording code is traced too now, because the new check of the records makes every rewording).

**Tenth update, 2026-12-29.** Audited again at 8b2ef3b1, after the steps for descriptions that mean the same: 3,716 items, 315 varied, 3,084 structural, 316 on
paths V2.3 never uses, 1 never varied (the reference sheets). The shares in `turn_records` and `one_state` had been listed as varied before anyone had varied them; found while this
list was made, and done (`runs/equivalent/README.md`).

**Eleventh update, 2026-12-30.** Audited again at 71190b0d, after the steps for memories, turns and Royal Chess's mixed groups: 4,332 items, 332 varied, 3,640 structural, 359 on
paths V2.3 never uses, 1 never varied (the reference sheets). The values of the new steps were varied on the 18 originals, Royal Chess and 521 rewordings of hand-made games, or on ten to twelve development games (`runs/equivalent/README.md`).

**Twelfth update, 2027-01-01.** Audited again at 67218d74, after the repairs of reviews 38 to 50: 5,020 items, 352 varied, 4,224 structural, 443 on
paths V2.3 never uses, 1 never varied (the reference sheets). The measuring code had changed on 12-31 (a game where one version's removals never end, and a stricter record check)
and its list had not been made again; found by its test, traced again and done: 3,173 items, 9 never varied.
The rule that "what stays" is no effect of a move, which several steps use, had not been listed as a decision; it was varied and listed the same day.

**What the first audit's tests missed, found by hand-built games** (`lgref/tests/order_free_games/`,
`order_free_check.py`, `hidden_picks.py`):
- The 18 development games never reach some order-dependent steps, so the property test passed while
  the method still read the writing order: conditions of one shape in action families, the alias
  search, and rules read through two callers.
- The property test's renaming ignored its seed, so each game's 10 trials were one renaming.
- A definition tied between groups went to the smallest hash, an arbitrary pick.
- A statement several callers read differently kept the first caller's reading, hidden by the
  standard form.
- The standard form's labels were made outside the amendment's scope, with 12k's rules (`scope_check.py`).
- Different cases of one action read as a shared rule (8cf9d2d), found by blind review of the Royal Chess
  groups; no development check could see it (`runs/sweep_3c/extra/families/`: jump_capture).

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

## Results (`tools/plan/v23audit/summary.py`)

(The audit as it stood at b44e2e7. Now: 3,716 items listed, 315 varied, 3,084 structural (indexes, keywords, record names), 316 on paths V2.3 never uses, 1 never varied (the reference sheets).)

Traced: 324 runs (18 games x original and 17 rewrites); 3005 executed lines in 10 files; 1792 items.

| class | items |
|---|---|
| varied | 226 |
| structural | 1297 |
| moot | 260 |
| being screened | 0 |
| NOT VARIED | 9 |

### NOT VARIED

- the ownership split lifts a restriction (a guard) only when exactly one other group or statement tests it; one that several test is kept. Any number of users was never tried. It decides what a removal does, not any group. At choice:split_guard_one_unit.
- a condition is a pure test when the other positive conditions bind all its variables and it is not the only condition; only such a condition can be lifted. No other definition was tried. It decides what a removal does, not any group. At choice:split_test_site.
- the 18 development games. At protocol:dev_games.
- games with at most 10,000 states are enumerated whole, larger ones sampled. At protocol:exhaustive_limit.
- invariance is scored with BCubed F1 against the original grouping. At protocol:invariance_metric.
- the hand-written reference sheets of each game (the user doubts they are ground truth); one sheet per game, never varied. At protocol:reference_sheets.
- the 17 rewrites: old six, new five, five rewordings, guarded successor. At protocol:rewrite_set.
- validity games: 40, checked once, never varied. At protocol:validity_games.
- strictly better = win one of removal, invariance and one-statement groups and lose none (user decision #638; alternatives not measured). At protocol:verdict_three_parts.

### being screened


### Steps of 12k that read the writing order, a name or an arbitrary pick, and what V2.3 does now

| step of 12k | V2.3 now |
|---|---|
| choice:alias_first_base: a predicate that is an argument-dropping variant of several base predicates takes the FIRST base in the order the description defines them | a relation that fits as an alias in two ways gets none; each pass is judged by the passes before it |
| choice:consensus_shuffle_from_input_order: each consensus run shuffles the statements with Random(seed) starting from the INPUT order, and Louvain visits nodes in that order: a reordered description gives different runs | each consensus run starts from the statements sorted by sha256(run seed | the statement's label after 2 rounds): the run's seeded randomness, the same for any writing order |
| choice:definitions_whole_order: a helper's definitions go to the group whose keyed users name the most distinct actions, then the group with the most of its definitions, then total weight, then size, then a content hash | a helper split between groups goes to the group holding most of it, whatever actions its users name |
| choice:first_group_found: a helper moves to the FIRST group of 2+ holding the action's subject-free keyed statements; between two such groups of equal size, the one whose statements come first | of several groups holding an action, the one with the strongest total link; on a tie none |
| choice:name_sorted_rewriting: the reading rules visit relation names in ALPHABETICAL order and act on the first match | the game is first put in one standard form (statements, conditions, names and variables ordered by content), so no later step can see how it was written; ties are followed until one form is smallest |
| choice:tie_plumbing_lowest_callee: a set-aside pass-through stub (or twin, or alias) joins the group holding most of its callee's statements; on a tie, the group holding the callee statement that comes FIRST in the description | a set-aside statement tied on count goes to the group with the strongest total link; on an exact tie it stays apart |
| choice:tie_structural_hash: a fragment tied between groups (after weight, total weight and size) joins the group with the smallest SHA-256 of the statements' structural signatures; an exact hash tie leaves it alone | a statement tied between groups in C11' goes to those whose rules conclude the most similar thing |
| choice:ind_001: node id = canonical head predicate + "#" + file index; every later "sorted(ids)" sorts by name, then by index as a STRING ("p#10" < "p#2") | a statement's id is its rank by label, so every comparison of ids reads content |
| choice:ind_003: a variant may not take a base that is itself a variant of it (mutual-variant guard), else any base | a relation that fits as an alias in two ways gets none; each pass is judged by the passes before it |
| choice:ind_011: terminal predicates = keywords + their DIRECT callees (depth 1); `_collect_body_predicates` (292-312) adds fluent names from `true(...)`, so a fluent and a same-named predicate are merged in this closure | a fluent and a relation of the same name are not merged (old bug #11, and the writers of a fluent have their own namespace) |
| choice:ind_021: a bridge that passes the fluent into SEVERAL relations is recorded as plumbing of the alphabetically first one (`plumbing.setdefault` inside `for name in sorted(bridges)`); `attacher` then sends it to that relation's group | a rule that passes into several relations goes to the one with the most rules; on a tie it stays grouped |
| choice:ind_022: when a rule is reached through several bridges/stubs, the FIRST composition (stub order = occurrence order, i.e. file position) becomes the statement's `raw`; the others only add their features by union (660-670, `action_type` from the first) | a statement that several callers read differently stays as written, with the features of every reading and, if they name different actions, no single action |
| choice:ind_033: the vocabulary (aliases #320, subject slots, terminal closure) of a viewed game is re-derived from the FIRST view form of each statement, not from the original text | a statement that several callers read differently stays as written, with the features of every reading and, if they name different actions, no single action |
| choice:ind_057: action family = 2+ statements reading `does` that are identical after the action term is replaced by a placeholder and variables are numbered by FIRST OCCURRENCE in BODY ORDER (body NOT sorted) | two rules are the same if one is the other with its conditions reordered and variables renamed (exact) |
| choice:ind_076: majority 'alone' (iii): EVERY one-statement group (not only hash-tie leftovers, despite the docstring at 1498-1500) with a strict-majority action among its keyed direct callers joins that action's subject-free key group of 2+ | V2.2's majority placement acts only on statements the strict tie left alone, as it was declared (old bug #76). Since tied statements now join their groups, none is left alone, so the step never moves anything |

### What each alternative changed (one seed unless said; nothing here is adopted)

| decision | varied on | alternatives and results | decision taken |
|---|---|---|---|
| choice:o_agreement: two conclusions agree by the share of places with the same name, or a variable in both; every place counts the same | - | heads_no_variables: against V2.3 (12l): groups differ on 1 of 18 originals, 19 of 324 originals and rewrites; invariance at one seed 0 cells better, 0 worse of 306; heads_name_only: against V2.3 (12l): groups differ on 1 of 18 originals, 19 of 324 originals and rewrites; invariance at one seed 0 cells better, 0 worse of 306 | heads_no_variables: tested, not adopted: 19 of 324 inputs change, 0 cells better, 0 worse at one seed (docs/paper-a/runs/sweep_3c/extra/decisions.md); heads_name_only: tested, not adopted: 19 of 324 inputs change, 0 cells better, 0 worse at one seed (docs/paper-a/runs/sweep_3c/extra/decisions.md) |
| choice:o_alias_ambiguous: a relation that fits as an alias in two ways gets none; each pass is judged by the passes before it Limit: no dev original has any alias. | - | alias_none: against 12k: groups differ on 0 of 18 originals; invariance at one seed 0 cells better, 0 worse of 17 | kept |
| choice:o_bridge_most_rules: a rule that passes into several relations goes to the one with the most rules; on a tie it stays grouped | - | bridge_most_rules: against 12k; invariance at one seed 0 cells better, 0 worse of 306; bridge_keep: against 12k; invariance at one seed 0 cells better, 0 worse of 306; bridge_most_rules_keep: against 12k; invariance at one seed 0 cells better, 0 worse of 306 | kept |
| choice:o_categories: relation, function and object names are kept apart, as GDL does | - | r32h_no_cat: against 12l at 2c6aa35: groups differ on 0 of 5 originals; r32h_no_names: against 12l at 2c6aa35: groups differ on 1 of 5 originals | kept |
| choice:o_closest_heads: a statement tied between groups in C11' goes to those whose rules conclude the most similar thing | - | r32a: against 12k: groups differ on 5 of 7 originals, +1 one-statement groups; cg_r32_t0.95: against 12k: groups differ on 5 of 18 originals; invariance at one seed 15 cells better, 15 worse of 306; combo_ab_c11fluent: against 12k: groups differ on 7 of 18 originals, +1 one-statement groups | kept |
| choice:o_closest_heads_mean: a group's similarity is the mean over its statements, as exact fractions | - | heads_max: against V2.3 (12l): groups differ on 0 of 18 originals, 0 of 324 originals and rewrites; no effect; heads_min: against V2.3 (12l): groups differ on 0 of 18 originals, 2 of 324 originals and rewrites; invariance at one seed 0 cells better, 0 worse of 306; heads_sum: against V2.3 (12l): groups differ on 0 of 18 originals, 0 of 324 originals and rewrites; no effect | heads_max: tested, no effect: 0 of 324 inputs change, 0 cells better, 0 worse at one seed (docs/paper-a/runs/sweep_3c/extra/decisions.md); heads_min: tested, not adopted: 2 of 324 inputs change, 0 cells better, 0 worse at one seed (docs/paper-a/runs/sweep_3c/extra/decisions.md); heads_sum: tested, no effect: 0 of 324 inputs change, 0 cells better, 0 worse at one seed (docs/paper-a/runs/sweep_3c/extra/decisions.md) |
| choice:o_content_ids: a statement's id is its rank by label, so every comparison of ids reads content | - | pa_slots: against 12k: groups differ on 2 of 18 originals; invariance at one seed 6 cells better, 15 worse of 306; i1_id_padded: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites | kept |
| choice:o_definition_tie: a definition tied between groups on count, total link and size becomes its own group Limit: the tie is not reached on the originals; see the property test's count. | - | definitions_tie_hash: against V2.3 (12l): groups differ on 0 of 18 originals, 0 of 324 originals and rewrites; no effect | kept |
| choice:o_fluent_names: a fluent and a relation of the same name are not merged (old bug #11, and the writers of a fluent have their own namespace) | - | r32h_no_bug11ns: against 12l at 2c6aa35: groups differ on 1 of 5 originals; bug11_no_fluent_names: against 12k: groups differ on 0 of 18 originals; invariance at one seed 0 cells better, 0 worse of 306 | kept |
| choice:o_generic_strongest: of several groups holding an action, the one with the strongest total link; on a tie none | - | gg_unique: against 12k: groups differ on 0 of 324 originals and rewrites; r32h_no_ggab: against 12l at 2c6aa35: groups differ on 0 of 5 originals | kept |
| choice:o_place_alone_off: V2.2's majority placement acts only on statements the strict tie left alone, as it was declared (old bug #76). Since tied statements now join their groups, none is left alone, so the step never moves anything | - | r32h_no_bug76: against 12l at 2c6aa35: groups differ on 0 of 5 originals; bug76_alone_only: against 12k: groups differ on 0 of 18 originals; invariance at one seed 0 cells better, 0 worse of 306; opt_majority_None: against 12k: groups differ on 1 of 18 originals; invariance at one seed 2 cells better, 0 worse of 306 | kept |
| choice:o_plumbing_weight: a set-aside statement tied on count goes to the group with the strongest total link; on an exact tie it stays apart | - | att_weight_alone: against 12k: groups differ on 0 of 18 originals; invariance at one seed 0 cells better, 0 worse of 306; att_weight_both: against 12k; invariance at one seed 0 cells better, 0 worse of 306; att_larger: against 12k; invariance at one seed 0 cells better, 0 worse of 306; att_hash: against 12k; invariance at one seed 0 cells better, 0 worse of 306; r32h_no_att: against 12l at 2c6aa35: groups differ on 0 of 5 originals | kept |
| choice:o_representative: a statement that several callers read differently stays as written, with the features of every reading and, if they name different actions, no single action | - | compose_canon: against 12k; invariance at one seed 0 cells better, 0 worse of 306; representative_first: against V2.3 (12l): groups differ on 0 of 18 originals, 0 of 324 originals and rewrites; no effect | representative_first: tested, no effect: 0 of 324 inputs change, 0 cells better, 0 worse at one seed (docs/paper-a/runs/sweep_3c/extra/decisions.md) |
| choice:o_start_key: each consensus run starts from the statements sorted by sha256(run seed / the statement's label after 2 rounds): the run's seeded randomness, the same for any writing order | - | r32h_no_local: against 12l at 2c6aa35: groups differ on 1 of 5 originals; co_content_order: against 12k: groups differ on 2 of 18 originals; invariance at one seed 6 cells better, 14 worse of 306 | kept |
| choice:o_still_tied_joins_all: a statement still tied after that joins every tied group | - | c11p_tie_both: against 12k; invariance at one seed 3 cells better, 6 worse of 306; r32a: against 12k: groups differ on 5 of 7 originals, +1 one-statement groups | kept |
| choice:o_symmetrize: co-assignment counts of statements with equal labels are averaged (the mean) Limit: run on the 5 originals where the amendment changes groups. | - | r32h_no_sym: against 12l at 2c6aa35: groups differ on 0 of 5 originals; r32h_symmin: against 12l at 2c6aa35: groups differ on 0 of 5 originals; r32h_symmax: against 12l at 2c6aa35: groups differ on 0 of 5 originals; r32h_symmedian: against 12l at 2c6aa35: groups differ on 0 of 5 originals | kept |
| choice:12k_role_to_setup: 12k step 3: a lone role fact joins the setup group (staying alone was the 12j behaviour, compared as 12j against 12k only together with steps 1-2) | 12k | lone_role_off: against 12k: groups differ on 1 of 18 originals, +1 one-statement groups | kept |
| choice:12k_step_order: 12k tries the users step before the writer step (the reverse order changes results: its mutation test fails 2 tests); never measured on the dev games | 12k | lone_writers_first: against 12k: groups differ on 0 of 18 originals, 2 of 324 originals and rewrites; invariance at one seed 0 cells better, 2 worse of 306 | kept |
| choice:12k_users_all_one_group: 12k step 1: a lone helper joins its users' group only when ALL its users sit in one group (a majority of users was never tried) | 12k | lone_majority: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites | kept |
| choice:a2_plumbing_tie: amendment 2 (a): plumbing re-attaches to the most callee rules, ties to the lowest position (alternative: keep the stub) | 12k | a2_plumb_tie_keep: against 12k: groups differ on 0 of 18 originals | kept |
| choice:a9_connectivity: amendment 9 F1's connectivity: any typed edge (alternative: positive C7 weight only) | 12k | a9_f1_positive: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites | kept |
| choice:a9_f2_test: amendment 9 F2: a stub is plumbing only if every does move is a variable (alternative: if any) | 12k | a9_f2_all: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites | kept |
| choice:a9_piece_2plus: amendment 9: a connected piece of 2+ stays a group (alternative: re-attached through C11' as a unit) | 12k | a9_f1_piece_unit: against 12k: groups differ on 3 of 18 originals; invariance at one seed 0 cells better, 2 worse of 51 | kept |
| choice:a9_reattach: amendment 9: re-attachment by C11' mean weight (alternative: the piece's strongest single edge) | 12k | a9_f1_strongest: against 12k: groups differ on 1 of 18 originals; invariance at one seed 0 cells better, 0 worse of 17 | kept |
| choice:a9_split_scope: amendment 9 F1 splits the unkeyed remainder of each community (alternative: every final group) | 12k | a9_f1_final: against 12k: groups differ on 9 of 18 originals, +1 one-statement groups | kept |
| choice:alias_first_base: a predicate that is an argument-dropping variant of several base predicates takes the FIRST base in the order the description defines them | 12k | alias_none: against 12k: groups differ on 0 of 18 originals; invariance at one seed 0 cells better, 0 worse of 17 | kept |
| choice:consensus_shuffle_from_input_order: each consensus run shuffles the statements with Random(seed) starting from the INPUT order, and Louvain visits nodes in that order: a reordered description gives different runs | 12k, 12l at 2c6aa35 | co_content_order: against 12k: groups differ on 2 of 18 originals; invariance at one seed 6 cells better, 14 worse of 306; r32h_no_local: against 12l at 2c6aa35: groups differ on 1 of 5 originals | kept |
| choice:consumer_keyed_wins: a helper used from several groups goes to the one keyed caller group when exactly one exists | 12k | opt_consumer_False: against 12k: groups differ on 15 of 18 originals; invariance at one seed 28 cells better, 37 worse of 306 | kept |
| choice:definitions_whole_order: a helper's definitions go to the group whose keyed users name the most distinct actions, then the group with the most of its definitions, then total weight, then size, then a content hash | V2.3 (12l) | definitions_count_only: against V2.3 (12l): groups differ on 0 of 18 originals, 3 of 324 originals and rewrites; invariance at one seed 1 cells better, 0 worse of 306; definitions_tie_hash: against V2.3 (12l): groups differ on 0 of 18 originals, 0 of 324 originals and rewrites; no effect | definitions_tie_hash: tested, no effect: 0 of 324 inputs change, 0 cells better, 0 worse at one seed (docs/paper-a/runs/sweep_3c/extra/decisions.md) |
| choice:first_group_found: a helper moves to the FIRST group of 2+ holding the action's subject-free keyed statements; between two such groups of equal size, the one whose statements come first | 12k, 12l at 2c6aa35 | gg_unique: against 12k: groups differ on 0 of 324 originals and rewrites; r32h_no_ggab: against 12l at 2c6aa35: groups differ on 0 of 5 originals | kept |
| choice:ind_001: node id = canonical head predicate + "#" + file index; every later "sorted(ids)" sorts by name, then by index as a STRING ("p#10" < "p#2") | 12k | i1_id_padded: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites; i1b_id_position_only: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites; pa_slots: against 12k: groups differ on 2 of 18 originals; invariance at one seed 6 cells better, 15 worse of 306 | kept |
| choice:ind_004: a `next(f(...))` / `init(f(...))` statement's head predicate is the FLUENT name (so `same_head` links all writers of one fluent and node ids carry the fluent name) | 12k, 12l at 2c6aa35 | i4_next_head: against 12k: groups differ on 16 of 18 originals; invariance at one seed 18 cells better, 29 worse of 306; r32h_no_bug11ns: against 12l at 2c6aa35: groups differ on 1 of 5 originals | kept |
| choice:ind_005: `legal` action type = functor of the move term; subject = constants at the discovered subject slot | 12k | i5_subject_all: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites | kept |
| choice:ind_006: subject slot = the constant class with the MOST distinct constants; at least two; a tie between the top two gives no slot | 12k | i6_slot_positions: against 12k: groups differ on 3 of 18 originals; invariance at one seed 12 cells better, 2 worse of 306; slotclass_3: against 12k: groups differ on 2 of 18 originals; invariance at one seed 7 cells better, 2 worse of 306 | slotclass_3: measured again at 3, 4 and 5 on the final method: 4 adopted (choice:o_subject_floor) (docs/paper-a/runs/sweep_3c/extra/decisions.md); i6_slot_positions: tested, not adopted: loses 12 homestead rules in the removal check (0/33/12), with or without slotclass_3 (docs/paper-a/runs/sweep_3c/extra/decisions.md) |
| choice:ind_007: "generic effect" if ANY subject-slot position holds a variable (or, with no slot, no constant at all) | 12k | i7_generic_all: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites | kept |
| choice:ind_008: `or` / `and` bodies read as positive; `not` marks everything under it negated | 12k | i8_or_branches_conditional: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites | kept |
| choice:ind_009: a fluent read both positively and negatively in one statement goes into negated_goals, and `graph._shared_state_edges` then treats it as negative only | 12k | i9_negated_only_if_never_positive: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites | kept |
| choice:ind_010: piece_types = any subject constant anywhere in the statement, negated parts included | 12k | i10_pieces_positive: against 12k: groups differ on 1 of 18 originals; invariance at one seed 0 cells better, 0 worse of 306 | i10_pieces_positive: tested, not adopted: no effect at 5 seeds (docs/paper-a/runs/sweep_3c/extra/decisions.md) |
| choice:ind_011: terminal predicates = keywords + their DIRECT callees (depth 1); `_collect_body_predicates` (292-312) adds fluent names from `true(...)`, so a fluent and a same-named predicate are merged in this closure | 12k | termdepth_0: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites; termdepth_2: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites; bug11_no_fluent_names: against 12k: groups differ on 0 of 18 originals; invariance at one seed 0 cells better, 0 worse of 306 | kept |
| choice:ind_012: which amendments run and in what order: preprocess (aliases, implied) -> fluent flow -> rules 1/2 alternating to a fixed point -> rule 3 once -> plumb_action filter -> alias callers -> twins | 12k | i12_rule3_in_loop: against 12k: groups differ on 0 of 18 originals, 1 of 324 originals and rewrites | kept |
| choice:ind_015: alias calls are unfolded inside connectives too, repeatedly (chains) | 12k | i15_alias_top_only: against 12k: groups differ on 0 of 18 originals, 5 of 324 originals and rewrites; i15b_alias_no_chain: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites | kept |
| choice:ind_018: fluent flow (amendment 7) runs FIRST, before rules 1/2 | 12k | i18_ff_in_loop: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites; i18b_ff_after_loop: against 12k: groups differ on 0 of 18 originals, 1 of 324 originals and rewrites | kept |
| choice:ind_019: a fluent-flow bridge = `next(F)` passing variable F whole into a call, or ground `next(c)` calling with move variables only | 12k | i19_bridge_any_shared_var: against 12k: groups differ on 10 of 18 originals, +10 one-statement groups | kept |
| choice:ind_020: fluent flow composes only the bridge's head and `does` into the callee's rules; the bridge's other conditions (guards) are NOT copied | 12k | i20_bridge_copy_guards: against 12k: groups differ on 0 of 18 originals, 17 of 324 originals and rewrites | kept |
| choice:ind_021: a bridge that passes the fluent into SEVERAL relations is recorded as plumbing of the alphabetically first one (`plumbing.setdefault` inside `for name in sorted(bridges)`); `attacher` then sends it to that relation's group | 12k | bridge_most_rules: against 12k; invariance at one seed 0 cells better, 0 worse of 306; bridge_keep: against 12k; invariance at one seed 0 cells better, 0 worse of 306; bridge_most_rules_keep: against 12k; invariance at one seed 0 cells better, 0 worse of 306 | kept |
| choice:ind_022: when a rule is reached through several bridges/stubs, the FIRST composition (stub order = occurrence order, i.e. file position) becomes the statement's `raw`; the others only add their features by union (660-670, `action_type` from the first) | 12k | compose_canon: against 12k; invariance at one seed 0 cells better, 0 worse of 306 | kept |
| choice:ind_024: rule 1 needs EVERY occurrence of the relation (class) to be the single call of a pass-through stub at its call position | 12k | i24_rule1_any_occurrence: against 12k: groups differ on 8 of 18 originals; invariance at one seed 16 cells better, 12 worse of 306 | i24_rule1_any_occurrence: tested, not adopted: mixed (16 better, 12 worse) (docs/paper-a/runs/sweep_3c/extra/decisions.md) |
| choice:ind_025: a stub = next/legal head, only `does` literals plus exactly one call, call arguments all variables, head variables covered by call + does | 12k | i25_stub_guards: against 12k: groups differ on 5 of 18 originals; invariance at one seed 13 cells better, 13 worse of 306 | kept |
| choice:ind_026: a composed `does(R, M)` whose move variable occurs nowhere else is dropped | 12k | i26_keep_free_moves: against 12k: groups differ on 0 of 18 originals, 2 of 324 originals and rewrites | kept |
| choice:ind_027: rule 2 applies only when exactly one (role position, move position) pair is consistent over ALL calls; the `does` is put first in the body | 12k | i27_rule2_majority: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites; i27b_rule2_does_last: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites | kept |
| choice:ind_028: rule 3 (copies): an unreachable relation with exactly ONE fluent-shaped head position becomes a `next`; move position chosen before role, "so an all-variable position is a role"; a does only if exactly one of each | 12k | i28_rule3_role_first: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites | kept |
| choice:ind_029: "reachable" = called, at any depth, from statements headed by legal/next/terminal/goal/sees/init | 12k | i29_reach_more_heads: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites | kept |
| choice:ind_030: a copy is set aside with its twin only if its canonical view equals EXACTLY ONE live statement (several matches: not set aside) | 12k | i30_twins_majority: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites | kept |
| choice:ind_033: the vocabulary (aliases #320, subject slots, terminal closure) of a viewed game is re-derived from the FIRST view form of each statement, not from the original text | 12k | i33_vocab_from_originals: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites | kept |
| choice:ind_035: the six edge types and their SUM into one weight (edge kinds added, directed predicate edges both ways => a mutual call counts twice) | 12k | i35_edge_max: against 12k: groups differ on 6 of 18 originals; invariance at one seed 16 cells better, 16 worse of 306 | kept |
| choice:ind_036: same_head edges skipped between statements whose subject sets are both non-empty and disjoint | 12k | i36_same_head_always: against 12k: groups differ on 2 of 18 originals; invariance at one seed 9 cells better, 0 worse of 306 | i36_same_head_always: not adopted: worse homestead groups, more wrong pairs on Royal Chess, removal check not finished (docs/paper-a/runs/sweep_3c/extra/decisions.md) |
| choice:ind_037: temporal edges skip a statement's own read-then-write and ubiquitous fluents | 12k | i37_temporal_keep_hubs: against 12k: groups differ on 13 of 18 originals; invariance at one seed 33 cells better, 35 worse of 306 | kept |
| choice:ind_039: shared_state edges only between POSITIVE readers | 12k | i39_shared_all_readers: against 12k: groups differ on 1 of 18 originals; invariance at one seed 3 cells better, 6 worse of 306 | kept |
| choice:ind_040: legality edge: legal(action) <-> ANY statement reading that action via does (not only next statements) | 12k | i40_legality_next_only: against 12k: groups differ on 1 of 18 originals; invariance at one seed 1 cells better, 3 worse of 306 | kept |
| choice:ind_048: co-assignment counts only CORE members of each run's communities (shared members ignored) | 12k | i48_coassign_shared: against 12k: groups differ on 16 of 18 originals; invariance at one seed 52 cells better, 31 worse of 306 | i48_coassign_shared: tested, not adopted: large losses (31 worse cells, the worst -0.18) (docs/paper-a/runs/sweep_3c/extra/decisions.md) |
| choice:ind_049: consensus communities = connected components (single linkage) of pairs at or above the share (`>= threshold - 1e-12`) | 12k | i49_consensus_strict: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites | kept |
| choice:ind_051: a held-out generic statement is shared into EVERY community it has an edge to | 12k | i51_generic_strongest: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites | kept |
| choice:ind_052: setup group (C8) = the `init` statements only (role facts join only via 12k) | 12k | i52_setup_role: against 12k: groups differ on 17 of 18 originals; invariance at one seed 10 cells better, 3 worse of 306 | i52_setup_role: not adopted: 5 removal rules won, 2 lost (roles_setup/README.md) (docs/paper-a/runs/sweep_3c/extra/decisions.md) |
| choice:ind_054: k_needed: a key is needed if ANY statement left with it sits in a group where no OTHER statement reads that action | 12k | i54_k_needed_all: against 12k: groups differ on 0 of 324 originals and rewrites | kept |
| choice:ind_055: rule key = the ONE action a statement is about (legal head or does); subject only when exactly one subject constant is mentioned (positive literals and head, exclusions=True), else None | V2.3 (12l) | subject_all_mentioned: against V2.3 (12l): groups differ on 0 of 18 originals, 2 of 324 originals and rewrites; invariance at one seed 0 cells better, 1 worse of 306 | subject_all_mentioned: tested, not adopted: 2 of 324 inputs change, 0 cells better, 1 worse at one seed (docs/paper-a/runs/sweep_3c/extra/decisions.md) |
| choice:ind_056: subject parts (amendment 9b): helper definitions whose every clause names exactly one subject in its head constants, >= 2 subjects; key (action, subject) if one action else a hash of predicate name + subject | 12k | i56_subjparts_1: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites; subjparts_3: against 12k: groups differ on 0 of 18 originals, 3 of 324 originals and rewrites; invariance at one seed 1 cells better, 0 worse of 306 | subjparts_3: measured on slot value 4: 3 passes the rule on one input (parts_floor/README.md) (docs/paper-a/runs/sweep_3c/extra/decisions.md) |
| choice:ind_057: action family = 2+ statements reading `does` that are identical after the action term is replaced by a placeholder and variables are numbered by FIRST OCCURRENCE in BODY ORDER (body NOT sorted) | 12k, 12l at 2c6aa35 | fam_body_sorted: against 12k: groups differ on 0 of 18 originals; invariance at one seed 0 cells better, 0 worse of 306; r32h_no_fam: against 12l at 2c6aa35: groups differ on 0 of 5 originals | kept |
| choice:ind_058: a family key OVERRIDES the statement's action key (`keys.update(families)`) | 12k | i58_family_no_override: against 12k: groups differ on 126 of 324 originals and rewrites | kept |
| choice:ind_060: key_level: one group per key (setup excluded); a community's unkeyed rest kept together | 12k | i60_merge_action_keys: against 12k: groups differ on 3 of 18 originals; invariance at one seed 6 cells better, 6 worse of 306 | kept |
| choice:ind_067: orphans (no positive weight to a group) join each other by best mean weight, connected components | 12k | i67_orphans_alone: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites | kept |
| choice:ind_068: pooling (12b) is decided BEFORE ordinary attachment, on the same fragment set | 12k | i68_pool_after_attach: against 12k: groups differ on 18 of 324 originals and rewrites | kept |
| choice:ind_071: frame enders = definitions of relations the frame reads under negation (not true/does/distinct) + other non-frame `next` writers of its fluent | 12k | i71_enders_positive_guards: against 12k: groups differ on 0 of 324 originals and rewrites | kept |
| choice:ind_072: pooled fragments join ALL partners at their best positive weight; components become groups | 12k | i72_pool_unique_best: against 12k: groups differ on 1 of 18 originals; invariance at one seed 0 cells better, 2 worse of 306 | kept |
| choice:ind_075: placement_gap: a fragment whose best group weight is 0 (or tied) counts as gap 0, i.e. tie-placed | 12k | i75_gap_no_group: against 12k: groups differ on 0 of 324 originals and rewrites | kept |
| choice:ind_076: majority 'alone' (iii): EVERY one-statement group (not only hash-tie leftovers, despite the docstring at 1498-1500) with a strict-majority action among its keyed direct callers joins that action's subject-free key group of 2+ | 12k, 12l at 2c6aa35 | bug76_alone_only: against 12k: groups differ on 0 of 18 originals; invariance at one seed 0 cells better, 0 worse of 306; r32h_no_bug76: against 12l at 2c6aa35: groups differ on 0 of 5 originals; opt_majority_None: against 12k: groups differ on 1 of 18 originals; invariance at one seed 2 cells better, 0 worse of 306 | opt_majority_None: tested, no effect at 5 seeds (docs/paper-a/runs/sweep_3c/extra/decisions.md) |
| choice:ind_079: definitions kept whole: definitions are statements with one head predicate, EXCEPT legal/next/init/goal/terminal; `role` and `sees` heads are NOT excluded (all role facts are one definition) | 12k | i79_defs_no_role_sees: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites | kept |
| choice:ind_080: pure_only: action-linked predicates are skipped by definitions-whole | 12k | opt_pure_only_False: against 12k: groups differ on 7 of 18 originals; invariance at one seed 1 cells better, 4 worse of 306 | kept |
| choice:ind_086: step order on the keyed level: key_level -> consumer placement -> pooling -> attachment -> place_alone -> definitions-whole -> strays | 12k | i86_defs_before_attach: against 12k: groups differ on 7 of 18 originals; invariance at one seed 7 cells better, 13 worse of 306 | kept |
| choice:ind_088: plumbing, twins and aliases are re-attached AFTER definitions-whole and strays, BEFORE 12k | 12k | i88_plumb_before_defs: against 12k: groups differ on 0 of 18 originals | kept |
| choice:ind_092: a set-aside statement with no member in any group becomes a group of its own (then 12k may move it) | 12k | i92_setaside_to_setup: against 12k: groups differ on 0 of 324 originals and rewrites | kept |
| choice:ind_095: users = statements whose body calls the lone statement's head predicate (by raw name, not canonical alias), keywords excluded | 12k | i95_users_via_aliases: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites | kept |
| choice:ind_096: any user in the setup group blocks the move | 12k | i96_ignore_setup_users: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites | kept |
| choice:ind_098: fluent rule: join the ONE group (of 2+) changing a fluent the statement reads; several writer groups -> stays | 12k | i98_most_writers: against 12k: groups differ on 0 of 18 originals, 17 of 324 originals and rewrites | kept |
| choice:ind_099: Flow reads `not` and `or` bodies as reads (a negated `true` counts), `and` is not flattened | 12k | i99_flow_positive_reads: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites; i99b_flow_flatten_and: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites | kept |
| choice:ind_101: 12k reads the ORIGINAL statements (`nodes`), not the V2.3 view forms everything else used | 12k | i101_lone_reads_view: against 12k: groups differ on 0 of 18 originals; invariance at one seed 0 cells better, 0 worse of 306 | kept |
| choice:ind_102: lone statements only join groups of 2+ (never another lone one); all decided on the input grouping | 12k | i102_lone_chain: against 12k: groups differ on 0 of 324 originals and rewrites | kept |
| choice:linkage: groups are compared by the MEAN edge weight over their statement pairs (average linkage) in C2's hierarchy, C11's affinity and C11′ placement; single or complete linkage was never tried | 12k | link_c2_single: against 12k: groups differ on 0 of 18 originals; link_c2_complete: against 12k: groups differ on 0 of 18 originals; link_c11p_single: against 12k: groups differ on 9 of 18 originals; invariance at one seed 7 cells better, 12 worse of 306; link_c11p_complete: against 12k: groups differ on 6 of 18 originals, +2 one-statement groups | kept |
| choice:louvain_threshold: networkx's Louvain stops when a pass gains less than 1e-07 modularity (the library default, networkx 3.2.1; never set or varied) | 12k | louvain_thr_1e-4: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites; louvain_thr_1e-10: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites | kept |
| choice:min_group_size: the minimum size 2 of a group, family or community: one-statement units are fragments, dropped or re-placed; a minimum of 3 was never tried. One setting used in many places: methods.detect and cluster.cluster min_size, consensus parts, families, C11' groups of 2+ against fragments, 12k's lone placement | 12k | min3_all: against 12k: groups differ on 18 of 18 originals, +1 one-statement groups; min3_detect: against 12k: groups differ on 11 of 18 originals; invariance at one seed 24 cells better, 21 worse of 306 | min3_detect: tested, not adopted: large losses (21 worse cells, the worst -0.11) (docs/paper-a/runs/sweep_3c/extra/decisions.md) |
| choice:name_sorted_rewriting: the reading rules visit relation names in ALPHABETICAL order and act on the first match | 12k | i23_rule1_all_at_once: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites | kept |
| choice:plumbing_count_aggregation: a stub's home is chosen by the COUNT of callee statements in a group | 12k | att_weight: against 12k; invariance at one seed 0 cells better, 0 worse of 306; att_larger: against 12k; invariance at one seed 0 cells better, 0 worse of 306 | kept |
| choice:pool_ties_go_to_pool: a fragment whose best link to another fragment EQUALS its best link to a group is pooled with fragments (>=) | V2.3 (12l) | pool_tie_to_group: against V2.3 (12l): groups differ on 1 of 18 originals, 18 of 324 originals and rewrites; invariance at one seed 0 cells better, 1 worse of 306 | pool_tie_to_group: tested, not adopted: 18 of 324 inputs change, 0 cells better, 1 worse at one seed (docs/paper-a/runs/sweep_3c/extra/decisions.md) |
| choice:secondary_tie_total_then_size: among tied groups, the largest TOTAL edge weight wins, then the LARGER group | 12k | opt_secondary_False: against 12k: groups differ on 1 of 18 originals; invariance at one seed 4 cells better, 2 worse of 306 | opt_secondary_False: tested, not adopted: mixed, mean change below 0 (docs/paper-a/runs/sweep_3c/extra/decisions.md) |
| choice:strays_count_then_size: a stray statement moves to the group holding most of its callers, then the larger group; still tied, it stays | V2.3 (12l) | strays_tie_stay: against V2.3 (12l): groups differ on 0 of 18 originals, 0 of 324 originals and rewrites; no effect | strays_tie_stay: tested, no effect: 0 of 324 inputs change, 0 cells better, 0 worse at one seed (docs/paper-a/runs/sweep_3c/extra/decisions.md) |
| choice:tie_plumbing_lowest_callee: a set-aside pass-through stub (or twin, or alias) joins the group holding most of its callee's statements; on a tie, the group holding the callee statement that comes FIRST in the description | 12k, 12l at 2c6aa35 | att_weight: against 12k; invariance at one seed 0 cells better, 0 worse of 306; att_weight_alone: against 12k: groups differ on 0 of 18 originals; invariance at one seed 0 cells better, 0 worse of 306; att_hash: against 12k; invariance at one seed 0 cells better, 0 worse of 306; r32h_no_att: against 12l at 2c6aa35: groups differ on 0 of 5 originals | kept |
| choice:tie_structural_hash: a fragment tied between groups (after weight, total weight and size) joins the group with the smallest SHA-256 of the statements' structural signatures; an exact hash tie leaves it alone | 12k | c11p_tie_alone: against 12k: groups differ on 3 of 18 originals, +1 one-statement groups; invariance at one seed 3 cells better, 3 worse of 306; c11p_tie_both: against 12k; invariance at one seed 3 cells better, 6 worse of 306; r32a: against 12k: groups differ on 5 of 7 originals, +1 one-statement groups | kept |
| methods.py:150: V1's overlap step inside community_rules (generic statements served by several communities, members shared above the overlap threshold) is on; never switched off for V2.3 (V2.2 removes overlap later by its tie rule, so this may have no effect) | 12k | v1overlap_off: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites | kept |
| methods.py:152: the minimum size 2 of a group, family or community: one-statement units are fragments, dropped or re-placed; a minimum of 3 was never tried (methods.detect: communities below 2 dropped) | 12k | min3_all: against 12k: groups differ on 18 of 18 originals, +1 one-statement groups; min3_detect: against 12k: groups differ on 11 of 18 originals; invariance at one seed 24 cells better, 21 worse of 306 | kept |
| methods.py:656: the no-overlap tie rule hashes the statements' structure, not their text (tie_keys) | 12k | opt_tie_keys_text: against 12k: groups differ on 0 of 18 originals, 19 of 324 originals and rewrites; invariance at one seed 5 cells better, 5 worse of 306 | kept |
| methods.py:657: V2.2's secondary, order-free tie key for C11' is on | 12k | opt_secondary_False: against 12k: groups differ on 1 of 18 originals; invariance at one seed 4 cells better, 2 worse of 306 | kept |
| methods.py:659: V2.2's round 7 (one narrow try at helper placement) is off | 12k | opt_round7_True: against 12k: groups differ on 10 of 18 originals; invariance at one seed 5 cells better, 29 worse of 306 | kept |
| methods.py:681: V2.2's C12 rule keys are on (keyed=True) | 12k | opt_keyed_False: against 12k: groups differ on 18 of 18 originals, +136 one-statement groups | kept |
| methods.py:682: no overlap in the final grouping (the pre-test correction #499, the user's choice for V2.2) | 12k | opt_overlap_True: against 12k: groups differ on 5 of 18 originals; invariance at one seed 4 cells better, 9 worse of 306 | kept |
| methods.py:682: V2.2's consumer placement (C13) is on | 12k | opt_consumer_False: against 12k: groups differ on 15 of 18 originals; invariance at one seed 28 cells better, 37 worse of 306 | kept |
| methods.py:890: V2.2 amendment 4's majority placement applies to statements the tie keys leave alone ('alone') | 12k | opt_majority_None: against 12k: groups differ on 1 of 18 originals; invariance at one seed 2 cells better, 0 worse of 306; opt_majority_all: against 12k: groups differ on 2 of 18 originals; invariance at one seed 9 cells better, 5 worse of 306 | opt_majority_all: tested, not adopted: mixed at 5 seeds (6 better, 5 worse) (docs/paper-a/runs/sweep_3c/extra/decisions.md) |
| methods.py:891: V2.2's round 5, pure-only and round 6 rules are on | 12k | opt_round5_False: against 12k: groups differ on 10 of 18 originals; invariance at one seed 5 cells better, 14 worse of 306; opt_pure_only_False: against 12k: groups differ on 7 of 18 originals; invariance at one seed 1 cells better, 4 worse of 306; opt_round6_False: against 12k: groups differ on 1 of 18 originals; invariance at one seed 4 cells better, 2 worse of 306 | kept |
| methods.py:899: as line 890 (the set-aside path) | 12k | opt_majority_None: against 12k: groups differ on 1 of 18 originals; invariance at one seed 2 cells better, 0 worse of 306; opt_majority_all: against 12k: groups differ on 2 of 18 originals; invariance at one seed 9 cells better, 5 worse of 306 | kept |
| methods.py:899: V2.2's round 5 and pure-only rules are on (set-aside path) | 12k | opt_round5_False: against 12k: groups differ on 10 of 18 originals; invariance at one seed 5 cells better, 14 worse of 306; opt_pure_only_False: against 12k: groups differ on 7 of 18 originals; invariance at one seed 1 cells better, 4 worse of 306 | kept |
| methods.py:900: V2.2's round 6 is on (set-aside path) | 12k | opt_round6_False: against 12k: groups differ on 1 of 18 originals; invariance at one seed 4 cells better, 2 worse of 306 | opt_round6_False: tested, not adopted: mixed at 5 seeds (5 better, 3 worse) (docs/paper-a/runs/sweep_3c/extra/decisions.md) |
| clauses.py:656: a subject slot needs a class of at least 2 places | 12k | slotclass_3: against 12k: groups differ on 2 of 18 originals; invariance at one seed 7 cells better, 2 worse of 306 | kept |
| clauses.py:779: the terminal closure's default depth 1 (how far terminal's helpers are followed) | 12k | termdepth_0: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites; termdepth_2: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites | kept |
| cluster.py:125: a statement is also shared with a second community when 25% of its edge weight goes there | 12k | overlap_0.1: against 12k: groups differ on 0 of 18 originals; overlap_0.5: against 12k: groups differ on 0 of 18 originals; overlap_0.75: against 12k: groups differ on 0 of 18 originals; overlap2_0.1: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites; overlap2_0.5: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites; overlap2_0.75: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites | kept |
| cluster.py:355: the resolution search bisects in log space (geometric mean); a linear midpoint was never tried | 12k | bisect_arith: against 12k: groups differ on 2 of 18 originals; invariance at one seed 10 cells better, 5 worse of 306 | bisect_arith: tested, not adopted: mixed at 5 seeds (6 better, 3 worse) (docs/paper-a/runs/sweep_3c/extra/decisions.md) |
| cluster.py:364: the minimum size 2 of a group, family or community: one-statement units are fragments, dropped or re-placed; a minimum of 3 was never tried (cluster.cluster: communities below 2 dropped in each run) | 12k | min3_all: against 12k: groups differ on 18 of 18 originals, +1 one-statement groups; min3_detect: against 12k: groups differ on 11 of 18 originals; invariance at one seed 24 cells better, 21 worse of 306 | kept |
| cluster.py:365: generic board updates held out of the partition and reattached to every community they serve (hold_out_generic) | 12k | holdout_off: against 12k: groups differ on 9 of 18 originals; invariance at one seed 20 cells better, 24 worse of 306 | kept |
| graph.py:207: the hub cut never removes a fluent read by fewer than 3 statements (a floor under the 8% fraction) | 12k | hubfloor_2: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites; hubfloor_4: against 12k: groups differ on 0 of 18 originals, 1 of 324 originals and rewrites; invariance at one seed 0 cells better, 0 worse of 306; hubfloor_5: against 12k: groups differ on 1 of 18 originals; invariance at one seed 1 cells better, 0 worse of 306 | hubfloor_5: tested, not adopted: loses 2 montyhall rules in the removal check (0/3/2) (docs/paper-a/runs/sweep_3c/extra/decisions.md) |
| graph.py:65: below 20 statements the hub cut is skipped | 12k | ubiq_min_10: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites; ubiq_min_30: against 12k: groups differ on 1 of 18 originals; invariance at one seed 1 cells better, 3 worse of 17; ubiq_min_40: against 12k: groups differ on 3 of 18 originals; invariance at one seed 3 cells better, 6 worse of 51 | kept |
| v2.py:1228: part of the minimum group size 2 (choice:min_group_size) | 12k | min3_all: against 12k: groups differ on 18 of 18 originals, +1 one-statement groups; min3_detect: against 12k: groups differ on 11 of 18 originals; invariance at one seed 24 cells better, 21 worse of 306 | kept |
| v2.py:1229: part of the minimum group size 2 (choice:min_group_size) | 12k | min3_all: against 12k: groups differ on 18 of 18 originals, +1 one-statement groups; min3_detect: against 12k: groups differ on 11 of 18 originals; invariance at one seed 24 cells better, 21 worse of 306 | kept |
| v2.py:1582: the C2 affinity is 'share_weight' (V2.1's alternative 'weight') | 12k | opt_affinity_name_weight: against 12k: groups differ on 0 of 18 originals | kept |
| v2.py:1582: C11 completion is off (V2.1's alternative completion=True) | 12k | opt_completion_True: against 12k: groups differ on 0 of 18 originals | kept |
| v2.py:1583: token split and bridges are on (V2.1 compared token_split=False) | 12k | opt_token_split_False: against 12k: groups differ on 0 of 18 originals; opt_bridge_False: against 12k: groups differ on 0 of 18 originals | kept |
| v2.py:182: the minimum size 2 of a group, family or community: one-statement units are fragments, dropped or re-placed; a minimum of 3 was never tried (consensus parts of 2+) | 12k | min3_all: against 12k: groups differ on 18 of 18 originals, +1 one-statement groups; min3_detect: against 12k: groups differ on 11 of 18 originals; invariance at one seed 24 cells better, 21 worse of 306 | kept |
| v2.py:257: a name token must be longer than 2 characters (C3/C9 name tokens) | 12k | token_gt1: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites; token_gt3: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites | kept |
| v2.py:530: the minimum size 2 of a group, family or community: one-statement units are fragments, dropped or re-placed; a minimum of 3 was never tried (an action family needs 2+ statements of one shape) | 12k | min3_all: against 12k: groups differ on 18 of 18 originals, +1 one-statement groups; min3_detect: against 12k: groups differ on 11 of 18 originals; invariance at one seed 24 cells better, 21 worse of 306 | kept |
| v2.py:600: the minimum size 2 of a group, family or community: one-statement units are fragments, dropped or re-placed; a minimum of 3 was never tried (a family of one dissolves) | 12k | min3_all: against 12k: groups differ on 18 of 18 originals, +1 one-statement groups; min3_detect: against 12k: groups differ on 11 of 18 originals; invariance at one seed 24 cells better, 21 worse of 306 | kept |
| v2.py:661: subject parts need at least 2 different subjects | 12k | i56_subjparts_1: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites; subjparts_3: against 12k: groups differ on 0 of 18 originals, 3 of 324 originals and rewrites; invariance at one seed 1 cells better, 0 worse of 306 | kept |
| v2.py:74: the split rule 'components' | 12k | split_largest: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites | kept |
| v2.py:796: majority action means a strict majority (more than half) of keyed callers | 12k | majority_ge_half: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites | kept |
| v2.py:79: similarities are rounded to 12 digits before ties are found (expected to make no difference unless two weights differ below 1e-12) | 12k | digits_6: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites; digits_9: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites | kept |
| v2.py:805: part of the minimum group size 2 (choice:min_group_size) | 12k | min3_all: against 12k: groups differ on 18 of 18 originals, +1 one-statement groups; min3_detect: against 12k: groups differ on 11 of 18 originals; invariance at one seed 24 cells better, 21 worse of 306 | kept |
| v2.py:831: part of the minimum group size 2 (choice:min_group_size) | 12k | min3_all: against 12k: groups differ on 18 of 18 originals, +1 one-statement groups; min3_detect: against 12k: groups differ on 11 of 18 originals; invariance at one seed 24 cells better, 21 worse of 306 | kept |
| v2.py:895: part of the minimum group size 2 (choice:min_group_size) | 12k | min3_all: against 12k: groups differ on 18 of 18 originals, +1 one-statement groups; min3_detect: against 12k: groups differ on 11 of 18 originals; invariance at one seed 24 cells better, 21 worse of 306 | kept |
| v2.py:979: round 6 reads C12's keys with exclusions and parts | V2.3 (12l) | round6_no_exclusions: against V2.3 (12l): groups differ on 0 of 18 originals, 0 of 324 originals and rewrites; no effect; round6_no_parts: against V2.3 (12l): groups differ on 0 of 18 originals, 0 of 324 originals and rewrites; no effect | round6_no_exclusions: tested, no effect: 0 of 324 inputs change, 0 cells better, 0 worse at one seed (docs/paper-a/runs/sweep_3c/extra/decisions.md); round6_no_parts: tested, no effect: 0 of 324 inputs change, 0 cells better, 0 worse at one seed (docs/paper-a/runs/sweep_3c/extra/decisions.md) |
| v23_lone.py:148: part of the minimum group size 2 (choice:min_group_size) | 12k | min3_all: against 12k: groups differ on 18 of 18 originals, +1 one-statement groups; min3_detect: against 12k: groups differ on 11 of 18 originals; invariance at one seed 24 cells better, 21 worse of 306 | kept |
| v23_lone.py:163: 12k step 1's 'all users in one group' (choice:12k_users_all_one_group) | 12k | lone_majority: against 12k: groups differ on 0 of 18 originals, 0 of 324 originals and rewrites | kept |
| v23_lone.py:165: part of the minimum group size 2 (choice:min_group_size) | 12k | min3_all: against 12k: groups differ on 18 of 18 originals, +1 one-statement groups; min3_detect: against 12k: groups differ on 11 of 18 originals; invariance at one seed 24 cells better, 21 worse of 306 | kept |
| v23_lone.py:173: part of the minimum group size 2 (choice:min_group_size) | 12k | min3_all: against 12k: groups differ on 18 of 18 originals, +1 one-statement groups; min3_detect: against 12k: groups differ on 11 of 18 originals; invariance at one seed 24 cells better, 21 worse of 306 | kept |

### Non-numeric decisions (priority 1 = position-dependent tie)

| priority | decision | where | depends on order? | exposed by | varied? | alternatives (principled first) |
|---|---|---|---|---|---|---|
| 1 | a predicate that is an argument-dropping variant of several base predicates takes the FIRST base in the order the description defines them | lgref/identify/clauses.py:183-203 (detect_predicate_aliases) | was: yes: dictionary order is first-definition order; V2.3 (12l) no longer takes this step (choice:o_alias_ambiguous) | reorder, only when a variant matches two bases | varied | no alias when the base is ambiguous; the base with the most uses; the base with the smallest structural hash |
| 1 | each consensus run shuffles the statements with Random(seed) starting from the INPUT order, and Louvain visits nodes in that order: a reordered description gives different runs | lgref/identify/v2.py:132 (co_assignment); cluster.weighted_graph adds edges in position order (cluster.py:238) | was: yes: the same seed gives a different shuffle of a reordered description; V2.3 (12l) no longer takes this step (choice:o_start_key) | reorder, permute, scramble (measured: the invariance cells are exactly this effect, damped by the 16-run consensus) | varied | sort the statements by structural hash before shuffling (order-free start); more runs (varied: runs_4 to runs_64) |
| 1 | a helper moves to the FIRST group of 2+ holding the action's subject-free keyed statements; between two such groups of equal size, the one whose statements come first | lgref/identify/v2.py:804 (generic_group, used by C13 majority placement) over the level in ordered() order (size, then statement position, v2.py:1527-1530) | was: yes: position decides between equal-size groups; V2.3 (12l) no longer takes this step (choice:o_generic_strongest) | reorder, only when two such groups exist | varied | the group with the strongest total edge weight to the helper; no move when the group is not unique; the larger group, then the structural hash |
| 1 | when a rule is reached through several bridges/stubs, the FIRST composition (stub order = occurrence order, i.e. file position) becomes the statement's `raw`; the others only add their features by union (660-670, `action_type` from the first) | v23.py:442-444, 383-386 | was: yes: the first composition (stub occurrence order = file position) becomes raw; V2.3 (12l) no longer takes this step (choice:o_representative) | reorder (statement order); permute where literal order matters | varied | read the union of all views in every reader; pick the composition with the smallest structural hash |
| 1 | the vocabulary (aliases #320, subject slots, terminal closure) of a viewed game is re-derived from the FIRST view form of each statement, not from the original text | v23.py:686-688 | was: yes, through #22 (the first view form); V2.3 (12l) no longer takes this step (choice:o_representative) | reorder (statement order); permute where literal order matters | varied | derive the vocabulary from the original statements; from all views |
| 1 | action family = 2+ statements reading `does` that are identical after the action term is replaced by a placeholder and variables are numbered by FIRST OCCURRENCE in BODY ORDER (body NOT sorted) | v2.py:458-475 + 428-443 | was: yes: the ORDER OF LITERALS inside one statement changes its canonical form; V2.3 (12l) no longer takes this step (choice:o_exact_rules) | permute (literal order inside a statement); reorder only if it reorders literals | varied | canonicalise with the body sorted by shape, as v23._canonical_form does |
| 1 | a set-aside pass-through stub (or twin, or alias) joins the group holding most of its callee's statements; on a tie, the group holding the callee statement that comes FIRST in the description | lgref/identify/v23.py:1089-1099 (attacher, amendment 2 (a), also twins and aliases) | was: yes: position-based tie (members are in statement order); V2.3 (12l) no longer takes this step (choice:o_plumbing_weight) | reorder and permute, only on games where a stub ties between two groups | varied | the group with the strongest total edge weight to the callee statements it holds; the structural-hash tie rule C11' uses (order- and name-free), alone on an exact tie; the larger group; keep the stub in the grouping (amendment 2 (a) alternative, being screened); leave the stub apart |
| 2 | node id = canonical head predicate + "#" + file index; every later "sorted(ids)" sorts by name, then by index as a STRING ("p#10" < "p#2") | clauses.py:549-556 | was: names and positions: node ids are name#index and some sorts read them as strings; V2.3 (12l) no longer takes this step (choice:o_content_ids) | reorder (statement order); permute where literal order matters; scramble (renaming) (only where a sort on ids feeds a step that is not order-free) | varied | sort by structural signature, then content hash; sort by position explicitly |
| 2 | terminal predicates = keywords + their DIRECT callees (depth 1); `_collect_body_predicates` (292-312) adds fluent names from `true(...)`, so a fluent and a same-named predicate are merged in this closure | clauses.py:712-758 | was: names: a fluent sharing a name with a predicate; V2.3 (12l) no longer takes this step (choice:o_fluent_names) | scramble (renaming) | varied | separate fluent and predicate namespaces; unbounded closure |
| 2 | which amendments run and in what order: preprocess (aliases, implied) -> fluent flow -> rules 1/2 alternating to a fixed point -> rule 3 once -> plumb_action filter -> alias callers -> twins | v23.py:927-965 | possibly: each step reads the previous one | none expected | varied | rule 3 inside the fixed-point loop; fluent flow after rules 1/2 |
| 2 | fluent flow (amendment 7) runs FIRST, before rules 1/2 | v23.py:631-632, 394-449 | possibly: fluent flow runs first | none expected | varied | after rules 1/2; inside the loop |
| 2 | a bridge that passes the fluent into SEVERAL relations is recorded as plumbing of the alphabetically first one (`plumbing.setdefault` inside `for name in sorted(bridges)`); `attacher` then sends it to that relation's group | v23.py:430, 446-448 | was: names: the alphabetically first relation; V2.3 (12l) no longer takes this step (choice:o_bridge_most_rules) | scramble (renaming) | varied | the group holding most of all callees' rules (content); leave the bridge grouped; refuse when several |
| 2 | step order on the keyed level: key_level -> consumer placement -> pooling -> attachment -> place_alone -> definitions-whole -> strays | v2.py:1614-1621 | possibly: each step reads the previous grouping | none expected | varied | definitions-whole before attachment; strays before definitions-whole |
| 2 | plumbing, twins and aliases are re-attached AFTER definitions-whole and strays, BEFORE 12k | methods.py:906-907 / v23.py:975-1015 | possibly | none expected | varied | attach set-aside statements before the rule level is final |
| 2 | users = statements whose body calls the lone statement's head predicate (by raw name, not canonical alias), keywords excluded | v23_lone.py:158 | names only in the sense of matching a predicate name, no order | scramble (renaming) | varied | read through #320 aliases |
| 2 | the reading rules visit relation names in ALPHABETICAL order and act on the first match | lgref/identify/v23.py:393 and 457 (stub and class rules: `for name in sorted(defined)`, first-found loops) | was: names: renaming can change the visiting order; outcome changes only if two rules interact; V2.3 (12l) no longer takes this step (choice:o_standard_form) | scramble (renaming) | varied | apply all matches of one pass at once (order-free fixed point); visit by structural hash |
| 2 | a fragment tied between groups (after weight, total weight and size) joins the group with the smallest SHA-256 of the statements' structural signatures; an exact hash tie leaves it alone | lgref/identify/v2.py:1151-1159, 1165-1176 (C11' tie_hash with tie_keys='structure', strict) | was: no: structural signatures read no position and no name; V2.3 (12l) no longer takes this step (choice:o_closest_heads) | none (order- and name-free), but the pick is arbitrary among truly tied groups | varied (older: docs/paper-a/lgref-v22-declaration.md### Amendment 2) | leave the fragment alone on any tie; keep it in every tied group (overlap); the group with the most statements of the same action key |
| 3 | a class of relations identical up to name is labelled by its alphabetically first member | lgref/identify/v23.py:278 and 908 (rep = min of a same-up-to-name class) | names, but only as a label: equality between canonical forms is the same for any choice | none expected | structural | any fixed label (no effect expected) |
| 3 | a helper used from several groups goes to the one keyed caller group when exactly one exists | lgref/identify/v2.py:843 (consumer_place, C13) | no | none | varied (older: docs/paper-a/lgref-v22-declaration.md### Amendment 1) | majority of all callers; strongest total edge weight |
| 3 | a helper's definitions go to the group whose keyed users name the most distinct actions, then the group with the most of its definitions, then total weight, then size, then a content hash | lgref/identify/v2.py:982-1021 (round 6, definitions_whole) | was: no (the last key is a content hash); V2.3 (12l) no longer takes this step (choice:o_definitions_by_count) | scramble only if the hash reads names | varied (older: docs/paper-a/lgref-v22-declaration.md### Amendment 9) | homes count first; leave in place on a tie |
| 3 | a variant may not take a base that is itself a variant of it (mutual-variant guard), else any base | clauses.py:184-186 | was: no; V2.3 (12l) no longer takes this step (choice:o_alias_ambiguous) | none | structural | none: a variant has more arguments than its base, so no two can be variants of each other |
| 3 | a `next(f(...))` / `init(f(...))` statement's head predicate is the FLUENT name (so `same_head` links all writers of one fluent and node ids carry the fluent name) | clauses.py:390-404 | no | none | varied | head predicate 'next' for all, or (fluent, kind) |
| 3 | `legal` action type = functor of the move term; subject = constants at the discovered subject slot | clauses.py:405-425 | no | none | varied | read subject from every constant |
| 3 | subject slot = the constant class with the MOST distinct constants; at least two; a tie between the top two gives no slot | clauses.py:621-628 | no (sorted) | none | varied | most positions; union of tied classes |
| 3 | "generic effect" if ANY subject-slot position holds a variable (or, with no slot, no constant at all) | clauses.py:671-687 | no | none | varied | ALL positions variable |
| 3 | `or` / `and` bodies read as positive; `not` marks everything under it negated | clauses.py:443-450 | no | none | varied | treat disjunction branches separately |
| 3 | a fluent read both positively and negatively in one statement goes into negated_goals, and `graph._shared_state_edges` then treats it as negative only | clauses.py:451-458 | no | none | varied | positive if any positive read |
| 3 | piece_types = any subject constant anywhere in the statement, negated parts included | clauses.py:509-529 | no | none | varied | positive literals only (as rule_keys does with exclusions) |
| 3 | P1 keeps an alias whose every caller has a terminal/goal head; P2 keeps one whose literal calls a derived relation used elsewhere | v23.py:781-822 | no | none | varied | either alone (C1/C2), neither |
| 3 | alias calls are unfolded inside connectives too, repeatedly (chains) | v23.py:831-850 | no | none | varied | top-level only |
| 3 | `legal(R, M)` beside a positive `does(R, M)` with identical arguments is dropped ("implied") | v23.py:853-864 + 315-319 | no | none | varied | keep; drop also when unifiable |
| 3 | a fluent-flow bridge = `next(F)` passing variable F whole into a call, or ground `next(c)` calling with move variables only | v23.py:421-428 | no | none | varied | any shared variable |
| 3 | fluent flow composes only the bridge's head and `does` into the callee's rules; the bridge's other conditions (guards) are NOT copied | v23.py:437 + 336-351 | no | none | varied | copy guards (full composition, as rule 1 does via stub) |
| 3 | rule 1 needs EVERY occurrence of the relation (class) to be the single call of a pass-through stub at its call position | v23.py:366-372 | no | none | varied | majority of occurrences; any occurrence |
| 3 | a stub = next/legal head, only `does` literals plus exactly one call, call arguments all variables, head variables covered by call + does | v23.py:301-311 | no | none | varied | allow other guard literals |
| 3 | a composed `does(R, M)` whose move variable occurs nowhere else is dropped | v23.py:322-333 | no | none | varied | keep |
| 3 | rule 2 applies only when exactly one (role position, move position) pair is consistent over ALL calls; the `does` is put first in the body | v23.py:478-483 | no (body position of does is only read by order-sensitive readers, see 31) | none | varied | majority of calls; append last |
| 3 | rule 3 (copies): an unreachable relation with exactly ONE fluent-shaped head position becomes a `next`; move position chosen before role, "so an all-variable position is a role"; a does only if exactly one of each | v23.py:575-617 | no | none | varied | allow several fluent positions; role first |
| 3 | "reachable" = called, at any depth, from statements headed by legal/next/terminal/goal/sees/init | v23.py:530-546 | no | none | varied | include role/base/input heads |
| 3 | a copy is set aside with its twin only if its canonical view equals EXACTLY ONE live statement (several matches: not set aside) | v23.py:902-924 | no | none | varied | attach to the majority group of all matches |
| 3 | varmove: a variable is never an action name (removed from actions_read / action_type) | v23.py:962-964 + 709-718 | no | none | varied | keep as a wildcard action |
| 3 | set-aside statements (plumbing, twins, aliases) are removed BEFORE the consensus, graph and grouping (they change edge weights, the ubiquity cut and coverage calibration) and re-attached afterwards | methods.py:897-907 | no | none | varied | group them normally; attach before definitions_whole |
| 3 | the six edge types and their SUM into one weight (edge kinds added, directed predicate edges both ways => a mutual call counts twice) | graph.py:97-116, cluster.py:206-243 | no | none | varied | max over edge kinds; count a mutual call once |
| 3 | same_head edges skipped between statements whose subject sets are both non-empty and disjoint | graph.py:148-156 | no | none | varied | always link; link only identical subjects |
| 3 | temporal edges skip a statement's own read-then-write and ubiquitous fluents | graph.py:165-196 | no | none | varied | keep |
| 3 | shared_state edges only between POSITIVE readers | graph.py:234-235 | no | none | varied | all readers |
| 3 | legality edge: legal(action) <-> ANY statement reading that action via does (not only next statements) | graph.py:245-255 | no | none | varied | next statements only |
| 3 | co-assignment counts only CORE members of each run's communities (shared members ignored) | v2.py:136-140 | no | none | varied | include shared |
| 3 | consensus communities = connected components (single linkage) of pairs at or above the share (`>= threshold - 1e-12`) | v2.py:158-169 | no | none | varied | average linkage of the share; cliques; > instead of >= |
| 3 | a held-out generic statement is shared into EVERY community it has an edge to | cluster.py:616-636 | no | none | varied | strongest community only |
| 3 | setup group (C8) = the `init` statements only (role facts join only via 12k) | v2.py:1566-1567 | no | none | varied | init + role + static facts |
| 3 | checked K: the method runs `identify` twice, the second with K limited to the keys `k_needed` finds in the first pass's grouping | v2.py:1510-1525 | no | none | varied | K always; K never |
| 3 | k_needed: a key is needed if ANY statement left with it sits in a group where no OTHER statement reads that action | v2.py:565-574 | no (set loop with break) | none | varied | ALL left statements |
| 3 | rule key = the ONE action a statement is about (legal head or does); subject only when exactly one subject constant is mentioned (positive literals and head, exclusions=True), else None | v2.py:629-656 | no | none | varied | multi-action keys; subject from any constant |
| 3 | subject parts (amendment 9b): helper definitions whose every clause names exactly one subject in its head constants, >= 2 subjects; key (action, subject) if one action else a hash of predicate name + subject | v2.py:657-665 | no for membership (the hash is only an identity) | none | varied | split also with one subject |
| 3 | a family key OVERRIDES the statement's action key (`keys.update(families)`) | v2.py:1590 | no | none | varied | keep action key, families as subgroups |
| 3 | K withholds family members of a key whose own group would keep 1..floor statements; with 'own_change' only members that read their own fluent positively and do not merely persist it; a family left with < 2 dissolves | v2.py:520-541 | no | none | varied | withhold all members; 'own'; 'any' |
| 3 | key_level: one group per key (setup excluded); a community's unkeyed rest kept together | v2.py:688-707 | no (part order sorted by key incl. action names, but order unused for membership) | none | varied | merge keys with the same action |
| 3 | attach fragments = one-statement groups plus unplaced statements (incl. consensus-shared members), groups of 2+ only as targets | v2.py:1124-1131 | no | none | varied | fragments join fragments first: this is 12b pooling, which V2.3 does |
| 3 | orphans (no positive weight to a group) join each other by best mean weight, connected components | v2.py:1183-1200 | no | none | varied | leave orphans alone |
| 3 | pooling (12b) is decided BEFORE ordinary attachment, on the same fragment set | v2.py:1156-1160 | no | none | varied | after attachment |
| 3 | frame guard (12i): a frame fragment whose enders all lie in ONE group of 2+ (none unplaced) is treated as keyed, never pooled | v2.py:1322-1329 | no | none | varied | any enders in one group (majority) |
| 3 | frame enders = definitions of relations the frame reads under negation (not true/does/distinct) + other non-frame `next` writers of its fluent | v2.py:1253-1274 | no | none | varied | include positive guards |
| 3 | pooled fragments join ALL partners at their best positive weight; components become groups | v2.py:1352-1363 | no | none | varied | best partner only |
| 3 | owns guard (12d): a pooled component every member of which is called from outside it is dropped | v2.py:1368-1370, 1277-1288 | no | none | varied | require only one member unowned |
| 3 | tie guard (12j): a component is kept if ANY member is tie-placed | v2.py:1371-1374 | no | none | varied | ALL members; majority |
| 3 | placement_gap: a fragment whose best group weight is 0 (or tied) counts as gap 0, i.e. tie-placed | v2.py:1300-1308 | no | none | varied | treat "no positive group" separately |
| 3 | majority 'alone' (iii): EVERY one-statement group (not only hash-tie leftovers, despite the docstring at 1498-1500) with a strict-majority action among its keyed direct callers joins that action's subject-free key group of 2+ | v2.py:1614-1615, 799-819 | was: no; V2.3 (12l) no longer takes this step (choice:o_place_alone_off) | none | varied (older: docs/paper-a/lgref-v22-declaration.md### Amendment 4) | only strict-tie leftovers (as declared); plurality |
| 3 | definitions kept whole: definitions are statements with one head predicate, EXCEPT legal/next/init/goal/terminal; `role` and `sees` heads are NOT excluded (all role facts are one definition) | v2.py:1616-1621 + 876-882 | no | none | varied (older: docs/paper-a/lgref-v22-declaration.md### Amendment 6) | exclude role/sees too |
| 3 | pure_only: action-linked predicates are skipped by definitions-whole | v2.py:874 | no | none | varied (older: docs/paper-a/lgref-v22-declaration.md### Amendment 7) | include them |
| 3 | a set-aside statement with no member in any group becomes a group of its own (then 12k may move it) | v23.py:1008-1010 | no | none | varied | setup group |
| 3 | any user in the setup group blocks the move | v23_lone.py:160-161 | no | none | varied | ignore setup users |
| 3 | fluent rule: join the ONE group (of 2+) changing a fluent the statement reads; several writer groups -> stays | v23_lone.py:168-174 | no | none | varied | most writers; weight |
| 3 | Flow reads `not` and `or` bodies as reads (a negated `true` counts), `and` is not flattened | v23_lone.py:46-53, 85-86 | no | none | varied | positive reads only; flatten `and` |
| 3 | 12k reads the ORIGINAL statements (`nodes`), not the V2.3 view forms everything else used | methods.py:953 | no | none | varied | read the V2.3 view forms, as every other step does |
| 3 | lone statements only join groups of 2+ (never another lone one); all decided on the input grouping | v23_lone.py:178-186 | no | none | varied | chain lone placements |
| 3 | ownership split: a test site = a non-only conjunct whose variables are bound elsewhere; guards = predicates tested by exactly one other unit; protected = called from outside | cluster.py:451-496, 499-613 | no | none | varied | delete the whole group (procedure delete_group, run on every game) |
| 3 | two conclusions agree by the share of places with the same name, or a variable in both; every place counts the same | lgref/identify/v23_order.py:209-216 (_agreement) | no: decided by content only | none | varied | variables do not agree; only the name concluded about counts |
| 3 | a relation that fits as an alias in two ways gets none; each pass is judged by the passes before it | lgref/identify/clauses.py:207-240 (_aliases_unambiguous) | no: decided by content only | none | varied | the first base in the file (12k); no aliases at all |
| 3 | a rule that passes into several relations goes to the one with the most rules; on a tie it stays grouped | lgref/identify/v23.py:427-499 (_rule_fluent_flow) | no: decided by content only | none | varied | the alphabetically first (12k); always stays grouped |
| 3 | relation, function and object names are kept apart, as GDL does | lgref/identify/v23_order.py:432-462 (category_names) | no: decided by content only | none | varied | names read as spelled (12k) |
| 3 | a statement tied between groups in C11' goes to those whose rules conclude the most similar thing | lgref/identify/v23_order.py:219-233 (closest_heads); lgref/identify/v2.py:1180-1313 (attach) | no: decided by content only | none | varied | stay alone; join every tied group; the smallest hash (12k); join the writers of its fluent |
| 3 | a group's similarity is the mean over its statements, as exact fractions | lgref/identify/v23_order.py:219-233 (closest_heads) | no: decided by content only | none | varied | the most similar statement; the least similar statement; the sum |
| 3 | a statement's id is its rank by label, so every comparison of ids reads content | lgref/identify/v23_order.py:175-180 (rank_ids); lgref/identify/v23_order.py:465-477 (ranked_nodes); lgref/identify/v23_order.py:499-509 (map_back) | no: decided by content only | none | varied | name#file index (12k); ranks counting down |
| 3 | a definition tied between groups on count, total link and size becomes its own group | lgref/identify/v2.py:941-1044 (definitions_whole) | no: decided by content only | none | varied | the smallest hash (12k; up to 4a7499b) |
| 3 | a helper split between groups goes to the group holding most of it, whatever actions its users name | lgref/identify/v2.py:941-1044 (definitions_whole) | no: decided by content only | none | varied | first the group whose users name the most different actions (V2.2's round 6, up to b1c8e1a) |
| 3 | two rules are the same if one is the other with its conditions reordered and variables renamed (exact) | lgref/identify/v23_order.py:310-349 (canonical_body); lgref/identify/v23_order.py:302-307 (_plain); lgref/identify/v23_order.py:236-239 (_rename); lgref/identify/v23_order.py:242-249 (_variables); lgref/identify/v23.py:223-229 (_exact); lgref/identify/v23.py:216-220 (_replaced) | no: decided by content only | none | structural | none: this is the definition of the same rule |
| 3 | statements of one action are no family if a condition other than does uses a variable of the move: with the action blanked, that condition no longer says which argument it is about | lgref/identify/v2.py:501-535 (action_families); lgref/identify/v2.py:460-477 (_condition_reads_the_move); lgref/identify/v2.py:480-486 (_any_action) | no: decided by content only | none | varied | every class is a family (8cf9d2d; splits jump_capture on Royal Chess); a family needs two actions; one action only without any other condition |
| 3 | a fluent and a relation of the same name are not merged (old bug #11, and the writers of a fluent have their own namespace) | lgref/identify/clauses.py:334-336 (_order_free); lgref/identify/clauses.py:339-359 (_collect_body_predicates) | no: decided by content only | none | varied | merged by name (12k) |
| 3 | of several groups holding an action, the one with the strongest total link; on a tie none | lgref/identify/v2.py:861-875 (_strongest_generic); lgref/identify/v2.py:884-910 (place_alone) | no: decided by content only | none | varied | the first in list order (12k); only when it is unique |
| 3 | a statement is described by refining, until nothing more splits, over statements, names, argument slots, variables and occurrences, starting from V2.2's structural signature and the graph's edges | lgref/identify/v23_order.py:96-140 (_content_graph); lgref/identify/v23_order.py:143-152 (_refine); lgref/identify/v23_order.py:155-159 (_stable); lgref/identify/v23_order.py:162-172 (slot_labels) | no: decided by content only | none | varied | a fixed number of rounds (3, 4, 6, 8, 12: the same groups); no argument slots (combo_qual2) |
| 3 | a helper whose every rule names one subject is split by subject only if it names at least 3 different ones | lgref/identify/v2.py:653-688 (subject_parts) | no: decided by content only | none | varied | 2 (up to b1c8e1a); 4 (the same groups on every input) |
| 3 | V2.2's majority placement acts only on statements the strict tie left alone, as it was declared (old bug #76). Since tied statements now join their groups, none is left alone, so the step never moves anything | lgref/identify/v2.py:884-910 (place_alone); lgref/identify/v2.py:1180-1313 (attach) | no: decided by content only | none | varied | every one-statement group (12k); the step switched off |
| 3 | a set-aside statement tied on count goes to the group with the strongest total link; on an exact tie it stays apart | lgref/identify/v23.py:1038-1102 (attacher) | no: decided by content only | none | varied | the first in the file (12k); the larger group; the smallest hash; join both |
| 3 | a statement that several callers read differently stays as written, with the features of every reading and, if they name different actions, no single action | lgref/identify/v23.py:376-384 (_representative); lgref/identify/v23.py:739-762 (_read); lgref/identify/v23.py:710-725 (_union_features) | no: decided by content only | none | varied | the reading of the caller written first (12k); the smallest reading |
| 3 | the game is first put in one standard form (statements, conditions, names and variables ordered by content), so no later step can see how it was written; ties are followed until one form is smallest | lgref/identify/v23_order.py:362-411 (standard_form); lgref/identify/v23_order.py:252-299 (_settle); lgref/identify/v23_order.py:352-359 (_atoms_in); lgref/bench/methods.py:1217-1231 (lgref_v23_c3f12l) | no: decided by content only | none | varied | no standard form (2c6aa35: 3 of 9 hand-built games depended on the writing order); the statements in the opposite order (not finished) |
| 3 | each consensus run starts from the statements sorted by sha256(run seed | the statement's label after 2 rounds): the run's seeded randomness, the same for any writing order | lgref/identify/v23_order.py:183-186 (start_order) | no: decided by content only | none | varied | 12k's shuffle of the file order; one content order, then a seeded shuffle; no shuffle |
| 3 | a statement still tied after that joins every tied group | lgref/identify/v2.py:1180-1313 (attach) | no: decided by content only | none | varied | stay alone; the smallest hash (12k) |
| 3 | an action argument names its subject only if the legal rules give it at least 4 different constants | lgref/identify/clauses.py:624-701 (discover_subject_slots) | no: decided by content only | none | varied | 2 (up to 5e2a425); 3; 5 |
| 3 | co-assignment counts of statements with equal labels are averaged (the mean) | lgref/identify/v23_order.py:189-206 (symmetrize) | no: decided by content only | none | varied | none; the smallest; the largest; the median |
| 3 | a term that is only a variable has no name of its own (an old bug: its spelling was read as one) | lgref/identify/clauses.py:375-378 (_unnamed); lgref/identify/clauses.py:381-382 (_named) | no: decided by content only | none | structural | none: a variable's spelling carries no meaning in GDL |
| 3 | a stub's home is chosen by the COUNT of callee statements in a group | lgref/identify/v23.py:1089 (attacher) | no | none | varied | total edge weight; share of the group |
| 3 | a fragment whose best link to another fragment EQUALS its best link to a group is pooled with fragments (>=) | lgref/identify/v2.py:1446-1449 (pool_fragments, amendment 12b) | no | none | varied | the group wins a tie (>); leave apart on a tie |
| 3 | among tied groups, the largest TOTAL edge weight wins, then the LARGER group | lgref/identify/v2.py:1164-1177 (_secondary, amendment 3) and 908-917 (definitions_whole) | no | none | varied (older: docs/paper-a/lgref-v22-declaration.md### Amendment 3) | the smaller group second; mean instead of total weight; no secondary key |
| 3 | the consensus runs of seed s use seeds 16s..16s+15, so the 5 measured seeds never share a run | lgref/identify/v2.py:117-118 (run_seeds: runs x seed + i) | no | none | structural | any disjoint derivation (no effect expected beyond the seed variation already measured) |
| 3 | a stray statement moves to the group holding most of its callers, then the larger group; still tied, it stays | lgref/identify/v2.py:1095-1111 (_strays, round 6) | no | none | varied (older: docs/paper-a/lgref-v22-declaration.md### Amendment 9) | strongest total edge weight instead of caller count; stay on any tie |

### The independent reader's 108 decisions, reconciled (bugs, then order-dependent first)

(The table was made with the first audit, before most of these were varied. The column says how it stands now, taken from `v23-value-registry.json` on 12-31.)

| # | status | registry entry | bug? | priority | order or names | varied? | first alternative |
|---|---|---|---|---|---|---|---|
| 11 | new | choice:ind_011 | BUG | 2 | names: a fluent sharing a name with a predicate | varied since (its record: the registry) | separate fluent and predicate namespaces |
| 76 | new | choice:ind_076 | BUG | 3 | no | varied since (its record: the registry) (older: docs/paper-a/lgref-v22-declaration.md### Amendment 4) | only strict-tie leftovers (as declared) |
| 2 | matched | choice:alias_first_base |  | 1 | yes (order): a predicate that is a variant of two bases takes the base defined first in th | see entry | refuse when two bases fit |
| 22 | new | choice:ind_022 |  | 1 | yes: the first composition (stub occurrence order = file position) becomes raw | varied since (its record: the registry) | read the union of all views in every reader |
| 33 | new | choice:ind_033 |  | 1 | yes, through #22 (the first view form) | varied since (its record: the registry) | derive the vocabulary from the original statements |
| 42 | matched | choice:community_detector |  | 1 | yes (order): Louvain's result depends on node insertion order; the consensus averages it o | see entry | Leiden (already wired, `leiden_detector`), Infomap, label propagation |
| 47 | matched | choice:consensus_shuffle_from_input_order |  | 1 | yes (order): a reordered file gives different shuffled orders, hence different counts | see entry | sort by a content key first, then shuffle |
| 57 | new | choice:ind_057 |  | 1 | yes: the ORDER OF LITERALS inside one statement changes its canonical form | varied since (its record: the registry) | canonicalise with the body sorted by shape, as v23._canonical_form does |
| 78 | matched | choice:first_group_found |  | 1 | maybe (names/order): only matters if two groups hold such statements, which key_level norm | see entry | refuse when two |
| 90 | matched | choice:tie_plumbing_lowest_callee |  | 1 | yes (order) | see entry | weight, then structural hash |
| 1 | new | choice:ind_001 |  | 2 | names and positions: node ids are name#index and some sorts read them as strings | varied since (its record: the registry) | sort by structural signature, then content hash |
| 12 | new | choice:ind_012 |  | 2 | possibly: each step reads the previous one | varied since (its record: the registry) | rule 3 inside the fixed-point loop |
| 18 | new | choice:ind_018 |  | 2 | possibly: fluent flow runs first | varied since (its record: the registry) | after rules 1/2 |
| 21 | new | choice:ind_021 |  | 2 | names: the alphabetically first relation | varied since (its record: the registry) | the group holding most of all callees' rules (content) |
| 23 | matched | choice:name_sorted_rewriting |  | 2 | maybe (names): the first composition to reach a rule is final | see entry | compute all compositions on the unmodified forms, then iterate |
| 66 | matched | choice:tie_structural_hash |  | 2 | no for order/names, but an arbitrary pick (hash order is a fixed pseudo-random choice) | see entry | leave every remaining tie alone |
| 86 | new | choice:ind_086 |  | 2 | possibly: each step reads the previous grouping | varied since (its record: the registry) | definitions-whole before attachment |
| 88 | new | choice:ind_088 |  | 2 | possibly | varied since (its record: the registry) | attach set-aside statements before the rule level is final |
| 95 | new | choice:ind_095 |  | 2 | names only in the sense of matching a predicate name, no order | varied since (its record: the registry) | read through #320 aliases |
| 105 | matched | lgref/identify/v2.py:257:literal:2 |  | 2 | names, by design | see entry | other tokenisers |
| 3 | new | choice:ind_003 |  | 3 | no | structural | none: a variant has more arguments than its base, so no two can be variants of each other |
| 4 | new | choice:ind_004 |  | 3 | no | varied since (its record: the registry) | head predicate 'next' for all, or (fluent, kind) |
| 5 | new | choice:ind_005 |  | 3 | no | varied since (its record: the registry) | read subject from every constant |
| 6 | new | choice:ind_006 |  | 3 | no (sorted) | varied since (its record: the registry) | most positions |
| 7 | new | choice:ind_007 |  | 3 | no | varied since (its record: the registry) | ALL positions variable |
| 8 | new | choice:ind_008 |  | 3 | no | varied since (its record: the registry) | treat disjunction branches separately |
| 9 | new | choice:ind_009 |  | 3 | no | varied since (its record: the registry) | positive if any positive read |
| 10 | new | choice:ind_010 |  | 3 | no | varied since (its record: the registry) | positive literals only (as rule_keys does with exclusions) |
| 13 | matched | lgref/identify/v23.py:812:default:False |  | 3 | no | see entry | allow several-literal aliases |
| 14 | new | choice:ind_014 |  | 3 | no | varied | either alone (C1/C2), neither |
| 15 | new | choice:ind_015 |  | 3 | no | varied since (its record: the registry) | top-level only |
| 16 | new | choice:ind_016 |  | 3 | no | varied | keep |
| 17 | matched | choice:class_representative |  | 3 | no in practice (rep only used for equality tests) | see entry | no classes |
| 19 | new | choice:ind_019 |  | 3 | no | varied since (its record: the registry) | any shared variable |
| 20 | new | choice:ind_020 | as declared (amendment 7: "Other conditions in the bridge (guards) are not copied") | 3 | no | varied since (its record: the registry) | copy guards (full composition, as rule 1 does via stub) |
| 24 | new | choice:ind_024 |  | 3 | no | varied since (its record: the registry) | majority of occurrences |
| 25 | new | choice:ind_025 |  | 3 | no | varied since (its record: the registry) | allow other guard literals |
| 26 | new | choice:ind_026 |  | 3 | no | varied since (its record: the registry) | keep |
| 27 | new | choice:ind_027 |  | 3 | no (body position of does is only read by order-sensitive readers, see 31) | varied since (its record: the registry) | majority of calls |
| 28 | new | choice:ind_028 |  | 3 | no | varied since (its record: the registry) | allow several fluent positions |
| 29 | new | choice:ind_029 |  | 3 | no | varied since (its record: the registry) | include role/base/input heads |
| 30 | new | choice:ind_030 |  | 3 | no | varied since (its record: the registry) | attach to the majority group of all matches |
| 31 | matched | choice:a9_f2_test |  | 3 | no | see entry | all stubs plumbing |
| 32 | new | choice:ind_032 |  | 3 | no | varied | keep as a wildcard action |
| 34 | new | choice:ind_034 |  | 3 | no | varied | group them normally |
| 35 | new | choice:ind_035 |  | 3 | no | varied since (its record: the registry) | max over edge kinds |
| 36 | new | choice:ind_036 |  | 3 | no | varied since (its record: the registry) | always link |
| 37 | new | choice:ind_037 |  | 3 | no | varied since (its record: the registry) | keep |
| 38 | matched | lgref/identify/graph.py:65:constant:20 |  | 3 | no | see entry | `>` |
| 39 | new | choice:ind_039 |  | 3 | no | varied since (its record: the registry) | all readers |
| 40 | new | choice:ind_040 |  | 3 | no | varied since (its record: the registry) | next statements only |
| 41 | matched | lgref/identify/v2.py:55:constant:0.0 |  | 3 | no | see entry | keep at V1's 0.5 |
| 43 | matched | lgref/identify/cluster.py:355:literal:0.5 |  | 3 | maybe (coverage is from order-dependent Louvain) | see entry | modularity-optimal resolution |
| 44 | matched | lgref/identify/cluster.py:365:default:True |  | 3 | no | see entry | partition everything (`detect(overlap=False)`) |
| 45 | matched | choice:min_group_size |  | 3 | no | see entry | keep singletons |
| 46 | matched | choice:seed_derivation |  | 3 | no | see entry | independent streams |
| 48 | new | choice:ind_048 |  | 3 | no | varied since (its record: the registry) | include shared |
| 49 | new | choice:ind_049 |  | 3 | no | varied since (its record: the registry) | average linkage of the share |
| 50 | matched | lgref/identify/cluster.py:125:constant:0.25 |  | 3 | no | see entry | `>` |
| 51 | new | choice:ind_051 |  | 3 | no | varied since (its record: the registry) | strongest community only |
| 52 | new | choice:ind_052 |  | 3 | no | varied since (its record: the registry) | init + role + static facts |
| 53 | new | choice:ind_053 |  | 3 | no | varied | K always |
| 54 | new | choice:ind_054 |  | 3 | no (set loop with break) | varied since (its record: the registry) | ALL left statements |
| 55 | new | choice:ind_055 |  | 3 | no | varied since (its record: the registry) | multi-action keys |
| 56 | new | choice:ind_056 |  | 3 | no for membership (the hash is only an identity) | varied since (its record: the registry) | split also with one subject |
| 58 | new | choice:ind_058 |  | 3 | no | varied since (its record: the registry) | keep action key, families as subgroups |
| 59 | new | choice:ind_059 |  | 3 | no | varied | withhold all members |
| 60 | new | choice:ind_060 |  | 3 | no (part order sorted by key incl. action names, but order unused for membership) | varied since (its record: the registry) | merge keys with the same action |
| 61 | matched | choice:a9_connectivity | as declared (amendment 9: "any edge, of any type") | 3 | no | see entry | use only edges with positive C7 weight |
| 62 | matched | choice:consumer_keyed_wins |  | 3 | no | see entry | facts too |
| 63 | new | choice:ind_063 |  | 3 | no | varied | fragments join fragments first: this is 12b pooling, which V2.3 does |
| 64 | matched | choice:linkage |  | 3 | no | see entry | total weight |
| 65 | matched | choice:secondary_tie_total_then_size |  | 3 | no | see entry | smallest group |
| 67 | new | choice:ind_067 |  | 3 | no | varied since (its record: the registry) | leave orphans alone |
| 68 | new | choice:ind_068 |  | 3 | no | varied since (its record: the registry) | after attachment |
| 69 | matched | choice:pool_ties_go_to_pool |  | 3 | no | see entry | `>` |
| 70 | new | choice:ind_070 |  | 3 | no | varied | any enders in one group (majority) |
| 71 | new | choice:ind_071 |  | 3 | no | varied since (its record: the registry) | include positive guards |
| 72 | new | choice:ind_072 |  | 3 | no | varied since (its record: the registry) | best partner only |
| 73 | new | choice:ind_073 |  | 3 | no | varied | require only one member unowned |
| 74 | new | choice:ind_074 |  | 3 | no | varied | ALL members |
| 75 | new | choice:ind_075 |  | 3 | no | varied since (its record: the registry) | treat "no positive group" separately |
| 77 | matched | lgref/identify/v2.py:796:literal:2 |  | 3 | no | see entry | plurality |
| 79 | new | choice:ind_079 | as declared (V2.2 amendment 6 change 2 excepts only legal, next, init, goal and terminal; role and sees definitions are included) | 3 | no | varied since (its record: the registry) (older: docs/paper-a/lgref-v22-declaration.md### Amendment 6) | exclude role/sees too |
| 80 | new | choice:ind_080 |  | 3 | no | varied since (its record: the registry) (older: docs/paper-a/lgref-v22-declaration.md### Amendment 7) | include them |
| 81 | matched | choice:definitions_whole_order |  | 3 | no | see entry | most callers |
| 82 | matched | choice:definitions_whole_order |  | 3 | no | see entry | heaviest group |
| 83 | matched | choice:definitions_whole_order |  | 3 | no | see entry | smallest group |
| 84 | matched | choice:definitions_whole_order |  | 3 | no for order/names; arbitrary pick | see entry | stay split |
| 85 | matched | choice:strays_count_then_size |  | 3 | no | see entry | stay on any tie |
| 89 | matched | choice:plumbing_count_aggregation |  | 3 | no | see entry | weight |
| 92 | new | choice:ind_092 |  | 3 | no | varied since (its record: the registry) | setup group |
| 93 | matched | choice:12k_role_to_setup |  | 3 | no | see entry | leave alone |
| 94 | matched | choice:12k_step_order | as declared (amendment 12k: step 2 only when nothing uses it; step 4 "otherwise it stays alone") | 3 | no | see entry | fall back to the fluent rule |
| 96 | new | choice:ind_096 |  | 3 | no | varied since (its record: the registry) | ignore setup users |
| 97 | matched | choice:12k_users_all_one_group |  | 3 | no | see entry | majority of users |
| 98 | new | choice:ind_098 |  | 3 | no | varied since (its record: the registry) | most writers |
| 99 | new | choice:ind_099 |  | 3 | no | varied since (its record: the registry) | positive reads only |
| 101 | new | choice:ind_101 | not declared either way: the 12k declaration does not say which statements it reads; a choice that was never stated | 3 | no | varied since (its record: the registry) | read the V2.3 view forms, as every other step does |
| 102 | new | choice:ind_102 |  | 3 | no | varied since (its record: the registry) | chain lone placements |
| 104 | matched | choice:linkage |  | 3 | no | see entry | complete / single linkage |
| 108 | new | choice:ind_108 | decides what a removal deletes, not any group; varied on 12k, not on the final method | 3 | no | varied | delete the whole group (procedure delete_group, run on every game) |
| 87 | disputed | display order only: group membership does not depend on it (the index space it gives is read for listing and move records) |  | - | yes (order) but membership unaffected | see entry | - |
| 91 | disputed | no alternative: a twin is by definition grouped with its live twin |  | - | no | see entry | - |
| 100 | disputed | a fixed point of shared-variable tracing: not a choice (no alternative computes the same reading differently) |  | - | no | see entry | - |
| 103 | disputed | a consistency check that raises; it decides nothing |  | - | no | see entry | - |
| 106 | disputed | candidate listing order only (the ablation pool), no membership |  | - | yes (order), listing only | see entry | - |
| 107 | disputed | bookkeeping of display candidates; decides no group |  | - | no | see entry | - |
