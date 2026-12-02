"""The blind per-pair packets for V2 (#423): blinding, sides, identical
pairs, shared members listed apart, and the tally."""

import json
import os

import pytest

from lgref.bench import methods
from lgref.bench import v2_review as vr


def _g(groups, ids, shared=None):
    out = methods.Grouping('x', groups, ids)
    out.info['shared_apart'] = shared or {}
    return out


IDS = ['a#0', 'b#1', 'c#2', 'd#3']


def test_canon_lists_shared_apart_not_ungrouped():
    g = _g([{'a#0', 'b#1'}], IDS, {'d#3': [0]})
    assert vr.canon(g) == ([(0, 1)], [2], [3])


def test_section_lists_common_once_and_shared_apart():
    one = vr.canon(_g([{'a#0', 'b#1'}, {'c#2'}], IDS, {'d#3': [0]}))
    two = vr.canon(_g([{'a#0', 'b#1'}, {'c#2', 'd#3'}], IDS))
    text = vr.section(one, two, True)
    assert text.count('statements 0, 1') == 1
    assert '- A1: statements 2' in text
    assert '- B1: statements 2, 3' in text
    assert 'in A, listed apart as shared' in text
    assert 'in B, listed apart' not in text
    flipped = vr.section(one, two, False)
    assert '- A1: statements 2, 3' in flipped


def test_identical_pair_is_not_shown():
    g = _g([{'a#0', 'b#1'}], IDS)
    text, key = vr.build('c9', 'nim', g, g)
    assert text is None and key['identical']


def test_packet_hides_names_and_key_records_sides():
    one = _g([{'a#0', 'b#1'}], IDS)
    two = _g([{'a#0', 'b#1', 'c#2'}], IDS)
    text, key = vr.build('v2_v1', 'nim', one, two)
    assert 'lgref' not in text.lower().replace('lgref_', '')
    assert 'v2' not in text.lower()
    assert {key['A'], key['B']} == {'lgref_v2', 'lgref'}
    # the side is seeded: the same every time
    assert vr.build('v2_v1', 'nim', one, two)[1] == key


def test_sides_vary_across_games():
    one = _g([{'a#0', 'b#1'}], IDS)
    two = _g([{'a#0', 'b#1', 'c#2'}], IDS)
    games = ('nim', 'tictactoe', 'corridor', 'breakthrough5', 'othello4',
             'dropthree', 'montyhall')
    sides = {vr.build('c9', g, one, two)[1]['A'] for g in games}
    assert sides == {'split_a', 'split_b'}


def test_folder_names_no_method():
    path = vr.folder('v2_v1', 'nim')
    tail = os.path.basename(path)
    assert tail.startswith('pair-') and 'lgref' not in tail


def test_c9_refuses_test_games():
    with pytest.raises(ValueError):
        vr.groupings('c9', 'hex_3x3')


def test_outcome_and_tally(tmp_path):
    one = _g([{'a#0', 'b#1'}], IDS)
    two = _g([{'a#0', 'b#1', 'c#2'}], IDS)
    for game, verdict in (('nim', 'A'), ('tictactoe', 'tie')):
        text, key = vr.build('c9', game, one, two)
        where = vr.folder('c9', game, review_dir=str(tmp_path))
        os.makedirs(where)
        with open(os.path.join(where, 'key.json'), 'w') as handle:
            json.dump(key, handle)
        with open(os.path.join(where, 'review.json'), 'w') as handle:
            json.dump({'comparisons': {'P1': {'verdict': verdict}}}, handle)
    _t, key = vr.build('c9', 'corridor', one, one)
    where = vr.folder('c9', 'corridor', review_dir=str(tmp_path))
    os.makedirs(where)
    with open(os.path.join(where, 'key.json'), 'w') as handle:
        json.dump(key, handle)
    cells, counts = vr.tally('c9', ['nim', 'tictactoe', 'corridor'],
                             review_dir=str(tmp_path))
    nim_key = vr.build('c9', 'nim', one, two)[1]
    assert cells['nim'] == nim_key['A']
    assert cells['tictactoe'] == 'tie' and cells['corridor'] == 'identical'
    assert sum(counts) == 3 and counts[1] == 1 and counts[3] == 1
