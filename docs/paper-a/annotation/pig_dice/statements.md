# pig_dice -- statements to label

## The rules of play

Two players, red and blue, each start with a score of 0; red plays first. On a turn the player either rolls or holds. Chance rolls a die showing 1, 2 or 3, and both players see it. A 1 busts: this turn's points are lost and the turn passes. A 2 or 3 adds to this turn's points and the player chooses again. Holding (only once the turn has points) adds the turn's points to the player's score and passes the turn; the other player is told. As soon as a player's score plus this turn's points reaches 8 or more, that player wins.

## The statements, numbered as on the sheet

`~` is "not", `&` is "and", and `true(...)` reads the current position, `does(...)` the move being played, and `next(...)` what holds after it. Capitalised words are variables.

```
  0  role(red)
  1  role(blue)
  2  role(random)
  3  player(red)
  4  player(blue)
  5  opponent(red,blue)
  6  opponent(blue,red)
  7  face(1)
  8  face(2)
  9  face(3)
 10  succ(0,1)
 11  succ(1,2)
 12  succ(2,3)
 13  succ(3,4)
 14  succ(4,5)
 15  succ(5,6)
 16  succ(6,7)
 17  succ(7,8)
 18  succ(8,9)
 19  succ(9,10)
 20  plus(A,0,A) :- succ(A,B)
 21  plus(A,B2,C2) :- succ(B,B2) & plus(A,B,C) & succ(C,C2)
 22  reaches(8)
 23  reaches(9)
 24  reaches(10)
 25  init(control(red))
 26  init(score(red,0))
 27  init(score(blue,0))
 28  init(pot(0))
 29  legal(P,roll) :- true(control(P)) & ~true(rolling)
 30  legal(P,hold) :- true(control(P)) & ~true(rolling) & true(pot(T)) & distinct(T,0)
 31  legal(P,noop) :- player(P) & ~true(control(P))
 32  legal(P,noop) :- true(control(P)) & true(rolling)
 33  legal(random,noop) :- ~true(rolling)
 34  next(rolling) :- does(P,roll)
 35  legal(random,throw(N)) :- true(rolling) & face(N)
 36  sees(P,rolled(N)) :- player(P) & does(random,throw(N))
 37  busted :- does(random,throw(1))
 38  next(pot(0)) :- busted
 39  next(pot(U)) :- does(random,throw(N)) & distinct(N,1) & true(pot(T)) & plus(T,N,U)
 40  next(pot(T)) :- true(pot(T)) & does(P,roll)
 41  banked :- does(P,hold)
 42  sees(P,held) :- opponent(P,Q) & does(Q,hold)
 43  next(score(P,U)) :- does(P,hold) & true(score(P,S)) & true(pot(T)) & plus(S,T,U)
 44  next(score(P,S)) :- true(score(P,S)) & ~does(P,hold)
 45  next(pot(0)) :- banked
 46  next(control(Q)) :- true(control(P)) & opponent(P,Q) & busted
 47  next(control(Q)) :- true(control(P)) & opponent(P,Q) & banked
 48  next(control(P)) :- true(control(P)) & ~busted & ~banked
 49  won(P) :- true(control(P)) & true(score(P,S)) & true(pot(T)) & plus(S,T,U) & reaches(U)
 50  terminal :- won(P)
 51  goal(P,100) :- won(P)
 52  goal(P,0) :- opponent(P,Q) & won(Q)
 53  goal(P,0) :- player(P) & ~won(P) & opponent(P,Q) & ~won(Q)
 54  goal(random,0)
```
