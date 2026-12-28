"""One test for each fault that the independent review of 2026-12-28 found in the steps for valid GDL (#663)."""
import itertools
import os
import sys

import pytest

from ggp.infix import parse_infix
from lgref.bench import gdl_valid, methods
from lgref.identify import clauses, v23_order

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, 'tools', 'plan', 'v23audit'))
import order_free_check as ofc  # noqa: E402

GAME = """
    role(red)
    role(blue)
    init(at(red, 1))
    init(at(blue, 1))
    init(control(red))
    init(open(1))
    near(1, 2)
    near(2, 3)
    other(red, blue)
    other(blue, red)
    next(at(P, X)) :- does(P, step(X))
    next(at(P, X)) :- true(at(P, X)) & ~stepped(P)
    stepped(P) :- does(P, step(X))
    next(open(X)) :- true(open(X)) & ~shuts(X)
    shuts(X) :- does(P, shut(X))
    next(last(P, M)) :- does(P, M)
    next(control(Q)) :- true(control(P)) & other(P, Q)
    terminal :- true(at(P, 3))
    goal(P, 100) :- true(at(P, 3))
    goal(P, 0) :- role(P) & ~true(at(P, 3))
"""
STEP = 'pos(P, step(X)) :- true(at(P, Y)) & near(Y, X)\npos(P, rest) :- role(P) & true(control(P))\n'
REP = 'rep(P, M) :- true(last(P, M))\n'
SHUT = 'pos2(P, shut(X)) :- role(P) & true(open(X))\n'
TWO = STEP + REP + SHUT + 'legal(P, M) :- pos(P, M) & ~rep(P, M)\nlegal(P, M) :- pos2(P, M) & ~rep(P, M)\n'
CASES = {
    'compound table': 'legal(P, step(X)) :- true(at(P, Y)) & near(Y, X)\nthing(sq(1, 2))\nthing(sq(2, 3))\n'
                      'link(X, Y) :- thing(sq(X, Y))\nbad(1) :- link(1, 1)\n',
    'two lists': TWO,
    'two relations in one rule': STEP + REP + 'allow(P, step(X)) :- role(P) & near(1, X)\nallow(P, rest) :- role(P)\n'
                                 'legal(P, M) :- pos(P, M) & allow(P, M) & ~rep(P, M)\n',
    'role in the rule': STEP + REP + 'legal(P, M) :- role(P) & pos(P, M) & true(control(P)) & ~rep(P, M)\n',
    'not at the end': STEP + 'legal(P, M) :- pos(P, M) & ~terminal\n',
    'two that forbid': STEP + REP + 'done :- true(at(P, 3))\nlegal(P, M) :- pos(P, M) & true(control(P)) & ~rep(P, M) & ~done\n',
    'stalemate': STEP + REP + 'can(P) :- pos(P, step(X))\nstuck(P) :- role(P) & ~can(P)\nlegal(P, M) :- pos(P, M) & ~rep(P, M)\n'}


def _head(form):
    head = form[1] if form[0] == '<=' else form
    return head if isinstance(head, str) else head[0]


def _groups(text):
    forms = parse_infix(text)
    assert gdl_valid.faults(forms) == []
    nodes = clauses.normalize(forms)
    at = {n.node_id: i for i, n in enumerate(nodes)}
    return forms, [sorted(at[s] for s in g) for g in methods.run('lgref_v23', nodes, seed=0).groups]


@pytest.mark.parametrize('case', sorted(CASES))
def test_each_case_is_grouped_the_same_however_written(case):
    forms, groups = _groups(GAME + CASES[case])
    assert set(itertools.chain(*groups)) == set(range(len(forms)))
    assert [r['kind'] for r in ofc.check(case, forms, trials=4, method='lgref_v23') if r['changed']] == []


def _home_of_the_last_legal_rule(case):
    forms, groups = _groups(GAME + CASES[case])
    rule = max(i for i, f in enumerate(forms) if f[0] == '<=' and _head(f) == 'legal')
    return [{_head(forms[i]) for i in g} for g in groups if rule in g]


def test_the_rule_that_forbids_goes_to_what_it_forbids_and_leaves_none_alone():
    for case in ('role in the rule', 'two that forbid', 'two lists'):
        (home,) = _home_of_the_last_legal_rule(case)
        assert 'rep' in home and not home & {'role', 'init', 'terminal'}, case


def _read(text):
    with v23_order.scope():
        forms = v23_order.category_names([n.raw for n in clauses.normalize(parse_infix(text))])
        return forms, v23_order.permissions(forms)


def test_every_list_of_moves_is_read_and_none_undoes_another():
    forms, (read, handed) = _read(TWO)
    assert [read[i][1][0] for i in (0, 1, 3)] == ['legal'] * 3 and handed == {4: {2}, 5: {2}}


def test_two_lists_in_one_rule_are_left_as_written():
    forms, (read, handed) = _read(CASES['two relations in one rule'])
    assert read == forms and handed == {}


def test_a_question_about_the_list_is_kept_as_a_question_about_legal_moves():
    text = STEP + REP + ('legal(P, M) :- pos(P, M) & ~rep(P, M)\ncan(P) :- pos(P, step(X))\nstuck(P) :- role(P) & ~pos(P, rest)\n'
                         'lands(M, X) :- pos(P, M) & aims(M, X)\ntouches(X, step(X)) :- pos(P, step(X))\naims(step(1), 1)')
    _forms, (read, _handed) = _read(text)
    assert read[4][2:] == (('legal', '?p', ('f:step', '?x')),)
    assert read[5][3] == ('not', ('legal', '?p', 'o:rest'))
    assert [g[0] for g in read[6][2:]] == ['r:aims'] and read[7][2:] == ()


def test_three_ways_of_writing_one_game_agree():
    direct = REP + ('legal(P, step(X)) :- true(at(P, Y)) & near(Y, X) & ~rep(P, step(X))\nlegal(P, rest) :- role(P) & true(control(P)) & '
                    '~rep(P, rest)\nlegal(P, shut(X)) :- role(P) & true(open(X)) & ~rep(P, shut(X))\n')
    one = STEP + SHUT.replace('pos2', 'pos') + REP + 'legal(P, M) :- pos(P, M) & ~rep(P, M)\n'
    n, homes = len(parse_infix(GAME)), []
    for text in (direct, one, TWO):
        _forms, groups = _groups(GAME + text)
        homes.append({frozenset(i for i in g if i < n) for g in groups} - {frozenset()})
        assert not any(len(g) == 1 for g in groups)          # `next(last(P, M))` is with what reads it
    assert homes[0] == homes[1] == homes[2]


def _step(name, text, groups, *more):
    nodes = clauses.normalize(parse_infix(text))
    at = {n.node_id: i for i, n in enumerate(nodes)}
    out = getattr(v23_order, name)(nodes, [frozenset(nodes[i].node_id for i in g) for g in groups], *more)
    return sorted(sorted(at[s] for s in g) for g in out)


def test_a_message_beside_tables_is_not_lost():
    text = 'sees(red, hello)\nfile(a)\nfile(b)\nrank(1)\nrank(2)'
    assert _step('strangers_home', text, [{0, 1, 2, 3, 4}]) == [[0, 1, 2, 3, 4]]
    assert _step('strangers_home', text, [{0}, {1, 2, 3, 4}]) == [[0], [1, 2], [3, 4]]


@pytest.mark.parametrize('order', [(0, 1), (1, 0)])
def test_an_original_with_two_used_near_copies_is_not_given_to_either(order):
    copies = ['occ1(X, Z) :- true(at(P, X)) & num(Z) & distinct(X, Z)', 'occ2(X, Z) :- true(at(P, X)) & num(Z) & distinct(Z, X)']
    text = '\n'.join(['occ(X) :- true(at(P, X))'] + [copies[k] for k in order] + [
        'legal(P, a(X)) :- role(P) & num(X) & ~occ1(X, 1)', 'legal(P, b(X)) :- role(P) & num(X) & ~occ2(X, 1)'])
    one, two = 1 + order.index(0), 1 + order.index(1)
    assert _step('serve', text, [{0}, {one, 3}, {two, 4}]) == sorted([[0], [one, 3], [two, 4]])


def test_a_lone_record_joins_its_only_readers():
    text = 'next(last(M)) :- does(P, M)\nrep(M) :- true(last(M))\nlegal(P, a) :- role(P) & ~rep(a)\nnext(on) :- true(on)\nterminal :- true(last(b))'
    assert _step('lone_records', text, [{0}, {1, 2}, {3, 4}]) == [[0], [1, 2], [3, 4]]                # two groups read it
    assert _step('lone_records', text, [{0}, {1, 2, 4}, {3}]) == [[0, 1, 2, 4], [3]]                   # `on` reads itself only


def test_the_order_of_arguments_counts_only_within_one_name():
    agree = v23_order._agreement
    assert agree(('a', ('f', '?x'), '1'), ('b', '1', ('f', '?x'))) == agree(('a', ('f', '?x'), '1'), ('b', ('f', '?x'), '1')) == (3, 4)
    assert agree(('a', '1', '?y'), ('a', '?y', '1')) == (1, 3)
    for order in itertools.permutations(('1', '?y', ('g', '2'))):
        assert agree(('a', '?x', ('g', '2'), '3'), ('b',) + order) == (3, 5)


# ---- the review of these repairs, the same day --------------------------------------------------

@pytest.mark.parametrize('swapped', ['pos', 'rep', 'near', 'other'])
def test_the_order_of_a_helper_s_arguments_does_not_matter(swapped):
    """`pos(M, P)` was not known as the list of the moves."""
    forms = parse_infix(GAME + STEP + REP + 'can(P) :- pos(P, rest)\nstuck(P) :- role(P) & ~can(P)\nlegal(P, M) :- pos(P, M) & ~rep(P, M)')

    def swap(term):
        if isinstance(term, str):
            return term
        parts = tuple(swap(x) for x in term[1:])
        return (term[0],) + (parts[::-1] if term[0] == swapped else parts)
    found = []
    for version in (forms, [swap(f) for f in forms]):
        assert gdl_valid.faults(version) == []
        nodes = clauses.normalize(version)
        at = {n.node_id: i for i, n in enumerate(nodes)}
        found.append({frozenset(at[s] for s in g) for g in methods.run('lgref_v23', nodes, seed=0).groups})
    assert found[0] == found[1]


THREE = """
    role(red)
    role(blue)
    init(pile(3))
    init(coins(red, 2))
    init(coins(blue, 2))
    init(side(up))
    less(3, 2)
    less(2, 1)
    less(1, 0)
    turned(up, down)
    turned(down, up)
    can(P, take(N)) :- role(P) & true(pile(N)) & less(N, L)
    next(pile(L)) :- does(P, take(N)) & less(N, L)
    next(pile(N)) :- true(pile(N)) & ~taken
    taken :- does(P, take(N))
    can(P, pay(N)) :- true(coins(P, N)) & less(N, L)
    next(coins(P, L)) :- does(P, pay(N)) & less(N, L)
    next(coins(P, N)) :- true(coins(P, N)) & ~paid(P)
    paid(P) :- does(P, pay(N))
    can(P, flip(S)) :- role(P) & true(side(S))
    next(side(T)) :- does(P, flip(S)) & turned(S, T)
    next(side(S)) :- true(side(S)) & ~flipped
    flipped :- does(P, flip(S))
    next(last(M)) :- does(P, M)
    rep(M) :- true(last(M))
    terminal :- true(pile(0))
    goal(P, 100) :- role(P) & true(pile(0))
    goal(P, 0) :- role(P) & ~true(pile(0))
"""


def test_the_record_of_the_last_move_is_with_the_ban_on_repeating_it():
    """The record and its only reader were both alone when the record was placed, and it stayed so."""
    forms, groups = _groups(THREE + 'legal(P, M) :- can(P, M) & ~rep(M)')
    record = next(i for i, f in enumerate(forms) if f[0] == '<=' and f[1] == ('next', ('last', '?m')))
    (home,) = [{_head(forms[i]) for i in g} for g in groups if record in g]
    assert {'rep', 'legal'} <= home and not any(len(g) == 1 for g in groups)
    assert [r['kind'] for r in ofc.check('three', forms, trials=4, method='lgref_v23') if r['changed']] == []


def test_lone_records_that_hang_together_are_one_group():
    text = 'next(a) :- does(P, x)\nnext(b) :- true(a)\nkept :- true(b)\nnext(F) :- true(F) & ~gone(F)\ngone(F) :- true(F) & kept'
    assert _step('lone_records', text, [{0}, {1}, {2}, {3, 4}]) == [[0, 1, 2], [3, 4]]


def test_long_terms_are_paired_as_short_ones_are(monkeypatch):
    a = ('a', '?x', '1', ('f', '?y'), '2', ('f', '1'))
    b = ('b', ('f', '1'), '2', '?z', ('f', '3'), '7')
    small = v23_order._agreement(a, b)
    monkeypatch.setattr(v23_order, 'PAIRED', 1)
    v23_order._agreement.cache_clear()
    assert v23_order._agreement(a, b) == small
    v23_order._agreement.cache_clear()
