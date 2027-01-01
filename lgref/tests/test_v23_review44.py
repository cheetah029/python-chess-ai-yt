"""Review 44 (2026-12-31): the turn of a side, also with a chance player, with a second value and where the move decides who is next; endings beside
a step limit; what is drawn from is no clock; an option of chance; one fact that nothing sets; what stays goes to what sets it."""
import functools
import json
import os
import pathlib

import pytest

from ggp.infix import forms_to_infix_lines, parse_infix
from lgref.bench import catalog, experiments, gdl_valid
from lgref.bench import rewrites as rw
from lgref.identify import v23_order
from lgref.identify.clauses import normalize

with open(os.path.join(os.path.dirname(__file__), 'games', 'review44.json')) as _handle:
    GAMES = json.load(_handle)


def grouped(forms):
    nodes, lines = normalize(forms), ['\n'.join(forms_to_infix_lines([f])).replace(' ', '') for f in forms]
    at = {n.node_id: lines[n.index] for n in nodes}
    return tuple(frozenset(at[s] for s in g) for g in experiments.grouping_for('lgref_v23', nodes, 0).groups)


@functools.lru_cache(maxsize=None)
def texts(game):
    """The groups as sets of statements without spaces."""
    forms = parse_infix(GAMES[game])
    assert not gdl_valid.faults(forms)
    return grouped(forms)


def where(game, *starts):
    return [g for g in texts(game) if any(t.startswith(starts) for t in g)]


IDLE = ',noop)', ',wait)', ',sit)'


def waits(game, who='legal(P,'):
    return [g for g in texts(game) if any(t.startswith(who) and any(m in t.split(':-')[0] for m in IDLE) for t in g)]


def turn_of(game):
    """The start of the rules that say whose turn it is."""
    return next('next(%s(' % f for f in ('control', 'turn', 'active', 'phase', 'now', 'lead') if 'next(%s(' % f in GAMES[game])


@pytest.mark.parametrize('game', ['whist4', 'relaybank', 'sidesecond', 'keepside', 'keepsecond', 'finish', 'poker3'])
def test_nothing_to_do_stands_with_the_turn(game):
    """Of a side beside a chance player, with a second value, where the move decides who is next, with a last stage."""
    turn = where(game, turn_of(game))
    assert len(turn) == 1 and waits(game) == turn


def test_chance_waits_with_what_chance_does():
    """In poker the dealer's "nothing to do" goes to the deal, not to the turn of the players."""
    assert waits('poker3', 'legal(random,') == where('poker3', 'legal(random,deal(')


def test_what_is_left_of_a_move_finds_its_place():
    """"Bet", left alone when "nothing to do" goes, stands with "fold"."""
    assert where('poker3', 'legal(P,bet)') == where('poker3', 'next(in(P))')


def test_has_won_told_by_two_rules_does_not_part_the_endings():
    won = where('haswon', 'wins(P)')
    own = {t for g in texts('haswon') for t in g if t.startswith('terminal') and 'true(step(' not in t}
    assert len(won) == 1 and own <= won[0] and any(t.startswith('goal(') for t in won[0])


def test_without_a_clock_the_wording_decides_nothing():
    """"Neither can place, so the game ends" stands with passing in Othello 4x4, in the original and with its cases unfolded."""
    forms = parse_infix(pathlib.Path(catalog.game_path('othello4')).read_text(encoding='utf-8'))
    made = rw.rewrite('unfold_cases', tuple(forms), 0)[0]
    for text in (forms, parse_infix(made) if isinstance(made, str) else made):
        end, = [g for g in grouped(text) if any(t.startswith('terminal') for t in g)]
        assert any(t.startswith('legal(P,pass)') for t in end) and not any(t.startswith('goal(') for t in end)


def test_a_stock_that_is_drawn_from_is_no_clock():
    end, = [g for g in texts('stock') if 'terminal:-true(stock(0))' in g]
    assert any(t.startswith('goal(') for t in end) and not any(t.startswith('next(stock(') for t in end)


@pytest.mark.parametrize('game', ['hit', 'hitmover'])
def test_hitting_stands_with_what_it_does(game):
    """Not with an option of chance that does nothing."""
    hit, = where(game, 'legal(P,hit(Q))')
    assert hit == where(game, 'next(life(')[0] and not any(t.startswith('legal(random,') for t in hit)
    chance = where(game, 'legal(random,')
    assert len(chance) == 1


def test_a_fact_that_nothing_sets_is_not_kept_with_another():
    assert where('secret', 'next(tried(P,X)):-true(') == where('secret', 'next(tried(P,X)):-does(') != where('secret', 'next(secret(')


def test_what_stays_goes_to_what_sets_it():
    """"What is not given away stays", which stood alone with the name for what is given."""
    assert len(where('gone', 'next(owns(', 'gone(X)')) == 1


def test_the_turn_is_not_one_rule_with_hitting():
    turn = where('turnhit', turn_of('turnhit'))
    assert turn == waits('turnhit') and not any('hit(' in t for t in turn[0])


def test_a_name_goes_with_the_only_rule_that_uses_it():
    """`legal(random, idle) :- legal_via(...)`: the name does not stay with the players."""
    forms = parse_infix(GAMES['war'])
    made = rw.rewrite('legal_helper', tuple(forms), 0)[0]
    made = parse_infix(made) if isinstance(made, str) else made
    groups = grouped(made)
    idle = next(t for g in groups for t in g if t.startswith('legal(random,idle)'))
    name = idle.split(':-')[1].split('(')[0]
    assert [g for g in groups if idle in g] == [g for g in groups if any(t.startswith(name) for t in g)]


@pytest.mark.parametrize('game', sorted(GAMES))
def test_no_order_and_no_statement_lost(game):
    forms = list(parse_infix(GAMES[game]))
    turned = [(f[0], f[1], *f[2:][::-1]) if f[0] == '<=' else f for f in forms[::-1]]
    assert {frozenset(g) for g in grouped(turned)} and len(set().union(*texts(game))) == len(set(GAMES[game].split('\n')))
    plain = lambda groups: {frozenset((t.split(':-')[0], *sorted(t)) for t in g) for g in groups}
    assert plain(grouped(turned)) == plain(texts(game))


def _nodes(text):
    return normalize(parse_infix(text))


TEAMS = 'role(ann)\nrole(bob)\nrole(cid)\nrole(dee)\nrole(random)\nside(ann,red)\nside(bob,blue)\nside(cid,red)\nside(dee,blue)\n'


def test_sides_by_hand():
    """A player on no side must have moves of his own, by name."""
    players = {'ann', 'bob', 'cid', 'dee', 'random'}
    assert v23_order._sides(_nodes(TEAMS + 'legal(random,rain)'), players) == {'side': 0}
    assert v23_order._sides(_nodes(TEAMS + 'legal(P,rain) :- role(P)'), players) == {}
    assert v23_order._sides(_nodes(TEAMS.replace('side(dee,blue)\n', '') + 'legal(random,rain)'), players) == {}


def test_of_the_player_by_hand():
    nodes = _nodes(TEAMS + 'init(control(red))\nlegal(P,go) :- side(P,T) & true(control(T))\nlegal(P,ask(Q)) :- side(P,T) & side(Q,T) & true(control(T))\n'
                   'near(P,Q) :- side(P,T) & side(Q,T) & true(control(T))')
    read, on = v23_order._of_the_player(nodes, {'side': 0})
    said = [repr(n.raw).count("'control', '?p'") for n in read if n.raw[0] == '<=']
    assert on == {'red', 'blue'} and [x for x in said] == [1, 1, 0]                 # of two on a side the one it is about; of neither if it is about both
