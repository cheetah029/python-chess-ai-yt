# foxgeese_mini -- statements to label

## The rules of play

A 4x4 board. Four geese start on the bottom row and the fox near the top; the geese move first. The geese player moves one goose one square up or sideways onto an empty square. The fox steps one square up, down, left or right onto an empty square, or jumps over an adjacent goose onto the empty square beyond, capturing it. The fox wins by capturing two geese, or when the geese can no longer trap him: when every goose left stands on the top row. A side with no legal move on its turn loses.

## The statements, numbered as on the sheet

`~` is "not", `&` is "and", and `true(...)` reads the current position, `does(...)` the move being played, and `next(...)` what holds after it. Capitalised words are variables.

```
  0  role(geese)
  1  role(fox)
  2  index(1)
  3  index(2)
  4  index(3)
  5  index(4)
  6  up(1,2)
  7  up(2,3)
  8  up(3,4)
  9  beside(1,2)
 10  beside(2,1)
 11  beside(2,3)
 12  beside(3,2)
 13  beside(3,4)
 14  beside(4,3)
 15  straddle(1,2,3)
 16  straddle(2,3,4)
 17  straddle(3,2,1)
 18  straddle(4,3,2)
 19  orth(X,Y,X2,Y) :- beside(X,X2) & index(Y)
 20  orth(X,Y,X,Y2) :- index(X) & beside(Y,Y2)
 21  hop(X,Y,X1,Y,X2,Y) :- straddle(X,X1,X2) & index(Y)
 22  hop(X,Y,X,Y1,X,Y2) :- index(X) & straddle(Y,Y1,Y2)
 23  occupied(X,Y) :- true(goose(X,Y))
 24  occupied(X,Y) :- true(fox(X,Y))
 25  empty(X,Y) :- index(X) & index(Y) & ~occupied(X,Y)
 26  waddle(X,Y,X,Y2) :- index(X) & up(Y,Y2)
 27  waddle(X,Y,X2,Y) :- beside(X,X2) & index(Y)
 28  glide(X,Y,X2,Y2) :- true(goose(X,Y)) & waddle(X,Y,X2,Y2) & empty(X2,Y2)
 29  legal(geese,glide(X,Y,X2,Y2)) :- true(control(geese)) & glide(X,Y,X2,Y2)
 30  glided(X,Y) :- does(geese,glide(X,Y,X2,Y2))
 31  next(goose(X2,Y2)) :- does(geese,glide(X,Y,X2,Y2))
 32  next(goose(X,Y)) :- true(goose(X,Y)) & ~glided(X,Y) & ~eaten(X,Y)
 33  stride(X,Y,X2,Y2) :- true(fox(X,Y)) & orth(X,Y,X2,Y2) & empty(X2,Y2)
 34  legal(fox,step(X,Y,X2,Y2)) :- true(control(fox)) & stride(X,Y,X2,Y2)
 35  next(fox(X2,Y2)) :- does(fox,step(X,Y,X2,Y2))
 36  next(fox(X,Y)) :- true(fox(X,Y)) & does(fox,noop)
 37  leap(X,Y,X2,Y2) :- true(fox(X,Y)) & hop(X,Y,X1,Y1,X2,Y2) & true(goose(X1,Y1)) & empty(X2,Y2)
 38  legal(fox,jump(X,Y,X2,Y2)) :- true(control(fox)) & leap(X,Y,X2,Y2)
 39  eaten(X1,Y1) :- does(fox,jump(X,Y,X2,Y2)) & hop(X,Y,X1,Y1,X2,Y2)
 40  next(fox(X2,Y2)) :- does(fox,jump(X,Y,X2,Y2))
 41  feast :- does(fox,jump(X,Y,X2,Y2))
 42  next(lost(N2)) :- true(lost(N)) & feast & succ(N,N2)
 43  next(lost(N)) :- true(lost(N)) & ~feast
 44  legal(geese,noop) :- true(control(fox))
 45  legal(fox,noop) :- true(control(geese))
 46  next(control(geese)) :- true(control(fox))
 47  next(control(fox)) :- true(control(geese))
 48  succ(0,1)
 49  succ(1,2)
 50  mobile(geese) :- glide(X,Y,X2,Y2)
 51  mobile(fox) :- stride(X,Y,X2,Y2)
 52  mobile(fox) :- leap(X,Y,X2,Y2)
 53  stuck(P) :- true(control(P)) & ~mobile(P)
 54  foxwins :- true(lost(2))
 55  foxwins :- stuck(geese)
 56  foxwins :- ~goosebelow & ~stuck(fox)
 57  goosebelow :- true(goose(X,Y)) & distinct(Y,4)
 58  geesewin :- stuck(fox)
 59  terminal :- foxwins
 60  terminal :- geesewin
 61  goal(fox,100) :- foxwins
 62  goal(geese,0) :- foxwins
 63  goal(geese,100) :- geesewin
 64  goal(fox,0) :- geesewin
 65  init(goose(1,1))
 66  init(goose(2,1))
 67  init(goose(3,1))
 68  init(goose(4,1))
 69  init(fox(3,4))
 70  init(lost(0))
 71  init(control(geese))
```
