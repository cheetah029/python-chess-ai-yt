"""The large Paper A development games (#491), added on 2026-12-05.

Every earlier development game has at most 75 statements, so none could
show whether a grouping method lumps many rules into one group. These
games were written, after the V1, V2.0 and V2.1 freezes, to have 300 or
more statements drawn mostly from many distinct rules.

What is pinned here, and why:

  - each is infix HRF, loads, has at least 300 statements (as
    `lgref.identify.clauses.load` counts them), and is in the
    development set;
  - each agrees with an independent plain-Python implementation
    (`lgref.bench.simulators`) in every visited state of seeded random
    games, and that comparison FAILS on mutated descriptions;
  - hand-built positions whose answers are known from the rules in
    plain words: the rules random play rarely reaches (a chapel, a
    lamb, a woodcutter's wage on top of tax, starving and freezing at
    once, a loan at the end) are checked here directly;
  - the reference sheet lists exactly the statements and is marked
    provisional; the variants apply, are well-formed and discriminate;
    the annotation packet is current.

Both implementations of each game were written by Claude, so agreement
rules out encoding slips, not a misreading of the rules both share.
No grouping method is run here.
"""

import os

import pytest

import lgref  # noqa: F401  (puts src/ on the path)
from lgref.bench import annotation, catalog, probes, wellformed
from lgref.bench.simulators import SIMULATORS
from lgref.identify.clauses import load

LARGE = ('homestead',)
RES = ('wood', 'stone', 'grain', 'coin', 'wool', 'fruit', 'cloth')


def _text(game):
    with open(catalog.game_path(game)) as handle:
        return handle.read()


def homestead_state(phase='red', round=1, forest=4, price=2, built=(),
                    flags=(), **values):
    """Every fact of a homestead state. `values` such as red_wood=3 or
    blue_houses=1 override the starting position; `built` holds
    (player, building) pairs and `flags` (flag, player) pairs."""
    start = dict(zip(RES, (2, 1, 1, 1, 0, 0, 0)))
    facts = ['phase(feeding)' if phase == 'feeding'
             else 'control({})'.format(phase),
             'round({})'.format(round), 'forest({})'.format(forest),
             'price({})'.format(price)]
    for p in ('red', 'blue'):
        for r in RES:
            facts.append('has({},{},{})'.format(
                p, r, values.pop('{}_{}'.format(p, r), start[r])))
        for k in ('farms', 'houses', 'flock', 'fame'):
            facts.append('{}({},{})'.format(
                k, p, values.pop('{}_{}'.format(p, k), 0)))
    assert not values, values
    facts += ['built({},{})'.format(p, b) for p, b in built]
    facts += ['{}({})'.format(f, p) for f, p in flags]
    return ' '.join(facts)


def _game_at(game, facts):
    g = wellformed.open_game(_text(game))
    g.state = probes._state(facts)
    return g


def _legal(game, facts, role):
    return _game_at(game, facts).legal_moves(role)


def _after(game, facts, joint):
    g = _game_at(game, facts)
    g.step({r: probes._term(m) for r, m in joint.items()})
    return frozenset(g.state)


def _sim_after(game, facts, joint):
    sim = SIMULATORS[game]()
    return sim.next(frozenset(probes._state(facts)),
                    {r: probes._term(m) for r, m in joint.items()})


# ---- the set ------------------------------------------------------------

def test_the_large_games_are_development_games():
    assert set(LARGE) == set(catalog.LARGE_DEV)
    for game in LARGE:
        assert catalog.game(game).split == 'dev'
        assert game not in catalog.FROZEN_DEV
    # the relatives of dev games (#559) and batch 3 (#578) joined later
    assert set(catalog.in_split('dev')) == (set(catalog.FROZEN_DEV)
                                            | set(LARGE)
                                            | set(catalog.RELATIVES_DEV)
                                            | set(catalog.BATCH3_DEV))


@pytest.mark.parametrize('game', LARGE)
def test_infix_large_and_loads(game):
    text = _text(game)
    assert '(<=' not in text
    assert 'after the V1, V2.0 and V2.1 freezes' in text
    assert len(load(catalog.game_path(game))) >= 300
    g = wellformed.open_game(text)
    assert not g.is_terminal()


def test_homestead_statement_count():
    assert len(load(catalog.game_path('homestead'))) == 303


@pytest.mark.parametrize('game', LARGE)
def test_agrees_with_simulator(game):
    text = _text(game)
    states, mode = wellformed.walk(text, games=40, seed=2)
    assert 'random' in mode and len(states) > 500
    assert wellformed.check(text, states, SIMULATORS[game]()) == []


@pytest.mark.parametrize('game,old,new', [
    ('homestead', 'season(6,autumn)\n', 'season(6,summer)\n'),
    ('homestead', 'cost(house,stone,2)\n', 'cost(house,stone,1)\n'),
    ('homestead', 'price(P,wool,2) :- role(P)\n',
     'price(P,wool,1) :- role(P)\n'),
    ('homestead', '~true(built(P,wall)) & ~true(guarded(P))\n',
     '~true(built(P,wall))\n'),
    ('homestead', 'renown(house,2)\n', 'renown(house,1)\n'),
    ('homestead', 'next(forest(M)) :- regrows & true(forest(F)) & '
     'gain(F,1,M)\n', 'next(forest(F)) :- regrows & true(forest(F))\n'),
    ('homestead', 'stored(N,4) :- less(4,N)\n',
     'stored(N,3) :- less(4,N)\n'),
])
def test_simulator_comparison_fails_on_a_mutant(game, old, new):
    text = _text(game)
    assert text.count(old) == 1
    mutant = text.replace(old, new)
    states, _mode = wellformed.walk(mutant, games=40, seed=0)
    assert wellformed.check(mutant, states, SIMULATORS[game]())


# ---- homestead: hand-built positions ------------------------------------

def _both(facts, joint):
    """The successor by the description and by the simulator, which
    must agree; returned once."""
    got = _after('homestead', facts, joint)
    assert got == _sim_after('homestead', facts, joint)
    return got


def test_chapel_needs_two_houses_and_exempts_from_tax():
    rich = dict(red_wood=4, red_stone=4, red_coin=4)
    one = homestead_state(red_houses=1, **rich)
    assert ('build', 'chapel') not in _legal('homestead', one, 'red')
    two = homestead_state(red_houses=2, **rich)
    assert ('build', 'chapel') in _legal('homestead', two, 'red')
    after = _both(two, {'red': 'build(chapel)', 'blue': 'noop'})
    assert ('fame', 'red', '3') in after
    assert ('has', 'red', 'coin', '3') in after
    autumn = homestead_state(phase='feeding', round=5, red_coin=4,
                             blue_coin=4, built=[('red', 'chapel')])
    after = _both(autumn, {'red': 'noop', 'blue': 'noop'})
    assert ('has', 'red', 'coin', '4') in after      # exempt
    assert ('has', 'blue', 'coin', '3') in after     # taxed


def test_wage_tax_and_bandits_stack_and_stop_at_zero():
    autumn = homestead_state(phase='feeding', round=5, red_coin=3,
                             flags=[('hired', 'red')])
    after = _both(autumn, {'red': 'noop', 'blue': 'noop'})
    assert ('has', 'red', 'coin', '1') in after      # wage + tax
    bandits = homestead_state(phase='feeding', round=4, red_coin=1,
                              blue_coin=0, flags=[('hired', 'red'),
                                                  ('hired', 'blue')])
    after = _both(bandits, {'red': 'noop', 'blue': 'noop'})
    assert ('has', 'red', 'coin', '0') in after      # 2 owed, 1 held
    assert ('hired', 'red') in after
    assert ('hired', 'blue') not in after            # unpaid: leaves


def test_starving_and_freezing_cost_two_fame():
    state = homestead_state(phase='feeding', round=7, red_houses=1,
                            red_grain=0, red_wood=0, red_fame=3)
    assert _legal('homestead', state, 'red') == ['starve']
    after = _both(state, {'red': 'starve', 'blue': 'noop'})
    assert ('fame', 'red', '1') in after
    floor = state.replace('fame(red,3)', 'fame(red,1)')
    assert ('fame', 'red', '0') in _both(floor, {'red': 'starve',
                                                 'blue': 'noop'})


def test_fruit_feeds_and_the_orchard_grows_fruit():
    state = homestead_state(phase='feeding', round=1, red_houses=1,
                            red_grain=0, red_fruit=2,
                            built=[('red', 'orchard')])
    assert _legal('homestead', state, 'red') == [('feed', 'fruit')]
    after = _both(state, {'red': 'feed(fruit)', 'blue': 'noop'})
    assert ('has', 'red', 'fruit', '2') in after     # -1 eaten, +1 grown


def test_lamb_in_spring_and_wolves_in_winter():
    spring = homestead_state(phase='feeding', round=2, red_flock=2,
                             red_wool=3)
    after = _both(spring, {'red': 'noop', 'blue': 'noop'})
    assert ('flock', 'red', '3') in after
    assert ('has', 'red', 'wool', '4') in after      # 3 + 2, capped
    winter = homestead_state(phase='feeding', round=7, red_flock=3,
                             blue_flock=2, flags=[('guarded', 'blue')])
    after = _both(winter, {'red': 'noop', 'blue': 'noop'})
    assert ('flock', 'red', '2') in after
    assert ('flock', 'blue', '2') in after           # the dog guards


def test_chop_with_a_woodcutter_and_a_clearcut():
    state = homestead_state(forest=2, red_wood=0, red_fame=2,
                            flags=[('hired', 'red')])
    after = _both(state, {'red': 'chop', 'blue': 'noop'})
    assert ('has', 'red', 'wood', '3') in after
    assert ('forest', '0') in after and ('fame', 'red', '1') in after
    bare = homestead_state(round=7, forest=0)
    assert 'chop' not in _legal('homestead', bare, 'red')


def test_grain_price_falls_after_a_sale_and_a_mill_adds_one():
    state = homestead_state(red_grain=2, red_coin=0,
                            built=[('red', 'mill')])
    after = _both(state, {'red': 'sell(grain)', 'blue': 'noop'})
    assert ('has', 'red', 'coin', '3') in after and ('price', '1') in after
    blue = homestead_state(phase='blue', price=1, blue_grain=1,
                           blue_coin=0)
    after = _both(blue, {'blue': 'sell(grain)', 'red': 'noop'})
    assert ('has', 'blue', 'coin', '1') in after


def test_raid_is_seasonal_and_stopped_by_a_wall():
    summer = homestead_state(round=3, red_coin=1, blue_grain=2)
    assert 'raid' in _legal('homestead', summer, 'red')
    after = _both(summer, {'red': 'raid', 'blue': 'noop'})
    assert ('has', 'blue', 'grain', '1') in after
    assert ('has', 'red', 'grain', '2') in after
    spring = homestead_state(round=1, red_coin=1, blue_grain=2)
    assert 'raid' not in _legal('homestead', spring, 'red')
    walled = homestead_state(round=3, red_coin=1, blue_grain=2,
                             built=[('blue', 'wall')])
    assert 'raid' not in _legal('homestead', walled, 'red')


def test_eight_fame_ends_the_game_and_a_loan_costs_standing():
    g = _game_at('homestead', homestead_state(red_fame=8, blue_fame=3))
    assert g.is_terminal()
    assert wellformed.goal_values(g, 'red') == {100}
    # Round 9: equal fame 4, but red owes a loan (-2) and blue holds
    # 2 cloth (+1).
    end = homestead_state(round=9, red_fame=4, blue_fame=4, blue_cloth=2,
                          flags=[('borrowed', 'red')])
    g = _game_at('homestead', end)
    assert g.is_terminal()
    assert wellformed.goal_values(g, 'blue') == {100}
    assert wellformed.goal_values(g, 'red') == {0}


def test_equal_standing_goes_to_coins_then_draws():
    end = homestead_state(round=9, red_fame=2, blue_fame=2, red_coin=3)
    g = _game_at('homestead', end)
    assert wellformed.goal_values(g, 'red') == {100}
    level = homestead_state(round=9, red_fame=2, blue_fame=2)
    g = _game_at('homestead', level)
    assert wellformed.goal_values(g, 'red') == {50}
    assert wellformed.goal_values(g, 'blue') == {50}


def test_drought_and_autumn_change_the_harvest():
    for rnd, want in ((3, '2'), (4, '3'), (5, '4')):
        state = homestead_state(round=rnd, red_farms=1, red_grain=1,
                                built=[('red', 'well')])
        after = _both(state, {'red': 'harvest', 'blue': 'noop'})
        assert ('has', 'red', 'grain', want) in after, rnd


# ---- references -----------------------------------------------------------

@pytest.mark.parametrize('game', LARGE)
def test_reference_sheet(game):
    sheet = annotation.reference(game)
    assert annotation.check_sheet(sheet) == []
    assert 'Claude' in sheet.author and 'NOT a human' in sheet.author
    assert sheet.shared() and sheet.ambiguous()


def test_homestead_has_many_distinct_rules():
    sheet = annotation.reference('homestead')
    rules = {r for row in sheet.rows for r in row['rules']}
    assert len(rules) == 46
    # No rule owns more than a sixth of the statements.
    sizes = [sum(1 for row in sheet.rows if r in row['rules'])
             for r in rules]
    assert max(sizes) <= len(sheet.rows) // 6


@pytest.mark.parametrize('game', LARGE)
def test_variants_discriminate_and_are_well_formed(game):
    assert probes.check_references(game) == []
    changes = probes.load_variants(game)[1]
    assert len(changes) >= 3
    base = _text(game)
    for change in changes:
        text = probes.variant_text(base, change)
        states, _ = wellformed.walk(text, games=30, seed=3)
        assert wellformed.check(text, states) == [], change


@pytest.mark.parametrize('game', LARGE)
def test_plain_words_rules_and_packet(game):
    assert game in annotation.RULES
    path = os.path.join(annotation.PACKET_DIR, game, 'sheet.csv')
    sheet = annotation.read_sheet(path, game)
    assert [r['statement'] for r in sheet.rows] == [
        t for _i, t in annotation.statements(game)]
    assert all(not r['rules'] for r in sheet.rows)
