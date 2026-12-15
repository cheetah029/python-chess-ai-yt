# kriegtictactoe -- statements to label

## The rules of play

Tic-tac-toe in which neither player sees the other's marks. Two players, x and o, take turns on a 3x3 grid; x moves first. On a turn a player names a cell that is not their own. If it is blank it gets their mark and they are told "ok"; if the opponent already holds it nothing changes, they are told "taken", and the turn is used up all the same. A player may not name again a cell they were told is taken. Three of one mark in a row, a column or a diagonal wins. If the grid fills with no such line, the game ends in a draw.

## The statements, numbered as on the sheet

`~` is "not", `&` is "and", and `true(...)` reads the current position, `does(...)` the move being played, and `next(...)` what holds after it. Capitalised words are variables.

```
  0  role(xplayer)
  1  role(oplayer)
  2  symbol(xplayer,x)
  3  symbol(oplayer,o)
  4  init(cell(1,1,b))
  5  init(cell(1,2,b))
  6  init(cell(1,3,b))
  7  init(cell(2,1,b))
  8  init(cell(2,2,b))
  9  init(cell(2,3,b))
 10  init(cell(3,1,b))
 11  init(cell(3,2,b))
 12  init(cell(3,3,b))
 13  init(control(xplayer))
 14  legal(P,mark(M,N)) :- true(control(P)) & true(cell(M,N,W)) & symbol(P,S) & distinct(W,S) & ~true(tried(P,M,N))
 15  legal(xplayer,noop) :- true(control(oplayer))
 16  legal(oplayer,noop) :- true(control(xplayer))
 17  sees(P,ok) :- does(P,mark(M,N)) & true(cell(M,N,b))
 18  sees(P,taken) :- does(P,mark(M,N)) & ~true(cell(M,N,b))
 19  attempted(M,N) :- does(P,mark(M,N))
 20  next(cell(M,N,S)) :- does(P,mark(M,N)) & true(cell(M,N,b)) & symbol(P,S)
 21  next(cell(M,N,W)) :- true(cell(M,N,W)) & distinct(W,b)
 22  next(cell(M,N,b)) :- true(cell(M,N,b)) & ~attempted(M,N)
 23  next(tried(P,M,N)) :- does(P,mark(M,N)) & ~true(cell(M,N,b))
 24  next(tried(P,M,N)) :- true(tried(P,M,N))
 25  next(control(xplayer)) :- true(control(oplayer))
 26  next(control(oplayer)) :- true(control(xplayer))
 27  row(M,W) :- true(cell(M,1,W)) & true(cell(M,2,W)) & true(cell(M,3,W))
 28  column(N,W) :- true(cell(1,N,W)) & true(cell(2,N,W)) & true(cell(3,N,W))
 29  diagonal(W) :- true(cell(1,1,W)) & true(cell(2,2,W)) & true(cell(3,3,W))
 30  diagonal(W) :- true(cell(1,3,W)) & true(cell(2,2,W)) & true(cell(3,1,W))
 31  line(W) :- row(M,W)
 32  line(W) :- column(N,W)
 33  line(W) :- diagonal(W)
 34  open :- true(cell(M,N,b))
 35  terminal :- line(x)
 36  terminal :- line(o)
 37  terminal :- ~open
 38  goal(xplayer,100) :- line(x)
 39  goal(xplayer,0) :- line(o)
 40  goal(xplayer,50) :- ~line(x) & ~line(o)
 41  goal(oplayer,100) :- line(o)
 42  goal(oplayer,0) :- line(x)
 43  goal(oplayer,50) :- ~line(x) & ~line(o)
```
