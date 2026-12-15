# breakthrough -- statements to label

## The rules of play

A board three columns wide and four rows high. White starts with three pawns on row 1, black with three on row 4; white moves first and moves up the board, black down. On a turn a player moves one pawn one row forward: either straight ahead onto an empty square, or diagonally ahead onto a square holding an enemy pawn, which is captured. A pawn never moves diagonally onto an empty square and never captures straight ahead. A pawn reaching the far row wins. A player with no legal move on their turn loses.

## The statements, numbered as on the sheet

`~` is "not", `&` is "and", and `true(...)` reads the current position, `does(...)` the move being played, and `next(...)` what holds after it. Capitalised words are variables.

```
  0  role(white)
  1  role(black)
  2  forward(white,1,2)
  3  forward(white,2,3)
  4  forward(white,3,4)
  5  forward(black,4,3)
  6  forward(black,3,2)
  7  forward(black,2,1)
  8  opponent(white,black)
  9  opponent(black,white)
 10  legal(P,advance(C,R,S)) :- true(control(P)) & true(cell(C,R,P)) & forward(P,R,S) & true(cell(C,S,e))
 11  next(cell(C,S,P)) :- does(P,advance(C,R,S))
 12  next(cell(C,R,e)) :- does(P,advance(C,R,S))
 13  changed(C,R) :- does(P,advance(C,R,S))
 14  changed(C,S) :- does(P,advance(C,R,S))
 15  beside(1,2)
 16  beside(2,1)
 17  beside(2,3)
 18  beside(3,2)
 19  legal(P,capture(C,R,D,S)) :- true(control(P)) & true(cell(C,R,P)) & forward(P,R,S) & beside(C,D) & opponent(P,Q) & true(cell(D,S,Q))
 20  next(cell(D,S,P)) :- does(P,capture(C,R,D,S))
 21  next(cell(C,R,e)) :- does(P,capture(C,R,D,S))
 22  changed(C,R) :- does(P,capture(C,R,D,S))
 23  changed(D,S) :- does(P,capture(C,R,D,S))
 24  next(cell(X,Y,Z)) :- true(cell(X,Y,Z)) & ~changed(X,Y)
 25  legal(white,noop) :- true(control(black))
 26  legal(black,noop) :- true(control(white))
 27  next(control(white)) :- true(control(black))
 28  next(control(black)) :- true(control(white))
 29  goalrow(white,4)
 30  goalrow(black,1)
 31  arrived(P) :- goalrow(P,R) & true(cell(C,R,P))
 32  mobile(P) :- true(cell(C,R,P)) & forward(P,R,S) & true(cell(C,S,e))
 33  mobile(P) :- true(cell(C,R,P)) & forward(P,R,S) & beside(C,D) & opponent(P,Q) & true(cell(D,S,Q))
 34  blocked(P) :- true(control(P)) & ~mobile(P)
 35  terminal :- arrived(P)
 36  terminal :- blocked(P)
 37  goal(P,100) :- arrived(P)
 38  goal(P,100) :- blocked(Q) & opponent(Q,P)
 39  init(cell(1,1,white))
 40  init(cell(2,1,white))
 41  init(cell(3,1,white))
 42  init(cell(1,2,e))
 43  init(cell(2,2,e))
 44  init(cell(3,2,e))
 45  init(cell(1,3,e))
 46  init(cell(2,3,e))
 47  init(cell(3,3,e))
 48  init(cell(1,4,black))
 49  init(cell(2,4,black))
 50  init(cell(3,4,black))
 51  init(control(white))
```
