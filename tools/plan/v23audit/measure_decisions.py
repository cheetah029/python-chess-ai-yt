"""Item-by-item decisions for the MEASURES' registry (#648 phase 2). Classes as in decisions.py.
The fourth field, when set, flags the decision ARBITRARY and says the order-free alternative."""
PA = 'docs/paper-a/'
V, S, M, N = 'varied', 'structural', 'moot', 'NOT VARIED'
RANDOM = (S, 'seeded random play: the seeds are protocol (base 0, variants 1, validity 7, null draws by seed)',
          '', '')
B = 'lgref/bench/'
OVR = 'a default every measured call overrides'
UNIQ = 'a uniqueness or one-element test'
IDX = 'an index into a job tuple or a record field position'
ZERO = 'start of a sum or a maximum'
TABLE = {
    # the GDL checker (#663): called by the loader and by every rewording; it refuses, it measures nothing
    B + 'gdl_valid.py:35': (S, "how many arguments GDL's keywords take", '', ''),
    B + 'gdl_valid.py:36': (S, "how many arguments GDL's keywords take", '', ''),
    B + 'gdl_valid.py:94': (S, 'an option of a recursive function: not yet inside a `~`', '', ''),
    B + 'gdl_valid.py:85': (S, 'an option of a recursive function: the term itself, not a part of it', '', ''),
    B + 'gdl_valid.py:91': (S, 'an option of a recursive function: a part of the term', '', ''),
    B + 'gdl_valid.py:131': (S, 'GDL: a goal value is a whole number from 0 to 100', '', ''),
    B + 'gdl_valid.py:157': (S, UNIQ, '', ''),
    B + 'ablation_metrics.py:131': (S, 'a one-move joint action is named by its move', '', ''),
    B + 'ablation_metrics.py:164': (S, 'entropy needs more than one share', '', ''),
    B + 'ablation_metrics.py:171': (S, ZERO, '', ''),
    B + 'behaviour.py:90': RANDOM, B + 'behaviour.py:456': RANDOM,
    B + 'behaviour.py:91': (S, 'base games are played to their natural end, without keeping states', '', ''),
    B + 'behaviour.py:118': (S, 'enumerate the whole game when it is small enough', '', ''),
    B + 'behaviour.py:221': (S, 'GDL comment stripping', '', ''),
    B + 'behaviour.py:255': (S, 'chunk start position', '', ''),
    B + 'behaviour.py:366': (S, 'F1 is the harmonic mean of precision and recall', '', ''),
    B + 'behaviour.py:368': (S, 'F1 of nothing is 0', '', ''),
    B + 'behaviour.py:389': (S, 'two goal values make a defect (order-free: every value is read)', '', ''),
    B + 'behaviour.py:454': (M, 'the 200-ply validity stop is used only by the old sampler stage; current runs '
                                'raise without an own-play stop (#630)', '', ''),
    B + 'equal_count.py:47': (S, ZERO, '', ''),
    B + 'equal_count.py:69': (S, 'at least one group remains', '', ''),
    B + 'equal_count.py:75': (N, 'weights are compared after rounding to 9 digits (a float tolerance)', '',
                              'ARBITRARY-MILD: a hand-set precision; alternative: exact rational weights'),
    B + 'equal_count.py:77': (N, 'as line 75', '', 'ARBITRARY-MILD: as line 75'),
    B + 'equal_count.py:102': (S, 'at least one group remains', '', ''),
    B + 'equal_count.py:104': (S, 'a group in no tied merge stays as it is', '', ''),
    B + 'equal_count.py:105': (S, 'a tied merge joins more than one group', '', ''),
    B + 'equal_count.py:150': (S, 'seed 0, as every measured grouping', '', ''),
    B + 'experiments.py:127': (S, OVR, '', ''), B + 'experiments.py:249': (S, OVR, '', ''),
    B + 'experiments.py:606': (S, OVR, '', ''), B + 'experiments.py:754': (S, OVR, '', ''),
    B + 'experiments.py:755': (S, OVR, '', ''), B + 'experiments.py:756': (S, OVR, '', ''),
    B + 'experiments.py:861': (S, 'command-line defaults; the streams pass every value', '', ''),
    B + 'experiments.py:863': (S, 'command-line defaults; the streams pass every value', '', ''),
    B + 'experiments.py:869': (S, 'command-line defaults; the streams pass every value', '', ''),
    B + 'experiments.py:873': (S, 'command-line defaults; the streams pass every value', '', ''),
    B + 'experiments.py:694': (S, 'serial when one worker', '', ''),
    B + 'experiments.py:696': (S, 'progress counting', '', ''), B + 'experiments.py:700': (S, 'progress lines', '', ''),
    B + 'experiments.py:734': (S, IDX, '', ''),
    B + 'final_verdict.py:156': (S, 'pairs of statements', '', ''),
    B + 'final_verdict.py:167': (S, 'a one-statement group (the verdict counts them)', '', ''),
    B + 'final_verdict.py:303': (S, 'rounded for the report only', '', ''),
    B + 'final_verdict.py:306': (S, 'rounded for the report only', '', ''),
    B + 'final_verdict.py:341': (S, 'how many more one-statement groups (never negative)', '', ''),
    B + 'final_verdict.py:394': (S, 'seed 0, as every measured grouping', '', ''),
    B + 'final_verdict.py:468': (S, 'the four counts W/T/L/none', '', ''),
    B + 'final_verdict.py:482': (S, 'the four counts W/T/L/none', '', ''),
    B + 'metrics.py:83': (S, 'F1 is the harmonic mean', '', ''), B + 'metrics.py:84': (S, 'F1 of nothing is 0', '', ''),
    B + 'metrics.py:98': (S, 'counting', '', ''),
    B + 'metrics.py:99': (V, 'a statement counts as covered when it sits in a group of 2+ (3+ varied: the ranking '
                             'changes; a side measure)', PA + 'v23-measure-variations.md', ''),
    B + 'metrics.py:108': (S, 'a statement shared by more than one reference rule', '', ''),
    B + 'probes.py:90': (S, "strip the '.json' suffix", '', ''),
    B + 'probes.py:114': (S, UNIQ, '', ''), B + 'probes.py:131': (S, UNIQ, '', ''), B + 'probes.py:134': (S, UNIQ, '', ''),
    B + 'removal_touching.py:145': (S, ZERO, '', ''),
    B + 'v21_results.py:59': (S, 'a one-statement group', '', ''), B + 'v21_results.py:60': (S, 'counting', '', ''),
    B + 'v22_display.py:123': (S, 'enumerate the whole game when it is small enough', '', ''),
    B + 'v22_display.py:845': (S, IDX, '', ''), B + 'v22_display.py:847': (S, 'an empty removal is not valid', '', ''),
    B + 'v22_display.py:848': (S, 'an empty removal changes nothing', '', ''),
    B + 'v22_display.py:857': (S, 'rounded timing', '', ''), B + 'v22_display.py:863': (S, OVR, '', ''),
    B + 'v22_results.py:81': (M, 'V2.2 purity report (not a V2.3 measure)', '', ''),
    B + 'v23_snapshot.py:49': (S, 'seed 0, as every measured grouping', '', ''),
    B + 'v23_snapshot.py:60': (S, UNIQ, '', ''),
    B + 'v2_review.py:60': (S, 'the default study seed', '', ''),
    B + 'v2_review.py:63': (S, 'a hash prefix read as a number (the seeded side draw)', '', ''),
    B + 'v2_review.py:93': (S, 'numbering from 1', '', ''), B + 'v2_review.py:101': (S, 'numbering from 1', '', ''),
    B + 'wellformed.py:179': (S, OVR + ' (limit EXHAUSTIVE_LIMIT, the game counts and seeds are passed)', '', ''),
    B + 'wellformed.py:180': (S, OVR + ' (max_plies is passed: None for base games, the stops otherwise)', '', ''),
    B + 'wellformed.py:221': (S, 'seed mixing: game i of seed s uses Random(100003 s + i), disjoint streams', '', ''),
    B + 'wellformed.py:273': (S, 'two goal values', '', ''),
    B + 'rewrites.py:105': (S, OVR, '', ''), B + 'rewrites.py:109': (S, OVR, '', ''), B + 'rewrites.py:1124': (S, OVR, '', ''),
}
CONSTANTS = {
    (B + 'behaviour.py', 'EXHAUSTIVE_LIMIT'): (N, 'games with at most 10,000 states are enumerated whole', '', ''),
    (B + 'behaviour.py', 'BASE_GAMES'): (V, 'base games 200', PA + 'issue-631-fewer-games.md', ''),
    (B + 'behaviour.py', 'VARIANT_GAMES'): (V, 'variant games 50', PA + 'issue-631-fewer-games.md', ''),
    (B + 'behaviour.py', 'VALIDITY_GAMES'): (N, 'validity games 40, checked once', '', ''),
    (B + 'behaviour.py', 'VARIANT_STOP'): (V, 'variants stop at 2 x L', PA + 'issue-627-sampler-streaming.md', ''),
    (B + 'behaviour.py', 'OWN_PLAY_STOP'): (V, 'own play stops at 4 x L', PA + 'issue-630-own-play-stop.md', ''),
    (B + 'pairwise_review.py', 'MAX_REASONS'): (N, 'a reviewer comments on at most 12 differing groups', '', ''),
    (B + 'rewrites.py', 'CASE_SPLIT_MAX'): (N, 'case_split rewrites at most 8 cases (the rewrite set)', '', ''),
    (B + 'rewrites.py', 'UNFOLD_MAX'): (N, 'unfold_cases unfolds at most 8 (the rewrite set)', '', ''),
    (B + 'v21_results.py', 'V20_AGAINST_V1'): (S, 'recorded numbers quoted from results-v2.md', '', ''),
    (B + 'v21_results.py', 'RETRY'): (M, 'V2.1 report', '', ''),
    (B + 'v22_display.py', 'METRICS'): (S, "the 'db' measure's collateral flag (any collateral)", '', ''),
    (B + 'v22_display.py', 'FEWER_COUNTS'): (V, 'the big three: 25 + 1 per rule', PA + 'issue-631-fewer-games.md', ''),
    (B + 'v22_display.py', 'RUN'): (S, 'streaming run size: memory only, results tested equal',
                                    PA + 'issue-627-sampler-streaming.md', ''),
    (B + 'v22_display.py', 'CHUNK'): (S, 'streaming chunk size: memory only, results tested equal',
                                      PA + 'issue-627-sampler-streaming.md', ''),
    (B + 'v22_results.py', 'ROUND5'): (M, 'V2.2 report flags', '', ''),
    (B + 'v22_results.py', 'PURE_ONLY'): (M, 'V2.2 report flags', '', ''),
    (B + 'v22_results.py', 'ROUND6'): (M, 'V2.2 report flags', '', ''),
    (B + 'v22_results.py', 'SECONDARY'): (M, 'V2.2 report flags', '', ''),
    (B + 'v22_results.py', 'PURITY_BAR'): (M, 'V2.2 purity report threshold (not a V2.3 measure)', '', ''),
    (B + 'v22_results.py', 'WEAK_SUPPORT'): (M, 'V2.2 report threshold (not a V2.3 measure)', '', ''),
}
_LOOP = ('structural', 'builds or reads an index; the result does not depend on iteration order')
NODE_LINES = {
    B + 'v22_display.py:820': _LOOP, B + 'v22_display.py:635': _LOOP, B + 'v22_display.py:601': _LOOP,
    B + 'v22_display.py:604': _LOOP, B + 'v22_display.py:611': _LOOP, B + 'behaviour.py:385': _LOOP,
    B + 'behaviour.py:388': _LOOP, B + 'experiments.py:231': _LOOP, B + 'experiments.py:659': _LOOP,
    B + 'metrics.py:92': _LOOP, B + 'ablation_metrics.py:59': _LOOP, B + 'ablation_metrics.py:62': _LOOP,
    B + 'ablation_metrics.py:65': _LOOP, B + 'ablation_metrics.py:69': _LOOP, B + 'ablation_metrics.py:72': _LOOP,
    B + 'equal_count.py:219': _LOOP, B + 'final_verdict.py:265': _LOOP, B + 'final_verdict.py:274': _LOOP,
    B + 'final_verdict.py:152': _LOOP, B + 'removal_touching.py:61': _LOOP, B + 'v23_alias_variants.py:210': _LOOP,
    B + 'v22_display.py:234': ('structural', 'flush a streaming buffer when full (memory only)'),
    B + 'behaviour.py:443': ('structural', 'every role needs a legal move at the start (all-or-nothing check)'),
    B + 'behaviour.py:93': ('structural', 'L = the longest base game'),
    B + 'probes.py:221': ('structural', 'every probe expectation must hold (all-or-nothing)'),
    B + 'wellformed.py:220': ('structural', 'game loop'), B + 'wellformed.py:203': ('structural', 'BFS up to the limit'),
    B + 'wellformed.py:237': ('part of', 'measure:sampler_move_order'),
    B + 'wellformed.py:242': ('structural', 'a role without a legal move ends the game (stuck)'),
    B + 'wellformed.py:278': _LOOP, B + 'catalog.py:407': ('structural', 'finds the frozen copy of a game by stage'),
    B + 'metrics.py:74': ('structural', 'BCubed: the shared count of a pair'),
    B + 'metrics.py:77': ('structural', 'BCubed: the shared count of a pair'),
    B + 'equal_count.py:135': ('structural', 'K1: the coarser count'),
    B + 'equal_count.py:144': ('structural', 'K2: the smallest count'),
    B + 'final_verdict.py:134': ('part of', 'measure:invariance_cell_rule'),
    B + 'final_verdict.py:136': ('part of', 'measure:invariance_cell_rule'),
    B + 'final_verdict.py:184': ('structural', 'keeps the smallest key per change (a value, order-free)'),
    B + 'final_verdict.py:195': ('structural', 'a win counts when ours is smaller'),
    B + 'final_verdict.py:196': ('structural', 'a loss counts when ours is larger'),
    B + 'removal_touching.py:124': ('part of', 'measure:working_first'),
    B + 'removal_touching.py:165': ('structural', 'smaller is better'),
    B + 'removal_touching.py:149': ('structural', 'the best Jaccard overlap'),
}
_DEC = {'cls': N, 'record': ''}
MEASURES = {
    'measure:equal_count_full_tie': dict(
        cls=V, record=PA + 'v23-measure-variations.md', where=B + 'equal_count.py:69-107',
        note='equal count merge_down: at a FULL tie every tied pair is merged at once, unless that leaves fewer than k '
             'groups, when merging stops (#650; before, the first pair in group-list order was merged)'),
    'measure:sampler_move_order': dict(cls=V, record=PA + 'v23-measure-variations.md', note='random play draws from legal moves sorted by name, '
                                       'roles sorted by name', where=B + 'wellformed.py:237-240',
                                       arbitrary='ARBITRARY (names): order-free; measured: 0 verdict changes on '
                                       'connect_four and kriegtictactoe under a hashed order'),
    'measure:resolver_move_order': dict(cls=N, record='', note='games on the resolver path drew from unsorted legal '
                                        'moves', where='src/ggp/game.py:_raw_legal_moves',
                                        arbitrary='ARBITRARY (order), OLD BUG: fixed on claude/resolver-sorted-moves '
                                        '(#651); property_mini superseded'),
    'measure:engine_goal_first_value': dict(cls=M, record='', note='GGPGame.goal returns the first value on several '
                                            'goal values; the measures read every value (wellformed.goal_values) '
                                            'and mark two values a defect', where='src/ggp/game.py:goal',
                                            arbitrary='ARBITRARY (order) for players only; not a measure'),
    'measure:invariance_cell_rule': dict(cls=V, record=PA + 'v23-measure-variations.md', note='a cell is better/worse only if every seed of one side '
                                         'beats every seed of the other', where=B + 'final_verdict.py:131-139'),
    'measure:working_first': dict(cls='varied', record=PA + 'v23-removal-measure-note.md',
                                  note='the removal measure: working removals first, then the closest; useful only '
                                  'below the reference size', where=B + 'removal_touching.py:118-126'),
    'measure:net_pair_versions': dict(cls=V, record=PA + 'v23-measure-variations.md', note='net pairs are read against V0, V1, V2.0 only',
                                      where=B + 'final_verdict.py:52'),
    'measure:exp1_versions': dict(cls=N, record='', disclosed='not varied: no Experiment 1 records for V2.0',
                                  note='Experiment 1 compares V0, V1, V2.1, V2.2, C3F (not V2.0)',
                                  where=B + 'final_verdict.py:60'),
    'measure:review_side_draw': dict(cls=S, record='', note='blind review: the A/B side of a pair is a seeded hash '
                                     'draw', where=B + 'v2_review.py:60-63'),
    'measure:order': dict(cls=S, record='', note='canonical orders (sorted by content or by name) that make records '
                          'reproducible; the property tests show no measured value depends on them',
                          where='lgref/bench (sorted with a key)'),
    'measure:closest_ties': dict(cls=S, record='', note="removal 'db' and Experiment 1 closest keep the smallest "
                                 '(exactness, collateral) value: ties on the group index never change the value',
                                 where=B + 'removal_touching.py:131-135'),
}
