"""One group for each thing the game remembers (2026-12-30, the user on Royal Chess's boulder): `one_per_memory`, `records_home`
and `own_copies`, on small texts whose right answer is known, each also with a case in which nothing may change."""
import pytest

from ggp.infix import parse_infix
from lgref.identify import v23_order
from lgref.identify.clauses import normalize


def _view(text):
    nodes = normalize(parse_infix(text))
    return nodes, [n.node_id for n in nodes]


def _numbers(groups, ids):
    return sorted(sorted(ids.index(s) for s in g) for g in groups)


STONE = """
stone_moved :- does(P, push(X))
next(rest(2)) :- stone_moved
next(rest(1)) :- true(rest(2)) & ~stone_moved
next(rest(0)) :- true(rest(1)) & ~stone_moved
next(before(X)) :- true(before(X)) & ~stone_moved
next(fresh) :- true(fresh) & ~stone_moved
next(between) :- true(between) & ~stone_moved
next(before(X)) :- does(P, push(Y)) & true(stone(X))
next(stone(Y)) :- does(P, push(Y))
legal(P, push(Y)) :- role(P) & square(Y) & true(rest(0)) & ~true(before(Y))
role(white)
square(a)
"""


def test_each_memory_is_a_rule():
    view, ids = _view(STONE)
    got = v23_order.one_per_memory(view, [{ids[i] for i in range(7)}, {ids[i] for i in (7, 8, 9)}, {ids[10], ids[11]}])
    # how long the stone rests; where it stood before, with the rule that sets it; that it has not moved, said twice
    assert _numbers(got, ids) == [[0, 1, 2, 3], [0, 4, 7], [0, 5, 6], [8, 9], [10, 11]]


def test_a_memory_that_asks_for_another_stays_with_it():
    view, ids = _view(STONE.replace('next(before(X)) :- true(before(X)) & ~stone_moved',
                                    'next(before(X)) :- true(before(X)) & ~true(rest(0)) & ~stone_moved'))
    got = v23_order.one_per_memory(view, [{ids[i] for i in range(7)}, {ids[i] for i in (7, 8, 9)}, {ids[10], ids[11]}])
    assert _numbers(got, ids)[0] == [0, 1, 2, 3, 4]


@pytest.mark.parametrize('more', [7, 9])
def test_a_group_about_a_move_is_left_alone(more):
    view, ids = _view(STONE)
    groups = [{ids[i] for i in (*range(7), more)}, {ids[i] for i in {7, 8, 9} - {more}}, {ids[10], ids[11]}]
    assert _numbers(v23_order.one_per_memory(view, groups), ids) == _numbers(groups, ids)


def test_no_statement_is_left_alone_by_a_memory():
    view, ids = _view("""
next(day) :- true(day)
next(night) :- true(night) & ~dawn
dawn :- true(clock(6))
next(clock(6)) :- true(clock(5))
""")
    groups = [{ids[0], ids[1], ids[2]}, {ids[3]}]
    assert _numbers(v23_order.one_per_memory(view, groups), ids) == _numbers(groups, ids)


TAKEN = """
next(taken(T)) :- true(taken(T))
next(taken(T)) :- does(P, walk(X, Y)) & true(at(Y, T))
next(taken(T)) :- does(P, jump(X, Y)) & true(at(Y, T))
next(taken(T)) :- does(P, roll(Y)) & true(at(Y, T))
next(at(Y, stone)) :- does(P, roll(Y))
legal(P, roll(Y)) :- role(P) & true(at(Y, T))
role(white)
"""


def test_a_record_goes_where_the_others_are():
    view, ids = _view(TAKEN)
    got = v23_order.records_home(view, [{ids[0], ids[1], ids[2]}, {ids[3], ids[4], ids[5]}, {ids[6]}])
    assert _numbers(got, ids) == [[0, 1, 2, 3], [4, 5], [6]]


def test_a_record_that_asks_something_else_stays_with_its_move():
    view, ids = _view(TAKEN.replace('does(P, roll(Y)) & true(at(Y, T))\n', 'does(P, roll(T))\n'))
    groups = [{ids[0], ids[1], ids[2]}, {ids[3], ids[4], ids[5]}, {ids[6]}]
    assert _numbers(v23_order.records_home(view, groups), ids) == _numbers(groups, ids)


def test_no_home_without_more_than_half():
    view, ids = _view(TAKEN)
    groups = [{ids[0], ids[1]}, {ids[2], ids[6]}, {ids[3], ids[4], ids[5]}]
    assert _numbers(v23_order.records_home(view, groups), ids) == _numbers(groups, ids)


COPY = """
enemy(P, X) :- true(at(X, Q)) & other(P, Q)
over(P, X) :- true(at(X, Q)) & other(P, Q)
safe(P) :- does(P, jump(X)) & over(P, X)
next(safe(P)) :- safe(P)
legal(P, hit(X)) :- role(P) & enemy(P, X)
role(white)
other(white, black)
"""


class _Grouping:
    def __init__(self, groups, info):
        self.groups, self.core, self.info = groups, list(groups), info


def _copies(text, groups):
    nodes, ids = _view(text)
    out = v23_order.own_copies(_Grouping([frozenset(ids[i] for i in g) for g in groups], {'twins': {ids[1]: ids[0]}}), nodes)
    assert out.core == out.groups
    return _numbers(out.groups, ids)


def test_a_copy_stands_with_its_own_users():
    text = COPY + 'goal(P, 0) :- role(P) & enemy(P, a)\n'          # `enemy` is asked in two groups, `over` in one
    assert _copies(text, [(0, 1, 6), (2, 3), (4, 5), (7,)]) == [[0, 6], [1, 2, 3], [4, 5], [7]]


def test_a_copy_whose_users_are_in_two_groups_stays():
    text = COPY + 'goal(P, 0) :- role(P) & over(P, a) & enemy(P, a)\n'
    groups = [(0, 1, 6), (2, 3), (4, 5), (7,)]
    assert _copies(text, groups) == [list(g) for g in groups]


def test_no_statement_is_left_alone_by_two_copies():
    groups = [(0, 1, 6), (2, 3), (4, 5)]                            # both would go, and the table of who plays whom stay alone
    assert _copies(COPY, groups) == [list(g) for g in groups]
