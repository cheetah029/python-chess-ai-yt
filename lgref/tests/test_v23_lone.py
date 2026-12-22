"""Amendment 12k (#634): placing statements left alone in a group (lgref.identify.v23_lone).

Hand-built known-answer cases, order independence, and 12k against 12j on the 18 dev games."""

import itertools

import pytest

from ggp.infix import parse_infix
from lgref.bench import catalog, methods
from lgref.identify import v23_lone
from lgref.identify.clauses import load, normalize


def _nodes(text):
    nodes = normalize(parse_infix(text))
    return nodes, {n.index: n.node_id for n in nodes}


def _place(text, groups, setup=()):
    nodes, ids = _nodes(text)
    gs = [frozenset(ids[i] for i in g) for g in groups]
    placed, new_setup, moves = v23_lone.place_lone(nodes, gs, frozenset(ids[i] for i in setup))
    back = {v: k for k, v in ids.items()}
    return ({frozenset(back[s] for s in g) for g in placed}, {back[s] for s in new_setup},
            [(back[s], t) for s, t in moves])


# 0 role, 1 next(cell) writer, 2 row helper, 3 terminal (uses row), 4 goal (uses row), 5 init
USERS_ONE_GROUP = """
role(p)
next(cell(X)) :- does(p,mark(X))
row(X) :- true(cell(X))
terminal :- row(X)
goal(p,100) :- row(X)
init(cell(0))
"""


def test_a_helper_joins_its_users_group():
    # row (#2) reads cell, which #1 writes in another group: users come first, so it joins {3, 4}
    groups, _setup, moves = _place(USERS_ONE_GROUP, [{0, 1}, {2}, {3, 4}], setup={5})
    assert groups == {frozenset({2, 3, 4}), frozenset({0, 1})}
    assert [m[0] for m in moves] == [2]


def test_users_in_two_groups_it_stays():
    groups, _setup, moves = _place(USERS_ONE_GROUP, [{0, 1, 3}, {2}, {4, 5}])
    assert frozenset({2}) in groups and not moves


# 0 role, 1-3 step counter, 4 terminal reads step(4), 5 legal noop, 6 init
STEPS = """
role(p)
next(step(2)) :- true(step(1))
next(step(3)) :- true(step(2))
next(step(4)) :- true(step(3))
terminal :- true(step(4))
legal(p,noop) :- true(step(1))
init(step(1))
"""


def test_no_users_one_writer_group_it_joins():
    groups, _s, moves = _place(STEPS, [{0, 5}, {1, 2, 3}, {4}], setup={6})
    assert frozenset({1, 2, 3, 4}) in groups and len(moves) == 1


def test_two_writer_groups_it_stays():
    groups, _s, moves = _place(STEPS, [{0, 3, 5}, {1, 2}, {4}], setup={6})
    assert frozenset({4}) in groups and not moves


def test_decisions_read_the_grouping_as_given():
    # two groups write step ({0,1,2,5} and the lone {3}), so #4 stays, even though #3 itself moves:
    # #3 (a next statement, no users) reads step, written only by {0,1,2,5} besides itself, so it joins
    groups, _s, moves = _place(STEPS, [{0, 1, 2, 5}, {3}, {4}], setup={6})
    assert groups == {frozenset({0, 1, 2, 3, 5}), frozenset({4})}
    assert [m[0] for m in moves] == [3]


def test_never_joins_another_lone_statement():
    # #4's only writer group is the lone {3}: it does not join it
    groups, _s, moves = _place(STEPS, [{0, 1, 2, 5}, {3}, {4}], setup={6})
    assert frozenset({4}) in groups


# the same game written through helpers: holds(F) :- true(F); after(...) + a generic next
HELPERS = """
role(p)
holds(F) :- true(F)
after(step(2),R,M) :- holds(step(1))
after(step(3),R,M) :- holds(step(2))
after(step(4),R,M) :- holds(step(3))
next(F) :- does(R,M) & after(F,R,M)
terminal :- holds(step(4))
legal(p,noop) :- holds(step(1))
init(step(1))
"""


def test_a_fluent_reached_through_helpers():
    flow = v23_lone.Flow(_nodes(HELPERS)[0])
    _nodes_, ids = _nodes(HELPERS)
    assert flow.reads[ids[6]] == {'step'}               # terminal :- holds(step(4))
    assert flow.writes[ids[4]] == {'step'}              # after(step(4),R,M) :- ...
    assert flow.writes[ids[5]] == set()                 # the generic next writes no named fluent
    groups, _s, moves = _place(HELPERS, [{0, 1, 7}, {2, 3, 4, 5}, {6}], setup={8})
    assert frozenset({2, 3, 4, 5, 6}) in groups and len(moves) == 1


def test_a_lone_role_fact_joins_the_setup_group():
    groups, setup, moves = _place(STEPS, [{0}, {1, 2, 3, 4}, {5}], setup={6})
    assert setup == {0, 6} and moves[0] == (0, 'setup')
    assert frozenset({0}) not in groups


def test_no_setup_group_the_role_fact_stays():
    groups, setup, moves = _place(STEPS, [{0}, {1, 2, 3, 4}, {5, 6}], setup=())
    assert frozenset({0}) in groups and setup == set() and not moves


def test_nothing_alone_nothing_changes():
    groups, setup, moves = _place(STEPS, [{0, 5}, {1, 2, 3, 4}], setup={6})
    assert groups == {frozenset({0, 5}), frozenset({1, 2, 3, 4})} and setup == {6} and not moves


@pytest.mark.parametrize('text,groups,setup', [
    (USERS_ONE_GROUP, [{0, 1}, {2}, {3, 4}], {5}),
    (STEPS, [{0}, {1, 2, 3}, {4}, {5}], {6}),
    (HELPERS, [{0}, {1, 7}, {2, 3, 4, 5}, {6}], {8}),
])
def test_order_does_not_matter(text, groups, setup):
    want = _place(text, groups, setup)[:2]
    for perm in itertools.permutations(groups):
        assert _place(text, list(perm), setup)[:2] == want


def _index_groups(method, game):
    nodes = load(catalog.game_path(game))
    g = method(nodes)
    return ({frozenset(int(s.split('#')[1]) for s in grp) for grp in g.groups},
            frozenset(int(s.split('#')[1]) for s in g.info.get('setup') or ()))


@pytest.mark.parametrize('game', catalog.in_split('dev'))
def test_12k_equals_12j_except_montyhall_and_peg(game):
    k, ks = _index_groups(methods.lgref_v23_c3f12k, game)
    j, js = _index_groups(methods.lgref_v23_c3f12j, game)
    if game == 'montyhall':
        assert j - k == {frozenset({23, 24, 25}), frozenset({26})}
        assert k - j == {frozenset({23, 24, 25, 26})} and ks == js
    elif game == 'peg_solitaire':
        assert ks == js | {0}
        assert j - k == {frozenset({0}), js} and k - j == {ks}
    else:
        assert (k, ks) == (j, js)


def test_12k_is_registered_beside_12j():
    assert 'lgref_v23_c3f12k' in methods.SEEDED and 'lgref_v23_c3f12j' in methods.SEEDED
    assert methods.run('lgref_v23_c3f12k', load(catalog.game_path('montyhall'))).method == 'lgref_v23_c3f12k'
