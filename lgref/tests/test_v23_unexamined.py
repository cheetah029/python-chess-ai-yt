"""Pieces 14 to 18 of V2.3 (lgref.identify.v23_order), added after the first freeze was lifted (#660): hand-built cases,
the faults an independent review found, and invariance under order and names."""
import itertools
import random
import time

import pytest

from ggp.infix import parse_infix
from lgref.bench import catalog, methods
from lgref.identify import clauses, v23_order


def _groups(step, text, groups):
    """`step` on the statements of `text`, with `groups` given in both orders, as sorted tuples of positions."""
    nodes = clauses.normalize(parse_infix(text))
    at = {n.node_id: i for i, n in enumerate(nodes)}
    ids = {i: s for s, i in at.items()}
    given = [frozenset(ids[i] for i in g) for g in groups]
    with v23_order.scope():
        got = [getattr(v23_order, step)(nodes, list(gs)) for gs in (given, given[::-1])]
    a, b = (sorted(tuple(sorted(at[s] for s in g)) for g in x) for x in got)
    assert a == b
    return a


def _run(text):
    nodes = clauses.normalize(parse_infix(text))
    got = methods.run('lgref_v23', nodes, seed=0)
    at = {n.node_id: i for i, n in enumerate(nodes)}
    return got, {frozenset(at[s] for s in g) for g in got.groups}


# ---- piece 16: a helper nothing in its group uses ----------------------------------------------

STRANGER = """
    next(moved(X)) :- does(P, go(X))
    next(moved(X)) :- does(P, swap(X))
    target(X) :- true(at(X)) & ~true(moved(X))
    legal(P, push(X)) :- true(control(P)) & target(X)
    legal(P, pull(X)) :- true(control(P)) & target(X)
"""


def test_a_helper_nothing_in_its_group_uses_goes_to_most_of_its_users():
    assert _groups('strangers_home', STRANGER, [(0, 1, 2), (3, 4)]) == [(0, 1), (2, 3, 4)]


def test_it_stays_if_something_there_uses_it_or_if_its_users_are_evenly_spread():
    used = STRANGER + "    next(seen(X)) :- target(X)\n"
    assert _groups('strangers_home', used, [(0, 1, 2, 5), (3, 4)]) == [(0, 1, 2, 5), (3, 4)]
    more = STRANGER + "    next(at(X)) :- true(at(X))\n    next(control(P)) :- true(control(P))\n"
    assert _groups('strangers_home', more, [(0, 1, 2), (3, 5), (4, 6)]) == [(0, 1, 2), (3, 5), (4, 6)]


def test_a_definition_that_is_a_whole_group_stays_with_or_without_a_mere_name():
    """kriegmnk_5_5_4 under `keyword_reads`: a name for `true` beside the 28 lines sent them all to the endings."""
    text = '''
        line(W) :- holds(at(1, W)) & holds(at(2, W))
        line(W) :- holds(at(3, W)) & holds(at(4, W))
        terminal :- line(x)
        goal(x, 100) :- line(x)
        holds(F) :- true(F)
    '''
    assert _groups('strangers_home', text, [(0, 1, 4), (2, 3)]) == [(0, 1, 4), (2, 3)]
    assert _groups('strangers_home', text, [(0, 1), (2, 3), (4,)]) == [(0, 1), (2, 3), (4,)]


def test_what_is_left_is_one_rule_however_it_is_written():
    """homestead under `next_helper`: the bonus left its group only when "a building stays" was two statements."""
    text = '''
        bonus(P) :- true(built(P, well))
        next(built(P, B)) :- true(built(P, B))
        crop(P) :- true(farm(P)) & bonus(P)
        next(farm(P)) :- true(farm(P))
        crop(P) :- true(field(P)) & bonus(P)
    '''
    assert _groups('strangers_home', text, [(0, 1), (2, 3, 4)]) == [(0, 1), (2, 3, 4)]
    split = text.replace('next(built(P, B)) :- true(built(P, B))', 'next(built(P, B)) :- via(B, P)') \
        + '        via(B, P) :- true(built(P, B))\n'
    assert _groups('strangers_home', split, [(0, 1, 5), (2, 3, 4)]) == [(0, 1, 5), (2, 3, 4)]


def test_with_users_everywhere_it_goes_to_its_own_table():
    text = """
        next(rock(X)) :- true(rock(X))
        next(rock(X)) :- does(P, roll(X))
        blocked(X, Y) :- true(rock(c)) & pair(X, Y)
        pair(1, 2)
        pair(2, 1)
        legal(P, a(X, Y)) :- true(control(P)) & ~blocked(X, Y)
        next(q(X)) :- true(q(X))
        legal(P, b(X, Y)) :- true(control(P)) & ~blocked(X, Y)
        next(r(X)) :- true(r(X))
    """
    assert _groups('strangers_home', text, [(0, 1, 2), (3, 4), (5, 6), (7, 8)]) == [(0, 1), (2, 3, 4), (5, 6), (7, 8)]


def test_mere_names_are_no_users_and_no_company():
    """The rewording that names shared conditions made 8 cells worse before names were seen through."""
    text = """
        next(moved(X)) :- cond(P, X)
        next(moved(X)) :- does(P, swap(X))
        target(X) :- cond(P, X) & ~true(moved(X))
        legal(P, push(X)) :- true(control(P)) & other(X)
        legal(P, pull(X)) :- true(control(P)) & other(X)
        cond(P, X) :- does(P, go(X))
        other(X) :- target(X)
    """
    assert _groups('strangers_home', text, [(0, 1, 2, 5), (3, 4), (6,)]) == [(0, 1, 5), (2, 3, 4), (6,)]


def test_a_repeated_position_stays_with_the_record_of_positions():
    """Found by review: piece 16 undid `place_state_helpers`."""
    text = """
        next(count(X)) :- true(count(X))
        next(count(X)) :- does(P, up(X))
        repeated :- true(count(3))
        terminal :- repeated
        goal(P, 50) :- role(P) & repeated
    """
    assert _groups('strangers_home', text, [(0, 1, 2), (3, 4)]) == [(0, 1, 2), (3, 4)]


# ---- piece 17: near-copies and denied helpers ---------------------------------------------------

COPY = """
    full(X) :- true(cell(X, P)) & on(P)
    fullbut(X, Y) :- true(cell(X, P)) & on(P) & distinct(X, Y)
    next(taken(X)) :- does(P, go(X)) & full(X)
    reach(X, Y) :- step(X, Z) & ~fullbut(Z, Y) & step(Z, Y)
    legal(P, fly(X)) :- true(control(P)) & ~reach(X, X)
    on(w)
"""


def test_a_near_copy_goes_to_the_rule_it_serves():
    assert _groups('serve', COPY, [(0, 1, 2), (3, 4), (5,)]) == [(0, 2), (1, 3, 4), (5,)]


def test_a_near_copy_stays_if_its_original_has_no_users_of_its_own():
    text = COPY.replace(' & full(X)', '')
    assert _groups('serve', text, [(0, 1, 2), (3, 4), (5,)]) == [(0, 1, 2), (3, 4), (5,)]


DENIED = """
    glides(X) :- true(at(X, bishop))
    glides(X) :- true(form(X, bishop))
    next(form(X, F)) :- true(form(X, F))
    reach(X) :- true(at(X, K)) & ~glides(X)
    reach(X) :- true(jump(X)) & ~glides(X)
"""


def test_a_helper_only_denied_goes_to_its_one_user():
    more = DENIED + "    next(form(X, F)) :- does(P, turn(X, F))\n"
    assert _groups('serve', more, [(0, 1, 2, 5), (3, 4)]) == [(0, 1, 3, 4), (2, 5)]
    assert _groups('serve', DENIED, [(0, 1, 2), (3, 4)]) == [(0, 1, 2), (3, 4)]           # one would be left alone


def test_it_stays_if_it_is_also_asked_for_plainly_or_known():
    end = "    next(form(X, F)) :- does(P, turn(X, F))\n"
    for more in ('true(jump(X)) & glides(X)', 'true(jump(X)) & knows(P, glides(X))'):
        text = DENIED.replace('true(jump(X)) & ~glides(X)', more) + end
        assert _groups('serve', text, [(0, 1, 2, 5), (3, 4)]) == [(0, 1, 2, 5), (3, 4)], more


def test_its_facts_go_along_and_it_follows_a_user_that_moves_too():
    text = """
        h(X) :- true(a(X))
        h(X) :- true(b(X))
        h(k)
        next(z(X)) :- true(z(X))
        next(z(X)) :- does(P, z(X))
        u(X) :- true(c(X)) & ~h(X)
        u(X) :- true(d(X)) & ~h(X)
        next(y(X)) :- true(y(X))
        next(y(X)) :- does(P, y(X))
        next(q(X)) :- true(q(X)) & ~u(X)
        next(q(X)) :- does(P, q(X)) & ~u(X)
    """
    got = _groups('serve', text, [(0, 1, 2, 3, 4), (5, 6, 7, 8), (9, 10)])
    assert got == [(0, 1, 2, 5, 6, 9, 10), (3, 4), (7, 8)]


# ---- piece 14: one choice written out -----------------------------------------------------------

def _alike(text):
    forms = parse_infix(text)
    acts = [f[1][2] if f[0] == '<=' else f[2] for f in forms
            if f[0] == 'legal' or f[0] == '<=' and isinstance(f[1], tuple) and f[1][0] == 'legal']
    with v23_order.scope():
        slots, _values = clauses.discover_subject_slots(acts)
        return set(slots), v23_order.alike_values(forms, slots)


WAYS = ''.join('legal(P, move(%s)) :- true(alive(P)) & open(%s)\nopen(%s)\n' % (d, d, d) for d in 'nsew')


def test_directions_written_out_are_one_choice():
    assert _alike(WAYS) == ({'move'}, {'move'})


def test_a_piece_with_a_rule_of_its_own_is_a_subject():
    assert _alike(WAYS + 'legal(P, move(n)) :- true(tired(P))\n')[1] == set()


def test_a_rule_that_only_knows_about_a_value_counts():
    for body in ('does(w, move(n))', 'knows(P, does(w, move(n)))'):
        text = WAYS + 'next(q(P)) :- true(q(P)) & z(P)\nz(P) :- %s\n' % body
        assert _alike(text)[1] == set(), body


def test_a_compound_value_does_not_crash():
    """Found by review: `pair(A, B)` in the place of a value raised AttributeError."""
    text = WAYS + 'legal(P, move(pair(A, B))) :- true(both(P, A, B))\n'
    assert _alike(text)[0] == {'move'}
    _run('role(w)\ninit(alive(w))\nterminal :- ~true(alive(w))\ngoal(w, 100) :- true(alive(w))\n' + text)


def test_a_legal_fact_is_a_rule_without_conditions():
    fact, rule = ('legal(w, move(up))\n', 'legal(w, move(up)) :- role(w)\n')
    assert _alike(WAYS + fact)[1] == _alike(WAYS + rule)[1] == set()


# ---- piece 15: the players -----------------------------------------------------------------------

PLAYERS = """
    role(w)
    role(b)
    init(control(w))
    goal(P, 100) :- won(P)
    goal(P, 0) :- role(P) & ~won(P)
    terminal :- won(P)
"""


def _setup(text, groups, setup):
    nodes = clauses.normalize(parse_infix(text))
    at = {n.node_id: i for i, n in enumerate(nodes)}
    ids = {i: s for s, i in at.items()}
    got, start = v23_order.players_with_setup(nodes, [frozenset(ids[i] for i in g) for g in groups],
                                              frozenset(ids[i] for i in setup))
    return sorted(tuple(sorted(at[s] for s in g)) for g in got), tuple(sorted(at[s] for s in start))


def test_the_players_go_with_the_starting_position():
    assert _setup(PLAYERS, [(0, 1, 3, 4, 5)], (2,)) == ([(3, 4, 5)], (0, 1, 2))
    assert _setup(PLAYERS, [(0, 1), (3, 4, 5)], (2,)) == ([(3, 4, 5)], (0, 1, 2))
    assert _setup(PLAYERS, [(0, 1, 3, 4, 5)], ()) == ([(0, 1, 3, 4, 5)], ())


def test_no_single_rule_is_left_alone_with_or_without_its_helper():
    idle = PLAYERS + "    legal(P, noop) :- role(P) & out(P)\n    out(P) :- ~true(alive(P))\n"
    assert _setup(idle, [(0, 1, 6), (3, 4, 5), (7,)], (2,))[1] == (2,)
    assert _setup(idle, [(0, 1, 6, 7), (3, 4, 5)], (2,))[1] == (2,)


def test_a_mere_name_beside_the_players_does_not_hold_them():
    named = PLAYERS + "    player(P) :- role(P)\n    champion(P) :- won(P)\n"
    assert _setup(named, [(0, 1, 6, 7), (3, 4, 5)], (2,)) == ([(3, 4, 5), (7,)], (0, 1, 2, 6))


def test_all_the_players_go_or_none():
    text = PLAYERS + "    legal(w, noop) :- true(c(b))\n"
    assert _setup(text, [(0, 6), (1, 3, 4, 5)], (2,)) == ([(0, 6), (1, 3, 4, 5)], (2,))


def test_a_case_or_a_helper_that_calls_itself_is_not_left_alone_by_the_players():
    case = PLAYERS + "    xwins :- line(w, three)\n    line(w, X) :- true(at(X))\n"
    assert _setup(case, [(0, 1, 6), (3, 4, 5, 7)], (2,))[1] == (2,)
    loop = PLAYERS + "    k(X) :- k(X) & role(X)\n"
    assert _setup(loop, [(0, 1, 6), (3, 4, 5)], (2,))[1] == (2,)


def test_no_candidate_of_the_pool_takes_the_players_away():
    with open(catalog.game_path('tictactoe')) as handle:
        got, _g = _run(handle.read())
    players = {s for s in got.info['setup'] if s.startswith('role')}
    assert len(players) == 2
    assert not any(players & set(c.core) for c in got.candidates[:got.info['n_pool']] if not set(c.core) <= players)


# ---- the endings see through mere names only ------------------------------------------------------

def test_endings_are_not_joined_through_different_cases_of_one_relation():
    text = """
        full :- owns(w, 3)
        terminal :- full
        terminal :- owns(b, 3)
        rich(P) :- owns(P, 1)
        goal(P, 100) :- rich(P)
        goal(P, 0) :- role(P) & ~rich(P)
        owns(P, N) :- true(has(P, N))
    """
    apart = [(0, 1, 2), (3, 4, 5), (6,)]
    assert _groups('join_endings', text.replace('terminal :- owns(b, 3)', 'terminal :- true(late)'), apart) == apart


# ---- piece 18: conditions pulled out under a name -------------------------------------------------

def _inside(text):
    nodes = clauses.normalize(parse_infix(text))
    with v23_order.scope():
        return v23_order.within_their_user(v23_order.category_names([n.raw for n in nodes]))[1]


def test_a_plain_condition_used_once_is_read_inside():
    assert _inside("next(q(X)) :- true(q(X)) & h(X)\nh(X) :- true(a(X)) & true(b(X))\n") == {1: 0}


@pytest.mark.parametrize('text', [
    "next(q(X)) :- true(q(X)) & ~h(X)\nh(X) :- true(a(X)) & true(b(X))\n",                           # denied
    "next(q(X)) :- h(X)\nh(X) :- true(a(X)) & true(b(X))\n",                                         # all it asks for
    "next(q(X)) :- true(q(X)) & h(X)\nnext(r(X)) :- true(r(X)) & h(X)\nh(X) :- true(a(X)) & true(b(X))\n",  # used twice
    "next(q(X)) :- true(q(X)) & h(X)\nh(X) :- does(P, go(X)) & true(b(X))\n",                        # about the move
    "next(q(X)) :- true(q(X)) & h(X)\nh(X) :- acted(X) & true(b(X))\nacted(X) :- does(P, go(X))\n",  # by a name
    "next(q(X)) :- true(q(X)) & h(X)\nh(X) :- num(X) & even(X)\nnum(1)\neven(1)\n",                  # a table
    "next(q(X)) :- true(q(X)) & h(X)\nh(A, B) :- true(a(A)) & true(b(B))\n",                         # another arity
])
def test_other_helpers_stay(text):
    assert 1 not in _inside(text) and 2 not in _inside(text)


def test_no_statement_is_left_alone_by_the_second_reading():
    """Found by review (F4), shrunk from a random program."""
    text = """
        t(k3)
        h3(X, Y) :- h4(X, k1) & h5(X, k1)
        h4(X, Y) :- true(f0(X, k2)) & true(f1(Y, k1)) & h5(X, Y)
        h4c(X, Y) :- true(f0(X, k2)) & true(f1(Y, k1)) & h5(X, Y)
        next(f3(X, Y)) :- t(X) & true(f2(X, Y)) & h4c(X, Y)
        next(f1(X, Y)) :- t(X) & true(f0(X, Y)) & h4c(X, Y)
        h4x(X, Y, W) :- true(f0(X, k2)) & true(f1(Y, k1)) & h5(X, Y) & distinct(X, W)
        next(f1(X, Y)) :- t(X) & true(f2(X, Y)) & h4x(X, Y, k1)
        h5(X, Y) :- t(Y)
        h5(X, Y) :- true(f1(Y, k1)) & true(f3(Y, Z)) & t(Y)
        h5(X, Y) :- true(f1(Y, Y)) & true(f1(Y, X))
    """
    assert min(map(len, _run(text)[1])) > 1


# ---- all together -------------------------------------------------------------------------------

def _game(rng):
    """A small random game with near-copies, denied and pulled-out helpers, players and written-out values."""
    lines = ['role(w)', 'role(b)', 'init(control(w))', 'init(p(1))', 'on(1)', 'on(2)']
    for k in range(rng.randint(2, 4)):
        lines += ['h%d(X) :- true(p(X)) & %strue(q%d(X))' % (k, rng.choice(['', '~']), k),
                  'next(q%d(X)) :- true(q%d(X)) & %sh%d(X)' % (k, k, rng.choice(['', '~']), rng.randint(0, k)),
                  'next(q%d(X)) :- does(P, a%d(X)) & on(X)' % (k, k),
                  'legal(P, a%d(X)) :- true(control(P)) & on(X) & %sh%d(X)' % (k, rng.choice(['', '~']), k)]
    lines += ['full(X) :- true(p(X)) & on(X)', 'fullbut(X, Y) :- true(p(X)) & on(X) & distinct(X, Y)',
              'legal(P, fly(X)) :- true(control(P)) & on(X) & ~fullbut(X, 1)', 'next(p(X)) :- true(p(X)) & full(X)']
    lines += ['legal(P, go(%s)) :- true(control(P)) & true(p(%d))' % (d, rng.randint(1, 2)) for d in 'nsew']
    return lines + ['terminal :- full(2)', 'goal(P, 100) :- role(P) & full(2)', 'goal(P, 0) :- role(P) & ~full(2)']


@pytest.mark.parametrize('seed', range(12))
def test_order_and_names_do_not_matter_and_nothing_is_lost(seed):
    rng = random.Random(seed)
    lines = _game(rng)
    got, groups = _run('\n'.join(lines))
    assert frozenset().union(*groups) == set(range(len(lines)))
    shown = {frozenset(g) for g in got.groups}
    display = got.candidates[got.info['n_pool']:]
    assert {frozenset(c.core) | frozenset(c.shared) for c in display} | {frozenset(got.info['setup'])} >= shown
    twice = {s for g in shown for s in g if sum(s in h for h in shown) > 1}         # shown in two groups: deleted with neither
    assert all(not twice & set(c.core) or set(c.core) <= twice for c in display)
    order = list(range(len(lines)))
    rng.shuffle(order)
    renamed = [lines[i].replace('h0', 'zeta').replace('fullbut', 'aaa').replace('full', 'mmm') for i in order]
    again = _run('\n'.join(renamed))[1]
    assert {frozenset(order[i] for i in g) for g in again} == groups


# ---- the order in which a helper lists its arguments --------------------------------------------

def _own_orders(text, seed):
    """`text` with the arguments of every helper listed in an order of its own."""
    rng, forms = random.Random(seed), parse_infix(text)
    names = {(f[1] if f[0] == '<=' else f)[0] for f in forms if isinstance(f[1] if f[0] == '<=' else f, tuple)}
    names -= {'legal', 'next', 'init', 'role', 'goal', 'terminal', 'sees'}
    order = {}

    def told(t):
        if not isinstance(t, tuple):
            return t
        if t[0] in ('not', 'or', 'and'):
            return (t[0],) + tuple(map(told, t[1:]))
        if t[0] == 'knows':
            return t[:-1] + (told(t[-1]),)
        if t[0] in names and len(t) > 2:
            at = order.setdefault((t[0], len(t)), rng.sample(range(1, len(t)), len(t) - 1))
            return (t[0],) + tuple(t[i] for i in at)
        return t
    return [('<=', told(f[1])) + tuple(map(told, f[2:])) if f[0] == '<=' else told(f) for f in forms]


NEAR = """
    clear(X, Y, D) :- step(X, Y, D)
    clear(X, Y, D) :- step(X, Z, D) & ~full(Z) & clear(Z, Y, D)
    clearbut(B, X, D, Y) :- step(X, Y, D)
    clearbut(B, X, D, Y) :- step(X, Z, D) & ~fullbut(B, Z) & clearbut(B, Z, D, Y)
    full(X) :- true(cell(X, P)) & on(P)
    fullbut(Y, X) :- true(cell(X, P)) & on(P) & distinct(X, Y)
    on(w)
    step(1, 2, n)
    step(2, 1, s)
"""


@pytest.mark.parametrize('seed', range(6))
def test_near_copies_are_found_in_any_order_of_their_arguments(seed):
    with v23_order.scope():
        assert clauses.detect_predicate_aliases(_own_orders(NEAR, seed)) == {'fullbut': 'full', 'clearbut': 'clear'}


def test_a_near_copy_that_crosses_its_arguments_is_none():
    text = NEAR.replace('clearbut(B, X, D, Y) :- step(X, Y, D)', 'clearbut(B, X, D, Y) :- step(Y, X, D)')
    with v23_order.scope():
        assert 'clearbut' not in clauses.detect_predicate_aliases(parse_infix(text))


def _copies(forms):
    nodes = clauses.normalize(forms)
    with v23_order.scope():
        return v23_order.without_copies(v23_order.category_names([n.raw for n in nodes]))


COPIED = """
    near(X, Y) :- step(X, Y, D) & true(open(X))
    near(X, Y) :- side(X, Y) & true(open(Y))
    nearc(Y, X) :- step(X, Y, D) & true(open(X))
    nearc(Y, X) :- side(X, Y) & true(open(Y))
    far(X, Y) :- step(X, Z, D) & ~near(Z, Y)
    farc(Y, X) :- step(X, Z, D) & ~nearc(Y, Z)
    next(open(X)) :- true(open(X)) & far(X, X)
    next(shut(X)) :- true(shut(X)) & farc(X, 2)
"""


@pytest.mark.parametrize('seed', range(6))
def test_copies_are_found_in_any_order_and_their_callers_use_one(seed):
    new, twin = _copies(_own_orders(COPIED, seed))
    assert {frozenset(p) for p in twin.items()} == {frozenset(p) for p in ((0, 2), (1, 3), (4, 5))}
    (far, x, y), = [g for g in new[7][2:] if g[0].startswith('r:')]
    head, step = new[4][1], next(g for g in new[4][2:] if g[0].startswith('r:') and len(g) == 4)
    assert far == head[0] and len({x, y}) == 2
    start = next(i for i in (1, 2) if head[i] in step)      # where `far` lists its first square
    assert new[7][2 + [g[0] for g in new[7][2:]].index(far)][start] == '2'          # farc(X, 2) starts from 2


def test_helpers_that_differ_only_by_a_crossed_argument_are_no_copies():
    text = COPIED.replace('nearc(Y, X) :- side(X, Y) & true(open(Y))', 'nearc(Y, X) :- side(X, Y) & true(open(X))')
    assert _copies(parse_infix(text))[1] == {}


@pytest.mark.parametrize('seed', range(4))
def test_a_copy_that_calls_the_original_where_that_calls_itself_is_found(seed):
    """othello4 under `duplicate`: comparing helper by helper lost 5 of 43 copies (-.024)."""
    text = """
        way(X, Y, D) :- step(X, Y, D) & true(open(Y))
        way(X, Y, D) :- step(X, Z, D) & way(Z, Y, D)
        wayc(X, Y, D) :- step(X, Y, D) & true(open(Y))
        wayc(X, Y, D) :- step(X, Z, D) & way(Z, Y, D)
        next(open(X)) :- true(open(X)) & way(X, 1, n)
        next(shut(X)) :- true(shut(X)) & wayc(X, 1, n)
        step(1, 2, n)
        step(2, 1, s)
    """
    assert {frozenset(p) for p in _copies(_own_orders(text, seed))[1].items()} == {frozenset((0, 2)), frozenset((1, 3))}


def test_many_alike_arguments_take_no_time():
    names = ['A%d' % i for i in range(12)]
    text = 'all(%s) :- %s\nnext(q(X)) :- all(%s)\n' % (
        ', '.join(names), ' & '.join('true(on(%s))' % n for n in names), ', '.join(['X'] * 12))
    started = time.time()
    assert _copies(parse_infix(text))[1] == {}
    assert time.time() - started < 20


@pytest.mark.parametrize('seed', range(8))
def test_groups_do_not_depend_on_the_order_of_a_helpers_arguments(seed):
    text = '\n'.join(_game(random.Random(seed)))
    nodes = clauses.normalize(_own_orders(text, seed + 100))
    at = {n.node_id: i for i, n in enumerate(nodes)}
    got = {frozenset(at[s] for s in g) for g in methods.run('lgref_v23', nodes, seed=0).groups}
    assert got == _run(text)[1]


# ---- a table that two rules need, and many pulled-out conditions ----------------------------------

def test_a_table_two_rules_need_is_a_group_of_its_own():
    """othello4: the opponent table sat with the scoring, so deleting the scoring lifted it from the flipping rules."""
    text = """
        other(w, b)
        other(b, w)
        goal(P, 100) :- other(P, Q) & beaten(Q)
        goal(P, 0) :- beaten(P)
        next(cell(X, P)) :- does(P, flip(X)) & other(P, Q) & true(cell(X, Q))
        legal(P, flip(X)) :- true(cell(X, Q)) & other(P, Q)
        beaten(P) :- ~true(cell(1, P))
    """
    assert _groups('strangers_home', text, [(0, 1, 2, 3, 6), (4, 5)]) == [(0, 1), (2, 3, 6), (4, 5)]
    here = text + "        ahead(P) :- other(P, Q) & ~beaten(P) & ~beaten(Q)\n"         # as many users here
    assert _groups('strangers_home', here, [(0, 1, 2, 3, 6, 7), (4, 5)]) == [(0, 1, 2, 3, 6, 7), (4, 5)]


def test_a_definition_written_in_more_cases_has_no_more_votes_for_a_table():
    """connect_four under `unfold_cases`: the ending written out four times took the numbers from the columns."""
    text = """
        other(w, b)
        other(b, w)
        goal(P, 100) :- other(P, Q) & beaten(Q)
        goal(P, 0) :- beaten(P)
        next(cell(X, P)) :- does(P, flip(X)) & other(P, Q) & true(cell(X, Q))
        legal(P, flip(X)) :- true(cell(X, Q)) & other(P, Q)
        beaten(P) :- ~true(cell(1, P))
    """
    for case in range(4):
        text += '        goal(P, %d) :- other(P, Q) & beaten(P) & true(turn(%d))\n' % (case, case)
    more = (7, 8, 9, 10)
    # five of seven statements, but one of three definitions, are about the score
    assert _groups('strangers_home', text, [(0, 1, 2, 3, 6) + more, (4, 5)]) == [(0, 1), (2, 3, 6) + more, (4, 5)]
    # the same the other way round: written-out cases in the other group do not pull the table out of its own
    home = [(0, 1, 4, 5), (2, 3, 6) + more]
    assert _groups('strangers_home', text, home) == home
    # cases of one definition that lie in two groups share its vote: 2 2/5 of 3 against 3/5
    split = [(0, 1, 2, 3, 6, 7, 8), (4, 5, 9, 10)]
    assert _groups('strangers_home', text, split) == [(0, 1), (2, 3, 6, 7, 8), (4, 5, 9, 10)]


@pytest.mark.parametrize('one, two', [('next(F) :- does(P, F)', 'next(G) :- true(G)'),
                                      ('legal(P, M) :- free(M)', 'legal(P, N) :- late(N)')])
def test_the_name_of_a_variable_makes_no_definition(one, two):
    """Found by review: rules about any fact or any move counted as one definition or two by the variable's name."""
    text = """
        other(w, b)
        other(b, w)
        legal(P, go(X)) :- other(P, Q) & true(at(X, Q))
        goal(P, 1) :- other(P, Q) & true(at(1, Q))
        %s & other(P, Q)
        %s & other(P, Q)
        terminal :- other(P, Q)
    """
    groups = [(0, 1, 2, 3), (4, 5, 6)]
    for again in (two, two.replace('G', 'F').replace('N', 'M')):
        assert _groups('strangers_home', text % (one, again), groups) == groups     # two definitions against two


def test_what_a_statement_is_a_case_of():
    text = """
        next(cell(X, P)) :- does(P, mark(X))
        next(cell(X, P)) :- true(cell(X, P))
        next(turn(P)) :- true(turn(P))
        next(over) :- true(over)
        legal(P, mark(X)) :- true(cell(X, b)) & role(P)
        legal(P, noop) :- role(P)
        goal(P, 100) :- won(P)
        goal(P, 0) :- lost(P)
        won(P) :- role(P)
        terminal :- won(P)
        init(cell(1, b))
    """
    got = [v23_order._defines(n) for n in clauses.normalize(parse_infix(text))]
    assert got == [('next', 'cell'), ('next', 'cell'), ('next', 'turn'), ('next', 'over'), ('legal', 'mark'),
                   ('legal', 'noop'), ('goal', None), ('goal', None), ('won', None), ('terminal', None),
                   ('init', 'cell')]


def test_tables_that_leave_a_group_are_one_group_each():
    """Until 2026-12-27 tables that left for the same reason stayed together, and none left if only one rule with its helper would
    remain. Now each table is a group (M149) and they leave if two statements or more remain: peg_solitaire `unfold_cases`,
    for which the first form was made, is .974 instead of .945."""
    text = """
        num(1)
        num(2)
        succ(1, 2)
        succ(2, 3)
        stuck :- true(cell(X)) & succ(X, Y) & num(Y)
        terminal :- stuck
        legal(P, a(X)) :- succ(X, Y) & num(Y)
        legal(P, b(X)) :- succ(Y, X) & num(Y)
        goal(P, 0) :- role(P) & stuck
    """
    assert _groups('strangers_home', text, [(0, 1, 2, 3, 4, 5, 8), (6, 7)]) == [(0, 1), (2, 3), (4, 5, 8), (6, 7)]
    less, alone = text.replace('goal(P, 0) :- role(P) & stuck', ''), [(0, 1, 2, 3, 4, 5), (6, 7)]
    assert _groups('strangers_home', less, alone) == [(0, 1), (2, 3), (4, 5), (6, 7)]       # one rule and its helper stay
    lone = less.replace('terminal :- stuck', '')
    assert _groups('strangers_home', lone, [(0, 1, 2, 3, 4), (5, 6)]) == [(0, 1, 2, 3, 4), (5, 6)]      # `stuck` would be alone


def test_conditions_on_tables_are_read_inside_only_if_asked_and_linked():
    forms = clauses.normalize(parse_infix("""
        legal(P, go(X, Y)) :- true(control(P)) & lands(X, Y) & card(X, Y)
        lands(X, Y) :- to(X, Z) & board(Z, Y)
        card(X, Y) :- suit(X) & rank(Y)
        to(1, 2)
        board(2, 3)
    """))
    with v23_order.scope():
        named = v23_order.category_names([n.raw for n in forms])
        assert v23_order.within_their_user(named)[1] == {}
        assert v23_order.within_their_user(named, tables=True)[1] == {1: 0}


@pytest.mark.parametrize('game', ['tricks_mini', 'breakthrough', 'nim'])
def test_pulling_conditions_out_or_copying_helpers_changes_no_group(game):
    from lgref.bench import experiments
    rows = experiments.invariance_rows([game], ['lgref_v23'], seeds=(0,), rewrite_names=['extract', 'duplicate'])
    assert [r['f1'] for r in rows] == [1.0, 1.0]


# ---- third review: names, positions and time in the search for copies and near-copies ------------

def _aliases(text):
    with v23_order.scope():
        return clauses.detect_predicate_aliases(parse_infix(text))


@pytest.mark.parametrize('names', ['ABCD', 'WXYZ', 'ZYXW', 'CDAB'])
def test_variable_names_inside_a_term_of_the_head_play_no_part(names):
    text = """
        near(sq(A,B), sq(C,D)) :- step(A,C) & true(open(B)) & step(D,B)
        nearc(sq({0},{1}), sq({2},{3})) :- step({0},{2}) & true(open({1})) & step({3},{1})
        next(open(X)) :- true(open(X)) & near(sq(X,1), sq(2,2))
        next(shut(X)) :- true(shut(X)) & nearc(sq(X,1), sq(2,2))
    """.format(*names)
    assert set(map(frozenset, _copies(parse_infix(text))[1].items())) == {frozenset({0, 1})}
    text = """
        full(sq(X,Y)) :- true(cell(X,Y,P)) & on(P)
        fullbut(sq({0},{1}), {2}) :- true(cell({0},{1},P)) & on(P) & distinct({0},{2})
    """.format(*names)
    assert _aliases(text) == {'fullbut': 'full'}


@pytest.mark.parametrize('order', ['X, Y', 'Y, X'])
def test_callers_of_a_symmetric_helper_are_found_whatever_its_copy_lists_first(order):
    text = """
        adj(X, Y) :- succ(X, Y)
        adj(X, Y) :- succ(Y, X)
        adjc(ORDER) :- succ(X, Y)
        adjc(ORDER) :- succ(Y, X)
        free(X, Y) :- adj(X, Y) & true(cell(Y, b))
        freec(X, Y) :- adjc(ORDER) & true(cell(Y, b))
        next(a) :- free(1, 2) & true(u)
        next(b) :- freec(1, 2) & true(v)
    """.replace('ORDER', order)
    twin = _copies(parse_infix(text))[1]
    assert len(twin) == 3 and {twin[2], twin[3]} == {0, 1} and twin[5] == 4        # `adj`'s two rules stay two


@pytest.mark.parametrize('seed', range(5))
@pytest.mark.parametrize('kind', ['less', 'same'])
def test_arguments_in_a_row_are_told_apart(kind, seed):
    """Arguments that look alike one by one but cannot be swapped: their raw order decided."""
    rng, names = random.Random(seed), list('ABCDEFG')
    rules = ['true(%s(%s, %s))' % (kind, a, b) for a, b in zip(names, names[1:])]
    if kind == 'same':
        rules = ['true(on(%s)) & true(on(%s))' % (a, b) for a, b in zip(names, names[1:])]
    other = rng.sample(names, 7)
    text = '\n'.join(['p(%s) :- %s' % (', '.join(names), r) for r in rules]
                     + ['q(%s) :- %s' % (', '.join(other), r) for r in rng.sample(rules, 6)])
    assert len(_copies(parse_infix(text))[1]) == 6


@pytest.mark.parametrize('order', list(itertools.permutations('XYUV'))[::5])
def test_blocks_of_arguments_can_be_interchangeable(order):
    """"Next to" for two squares: only a whole square can change places with the other."""
    text = '''
        nb(X, Y, U, V) :- succ(X, U) & same(Y, V)
        nb(X, Y, U, V) :- succ(U, X) & same(Y, V)
        nb(X, Y, U, V) :- succ(Y, V) & same(X, U)
        nb(X, Y, U, V) :- succ(V, Y) & same(X, U)
        nbc(ORDER) :- succ(X, U) & same(Y, V)
        nbc(ORDER) :- succ(U, X) & same(Y, V)
        nbc(ORDER) :- succ(Y, V) & same(X, U)
        nbc(ORDER) :- succ(V, Y) & same(X, U)
        free(X, Y, U, V) :- nb(X, Y, U, V) & true(cell(U, V, b))
        freec(X, Y, U, V) :- nbc(ORDER) & true(cell(U, V, b))
    '''.replace('ORDER', ', '.join(order))
    assert sorted(_copies(parse_infix(text))[1]) == [4, 5, 6, 7, 9]
    crossed = text.replace('nbc(%s) & true' % ', '.join(order), 'nbc(%s) & true' % ', '.join(
        {'Y': 'V', 'V': 'Y'}.get(x, x) for x in order))         # (X, V) next to (U, Y) is another condition
    assert sorted(_copies(parse_infix(crossed))[1]) == [4, 5, 6, 7]


@pytest.mark.parametrize('seed', range(4))
def test_a_copy_that_calls_an_original_with_exchanged_arguments_is_found(seed):
    text = '''
        turn(A, B, C) :- turn(B, C, A) & true(z)
        turn(A, B, C) :- true(on(A)) & true(up(B))
        turnc(A, B, C) :- turn(B, C, A) & true(z)
        turnc(A, B, C) :- true(on(A)) & true(up(B))
        swap(A, B) :- swap(B, A)
        swapc(A, B) :- swap(B, A)
        next(a) :- turn(1, 2, 3) & swap(1, 2)
        next(b) :- turnc(1, 2, 3) & swapc(1, 2)
    '''
    assert len(_copies(_own_orders(text, seed))[1]) == 3


def test_the_two_halves_of_a_symmetric_table_are_two_facts():
    assert _copies(parse_infix('other(w, b)\nother(b, w)\nterminal :- other(P, Q) & true(won(P, Q))'))[1] == {}


@pytest.mark.parametrize('names', ['abc', 'acb', 'bca'])
def test_helpers_of_one_name_and_two_arities_are_two_helpers(names):
    text = """
        {0}(X) :- true(cell(X, X, w))
        {0}(X, E) :- true(cell(X, E, w))
        {1}(X) :- true(cell(X, X, w))
        {1}(X, E) :- true(cell(X, E, w))
        {2}(X) :- true(cell(X, X, b)) & succ(X, Z)
        {2}(X, E) :- true(cell(1, X, b)) & succ(X, E)
        r(X, Y) :- {0}(X) & {2}(Y)
        rc(X, Y) :- {1}(X) & {2}(Y)
    """.format(*names)
    assert _copies(parse_infix(text))[1] == {2: 0, 3: 1, 7: 6}


def test_a_rule_without_a_condition_does_not_stop_the_reading_of_tables():
    with v23_order.scope():
        assert not v23_order._linked(())
        assert v23_order.within_their_user([('<=', ('r:any', '?x')), ('<=', ('terminal',), ('r:any', '?x'))], True)


@pytest.mark.parametrize('order', ['X, Y, E', 'E, X, Y', 'Y, X, E'])
def test_near_copies_under_knows_are_found_in_any_order(order):
    text = """
        full(X, Y) :- true(cell(X, Y, P)) & on(P)
        fullbut(ORDER) :- true(cell(X, Y, P)) & on(P) & distinct(X, E)
        sure(R, X, Y) :- knows(R, full(X, Y)) & true(control(R))
        surebut(R, X, Y, E) :- knows(R, fullbut(ORDER)) & true(control(R))
    """.replace('ORDER', order)
    assert _aliases(text) == {'fullbut': 'full', 'surebut': 'sure'}


def test_a_move_with_the_name_of_a_near_copy_is_no_call_of_it():
    """Royal Chess's own names: reading the move as a call with too few arguments crashed."""
    text = """
        full(X) :- true(cell(X, P)) & on(P)
        fullbut(E, X) :- true(cell(X, P)) & on(P) & distinct(X, E)
        go(X) :- full(X) & does(P, fullbut(X))
        gobut(E, X) :- fullbut(E, X) & does(P, fullbut(X))
        gone(E, X) :- fullbut(E, X) & does(P, full(X))
    """
    assert _aliases(text) == {'fullbut': 'full', 'gobut': 'go'}


def test_a_base_written_twice_still_has_its_near_copy():
    """Royal Chess has five near-copies; two were lost because their base stands there twice."""
    text = """
        full(X) :- true(cell(X, P)) & on(P)
        full(Z) :- on(Q) & true(cell(Z, Q))
        fullbut(E, X) :- true(cell(X, P)) & on(P) & distinct(X, E)
    """
    assert _aliases(text) == {'fullbut': 'full'}


def test_many_alike_arguments_take_no_factorial_time():
    names = ['A%d' % i for i in range(10)]
    on, start = ' & '.join('true(on(%s))' % a for a in names), time.process_time()
    assert _aliases('all(%s) :- %s\nmost(E, %s) :- %s & distinct(A0, E)' % (
        ', '.join(names), on, ', '.join(names), on)) == {'most': 'all'}
    assert time.process_time() - start < 20


def test_the_first_of_equal_helpers_does_not_decide_whether_conditions_are_read_inside():
    game = """
        role(w)
        role(b)
        init(cell(1, 1, w))
        init(cell(2, 2, b))
        init(control(w))
        other(w, b)
        other(b, w)
        succ(1, 2)
        succ(2, 3)
        legal(P, go(X, Y)) :- true(control(P)) & true(cell(X, Y, P))
        legal(P, push(X, Y)) :- true(control(P)) & true(cell(X, Y, P)) & h1(X) & lands(X, Y)
        legal(P, noop) :- role(P) & ~true(control(P))
        next(control(P)) :- true(control(Q)) & other(Q, P)
        next(cell(X, Y, P)) :- does(P, go(Z, Y)) & succ(Z, X)
        next(cell(X, Y, P)) :- does(P, push(X, Z)) & succ(Z, Y)
        next(cell(X, Y, P)) :- true(cell(X, Y, P)) & h3(X)
        terminal :- true(cell(3, Y, P))
        terminal :- true(cell(X, Y, P)) & h3(Y)
        goal(P, 100) :- true(cell(3, Y, P))
        goal(P, 0) :- true(cell(3, Y, Q)) & other(P, Q)
        lands(X, Y) :- succ(X, Z) & succ(Z, Y)
    """
    n, seen = 21, set()
    for order in ((1, 2, 3), (3, 2, 1), (2, 3, 1)):
        nodes = clauses.normalize(parse_infix(game + '\n'.join(
            'h%d(X) :- true(cell(X, X, w)) & true(cell(1, X, b)) & succ(X, Y)' % k for k in order)))
        at = {x.node_id: i if i < n else n + order[i - n] for i, x in enumerate(nodes)}
        seen.add(frozenset(frozenset(at[s] for s in g) for g in methods.run('lgref_v23', nodes, seed=0).groups))
    assert len(seen) == 1


# ---- fourth review: helpers that call themselves or each other ----------------------------------

@pytest.mark.parametrize('swap', ['B, A, C, D', 'A, C, B, D', 'D, B, C, A', 'C, D, A, B'])
@pytest.mark.parametrize('base', ['distinct(A, B) & distinct(C, D)',
                                  'true(on(A)) & true(on(B)) & true(on(C)) & true(on(D))'])
def test_a_helper_that_calls_itself_with_arguments_exchanged(base, swap):
    """An empty block of arguments crashed the whole method."""
    text = """
        p(A, B, C, D) :- BASE
        p(A, B, C, D) :- p(SWAP)
        q(C, A, D, B) :- BASE
        q(C, A, D, B) :- q(OTHER)
    """.replace('BASE', base).replace('SWAP', swap)
    a, b, c, d = swap.split(', ')
    twin = _copies(parse_infix(text.replace('OTHER', ', '.join((c, a, d, b)))))[1]
    assert twin == {2: 0, 3: 1}


@pytest.mark.parametrize('seed', range(8))
@pytest.mark.parametrize('step', ['held(Y, X)', 'held(X, Z) & held(Z, Y)'])
def test_copies_of_helpers_that_call_each_other_are_found_in_any_order(step, seed):
    """Half of the orders found no copy, and the groups of a small game changed."""
    text = """
        joined(X, Y) :- edge(X, Y)
        joined(X, Y) :- edge(Y, X)
        joined(X, Y) :- STEP
        held(X, Y) :- true(cell(X, w)) & joined(X, Y)
        held(X, Y) :- true(cell(Y, w)) & joined(Y, X)
    """.replace('STEP', step)
    text += text.replace('joined', 'joinedc').replace('held', 'heldc')
    assert sorted(_copies(_own_orders(text, seed))[1]) == [5, 6, 7, 8, 9]


@pytest.mark.parametrize('seed', range(6))
def test_arguments_that_nothing_uses_have_no_order(seed):
    text = """
        h(A, B) :- true(f(A))
        h(A, B) :- k(A, B, A, A, B)
        k(A, B, C, D, E) :- true(f(A)) & true(f(B))
        k(A, B, C, D, E) :- true(f(C)) & k(C, B, A, A, C)
        hc(A, B) :- true(f(A))
        hc(A, B) :- kc(A, B, A, A, B)
        kc(A, B, C, D, E) :- true(f(A)) & true(f(B))
        kc(A, B, C, D, E) :- true(f(C)) & k(C, B, A, A, C)
    """
    assert sorted(_copies(_own_orders(text, seed))[1]) == [4, 5, 6, 7]


def _extension(rules, domain, facts):
    """What every relation holds for: the least model over `domain`."""
    ground = []
    for head, body in rules:
        flat = [head] + [t[1] if t[0] == 'true' else t for t in body]
        names = sorted({x for t in flat for x in t[1:] if x.startswith('?')})
        for values in itertools.product(domain, repeat=len(names)):
            put = dict(zip(names, values))
            told = [tuple(put.get(x, x) for x in t) for t in flat[1:]]
            if all(t in facts for t, was in zip(told, body) if was[0] == 'true') and all(
                    t[1] != t[2] for t in told if t[0] == 'distinct'):
                ground.append((tuple(put.get(x, x) for x in head), [
                    t for t, was in zip(told, body) if was[0] not in ('true', 'distinct')]))
    holds, size = set(), -1
    while len(holds) != size:
        size = len(holds)
        holds |= {head for head, body in ground if holds.issuperset(body)}
    return holds


def _regular(rng, size):
    """Random helpers that call themselves and each other, with bodies closed under some exchange of the arguments, so
    that symmetry is common; one rule in ten programs breaks it."""
    names, places = ['r:h0', 'r:h1', 'r:h2'], ['?a', '?b', '?c', '?d'][:size]

    def literal(names):
        kind = rng.random()
        if kind < .35:
            return ('distinct',) + tuple(rng.sample(places, 2))
        if kind < .5:
            return 'true', ('f:e', rng.choice(places), rng.choice(places))
        return (rng.choice(names),) + tuple(rng.sample(places, size))
    turn, rules = rng.sample(range(size), size), []
    for n, name in enumerate(names):
        if n and rng.random() < .5:             # a copy of the one before, its own calls to either
            before = names[n - 1]
            rules += [((name,) + head[1:], tuple(
                (rng.choice([name, before]),) + t[1:] if t[0] == before else t for t in body))
                for head, body in list(rules) if head[0] == before]
            continue
        for _ in range(rng.randint(1, 2)):
            body = [literal(names[:n + 1] if rng.random() < .8 else names) for _ in range(rng.randint(1, 2))]
            whole, seen = [], []
            while body not in seen:
                seen.append(body)
                whole += [t for t in body if t not in whole]
                put = dict(zip(places, (places[i] for i in turn)))
                body = [(t[0], (t[1][0],) + tuple(put[x] for x in t[1][1:])) if t[0] == 'true' else
                        (t[0],) + tuple(put[x] for x in t[1:]) for t in body]
            rules += [((name,) + tuple(places), tuple(b)) for b in ([whole] if rng.random() < .5 else seen)]
    if rng.random() < .1:
        rules.append(((names[0],) + tuple(places), (('true', ('f:e',) + tuple(rng.sample(places, 2))),)))
    return names, rules


@pytest.mark.parametrize('part', range(8))
def test_what_is_called_the_same_holds_for_the_same_things(part):
    """Interchangeable arguments, and relations found to say the same, are checked against everything that follows from
    the rules of random programs."""
    exchanged = alike = 0
    for seed in range(100 * part, 100 * part + 50):
        rng = random.Random(seed)
        size = rng.choice([2, 3, 4, 4])
        names, rules = _regular(rng, size)
        orders = v23_order.ArgumentOrders([('<=', head) + body for head, body in rules])
        exchanged += sum(map(bool, orders.free.values())) + sum(map(any, orders.blocks.values()))
        domain = '012' if size < 4 else '01'
        for _ in range(2):
            facts = {('f:e', x, y) for x in domain for y in domain if rng.random() < .4}
            holds, seen = _extension(rules, domain, facts), {}
            for name in names:
                for values in itertools.product(domain, repeat=size):
                    said = v23_order._render(orders.compare((name,) + values), {})
                    true = (name,) + values in holds
                    assert seen.setdefault(said, true) == true, (seed, said)
            for a, b in itertools.combinations(names, 2):
                if orders.same((a, size), (b, size)):
                    alike += 1
                    one, other = orders.order((a, size)), orders.order((b, size))
                    assert {tuple(t[1 + i] for i in one) for t in holds if t[0] == a} == {
                        tuple(t[1 + i] for i in other) for t in holds if t[0] == b}, seed
    assert exchanged > 10 and alike > 10                    # there was something to check


@pytest.mark.parametrize('part', range(4))
def test_helpers_that_look_alike_but_call_different_ones_stay_apart(part):
    """Helpers with the same basic rule, each calling one before it with its arguments crossed. Such helpers were
    written alike while they were ordered, and one was taken for symmetric because another is: a wrong merge."""
    near = [(('near', a, b), ()) for a, b in ('12', '21', '34', '43')]
    places, names = ('?a', '?b', '?c', '?d'), ['h0', 'h1', 'h2']
    turns = [(0, 1, 2, 3), (1, 0, 3, 2), (2, 3, 0, 1), (0, 2, 1, 3), (0, 3, 2, 1), (1, 0, 2, 3)]
    exchanged = 0
    for seed in range(100 * part, 100 * part + 12):
        rng, rules = random.Random(seed), list(near)
        base = rng.choice([(('near', '?a', '?b'), ('near', '?c', '?d')), (('near', '?a', '?b'),),
                           (('distinct', '?a', '?b'), ('distinct', '?c', '?d'))])
        for n, name in enumerate(names):
            turn = rng.choice(turns)
            rules += [((name,) + places, base),
                      ((name,) + places, ((names[max(0, n - 1)],) + tuple(places[i] for i in turn),))]
        orders = v23_order.ArgumentOrders(
            [('<=', head) + body if body else head for head, body in rules], lambda name: True)
        exchanged += sum(map(bool, orders.free.values())) + sum(map(any, orders.blocks.values()))
        holds = _extension(rules, '1234', set())
        for name in names:
            seen = {}
            for values in itertools.product('1234', repeat=4):
                said, true = v23_order._render(orders.compare((name,) + values), {}), (name,) + values in holds
                assert seen.setdefault(said, true) == true, (seed, said)
    assert exchanged > 10


@pytest.mark.parametrize('order', list(itertools.permutations('ABCD'))[::3])
def test_arguments_with_several_exchanges_that_are_no_blocks(order):
    """Two steps the same way: exchanging A with B and C with D, or A with C and B with D, or A with D and B with C."""
    text = """
        sameway(A, B, C, D) :- succ(A, B) & succ(C, D)
        sameway(A, B, C, D) :- succ(B, A) & succ(D, C)
        samewayc(ORDER) :- succ(A, B) & succ(C, D)
        samewayc(ORDER) :- succ(B, A) & succ(D, C)
        on(A, B, C, D) :- sameway(A, B, C, D) & true(cell(A, B))
        onc(A, B, C, D) :- samewayc(ORDER) & true(cell(A, B))
        next(a) :- on(1, 2, 3, 4) & true(u)
        next(b) :- onc(1, 2, 3, 4) & true(v)
    """.replace('ORDER', ', '.join(order))
    assert sorted(_copies(parse_infix(text))[1]) == [2, 3, 5]


def test_the_time_for_one_group_is_bounded():
    """Two relations with crossed calls and seven alike arguments took minutes: each search had a limit of its own."""
    names, start = 'ABCDEFG', time.process_time()
    apart = ' & '.join('distinct(%s, %s)' % pair for pair in itertools.combinations(names, 2))
    text = 'k(%s) :- m(%s) & %s\nm(%s) :- k(%s) & %s' % tuple(
        x for turned in ('BCDEFGA', 'BACDEFG') for x in (', '.join(names), ', '.join(turned), apart))
    v23_order.ArgumentOrders(parse_infix(text), lambda name: name in 'km')
    assert time.process_time() - start < 60


def test_a_variable_that_stands_twice_in_a_head_is_used():
    rules = parse_infix('p(X, g(X), Y) :- true(t)')
    assert v23_order.ArgumentOrders(rules, lambda name: name == 'p').unused == {(('p', 3), 2)}


def test_a_caller_is_ordered_after_the_relation_it_calls():
    """`h0` calls `h2`, which calls itself. Taken first, `h0` seemed to have interchangeable arguments: A next to D, B
    next to A, C next to B and D next to C says that only the two pairs can change places."""
    ring = 'distinct(A, D) & distinct(B, A) & distinct(C, B) & distinct(D, C)'
    rules = parse_infix("""
        h1(D, B, A, C) :- RING
        h0(C, B, A, D) :- h2(A, D, B, C)
        h2(C, B, A, D) :- RING
        h2(C, B, A, D) :- h2(A, D, B, C)
        h1(D, B, A, C) :- h1(C, D, B, A)
        h0(C, B, A, D) :- RING
    """.replace('RING', ring))
    orders = v23_order.ArgumentOrders(rules, lambda name: name.startswith('h'))
    rules = [(head, tuple(body)) for _if, head, *body in rules]
    holds = _extension(rules, '01', set())
    for name in ('h0', 'h1', 'h2'):
        seen = {}
        for values in itertools.product('01', repeat=4):
            said, true = v23_order._render(orders.compare((name,) + values), {}), (name,) + values in holds
            assert seen.setdefault(said, true) == true, name


def test_many_near_copies_in_one_rule_take_no_exponential_time():
    rules, start = [], time.process_time()
    for i in range(9):
        rules += ['f%d(X, Y) :- true(p%d(X)) & true(p%d(Y))' % (i, i, i),
                  'f%dv(X, Y, Z) :- true(p%d(X)) & true(p%d(Y)) & true(p%d(Z))' % (i, i, i, i)]
    rules += ['all(X, Y) :- ' + ' & '.join('f%d(X, Y)' % i for i in range(9)) + ' & true(q(X, Y))',
              'allv(X, Y, Z) :- ' + ' & '.join('f%dv(X, Y, Z)' % i for i in range(9)) + ' & true(q(Y, Y))']
    assert 'allv' not in _aliases('\n'.join(rules))
    assert time.process_time() - start < 20


# ---- cases written out ---------------------------------------------------------------------------

def _fold(text):
    nodes = clauses.normalize(parse_infix(text))
    with v23_order.scope():
        return v23_order.fold_cases(v23_order.category_names([n.raw for n in nodes]))


CASES = """
    col(1)
    col(2)
    col(3)
    up(a, b)
    up(b, c)
    up(c, d)
    legal(P, drop(1)) :- true(control(P)) & true(cell(1, blank))
    legal(P, drop(2)) :- true(control(P)) & true(cell(2, blank))
    legal(P, drop(3)) :- true(cell(3, blank)) & true(control(P))
    low(X) :- true(cell(X, a)) & true(cell(X, b))
    low(X) :- true(cell(X, c)) & true(cell(X, b))
    low(X) :- true(cell(X, c)) & true(cell(X, d))
    terminal :- low(X)
"""


def test_the_cases_of_a_table_are_read_as_one_rule():
    new, case = _fold(CASES)
    assert {frozenset(p) for p in case.items()} and len(case) == 4
    drops, lows = {i for i in range(6, 9)}, {i for i in range(9, 12)}
    assert set(case) | set(case.values()) == drops | lows
    (drop,), (low,) = ({case[i] for i in case if i in s} for s in (drops, lows))
    assert [g for g in new[drop] if g[0].startswith('r:')] == [('r:col', '?#case0')]
    cells = [g[1] for g in new[low][2:] if g[0] == 'true']
    (table,) = [g for g in new[low][2:] if g[0] == 'r:up']
    assert {c[2] for c in cells} == set(table[1:])


@pytest.mark.parametrize('change', [
    ('drop(3)) :- true(cell(3, blank))', 'drop(3)) :- true(cell(2, blank))'),          # one case says something else
    ('col(3)', 'col(3)\n    col(4)'),                                                  # a row without a case
    ('    col(3)\n', '')])                                                             # a table of two rows
def test_cases_that_are_not_all_there_stay_rules(change):
    assert change[0] in CASES
    _new, case = _fold(CASES.replace(*change))
    assert len(case) == 2                                   # only `low`


def test_two_tables_that_list_their_columns_differently():
    """Both are conditions, each with the columns where they belong."""
    new, case = _fold(CASES + """
        past(b, a)
        past(c, b)
        past(d, c)
        high(X) :- past(X, Y) & true(cell(X, Y))
    """)
    low = next(k for i, k in case.items() if i in range(9, 12))
    tables = {g[0]: g[1:] for g in new[low][2:] if g[0] in ('r:up', 'r:past')}
    assert set(tables) == {'r:up', 'r:past'} and tables['r:past'] == tables['r:up'][::-1]


def test_few_cases_in_a_long_description_stay_rules():
    many = '\n'.join('h%d(X) :- true(p%d(X)) & true(q%d)' % (i, i, i) for i in range(140))
    assert _fold(CASES + many)[1] == {}


@pytest.mark.parametrize('seed', range(5))
def test_folding_does_not_depend_on_the_order_or_names(seed):
    rng, lines = random.Random(seed), [x for x in CASES.split('\n') if x.strip()]
    order = rng.sample(range(len(lines)), len(lines))
    _new, case = _fold('\n'.join(lines[i] for i in order).replace('col', 'zz').replace('up(', 'aa('))
    sets = {}
    for i, k in case.items():
        sets.setdefault(order[k], {order[k]}).add(order[i])
    assert sorted(map(sorted, sets.values())) == [[6, 7, 8], [9, 10, 11]]


@pytest.mark.parametrize('game, rewrite', [('connect_four', 'case_split'), ('light_cycles_3p', 'case_split'),
                                           ('light_cycles_3p', 'share_condition'), ('corridor', 'share_condition')])
def test_cases_or_names_written_out_change_no_group(game, rewrite):
    from lgref.bench import experiments
    (row,) = experiments.invariance_rows([game], ['lgref_v23'], seeds=(0,), rewrite_names=[rewrite])
    assert row['f1'] == 1.0


@pytest.mark.parametrize('rewrite', ['implied_legal', 'case_split', 'share_condition'])     # the first reads nothing
def test_what_is_read_as_one_is_still_every_statement(rewrite):
    """The cases of a rule are no copies: an experiment deletes each of them for itself."""
    from lgref.bench import rewrites
    with open(catalog.game_path('breakthrough')) as handle:
        nodes = clauses.normalize(rewrites.rewrite(rewrite, parse_infix(handle.read()), seed=0)[0])
    found, ids = methods.run('lgref_v23', nodes, seed=0), {n.node_id for n in nodes}
    assert set().union(*found.groups) == ids == set(found.node_ids) and len(found.node_ids) == len(ids)
    assert not found.info.get('twins')
    shown = found.candidates[found.info['n_pool']:]
    setup = frozenset(found.info['setup'])                   # the starting position is no candidate, here or elsewhere
    assert {frozenset(c.core) | frozenset(c.shared) for c in shown} == set(map(frozenset, found.groups)) - {setup}


# ---- names for single conditions -----------------------------------------------------------------

NAMES = """
    blank(X) :- true(cell(X, e))
    mine(P, X) :- true(cell(X, P))
    turn(P) :- true(control(P))
    won(P) :- true(cell(9, P))
    some :- true(cell(X, e))
    also(P) :- turn(P)
    legal(P, put(X)) :- also(P) & blank(X)
    legal(P, take(X)) :- turn(P) & mine(P, X)
    next(control(P)) :- turn(P) & ~some
    next(cell(X, P)) :- mine(P, X) & ~blank(X)
    next(cell(X, Q)) :- also(Q) & some & some
    terminal :- won(P)
    goal(P, 100) :- won(P)
"""


def test_names_of_single_conditions_are_read_as_the_conditions():
    nodes = clauses.normalize(parse_infix(NAMES))
    with v23_order.scope():
        named = v23_order.category_names([n.raw for n in nodes])
        new, users = v23_order.read_names(named)
        # `won` is what the ending is about; `some` says more than its arguments and is denied once
        assert users == {0: {6, 9}, 1: {7, 9}, 2: {6, 7, 8, 10}, 5: {6, 10}}
        full = v23_order.category_names([n.raw for n in clauses.normalize(parse_infix(
            NAMES.replace('also(P) & blank(X)', 'true(control(P)) & true(cell(X, e))')
            .replace('turn(P) & mine(P, X)', 'true(control(P)) & true(cell(X, P))')
            .replace('turn(P) & ~some', 'true(control(P)) & ~some')
            .replace('mine(P, X) & ~blank(X)', 'true(cell(X, P)) & ~true(cell(X, e))')
            .replace('also(Q) & some & some', 'true(control(Q)) & some')))])
        assert [new[i] for i in range(6, 13)] == full[6:13]


def _read(text):
    nodes = clauses.normalize(parse_infix(text))
    with v23_order.scope():
        return v23_order.read_names(v23_order.category_names([n.raw for n in nodes]))


def test_a_denied_name_for_a_name_that_says_more_stays():
    """`~anyone(X)` through `a`: read as `~true(cell(X, Y))`, the rule asked for one Y that is not there."""
    new, users = _read("""
        b(X) :- true(cell(X, Y))
        a(X) :- b(X)
        next(p(X)) :- true(q(X)) & ~a(X)
        next(r(X)) :- true(q(X)) & ~a(X)
        next(s(X)) :- true(q(X)) & b(X)
    """)
    assert users == {1: {2, 3}}                             # `a` is read as `b`, `b` stays
    assert new[2][-1][0] == 'not' and new[2][-1][1][0] == 'r:b'


def test_names_in_a_circle_and_variables_with_odd_names():
    assert _read("""
        up(P, Q) :- pair(Q, P, P)
        pair(P, Q, R) :- up(P, Q)
        terminal :- up(P, Q) & true(on(P, Q))
        next(on(P, Q)) :- pair(P, Q, P) & true(off)
    """)[1] == {}
    new, _users = _read("""
        b(X) :- true(cell(X, Y))
        next(p(Name0_Y)) :- true(q(Name0_Y)) & b(X)
        next(r(X)) :- true(q(X)) & b(X)
    """)
    assert len({new[1][1][1][1], new[1][3][1][1], new[1][3][1][2]}) == 3


def test_rules_that_differ_only_by_a_name_are_one():
    from lgref.bench import rewrites
    with open(catalog.game_path('breakthrough')) as handle:
        forms = rewrites.rewrite('share_condition', parse_infix(handle.read()), seed=0)[0]
    twice = next(f for f in forms if f[0] == '<=' and any(g[0] == 'cond_1' for g in f[2:]))
    call = next(g for g in twice[2:] if g[0] == 'cond_1')
    full = tuple(('true', ('cell',) + call[1:]) if g is call else g for g in twice)
    nodes = clauses.normalize(list(forms) + [full])
    found = methods.run('lgref_v23', nodes, seed=0)
    first, last = nodes[forms.index(twice)].node_id, nodes[-1].node_id
    assert set().union(*found.groups) == {n.node_id for n in nodes}
    assert all((first in g) == (last in g) for g in found.groups)
    lists = [x for x in found.info['undivided'] if isinstance(x, list)]
    assert all(len(x) == len(set(x)) for x in lists)


@pytest.mark.parametrize('seed', range(4))
def test_a_symmetric_table_gives_one_form_in_any_order(seed):
    steps = ('ab', 'ba', 'bc', 'cb')
    lines = ['%s(%s, %s)' % (t, a, b) for t in ('adj', 'link') for a, b in steps] + [
        'legal(P, go(%s, %s)) :- true(at(%s)) & ~true(at(%s)) & role(P)' % (a, b, a, b) for a, b in steps]
    random.Random(seed).shuffle(lines)
    new, case = _fold('\n'.join(lines))
    (rule,) = {new[k] for k in case.values()}
    here, there = rule[1][2][1:]
    assert len(case) == 3 and {g for g in rule[2:] if g[0].startswith('r:')} == {
        ('r:adj', here, there), ('r:link', here, there), ('r:adj', there, here), ('r:link', there, here)}


@pytest.mark.parametrize('name', ['at', 'zat'])
def test_names_do_not_decide_how_a_symmetric_table_is_read(name):
    new, case = _fold('\n'.join(['adj(%s, %s)' % (a, b) for a, b in ('ab', 'ba', 'bc', 'cb')] + [
        'next(hot) :- true(%s(%s)) & true(gold(%s))' % (name, a, b) for a, b in ('ab', 'ba', 'bc', 'cb')]))
    (rule,) = {new[k] for k in case.values()}
    assert len(case) == 3 and sum(g[0] == 'r:adj' for g in rule[2:]) == 2


def test_a_table_with_many_columns_takes_no_long_time():
    rows, start = [', '.join('c%d%d' % (i, k) for k in range(8)) for i in range(6)], time.process_time()
    assert len(_fold('\n'.join(['wide(%s)' % x for x in rows] + ['next(p(%s)) :- true(on)' % x for x in rows]))[1]) == 5
    assert time.process_time() - start < 5


def test_many_lines_of_three_take_no_long_time():
    size, start = 8, time.process_time()
    text = ['cell(%d, %d)' % (i, j) for i in range(size) for j in range(size)]
    text += ['line(P) :- ' + ' & '.join('true(c(%d, %d, P))' % (i + a * k, j + b * k) for k in range(3))
             for i in range(size - 2) for j in range(size - 2) for a, b in ((1, 0), (0, 1), (1, 1))]
    assert _fold('\n'.join(text))[1] == {}
    assert time.process_time() - start < 5


def test_few_names_stay():
    many = '\n'.join('next(f%d(X)) :- true(f%d(X)) & true(g%d)' % (i, i, i) for i in range(20))
    nodes = clauses.normalize(parse_infix(NAMES + many))
    with v23_order.scope():
        assert v23_order.read_names(v23_order.category_names([n.raw for n in nodes]))[1] == {}
