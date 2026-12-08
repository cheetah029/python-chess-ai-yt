"""Step 3a's baseline document (#526) is the generator's output, and its
old-six columns reproduce the recorded consistency of every version."""

import os

import pytest

from lgref.bench import invariance_baseline as ib

DOC = os.path.join(os.path.dirname(__file__), '..', '..', 'docs',
                   'paper-a', 'results-invariance-baseline.md')
FROZEN = ['tictactoe', 'nim', 'corridor', 'breakthrough5', 'othello4',
          'dropthree', 'montyhall']


def test_the_doc_is_what_the_generator_writes():
    with open(DOC) as handle:
        assert handle.read() == ib.build(), (
            'regenerate: python -m lgref.bench.invariance_baseline > '
            'docs/paper-a/results-invariance-baseline.md')


@pytest.mark.parametrize('method,recorded', [
    ('lgref', 0.9564), ('lgref_v2', 0.9791), ('lgref_v21_ra', 0.9597),
    ('lgref_v22', 0.9672)])
def test_old_six_reproduce_the_recorded_consistency(method, recorded):
    from lgref.bench import rewrites
    got = ib.means(ib.load(), FROZEN)
    old = sum(got[(method, n)] for n in rewrites.REWRITES) / 6.0
    assert round(old, 4) == recorded


def test_every_version_game_rewrite_and_seed_is_present():
    from lgref.bench import methods, rewrites
    record = ib.load()
    seen = {(r['method'], r['game'], r['rewrite'], r['seed'])
            for r in record['rows']}
    for method, _l in ib.METHODS:
        for game in FROZEN + ['homestead']:
            for name in rewrites.REWRITES + rewrites.REPRESENTATION_REWRITES:
                seeds = {s for m, g, n, s in seen
                         if (m, g, n) == (method, game, name)}
                want = (set(range(5)) if method in methods.SEEDED
                        else {0})
                assert seeds == want, (method, game, name)
