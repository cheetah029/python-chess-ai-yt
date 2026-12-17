"""V2.1 represents V2 in Paper A (#456): every document says so the same
way, the numbering and the tables agree, and the summary's numbers are
the saved runs'."""

import json
import os
import re

from lgref.bench import catalog
from lgref.bench import v21_results as vr
from lgref.bench import version_tables as vt

REPO = os.path.join(os.path.dirname(__file__), '..', '..')
PAPER = os.path.join(REPO, 'docs', 'paper-a')
SENTENCE = '**V2.1 represents V2 in Paper A**'
DOCS = ('results-v2.md', 'results-v21.md', 'methods.md',
        'lgref-v2-declaration.md', 'lgref-v2-freeze.md',
        'lgref-v21-declaration.md', 'lgref-v21-freeze.md')


def _read(*parts):
    with open(os.path.join(*parts)) as handle:
        return handle.read()


def test_every_paper_a_document_names_v21():
    for name in DOCS:
        assert SENTENCE in _read(PAPER, name), name
    assert SENTENCE in _read(REPO, 'docs', 'lgref-versions.md')


def test_numbering_and_tables_agree():
    """V2.1 represented V2 from 2026-12-01 (#456) until V2.2 superseded
    it on 2026-12-07 (#517): the numbering and the tables say so."""
    v2 = [v for v in vt.VERSIONS if v[0] == 'V2']
    assert v2 == [('V2', 'V2.2', 'lgref_v22', '99d89c4')]
    text = _read(REPO, 'docs', 'lgref-versions.md')
    assert ("| **V2** | V2.2 (99d89c4) |" in text
            and "V2_METHODS['lgref_v22']" in text)
    rows = {m.group(1): m.group(0) for m in re.finditer(
        r'^\| \*\*(V2\.\d)\*\* \|.*$', text, re.MULTILINE)}
    assert 'Representative' in rows['V2.2']
    assert 'Representative' not in rows['V2.1']
    assert 'Representative' not in rows['V2.0']
    assert 'represented V2 from 2026-12-01' in rows['V2.1']
    tables = _read(PAPER, 'grouping-version-tables.md')
    main, superseded = tables.split(vt.SUPERSEDED_HEADING)
    headers = re.findall(r'^\| game \|(.*)$', main, re.MULTILINE)
    assert headers
    for header in headers:
        cols = [c.strip() for c in header.split('|')]
        assert cols[:4] == ['V0 (V0.0)', 'V1 (V1.8)', 'V2 (V2.2)',
                            'V2 top-k'], cols[:5]
    # V2.0 and V2.1 are superseded: their columns are in the appendix
    headers = re.findall(r'^\| game \|(.*)$', superseded, re.MULTILINE)
    assert headers
    for header in headers:
        cols = [c.strip() for c in header.split('|')]
        assert cols[:4] == ['V1 (V1.8)', 'V2 (V2.2)', 'V2.0', 'V2.1'], cols


def test_results_v21_summary_is_the_runs():
    text = ' '.join(_read(PAPER, 'results-v21.md').split())
    with open(os.path.join(vr.RUNS, 'v21_rule_level_test.json')) as h:
        snap = json.load(h)['games']
    v20 = {k: sum(g['v20_counts'][k] for g in snap.values())
           for k in ('in_no_group', 'singletons', 'groups')}
    v21 = {k: sum(g['r_counts'][k] for g in snap.values())
           for k in ('in_no_group', 'singletons', 'groups')}
    assert ('| statements in no displayed group | {} | {} |'.format(
        v20['in_no_group'], v21['in_no_group']) in text)
    assert ('| one-statement groups | {} of {} | {} of {} |'.format(
        v20['singletons'], v20['groups'], v21['singletons'], v21['groups'])
        in text)
    _h, _e, _n, floor, b = vr.objective_verdict('test', design=vr.RETRY)
    old, _new, _null = vr.consistency('test', design=vr.RETRY)
    assert ('| consistency (Metric 11) | {:.3f} | {:.3f} (V1: {:.3f}) |'
            .format(vr._mean(old), b, floor) in text)
    v1, v2, v21b, _n = vr.bcubed('test')
    assert ('{:.3f} | {:.3f} (V1: {:.3f}) |'.format(
        vr._mean(v2), vr._mean(v21b), vr._mean(v1)) in text)
    from lgref.bench import v2_review
    games = list(catalog.TEST_BEFORE_588)   # the test set of the record (#588)
    v20_v1 = v2_review.tally('v2_v1', games)[1][0]
    v21_v1 = v2_review.tally('r21_v1', games)[1][0]
    v21_v2 = v2_review.tally('r21_v2', games)[1]
    assert ('| rated better than V1 (blind, of 15) | {} | {} |'.format(
        v20_v1, v21_v1) in text)
    assert ('| rated better than the other V2 build (of 15) | {} | {} |'
            .format(v21_v2[2], v21_v2[0]) in text)
    ties = sum(g['r_ties'] for g in snap.values())
    bridges = sum(g['r_bridges'] for g in snap.values())
    grown = sum(1 for g in snap.values()
                if g['r_counts']['largest'] > g['v20_counts']['largest'])
    assert '{} of C11\'s {} ties fuse existing groups'.format(
        bridges, ties) in text
    assert 'grows on {} of 15 test games'.format(grown) in text
    assert ('Cheryl\'s birthday ({})'.format(
        snap['cherylsbirthday']['r_bridges']) in text)
    synth = sum(snap[g]['r_bridges'] for g in snap if g.startswith('synth'))
    assert 'synthetic games ({})'.format(synth) in text
