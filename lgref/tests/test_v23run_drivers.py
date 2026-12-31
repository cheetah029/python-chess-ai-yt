"""The drivers of V2.3's test and held-out runs (tools/plan/v23run, #644): valid bash, every stage word that
lgref.bench.run_stages prints has a branch in stream.sh, and the runs start only at the frozen commit."""

import os
import re
import shutil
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
    assert 'monopoly property_mini gardner_minichess yahtzee' in _read('start_all.sh')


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
    shutil.copytree(HERE, code / 'scripts')
    (code / declared).write_text('Frozen commit: none\n')
    _git(tmp_path, 'init', '-q', str(code))
    _git(code, 'add', '-A')
    _git(code, 'commit', '-qm', 'frozen')
    frozen = _git(code, 'rev-parse', 'HEAD')

    def gate():
        got = subprocess.run(['bash', '-c', 'source %s/common.sh; check_start && echo PASSED' % (code / 'scripts')], capture_output=True, text=True,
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
    records = [{'rows': rows('a', 1.0, .8) + [{'game': 'a', 'rewrite': 'named_not', 'why': 'nothing to do'}], 'seconds': {'a': 1}, 'failed': {}, 'commits': {'a': 'abc'}},
               {'rows': rows('b', .6, .8), 'seconds': {'b': 1}, 'failed': {}},
               {'rows': [], 'seconds': {}, 'failed': {'c': 'ValueError: x'}}]
    text = '\n'.join(table.report(records, ['a', 'b', 'c', 'd']))
    assert '| fold_table | 2 | 0.8000 | 0.8000 | 0.5000 | 1.0000 | 1/0/1 | 2/0/0 | 0/1/1 |' in text
    assert 'Games: 2 of 4.' in text and 'Not possible: named_not in a' in text and 'Pending: d' in text and 'Failed: c (ValueError: x)' in text
    assert 'Commit: abc, unknown' in text
    records[0]['rows'].pop(0)
    with pytest.raises(ValueError):
        table.report(records, ['a', 'b'])


def _pretend_run(tmp_path, script, *args, **env):
    """Run a driver with a pretended project: its python prints two games' stages, and the memory guard only notes what it is given."""
    code, declared = tmp_path / 'code', 'docs/paper-a/heldout-final-run.md'
    (code / '.venv/bin').mkdir(parents=True)
    (code / 'docs/paper-a').mkdir(parents=True)
    (code / declared).write_text('x\n')
    shutil.copytree(HERE, code / 'scripts')
    _git(tmp_path, 'init', '-q', str(code))
    _git(code, 'add', '-A')
    _git(code, 'commit', '-qm', 'frozen')
    frozen = _git(code, 'rev-parse', 'HEAD')
    (code / declared).write_text('Frozen commit: %s\n' % frozen)
    _git(code, 'commit', '-qam', 'declared')
    fake = code / '.venv/bin/python'
    fake.write_text('#!/bin/bash\ncase "$*" in\n *run_stages*) echo "yahtzee removal equal_count snapshot"; echo "monopoly invariance:all snapshot"; echo "nim removal equal_count snapshot" ;;\n'
                    ' *heldout*) echo "property_mini gardner_minichess yahtzee pig_dice monopoly" ;;\n *) echo "nim checkers_8x8 kalah_mini" ;;\nesac\n')
    fake.chmod(0o755)
    (tmp_path / '.local/memguard').mkdir(parents=True)
    (tmp_path / '.local/memguard/memguard.py').write_text(
        'import os, sys\nline = " ".join(sys.argv[1:]) + "\\n"\nold = open(%r).read() if os.path.exists(%r) else ""\nopen(%r, "a").write(line)\n'
        'sys.exit(1 if os.environ.get("FAILS", "-") in line and line not in old else 0)\n' % ((str(tmp_path / 'started'),) * 3))
    got = subprocess.run(['bash', str(code / 'scripts' / script), *args], capture_output=True, text=True, timeout=60,  # nosec B603 B607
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
    assert out.strip() == 'started: monopoly property_mini gardner_minichess yahtzee | heldout:  pig_dice | test:  nim kalah_mini | checkers_8x8'


def test_a_step_that_failed_is_tried_once_more_and_nothing_else(tmp_path):
    _out, started = _pretend_run(tmp_path, 'stream.sh', 's', 'heldout', 'nim', FAILS='equal_count')
    lines = started.splitlines()
    assert len([x for x in lines if 'equal_count' in x]) == 2 and len([x for x in lines if 'v23_snapshot' in x]) == 1
    status = (tmp_path / 'out/status_s').read_text().splitlines()
    assert status[-1] == 'ALLDONE' and 'again: the steps that failed' in status and not list((tmp_path / 'out').glob('lock_*'))


def test_the_same_stream_does_not_run_twice(tmp_path):
    (tmp_path / 'out').mkdir()
    (tmp_path / 'out/lock_s').write_text('%d\n' % os.getpid())                     # a program that runs: this one
    out, started = _pretend_run(tmp_path, 'stream.sh', 's', 'heldout', 'nim')
    assert 'nobody knows which commit' in out and not started                      # a lock without the run's own mark


def test_a_lock_left_behind_does_not_hold_a_stream_up(tmp_path):
    script = 'source %s/common.sh; mkdir -p $OUT; echo %s > $OUT/lock_s; one_only s; echo WENT ON'
    run = lambda pid: subprocess.run(['bash', '-c', script % (HERE, pid)], capture_output=True, text=True,  # nosec B603 B607
                                     env=dict(os.environ, R=str(tmp_path), FROZEN='x')).stdout
    assert 'WENT ON' in run(99999999) and 'is running already' in run(os.getpid()) and 'WENT ON' not in run(os.getpid())


def _records():
    import importlib.util
    spec = importlib.util.spec_from_file_location('records', os.path.join(HERE, 'records.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_older_records_are_gathered_and_what_lacks_is_named(tmp_path, monkeypatch, capsys):
    import json
    records = _records()
    monkeypatch.setattr(records, '_games', lambda: {'test': ['yahtzee', 'nim'], 'heldout': []})
    monkeypatch.setattr('lgref.bench.final_verdict.exp1_games', lambda split: ('nim',) if split == 'test' else ())
    dirs = [tmp_path / x for x in ('out', 'played', 'extra', 'first')]
    for d in dirs[1:]:
        d.mkdir()
    for g in ('yahtzee', 'nim'):
        for m in records.OLDER + (records.OURS,):
            (dirs[1] / ('disp_%s_%s.json' % (g, m))).write_text(g + m)
            (dirs[2 if m == records.K12 else 1] / ('exp1_%s_%s.json' % (g, m))).write_text(g + m)
    (dirs[1] / 'inv_older_nim_lgref_v22.json').write_text('a')
    (dirs[1] / 'inv23_nim.json').write_text('ours')
    (dirs[2] / 'inv4_nim_lgref_v22.json').write_text('b')
    rows = lambda ms: json.dumps({'rows': [{'method': m, 'game': 'nim', 'f1': 1} for m in ms]})
    (dirs[3] / 'exp2_nim.json').write_text(rows((*records.OLDER[:-1], records.OURS, records.RANDOM)))
    with pytest.raises(SystemExit):                                               # no commit named (review 41)
        records.older(*map(str, dirs))
    monkeypatch.setenv('FROZEN', 'a' * 40)
    assert records.older(*map(str, dirs)) == 0
    assert (dirs[0] / 'FROZEN').read_text() == 'a' * 40 + '\n'                      # so that `check_start` accepts the filled folder
    said, names = capsys.readouterr().out, {p.name for p in dirs[0].iterdir()}
    assert 'lacking: exp2older_yahtzee.json' in said
    assert 'disp_yahtzee_lgref.json' not in names and 'disp_yahtzee_lgref_v2.json' in names and 'disp_nim_lgref.json' in names
    assert not {n for n in names if n.endswith('lgref_v23.json') or n == 'inv23_nim.json' or 'exp1_yahtzee' in n or n == 'exp1_nim_lgref_v2.json'}
    assert {'inv_older_nim_lgref_v22.json', 'inv4_nim_lgref_v22.json', 'exp1_nim_lgref_v23_c3f12k.json', 'exp2older_nim.json'} <= names
    assert records.older(*map(str, dirs)) == 0                                    # again: nothing changes
    (dirs[1] / 'disp_nim_lgref.json').write_text('another')
    with pytest.raises(SystemExit):
        records.older(*map(str, dirs))
    # Experiment 2: the first freeze's lgref_v23 is 12k; V2.3 comes from its own file only
    assert records.experiment2(str(dirs[0]), 'nim') is None
    (dirs[0] / 'exp2n_nim.json').write_text(rows((records.OURS, records.RANDOM)))
    got = [r['method'] for r in records.experiment2(str(dirs[0]), 'nim')]
    assert sorted(got) == sorted((*records.OLDER, records.OURS, records.RANDOM))


def test_the_older_records_go_only_to_the_folder_of_their_freeze(tmp_path):
    claim, one, two = _records().claim, 'a' * 40, 'b' * 40
    claim(str(tmp_path), one)
    claim(str(tmp_path), one)
    with pytest.raises(SystemExit):
        claim(str(tmp_path), two)
    (tmp_path / 'FROZEN').unlink()
    (tmp_path / 'disp_nim_lgref.json').write_text('{}')
    with pytest.raises(SystemExit):
        claim(str(tmp_path), one)
    got = subprocess.run(['bash', '-c', 'grep "OUT/FROZEN" %s/common.sh' % HERE], capture_output=True, text=True)  # nosec B603 B607
    assert 'nobody knows which commit' in got.stdout                               # the same file that `check_start` reads


def test_a_stopped_stream_keeps_its_lock_until_its_job_has_ended(tmp_path):
    """Else a second stream starts the same step beside it (review 41)."""
    import signal
    import time
    script = 'source %s/common.sh; mkdir -p $OUT; one_only s; touch $OUT/began; bash -c "sleep 2; touch $OUT/job_ended"; echo WENT ON' % HERE
    run = subprocess.Popen(['bash', '-c', script], stdout=subprocess.PIPE, text=True,  # nosec B603 B607
                           env=dict(os.environ, R=str(tmp_path), FROZEN='x'))
    out = tmp_path / 'out'
    while not (out / 'began').exists():
        time.sleep(.02)
    run.send_signal(signal.SIGTERM)
    time.sleep(.5)
    assert (out / 'lock_s').exists() and not (out / 'job_ended').exists()
    said = run.communicate(timeout=30)[0]
    assert run.returncode == 143 and 'WENT ON' not in said and (out / 'job_ended').exists() and not (out / 'lock_s').exists()


def test_missing_records_beside_the_verdict_are_named(tmp_path, monkeypatch, capsys):
    records = _records()
    monkeypatch.setattr(records, '_games', lambda: {'test': ['nim'], 'heldout': []})
    (tmp_path / 'snap_nim.json').write_text('{}')
    assert records.beside(str(tmp_path), str(tmp_path)) == 0
    said = capsys.readouterr().out
    assert 'Experiment 2 of nim' in said and 'the rewordings by meaning of nim' in said and 'snapshot' not in said
    assert 'Games: 0 of 1.' in (tmp_path / 'exp2_test.md').read_text()


def test_monopolys_rewordings_run_in_parts_that_are_all_of_them(tmp_path):
    _out, started = _pretend_run(tmp_path, 'stream.sh', 's', 'heldout', 'monopoly', INV_M='lgref_v23', INV_NAME='inv23', FAILS='inv23_monopoly_2')
    lines = [x for x in started.splitlines() if 'invariance' in x]
    parts = [x.split('--rewrites ')[1].split()[0] for x in lines]
    names = re.search(r'^ALL=(.*)$', _read('common.sh'), re.M).group(1).split(',')
    assert len(lines) == 5 and sorted(','.join(set(parts)).split(',')) == sorted(names)      # the second part once more
    assert (tmp_path / 'out/status_s').read_text().splitlines()[-1] == 'ALLDONE'


def test_rewordings_in_parts_are_joined(tmp_path):
    import json
    import sys
    (tmp_path / 'out').mkdir()
    head = subprocess.run(['git', 'rev-parse', 'HEAD'], capture_output=True, text=True, cwd=HERE).stdout.strip()  # nosec B603 B607
    for k, name in ((1, 'inline'), (2, 'extract')):
        rows = [{'method': 'lgref_v23', 'rewrite': name, 'seed': s, 'f1': 1.0} for s in range(5)]
        (tmp_path / ('out/inv23_monopoly_%d.json' % k)).write_text(json.dumps({'rows': rows, 'commit': head}))
    subprocess.run([sys.executable, os.path.join(HERE, 'merge_rewordings.py'), str(tmp_path / 'out'), str(tmp_path), 'monopoly'], check=True, cwd=HERE,  # nosec B603
                   capture_output=True)
    got = json.loads((tmp_path / 'out/inv_monopoly.json').read_text())
    assert len(got['rows']) == 10 and {r['rewrite'] for r in got['rows']} == {'inline', 'extract'}
