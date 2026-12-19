"""The grouping-version tables after V2.1 became V2's representative
(#453, #456): no measured number moved.

- Every cell published before V2.1 (commit 73bc61c) is unchanged, read by
  (metric section, row, column), with the old "V2 (V2.0)" column now
  labelled "V2.0". The only text cell allowed to change is the
  budget-matched column's note on Metrics 11-12 ("not a grouping").
- Every comparison line published there keeps its value; on Metrics
  11-12 the old V2 lines are now V2.0's.
- The representative column "V2 (V2.1)" equals V2.0's cells on Metrics
  1-10 (the same interventions) and the V2.1 column published at
  fe9af9c on Metrics 11-12, and its comparison lines equal the V2.1
  lines published there.
"""

import os
import re
import subprocess

import pytest

REPO = os.path.join(os.path.dirname(__file__), '..', '..')
DOC = os.path.join(REPO, 'docs', 'paper-a', 'grouping-version-tables.md')
BEFORE_V21 = '73bc61c'
V21_BESIDE = 'fe9af9c'
GROUPING_METRICS = ('Metric 11:', 'Metric 12:')
#: The appendix heading suffix: ' · V2.0' before #517, ' · superseded'
#: since V2.1 joined V2.0 there.
SUPERSEDED_SUFFIXES = (' · V2.0', ' · superseded')


def _published(commit):
    try:
        return subprocess.run(
            ['git', '-C', REPO, 'show',
             '{}:docs/paper-a/grouping-version-tables.md'.format(commit)],
            check=True, capture_output=True, text=True).stdout
    except (OSError, subprocess.CalledProcessError):
        pytest.skip('needs the git history')


def _now():
    with open(DOC) as handle:
        return handle.read()


def parse(text):
    """({(section, row, column): cell}, {(section, line label): value})
    for every table and comparison line from Metric 1 on. Since #485
    V2.0's cells and lines are in the appendix "Superseded versions";
    they are read under the metric's own section name."""
    cells, lines = {}, {}
    section, header = None, None
    for raw in text[text.index('\n## Metric 1'):].split('\n'):
        heading = re.match(r'^#{2,3} (Metric \d+b?:.*)$', raw)
        if heading:
            # The appendix "Superseded versions" (#485) holds V2.0's
            # column and lines: read them as the metric's own section.
            section, header = heading.group(1), None
            for suffix in SUPERSEDED_SUFFIXES:
                if section.endswith(suffix):
                    section = section[:-len(suffix)]
            continue
        if not raw.strip():
            header = None
        elif raw.startswith('|'):
            parts = [c.strip() for c in raw.split('|')[1:-1]]
            if parts[0] == 'game':
                header = parts
            elif header and not set(raw) <= set('|-'):
                for col, cell in zip(header[1:], parts[1:]):
                    cells[(section, parts[0], col)] = cell
        elif raw.startswith('- ') and section:
            label, _sep, value = raw[2:].partition(': ')
            # the value is the last ': '-separated part (the numbers)
            lines[(section, label.strip('*'))] = raw.rsplit(': ', 1)[1]
    return cells, lines


def _grouping(section):
    return section.startswith(GROUPING_METRICS)


def test_every_cell_published_before_v21_is_unchanged():
    old_cells, old_lines = parse(_published(BEFORE_V21))
    cells, lines = parse(_now())
    rename = {'V2 (V2.0)': 'V2.0'}
    checked = 0
    for (section, row, col), cell in old_cells.items():
        new = cells[(section, row, rename.get(col, col))]
        if col == 'V2 top-k' and cell == 'same grouping as V2':
            assert new == 'not a grouping'
            continue
        assert new == cell, (section, row, col)
        checked += 1
    assert checked > 5000
    for (section, label), value in old_lines.items():
        # V2 meant V2.0 then; V2.0's lines are in the appendix
        # "Superseded versions" (#485, #517) for every metric.
        label = label.replace('V2 − V1', 'V2.0 − V1').replace(
            'V2 − V0 (V2 shapes)', 'V2.0 − V0 (V2 shapes)')
        assert lines[(section, label)] == value, (section, label)


def test_v21_column_is_kept_in_the_appendix():
    """V2.1 represented V2 from 2026-12-01 to 2026-12-07 (#456); since
    #517 its column and lines are in the appendix "Superseded
    versions", unchanged."""
    published, published_lines = parse(_published(V21_BESIDE))
    cells, lines = parse(_now())
    rows = {(s, r) for s, r, c in cells if c == 'V2.1'}
    assert rows
    for section, row in rows:
        new = cells[(section, row, 'V2.1')]
        if _grouping(section):
            assert new == published[(section, row, 'V2.1')], (section, row)
        else:
            # Metrics 1-10 and the valid rate: V2.0's interventions
            assert new == cells[(section, row, 'V2.0')], (section, row)
    checked = 0
    for (section, label), value in published_lines.items():
        if label.startswith('V2.1 − V1'):
            assert lines[(section, label)] == value
            checked += 1
        if label.startswith('V2.1 − V2,'):
            assert lines[(section, label.replace(
                'V2.1 − V2,', 'V2.1 − V2.0,'))] == value
            checked += 1
    assert checked >= 8
