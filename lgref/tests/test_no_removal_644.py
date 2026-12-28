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
    assert ('monopoly invariance:lgref_v23,random_matched,lgref,lgref_v2,lgref_v21_ra,lgref_v22,lgref_v23_c3f,'
            'lgref_v23_c3f12k '
            'experiment2 snapshot') in lines and len(lines) == 20
    others = [line for line in lines if not line.startswith('monopoly ')]
    assert all(' invariance:lgref_v23,lgref_v22,lgref_v23_c3f,lgref_v23_c3f12k ' in line for line in others)


def test_monopolys_invariance_stage_lists_the_four_oldest_versions():
    assert run_stages.invariance_methods('monopoly', 'heldout') == [
        'lgref_v23', 'random_matched', 'lgref', 'lgref_v2', 'lgref_v21_ra', 'lgref_v22', 'lgref_v23_c3f',
        'lgref_v23_c3f12k']
    assert run_stages.invariance_methods('kalah_mini', 'test') == [
        'lgref_v23', 'lgref_v22', 'lgref_v23_c3f', 'lgref_v23_c3f12k']
    assert sf.INV_VERSIONS == ('V2.2', 'C3F')          # the module's settings are left alone


# ---- the scorer -----------------------------------------------------------------------------------------------

def _grouping(groups):
    return types.SimpleNamespace(groups=[set(g) for g in groups], info={})


@pytest.fixture
def heldout(monkeypatch):
    # the settings of the first freeze: the final version has 12k beside it too (test_final_verdict.py)
    a, versions, inv, exp1, _games, exp1_games = sf.configure('heldout', 'lgref_v23_c3f12k')
    for name, value in (('A', a), ('VERSIONS', versions), ('INV_VERSIONS', inv), ('EXP1_VERSIONS', exp1),
                        ('EXP1_GAMES', exp1_games)):
        monkeypatch.setattr(sf, name, value)
    return a, versions


def _hand_built_monopoly(tmp_path, heldout, scramble=None):
    """V2.3 groups {1,2} {3,4}; V2.2 the same plus a one-statement group; the rest one group. Invariance on the
    'scramble' rewrite: V2.3 at 0.9, every version at 0.8 unless `scramble` ({name: f1}) says otherwise, so V2.3 is
    better there; seeds equal on the other 16 rewrites (noise). Rows for V2.3 and every version it is compared with
    (#644: all six on Monopoly). No removal or #551 record exists."""
    a, versions = heldout
    scramble = dict(scramble or {})
    ours = [['monopoly#1', 'monopoly#2'], ['monopoly#3', 'monopoly#4']]
    groupings = {a: _grouping(ours)}
    for name, m in versions.items():
        groupings[m] = _grouping([['monopoly#1', 'monopoly#2'], ['monopoly#3'], ['monopoly#4']]
                                 if name == 'V2.2' else [['monopoly#1', 'monopoly#2', 'monopoly#3', 'monopoly#4']])
    rows = []
    level = {a: 0.9}
    level.update({versions[n]: scramble.get(n, 0.8) for n in sf.inv_versions('monopoly')})
    for m, f1 in level.items():
        for seed in range(5):
            rows.append({'method': m, 'rewrite': 'scramble', 'f1': f1 + seed * 0.001})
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
    assert sf.inv_versions('monopoly') == ('V0', 'V1', 'V2.0', 'V2.1', 'V2.2', 'C3F')
    for name, v in res['verdict'].items():
        assert set(v['parts']) == {'invariance', 'singletons'}, name       # every version, V0-V2.1 included
        assert not any(k.startswith('removal') for k in v['parts'])
    # V2.2: invariance 1 better, 0 worse; singletons 0 against 2 -> strictly better
    assert res['verdict']['V2.2']['parts']['invariance'] == (1, 0)
    assert res['verdict']['V2.2']['parts']['singletons'] == (1, 0)
    assert res['verdict']['V2.2']['verdict'] == 'strictly better'
    # C3F: one group of four, no singleton: invariance better on one rewrite
    assert res['verdict']['C3F']['verdict'] == 'strictly better'
    # V0: invariance better on one rewrite, singletons 0 against 0 -> strictly better
    assert res['verdict']['V0']['parts'] == {'invariance': (1, 0), 'singletons': (0, 0)}
    assert res['verdict']['V0']['verdict'] == 'strictly better'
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
    # invariance: Monopoly's extra columns, '-' for a game not compared with them, and the footnote (#644)
    assert '| game | vs V2.2 | vs C3F | worse cells |' in alone and 'vs V0' not in alone
    assert '| game | vs V0 | vs V1 | vs V2.0 | vs V2.1 | vs V2.2 | vs C3F | worse cells |' in both
    assert '| tictactoe | - | - | - | - | 5/12/0 | 0/17/0 | - |' in both
    assert '| monopoly | 1/16/0 | 1/16/0 | 1/16/0 | 1/16/0 | 1/16/0 | 1/16/0 | - |' in both
    assert ('monopoly: no removal check (#644), so V2.3 is also compared by invariance with V0, V1, V2.0, V2.1'
            in both)


def test_a_measured_game_still_needs_its_removal_records(tmp_path, heldout):
    """Only the listed games skip the removal part: any other game without records is an error, not a skip."""
    a, versions = heldout
    groupings = {m: _grouping([['kalah_mini#1']]) for m in [a] + list(versions.values())}
    with pytest.raises((IOError, OSError)):
        sf.score_game(str(tmp_path), 'kalah_mini', groupings, {}, {})


def test_invariance_decides_monopoly_against_v1(tmp_path, heldout):
    """V1 above V2.3 on one rewrite and equal singletons: V2.3 loses to V1 on invariance alone. Before #644's
    extra versions, the verdict against V1 would have been 'equal' (singletons only)."""
    res = _hand_built_monopoly(tmp_path, heldout, scramble={'V1': 0.95})
    v = res['verdict']['V1']
    assert v['parts'] == {'invariance': (0, 1), 'singletons': (0, 0)}
    assert v['verdict'] == 'loses' and v['losses'] == {'invariance': 1}
    assert res['invariance']['V1']['worse_cells'] == {'scramble': (0.902, 0.952)}
    assert res['verdict']['V2.0']['verdict'] == 'strictly better'


def test_other_games_have_no_invariance_part_against_the_four_oldest(heldout):
    from lgref.bench import catalog
    for split in ('dev', 'test', 'heldout'):
        for game in catalog.in_split(split):
            if game in vd.NO_REMOVAL_GAMES:
                continue
            assert sf.inv_versions(game) == sf.INV_VERSIONS == ('V2.2', 'C3F'), game
    with open(os.path.join(RUNS, 'final_12k_verdict638', 'final_scores.json')) as handle:
        dev = json.load(handle)
    for game, score in dev.items():
        assert not set(score['invariance']) & {'V0', 'V1', 'V2.0', 'V2.1'}, game
        assert 'invariance' not in score['verdict']['V1']['parts'], game


def test_a_missing_invariance_record_is_refused(tmp_path, heldout):
    """A compared version with no rows is an error, not noise: Monopoly without V1's rows, and a measured game
    without C3F's."""
    a, versions = heldout
    rows = [r for r in _rows_for(a, versions, sf.inv_versions('monopoly')) if r['method'] != versions['V1']]
    with open(os.path.join(str(tmp_path), 'inv_monopoly.json'), 'w') as handle:
        json.dump({'rows': rows}, handle)
    groupings = {m: _grouping([['monopoly#1']]) for m in [a] + list(versions.values())}
    with pytest.raises(ValueError, match='V1'):
        sf.score_game(str(tmp_path), 'monopoly', groupings, {}, {})


def _rows_for(a, versions, names):
    return [{'method': m, 'rewrite': rw, 'f1': 0.85 + seed * 0.01}
            for m in [a] + [versions[n] for n in names]
            for rw in [r for fam in sf.FAMILIES.values() for r in fam] for seed in range(5)]
