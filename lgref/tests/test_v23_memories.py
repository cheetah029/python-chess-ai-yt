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


PRICE = """
sold :- does(P, sell(grain))
next(price(1)) :- sold
next(price(B)) :- true(price(B)) & ~sold & ~true(phase(feeding))
role(red)
role(blue)
next(price(2)) :- true(phase(feeding))
next(fed(P)) :- true(phase(feeding)) & true(fruit(P))
next(fed(P)) :- true(fed(P)) & ~true(phase(planting))
"""


def test_the_rules_of_a_fact_bring_the_definition_only_they_use():
    """homestead with conditions written out: `sold` stood alone with the list of the players."""
    view, ids = _view(PRICE)
    groups = [set(ids[:5]), set(ids[5:])]
    assert _numbers(v23_order.one_per_memory(view, groups), ids) == [[0, 1, 2, 5], [3, 4], [6, 7]]
    view, ids = _view(PRICE + 'goal(P, 9) :- role(P) & sold\n')                          # others use it too: it stays
    groups = [set(ids[:5]), set(ids[5:8]), {ids[8]}]
    assert _numbers(v23_order.one_per_memory(view, groups), ids) == [[0, 3, 4], [1, 2, 5], [6, 7], [8]]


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


@pytest.mark.parametrize('text', [FELL, FELL.replace('next(fell(P)) :- crash(P)', 'next(fell(P)) :- why(P)\nwhy(P) :- crash(P)'),
                                  FELL + 'out(P) :- role(P) & ~alive(P)\nlegal(P,noop) :- out(P)\n'])
def test_a_fact_noted_for_the_payoffs_is_not_left_alone(text):
    """light_cycles_3p: in one statement or in two, "has fallen" is one rule, and the endings stay where they are. So also if a
    definition stands beside it (`named_not`): that is no second rule."""
    view, ids = _view(text)
    groups = [{ids[0], ids[1]}, set(ids[2:6])] + ([{ids[6]}] if 'noop' in text else [])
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


def test_a_helper_asked_together_with_its_neighbour_is_no_stranger():
    """A capture asks whether the square is occupied and what moved: `occupied` stays beside `moved`, and does not go to the moves.
    Without that second question, or if the place it goes to has no rule of its own, it goes."""
    text = """
moved(X,Y) :- does(P,move(X,Y))
occupied(X) :- true(at(X,P))
next(tired(Y)) :- moved(X,Y) & true(on)
legal(P,move(X,Y)) :- free(P,X,Y)
free(P,X,Y) :- true(at(X,P)) & near(X,Y) & ~occupied(Y)
capture :- moved(X,Y) & occupied(Y)
next(calm(0)) :- capture
next(calm(M)) :- true(calm(N)) & after(N,M) & ~capture
"""
    groups = [{0, 1, 2}, {3, 4}, {5, 6, 7}]
    assert _two(text, groups) == sorted(sorted(g) for g in groups)
    gone = text.replace('capture :- moved(X,Y) & occupied(Y)', 'capture :- does(P,move(X,Y)) & occupied(Y)')
    assert _two(gone, groups) == [[0, 2], [1, 3, 4], [5, 6, 7]]
    assert _two(text, [{0, 1, 2}, {3}, {4}, {5, 6, 7}]) == [[0, 2], [1, 4], [3], [5, 6, 7]]


# --- review 35 (2026-12-30): valid games in which the first form of these steps went wrong ---------------

STONES = """
legal(P,take(X)) :- true(control(P)) & stone(X) & ~true(gone(X))
next(gone(X)) :- does(P,take(X))
next(gone(X)) :- true(gone(X))
next(score(P)) :- does(P,take(X))
stone(a)
"""


def test_what_every_such_move_does_stays_with_the_move():
    """A stone that is taken is gone: that is what taking does, however it is written. Only `tried` depends on more."""
    view, ids = _view(STONES)
    groups = [set(ids[:4]), {ids[4]}]
    assert _numbers(v23_order.bans_apart(view, groups), ids) == _numbers(groups, ids)
    view, ids = _view(STONES.replace('next(gone(X)) :- does(P,take(X))', 'next(gone(X)) :- does(P,take(X)) & true(heavy(X))'))
    assert _numbers(v23_order.bans_apart(view, [set(ids[:4]), {ids[4]}]), ids) == [[0, 3], [1, 2], [4]]


def test_the_turn_is_no_condition_of_a_ban():
    text = STONES.replace('next(gone(X)) :- does(P,take(X))', 'next(gone(X)) :- does(P,take(X)) & true(control(P))') + (
        'role(white)\nrole(black)\ninit(control(white))\nnext(control(white)) :- true(control(black))\n'
        'next(control(black)) :- true(control(white))\n')
    view, ids = _view(text)
    groups = [set(ids[:4]), set(ids[4:])]
    assert _numbers(v23_order.bans_apart(view, groups), ids) == _numbers(groups, ids)


@pytest.mark.parametrize('stirs', ['stirs(P,K) :- left(P,K,X)\nnext(fresh(P)) :- true(fresh(P)) & ~stirs(P,king)\n',
                                   'next(fresh(P)) :- true(fresh(P)) & ~left(P,king,X)\nnext(b) :- true(b)\n'])
def test_bookkeeping_stays_with_each_move_also_through_a_helper(stirs):
    """Castling rights ask whether the king has left its square; the rules that say so belong to each move."""
    text = ('left(P,king,X) :- does(P,king(X,Y))\nlegal(P,king(X,Y)) :- near(X,Y)\nnext(at(P,king,Y)) :- does(P,king(X,Y))\n'
            'left(P,man,X) :- does(P,man(X,Y))\nlegal(P,man(X,Y)) :- near(X,Y)\nnext(at(P,man,Y)) :- does(P,man(X,Y))\n'
            'left(P,king,X) :- does(P,castle(X,Y))\nnext(at(P,K,X)) :- true(at(P,K,X)) & ~left(P,K,X)\n') + stirs
    groups = [{0, 1, 2}, {3, 4, 5}, {6, 7, 8, 9}]
    assert _home(text, groups) == sorted(sorted(g) for g in groups)


def test_what_each_move_leaves_behind_is_no_definition():
    """`next(F) :- does(R,M) & leaves(F,R,M)`: the cases of `leaves` are the effects of the moves."""
    text = ('leaves(have,R,grab) :- role(R)\nlegal(R,grab) :- true(near(R))\nleaves(rich,R,grab) :- role(R)\n'
            'leaves(have,R,M) :- true(have) & legal(R,M)\nnext(F) :- does(R,M) & leaves(F,R,M)\n')
    groups = [{0, 1, 2}, {3, 4}]
    assert _home(text, groups) == sorted(sorted(g) for g in groups)


def test_a_condition_pulled_out_does_not_decide_where_a_helper_goes():
    text = FORMS.replace('form(P,queen) :- role(P)', 'next(old(P)) :- does(P,take(K))') + 'ready(P) :- true(near(P))\nable(P) :- true(near(P))\n'
    assert _two(text, [{0, 1, 2, 3}, {4, 5, 6}, {7, 8, 9, 10}]) == [[0, 1, 2], [3, 7, 8, 9, 10], [4, 5, 6]]


def test_a_mere_name_beside_it_does_not_make_a_helper_two_statements():
    text = FORMS.replace('form(P,queen) :- role(P)', 'next(old(P)) :- does(P,take(K))').replace(
        'form(P,K) :- true(taken(P,K))', 'form(P,K) :- holds(taken(P,K))') + 'holds(F) :- true(F)\n'
    assert _two(text, [{0, 1, 2, 3, 9}, {4, 5, 6}, {7, 8}]) == [[0, 1, 2], [3, 7, 8, 9], [4, 5, 6]]


def test_different_moves_and_facts_end_different_memories():
    """`_until`: `~does(P,king(X))` and `~does(P,rook(X))` are not the same end, nor are `~true(flood)` and `~true(wind)`."""
    for a, b in (('~does(P,king(X))', '~does(P,rook(X))'), ('~true(flood)', '~true(wind)'), ('~does(white,go)', '~does(black,go)')):
        view, _ids = _view('next(one(P)) :- role(P) & true(one(P)) & %s\nnext(two(P)) :- role(P) & true(two(P)) & %s\n' % (a, b))
        first, second = (v23_order._until(n, {}) for n in view)
        assert first and second and first != second, a
    view, _ids = _view('next(one(P)) :- role(P) & true(one(P)) & ~does(P,king(X))\nnext(two(P)) :- role(P) & true(two(P)) & ~does(P,king(Y))\n')
    assert len({v23_order._until(n, {}) for n in view}) == 1


@pytest.mark.parametrize('seed', [0, 1])
def test_two_memories_come_out_alike_through_helpers(seed):
    """Whole games, each rule for the next state also through a helper of its own (review 35, fault 3)."""
    from lgref.bench import meaning_rewrites, methods, rewrites
    text = """
role(white)
role(black)
init(control(white))
next(control(white)) :- true(control(black))
next(control(black)) :- true(control(white))
""" + ''.join('near(%d,%d)\nnear(%d,%d)\n' % (i, i + 1, i + 1, i) for i in range(1, 6)) + ''.join("""
init(at(white,KIND,1))
init(at(black,KIND,6))
legal(P,KIND(X,Y)) :- true(control(P)) & true(at(P,KIND,X)) & near(X,Y) & ~true(beforeKIND(P,Y))
next(at(P,KIND,Y)) :- does(P,KIND(X,Y))
left(P,KIND,X) :- does(P,KIND(X,Y))
acts(P,KIND) :- does(P,KIND(X,Y))
next(beforeKIND(P,X)) :- does(P,KIND(X,Y))
next(beforeKIND(P,X)) :- true(beforeKIND(P,X)) & ~acts(P,KIND)
init(freshKIND(white))
init(freshKIND(black))
next(freshKIND(P)) :- true(freshKIND(P)) & ~acts(P,KIND)
""".replace('KIND', kind) for kind in ('king', 'push')) + """
next(at(P,K,X)) :- true(at(P,K,X)) & ~left(P,K,X)
legal(P,noop) :- role(P) & ~true(control(P))
terminal :- true(at(white,king,6))
goal(white,100) :- true(at(white,king,6))
goal(white,0) :- ~true(at(white,king,6))
goal(black,100) :- ~true(at(white,king,6))
goal(black,0) :- true(at(white,king,6))
"""
    forms = parse_infix(text)
    nodes = normalize(forms)
    first = methods.run('lgref_v23', nodes, seed=seed)
    new, prov = rewrites.next_helper(forms)
    second = methods.run('lgref_v23', normalize(new), seed=seed)
    assert set().union(*first.groups) == {n.node_id for n in nodes}
    assert meaning_rewrites.score(first, second, prov, len(nodes)) == pytest.approx(1)


def test_a_helper_with_parts_of_its_own_is_a_group():
    """Royal Chess: how far the kings are apart, with what only that needs, serves the counts and the limit alike."""
    text = FORMS.replace('form(P,queen) :- role(P)', 'next(old(P)) :- does(P,take(K))').replace(
        'form(P,K) :- true(taken(P,K))', 'form(P,K) :- lost(P,K) & role(P)') + 'lost(P,K) :- true(taken(P,K)) & true(late)\n'
    assert _two(text, [{0, 1, 2, 3, 9}, {4, 5, 6}, {7, 8}]) == [[0, 1, 2], [3, 9], [4, 5, 6], [7, 8]]


# --- the last look at the groups as they are shown (2026-12-30, the mixed groups of Royal Chess) --------------------------------

SHELF = """
role(w)
role(b)
foe(w,b)
foe(b,w)
friend(P,X) :- true(at(X,P))
friend(P,X) :- role(P) & true(at(X,rock))
friend_again(P,X) :- true(at(X,P))
friend_again(P,X) :- role(P) & true(at(X,rock))
hostile(P,X) :- true(at(X,Q)) & foe(P,Q)
hostile_again(P,X) :- true(at(X,Q)) & foe(P,Q)
listed(P,step(X)) :- role(P) & hostile(P,X) & friend(P,X)
listed(P,leap(X)) :- role(P) & hostile(P,X) & friend(P,X)
next(safe(X)) :- does(P,leap(X)) & hostile_again(P,X) & friend_again(P,X)
early(step(X)) :- true(clock(1))
again(step(X)) :- true(seen(X))
legal(P,M) :- listed(P,M) & ~early(M) & ~again(M)
next(seen(X)) :- does(P,step(X))
listed(P,hop(X)) :- true(hop) & hostile(P,X) & friend(P,X)
listed(P,skip(X)) :- true(skip) & hostile(P,X) & friend(P,X)
listed(P,rush(X)) :- true(rush) & hostile(P,X) & friend(P,X)
listed(P,turn(X)) :- true(turn) & hostile(P,X) & friend(P,X)
"""


def _settled(groups, twin, handed=()):
    nodes, ids = _view(SHELF)
    out = v23_order.settled([{ids[i] for i in g} for g in groups], nodes, twin, handed)
    return out and _numbers(out, ids)


COPIES = {6: 4, 7: 5, 9: 8}


def test_a_widely_used_definition_and_its_copies_are_a_group_each():
    rest = [{0, 1}, {10}, {11}, {13, 15}, {14, 16}]
    leap, hop = {12}, {17, 18, 19, 20}
    # each name is a group; the rule that asks the copies stays as it is
    assert _settled([{2, 3}, {8, 9}, {4, 5, 6, 7}, leap, hop, *rest], COPIES) == sorted(
        [[2, 3], [4, 5], [6, 7], [8], [9], [12], [17, 18, 19, 20], *map(sorted, rest)])
    # it serves two groups only: the copy stays, as a text that writes the definition twice has as many groups
    two = [{0, 1}, {10, 17, 18, 19, 20}, {11}, {13, 15}, {14, 16}]
    assert _settled([{2, 3}, {8, 9}, {4, 5, 6, 7}, leap, *two], COPIES) is None
    # five rules in three groups are not enough: the declared rewording `duplicate` makes such copies
    nodes, ids = _view('\n'.join(x for x in SHELF.strip().split('\n') if 'rush' not in x))
    few = [{2, 3}, {8, 9}, {4, 5, 6, 7}, {12}, {17, 18, 19}, *rest]
    assert v23_order.settled([{ids[i] for i in g} for g in few], nodes, COPIES, ()) is None
    # and where anything else stands with them
    assert _settled([{2, 3}, {8, 9, 11}, {4, 5, 6, 7, 10}, leap, hop, {0, 1}, {13, 15}, {14, 16}], COPIES) is None


@pytest.mark.parametrize('written', [1, 2])
def test_a_table_leaves_a_definition_however_often_that_is_written(written):
    """Who plays whom is needed for the turn and the score too; what stands beside it is one definition, written once or twice."""
    text = """
foe(w,b)
foe(b,w)
hostile(P,X) :- true(at(X,Q)) & foe(P,Q)
next(control(Q)) :- true(control(P)) & foe(P,Q)
goal(P,0) :- foe(P,Q) & true(won(Q))
""" + 'hostile_again(P,X) :- true(at(X,Q)) & foe(P,Q)\n' * (written - 1)
    nodes, ids = _view(text)
    out = v23_order.settled([{s for i, s in enumerate(ids) if i not in (3, 4)}, {ids[3]}, {ids[4]}], nodes, {5: 2} if written == 2 else {}, {})
    assert _numbers(out, ids) == [[0, 1], [2] if written == 1 else [2, 5], [3], [4]]


def test_the_rule_that_two_bans_share_is_a_rule_of_its_own():
    rest = [{0, 1}, {2, 3, 8}, {4, 5}, {6, 7, 9, 12}, {10}, {11}, {17, 18, 19, 20}]
    assert _settled([*rest, {13, 15}, {14, 15, 16}], COPIES, {15: {13, 14}}) is None            # a single rule would be left
    more = [{0, 1, 13, 15}, {14, 15, 16}, *rest[1:]]
    assert _settled(more, COPIES, {15: {13, 14}}) == sorted([[0, 1, 13], [14, 16], [15], *map(sorted, rest[1:])])
    assert _settled([{0, 1, 13, 15}, {14, 16}, *rest[1:]], COPIES, {15: {13, 14}}) is None              # needed by one


def test_a_table_that_three_rules_count_with():
    text = """
up(1,2)
up(2,3)
next(turn(N)) :- true(turn(M)) & up(M,N)
next(seen(X,N)) :- true(seen(X,M)) & up(M,N) & does(P,step(X))
next(seen(X,N)) :- true(seen(X,N)) & ~does(P,step(X))
next(near(N)) :- true(near(M)) & up(M,N) & true(close)
next(close) :- true(close)
"""
    nodes, ids = _view(text)

    def got(*groups):
        out = v23_order.settled([{ids[i] for i in g} for g in groups], nodes, {}, {})
        return out and _numbers(out, ids)
    assert got({0, 1, 2}, {3, 4}, {5, 6}) == [[0, 1], [2], [3, 4], [5, 6]]
    assert got({0, 1, 2}, {3, 4, 5, 6}) is None             # one other group needs it
    assert got({0, 1, 2, 4}, {3}, {5, 6}) is None           # more than one rule stands with it


@pytest.mark.parametrize('turned', [True, False])
def test_a_table_two_steps_need_equally_is_a_group(turned):
    """Which ranks are neighbours: the king's step needs it as much as the diagonal one."""
    text = """
near(1,2)
near(2,3)
near(3,4)
%s
same(X,X) :- line(X)
step(X,Y,X2,Y2) :- near(X,X2) & same(Y,Y2)
step(X,Y,X2,Y2) :- same(X,X2) & near(Y,Y2)
slant(X,Y,X2,Y2) :- near(X,X2) & near(Y,Y2) & up(X,X2)
slant(X,Y,X2,Y2) :- near(X,X2) & near(Y,Y2) & down(X,X2)
up(X,Y) :- true(up(X,Y))
down(X,Y) :- true(down(X,Y))
""" % ('near(X,Y) :- near(Y,X)' if turned else 'near(4,5)')
    view, ids = _view(text)
    got = _numbers(v23_order.strangers_home(view, [{ids[i] for i in range(7)}, {ids[i] for i in (7, 8, 9, 10)}]), ids)
    assert got == ([[0, 1, 2, 3], [4, 5, 6], [7, 8, 9, 10]] if turned else [[0, 1, 2, 3, 4, 5, 6], [7, 8, 9, 10]])


def test_the_groups_an_experiment_deletes_follow():
    from lgref.bench import methods
    nodes = normalize(parse_infix(SHELF.strip()))
    got = methods.run('lgref_v23', nodes, seed=0)
    display = got.candidates[got.info['n_pool']:]
    twice = {s for g in got.groups for s in g if sum(s in h for h in got.groups) > 1}
    assert {frozenset(c.core) | frozenset(c.shared) for c in display} | {frozenset(got.info['setup'])} >= {frozenset(g) for g in got.groups}
    assert set().union(*got.groups) == {n.node_id for n in nodes} and got.info['n_candidates'] == len(got.candidates)
    assert all(not twice & set(c.core) or set(c.core) <= twice for c in display)


def test_two_rules_that_two_bans_share_leave_together():
    """review 37: decided one after the other, the order of the two rules decided which of them left."""
    text = """
role(p)
offered(P,a) :- role(P) & true(day)
extra(P,b) :- role(P) & true(night)
late(M) :- true(clock(1))
used(M) :- true(done(M))
next(done(M)) :- does(p,M)
legal(P,M) :- offered(P,M) & ~late(M) & ~used(M)
legal(P,M) :- extra(P,M) & ~late(M) & ~used(M)
next(clock(1)) :- true(clock(0))
"""
    nodes, ids = _view(text)
    groups = [{0, 1, 2}, {3, 6, 7, 8}, {4, 5, 6, 7}]
    for handed in ({6: {3, 4}, 7: {3, 4}}, {7: {3, 4}, 6: {3, 4}}):
        out = v23_order.settled([{ids[i] for i in g} for g in groups], nodes, {}, handed)
        assert _numbers(out, ids) == [[0, 1, 2], [3, 8], [4, 5], [6], [7]]
    # a single rule would be left in one of the two: both stay
    few = [{0, 1, 2, 8}, {3, 6, 7}, {4, 5, 6, 7}]
    assert v23_order.settled([{ids[i] for i in g} for g in few], nodes, {}, {6: {3, 4}, 7: {3, 4}}) is None


def _with_copies(forms):
    """(the game with a copy of each helper that two rules or more ask, asked by the last of them; {position: the original's}): the same game."""
    rules, defs, out, extra = {}, {}, list(forms), []
    for i, x in enumerate(forms):
        if x[0] == '<=' and isinstance(x[1], tuple) and x[1][0] not in ('next', 'legal', 'goal', 'sees', 'init', 'terminal'):
            rules.setdefault(x[1][0], []).append(i)
    for name in rules:
        defs[name] = [i for i, x in enumerate(forms) if (x[1][0] if x[0] == '<=' else x[0]) == name]

    def renamed(t, old, new):
        if not isinstance(t, tuple) or t[0] in ('true', 'does'):
            return t
        return (new if t[0] == old else t[0],) + tuple(renamed(x, old, new) if t[0] in ('not', 'or') else x for x in t[1:])
    for name, at in defs.items():
        asks = [i for i, x in enumerate(out) if x[0] == '<=' and i not in at and any(name == c for t in x[2:] for c, _no in v23_order._calls(t))]
        if len(asks) > 1:
            new, i = name + '_again', asks[-1]
            out[i] = out[i][:2] + tuple(renamed(t, name, new) for t in out[i][2:])
            extra += [((('<=',) + tuple(renamed(t, name, new) for t in out[k][1:])) if out[k][0] == '<=' else renamed(out[k], name, new), k) for k in at]
    return out + [x for x, _k in extra], {**{i: {i} for i in range(len(out))}, **{len(out) + j: {k} for j, (_x, k) in enumerate(extra)}}


@pytest.mark.parametrize('game', ['tictactoe', 'dropthree', 'light_cycles_3p', 'othello4', 'tricks_mini', 'race_dice'])
def test_a_helper_written_twice_changes_no_group(game):
    from ggp.infix import forms_to_infix_lines
    from lgref.bench import catalog, meaning_rewrites, methods, wellformed
    with open(catalog.game_path(game)) as handle:
        forms = parse_infix(handle.read())
    copied, stands_for = _with_copies(forms)
    assert len(copied) > len(forms)
    one, two = ('\n'.join(forms_to_infix_lines(x)) for x in (forms, copied))
    assert not meaning_rewrites.differences(one, two, meaning_rewrites.spread(list(wellformed.walk(one, games=1, seed=0)[0]), 6))
    before, after = (methods.run('lgref_v23', normalize(x), seed=0) for x in (forms, copied))
    assert meaning_rewrites.score(before, after, stands_for, len(forms)) == 1.0
