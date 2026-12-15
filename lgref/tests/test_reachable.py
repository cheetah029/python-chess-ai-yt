"""The second removal analysis's reachability (removal-measure-
reachable-declaration.md): hand-built cases with known answers."""

from lgref.bench import reachable as rc

GAME = '\n'.join([
    'role(x)', 'role(y)',
    'init(control(x))', 'init(coin(x,0))',
    'legal(P,borrow) :- true(control(P)) & ~true(borrowed(P))',
    'legal(P,wait) :- true(control(P))',
    'next(borrowed(P)) :- does(P,borrow)',
    'next(borrowed(P)) :- true(borrowed(P))',
    'next(rich(P)) :- true(borrowed(P))',
    'next(control(y)) :- true(control(x))',
    'next(control(x)) :- true(control(y))',
    'terminal :- true(rich(x))',
    'goal(x,100) :- true(rich(x))', 'goal(y,0) :- true(rich(x))']) + '\n'
NO_BORROW = GAME.replace(
    'legal(P,borrow) :- true(control(P)) & ~true(borrowed(P))\n', '')


def test_base_game_produces_everything():
    can = rc.producer(GAME)
    assert can(('borrowed', 'x')) and can(('rich', 'x'))
    assert can(('control', 'y')) and can(('coin', 'x', '0'))


def test_variant_cannot_produce_what_only_a_removed_action_sets():
    can = rc.producer(NO_BORROW)
    assert not can(('borrowed', 'x'))
    assert not can(('rich', 'x'))           # depends on borrowed: chained
    assert can(('control', 'y'))            # still produced
    assert can(('coin', 'x', '0'))          # init


def test_persistence_alone_does_not_make_a_fact_producible():
    # the least fixed point: next(borrowed) :- true(borrowed) is no source
    can = rc.producer(NO_BORROW)
    assert not can(('borrowed', 'y'))


def test_a_variable_legal_move_keeps_every_action_playable():
    text = NO_BORROW + 'legal(P,M) :- true(control(P)) & choice(M)\n'
    assert rc.producer(text)(('borrowed', 'x'))


def test_static_indices_drop_states_with_an_unproducible_fact():
    states = [frozenset({('control', 'x')}),
              frozenset({('control', 'x'), ('borrowed', 'x')}),
              frozenset({('coin', 'x', '0')})]
    assert rc.static_indices(states, NO_BORROW) == {0, 2}
    assert rc.static_indices(states, GAME) == {0, 1, 2}


def test_zero_argument_facts_match_states():
    text = GAME + 'init(dealing)\n'
    assert rc.producer(text)(('dealing',))
    assert not rc.producer(GAME)(('dealing',))
