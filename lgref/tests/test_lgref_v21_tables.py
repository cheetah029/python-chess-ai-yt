"""The V2.1 columns of the grouping-version tables (#453) change no
V2.0, V1, V0 or baseline cell: with the two V2.1 columns and the V2.1
comparison lines removed, every table equals the one published before
V2.1 (commit 73bc61c)."""

import os
import subprocess

import pytest

from lgref.bench import version_tables as vt

REPO = os.path.join(os.path.dirname(__file__), '..', '..')
DOC = os.path.join(REPO, 'docs', 'paper-a', 'grouping-version-tables.md')
BEFORE_V21 = '73bc61c'
V21_LABELS = ('V2.1', 'V0 (V2.1 shapes)')


def _published_before():
    try:
        return subprocess.run(
            ['git', '-C', REPO, 'show',
             '{}:docs/paper-a/grouping-version-tables.md'.format(
                 BEFORE_V21)],
            check=True, capture_output=True, text=True).stdout
    except (OSError, subprocess.CalledProcessError):
        pytest.skip('needs the git history')


def without_v21(text):
    """The tables part of `text` (from the first metric on) with the V2.1
    columns and comparison lines removed."""
    body = text[text.index('\n## Metric 1'):]
    out, drop = [], set()
    for line in body.split('\n'):
        if line.startswith('- V2.1 − '):
            continue
        if line.startswith('|'):
            cells = line.split('|')[1:-1]
            if cells and cells[0].strip() == 'game':
                drop = {i for i, c in enumerate(cells)
                        if c.strip() in V21_LABELS}
            line = '|' + '|'.join(c for i, c in enumerate(cells)
                                  if i not in drop) + '|'
            if set(line) <= set('|-'):
                line = '|---' * (line.count('|') - 1) + '|'
        out.append(line)
    return '\n'.join(out)


def test_v21_columns_change_no_other_cell():
    before = _published_before()
    with open(DOC) as handle:
        now = handle.read()
    assert 'V2.1' in now
    assert without_v21(now) == without_v21(before)


def test_v21_columns_show_v20_interventions_on_metrics_1_to_10():
    with open(DOC) as handle:
        now = handle.read()
    for metric in range(1, 11):
        start = now.index('## Metric {}:'.format(metric))
        section = now[start:now.index('\n## ', start + 1)]
        assert vt.SAME_INTERVENTIONS['lgref_v21_ra'] in section, metric
