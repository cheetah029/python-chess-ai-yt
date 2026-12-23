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
ROUNDS = 'docs/paper-a/runs/sweep_3c/label_rounds/README.md'


#: functions that older versions also run: an entry about them must not cover their other decisions
SHARED = {(V2, 'action_families'), (V2, 'subject_parts'), (CL, 'discover_subject_slots'), (V2, 'definitions_whole'),
          (V23, '_read'), (V23, '_union_features'),
          (V2, 'attach'), (V2, 'place_alone'), (V23, 'attacher'), (V23, '_rule_fluent_flow'),
          (ME, 'lgref_v23_c3f12l'), (CL, '_collect_body_predicates')}


def where(*places):
    """'path:first-last (function); ...' for (path, function) pairs, read from the code as it is now."""
    out = []
    for path, name in places:
        tree = ast.parse(open(os.path.join(REPO, path), encoding='utf-8').read())
        hit = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == name]
        if len(hit) != 1:
            raise ValueError('%s: %d functions named %s' % (path, len(hit), name))
        out.append('%s:%d-%d (%s)' % (path, hit[0].lineno, hit[0].end_lineno, name))
    return '; '.join(out)


def _d(cls, places, decides, alternatives, record='', evidence=(), limits=''):
    return dict(cls=cls, places=places, decides=decides, alternatives=alternatives, record=record,
                evidence=evidence, limits=limits)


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
        V, ((O, 'symmetrize'),),
        'co-assignment counts of statements with equal labels are averaged (the mean)',
        ['none', 'the smallest', 'the largest', 'the median'],
        evidence=('r32h_no_sym', 'r32h_symmin', 'r32h_symmax', 'r32h_symmedian'),
        limits='run on the 5 originals where the amendment changes groups'),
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
        ['variables do not agree', 'only the name concluded about counts'],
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
        'a relation that fits as an alias in two ways gets none; each pass is judged by the passes before it',
        ['the first base in the file (12k)', 'no aliases at all'], evidence=('alias_none',),
        limits='no dev original has any alias'),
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
    'choice:ind_076': 'choice:o_place_alone_off',
}
