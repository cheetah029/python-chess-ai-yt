"""The faults that the independent review of 2026-12-31 (review 40) found in the repairs of review 38, each with the reviewer's own game
(games/review40.json), and two that the full round of rewordings showed."""
import functools
import json
import os

import pytest

from ggp.infix import forms_to_infix_lines, parse_infix
from lgref.bench import catalog, experiments, gdl_valid, methods, rewrites
from lgref.identify import v23_order as order
from lgref.identify.clauses import normalize

with open(os.path.join(os.path.dirname(__file__), 'games', 'review40.json')) as _handle:
    GAMES = json.load(_handle)


@functools.lru_cache(maxsize=None)
def groups(game, wording):
    forms = parse_infix(GAMES[game][wording])
    assert not gdl_valid.faults(forms)
    nodes = normalize(forms)
    text = {n.node_id: forms_to_infix_lines([n.raw])[0].replace(' ', '') for n in nodes}
    found = [frozenset(text[s] for s in g) for g in methods.run('lgref_v23', nodes, seed=0).groups]
    assert set().union(*found) == set(text.values())
    return found


def of(game, wording, start):
    """The one group with every statement that starts so."""
    there = [g for g in groups(game, wording) if any(t.startswith(start) for t in g)]
    assert len(there) == 1, (game, wording, start, there)
    return there[0]


def starts(group):
    return {t.split(':-')[0] for t in group}


def test_two_bonus_turns_of_which_one_asks_the_other():
    """This stopped with an error: `ripe` moved to `feast`, which then was looked for as it had been."""
    turn = of('orchard', 'a', 'next(control(P))')
    assert 'legal(P,noop)' in starts(turn) and not {'ripe(P)', 'feast(P)', 'bargain(P)'} & starts(turn)
    assert 'ripe(P)' in starts(of('orchard', 'a', 'feast(P)'))


@pytest.mark.parametrize('game, wording', [(g, w) for g in ('kuhn', 'swap') for w in GAMES[g]])
def test_the_turn_of_a_card_game_after_the_deal(game, wording):
    """`bets(P)` and `folded(P)` are about players too, and `next(control(ben)) :- does(ann,show)` is no start."""
    turn = of(game, wording, 'next(control(')
    assert {'legal(P,noop)', 'legal(ann,noop)'} & starts(turn) and 'legal(dealer,noop)' not in starts(turn)
    assert not any(t.startswith(('legal(P,bet)', 'legal(P,swap', 'legal(P,show', 'legal(dealer,deal')) for t in turn)
    assert 'legal(dealer,deal(C,D))' in starts(of(game, wording, 'legal(dealer,noop)'))


def test_the_dice_wait_with_the_dice():
    assert 'legal(dice,roll(D))' in starts(of('dice_once', 'once', 'legal(dice,wait)'))


def test_the_turn_leaves_the_endings_though_nothing_to_do_stands_with_the_dice():
    turn = of('snakes2', 'turnpass', 'next(control(P))')
    assert starts(turn) == {'next(control(P))', 'legal(P,pass)'}


@pytest.mark.parametrize('wording', list(GAMES['lamp']))
def test_what_stays_through_a_definition_is_no_effect(wording):
    assert 'legal(P,noop)' in starts(of('lamp', wording, 'next(control(P))'))


@pytest.mark.parametrize('game, wording', [('hide', 'a'), ('hide', 'consts'), ('hide', 'act'), ('hide', 'init'), ('hide2', 'a')])
def test_turns_that_begin_after_a_phase_in_which_all_act(game, wording):
    turn = next(g for g in groups(game, wording) if any(t.startswith('next(control(') for t in g))
    assert sum(t.startswith('legal(') and ',noop)' in t for t in turn) in (1, 2) and not any(t.startswith(('legal(P,dig', 'legal(P,hide', 'next(dug', 'next(hidden')) for t in turn)


def test_a_game_that_ends_on_what_wins_it():
    """The clock had taken `terminal :- true(in(garden))`."""
    assert starts(of('escape', 'a', 'goal(me,100)')) == {'terminal', 'goal(me,100)', 'goal(me,0)'}
    assert starts(of('escape', 'a', 'next(turns(N))')) == {'terminal', 'next(turns(N))'}


def test_over_with_several_rules_goes_with_who_wins():
    end = of('kuhn', 'read', 'over:-')
    assert {'over', 'terminal', 'goal(P,100)', 'goal(P,0)'} <= starts(end) and 'wins(P)' not in starts(end)


def test_conditions_are_the_same_whatever_their_order_and_variables():
    def body(text):
        return parse_infix('terminal :- ' + text)[0][2:]
    same = order._condition
    assert same(body('true(at(P,X)) & exit(X)')) == same(body('exit(B) & true(at(A,B))')) != same(body('exit(A) & true(at(A,B))'))
    assert same(body('true(in(garden))')) != same(body('true(turns(14))'))
    assert same(body('link(X,Y) & link(Y,X)')) is None      # the two could be read in either order


@pytest.mark.parametrize('a, b, never', [
    ('true(phase(seek))', 'true(phase(hide))', True), ('~true(phase(hide))', 'true(phase(hide))', True),
    ('true(phase(seek))', 'true(phase(seek))', False), ('true(phase(seek))', 'true(light(on))', False), ('true(phase(seek))', 'role(P)', False)])
def test_phases_that_never_meet(a, b, never):
    a, b = (order._phase(parse_infix('legal(P,noop) :- ' + x)[0][2:], 'control') for x in (a, b))
    assert order._never_both(a, b) == order._never_both(b, a) == never


def test_what_else_of_the_position_a_phase_is_not():
    assert order._phase(parse_infix('legal(P,noop) :- true(phase(seek)) & true(gold(P,N))')[0][2:], 'control') is None
    assert order._phase(parse_infix('legal(P,noop) :- true(phase(seek)) & true(gold(P,N))')[0][2:], 'control', True) == ({('phase', 'seek')}, set())


@pytest.mark.parametrize('game, wording', [('tricks_mini', 'successor_relation'), ('race_dice', 'legal_helper')])
def test_chance_waits_in_the_same_place_in_other_wordings(game, wording):
    """The deal told through `after`, and a rule left alone with the definition it was given: chance's noop had stood elsewhere there."""
    forms = parse_infix(open(catalog.game_path(game)).read())

    def with_chance(forms):
        nodes = normalize(forms)
        text = {n.node_id: forms_to_infix_lines([n.raw])[0].replace(' ', '') for n in nodes}
        there = [{text[s] for s in g} for g in experiments.grouping_for('lgref_v23', nodes, 0).groups]
        there = [g for g in there if any(t.startswith('legal(random,noop)') for t in g)]
        assert len(there) == 1
        return {t.split(':-')[0] for t in there[0] if t.startswith('legal(')}
    assert with_chance(forms) == with_chance(rewrites.rewrite(wording, forms)[0])
