"""Hand-built cases with known answers for the official verdict scorer (lgref.bench.final_verdict)."""

import json
import os

import pytest

from lgref.bench import catalog
from lgref.bench import final_verdict as sf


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


def test_pair_check_counts_every_pair_of_overlapping_groups():
    # #632: V0 and V1 groups overlap. Statement 3 is in both groups of theirs, so theirs co-groups 13, 23 and
    # 34, 35, 45. The map form keeps 3 only in its last group and loses 13 and 23.
    labels = {1: {'a'}, 2: {'a'}, 3: {'a', 'b'}, 4: {'b'}, 5: {'b'}}
    ours = [[1, 2, 3], [4, 5]]                  # 12 r, 13 r, 23 r, 45 r
    theirs = [[1, 2, 3], [3, 4, 5]]             # 12 r, 13 r, 23 r, 34 r, 35 r, 45 r
    r = sf.pair_check(ours, theirs, labels)
    assert (r['right'], r['wrong']) == (4, 0)
    assert (r['their_right'], r['their_wrong']) == (6, 0)
    assert r['lost_right'] == 2 and r['new_wrong'] == 0     # 34 and 35 lost
    assert r['gained_right'] == 0 and r['removed_wrong'] == 0
    last = sf.pair_check({1: 0, 2: 0, 3: 0, 4: 1, 5: 1}, {1: 0, 2: 0, 3: 1, 4: 1, 5: 1}, labels)
    assert (last['their_right'], last['their_wrong']) == (4, 0)     # the old count: 12, 34, 35, 45


def test_pair_check_counts_a_pair_in_two_groups_once():
    labels = {1: {'a'}, 2: {'b'}}
    r = sf.pair_check([[1, 2], [1, 2]], [[1], [2]], labels)
    assert (r['right'], r['wrong'], r['new_wrong'], r['their_wrong']) == (0, 1, 1, 0)


def test_pair_check_groups_and_map_agree_on_a_partition():
    labels = {1: {'a'}, 2: {'a'}, 3: {'b'}, 4: {'b'}, 5: {'a', 'b'}}
    ours_map, theirs_map = {1: 0, 2: 0, 3: 1, 4: 1, 5: 1}, {1: 0, 2: 1, 3: 0, 4: 1, 5: 1}
    as_groups = lambda m: [[i for i in m if m[i] == k] for k in sorted(set(m.values()))]
    assert sf.pair_check(as_groups(ours_map), as_groups(theirs_map), labels) == \
        sf.pair_check(ours_map, theirs_map, labels)
    # unlabelled statements are ignored in both forms
    assert sf.pair_check([[1, 2, 9]], [[1], [2, 9]], {1: {'a'}, 2: {'b'}})['wrong'] == 1


def test_score_game_uses_the_groups_and_keeps_the_old_count():
    import inspect
    src = inspect.getsource(sf._other_scores)   # score_game calls it for every game (#644 split it out)
    assert "pair_check(groups[A], groups[m], labels)" in src
    assert "res['pairs_last_group']" in src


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
    names = ['V2.2', 'C3F']
    part = {'verdict': 'equal', 'losses': {}, 'wins': {}}
    rem = {m: (0, 1, 0, 0) for m in ('working_first', 'touching', 'touching_cov', 'jaccard', 'edit_jaccard', 'db')}
    egc = {k: (0, 1, 0, 0) for k in ('K1 working_first', 'K1 touching', 'K2 touching', 'K1 touching_cov', 'K1 db')}
    s = {'g': {
        'verdict': {n: dict(part) for n in names}, 'removal': {n: dict(rem) for n in names},
        'egc': {'scores': {n: dict(egc) for n in names}},
        'invariance': {n: {'better': 0, 'noise': 17, 'worse': 0, 'worse_cells': {}} for n in names},
        'pairs': {n: {'right': 3, 'wrong': 1, 'new_wrong': 0, 'lost_right': 0, 'their_right': 3,
                      'their_wrong': 1} for n in names},
        'singletons': {n: 0 for n in ['V2.3'] + names}, 'validity': {n: (1, 2) for n in ['V2.3'] + names}}}
    text = sf.tables(s, names)
    assert '| g | equal | equal |' in text
    assert '| **total** | 0/1/0 (0) | 0/1/0 (0) |' in text
    assert '| g | 3/1 | 0/0 (3/1) | 0/0 (3/1) |' in text


# ---- splits (the V2.3 freeze: test and held-out runs) -------------------------

RUNS = os.path.join(os.path.dirname(__file__), '..', '..', 'docs', 'paper-a', 'runs')
DEV_VERSIONS = ['V0', 'V1', 'V2.0', 'V2.1', 'V2.2', 'C3F']
K12 = 'V2.3 (12k)'                  # the first freeze, beside the final V2.3 (#653)


def test_dev_settings_are_the_dev_final_runs():
    """--split dev (the default) is the dev final run as scored: 12j gets 12i as an extra comparison, 12k
    12i and 12j, 12i none, the final version 12k, and the games and Experiment 1 games are the declared tuples."""
    a, versions, inv, exp1, games, exp1_games = sf.configure('dev', 'lgref_v23_c3f12j')
    assert a == 'lgref_v23_c3f12j'
    assert list(versions) == DEV_VERSIONS + ['V2.3 (12i)'] and versions['V2.3 (12i)'] == 'lgref_v23_c3f12i'
    assert inv == ('V2.2', 'C3F', 'V2.3 (12i)')
    assert exp1 == ('V0', 'V1', 'V2.1', 'V2.2', 'C3F', 'V2.3 (12i)')
    assert games == sf.GAMES and len(games) == 18 and set(games) == set(catalog.in_split('dev'))
    assert exp1_games == ('tictactoe', 'nim', 'corridor', 'breakthrough5', 'othello4', 'breakthrough', 'homestead')
    a, versions, inv, exp1, games, _e = sf.configure()
    assert a == 'lgref_v23_c3f12i' and list(versions) == DEV_VERSIONS
    assert inv == ('V2.2', 'C3F') and exp1 == ('V0', 'V1', 'V2.1', 'V2.2', 'C3F')
    # 12k's dev run (runs/final_12k_verdict638) against both earlier V2.3 versions
    for name in ('lgref_v23_c3f12k',):
        a, versions, inv, exp1, games, _e = sf.configure('dev', name)
        assert a == name and list(versions) == DEV_VERSIONS + ['V2.3 (12i)', 'V2.3 (12j)']
        assert versions['V2.3 (12j)'] == 'lgref_v23_c3f12j'
        assert inv == ('V2.2', 'C3F', 'V2.3 (12i)', 'V2.3 (12j)')
        assert exp1 == ('V0', 'V1', 'V2.1', 'V2.2', 'C3F', 'V2.3 (12i)', 'V2.3 (12j)')
    # the final version is reported with 12k beside it (#653)
    for name in ('lgref_v23', 'lgref_v23_c3f12l'):
        a, versions, inv, exp1, games, _e = sf.configure('dev', name)
        assert a == name and list(versions) == DEV_VERSIONS + [K12] and versions[K12] == 'lgref_v23_c3f12k'
        assert inv == ('V2.2', 'C3F', K12) and exp1 == ('V0', 'V1', 'V2.1', 'V2.2', 'C3F', K12)
    # any other version keeps the old rule: 12i added
    assert list(sf.configure('dev', 'lgref_v23_c3f')[1]) == DEV_VERSIONS + ['V2.3 (12i)']


def test_configure_leaves_the_declared_settings_alone():
    for _ in range(2):
        sf.configure('dev', 'lgref_v23_c3f12j')
        sf.configure('test')
    assert list(sf.VERSIONS) == DEV_VERSIONS
    assert sf.INV_VERSIONS == ('V2.2', 'C3F') and sf.EXP1_VERSIONS == ('V0', 'V1', 'V2.1', 'V2.2', 'C3F')


def test_test_split_settings():
    """--split test: the 17 test games from the catalog, V2.3 (`lgref_v23`, the final 12l) with 12k beside it, no 12i or 12j, and
    Experiment 1 on the 15 games with targeted variants (not the two added by #588)."""
    a, versions, inv, exp1, games, exp1_games = sf.configure('test')
    assert a == 'lgref_v23' and list(versions) == DEV_VERSIONS + [K12]
    assert inv == ('V2.2', 'C3F', K12) and exp1 == ('V0', 'V1', 'V2.1', 'V2.2', 'C3F', K12)
    assert games == tuple(catalog.in_split('test')) and len(games) == 17
    assert len(exp1_games) == 15 and set(games) - set(exp1_games) == {'checkers_8x8', 'holdem_mini'}
    assert sf.configure('test', 'lgref_v23_c3f12k')[0] == 'lgref_v23_c3f12k'
    assert list(sf.configure('test', 'lgref_v23_c3f12k')[1]) == DEV_VERSIONS


def test_heldout_split_settings():
    """--split heldout: the catalog's held-out games, no targeted variants, so no Experiment 1."""
    a, versions, _i, _e, games, exp1_games = sf.configure('heldout')
    assert a == 'lgref_v23' and list(versions) == DEV_VERSIONS + [K12]
    assert games == tuple(catalog.in_split('heldout')) and len(games) >= 19
    assert set(catalog.HELDOUT_BATCH_3) <= set(games)
    assert exp1_games == ()


def test_12i_12j_and_unknown_splits_are_refused():
    for split in ('test', 'heldout'):
        for earlier in ('lgref_v23_c3f12i', 'lgref_v23_c3f12j'):
            with pytest.raises(ValueError):
                sf.configure(split, earlier)
    with pytest.raises(ValueError):
        sf.configure('excluded')


@pytest.mark.parametrize('stem, version', [('final_12k_verdict638', 'lgref_v23_c3f12k')])
def test_dev_tables_are_unchanged(stem, version):
    """The committed dev tables are what tables() makes of the committed scores under the dev settings, byte for
    byte (the JSON is written with sorted keys, so the version order is restored first). Only runs scored by
    the current scorer (#638) can be remade: runs/final_12j, final_touching, final_12k and final_12j_pairs632
    were scored before #638, have no working_first rows, and stay as written."""
    _a, versions, inv, _x, games, _y = sf.configure('dev', version)
    with open(os.path.join(RUNS, stem, 'final_scores.json')) as handle:
        scores = json.load(handle)
    assert set(scores) == set(games)
    for game in scores:
        scores[game]['invariance'] = {n: scores[game]['invariance'][n] for n in inv}
    with open(os.path.join(RUNS, stem, 'final_tables.md')) as handle:
        assert sf.tables({g: scores[g] for g in games}, list(versions)) == handle.read()


def test_main_reads_split_and_version(monkeypatch, tmp_path):
    """main() passes --split and --version to configure(), and scores the split's games with those settings
    (grouping and scoring replaced: nothing is grouped)."""
    from lgref.bench import annotation, run_check
    from lgref.bench import experiments as ex
    seen = []

    class Sheet(object):
        rows = []

    def fake_score(out, game, groupings, labels, setup_ids):
        seen.append((game, sf.A, list(sf.VERSIONS), sf.EXP1_GAMES, sorted(groupings)))
        return {'verdict': {}}
    monkeypatch.setattr(ex, '_nodes', lambda game: [])
    monkeypatch.setattr(ex, 'grouping_for', lambda m, nodes, seed: object())
    monkeypatch.setattr(annotation, 'reference', lambda game: Sheet())
    monkeypatch.setattr(sf, 'score_game', fake_score)
    monkeypatch.setattr(sf, 'tables', lambda s, names: '')
    monkeypatch.setattr(run_check, 'problems', lambda *a, **k: [])          # tested in test_run_check.py
    for name in ('A', 'VERSIONS', 'INV_VERSIONS', 'EXP1_VERSIONS', 'EXP1_GAMES'):
        monkeypatch.setattr(sf, name, getattr(sf, name))
    assert sf.main([str(tmp_path), str(tmp_path / 'r'), 'kalah_mini,hex_3x3', '--split', 'test']) == 0
    assert [s[0] for s in seen] == ['kalah_mini', 'hex_3x3']
    assert seen[0][1] == 'lgref_v23' and seen[0][2] == DEV_VERSIONS + [K12]
    assert 'kalah_mini' in seen[0][3] and 'lgref_v23_c3f12i' not in seen[0][4]
    seen[:] = []
    assert sf.main([str(tmp_path), str(tmp_path / 'r'), 'nim', '--version', 'lgref_v23_c3f12j']) == 0
    assert seen[0][1] == 'lgref_v23_c3f12j' and seen[0][2] == DEV_VERSIONS + ['V2.3 (12i)']
    assert 'lgref_v23_c3f12i' in seen[0][4]


def test_pair_net_known_answers():
    base = {'right': 5, 'wrong': 3}
    assert sf.pair_net(dict(base, their_right=4, their_wrong=3)) == (1, 0)
    assert sf.pair_net(dict(base, their_right=6, their_wrong=3)) == (0, 1)
    assert sf.pair_net(dict(base, their_right=4, their_wrong=2)) == (0, 0)        # mixed: neither
    assert sf.pair_net(dict(base, their_right=5, their_wrong=3)) == (0, 0)        # identical


def test_the_verdict_has_three_parts_and_reports_the_rest_beside_it():
    # #638: removal (working_first), invariance and one-statement groups decide; pairs and Experiment 1 do
    # not. The verdict before #638 is kept as verdict_615.
    import inspect
    src = inspect.getsource(sf._other_scores)   # score_game calls it for every game (#644 split it out)
    tail = src[src.index("res['verdict'] = {}"):]
    decided = tail[:tail.index('v, losses, wins = verdict(parts)')]
    assert "parts['removal (working_first)']" in decided
    assert "parts['invariance']" in decided and "parts['singletons']" in decided
    assert "parts['pairs']" not in decided and 'Experiment 1' not in decided
    assert sf.NET_PAIR_VERSIONS == ('V0', 'V1', 'V2.0')
    assert "'verdict_615'" in tail


def _score(names, without=()):
    part = lambda n: {'verdict': 'pending' if n in without else 'strictly better', 'verdict_615': 'pending' if n in without else 'equal', 'losses': {}, 'wins': {}}
    rem = {m: (2, 1, 0, 0) for m in ('working_first', 'touching', 'touching_cov', 'jaccard', 'edit_jaccard', 'db')}
    egc = {k: (0, 1, 0, 0) for k in ('K1 working_first', 'K1 touching', 'K2 touching', 'K1 touching_cov', 'K1 db')}
    return {'verdict': {n: part(n) for n in names}, 'removal': {n: dict(rem) for n in names if n not in without},
            'egc': None if without else {'scores': {n: dict(egc) for n in names}},
            'invariance': {n: {'better': 0, 'noise': 17, 'worse': 0, 'worse_cells': {}} for n in names},
            'pairs': {n: {'right': 3, 'wrong': 1, 'new_wrong': 0, 'lost_right': 0, 'their_right': 3, 'their_wrong': 1} for n in names},
            'singletons': {n: 0 for n in ['V2.3'] + names}, 'validity': {n: (1, 2) for n in ['V2.3'] + names if n not in without}}


def test_a_version_whose_removals_never_ended_is_pending_and_the_others_are_scored():
    """Review 39: yahtzee and checkers_8x8 lack only V1's removals; the whole game would have been left out."""
    text = sf.tables({'yahtzee': _score(['V1', 'V2.2'], ['V1']), 'nim': _score(['V1', 'V2.2'])}, ['V1', 'V2.2'])
    assert '| yahtzee | pending | better |' in text and '| yahtzee | pending | 2/1/0 (0) |' in text
    assert '| **total** | 2/1/0 (0) | 4/2/0 (0) |' in text                  # V1: one game, V2.2: both
    assert '| yahtzee | pending | pending |' in text and '| **total** | 0/1/0 (0) | 0/1/0 (0) |' in text       # equal count
    assert 'pending: yahtzee. The removals of V1 never ended there' in text


@pytest.mark.parametrize('game,scored', [('nim', True), ('yahtzee', False)])
def test_the_removals_that_never_ended_are_not_asked_for(monkeypatch, game, scored):
    from lgref.bench import run_check
    monkeypatch.setattr(sf, 'VERSIONS', sf.configure('heldout')[1])
    assert ('V1' in sf.removal_versions(game)) == scored and 'V2.2' in sf.removal_versions(game)
    assert run_check.NEVER_ENDED == {'yahtzee': 'lgref', 'checkers_8x8': 'lgref'}


def test_the_verdict_against_a_version_without_removals_is_pending(monkeypatch, tmp_path):
    """The whole scorer on one game, nim standing in for a game where V1's removals never ended."""
    import json
    from lgref.bench import run_check
    monkeypatch.setitem(run_check.NEVER_ENDED, 'nim', 'lgref')
    monkeypatch.setattr(sf, 'VERSIONS', {'V1': 'lgref', 'V2.2': 'lgref_v22'})
    monkeypatch.setattr(sf, 'A', 'lgref_v23')
    monkeypatch.setattr(sf, 'INV_VERSIONS', ('V2.2',))
    monkeypatch.setattr(sf, 'EXP1_GAMES', ())
    asked = []
    monkeypatch.setattr(sf, '_load', lambda path: asked.append(os.path.basename(path)) or {
        'rows': [{'game': 'nim', 'method': m, 'rewrite': rw, 'f1': 1.0} for m in ('lgref_v23', 'lgref_v22') for names in sf.FAMILIES.values() for rw in names]
        if path.endswith('inv_nim.json') else [], 'setup': {'nim': {'changes': {}}}})
    monkeypatch.setattr('lgref.bench.v22_display.rules_of', lambda *a: [])
    monkeypatch.setattr('lgref.bench.v22_display.validity_by_game', lambda *a: [{'nim': (1, 1)}])
    monkeypatch.setattr('lgref.bench.removal_touching.score', lambda *a, **k: {'wins': 1, 'ties': 0, 'losses': 0, 'none': 0})
    group = type('G', (), {'groups': [['a#0', 'b#1']], 'info': {}})()
    got = sf.score_game(str(tmp_path), 'nim', {m: group for m in ('lgref_v23', 'lgref', 'lgref_v22')}, {0: {'r'}, 1: {'r'}}, {})
    assert {n: v['verdict'] for n, v in got['verdict'].items()} == {'V1': 'pending', 'V2.2': 'strictly better'}
    assert sorted(set(asked)) == ['disp_nim_lgref_v22.json', 'disp_nim_lgref_v23.json', 'inv_nim.json']
    json.dumps(got)
