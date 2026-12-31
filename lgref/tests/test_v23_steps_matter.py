"""Steps of V2.3 that could be left out of the method without any test failing (review 39, 2026-12-31: 18 of 25 breakages went unnoticed, because
the steps were tested alone and not that the whole method uses them). Each test here is the case the step was made for, through the whole
method; `without` names the step, and the test also checks that the result is worse without it, so that it cannot become empty."""
import functools
import json
import os

import pytest

from ggp.infix import forms_to_infix_lines, parse_infix
from lgref.bench import catalog, meaning_rewrites, methods, rewrites, wellformed
from lgref.identify import v23_order
from lgref.identify.clauses import normalize


def _text(game):
    with open(catalog.game_path(game)) as handle:
        return handle.read()


@functools.lru_cache(maxsize=None)
def _reworded(game, name):
    text = _text(game)
    if name in meaning_rewrites.MEANING_REWRITES:
        states = list(wellformed.walk(text, games=1, seed=0)[0])
        return meaning_rewrites.make(name, text, states if name in meaning_rewrites.EVERY_POSITION else meaning_rewrites.spread(states, 8))
    return rewrites.rewrite(name, parse_infix(text), 0)


def _score(game, name):
    nodes = normalize(parse_infix(_text(game)))
    forms, stands_for = _reworded(game, name)
    return meaning_rewrites.score(methods.run('lgref_v23', nodes, seed=0), methods.run('lgref_v23', normalize(forms), seed=0), stands_for, len(nodes))


def _groups(text):
    nodes = normalize(parse_infix(text))
    said = {n.node_id: forms_to_infix_lines([n.raw])[0] for n in nodes}
    return [{said[s] for s in g} for g in methods.run('lgref_v23', nodes, seed=0).groups]


def _as_it_was(view, groups, *_more):
    return [frozenset(g) for g in groups]


@pytest.mark.parametrize('game,name,least,without', [
    ('drop_shogi_mini', 'inline', .96, 'endings_again'),
    ('light_cycles_3p', 'value_facts', 1.0, 'without_sure_ranges after folding'),
    ('kriegtictactoe', 'next_helper', 1.0, 'with_carriers'),
])
def test_the_whole_method_uses_the_step(monkeypatch, game, name, least, without):
    assert _score(game, name) >= least
    if without == 'endings_again':
        monkeypatch.setattr(v23_order, 'endings_again', _as_it_was)
    elif without == 'with_carriers':
        monkeypatch.setattr(v23_order, 'with_carriers', lambda view, before, after: [frozenset(g) for g in after])
    else:
        keep = v23_order.without_sure_ranges
        calls = []
        monkeypatch.setattr(v23_order, 'without_sure_ranges', lambda forms: calls.append(1) or (keep(forms) if len(calls) == 1 else list(forms)))
    assert _score(game, name) < least


def test_a_rule_that_says_who_moved_goes_back_to_the_turn():
    """`moves_as_turn` leaves a rule out that says the same as another once it is read as whose turn it was; it is put back beside that one."""
    assert _score('breakthrough', 'turn_said') == 1.0


def test_a_price_is_one_rule_of_homestead(monkeypatch):
    """`records_home`: the grain price is set again in every feeding phase; the rule stood with the turn."""
    def price():
        return [{t for t in g if t.startswith('next(price(')} for g in _groups(_text('homestead')) if any(t.startswith('next(price(') for t in g)]
    assert len(price()) == 1
    monkeypatch.setattr(v23_order, 'records_home', _as_it_was)
    assert len(price()) == 2


def test_what_every_move_leaves_behind_is_no_split_definition():
    """`definition_home`: `after(..)`, asked by `next` rules only, says what each move does; it stays with each move, as in the original."""
    with open(os.path.join(os.path.dirname(__file__), 'games', 'review35.json')) as handle:
        maze = json.load(handle)['maze']
    grab = [g for g in _groups(maze['successor_relation']) if any(t.startswith('legal(robot,grab)') for t in g)]
    assert len(grab) == 1 and any(t.startswith('after(at(X,Y),robot,grab)') for t in grab[0]) and not any('move(D)' in t for t in grab[0])
    assert all(any('move(D)' in t and t.startswith('after(at(') for t in g) for g in _groups(maze['successor_relation']) if any(t.startswith('legal(robot,move') for t in g))
