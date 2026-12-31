"""The gate before a freeze ask refuses unless every check passed on the code as it is (2026-12-31)."""
import importlib.util
import json
import os

import pytest

PATH = os.path.join(os.path.dirname(__file__), '..', '..', 'tools', 'plan', 'freeze_gate.py')


@pytest.fixture(scope='module')
def gate():
    spec = importlib.util.spec_from_file_location('freeze_gate', PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _full(gate, **changed):
    checks = {name: {'commit': 'abc', 'result': 'pass', 'evidence': 'a file'} for name in gate.REQUIRED}
    checks.update(changed)
    return {'checks': checks, 'open': []}


def test_all_passed_on_this_code(gate):
    assert gate.problems(_full(gate), lambda commit, paths: True) == []


def test_each_kind_of_gap_is_refused(gate):
    same = lambda commit, paths: True
    ok = {'commit': 'abc', 'result': 'pass', 'evidence': 'a file'}
    for wrong in (None, {**ok, 'result': 'open'}, {**ok, 'result': 'fail'}, {**ok, 'evidence': ''}):
        assert len(gate.problems(_full(gate, review_method=wrong), same)) == 1
    assert gate.problems({**_full(gate), 'open': ['a drop nobody traced']}, same) == ['not settled: a drop nobody traced']
    assert gate.problems(_full(gate, invented=ok), same) == ['unknown check invented']


def test_a_change_of_the_method_makes_its_checks_old_but_not_the_other_way_round(gate):
    old = gate.problems(_full(gate), lambda commit, paths: 'lgref/identify' not in paths and paths != ('.',))
    assert len(old) == len(gate.REQUIRED)                   # everything rests on the method
    old = gate.problems(_full(gate), lambda commit, paths: 'tools/plan/v23run' not in paths and paths != ('.',))
    assert [x.split()[0] for x in old] == ['review_records', 'documents', 'suite']


def test_the_files_on_disk_are_compared(gate, tmp_path, monkeypatch):
    import subprocess
    monkeypatch.chdir(tmp_path)
    run = lambda *a: subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', *a], check=True, capture_output=True, text=True).stdout.strip()
    run('init', '-q')
    (tmp_path / 'lgref').mkdir()
    (tmp_path / 'lgref' / 'a.py').write_text('one\n')
    run('add', '-A')
    run('commit', '-qm', 'one')
    commit = run('rev-parse', 'HEAD')
    assert gate.unchanged_since(commit, ('lgref',)) and not gate.unchanged_since('', ('lgref',)) and not gate.unchanged_since('0' * 40, ('lgref',))
    (tmp_path / 'lgref' / 'a.py').write_text('two\n')
    assert not gate.unchanged_since(commit, ('lgref',))


def test_no_gate_file_is_a_no(gate, tmp_path):
    assert gate.main([str(tmp_path / 'none.json')]) == 1
    path = tmp_path / 'gate.json'
    path.write_text(json.dumps({'checks': {}, 'open': []}))
    assert gate.main([str(path)]) == 1
