# domineering_4x4 -- statements to label

## The rules of play

Two players, upright and across, share an empty 4x4 board; upright moves first. On a turn, upright covers two empty cells one above the other; across covers two empty cells side by side. A player who cannot cover two such cells on their turn loses.

## The statements, numbered as on the sheet

`~` is "not", `&` is "and", and `true(...)` reads the current position, `does(...)` the move being played, and `next(...)` what holds after it. Capitalised words are variables.

```
  0  role(upright)
  1  role(across)
  2  opponent(upright,across)
  3  opponent(across,upright)
  4  succ(1,2)
  5  succ(2,3)
  6  succ(3,4)
  7  legal(upright,cover(X,Y)) :- true(control(upright)) & true(free(X,Y)) & succ(Y,Y2) & true(free(X,Y2))
  8  legal(across,cover(X,Y)) :- true(control(across)) & true(free(X,Y)) & succ(X,X2) & true(free(X2,Y))
  9  legal(P,noop) :- opponent(P,Q) & true(control(Q))
 10  covered(X,Y) :- does(upright,cover(X,Y))
 11  covered(X,Y2) :- does(upright,cover(X,Y)) & succ(Y,Y2)
 12  covered(X,Y) :- does(across,cover(X,Y))
 13  covered(X2,Y) :- does(across,cover(X,Y)) & succ(X,X2)
 14  next(free(X,Y)) :- true(free(X,Y)) & ~covered(X,Y)
 15  next(control(Q)) :- true(control(P)) & opponent(P,Q)
 16  canmove(upright) :- true(free(X,Y)) & succ(Y,Y2) & true(free(X,Y2))
 17  canmove(across) :- true(free(X,Y)) & succ(X,X2) & true(free(X2,Y))
 18  stuck(P) :- true(control(P)) & ~canmove(P)
 19  terminal :- stuck(P)
 20  goal(P,0) :- stuck(P)
 21  goal(P,100) :- opponent(P,Q) & stuck(Q)
 22  goal(P,0) :- true(control(P)) & canmove(P)
 23  goal(P,0) :- opponent(P,Q) & true(control(Q)) & canmove(Q)
 24  init(free(1,1))
 25  init(free(1,2))
 26  init(free(1,3))
 27  init(free(1,4))
 28  init(free(2,1))
 29  init(free(2,2))
 30  init(free(2,3))
 31  init(free(2,4))
 32  init(free(3,1))
 33  init(free(3,2))
 34  init(free(3,3))
 35  init(free(4,1))
 36  init(free(4,2))
 37  init(free(4,3))
 38  init(free(4,4))
 39  init(free(3,4))
 40  init(control(upright))
```
