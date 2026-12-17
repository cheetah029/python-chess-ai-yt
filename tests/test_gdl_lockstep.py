"""The GDL plays the engine's game, evolving its OWN state (issue #450).

`ggp.lockstep.play` makes the engine and docs/gdl/integrated.gdl play
the same game. The GDL starts from `init` (or from one converted
position, for a scenario) and from then on advances only by its own
`next`. At every ply the two sides are compared on:
- the legal-move sets, in canonical form;
- the full state, the engine's mapped through the converter;
- terminal, and the goal values;
- the stale-freeze invariant: no opponent piece is frozen when a turn
  starts.

This is the test that makes the GDL a complete statement of the rules:
the old cross-validation injected engine facts before every comparison,
so it never ran the GDL's own transitions. Its first runs found eight
bugs (#425, #427-#432).

Each scenario must actually reach what it exists for (the third
occurrence forbidden, the Tiny Endgame switching on, resetting and
off, every promotion form, ...): a test that never reaches its rule
proves nothing, so the counts are asserted too.

The long version (hundreds of games, no cap) is tools/gdl_lockstep.py.

The engine plays WITH its Tiny Endgame rule (lockstep_scenarios.ENGINE_TINY)
since the GDL states the activation (#539).
"""

import collections
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'src'))
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')

import pygame  # noqa: E402
pygame.init()

from ggp import lockstep  # noqa: E402
from ggp.lockstep_scenarios import (  # noqa: E402
    from_position, royal_capturing_promotions, scenarios, scripted_then)

GDL = os.path.join(HERE, '..', 'docs', 'gdl', 'integrated.gdl')

#: (scenario, seeds, ply cap). Random opening games run to the end.
PLAN = [
    ('opening', range(3), None),
    ('repetition_kings', range(2), 250),
    ('repetition_rooks', range(2), 250),
    ('repetition_queens', range(2), 250),
    ('repetition_queen_moves', range(2), 250),
    ('repetition_knights', range(2), 250),
    ('repetition_bishops', range(2), 250),
    ('repetition_boulder', range(2), 250),
    ('repetition_pawns_sideways', range(2), 250),
    ('repetition_transform', range(2), 250),
    ('repetition_manipulate', range(2), 250),
    ('identity_frozen', range(1), 250),
    ('identity_invulnerable', range(1), 250),
    ('identity_armed', range(1), 250),
    ('identity_moved_queen', range(1), 250),
    ('identity_moved_knight', range(1), 250),
    ('identity_boulder_memory', range(1), 250),
    ('identity_intersection', range(1), 250),
    ('identity_two_ways_knight_queen', range(1), 250),
    ('identity_two_ways_crossing', range(1), 250),
    ('tiny_balance', range(3), 300),
    ('tiny_activate_by_capture', range(3), 300),
    ('tiny_boulder', range(3), 300),
    ('tiny_by_promotion', range(3), 300),
    ('tiny_promotion_takes_royal', range(4), 300),
    ('tiny_manipulated_promotion_takes_royal', range(4), 300),
    ('tiny_limit', range(3), 300),
    ('tiny_rare_captures', range(6), 300),
    ('promotion', range(6), 300),
    ('double_manipulation_knight', range(4), 200),
    ('bishops', range(4), 300),
]

_RESULTS = {}


def _play(name, seed, cap):
    key = (name, seed)
    if key not in _RESULTS:
        engine, ggp, policy = scenarios()[name][0](GDL, seed)
        _RESULTS[key] = lockstep.play_tracked(engine, ggp, policy,
                                              max_plies=cap)
    return _RESULTS[key]


@pytest.mark.parametrize('name,seed,cap', [
    (name, seed, cap) for name, seeds, cap in PLAN for seed in seeds])
def test_the_gdl_and_the_engine_agree_at_every_ply(name, seed, cap):
    _play(name, seed, cap)       # raises lockstep.Disagreement


def _totals(names):
    total = collections.Counter()
    forms = set()
    for name, seeds, cap in PLAN:
        if name not in names:
            continue
        for seed in seeds:
            _winner, seen = _play(name, seed, cap)
            for key, value in seen.items():
                if key == 'promotions':
                    forms |= set(value)
                else:
                    total[key] += value
    return total, forms


def test_the_scenarios_reach_what_they_are_for():
    total, forms = _totals({name for name, _s, _c in PLAN})
    assert total['repetition_blocks'] >= 50, total
    assert total['manipulated_jump_captures'] >= 1, total
    assert total['jump_captures'] >= 1, total
    assert total['reactive_captures'] >= 1, total
    assert total['transforms'] >= 5, total
    assert total['manipulations'] >= 20, total
    assert forms >= {'queen', 'rook', 'bishop', 'knight'}, forms


REPETITION_SCENARIOS = [name for name, _s, _c in PLAN
                        if name.startswith(('repetition_', 'identity_'))]


@pytest.mark.parametrize('name', REPETITION_SCENARIOS)
def test_each_repetition_scenario_forbids_a_third_occurrence(name):
    """Every kind of reversible turn is made to repeat (#450): mutation
    testing showed the guard on most legal rules was never exercised
    while only kings, rooks and queens repeated."""
    total, _forms = _totals({name})
    assert total['repetition_blocks'] >= 1, (name, total)


def test_the_manipulation_scenario_manipulates():
    total, _forms = _totals({'repetition_manipulate'})
    assert total['manipulations'] >= 20, total


ROYAL_PROMOTIONS = [
    (name, index, layout)
    for name, layouts in sorted(royal_capturing_promotions().items())
    for index, layout in enumerate(layouts)]


@pytest.mark.parametrize('name,index,layout', ROYAL_PROMOTIONS,
                         ids=['{}-{}'.format(n, i)
                              for n, i, _l in ROYAL_PROMOTIONS])
def test_a_promotion_that_takes_a_royal_measures_without_it(name, index,
                                                            layout):
    """#570: a promotion that captures a royal and switches the Tiny
    Endgame on records the distance of the RESULTING position (known by
    hand), not the distance to the royal it just captured. Before the
    fix the GDL recorded the ghost distance."""
    pieces, mover, term, distance, ghost = layout
    assert distance != ghost            # the case tells the two apart
    engine, ggp = from_position(GDL, pieces, mover=mover)
    assert not engine.board.tiny_endgame_active
    # compare_state=False: the asserts below name the values themselves.
    lockstep.play(engine, ggp, scripted_then([term], None), max_plies=1,
                  compare_state=False)
    counts = sorted(f for f in ggp.state
                    if isinstance(f, tuple) and f[0] == 'distance_count')
    assert ('tiny_endgame_active',) in ggp.state
    assert counts == [('distance_count', str(distance), '1')], counts
    assert engine.board.tiny_endgame_active
    assert [(d, n) for d, n in enumerate(engine.board.distance_counts)
            if n] == [(distance, 1)]


@pytest.mark.parametrize('name', sorted(royal_capturing_promotions()))
def test_the_royal_promotion_scenarios_switch_the_rule_on(name):
    total, _forms = _totals({name})
    assert total['tiny_activated'] >= 1, (name, total)


def test_a_stale_freeze_is_caught():
    """The invariant itself bites: a freeze left on an opponent piece
    is reported."""
    facts = {('cell', 'e', '4', 'black', 'rook'),
             ('manipulation_freeze', 'e', '4')}
    assert lockstep.stale_freezes(facts, 'white') == [('e', '4')]
    assert lockstep.stale_freezes(facts, 'black') == []
