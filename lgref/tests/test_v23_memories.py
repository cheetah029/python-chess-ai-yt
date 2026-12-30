"""One group for each thing the game remembers (2026-12-30, the user on Royal Chess's boulder): `one_per_memory` and
`records_home`, on small texts whose right answer is known, each also with a case in which nothing may change."""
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


def _ring(*lengths):
    out, first = [], 0
    for n in lengths:
        out += [('r:link', 'o:c%d' % (first + i), 'o:c%d' % (first + (i + 1) % n)) for i in range(n)]
        first += n
    return out


def test_rings_of_names_do_not_multiply_the_work(monkeypatch):
    """Twenty facts in rings of four and two took 52 seconds: every start and both directions of each ring were followed to the end."""
    forms, count, real = _ring(4, 4, 4, 4, 2, 2), [0], v23_order._refine
    monkeypatch.setattr(v23_order, '_refine', lambda c, n: count.__setitem__(0, count[0] + 1) or real(c, n))
    with v23_order.scope():
        got = v23_order.standard_form(forms)[0]
        assert count[0] < 200
        assert v23_order.standard_form(forms[::-1])[0] == got
        # other names, and the rings in another order
        assert v23_order.standard_form([tuple(x.replace('o:c', 'o:d1') for x in f) for f in _ring(2, 4, 4, 2, 4, 4)])[0] == got


def test_rings_that_differ_get_different_forms():
    with v23_order.scope():
        forms = [repr(v23_order.standard_form(_ring(*of))[0]) for of in ((6,), (3, 3), (2, 4), (2, 2, 2))]
    assert len(set(forms)) == 4


BAN = """
legal(P, push(X)) :- role(P) & true(at(X)) & ~true(stuck(X))
legal(P, pull(X)) :- role(P) & true(at(X)) & ~true(stuck(X))
legal(P, turn(X)) :- role(P) & true(at(X)) & ~true(stuck(X))
next(at(X)) :- does(P, push(X))
next(at(X)) :- does(P, pull(X))
next(at(X)) :- does(P, turn(X))
next(stuck(X)) :- does(P, push(X))
next(stuck(X)) :- does(P, pull(X))
next(stuck(X)) :- does(P, turn(X))
role(white)
"""


def test_a_ban_left_by_several_moves_is_a_rule():
    view, ids = _view(BAN)
    got = v23_order.one_state(view, view, [{ids[i] for i in g} for g in ((0, 3, 6), (1, 4, 7), (2, 5, 8), (9,))])
    assert _numbers(got, ids) == [[0, 3], [1, 4], [2, 5], [6, 7, 8], [9]]


@pytest.mark.parametrize('was, now', [
    ('legal(P, turn(X)) :- role(P) & true(at(X)) & ~true(stuck(X))', 'legal(P, turn(X)) :- role(P) & true(stuck(X))'),    # it allows
    ('next(stuck(X)) :- does(P, turn(X))', 'next(stuck(X)) :- does(P, turn(X)) & true(at(X))'),                 # it asks something
    ('next(stuck(X)) :- does(P, turn(X))', 'next(stuck(X)) :- true(stuck(X)) & does(P, turn(Y))'),              # it stays
])
def test_what_is_no_plain_ban_stays_with_the_moves(was, now):
    view, ids = _view(BAN.replace(was, now))
    groups = [{ids[i] for i in g} for g in ((0, 3, 6), (1, 4, 7), (2, 5, 8), (9,))]
    assert _numbers(v23_order.one_state(view, view, groups), ids) == _numbers(groups, ids)


GONE = """
role(x)
role(o)
opponent(x, o)
opponent(o, x)
init(control(x))
next(control(Q)) :- true(control(P)) & opponent(P, Q)
legal(P, noop) :- role(P) & ~true(control(P))
legal(P, take(N)) :- true(control(P)) & true(stone(N))
gone(stone(N)) :- does(P, take(N))
gone(control(P)) :- true(control(P))
next(F) :- true(F) & ~gone(F)
"""


def test_what_is_always_gone_is_not_kept_by_the_rule_for_everything():
    forms = parse_infix(GONE)
    assert v23_order.never_kept(forms) == {'control': {9}}
    view, ids = _view(GONE)
    assert {k: (sorted(ids.index(s) for s in a), [ids.index(s) for s in b]) for k, (a, b, _c) in
            v23_order.turn_rules(view).items()} == {'control': ([5, 9], [6])}


@pytest.mark.parametrize('was, now', [
    ('gone(control(P)) :- true(control(P))', 'gone(control(x)) :- true(control(x))'),                       # only one player's
    ('gone(control(P)) :- true(control(P))', 'gone(control(P)) :- true(control(P)) & true(stone(1))'),      # only sometimes
    ('next(F) :- true(F) & ~gone(F)', 'next(F) :- true(F)'),                                                # never
    ('next(F) :- true(F) & ~gone(F)', 'next(F) :- wanted(F) & ~gone(F)'),                                   # it may set it anew
])
def test_a_turn_that_may_be_kept_is_no_turn(was, now):
    view, _ids = _view(GONE.replace(was, now))
    assert v23_order.turn_rules(view) == {}


def test_without_a_rule_for_everything_nothing_is_asked():
    assert v23_order.never_kept(parse_infix(GONE.replace('next(F) :- true(F) & ~gone(F)', ''))) is None


TRIED = """
legal(P, mark(X)) :- true(control(P)) & true(cell(X, W)) & ~true(tried(P, X))
next(cell(X, P)) :- does(P, mark(X)) & true(cell(X, b))
next(tried(P, X)) :- does(P, mark(X)) & ~true(cell(X, b))
next(tried(P, X)) :- true(tried(P, X))
next(cell(X, W)) :- true(cell(X, W)) & distinct(W, b)
role(white)
"""
MOVE = [(0, 1, 2, 3), (4, 5)]


def _apart(text, groups):
    view, ids = _view(text)
    return _numbers(v23_order.bans_apart(view, [{ids[i] for i in g} for g in groups]), ids)


def test_what_was_tried_is_a_rule_of_its_own():
    assert _apart(TRIED, MOVE) == [[0, 1], [2, 3], [4, 5]]


def test_also_if_a_helper_asks_for_it():
    named = TRIED.replace('~true(tried(P, X))', '~known(P, X)') + 'known(P, X) :- true(tried(P, X))\n'
    assert _apart(named, [(0, 1, 2, 3, 6), (4, 5)]) == [[0, 1, 6], [2, 3], [4, 5]]
    free = TRIED.replace('~true(tried(P, X))', 'untried(P, X)') + 'untried(P, X) :- role(P) & ~true(tried(P, X))\n'
    assert _apart(free, [(0, 1, 2, 3, 6), (4, 5)]) == [[0, 1, 6], [2, 3], [4, 5]]


@pytest.mark.parametrize('was, now', [
    ('tried(P, X)', 'done(P)'),                                                                    # only that a move was made
    ('role(white)', 'goal(P, 50) :- role(P) & true(tried(P, a))'),                                 # it also counts for something
    ('next(cell(X, P)) :- does(P, mark(X)) & true(cell(X, b))', 'nothing :- true(cell(a, b))'),      # a rule would be left alone
])
def test_what_is_no_ban_on_a_place_stays(was, now):
    assert _apart(TRIED.replace(was, now), MOVE) == sorted(sorted(g) for g in MOVE)


@pytest.mark.parametrize('rewrite', ['next_helper', 'legal_helper', 'share_condition', 'extract', None])
def test_no_retry_in_every_wording(rewrite):
    from lgref.bench import catalog, methods, rewrites
    forms = parse_infix(open(catalog.game_path('kriegtictactoe')).read())
    if rewrite:
        forms = getattr(rewrites, rewrite)(forms)[0]
    nodes = normalize(forms)
    text = {n.node_id: repr(n.raw) for n in nodes}
    groups = [[text[s] for s in g] for g in methods.run('lgref_v23', nodes, seed=0).groups]
    there = [g for g in groups if any(t.startswith("('<=', ('next', ('tried'") for t in g)]
    assert len(there) == 1 and not any("('legal'" in t or "('next', ('cell'" in t for t in there[0])


def test_endings_meet_where_their_definition_ends_up():
    text = """
terminal :- decided
decided :- lost(P)
next(new(X)) :- true(at(X))
next(old(X)) :- true(new(X))
lost(P) :- true(gone(P))
goal(P, 0) :- lost(P)
role(white)
"""
    view, ids = _view(text)
    groups = [{ids[i] for i in (0, 1, 2, 3)}, {ids[i] for i in (4, 5, 6)}]
    assert _numbers(v23_order.endings_again(view, groups), ids) == [[0, 1, 4, 5, 6], [2, 3]]
    alone = [{ids[i] for i in (0, 1, 2)}, {ids[i] for i in (4, 5, 6)}, {ids[3]}]             # one rule would be left
    assert _numbers(v23_order.endings_again(view, alone), ids) == _numbers(alone, ids)
    apart = [{ids[i] for i in (0, 1, 2, 3)}, {ids[5], ids[6]}, {ids[4]}]                     # the definition is with neither
    assert _numbers(v23_order.endings_again(view, apart), ids) == _numbers(apart, ids)


def _home(text, groups):
    view, ids = _view(text)
    return _numbers(v23_order.definition_home(view, [{ids[i] for i in g} for g in groups]), ids)


TRICK = """
legal(P,play(C)) :- true(hand(P,C))
next(hand(P,C)) :- true(hand(P,C)) & ~does(P,play(C))
inplay(P,C) :- does(P,play(C))
inplay(P,C) :- true(played(P,C))
beaten(P) :- inplay(P,C) & inplay(Q,D) & higher(D,C)
winner(P) :- inplay(P,C) & ~beaten(P)
next(led(P)) :- winner(P)
"""


def test_halves_come_together_where_all_uses_are():
    """tricks_mini: the card being played and the cards on the table are both in play; only who wins the trick asks."""
    assert _home(TRICK, [{0, 1, 2}, {3, 4, 5}, {6}]) == [[0, 1], [2, 3, 4, 5], [6]]


def test_halves_stay_if_another_group_asks_too():
    groups = [{0, 1, 2}, {3, 4, 5}, {6}]
    text = TRICK.replace('next(led(P)) :- winner(P)', 'next(led(P)) :- winner(P) & inplay(P,C)')
    assert _home(text, groups) == sorted(sorted(g) for g in groups)


@pytest.mark.parametrize('was, now', [
    ('beaten(P) :- inplay(P,C) & inplay(Q,D) & higher(D,C)\nwinner(P) :- inplay(P,C) & ~beaten(P)',        # the bookkeeping of a move
     'next(on(P)) :- true(on(P)) & ~inplay(P,a)\nwinner(P) :- true(on(P))'),
    ('legal(P,play(C)) :- true(hand(P,C))', 'inplay(P,a) :- free(P)'),                                  # a single rule would be left
])
def test_other_definitions_stay_split(was, now):
    groups = [{0, 1, 2}, {3, 4, 5}, {6}]
    assert was in TRICK and _home(TRICK.replace(was, now), groups) == sorted(sorted(g) for g in groups)


def test_a_rule_shown_in_two_groups_keeps_the_definition_where_it_is():
    groups = [{0, 1, 2}, {2, 3, 4, 5}, {6}]
    assert _home(TRICK, groups) == sorted(sorted(g) for g in groups)


@pytest.mark.parametrize('keep, want', [('', [[0, 1], [2, 3, 4, 5, 7], [6]]), ('next(z(C)) :- does(P,play(C)) & chosen(P,C)\n', None)])
def test_a_helper_goes_along_if_nothing_else_uses_it(keep, want):
    text = TRICK.replace('inplay(P,C) :- does(P,play(C))', 'inplay(P,C) :- chosen(P,C)') + 'chosen(P,C) :- does(P,play(C))\n' + keep
    groups = [{0, 1, 2, 7} | ({8} if keep else set()), {3, 4, 5}, {6}]
    assert _home(text, groups) == (want or [[0, 1, 7, 8], [2, 3, 4, 5], [6]])


VIA = """
next(tried(P)) :- why(P)
why(P) :- does(P,mark(X)) & ~true(free(X))
next(tried(P)) :- true(tried(P))
legal(P,mark(X)) :- square(X) & ~true(tried(P))
"""


@pytest.mark.parametrize('text, want', [
    (VIA, [[0, 1, 2], [3]]),                                                    # an effect in two statements moves as one
    (VIA + 'sees(P,no) :- why(P)\n', [[0, 2], [1, 3], [4]]),                     # another rule uses the helper
    (VIA.replace('why(P)\nwhy', 'why(P) & true(on)\nwhy'), [[0, 2], [1, 3]]),   # the rule says more than the helper
])
def test_an_effect_takes_its_helper_along(text, want):
    view, ids = _view(text)
    more = [{ids[4]}] if len(ids) > 4 else []
    before, after = [set(ids[:4])] + more, [{ids[0], ids[2]}, {ids[1], ids[3]}] + more
    assert _numbers(v23_order.with_carriers(view, before, after), ids) == want


def test_a_helper_that_stood_elsewhere_before_stays_there():
    view, ids = _view(VIA)
    groups = [{ids[0], ids[2]}, {ids[1], ids[3]}]
    assert _numbers(v23_order.with_carriers(view, groups, groups), ids) == [[0, 2], [1, 3]]


FELL = """
crowded :- alive(P) & alive(Q) & distinct(P,Q)
terminal :- ~crowded
next(fell(P)) :- crash(P)
goal(P,100) :- alive(P) & ~crowded
goal(P,50) :- true(fell(P))
"""


@pytest.mark.parametrize('text', [FELL, FELL.replace('next(fell(P)) :- crash(P)', 'next(fell(P)) :- why(P)\nwhy(P) :- crash(P)')])
def test_a_fact_noted_for_the_payoffs_is_not_left_alone(text):
    """light_cycles_3p: in one statement or in two, "has fallen" is one rule, and the endings stay where they are."""
    view, ids = _view(text)
    groups = [{ids[0], ids[1]}, set(ids[2:])]
    assert _numbers(v23_order.endings_again(view, groups), ids) == _numbers(groups, ids)


FORMS = """
next(taken(P,K)) :- does(P,take(K))
next(taken(P,K)) :- true(taken(P,K))
form(P,queen) :- role(P)
form(P,K) :- true(taken(P,K))
legal(P,promote(K)) :- form(P,K) & true(far(P))
next(piece(P,K)) :- does(P,promote(K))
next(rest(P)) :- does(P,promote(K))
legal(P,swap(K)) :- form(P,K) & true(near(P))
next(piece(P,K)) :- does(P,swap(K))
"""


def _two(text, groups):
    view, ids = _view(text)
    return _numbers(v23_order.shared_by_two(view, [{ids[i] for i in g} for g in groups]), ids)


def test_a_helper_two_rules_share_is_a_group():
    assert _two(FORMS, [{0, 1, 2, 3}, {4, 5, 6}, {7, 8}]) == [[0, 1], [2, 3], [4, 5, 6], [7, 8]]


def test_a_single_statement_goes_to_the_smaller_of_the_two():
    text = FORMS.replace('form(P,queen) :- role(P)', 'next(old(P)) :- does(P,take(K))')
    assert _two(text, [{0, 1, 2, 3}, {4, 5, 6}, {7, 8}]) == [[0, 1, 2], [3, 7, 8], [4, 5, 6]]
    assert _two(text, [{0, 1, 2, 3}, {4, 5}, {6}, {7, 8}]) == [[0, 1, 2, 3], [4, 5], [6], [7, 8]]     # equally large


@pytest.mark.parametrize('was, now, groups', [
    ('next(rest(P)) :- does(P,promote(K))', 'legal(P,choose(K)) :- form(P,K)', [{0, 1, 2, 3}, {4, 5, 6}, {7, 8}]),     # two uses against one
    ('next(taken(P,K)) :- does(P,take(K))', 'next(taken(P,K)) :- form(P,K)', [{0, 1, 2, 3}, {4, 5, 6}, {7, 8}]),       # its own group asks
    ('', '', [{0, 2, 3}, {1}, {4, 5, 6}, {7, 8}]),                                                                      # one rule would be left
    ('', '', [{0, 1, 2, 3}, {4, 5, 6, 7, 8}]),                                                                          # one group asks
])
def test_other_helpers_stay_where_they_are(was, now, groups):
    assert _two(FORMS.replace(was, now) if was else FORMS, groups) == sorted(sorted(g) for g in groups)


def test_a_shared_helper_and_its_own_parts():
    """What only it uses goes along; a helper there that others need too keeps it."""
    text = FORMS.replace('form(P,K) :- true(taken(P,K))', 'form(P,K) :- lost(P,K)') + 'lost(P,K) :- true(taken(P,K))\n'
    assert _two(text, [{0, 1, 2, 3, 9}, {4, 5, 6}, {7, 8}]) == [[0, 1], [2, 3, 9], [4, 5, 6], [7, 8]]
    text += 'next(sad(P)) :- lost(P,K)\n'
    groups = [{0, 1, 2, 3, 9, 10}, {4, 5, 6}, {7, 8}]
    assert _two(text, groups) == sorted(sorted(g) for g in groups)


def test_the_rest_may_be_one_whole_rule():
    """Royal Chess: `turn_made` stood with how far the kings are apart, which is one rule in five statements."""
    text = """
far(D) :- pair(D) & ~closer(D)
closer(D) :- pair(E) & less(E,D)
turn(P,M) :- role(P) & true(control(P))
legal(P,go(D)) :- far(D)
taking(P,M) :- turn(P,M) & takes(M)
next(n(P)) :- does(P,M) & taking(P,M)
next(count(M)) :- turn(P,M)
next(count(M)) :- true(count(M)) & true(on)
next(on) :- true(on)
"""
    assert _two(text, [{0, 1, 2}, {3}, {4, 5}, {6, 7, 8}]) == [[0, 1], [2, 4, 5], [3], [6, 7, 8]]
