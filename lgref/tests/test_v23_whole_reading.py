"""What three blind readers of all of Royal Chess's groups found on 2026-12-28 (piece 27, and two gaps of piece 16)."""
import pytest

from ggp.infix import parse_infix
from lgref.bench import methods
from lgref.identify import clauses, v23_order

KINDS = ('step', 'jump', 'swap')


def _nodes(text):
    return clauses.normalize(parse_infix(text))


def _alike(text):
    """(the statements that the same rule for most moves takes in, how many families), without the sample game's own `at`: a piece
    arrives in the same way with every move, which is such a rule too (piece 11)."""
    lines = [line for line in text.split('\n') if line.strip()]
    with v23_order.scope():
        nodes = v23_order.ranked_nodes(parse_infix(text))
        got = {n.node_id: k for n in nodes for k in [v23_order.alike_for_most(nodes).get(n.node_id)]
               if k and not lines[n.index].startswith('next(at(')}
        return sorted(n.index for n in nodes if n.node_id in got), len(set(got.values()))


def _game(armed, kinds=KINDS, legal=KINDS + ('wait',)):
    """A board game whose moves arm a guard on another square; `armed`: the rule for one kind of move."""
    return '\n'.join(['role(p)', 'role(q)', 'init(at(1, p))', 'line(1, 2)', 'line(2, 1)']
                     + ['legal(P, %s(X, Y)) :- true(at(X, P)) & line(X, Y)' % k for k in legal]
                     + ['next(at(Y, P)) :- does(P, %s(X, Y))' % k for k in legal]
                     + [armed.replace('KIND', k) for k in kinds]
                     + ['terminal :- true(at(2, p))', 'goal(P, 100) :- role(P)'])


ARM = 'next(armed(G, Y)) :- does(P, KIND(X, Y)) & true(at(G, Q)) & line(G, X) & ~hit(G, KIND(X, Y))\n' \
      'hit(G, KIND(X, G)) :- does(P, KIND(X, G))'


def test_what_most_moves_set_off_elsewhere_is_one_family():
    where, families = _alike(_game(ARM))
    assert len(where) == 3 and families == 1
    where, families = _alike(_game(ARM + '\nnext(armed(G, Y)) :- does(P, KIND(X, Y)) & chief(G) & line(G, Y) & ~hit(G, KIND(X, Y))') + '\nchief(1)')
    assert len(where) == 6 and families == 1            # two forms for each move: still one


def test_not_if_too_few_moves_do_it():
    assert _alike(_game(ARM, kinds=KINDS[:2])) == ([], 0)                                     # two moves
    assert _alike(_game(ARM, legal=KINDS + ('wait', 'rest', 'pray'))) == ([], 0)              # three of six are not most


def test_not_what_the_move_itself_names_or_what_is_kept_or_counted():
    # the same for most moves without naming the move twice is for `shared_rules`
    assert _alike(_game('next(mark(Y)) :- does(P, KIND(X, Y))')) == ([], 0)
    assert _alike(_game('next(gold(P, M)) :- does(P, KIND(X, Y)) & true(gold(P, N)) & line(N, M)')) == ([], 0)
    assert _alike(_game('next(far(G)) :- does(P, KIND(X, Y)) & true(far(G)) & distinct(G, X)')) == ([], 0)
    # a rule by which it only stays is not asked: the three that arm are the family
    assert _alike(_game(ARM + '\nnext(armed(G, H)) :- does(P, KIND(X, Y)) & true(armed(G, H)) & distinct(G, X)')) == (
        [13, 16, 19], 1)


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
    rules = {i for i, line in enumerate(lines) if line.startswith('next(armed')}
    assert any(rules <= g for g in first)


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


def test_written_out_case_by_case_it_is_still_one():
    """`case_split`: the rows of a table as rules, so that the armed square is a number and no variable."""
    cases = '\n'.join('next(armed(%d)) :- does(P, KIND(%d, Y)) & true(at(%d, P)) & ~hit(%d, KIND(%d, Y))' % (g, x, x, g, x) for g, x in ((1, 2), (2, 1)))
    where, families = _alike(_game(cases + '\nhit(G, KIND(X, G)) :- does(P, KIND(X, G))'))
    assert len(where) == 6 and families == 1


def test_rules_that_only_deny_a_move_are_not_asked_and_do_not_count():
    keep = '\nshot(G) :- does(P, step(X, G))\n'
    direct = _game(ARM) + '\nnext(armed(G, H)) :- true(armed(G, H)) & ~does(p, step(1, 2)) & ~does(q, step(1, 2))'
    through = _game(ARM) + keep + 'next(armed(G, H)) :- true(armed(G, H)) & ~shot(G)'
    assert len(_alike(direct)[0]) == 3 and len(_alike(through)[0]) == 3
    none = _game(ARM, kinds=KINDS[:1]) + '\nnext(armed(G, Y)) :- line(G, Y) & ~does(p, jump(1, 2)) & ~does(p, swap(1, 2))'
    assert _alike(none) == ([], 0)


def test_a_rule_that_reads_its_own_fact_through_a_helper_is_none():
    direct = ARM.replace(' & line(G, X)', ' & line(G, X) & ~true(armed(G, X))')
    through = ARM.replace(' & line(G, X)', ' & line(G, X) & ~still(G)')
    assert _alike(_game(direct)) == ([], 0)
    assert _alike(_game(through) + '\nstill(G) :- true(armed(G, X)) & line(G, X)') == ([], 0)
    assert len(_alike(_game(through) + '\nstill(G) :- true(at(G, Q)) & line(G, 1)')[0]) == 3


def test_what_the_moves_do_themselves_is_none_however_the_pieces_are_named():
    """The review of 2026-12-28: names that differ from move to move are no other thing."""
    for effect in ('next(cell(Y, KIND)) :- does(P, KIND(X, Y))', 'next(last(KIND)) :- does(P, KIND(X, Y))',
                   'next(points(P, KIND)) :- does(P, KIND(X, Y))',
                   'next(cell(X, e)) :- does(P, KIND(X, Y))\nnext(cell(Y, KIND)) :- does(P, KIND(X, Y))'):
        text = _game('KEEP').replace('KEEP', '')
        for k, piece in zip(KINDS, ('king', 'pawn', 'rook')):
            text += '\n' + effect.replace('(Y, KIND)', '(Y, %s)' % piece).replace('last(KIND)', 'last(%s)' % piece).replace(
                '(P, KIND))', '(P, %s))' % piece).replace('KIND', k)
        assert _alike(text) == ([], 0), effect
    marks = _game('next(quiet(yes)) :- does(P, KIND(X, Y))') + '\nnext(quiet(no)) :- does(P, wait(X, Y))'
    assert _alike(marks) == ([], 0)


def test_written_out_cases_are_judged_together():
    """The row (1, 1) of a table gives a rule in which the armed square is the one the move names."""
    near = ((1, 1), (2, 1), (1, 2))
    text = _game('\n'.join('next(armed(%d)) :- does(P, KIND(%d, Y)) & true(at(%d, Q)) & ~hit(%d, KIND(%d, Y))' % (g, x, g, g, x) for g, x in near)
                 + '\nhit(G, KIND(X, G)) :- does(P, KIND(X, G))')
    where, families = _alike(text)
    assert len(where) == 9 and families == 1


def test_facts_of_one_name_and_two_sizes_are_two_kinds():
    text = _game('next(shot(G)) :- does(P, KIND(X, Y)) & line(G, X)', kinds=KINDS[:2])
    first = text + '\nnext(shot(Y, yes)) :- does(P, swap(X, Y))'
    second = text + '\nnext(shot(yes, Y)) :- does(P, swap(X, Y))'
    assert _alike(first) == _alike(second) == ([], 0)


def test_the_moves_are_counted_also_if_no_legal_rule_names_them():
    six = KINDS + ('wait', 'rest', 'pray')
    text = _game(ARM, legal=six)
    handed = text.replace('legal(P, ', 'can(P, ') + '\nlegal(P, M) :- may(P, M)\nmay(P, M) :- can(P, M)'
    assert _alike(text) == _alike(handed) == ([], 0)


def test_a_rule_that_only_keeps_the_fact_is_not_asked():
    text = _game(ARM) + '\nnext(armed(G, H)) :- does(P, wait(X, Y)) & true(armed(G, H))'
    where, families = _alike(text)
    assert len(where) == 3 and families == 1


def test_moves_that_do_something_each_in_its_own_way_are_none():
    """The third review of 2026-12-28: ordinary games in which an earlier form of piece 27 put the effects of all moves together."""
    ways = {'cards': ('true(top(C))', 'true(shown(C))', 'lucky(C)'), 'men': ('man(P, king, C)', 'man(P, pawn, C)', 'man(P, rook, C)'),
            'dice': ('true(rolled(C))', 'true(rolled(B)) & bonus(B, C)', 'true(rolled(B)) & double(B, C)')}
    for name, conditions in ways.items():
        text = _game('').rstrip()
        for kind, condition in zip(KINDS, conditions):
            text += '\nnext(hand(P, C)) :- does(P, %s(X, Y)) & %s' % (kind, condition)
        assert _alike(text) == ([], 0), name
    text = _game('').rstrip()
    for kind, man in zip(KINDS, ('king', 'pawn', 'rook')):
        for player, colour in (('p', 'white'), ('q', 'black')):
            text += '\nnext(cell(Y, %s_%s)) :- does(%s, %s(X, Y))\nnext(cell(X, e)) :- does(%s, %s(X, Y))' % (
                colour, man, player, kind, player, kind)
    assert _alike(text) == ([], 0)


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


@pytest.mark.parametrize('name, effects', [
    ('doors', ('open', 'open', 'shut', 'shut')), ('fight', ('guarded', 'guarded', 'bare', 'bare')), ('cards', ('hand', 'hand', 'table', 'table'))])
def test_opposite_effects_of_pairs_of_moves_are_no_rule_of_the_game(name, effects):
    """The fourth review: "unlocking opens it" and "slamming shuts it" were put together, because two moves share each."""
    text = _game('').rstrip()
    for kind, effect in zip(KINDS + ('wait',), effects):
        text += '\nnext(%s(Y, %s)) :- does(P, %s(X, Y))' % (name, effect, kind)
    assert _alike(text) == ([], 0)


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
