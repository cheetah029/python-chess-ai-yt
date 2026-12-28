"""What blind readers of all of Royal Chess's groups found on 2026-12-28: gaps of pieces 11, 12 and 16.

A further piece ("what most moves set off is one rule", for what arms a bishop) was tried in five forms and dropped: each review found
ordinary games in which it put the effects of different moves together. Those games are kept here."""
import pytest

from ggp.infix import parse_infix
from lgref.bench import methods
from lgref.identify import clauses, v23_order

KINDS = ('step', 'jump', 'swap')


def _nodes(text):
    return clauses.normalize(parse_infix(text))


def _game(armed, kinds=KINDS, legal=KINDS + ('wait',)):
    """A board game whose moves arm a guard on another square; `armed`: the rule for one kind of move."""
    return '\n'.join(['role(p)', 'role(q)', 'init(at(1, p))', 'line(1, 2)', 'line(2, 1)']
                     + ['legal(P, %s(X, Y)) :- true(at(X, P)) & line(X, Y)' % k for k in legal]
                     + ['next(at(Y, P)) :- does(P, %s(X, Y))' % k for k in legal]
                     + [armed.replace('KIND', k) for k in kinds]
                     + ['terminal :- true(at(2, p))', 'goal(P, 100) :- role(P)'])


ARM = 'next(armed(G, Y)) :- does(P, KIND(X, Y)) & true(at(G, Q)) & line(G, X) & ~hit(G, KIND(X, Y))\n' \
      'hit(G, KIND(X, G)) :- does(P, KIND(X, G))'


def _home(text, groups):
    nodes = _nodes(text)
    ids = {n.index: n.node_id for n in nodes}
    at = {i: k for k, i in ids.items()}
    got = v23_order.strangers_home(nodes, [frozenset(ids[i] for i in g) for g in groups])
    return sorted(tuple(sorted(at[i] for i in g)) for g in got)


BETWEEN = """
    two(1, 3)
    two(3, 1)
    mid(1, 3, 2)
    mid(3, 1, 2)
    hop(X, Y) :- two(X, Y) & ~true(shut(X))
    legal(P, go(X, Y)) :- hop(X, Y) & true(turn(P))
    over(X, Y, Z) :- two(X, Y) & mid(X, Y, Z)
    next(gone(Z)) :- does(P, go(X, Y)) & over(X, Y, Z)"""


def test_a_table_that_nothing_in_its_group_uses_leaves():
    """`mid` stands with `hop`, which does not use it, as `between_rank` stood with the knight's step."""
    assert (2, 3) in _home(BETWEEN, [(0, 1, 2, 3, 4), (5,), (6, 7)])


def test_nobody_is_left_alone_by_it():
    text = BETWEEN.replace('    two(1, 3)\n    two(3, 1)\n', '    two(1, 3)\n')
    assert (3,) not in _home(text, [(0,), (1, 2, 3), (4,), (5, 6)])


def test_the_order_and_the_names_do_not_matter():
    text = _game(ARM)
    lines = text.split('\n')

    def groups(t, back):
        nodes = _nodes(t)
        at = {n.node_id: n.index for n in nodes}
        return {frozenset(back[at[s]] for s in g) for g in methods.run('lgref_v23', nodes).groups}
    n = len(lines)
    first = groups(text, list(range(n)))
    turned = [(7 * i + 3) % n for i in range(n)] if n % 7 else list(reversed(range(n)))
    assert sorted(turned) == list(range(n))
    other = '\n'.join(lines[i] for i in turned).replace('armed', 'ready').replace('step', 'zig')
    assert groups(other, turned) == first


FOLLOW = 'next(moved(Y)) :- does(P, KIND(X, Y))'
ARRIVE = [9, 10, 11, 12]            # `at` in _game: a family of its own, in every one of these


def _more(text):
    from lgref.identify import v2
    with v23_order.scope():
        nodes = v23_order.ranked_nodes(parse_infix(text))
        families = v2.action_families(nodes)
        shared = v23_order.shared_rules(families, nodes)
        more = v23_order.with_one_more(families, shared, nodes)
        assert set(more.values()) <= {families[s] for s in shared}
        at = {n.node_id: n.index for n in nodes}
        return sorted(at[s] for s in shared), sorted(at[s] for s in more)


def test_the_same_rule_with_one_more_condition_belongs_to_the_family():
    """Royal Chess's last-moved mark: six kinds of turn, and the plain move unless the piece is the boulder."""
    text = _game(FOLLOW) + '\nheavy(1)\nnext(moved(Y)) :- does(P, wait(X, Y)) & ~heavy(X)'
    last = text.count('\n')
    shared, more = _more(text)
    assert shared == ARRIVE + [13, 14, 15] and more == [last]


def test_not_with_two_more_conditions_or_for_another_fact_or_without_a_family():
    two = _game(FOLLOW) + '\nheavy(1)\nnext(moved(Y)) :- does(P, wait(X, Y)) & ~heavy(X) & ~heavy(Y)'
    assert _more(two)[1] == []
    other = _game(FOLLOW) + '\nheavy(1)\nnext(seen(Y)) :- does(P, wait(X, Y)) & ~heavy(X)'
    assert _more(other)[1] == []
    few = _game(FOLLOW, kinds=KINDS[:2]) + '\nheavy(1)\nnext(moved(Y)) :- does(P, wait(X, Y)) & ~heavy(X)'
    assert _more(few) == (ARRIVE, [])


def test_a_bridge_behind_another_name_is_read_like_the_bridge():
    """`next_helper` and `guarded_successor` on a game written with `after`: the family was lost behind the new name."""
    effects = ['after(armed(G), P, %s(X, Y)) :- role(P) & line(Y, X) & true(at(G, Q)) & line(G, X)' % k for k in KINDS]
    base = _game('').rstrip() + '\n' + '\n'.join(effects)
    direct = base + '\nnext(F) :- role(P) & does(P, M) & after(F, P, M)'
    behind = base + '\nnext(F) :- comes(F)\ncomes(F) :- role(P) & does(P, M) & after(F, P, M)'
    where = {i for i, line in enumerate(line for line in base.split('\n') if line.strip()) if line.startswith('after(')}
    assert len(where) == 3
    for text in (direct, behind):
        nodes = _nodes(text)
        at = {n.node_id: n.index for n in nodes}
        assert any(where <= {at[s] for s in g} for g in methods.run('lgref_v23', nodes).groups), text[-60:]


def _views(text):
    from lgref.identify import v23
    with v23_order.scope():
        nodes = v23_order.ranked_nodes(parse_infix(text))
        return {n.index for i, n in enumerate(nodes) if i in v23.view_forms([n.raw for n in nodes], v23.RULES_C3F12L)}


def test_a_table_is_no_effect_of_a_move():
    """`next(finished) :- does(P, step(X, Y)) & up(X, Y)`: the board's table was read as what the move brings about."""
    base = 'role(p)\nup(1, 2)\nup(2, 3)\nlast(3)\nlegal(P, step(X, Y)) :- role(P) & up(X, Y)\nterminal :- true(finished)\n'
    inline = base + 'next(finished) :- does(P, step(X, Y)) & up(X, Y) & last(Y)'
    helper = base + 'next(finished) :- does(P, step(X, Y)) & arrives(X, Y)\narrives(X, Y) :- up(X, Y) & last(Y)'
    after = base + 'next(F) :- does(P, M) & after(F, P, M)\nafter(finished, P, step(X, Y)) :- role(P) & up(X, Y) & last(Y)'
    for text in (inline, helper, after):
        assert not _views(text) & {1, 2, 3}, text[-70:]
    assert 7 in _views(helper) and 7 in _views(after)               # what does say what the move brings about is still read so


def test_a_table_that_two_groups_give_up_is_one_group_also_after_a_helper_has_moved():
    """`moved` hands back plain sets, on which the last step ended in an error (seen on Royal Chess only)."""
    text = BETWEEN + """
    far(X) :- two(X, Y) & ~true(shut(Y))
    legal(P, look(X)) :- far(X) & true(turn(P))
    next(seen(X)) :- does(P, look(X)) & far(X)"""
    got = _home(text, [(0, 1, 2, 3, 4), (5,), (6, 7, 8), (9, 10)])
    assert sorted(i for g in got for i in g) == list(range(11)) and (2, 3) in got
    nodes = _nodes(BETWEEN)
    ids = {n.index: n.node_id for n in nodes}
    table = [ids[2], ids[3]]
    twice = v23_order.strangers_home(nodes, [{ids[0], ids[1], ids[4], *table}, {ids[5], *table}, {ids[6], ids[7]}])
    assert len(set(map(frozenset, twice))) == len(twice)


def test_pieces_are_joined_again_only_below_their_own_limit():
    """Royal Chess's tiny endgame: a piece of 29 held the test of the position and the limit on distances, and shut out the
    switch between them."""
    import collections
    assert (v23_order.LARGE, v23_order.JOINED) == (30, 25)
    Node = collections.namedtuple('Node', 'node_id head_kind')

    def joined(*sizes):
        """Each piece is used by the next one."""
        pieces = [frozenset('%d_%d' % (k, i) for i in range(n)) for k, n in enumerate(sizes)]
        nodes = [Node(s, 'derived') for p in pieces for s in sorted(p)]
        users = {s: {'%d_0' % (k + 1)} if k + 1 < len(pieces) else set() for k, p in enumerate(pieces) for s in p}
        return sorted(map(len, v23_order.gather(pieces, nodes, users)))
    assert joined(10, 14) == [24]
    assert joined(10, 15) == [10, 15] and joined(12, 17) == [12, 17]            # 25 and 29 were joined before
    # of a chain that would be too large the join that brings the most is left out: 19 comes along with the 4
    assert joined(19, 4, 20) == [20, 23]


OPPOSITE = {'doors': ('open', 'open', 'shut', 'shut'), 'spells': ('burning', 'burning', 'frozen', 'frozen'), 'cards': ('hand', 'hand', 'table', 'table')}


@pytest.mark.parametrize('name', sorted(OPPOSITE))
@pytest.mark.parametrize('twice', (False, True))
def test_opposite_effects_stay_with_their_moves(name, twice):
    text = 'role(p)\nrole(q)\nthing(1)\nthing(2)\nproof(1, 2)'
    for kind, effect in zip(('one', 'two', 'three', 'four'), OPPOSITE[name]):
        text += '\nlegal(P, %s(T)) :- role(P) & thing(T) & true(ready(%s))\nnext(%s(T, %s)) :- does(P, %s(T))%s' % (
            kind, kind, name, effect, kind, ' & ~safe(T, %s(T))' % kind if twice else '')
        text += '\nsafe(T, %s(T)) :- thing(T) & proof(T, T)' % kind if twice else ''
    text += '\nterminal :- true(%s(1, %s))\ngoal(P, 100) :- role(P)' % (name, OPPOSITE[name][0])
    nodes, lines = _nodes(text), text.split('\n')
    at = {n.node_id: n.index for n in nodes}
    for g in methods.run('lgref_v23', nodes).groups:
        effects = {lines[at[s]].split(')) :-')[0].split(', ')[-1] for s in g if lines[at[s]].startswith('next(%s' % name)}
        assert len(effects) < 2, sorted(lines[at[s]] for s in g)
