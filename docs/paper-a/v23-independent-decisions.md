# Hand-chosen non-numeric decisions in `lgref_v23_c3f12k` (independent read, 2026-12-22)

Read-only review of the code on `main` at e3e9d35. Call path followed:
`methods.lgref_v23_c3f12k` -> `_lgref_v23_with(rules=v23.RULES_C3F12K)` -> `v23.analyse` ->
`_lgref_v22` -> `v2.identify` (twice, checked K) -> `attacher` -> `_v23_after` -> `v23_lone.place_lone`,
plus the V1 pieces they call (`cluster.py`, `graph.py`, `clauses.py`, `methods.detect`).

Effective flags. `RULES_C3F12K` = stubs, moves, copies, plumbing, classes, varmove, twins, aliases,
implied, fluentflow, p1, p2, connected, plumb_action, k_checked, k_change, pool_unkeyed, pool_owns,
pool_frame_ender, pool_tie_guard, lone_placement. `v2.identify` therefore runs with: keyed=True,
overlap=False, consumer=True, tie_keys='structure' (strict), secondary=True, majority='alone',
round5=True, pure_only=True, round6=True, round7=False, connected=True, family_floor=1,
family_shape='own_change', no_cross_attach=False, checked_k=True, pool_unkeyed='owns_frame_tie',
family_positive=False. `_v23_after` runs only `lone_placement`.

**Skipped (switched off for this method):** C9 token split and the V2.0 rule level (computed in
`identify` but only stored as `rule_level_v20`, not used on the keyed path); C11 `complete` and its
affinities (keyed path ignores `completion`); `overlap=True` shared ties (texts given);
`tie_keys='text'`; `majority='all'` inside `consumer_place`; round 7 `_to_main_user` (round7=False);
`no_cross_attach` / `foreign` (action_keys=None); `family_positive` / `_reads_action_positively`;
family shapes 'own' / 'any' (overridden by 'own_change'); `family_floor_2`; `pool_mode='static'` /
`static_entries`; `lone_apart`, `lone_apart_pos`, `lone_statements`, `toggle_pair`, `toggle_pairs`;
`aliases_narrow`, `aliases_keyword`; amendment 5 `_lgref_v23_safeguarded` (keep_aliases is empty);
co_activation / co_use edges (weight 0, never added). Candidate-only steps (ablation pool, not the
displayed grouping) are listed separately at the end.

Column 3 says whether the result can change when statements are reordered (order) or renamed
(names). "Order" here means file position, which is also inside every node id (`pred#index`), so any
sort on node-id strings is both name- and position-based.

## A. Reading the statements (clauses.py, v23.py preprocessing)

1. clauses.py:549-556 | node id = canonical head predicate + "#" + file index; every later "sorted(ids)" sorts by name, then by index as a STRING ("p#10" < "p#2") | yes: both names and positions are in the id; harmless only where the sort feeds an order-free step (see column 3 of each item) | use an opaque content id, or sort by (position) explicitly
2. clauses.py:176-201 | structural predicate aliases (#320): first (variant, base, extra-positions) found in file order (OrderedDict) and `combinations` order wins (`break`) | yes (order): a predicate that is a variant of two bases takes the base defined first in the file | refuse when two bases fit; pick by a content rule
3. clauses.py:184-186 | a variant may not take a base that is itself a variant of it (mutual-variant guard), else any base | maybe: which of a mutual pair becomes the base depends on loop (file) order | pick neither; pick by content
4. clauses.py:390-404 | a `next(f(...))` / `init(f(...))` statement's head predicate is the FLUENT name (so `same_head` links all writers of one fluent and node ids carry the fluent name) | no | head predicate 'next' for all, or (fluent, kind)
5. clauses.py:405-425 | `legal` action type = functor of the move term; subject = constants at the discovered subject slot | no | read subject from every constant
6. clauses.py:621-628 | subject slot = the constant class with the MOST distinct constants; at least two; a tie between the top two gives no slot | no (sorted) | most positions; union of tied classes
7. clauses.py:671-687 | "generic effect" if ANY subject-slot position holds a variable (or, with no slot, no constant at all) | no | ALL positions variable
8. clauses.py:443-450 | `or` / `and` bodies read as positive; `not` marks everything under it negated | no | treat disjunction branches separately
9. clauses.py:451-458 | a fluent read both positively and negatively in one statement goes into negated_goals, and `graph._shared_state_edges` then treats it as negative only | no | positive if any positive read
10. clauses.py:509-529 | piece_types = any subject constant anywhere in the statement, negated parts included | no | positive literals only (as rule_keys does with exclusions)
11. clauses.py:712-758 | terminal predicates = keywords + their DIRECT callees (depth 1); `_collect_body_predicates` (292-312) adds fluent names from `true(...)`, so a fluent and a same-named predicate are merged in this closure | names: a fluent sharing a name with a predicate changes it | separate fluent and predicate namespaces; unbounded closure
12. v23.py:927-965 | which amendments run and in what order: preprocess (aliases, implied) -> fluent flow -> rules 1/2 alternating to a fixed point -> rule 3 once -> plumb_action filter -> alias callers -> twins | maybe (each step reads the previous one's output) | other orders, e.g. rule 3 inside the loop
13. v23.py:749-778 | an alias (amendment 4) = a relation with exactly one statement, a single positive non-connective literal, head args distinct variables equal to the literal's variables | no | allow several-literal aliases; narrow / keyword variants (tested earlier, off)
14. v23.py:781-822 | P1 keeps an alias whose every caller has a terminal/goal head; P2 keeps one whose literal calls a derived relation used elsewhere | no | either alone (C1/C2), neither
15. v23.py:831-850 | alias calls are unfolded inside connectives too, repeatedly (chains) | no | top-level only
16. v23.py:853-864 + 315-319 | `legal(R, M)` beside a positive `does(R, M)` with identical arguments is dropped ("implied") | no | keep; drop also when unifiable
17. v23.py:630, 238-270 | relations identical up to name are one class (fixed point) when used by rules 1/2 and twins; class representative = alphabetically smallest name | no in practice (rep only used for equality tests) | no classes
18. v23.py:631-632, 394-449 | fluent flow (amendment 7) runs FIRST, before rules 1/2 | maybe | after, or inside the loop
19. v23.py:421-428 | a fluent-flow bridge = `next(F)` passing variable F whole into a call, or ground `next(c)` calling with move variables only | no | any shared variable
20. v23.py:437 + 336-351 | fluent flow composes only the bridge's head and `does` into the callee's rules; the bridge's other conditions (guards) are NOT copied | no | copy guards (full composition, as rule 1 does via stub)
21. v23.py:430, 446-448 | a bridge that passes the fluent into SEVERAL relations is recorded as plumbing of the alphabetically first one (`plumbing.setdefault` inside `for name in sorted(bridges)`); `attacher` then sends it to that relation's group | yes (names) | attach to all callees' majority group; refuse / leave grouped when several
22. v23.py:442-444, 383-386 | when a rule is reached through several bridges/stubs, the FIRST composition (stub order = occurrence order, i.e. file position) becomes the statement's `raw`; the others only add their features by union (660-670, `action_type` from the first) | yes (order): later steps read `raw` (rule keys' positive constants, families' canonical form, structural signatures, frame tests, Flow in no case) | union all views in every reader; pick by content
23. v23.py:360, 374-386 | rule 1 processes relations in alphabetical order and rewrites `work` as it goes; a rule once viewed is never re-viewed (`if rule_index in views`) | maybe (names): the first composition to reach a rule is final | compute all compositions on the unmodified forms, then iterate
24. v23.py:366-372 | rule 1 needs EVERY occurrence of the relation (class) to be the single call of a pass-through stub at its call position | no | majority of occurrences; any occurrence
25. v23.py:301-311 | a stub = next/legal head, only `does` literals plus exactly one call, call arguments all variables, head variables covered by call + does | no | allow other guard literals
26. v23.py:322-333 | a composed `does(R, M)` whose move variable occurs nowhere else is dropped | no | keep
27. v23.py:478-483 | rule 2 applies only when exactly one (role position, move position) pair is consistent over ALL calls; the `does` is put first in the body | no (body position of does is only read by order-sensitive readers, see 31) | majority of calls; append last
28. v23.py:575-617 | rule 3 (copies): an unreachable relation with exactly ONE fluent-shaped head position becomes a `next`; move position chosen before role, "so an all-variable position is a role"; a does only if exactly one of each | no | allow several fluent positions; role first
29. v23.py:530-546 | "reachable" = called, at any depth, from statements headed by legal/next/terminal/goal/sees/init | no | include role/base/input heads
30. v23.py:902-924 | a copy is set aside with its twin only if its canonical view equals EXACTLY ONE live statement (several matches: not set aside) | no | attach to the majority group of all matches
31. v23.py:942-944 | plumb_action: a stub whose `does` names an action (not a bare variable) is NOT plumbing, it stays in the grouping | no | all stubs plumbing; none
32. v23.py:962-964 + 709-718 | varmove: a variable is never an action name (removed from actions_read / action_type) | no | keep as a wildcard action
33. v23.py:686-688 | the vocabulary (aliases #320, subject slots, terminal closure) of a viewed game is re-derived from the FIRST view form of each statement, not from the original text | yes (via 22) | derive from originals; from all views
34. methods.py:897-907 | set-aside statements (plumbing, twins, aliases) are removed BEFORE the consensus, graph and grouping (they change edge weights, the ubiquity cut and coverage calibration) and re-attached afterwards | no | group them normally; attach before definitions_whole

## B. The consensus communities (v2.py C5, cluster.py, graph.py, methods.detect)

35. graph.py:97-116, cluster.py:206-243 | the six edge types and their SUM into one weight (edge kinds added, directed predicate edges both ways => a mutual call counts twice) | no | max over kinds; undirected predicate edges counted once
36. graph.py:148-156 | same_head edges skipped between statements whose subject sets are both non-empty and disjoint | no | always link; link only identical subjects
37. graph.py:165-196 | temporal edges skip a statement's own read-then-write and ubiquitous fluents | no | keep
38. graph.py:205-208 | ubiquitous-fluent cut uses `>= cutoff` and is skipped below 20 statements (operator and the existence of the skip) | no | `>`; no skip
39. graph.py:234-235 | shared_state edges only between POSITIVE readers | no | all readers
40. graph.py:245-255 | legality edge: legal(action) <-> ANY statement reading that action via does (not only next statements) | no | next statements only
41. v2.py:55 | C7: terminal edge switched off in every graph V2 builds | no | keep at V1's 0.5
42. methods.py:117-118 / cluster.py:252-272 | community detector = networkx Louvain (modularity) | yes (order): Louvain's result depends on node insertion order; the consensus averages it over 16 shuffles but does not remove it | Leiden (already wired, `leiden_detector`), Infomap, label propagation
43. cluster.py:333-360 | resolution = the largest whose coverage (core statements only) stays within tolerance of the coverage at lo, by geometric bisection; `>= floor` keeps a tie | maybe (coverage is from order-dependent Louvain) | modularity-optimal resolution; fixed resolution
44. cluster.py:389-395 | generic board updates are held out of the partition and re-attached as shared members | no | partition everything (`detect(overlap=False)`)
45. cluster.py:407-409 | communities of one statement are dropped | no | keep singletons
46. v2.py:117-118 | run seeds = 16*seed + i; the SAME seed drives the shuffle, the resolution search and Louvain | no | independent streams
47. v2.py:128-131 | each consensus run shuffles the statement list with `random.Random(s)` starting from FILE order | yes (order): a reordered file gives different shuffled orders, hence different counts | sort by a content key first, then shuffle
48. v2.py:136-140 | co-assignment counts only CORE members of each run's communities (shared members ignored) | no | include shared
49. v2.py:158-169 | consensus communities = connected components (single linkage) of pairs at or above the share (`>= threshold - 1e-12`) | no | cliques; average linkage; `>`
50. cluster.py:282-301 | shared members (C10 / overlap step) on the consensus partition: share of weighted degree `>=` threshold, also for statements in no community | no | `>`; only partitioned statements
51. cluster.py:616-636 | a held-out generic statement is shared into EVERY community it has an edge to | no | strongest community only
52. v2.py:1566-1567 | setup group (C8) = the `init` statements only (role facts join only via 12k) | no | init + role + static facts

## C. The rule level (v2.identify keyed path)

53. v2.py:1510-1525 | checked K: the method runs `identify` twice, the second with K limited to the keys `k_needed` finds in the first pass's grouping | no | K always; K never
54. v2.py:565-574 | k_needed: a key is needed if ANY statement left with it sits in a group where no OTHER statement reads that action | no (set loop with break) | ALL left statements
55. v2.py:629-656 | rule key = the ONE action a statement is about (legal head or does); subject only when exactly one subject constant is mentioned (positive literals and head, exclusions=True), else None | no | multi-action keys; subject from any constant
56. v2.py:657-665 | subject parts (amendment 9b): helper definitions whose every clause names exactly one subject in its head constants, >= 2 subjects; key (action, subject) if one action else a hash of predicate name + subject | no for membership (the hash is only an identity) | split also with one subject
57. v2.py:458-475 + 428-443 | action family = 2+ statements reading `does` that are identical after the action term is replaced by a placeholder and variables are numbered by FIRST OCCURRENCE in BODY ORDER (body NOT sorted) | yes (order of literals inside a statement): reordering one statement's conjuncts takes it out of its family. Checked: `_canonical_rule` of `next(p(X)) :- does(R, m(X)) & true(q(Y))` differs from the same rule with the two literals swapped | canonicalise as `v23._canonical_form` does (body sorted by shape)
58. v2.py:1590 | a family key OVERRIDES the statement's action key (`keys.update(families)`) | no | keep action key, families as subgroups
59. v2.py:520-541 | K withholds family members of a key whose own group would keep 1..floor statements; with 'own_change' only members that read their own fluent positively and do not merely persist it; a family left with < 2 dissolves | no | withhold all members; 'own'; 'any'
60. v2.py:688-707 | key_level: one group per key (setup excluded); a community's unkeyed rest kept together | no (part order sorted by key incl. action names, but order unused for membership) | merge keys with the same action
61. v2.py:703-704 + 1592-1595 | F1: the unkeyed rest is split into connected pieces using graph.neighbours over ALL edge types, including terminal edges, which carry weight 0 in C7 (and co_activation / co_use, empty) | no | use only edges with positive C7 weight
62. v2.py:774-791 | consumer placement (C13): only a DERIVED unkeyed statement (not facts) moves; to its callers' single group of 2+; if several, to its KEYED callers' single group | no | facts too; majority group
63. v2.py:1124-1131 | attach fragments = one-statement groups plus unplaced statements (incl. consensus-shared members), groups of 2+ only as targets | no | let fragments join fragments first
64. v2.py:1139-1153 | a fragment joins the group of 2+ with the highest MEAN C7 weight (mean, not total or max); weight 0 is never a join | no | total weight; max edge
65. v2.py:1171-1172, 1068-1078 | on a tie: secondary key = largest TOTAL weight, then the LARGEST group | no | smallest group; mean of shared-neighbour counts
66. v2.py:1173-1179, 1056-1065, 1032-1047 | then the group with the SMALLEST SHA-256 of the name-free structural signatures; equal hashes (strict) -> the fragment stays alone | no for order/names, but an arbitrary pick (hash order is a fixed pseudo-random choice) | leave every remaining tie alone; place by a further content key (caller/flow relation)
67. v2.py:1183-1200 | orphans (no positive weight to a group) join each other by best mean weight, connected components | no | leave orphans alone
68. v2.py:1156-1160 | pooling (12b) is decided BEFORE ordinary attachment, on the same fragment set | no | after attachment
69. v2.py:1340-1342 | pool a free (unkeyed, families count as keyed) fragment when its best weight to another free fragment is positive and `>=` its best weight to any group | no | `>`
70. v2.py:1322-1329 | frame guard (12i): a frame fragment whose enders all lie in ONE group of 2+ (none unplaced) is treated as keyed, never pooled | no | any enders in one group (majority)
71. v2.py:1253-1274 | frame enders = definitions of relations the frame reads under negation (not true/does/distinct) + other non-frame `next` writers of its fluent | no | include positive guards
72. v2.py:1352-1363 | pooled fragments join ALL partners at their best positive weight; components become groups | no | best partner only
73. v2.py:1368-1370, 1277-1288 | owns guard (12d): a pooled component every member of which is called from outside it is dropped | no | require only one member unowned
74. v2.py:1371-1374 | tie guard (12j): a component is kept if ANY member is tie-placed | no | ALL members; majority
75. v2.py:1300-1308 | placement_gap: a fragment whose best group weight is 0 (or tied) counts as gap 0, i.e. tie-placed | no | treat "no positive group" separately
76. v2.py:1614-1615, 799-819 | majority 'alone' (iii): EVERY one-statement group (not only hash-tie leftovers, despite the docstring at 1498-1500) with a strict-majority action among its keyed direct callers joins that action's subject-free key group of 2+ | no | only strict-tie leftovers; plurality
77. v2.py:727-736 | majority = strict (> half) of keyed direct callers; family-keyed callers count with their FAMILY key as the "action", so the target can be a family group | no | plurality; map family keys back to actions
78. v2.py:739-746 | generic_group returns the FIRST group in list order holding a (action, None) key; list order is `attach`'s (groups sorted by node-id strings) | maybe (names/order): only matters if two groups hold such statements, which key_level normally prevents | refuse when two
79. v2.py:1616-1621 + 876-882 | definitions kept whole: definitions are statements with one head predicate, EXCEPT legal/next/init/goal/terminal; `role` and `sees` heads are NOT excluded (all role facts are one definition) | no | exclude role/sees too
80. v2.py:874 | pure_only: action-linked predicates are skipped by definitions-whole | no | include them
81. v2.py:890-902 | round 6 (a): a definition unit in a group holding one of its keyed callers goes to the group with the most DISTINCT keys among its keyed callers, then most of its own statements | no | most callers; weight
82. v2.py:903-907 | otherwise: the group holding most of its statements | no | heaviest group
83. v2.py:908-916 | tie: largest total C7 weight from its statements, then the LARGEST group | no | smallest group
84. v2.py:917-927 | then smallest SHA-256 digest of (structural signatures of the definition, of the group); equal -> the definition becomes its own group | no for order/names; arbitrary pick | stay split; own group directly
85. v2.py:943-944, 983-1013 | strays (9a'): a one-statement plain helper joins the group holding most of its direct callers; tie -> larger group; still tied -> stays | no | stay on any tie
86. v2.py:1614-1621 | step order on the keyed level: key_level -> consumer placement -> pooling -> attachment -> place_alone -> definitions-whole -> strays | maybe | e.g. definitions-whole before attachment
87. v2.py:1622, 1528-1531 | final group order: by size, then statement positions (display order only; also the index space used by `also_used_by` and 12k's move records) | yes (order) but membership unaffected | content order

## D. After the rule level (attacher, amendment 12k)

88. methods.py:906-907 / v23.py:975-1015 | plumbing, twins and aliases are re-attached AFTER definitions-whole and strays, BEFORE 12k | maybe | attach before the rule level is finalised
89. v23.py:996-998, 1001-1007 | plumbing joins the group holding MOST of its callee relation's statements (count, not weight) | no | weight; caller groups
90. v23.py:1004-1007, 996-998 | count tie: the group holding the LOWEST-POSITIONED statement of the callee (members in file-index order); for an alias, the first caller in file order | yes (order) | weight, then structural hash; leave alone on ties
91. v23.py:990-991 | a twin joins its live twin's group (always, no count) | no | -
92. v23.py:1008-1010 | a set-aside statement with no member in any group becomes a group of its own (then 12k may move it) | no | setup group
93. v23_lone.py:154-157 | 12k: a lone `role` statement joins the setup group (only if one exists) | no | leave alone; join the group that reads role
94. v23_lone.py:158-167 | priority: users first; if a lone statement HAS users but they are in several groups (or any is in setup), it stays alone and the fluent rule is NOT tried | no | fall back to the fluent rule
95. v23_lone.py:158 | users = statements whose body calls the lone statement's head predicate (by raw name, not canonical alias), keywords excluded | names only in the sense of matching a predicate name, no order | read through #320 aliases
96. v23_lone.py:160-161 | any user in the setup group blocks the move | no | ignore setup users
97. v23_lone.py:162-166 | target needs ALL users in exactly ONE group, of size >= 2 | no | majority of users
98. v23_lone.py:168-174 | fluent rule: join the ONE group (of 2+) changing a fluent the statement reads; several writer groups -> stays | no | most writers; weight
99. v23_lone.py:46-53, 85-86 | Flow reads `not` and `or` bodies as reads (a negated `true` counts), `and` is not flattened | no | positive reads only; flatten `and`
100. v23_lone.py:79-131 | read / write positions traced through shared variables to a fixed point; writes seeded only from `next(V)` with a variable argument plus ground `next` heads | no | -
101. methods.py:953 | 12k reads the ORIGINAL statements (`nodes`), not the V2.3 view forms everything else used | no | read the view forms
102. v23_lone.py:178-186 | lone statements only join groups of 2+ (never another lone one); all decided on the input grouping | no | chain lone placements
103. methods.py:951-952 | 12k requires core == groups and raises otherwise | no | -

## E. Candidate pool only (the ablation candidates, not the displayed groups)

104. v2.py:187-235 | C2 hierarchy: average linkage (total weight / size product), all tied best pairs merged at once | no | complete / single linkage
105. v2.py:240-243 | C3 name tokens: head predicate split on "_", tokens longer than 2 letters | names, by design | other tokenisers
106. v2.py:1549-1552 | merge candidates listed in position order | yes (order), listing only | -
107. methods.py:690-695 | one 'display' candidate per displayed group except setup; a displayed group equal to a pool candidate is the pool's | no | -
108. cluster.py:451-496, 499-613 | ownership split: a test site = a non-only conjunct whose variables are bound elsewhere; guards = predicates tested by exactly one other unit; protected = called from outside | no | -

## Order- or name-dependent items (summary)

Definitely: 1, 2, 21, 22, 33 (through 22), 42, 47, 57, 90 (and 87, 106, which affect order or listing only).
Possibly: 3, 12, 18, 23, 43, 78, 86, 88.
Arbitrary but content-based (no order, no name): 66, 84 (smallest-hash picks).
