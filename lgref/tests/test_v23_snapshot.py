"""The V2.3 snapshot tool (lgref.bench.v23_snapshot): known answers on a
hand-built grouping of a dev game, a real run on a small dev game, the
split check and the command line. No test or held-out game is grouped."""

import json

import pytest

from lgref.bench import catalog, methods
from lgref.bench import experiments as ex
from lgref.bench import v23_snapshot as snap
from lgref.identify.clauses import load


def _nim():
    nodes = load(catalog.game_path('nim'))
    return nodes, [n.node_id for n in nodes]


def test_known_answers_on_a_hand_built_grouping(monkeypatch):
    """nim's statements in four groups: the first two statements each
    alone (one of them the setup group), the rest together, and the last
    statement in two groups."""
    nodes, ids = _nim()
    groups = [{ids[0]}, {ids[1]}, set(ids[2:]), {ids[-1]}]
    fake = methods.Grouping('fake', groups, ids, info={'setup': [ids[0]]})
    calls = []
    monkeypatch.setattr(ex, 'grouping_for',
                        lambda m, n, s: calls.append((m, s)) or fake)
    got = snap.snapshot_game('nim', methods=('fake',))['fake']
    assert calls == [('fake', 0)]            # one grouping, at seed 0
    assert got['groups'] == sorted(sorted(g) for g in groups)
    assert got['setup'] == [ids[0]]
    assert got['singletons'] == 2            # ids[1] and ids[-1]; not setup
    assert got['exactly_one'] is False       # ids[-1] is in two groups
    assert got['n_pool'] is None and got['n_display_candidates'] is None
    assert got['counts']['statements'] == len(ids)
    # purity: only the group of 2+ counts; its distinct sheet rules
    from lgref.bench import annotation
    member = annotation.reference('nim').membership()
    rules = set()
    for i in range(2, len(ids)):
        rules |= set(member.get(i, ()))
    assert got['purity'] == len(rules)


def test_every_statement_once_is_exactly_one(monkeypatch):
    _nodes, ids = _nim()
    fake = methods.Grouping('fake', [set(ids[:3]), set(ids[3:])], ids)
    monkeypatch.setattr(ex, 'grouping_for', lambda m, n, s: fake)
    got = snap.snapshot_game('nim', methods=('fake',))['fake']
    assert got['exactly_one'] is True and got['singletons'] == 0
    assert got['setup'] == []


def test_real_v23_on_nim_matches_the_method():
    got = snap.snapshot('dev', games=['nim'])
    assert got['methods'] == ['lgref_v23', 'lgref_v22']
    assert got['descriptions'] == 'current'
    nodes, _ids = _nim()
    want = methods.lgref_v23(nodes, seed=0)
    one = got['games']['nim']['lgref_v23']
    assert one['groups'] == sorted(sorted(g) for g in want.groups)
    assert one['exactly_one'] is True
    assert one['n_pool'] == want.info['n_pool']
    assert one['n_display_candidates'] == len(want.candidates) - \
        want.info['n_pool']
    assert 0.0 < one['bcubed'] <= 1.0


def test_a_game_of_another_split_is_refused(monkeypatch):
    monkeypatch.setattr(ex, 'grouping_for', lambda *a: pytest.fail('grouped'))
    with pytest.raises(ValueError):
        snap.snapshot('test', games=['nim'])
    with pytest.raises(ValueError):
        snap.snapshot('heldout', games=['kalah_mini'])
    with pytest.raises(ValueError):
        snap.snapshot('dev', games=[catalog.in_split('heldout')[0]])


def test_default_games_are_the_split(monkeypatch):
    seen = []
    monkeypatch.setattr(snap, 'snapshot_game',
                        lambda g, m: seen.append(g) or {})
    for split in ('test', 'heldout'):
        seen[:] = []
        got = snap.snapshot(split)
        assert seen == catalog.in_split(split)
        assert got['split'] == split


def test_command_line_writes_the_record(tmp_path, monkeypatch):
    monkeypatch.setattr(snap, 'snapshot_game',
                        lambda g, m: {x: {'game': g} for x in m})
    out = tmp_path / 'snap.json'
    assert snap.main(['--split', 'test', '--games', 'kalah_mini',
                      '--methods', 'lgref_v23', '--out', str(out)]) == 0
    record = json.loads(out.read_text())
    assert record['games'] == {'kalah_mini': {'lgref_v23': {
        'game': 'kalah_mini'}}}
    assert record['split'] == 'test' and record['methods'] == ['lgref_v23']
    assert '--split test' in record['command']
