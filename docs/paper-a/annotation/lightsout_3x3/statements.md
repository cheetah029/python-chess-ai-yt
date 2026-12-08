# lightsout_3x3 -- statements to label

## The rules of play

One player, the solver, faces a 3x3 panel of lights; four start lit. Pressing a light toggles it and the lights directly above, below, left and right of it (on becomes off, off becomes on). The solver has at most six presses. The solver wins when every light is off, and loses if a light is still on after the sixth press.

## The statements, numbered as on the sheet

`~` is "not", `&` is "and", and `true(...)` reads the current position, `does(...)` the move being played, and `next(...)` what holds after it. Capitalised words are variables.

```
  0  role(solver)
  1  cell(1,1)
  2  cell(1,2)
  3  cell(1,3)
  4  cell(2,1)
  5  cell(2,2)
  6  cell(2,3)
  7  cell(3,1)
  8  cell(3,2)
  9  cell(3,3)
 10  beside(1,2)
 11  beside(2,1)
 12  beside(2,3)
 13  beside(3,2)
 14  succ(0,1)
 15  succ(1,2)
 16  succ(2,3)
 17  succ(3,4)
 18  succ(4,5)
 19  succ(5,6)
 20  legal(solver,press(X,Y)) :- cell(X,Y)
 21  toggled(X,Y) :- does(solver,press(X,Y))
 22  toggled(X,Y) :- does(solver,press(A,Y)) & beside(A,X)
 23  toggled(X,Y) :- does(solver,press(X,B)) & beside(B,Y)
 24  next(lit(X,Y)) :- true(lit(X,Y)) & ~toggled(X,Y)
 25  next(lit(X,Y)) :- toggled(X,Y) & ~true(lit(X,Y))
 26  next(step(N)) :- true(step(M)) & succ(M,N)
 27  anylit :- true(lit(X,Y))
 28  terminal :- ~anylit
 29  terminal :- true(step(6))
 30  goal(solver,100) :- ~anylit
 31  goal(solver,0) :- anylit
 32  init(lit(1,1))
 33  init(lit(2,2))
 34  init(lit(3,2))
 35  init(lit(2,3))
 36  init(step(0))
```
