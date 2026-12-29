"""The fast reasoner answers exactly what the resolver answers (#290).

`ggp.fast` replaces top-down resolution with compiled bottom-up
evaluation, so it reaches its answers a completely different way. The
resolver stays as the reference: on seeded random play of every test
game and of Royal Chess, both are asked for every role's legal moves,
terminal, goals, the next state and every role's percepts, and must
agree on each.
"""

import os
import random
import sys
import time

import pytest

ROOT = os.path.join(os.path.dirname(__file__), '..')
sys.path.insert(0, os.path.join(ROOT, 'src'))

from ggp.game import GGPGame  # noqa: E402
from ggp import fast  # noqa: E402

TESTGAMES = os.path.join(ROOT, 'lgref', 'identify', 'testgames')
ROYAL = os.path.join(ROOT, 'docs', 'gdl', 'integrated.gdl')
SMALL = ['nim', 'corridor', 'tictactoe', 'montyhall', 'kriegtictactoe',
         'kuhnpoker']


def _same_play(path, games, plies, seed):
    """Play both reasoners in lockstep; return the plies compared."""
    rng = random.Random(seed)
    compared = 0
    for _ in range(games):
        new = GGPGame.from_file(path)
        old = GGPGame.from_file(path, reasoner='resolver')
        assert new.reasoner == 'fast' and old.reasoner == 'resolver'
        for _ in range(plies):
            legal = {}
            for role in old.roles:
                want = old.legal_moves(role)
                got = new.legal_moves(role)
                assert sorted(map(repr, got)) == sorted(map(repr, want)), role
                legal[role] = want
            assert new.is_terminal() == old.is_terminal()
            for role in old.roles:
                assert new.goal(role) == old.goal(role), role
            if old.is_terminal() or not all(legal.values()):
                break
            moves = {role: rng.choice(legal[role]) for role in old.roles}
            for role in old.roles:
                assert new.percepts(role, moves) == old.percepts(role, moves)
            new.step(moves)
            old.step(moves)
            assert new.state == old.state
            compared += 1
    return compared


@pytest.mark.parametrize('name', SMALL)
def test_fast_equals_resolver_on_every_test_game(name):
    path = os.path.join(TESTGAMES, name + '.gdl')
    assert _same_play(path, games=6, plies=40, seed=290) > 6


def test_fast_equals_resolver_on_royal_chess():
    """Royal Chess's GDL is written top-down: 37 relations, `legal`
    among them, have head variables only a caller binds, so it is the
    hard case for a bottom-up engine. (Both reasoners end one of these
    games at ply 2, after Black's boulder move, scoring it 0-0: that is
    the description's own reading, which they agree on.)"""
    assert _same_play(ROYAL, games=3, plies=6, seed=290) >= 10


#: Two things no test game needs, written so they are exercised: a
#: recursive relation computed bottom-up (`reach`, iterated to a fixed
#: point), and an on-demand relation that calls itself (`tie`, whose
#: second rule re-enters with its arguments swapped, which the cycle
#: guard must stop). The recursion is RIGHT recursion over an acyclic
#: graph, which is where the resolver is complete; see the next test.
RECURSIVE = """
role(a)
role(b)
init(at(n1))
init(control(a))
edge(n1,n2)
edge(n2,n3)
edge(n3,n4)
edge(n2,n4)
edge(n4,n5)
reach(X,Y) :- edge(X,Y)
reach(X,Z) :- edge(X,Y) & reach(Y,Z)
tie(X,Y) :- edge(X,Z)
tie(X,Y) :- tie(Y,X)
legal(P,go(Y)) :- true(control(P)) & true(at(X)) & reach(X,Y) & tie(Y,X)
legal(a,noop) :- true(control(b))
legal(b,noop) :- true(control(a))
next(at(Y)) :- does(P,go(Y))
next(control(a)) :- true(control(b))
next(control(b)) :- true(control(a))
terminal :- true(at(n5))
goal(a,100) :- true(at(n5)) & true(control(b))
goal(a,0) :- true(at(n5)) & true(control(a))
goal(b,100) :- true(at(n5)) & true(control(a))
goal(b,0) :- true(at(n5)) & true(control(b))
"""


def test_recursion_and_self_calls_match_the_resolver(tmp_path):
    path = tmp_path / 'recursive.gdl'
    path.write_text(RECURSIVE)
    program = fast.compile_kb(GGPGame(RECURSIVE)._rules_kb)
    assert 'tie' in program.demand and 'reach' not in program.demand
    game = GGPGame(RECURSIVE)
    assert sorted(game.legal_moves('a')) == [
        ('go', 'n2'), ('go', 'n3'), ('go', 'n4'), ('go', 'n5')]
    assert _same_play(str(path), games=8, plies=12, seed=1) >= 8


def test_left_recursion_through_a_cycle_gets_the_whole_closure():
    """Where the two reasoners DIFFER, and the fast one is right.

    The resolver's cycle guard treats `reach(n1, ?y)` and its recursive
    call `reach(n1, ?y2)` as the same goal and cuts the second, so under
    left recursion it finds only one-step answers. GDL's semantics is the
    least model, which here is everything reachable from n1."""
    text = RECURSIVE.replace(
        'reach(X,Z) :- edge(X,Y) & reach(Y,Z)',
        'reach(X,Z) :- reach(X,Y) & edge(Y,Z)').replace(
        'edge(n2,n4)', 'edge(n4,n2)')
    fast_moves = GGPGame(text).legal_moves('a')
    assert fast_moves == [('go', 'n2'), ('go', 'n3'), ('go', 'n4'),
                          ('go', 'n5')]
    old_moves = GGPGame(text, reasoner='resolver').legal_moves('a')
    assert old_moves == [('go', 'n2')]


def test_rules_that_cannot_run_forward_are_found():
    """A variable without a range (not valid GDL, #663): only a caller can
    give it a value. Royal Chess had 37 such relations until #663."""
    old = os.path.join(ROOT, 'lgref', 'bench', 'frozen', 'before663',
                       'games', 'corridor.gdl')
    assert 'clear' in fast.compile_kb(GGPGame.from_file(old)._rules_kb).demand
    program = fast.compile_kb(GGPGame.from_file(ROYAL)._rules_kb)
    assert program.demand == set()


def test_royal_chess_answers_products_on_demand():
    """Its first position has far more than MANY facts when every rule runs
    forward, so the products wait for a question (#663)."""
    game = GGPGame.from_file(ROYAL)
    assert len(game.legal_moves('white')) == 71
    assert game._program.products
    assert {'legal', 'possible', 'royal_after',
            'empty'} <= game._program.demand


def test_legal_moves_are_sorted_so_every_process_agrees():
    game = GGPGame.from_file(os.path.join(TESTGAMES, 'tictactoe.gdl'))
    moves = game.legal_moves('xplayer')
    assert moves == sorted(moves, key=repr) and len(moves) == 9


def test_gdl_iii_keeps_the_resolver():
    """`knows` is defined over play histories, which only the epistemic
    model answers."""
    game = GGPGame.from_file(os.path.join(TESTGAMES, 'muddychildren.gdl'))
    assert game.reasoner == 'resolver'


def test_a_description_the_compiler_refuses_keeps_the_resolver():
    text = """
    role(a)
    init(on)
    p :- ~q
    q :- ~p
    legal(a, go) :- true(on)
    next(on) :- p
    terminal :- ~true(on)
    goal(a, 100) :- p
    """
    with pytest.raises(fast.Unsupported):
        fast.compile_kb(GGPGame(text, reasoner='resolver')._rules_kb)
    game = GGPGame(text)
    assert game.reasoner == 'resolver'
    assert game.legal_moves('a') == ['go']


def test_the_environment_can_ask_for_the_resolver(monkeypatch):
    """So a seeded result recorded before #290 re-runs exactly."""
    monkeypatch.setenv('GGP_REASONER', 'resolver')
    assert GGPGame.from_file(
        os.path.join(TESTGAMES, 'nim.gdl')).reasoner == 'resolver'
    monkeypatch.delenv('GGP_REASONER')
    assert GGPGame.from_file(
        os.path.join(TESTGAMES, 'nim.gdl')).reasoner == 'fast'


def test_a_game_pickles_and_its_copy_shares_the_program():
    """Searches copy games by pickling them (`fastcopy`), and a compiled
    rule is a closure, which does not pickle."""
    import copy
    import pickle
    game = GGPGame.from_file(os.path.join(TESTGAMES, 'tictactoe.gdl'))
    game.step({'xplayer': ('mark', '1', '1'), 'oplayer': 'noop'})
    for clone in (pickle.loads(pickle.dumps(game)), copy.deepcopy(game)):  # nosec B301: what this test pickled itself
        assert clone._program is game._program
        assert clone.state == game.state and clone.state is not game.state
        assert clone.legal_moves('oplayer') == game.legal_moves('oplayer')


def test_unknown_reasoner_is_refused():
    with pytest.raises(ValueError):
        GGPGame.from_file(os.path.join(TESTGAMES, 'nim.gdl'),
                          reasoner='propnet')


def test_fast_is_much_faster_on_royal_chess():
    """Relative, so it does not depend on the machine: on the same
    states the fast reasoner must be at least 10x quicker. Measured at
    ~100x (13 ms against ~1,400 ms a state; the hand-written engine
    takes ~1 ms)."""
    new = GGPGame.from_file(ROYAL)
    old = GGPGame.from_file(ROYAL, reasoner='resolver')
    rng = random.Random(7)
    states = []
    for _ in range(3):
        states.append(set(old.state))
        moves = {r: rng.choice(old.legal_moves(r)) for r in old.roles}
        old.step(moves)
    new.legal_moves('white')            # compile and warm the static model

    def timed(game):
        start = time.perf_counter()
        for state in states:
            game.state = set(state)
            if game._program is not None:
                game._program.models.clear()
            for role in game.roles:
                game.legal_moves(role)
            game.is_terminal()
        return time.perf_counter() - start

    old_seconds = timed(old)
    new_seconds = timed(new)
    assert new_seconds * 10 < old_seconds, (new_seconds, old_seconds)


# ---- defects found in review (PR #291) -------------------------------------
#
# Each description below is the smallest one found that made the fast
# reasoner disagree with the resolver; each test fails on the code before
# the fix.

def _both(text, role='r'):
    out = {}
    for reasoner in ('fast', 'resolver'):
        game = GGPGame(text, reasoner=reasoner)
        out[reasoner] = (game.reasoner,
                         sorted(map(repr, game.legal_moves(role))),
                         game.goal(role))
    return out


def test_recursion_through_an_on_demand_relation_is_complete():
    """`p` reaches `q`, an on-demand relation, which reaches `p` again.
    Semi-naive iteration has no delta for `q`, so it stopped after one
    round: fast gave [go a] where the resolver gives a, b and c."""
    out = _both('(role r)(init x)(start a)(e a b)(e b c)'
                '(<= (p ?x) (start ?x))'
                '(<= (p ?y) (e ?x ?y) (q ?x k))'
                '(<= (q ?x ?t) (p ?x))'
                '(<= (legal r (go ?y)) (p ?y))')
    assert out['fast'][0] == 'fast'
    assert out['fast'][1] == out['resolver'][1] == [
        "('go', 'a')", "('go', 'b')", "('go', 'c')"]


@pytest.mark.parametrize('first', ['a', 'b'])
def test_a_cyclic_on_demand_call_is_complete_whichever_is_asked_first(
        first):
    """`p` over a cyclic graph, called on demand. The cycle guard used to
    memoise what it had found when the cycle closed, so the answer for
    `b` lacked `b` itself whenever `a` was asked first."""
    second = 'b' if first == 'a' else 'a'
    text = ('(role r)(init x)(e a b)(e b a)(e b c)'
            '(<= (p ?x ?y ?t) (e ?x ?y))'
            '(<= (p ?x ?y ?t) (e ?x ?z) (p ?z ?y ?t))'
            '(<= (legal r (one ?y)) (p {0} ?y k))'
            '(<= (legal r (two ?y)) (p {1} ?y k))').format(first, second)
    out = _both(text)
    assert out['fast'][0] == 'fast'
    assert out['fast'][1] == out['resolver'][1]
    assert len(out['fast'][1]) == 6


def test_an_unsupported_construct_in_an_on_demand_rule_keeps_the_resolver():
    """On-demand rules compile at their first call, so `=` in one used to
    raise from `legal_moves` instead of keeping the resolver."""
    out = _both('(role r)(init (s a))(init (s b))'
                '(<= (q ?x ?y) (true (s ?x)) (= ?x a))'
                '(<= (legal r (go ?x)) (true (s ?x)) (q ?x k))')
    assert out['fast'] == out['resolver']
    assert out['fast'][0] == 'resolver'


def test_several_goal_values_are_read_as_the_resolver_reads_them():
    """Two goal values at once is ill-formed, and the value depends on
    which is read first. Fast used to sort them as strings ('100' <
    '50'); the resolver, which every recorded result used, decides."""
    out = _both('(role r)(init (s a))(init (s b))'
                '(<= (legal r noop) (true (s a)))'
                '(<= (goal r 50) (true (s a)))'
                '(<= (goal r 100) (true (s b)))')
    assert out['fast'][2] == out['resolver'][2] == 50


def test_step7_goals_match_the_resolver():
    """The repository file that showed the goal defect: step 7, seed 11,
    where fast answered 0 and the resolver 100 after one ply."""
    path = os.path.join(ROOT, 'docs', 'gdl',
                        'step7_add_queen_actions.gdl')
    games = [GGPGame.from_file(path, reasoner=r)
             for r in ('fast', 'resolver')]
    rng = random.Random(11)
    for _ply in range(3):
        if games[1].is_terminal():
            break
        moves = {}
        for role in games[1].roles:
            legal = games[1].legal_moves(role)
            assert sorted(map(repr, games[0].legal_moves(role))) == \
                sorted(map(repr, legal))
            moves[role] = rng.choice(sorted(legal, key=repr))
        for game in games:
            game.step(moves)
        for role in games[1].roles:
            assert games[0].goal(role) == games[1].goal(role)


NEGATED_DISTINCT = """
role(a)
role(b)
init(control(a))
piece(p)
piece(q)
piece(r)
same(X) :- piece(X) & ~distinct(X,q)
pair(X,Y) :- piece(X) & piece(Y) & ~distinct(X,Y)
legal(a,pick(X)) :- true(control(a)) & same(X)
legal(a,twin(X,Y)) :- true(control(a)) & pair(X,Y) & distinct(X,r)
legal(a,other(X)) :- true(control(a)) & piece(X) & ~same(X)
legal(b,noop) :- true(control(a))
legal(a,noop) :- true(control(b))
legal(b,noop) :- true(control(b))
next(control(b)) :- true(control(a))
next(control(a)) :- true(control(b))
terminal :- true(control(b))
goal(a,50) :- role(a)
goal(b,50) :- role(b)
"""


def test_a_negated_distinct_is_equality():
    """`~distinct(X, Y)` holds exactly when X = Y (#540). The fast
    reasoner compiled it as a stored relation and it always held."""
    fast_moves = GGPGame(NEGATED_DISTINCT).legal_moves('a')
    assert GGPGame(NEGATED_DISTINCT).reasoner == 'fast'
    assert fast_moves == sorted([
        ('pick', 'q'), ('twin', 'p', 'p'), ('twin', 'q', 'q'),
        ('other', 'p'), ('other', 'r')])
    old_moves = GGPGame(NEGATED_DISTINCT, reasoner='resolver').legal_moves('a')
    assert sorted(old_moves) == fast_moves


# ---- rules whose conditions fall apart, once a position has too many facts (#663) -------------------------------

PRODUCT = """
    (role red) (init (at 1)) (init (at 2))
    (num 1) (num 2) (num 3) (num 4) (num 5) (num 6) (num 7) (num 8)
    (<= (far ?a ?b ?c ?d) (num ?a) (num ?b) (num ?c) (num ?d) (not (true (at ?a))) (not (near ?b ?c)) (distinct ?c ?d))
    (<= (near ?x ?x) (num ?x))
    (<= (legal red (go ?a ?b)) (true (at ?b)) (num ?a) (far ?a ?b 3 4))
    (<= (after ?a ?m) (legal red ?m) (num ?a) (not (hit ?a ?m)))
    (<= (hit ?a (go ?a ?b)) (num ?a) (num ?b))
    (<= (next (at ?a)) (does red ?m) (after ?a ?m) (far ?a 1 2 3))
    (<= terminal (not (true (at 1))) (not (true (at 2))))
    (<= (goal red 100) terminal)
"""


@pytest.mark.parametrize('many', [0, 10, 100, 3000, 10 ** 9])
def test_the_answers_do_not_depend_on_when_products_wait_for_a_question(many, monkeypatch):
    """Forward from the first position, from the middle of a game, or never: moves, successors, ending and payoffs."""
    from ggp import game as game_module
    seen = {}
    for limit in (10 ** 9, many):
        monkeypatch.setattr(fast, 'MANY', limit)
        game_module._PROGRAMS.clear()
        game = GGPGame(PRODUCT)
        assert game._program is not None and not game._program.products
        out = []
        for turn in range(4):
            moves = game.legal_moves('red')
            out.append((moves, game.is_terminal(), game.goal('red'), frozenset(game.state)))
            if not moves:
                break
            game.step({'red': moves[turn % len(moves)]})
        seen[limit] = out
        assert game._program.products == (limit <= 100)
    game_module._PROGRAMS.clear()
    assert seen[many] == seen[10 ** 9] and len(seen[many][0][0]) > 3


def test_too_many_facts_in_the_middle_of_a_move(monkeypatch):
    from ggp import game as game_module
    text = """(role red) (init (at 1)) (num 1) (num 2) (num 3) (num 4) (num 5) (num 6) (num 7) (num 8) (num 9)
        (<= (legal red (go ?a)) (num ?a))
        (<= (wide ?a ?b ?c ?m) (does red ?m) (num ?a) (num ?b) (num ?c) (not (true (at ?a))))
        (<= (next (at ?a)) (does red (go ?a)) (wide ?a 1 2 (go ?a)))"""
    monkeypatch.setattr(fast, 'MANY', 200)
    game_module._PROGRAMS.clear()
    game = GGPGame(text)
    assert len(game.legal_moves('red')) == 9 and not game._program.products
    game.step({'red': ('go', '5')})
    assert game._program.products and set(game.state) == {('at', '5')}
    game.step({'red': ('go', '5')})
    assert set(game.state) == set()
    game_module._PROGRAMS.clear()


# ---- the review of 2026-12-28 (#663) ----------------------------------------------------

BASE = 'role(a)\ninit(s)\nnext(s) :- true(s)\ngoal(a,0)\n'


def _with_many(text, many, monkeypatch):
    from ggp import game as game_module
    monkeypatch.setattr(fast, 'MANY', many)
    game_module._PROGRAMS.clear()            # programs are shared by text, whatever MANY was
    return GGPGame(text)


@pytest.mark.parametrize('body, moves', [
    ('distinct(X,Y) & pair(X,Y)', 6), ('pair(X,Y) & distinct(X,Y)', 6), ('~bad(X) & pair(X,Y)', 6),
    ('distinct(X,Y) & ~bad(Y) & pair(X,Y) & pair(Y,X)', 4)])
def test_a_check_waits_for_an_on_demand_relation_written_after_it(body, moves, monkeypatch):
    """`distinct` before the relation that gives its variables ran unbound and failed."""
    text = BASE + 'm(1)\nm(2)\nm(3)\nbad(3)\npair(X,Y) :- m(X) & m(Y) & true(s)\nterminal :- ~true(s)\nlegal(a,go(X,Y)) :- ' + body
    for many in (10 ** 9, 0):
        game = _with_many(text, many, monkeypatch)
        assert len(game.legal_moves('a')) == moves and game._program.products == (many == 0)


def test_a_chain_too_deep_to_ask_runs_forward_again(monkeypatch):
    chain = ('terminal :- true(s) & row(1,1,400)\nm(1)\nm(2)\n' + '\n'.join('succ(%d,%d)' % (i, i + 1) for i in range(400))
             + '\nrow(X,Y,0) :- m(X) & m(Y) & true(s)\nrow(X,Y,N) :- row(X,Y,P) & succ(P,N)\nlegal(a,go(X)) :- m(X) & row(X,X,400)\n'
             'next(t(X)) :- does(a,go(X)) & row(X,X,400)')
    game = _with_many(BASE + chain, 0, monkeypatch)
    assert len(game.legal_moves('a')) == 2 and game.is_terminal()
    assert not game._program.products and game._program._forward       # for good, although there are more than MANY facts
    game.step({'a': ('go', '2')})
    assert set(game.state) == {('s',), ('t', '2')}


def test_answers_made_before_the_fallback_are_made_again(monkeypatch):
    """A position read on demand lacks facts that a forward program looks up."""
    text = BASE + ('m(1)\nm(2)\n' + '\n'.join('succ(%d,%d)' % (i, i + 1) for i in range(400))
                   + '\npair(X,Y) :- m(X) & m(Y) & true(s)\nrow(X,Y,0) :- pair(X,Y)\nrow(X,Y,N) :- row(X,Y,P) & succ(P,N)\n'
                   'terminal :- ~true(s)\nlegal(a,go(X,Y)) :- pair(X,Y)')
    game = _with_many(text, 0, monkeypatch)
    assert len(game.legal_moves('a')) == 4 and game._program.products
    old = game._model()
    assert game._ask(old, ('row', '1', '1', '400')) and not game._program.products
    assert not old.products and len(game._ask(old, ('pair', '?x', '?y'))) == 4 and len(game.legal_moves('a')) == 4


def test_the_unchanging_relations_may_be_many_too(monkeypatch):
    game = _with_many(BASE + 'terminal :- ~true(s)\nm(1)\nm(2)\nm(3)\npair(X,Y) :- m(X) & m(Y)\nthree(X,Y,Z) :- pair(X,Y) & m(Z)\n'
                      'legal(a,go(X)) :- three(X,X,X)', 0, monkeypatch)
    game._program.static()
    assert len(game.legal_moves('a')) == 3


def test_a_product_that_goes_round_in_a_circle_runs_forward(monkeypatch):
    """No answer inside a circle can be kept, so asking took exponential time: on this grid of 64 it did not return."""
    cells = [(x, y) for x in range(8) for y in range(8)]
    near = '\n'.join('near(c%d%d,c%d%d)' % (*a, *b) for a in cells for b in cells if abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1)
    text = BASE + near + ('\nterminal :- ~true(s)\njoined(P,X,Y) :- role(P) & near(X,Y) & true(s)\njoined(P,X,Y) :- near(X,Z) & joined(P,Z,Y)\n'
                          'legal(P,go(X,Y)) :- joined(P,X,Y)')
    game = _with_many(text, 0, monkeypatch)
    assert len(game.legal_moves('a')) == 64 * 64 and not game._program.products
