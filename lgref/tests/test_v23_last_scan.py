"""Pieces 22 and 23 of V2.3 and the two repairs of pieces 12 and 16 (2026-12-27, #660): hand-built cases, the
development games, and invariance under order and names."""
import itertools
import random

import pytest

from ggp.infix import parse_infix
from lgref.bench import catalog, methods, rewrites
from lgref.identify import clauses, v23_order
from lgref.tests.test_v23_unexamined import _groups

DEV = ('nim', 'tictactoe', 'corridor', 'montyhall', 'dropthree', 'breakthrough', 'breakthrough5', 'kriegtictactoe',
       'light_cycles_3p', 'othello4', 'tricks_mini', 'connect_four', 'drop_shogi_mini', 'peg_solitaire',
       'dobutsu_shogi', 'race_dice', 'kriegmnk_5_5_4', 'homestead')


def _forms(text):
    return v23_order.category_names([n.raw for n in clauses.normalize(parse_infix(text))])


def _read(step, text):
    with v23_order.scope():
        forms = _forms(text)
        return forms, getattr(v23_order, step)(forms)


# ---- piece 22: a helper written out ------------------------------------------------------------

REACH = """
    reach(X, Y) :- near(X, Y)
    reach(X, Y) :- near(X, Z) & jump(Z, Y)
    legal(P, look(X)) :- true(at(P, Y)) & ~reach(Y, X)
"""
TWICE = REACH + """
    legal(P, go(Y)) :- true(at(P, X)) & near(X, Y)
    legal(P, go(Y)) :- true(at(P, X)) & near(X, W) & jump(W, Y)
    sees(P, Y) :- true(at(P, X)) & near(X, Y)
    sees(P, Y) :- true(at(P, X)) & near(X, W) & jump(W, Y)
"""


def test_two_rules_with_a_helper_written_out_are_read_with_the_helper():
    forms, (new, case) = _read('fold_helpers', TWICE)
    assert len(case) == 2 and {frozenset(p) for p in case.items()} == {frozenset((3, 4)), frozenset((5, 6))}
    for first in case.values():
        assert new[first][-1] == ('r:reach', '?X', '?Y') or new[first][-1] == ('r:reach', '?x', '?y')
        assert len(new[first]) == 4


def test_one_such_rule_is_no_sign_of_writing_out():
    _forms_, (_new, case) = _read('fold_helpers', '\n'.join(TWICE.splitlines()[:-2]))
    assert case == {}


@pytest.mark.parametrize('change', [
    ('sees(P, Y) :- true(at(P, X)) & near(X, W) & jump(W, Y)', 'sees(P, Y) :- true(at(P, X)) & near(X, W) & jump(W, W)'),
    ('sees(P, Y) :- true(at(P, X)) & near(X, W) & jump(W, Y)', 'sees(W, Y) :- true(at(W, X)) & near(X, W) & jump(W, Y)'),
    ('sees(P, Y) :- true(at(P, X)) & near(X, W) & jump(W, Y)', ''),
    ('reach(X, Y) :- near(X, Z) & jump(Z, Y)', 'reach(X, Y) :- near(X, Z) & reach(Z, Y)'),
    ('reach(X, Y) :- near(X, Z) & jump(Z, Y)', 'reach(X, Y) :- near(X, Z) & jump(Z, Y)\n reach(X, X) :- place(X)')])
def test_only_exactly_the_rules_that_writing_it_out_gives(change):
    """Another condition; the hidden variable used elsewhere; a case missing; a helper that uses itself; a third
    definition that no rule has."""
    assert change[0] in TWICE
    _forms_, (_new, case) = _read('fold_helpers', TWICE.replace(*change))
    assert case == {}


def test_a_definition_for_one_value_gives_the_rule_for_that_value():
    text = """
        lands(P, X) :- true(goes(P, X)) & board(X)
        lands(P, home) :- true(leaves(P))
        blocked(P) :- ~lands(P, 1)
        next(at(P, X)) :- does(P, step) & true(goes(P, X)) & board(X)
        next(at(P, home)) :- does(P, step) & true(leaves(P))
        next(seen(X, P)) :- does(Q, wait) & true(goes(P, X)) & board(X)
        next(seen(home, P)) :- does(Q, wait) & true(leaves(P))
    """
    forms, (new, case) = _read('fold_helpers', text)
    assert sorted(map(sorted, case.items())) == [[3, 4], [5, 6]]
    assert all(new[k][-1][0] == 'r:lands' for k in case.values())


@pytest.mark.parametrize('game', DEV)
def test_no_original_is_read_with_a_helper_and_reading_undoes_unfold_cases_exactly(game):
    forms = parse_infix(open(catalog.game_path(game)).read())
    with v23_order.scope():
        named = v23_order.category_names([n.raw for n in clauses.normalize(forms)])
        assert v23_order.fold_helpers(named)[1] == {}
        text = {v23_order._normal_text(f) for f in named}
        new_forms, _prov = rewrites.rewrite('unfold_cases', forms, seed=0)
        named = v23_order.category_names([n.raw for n in clauses.normalize(new_forms)])
        new, case = v23_order.fold_helpers(named)
        extra = {v23_order._normal_text(new[k]) for k in case.values()} - text      # each is a rule of the original
    # but one: tricks_mini itself writes `inplay` out in one rule, which alone is no sign (WRITTEN_SETS)
    assert len(extra) == (game == 'tricks_mini')


# ---- piece 23: what nothing uses and only repeats --------------------------------------------

def test_a_second_copy_of_the_changes_is_beside_the_changes():
    text = """
        next(at(X)) :- does(P, go(X)) & free(X)
        next(at(X)) :- true(at(X)) & ~hit(X)
        hit(X) :- does(P, shoot(X)) & free(X)
        after(at(X), P, go(X)) :- legal(P, go(X)) & free(X)
        after(at(X), P, M) :- legal(P, M) & true(at(X)) & ~hit_after(X, P, M)
        hit_after(X, P, shoot(X)) :- legal(P, shoot(X)) & free(X)
        free(X) :- cell(X)
    """
    assert _read('unused_copies', text)[1] == {3: {0}, 4: {1}, 5: {2}}
    used = text + '        legal(P, go(X)) :- after(at(X), P, look) & free(X)\n'
    assert _read('unused_copies', used)[1] == {}


def test_the_copy_may_list_the_player_the_move_and_the_fact_in_any_order():
    text = """
        next(at(X)) :- does(P, go(X)) & free(X)
        next(at(X)) :- true(at(X)) & ~hit(X)
        hit(X) :- does(P, shoot(X)) & free(X)
        after(go(X), at(X), P) :- legal(P, go(X)) & free(X)
        after(M, at(X), P) :- legal(P, M) & true(at(X)) & ~hit_after(X, P, M)
        hit_after(X, P, shoot(X)) :- legal(P, shoot(X)) & free(X)
        free(X) :- cell(X)
    """
    assert _read('unused_copies', text)[1] == {3: {0}, 4: {1}, 5: {2}}


def test_two_copies_that_differ_only_in_a_constant_find_their_own_rule():
    text = """
        next(cell(X, white)) :- does(white, go(X)) & free(X)
        next(cell(X, black)) :- does(black, go(X)) & free(X)
        after(cell(X, black), black, go(X)) :- free(X)
        after(cell(X, white), white, go(X)) :- free(X)
        free(X) :- place(X)
    """
    assert _read('unused_copies', text)[1] == {2: {1}, 3: {0}}


def test_an_unused_name_is_beside_what_it_names_and_other_unused_rules_stay():
    text = """
        seen(turn(P, M), F) :- made(F, P, M)
        made(F, P, M) :- free(F) & does(P, M)
        next(F) :- made(F, P, M)
        reach(X, Y) :- near(X, Y) & free(Y)
        near(a, b)
        lost(a, b)
    """
    # `reach` says something of its own, `lost` is a table: only the name is put aside
    assert _read('unused_copies', text)[1] == {0: {1}}


@pytest.mark.parametrize('game', DEV)
def test_no_original_has_such_copies_and_every_copy_of_the_rewording_finds_its_rule(game):
    forms = parse_infix(open(catalog.game_path(game)).read())
    with v23_order.scope():
        assert v23_order.unused_copies(v23_order.category_names(forms)) == {}
        new, prov = rewrites.rewrite('successor_block', forms, seed=0)
        got = v23_order.unused_copies(v23_order.category_names(new))
        assert set(got) == set(range(len(forms), len(new))) and all(prov[i] == prov[k] for i, ks in got.items() for k in ks)


# ---- both: order and names do not matter -----------------------------------------------------

@pytest.mark.parametrize('step, text', [('fold_helpers', TWICE), ('unused_copies', """
    next(at(X)) :- does(P, go(X)) & free(X)
    next(at(X)) :- true(at(X)) & ~hit(X)
    next(on(X)) :- true(on(X)) & ~hit(X)
    hit(X) :- does(P, shoot(X)) & free(X)
    after(at(X), P, go(X)) :- legal(P, go(X)) & free(X)
    after(at(X), P, M) :- legal(P, M) & true(at(X)) & ~hit_after(X, P, M)
    after(on(X), P, M) :- legal(P, M) & true(on(X)) & ~hit_after(X, P, M)
    hit_after(X, P, shoot(X)) :- legal(P, shoot(X)) & free(X)
""")])
def test_the_order_of_statements_and_conditions_does_not_matter(step, text):
    with v23_order.scope():
        forms = _forms(text)
        say = lambda f: v23_order._normal_text(f)
        want = None
        for trial in range(20):
            rng = random.Random(trial)
            mixed = [f[:2] + tuple(rng.sample(f[2:], len(f) - 2)) if f[0] == '<=' else f for f in rng.sample(forms, len(forms))]
            got = getattr(v23_order, step)(mixed)
            pairs = got if isinstance(got, dict) else {i: {k} for i, k in got[1].items()}
            sets = {(say(mixed[i]), frozenset(say(mixed[k]) for k in ks)) for i, ks in pairs.items()}
            if step == 'fold_helpers':                      # which of the cases stands for all does not matter
                sets = {frozenset([say(mixed[k]), *(say(mixed[i]) for i in pairs if pairs[i] == {k})])
                        for (k,) in pairs.values()}
            want = sets if want is None else want
            assert sets == want and sets


# ---- piece 16: what holds a helper in a group -------------------------------------------------

SEASONS = """
    bonus(1) :- now(autumn)
    bonus(0) :- ~now(autumn)
    now(S) :- true(round(N)) & season(N, S)
    next(round(M)) :- true(round(N)) & succ(N, M)
    terminal :- true(round(9))
    crop(P, Y) :- true(farms(P, F)) & bonus(B) & plus(F, B, Y)
    legal(P, harvest) :- true(control(P)) & ~now(winter)
    next(has(P, M)) :- does(P, harvest) & crop(P, M)
    legal(P, hunt) :- true(control(P)) & now(winter)
    next(meat(P)) :- does(P, hunt)
"""


def test_a_helper_needed_all_over_the_game_holds_no_other_helper():
    """homestead: the bonus of the autumn harvest stood with the count of the rounds and the end of the game."""
    got = _groups('strangers_home', SEASONS, [(0, 1, 2, 3, 4), (5, 6, 7), (8, 9)])
    assert {0, 1} <= set(next(g for g in got if 5 in g))
    assert (3, 4) in got or (2, 3, 4) in got


def test_a_part_of_a_definition_holds_it():
    """tictactoe: a line is a row; the row is a part of the line, and the line does not leave without it."""
    text = """
        row(W) :- true(cell(1, W)) & true(cell(2, W))
        column(W) :- true(cell(1, W)) & true(cell(4, W))
        line(W) :- row(W)
        line(W) :- column(W)
        terminal :- line(x)
        goal(P, 100) :- line(x) & role(P)
        goal(P, 0) :- line(o) & role(P)
    """
    assert _groups('strangers_home', text, [(0, 1, 2, 3), (4, 5, 6)]) == [(0, 1, 2, 3), (4, 5, 6)]


# ---- piece 12: endings in two groups that are both mostly something else -----------------------

SPLIT = """
    lost(P) :- ~true(at(P, lion)) & role(P)
    lost(P) :- stuck(P)
    stuck(P) :- true(control(P)) & ~free(P)
    goal(P, 0) :- lost(P)
    decided :- lost(P)
    terminal :- decided
    terminal :- position(S) & true(seen(S, 2))
    position(S) :- true(at(P, S))
    next(seen(S, 1)) :- position(S) & ~recorded(S)
    recorded(S) :- true(seen(S, N))
"""


def test_an_ending_goes_to_the_group_with_what_its_own_endings_rest_on():
    """dobutsu_shogi under `inline`: "repeated" written into the endings kept two of them with the record of positions."""
    assert _groups('join_endings', SPLIT, [(0, 1, 2, 3), (4, 5, 6, 7, 8, 9)]) == [(0, 1, 2, 3, 4, 5, 6), (7, 8, 9)]


def test_endings_that_share_nothing_stay():
    text = SPLIT.replace('decided :- lost(P)', 'decided :- true(late)')
    assert _groups('join_endings', text, [(0, 1, 2, 3), (4, 5, 6, 7, 8, 9)]) == [(0, 1, 2, 3), (4, 5, 6, 7, 8, 9)]


def test_homestead_has_the_autumn_bonus_with_the_harvest_and_the_season_with_its_table():
    nodes = clauses.normalize(parse_infix(open(catalog.game_path('homestead')).read()))
    at = {n.node_id: i for i, n in enumerate(nodes)}
    groups = [{at[s] for s in g} for g in methods.run('lgref_v23', nodes, seed=0).groups]
    assert any({64, 65, 68, 69} <= g for g in groups) and {25, 26, 27, 28, 29, 30, 31, 32, 33} in groups


# ---- repairs after the review of the whole method -------------------------------------------

def _groups_of(text):
    nodes = clauses.normalize(parse_infix(text))
    at = {n.node_id: i for i, n in enumerate(nodes)}
    return {frozenset(at[s] for s in g) for g in methods.run('lgref_v23', nodes, seed=0).groups}, nodes


def test_many_pairs_that_look_alike_take_no_factorial_time():
    """Twelve pieces, each with an owner of its own: 40 s for 16 of them until names were told apart with their partners."""
    import time
    pairs = ''.join('own(x%d, y%d)\n' % (i, i) for i in range(12))
    rules = 'legal(P, go(X)) :- true(at(P, Y)) & own(Y, X)\nterminal :- true(at(P, X)) & own(X, Y)\n'
    start = time.process_time()
    groups, _nodes = _groups_of(pairs + rules)
    assert time.process_time() - start < 20
    names = list(range(12))
    random.Random(1).shuffle(names)
    mixed = ''.join('own(x%d, y%d)\n' % (names[i], names[(i * 5) % 12]) for i in range(12))
    assert _groups_of(mixed + rules)[0] == groups


def test_a_table_with_many_columns_that_look_alike_is_not_folded_and_takes_no_time():
    with v23_order.scope():
        rule = ('<=', ('terminal',)) + tuple(('true', ('f:mark', x)) for x in v23_order._cases(9))
        assert v23_order._in_own_order(rule, 9) is None
        assert v23_order._in_own_order(rule[:5], 3) is not None


@pytest.mark.parametrize('game', ['nim', 'tictactoe'])
def test_deleting_one_statement_never_deletes_a_name_that_others_need(game):
    """Found by review: with names of single conditions read, the candidate for `goal` took `empty` along."""
    forms = parse_infix(open(catalog.game_path(game)).read())
    new, _prov = rewrites.rewrite('share_condition', forms, seed=0)
    nodes = clauses.normalize(new)
    got = methods.run('lgref_v23', nodes, seed=0)
    leaves = [c.core for c in got.candidates if c.context is None]
    by = {n.node_id: n for n in nodes}
    users = {}
    for n in nodes:
        for name in v23_order._atoms_in(n.raw[2:] if n.raw[0] == '<=' else (), set()):
            users.setdefault(name, set()).add(n.node_id)
    assert {s for core in leaves for s in core} == set(by)
    for core in leaves:
        heads = {v23_order._head_name(by[s].raw) for s in core}
        for name in heads if len(heads) > 1 else ():
            whole = {i for i, n in by.items() if v23_order._head_name(n.raw) == name}
            assert not whole <= core or users.get(name, set()) <= core, name


def test_the_names_of_variables_in_a_fact_do_not_matter():
    rules = 'legal(P, go(X)) :- near(X, Y) & also(X, Y) & true(at(P, Y))\nterminal :- true(at(P, 1))\n'
    assert _groups_of('near(Y, U)\nalso(Y, U)\n' + rules)[0] == _groups_of('near(A, B)\nalso(C, D)\n' + rules)[0]


@pytest.mark.parametrize('game', DEV)
def test_a_rewording_is_what_its_text_says(game):
    """A helper without arguments was called by its bare name, which every version before V2.3 overlooked."""
    forms = parse_infix(open(catalog.game_path(game)).read())
    for name in ('extract', 'share_condition', 'next_helper', 'legal_helper'):
        new, prov = rewrites.rewrite(name, forms, seed=0)
        assert list(new) == parse_infix(rewrites.to_text(new)) and set(prov) <= set(range(len(new)))
        assert not any(isinstance(g, str) for f in new if f[0] == '<=' for g in f[2:])


def test_endings_are_joined_through_a_fact_that_only_endings_use():
    """drop_shogi_mini under `inline`: the payoffs use "lost", the end of the game uses "decided", which is "someone lost"."""
    text = """
        goal(P, 0) :- lost(P)
        goal(P, 100) :- other(P, Q) & lost(Q)
        position(S) :- true(at(P, S))
        next(seen(S, 1)) :- position(S) & ~recorded(S)
        recorded(S) :- true(seen(S, N))
        decided :- lost(P)
        terminal :- decided
        terminal :- position(S) & true(seen(S, 2))
        lost(P) :- ~true(at(P, lion)) & role(P)
        next(at(P, S)) :- true(at(P, S))
    """
    assert (0, 1, 5, 6, 7) in _groups('join_endings', text, [(0, 1), (2, 3, 4, 5, 6, 7), (8, 9)])


@pytest.mark.parametrize('game', ['tictactoe', 'corridor', 'montyhall', 'breakthrough'])
@pytest.mark.parametrize('rewrite', ['guarded_successor', 'successor_block', 'unfold_cases'])
def test_names_and_order_do_not_matter_where_the_new_steps_act(game, rewrite):
    """guarded_successor: the unused name for all changes of the state was put beside the one whose text came first."""
    forms, _prov = rewrites.rewrite(rewrite, parse_infix(open(catalog.game_path(game)).read()), seed=0)

    def groups(forms, at):
        nodes = clauses.normalize(forms)
        ids = {n.node_id: at[i] for i, n in enumerate(nodes)}
        return {frozenset(ids[s] for s in g) for g in methods.run('lgref_v23', nodes, seed=0).groups}
    want = groups(forms, list(range(len(forms))))
    mixed, at = forms, list(range(len(forms)))
    for name in ('scramble', 'reorder', 'permute'):
        mixed, prov = rewrites.rewrite(name, mixed, seed=3)
        at = [at[min(prov[i])] for i in range(len(mixed))]
    assert groups(mixed, at) == want


# ---- faults the review of these steps found ---------------------------------------------------

def test_a_variable_that_would_be_a_part_of_itself_does_not_fit():
    text = """
        role(red)
        h(X, Y) :- p(X) & q(Y)
        h(s(Y), Y) :- r(Y)
        legal(P, a) :- role(P) & p(A) & q(A)
        p(b)
        q(b)
        r(b)
    """
    _forms_, (_new, case) = _read('fold_helpers', text)
    assert case == {}
    assert len(_groups_of(text)[0]) >= 1


@pytest.mark.parametrize('flip', [False, True])
def test_a_helper_is_found_whatever_the_order_of_its_definitions_and_of_distinct(flip):
    defs = ['reach(X, Y) :- near(X, Y) & distinct(X, Y)', 'reach(X, Y) :- jump(X, Y)']
    for one in (defs, defs[::-1]):
        said = 'distinct(Y, X)' if flip else 'distinct(X, Y)'
        text = '\n'.join(one) + '''
            legal(P, look(X)) :- true(at(P, Y)) & ~reach(Y, X)
            legal(P, go(Y)) :- true(at(P, X)) & near(X, Y) & %s
            legal(P, go(Y)) :- true(at(P, X)) & jump(X, Y)
            sees(P, Y) :- true(at(P, X)) & near(X, Y) & %s
            sees(P, Y) :- true(at(P, X)) & jump(X, Y)
        ''' % (said, said)
        _forms_, (_new, case) = _read('fold_helpers', text)
        got = {frozenset(p) for p in case.items()}
        assert got == {frozenset((3, 4)), frozenset((5, 6))}


def test_a_helper_with_many_like_conditions_takes_no_factorial_time():
    import time
    body = ' & '.join('true(at(X%d))' % i for i in range(9))
    text = 'full :- %s\nfull :- true(late)\nterminal :- ~full\n' % body
    for head in ('goal(P, 1)', 'legal(P, stop)'):
        text += '%s :- role(P) & %s\n%s :- role(P) & true(late)\n' % (head, body, head)
    start = time.process_time()
    _read('fold_helpers', text)
    assert time.process_time() - start < 10


def test_an_unused_relation_that_says_something_of_its_own_is_no_copy():
    text = """
        next(at(X)) :- does(P, go(X)) & free(X)
        value(at(X), 5) :- centre(X) & edge(X) & weather(X)
        free(X) :- place(X)
    """
    assert _read('unused_copies', text)[1] == {}


# ---- matching a helper's text: parts without an order, also many of them ------------------------------------------

def _every_order(said, term, put):
    """What `_matched` must give, by trying every order of the parts."""
    if isinstance(said, str):
        ok = said == term or said.startswith('?') and put.get(said, term) == term
        return [{**put, said: term} if said.startswith('?') else put] if ok else []
    if not isinstance(term, tuple) or len(said) != len(term) or said[0] != term[0]:
        return []
    out = []
    for order in itertools.permutations(term[1:]) if said[0] in v23_order.UNORDERED else (term[1:],):
        found = [put]
        for x, y in zip(said[1:], order):
            found = [more for one in found for more in _every_order(x, y, one)]
        out += [one for one in found if one not in out]
    return out


def test_matching_finds_what_trying_every_order_finds():
    pick, some = random.Random(5), 0

    def term(depth, names):
        if not depth or pick.random() < .3:
            return pick.choice(names)
        return (pick.choice(('and', 'or', 'distinct', 'p', 'q')),) + tuple(
            term(depth - 1, names) for _ in range(pick.randint(1, 4)))
    for _ in range(3000):
        said = term(2, ('?x', '?y', '?z', 'a', 'b'))
        full = v23_order._put(said, {'?x': pick.choice(('?u', 'a')), '?y': pick.choice(('?v', '?u')), '?z': '?w'})

        def mixed(t):
            if isinstance(t, str):
                return t
            parts = [mixed(x) for x in t[1:]]
            if t[0] in v23_order.UNORDERED:
                pick.shuffle(parts)
            return (t[0], *parts)
        goal = mixed(full) if pick.random() < .8 else term(2, ('?u', '?v', 'a', 'b'))
        want, got = _every_order(said, goal, {}), list(v23_order._matched(said, goal, {}))
        assert len(got) == len(want) and all(one in want for one in got), (said, goal)
        some += len(got) > 0
    assert some > 2000


@pytest.mark.parametrize('parts', [5, 6, 7, 9])
def test_a_helper_with_many_alternatives_is_found_in_whatever_order_they_are_written(parts):
    """Until 2026-12-27 a connective with six parts or more was compared in the written order only. Both definitions
    have that many: with a short one the rule was found through the short one."""
    pick = random.Random(parts)

    def either(name):
        return 'or(%s)' % ', '.join(pick.sample(['%s%d(X, Y)' % (name, k) for k in range(parts)], parts))
    for _ in range(4):
        text = """
            reach(X, Y) :- %s
            reach(X, Y) :- %s
            legal(P, look(X)) :- true(at(P, Y)) & ~reach(Y, X)
            legal(P, go(Y)) :- true(at(P, X)) & %s
            legal(P, go(Y)) :- true(at(P, X)) & %s
            sees(P, Y) :- true(at(P, X)) & %s
            sees(P, Y) :- true(at(P, X)) & %s
        """ % tuple(either(name) for name in ('near', 'jump') * 3)
        _forms_, (_new, case) = _read('fold_helpers', text)
        assert {frozenset(p) for p in case.items()} == {frozenset((3, 4)), frozenset((5, 6))}


def test_too_many_like_parts_do_not_match_in_any_order_and_take_no_factorial_time():
    said = ('distinct', *('?x%d' % k for k in range(12)))
    assert list(v23_order._matched(said, said, {})) == []
    assert list(v23_order._matched(said, ('distinct', *reversed(said[1:])), {})) == []
