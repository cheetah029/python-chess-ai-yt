# atarigo_3x3 -- statements to label

## The rules of play

Two players, black and white, take turns placing a stone on an empty point of a 3x3 board; black moves first. Stones of one colour touching along rows and columns form a group, and a group is captured when none of its stones touches an empty point. The game ends as soon as a group is captured. A player who captures an enemy group with their move wins; a player whose move leaves only their own group without an empty neighbour loses.

## The statements, numbered as on the sheet

`~` is "not", `&` is "and", and `true(...)` reads the current position, `does(...)` the move being played, and `next(...)` what holds after it. Capitalised words are variables.

```
  0  role(black)
  1  role(white)
  2  opponent(black,white)
  3  opponent(white,black)
  4  stone(black)
  5  stone(white)
  6  succ(1,2)
  7  succ(2,3)
  8  index(1)
  9  index(2)
 10  index(3)
 11  touches(X,Y,X2,Y) :- succ(X,X2) & index(Y)
 12  touches(X,Y,X2,Y) :- succ(X2,X) & index(Y)
 13  touches(X,Y,X,Y2) :- succ(Y,Y2) & index(X)
 14  touches(X,Y,X,Y2) :- succ(Y2,Y) & index(X)
 15  init(cell(1,1,empty))
 16  init(cell(1,2,empty))
 17  init(cell(1,3,empty))
 18  init(cell(2,1,empty))
 19  init(cell(2,2,empty))
 20  init(cell(2,3,empty))
 21  init(cell(3,1,empty))
 22  init(cell(3,2,empty))
 23  init(cell(3,3,empty))
 24  init(control(black))
 25  legal(P,place(X,Y)) :- true(control(P)) & true(cell(X,Y,empty))
 26  next(cell(X,Y,P)) :- does(P,place(X,Y))
 27  next(cell(X,Y,C)) :- true(cell(X,Y,C)) & ~placed(X,Y)
 28  placed(X,Y) :- does(P,place(X,Y))
 29  legal(P,noop) :- opponent(P,Q) & true(control(Q))
 30  next(control(Q)) :- true(control(P)) & opponent(P,Q)
 31  liberty(X,Y) :- true(cell(X,Y,C)) & stone(C) & touches(X,Y,X2,Y2) & true(cell(X2,Y2,empty))
 32  alive(X,Y) :- liberty(X,Y)
 33  alive(X,Y) :- true(cell(X,Y,C)) & stone(C) & touches(X,Y,X2,Y2) & true(cell(X2,Y2,C)) & alive(X2,Y2)
 34  dead(C) :- true(cell(X,Y,C)) & stone(C) & ~alive(X,Y)
 35  mover(P) :- opponent(P,Q) & true(control(Q))
 36  captured(P) :- mover(P) & opponent(P,Q) & dead(Q)
 37  suicide(P) :- mover(P) & dead(P) & ~captured(P)
 38  terminal :- dead(C)
 39  goal(P,100) :- captured(P)
 40  goal(Q,0) :- captured(P) & opponent(P,Q)
 41  goal(P,0) :- suicide(P)
 42  goal(Q,100) :- suicide(P) & opponent(P,Q)
 43  goal(P,50) :- role(P) & ~captured(P) & ~suicide(P) & opponent(P,Q) & ~captured(Q) & ~suicide(Q)
```
