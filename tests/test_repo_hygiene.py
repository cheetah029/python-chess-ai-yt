"""The repository never tracks a virtualenv (#620).

Merge commit efaa745 tracked `.venv` as a symlink into an agent's clone.
A fast-forward pull then replaced the checkout's real virtualenv with that
broken link, and every suite chain (which links `.venv` into its clone)
stopped. These tests keep any virtualenv path out of the index.
"""
import os
import subprocess

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VENV_NAMES = ('.venv', 'venv')


def _tracked():
    try:
        out = subprocess.run(['git', 'ls-files', '-z'], cwd=ROOT,
                             capture_output=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        pytest.skip('not a git checkout')
    return [p for p in out.decode().split('\0') if p]


def is_venv_path(path):
    return any(part in VENV_NAMES for part in path.split('/'))


def test_is_venv_path_on_hand_built_cases():
    assert is_venv_path('.venv')
    assert is_venv_path('.venv/bin/python')
    assert is_venv_path('tools/venv/lib/x.py')
    assert not is_venv_path('docs/venvs.md')
    assert not is_venv_path('src/my.venv.py')


def test_no_virtualenv_path_is_tracked():
    tracked = [p for p in _tracked() if is_venv_path(p)]
    assert not tracked, tracked


def test_gitignore_lists_the_project_venv():
    with open(os.path.join(ROOT, '.gitignore')) as handle:
        lines = {line.strip() for line in handle}
    assert '.venv' in lines and '.venv/' in lines
