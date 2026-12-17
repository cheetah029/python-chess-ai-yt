# lightsout_3x3 -- statements to label

## The rules of play

One player, the solver, faces a 3x3 panel of lights; four start lit. Pressing a light toggles it and the lights directly above, below, left and right of it (on becomes off, off becomes on). The game ends when every light is off, and the solver wins.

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
 14  legal(solver,press(X,Y)) :- cell(X,Y)
 15  toggled(X,Y) :- does(solver,press(X,Y))
 16  toggled(X,Y) :- does(solver,press(A,Y)) & beside(A,X)
 17  toggled(X,Y) :- does(solver,press(X,B)) & beside(B,Y)
 18  next(lit(X,Y)) :- true(lit(X,Y)) & ~toggled(X,Y)
 19  next(lit(X,Y)) :- toggled(X,Y) & ~true(lit(X,Y))
 20  anylit :- true(lit(X,Y))
 21  terminal :- ~anylit
 22  goal(solver,100) :- ~anylit
 23  init(lit(1,1))
 24  init(lit(2,2))
 25  init(lit(3,2))
 26  init(lit(2,3))
```
