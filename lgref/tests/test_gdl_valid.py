"""The static conditions of the GDL specification (#663): hand-built cases, and every description of the project."""
import collections

import pytest

from ggp.infix import parse_infix
from lgref.bench import catalog, gdl_valid

GOOD = """
    role(red)
    init(at(1))
    next(at(Y)) :- does(red, go(Y))
    legal(red, go(Y)) :- true(at(X)) & near(X, Y) & ~wall(Y)
    near(1, 2)
    near(2, 1)
    wall(3)
    path(X, Y) :- near(X, Y)
    path(X, Z) :- near(X, Y) & path(Y, Z)
    terminal :- true(at(2)) & path(1, 2)
    goal(red, 100) :- terminal
"""

# Known since 2026-12-27 and to be repaired (#663). A name leaves this table with its repair; none may be added.
KNOWN = {'corridor': {'unsafe': 1}, 'othello4': {'unsafe': 1}, 'drop_shogi_mini': {'unsafe': 1}, 'dobutsu_shogi': {'unsafe': 1},
         'skirmish': {'unsafe': 1}, 'dotsboxes_2x2': {'unsafe': 1}, 'liarsdice_mini': {'unsafe': 2},
         'property_mini': {'unsafe': 2, 'negation': 1}, 'monopoly': {'unsafe': 3}}
KNOWN_ROYAL = {'unsafe': 245}


def _kinds(text):
    return collections.Counter(f.kind for f in gdl_valid.faults(parse_infix(text)))


def test_a_valid_description_has_no_fault():
    assert _kinds(GOOD) == {} and gdl_valid.require(parse_infix(GOOD))


@pytest.mark.parametrize('rule, kind', [
    ('royal(M, F) :- wall(F) & ~near(M, F)', 'unsafe'),               # the rule the user found: M only in the head and denied
    ('open(X) :- wall(Y)', 'unsafe'),
    ('open(X) :- wall(X) & ~near(X, Y)', 'unsafe'),                   # only denied
    ('open(X) :- wall(X) & distinct(X, Y)', 'unsafe'),                # only in distinct
    ('open(X) :- or(wall(X), near(1, Y)) & wall(Y)', 'unsafe'),        # one branch does not give X
    ('open(X)', 'unsafe'),
    ('open(X) :- wall(X) & near(X)', 'arity'),
    ('open(X) :- wall(X) & closed(X)', 'undefined'),
    ('open(X) :- wall(X) & ~closed(X)', 'undefined'),
    ('true(at(4)) :- wall(3)', 'keyword'),
    ('role(P) :- wall(P)', 'keyword'),
    ('init(at(X)) :- true(at(X))', 'keyword'),
    ('goal(red, 0) :- does(red, go(1))', 'keyword'),
    ('wall(X) :- near(X, Y) & ~wall(Y)', 'negation'),
    ('count(s(X)) :- count(X)\n count(0)\n open(Y) :- wall(Y) & count(Y)', 'recursion'),
    ('open(X) :- wall(X) & sees(red, X)', 'keyword'),
    ('init(at(X)) :- wall(X) & legal(red, go(X))', 'keyword'),
    ('open(X) :- wall(X) & ~or(near(X, 1), near(1, X))', 'keyword'),
    ('goal(red, 120) :- wall(1)', 'payoff'),
    ('legal(red) :- wall(1)', 'arity'),
    ('sure :- wall(X) & knows(red, sure)', 'knowledge'),               # knowing it because it is known
    ('sure :- wall(X) & knows(red, open(X))\n open(X) :- wall(X) & knows(red, sure)', 'knowledge'),
    ('legal(red, say) :- knows(red, moved)\n moved :- does(red, go(1))', 'keyword'),
    ('grow(X) :- wall(X)\n grow(X) :- wall(X) & grow(s(X))', 'recursion')])
def test_each_condition(rule, kind):
    assert set(_kinds(GOOD + rule)) == ({kind} if kind else set())


def test_knowledge_may_be_nested_and_gives_its_variables():
    assert _kinds(GOOD + 'open(X) :- wall(X) & true(at(X))\n sure :- knows(red, open(X))\n legal(red, say(X)) :- knows(red, open(X))\n'
                  'second :- knows(red, sure)\n common :- knows(sure)') == {}


def test_an_or_that_gives_the_variable_in_every_branch_is_safe():
    assert _kinds(GOOD + 'open(X) :- or(wall(X), near(X, 1))') == {}


def test_require_names_every_fault():
    with pytest.raises(gdl_valid.InvalidGDL, match=r'(?s)unsafe, statement 11: .*\?.*undefined'):
        gdl_valid.require(parse_infix(GOOD + 'open(X) :- wall(Y) & closed(Y)'))


@pytest.mark.parametrize('game', [g for split in ('dev', 'test', 'heldout') for g in catalog.in_split(split)])
def test_every_experiment_game(game):
    with open(catalog.game_path(game)) as handle:
        assert _kinds(handle.read()) == KNOWN.get(game, {})


def test_royal_chess():
    with open('docs/gdl/integrated.gdl') as handle:
        assert _kinds(handle.read()) == KNOWN_ROYAL
