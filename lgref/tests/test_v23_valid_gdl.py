"""What valid GDL asks of a description must not change the groups (2026-12-27, #663): moves listed before some are ruled out
(piece 24), conditions that only name a variable's range (piece 16), and a count that one statement reads off (piece 13).
Also the messages of a game in one group (piece 25)."""
import pytest

from ggp.infix import parse_infix
from lgref.bench import catalog, methods
from lgref.identify import clauses, v23_order
from lgref.identify.clauses import load

MOVES = """
    may(P, step(X)) :- true(control(P)) & true(at(P, Y)) & near(Y, X)
    may(P, rest) :- true(control(P)) & true(tired(P))
    legal(P, M) :- may(P, M) & ~again(P, M)
    legal(P, noop) :- true(control(Q)) & other(Q, P)
    lands(M, X) :- may(P, M) & aims(M, X) & ~true(mud(X))
"""


GAME = """
    role(red)
    role(blue)
    init(at(red, 1))
    init(at(blue, 1))
    init(open(1))
    near(1, 2)
    near(2, 3)
    legal(P, step(X)) :- true(at(P, Y)) & near(Y, X)
    next(at(P, X)) :- does(P, step(X))
    next(at(P, X)) :- true(at(P, X)) & ~stepped(P)
    stepped(P) :- does(P, step(X))
    legal(P, shut(X)) :- role(P) & true(open(X))
    next(open(X)) :- true(open(X)) & ~shuts(X)
    shuts(X) :- does(P, shut(X))
    terminal :- true(at(P, 3))
    goal(P, 100) :- true(at(P, 3))
    goal(P, 0) :- role(P) & ~true(at(P, 3))
"""
STEPPED = 'sees(P, stepped(Q, X)) :- role(P) & does(Q, step(X))\n'
SHUT = 'sees(P, shut(Q, X)) :- role(P) & does(Q, shut(X))\n'


def _with(messages, groups):
    """`messages` on hand-made groups of the positions of the statements."""
    nodes = clauses.normalize(parse_infix(messages))
    out = v23_order.messages(nodes, [frozenset(nodes[i].node_id for i in g) for g in groups])
    at = {n.node_id: i for i, n in enumerate(nodes)}
    return sorted(sorted(at[s] for s in g) for g in out)


def test_two_messages_are_one_group_and_one_stays():
    a, b, c = 'p(1)\n', 'q(1)\n', 'r(1)\n'
    assert _with(a + b + STEPPED + c + 'w(1)\n' + SHUT, [{0, 1, 2}, {3, 4, 5}]) == [[0, 1], [2, 5], [3, 4]]
    assert _with(a + b + STEPPED, [{0, 1, 2}]) == [[0, 1, 2]]                                     # the only message
    assert _with(a + STEPPED + b + c + SHUT, [{0, 1}, {2, 3, 4}]) == [[0, 1], [2, 3, 4]]          # p(1) would be alone
    assert _with(STEPPED + SHUT + a + b, [{0}, {1, 2, 3}]) == [[0, 1], [2, 3]]                    # a lone message goes too
    assert _with(a + b, [{0, 1}]) == [[0, 1]]


@pytest.mark.parametrize('order', [1, -1])
def test_messages_of_a_whole_game_in_any_order(order):
    lines = [line for line in (GAME + STEPPED + SHUT).splitlines() if line.strip()][::order]
    nodes = clauses.normalize(parse_infix('\n'.join(lines)))
    told = {n.node_id for n in nodes if n.head_predicate == 'sees'}
    assert len(told) == 2 and told in [set(g) for g in methods.run('lgref_v23', nodes, seed=0).groups]


@pytest.mark.parametrize('game', ['tricks_mini', 'race_dice', 'kriegtictactoe', 'montyhall'])
def test_messages_of_the_development_games(game):
    nodes = load(catalog.game_path(game))
    told = {n.node_id for n in nodes if n.head_predicate == 'sees'}
    with_told = [set(g) for g in methods.run('lgref_v23', nodes, seed=0).groups if told & set(g)]
    assert with_told == [told] if len(told) > 1 else len(with_told[0]) > 1


def _read(text):
    with v23_order.scope():
        forms = v23_order.category_names([n.raw for n in clauses.normalize(parse_infix(text))])
        return forms, v23_order.permissions(forms)


def test_possible_moves_are_read_as_permissions_with_what_rules_them_out():
    forms, (read, handed) = _read(MOVES + 'again(P, M) :- true(last(P, M))')
    assert read[0][1][0] == read[1][1][0] == 'legal'
    assert read[0][-1] == ('not', ('r:again', '?p', ('f:step', '?x')))
    assert read[1][-1] == ('not', ('r:again', '?p', 'o:rest'))
    assert read[3] == forms[3]                              # another permission
    assert not any(g[0] == 'r:may' for f in read for g in f[2:])       # elsewhere it only says that M is a move
    assert len(read[4]) == len(forms[4]) - 1
    assert handed == {2: {5}}                               # the statement goes to what rules the moves out


@pytest.mark.parametrize('old, new', [
    ('legal(P, M) :- may(P, M) & ~again(P, M)', 'legal(P, M) :- may(P, M)'),                    # seen through already
    ('may(P, rest) :- true(control(P)) & true(tired(P))', 'may(P, M) :- does(P, M) & true(tired(P))'),   # not one kind of move
    ('legal(P, noop) :- true(control(Q)) & other(Q, P)', 'legal(P, M) :- may(P, M) & true(free(P))'),    # two such rules
    ('legal(P, M) :- may(P, M) & ~again(P, M)', 'legal(P, step(X)) :- may(P, step(X)) & ~again(P, X)')])
def test_anything_else_is_read_as_it_stands(old, new):
    assert old in MOVES
    forms, (read, handed) = _read(MOVES.replace(old, new))
    assert (read[0], read[1], handed) == (forms[0], forms[1], {})


@pytest.mark.parametrize('game', [g for split in ('dev', 'test') for g in catalog.in_split(split)])
def test_no_experiment_game_lists_its_moves_so(game):
    with v23_order.scope():
        forms = v23_order.category_names([n.raw for n in load(catalog.game_path(game))])
        assert v23_order.permissions(forms) == (forms, {})


def test_range_tables():
    nodes = clauses.normalize(parse_infix("""
        file(a)
        file(b)
        near(a, b)
        empty(F) :- file(F) & ~occupied(F)
        edge(F) :- file(F) & near(F, G)
        only(F) :- file(F)
        occupied(F) :- true(at(F))"""))
    found = v23_order.range_tables(nodes)
    assert found == {nodes[3].node_id: {'file'}}            # `edge` has F elsewhere too; `only` says nothing else


def test_othello_counts_with_the_score_whether_or_not_the_goal_names_its_player():
    """role(P) in `goal(P, 50) :- level` moved the list of players, and the counting left the score with it."""
    def shape(path):
        nodes = load(path)
        text = {n.node_id: repr(n.raw).replace("('role', '?p'), ('level',)", "('level',)") for n in nodes}
        return {frozenset(text[s] for s in g) for g in methods.run('lgref_v23', nodes, seed=0).groups}
    assert shape(catalog.game_path('othello4')) == shape(catalog.frozen_game_path('othello4', 'before663'))


def test_a_rule_that_only_names_a_range_counts_as_a_fact():
    """Royal Chess's 28 rook steps became rules with `file(F)` alone; counted as written-out cases they switched the
    reading of cases on for the whole game, and the pawns' direction went to the table of ranks."""
    text = """
        file(a)
        file(b)
        up(1, 2)
        up(2, 3)
        step(F, 1, F, 2, n) :- file(F)
        step(F, 2, F, 3, n) :- file(F) & up(2, 3)
        free(F) :- file(F) & ~taken(F)
        taken(F) :- true(at(F))"""
    with v23_order.scope():
        forms = v23_order.category_names([n.raw for n in clauses.normalize(parse_infix(text))])
        assert v23_order.conditioned(forms) == [False, False, False, False, False, True, True, True]


def _home(text, groups):
    nodes = clauses.normalize(parse_infix(text))
    ids = {n.index: n.node_id for n in nodes}
    got = v23_order.strangers_home(nodes, [frozenset(ids[i] for i in g) for g in groups])
    back = {s: i for i, s in ids.items()}
    return sorted(tuple(sorted(back[s] for s in g)) for g in got)


def test_a_helper_takes_along_what_only_it_uses():
    """`target` was held with the players by `based`, which nothing else uses."""
    text = """
        other(x, o)
        other(o, x)
        next(turn(P)) :- true(turn(Q)) & other(Q, P)
        target(P, X) :- true(at(X, Q)) & other(P, Q) & ~based(X)
        based(X) :- true(home(X))
        legal(P, pull(X)) :- true(turn(P)) & target(P, X)
        next(gone(X)) :- does(P, pull(X)) & target(P, X)
        legal(P, wait) :- true(turn(Q)) & other(Q, P)"""
    assert _home(text, [(0, 1, 2, 3, 4, 7), (5, 6)]) == [(0, 1, 2, 7), (3, 4, 5, 6)]


def test_helpers_alike_only_in_the_ranges_they_name_part():
    text = """
        file(a)
        file(b)
        empty(F) :- file(F) & ~taken(F)
        taken(F) :- true(at(F, P))
        taken(F) :- true(wall(F))
        close(P, F, G) :- file(G) & true(at(F, P)) & distinct(F, G)
        close(P, F, G) :- file(G) & true(wall(F)) & true(at(F, P)) & distinct(F, G)
        legal(P, go(F)) :- true(turn(P)) & empty(F) & close(P, F, a)
        next(at(F, P)) :- does(P, go(F))
        legal(P, hop(F)) :- true(turn(P)) & empty(F) & close(P, F, b)
        next(up(F, P)) :- does(P, hop(F))"""
    assert _home(text, [(0, 1), (2, 5, 6), (3, 4), (7, 8), (9, 10)]) == [(0, 1), (2, 3, 4), (5, 6), (7, 8), (9, 10)]


def test_an_original_that_nothing_uses_goes_to_its_near_copy():
    """Royal Chess keeps `hit`, which no rule uses any more, and uses `hitbut`, the same with one square left out."""
    text = """
        hit(P, X) :- true(at(Y, P, knight)) & step(Y, Z) & free(Z) & over(Y, Z, X)
        hit(P, X) :- true(at(Y, P, queen)) & true(form(Y, knight)) & step(Y, Z) & free(Z) & over(Y, Z, X)
        hitbut(P, X, W) :- true(at(Y, P, knight)) & step(Y, Z) & freebut(Z, W) & over(Y, Z, X)
        hitbut(P, X, W) :- true(at(Y, P, queen)) & true(form(Y, knight)) & step(Y, Z) & freebut(Z, W) & over(Y, Z, X)
        free(Z) :- square(Z) & ~taken(Z)
        freebut(Z, W) :- square(Z) & square(W) & ~takenbut(Z, W)
        taken(Z) :- true(at(Z, P, K))
        takenbut(Z, W) :- square(W) & true(at(Z, P, K)) & distinct(Z, W)
        legal(P, go(X)) :- true(turn(P)) & true(at(W, P, bishop)) & other(P, Q) & ~hitbut(Q, X, W)
        next(form(X, F)) :- true(form(X, F)) & ~does(p, turnto(X))
        next(form(X, knight)) :- does(p, turnto(X))"""
    nodes = clauses.normalize(parse_infix(text))
    ids = {n.index: n.node_id for n in nodes}
    groups = [frozenset(ids[i] for i in g) for g in ((0, 1, 9, 10), (2, 3, 8), (4, 5, 6, 7))]
    got = v23_order.serve(nodes, groups)
    assert any({ids[0], ids[1], ids[2], ids[3], ids[8]} <= g for g in got)
    assert frozenset((ids[9], ids[10])) in got


def test_a_group_of_tables_is_a_group_for_each_table():
    text = """
        other(x, o)
        other(o, x)
        way(n, 0, 1)
        way(s, 0, m)
        one(a)
        big(1)
        big(2)
        legal(P, go(D)) :- true(turn(Q)) & other(P, Q) & way(D, X, Y)
        next(at(D)) :- does(P, go(D)) & big(X)"""
    assert _home(text, [(0, 1, 2, 3), (4,), (5, 6), (7, 8)]) == [(0, 1), (2, 3), (4,), (5, 6), (7, 8)]
    # a table of one fact would be left alone: they stay together
    assert _home(text, [(0, 1, 2, 3, 4), (5, 6), (7, 8)]) == [(0, 1, 2, 3, 4), (5, 6), (7, 8)]


def test_a_table_leaves_the_one_rule_it_was_grouped_with():
    """peg_solitaire with its helper written out: "can anybody still move" stood with the numbers that the moves count with."""
    text = """
        up(1, 2)
        up(2, 3)
        free :- true(at(X)) & up(X, Y) & ~true(at(Y))
        free :- true(at(X)) & up(Y, X) & ~true(at(Y))
        terminal :- ~free
        legal(p, go(X, Y)) :- true(at(X)) & up(X, Y)
        next(at(Y)) :- does(p, go(X, Y)) & up(X, Y)
        next(at(Z)) :- true(at(Z)) & ~left(Z)
        left(X) :- does(p, go(X, Y)) & up(X, Y)"""
    assert _home(text, [(0, 1, 2, 3, 4), (5, 6, 7, 8)]) == [(0, 1), (2, 3, 4), (5, 6, 7, 8)]
    # one statement is not left alone
    text = '\n'.join(line for line in text.split('\n') if 'Y, X' not in line and 'terminal' not in line)
    assert _home(text, [(0, 1, 2), (3, 4, 5, 6)]) == [(0, 1, 2), (3, 4, 5, 6)]
