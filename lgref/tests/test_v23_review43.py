"""Review 43 (2026-12-31): endings that stand together with a step limit stay together; each remembered fact goes to what sets it; the turn of
a side; a lone rule does not keep the players out of the setup."""
import functools
import json
import os

import pytest

from ggp.infix import forms_to_infix_lines, parse_infix
from lgref.bench import experiments, gdl_valid
from lgref.identify import v23_order
from lgref.identify.clauses import normalize

with open(os.path.join(os.path.dirname(__file__), 'games', 'review43.json')) as _handle:
    GAMES = json.load(_handle)


@functools.lru_cache(maxsize=None)
def texts(game):
    """The groups as sets of statements without spaces."""
    forms = parse_infix(GAMES[game])
    assert not gdl_valid.faults(forms)
    nodes, lines = normalize(forms), ['\n'.join(forms_to_infix_lines([f])).replace(' ', '') for f in forms]
    at = {n.node_id: lines[n.index] for n in nodes}
    return tuple(frozenset(at[s] for s in g) for g in experiments.grouping_for('lgref_v23', nodes, 0).groups)


def where(game, *starts):
    return [g for g in texts(game) if any(t.startswith(starts) for t in g)]


@pytest.mark.parametrize('game', ['blocks', 'relay', 'over'])
def test_a_step_limit_parts_nothing_that_stands_together(game):
    """"After eight turns, or when the tower stands" is one rule with who wins, also if the endings have one name."""
    assert len(where(game, 'terminal', 'goal(', 'over:-')) == 1


@pytest.mark.parametrize('game, one, two', [('defuse', 'next(live(', 'next(cutoff('), ('scoutspy', 'next(goal1(', 'next(has('),
                                            ('twohide', 'next(buried(', 'next(dug(')])
def test_two_remembered_facts_are_two_rules(game, one, two):
    """What is hidden stays, what is found stays: each with the move that sets it, in one group."""
    first, second = where(game, one), where(game, two)
    assert len(first) == len(second) == 1 and first != second


@pytest.mark.parametrize('game', ['teamturn', 'campaign', 'second'])
def test_the_turn_of_a_side_or_with_a_second_value(game):
    turn = where(game, 'next(control(')
    idle = [g for g in texts(game) if any(t.startswith('legal(') and ',noop)' in t for t in g)]
    assert len(turn) == 1 and turn == idle


def test_nothing_to_do_goes_to_the_stage():
    """And the players to the start."""
    stage, = where('stages', 'next(stage(')
    assert any(t.startswith('legal(P,noop)') for t in stage)
    assert where('stages', 'role(') == where('stages', 'init(')


def test_who_has_won_goes_to_the_endings():
    assert where('puzzle', 'won(') == where('puzzle', 'goal(')
    assert where('puzzle', 'role(') == where('puzzle', 'init(')


@pytest.mark.parametrize('game, move, does', [('gates', 'legal(P,turn(', 'flip2('), ('duel', 'legal(P,block)', 'harms('), ('kick', 'legal(P,kick(', 'flip1(')])
def test_a_lone_permission_goes_to_what_the_move_does(game, move, does):
    """"One may turn a gate" stood with the players, who then were kept out of the setup."""
    assert where(game, move) == where(game, does)
    assert where(game, 'role(') == where(game, 'init(')


@pytest.mark.parametrize('game', sorted(GAMES))
def test_no_statement_is_left_alone(game):
    assert min(map(len, texts(game))) > 1


def _turn(text):
    return v23_order.turn_rules(normalize(parse_infix(text)))


BASE = '''role(a)
role(b)
init(control(%s))
next(control(Y)) :- true(control(X)) & beats(X,Y)
%s
legal(P,noop) :- side(P,T) & ~true(control(T))
legal(P,go) :- side(P,T) & true(control(T))
next(on) :- does(P,go)'''


def test_a_side_is_a_table_with_each_player_once():
    assert 'control' in _turn(BASE % ('s', 'beats(s,m)\nbeats(m,s)\nside(a,s)\nside(b,m)'))
    # a player on two sides, a player on none, or one side for all: no turn of a player
    for wrong in ('side(a,s)\nside(b,m)\nside(b,s)', 'side(a,s)', 'side(a,s)\nside(b,s)'):
        assert 'control' not in _turn(BASE % ('s', 'beats(s,m)\nbeats(m,s)\n' + wrong))


def test_a_waiting_rule_that_asks_where_one_stands_is_not_of_a_stage():
    """Light Cycles: "who has crashed waits" stays where it is, for a place names a player and a stage does not."""
    text = '''role(a)
role(b)
init(%s)
legal(P,noop) :- role(P) & ~up(P)
up(P) :- true(%s) & role(P)
next(%s) :- true(%s) & more(X,Y)
more(1,2)'''
    for start, asked, new, old, goes in (('stage(1)', 'stage(1)', 'stage(Y)', 'stage(X)', True), ('at(a,1)', 'at(P,1)', 'at(P,Y)', 'at(P,X)', False)):
        nodes = normalize(parse_infix(text % (start, asked, new, old)))
        ids = [n.node_id for n in nodes]
        groups, setup = v23_order.players_with_setup(nodes, [frozenset((ids[0], ids[1], ids[3])), frozenset(ids[4:])], frozenset((ids[2],)))
        assert (ids[0] in setup) == goes and any(ids[3] in g and ids[5] in g for g in groups) == goes


def test_two_rules_of_a_fact_do_not_change_places():
    """Calling and flipping a coin: each rule for the result asks both moves and stands with one of them."""
    nodes = normalize(parse_infix('''role(caller)
role(random)
legal(caller,call(X)) :- face(X)
legal(random,flip(X)) :- face(X)
next(result(win)) :- does(caller,call(X)) & does(random,flip(X))
next(result(lose)) :- does(caller,call(X)) & does(random,flip(Y)) & distinct(X,Y)
face(heads)
face(tails)
next(said(X)) :- does(caller,call(X))
next(fell(X)) :- does(random,flip(X))'''))
    ids = [n.node_id for n in nodes]
    groups = [frozenset(ids[k] for k in g) for g in ((0, 1), (2, 4, 8), (3, 5, 9), (6, 7))]
    assert set(v23_order.two_moves(nodes, nodes, groups)) == set(groups)
