"""#589: successor states are held as 128-bit digests. They are only
compared for equality, so the digest must give exactly the answers the
full state gave: equal states equal digests, different states (facts or
GDL-III history) different digests, and old full-state values still
compare correctly against new digests."""

import lgref  # noqa: F401
from lgref.bench import ablation_metrics as am
from lgref.bench import behaviour as B
from lgref.bench import wellformed as W


def test_equal_states_give_equal_digests_whatever_the_order():
    a = frozenset([('cell', 1, 'x'), ('control', 'o')])
    b = frozenset([('control', 'o'), ('cell', 1, 'x')])
    assert B.successor_key(a) == B.successor_key(b)
    assert len(B.successor_key(a)) == 16


def test_different_states_give_different_digests():
    a = frozenset([('cell', 1, 'x')])
    b = frozenset([('cell', 1, 'o')])
    c = frozenset([('cell', '1', 'x')])      # a string, not an int
    keys = {B.successor_key(s) for s in (a, b, c, frozenset())}
    assert len(keys) == 4


def test_a_positions_history_is_part_of_its_digest():
    facts = [('step', 2)]
    p1 = W.Position(facts, ((('a', 'yes'),),))
    p2 = W.Position(facts, ((('a', 'no'),),))
    assert B.successor_key(p1) != B.successor_key(p2)
    assert B.successor_key(p1) != B.successor_key(frozenset(facts))
    assert B.successor_key(p1) == B.successor_key(
        W.Position(facts, ((('a', 'yes'),),)))


def test_a_digest_passes_through():
    key = B.successor_key(frozenset([('x',)]))
    assert B.successor_key(key) == key


def _beh(successor):
    beh = B.Behaviour()
    beh.loads = True
    beh.roles = ('r',)
    beh.terminal = {0: False}
    beh.legal = {(0, 'r'): frozenset(['m'])}
    beh.next = {(0, ('m',)): successor}
    return beh


def test_old_full_states_and_new_digests_compare_as_the_states_do():
    s1 = frozenset([('cell', 1, 'x')])
    s2 = frozenset([('cell', 2, 'x')])
    old_base, new_base = _beh(s1), _beh(B.successor_key(s1))
    # The same successor, stored the old way and the new way: no change.
    assert not B.changes_anything(old_base, new_base)
    assert am.atoms(old_base) == am.atoms(new_base)
    # A different successor is still a change, whichever way it is held.
    assert B.changes_anything(old_base, _beh(B.successor_key(s2)))
    assert B.changes_anything(new_base, _beh(s2))
    agree = B.agreement(old_base, _beh(s2), _beh(B.successor_key(s2)))
    assert agree['precision'] == 1.0 and agree['recall'] == 1.0


def test_behaviour_stores_digests_of_the_real_successors():
    text = '\n'.join([
        'role(r)', 'init(n(0))', 'legal(r,inc) :- true(n(0))',
        'next(n(1)) :- does(r,inc)', 'terminal :- true(n(1))',
        'goal(r,100) :- true(n(1))'])
    game = W.open_game(text)
    start = frozenset(game.state)
    expected = W.successor(game, start, {'r': 'inc'})
    beh = B.behaviour(text, [start])
    (_key, value), = beh.next.items()
    assert value == B.successor_key(expected)
    assert expected != start
