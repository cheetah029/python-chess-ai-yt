"""Review 45 (2026-12-31): a turn that goes round once; a move that only needs the turn, or has its effect through a name, left alone when "nothing to do"
goes; "pass" beside the table of the sides; the order of the stages as a table; a lone reason for the end; "has won" through a second name; a fact for each side."""
import functools
import json
import os

import pytest

from ggp.infix import forms_to_infix_lines, parse_infix
from lgref.bench import experiments, gdl_valid
from lgref.identify import v23_order
from lgref.identify.clauses import normalize

with open(os.path.join(os.path.dirname(__file__), 'games', 'review45.json')) as _handle:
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


TURNS = {'holdem': ('phase', 'wait'), 'holdem_table': ('phase', 'wait'), 'startann': ('phase', 'wait'), 'guess1': ('now', 'wait'),
         'colouruno': ('move', 'wait'), 'secondname': ('up', 'pass0'),
         'dam': ('control', 'noop'), 'tennisdoubles_each': ('serve_', 'ready'), 'relay2_each': ('now_', 'idle'), 'coloursdecide_each': ('move_', 'noop')}


@pytest.mark.parametrize('game', sorted(TURNS))
def test_nothing_to_do_stands_with_the_turn(game):
    """All rules of the turn and of "nothing to do" are in one group, and only there."""
    fact, idle = TURNS[game]
    turn = where(game, 'next(%s' % fact)
    assert len(turn) == 1 and where(game, 'legal(P,%s)' % idle) == turn


@pytest.mark.parametrize('game', sorted(GAMES))
def test_no_statement_is_lost_and_no_move_stands_alone(game):
    assert set().union(*texts(game)) == {'\n'.join(forms_to_infix_lines([f])).replace(' ', '') for f in parse_infix(GAMES[game])}
    assert not [g for g in texts(game) if len(g) == 1 and next(iter(g)).startswith('legal(P')]


def test_pass_goes_with_the_turn_of_the_side():
    assert where('colouruno', 'legal(P,pass)') == where('colouruno', 'next(move(')


def test_a_move_goes_with_its_effect_told_through_a_name():
    assert where('startann', 'legal(P,bet)') == where('startann', 'next(pot(N))')


def test_the_list_of_what_one_may_do_has_a_home():
    """`legal(P, C) :- true(phase(P)) & case_1(C)`, left alone when "nothing to do" goes, stands with the list that only it asks."""
    assert where('holdem_table', 'legal(P,CASE0)') == where('holdem_table', 'case_1(')


def test_a_lone_reason_for_the_end_stands_with_the_endings():
    """Only endings ask whether the dam is ready."""
    assert where('dam', 'ready:-') == where('dam', 'goal(') == where('dam', 'terminal:-ready')


def test_a_second_name_does_not_part_the_endings():
    """"Is best", told by two rules, asks "has a card left" by its name, beside a step limit: the other ending joins who wins."""
    assert where('secondname', 'terminal:-true(life(') == where('secondname', 'goal(') != where('secondname', 'terminal:-true(hour(')


def _forms(text):
    return v23_order.category_names([n.raw for n in normalize(parse_infix(text))])


def test_a_fact_for_each_side_is_one_fact_about_a_side():
    """Only where a table puts every player on a side."""
    game = GAMES['tennisdoubles_each']
    forms = _forms(game)
    assert v23_order.players_facts(forms) != forms
    forms = _forms('\n'.join(line for line in game.split('\n') if not line.startswith('plays(amy')))
    assert v23_order.players_facts(forms) == forms
