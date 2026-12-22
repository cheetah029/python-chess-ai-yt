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

Two players, south and north, on a board of three columns and four rows; south moves first. Each starts with a chief, a runner, a leaper and a soldier: south has the runner, chief and leaper on its back row from left to right and the soldier in front of the leaper; north stands the same way, turned half round. A chief steps one square in any direction. A runner moves any distance along a row or a column over empty squares. A leaper jumps exactly two squares diagonally, over anything. A soldier steps one square straight forward; when it ends a move on the far row it becomes a captain, which steps one square in any direction. No piece may move onto a piece of its own side; moving onto an enemy piece captures it, and the captured piece goes into the captor's hand (a captain as a soldier). Instead of moving, a player may put a piece from their hand on any empty square, but never a soldier on their far row. Capturing the enemy chief wins. A player with no legal move on their turn loses. If the same position (the board, both hands and the player to move) occurs for the fourth time, the game is drawn.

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
 21  two(A,B) :- succ(A,M) & succ(M,B)
 22  two(A,B) :- succ(B,M) & succ(M,A)
 23  forward(south,Y,Y2) :- succ(Y,Y2)
 24  forward(north,Y,Y2) :- succ(Y2,Y)
 25  farrow(south,4)
 26  farrow(north,1)
 27  init(at(1,1,south,runner))
 28  init(at(2,1,south,chief))
 29  init(at(3,1,south,leaper))
 30  init(at(3,2,south,soldier))
 31  init(at(3,4,north,runner))
 32  init(at(2,4,north,chief))
 33  init(at(1,4,north,leaper))
 34  init(at(1,3,north,soldier))
 35  init(hand(south,runner,0))
 36  init(hand(south,leaper,0))
 37  init(hand(south,soldier,0))
 38  init(hand(north,runner,0))
 39  init(hand(north,leaper,0))
 40  init(hand(north,soldier,0))
 41  init(control(south))
 42  occupied(X,Y) :- true(at(X,Y,P,K))
 43  own(P,X,Y) :- true(at(X,Y,P,K))
 44  kingstep(X,Y,X2,Y2) :- square(X,Y) & near(X,X2) & near(Y,Y2) & square(X2,Y2)
 45  kingstep(X,Y,X2,Y) :- square(X,Y) & near(X,X2) & square(X2,Y)
 46  kingstep(X,Y,X,Y2) :- square(X,Y) & near(Y,Y2) & square(X,Y2)
 47  reach(P,chief,X,Y,X2,Y2) :- role(P) & kingstep(X,Y,X2,Y2)
 48  reach(P,captain,X,Y,X2,Y2) :- role(P) & kingstep(X,Y,X2,Y2)
 49  reach(P,soldier,X,Y,X,Y2) :- forward(P,Y,Y2) & square(X,Y2)
 50  reach(P,leaper,X,Y,X2,Y2) :- role(P) & two(X,X2) & two(Y,Y2) & square(X,Y) & square(X2,Y2)
 51  east(X,Y,X2) :- succ(X,X2) & square(X2,Y)
 52  east(X,Y,X3) :- east(X,Y,X2) & ~occupied(X2,Y) & succ(X2,X3) & square(X3,Y)
 53  west(X,Y,X2) :- succ(X2,X) & square(X2,Y)
 54  west(X,Y,X3) :- west(X,Y,X2) & ~occupied(X2,Y) & succ(X3,X2) & square(X3,Y)
 55  up(X,Y,Y2) :- succ(Y,Y2) & square(X,Y2)
 56  up(X,Y,Y3) :- up(X,Y,Y2) & ~occupied(X,Y2) & succ(Y2,Y3) & square(X,Y3)
 57  down(X,Y,Y2) :- succ(Y2,Y) & square(X,Y2)
 58  down(X,Y,Y3) :- down(X,Y,Y2) & ~occupied(X,Y2) & succ(Y3,Y2) & square(X,Y3)
 59  reach(P,runner,X,Y,X2,Y) :- role(P) & east(X,Y,X2)
 60  reach(P,runner,X,Y,X2,Y) :- role(P) & west(X,Y,X2)
 61  reach(P,runner,X,Y,X,Y2) :- role(P) & up(X,Y,Y2)
 62  reach(P,runner,X,Y,X,Y2) :- role(P) & down(X,Y,Y2)
 63  legal(P,move(X,Y,X2,Y2)) :- true(control(P)) & true(at(X,Y,P,K)) & reach(P,K,X,Y,X2,Y2) & ~own(P,X2,Y2)
 64  vacated(X,Y) :- does(P,move(X,Y,X2,Y2))
 65  vacated(X2,Y2) :- does(P,move(X,Y,X2,Y2))
 66  promotes(P,X,Y,X2,Y2) :- does(P,move(X,Y,X2,Y2)) & true(at(X,Y,P,soldier)) & farrow(P,Y2)
 67  next(at(X2,Y2,P,K)) :- does(P,move(X,Y,X2,Y2)) & true(at(X,Y,P,K)) & ~promotes(P,X,Y,X2,Y2)
 68  next(at(X2,Y2,P,captain)) :- promotes(P,X,Y,X2,Y2)
 69  next(at(X,Y,P,K)) :- true(at(X,Y,P,K)) & ~vacated(X,Y)
 70  taken(P,K) :- does(P,move(X,Y,X2,Y2)) & opponent(P,Q) & true(at(X2,Y2,Q,K))
 71  base(runner,runner)
 72  base(leaper,leaper)
 73  base(soldier,soldier)
 74  base(captain,soldier)
 75  count(0,1)
 76  count(1,2)
 77  count(2,3)
 78  gains(P,B) :- taken(P,K) & base(K,B)
 79  legal(P,drop(K,X,Y)) :- true(control(P)) & true(hand(P,K,N)) & distinct(N,0) & square(X,Y) & ~occupied(X,Y) & ~barred(P,K,Y)
 80  barred(P,soldier,Y) :- farrow(P,Y)
 81  next(at(X,Y,P,K)) :- does(P,drop(K,X,Y))
 82  next(hand(P,B,M)) :- gains(P,B) & true(hand(P,B,N)) & count(N,M)
 83  next(hand(P,K,M)) :- does(P,drop(K,X,Y)) & true(hand(P,K,N)) & count(M,N)
 84  handchange(P,B) :- gains(P,B)
 85  handchange(P,K) :- does(P,drop(K,X,Y))
 86  next(hand(P,K,N)) :- true(hand(P,K,N)) & ~handchange(P,K)
 87  legal(P,noop) :- opponent(P,Q) & true(control(Q))
 88  next(control(Q)) :- true(control(P)) & opponent(P,Q)
 89  code(south,chief,sc)
 90  code(south,runner,sr)
 91  code(south,leaper,sl)
 92  code(south,soldier,ss)
 93  code(south,captain,sk)
 94  code(north,chief,nc)
 95  code(north,runner,nr)
 96  code(north,leaper,nl)
 97  code(north,soldier,ns)
 98  code(north,captain,nk)
 99  sq(X,Y,C) :- true(at(X,Y,P,K)) & code(P,K,C)
100  sq(X,Y,e) :- square(X,Y) & ~occupied(X,Y)
101  position(pos(A,B,C,D,E,F,G,H,I,J,K,L,R1,L1,S1,R2,L2,S2,P)) :- sq(1,1,A) & sq(2,1,B) & sq(3,1,C) & sq(1,2,D) & sq(2,2,E) & sq(3,2,F) & sq(1,3,G) & sq(2,3,H) & sq(3,3,I) & sq(1,4,J) & sq(2,4,K) & sq(3,4,L) & true(hand(south,runner,R1)) & true(hand(south,leaper,L1)) & true(hand(south,soldier,S1)) & true(hand(north,runner,R2)) & true(hand(north,leaper,L2)) & true(hand(north,soldier,S2)) & true(control(P))
102  recorded(S) :- true(seen(S,N))
103  next(seen(S,1)) :- position(S) & ~recorded(S)
104  next(seen(S,M)) :- position(S) & true(seen(S,N)) & count(N,M)
105  next(seen(S,N)) :- true(seen(S,N)) & ~position(S)
106  repeated :- position(S) & true(seen(S,3))
107  chiefless(P) :- role(P) & ~true(at(X,Y,P,chief))
108  canmove(P) :- true(at(X,Y,P,K)) & reach(P,K,X,Y,X2,Y2) & ~own(P,X2,Y2)
109  canmove(P) :- true(hand(P,K,N)) & distinct(N,0) & square(X,Y) & ~occupied(X,Y) & ~barred(P,K,Y)
110  stuck(P) :- true(control(P)) & ~canmove(P)
111  lost(P) :- chiefless(P)
112  lost(P) :- stuck(P)
113  decided :- lost(P)
114  terminal :- decided
115  terminal :- repeated
116  goal(P,0) :- lost(P)
117  goal(P,100) :- opponent(P,Q) & lost(Q)
118  goal(P,50) :- role(P) & repeated & ~decided
```

## Comparison P1

A has 16 groups, B has 16.

COMMON to A and B:
- C1: statements 0, 1, 21, 22, 23, 24, 44, 45, 46
- C2: statements 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 51, 52, 53, 54, 55, 56, 57, 58
- C3: statements 16, 17, 18
- C4: statements 19, 20
- C5: statements 25, 26
- C6: statements 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41
- C7: statements 42, 79, 80, 81, 83, 85
- C8: statements 43, 47, 48, 49, 50, 59, 60, 61, 62, 63, 66, 67, 70
- C9: statements 64, 65
- C10: statements 68, 69
- C11: statements 71, 72, 73, 74, 78
- C12: statements 75, 76, 77, 101, 102, 103, 104, 105
- C13: statements 89, 90, 91, 92, 93, 94, 95, 96, 97, 98

Only in A:
- A1: statements 2, 3, 87, 88, 108, 109
- A2: statements 82, 84, 86, 99, 100
- A3: statements 106, 107, 110, 111, 112, 113, 114, 115, 116, 117, 118
- in A, listed apart as shared by several groups (each also in at most one group above): statements 19, 20, 43, 44, 45, 46, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 63, 64, 65, 66, 67, 70, 79, 80, 81, 83, 84, 85, 101, 107, 109, 115, 117, 118

Only in B:
- B1: statements 2, 3, 106, 107, 110, 111, 112, 113, 114, 115, 116, 117, 118
- B2: statements 82, 84, 86
- B3: statements 87, 88, 99, 100, 108, 109
- in B, listed apart as shared by several groups (each also in at most one group above): statements 2, 3, 4, 5, 8, 10, 11, 19, 20, 43, 44, 45, 46, 51, 52, 53, 54, 55, 56, 57, 58, 63, 64, 65, 66, 67, 70, 79, 80, 81, 83, 84, 85, 101, 107, 115, 118

