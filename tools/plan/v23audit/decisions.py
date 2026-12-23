"""Item-by-item decisions for V2.3's value registry (#648), on the frozen code (e3e9d35).

Classes: varied (a record of the value's variation on V2.3's own path), structural (cannot be varied
without changing what is computed), moot (on a path V2.3 turns off), being screened (the post-freeze
screen of 2026-12-22), NOT VARIED (a real choice with no V2.3 record; `earlier` names a record for an
older version's path when there is one).

Keys are 'file:line' (all items on the line) or 'file:line:value' (one literal).
"""
D23 = 'docs/paper-a/lgref-v23-declaration.md#'
D22 = 'docs/paper-a/lgref-v22-declaration.md#'
F21 = 'docs/paper-a/lgref-v21-freeze.md#'
SW = 'tools/sweep3c/variants.py:'
SEEDS = 'docs/paper-a/runs/sweep_3c/decision.md### Seed count'
INV = 'docs/paper-a/protocol.md#'   # the rewrites measure order and naming effects

V, S, M, B, N = 'varied', 'structural', 'moot', 'being screened', 'NOT VARIED'

SINGLETON = ('the minimum size 2 of a group, family or community: one-statement units are fragments, '
             'dropped or re-placed; a minimum of 3 was never tried')
UNIQUE = 'a uniqueness or tie test: exactly one candidate (or more than one), not a size threshold'
ARITY = 'the arity of a GDL term (e.g. does(R, M) has 3 parts, not(X) has 2): the language, not a setting'
OVERRIDDEN = 'a default that every V2.3 call overrides'
SEED = 'the default seed; seeds are varied (5 seeds, every subset re-scored)'

# (key) -> (class, note, record, earlier)
TABLE = {
    # ---- lgref/bench/methods.py
    'lgref/bench/methods.py:150:True': (N, "V1's overlap step inside community_rules (generic statements served by "
                                           'several communities, members shared above the overlap threshold) is on; '
                                           'never switched off for V2.3 (V2.2 removes overlap later by its tie rule, '
                                           'so this may have no effect)', '', ''),
    'lgref/bench/methods.py:152:2': (N, SINGLETON + ' (methods.detect: communities below 2 dropped)', '', ''),
    'lgref/bench/methods.py:656:0': (S, SEED, '', ''),
    "lgref/bench/methods.py:656:'structure'": (N, "the no-overlap tie rule hashes the statements' structure, not "
                                                  'their text (tie_keys)', '', D22 + '## Amendment 2'),
    "lgref/bench/methods.py:657:'lgref_v22'": (S, 'a label', '', ''),
    'lgref/bench/methods.py:657:True': (N, "V2.2's secondary, order-free tie key for C11' is on", '',
                                        D22 + '## Amendment 3'),
    'lgref/bench/methods.py:657:None': (S, OVERRIDDEN, '', ''),
    'lgref/bench/methods.py:658:False': (S, OVERRIDDEN + ' (round 5, pure only, round 6 are passed as True)', '', ''),
    'lgref/bench/methods.py:659:False': (N, "V2.2's round 7 (one narrow try at helper placement) is off", '',
                                         D22 + '## Amendment 10'),
    'lgref/bench/methods.py:659:None': (S, OVERRIDDEN, '', ''),
    'lgref/bench/methods.py:660:False': (S, OVERRIDDEN + ' (connected = amendment 9 F1, on)', '', ''),
    'lgref/bench/methods.py:660:None': (S, OVERRIDDEN, '', ''),
    'lgref/bench/methods.py:661:False': (S, OVERRIDDEN + ' (no-cross-attach, checked K, pooling are set from the rule set)', '', ''),
    'lgref/bench/methods.py:662:False': (S, OVERRIDDEN + ' (12g positive family floor is set from the rule set)', '', ''),
    'lgref/bench/methods.py:681:True': (N, "V2.2's C12 rule keys are on (keyed=True)", '', D22 + '## Amendment 1'),
    'lgref/bench/methods.py:682:False': (N, 'no overlap in the final grouping (the pre-test correction #499, the '
                                            "user's choice for V2.2)", '', D22 + '## Amendment 1'),
    'lgref/bench/methods.py:682:True': (N, "V2.2's consumer placement (C13) is on", '', D22 + '## Amendment 1'),
    'lgref/bench/methods.py:866:True': (V, 'copies set aside with their twins (amendment 3)', D23 + '## Amendment 3', ''),
    "lgref/bench/methods.py:869:2": (M, "amendment 10's family floor k = 2 (rule family_floor_2, not in 12k's rule set)", '', ''),
    "lgref/bench/methods.py:870:1": (M, "amendment 10's family floor k = 1 via family_floor_1 (not in 12k's rule set; "
                                        "12k sets floor 1 through k_change)", '', ''),
    "lgref/bench/methods.py:878:1": (V, "checked K's floor k = 1 (amendment 12a; k = 1, 2, 3 compared in amendment 10)",
                                     D23 + '## Amendment 10', ''),
    "lgref/bench/methods.py:880:1": (V, "K withholding only state changes, floor k = 1 (amendment 12a″; k = 1, 2, 3 "
                                        'compared in amendment 10)', D23 + '## Amendment 10', ''),
    "lgref/bench/methods.py:890:'alone'": (N, "V2.2 amendment 4's majority placement applies to statements the tie keys "
                                              "leave alone ('alone')", '', D22 + '## Amendment 4'),
    "lgref/bench/methods.py:899:'alone'": (N, "as line 890 (the set-aside path)", '', D22 + '## Amendment 4'),
    'lgref/bench/methods.py:891:True': (N, "V2.2's round 5, pure-only and round 6 rules are on", '',
                                        D22 + '## Amendment 8'),
    'lgref/bench/methods.py:899:True': (N, "V2.2's round 5 and pure-only rules are on (set-aside path)", '',
                                        D22 + '## Amendment 8'),
    'lgref/bench/methods.py:900:True': (N, "V2.2's round 6 is on (set-aside path)", '', D22 + '## Amendment 9'),
    'lgref/bench/methods.py:1217:0': (S, SEED, '', ''),
    'lgref/bench/methods.py:1373:0': (S, SEED, '', ''),
    # ---- lgref/identify/clauses.py
    'lgref/identify/clauses.py:83': (S, ARITY + ' (knows/2, knows/3)', '', ''),
    'lgref/identify/clauses.py:156:2': (S, ARITY + ' (a rule has a head and a body)', '', ''),
    'lgref/identify/clauses.py:168:1': (S, 'one predicate with several arities is skipped: ' + UNIQUE, '', ''),
    'lgref/identify/clauses.py:390:1': (S, ARITY, '', ''),
    'lgref/identify/clauses.py:398:1': (S, ARITY, '', ''),
    'lgref/identify/clauses.py:405:2': (S, ARITY, '', ''),
    'lgref/identify/clauses.py:451:1': (S, ARITY, '', ''),
    'lgref/identify/clauses.py:459:2': (S, ARITY, '', ''),
    'lgref/identify/clauses.py:594:1': (S, ARITY + ' (an action with arguments)', '', ''),
    'lgref/identify/clauses.py:626:2': (N, 'a subject slot needs a class of at least 2 places', '', ''),
    'lgref/identify/clauses.py:626:1': (S, UNIQUE + ' (two classes of the same best size: no subject)', '', ''),
    'lgref/identify/clauses.py:666:1': (S, ARITY, '', ''),
    'lgref/identify/clauses.py:681:1': (S, ARITY, '', ''),
    'lgref/identify/clauses.py:698:2': (S, ARITY, '', ''),
    'lgref/identify/clauses.py:713:1': (N, "the terminal closure's default depth 1 (how far terminal's helpers are "
                                           'followed)', '', ''),
    'lgref/identify/clauses.py:301:1': (S, ARITY, '', ''),
    'lgref/identify/clauses.py:380:False': (S, 'the polarity of a goal as it is walked', '', ''),
    'lgref/identify/clauses.py:445:True': (S, 'the polarity of a goal under not', '', ''),
    # ---- lgref/identify/cluster.py
    'lgref/identify/cluster.py:235:0.0': (S, 'an edge type with no weight contributes nothing', '', ''),
    'lgref/identify/cluster.py:289:True': (S, 'a networkx argument (edge data wanted)', '', ''),
    'lgref/identify/cluster.py:293:True': (S, 'a networkx argument (edge data wanted)', '', ''),
    'lgref/identify/cluster.py:330:1': (S, 'avoids division by zero on an empty graph', '', ''),
    'lgref/identify/cluster.py:334:0.5': (V, 'resolution search lower bound', SW + 'res_wide', ''),
    'lgref/identify/cluster.py:334:64.0': (V, 'resolution search upper bound', SW + 'res_wide', ''),
    'lgref/identify/cluster.py:334:10': (V, 'resolution search steps', SW + 'res_steps_', ''),
    'lgref/identify/cluster.py:355:0.5': (N, 'the resolution search bisects in log space (geometric mean); a linear '
                                             'midpoint was never tried', '', ''),
    'lgref/identify/cluster.py:363:0': (S, SEED, '', ''),
    'lgref/identify/cluster.py:363:1.0': (S, OVERRIDDEN + ' (the calibrated resolution is passed)', '', ''),
    'lgref/identify/cluster.py:364:2': (N, SINGLETON + ' (cluster.cluster: communities below 2 dropped in each run)', '', ''),
    'lgref/identify/cluster.py:365:True': (N, 'generic board updates held out of the partition and reattached to '
                                              'every community they serve (hold_out_generic)', '', ''),
    'lgref/identify/cluster.py:483:2': (S, ARITY + ' (not(X))', '', ''),
    'lgref/identify/cluster.py:486:1': (S, 'a test site needs a body with something besides the test: ' + UNIQUE, '', ''),
    'lgref/identify/cluster.py:597:1': (S, UNIQUE + ' (a guard used by exactly one unit)', '', ''),
    "lgref/identify/cluster.py:264:'weight'": (S, 'the networkx edge attribute name', '', ''),
    # ---- lgref/identify/graph.py
    'lgref/identify/graph.py:118:True': (S, OVERRIDDEN + ' where it matters: each edge type passes directed', '', ''),
    'lgref/identify/graph.py:149:2': (S, 'a pair needs two statements', '', ''),
    'lgref/identify/graph.py:151:2': (S, 'pairs of statements', '', ''),
    'lgref/identify/graph.py:235:2': (S, 'pairs of statements', '', ''),
    'lgref/identify/graph.py:260:2': (S, 'pairs of statements', '', ''),
    'lgref/identify/graph.py:156:False': (S, 'the edge is symmetric by its definition', '', ''),
    'lgref/identify/graph.py:236:False': (S, 'the edge is symmetric by its definition', '', ''),
    'lgref/identify/graph.py:255:False': (S, 'the edge is symmetric by its definition', '', ''),
    'lgref/identify/graph.py:261:False': (S, 'the edge is symmetric by its definition', '', ''),
    'lgref/identify/graph.py:207:3': (N, 'the hub cut never removes a fluent read by fewer than 3 statements '
                                         '(a floor under the 8% fraction)', '', ''),
    # ---- lgref/identify/v2.py
    'lgref/identify/v2.py:55:0.0': (V, 'the ending edge is off', SW + 'w_terminal_', ''),
    'lgref/identify/v2.py:59:16': (V, 'consensus runs', SW + 'runs_', ''),
    'lgref/identify/v2.py:66:0.9': (V, 'consensus share', SW + 'share_', ''),
    'lgref/identify/v2.py:67': (M, 'a measurement grid read only by lgref/bench/v2_fixing.py', '', ''),
    'lgref/identify/v2.py:79:12': (N, 'similarities are rounded to 12 digits before ties are found (expected to make '
                                      'no difference unless two weights differ below 1e-12)', '', ''),
    'lgref/identify/v2.py:121:0': (S, SEED, '', ''),
    'lgref/identify/v2.py:159:1e-12': (S, 'floating-point tolerance on the share comparison', '', ''),
    'lgref/identify/v2.py:168:2': (N, SINGLETON + ' (consensus parts of 2+)', '', ''),
    'lgref/identify/v2.py:181:0': (S, 'the seed of a detector that is given the partition (no randomness used)', '', ''),
    'lgref/identify/v2.py:199:1': (S, 'stop when one cluster is left', '', ''),
    'lgref/identify/v2.py:200:0.0': (S, 'start of a maximum search', '', ''),
    'lgref/identify/v2.py:232:1': (S, 'a merge joins more than one cluster', '', ''),
    'lgref/identify/v2.py:243:2': (N, 'a name token must be longer than 2 characters (C3/C9 name tokens)', '', ''),
    "lgref/identify/v2.py:243:'N:'": (S, 'a prefix that marks name tokens', '', ''),
    'lgref/identify/v2.py:315:0.0': (S, 'start of a sum', '', ''),
    'lgref/identify/v2.py:440:3': (S, ARITY, '', ''),
    'lgref/identify/v2.py:470:1': (N, SINGLETON + ' (an action family needs 2+ statements of one shape)', '', ''),
    'lgref/identify/v2.py:472:12': (S, 'length of a hash used as a name', '', ''),
    'lgref/identify/v2.py:478:False': (S, OVERRIDDEN + ' (the family shape sets these)', '', ''),
    'lgref/identify/v2.py:513:False': (S, OVERRIDDEN + ' (positive is passed from k_pos, off)', '', ''),
    'lgref/identify/v2.py:540:1': (N, SINGLETON + ' (a family of one dissolves)', '', ''),
    'lgref/identify/v2.py:619:1': (S, UNIQUE, '', ''),
    'lgref/identify/v2.py:623:2': (N, 'subject parts need at least 2 different subjects', '', ''),
    'lgref/identify/v2.py:629:False': (S, OVERRIDDEN, '', ''),
    'lgref/identify/v2.py:650:1': (S, UNIQUE, '', ''),
    'lgref/identify/v2.py:656:1': (S, UNIQUE, '', ''),
    'lgref/identify/v2.py:662:1': (S, UNIQUE, '', ''),
    'lgref/identify/v2.py:734:2': (N, 'majority action means a strict majority (more than half) of keyed callers', '',
                                   D22 + '## Amendment 4'),
    'lgref/identify/v2.py:743:1': (N, 'part of the minimum group size 2 (choice:min_group_size)', '', ''),
    'lgref/identify/v2.py:749:False': (S, OVERRIDDEN, '', ''),
    'lgref/identify/v2.py:769:1': (N, 'part of the minimum group size 2 (choice:min_group_size)', '', ''),
    'lgref/identify/v2.py:781:1': (S, UNIQUE, '', ''),
    'lgref/identify/v2.py:783:1': (S, UNIQUE, '', ''),
    'lgref/identify/v2.py:787:1': (S, UNIQUE, '', ''),
    'lgref/identify/v2.py:809:1': (N, 'part of the minimum group size 2 (choice:min_group_size)', '', ''),
    'lgref/identify/v2.py:850:False': (S, OVERRIDDEN, '', ''),
    'lgref/identify/v2.py:851:False': (S, OVERRIDDEN, '', ''),
    'lgref/identify/v2.py:883:True': (N, "round 6 reads C12's keys with exclusions and parts", '', D22 + '## Amendment 9'),
    'lgref/identify/v2.py:900:1': (S, UNIQUE, '', ''),
    'lgref/identify/v2.py:901:0': (S, 'a missing count is zero', '', ''),
    'lgref/identify/v2.py:902:0': (S, 'a missing count is zero', '', ''),
    'lgref/identify/v2.py:904:2': (S, UNIQUE + ' (fewer than two homes: nothing to choose)', '', ''),
    'lgref/identify/v2.py:908:1': (S, UNIQUE, '', ''),
    'lgref/identify/v2.py:917:1': (S, UNIQUE, '', ''),
    'lgref/identify/v2.py:992:1': (S, UNIQUE, '', ''),
    'lgref/identify/v2.py:1041:1': (S, 'counting', '', ''),
    'lgref/identify/v2.py:1081:False': (S, OVERRIDDEN, '', ''),
    'lgref/identify/v2.py:1082:False': (S, OVERRIDDEN, '', ''),
    'lgref/identify/v2.py:1127:1': (N, 'part of the minimum group size 2 (choice:min_group_size)', '', ''),
    'lgref/identify/v2.py:1128:1': (N, 'part of the minimum group size 2 (choice:min_group_size)', '', ''),
    'lgref/identify/v2.py:1147:0.0': (S, 'a non-positive affinity is no home', '', ''),
    'lgref/identify/v2.py:1168:1': (S, UNIQUE, '', ''),
    'lgref/identify/v2.py:1173:1': (S, UNIQUE, '', ''),
    'lgref/identify/v2.py:1297:0.03': (V, 'pool tie tolerance', SW + 'tie_eps_', ''),
    'lgref/identify/v2.py:664:10': (S, 'length of a hash used as a name', '', ''),
    'lgref/identify/v2.py:1305:1': (S, UNIQUE + ' (a runner-up exists)', '', ''),
    'lgref/identify/v2.py:1307:1': (S, UNIQUE + ' (a runner-up exists)', '', ''),
    'lgref/identify/v2.py:1304:True': (S, 'sorting best first', '', ''),
    'lgref/identify/v2.py:1306:0.0': (S, 'no gap when tied or not positive', '', ''),
    'lgref/identify/v2.py:1307:0.0': (S, 'no runner-up means a gap of the whole weight', '', ''),
    'lgref/identify/v2.py:1327:1': (S, UNIQUE + ' (all enders in one group)', '', ''),
    'lgref/identify/v2.py:1335:0.0': (S, 'the zero affinity', '', ''),
    'lgref/identify/v2.py:1440:1': (S, UNIQUE + ' (a fact updated from more than one group)', '', ''),
    'lgref/identify/v2.py:1455:0': (S, 'counters start at zero', '', ''),
    'lgref/identify/v2.py:1456:0': (S, 'counters start at zero', '', ''),
    'lgref/identify/v2.py:1473:0': (S, SEED, '', ''),
    'lgref/identify/v2.py:1474:False': (N, "C11 completion is off (V2.1's alternative completion=True)", '',
                                        F21 + '**Status'),
    "lgref/identify/v2.py:1474:'share_weight'": (N, "the C2 affinity is 'share_weight' (V2.1's alternative 'weight')", '',
                                                 F21 + '**Status'),
    'lgref/identify/v2.py:1475:True': (N, 'token split and bridges are on (V2.1 compared token_split=False)', '',
                                       F21 + '**Status'),
    'lgref/identify/v2.py:1475:False': (S, OVERRIDDEN + ' (keyed and overlap are passed)', '', ''),
    'lgref/identify/v2.py:1476:False': (S, OVERRIDDEN, '', ''),
    "lgref/identify/v2.py:1476:'text'": (S, OVERRIDDEN + " (tie_keys='structure' is passed)", '', ''),
    'lgref/identify/v2.py:1477:False': (S, OVERRIDDEN, '', ''),
    'lgref/identify/v2.py:1478:False': (S, OVERRIDDEN, '', ''),
    'lgref/identify/v2.py:1479:False': (S, OVERRIDDEN, '', ''),
    'lgref/identify/v2.py:1480:False': (S, OVERRIDDEN, '', ''),
    'lgref/identify/v2.py:1553:0': (S, 'the index of the first context', '', ''),
    "lgref/identify/v2.py:95:'leaf'": (S, 'a label', '', ''),
    # ---- lgref/identify/v23.py
    'lgref/identify/v23.py:250:1': (S, UNIQUE, '', ''),
    'lgref/identify/v23.py:293:3': (S, ARITY, '', ''),
    'lgref/identify/v23.py:301:1': (S, 'a stub calls exactly one predicate: ' + UNIQUE, '', ''),
    'lgref/identify/v23.py:318:3': (S, ARITY, '', ''),
    'lgref/identify/v23.py:406:2': (S, ARITY, '', ''),
    'lgref/identify/v23.py:410:3': (S, ARITY, '', ''),
    'lgref/identify/v23.py:471:3': (S, ARITY, '', ''),
    'lgref/identify/v23.py:481:1': (S, UNIQUE, '', ''),
    'lgref/identify/v23.py:507:2': (S, ARITY, '', ''),
    'lgref/identify/v23.py:519:3': (S, ARITY, '', ''),
    'lgref/identify/v23.py:525:2': (S, ARITY, '', ''),
    'lgref/identify/v23.py:749:False': (V, "amendment 4's full alias reading (narrow and keyword-only were "
                                           'compared in amendments 4 and 6)', D23 + '## Amendment 6', ''),
    'lgref/identify/v23.py:758:1': (S, UNIQUE, '', ''),
    'lgref/identify/v23.py:761:1': (V, 'an alias has exactly one condition (amendment 4: one-condition aliases; '
                                       "amendment 5 compared full A's safeguard)", D23 + '## Amendment 4', ''),
    'lgref/identify/v23.py:781:True': (S, OVERRIDDEN + ' (p1, p2 are set from the rule set)', '', ''),
    'lgref/identify/v23.py:859:3': (S, ARITY, '', ''),
    'lgref/identify/v23.py:927:False': (S, OVERRIDDEN + ' (with_twins=True is passed)', '', ''),
    'lgref/identify/v23.py:971:3': (S, ARITY, '', ''),
    # ---- lgref/identify/v23_lone.py
    'lgref/identify/v23_lone.py:148:1': (N, 'part of the minimum group size 2 (choice:min_group_size)', '', ''),
    'lgref/identify/v23_lone.py:171:1': (V, "12k's second step: the one group that changes a fluent the statement "
                                            'reads (exactly one writer)', D23 + '## Amendment 12k', ''),
    'lgref/identify/v23_lone.py:173:2': (N, 'part of the minimum group size 2 (choice:min_group_size)', '', ''),
    'lgref/identify/clauses.py:596:1': (S, 'positions in a term are counted from 1 (after the name)', '', ''),
    'lgref/identify/cluster.py:328:0.0': (S, 'an empty graph has coverage 0', '', ''),
    'lgref/identify/v2.py:1005:1': (S, UNIQUE, '', ''),
    'lgref/identify/v2.py:1008:1': (S, UNIQUE, '', ''),
    'lgref/identify/v23.py:475': (S, 'the argument positions of a call, taken in pairs', '', ''),
    'lgref/identify/v23.py:512:0': (S, 'a position index', '', ''),
    'lgref/identify/v23.py:587:1': (S, UNIQUE, '', ''),
    'lgref/identify/v23.py:607:1': (S, UNIQUE, '', ''),
    'lgref/identify/v23.py:922:1': (S, UNIQUE + ' (exactly one twin)', '', ''),
    'lgref/identify/v23.py:1001:1': (S, 'counting', '', ''),
    'lgref/identify/v23_lone.py:163:1': (N, "12k step 1's 'all users in one group' (choice:12k_users_all_one_group)", '', ''),
    'lgref/identify/v23_lone.py:165:2': (N, 'part of the minimum group size 2 (choice:min_group_size)', '', ''),
}
# Module constants, by (file, constant name); 'name:value' narrows to one value
CONSTANTS = {
    ('lgref/identify/cluster.py', 'COVERAGE_TOLERANCE'): (V, 'coverage tolerance', SW + 'cov_tol_', ''),
    ('lgref/identify/cluster.py', 'DEFAULT_WEIGHTS:3.0'): (V, 'legality edge weight', SW + 'w_legality_', ''),
    ('lgref/identify/cluster.py', 'DEFAULT_WEIGHTS:2.5'): (V, 'shared-state edge weight', SW + 'w_shared_state_', ''),
    ('lgref/identify/cluster.py', 'DEFAULT_WEIGHTS:2.0'): (V, 'same-definition edge weight', SW + 'w_same_head_', ''),
    ('lgref/identify/cluster.py', 'DEFAULT_WEIGHTS:1.5'): (V, 'across-a-turn edge weight', SW + 'w_temporal_', ''),
    ('lgref/identify/cluster.py', 'DEFAULT_WEIGHTS:1.0'): (V, 'direct-use edge weight', SW + 'w_predicate_', ''),
    ('lgref/identify/cluster.py', 'DEFAULT_WEIGHTS:0.0'): (V, 'co-activation and co-use edges off', SW + 'w_co_use_', ''),
    ('lgref/identify/cluster.py', 'DEFAULT_WEIGHTS:0.5'): (M, 'the ending weight 0.5 is replaced by 0 in v2.WEIGHTS', '', ''),
    ('lgref/identify/cluster.py', 'DEFAULT_WEIGHTS'): (S, 'edge type names', '', ''),
    ('lgref/identify/cluster.py', 'DEFAULT_OVERLAP_THRESHOLD'): (B, 'a statement is also shared with a second community when 25% of its edge weight goes there', '', ''),
    ('lgref/identify/cluster.py', 'HELPER_KINDS'): (S, 'statement kind labels', '', ''),
    ('lgref/identify/cluster.py', 'nx'): (S, 'an import message', '', ''),
    ('lgref/bench/methods.py', 'nx'): (S, 'an import message', '', ''),
    ('lgref/bench/methods.py', 'V2_METHODS'): (S, 'names of registered methods', '', ''),
    ('lgref/identify/graph.py', 'DEFAULT_MIN_ASSOCIATION'): (M, 'only for co-activation edges, which V2.3 turns off (weight 0)', '', ''),
    ('lgref/identify/graph.py', 'DEFAULT_MIN_CONTAINMENT'): (M, 'only for co-use edges, which V2.3 turns off (weight 0)', '', ''),
    ('lgref/identify/graph.py', 'EDGE_TYPES'): (S, "edge type names (each type's weight is varied)", '', ''),
    ('lgref/identify/graph.py', 'MIN_CLAUSES_FOR_UBIQUITY_CUT'): (B, 'below 20 statements the hub cut is skipped',
                                                                  '', ''),
    ('lgref/identify/graph.py', 'UBIQUITOUS_READ_FRACTION'): (V, 'hub cut', SW + 'hub_', ''),
    ('lgref/identify/heldout_guard.py', '*'): (M, 'the held-out guard: refuses held-out games before the freeze, never '
                                                  'changes a grouping', '', ''),
    ('lgref/identify/v2.py', 'AFFINITIES'): (S, 'names of the two affinities', '', ''),
    ('lgref/identify/v2.py', 'CONSENSUS_RUNS'): (V, 'consensus runs', SW + 'runs_', ''),
    ('lgref/identify/v2.py', 'CONSENSUS_THRESHOLD'): (V, 'consensus share', SW + 'share_', ''),
    ('lgref/identify/v2.py', 'POOL_TIE_EPS'): (V, 'pool tie tolerance', SW + 'tie_eps_', ''),
    ('lgref/identify/v2.py', 'SPLIT_RULE'): (B, "the split rule 'components'", '', ''),
    ('lgref/identify/v2.py', 'SPLIT_RULES'): (S, 'names of the split rules', '', ''),
    ('lgref/identify/v2.py', 'THRESHOLD_GRID'): (M, 'a measurement grid read only by lgref/bench/v2_fixing.py', '', ''),
    ('lgref/identify/v2.py', 'WEIGHTS'): (V, 'the ending edge is off', SW + 'w_terminal_', ''),
    ('lgref/identify/v2.py', '_DIGITS'): (N, 'similarities are rounded to 12 digits before ties are found', '', ''),
    ('lgref/identify/v2.py', 'FAMILY'): (S, 'a label', '', ''),
    ('lgref/identify/v2.py', '_NOT_DEFINITIONS'): (S, 'statement kind labels', '', ''),
    ('lgref/identify/v23.py', '_NOT_RELATIONS'): (S, 'GDL keywords', '', ''),
    ('lgref/identify/v23.py', 'KEYWORD_HEADS'): (S, 'GDL keywords', '', ''),
    ('lgref/identify/v23.py', 'KEYWORD_READS'): (S, 'GDL keywords (amendment 6 reads only aliases of these)', '', ''),
}

# 12k's rule chain in v23.py: line -> amendment that switched the rules on (each compared on and off)
CHAIN = {45: 'Amendment 1', 47: 'Amendment 2', 49: 'Amendment 3', 52: 'Amendment 4',
         60: 'Amendment 8', 62: 'Amendment 9', 86: 'Amendment 12', 90: 'Amendment 12', 93: 'Amendment 12',
         96: 'Amendment 12a⁗', 99: 'Amendment 12k'}

# Hard-coded choices that are not literals (found by reading the traced functions)
CHOICES = {
    'choice:community_detector': (V, 'Louvain community detection inside each consensus run', SW + 'algo_', ''),
    'choice:linkage': (N, 'groups are compared by the MEAN edge weight over their statement pairs (average linkage) '
                          "in C2's hierarchy, C11's affinity and C11′ placement; single or complete linkage was never "
                          'tried', '', ''),
    'choice:consensus': (V, 'statements are grouped when they share a community in a share of the runs',
                         SW + 'share_', ''),
    'choice:edge_types': (V, 'the five edge types and the two that are off; each weight was set to 0',
                          SW + 'w_legality_x0.0', ''),
    'choice:a9_connectivity': (B, "amendment 9 F1's connectivity: any typed edge (alternative: positive C7 weight only)", '', ''),
    'choice:a9_split_scope': (B, 'amendment 9 F1 splits the unkeyed remainder of each community (alternative: every final group)', '', ''),
    'choice:a9_piece_2plus': (B, "amendment 9: a connected piece of 2+ stays a group (alternative: re-attached through C11' as a unit)", '', ''),
    'choice:a9_reattach': (B, "amendment 9: re-attachment by C11' mean weight (alternative: the piece's strongest single edge)", '', ''),
    'choice:a9_f2_test': (B, 'amendment 9 F2: a stub is plumbing only if every does move is a variable (alternative: if any)', '', ''),
    'choice:a2_plumbing_tie': (B, 'amendment 2 (a): plumbing re-attaches to the most callee rules, ties to the lowest position (alternative: keep the stub)', '', ''),
    'choice:min_group_size': (N, SINGLETON + '. One setting used in many places: methods.detect and cluster.cluster '
                                 "min_size, consensus parts, families, C11' groups of 2+ against fragments, 12k's lone "
                                 'placement', '', ''),
    'choice:12k_users_all_one_group': (N, "12k step 1: a lone helper joins its users' group only when ALL its users sit in "
                                          'one group (a majority of users was never tried)', '', ''),
    'choice:12k_step_order': (N, "12k tries the users step before the writer step (the reverse order changes results: "
                                 'its mutation test fails 2 tests); never measured on the dev games', '', ''),
    'choice:12k_role_to_setup': (N, '12k step 3: a lone role fact joins the setup group (staying alone was the 12j '
                                    'behaviour, compared as 12j against 12k only together with steps 1-2)', '', ''),
    'choice:louvain_threshold': (N, "networkx's Louvain stops when a pass gains less than 1e-07 modularity (the "
                                    "library default, networkx 3.2.1; never set or varied)", '', ''),
    'choice:order': (S, 'deterministic orders (statement position, canonical text, structural hash) used to make '
                        'the output reproducible; their effect is measured by the reorder, permute and scramble '
                        'rewrites of the invariance test', '', ''),
}

# ---- Non-numeric decisions (user, 2026-12-22 17:05): every tie-break, aggregation, "which side wins"
# rule, on/off switch and seed derivation on V2.3's path, each counted once. `order`: can the
# decision depend on statement ORDER (or on names)? `exposed`: which rewrites would show it.
# `alternatives`: order-independent ones worth testing, the principled content-based one first.
# `priority`: 1 = position-dependent tie (top), 2 = name-dependent or arbitrary-but-order-free,
# 3 = an aggregation or design rule with no order effect.
NONNUMERIC = {
    'choice:tie_plumbing_lowest_callee': dict(
        cls=N, priority=1,
        where='lgref/identify/v23.py:1001-1012 (attacher, amendment 2 (a), also twins and aliases)',
        decides='a set-aside pass-through stub (or twin, or alias) joins the group holding most of its '
                "callee's statements; on a tie, the group holding the callee statement that comes FIRST in "
                'the description',
        order='yes: position-based tie (members are in statement order)',
        exposed='reorder and permute, only on games where a stub ties between two groups',
        record='', earlier='',
        alternatives=['the group with the strongest total edge weight to the callee statements it holds',
                      "the structural-hash tie rule C11' uses (order- and name-free), alone on an exact tie",
                      'the larger group', 'keep the stub in the grouping (amendment 2 (a) alternative, '
                      'being screened)', 'leave the stub apart']),
    'choice:alias_first_base': dict(
        cls=N, priority=1,
        where='lgref/identify/clauses.py:180-200 (detect_predicate_aliases)',
        decides='a predicate that is an argument-dropping variant of several base predicates takes the '
                'FIRST base in the order the description defines them',
        order='yes: dictionary order is first-definition order',
        exposed='reorder, only when a variant matches two bases',
        record='', earlier='',
        alternatives=['no alias when the base is ambiguous', 'the base with the most uses',
                      'the base with the smallest structural hash']),
    'choice:first_group_found': dict(
        cls=N, priority=1,
        where='lgref/identify/v2.py:742 (generic_group, used by C13 majority placement) over the level in '
              "ordered() order (size, then statement position, v2.py:1527-1530)",
        decides="a helper moves to the FIRST group of 2+ holding the action's subject-free keyed statements; "
                'between two such groups of equal size, the one whose statements come first',
        order='yes: position decides between equal-size groups',
        exposed='reorder, only when two such groups exist',
        record='', earlier='',
        alternatives=['the group with the strongest total edge weight to the helper',
                      'no move when the group is not unique', 'the larger group, then the structural hash']),
    'choice:consensus_shuffle_from_input_order': dict(
        cls=N, priority=1,
        where='lgref/identify/v2.py:128-130 (co_assignment); cluster.weighted_graph adds edges in position '
              'order (cluster.py:238)',
        decides='each consensus run shuffles the statements with Random(seed) starting from the INPUT order, '
                "and Louvain visits nodes in that order: a reordered description gives different runs",
        order='yes: the same seed gives a different shuffle of a reordered description',
        exposed='reorder, permute, scramble (measured: the invariance cells are exactly this effect, '
                'damped by the 16-run consensus)',
        record='', earlier='',
        alternatives=['sort the statements by structural hash before shuffling (order-free start)',
                      'more runs (varied: runs_4 to runs_64)']),
    'choice:name_sorted_rewriting': dict(
        cls=N, priority=2,
        where="lgref/identify/v23.py:360 and 457 (stub and class rules: `for name in sorted(defined)`, "
              'first-found loops)',
        decides='the reading rules visit relation names in ALPHABETICAL order and act on the first match',
        order='names: renaming can change the visiting order; outcome changes only if two rules interact',
        exposed='scramble (renaming)',
        record='', earlier='',
        alternatives=['apply all matches of one pass at once (order-free fixed point)',
                      'visit by structural hash']),
    'choice:class_representative': dict(
        cls=S, priority=3,
        where='lgref/identify/v23.py:256 and 908 (rep = min of a same-up-to-name class)',
        decides='a class of relations identical up to name is labelled by its alphabetically first member',
        order='names, but only as a label: equality between canonical forms is the same for any choice',
        exposed='none expected',
        record='', earlier='',
        alternatives=['any fixed label (no effect expected)']),
    'choice:tie_structural_hash': dict(
        cls=N, priority=2,
        where="lgref/identify/v2.py:1052-1060, 1165-1176 (C11' tie_hash with tie_keys='structure', strict)",
        decides='a fragment tied between groups (after weight, total weight and size) joins the group with the '
                "smallest SHA-256 of the statements' structural signatures; an exact hash tie leaves it alone",
        order='no: structural signatures read no position and no name',
        exposed='none (order- and name-free), but the pick is arbitrary among truly tied groups',
        record='', earlier=D22 + '## Amendment 2',
        alternatives=['leave the fragment alone on any tie', 'keep it in every tied group (overlap)',
                      'the group with the most statements of the same action key']),
    'choice:secondary_tie_total_then_size': dict(
        cls=N, priority=3,
        where="lgref/identify/v2.py:1065-1078 (_secondary, amendment 3) and 908-917 (definitions_whole)",
        decides='among tied groups, the largest TOTAL edge weight wins, then the LARGER group',
        order='no', exposed='none',
        record='', earlier=D22 + '## Amendment 3',
        alternatives=['the smaller group second', 'mean instead of total weight', 'no secondary key']),
    'choice:definitions_whole_order': dict(
        cls=N, priority=3,
        where='lgref/identify/v2.py:886-925 (round 6, definitions_whole)',
        decides="a helper's definitions go to the group whose keyed users name the most distinct actions, then "
                'the group with the most of its definitions, then total weight, then size, then a content hash',
        order='no (the last key is a content hash)', exposed='scramble only if the hash reads names',
        record='', earlier=D22 + '## Amendment 9',
        alternatives=['homes count first', 'leave in place on a tie']),
    'choice:strays_count_then_size': dict(
        cls=N, priority=3,
        where='lgref/identify/v2.py:996-1012 (_strays, round 6)',
        decides='a stray statement moves to the group holding most of its callers, then the larger group; '
                'still tied, it stays',
        order='no', exposed='none', record='', earlier=D22 + '## Amendment 9',
        alternatives=['strongest total edge weight instead of caller count', 'stay on any tie']),
    'choice:pool_ties_go_to_pool': dict(
        cls=N, priority=3,
        where='lgref/identify/v2.py:1338-1341 (pool_fragments, amendment 12b)',
        decides="a fragment whose best link to another fragment EQUALS its best link to a group is pooled with "
                'fragments (>=)',
        order='no', exposed='none', record='', earlier='',
        alternatives=['the group wins a tie (>)', 'leave apart on a tie']),
    'choice:consumer_keyed_wins': dict(
        cls=N, priority=3,
        where='lgref/identify/v2.py:781 (consumer_place, C13)',
        decides="a helper used from several groups goes to the one keyed caller group when exactly one exists",
        order='no', exposed='none', record='', earlier=D22 + '## Amendment 1',
        alternatives=['majority of all callers', 'strongest total edge weight']),
    'choice:plumbing_count_aggregation': dict(
        cls=N, priority=3,
        where='lgref/identify/v23.py:1001 (attacher)',
        decides="a stub's home is chosen by the COUNT of callee statements in a group",
        order='no', exposed='none', record='', earlier='',
        alternatives=['total edge weight', 'share of the group']),
    'choice:seed_derivation': dict(
        cls=S, priority=3,
        where='lgref/identify/v2.py:117-118 (run_seeds: runs x seed + i)',
        decides='the consensus runs of seed s use seeds 16s..16s+15, so the 5 measured seeds never share a run',
        order='no', exposed='none', record='', earlier='',
        alternatives=['any disjoint derivation (no effect expected beyond the seed variation already measured)']),
}
for _k, _d in NONNUMERIC.items():
    CHOICES[_k] = (_d['cls'], _d['decides'], _d.get('record', ''), _d.get('earlier', ''))
