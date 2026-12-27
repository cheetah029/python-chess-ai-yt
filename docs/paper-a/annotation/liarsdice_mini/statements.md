# liarsdice_mini -- statements to label

## The rules of play

Two players, left and right, each have one die with faces 1, 2 and 3. Chance rolls both dice; each player sees only their own. Then they take turns, left first, bidding on the two dice together: "at least Q dice show F", with Q 1 or 2. Each bid must beat the last one: more dice, or as many dice and a higher face. The first move must be a bid; after that a player either raises or calls the last bid a lie. On a call both dice are shown: if the bid was true the bidder wins, otherwise the caller wins.

## The statements, numbered as on the sheet

`~` is "not", `&` is "and", and `true(...)` reads the current position, `does(...)` the move being played, and `next(...)` what holds after it. Capitalised words are variables.

```
  0  role(left)
  1  role(right)
  2  role(random)
  3  player(left)
  4  player(right)
  5  opponent(left,right)
  6  opponent(right,left)
  7  face(1)
  8  face(2)
  9  face(3)
 10  quantity(1)
 11  quantity(2)
 12  order(1,1,1)
 13  order(1,2,2)
 14  order(1,3,3)
 15  order(2,1,4)
 16  order(2,2,5)
 17  order(2,3,6)
 18  less(1,2)
 19  less(2,3)
 20  less(3,4)
 21  less(4,5)
 22  less(5,6)
 23  below(A,B) :- less(A,B)
 24  below(A,C) :- less(A,B) & below(B,C)
 25  init(rolling)
 26  legal(random,roll(A,B)) :- true(rolling) & face(A) & face(B)
 27  legal(P,noop) :- player(P) & true(rolling)
 28  legal(random,noop) :- ~true(rolling)
 29  next(die(left,A)) :- does(random,roll(A,B))
 30  next(die(right,B)) :- does(random,roll(A,B))
 31  next(die(P,F)) :- true(die(P,F))
 32  sees(left,mine(A)) :- does(random,roll(A,B))
 33  sees(right,mine(B)) :- does(random,roll(A,B))
 34  next(control(left)) :- true(rolling)
 35  bidmade :- true(last(Q,F,R))
 36  legal(P,bid(Q,F)) :- true(control(P)) & quantity(Q) & face(F) & ~bidmade
 37  legal(P,bid(Q,F)) :- true(control(P)) & true(last(Q2,F2,R)) & order(Q2,F2,K2) & order(Q,F,K) & below(K2,K)
 38  next(last(Q,F,P)) :- does(P,bid(Q,F))
 39  next(last(Q,F,R)) :- true(last(Q,F,R)) & ~bidding
 40  bidding :- does(P,bid(Q,F))
 41  sees(P,heard(Q,F)) :- opponent(P,R) & does(R,bid(Q,F))
 42  legal(P,call) :- true(control(P)) & true(last(Q,F,R))
 43  next(called(P)) :- does(P,call)
 44  sees(P,shown(F)) :- opponent(P,R) & does(Q,call) & true(die(R,F))
 45  sees(P,called) :- opponent(P,R) & does(R,call)
 46  legal(P,noop) :- opponent(P,R) & true(control(R))
 47  next(control(R)) :- true(control(P)) & opponent(P,R)
 48  count(F,2) :- true(die(left,F)) & true(die(right,F))
 49  count(F,1) :- true(die(left,F)) & true(die(right,G)) & distinct(F,G)
 50  count(F,1) :- true(die(left,G)) & true(die(right,F)) & distinct(F,G)
 51  honest :- true(last(1,F,R)) & count(F,N)
 52  honest :- true(last(2,F,R)) & count(F,2)
 53  terminal :- true(called(P))
 54  goal(P,100) :- true(called(C)) & true(last(Q,F,P)) & honest
 55  goal(P,0) :- true(called(P)) & honest
 56  goal(P,100) :- true(called(P)) & ~honest
 57  goal(P,0) :- true(called(C)) & true(last(Q,F,P)) & ~honest
 58  doubted :- true(called(C))
 59  goal(P,0) :- player(P) & ~doubted
 60  goal(random,0)
```
