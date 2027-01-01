"""Review 50 (2027-01-01): endings leave the moves they stood with; players named by a term with a number, `player(1)`, in a game with other numbers."""
from ggp.infix import parse_infix
from lgref.identify import v23_order
from lgref.tests.test_v23_review48 import grouped

GOOSE = '''role(ann)
role(bob)
role(random)
init(square(ann,0))
init(square(bob,0))
init(turn(ann))
other(ann,bob)
other(bob,ann)
plus(0,1,1)
plus(0,2,2)
plus(1,1,2)
plus(1,2,3)
plus(2,1,3)
plus(2,2,4)
plus(3,1,4)
plus(3,2,5)
plus(4,1,5)
plus(4,2,6)
plus(5,1,6)
plus(5,2,6)
plus(6,1,6)
plus(6,2,6)
next(turn(Q)) :- true(turn(P)) & other(P,Q) & ~true(inwell(Q))
next(turn(P)) :- true(turn(P)) & other(P,Q) & true(inwell(Q))
legal(P,noop) :- other(P,Q) & true(turn(Q))
legal(random,die(1))
legal(random,die(2))
legal(P,roll) :- true(turn(P))
lands(P,Z) :- does(P,roll) & does(random,die(D)) & true(square(P,X)) & plus(X,D,Y) & bridge(Y,Z)
lands(P,Y) :- does(P,roll) & does(random,die(D)) & true(square(P,X)) & plus(X,D,Y) & distinct(Y,2)
bridge(2,4)
next(square(P,Y)) :- lands(P,Y)
next(square(P,X)) :- true(square(P,X)) & ~does(P,roll)
next(inwell(P)) :- lands(P,5)
home(P) :- true(square(P,6))
terminal :- home(P)
goal(P,100) :- other(P,Q) & home(P)
goal(P,0) :- other(P,Q) & ~home(P)
goal(random,0)'''

ANGEL = '''role(angel)
role(devil)
init(stands(2,2))
init(moves(angel))
line(1)
line(2)
line(3)
line(4)
step(1,2)
step(2,3)
step(3,4)
close(X,X) :- line(X)
close(X,Y) :- step(X,Y)
close(X,Y) :- step(Y,X)
next(moves(devil)) :- true(moves(angel))
next(moves(angel)) :- true(moves(devil))
legal(devil,noop) :- true(moves(angel))
legal(angel,noop) :- true(moves(devil))
legal(angel,fly(U,V)) :- true(moves(angel)) & flight(U,V)
flight(U,V) :- true(stands(X,Y)) & close(X,U) & close(Y,V) & ~true(burnt(U,V)) & ~true(stands(U,V))
next(stands(U,V)) :- does(angel,fly(U,V))
next(stands(X,Y)) :- true(stands(X,Y)) & true(moves(devil))
legal(devil,burn(X,Y)) :- true(moves(devil)) & line(X) & line(Y) & ~true(burnt(X,Y)) & ~true(stands(X,Y))
next(burnt(X,Y)) :- does(devil,burn(X,Y))
next(burnt(X,Y)) :- true(burnt(X,Y))
canfly :- flight(U,V)
fullrow :- true(stands(4,4))
terminal :- true(moves(angel)) & ~canfly
terminal :- fullrow
goal(devil,100) :- ~canfly
goal(devil,0) :- canfly
goal(angel,0) :- ~canfly
goal(angel,100) :- canfly'''


def places(forms, *heads):
    return {k for k, f in enumerate(forms) if (f[1] if f[0] == '<=' else f)[0] in heads}


def test_endings_leave_the_moves():
    """Turn, well and score all ask `other(P,Q)`: the endings had stood with the landing and the well."""
    forms = tuple(parse_infix(GOOSE))
    ends = places(forms, 'terminal', 'goal', 'home')
    (group,) = [g for g in grouped(forms) if g & ends]
    assert ends <= group and not group & places(forms, 'lands', 'next', 'legal')


def test_a_player_named_by_a_term_with_a_number():
    """`control(player(1))` was read as `control(1)`, beside `legal(player(1), ...)`, as 1 is also a square: the turn stood apart from "nothing to do"."""
    plain = tuple(parse_infix(ANGEL))
    terms = tuple(parse_infix(ANGEL.replace('angel', 'player(1)').replace('devil', 'player(2)')))
    assert grouped(terms) == grouped(plain)
    assert not any(f[1:2] == ('1',) for f in v23_order.without_wrappers(terms) if f[0] == 'role')
