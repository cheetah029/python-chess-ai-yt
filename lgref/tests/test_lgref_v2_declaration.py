"""The V2 declaration (#423): its numbers are recomputed from the
benchmark and the saved runs, and it fixes what it says it fixes.

The declaration was written before any V2 code or run. These tests check
the counts it quotes (games, targeted rules), that every component of
the proposal is named, and that every open setting has a grid, a
development-only rule and a tie rule.
"""

import json
import os
import re

from lgref.bench import catalog, probes

REPO = os.path.join(os.path.dirname(__file__), '..', '..')
DOC = os.path.join(REPO, 'docs', 'paper-a', 'lgref-v2-declaration.md')
RUNS = os.path.join(REPO, 'docs', 'paper-a', 'runs')


def _text():
    with open(DOC) as handle:
        return handle.read()


def _targeted(split):
    with open(os.path.join(RUNS, 'exp1_{}.json'.format(split))) as handle:
        setup = json.load(handle)['setup']
    return sum(1 for game in setup
               for info in setup[game]['changes'].values()
               if info['kind'] != 'no_effect')


def test_every_component_is_named():
    text = _text()
    for n in range(1, 11):
        assert 'C{}'.format(n) in text


def test_development_games_are_the_catalog_dev_set():
    text = _text()
    # The V2 declaration names the development set of its time: the
    # seven games of FROZEN_DEV, all still in development (#491).
    dev = catalog.FROZEN_DEV
    assert len(dev) == 7 and set(dev) <= set(catalog.in_split('dev'))
    start = text.index('Development games:')
    line = ' '.join(text[start:text.index('\n\n', start)].split())
    for name, shown in (('tictactoe', 'tic-tac-toe'), ('nim', 'Nim'),
                        ('corridor', 'Corridor'),
                        ('breakthrough5', '5x5 Breakthrough'),
                        ('othello4', '4x4'), ('dropthree', 'drop-three'),
                        ('montyhall', 'Monty Hall')):
        assert name in dev
        assert shown in line


#: Test games given targeted variants after the V1-V2.2 freezes (#567,
#: 2026-12-14). The declaration counts the variants of its own time.
ADDED_AFTER_THE_FREEZES = {'muddychildren', 'kuhnpoker', 'leducholdem',
                           'russiancards', 'cherylsbirthday'}


def test_test_set_counts():
    """The declaration's counts, as at its time: the hidden-information
    test games' variants were added later (#567) and are left out."""
    text = _text()
    test = list(catalog.TEST_BEFORE_588)   # as declared, before #588
    with_refs = [g for g in test if g in probes.games_with_variants()
                 and g not in ADDED_AFTER_THE_FREEZES]
    assert len(test) == 15
    assert len(with_refs) == 10
    assert _targeted('test') == 20
    assert ('15 games, 10\nwith reference variants, 20 targeted rules'
            in text)


def test_development_targeted_rules():
    assert _targeted('dev') == 12
    assert 'over the 12 targeted rules' in _text()


def test_open_settings_table():
    text = _text()
    rows = [ln for ln in text.splitlines()
            if ln.startswith("| ") and "(development only)" not in ln
            and re.match(r"\| (consensus|C9 split|focus)", ln)]
    assert len(rows) == 3
    for row in rows:
        cells = [c.strip() for c in row.strip('|').split('|')]
        assert len(cells) == 5
        assert all(cells)


def test_consensus_runs_give_steps_finer_than_the_grid():
    # R = 16 runs: shares move in steps of 1/16 = 0.0625, below the
    # grid's spacing of 0.1, so each threshold of the grid selects a
    # different set of shares.
    grid = (0.5, 0.6, 0.7, 0.8, 0.9)
    shares = [i / 16.0 for i in range(17)]
    picked = [frozenset(s for s in shares if s >= t) for t in grid]
    assert len(set(picked)) == len(grid)
    assert 'R = 16 runs' in _text()


def test_the_claim_is_declared():
    text = _text()
    assert 'more wins\n   than losses' in text
    assert 'Metrics 2, 3, 4' in text
    assert 'one fresh reviewer agent per pair' in text
