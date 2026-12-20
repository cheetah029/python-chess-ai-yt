"""Build the Paper A export package (#488) from the repository's
generated documents. Never edit the outputs by hand.

    python exports/paper-a/build.py            # rebuild in place
    python exports/paper-a/build.py --check    # exit 1 if anything is stale

Outputs, next to this script:

- `PAPER_A_PACKAGE.md`: the narrative in `template.md`, with every
  `@@` directive replaced by tables copied from the generated documents
  (`docs/paper-a/...`), each followed by its source;
- `tables/*.csv`: every Markdown table of the Paper A results documents,
  one file per table, plus `vt_comparison_lines.csv`, every comparison
  line under the grouping-version tables;
- `paper-a-package.zip`: the package, README and CSVs, with fixed
  timestamps so that the same inputs give the same bytes.

Directives in `template.md` (each alone on its line):

- `@@table DOC N`: the N-th table (1-based; -1 is the last) of
  `docs/paper-a/DOC` (or `docs/DOC` when DOC starts with `../`),
  verbatim;
- `@@vt_totals PART PROCEDURE SET`: the total rows of every metric of
  the grouping-version tables, one row per column (method);
- `@@vt_table PART PROCEDURE N`: one whole grouping-version table;
- `@@vt_lines PART PROCEDURE`: that part's comparison lines;
- `@@csv_index`: where each source document's tables went;
- `@@if KEY=VALUE` ... `@@endif`: the lines between are kept only when
  `decisions.json` has KEY equal to VALUE (no nesting);
- `@@value KEY`: the value of KEY in `decisions.json`, or a PENDING marker
  when it is null;
- `@@table_opt DOC N`: as `@@table`, or a PENDING marker when DOC does not
  exist yet (`OPTIONAL`).

PART is `main` or `superseded`; PROCEDURE is `ownership` or
`delete_group`; SET is `dev` or `test`.
"""

import csv
import io
import os
import re
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..'))
PAPER = os.path.join(REPO, 'docs', 'paper-a')
TEMPLATE = os.path.join(HERE, 'template.md')
PACKAGE = 'PAPER_A_PACKAGE.md'
ZIP = 'paper-a-package.zip'
TABLES = 'tables'
VT = 'grouping-version-tables.md'

#: The documents whose tables are exported as CSV, in this order. The
#: grouping-version tables are exported apart, with explicit names.
SOURCES = (
    'protocol.md', 'methods.md', 'freeze.md', 'results-dev.md',
    'results-test.md', 'results-test-tables.md', 'results-logic.md',
    'results-postfreeze.md', 'results-random-draws.md', 'fixed-tables.md',
    'lgref-v2-proposal.md', 'lgref-v2-declaration.md', 'lgref-v2-freeze.md',
    'results-v2.md', 'lgref-v21-declaration.md', 'lgref-v21-freeze.md',
    'results-v21.md', 'results-v22.md', 'reference-coverage.md',
    '../lgref-versions.md',
)

#: Documents that do not exist yet when the package is first built (their
#: work is still running or unmerged). Their tables are exported when the
#: file exists; until then the package shows a PENDING marker.
OPTIONAL = ('results-displayed-removals.md', 'results-human-check.md')

#: The decisions the package depends on (`decisions.json`): which build
#: represents V2, what happened to V2.2, and values still being measured.
DECISIONS = os.path.join(HERE, 'decisions.json')

#: The package must stay readable in one upload.
MAX_PACKAGE_BYTES = 150 * 1024

#: A fixed timestamp for every zip entry (the zip format's epoch).
ZIP_TIME = (1980, 1, 1, 0, 0, 0)


# ---- reading Markdown ------------------------------------------------------

#: A table row starts with a pipe followed by a space, a dash or a colon
#: (the rule line). A paragraph such as "|changed(R) - changed(A)|: ..."
#: starts with a pipe too, and is not a table.
TABLE_ROW = re.compile(r'^\|[\s:-]')


def doc_path(name):
    return os.path.normpath(os.path.join(PAPER, name))


def read(name):
    with open(doc_path(name), encoding='utf-8') as handle:
        return handle.read()


def tables_of(text):
    """[(headings, [lines])]: every Markdown table, with the headings
    above it (outermost first)."""
    out, headings, current = [], [], None
    in_code = False
    for line in text.split('\n'):
        if line.startswith('```'):
            in_code = not in_code
        if in_code:
            continue
        heading = re.match(r'^(#{1,6}) (.*)$', line)
        if heading:
            level = len(heading.group(1))
            headings = headings[:level - 1] + [''] * (
                level - 1 - len(headings[:level - 1])) + [heading.group(2)]
        if TABLE_ROW.match(line):
            if current is None:
                current = (list(h for h in headings if h), [])
                out.append(current)
            current[1].append(line)
        else:
            current = None
    return out


def cells(line):
    """The cells of one table row, stripped."""
    body = line.strip()
    if body.startswith('|'):
        body = body[1:]
    if body.endswith('|'):
        body = body[:-1]
    parts, cell, escaped = [], '', False
    for char in body:
        if char == '\\' and not escaped:
            escaped = True
            cell += char
            continue
        if char == '|' and not escaped:
            parts.append(cell.strip())
            cell = ''
        else:
            cell += char
        escaped = False
    parts.append(cell.strip())
    return parts


def rows_of(lines):
    """The header and data rows of a table, without the rule line."""
    return [cells(line) for line in lines
            if not re.match(r'^\|[\s|:-]*\|?\s*$', line)]


def slug(text, limit=48):
    text = re.sub(r'`|\*', '', text.lower())
    text = re.sub(r'[^a-z0-9]+', '-', text).strip('-')
    return text[:limit].rstrip('-') or 'table'


# ---- the grouping-version tables ------------------------------------------

def vt_sections(text=None):
    """[{part, procedure, number, title, table, lines}] for every metric
    section of the grouping-version tables."""
    text = read(VT) if text is None else text
    part, procedure = 'main', 'ownership'
    out, section = [], None
    for line in text.split('\n'):
        if line.startswith('## Appendix: the delete-group procedure'):
            procedure = 'delete_group'
        elif line.startswith('## Appendix: Superseded versions'):
            part, procedure = 'superseded', 'ownership'
        heading = re.match(r'^#{2,3} Metric (\d+b?): (.*)$', line)
        if heading:
            title = heading.group(2)
            if part == 'superseded':
                procedure = ('delete_group' if ' · delete-group' in title
                             else 'ownership')
            title = re.sub(r' · (delete-group|V2\.0|superseded)', '', title)
            section = {'part': part, 'procedure': procedure,
                       'number': _metric_number(heading.group(1)),
                       'title': title,
                       'table': [], 'lines': []}
            out.append(section)
            continue
        if section is None:
            continue
        if TABLE_ROW.match(line):
            section['table'].append(line)
        elif line.startswith('- '):
            section['lines'].append(line[2:])
    return out


def parse_line(line):
    """(comparison, set, value) of one comparison line."""
    label, _sep, rest = line.partition(': ')
    label = label.replace('*', '')
    comparison, _c, split = label.rpartition(', ')
    value = line.rsplit(': ', 1)[1]
    return comparison, split, value, rest


def _metric_number(text):
    """A metric's number: an int, or a string such as '5b' for a metric
    numbered after the one before it so cited numbers stay (#594)."""
    return int(text) if text.isdigit() else text


def vt_csv_name(section):
    number = section['number']
    padded = ('{:02d}'.format(number) if isinstance(number, int)
              else '{:02d}{}'.format(int(number[:-1]), number[-1]))
    return 'vt_{}_{}_m{}_{}.csv'.format(
        section['part'], section['procedure'], padded,
        slug(section['title'], 40))


def find_sections(part, procedure):
    return [s for s in vt_sections()
            if s['part'] == part and s['procedure'] == procedure]


#: Long notes shortened in the totals view (the text above it says so).
SHORT = {'same interventions as V0 (V2 shapes)': 'same as V0 (V2 shapes)'}


def vt_totals(part, procedure, split):
    """One table: a row per column (method), a column per metric, each
    cell the metric's total row for the set."""
    sections = find_sections(part, procedure)
    label = '**{} total**'.format(split)
    methods, values = [], {}
    for section in sections:
        rows = rows_of(section['table'])
        header = rows[0]
        total = [r for r in rows if r[0] == label][0]
        for name, value in zip(header[1:], total[1:]):
            if name == '‖':
                continue
            if name not in methods:
                methods.append(name)
            values[(name, section['number'])] = SHORT.get(value, value)
    numbers = [s['number'] for s in sections]
    out = ['| method | ' + ' | '.join(
        'M{}'.format(n) for n in numbers) + ' |',
        '|---' * (len(numbers) + 1) + '|']
    for name in methods:
        out.append('| {} | '.format(name) + ' | '.join(
            values.get((name, n), '') for n in numbers) + ' |')
    key = '; '.join('M{} = {}'.format(s['number'], s['title'])
                    for s in sections)
    return '\n'.join(out) + '\n\nColumns: ' + key + '.'


def vt_table(part, procedure, number):
    section = [s for s in find_sections(part, procedure)
               if s['number'] == number][0]
    return '\n'.join(section['table'])


def vt_lines(part, procedure):
    out = ['| metric | set | comparison | value |', '|---|---|---|---|']
    for section in find_sections(part, procedure):
        for line in section['lines']:
            comparison, split, value, _rest = parse_line(line)
            out.append('| M{} | {} | {} | {} |'.format(
                section['number'], split, comparison, value))
    return '\n'.join(out) + LINES_KEY


#: What a comparison line's value means.
LINES_KEY = (
    '\n\nValues: for M1-M9, wins / ties / losses of the first column '
    'against the second over the targeted rules (a win is a smaller '
    'per-rule value; against a drawn null, the mean over its 30 draws); '
    'for M10-M12, the mean over games of the per-game difference, with a '
    '95% bootstrap interval over games in brackets.')


# ---- CSV -------------------------------------------------------------------

def to_csv(rows):
    handle = io.StringIO()
    writer = csv.writer(handle, lineterminator='\n')
    for row in rows:
        writer.writerow([re.sub(r'\*\*', '', c) for c in row])
    return handle.getvalue()


def csv_files():
    """{file name: CSV text} for every exported table."""
    files = {}
    for section in vt_sections():
        files[vt_csv_name(section)] = to_csv(rows_of(section['table']))
    lines = [['part', 'procedure', 'metric', 'metric_title', 'set',
              'comparison', 'value', 'line']]
    for section in vt_sections():
        for line in section['lines']:
            comparison, split, value, _rest = parse_line(line)
            lines.append([section['part'], section['procedure'],
                          section['number'], section['title'], split,
                          comparison, value, line.replace('*', '')])
    files['vt_comparison_lines.csv'] = to_csv([[str(c) for c in r]
                                              for r in lines])
    for source in SOURCES + tuple(
            o for o in OPTIONAL if os.path.exists(doc_path(o))):
        stem = os.path.basename(source)[:-3]
        for index, (headings, lines) in enumerate(
                tables_of(read(source)), start=1):
            name = '{}__{:02d}_{}.csv'.format(
                stem, index, slug(headings[-1] if headings else stem))
            files[name] = to_csv(rows_of(lines))
    return files


def csv_index(files):
    """Where each source table went, for the package's appendix."""
    for source in SOURCES + tuple(
            o for o in OPTIONAL if os.path.exists(doc_path(o))):
        stem = os.path.basename(source)[:-3]
        names = sorted(n for n in files if n.startswith(stem + '__'))
        yield source, names


# ---- the package ---------------------------------------------------------

def source_note(text):
    return '\n\n*Source: {}.*'.format(text)


def pending(what):
    return '**[PENDING: {}]**'.format(what)


def decisions():
    import json
    with open(DECISIONS) as handle:
        return json.load(handle)


def select(template, chosen):
    """The template with every `@@if KEY=VALUE` block kept or dropped."""
    out, keep = [], None
    for line in template.split('\n'):
        if line.startswith('@@if '):
            if keep is not None:
                raise ValueError('nested @@if: ' + line)
            key, _eq, value = line[5:].strip().partition('=')
            if key not in chosen:
                raise ValueError('unknown decision: ' + key)
            keep = str(chosen[key]) == value
            continue
        if line.strip() == '@@endif':
            if keep is None:
                raise ValueError('@@endif without @@if')
            keep = None
            continue
        if keep is not False:
            out.append(line)
    if keep is not None:
        raise ValueError('@@if without @@endif')
    return '\n'.join(out)


def expand(template, files, chosen=None):
    chosen = decisions() if chosen is None else chosen
    template = select(template, chosen)
    out = []
    for line in template.split('\n'):
        if '@@value ' in line:
            def value(match):
                got = chosen.get(match.group(1))
                return pending(match.group(1)) if got is None else str(got)
            line = re.sub(r'@@value (\w+)', value, line)
        words = line.split()
        if not words or not words[0].startswith('@@'):
            out.append(line)
            continue
        directive = words[0]
        if directive == '@@table_opt':
            if not os.path.exists(doc_path(words[1])):
                out.append(pending('`docs/paper-a/{}` is not written '
                                   'yet'.format(words[1])))
                continue
            directive = '@@table'
        if directive == '@@table':
            doc, number = words[1], int(words[2])
            found = tables_of(read(doc))
            if number < 0:
                number += len(found) + 1
            headings, lines = found[number - 1]
            stem = os.path.basename(doc)[:-3]
            name = '{}__{:02d}_{}.csv'.format(
                stem, number, slug(headings[-1] if headings else stem))
            if name not in files:
                raise ValueError('no CSV for ' + name)
            shown = doc.replace('../', 'docs/') if doc.startswith('../') \
                else 'docs/paper-a/' + doc
            out.append('\n'.join(lines) + source_note(
                '`{}`, table {} (under "{}"); CSV `tables/{}`'.format(
                    shown, number, headings[-1] if headings else '',
                    name)))
        elif directive == '@@vt_totals':
            part, procedure, split = words[1:4]
            out.append(vt_totals(part, procedure, split) + source_note(
                '`docs/paper-a/{}`, the "{} total" rows of every {} {} '
                'table; per-game rows in `tables/vt_{}_{}_m*.csv`'.format(
                    VT, split, part, procedure, part, procedure)))
        elif directive == '@@vt_table':
            part, procedure = words[1], words[2]
            number = _metric_number(words[3])
            section = [s for s in find_sections(part, procedure)
                       if s['number'] == number][0]
            out.append(vt_table(part, procedure, number) + source_note(
                '`docs/paper-a/{}`, Metric {} ({}, {}); CSV `tables/{}`'
                .format(VT, number, part, procedure, vt_csv_name(section))))
        elif directive == '@@vt_lines':
            part, procedure = words[1:3]
            out.append(vt_lines(part, procedure) + source_note(
                '`docs/paper-a/{}`, the lines under each {} {} table; '
                'also `tables/vt_comparison_lines.csv`'.format(
                    VT, part, procedure)))
        elif directive == '@@csv_index':
            for source, names in csv_index(files):
                shown = source.replace('../', 'docs/') \
                    if source.startswith('../') else 'docs/paper-a/' + source
                out.append('- `{}`: {} tables{}'.format(
                    shown, len(names),
                    (', `tables/{}` to `tables/{}`'.format(
                        names[0], names[-1]) if names else '')))
            out.append('- `docs/paper-a/{}`: one CSV per metric table, '
                       '`tables/vt_<part>_<procedure>_m<NN>_<metric>.csv`'
                       ' ({} files), and `tables/vt_comparison_lines.csv`'
                       .format(VT, len(vt_sections())))
        else:
            raise ValueError('unknown directive: ' + line)
    return '\n'.join(out)


def build():
    """{relative path: bytes} of every output."""
    files = csv_files()
    with open(TEMPLATE, encoding='utf-8') as handle:
        package = expand(handle.read(), files)
    if len(package.encode('utf-8')) > MAX_PACKAGE_BYTES:
        raise ValueError('{} is {} bytes, over the {} limit: move bulk '
                         'tables to tables/'.format(
                             PACKAGE, len(package.encode('utf-8')),
                             MAX_PACKAGE_BYTES))
    out = {PACKAGE: package.encode('utf-8')}
    with open(DECISIONS, 'rb') as handle:
        out['decisions.json'] = handle.read()
    for name, text in files.items():
        out[os.path.join(TABLES, name)] = text.encode('utf-8')
    with open(os.path.join(HERE, 'README.md'), 'rb') as handle:
        readme = handle.read()
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as archive:
        entries = [('README.md', readme)] + sorted(out.items())
        for name, data in entries:
            info = zipfile.ZipInfo('paper-a/' + name, ZIP_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, data)
    out[ZIP] = buffer.getvalue()
    return out


def stale(out):
    """The outputs whose file differs from `out`, and stray CSVs."""
    bad = []
    for name, data in out.items():
        if name == 'decisions.json':
            continue
        path = os.path.join(HERE, name)
        if not os.path.exists(path):
            bad.append(name)
            continue
        with open(path, 'rb') as handle:
            if handle.read() != data:
                bad.append(name)
    folder = os.path.join(HERE, TABLES)
    if os.path.isdir(folder):
        for name in os.listdir(folder):
            if os.path.join(TABLES, name) not in out:
                bad.append(os.path.join(TABLES, name))
    return sorted(bad)


def write(out):
    folder = os.path.join(HERE, TABLES)
    os.makedirs(folder, exist_ok=True)
    for name in os.listdir(folder):
        if os.path.join(TABLES, name) not in out:
            os.remove(os.path.join(folder, name))
    for name, data in out.items():
        if name == 'decisions.json':
            continue
        with open(os.path.join(HERE, name), 'wb') as handle:
            handle.write(data)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    out = build()
    if '--check' in argv:
        bad = stale(out)
        if bad:
            sys.stdout.write('stale: {}\n'.format(', '.join(bad)))
            return 1
        return 0
    write(out)
    sys.stdout.write('{}: {} bytes; {} CSV files; {}: {} bytes\n'.format(
        PACKAGE, len(out[PACKAGE]), sum(1 for n in out if
                                        n.startswith(TABLES)),
        ZIP, len(out[ZIP])))
    return 0


if __name__ == '__main__':
    sys.exit(main())
