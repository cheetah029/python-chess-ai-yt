"""The version numbering is a record, so it must point at real commits.

Issue #281. `docs/agent-versions.md` names a commit for every agent
build. A number that points at a mistyped or rebased-away SHA cannot be
checked out, so the build is lost while appearing documented.
"""

import os
import re
import subprocess

import pytest

REPO = os.path.join(os.path.dirname(__file__), '..', '..')
DOC = os.path.join(REPO, 'docs', 'agent-versions.md')

#: A short SHA as the doc writes them: exactly seven hex digits standing
#: alone. Weight-file hashes (16 digits) and vocabulary fingerprints
#: (8) are deliberately not matched.
SHORT_SHA = re.compile(r'(?<![0-9a-zA-Z_])[0-9a-f]{7}(?![0-9a-zA-Z_])')


def _text():
    with open(DOC) as handle:
        return handle.read()


def _git_available():
    try:
        subprocess.run(['git', '-C', REPO, 'rev-parse', 'HEAD'],
                       check=True, capture_output=True)
    except (OSError, subprocess.CalledProcessError):
        return False
    return True


@pytest.mark.skipif(not _git_available(), reason='needs a git checkout')
def test_every_sha_in_the_numbering_is_a_commit():
    missing = []
    for sha in sorted(set(SHORT_SHA.findall(_text()))):
        result = subprocess.run(
            ['git', '-C', REPO, 'cat-file', '-e', sha + '^{commit}'],
            capture_output=True)
        if result.returncode != 0:
            missing.append(sha)
    assert not missing, 'not commits in this repository: {}'.format(missing)


def test_each_major_version_has_exactly_one_representative():
    """The tables' columns are the representatives, so each major
    version needs one and only one, and the summary must name it."""
    text = _text()
    sections = re.split(r'^## (V\d+) ', text, flags=re.MULTILINE)
    majors = dict(zip(sections[1::2], sections[2::2]))
    assert sorted(majors) == ['V0', 'V1', 'V2', 'V3', 'V4', 'V5', 'V6',
                              'V7']
    for major, body in majors.items():
        rows = [line for line in body.splitlines()
                if line.startswith('| **{}.'.format(major))
                and 'Representative' in line]
        assert len(rows) == 1, '{} has {} representatives'.format(
            major, len(rows))
        sub = re.match(r'\| \*\*(V[\d.]+)\*\*', rows[0]).group(1)
        assert '| **{}** | {} '.format(major, sub) in text, (
            'the summary table does not name {} for {}'.format(sub, major))


TABLES = os.path.join(REPO, 'docs', 'experiments', 'version-win-rates.md')


def test_the_tables_play_each_column_as_its_representative():
    """A column labelled V4 but measured on an older V4 is a different
    player under the same name, which is the defect numbering prevents."""
    with open(TABLES) as handle:
        tables = handle.read()
    text = _text()
    columns = re.findall(r'^\| (V\d) \| (V[\d.]+) .*\| ([0-9a-f]{7}) \|$',
                         tables, flags=re.MULTILINE)
    assert [c[0] for c in columns] == ['V0', 'V1', 'V2', 'V3', 'V4',
                                       'V5', 'V6', 'V7']
    for major, sub, sha in columns:
        assert '| **{}** | {} ({})'.format(major, sub, sha) in text, (
            '{} is played as {} {} in the tables but the numbering '
            'disagrees'.format(major, sub, sha))


VERSIONS = ['V0', 'V1', 'V2', 'V3', 'V4', 'V5', 'V6', 'V7']
DEVELOPMENT = ['Royal Chess', 'm,n,k 3,3,3', 'm,n,k 5,5,4', 'm,n,k 13,13,5',
               'Krieg-TicTacToe / Krieg-m,n,k 3,3,3 (GDL-II)',
               'Kuhn poker (GDL-II)']
TEST = ['Nim', 'corridor', 'Krieg 5,5,4 (GDL-II)', "Leduc Hold'em (GDL-II)"]


def _baseline_tables():
    with open(TABLES) as handle:
        tables = handle.read()
    return re.findall(r'^## Table (\d) — baseline (V\d).*?\n\n(?:.*\n)*?'
                      r'(\| Game \|.*\n(?:\|.*\n)+)((?:\nNot listed:.*\n)?)', tables,
                      flags=re.MULTILINE)


def test_one_table_per_baseline_in_version_order():
    blocks = _baseline_tables()
    assert [(int(b[0]), b[1]) for b in blocks] == list(
        zip(range(1, 9), VERSIONS))


def test_columns_start_at_the_baseline_and_keep_the_diagonal():
    """#448: a column below the baseline only repeats an earlier table
    from the other side, so a baseline-Vk table has Vk and above."""
    for _number, baseline, table, _after in _baseline_tables():
        header = [cell.strip() for cell in
                  table.splitlines()[0].strip('|').split('|')]
        assert header == ['Game'] + VERSIONS[VERSIONS.index(baseline):]


def test_rows_sit_under_development_and_test_headings():
    for number, baseline, table, after in _baseline_tables():
        lines = table.strip().splitlines()[2:]
        names = [line.split('|')[1].strip() for line in lines]
        headings = [n for n in names if n.startswith('**')]
        assert set(headings) <= {'**Development games**',
                                 '**Test games**'}
        assert headings == sorted(headings), 'development comes first'
        group = None
        for line, name in zip(lines, names):
            if name.startswith('**'):
                group = DEVELOPMENT if 'Development' in name else TEST
                assert set(line.split('|')[2:-1]) <= {'', ' '}, (
                    'a heading row has empty cells')
                continue
            assert group is not None and name in group, (
                'Table {0}: {1!r} is not a {2} game'.format(
                    number, name,
                    'development' if group is DEVELOPMENT else 'test'))
        listed = [n for n in names if not n.startswith('**')]
        assert listed == [r for r in DEVELOPMENT + TEST if r in listed]
        if baseline == 'V0':
            assert listed == DEVELOPMENT + TEST
        else:
            assert 'Not listed:' in after, (
                'Table {0} leaves rows out without saying which'.format(
                    number))


def test_the_test_game_heading_replaces_the_gdl_label():
    """'(GDL)' only said what the test-game heading now says; '(GDL-II)'
    stays, because it marks hidden information."""
    with open(TABLES) as handle:
        tables = handle.read()
    assert not re.search(r'^\| [^|]*\(GDL\) \|', tables, flags=re.M)
    assert re.search(r'^\| corridor \|', tables, flags=re.M)
