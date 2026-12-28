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
