"""V2.1 beside V2.0 (#453): the declared verdicts on hand-built runs whose
answer is known, the saved snapshots against a fresh computation, and
the result document against its generator."""

import json
import os
import re

import pytest

from lgref.bench import catalog
from lgref.bench import v21_results as vr

REPO = os.path.join(os.path.dirname(__file__), '..', '..')
DOC = os.path.join(REPO, 'docs', 'paper-a', 'results-v21.md')


def _write(tmp, name, rows):
    with open(os.path.join(tmp, name), 'w') as handle:
        json.dump({'rows': rows}, handle)


def _exp4(method, scores):
    return [{'method': method, 'game': g, 'f1': f}
            for g, fs in scores.items() for f in fs]


def _snap(tmp, split, equal):
    games = {g: {'candidates_equal': e} for g, e in equal.items()}
    with open(os.path.join(tmp, 'v21_rule_level_{}.json'.format(split)),
              'w') as handle:
        json.dump({'games': games}, handle)


def test_objective_claim_by_hand(tmp_path):
    tmp = str(tmp_path)
    _write(tmp, 'v2_exp4_dev.json',
           _exp4('lgref_v2', {'a': [0.9, 1.0], 'b': [0.8]}))
    _write(tmp, 'v21_exp4_dev.json',
           _exp4('lgref_v21', {'a': [1.0], 'b': [0.8]})
           + _exp4('random_matched_v21', {'a': [0.5], 'b': [0.5]}))
    _snap(tmp, 'dev', {'a': True, 'b': True})
    holds, equal, n, a, b = vr.objective_verdict('dev', tmp)
    assert (equal, n) == (2, 2)
    assert a == pytest.approx(0.875) and b == pytest.approx(0.9)
    assert holds
    _snap(tmp, 'dev', {'a': True, 'b': False})     # candidates differ
    assert not vr.objective_verdict('dev', tmp)[0]


def test_objective_claim_fails_on_lower_consistency(tmp_path):
    tmp = str(tmp_path)
    _write(tmp, 'v2_exp4_dev.json', _exp4('lgref_v2', {'a': [0.95]}))
    _write(tmp, 'v21_exp4_dev.json', _exp4('lgref_v21', {'a': [0.949]}))
    _snap(tmp, 'dev', {'a': True})
    assert not vr.objective_verdict('dev', tmp)[0]
    _write(tmp, 'v21_exp4_dev.json', _exp4('lgref_v21', {'a': [0.95]}))
    assert vr.objective_verdict('dev', tmp)[0]     # equal is not lower


def test_rating_criteria_by_hand():
    # (V2.1 better, tie, other better, identical)
    # development, against V1: better on a majority of the 7 games
    assert vr.rating_verdict('r21a_v1', 'dev', (4, 0, 3, 0))
    assert not vr.rating_verdict('r21a_v1', 'dev', (3, 2, 2, 0))
    # development, against V2.0: no worse (not more worse than better)
    assert vr.rating_verdict('r21a_v2', 'dev', (2, 3, 2, 0))
    assert not vr.rating_verdict('r21a_v2', 'dev', (2, 2, 3, 0))
    # test: more games better than worse, against each
    for study in ('r21_v1', 'r21_v2'):
        assert vr.rating_verdict(study, 'test', (6, 3, 5, 1))
        assert not vr.rating_verdict(study, 'test', (5, 5, 5, 0))


def test_retry_floor_is_v1s(tmp_path):
    tmp = str(tmp_path)
    _write(tmp, 'v2_exp4_dev.json', _exp4('lgref_v2', {'a': [0.99]}))
    _write(tmp, 'exp4_dev.json', _exp4('lgref', {'a': [0.95]}))
    _write(tmp, 'v21r_exp4_dev.json', _exp4('lgref_v21_ra', {'a': [0.96]})
           + _exp4('random_matched_v21_ra', {'a': [0.5]}))
    with open(os.path.join(tmp, 'v21_rule_level_dev.json'), 'w') as h:
        json.dump({'games': {'a': {'r_candidates_equal': True}}}, h)
    holds, _e, _n, floor, b = vr.objective_verdict('dev', tmp, vr.RETRY)
    assert holds and floor == pytest.approx(0.95)   # V1's, not V2.0's
    _write(tmp, 'v21r_exp4_dev.json', _exp4('lgref_v21_ra', {'a': [0.949]}))
    assert not vr.objective_verdict('dev', tmp, vr.RETRY)[0]


def test_v20_against_v1_is_the_published_tally():
    from lgref.bench import v2_review
    for split, (better, n) in vr.V20_AGAINST_V1.items():
        games = catalog.frozen_split(split)   # as published (#491)
        _cells, got = v2_review.tally('v2_v1', games)
        assert (got[0], len(games)) == (better, n)


@pytest.mark.parametrize('split', ['dev', 'test'])
def test_snapshot_is_what_the_code_gives(split):
    path = os.path.join(vr.RUNS, 'v21_rule_level_{}.json'.format(split))
    if not os.path.exists(path):
        pytest.skip('no {} snapshot yet'.format(split))
    with open(path) as handle:
        saved = json.load(handle)['games']
    # The snapshot covers the sets of the V2.1 freeze (#491).
    assert sorted(saved) == sorted(catalog.frozen_split(split))
    for game in catalog.frozen_split(split):
        assert vr.snapshot_game(game) == saved[game], game


@pytest.mark.parametrize('split', ['dev', 'test'])
def test_snapshot_invariants(split):
    """I1 and the CONFINED premise on every saved game: nothing in no
    group, candidates and contexts equal to V2.0's, and C11 never splits
    a V2.0 group."""
    path = os.path.join(vr.RUNS, 'v21_rule_level_{}.json'.format(split))
    if not os.path.exists(path):
        pytest.skip('no {} snapshot yet'.format(split))
    with open(path) as handle:
        saved = json.load(handle)['games']
    for game, g in saved.items():
        for prefix, key in (('', 'v21'), ('a1_', 'a1'), ('r_', 'r')):
            counts = g['v21_counts' if not prefix else prefix + 'counts']
            assert counts['in_no_group'] == 0, (game, key)
            assert g[prefix + 'candidates_equal'], (game, key)
            assert g[prefix + ('ties' if prefix else 'ties')] >= \
                g[prefix + 'bridges']
            for grp in g['v20']:
                assert any(set(grp) <= set(out) for out in g[key]), \
                    (game, key)


def test_document_blocks_are_generated():
    if not os.path.exists(DOC):
        pytest.skip('results-v21.md not written yet')
    with open(DOC) as handle:
        text = handle.read()
    for name, block in vr.BLOCKS.items():
        found = re.search(r'<!-- {}:begin -->\n(.*?)\n<!-- {}:end -->'
                          .format(name, name), text, flags=re.DOTALL)
        if name in ('bcubed', 'rating') and not found:
            continue                      # not run: V2.1 refused by R1
        assert found, name
        assert found.group(1).strip() == block().strip(), name


def test_r1_refusal_is_what_the_runs_say():
    """The document says R1 refuses V2.1 on the development set; the
    saved runs must agree, game by game."""
    holds, equal, n, a, b = vr.objective_verdict('dev')
    assert (equal, n) == (7, 7)
    assert not holds and b < a
    old, new, _null = vr.consistency('dev')
    assert all(new[g] < old[g] for g in old)
    with open(DOC) as handle:
        text = ' '.join(handle.read().split())
    assert 'R1 refuses V2.1' in text
    assert '{:.3f} against V2.0\'s {:.3f}'.format(b, a) in text


def test_amendment_1_refusal_is_what_the_runs_say():
    design = vr.DESIGNS[1]
    holds, equal, n, a, b = vr.objective_verdict('dev', design=design)
    assert (equal, n) == (7, 7)
    assert not holds and b < a
    with open(DOC) as handle:
        text = ' '.join(handle.read().split())
    assert '**{:.3f} against V2.0\'s {:.3f}**'.format(b, a) in text
    assert 'refused again' in text


def test_freeze_numbers_are_the_runs():
    path = os.path.join(REPO, 'docs', 'paper-a', 'lgref-v21-freeze.md')
    with open(path) as handle:
        text = ' '.join(handle.read().split())
    _h, equal, n, floor, b = vr.objective_verdict('dev', design=vr.RETRY)
    assert '**{:.4f}**'.format(b) in text
    assert "V1's {:.4f}".format(floor) in text
    assert '{} of {} games'.format(equal, n) in text
    with open(os.path.join(vr.RUNS, 'v21_rule_level_dev.json')) as handle:
        games = json.load(handle)['games']
    ties = sum(g['r_ties'] for g in games.values())
    bridges = sum(g['r_bridges'] for g in games.values())
    assert '{} ties and {} bridge'.format(ties, bridges) in text
    # the frozen method is the retry, with V2.0's candidates
    from lgref.bench import methods
    assert methods.lgref_v21_ra.__name__ == vr.RETRY[2]


def test_test_set_claims_are_the_runs():
    """The frozen V2.1's test-set verdicts, as the document states them."""
    holds, equal, n, floor, b = vr.objective_verdict('test',
                                                     design=vr.RETRY)
    assert holds and (equal, n) == (15, 15)
    from lgref.bench import v2_review
    games = list(catalog.TEST_BEFORE_588)   # the test set of the record (#588)
    _c, v2 = v2_review.tally('r21_v2', games)
    _c, v1 = v2_review.tally('r21_v1', games)
    assert vr.rating_verdict('r21_v2', 'test', v2)
    assert vr.rating_verdict('r21_v1', 'test', v1)
    with open(DOC) as handle:
        text = ' '.join(handle.read().split())
    assert '**{:.3f} against V1\'s floor of {:.3f}**'.format(b, floor) \
        in text
    assert 'better than V2.0 on **{} of 15**'.format(v2[0]) in text
    assert 'better than V1 on **{} of 15**'.format(v1[0]) in text
    with open(os.path.join(vr.RUNS, 'v21_rule_level_test.json')) as h:
        snap = json.load(h)['games']
    bridges = sum(g['r_bridges'] for g in snap.values())
    ties = sum(g['r_ties'] for g in snap.values())
    grown = sum(1 for g in snap.values()
                if g['r_counts']['largest'] > g['v20_counts']['largest'])
    assert 'There are {} ties, and **{} of them are bridges**'.format(
        ties, bridges) in text
    assert 'grows on {} of 15 games'.format(grown) in text
