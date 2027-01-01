"""Review 46 (2026-12-31): a crash where chance's result has the name of its move; a turn that the move decides after a stage that is nobody's turn, or after
a coin toss; a move that only needs the turn, left with the endings; a lone reason with its own copy of a helper; unrelated facts that only stay."""
import functools
import json
import os

import pytest

from ggp.infix import forms_to_infix_lines, parse_infix
from lgref.bench import experiments, gdl_valid
from lgref.identify import v23_order
from lgref.identify.clauses import normalize

with open(os.path.join(os.path.dirname(__file__), 'games', 'review46.json')) as _handle:
    GAMES = json.load(_handle)


def lines(forms):
    """Each statement without spaces."""
    return ['\n'.join(forms_to_infix_lines([f])).replace(' ', '') for f in forms]


@functools.lru_cache(maxsize=None)
def texts(game):
    """The groups as sets of statements without spaces."""
    forms = parse_infix(GAMES[game])
    assert not gdl_valid.faults(forms)
    nodes, said = normalize(forms), lines(forms)
    at = {n.node_id: said[n.index] for n in nodes}
    return tuple(frozenset(at[s] for s in g) for g in experiments.grouping_for('lgref_v23', nodes, 0).groups)


def where(game, *starts):
    return [g for g in texts(game) if any(t.startswith(starts) for t in g)]


TURNS = {'sailing': ('helm', 'noop'), 'liarsdice': ('phase', 'noop'), 'coinstart': ('control', 'noop'), 't_hlpoker': ('stage', 'wait'),
         't_toss': ('now', 'noop'), 'tripoker': ('acts', 'noop'), 'submarine': ('control', 'noop'), 'morris': ('control', 'noop'),
         'reasonchain': ('control', 'noop'), 'sidefacts': ('control', 'noop'), 'dicelie': ('control', 'noop'),
         't_hlpoker_named': ('stage', 'wait'), 'curfew_each': ('control_', 'noop'), 'bowling_each': ('up_', 'noop'),
         'tripoker_moved': ('acts', 'noop'), 'kings_each': ('control_', 'noop'),
         'ludo_moved': ('control', 'noop'), 'nothing_drawn': ('control', 'wait'), 'coinstart_each': ('control_', 'noop'), 'bowling_cases': ('up', 'noop'), 'pig_cases': ('control', 'wait')}


@pytest.mark.parametrize('game', sorted(GAMES))
def test_no_statement_is_lost(game):
    assert set().union(*texts(game)) == set(lines(parse_infix(GAMES[game])))


@pytest.mark.parametrize('game', sorted(TURNS))
def test_nothing_to_do_stands_with_the_turn(game):
    """All rules of the turn and of each player's "nothing to do" are in one group, and only there."""
    fact, idle = TURNS[game]
    waits = [t for g in texts(game) for t in g if t.startswith('legal(') and t.split(')')[0].endswith(',' + idle)]
    turn = where(game, 'next(%s' % fact)
    assert len(turn) == 1 and waits and where(game, *waits) == turn


def test_a_move_that_only_needs_the_turn_leaves_the_endings():
    """`legal(P, stay) :- true(acts(P))` does nothing."""
    assert where('tripoker', 'legal(P,stay)') == where('tripoker', 'next(acts(')
    assert len(where('tripoker', 'terminal', 'goal', 'beaten')) == 1


def test_the_last_stage_ends_the_game_with_the_other_endings():
    """Left alone by a turn told through "moved", `terminal :- true(acts(none))` goes to the goals, and does not hold the turn back."""
    assert len(where('tripoker_moved', 'terminal', 'goal', 'beaten')) == 1 and where('tripoker_moved', 'moved') == where('tripoker_moved', 'next(acts(')


def test_an_option_of_chance_that_does_nothing():
    """"Unlucky" stands with "lucky"; "nothing", beside a high and a low that stand apart, with the turn."""
    assert where('bowling_cases', 'legal(random,unlucky)') == where('bowling_cases', 'legal(random,lucky)') != where('bowling_cases', 'next(up(')
    assert where('nothing_drawn', 'legal(random,nothing)') == where('nothing_drawn', 'next(control(')


def test_where_a_piece_stays_goes_to_most_of_what_moves_it():
    assert where('ludo_moved', 'next(at(P,X)):-does(P,noop)') == where('ludo_moved', 'legal(P,enter)')


@pytest.mark.parametrize('game, reason', [('morris', 'canslide(P)'), ('reasonchain', 'high'), ('reasonchain', 'ready'), ('reasonchain', 'wide(P)')])
def test_a_reason_for_the_end_stands_with_the_end(game, reason):
    assert where(game, reason) == where(game, 'terminal')


def test_facts_that_stay_for_different_reasons_part():
    """The depth stays while the submarine waits, the charges while the ship does."""
    depth, charges = 'next(depth(N)):-does(sub,noop)&true(depth(N))', 'next(charges(N)):-does(ship,noop)&true(charges(N))'
    assert where('submarine', charges) == where('submarine', 'next(charges(M))')
    assert not [g for g in where('submarine', depth) if charges in g]


def test_who_raised_last_goes_to_the_raise_though_the_dice_have_no_home():
    dice, last = 'next(dice(D)):-', 'next(last(P)):-true('
    assert where('dicelie', last) == where('dicelie', 'legal(P,raise)') and not [g for g in where('dicelie', dice) if any(t.startswith(last) for t in g)]


def test_what_stays_of_each_side_goes_to_what_the_move_does():
    assert where('sidefacts', 'next(card_red(N))', 'next(card_black(N))') == where('sidefacts', 'legal(P,draw(red))')


def keeps(*rules):
    """`lone_keeps` on a group of rules that only say what stays, beside what changes each fact."""
    nodes = normalize(parse_infix('\n'.join(('role(a)', 'role(b)', 'next(at(X)) :- does(a, go(X))', 'next(oil(X)) :- does(b, fill(X))', *rules))))
    at = {n.node_id: n.index for n in nodes}
    groups = [frozenset(n.node_id for n in nodes if n.index in g) for g in ({0, 1}, {2}, {3}, set(range(4, 4 + len(rules))))]
    return sorted(sorted(at[s] for s in g) for g in v23_order.lone_keeps(nodes, groups))


def test_what_stays_whoever_waits_is_one_rule():
    """As in Corridor: with one condition they stay together; with conditions that never meet each goes home."""
    assert keeps('next(at(X)) :- does(P, wait) & true(at(X))', 'next(oil(X)) :- does(P, wait) & true(oil(X))') == [[0, 1], [2], [3], [4, 5]]
    assert keeps('next(at(X)) :- does(a, wait) & true(at(X))', 'next(oil(X)) :- does(P, wait) & true(oil(X))') == [[0, 1], [2], [3], [4, 5]]
    assert keeps('next(at(X)) :- does(a, wait) & true(at(X))', 'next(oil(X)) :- does(b, wait) & true(oil(X))') == [[0, 1], [2, 4], [3, 5]]
    assert keeps('next(at(X)) :- does(a, wait) & true(at(X))', 'next(oil(X)) :- does(a, rest) & true(oil(X))') == [[0, 1], [2, 4], [3, 5]]


@pytest.mark.parametrize('one, two, same', [
    (('a', 'wait'), ('b', 'wait'), False), (('?p', 'wait'), ('b', 'wait'), True), (('a', 'wait'), ('a', 'rest'), False), (('a', '?m'), ('a', ('go', 'x')), True),
    (('a', ('go', 'x')), ('a', ('go', 'y')), False), (('a', ('go', '?x')), ('a', ('go', 'y')), True), (('a', 'go'), ('a', ('go', 'y')), False)])
def test_moves_that_may_be_the_same(one, two, same):
    assert v23_order._may_meet(one, two) is same and v23_order._may_meet(two, one) is same


@pytest.mark.parametrize('game', ['sailing', 'liarsdice', 'submarine', 'curfew_each'])
def test_the_order_of_the_statements_does_not_matter(game):
    forms = parse_infix(GAMES[game])[::-1]
    nodes, said = normalize(forms), lines(forms)
    at = {n.node_id: said[n.index] for n in nodes}
    assert {frozenset(at[s] for s in g) for g in experiments.grouping_for('lgref_v23', nodes, 0).groups} == set(texts(game))


def read_alike(*rules):
    """Whether facts for each player are read as one fact about a player."""
    forms = v23_order.category_names([n.raw for n in normalize(parse_infix('\n'.join(rules)))])
    return v23_order.players_facts(forms) != forms


ROUND = ('role(kid)', 'role(mum)', 'role(random)', 'init(up_kid)', 'next(up_mum) :- true(up_kid)', 'next(up_kid) :- true(up_mum)',
         'next(fun) :- does(kid, play)', 'next(hungry) :- does(mum, nap)')


def test_facts_that_follow_each_other_round_are_whose_turn_it_is():
    """Also if the players have different moves, and if each waits while it is the other's turn."""
    assert read_alike(*ROUND, 'legal(kid, play) :- true(up_kid)', 'legal(mum, nap) :- true(up_mum)')
    assert read_alike(*ROUND, 'legal(kid, play) :- true(up_kid)', 'legal(mum, nap) :- true(up_mum)', 'legal(kid, noop) :- true(up_mum)', 'legal(mum, noop) :- true(up_kid)')


@pytest.mark.parametrize('moves', [
    ('legal(kid, play) :- true(up_kid)', 'legal(mum, nap) :- true(up_kid)'),                        # day and night: both act by day
    ('legal(kid, play) :- true(up_kid)', 'legal(kid, rest) :- true(up_mum)', 'legal(mum, nap)')])   # only the kid asks it
def test_day_and_night_are_no_turn(moves):
    assert not read_alike(*ROUND, *moves)


def test_who_may_choose_from_a_list_is_proved_with_what_else_the_rule_asks():
    """`legal(P, M) :- true(up(P)) & may(M)`: the dice player never has the turn."""
    text = ('role(ann)', 'role(bob)', 'role(random)', 'init(up(ann))', 'other(ann, bob)', 'other(bob, ann)', 'may(roll)', 'may(hold)',
            'legal(P, M) :- true(up(P)) & may(M)', 'legal(random, die(one))', 'next(up(Q)) :- does(P, hold) & other(P, Q)', 'next(up(P)) :- does(P, roll)')
    assert v23_order.values_of(parse_infix('\n'.join(text))).get(('fact', 'up', 2, 1)) == {'ann', 'bob'}
