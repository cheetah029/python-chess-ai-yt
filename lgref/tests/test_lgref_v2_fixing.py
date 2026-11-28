"""The rules that fix V2's open settings (#423), on hand-built inputs,
and their refusal of test games."""

import pytest

from lgref.bench import v2_fixing as fx


def test_pick_threshold_highest_then_lowest_within_margin():
    assert fx.pick_threshold({0.5: 0.90, 0.6: 0.95, 0.7: 0.93}) == 0.6
    assert fx.pick_threshold({0.5: 0.9495, 0.6: 0.95, 0.7: 0.95}) == 0.5
    assert fx.pick_threshold({0.5: 0.9485, 0.6: 0.95, 0.7: 0.95}) == 0.6


def test_consistency_by_threshold_averages_games_then_thresholds():
    rows = [{'game': 'a', 'threshold': 0.5, 'f1': 1.0},
            {'game': 'a', 'threshold': 0.5, 'f1': 0.0},
            {'game': 'b', 'threshold': 0.5, 'f1': 1.0}]
    assert fx.consistency_by_threshold(rows) == {0.5: 0.75}


def test_pick_tie_break():
    assert fx.pick_tie_break({'fewer_atoms': 1, 'more_atoms': 3,
                              'candidate_order': 3}) == 'more_atoms'
    assert fx.pick_tie_break({'fewer_atoms': 3, 'more_atoms': 3,
                              'candidate_order': 0}) == 'fewer_atoms'


def test_test_games_are_refused():
    with pytest.raises(ValueError):
        fx.threshold_rows(games=['hex_3x3'], seeds=[0])
    record = {'games': ['nim', 'kalah_mini'],
              'setup': {'nim': {}, 'kalah_mini': {}}, 'rows': []}
    with pytest.raises(ValueError):
        fx.tie_break_scores(record)


def _row(method, group, exact, focus=1.0, atoms=1):
    return {'game': 'nim', 'method': method, 'procedure': 'ownership',
            'group': group, 'draw': None, 'valid': True, 'empty': False,
            'changes': True, 'n_changed_atoms': atoms,
            'scatter': {'concentration': focus},
            'changes_by_ref': {'r': {'ablation': {
                'exactness': exact, 'collateral': 0}}}}


def test_tie_break_scores_by_hand():
    # V1 has 1 intervention (exactness 2). V2 has two at equal focus:
    # 5 atoms exact, 1 atom exactness 9. Fewer atoms picks the bad one
    # (a loss), more atoms the exact one (a win); candidate order picks
    # group 0, the exact one.
    record = {'games': ['nim'],
              'setup': {'nim': {'changes': {'r': {'kind': 'remove'}}}},
              'rows': [_row('lgref', 0, 2), _row('lgref_v2', 0, 0, atoms=5),
                       _row('lgref_v2', 1, 9, atoms=1)]}
    assert fx.tie_break_scores(record) == {
        'fewer_atoms': -1, 'more_atoms': 1, 'candidate_order': 1}


# ---- the values fixed on the development set, recomputed ---------------

def test_threshold_fixed_from_the_saved_sweep():
    import json
    import os

    from lgref.identify import v2
    path = os.path.join(os.path.dirname(__file__), '..', '..', 'docs',
                        'paper-a', 'runs', 'v2_fix_threshold_dev.json')
    with open(path) as handle:
        record = json.load(handle)
    assert sorted(record['games']) == sorted(fx.DEV)
    assert record['grid'] == list(v2.THRESHOLD_GRID)
    scores = fx.consistency_by_threshold(record['rows'])
    assert fx.pick_threshold(scores) == v2.CONSENSUS_THRESHOLD == 0.9
    assert round(scores[0.9], 4) == 0.9622


def test_c9_fixed_by_the_tie_rule():
    # (a) and (b) agree on every development game, so nothing is rated
    # and the declared tie rule keeps (a).
    from lgref.bench import v2_review as vr
    from lgref.identify import v2
    for game in fx.DEV:
        a, b = vr.groupings('c9', game)
        assert vr.identical(vr.canon(a), vr.canon(b)), game
        assert vr.outcome('c9', game) == 'identical'
    assert v2.SPLIT_RULE == 'components'
