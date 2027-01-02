"""The finer rules the user asked for on 2027-01-01 (#660): lgref.identify.v23_fine. DRAFT, like the method."""
import collections
import csv
import random

import pytest

from ggp.game import GGPGame
from ggp.infix import forms_to_infix_lines, parse_infix
from lgref.bench import catalog, gdl_valid, methods, redundant
from lgref.identify import v23_fine
from lgref.identify.clauses import normalize

EXACT = ('nim', 'tictactoe', 'corridor', 'breakthrough5', 'dropthree')


def read(game):
    with open(catalog.game_path(game)) as handle:
        return parse_infix(handle.read())


def groups(forms):
    nodes = normalize(forms)
    at = {n.node_id: n.index for n in nodes}
    return {frozenset(at[i] for i in g) for g in methods.run('lgref_v23_fine', nodes, seed=0).groups}


def sheet(game):
    out = collections.defaultdict(set)
    with open('lgref/bench/references/%s.csv' % game) as handle:
        for row in csv.DictReader(line for line in handle if not line.startswith('#')):
            out[row['rules']].add(int(row['index']))
    return {frozenset(s) for s in out.values()}


def together(forms, *starts):
    """The statements of the one group that holds all rules beginning like `starts`, as text."""
    lines = forms_to_infix_lines(forms)
    for g in groups(forms):
        text = [lines[i] for i in g]
        if all(any(t.startswith(s) for t in text) for s in starts):
            return text
    return None


@pytest.mark.parametrize('game', EXACT)
def test_the_sheet_s_rules_exactly(game):
    assert groups(read(game)) == sheet(game)


@pytest.mark.parametrize('game', catalog.in_split('dev')[:1] + ['light_cycles_3p', 'montyhall', 'tricks_mini'])
def test_every_statement_is_in_exactly_one_group(game):
    forms = read(game)
    count = collections.Counter(i for g in groups(forms) for i in g)
    assert sorted(count) == list(range(len(forms))) and set(count.values()) == {1}


def test_three_ways_to_crash_are_three_rules():
    forms = read('light_cycles_3p')
    lines = forms_to_infix_lines(forms)
    crash = [i for i, t in enumerate(lines) if t.startswith('crash(')]
    assert len(crash) == 3 and sum(any(i in g for i in crash) for g in groups(forms)) == 3
    assert together(forms, 'lands(P)', 'crash(P) :- does')           # leaving the grid, with the helper only it uses


def test_who_starts_the_players_and_the_starting_position_are_apart():
    forms = read('tictactoe')
    assert all('control' not in t for t in together(forms, 'init(cell(1,1,b))'))
    assert together(forms, 'init(control(xplayer))') == ['init(control(xplayer))']
    assert together(forms, 'role(xplayer)') == ['role(xplayer)', 'role(oplayer)'] or len(together(forms, 'role(xplayer)')) == 2


def test_waiting_stands_with_the_turn_also_for_chance():
    assert together(read('race_dice'), 'legal(random,noop)', 'next(control(')


@pytest.mark.parametrize('game', ('nim', 'tictactoe', 'corridor'))
@pytest.mark.parametrize('kind', sorted(redundant.ALL))
def test_what_is_said_twice_changes_no_group(game, kind):
    """The same game, and the statements of the original stay grouped as they were."""
    forms = read(game)
    other, origin = redundant.ALL[kind](forms)
    gdl_valid.require(other, kind)
    a, b, rng = GGPGame('\n'.join(forms_to_infix_lines(forms))), GGPGame('\n'.join(forms_to_infix_lines(other))), random.Random(1)
    for _ in range(3):
        a.reset()
        b.reset()
        while not a.is_terminal():
            assert a.state == b.state and not b.is_terminal()
            assert all(set(a.legal_moves(r)) == set(b.legal_moves(r)) for r in a.roles)
            move = {r: rng.choice(a.legal_moves(r)) for r in a.roles}
            a.step(move)
            b.step(move)
        assert b.is_terminal() and all(a.goal(r) == b.goal(r) for r in a.roles)
    helper = {i for i in range(len(other)) if str(other[i]).count('_so') and other[i][1] in (('always_so',), ('never_so',), 'always_so', 'never_so')
              or 'denied' in str(other[i][1])}
    now = {frozenset(next(iter(origin[i])) for i in g if i not in helper) for g in groups(other)} - {frozenset()}
    assert now == groups(forms)


def rule(text):
    return parse_infix(text)[0]


def test_covers():
    general, special = rule('open(X) :- true(cell(X, b))'), rule('open(Y) :- true(cell(Y, b)) & true(control(red))')
    assert v23_fine.covers(general, special) and not v23_fine.covers(special, general)
    assert v23_fine.covers(rule('alive(P, K) :- true(at(P, K))'), rule('alive(P, king) :- true(at(P, king))'))
    assert not v23_fine.covers(rule('a(X) :- true(f(X, X))'), rule('a(X) :- true(f(X, Y)) & true(g(Y))'))
    assert not v23_fine.covers(rule('a(X) :- true(f(X))'), rule('a(X) :- ~true(f(X)) & true(g(X))'))


def test_plain_logic_leaves_the_development_games_as_they_are():
    for game in catalog.in_split('dev'):
        forms = read(game)
        assert v23_fine.plain_logic(forms) == (forms, {}), game


def test_plain_logic():
    forms = parse_infix('role(red)\nyes :- role(red)\nno :- role(red) & ~role(red)\n'
                        'a :- true(f) & yes & true(f)\nb :- true(f) & ~no\n'
                        'c :- true(f)\nc :- true(f) & true(g)\n'
                        'd :- true(f) & true(h) & true(g)\nd :- true(f) & true(h) & ~true(g)\n'
                        'e :- true(f)\ne :- true(g) & ~true(g)\n')
    out, gone = v23_fine.plain_logic(forms)
    assert out[3] == rule('a :- true(f)') and out[4] == rule('b :- true(f)')
    assert gone == {6: 5, 8: 7, 10: 9} and out[7] == rule('d :- true(f) & true(h)')


def rewritten(game, kind):
    from lgref.bench import rewrites
    return rewrites.rewrite(kind, read(game), 0)[0]


def holds(forms, *texts):
    """Whether one group holds all these statements (as written)."""
    lines = forms_to_infix_lines(forms)
    at = [[i for i, t in enumerate(lines) if t.startswith(s)] for s in texts]
    assert all(at), 'not in the text'
    return any(all(any(i in g for i in q) for q in at) for g in groups(forms))


def test_no_move_loses_is_one_rule_without_a_name_for_it():
    """"The player to move cannot move" is only a denial about one player: it still joins the end and what it pays."""
    assert holds(rewritten('breakthrough5', 'inline'), 'terminal :- true(control(P)) & ~mobile(P)', 'goal(P,0) :- true(control(P)) & ~mobile(P)')


def test_lines_stay_one_rule_when_written_out():
    forms = rewritten('tictactoe', 'unfold_cases')
    assert holds(forms, 'row(', 'column(', 'diagonal(', 'terminal :- row(', 'terminal :- diagonal(')


def test_the_ways_to_lose_stay_apart_when_written_out():
    forms = rewritten('dobutsu_shogi', 'unfold_cases')
    assert not holds(forms, 'goal(P,0) :- lionless(P)', 'goal(P,0) :- stuck(P)')
    assert holds(forms, 'decided :- stuck(P)', 'goal(P,0) :- stuck(P)')


def test_where_a_rider_lands_is_the_move_itself():
    forms = rewritten('light_cycles_3p', 'unfold_cases')
    assert holds(forms, 'next(wall(X,Y)) :- true(wall(X,Y))', 'next(wall(X,Y)) :- target(')


QUEENS = ('alive(P, K) :- true(cell(F, P, K))\nroyal(P) :- true(cell(F, P, queen)) & true(mark(F))\n'
          'lost(P) :- role(P) & ~royal(P)\nlost(P) :- role(P) & ~alive(P, queen)\n')


@pytest.mark.parametrize('text, a, b, answer', [
    (QUEENS, 2, 3, True),                       # no queen at all: then no royal queen
    (QUEENS, 3, 2, False),                      # no royal queen: another queen may live
    ('x(A) :- true(f(A))\nx(A) :- true(g(A))\ny(A) :- true(f(A))\nw(A) :- x(A)\nw(A) :- y(A)', 3, 4, True),
    ('x(A) :- true(f(A))\nx(A) :- true(g(A))\ny(A) :- true(f(A))\nw(A) :- x(A)\nw(A) :- y(A)', 4, 3, False),
    ('p(A) :- true(f(A, B)) & true(g(B))\nq(A) :- p(A)\nq(A) :- true(f(A, C)) & true(g(C))', 1, 2, True),
    ('p(A) :- true(f(A, B)) & true(g(B))\nq(A) :- p(A)\nq(A) :- true(f(A, C)) & true(g(D))', 1, 2, False),       # two things, not one
    ('a(P) :- true(f(P, X))\nq(P) :- ~true(f(P, one)) & role(P)\nq(P) :- ~a(P) & role(P)', 1, 2, True),
    ('a(P) :- true(f(P, X))\nq(P) :- ~true(f(P, one)) & role(P)\nq(P) :- ~a(P) & role(P)', 2, 1, False),
    ('p(B) :- true(f(B))\nr(B) :- true(g(B))\nw(A) :- true(c(A)) & p(B) & r(B)\nw(A) :- true(c(A)) & true(f(C)) & true(g(D))', 2, 3, False),   # one thing is both
    ('e(1, 2)\ne(2, 3)\nl(W) :- e(A, B) & true(c(A, 1, W)) & true(c(B, 2, W))\nl(W) :- e(A, B) & true(c(A, 2, W)) & true(c(B, 1, W))', 2, 3, False),
])
def test_what_follows_through_definitions(text, a, b, answer):
    """Whether rule `b` only repeats rule `a`. The last one is the two diagonals, which a first draft mixed up."""
    forms = parse_infix(text)
    assert v23_fine.Follows(forms).repeats(forms[a], forms[b]) is answer


def test_what_follows_is_true_in_every_small_position():
    """Random little descriptions: where `repeats` says yes, no position makes `b` hold without `a`."""
    rng, yes = random.Random(5), 0
    atoms = ['true(f(A))', 'true(g(A))', 'true(h(A, B))', '~true(f(A))', '~true(h(A, A))', 'p(A)', 'q(A)', '~p(A)', '~q(A)', 'true(h(B, A)) & true(g(B))']
    from ggp.game import GGPGame
    for _ in range(400):
        pick = lambda pool: ' & '.join(['s(A)'] + rng.sample(pool, rng.randint(1, 2)))
        base = [t for t in atoms if 'p(' not in t and 'q(' not in t]
        names = ['p(A) :- ' + pick(base) for _i in range(rng.randint(1, 2))] + ['q(A) :- ' + pick(base + ['p(A)', '~p(A)']) for _i in range(rng.randint(1, 2))]
        lines = ['s(1)', 's(2)'] + names
        a, b = 'w(A) :- ' + pick(atoms), 'w(A) :- ' + pick(atoms)
        forms = parse_infix('\n'.join(lines + [a, b]))
        if not v23_fine.Follows(forms).repeats(forms[-2], forms[-1]):
            continue
        yes += 1
        facts = ['f(1)', 'f(2)', 'g(1)', 'g(2)', 'h(1, 1)', 'h(1, 2)', 'h(2, 1)', 'h(2, 2)']
        rules = lines + [a.replace('w(A)', 'legal(r, a(A))'), b.replace('w(A)', 'legal(r, b(A))')]
        text = '\n'.join(['role(r)', 'terminal :- never', 'goal(r, 0)', 'next(f(1))', 'legal(r, wait)'] + rules)
        game = GGPGame(text)
        for bits in range(256):
            game.state = frozenset(parse_infix(x)[0] for i, x in enumerate(facts) if bits >> i & 1)
            moves = {str(m) for m in game.legal_moves('r')}
            for n in '12':
                assert str(('b', n)) not in moves or str(('a', n)) in moves, (lines, a, b, bits)
    assert yes >= 20, yes
