"""The V2.1 declaration (#453): the defect it quotes is recomputed from
V2.0's code, and V2.0's development output saved with it is what the
frozen code gives.

The declaration was written before any V2.1 code or run.
"""

import json
import os

import pytest

from lgref.bench import catalog, methods
from lgref.bench import v2_review as vr
from lgref.identify.clauses import load

REPO = os.path.join(os.path.dirname(__file__), '..', '..')
DOC = os.path.join(REPO, 'docs', 'paper-a', 'lgref-v21-declaration.md')
FIXTURE = os.path.join(REPO, 'docs', 'paper-a', 'runs',
                       'v2_rule_level_dev.json')
DEV = tuple(catalog.in_split('dev'))


def _text():
    with open(DOC) as handle:
        return handle.read()


def defect_row(grouping):
    """(statements, groups, one-statement groups, in no group,
    ungrouped, only listed apart) as the blind packet shows it."""
    groups, free, shared = vr.canon(grouping)
    grouped = {i for g in groups for i in g}
    only_apart = [s for s in shared if s not in grouped]
    return (len(grouping.node_ids), len(groups),
            sum(1 for g in groups if len(g) == 1),
            len(free) + len(only_apart), len(free), len(only_apart))


def defect_table(rows):
    lines = ['| game | statements | groups | one-statement groups | '
             'in no group | of which ungrouped | of which only '
             '"listed apart as shared" |',
             '|---|---|---|---|---|---|---|']
    for game, row in rows:
        lines.append('| {} | {} |'.format(game, ' | '.join(map(str, row))))
    total = [sum(r[i] for _g, r in rows) for i in range(6)]
    lines.append('| **total** | {} |'.format(' | '.join(map(str, total))))
    return '\n'.join(lines)


@pytest.fixture(scope='module')
def v2_dev():
    return {g: methods.lgref_v2(load(catalog.game_path(g))) for g in DEV}


def test_defect_table_is_recomputed(v2_dev):
    text = _text()
    start = text.index('<!-- defect:begin -->') + len('<!-- defect:begin -->')
    shown = text[start:text.index('<!-- defect:end -->')].strip()
    assert shown == defect_table([(g, defect_row(v2_dev[g])) for g in DEV])


def test_quoted_totals(v2_dev):
    rows = [defect_row(v2_dev[g]) for g in DEV]
    text = ' '.join(_text().split())
    assert sum(r[3] for r in rows) == 34 and sum(r[0] for r in rows) == 326
    assert sum(r[2] for r in rows) == 42 and sum(r[1] for r in rows) == 107
    assert '34 of 326 statements are in no displayed group' in text
    assert '42 of 107 groups are one statement' in text


def test_v20_output_is_the_saved_one(v2_dev):
    """V2.0 unchanged: rule level, shared list, setup, candidates and
    contexts equal the output saved from the frozen code before any
    V2.1 code."""
    with open(FIXTURE) as handle:
        saved = json.load(handle)['games']
    assert sorted(saved) == sorted(DEV)
    for game in DEV:
        g, s = v2_dev[game], saved[game]
        assert sorted(sorted(x) for x in g.groups) == s['rule_level'], game
        assert {k: v for k, v in g.info['shared_apart'].items()} == \
            s['shared_apart'], game
        assert g.info['setup'] == s['setup'], game
        assert [[sorted(c.core), sorted(c.shared), c.level, c.context]
                for c in g.candidates] == s['candidates'], game
        assert [[[sorted(c), sorted(x)] for c, x in ctx]
                for ctx in g.contexts] == s['contexts'], game


def test_declaration_names_what_it_must():
    text = ' '.join(_text().split())
    for phrase in ('CONFINED', 'I1, nothing in no group',
                   'I2, no needless fragment', 'R1, consistency',
                   'What counts as failure', 'What this does not licence',
                   'no open setting', 'V2.0 against V1'):
        assert phrase in text, phrase


#: (label in the amendment table, variant key in the saved diagnosis)
DIAGNOSIS = (('V2.0 (no C11)', 'v20'),
             ('first C11: (share, weight)', 'declared'),
             ('**weight only**', 'weight'),
             ('(share ≥ 0.5, weight)', 'thr0.5_weight'),
             ('(share ≥ 0.9, weight)', 'thr0.9_weight'),
             ('(weight, share ≥ 0.5)', 'weight_thr0.5'),
             ('groups first, weight only', 'gf_weight'),
             ('community first, weight only', 'cs_weight'))


def test_amendment_diagnosis_table_is_recomputed():
    """Amendment 1's table is the saved development diagnosis: the mean
    over games of the per-game mean, and the per-rewrite means; its V2.0
    and first-C11 rows equal the saved R1 runs."""
    import collections
    import gzip
    path = os.path.join(REPO, 'docs', 'paper-a', 'runs',
                        'v21_affinity_diagnosis_dev.json.gz')
    with gzip.open(path, 'rt') as handle:
        rows = json.load(handle)['rows']
    assert {r['game'] for r in rows} == set(DEV)
    per_game, per_rewrite = (collections.defaultdict(list),
                             collections.defaultdict(list))
    for r in rows:
        per_game[(r['variant'], r['game'])].append(r['f1'])
        per_rewrite[(r['variant'], r['rewrite'])].append(r['f1'])

    def mean(xs):
        return sum(xs) / float(len(xs))
    text = _text()
    start = text.index('<!-- diagnosis:begin -->')
    table = text[start:text.index('<!-- diagnosis:end -->')]
    for label, key in DIAGNOSIS:
        overall = mean([mean(per_game[(key, g)]) for g in DEV])
        cells = ['{:.4f}'.format(overall)] + [
            '{:.3f}'.format(mean(per_rewrite[(key, w)]))
            for w in ('reorder', 'extract', 'inline', 'duplicate')]
        if label.startswith('**'):
            cells[0], cells[1] = ('**{}**'.format(cells[0]),
                                  '**{}**'.format(cells[1]))
        assert '| {} | {} |'.format(label, ' | '.join(cells)) in table, \
            label
    for key, run, method in (('v20', 'v2_exp4_dev.json', 'lgref_v2'),
                             ('declared', 'v21_exp4_dev.json',
                              'lgref_v21')):
        with open(os.path.join(REPO, 'docs', 'paper-a', 'runs',
                               run)) as handle:
            saved = [r for r in json.load(handle)['rows']
                     if r['method'] == method]
        got = sorted((r['game'], r['rewrite'], r['seed'],
                      round(r['f1'], 9)) for r in rows
                     if r['variant'] == key)
        want = sorted((r['game'], r['rewrite'], r['seed'],
                       round(r['f1'], 9)) for r in saved)
        assert got == want, key
