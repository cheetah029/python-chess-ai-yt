# tricks_mini -- statements to label

## The rules of play

Three players, north, east and west, sit in that order. The deck has nine cards: clubs, hearts and spades, each of rank 1, 2 and 3; hearts are trumps. Chance deals the cards one at a time to north, east, west, and round again, three each, and each player sees only their own cards. North leads the first trick. In a trick each player in turn, starting with the leader, plays a card, which everyone sees. A player must play a card of the suit led if they have one. The highest heart wins the trick; if no heart was played, the highest card of the suit led wins. The winner of a trick leads the next. After three tricks the game ends, and each player scores by the tricks they won: none 0, one 33, two 67, three 100.

## The statements, numbered as on the sheet

`~` is "not", `&` is "and", and `true(...)` reads the current position, `does(...)` the move being played, and `next(...)` what holds after it. Capitalised words are variables.

```
  0  role(north)
  1  role(east)
  2  role(west)
  3  role(random)
  4  player(north)
  5  player(east)
  6  player(west)
  7  seat(north,east)
  8  seat(east,west)
  9  seat(west,north)
 10  suit(clubs)
 11  suit(hearts)
 12  suit(spades)
 13  rank(1)
 14  rank(2)
 15  rank(3)
 16  card(S,R) :- suit(S) & rank(R)
 17  higher(2,1)
 18  higher(3,1)
 19  higher(3,2)
 20  init(todeal(9))
 21  recipient(9,north)
 22  recipient(8,east)
 23  recipient(7,west)
 24  recipient(6,north)
 25  recipient(5,east)
 26  recipient(4,west)
 27  recipient(3,north)
 28  recipient(2,east)
 29  recipient(1,west)
 30  fewer(9,8)
 31  fewer(8,7)
 32  fewer(7,6)
 33  fewer(6,5)
 34  fewer(5,4)
 35  fewer(4,3)
 36  fewer(3,2)
 37  fewer(2,1)
 38  dealing :- true(todeal(N))
 39  dealt(S,R) :- true(hand(P,S,R))
 40  legal(random,deal(S,R)) :- dealing & card(S,R) & ~dealt(S,R)
 41  legal(P,noop) :- player(P) & dealing
 42  next(hand(P,S,R)) :- does(random,deal(S,R)) & true(todeal(N)) & recipient(N,P)
 43  next(todeal(M)) :- true(todeal(N)) & fewer(N,M)
 44  sees(P,dealt(S,R)) :- does(random,deal(S,R)) & true(todeal(N)) & recipient(N,P)
 45  legal(random,noop) :- ~dealing
 46  legal(P,noop) :- player(P) & ~dealing & ~true(control(P))
 47  next(control(north)) :- true(todeal(1))
 48  next(leader(north)) :- true(todeal(1))
 49  next(hand(P,S,R)) :- true(hand(P,S,R)) & ~does(P,play(S,R))
 50  next(played(P,S,R)) :- does(P,play(S,R)) & ~complete
 51  next(played(P,S,R)) :- true(played(P,S,R)) & ~complete
 52  next(control(Q)) :- true(control(P)) & seat(P,Q) & ~complete
 53  next(leader(L)) :- true(leader(L)) & ~complete
 54  sees(P,played(Q,S,R)) :- player(P) & does(Q,play(S,R))
 55  ledsome :- true(led(S))
 56  holds(P,S) :- true(hand(P,S,R))
 57  legal(P,play(S,R)) :- true(control(P)) & true(hand(P,S,R)) & ~ledsome
 58  legal(P,play(S,R)) :- true(control(P)) & true(hand(P,S,R)) & true(led(S))
 59  legal(P,play(S,R)) :- true(control(P)) & true(hand(P,S,R)) & true(led(L)) & ~holds(P,L)
 60  next(led(S)) :- does(P,play(S,R)) & ~ledsome
 61  next(led(S)) :- true(led(S)) & ~complete
 62  complete :- true(control(P)) & seat(P,Q) & true(leader(Q)) & ~dealing
 63  inplay(P,S,R) :- true(played(P,S,R))
 64  inplay(P,S,R) :- does(P,play(S,R))
 65  beaten(P) :- inplay(P,S,R) & inplay(Q,S,R2) & higher(R2,R)
 66  beaten(P) :- inplay(P,S,R) & distinct(S,hearts) & inplay(Q,hearts,R2)
 67  beaten(P) :- inplay(P,S,R) & true(led(L)) & distinct(S,L) & distinct(S,hearts)
 68  winner(P) :- complete & inplay(P,S,R) & ~beaten(P)
 69  next(control(W)) :- winner(W)
 70  next(leader(W)) :- winner(W)
 71  init(won(north,0))
 72  init(won(east,0))
 73  init(won(west,0))
 74  succ(0,1)
 75  succ(1,2)
 76  succ(2,3)
 77  next(won(P,M)) :- winner(P) & true(won(P,N)) & succ(N,M)
 78  next(won(P,N)) :- true(won(P,N)) & ~winner(P)
 79  cardsleft :- true(hand(P,S,R))
 80  terminal :- ~dealing & ~cardsleft
 81  share(0,0)
 82  share(1,33)
 83  share(2,67)
 84  share(3,100)
 85  goal(P,V) :- true(won(P,N)) & share(N,V)
 86  goal(random,0)
```
