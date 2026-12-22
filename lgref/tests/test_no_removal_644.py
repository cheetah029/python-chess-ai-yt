"""#644: Monopoly has no removal check (user decision 2026-12-21, "Do other
tests only"). The removal-record builder and the #551 builder refuse it, the
held-out run's stages for it have no removal, #551 or validity stage, and
the scorer decides its verdict from invariance and one-statement groups only,
showing 'not measured' where removal records would be read."""

import json
import os
import types

import pytest

from lgref.bench import final_verdict as sf
from lgref.bench import run_stages
from lgref.bench import v22_display as vd

RUNS = os.path.join(os.path.dirname(__file__), '..', '..', 'docs', 'paper-a', 'runs')


def test_monopoly_is_the_one_game_without_a_removal_check():
    assert vd.NO_REMOVAL_GAMES == ('monopoly',)
    from lgref.bench import catalog
    assert set(vd.NO_REMOVAL_GAMES) <= set(catalog.in_split('heldout'))


# ---- builders refuse ------------------------------------------------------------------------------------------

def test_the_removal_record_builder_refuses_monopoly():
    with pytest.raises(ValueError, match='no removal check'):
        vd.require_removal_check('monopoly')
    with pytest.raises(ValueError, match='#644'):
        vd.game_rows('monopoly', {})
    with pytest.raises(ValueError, match='#644'):
        vd.run(['monopoly'], ['lgref_v22'])          # refused before any grouping
    vd.require_removal_check('tictactoe')             # every other game passes


def test_the_equal_count_builder_refuses_monopoly(monkeypatch):
    from lgref.bench import equal_count
    from lgref.bench import experiments as ex

    def no_grouping(*_a, **_k):
        raise AssertionError('grouped before the refusal')
    monkeypatch.setattr(ex, '_nodes', no_grouping)
    with pytest.raises(ValueError, match='#644'):
        equal_count.run('monopoly', ['lgref_v22', 'lgref_v23'], 'lgref_v23', None)


# ---- the run's stages -----------------------------------------------------------------------------------------

def test_monopolys_stages_have_no_removal_equal_count_or_validity():
    st = run_stages.stages('monopoly', 'heldout')
    assert st == ['invariance', 'experiment2', 'snapshot']
    assert not set(st) & set(run_stages.NEEDS_REMOVAL)
    assert 'validity' not in ' '.join(st)


def test_every_other_heldout_game_keeps_its_removal_check():
    plan = run_stages.plan('heldout')
    assert len(plan) == 20
    for game, st in plan.items():
        if game == 'monopoly':
            continue
        assert st == ['removal', 'equal_count', 'invariance', 'experiment2', 'snapshot'], game


def test_test_split_stages_have_experiment1_only_with_targeted_variants():
    plan = run_stages.plan('test')
    with_exp1 = [g for g, st in plan.items() if 'experiment1' in st]
    assert set(with_exp1) == set(sf.exp1_games('test')) and len(with_exp1) == 15
    for st in plan.values():
        assert st[:2] == ['removal', 'equal_count']
    with pytest.raises(ValueError):
        run_stages.stages('tictactoe', 'dev')


def test_the_stage_listing_prints_one_line_per_game(capsys):
    assert run_stages.main(['--split', 'heldout']) == 0
    lines = capsys.readouterr().out.splitlines()
    assert 'monopoly invariance experiment2 snapshot' in lines and len(lines) == 20


# ---- the scorer -----------------------------------------------------------------------------------------------

def _grouping(groups):
    return types.SimpleNamespace(groups=[set(g) for g in groups], info={})


@pytest.fixture
def heldout(monkeypatch):
    a, versions, inv, exp1, _games, exp1_games = sf.configure('heldout')
    for name, value in (('A', a), ('VERSIONS', versions), ('INV_VERSIONS', inv), ('EXP1_VERSIONS', exp1),
                        ('EXP1_GAMES', exp1_games)):
        monkeypatch.setattr(sf, name, value)
    return a, versions


def _hand_built_monopoly(tmp_path, heldout):
    """V2.3 groups {1,2} {3,4}; V2.2 the same plus a one-statement group; the rest one group. Invariance: V2.3
    above V2.2 and C3F on one of the 17 rewrites (better), seeds equal elsewhere (noise). No removal or #551 record exists."""
    a, versions = heldout
    ours = [['monopoly#1', 'monopoly#2'], ['monopoly#3', 'monopoly#4']]
    groupings = {a: _grouping(ours)}
    for name, m in versions.items():
        groupings[m] = _grouping([['monopoly#1', 'monopoly#2'], ['monopoly#3'], ['monopoly#4']]
                                 if name == 'V2.2' else [['monopoly#1', 'monopoly#2', 'monopoly#3', 'monopoly#4']])
    rows = []
    for m in [a] + [versions[n] for n in sf.INV_VERSIONS]:
        for seed in range(5):
            rows.append({'method': m, 'rewrite': 'scramble', 'f1': (0.9 if m == a else 0.8) + seed * 0.001})
            for rw in [r for fam in sf.FAMILIES.values() for r in fam if r != 'scramble']:
                rows.append({'method': m, 'rewrite': rw, 'f1': 0.85 + seed * 0.01})
    with open(os.path.join(str(tmp_path), 'inv_monopoly.json'), 'w') as handle:
        json.dump({'rows': rows}, handle)
    labels = {1: {'buy'}, 2: {'buy'}, 3: {'rent'}, 4: {'rent'}}
    return sf.score_game(str(tmp_path), 'monopoly', groupings, labels, {})


def test_a_game_with_no_removal_records_scores_from_invariance_and_singletons(tmp_path, heldout):
    res = _hand_built_monopoly(tmp_path, heldout)
    assert res['removal_measured'] is False
    assert res['removal'] is None and res['egc'] is None and res['validity'] is None
    for name, v in res['verdict'].items():
        expected = {'invariance', 'singletons'} if name in sf.INV_VERSIONS else {'singletons'}
        assert set(v['parts']) == expected, name
        assert not any(k.startswith('removal') for k in v['parts'])
    # V2.2: invariance 1 better, 0 worse; singletons 0 against 2 -> strictly better
    assert res['verdict']['V2.2']['parts']['invariance'] == (1, 0)
    assert res['verdict']['V2.2']['parts']['singletons'] == (1, 0)
    assert res['verdict']['V2.2']['verdict'] == 'strictly better'
    # C3F: one group of four, no singleton: invariance better on one rewrite
    assert res['verdict']['C3F']['verdict'] == 'strictly better'
    # V0: only the singletons part, 0 against 0 -> equal
    assert res['verdict']['V0']['parts'] == {'singletons': (0, 0)} and res['verdict']['V0']['verdict'] == 'equal'
    # the side results are still there
    assert res['verdict']['V2.2']['side']['pairs_reading'] == 'strict'
    assert res['verdict']['V0']['side']['pairs_reading'] == 'net'
    assert 'removal (touching)' not in str(res['verdict']['V0'].get('losses_615'))


def test_the_tables_show_not_measured_and_keep_monopoly_out_of_the_totals(tmp_path, heldout):
    _a, versions = heldout
    names = list(versions)
    mono = _hand_built_monopoly(tmp_path, heldout)
    with open(os.path.join(RUNS, 'final_12k_verdict638', 'final_scores.json')) as handle:
        ttt = json.load(handle)['tictactoe']
    ttt['invariance'] = {n: ttt['invariance'][n] for n in sf.INV_VERSIONS}
    alone = sf.tables({'tictactoe': ttt}, names)
    both = sf.tables({'tictactoe': ttt, 'monopoly': mono}, names)
    assert 'not measured' not in alone                # no note when every game has a removal check
    assert '| monopoly | ' + ' | '.join(['not measured'] * len(names)) + ' |' in both
    assert 'monopoly: removal check not measured (#644)' in both
    assert both.count('not measured: monopoly, no removal check (#644') == 6 + 5 + 1   # removal, #551, validity
    total = lambda text: [line for line in text.splitlines() if line.startswith('| **total**')]
    assert total(alone) == total(both)                # Monopoly is left out of every total
    singles = {'V2.3': 0, 'V2.2': 2}
    row = '| monopoly | %s |' % ' | '.join('%d; not measured' % singles.get(n, 0) for n in ['V2.3'] + names)
    assert row in both


def test_a_measured_game_still_needs_its_removal_records(tmp_path, heldout):
    """Only the listed games skip the removal part: any other game without records is an error, not a skip."""
    a, versions = heldout
    groupings = {m: _grouping([['kalah_mini#1']]) for m in [a] + list(versions.values())}
    with pytest.raises((IOError, OSError)):
        sf.score_game(str(tmp_path), 'kalah_mini', groupings, {}, {})
