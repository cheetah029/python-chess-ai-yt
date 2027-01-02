"""The order-free amendment's decisions (12l, #653) for V2.3's registry (#648).

AMENDMENT: key -> where (functions, resolved to lines when the registry is built), what it decides,
the alternatives, the class and the evidence. RESOLVED: older entries that described an
order-dependent or name-dependent step which V2.3 no longer takes, and what replaced it.
`evidence` names variants of audit_variants.json, or of new_choices.json (tools/plan/v23audit/new_choices.py).
"""
import ast
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
O, V2, V23, CL, ME = ('lgref/identify/v23_order.py', 'lgref/identify/v2.py', 'lgref/identify/v23.py',
                      'lgref/identify/clauses.py', 'lgref/bench/methods.py')
V, S, N = 'varied', 'structural', 'NOT VARIED'
EXTRA = 'docs/paper-a/runs/sweep_3c/extra/README.md#'
SCREEN = 'docs/paper-a/runs/final_screen/README.md'
NEW = 'docs/paper-a/runs/unexamined/README.md'
ROUNDS = 'docs/paper-a/runs/sweep_3c/label_rounds/README.md'


#: functions that older versions also run: an entry about them must not cover their other decisions
SHARED = {(V2, 'action_families'), (V2, 'subject_parts'), (CL, 'discover_subject_slots'), (V2, 'definitions_whole'),
          (V23, '_read'), (V23, '_union_features'),
          (V2, 'attach'), (V2, 'place_alone'), (V2, 'identify'), (V23, 'attacher'), (V23, '_rule_fluent_flow'),
          (ME, 'lgref_v23_c3f12l'), (V2, 'rule_keys'), (CL, '_collect_body_predicates')}


def where(*places):
    """'path:first-last (function); ...' for (path, function) pairs, read from the code as it is now."""
    out = []
    for path, name in places:
        tree = ast.parse(open(os.path.join(REPO, path), encoding='utf-8').read())
        hit = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == name]
        if len(hit) != 1:                       # a function and a method of one name; or a class
            hit = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == name]
        if len(hit) != 1:
            raise ValueError('%s: %d functions named %s' % (path, len(hit), name))
        out.append('%s:%d-%d (%s)' % (path, hit[0].lineno, hit[0].end_lineno, name))
    return '; '.join(out)


def _d(cls, places, decides, alternatives, record='', evidence=(), limits=''):
    return dict(cls=cls, places=places, decides=decides, alternatives=alternatives, record=record,
                evidence=evidence, limits=limits)


EQUIVALENT = 'docs/paper-a/runs/equivalent/README.md'

AMENDMENT = {
    'choice:o_start_key': _d(
        V, ((O, 'start_order'),),
        "each consensus run starts from the statements sorted by sha256(run seed | the statement's label after "
        "2 rounds): the run's seeded randomness, the same for any writing order",
        ["12k's shuffle of the file order", 'one content order, then a seeded shuffle', 'no shuffle'],
        evidence=('r32h_no_local', 'co_content_order')),
    'choice:o_labels': _d(
        V, ((O, '_content_graph'), (O, '_refine'), (O, '_stable'), (O, 'slot_labels')),
        'a statement is described by refining, until nothing more splits, over statements, names, argument '
        "slots, variables and occurrences, starting from V2.2's structural signature and the graph's edges",
        ['a fixed number of rounds (3, 4, 6, 8, 12: the same groups)', 'no argument slots (combo_qual2)'],
        record=ROUNDS, limits='the rounds were varied at 2c6aa35, on the originals at seed 0'),
    'choice:o_content_ids': _d(
        V, ((O, 'rank_ids'), (O, 'ranked_nodes'), (O, 'map_back')),
        "a statement's id is its rank by label, so every comparison of ids reads content",
        ['name#file index (12k)', 'ranks counting down'], evidence=('pa_slots', 'i1_id_padded')),
    'choice:o_symmetrize': _d(
        V, ((O, 'symmetrize'), (O, 'pair_classes')),
        'co-assignment counts are averaged (the mean) over the pairs of statements that are alike as pairs: one '
        'statement is singled out and the labels are refined again before the other is compared',
        ['no averaging', 'the smallest', 'the largest', 'averaged over single statements that are alike (until '
         '2026-12-25: it mixed pairs that are not alike, and lost light_cycles_3p duplicate, 0.849 to 0.750)'],
        record=SCREEN, limits='the alternatives ran on the final method, 205 inputs at one seed; the earlier '
        'averaging at 5 seeds on all 306 cells'),
    'choice:o_join_mirrors': _d(
        V, ((O, 'join_mirrors'),),
        'consensus groups whose statements have the same content labels are mirror images and become one group',
        ['kept apart', 'joined only at the end, after every other step'],
        record=SCREEN, limits='added on 2026-12-25 because the corrected averaging alone lost two unfold_cases cells'),
    'choice:o_standard_form': _d(
        V, ((O, 'standard_form'), (O, '_settle'), (O, '_atoms_in'), (ME, 'lgref_v23_c3f12l')),
        'the game is first put in one standard form (statements, conditions, names and variables ordered by '
        'content), so no later step can see how it was written; ties are followed until one form is smallest',
        ['no standard form (2c6aa35: 3 of 9 hand-built games depended on the writing order)',
         'the statements in the opposite order (not finished)'],
        record='docs/paper-a/runs/sweep_3c/extra/order_free_checks.md', limits='varied by its absence only'),
    'choice:o_exact_rules': _d(
        S, ((O, 'canonical_body'), (O, '_plain'), (O, '_rename'), (O, '_variables'),
            (V23, '_exact'), (V23, '_replaced')),
        'two rules are the same if one is the other with its conditions reordered and variables renamed (exact)',
        ['none: this is the definition of the same rule']),
    'choice:o_representative': _d(
        V, ((V23, '_representative'), (V23, '_read'), (V23, '_union_features')),
        'a statement that several callers read differently stays as written, with the features of every reading '
        'and, if they name different actions, no single action',
        ['the reading of the caller written first (12k)', 'the smallest reading'],
        evidence=('compose_canon', 'representative_first')),
    'choice:o_closest_heads': _d(
        V, ((O, 'closest_heads'), (V2, 'attach')),
        "a statement tied between groups in C11' goes to those whose rules conclude the most similar thing",
        ['stay alone', 'join every tied group', 'the smallest hash (12k)', 'join the writers of its fluent'],
        evidence=('r32a', 'cg_r32_t0.95', 'combo_ab_c11fluent')),
    'choice:o_closest_heads_mean': _d(
        V, ((O, 'closest_heads'),),
        "a group's similarity is the mean over its statements, as exact fractions",
        ['the most similar statement', 'the least similar statement', 'the sum'],
        evidence=('heads_max', 'heads_min', 'heads_sum')),
    'choice:o_agreement': _d(
        V, ((O, '_agreement'),),
        'two conclusions agree by the share of places with the same name, or a variable in both; every place '
        'counts the same',
        ['variables do not agree', 'only the name concluded about counts', 'place by place also for two different names (until '
         '2026-12-28: the order of a helper\'s arguments counted in 2 of 71 random games)'],
        evidence=('heads_no_variables', 'heads_name_only')),
    'choice:o_still_tied_joins_all': _d(
        V, ((V2, 'attach'),),
        'a statement still tied after that joins every tied group',
        ['stay alone', 'the smallest hash (12k)'], evidence=('c11p_tie_both', 'r32a')),
    'choice:o_plumbing_weight': _d(
        V, ((V23, 'attacher'),),
        'a set-aside statement tied on count goes to the group with the strongest total link; on an exact tie it '
        'stays apart',
        ['the first in the file (12k)', 'the larger group', 'the smallest hash', 'join both'],
        evidence=('att_weight_alone', 'att_weight_both', 'att_larger', 'att_hash', 'r32h_no_att')),
    'choice:o_generic_strongest': _d(
        V, ((V2, '_strongest_generic'), (V2, 'place_alone')),
        'of several groups holding an action, the one with the strongest total link; on a tie none',
        ['the first in list order (12k)', 'only when it is unique'], evidence=('gg_unique', 'r32h_no_ggab')),
    'choice:o_place_alone_off': _d(
        V, ((V2, 'place_alone'), (V2, 'attach')),
        "V2.2's majority placement acts only on statements the strict tie left alone, as it was declared (old bug "
        '#76). Since tied statements now join their groups, none is left alone, so the step never moves anything',
        ['every one-statement group (12k)', 'the step switched off'],
        evidence=('r32h_no_bug76', 'bug76_alone_only', 'opt_majority_None')),
    'choice:o_alias_ambiguous': _d(
        V, ((CL, '_aliases_unambiguous'),),
        'a relation that fits several base relations gets none; one that fits a single base in several ways keeps '
        'it, and later relations are tried with each fit; each pass is judged by the passes before it',
        ['the first base in the file (12k)', 'no aliases at all',
         'none also for a single base with several fits (until 2026-12-25)'], evidence=('alias_none',),
        limits='no dev original has any alias; the last alternative differs on 2 of 324 inputs, with equal scores, and '
        'was corrected because one of the eight new games lost by it'),
    'choice:o_bridge_most_rules': _d(
        V, ((V23, '_rule_fluent_flow'),),
        'a rule that passes into several relations goes to the one with the most rules; on a tie it stays grouped',
        ['the alphabetically first (12k)', 'always stays grouped'],
        evidence=('bridge_most_rules', 'bridge_keep', 'bridge_most_rules_keep')),
    'choice:o_categories': _d(
        V, ((O, 'category_names'),),
        'relation, function and object names are kept apart, as GDL does', ['names read as spelled (12k)'],
        evidence=('r32h_no_cat', 'r32h_no_names')),
    'choice:o_fluent_names': _d(
        V, ((CL, '_order_free'), (CL, '_collect_body_predicates')),
        'a fluent and a relation of the same name are not merged (old bug #11, and the writers of a fluent have '
        'their own namespace)', ['merged by name (12k)'], evidence=('r32h_no_bug11ns', 'bug11_no_fluent_names')),
    'choice:o_definition_tie': _d(
        V, ((V2, 'definitions_whole'),),
        'a definition tied between groups on count, total link and size becomes its own group',
        ['the smallest hash (12k; up to 4a7499b)'], evidence=('definitions_tie_hash',),
        limits='the tie is not reached on the originals; see the property test\'s count'),
    'choice:o_subject_floor': _d(
        V, ((CL, 'discover_subject_slots'),),
        'an action argument names its subject only if the legal rules give it at least 4 different constants',
        ['2 (up to 5e2a425)', '3', '5'], record='docs/paper-a/runs/sweep_3c/extra/slot_floor/README.md',
        limits='adopted at 5 seeds on the final method; two originals change'),
    'choice:o_parts_floor': _d(
        V, ((V2, 'subject_parts'),),
        'a helper whose every rule names one subject is split by subject only if it names at least 3 different ones',
        ['2 (up to b1c8e1a)', '4 (the same groups on every input)'],
        record='docs/paper-a/runs/sweep_3c/extra/parts_floor/README.md',
        limits='adopted on one input, +0.0017 at 5 seeds; no original reaches it, so no removal evidence'),
    'choice:o_definitions_by_count': _d(
        V, ((V2, 'definitions_whole'),),
        'a helper split between groups goes to the group holding most of it, whatever actions its users name',
        ["first the group whose users name the most different actions (V2.2's round 6, up to b1c8e1a)"],
        record='docs/paper-a/runs/sweep_3c/extra/definitions_count/README.md',
        limits='adopted on two rewrites of homestead at 5 seeds; no original changes, so no removal evidence'),
    'choice:o_family_one_action': _d(
        V, ((V2, 'action_families'), (V2, '_condition_reads_the_move'), (V2, '_any_action')),
        'statements of one action are no family if a condition other than does uses a variable of the move: with the '
        'action blanked, that condition no longer says which argument it is about',
        ['every class is a family (8cf9d2d; splits jump_capture on Royal Chess)', 'a family needs two actions',
         'one action only without any other condition'],
        record='docs/paper-a/runs/sweep_3c/extra/families/README.md',
        limits='adopted on one input at 5 seeds, chosen after the scores of the second version; no original changes'),
    'choice:o_own_move_first': _d(
        V, ((V2, 'identify'),),
        "a statement about one move stays with that move; a family of rules that read alike forms only among "
        'statements about no single move',
        ["the family comes first (V2.2's amendment 6, 12k, and 12l until 2026-12-25)", 'no families at all'],
        record='docs/paper-a/runs/final_screen/own_move_first/RULE.md',
        limits='found by a screen of 186 alternatives; adopted by a rule written before the new-games scores and the '
        'blind review. Royal Chess was looked at. For rules most moves share see o_shared_rules'),
    'choice:o_shared_rules': _d(
        V, ((O, 'shared_rules'), (O, 'fluent'), (O, '_all_moves'), (O, '_made')),
        'the exception to the rule above: a family of `next` rules for one fluent keeps its statements when at least '
        'FAMILY_MOVES (3) moves and more than half of all moves share it and it holds all those moves do to that fluent',
        ['2 or 4 moves', 'a third of the moves, all of them, or no share', 'any family most moves share', 'all forms of a fluent together, '
         'the move hidden wherever it stands (five forms, refused after five reviews: opposite effects in one group)',
         'also families of helpers', 'all families of a fluent judged together'],
        record=SCREEN, limits='no development game has such a family: it rests on Royal Chess'),
    'choice:o_with_one_more': _d(
        V, ((O, 'with_one_more'),),
        'a `next` rule for one more move, alike but for one more condition, belongs to the shared rule',
        ['it stays with its move (until 2026-12-28)', 'two more conditions'], record=NEW, limits='rests on Royal Chess'),
    'choice:o_join_frames': _d(
        V, ((O, 'join_frames'),),
        "a shared rule's group takes in the group of that fluent's other `next` rules, if it is about no move",
        ['leave them apart'], record=SCREEN, limits='rests on Royal Chess'),
    'choice:o_named_by_move': _d(
        V, ((O, 'named_by_move'),),
        "a statement's subject is the one its own move names; a rule that reads a move naming none has none",
        ['any one subject the statement mentions (V2.2 to 12k)', 'the move first, then any mention'], record=SCREEN, limits='rests on Royal Chess'),
    'choice:o_whole_table': _d(
        V, ((O, 'whole_table'),),
        "a helper with one statement per subject stays whole if it has users and none of them, also through helpers, "
        "is about the subjects' own move",
        ['always split', 'never split', 'whatever its users', 'only its direct users', 'also with no users'],
        record=SCREEN, limits='the third version; each was written after a rewording got worse'),
    'choice:o_carriers': _d(
        V, ((O, 'carriers'),),
        'a permission is linked to what carries its move out: the statements that set the state and the helpers they use',
        ['every statement that reads the move (V1 to 12k)', '`next` rules only', 'helpers used positively only',
         'all but `sees`'], record=SCREEN, limits='one removal rule on race_dice'),
    'choice:o_place_waiting': _d(
        V, ((O, 'place_waiting'),),
        'the permission of a move nothing reads leaves a group about another move for the one group that changes what '
        'it reads',
        ['leave it', 'never let a left-over permission join another move', 'only finished groups',
         'only moves with an effect'], record=SCREEN, limits='two of the new games shaped it'),
    'choice:o_place_endings': _d(
        V, ((O, 'place_endings'),),
        'a lone ending statement joins the one group of ending statements if one of them reads a fluent it reads',
        ['the group that changes what it reads (12k)', 'the group of endings always', 'if they use the same relation',
         'a preference when it is first placed'], record=SCREEN, limits='two rewordings of nim decide it'),
    'choice:o_place_state_helpers': _d(
        V, ((O, 'place_state_helpers'), (O, '_head')),
        'helpers without arguments that read one fluent only, and are its only readers outside the group about '
        'no move that keeps it, '
        'join that group',
        ['leave them with their users', 'into any group', 'a single reader only', 'helpers that read other fluents too',
         'helpers with arguments too (245fb3d)'],
        record=SCREEN, limits='two of the new games shaped it'),
    'choice:o_one_cause': _d(
        V, ((O, 'place_stays'), (O, '_denied_helpers'), (O, '_reads_move_plainly'), (O, '_has_move'), (O, '_body')),
        "a rule by which a fluent stays unless a move or something else happens leaves that move's group for the one "
        'group about no move that sets the same fluent',
        ['it stays with the move', 'it has no move of its own from the start (f415368)', 'only a group that uses what it denies'],
        record=SCREEN, limits='one development game and one new game have such a rule'),
    'choice:o_denied_subject': _d(
        V, ((O, 'named_by_move'),),
        'a move under `not` names the subject only if the statement also mentions it elsewhere',
        ['never', 'always (four homestead removal rules lost)'], record=SCREEN, limits='homestead decides it'),
    'choice:o_any_fluent': _d(
        S, ((O, 'any_fluent'),),
        'a statement that sets or reads any fluent whatever counts for every fluent, unless it only passes something on',
        ['none: that is what such a statement means']),
    'choice:o_join_endings': _d(
        V, ((O, 'join_endings'),),
        'when the game ends and who wins are one group if they use the same helper; a yes-or-no fact only endings use counts as '
        'part of the ending in a group with two or more endings',
        ['two groups (nine of nine blind verdicts)', 'one group takes in the others', 'such facts never count', 'they always count',
         'a definition that stood with more endings than it has rules is joined too (until 2026-12-27; kriegtictactoe inline -.10)',
         'a helper that only facts of the endings use does not show what the endings rest on (until 884a305; dobutsu_shogi '
         'inline -.035, drop_shogi_mini inline -.014)'],
        record=SCREEN, limits='a user decision against the blind reviewers'),
    'choice:o_bare_names': _d(
        S, ((O, 'category_names'), (O, '_conditions')),
        'a condition without arguments is read alike as `p` and `(p)`, and explicit or nested `and` and `or` are taken apart',
        ['none: GDL gives both the same meaning']),
    'choice:o_with_their_users': _d(
        V, ((O, 'with_their_users'), (O, '_to_their_users'), (O, '_following'), (O, 'made'), (O, '_after'), (O, 'moved')),
        'a connected set of helper definitions that the rest of its group neither uses nor serves goes to the '
        'one group that holds all its users, until nothing changes; tables and idle helpers are no company; where two moves clash '
        'the larger set goes and equal ones stay; helpers follow users that move in the same round, but not in a circle',
        ['leave them (until b4eb317)', 'a whole group never moves (until 2026-12-27: othello4 .749 for .865)', 'a whole group moves to '
         'any single user (homestead case_split -.005)', 'one helper at a time', 'only helpers with one definition and one user (five forms)',
         'tables count as company', 'one round only', 'most of its users', 'both stay when moves clash', 'a move held back still blocks its rival',
         'whole definitions too', 'no group over 30, or over 40, statements'],
        record=SCREEN, limits='race_dice gets a group of 43; othello4 loses one removal rule'),
    'choice:o_without_copies': _d(
        V, ((O, 'without_copies'), (O, 'copies'), (O, '_normal_text'), (O, 'with_twins')),
        'helpers and tables whose definitions say the same, and statements written twice, are read as one before grouping, and copies are put '
        'beside their originals; '
        'conditions that one rule alone states through a name stay that rule\'s own',
        ['copies are helpers of their own (until 3d447f5)', 'rules only, no tables', 'all copies, one rule\'s own conditions too',
         'only copies that do not call the original'],
        record=SCREEN, limits='two tables that happen to hold the same are read as one; no development original has any'),
    'choice:o_only_a_name': _d(
        V, (('lgref/identify/clauses.py', '_only_a_name'),),
        'a helper that only names one condition is no base and no variant of another helper',
        ['it can be a base (until 3d447f5)', 'read through such names before grouping (3 better, 7 worse)'],
        record=SCREEN, limits='changes one of 187 rewordings at seed 0 (othello4, shared conditions) and no original'),
    'choice:o_divide': _d(
        V, ((O, 'divide'), (O, 'whole_definitions'), (O, 'gather'), (O, 'users_in')),
        'a finished group of LARGE (30) or more statements about no move is divided by the same consensus run on it '
        'alone; left-over statements are attached as in the whole game, definitions stay whole, a piece only one other '
        'piece uses joins it unless it is mostly facts or the joined piece would have JOINED (25) statements, and a lone piece goes '
        'to the group that uses it',
        ['no division', '20, 25 or 40 statements', 'without joining used pieces', 'joining tables too',
         'only pieces of at most 10', 'a table tied between groups as its own group',
         'join whatever the size (until 1ac7fa0)', 'drop every join that reaches LARGE',
         'join below 20, 22, 27, 28 or 30 (30 until 2026-12-28)'],
        record=SCREEN, limits='30 was chosen on these games; a third and two thirds for "mostly" change nothing'),
    'choice:o_passed_on_half': _d(
        V, ((V23, 'attacher'),),
        'a statement that only passes on a helper joins the group with more than half of that helper\'s rules, else none',
        ['the group with most of them (V2.2 to 12k)', 'more than a third, or two thirds'], record=SCREEN,
        limits='rests on Royal Chess'),
    'choice:o_alike_values': _d(
        V, ((O, 'alike_values'),),
        'values of an action are no subjects if every rule that names the action with one of them is, blanked, also a rule '
        'about another one; tables do not count',
        ['every value is a subject (until 4706df0)', 'only if the rules of all values are the same',
         'all rules that name the value, not only those that name the action'],
        record=NEW, limits='changes no development original; found on light_cycles_3p `case_split`'),
    'choice:o_players_setup': _d(
        V, ((O, 'players_with_setup'), (O, '_one_rule')),
        'the list of the players goes with the starting position, all or none, unless a single rule would be left; a lone definition, permission or "nothing to do" outside one\'s stage first goes to the one group it belongs to',
        ['they stay with the rule that names them (until 4706df0)', 'before lone statements are placed (light_cycles_3p '
         'loses two deletion rules)', 'not if they are a group of their own', 'a lone rule keeps them (review 43: 36 of 200 random games, now 3)', 'also a wait that asks where a player stands (light_cycles_3p: against its sheet)'],
        record=NEW, limits='some authors of answer sheets make "the two players" a rule of its own'),
    'choice:o_strangers_home': _d(
        V, ((O, 'strangers_home'), (O, 'range_tables'), (O, '_single_tables'), (O, 'conditioned'), (O, '_names_range'),
            (O, '_gives'), (O, '_uses'), (O, '_mere_names'), (O, '_calls'), (O, '_defines')),
        'a helper its group neither uses nor serves goes to the group with more than half of its users, or to a table of '
        'its own; mere names are seen through. A table goes by definitions: each that uses it has one vote',
        ['it stays (until 4706df0)', 'names count as users (shared conditions worse)', 'names with constants seen through '
         'too (no gain)', 'no move to a table (Royal Chess mixed)', 'each statement has a vote for a table (until '
         '2026-12-27: connect_four unfold_cases -.042, race_dice guarded_successor -.004)', 'all next rules, and all '
         'moves, as one definition (the same scores)', 'definitions for helpers too (Royal Chess changes, race_dice -.006)',
         'any helper used at home holds what it uses (until 884a305: homestead autumn bonus with the round counter)',
         'nothing holds a helper (line games -.09)', 'tables of one group stay together (until 2026-12-27: othello4 inline .978 for 1)',
         'tables leave only if more than one rule stays (peg_solitaire unfold_cases .922 for .974)', 'a table nothing in its group uses '
         'stays, and a helper follows a table that only a part of it uses (until 2026-12-28; two mixed groups on Royal Chess)', 'conditions that only name '
         'a range read nowhere (8 of 24 rewordings worse)', 'role(P) read nowhere (dropthree -.10)'],
        record=NEW, limits='found on Royal Chess; the answer sheets of the shogis and the krieg games support its moves'),
    'choice:o_lone_records': _d(
        V, ((O, 'lone_records'),),
        'a `next` rule alone in its group goes to the one group that reads its fluent',
        ['it stays alone (until 2026-12-28)', 'it joins only a group of two or more (the record and the ban on repeats both stay alone)'],
        record=NEW, limits='acts on no development input (0 of 1,620); found on a hand-made game'),
    'choice:o_messages': _d(
        V, ((O, 'messages'),),
        'what the players are told, said by two rules or more, is one group; a message stays if its going would leave one '
        'statement alone',
        ['each message with what it announces (until 2026-12-27: agreement -.004 to -.018 on four games)', 'from one message on '
         '(montyhall .617 to .582 and a group of one statement)', 'from three on (no development game has three: as before)'],
        record=NEW, limits='three AI readers were divided, two to one; the four games ask one question'),
    'choice:o_permissions': _d(
        V, ((O, 'permissions'), (O, 'with_handed')),
        'moves that a relation lists, before one `legal` rule forbids some, are read as `legal` rules; that rule goes with '
        'what forbids them',
        ['read as any helper (until 2026-12-27: Royal Chess has all moves in one group)', 'the last of several lists only (until '
         '2026-12-28: the order of statements counted)', 'every use of the list dropped (questions asked of it lost)', 'only with the player '
         'as first argument'],
        record=NEW, limits='only Royal Chess is written so'),
    'choice:o_serve': _d(
        V, ((O, 'serve'),),
        'a near-copy goes to the one group its chain of users ends in; a helper only denied by one other relation, with no '
        'more rules than deny it, joins its users',
        ['they stay (until 4706df0)', 'any helper of one user (4 rewordings worse)', 'any helper of two rules or more '
         '(drop_shogi_mini worse)'],
        record=NEW, limits='near-copies occur only in Royal Chess'),
    'choice:o_within_their_user': _d(
        V, ((O, 'within_their_user'), (O, '_names_of'), (O, '_arity'), (O, '_linked'),
            (ME, 'lgref_v23_c3f12l')),
        'plain conditions pulled out under a name are read inside their rule if they are PULLED_OUT (0.06) of the rules or '
        'more, counted before equal ones are merged, or one of them ended up away from its rule; where there are that '
        'many, equal ones are no copies and linked conditions on tables are read inside too',
        ['never (until 4706df0)', 'always (Royal Chess worse)', 'only the ones that drifted', 'a stronger link, x2 to x12',
         'PULLED_OUT .04, .08, .10, .12, .15, none', 'counted after merging (until ef0d91d)'],
        record=NEW, limits='0.06 is the best value on the development games; the window, about .053 to .063, is narrow'),
    'choice:o_argument_orders': _d(
        V, ((O, 'ArgumentOrders'), (O, '_render'), (CL, '_fit'), (CL, '_written'), (CL, '_look'), (CL, '_calls_in'),
            (CL, '_calls_left')),
        'copies and near-copies are found whatever order each lists its arguments in; arguments, blocks of them and '
        'turns that leave the rules as they are have no order in the calls; helpers that call each other are ordered '
        'together, an original and one copy of each kind at most; at most TRIALS (1,000) trials for each helper and '
        'TURNS (200) turns',
        ['the same order only (until 302c501)', 'helper by helper (othello4 `duplicate` -.024)', 'every order tried '
         '(factorial time)', 'one kind of a circle at a time (copies missed in half of the orders)'],
        record=NEW, limits='no development original changes; copies among three or more like helpers that call each '
        'other, or written differently, can be missed'),
    'choice:o_fold_cases': _d(
        V, ((O, 'fold_cases'), (O, '_masked'), (O, '_constants'), (O, '_put'), (O, '_cases'), (O, '_in_own_order'),
            (ME, 'lgref_v23_c3f12l')),
        'rules that differ only in constants which are the rows of a table (three rows or more) are read as one rule with '
        'the table as a condition, if they are WRITTEN_OUT (0.03) of the rules with a condition or more',
        ['never (until 246e6c2)', 'always (Royal Chess regrouped)', 'tables of two rows too (breakthrough5 worse)',
         'only relations that have rules', 'without the table as a condition', 'WRITTEN_OUT from .011 to .057 (the same)'],
        record=NEW, limits='changes no original; found by computing the best possible score of every rewording'),
    'choice:o_read_names': _d(
        V, ((O, 'read_names'), (O, 'with_most_users'), (O, 'equal_rules'), (ME, 'lgref_v23_c3f12l')),
        'helpers that only name one condition, used by two rules or more, are read as that condition, if they are NAMED '
        '(0.2) of the rules with a condition or more; names of a state condition that only endings use stay',
        ['never (until c483c67)', 'all such names (corridor and race_dice worse)', 'the exception for every name '
         '(breakthrough worse)', 'NAMED from .161 to .231 (the same)'],
        record=NEW, limits='changes no original; found by computing the best possible score of every rewording'),
    'choice:o_fold_helpers': _d(
        V, ((O, 'fold_helpers'), (O, '_ways'), (O, '_matched'), (O, '_written_out'), (ME, 'lgref_v23_c3f12l')),
        'sets of rules that are exactly one rule with a helper written out, while the helper is still defined, are read as '
        'that rule, from WRITTEN_SETS (2) sets and WRITTEN_OUT (0.03) of the rules with a condition on',
        ['never (until 884a305)', 'from one set on (tricks_mini regrouped, agreement with the sheet .568 to .560)',
         'from three sets on (tricks_mini `unfold_cases` stays as written)', 'no least share (Royal Chess: 7 groups change)',
         'a share from .011 to .100 (the same)', 'helpers that are gone, too (no cutoff parts originals from rewordings)'],
        record=NEW, limits='changes no original; connect_four `unfold_cases` -.042 (a table needed by two groups equally)'),
    'choice:o_unused_copies': _d(
        V, ((O, 'unused_copies'), (O, 'with_most_users'), (ME, 'lgref_v23_c3f12l')),
        'what nothing in the game uses and what only repeats other statements (a second copy of the changes, another name) '
        'takes no part in the grouping and is put with the group that has most of what it repeats',
        ['never (until 884a305)', 'copies of the changes only', 'without comparing the copied conditions exactly '
         '(statements that repeat nothing were taken)'],
        record=NEW, limits='changes no original'),
    'choice:o_agreeing': _d(
        V, ((O, 'agreeing'),),
        'from single statements on, the two groups whose pairs are together in the largest mean share of the runs join, all '
        'equally good joins at once, while the share is AGREE or more',
        ['chains of pairs, each together in .95 of the runs (until 2026-12-29)', 'other shares, .4 to .95', '128 runs',
         'one smooth resolution for all runs instead of one each'],
        record=EQUIVALENT, limits='on the development games .7 is a little better than .85; .85 keeps three groups of Royal '
        'Chess that three of three blind readers preferred'),
    'choice:o_equivalent_readings': _d(
        V, ((O, 'fold_values'), (O, 'named_denials'), (O, 'without_sure_ranges'), (O, 'players_facts'), (O, '_facts_of_each'), (O, 'understood')),
        'rules that provably say the same in another way are read as one: a rule for one value and for all others, a helper that '
        'only names a denial, a condition that repeats what a variable can be, a fact for each player',
        ['as they are written (until 2026-12-29)', 'without the limit FEW (Royal Chess: 8 rules changed 15 of 72 groups)',
         'also a fact for each player\'s stage, linked by who hands on (review 46: .779 to .827 in one wording of a poker game, its turn still torn; refused)'],
        record=EQUIVALENT, limits='no original of the 18 games is grouped differently by them; two reviews played or fuzzed them'),
    'choice:o_player_cases': _d(
        V, ((O, 'player_cases'), (O, 'lone_cases'), (O, 'exchanged'), (O, 'few')),
        'a rule that says only which player it is about is read as its two cases, and "nothing to do" and "the turn passes" are '
        'one group however they are written',
        ['the two cases read as one rule (nim `inline` 1.0 to .752)', 'also rules with other variables, or that call a helper '
         '(more losses in dobutsu and othello4)', 'apart in every wording (one of three blind readers)'],
        record=EQUIVALENT, limits='two readers for, one clearly against'),
    'choice:o_turn_records': _d(
        V, ((O, 'turn_records'),),
        'the rules of a fact that never stays, made by most of the moves with the same constants, are one rule of the game',
        ['they stay with each move (until 2026-12-29)', 'five earlier forms by likeness (refused in reviews)', 'without the same '
         'constants, or without looking whether the moves start from the fact (faults found by reviews 22 and 23)'],
        record=EQUIVALENT, limits='no development game has such a fact; it rests on Royal Chess and three of three readers'),
    'choice:o_one_state': _d(
        V, ((O, 'one_state'), (O, '_left_behind'), (O, '_states_read'), (O, '_facts_behind')),
        'what decides a fact that only holds until the next turn, and that every rule reads only under `not`, is one rule with its tests',
        ['the rules stay with their moves (until 2026-12-29)', 'only the tests together', 'also for facts that can stay or are used (pulls paying '
         'out of buying, a drawn card out of drawing)', 'only where nothing in the group of the helper uses it (depends on where the helper happened to land)'],
        record=EQUIVALENT, limits='no development original has such a fact; it rests on Royal Chess and three of three readers; below one half the '
        'step does nothing there'),
    'choice:o_place_kept': _d(
        V, ((O, 'place_kept'), (O, 'handed_on')),
        'a rule by which a fact simply stays, or stays unless something happens, goes with the one group that makes it true',
        ['where the consensus has it (homestead: borrowing, repaying and hiring torn apart)', 'not if its group reads the fact'],
        record=EQUIVALENT, limits='seen in homestead and tricks_mini; how homestead keeps its goods still stands with how fruit ripens'),
    'choice:o_place_effects': _d(
        V, ((O, 'place_effects'),),
        'an effect that no move makes goes to the group that defines what it rests on, if nothing else outside uses that',
        ['where the consensus has it', 'each effect of one cause by itself (value_facts -.015 in three games)',
         'also an effect that only its own group reads (light_cycles_3p `inline` -.035)'],
        record=EQUIVALENT, limits='changes four originals: homestead, dobutsu_shogi, drop_shogi_mini, peg_solitaire'),
    'choice:o_fitting': _d(
        V, ((O, 'fitting'),),
        'helpers sent to their users make no group of LARGE statements or more; those that bring most are left out',
        ['no limit (Royal Chess, turn rules as cases: a group of 52)'], record=EQUIVALENT,
        limits='no development original reaches it'),
    'choice:o_turn_rules': _d(
        V, ((O, 'turn_rules'), (O, 'join_turns'), (O, '_moves_asked'), (O, '_reads_legal'), (O, '_who'), (O, '_moves_apart'), (O, 'join_sets'), (O, 'followed'),
            (O, '_sides'), (O, '_of_the_player'), (O, '_turns_alone'), (O, '_Said'), (O, 'idle_chance'), (O, 'lone_keeps'), (O, '_may_meet'), (O, '_home_of_what_lasts')),
        'that the turn passes and that the others have nothing to do meanwhile is one rule, recognised by what its rules say, for any number of players; '
        'what had been drawn to it goes to the one group with a definition it cannot do without, or that changes a fact it reads, or stands alone',
        ['only written for each of two players (until 2026-12-29)', 'by where the rules stand (review 25: joined fire with selling)',
         'also moves that some rule asks for (review 26: digging torn from the gold)', 'the table of the players goes to the turn change (refused: '
         'its place would depend on the wording)', '"nothing to do" stays if a single rule, or a single statement, would be left (reviews 27, 28: torn from the turn)',
         'a rule left alone follows any definition it asks (review 29: a name decided)', 'only a fact that names one player and nothing else (review 43: sides, a second value)', 'a side for every player, also chance (review 44: torn in 78 of 83 random games with teams and chance)', 'the turn stays torn if any move would be left alone (review 45: torn in 51 of 76 random games whose turn goes round once)', 'a fact that names who waits, where the turn just passes (review 45: the same text, but for the names, as digging while the other has the turn, review 26)', 'a turn that the move decides only if a player has it at the start (review 46: torn in 63 of 94 random games with a stage or a toss before the turns)',
         'two facts that only stay always part (review 46: changes corridor, where both stay while the same player waits)', 'when the turn ends, told by several rules, goes to the turn if more than half of the rules that ask it are there (review 48: one game of dice; race_dice `value_facts` -.024, as the share depends on how the rules are written out)', 'the turn rules left out of the sorting (nim: agreement with its sheet .590 -> .528)',
         'a second sorting without the turn for what is left (.698 against .742 on random games with known rules)'],
        record=EQUIVALENT, limits='of the development originals only othello4 is grouped differently; a turn told through longer chains of names, by a counter or stage that names no player, or by two facts together is not always seen'),
    'choice:o_turn_by_table': _d(
        V, ((O, 'opponents'), (O, 'one_has_the_turn'), (O, 'turn_by_table')),
        'with two players of whom provably exactly one has the turn, "not P\'s turn" is read as "the other player\'s turn"',
        ['read as written (Royal Chess: 7 to 10 of 70 groups change)', 'variables a turn change may have, 1, 2, 3, 4, 6: from 2 on the same everywhere'],
        record=EQUIVALENT, limits='takes for granted that a condition on what was moved is fulfilled'),
    'choice:o_one_for_both': _d(
        V, ((O, 'one_for_both'), (O, 'written_out')),
        'where rules about the players are few, one written for each player is read as the one rule with the game\'s table',
        ['read as written (Royal Chess: 17 of 70 groups change)', 'its share 0, .01, .02, .025, .03: the same; .05 changes othello4 `value_facts`, .1 three originals'],
        record=EQUIVALENT, limits='found on Royal Chess'),
    'choice:o_words_for_true': _d(
        V, ((O, 'special_cases'), (O, 'facts_by_name')),
        '`holds(F) :- true(F)` is another word for `true`, also beside a rule that repeats one case of it; what it is asked of is a fact',
        ['read as written (45 random games in `keyword_reads`: .78 against .96)'], record=EQUIVALENT, limits='no development game or its rewordings change'),
    'choice:o_shared_helpers': _d(
        S, ((O, 'shared_helpers'),), 'a statement shown in two groups is deleted with neither', ['it is needed in the other group: deleting it changes the rules there'], record=EQUIVALENT),
    'choice:o_whole_endings': _d(
        V, ((O, 'whole_endings'),),
        'two groups of nothing but endings are one if they share a helper only endings use, or if they are the only two',
        ['only by a common helper, in groups that are mostly endings (`join_endings`)', 'the last two only if one has a single ending (until review 34: two games kept when-it-ends and who-wins apart)', 'before `join_endings`, with definitions of several rules (joined '
         'how a line is made with the endings)'],
        record=EQUIVALENT, limits='changes one original, race_dice, towards its sheet; the user decided that endings are joined'),
    'choice:o_one_per_memory': _d(
        V, ((O, 'one_per_memory'), (O, 'records_home'), (O, '_until')),
        'what the game remembers is one rule for each fact: a group that only keeps several facts is one group for each, and a rule that sets a '
        'fact in one move goes to the group that holds more than half of that fact',
        ['one group for all that is remembered about a piece (until 2026-12-30)', 'only in one statement, not through a helper (review 35)',
         'the home holds a third, or two thirds, of the fact'],
        record=EQUIVALENT, limits='no development original has such a group; it rests on Royal Chess and three of three readers'),
    'choice:o_carried': _d(
        V, ((O, 'carried'), (O, 'with_carriers')),
        'an effect and the one helper that says when it happens count as one rule in every placing step of 2026-12-30',
        ['count statements (`next_helper` .006 to .050 lower in four games)'], record=EQUIVALENT, limits='found only by a full round'),
    'choice:o_bans_apart': _d(
        V, ((O, 'bans_apart'),),
        'what is noted only in some case, and only to forbid it later, is a rule of its own',
        ['it stays with the move (until 2026-12-30)', 'also if every such move notes it (took "the stone is gone" out of taking a stone, review 35)'],
        record=EQUIVALENT, limits='the sheets of the two Kriegspiel games point to it'),
    'choice:o_definition_home': _d(
        V, ((O, 'definition_home'),),
        'a definition split over groups comes together where everything that uses it is',
        ['it stays split', 'to the group with most of it (light_cycles_3p `unfold_cases` -.045, `inline` -.015)'],
        record=EQUIVALENT, limits='changes one original, tricks_mini'),
    'choice:o_shared_by_two': _d(
        V, ((O, 'shared_by_two'),),
        'a helper that nothing in its group uses and two other groups use equally often is a group of its own with two statements or more; a single '
        'one goes to the smaller, unless a user also asks its neighbour and the smaller group has a rule of its own',
        ['it stays where it stands (two groups of Royal Chess mixed for three of three readers)', 'without the exception (shrineraid .648 to .643)',
         'a group of its own from one, three or four statements'],
        record=EQUIVALENT, limits='changes no development original; it rests on Royal Chess'),
    'choice:o_endings_again': _d(
        V, ((O, 'endings_again'),),
        'endings left in two groups come together at the end, where the definition both rest on is',
        ['only before the helpers have found their places (drop_shogi_mini `inline` -.018)', 'facts noted for the endings go along (two rules lost at the removal)', 'a definition beside the last rule counted as a second one (light_cycles_3p `named_not` -.052)'],
        record=EQUIVALENT, limits='the user decided that endings are joined'),
    'choice:o_endings_meet': _d(
        V, ((O, 'endings_meet'), (O, 'lone_reason'), (O, 'rests_apart'), (O, 'reasons_join'), (O, '_asks_a_move'), (O, 'endings_leave')),
        'endings that stand with what they ask ("the pile is empty" with taking) go to the endings; not the ending a clock brings, nor if a single rule would be left; a name for others is no rule',
        ['leave them (apart in 147 of 500 random games; 0 with it)', 'also from a clock (payoff of montyhall and scoring of peg_solitaire lost at the removal)',
         'a clock seen only as it is written (montyhall -.05 in four wordings)', 'the whole group of a clock left (28 of 90 random games with a clock)',
         'endings that all stood with a clock parted too (review 43: 169 of 700 random games in two groups instead of one)',
         'a name for others counted as a rule (light_cycles_3p `named_not` -.052)', 'endings stay with a move they stood with once the turn has left (review 50: a goose game, 5 of 9 wordings)', 'a reason goes to the endings only if it stands alone (review 47: 4 of 60 ordinary games)', 'also a reason that asks a definition which stays (review 47: dobutsu_shogi and drop_shogi_mini change: a repeated position is told by the rule that says what a position is)'],
        record=EQUIVALENT, limits='the user decided that endings are joined; changes no development original'),
    'choice:o_keeps_home': _d(
        V, ((O, 'keeps_home'), (O, 'nobody_alone')),
        'what stays stands with the rules that change it, not with the ending that reads it, and a phase that lasts goes to what it waits for; two rules that set each other, or a lone '
        'definition, are no group of one',
        ['leave them (an auction in four wordings, a treasure hunt in six; 14 of 750 random games with a statement alone)', 'also what stays during one named move (corridor `fold_table` -.023)', 'a lone rule that changes its fact every turn to the moves that need it (Royal Chess: the turn counter with the boulder)'],
        record=EQUIVALENT, limits='changes no development original'),
    'choice:o_tables_leave': _d(
        V, ((O, 'tables_leave'),),
        'a table of two lines or more that nothing in the group of the endings asks, but others do, leaves it',
        ['it stays (a game of heaps: subtraction with the endings)'], record=EQUIVALENT, limits='changes no development original'),
    'choice:o_two_moves': _d(
        V, ((O, 'two_moves'),),
        'a rule that asks two moves stands with the move the rest of its fact stands with, unless that leaves a single rule',
        ['it stays with the throw (16 of 22 random race games)', 'two rules of one fact both go (review 43: they changed places)'], record=EQUIVALENT, limits='changes no development original'),
    'choice:o_what_stays_is_no_effect': _d(
        V, ((O, 'only_keeps'), (O, 'effect_moves')),
        'a rule that only says what stays, `next(F) :- true(F) & ...`, is no effect of the move it asks; a move all of whose rules are such has no effect',
        ['it counts as an effect like any other (2027-01-01, at 67218d74: the groups of 39 of 207 texts change, 18 development originals, of which corridor, and 189 hand-made texts of reviews 40 to 49)'],
        record=EQUIVALENT, limits='counted only: nobody judged the changed groups, and the hand-made texts were written to test the steps that use it'),
    'choice:o_permissions_home': _d(
        V, ((O, 'permissions_home'),),
        'what allows a move, left with a move that has nothing to do with it, goes to the one group with more than half of what the move brings, if that group allows none yet',
        ['it stays (review 48: 3 of 60 ordinary games)', 'any share, or all, of what the move brings (the same groups)', 'also from a group of nothing but permissions, or if a single rule would be left (not done: groups of one)'],
        record=EQUIVALENT, limits='changes no development original; one game rewords a little less alike (.916 to .856)'),
    'choice:o_without_wrappers': _d(
        V, ((O, 'without_wrappers'),),
        'a name that wraps every value in a place of the whole game, `control(is(ann))`, is not read; a term without variables, `p(ann)`, is a name',
        ['read as written (review 48: the turn torn in 15 of 59 and 19 of 60 games written so)', 'take the wrapper off first, always or only where the value stands bare too (two games, and 4 of 32 with players `player(1)`: one player under two names)',
         'a fact and a relation of one name taken for one thing (tricks_mini written with terms)'], record=EQUIVALENT, limits='no development game and no rule of Royal Chess has such a name'),
    'choice:o_won_as_it_ends': _d(
        V, ((O, 'won_as_it_ends'), (O, '_condition')),
        'an ending on the very condition that wins the game stands with who wins, also through a name for the end; two conditions that differ in '
        'nothing but the names of variables have no such form, and the step leaves them',
        ['leave them (an escape room and a maze in 15 wordings; `over` in 5 of 40 games)', 'through a name only where the group holds nothing but endings'],
        record=EQUIVALENT, limits='changes no development original'),
    'choice:o_never_kept': _d(
        S, ((O, 'never_kept'),),
        '`next(F) :- true(F) & ~gone(F)` with a helper that clears every such fact keeps nothing',
        ['read as written: the turn steps do not act (.816 against 1.0)'], record=EQUIVALENT),
    'choice:o_settled': _d(
        V, ((O, 'settled'), (O, 'settle')),
        'a last look at the groups as shown: a copy of a definition goes to the one group that asks it if the definition serves three groups and six rules or more; a rule '
        'that two bans need equally stands alone; a table leaves a single rule if two other groups use it',
        ['each copy a group of its own (lowers `duplicate`)', 'two to five groups, one to seven rules (with fewer than 3 and 5 `duplicate` changes)', 'a table leaves if one other group uses it (the same on 540 texts), or three (Royal Chess: `succ` stays with the turn counter)', 'a loan as one rule (`opened_and_closed`, removed after '
         'review 37)', 'a rule with a small table read as its cases (removed after review 37)'],
        record=EQUIVALENT, limits='changes no development original; it rests on Royal Chess'),
    'choice:o_turns_apart': _d(
        V, ((O, 'turns_by_move'), (O, 'turns_apart'), (O, '_home_of_a_move'), (O, '_endings_apart'), (O, '_phase'), (O, '_never_both'), (O, '_said_of')),
        'whose turn it is, where the move or the position decides who is next, is one group with "nothing to do" and what only they use; '
        'exactly one player who can have the fact has it at the start, and every real move asks it of the mover',
        ['leave it to the clustering (96 wordings of one game differ: .78 to 1.0)', 'only where the move decides', 'without counting who has it at the start '
         '(took "alive" for a turn, review 36)'],
        record=EQUIVALENT, limits='changes one original, race_dice, towards its sheet'),
    'choice:o_moves_as_turn': _d(
        V, ((O, 'moves_as_turn'),),
        'in plain alternation between two players, "who made a move" is read as "whose turn it was"',
        ['read as written', 'definitions that the turn does not ask are read so too (tore a group of dupes apart: 1.0 to .76)'], record=EQUIVALENT, limits='two players only'),
    'choice:o_fold_moves': _d(
        V, ((O, 'values_of'), (O, '_slots'), (O, '_atoms')),
        'a rule about a move written for each of three values or more is one rule also where the game lists none: the values are proved from the rules',
        ['only with a list in the game (tictactoe `each_value` .884, dropthree .861)', 'two values or more (ten games: the same)', 'four or more (tictactoe .884, breakthrough .988, kriegtictactoe .972)', 'also for definitions (the 28 lines of kriegmnk join the endings)'],
        record=EQUIVALENT, limits='the rewording it answers takes its values from the same proof'),
    'choice:o_unnamed_terms': _d(
        S, ((CL, '_unnamed'), (CL, '_named')),
        'a term that is only a variable has no name of its own (an old bug: its spelling was read as one)',
        ['none: a variable\'s spelling carries no meaning in GDL']),
}

# older entry -> what V2.3 does now
RESOLVED = {
    'choice:definitions_whole_order': 'choice:o_definitions_by_count',
    'choice:tie_plumbing_lowest_callee': 'choice:o_plumbing_weight',
    'choice:alias_first_base': 'choice:o_alias_ambiguous',
    'choice:first_group_found': 'choice:o_generic_strongest',
    'choice:consensus_shuffle_from_input_order': 'choice:o_start_key',
    'choice:tie_structural_hash': 'choice:o_closest_heads',
    'choice:name_sorted_rewriting': 'choice:o_standard_form',
    'choice:ind_001': 'choice:o_content_ids',
    'choice:ind_003': 'choice:o_alias_ambiguous',
    'choice:ind_011': 'choice:o_fluent_names',
    'choice:ind_021': 'choice:o_bridge_most_rules',
    'choice:ind_022': 'choice:o_representative',
    'choice:ind_033': 'choice:o_representative',
    'choice:ind_057': 'choice:o_exact_rules',
    'choice:ind_058': 'choice:o_own_move_first',
    'choice:ind_076': 'choice:o_place_alone_off',
}
