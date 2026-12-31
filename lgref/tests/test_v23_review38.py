"""The faults that the independent review of 2026-12-31 found, each with the reviewer's own game (games/review38.json): who has the turn after a
bonus, after the deal, or where a rule says what stays while a player does nothing; options of chance without effect; the endings; tables."""
import functools
import json
import os

import pytest

from ggp.infix import forms_to_infix_lines, parse_infix
from lgref.bench import gdl_valid, methods
from lgref.identify.clauses import normalize

with open(os.path.join(os.path.dirname(__file__), 'games', 'review38.json')) as _handle:
    GAMES = json.load(_handle)


@functools.lru_cache(maxsize=None)
def groups(game, wording):
    forms = parse_infix(GAMES[game][wording])
    assert not gdl_valid.faults(forms)
    nodes = normalize(forms)
    text = {n.node_id: forms_to_infix_lines([n.raw])[0] for n in nodes}
    found = [frozenset(text[s] for s in g) for g in methods.run('lgref_v23', nodes, seed=0).groups]
    assert set().union(*found) == set(text.values())
    return found


def of(game, wording, start):
    """The one group with every statement that starts so."""
    there = [g for g in groups(game, wording) if any(t.startswith(start) for t in g)]
    assert len(there) == 1, (start, there)
    return there[0]


def heads(group):
    return {t.split(' :- ')[0].split('(')[0] for t in group}


@pytest.mark.parametrize('wording', sorted(GAMES['lucky']))
def test_who_is_lucky_has_another_turn_and_is_rich(wording):
    turn = of('lucky', wording, 'next(control(')
    assert any('noop' in t for t in turn) and not any('rich' in t for t in turn)
    assert any('lucky(P) :- does' in t for t in of('lucky', wording, 'next(rich('))


@pytest.mark.parametrize('wording', sorted(GAMES['memory']))
def test_another_turn_for_a_pair_in_every_wording(wording):
    turn = of('memory', wording, 'next(control(')
    assert any('noop' in t for t in turn) and not any('flip(' in t or 'goal(' in t for t in turn)
    ends = of('memory', wording, 'goal(')
    assert any(t.startswith('terminal') for t in ends) and heads(ends) <= {'goal', 'terminal', 'left'}


@pytest.mark.parametrize('wording', sorted(GAMES['food']))
def test_what_stays_while_a_player_does_nothing_is_no_effect(wording):
    turn = of('food', wording, 'next(control(')
    assert any('noop) :-' in t and t.startswith('legal') for t in turn) and not any('food(' in t for t in turn)
    assert all(len(g) > 1 for g in groups('food', wording))


@pytest.mark.parametrize('wording', sorted(GAMES['near']))
def test_who_is_beside_whom_is_a_table_in_every_wording(wording):
    assert heads(of('near', wording, 'near(')) == {'near'}


@pytest.mark.parametrize('wording', sorted(GAMES['coin']))
def test_tails_belongs_to_the_coin_and_the_endings_are_one_rule(wording):
    assert heads(of('coin', wording, 'terminal')) >= {'terminal', 'goal'}
    assert of('coin', wording, 'terminal') == of('coin', wording, 'goal(')
    if wording in ('plain', 'facts'):
        assert of('coin', wording, 'legal(random,tail)') == of('coin', wording, 'legal(random,head)')
    assert of('coin', wording, 'role(') == of('coin', wording, 'init(')


def test_the_first_turn_may_come_after_the_deal():
    turn = of('poker', 'a', 'next(control(')
    assert any(t.startswith('legal(P,idle)') for t in turn) and len(turn) == 3
    assert of('poker', 'a', 'legal(random,idle)') == of('poker', 'a', 'legal(random,deal(')


def test_a_definition_does_not_hold_the_list_of_the_players():
    for wording in GAMES['river']:
        assert of('river', wording, 'role(') == of('river', wording, 'init(')


def test_a_record_does_not_go_to_the_group_of_another_move():
    """`records_home`: that a piece is lost is noted by hitting and by leaping; the group of hitting says when one may hit, so the leap keeps its note."""
    leap = of('record', 'each', 'legal(P,leap(')
    assert any(t.startswith('next(lost(Q)) :- does(P,leap(') for t in leap) and not any('hit(' in t for t in leap)
