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


def test_restrict_paths_agree():
    atoms = {('legal', i, 'x', 'm') for i in range(10)} | {('terminal', 3)}
    index = rc.by_state(atoms)
    for keep in ({1, 3}, set(range(10)), set(), {3, 99}):
        want = frozenset(a for a in atoms if a[1] in keep)
        assert rc.restrict(atoms, keep) == want
        assert rc.restrict(atoms, keep, index=index) == want
    assert rc.restrict(atoms, set(range(10)), n_states=10) == atoms


def test_fast_compare_equals_the_primary_compare():
    import random
    from lgref.bench import v22_display as vd, v22_reach as vr
    rnd = random.Random(0)
    universe = [('legal', i, 'r', m) for i in range(30) for m in 'abc'] + \
        [('next', i, 'j', i + 1) for i in range(30)]
    for _ in range(20):
        owners = {o: frozenset(rnd.sample(universe, 25)) for o in 'pqrs'}
        ca = frozenset(rnd.sample(universe, 40))
        for rule in owners:
            assert vr.compare(ca, owners[rule], owners, rule) == \
                vd.compare_changed(ca, owners[rule], owners, rule)


def test_exp1_window_ranks_valid_changing_rows_by_exactness():
    from lgref.bench import exp1_reach as er

    def row(proc, group, exact, valid=True, empty=False, changes=True):
        return {'procedure': proc, 'group': group, 'valid': valid,
                'empty': empty, 'changes': changes,
                'changes_by_ref': {'c': {'ablation': {'exactness': exact}}}}
    rows = [row('ownership', 3, 50), row('ownership', 1, 7),
            row('delete_group', 1, 7), row('ownership', 2, 0, valid=False),
            row('ownership', 4, 1, empty=True),
            row('ownership', 5, 2, changes=False), row('ownership', 6, 9)]
    assert er.ranked(rows, 'c') == [(7, 'delete_group', 1),
                                    (7, 'ownership', 1), (9, 'ownership', 6),
                                    (50, 'ownership', 3)]
    assert er.ranked(rows, 'other') == []
