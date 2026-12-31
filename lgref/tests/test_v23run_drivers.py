"""The drivers of V2.3's test and held-out runs (tools/plan/v23run, #644): valid bash, every stage word that
lgref.bench.run_stages prints has a branch in stream.sh, and the runs start only at the frozen commit."""

import os
import re
import subprocess  # nosec B404: bash -n on our own scripts

import pytest

from lgref.bench import run_stages

HERE = os.path.join(os.path.dirname(__file__), '..', '..', 'tools', 'plan', 'v23run')
SCRIPTS = ('common.sh', 'stream.sh', 'start_all.sh', 'score.sh')


def _read(name):
    with open(os.path.join(HERE, name)) as handle:
        return handle.read()


@pytest.mark.parametrize('name', SCRIPTS)
def test_the_scripts_are_valid_bash(name):
    subprocess.run(['bash', '-n', os.path.join(HERE, name)], check=True)  # nosec B603 B607


def test_stream_handles_every_stage_word(capsys):
    branches = set(re.findall(r'^\s+([a-z0-9_]+)(?:\)|:\*\))', _read('stream.sh'), re.M))
    for split in ('test', 'heldout'):
        run_stages.main(['--split', split])
        for line in capsys.readouterr().out.splitlines():
            for word in line.split()[1:]:
                assert word.split(':')[0] in branches, word


def test_the_run_starts_only_at_the_frozen_commit_and_declaration():
    common = _read('common.sh')
    assert 'export LGREF_HELDOUT_FINAL_RUN=$FROZEN' in common
    assert '--min-free-gb 6' in common and 'isolated.sh' in common
    assert 'Frozen commit: $FROZEN' in common
    for name in ('stream.sh', 'start_all.sh', 'score.sh'):
        assert 'check_start' in _read(name), name
    assert 'property_mini gardner_minichess yahtzee' in _read('start_all.sh')


def _git(at, *args):
    import subprocess
    return subprocess.run(('git', '-C', str(at), '-c', 'user.name=t', '-c', 'user.email=t@example.com') + args, check=True,
                          capture_output=True, text=True).stdout.strip()


def test_the_start_gate_passes_only_at_the_frozen_commit_and_its_declaration(tmp_path):
    """A commit cannot name itself, so before 2026-12-28 the gate could never pass once the declaration was a tracked file."""
    import subprocess
    code, declared = tmp_path / 'code', 'docs/paper-a/heldout-final-run.md'
    (code / 'docs/paper-a').mkdir(parents=True)
    (code / 'method.py').write_text('a = 1\n')
    (code / declared).write_text('Frozen commit: none\n')
    _git(tmp_path, 'init', '-q', str(code))
    _git(code, 'add', '-A')
    _git(code, 'commit', '-qm', 'frozen')
    frozen = _git(code, 'rev-parse', 'HEAD')

    def gate():
        got = subprocess.run(['bash', '-c', 'source %s/common.sh; check_start && echo PASSED' % HERE], capture_output=True, text=True,
                             env=dict(os.environ, R=str(tmp_path), FROZEN=frozen))
        return got.stdout.strip()
    assert 'does not name FROZEN' in gate()
    (code / declared).write_text('Frozen commit: %s\n' % frozen)
    assert 'local edits' in gate()
    _git(code, 'commit', '-qam', 'declared')
    assert gate() == 'PASSED' and gate() == 'PASSED'                # and again with its own output folder
    (tmp_path / 'out' / 'FROZEN').write_text('another\n')
    assert 'another frozen commit' in gate()
    (tmp_path / 'out' / 'FROZEN').unlink()
    (tmp_path / 'out' / 'disp_nim_lgref_v23.json').write_text('{}')
    assert 'nobody knows which commit' in gate()
    (tmp_path / 'out' / 'disp_nim_lgref_v23.json').unlink()
    (code / 'method.py').write_text('a = 2\n')
    _git(code, 'commit', '-qam', 'method changed')
    assert 'more than the declaration' in gate()


def _meaning_table():
    import importlib.util
    spec = importlib.util.spec_from_file_location('meaning_table', os.path.join(HERE, 'meaning_table.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_run_ends_with_the_rewordings_by_meaning():
    stream = _read('stream.sh')
    assert stream.index('lgref.bench.meaning_rewrites') > stream.index('game done')
    assert 'meaning_table.py' in _read('score.sh')


def test_the_table_by_meaning_names_what_is_missing():
    table = _meaning_table()

    def rows(game, v23, v22):
        score = {'lgref_v23': v23, 'lgref_v22': v22, 'lgref_v21_ra': .5, 'lgref_v2': 1.0}
        return [{'game': game, 'rewrite': 'fold_table', 'method': m, 'seed': 0, 'f1': f} for m, f in score.items()]
    records = [{'rows': rows('a', 1.0, .8) + [{'game': 'a', 'rewrite': 'named_not', 'why': 'nothing to do'}], 'seconds': {'a': 1}, 'failed': {}},
               {'rows': rows('b', .6, .8), 'seconds': {'b': 1}, 'failed': {}},
               {'rows': [], 'seconds': {}, 'failed': {'c': 'ValueError: x'}}]
    text = '\n'.join(table.report(records, ['a', 'b', 'c', 'd']))
    assert '| fold_table | 2 | 0.8000 | 0.8000 | 0.5000 | 1.0000 | 1/0/1 | 2/0/0 | 0/1/1 |' in text
    assert 'Games: 2 of 4.' in text and 'Pending: d' in text and 'Failed: c (ValueError: x)' in text
    records[0]['rows'].pop(0)
    with pytest.raises(ValueError):
        table.report(records, ['a', 'b'])


def _pretend_run(tmp_path, script, *args, **env):
    """Run a driver with a pretended project: its python prints two games' stages, and the memory guard only notes what it is given."""
    code, declared = tmp_path / 'code', 'docs/paper-a/heldout-final-run.md'
    (code / '.venv/bin').mkdir(parents=True)
    (code / 'docs/paper-a').mkdir(parents=True)
    (code / declared).write_text('x\n')
    _git(tmp_path, 'init', '-q', str(code))
    _git(code, 'add', '-A')
    _git(code, 'commit', '-qm', 'frozen')
    frozen = _git(code, 'rev-parse', 'HEAD')
    (code / declared).write_text('Frozen commit: %s\n' % frozen)
    _git(code, 'commit', '-qam', 'declared')
    fake = code / '.venv/bin/python'
    fake.write_text('#!/bin/bash\ncase "$*" in\n *run_stages*) echo "yahtzee removal equal_count snapshot"; echo "nim removal equal_count snapshot" ;;\n'
                    ' *heldout*) echo "property_mini gardner_minichess yahtzee pig_dice" ;;\n *) echo "nim checkers_8x8 kalah_mini" ;;\nesac\n')
    fake.chmod(0o755)
    (tmp_path / '.local/memguard').mkdir(parents=True)
    (tmp_path / '.local/memguard/memguard.py').write_text('import sys\nopen(%r, "a").write(" ".join(sys.argv[1:]) + "\\n")\n' % str(tmp_path / 'started'))
    got = subprocess.run(['bash', os.path.join(HERE, script), *args], capture_output=True, text=True, timeout=60,  # nosec B603 B607
                         env=dict(os.environ, R=str(tmp_path), FROZEN=frozen, HOME=str(tmp_path), **env))
    return got.stdout, (tmp_path / 'started').read_text() if (tmp_path / 'started').exists() else ''


@pytest.mark.parametrize('methods', ['', 'lgref_v23'])
def test_v1s_removals_that_never_end_are_not_started(tmp_path, methods):
    """Review 39: the equal-count step of yahtzee would have played them again, for ever, and the scorer would have waited."""
    _out, started = _pretend_run(tmp_path, 'stream.sh', 's', 'heldout', 'yahtzee', 'nim', **({'DISP_M': methods} if methods else {}))
    lines = [x.split(' -- ')[1] for x in started.splitlines()]
    status = (tmp_path / 'out/status_s').read_text()
    assert not [x for x in lines if 'yahtzee' in x and ('equal_count' in x or '--methods lgref ' in x)]
    assert [x for x in lines if 'nim' in x and 'equal_count' in x] and [x for x in lines if 'yahtzee' in x and '--methods lgref_v23 ' in x]
    assert bool([x for x in lines if 'nim' in x and '--methods lgref ' in x]) == (not methods)
    assert 'egc yahtzee left out' in status and status.splitlines()[-1] == 'ALLDONE'
    assert [x for x in lines if 'yahtzee' in x and 'v23_snapshot' in x] and [x for x in lines if 'yahtzee' in x and 'meaning_rewrites' in x]


def test_every_game_has_one_stream(tmp_path):
    out, _started = _pretend_run(tmp_path, 'start_all.sh')
    assert out.strip() == 'started: property_mini gardner_minichess yahtzee | heldout:  pig_dice | test:  nim kalah_mini | checkers_8x8'
