"""Hand-built cases with known answers for the final-run scorer (tools/final/score_final.py)."""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

import score_final as sf  # noqa: E402


def test_classify_cell_needs_separated_seed_ranges():
    assert sf.classify_cell([0.9, 0.95], [0.8, 0.85]) == 'better'
    assert sf.classify_cell([0.7, 0.75], [0.8, 0.85]) == 'worse'
    assert sf.classify_cell([0.8, 0.9], [0.85, 0.95]) == 'noise'
    assert sf.classify_cell([0.8], [0.8]) == 'noise'            # equal is noise, not a loss


def test_pair_check_known_answer():
    labels = {1: {'a'}, 2: {'a'}, 3: {'b'}, 4: {'b'}, 5: {'a', 'b'}}
    ours = {1: 0, 2: 0, 3: 1, 4: 1, 5: 1}        # pairs 12 r, 34 r, 35 r, 45 r
    theirs = {1: 0, 2: 1, 3: 0, 4: 1, 5: 1}      # pairs 13 w, 24 w, 25 r, 45 r
    r = sf.pair_check(ours, theirs, labels)
    assert (r['right'], r['wrong']) == (4, 0)
    assert (r['their_right'], r['their_wrong']) == (2, 2)
    assert r['new_wrong'] == 0 and r['lost_right'] == 1        # 25 lost
    assert r['gained_right'] == 3 and r['removed_wrong'] == 2


def test_pair_check_ignores_unlabelled_statements():
    labels = {1: {'a'}, 2: {'b'}}
    r = sf.pair_check({1: 0, 2: 0, 9: 0}, {1: 0, 2: 1, 9: 1}, labels)
    assert (r['right'], r['wrong'], r['new_wrong']) == (0, 1, 1)


def test_singletons_excludes_the_setup_group():
    setup = frozenset({'init#1'})
    assert sf.singletons([{'init#1'}, {'a#2'}, {'b#3', 'c#4'}], setup) == 1
    assert sf.singletons([{'init#1'}, {'a#2'}]) == 2


def _row(group, cid, exact, coll, valid=True, empty=False, changes=True):
    return {'group': group, 'valid': valid, 'empty': empty, 'changes': changes,
            'changes_by_ref': {cid: {'ablation': {'exactness': exact, 'collateral': coll}}}}


def test_closest_scopes_and_validity():
    rows = [_row(0, 'r', 10, 5), _row(3, 'r', 2, 1), _row(1, 'r', 1, 0, valid=False),
            _row(2, 'r', 0, 0, empty=True), _row(0, 's', 7, 7), _row(1, 's', 7, 3)]
    assert sf.closest(rows, 3, 'pool') == {'r': (10, 5), 's': (7, 3)}
    assert sf.closest(rows, 3, 'pool+groups') == {'r': (2, 1), 's': (7, 3)}


def test_compare_closest_missing_is_worse():
    ours = {'a': (0, 0), 'b': (5, 1), 'c': (3, 0)}
    theirs = {'a': (1, 0), 'b': (5, 9), 'd': (0, 0)}
    # a win, b tie (exactness only), c win (they have none), d loss (we have none)
    assert sf.compare_closest(ours, theirs) == (2, 1, 1)


def test_verdict_rules():
    assert sf.verdict({'x': (0, 0), 'y': (2, 0)})[0] == 'strictly better'
    assert sf.verdict({'x': (0, 0)})[0] == 'equal'
    v, losses, wins = sf.verdict({'x': (3, 0), 'y': (0, 1)})
    assert v == 'loses' and losses == {'y': 1} and wins == {'x': 3}


def test_tables_render_a_minimal_score():
    import tables_final as tf
    part = {'verdict': 'equal', 'losses': {}, 'wins': {}, 'net_pairs_verdict': 'equal', 'net_pairs_losses': {}}
    names = tf.NAMES
    s = {'g': {
        'verdict': {n: dict(part) for n in names},
        'removal': {n: {'plain': (0, 1, 0), 'coverage': (0, 1, 0)} for n in names}, 'n_rules': 1,
        'validity': {n: (1, 2) for n in ('V2.3',) + names},
        'egc': {'k': {'smallest': 2}, 'scores': {n: {'pairwise': ((0, 1, 0), (0, 1, 0)),
                                                     'smallest': ((0, 1, 0), (0, 1, 0))} for n in names}},
        'invariance': {n: {'better': 0, 'noise': 17, 'worse': 0, 'worse_cells': {}} for n in ('V2.2', 'C3F')},
        'pairs': {n: {'right': 3, 'wrong': 1, 'new_wrong': 0, 'lost_right': 0, 'their_right': 3,
                      'their_wrong': 1} for n in names},
        'singletons': {n: 0 for n in ('V2.3',) + names}}}
    text = tf.tables(s)
    assert '| g | equal | equal | equal | equal | equal | equal |' in text
    assert '0/1/0 \\| 0/1/0' in text
