"""The grouping-version tables (#410) are generated from the saved runs,
and each cell means what the header says.

Small hand-built cases pin the comparison rules; the last tests
regenerate `docs/paper-a/grouping-version-tables.md` from the runs and
check it against the file, and against `docs/lgref-versions.md`.
"""

import os
import re

import pytest

from lgref.bench import version_tables as vt

REPO = os.path.join(os.path.dirname(__file__), '..', '..')
DOC = os.path.join(REPO, 'docs', 'paper-a', 'grouping-version-tables.md')
VERSIONS_DOC = os.path.join(REPO, 'docs', 'lgref-versions.md')

M = vt.MISSING


def _key(row):
    return (row['game'], row['procedure'], row['group'])


# ---- the comparison rules, on hand-built values ----------------------------

def test_smaller_wins_and_equal_ties():
    assert vt.outcome(0, 5) == 1
    assert vt.outcome(5, 0) == -1
    assert vt.outcome(3, 3) == 0


def test_a_missing_ablation_loses_to_any_value_and_ties_with_missing():
    assert vt.outcome(10 ** 9, M) == 1
    assert vt.outcome(M, 0) == -1
    assert vt.outcome(M, M) == 0


def test_wins_ties_losses_over_rules():
    col = [{'a': 0, 'b': 4, 'c': M, 'd': 2}]
    base = [{'a': 3, 'b': 4, 'c': 1, 'd': M}]
    assert vt.wins_ties_losses(col, base, ['a', 'b', 'c', 'd']) == (
        2.0, 1.0, 1.0)
    assert vt.wins_ties_losses(col, base, ['a']) == (1.0, 0.0, 0.0)


def test_against_draws_the_cell_is_the_mean_over_draws():
    col = [{'r': 1, 's': 1}]
    draws = [{'r': 0, 's': 0}, {'r': 2, 's': 2}, {'r': 1, 's': 5}]
    # draw 0: 0 W, 0 T, 2 L; draw 1: 2 W; draw 2: 1 T, 1 W
    assert vt.wins_ties_losses(col, draws, ['r', 's']) == pytest.approx(
        (1.0, 1.0 / 3, 2.0 / 3))


def test_difference_interval():
    mean, low, high = vt.difference_interval([1, 1, 1, 1], [0, 0, 0, 0])
    assert (mean, low, high) == (1.0, 1.0, 1.0)
    mean, low, high = vt.difference_interval([1, 0, 1, 0], [0, 0, 0, 0])
    assert mean == 0.5 and 0.0 <= low <= 0.5 <= high <= 1.0
    assert vt.difference_interval([], [1]) == (None, None, None)
    assert vt.difference_interval([0.75], [0.25]) == (0.5, None, None)
    # deterministic for a fixed seed
    a = vt.difference_interval([0.1, 0.9, 0.4], [0.3, 0.2])
    assert a == vt.difference_interval([0.1, 0.9, 0.4], [0.3, 0.2])


def test_columns_versions_first_then_the_others():
    cols = vt.columns()
    methods = [m for _l, m, _g in cols]
    versions = ['random_matched', 'lgref', 'lgref_v22',
                'lgref_v2_top_k', 'random_matched_v2', 'random_matched_v22']
    k = len(versions)
    assert methods[:k] == versions
    assert methods[k:] == ([m for m, _ in vt.VARIANTS]
                           + list(vt.BASELINES))
    groups = [g for _l, _m, g in cols]
    assert groups == ['version'] * k + ['other'] * (len(cols) - k)
    header = vt._header(cols)
    assert header.count(vt.SEPARATOR) == 1
    assert header.index(vt.SEPARATOR) == k


def test_superseded_builds_are_never_main_columns():
    """#485, #517: V2.0 and V2.1 are in the appendix "Superseded
    versions" only; V2.2 represents V2."""
    superseded = {m for m, _l, _n in vt.SUPERSEDED}
    assert superseded == {'lgref_v2', 'lgref_v21_ra'}
    main = vt.columns()
    assert not superseded & {m for _l, m, _g in main}
    assert not {'V2.0', 'V2.1'} & {label for label, _m, _g in main}
    cols = vt.columns(superseded=True)
    assert [m for _l, m, _g in cols] == [
        'lgref', 'lgref_v22', 'lgref_v2', 'lgref_v21_ra']
    assert [label for label, _m, _g in cols] == [
        'V1 (V1.8)', 'V2 (V2.2)', 'V2.0', 'V2.1']
    assert vt.SEPARATOR not in vt._header(cols)


def test_own_value_by_hand():
    values = {('g', 'a'): 0, ('g', 'b'): 3, ('g', 'c'): M, ('g', 'd'): 0}
    rules = list(values)
    assert vt.own_value(values, rules, 'zero') == (2, 4)
    assert vt.own_value(values, rules, 'positive') == (1, 3)
    assert vt.own_value(values, rules, 'mean') == (1.0, 3)
    assert vt.own_value({('g', 'a'): M}, [('g', 'a')], 'mean') == (None, 0)


def test_count_cells_by_hand():
    assert vt._fmt_count([], 'zero') == vt.PENDING
    assert vt._fmt_count([(3, 5)], 'zero') == '3/5'
    assert vt._fmt_count([(1.5, 4)], 'mean') == '1.50 (4)'
    assert vt._fmt_count([(None, 0)], 'mean') == 'n/a (0)'
    # draws: the mean with an interval over draws
    got = vt._fmt_count([(0, 5), (1, 5), (2, 5)], 'zero')
    assert got.startswith('1.00 [') and got.endswith(']/5')
    assert vt._fmt_count([(1, 4), (1, 4)], 'positive') == '1.00 [1.00, ' \
        '1.00]/4.0'


def test_count_metric_values_on_a_hand_built_ablation():
    ab = {'exactness': 7, 'collateral': 2, 'shortfall': 5,
          'rules_broken': ['x', 'y'],
          'exactness_by_kind': {'legal': 3, 'terminal': 1, 'goal': 1,
                                'next': 1, 'sees': 1}}
    trace = {'legal_differences': 4, 'terminal_differences': 1,
             'goal_differences': 2}
    got = {key: fn(ab, trace) for key, _t, _d, fn, _c in vt.COUNT_METRICS}
    assert got == {'exact': 7, 'legal': 3, 'terminal': 1, 'goal': 1,
                   'next': 1, 'sees': 1, 'breakage': 1, 'fragility': 2,
                   'shortfall': 5, 'playout': 7}
    # the five kinds add up to exactness (percepts since #565, #594)
    assert sum(got[k] for k in ('legal', 'terminal', 'goal', 'next',
                                'sees')) == got['exact']
    # a record made before #565 has no percept part: 0
    old = dict(ab, exactness_by_kind={'legal': 3})
    assert dict((m[0], m[3]) for m in vt.COUNT_METRICS)['sees'](
        old, trace) == 0
    playout = dict((m[0], m[3]) for m in vt.COUNT_METRICS)['playout']
    assert playout(ab, None) is None


# ---- on the saved runs -----------------------------------------------------

@pytest.fixture(scope='module')
def data():
    return {split: vt.load(split=split) for split in vt.SPLITS}


def test_v0_has_thirty_draws_and_draw_0_is_the_published_single_draw(
        data):
    import json
    for split in vt.SPLITS:
        assert data[split]['n_draws'] == 30
        with open(os.path.join(vt.RUNS, 'exp1_{}.json'.format(split))) as h:
            single = [r for r in json.load(h)['rows']
                      if r['method'] == 'random_matched']
        draw0 = data[split]['exp1']['random_matched'][0]

        def strip(rows):
            # Timing differs between runs. So do the last digit of the
            # scatter entropy and how an invalid reason prints a state;
            # neither is scored. Validity itself is compared.
            return sorted(repr({k: v for k, v in sorted(r.items())
                                if k not in ('draw', 'seconds', 'scatter',
                                             'invalid_reason')})
                          for r in rows)
        assert strip(draw0) == strip(single)
        for a, b in zip(sorted(draw0, key=_key), sorted(single, key=_key)):
            for field, x in (a['scatter'] or {}).items():
                assert x == pytest.approx(b['scatter'][field], rel=1e-12)


def test_draw_0_play_outs_equal_the_published_ones(data):
    """The draw-aware trace runner rebuilds each draw's grouping; on draw
    0 it must give the rows the single-draw runner gave."""
    import json
    for split in vt.SPLITS:
        with open(os.path.join(vt.RUNS,
                               'traces_{}.json'.format(split))) as h:
            single = [r for r in json.load(h)['rows']
                      if r['method'] == 'random_matched']
        drawn = [{k: v for k, v in r.items() if k != 'draw'}
                 for r in data[split]['traces'][('random_matched', 0)]]
        assert sorted(map(repr, drawn)) == sorted(map(repr, single))
        draws = {d for m, d in data[split]['traces'] if m == 'random_matched'}
        assert draws == set(range(30))


def test_exact_counts_agree_with_the_published_summary(data):
    """The per-rule values reproduce report.ablation_summary's exact
    counts, so the tables score the ablations the results docs score."""
    from lgref.bench import report
    for split in vt.SPLITS:
        d = data[split]
        for procedure, _label in vt.PROCEDURES:
            for method in ('lgref', 'singletons', 'link_communities'):
                values = vt.rule_values(d, method, procedure, 'exact')[0]
                record = {'rows': d['exp1'][method][0], 'games': d['games'],
                          'setup': d['setup']}
                cell = report.ablation_summary(record, procedure)[method]
                assert sum(v == 0 for v in values.values()) == cell['exact']
                assert sum(v is not M for v in values.values()) \
                    == cell['n_found']


def test_v0_exact_mean_matches_the_draws_summary(data):
    from lgref.bench import report
    for split in vt.SPLITS:
        d = data[split]
        per = vt.rule_values(d, 'random_matched', 'ownership', 'exact')
        counts = [sum(v == 0 for v in cell.values()) for cell in per]
        record = {'rows': [r for rows in d['exp1']['random_matched']
                           for r in rows],
                  'games': d['games'], 'setup': d['setup']}
        assert counts == report.draws_summary(record, 'ownership')[0]


def test_valid_rate_units_match_the_intervention_summary(data):
    from lgref.bench import report
    d = data['test']
    record = {'rows': d['exp1']['lgref'][0], 'games': d['games'],
              'setup': d['setup']}
    summary = report.intervention_summary(record, 'ownership')
    for (game, method), cell in summary.items():
        got = vt.units(d, method, 'valid', 'ownership', game)
        assert (len(got), sum(got)) == (cell['attempted'], cell['valid'])


def test_the_doc_is_what_the_generator_writes():
    with open(DOC) as handle:
        assert handle.read() == vt.build(), (
            'regenerate: python -m lgref.bench.version_tables > '
            'docs/paper-a/grouping-version-tables.md')


def test_columns_are_the_representatives_in_the_numbering():
    with open(VERSIONS_DOC) as handle:
        text = handle.read()
    for major, sub, _method, sha in vt.VERSIONS:
        assert '| **{}** | {} ({}) |'.format(major, sub, sha) in text
    listed = re.search(r'^## Baselines are not versions\n(.*?)^## ', text,
                       flags=re.MULTILINE | re.DOTALL).group(1)
    for method in vt.BASELINES:
        assert '| `{}` |'.format(method) in listed


def _tables(text):
    return re.findall(r'^(\| game \|.*?)\n\n', text + '\n\n',
                      flags=re.MULTILINE | re.DOTALL)


def _parts():
    """(main tables, delete-group appendix, superseded appendix)."""
    with open(DOC) as handle:
        text = handle.read()
    rest, superseded = text.split(vt.SUPERSEDED_HEADING + '\n')
    main, delete_group = rest.split(
        '## Appendix: the delete-group procedure')
    return main, delete_group, superseded


def check_no_superseded_in_main(main, delete_group):
    """V2.0 is in no table header and no comparison line outside the
    appendix "Superseded versions" (#485)."""
    for part in (main, delete_group):
        for table in _tables(part):
            header = [c.strip() for c in table.splitlines()[0].split('|')]
            assert not {'V2.0', 'V2.1'} & set(header), header
        assert not re.search(r'^- (\*\*)?(V2\.[01] − |V2 − V2\.[01])', part,
                             re.MULTILINE)


def test_superseded_versions_are_only_in_their_appendix():
    main, delete_group, _superseded = _parts()
    check_no_superseded_in_main(main, delete_group)


def test_the_main_table_check_catches_a_superseded_column():
    """Mutation check: put V2.0 back as a main column, or its lines under
    a main table, and the check fails."""
    main, delete_group, _superseded = _parts()
    back = main.replace('| V2 (V2.2) |', '| V2 (V2.2) | V2.1 |', 1)
    assert back != main
    with pytest.raises(AssertionError):
        check_no_superseded_in_main(back, delete_group)
    line = '\n- V2.1 − V1, test: the same: +0.008 [-0.003, +0.018]\n'
    with pytest.raises(AssertionError):
        check_no_superseded_in_main(main + line, delete_group)
    with pytest.raises(AssertionError):
        check_no_superseded_in_main(main, delete_group + line)


def _check_table(table):
    lines = table.splitlines()
    width = lines[0].count('|')
    assert all(line.count('|') == width for line in lines)
    labels = [line.split('|')[1].strip() for line in lines[2:]]
    order = ['**Development games**', '**dev total**',
             '**Test games**', '**test total**']
    assert [lab for lab in labels if lab.startswith('**')] == order
    assert labels[0] == order[0]
    assert not any('·' in lab for lab in labels)
    headings = {lab for lab in order if 'games' in lab}
    header = [c.strip() for c in lines[0].split('|')[2:-1]]
    separator = (header.index(vt.SEPARATOR) if vt.SEPARATOR in header
                 else None)
    for line, lab in zip(lines[2:], labels):
        cells = line.split('|')[2:-1]
        if lab in headings:
            assert not any(c.strip() for c in cells)
        else:
            assert all(c.strip() for i, c in enumerate(cells)
                       if i != separator), 'a blank cell: say pending'
    return header


def test_one_table_per_metric_with_both_sets_totals_and_comparison():
    with open(DOC) as handle:
        text = handle.read()
    assert 'Baseline V' not in text
    main, appendix, superseded = _parts()
    n_metrics = (len(vt.COUNT_METRICS) + len(vt.CONTINUOUS_METRICS)
                 + len(vt.SUBJECTIVE_METRICS))
    n_appendix = len(vt.COUNT_METRICS) + 1
    assert len(re.findall(r'^## Metric \d+b?:', main, re.MULTILINE)) \
        == n_metrics
    assert len(re.findall(r'^### Metric \d+b?:', appendix, re.MULTILINE)) \
        == n_appendix
    assert len(re.findall(r'^### Metric \d+b?:.* · superseded$', superseded,
                          re.MULTILINE)) == n_metrics + n_appendix
    assert not re.search(r'^## Metric', superseded, re.MULTILINE)
    tables = _tables(main + '\n\n' + appendix)
    assert len(tables) == n_metrics + n_appendix
    for table in tables:
        header = _check_table(table)
        assert header.count(vt.SEPARATOR) == 1
    for split in ('dev', 'test'):
        assert text.count('- **V2 − V1, {}**'.format(split)) == len(tables)
        assert (text.count('- V2 − V0 (V2 shapes), {}'.format(split))
                + text.count('- V2 − V0 (V2.2 shapes), {}'.format(split))) \
            == len(tables)
    old = _tables(superseded)
    assert len(old) == n_metrics + n_appendix
    for table in old:
        assert _check_table(table) == ['V1 (V1.8)', 'V2 (V2.2)', 'V2.0',
                                       'V2.1']
    for split in ('dev', 'test'):
        for label in ('- **V2.0 − V1, {}**', '- V2.0 − V0 (V2 shapes), {}',
                      '- V2 − V2.0, {}', '- **V2.1 − V1, {}**',
                      '- V2 − V2.1, {}', '- V2.1 − V2.0, {}'):
            assert superseded.count(label.format(split)) == len(old), label


def test_superseded_cells_equal_the_main_cells():
    """The appendix's V1 and V2 (V2.2) columns repeat the main tables',
    and on Metrics 1-10 V2.0's and V2.1's cells equal V2.2's (the same
    interventions)."""
    from lgref.tests.test_lgref_v21_tables import parse
    with open(DOC) as handle:
        cells, _lines = parse(handle.read())
    old = [k for k in cells if k[2] in ('V2.0', 'V2.1')]
    assert old
    for section, row, col in old:
        for main in ('V1 (V1.8)', 'V2 (V2.2)'):
            assert (section, row, main) in cells
        if not section.startswith(('Metric 11:', 'Metric 12:')):
            assert cells[(section, row, col)] \
                == cells[(section, row, 'V2 (V2.2)')], (section, row, col)


def test_no_tabled_game_has_percepts_that_old_records_could_not_see():
    """#594: the percept row reads 0 where a record has no percept part
    (made before #565). That is exact only while no game with targeted
    changes in the records has percepts; a percept game must come with
    records that measure them."""
    from lgref.bench import behaviour
    from lgref.bench.catalog import game_path
    for split in vt.SPLITS:
        data = vt.load(vt.RUNS, split)
        for game in sorted({g for g, _c in vt.targeted(data)}):
            with open(game_path(game)) as handle:
                if not behaviour.has_percepts(handle.read()):
                    continue
            for rows in data['exp1'].values():
                for draw in rows:
                    for row in draw:
                        if row.get('game') != game:
                            continue
                        for ab in row.get('ablations') or ():
                            assert 'sees' in ab.get(
                                'exactness_by_kind', {}), (game, row)


def test_the_percept_row_keeps_every_cited_number():
    with open(DOC) as handle:
        text = handle.read()
    assert '## Metric 5b: Rule changes in percepts' in text
    assert '## Metric 6: Breakage (collateral > 0)' in text
    assert '## Metric 12: BCubed F1' in text


def test_the_export_gives_metric_5b_its_own_csv():
    # #594: a sub-numbered metric must not be appended to the one before.
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        'paper_a_build', os.path.join(REPO, 'exports', 'paper-a', 'build.py'))
    build = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(build)
    sections = build.vt_sections()
    numbers = [s['number'] for s in sections
               if s['part'] == 'main' and s['procedure'] == 'ownership']
    assert numbers[:7] == [1, 2, 3, 4, 5, '5b', 6]
    five_b = [s for s in sections if s['number'] == '5b'][0]
    assert build.vt_csv_name(five_b).startswith('vt_main_ownership_m05b_')
    five = [s for s in sections if s['number'] == 5
            and s['part'] == 'main' and s['procedure'] == 'ownership'][0]
    assert len([r for r in five['table'] if r.startswith('| game')]) == 1
