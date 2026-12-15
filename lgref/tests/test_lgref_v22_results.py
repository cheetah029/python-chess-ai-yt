"""LGREF V2.2's development check (#499), recomputed from the saved runs
(docs/paper-a/runs/v22_exp4_dev.json, v22_rule_level_dev.json), against
the criteria declared in docs/paper-a/lgref-v22-declaration.md."""

import json
import os
import subprocess

import pytest

from lgref.bench import catalog
from lgref.bench import v22_results as r

RUNS = r.RUNS
CODE = '5c42553'          # the V2.2 code commit
DECLARATION = '72fbf3e'   # the declaration, committed before the code


def _git(*args):
    root = os.path.join(os.path.dirname(__file__), '..', '..')
    return subprocess.run(['git', '-C', root] + list(args),
                          capture_output=True, text=True)


def test_declaration_preceded_the_code():
    ancestor = _git('merge-base', '--is-ancestor', DECLARATION, CODE)
    if ancestor.returncode == 128:
        pytest.skip('history not available')
    assert ancestor.returncode == 0
    changed = _git('show', '--name-only', '--format=', DECLARATION).stdout
    assert 'lgref/' not in changed      # the declaration added no code


def test_runs_were_made_with_the_code():
    for name in ('v22_exp4_dev.json', 'v22_rule_level_dev.json'):
        commit = json.load(open(os.path.join(RUNS, name)))['commit']
        ok = _git('merge-base', '--is-ancestor', CODE, commit.split('+')[0])
        if ok.returncode == 128:
            pytest.skip('history not available')
        assert ok.returncode == 0, name


def test_runs_cover_the_development_set():
    """The runs cover the development set AS IT WAS when they were
    made: the three relatives of dev games joined development later, on
    2026-12-14 (#559), so the recorded runs are pinned to
    `catalog.DEV_BEFORE_559`, not to the grown `in_split('dev')`."""
    snap = json.load(open(os.path.join(RUNS, 'v22_rule_level_dev.json')))
    assert sorted(snap['games']) == sorted(catalog.DEV_BEFORE_559)
    assert snap['frozen'] == list(catalog.FROZEN_DEV)
    rows = json.load(open(os.path.join(RUNS, 'v22_exp4_dev.json')))['rows']
    assert {x['game'] for x in rows} >= set(catalog.FROZEN_DEV)
    assert {x['seed'] for x in rows} == set(range(5))


def test_every_declared_criterion_holds():
    rows = r.criteria('dev')
    assert len(rows) == 9
    failed = [name for name, holds, _v, _b in rows if not holds]
    assert failed == [], failed
    assert r.frozen('dev')


def test_declared_numbers():
    by = {name: (value, bar) for name, _h, value, bar in r.criteria('dev')}
    assert r.PURITY_BAR == 5.0
    assert by["R1' consistency, 7 frozen mean (at least V1)"][1] == \
        pytest.approx(0.9564, abs=5e-5)
    assert by['P2 purity, 7 frozen mean (no higher than V2.1)'][1] == \
        pytest.approx(1.432, abs=5e-4)
    assert by['B BCubed, 7 frozen mean (no lower than V2.1)'][1] == \
        pytest.approx(0.680, abs=5e-4)


def test_snapshot_recomputes_on_a_small_game():
    saved = json.load(open(os.path.join(
        RUNS, 'v22_rule_level_dev.json')))['games']['nim']
    assert r.snapshot_game('nim', first=True) == saved


def test_purity_on_a_hand_built_case():
    from lgref.bench.methods import Grouping

    class Sheet(object):
        def membership(self):
            return {0: frozenset({'x'}), 1: frozenset({'x', 'y'}),
                    2: frozenset(), 3: frozenset({'z'})}

    g = Grouping('t', [{'a', 'b', 'c'}, {'d'}], ['a', 'b', 'c', 'd'])
    # one group of 3 with rules {x, y}; the one-statement group is out
    assert r.purity(g, Sheet()) == 2.0
    g = Grouping('t', [{'a', 'b'}, {'c', 'd'}], ['a', 'b', 'c', 'd'])
    assert r.purity(g, Sheet()) == 1.5


def test_freeze_doc_shows_the_saved_verdicts():
    path = os.path.join(RUNS, '..', 'lgref-v22-withdrawn-draft-freeze.md')
    text = open(path).read()
    for name, block in r.BLOCKS.items():
        begin = '<!-- {}:begin -->\n'.format(name)
        shown = text[text.index(begin) + len(begin):
                     text.index('<!-- {}:end -->'.format(name))]
        assert shown.strip() == block().strip(), name


# ---- V2.2 with every decision built in (amendment 1): runs v22c_*

def test_all_decisions_verdict_is_refused_on_r1():
    rows = {name.split(' (')[0].split(',')[0]: (holds, value, bar)
            for name, holds, value, bar in r.criteria_all('dev')}
    holds, value, bar = rows["R1' consistency"]
    assert not holds and value < bar
    assert round(value, 4) == 0.9559 and round(bar, 4) == 0.9564
    assert not r.all_decisions_hold('dev')
    # the declared order: displayed-group removals first
    assert r.criteria_all('dev')[0][0].startswith('D(b) displayed-group')


def test_all_decisions_runs_made_with_the_code():
    for name in ('v22c_exp4_dev.json', 'v22c_rule_level_dev.json',
                 'v22c_display_dev.json', 'v22c_exp1_dev.json',
                 'v22c_exp1_homestead_dev.json'):
        commit = json.load(open(os.path.join(RUNS, name)))['commit']
        assert not commit.endswith('+uncommitted'), name
        ok = _git('merge-base', '--is-ancestor', 'd447c59', commit)
        if ok.returncode == 128:
            pytest.skip('history not available')
        assert ok.returncode == 0, name


def test_pool_only_equals_v20s_saved_run():
    from lgref.bench import report
    pool, _both = r.pool_records('dev')
    v20 = json.load(open(os.path.join(RUNS, 'v2_exp1_dev.json')))
    for procedure in ('ownership', 'delete_group'):
        a = report.closest_ablation(pool, procedure)
        b = report.closest_ablation(v20, procedure)
        checked = 0
        for (game, method, change), (_row, ab) in b.items():
            if method != 'lgref_v2':
                continue
            got = a[(game, 'lgref_v22', change)][1]
            assert (got['exactness'], got['collateral']) == (
                ab['exactness'], ab['collateral'])
            checked += 1
        assert checked >= 12


def test_results_doc_shows_the_saved_verdicts():
    text = open(os.path.join(RUNS, '..', 'results-v22.md')).read()
    for name, block in r.BLOCKS_ALL.items():
        begin = '<!-- {}:begin -->\n'.format(name)
        shown = text[text.index(begin) + len(begin):
                     text.index('<!-- {}:end -->'.format(name))]
        assert shown.strip() == block().strip(), name


def test_iteration_two_results():
    rows = r.criteria_all('dev', stem='v22i2')
    by = {name.split(' (')[0].split(',')[0]: holds
          for name, holds, _v, _b in rows}
    assert by["R1' consistency"]
    assert not by['D(b) displayed-group removals']
    text = open(os.path.join(RUNS, '..', 'results-v22.md')).read()
    part = text[text.index('# Development iteration 2'):]
    for name, block in r.BLOCKS_I2.items():
        begin = '<!-- {}:begin -->\n'.format(name)
        shown = part[part.index(begin) + len(begin):
                     part.index('<!-- {}:end -->'.format(name))]
        assert shown.strip() == block().strip(), name


def test_iteration_three_results():
    rows = r.criteria_all('dev', stem='v22i3')
    by = {name.split(' (')[0].split(',')[0]: holds
          for name, holds, _v, _b in rows}
    assert by["R1' consistency"]
    assert not by['D(b) displayed-group removals']
    text = open(os.path.join(RUNS, '..', 'results-v22.md')).read()
    part = text[text.index('# Development iteration 3'):]
    for name, block in r.BLOCKS_I3.items():
        begin = '<!-- {}:begin -->\n'.format(name)
        shown = part[part.index(begin) + len(begin):
                     part.index('<!-- {}:end -->'.format(name))]
        assert shown.strip() == block().strip(), name


@pytest.mark.parametrize('stem,head', [
    ('v22r4i', '## (i) majority for every helper'),
    ('v22r4iii', '# Development iteration 4 (iii)')])
def test_round_four_results(stem, head):
    rows = r.criteria_all('dev', stem=stem)
    failed = [name for name, holds, _v, _b in rows if not holds]
    assert len(failed) == 1 and failed[0].startswith('D(b)')
    blocks = r.BLOCKS_R4I if stem == 'v22r4i' else r.BLOCKS_R4III
    text = open(os.path.join(RUNS, '..', 'results-v22.md')).read()
    part = text[text.index(head):]
    for name in ('d_b', 'criteria_all', 'games_all'):
        begin = '<!-- {}:begin -->\n'.format(name)
        shown = part[part.index(begin) + len(begin):
                     part.index('<!-- {}:end -->'.format(name))]
        assert shown.strip() == blocks[name]().strip(), name


def test_round_five_results():
    rows = r.criteria_all('dev', stem='v22r5')
    by = {name.split(' (')[0].split(',')[0]: holds
          for name, holds, _v, _b in rows}
    assert by["R1' consistency"]
    assert not by['D(b) displayed-group removals']
    text = open(os.path.join(RUNS, '..', 'results-v22.md')).read()
    part = text[text.index('# Development round 5'):]
    for name in ('d_b', 'criteria_all', 'games_all'):
        begin = '<!-- {}:begin -->\n'.format(name)
        shown = part[part.index(begin) + len(begin):
                     part.index('<!-- {}:end -->'.format(name))]
        assert shown.strip() == r.BLOCKS_R5[name]().strip(), name


@pytest.mark.parametrize('stem,head', [
    ('v22r5b', '# Development round 5b'), ('v22r6', '# Development round 6')])
def test_round_five_b_and_six_results(stem, head):
    rows = r.criteria_all('dev', stem=stem)
    failed = [name for name, holds, _v, _b in rows if not holds]
    if stem == 'v22r6':           # homestead measured: 8-game verdict
        assert failed == []
        assert rows[0][2] == '40 / 28 / 4'
    else:
        assert len(failed) == 1 and failed[0].startswith('D(b)')
    blocks = r.BLOCKS_R5B if stem == 'v22r5b' else r.BLOCKS_R6
    text = open(os.path.join(RUNS, '..', 'results-v22.md')).read()
    part = text[text.index(head):]
    for name in ('d_b', 'criteria_all', 'games_all'):
        begin = '<!-- {}:begin -->\n'.format(name)
        shown = part[part.index(begin) + len(begin):
                     part.index('<!-- {}:end -->'.format(name))]
        assert shown.strip() == blocks[name]().strip(), name
