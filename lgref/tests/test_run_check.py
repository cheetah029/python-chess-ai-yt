"""Records that are not of this text, this method and these groups are refused before scoring (lgref.bench.run_check)."""
import copy
import json

import pytest

from lgref.bench import experiments as ex, final_verdict as fv, run_check as rc, v22_display as vd

GAME, OURS, THEIRS = 'nim', 'lgref_v23', 'lgref_v22'
CHANGES = sorted(rc.reference_changes(GAME))
SETUP = {GAME: {'changes': {c: {} for c in CHANGES}}}
DONE = {c: {'ablation': {'exactness': 1}} for c in CHANGES}
NAMES = [name for names in fv.FAMILIES.values() for name in names]


@pytest.fixture(scope='module')
def head():
    return rc._git('rev-parse', 'HEAD').strip()


@pytest.fixture(scope='module')
def nodes():
    return ex._nodes(GAME)


@pytest.fixture(scope='module')
def groupings(nodes):
    return {m: ex.grouping_for(m, nodes, 0) for m in (OURS, THEIRS)}


def _rows(nodes, grouping, method):
    return [{'game': GAME, 'method': method, 'procedure': p, 'group': k, 'touched': list(rc._touched(nodes, item)), 'n_relaxed': rc._lifted(item),
             'invalid_reason': None, 'changes_by_ref': DONE} for p in vd.PROCEDURES for k, item, _e in vd.display_interventions(nodes, grouping, p)]


def test_rows_of_the_groups_of_now_pass_and_others_do_not(nodes, groupings):
    rows = _rows(nodes, groupings[OURS], OURS)
    assert rc.removal_problems({'setup': SETUP, 'rows': rows}, GAME, OURS, nodes, groupings[OURS]) == []
    assert 'not those of the groups' in rc.removal_problems({'setup': SETUP, 'rows': rows}, GAME, OURS, nodes, groupings[THEIRS])[0]
    assert 'not those of the groups' in rc.removal_problems({'setup': SETUP, 'rows': rows[:3]}, GAME, OURS, nodes, groupings[OURS])[0]
    assert 'not those of the groups' in rc.removal_problems({'setup': SETUP, 'rows': rows + rows[:1]}, GAME, OURS, nodes, groupings[OURS])[0]


def test_a_failed_removal_is_not_a_loss(nodes, groupings):
    rows = _rows(nodes, groupings[OURS], OURS)
    rows[0] = vd.failed_row(GAME, OURS, 'ownership', rows[0]['group'], 'MemoryError: ')
    assert '1 removals failed to build' in rc.removal_problems({'setup': SETUP, 'rows': rows}, GAME, OURS, nodes, groupings[OURS])[0]


def test_the_rewording_test_must_be_whole(head):
    rows = [{'game': GAME, 'method': m, 'rewrite': name, 'seed': s, 'f1': 1.0, 'n_before': 3, 'n_after': 4}
            for m in (OURS, THEIRS) for name in NAMES for s in rc.SEEDS]
    rec = {'rows': rows, 'commit': head}
    sizes = {name: (3, 4) for name in NAMES}
    assert rc.rewording_problems(rec, GAME, {OURS, THEIRS}, NAMES, sizes) == []
    assert '1 of 170 scores are missing' in rc.rewording_problems(dict(rec, rows=rows[1:]), GAME, {OURS, THEIRS}, NAMES, sizes)[0]
    assert 'more than once' in rc.rewording_problems(dict(rec, rows=rows + rows[:1]), GAME, {OURS, THEIRS}, NAMES, sizes)[0]
    other = copy.deepcopy(rows)
    other[0]['n_after'] = 5
    assert 'another text' in rc.rewording_problems(dict(rec, rows=other), GAME, {OURS, THEIRS}, NAMES, sizes)[0]


def test_rewordings_from_before_their_repair_are_refused(head):
    row = {'method': THEIRS, 'seed': 0, 'f1': 1.0, 'n_before': 3, 'n_after': 4}
    old = rc._git('rev-parse', 'ac50986~1').strip()
    for name, game, since in (('extract', 'nim', old), ('inline', 'muddychildren', 'ac50986'), ('permute', 'russiancards', 'ac50986')):
        bad = {'rows': [dict(row, game=game, rewrite=name)], 'commit': since}
        good = {'rows': [dict(row, game=game, rewrite=name)], 'commit': head}
        text = 'before its text was repaired'
        assert any(text in p for p in rc.rewording_problems(bad, game, {THEIRS}, [name])), name
        assert not any(text in p for p in rc.rewording_problems(good, game, {THEIRS}, [name])), name


def test_the_commit_must_have_the_text_and_the_method_of_now(head):
    assert rc.commit_problems(GAME, head, False) == []
    assert 'no commit of this repository' in rc.commit_problems(GAME, 'unknown', False)[0]
    assert 'no commit of this repository' in rc.commit_problems(GAME, head + '-dirty', False)[0]
    first = 'e3e9d35465b1af439fb69f4a6a87a876726dd19a'             # the first freeze: 12k was called lgref_v23
    assert any('another method' in p for p in rc.commit_problems(GAME, first, True))
    assert rc.commit_problems(GAME, first, False) == []
    assert any('game text' in p for p in rc.commit_problems('race_dice', first, False))


def test_the_scorer_stops_on_a_missing_record(tmp_path):
    with pytest.raises(SystemExit) as stop:
        fv.main([str(tmp_path), str(tmp_path / 'r'), GAME, '--version', 'lgref_v23_c3f12i'])
    assert 'nim is not scored' in str(stop.value) and 'no record' in str(stop.value)


def test_equal_scores_that_differ_in_the_last_bit_are_equal():
    assert fv.classify_cell([0.3818181818181818], [0.3818181818181817]) == 'noise'
    assert fv.classify_cell([0.9], [0.8, 0.85]) == 'better' and fv.classify_cell([0.7], [0.8]) == 'worse'


def test_the_cache_of_removals_depends_on_the_reasoner(monkeypatch, tmp_path):
    import builtins
    before, real = vd.cache_key(GAME, 'x'), builtins.open

    def edited(path, *args, **kw):
        if str(path).endswith('ggp/fast.py') or str(path).endswith('ggp\\fast.py'):
            copy_ = tmp_path / 'fast.py'
            copy_.write_text(json.dumps('changed'))
            path = copy_
        return real(path, *args, **kw)
    monkeypatch.setattr(builtins, 'open', edited)
    assert vd.cache_key(GAME, 'x') != before


def test_rows_that_are_of_no_use_are_refused(nodes, groupings):
    good = _rows(nodes, groupings[OURS], OURS)

    def said(rows, setup=SETUP, methods=(OURS,)):
        return ' / '.join(rc.row_problems({'setup': setup, 'rows': rows}, GAME, set(methods)))
    assert said(good) == ''
    assert 'no row of lgref_v23' in said([])                                                      # an empty record
    assert 'no row of lgref_v22' in said(good, methods=(OURS, THEIRS))                            # made without one version
    assert 'not compared' in said([dict(good[0], changes_by_ref={})] + good[1:])
    assert 'not compared' in said([dict(good[0], changes_by_ref={c: {'ablation': None} for c in CHANGES})] + good[1:])
    assert 'another game or method' in said(good + [dict(good[0], method=THEIRS)])
    assert 'another game or method' in said(good + [dict(good[0], game='tictactoe')])
    assert 'no reference removal' in said(good, setup={})


def test_scores_that_are_none_and_rows_of_other_games_are_refused(head):
    row = {'game': GAME, 'method': OURS, 'rewrite': 'extract', 'seed': 0, 'f1': float('nan'), 'n_before': 1, 'n_after': 1}
    assert any('has no score' in p for p in rc.rewording_problems({'rows': [row], 'commit': head}, GAME, {OURS}, ['extract']))
    assert any('another game' in p for p in rc.rewording_problems({'rows': [dict(row, game='x')], 'commit': head}, GAME, {OURS}, ['extract']))


def test_removals_measured_with_other_code_are_refused_unless_shown_to_be_the_same(monkeypatch):
    first = 'e3e9d35465b1af439fb69f4a6a87a876726dd19a'
    assert any('other code' in p for p in rc.commit_problems(GAME, first, False, True))
    assert not any('other code' in p for p in rc.commit_problems(GAME, first, False))
    rc.commit_problems.cache_clear()
    monkeypatch.setattr(rc, 'SAME_ROWS', {first[:7]: 'shown in this test only'})
    assert not any('other code' in p for p in rc.commit_problems(GAME, first, False, True))
    rc.commit_problems.cache_clear()


def test_a_game_that_only_lacks_records_can_be_left_out_and_is_named(tmp_path):
    out = tmp_path / 'r'
    assert fv.main([str(tmp_path), str(out), GAME, '--version', 'lgref_v23_c3f12i', '--pending']) == 0
    assert list(json.loads((out / 'pending.json').read_text())) == [GAME]
    assert 'PENDING, not scored: nim' in (out / 'final_tables.md').read_text()
    (tmp_path / 'disp_nim_lgref.json').write_text('{"commit": "x", "rows": [], "setup": {}}')      # a wrong record is no pending one
    with pytest.raises(SystemExit):
        fv.main([str(tmp_path), str(out), GAME, '--version', 'lgref_v23_c3f12i', '--pending'])


def _other_rows(want):
    return [{'game': GAME, 'method': m, 'procedure': p, 'group': k, 'touched': list(touched), 'n_relaxed': lifted, 'invalid_reason': None, 'changes_by_ref': DONE}
            for (m, p, k, touched, lifted), n in want.items() for _ in range(n)]


def test_cut_off_or_doubled_records_of_the_other_checks_are_refused(nodes, groupings):
    want = rc.tried(nodes, OURS, groupings[OURS])
    rows = _other_rows(want)
    check = lambda r: rc.row_problems({'setup': SETUP, 'rows': r}, GAME, {OURS}, want, set(CHANGES))
    assert check(rows) == []
    assert 'not those of the groups' in check(rows[:1])[0] and 'not those of the groups' in check(rows * 3)[0]
    want, ks = rc.merged(nodes, OURS, (THEIRS,), groupings)
    methods = {k[0] for k in want}
    assert methods == {OURS + '|' + THEIRS, THEIRS + '|' + OURS, OURS + '@min', THEIRS + '@min'} and ks['pairwise'][THEIRS] == ks['smallest']
    rows = _other_rows(want)
    assert rc.row_problems({'setup': SETUP, 'rows': rows}, GAME, methods, want, set(CHANGES)) == []
    one = [next(r for r in rows if r['method'] == m) for m in sorted(methods)]
    assert 'not those of the groups' in rc.row_problems({'setup': SETUP, 'rows': one}, GAME, methods, want, set(CHANGES))[0]


def test_a_reference_removal_that_is_missing_everywhere_is_noticed(nodes, groupings):
    less = {c: DONE[c] for c in CHANGES[1:]}
    rows = [dict(r, changes_by_ref=less) for r in _rows(nodes, groupings[OURS], OURS)]
    got = rc.removal_problems({'setup': {GAME: {'changes': {c: {} for c in less}}}, 'rows': rows}, GAME, OURS, nodes, groupings[OURS])
    assert any('reference removals are not those of now' in p for p in got)


def test_damaged_records_are_named(tmp_path, nodes, groupings):
    for text in ('{"rows": [', '{"rows": []}', '[]', '{"rows": 3, "commit": "x"}'):
        (tmp_path / 'inv_nim.json').write_text(text)
        got = rc.problems(str(tmp_path), GAME, OURS, (THEIRS,), (THEIRS,), groupings, nodes, NAMES)
        assert 'inv_nim: unreadable, or without its commit or rows' in got, text


def test_a_reference_removal_written_in_another_way_is_accepted_only_for_the_game_played_again():
    old = rc._git('rev-parse', '1fbe3ec').strip()
    assert rc.commit_problems('battleship_mini', old, False, True) == []            # one removal got the range `role(Q)`
    first = 'e3e9d35465b1af439fb69f4a6a87a876726dd19a'
    assert rc.commit_problems('battleship_mini', first, False) == []                # a rewording record has nothing to do with removals
    assert any('reference removals were others' in p for p in rc.commit_problems('dobutsu_shogi', old, False, True))


def test_a_removal_that_lifts_another_number_of_conditions_is_another_one(nodes, groupings):
    rows = _rows(nodes, groupings[OURS], OURS)
    assert rc._lifted(None) == 0 and all(isinstance(r['n_relaxed'], int) for r in rows)
    rows[0]['n_relaxed'] += 1
    assert 'not those of the groups' in rc.removal_problems({'setup': SETUP, 'rows': rows}, GAME, OURS, nodes, groupings[OURS])[0]


def _older():
    import importlib.util
    import os
    path = os.path.join(os.path.dirname(__file__), '..', '..', 'tools', 'plan', 'v23run', 'older_groups.py')
    spec = importlib.util.spec_from_file_location('older_groups', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_older_rewording_rows_need_the_comparison_of_the_groups(tmp_path, head, monkeypatch):
    first = '1fbe3ec'                                       # another grouping code than that of now
    made = {(first, THEIRS), (head, 'lgref_v23_c3f')}
    monkeypatch.setattr(rc, '_same_method', lambda commit: commit == head)
    assert rc.older_problems(str(tmp_path), GAME, made) == []                       # development games are pinned by tests
    monkeypatch.setattr('lgref.bench.catalog.in_split', lambda split: ())
    assert 'were not compared' in rc.older_problems(str(tmp_path), GAME, made)[0]
    path = tmp_path / ('older_%s.json' % GAME)
    good = {'game': GAME, 'old': first, 'commit': head, 'versions': [THEIRS], 'differ': []}
    for got, want in ((good, None), (dict(good, differ=[['inline', THEIRS]]), 'are not those of now'), (dict(good, versions=[]), 'are not those of now'),
                      (dict(good, commit=first), 'other code')):
        path.write_text(json.dumps(got))
        found = rc.older_problems(str(tmp_path), GAME, made)
        assert (not found) if want is None else want in found[0], got


def test_the_groups_of_older_versions_are_compared_text_by_text(tmp_path, monkeypatch):
    older, files = _older(), [str(tmp_path / x) for x in ('texts', 'old', 'result')]
    monkeypatch.setattr(older, 'OLDER', ('lgref_v2', THEIRS))
    written = older.texts(GAME, ['inline', 'case_split'])
    assert set(written) == {'inline', 'case_split', 'as written'} and len(set(written.values())) == 3
    older._json(files[0], {'game': GAME, 'texts': written})
    assert older.main(['groups', *files[:2]]) == 0 and older.main(['same', *files]) == 0
    got = json.loads((tmp_path / 'result').read_text())
    assert got['differ'] == [] and got['versions'] == ['lgref_v2', THEIRS] and got['game'] == GAME
    old = older._json(files[1])
    old['digests']['inline'][THEIRS] = 'x'
    older._json(files[1], old)
    assert older.main(['same', *files]) == 1 and json.loads((tmp_path / 'result').read_text())['differ'] == [['inline', THEIRS]]
    with pytest.raises(ValueError):
        older.compare(old['digests'], {'inline': {}})
