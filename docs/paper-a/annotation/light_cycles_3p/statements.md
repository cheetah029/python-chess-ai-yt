# light_cycles_3p -- statements to label

## The rules of play

Three riders, red, green and blue, start on three cells of a 5x5 grid: two corners of one side and the middle of the opposite side. Each turn every rider still in the game moves at the same time one cell north, east, south or west. Every cell a rider has been on, its starting cell included, becomes a wall. A rider is out if it leaves the grid, moves into a wall (including the cell another rider is on), or moves into the same cell as another rider on the same turn; its walls stay. The game ends when at most one rider is left: that rider wins. If the last riders go out on the same turn, they share the result (half each), and the riders out earlier get nothing.

## The statements, numbered as on the sheet

`~` is "not", `&` is "and", and `true(...)` reads the current position, `does(...)` the move being played, and `next(...)` what holds after it. Capitalised words are variables.

```
  0  role(red)
  1  role(green)
  2  role(blue)
  3  index(1)
  4  index(2)
  5  index(3)
  6  index(4)
  7  index(5)
  8  succ(1,2)
  9  succ(2,3)
 10  succ(3,4)
 11  succ(4,5)
 12  step(north,X,Y,X,Y2) :- succ(Y,Y2) & index(X)
 13  step(south,X,Y,X,Y2) :- succ(Y2,Y) & index(X)
 14  step(east,X,Y,X2,Y) :- succ(X,X2) & index(Y)
 15  step(west,X,Y,X2,Y) :- succ(X2,X) & index(Y)
 16  heading(north)
 17  heading(south)
 18  heading(east)
 19  heading(west)
 20  init(at(red,1,1))
 21  init(at(green,5,1))
 22  init(at(blue,3,5))
 23  init(wall(1,1))
 24  init(wall(5,1))
 25  init(wall(3,5))
 26  alive(P) :- true(at(P,X,Y))
 27  legal(P,move(D)) :- alive(P) & heading(D)
 28  legal(P,noop) :- role(P) & ~alive(P)
 29  target(P,X2,Y2) :- does(P,move(D)) & true(at(P,X,Y)) & step(D,X,Y,X2,Y2)
 30  lands(P) :- target(P,X,Y)
 31  crash(P) :- does(P,move(D)) & ~lands(P)
 32  crash(P) :- target(P,X,Y) & true(wall(X,Y))
 33  crash(P) :- target(P,X,Y) & target(Q,X,Y) & distinct(P,Q)
 34  next(at(P,X,Y)) :- target(P,X,Y) & ~crash(P)
 35  next(wall(X,Y)) :- true(wall(X,Y))
 36  next(wall(X,Y)) :- target(P,X,Y) & ~crash(P)
 37  next(fell(P)) :- crash(P)
 38  crowded :- alive(P) & alive(Q) & distinct(P,Q)
 39  anyone :- alive(P)
 40  terminal :- ~crowded
 41  goal(P,100) :- alive(P) & ~crowded
 42  goal(P,0) :- role(P) & ~alive(P) & anyone
 43  goal(P,50) :- true(fell(P)) & ~anyone
 44  goal(P,0) :- role(P) & ~true(fell(P)) & ~anyone
```
