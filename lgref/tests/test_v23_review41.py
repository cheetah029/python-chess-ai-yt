"""The faults that the independent review of 2026-12-31 (review 41) found, each with the reviewer's own games (games/review41.json), and random turn
games (`drawn`) that the reviewer's repairs did not reach. "Nothing to do" stands with the turn change, and when the game ends with who wins
(the user's decisions), in every wording."""
import functools
import json
import os

import pytest

from ggp.infix import forms_to_infix_lines, parse_infix
from lgref.bench import catalog, experiments, gdl_valid, methods
from lgref.identify import v23_order as order
from lgref.identify.clauses import normalize

with open(os.path.join(os.path.dirname(__file__), 'games', 'review41.json')) as _handle:
    GAMES = json.load(_handle)
EVERY = [(g, w) for g in sorted(GAMES) for w in sorted(GAMES[g])]
#: chance's own "nothing to do" is no matter of the turn (review 38)
CHANCE = ('legal(dice,', 'legal(coin,', 'legal(music,', 'legal(die,')


@functools.lru_cache(maxsize=None)
def groups(game, wording):
    forms = parse_infix(GAMES[game][wording])
    assert not gdl_valid.faults(forms)
    nodes = normalize(forms)
    text = {n.node_id: forms_to_infix_lines([n.raw])[0].replace(' ', '') for n in nodes}
    found = [frozenset(text[s] for s in g) for g in methods.run('lgref_v23', nodes, seed=0).groups]
    assert set().union(*found) == set(text.values())
    return found


def places(game, wording, *starts):
    """The groups with a statement that starts so."""
    return [g for g in groups(game, wording) if any(t.startswith(starts) and not t.startswith(CHANCE) for t in g)]


@pytest.mark.parametrize('game, wording', [x for x in EVERY if x[0] not in ('settle', 'vote', 'auction', 'potato')])
def test_nothing_to_do_stands_with_the_turn_change(game, wording):
    turn, idle = places(game, wording, 'next(control('), [g for g in groups(game, wording) if any(
        ',noop):-' in t and t.startswith('legal(') and not t.startswith(CHANCE) for t in g)]
    assert turn and idle and len(turn) == 1 and turn == idle


@pytest.mark.parametrize('game, wording', EVERY)
def test_no_statement_is_left_alone(game, wording):
    assert min(map(len, groups(game, wording))) > 1


@pytest.mark.parametrize('game, wording', [x for x in EVERY if x[0] != 'settle'])
def test_when_the_game_ends_stands_with_who_wins(game, wording):
    clock = [g for g in places(game, wording, 'terminal') if any(t.startswith('next(clock(') for t in g)]      # it keeps the ending it brings only (review 42)
    assert len([g for g in places(game, wording, 'terminal', 'goal(') if g not in clock]) == 1
    assert not any(t.startswith('goal(') for g in clock for t in g)


def test_a_clock_keeps_the_ending_it_brings():
    """Joining it too was tried: Monty Hall's payoff and the scoring of peg solitaire are then lost at the removal against every version."""
    clock, = places('settle', 'a', 'terminal')
    assert any(t.startswith('next(step(') for t in clock) and not any(t.startswith('goal(') for t in clock)


@pytest.mark.parametrize('game', ['montyhall', 'peg_solitaire', 'light_cycles_3p'])
def test_the_development_games_with_a_clock_stay_as_they_were(game):
    nodes = experiments._nodes(game)
    by = {n.node_id: n for n in nodes}
    found = experiments.grouping_for('lgref_v23', nodes, 0).groups
    assert len([g for g in found if any(by[s].head_kind in ('terminal', 'goal') for s in g)]) == 2 and game in catalog.in_split('dev')


@pytest.mark.parametrize('wording', sorted(GAMES['auction']))
def test_what_stays_out_stands_with_what_puts_it_out(wording):
    """`next(out(P)) :- true(out(P))` had stood with the ending that reads it."""
    assert len(places('auction', wording, 'next(out(')) == 1


def _asks(text):
    rule, = parse_infix('a(P) :- ' + text)
    return order._phase(rule[2:], 'control', False, {'other'})


@pytest.mark.parametrize('one, two, first, later, never', [
    ('true(hiding)', 'true(digging)', {('hiding',)}, {'digging'}, True),
    ('true(hiding)', 'true(digging)', set(), {'digging'}, False),               # hiding may come again
    ('true(phase(hide))', 'true(phase(seek))', set(), set(), True),
    ('true(phase(hide))', 'true(phase)', set(), set(), False),                  # one value and none: this stopped with an error in the first repair
    ('true(hiding)', 'true(hiding)', {('hiding',)}, set(), False),
    ('true(hiding)', 'role(P) & ~true(hiding)', set(), set(), True)])
def test_facts_that_never_hold_together(one, two, first, later, never):
    for a, b in ((one, two), (two, one)):
        assert order._never_both(_asks(a), _asks(b), first, later) is never


def test_a_table_asks_nothing_of_the_position_but_a_position_does():
    assert _asks('true(phase(talk)) & other(P,Q)') == ({('phase', 'talk')}, set()) and _asks('true(heap(P,N))') is None


@pytest.mark.parametrize('term, fact, can', [
    ('?x', ('a',), True), (('f', '?x'), ('f', 'b'), True), (('f', 'c'), ('f', 'b'), False), (('f', '?x'), ('f', 'b', 'c'), False), ('a', 'a', True)])
def test_whether_a_term_can_stand_for_a_fact(term, fact, can):
    assert order._said_of(term, fact) is can
