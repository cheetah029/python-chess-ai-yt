"""What three blind readers of all of Royal Chess's groups found on 2026-12-28 (piece 27, and two gaps of piece 16)."""
from ggp.infix import parse_infix
from lgref.bench import methods
from lgref.identify import clauses, v23_order

KINDS = ('step', 'jump', 'swap')


def _nodes(text):
    return clauses.normalize(parse_infix(text))


def _reactions(text):
    with v23_order.scope():
        nodes = v23_order.ranked_nodes(parse_infix(text))
        got = v23_order.reactions(nodes)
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
    where, families = _reactions(_game(ARM))
    assert len(where) == 3 and families == 1
    where, families = _reactions(_game(ARM + '\nnext(armed(G, Y)) :- does(P, KIND(X, Y)) & chief(G) & line(G, Y)') + '\nchief(1)')
    assert len(where) == 6 and families == 1            # two forms for each move: still one


def test_not_if_too_few_moves_do_it():
    assert _reactions(_game(ARM, kinds=KINDS[:2])) == ([], 0)                                     # two moves
    assert _reactions(_game(ARM, legal=KINDS + ('wait', 'rest', 'pray'))) == ([], 0)              # three of six are not most


def test_not_what_the_move_itself_names_or_what_is_kept_or_counted():
    assert _reactions(_game('next(mark(Y)) :- does(P, KIND(X, Y))')) == ([], 0)
    assert _reactions(_game('next(gold(P, M)) :- does(P, KIND(X, Y)) & true(gold(P, N)) & line(N, M)')) == ([], 0)
    assert _reactions(_game('next(far(G)) :- does(P, KIND(X, Y)) & true(far(G)) & distinct(G, X)')) == ([], 0)
    # one rule that keeps the fact, among those that set it, and it is no reaction
    assert _reactions(_game(ARM + '\nnext(armed(G, H)) :- does(P, KIND(X, Y)) & true(armed(G, H)) & distinct(G, X)')) == ([], 0)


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


def test_a_reaction_written_out_case_by_case_is_still_one():
    """`case_split`: the rows of a table as rules, so that the armed square is a number and no variable."""
    cases = '\n'.join('next(armed(%d)) :- does(P, KIND(%d, Y)) & true(at(%d, P))' % (g, x, x) for g, x in ((1, 2), (2, 1)))
    where, families = _reactions(_game(cases))
    assert len(where) == 6 and families == 1
    # one and the same name everywhere is no other thing, only a mark
    assert _reactions(_game('next(mark(Y, yes)) :- does(P, KIND(X, Y))')) == ([], 0)


def test_rules_that_only_deny_a_move_are_not_asked_and_do_not_count():
    keep = '\nshot(G) :- does(P, step(X, G))\n'
    direct = _game(ARM) + '\nnext(armed(G, H)) :- true(armed(G, H)) & ~does(p, step(1, 2)) & ~does(q, step(1, 2))'
    through = _game(ARM) + keep + 'next(armed(G, H)) :- true(armed(G, H)) & ~shot(G)'
    assert len(_reactions(direct)[0]) == 3 and len(_reactions(through)[0]) == 3
    none = _game(ARM, kinds=KINDS[:1]) + '\nnext(armed(G, Y)) :- line(G, Y) & ~does(p, jump(1, 2)) & ~does(p, swap(1, 2))'
    assert _reactions(none) == ([], 0)


def test_a_rule_that_reads_its_own_fact_through_a_helper_is_none():
    direct = ARM.replace(' & line(G, X)', ' & line(G, X) & ~true(armed(G, X))')
    through = ARM.replace(' & line(G, X)', ' & line(G, X) & ~still(G)')
    assert _reactions(_game(direct)) == ([], 0)
    assert _reactions(_game(through) + '\nstill(G) :- true(armed(G, X)) & line(G, X)') == ([], 0)
    assert len(_reactions(_game(through) + '\nstill(G) :- true(at(G, Q)) & line(G, 1)')[0]) == 3
