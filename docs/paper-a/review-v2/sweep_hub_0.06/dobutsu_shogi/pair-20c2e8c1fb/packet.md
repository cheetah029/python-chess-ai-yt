You are comparing two ways of dividing the statements of a game
description into RULES -- the parts of a game a player would name when
explaining it (how a piece moves, how a capture works, when the game
ends, who wins). Each comparison below shows two groupings of the same
statements, A and B, produced automatically. Groups that A and B share
are listed once as COMMON; then the groups found only in A, and only in
B. A statement may sit in several groups; statements in no group are
listed as ungrouped.

For EVERY comparison, decide which grouping divides the game into its
rules better, and is easier to read: "A", "B" or "tie". Then give a
one-line reason (at most 20 words) for each group found only in A or only
in B, saying whether that difference helps or hurts. If a side has more
than 12 such groups, comment on the 12 that matter
most and say how many you skipped. Judge each comparison on its own; do
not guess how the groupings were made.

Answer from this text alone: do not read files, search, or run tools,
except to write your answer where the instructions you were given say.
Your answer is ONE JSON object and nothing else, of this shape:

{"comparisons": {"P1": {"verdict": "A", "reason": "<= 30 words",
                         "differences": [{"group": "A3", "reason": "..."},
                                         {"group": "B1", "reason": "..."}],
                         "skipped": 0},
                  "P2": {...}}}


## The game

Two players, south and north, on a board of three columns and four rows; south moves first. Each starts with a lion, a giraffe, an elephant and a chick: south has the elephant, lion and giraffe on its back row from left to right and the chick in front of the lion; north stands the same way, turned half round. A lion steps one square in any direction; a giraffe one square along a row or a column; an elephant one square diagonally; a chick one square straight forward. A chick that moves onto the far row becomes a hen, which steps one square along a row or a column or diagonally forward. No piece may move onto a piece of its own side; moving onto an enemy piece captures it, and the captured piece goes into the captor's hand (a hen as a chick). Instead of moving, a player may put a piece from their hand on any empty square. Capturing the enemy lion wins. A lion that reaches the far row and is not captured on the reply wins. A player with no legal move on their turn loses. If the same position (the board, both hands and the player to move) occurs for the third time, the game is drawn.

## The statements

```
  0  role(south)
  1  role(north)
  2  opponent(south,north)
  3  opponent(north,south)
  4  square(1,1)
  5  square(2,1)
  6  square(3,1)
  7  square(1,2)
  8  square(2,2)
  9  square(3,2)
 10  square(1,3)
 11  square(2,3)
 12  square(3,3)
 13  square(1,4)
 14  square(2,4)
 15  square(3,4)
 16  succ(1,2)
 17  succ(2,3)
 18  succ(3,4)
 19  near(A,B) :- succ(A,B)
 20  near(A,B) :- succ(B,A)
 21  forward(south,Y,Y2) :- succ(Y,Y2)
 22  forward(north,Y,Y2) :- succ(Y2,Y)
 23  farrow(south,4)
 24  farrow(north,1)
 25  init(at(1,1,south,elephant))
 26  init(at(2,1,south,lion))
 27  init(at(3,1,south,giraffe))
 28  init(at(2,2,south,chick))
 29  init(at(3,4,north,elephant))
 30  init(at(2,4,north,lion))
 31  init(at(1,4,north,giraffe))
 32  init(at(2,3,north,chick))
 33  init(hand(south,giraffe,0))
 34  init(hand(south,elephant,0))
 35  init(hand(south,chick,0))
 36  init(hand(north,giraffe,0))
 37  init(hand(north,elephant,0))
 38  init(hand(north,chick,0))
 39  init(control(south))
 40  occupied(X,Y) :- true(at(X,Y,P,K))
 41  own(P,X,Y) :- true(at(X,Y,P,K))
 42  orthstep(X,Y,X2,Y) :- square(X,Y) & near(X,X2) & square(X2,Y)
 43  orthstep(X,Y,X,Y2) :- square(X,Y) & near(Y,Y2) & square(X,Y2)
 44  diagstep(X,Y,X2,Y2) :- square(X,Y) & near(X,X2) & near(Y,Y2) & square(X2,Y2)
 45  reach(P,lion,X,Y,X2,Y2) :- role(P) & orthstep(X,Y,X2,Y2)
 46  reach(P,lion,X,Y,X2,Y2) :- role(P) & diagstep(X,Y,X2,Y2)
 47  reach(P,giraffe,X,Y,X2,Y2) :- role(P) & orthstep(X,Y,X2,Y2)
 48  reach(P,elephant,X,Y,X2,Y2) :- role(P) & diagstep(X,Y,X2,Y2)
 49  reach(P,chick,X,Y,X,Y2) :- forward(P,Y,Y2) & square(X,Y2)
 50  reach(P,hen,X,Y,X2,Y2) :- role(P) & orthstep(X,Y,X2,Y2)
 51  reach(P,hen,X,Y,X2,Y2) :- forward(P,Y,Y2) & near(X,X2) & square(X2,Y2) & square(X,Y)
 52  legal(P,move(X,Y,X2,Y2)) :- true(control(P)) & true(at(X,Y,P,K)) & reach(P,K,X,Y,X2,Y2) & ~own(P,X2,Y2)
 53  vacated(X,Y) :- does(P,move(X,Y,X2,Y2))
 54  vacated(X2,Y2) :- does(P,move(X,Y,X2,Y2))
 55  promotes(P,X,Y,X2,Y2) :- does(P,move(X,Y,X2,Y2)) & true(at(X,Y,P,chick)) & farrow(P,Y2)
 56  next(at(X2,Y2,P,K)) :- does(P,move(X,Y,X2,Y2)) & true(at(X,Y,P,K)) & ~promotes(P,X,Y,X2,Y2)
 57  next(at(X2,Y2,P,hen)) :- promotes(P,X,Y,X2,Y2)
 58  next(at(X,Y,P,K)) :- true(at(X,Y,P,K)) & ~vacated(X,Y)
 59  taken(P,K) :- does(P,move(X,Y,X2,Y2)) & opponent(P,Q) & true(at(X2,Y2,Q,K))
 60  base(giraffe,giraffe)
 61  base(elephant,elephant)
 62  base(chick,chick)
 63  base(hen,chick)
 64  count(0,1)
 65  count(1,2)
 66  count(2,3)
 67  gains(P,B) :- taken(P,K) & base(K,B)
 68  legal(P,drop(K,X,Y)) :- true(control(P)) & true(hand(P,K,N)) & distinct(N,0) & square(X,Y) & ~occupied(X,Y)
 69  next(at(X,Y,P,K)) :- does(P,drop(K,X,Y))
 70  next(hand(P,B,M)) :- gains(P,B) & true(hand(P,B,N)) & count(N,M)
 71  next(hand(P,K,M)) :- does(P,drop(K,X,Y)) & true(hand(P,K,N)) & count(M,N)
 72  handchange(P,B) :- gains(P,B)
 73  handchange(P,K) :- does(P,drop(K,X,Y))
 74  next(hand(P,K,N)) :- true(hand(P,K,N)) & ~handchange(P,K)
 75  legal(P,noop) :- opponent(P,Q) & true(control(Q))
 76  next(control(Q)) :- true(control(P)) & opponent(P,Q)
 77  code(south,lion,sl)
 78  code(south,giraffe,sg)
 79  code(south,elephant,se)
 80  code(south,chick,sc)
 81  code(south,hen,sh)
 82  code(north,lion,nl)
 83  code(north,giraffe,ng)
 84  code(north,elephant,ne)
 85  code(north,chick,nc)
 86  code(north,hen,nh)
 87  sq(X,Y,C) :- true(at(X,Y,P,K)) & code(P,K,C)
 88  sq(X,Y,e) :- square(X,Y) & ~occupied(X,Y)
 89  position(pos(A,B,C,D,E,F,G,H,I,J,K,L,O1,D1,P1,O2,D2,P2,P)) :- sq(1,1,A) & sq(2,1,B) & sq(3,1,C) & sq(1,2,D) & sq(2,2,E) & sq(3,2,F) & sq(1,3,G) & sq(2,3,H) & sq(3,3,I) & sq(1,4,J) & sq(2,4,K) & sq(3,4,L) & true(hand(south,giraffe,O1)) & true(hand(south,elephant,D1)) & true(hand(south,chick,P1)) & true(hand(north,giraffe,O2)) & true(hand(north,elephant,D2)) & true(hand(north,chick,P2)) & true(control(P))
 90  recorded(S) :- true(seen(S,N))
 91  next(seen(S,1)) :- position(S) & ~recorded(S)
 92  next(seen(S,2)) :- position(S) & true(seen(S,1))
 93  next(seen(S,N)) :- true(seen(S,N)) & ~position(S)
 94  repeated :- position(S) & true(seen(S,2))
 95  lionless(P) :- role(P) & ~true(at(X,Y,P,lion))
 96  tried(P) :- true(control(P)) & true(at(X,Y,P,lion)) & farrow(P,Y)
 97  canmove(P) :- true(at(X,Y,P,K)) & reach(P,K,X,Y,X2,Y2) & ~own(P,X2,Y2)
 98  canmove(P) :- true(hand(P,K,N)) & distinct(N,0) & square(X,Y) & ~occupied(X,Y)
 99  stuck(P) :- true(control(P)) & ~canmove(P) & ~tried(P)
100  lost(P) :- lionless(P)
101  lost(P) :- stuck(P)
102  lost(Q) :- tried(P) & opponent(P,Q)
103  decided :- lost(P)
104  terminal :- decided
105  terminal :- repeated
106  goal(P,0) :- lost(P)
107  goal(P,100) :- opponent(P,Q) & lost(Q)
108  goal(P,50) :- role(P) & repeated & ~decided
```

## Comparison P1

A has 17 groups, B has 17.

COMMON to A and B:
- C1: statements 0, 1, 21, 22, 42, 43, 44
- C2: statements 16, 17, 18
- C3: statements 19, 20
- C4: statements 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39
- C5: statements 40, 68, 69, 71, 73
- C6: statements 41, 45, 46, 47, 48, 49, 50, 51, 52, 55, 56, 59
- C7: statements 53, 54
- C8: statements 57, 58
- C9: statements 60, 61, 62, 63, 67
- C10: statements 64, 65, 66
- C11: statements 70, 72, 74
- C12: statements 77, 78, 79, 80, 81, 82, 83, 84, 85, 86

Only in A:
- A1: statements 2, 3, 75, 76
- A2: statements 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15
- A3: statements 23, 24, 96, 97, 98
- A4: statements 87, 88, 89, 90, 91, 92, 93
- A5: statements 94, 95, 99, 100, 101, 102, 103, 104, 105, 106, 107, 108
- in A, listed apart as shared by several groups (each also in at most one group above): statements 2, 3, 16, 17, 18, 19, 20, 21, 22, 40, 42, 43, 44, 49, 51, 52, 53, 54, 55, 56, 59, 68, 69, 71, 72, 73, 75, 88, 95, 96, 97, 98, 99, 105, 108

Only in B:
- B1: statements 2, 3, 94, 95, 99, 100, 101, 102, 103, 104, 105, 106, 107, 108
- B2: statements 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 87, 88
- B3: statements 23, 24
- B4: statements 75, 76, 96, 97, 98
- B5: statements 89, 90, 91, 92, 93
- in B, listed apart as shared by several groups (each also in at most one group above): statements 2, 3, 16, 17, 18, 19, 20, 21, 22, 23, 24, 41, 42, 43, 44, 49, 51, 52, 53, 54, 55, 56, 59, 68, 69, 71, 72, 73, 88, 89, 95, 98, 105, 108

