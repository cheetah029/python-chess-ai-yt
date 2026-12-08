"""The Paper A export package (#488) is generated, never edited by hand,
and every number in it comes from a generated document.

Small hand-built cases pin the Markdown reading; the last tests rebuild
`exports/paper-a/` and fail if any committed output is stale.
"""

import importlib.util
import io
import os
import re
import zipfile

import pytest

REPO = os.path.join(os.path.dirname(__file__), '..', '..')
HERE = os.path.join(REPO, 'exports', 'paper-a')


def _load():
    spec = importlib.util.spec_from_file_location(
        'paper_a_export_build', os.path.join(HERE, 'build.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


build = _load()


# ---- reading Markdown, by hand ---------------------------------------------

def test_cells_keep_escaped_pipes():
    assert build.cells('| a | b \\| c | d |') == ['a', 'b \\| c', 'd']
    assert build.cells('| x |') == ['x']


def test_tables_of_records_headings_and_skips_code():
    text = '\n'.join([
        '# Top', '', '## Section', '', '| a | b |', '|---|---|',
        '| 1 | 2 |', '', '```', '| not | a table |', '```', '',
        '### Sub', '| c |', '|---|', '| 3 |', '', '## Other', '| d |'])
    found = build.tables_of(text)
    assert [h for h, _l in found] == [['Top', 'Section'],
                                      ['Top', 'Section', 'Sub'],
                                      ['Top', 'Other']]
    assert build.rows_of(found[0][1]) == [['a', 'b'], ['1', '2']]


def test_a_paragraph_starting_with_a_pipe_is_not_a_table():
    text = '\n'.join(['## M8', '', '|changed(R) - changed(A)|: the part.',
                      '', '| game | V1 |', '|---|---|', '| x | 1/2 |'])
    found = build.tables_of(text)
    assert len(found) == 1
    assert build.rows_of(found[0][1])[0] == ['game', 'V1']
    sections = build.vt_sections('## Metric 8: Shortfall\n\n' + text)
    assert build.rows_of(sections[0]['table'])[0] == ['game', 'V1']


def test_every_total_row_has_one_cell_per_metric(out):
    """Each method's row in a totals view has one value per metric
    (catches a definition line read as a table)."""
    text = out[build.PACKAGE].decode('utf-8')
    for block in re.findall(r'^(\| method \| M1 \|.*?)\n\n', text,
                            re.MULTILINE | re.DOTALL):
        lines = block.splitlines()
        width = len(build.cells(lines[0]))
        for line in lines[2:]:
            row = build.cells(line)
            assert len(row) == width, line[:60]
            assert re.match(r'^(V\d|lgref|[a-z_]+)', row[0]), row[0]


def test_slug():
    assert build.slug('Metric 10: `valid` rate (ownership)') == \
        'metric-10-valid-rate-ownership'
    assert build.slug('***') == 'table'


def test_vt_sections_and_lines_by_hand():
    text = '\n'.join([
        '## Metric 1: Exact', '', '| game | V1 | V2 |', '|---|---|---|',
        '| **dev total** | 0/2 | 1/2 |', '',
        '- **V2 − V1, dev**: wins / ties / losses over the 2 targeted '
        'rules: 1 / 1 / 0',
        '## Appendix: the delete-group procedure',
        '### Metric 1: Exact · delete-group', '| game | V1 |', '|---|---|',
        '| **dev total** | 0/2 |',
        '## Appendix: Superseded versions',
        '### Metric 1: Exact · V2.0', '| game | V2.0 |', '|---|---|',
        '| **dev total** | 1/2 |',
        '- V2 − V2.0, dev: wins / ties / losses over the 2 targeted '
        'rules: 0 / 2 / 0',
        '### Metric 1: Exact · delete-group · V2.0', '| game | V2.0 |'])
    sections = build.vt_sections(text)
    assert [(s['part'], s['procedure'], s['number'], s['title'])
            for s in sections] == [
        ('main', 'ownership', 1, 'Exact'),
        ('main', 'delete_group', 1, 'Exact'),
        ('superseded', 'ownership', 1, 'Exact'),
        ('superseded', 'delete_group', 1, 'Exact')]
    comparison, split, value, _rest = build.parse_line(
        sections[0]['lines'][0])
    assert (comparison, split, value) == ('V2 − V1', 'dev', '1 / 1 / 0')
    comparison, split, value, _rest = build.parse_line(
        sections[2]['lines'][0])
    assert (comparison, split, value) == ('V2 − V2.0', 'dev', '0 / 2 / 0')


def test_csv_strips_bold_and_quotes_commas():
    assert build.to_csv([['**a**', 'b, c']]) == 'a,"b, c"\n'


# ---- the committed package -------------------------------------------------

@pytest.fixture(scope='module')
def out():
    return build.build()


def test_the_package_is_what_the_builder_writes(out):
    assert build.stale(out) == [], (
        'regenerate: python3 exports/paper-a/build.py')


def test_the_build_is_deterministic(out):
    assert build.build() == out


def test_package_size_and_every_directive_expanded(out):
    text = out[build.PACKAGE].decode('utf-8')
    assert len(out[build.PACKAGE]) <= build.MAX_PACKAGE_BYTES
    assert not re.search(r'^@@', text, re.MULTILINE)


def test_every_table_cites_its_source(out):
    """A table copied into the package is followed by its source line;
    the package's own small tables cite theirs too."""
    text = out[build.PACKAGE].decode('utf-8')
    blocks = re.findall(r'((?:^\|.*\n)+)\n([^\n]*)', text, re.MULTILINE)
    assert len(blocks) > 40
    for table, after in blocks:
        assert after.startswith(('*Source:', 'Columns:', 'Values:')), \
            table.splitlines()[0]


def test_numbers_are_the_generated_documents(out):
    """Spot checks against the documents, not against literals."""
    text = out[build.PACKAGE].decode('utf-8')
    with open(os.path.join(build.PAPER, build.VT)) as handle:
        tables = handle.read()
    m1 = tables[tables.index('## Metric 1:'):tables.index('## Metric 2:')]
    for line in m1.splitlines():
        if line.startswith('| **test total**') or line.startswith(
                '| skirmish'):
            assert line in text
    for line in m1.splitlines():
        if line.startswith('- **V2 − V1, test**'):
            assert line.rsplit(': ', 1)[1] in text


def test_main_tables_never_show_the_superseded_build(out):
    text = out[build.PACKAGE].decode('utf-8')
    main = text[text.index('### 7.1'):text.index('### 7.2')]
    assert not re.search(r'^\| V2\.[01] \|', main, re.MULTILINE)
    appendix = text[text.index('## Appendix B.'):
                    text.index('## Appendix C.')]
    assert re.search(r'^\| V2\.0 \|', appendix, re.MULTILINE)
    assert re.search(r'^\| V2\.1 \|', appendix, re.MULTILINE)


def test_one_csv_per_table(out):
    names = [n for n in out if n.startswith(build.TABLES + os.sep)]
    assert len(names) == len(set(names)) > 100
    assert len([n for n in names if os.path.basename(n).startswith(
        'vt_') and n.endswith('.csv') and 'comparison' not in n]) \
        == len(build.vt_sections())


def test_the_zip_holds_everything(out):
    with zipfile.ZipFile(io.BytesIO(out[build.ZIP])) as archive:
        names = set(archive.namelist())
        assert 'paper-a/README.md' in names
        assert 'paper-a/' + build.PACKAGE in names
        for name in out:
            if name != build.ZIP:
                assert 'paper-a/' + name.replace(os.sep, '/') in names
                assert archive.read('paper-a/' + name.replace(
                    os.sep, '/')) == out[name]


def test_no_personal_data(out):
    """No e-mail address, home path or GitHub login in any output."""
    for name, data in out.items():
        if name == build.ZIP:
            continue
        text = data.decode('utf-8')
        assert not re.search(r'[\w.+-]+@[\w-]+\.[\w.]+', text), name
        assert '/Users/' not in text and '/home/' not in text, name
        assert 'cheetah' not in text.lower(), name


# ---- the decision switch (#488) ---------------------------------------

def test_if_blocks_follow_the_decisions():
    text = 'a\n@@if v22=refused\nb\n@@endif\nc\n@@if v22=v23\nd\n@@endif'
    assert build.select(text, {'v22': 'refused'}) == 'a\nb\nc'
    assert build.select(text, {'v22': 'v23'}) == 'a\nc\nd'
    with pytest.raises(ValueError):
        build.select('@@if x=1\n@@if x=2\n@@endif', {'x': 1})
    with pytest.raises(ValueError):
        build.select('@@if nope=1\n@@endif', {'x': 1})


def test_values_and_optional_tables_say_pending():
    out = build.expand('n = @@value d\n@@table_opt no-such-doc.md 1',
                       {}, {'d': None})
    assert out.startswith('n = **[PENDING: d]**')
    assert '**[PENDING: `docs/paper-a/no-such-doc.md`' in out
    assert build.expand('n = @@value d', {}, {'d': '7 / 1 / 2'}) == \
        'n = 7 / 1 / 2'


def test_the_package_states_the_framing_and_the_v22_decision(out):
    text = out[build.PACKAGE].decode('utf-8')
    chosen = build.decisions()
    assert 'Neither pool\nresult may be presented as a measure of grouping' \
        in text
    assert text.index('### 7.0') < text.index('### 7.1')
    if chosen['v22_first_check'] == 'shown':
        assert 'failed its declared\ndevelopment criterion R1' in text
    if chosen['representative'] is None:
        assert "V2's representative for Paper A: **[PENDING: " \
            'representative]**' in text
    if chosen['v22_homestead_d'] is None and \
            chosen['v22_first_check'] == 'shown':
        assert '**[PENDING: v22_homestead_d]**' in text
