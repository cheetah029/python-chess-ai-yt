"""Review 49 (2027-01-01): terms that are no player's name stay as written; a move that becomes a fact; a permission's home where the rules go through a helper."""
import itertools
import json
import os

from ggp.infix import parse_infix
from lgref.bench import rewrites
from lgref.identify import v23_order
from lgref.tests.test_v23_review48 import GAMES, grouped

ROOKS = '''role(white)
role(black)
init(control(white))
init(cell(1,rook(white)))
init(cell(2,none))
init(cell(3,none))
init(cell(4,rook(black)))
n(1,2)
n(2,3)
n(3,4)
next(control(white)) :- true(control(black))
next(control(black)) :- true(control(white))
legal(white,noop) :- true(control(black))
legal(black,noop) :- true(control(white))
legal(P,slide(X,Y)) :- true(control(P)) & true(cell(X,rook(P))) & way(P,X,Y) & ~true(cell(Y,rook(P)))
way(white,X,Y) :- n(X,Y)
way(black,X,Y) :- n(Y,X)
next(cell(Y,rook(P))) :- does(P,slide(X,Y))
next(cell(X,none)) :- does(P,slide(X,Y))
touched(X) :- does(P,slide(X,Y))
touched(Y) :- does(P,slide(X,Y))
next(cell(X,C)) :- true(cell(X,C)) & ~touched(X)
lives(white) :- true(cell(X,rook(white)))
lives(black) :- true(cell(X,rook(black)))
terminal :- ~lives(white)
terminal :- ~lives(black)
terminal :- true(cell(4,rook(white)))
goal(white,100) :- ~lives(black)
goal(white,0) :- lives(black)
goal(black,100) :- ~lives(white)
goal(black,0) :- lives(white)'''


def back(groups, source):
    """Groups of a reworded game as sets of the first text's positions."""
    return {frozenset(itertools.chain.from_iterable(source(k) for k in g)) for g in groups}


def test_a_piece_told_by_a_term_may_be_written_out_for_each_player():
    forms, out, of = parse_infix(ROOKS), [], []
    for k, line in enumerate(ROOKS.split('\n')):
        for player in ('white', 'black') if 'rook(P)' in line else (None,):
            out.append(line.replace('(P', '(' + player).replace('P)', player + ')') if player else line)
            of.append(k)
    assert len(out) == len(forms) + 2
    assert back(grouped(parse_infix('\n'.join(out))), lambda k: [of[k]]) == grouped(forms)


def test_a_move_that_becomes_a_fact_keeps_its_arguments():
    forms = parse_infix('\n'.join(['legal(P,mark(at(X))) :- role(P) & spot(X)', 'next(M) :- does(P,M)', 'won :- true(mark(Z)) & big(Z)', 'big(at(3))']))
    assert v23_order.without_wrappers(forms) == forms


def test_a_permission_goes_home_also_where_the_rules_go_through_a_helper():
    forms = tuple(parse_infix(GAMES['highjump']))
    made, source = rewrites.rewrite('next_helper', forms, 0)[:2]
    assert back(grouped(made), lambda k: source[k]) == grouped(forms)


def test_an_option_without_effect_leaves_every_stranger():
    """"The sun shines" stood with hiking and with picking; it goes to the rain, the other thing chance may do."""
    with open(os.path.join(os.path.dirname(__file__), 'games', 'review49.json')) as handle:
        forms = tuple(parse_infix(json.load(handle)['foraging']))
    made, source = rewrites.rewrite('next_helper', forms, 0)[:2]
    sun, rain = (forms.index(('legal', 'random', move)) for move in ('sun', 'rain'))
    for groups in (grouped(forms), back(grouped(made), lambda k: source[k])):
        assert [g for g in groups if sun in g] == [g for g in groups if rain in g]
