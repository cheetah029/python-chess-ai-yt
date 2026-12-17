# battleship_mini -- statements to label

## The rules of play

Two players, red and blue, each have a hidden 3x3 sea. First, both players at the same time place one ship two cells long in their own sea, lying across or upright; neither sees the other's ship. Then they take turns, red first, firing at a cell of the opponent's sea they have not fired at before. The shooter learns "hit" or "miss"; the target learns where the shot fell. A player whose ship has both cells hit loses, and the shooter wins.

## The statements, numbered as on the sheet

`~` is "not", `&` is "and", and `true(...)` reads the current position, `does(...)` the move being played, and `next(...)` what holds after it. Capitalised words are variables.

```
  0  role(red)
  1  role(blue)
  2  opponent(red,blue)
  3  opponent(blue,red)
  4  cell(1,1)
  5  cell(1,2)
  6  cell(1,3)
  7  cell(2,1)
  8  cell(2,2)
  9  cell(2,3)
 10  cell(3,1)
 11  cell(3,2)
 12  cell(3,3)
 13  succ(1,2)
 14  succ(2,3)
 15  fits(1,Y,h) :- cell(1,Y)
 16  fits(2,Y,h) :- cell(2,Y)
 17  fits(X,1,v) :- cell(X,1)
 18  fits(X,2,v) :- cell(X,2)
 19  legal(P,place(X,Y,D)) :- role(P) & true(phase(setup)) & fits(X,Y,D)
 20  legal(P,shoot(X,Y)) :- true(control(P)) & cell(X,Y) & opponent(P,Q) & ~true(shot(Q,X,Y))
 21  legal(P,noop) :- opponent(P,Q) & true(control(Q))
 22  next(ship(P,X,Y)) :- does(P,place(X,Y,D))
 23  next(ship(P,X2,Y)) :- does(P,place(X,Y,h)) & succ(X,X2)
 24  next(ship(P,X,Y2)) :- does(P,place(X,Y,v)) & succ(Y,Y2)
 25  next(ship(P,X,Y)) :- true(ship(P,X,Y))
 26  next(shot(Q,X,Y)) :- does(P,shoot(X,Y)) & opponent(P,Q)
 27  next(shot(Q,X,Y)) :- true(shot(Q,X,Y))
 28  sees(P,hit(X,Y)) :- does(P,shoot(X,Y)) & opponent(P,Q) & true(ship(Q,X,Y))
 29  sees(P,miss(X,Y)) :- does(P,shoot(X,Y)) & opponent(P,Q) & ~true(ship(Q,X,Y))
 30  sees(Q,incoming(X,Y)) :- does(P,shoot(X,Y)) & opponent(P,Q)
 31  next(control(red)) :- true(phase(setup))
 32  next(control(Q)) :- true(control(P)) & opponent(P,Q)
 33  next(phase(play)) :- true(phase(setup))
 34  next(phase(play)) :- true(phase(play))
 35  afloat(P) :- true(ship(P,X,Y)) & ~true(shot(P,X,Y))
 36  sunk(P) :- role(P) & true(phase(play)) & ~afloat(P)
 37  terminal :- sunk(P)
 38  goal(P,100) :- opponent(P,Q) & sunk(Q)
 39  goal(P,0) :- sunk(P)
 40  goal(P,0) :- role(P) & ~sunk(P) & opponent(P,Q) & ~sunk(Q)
 41  init(phase(setup))
```
