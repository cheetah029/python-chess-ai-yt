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

Two players, red and blue, each race three checkers along a track of twelve points, in opposite directions; all start off the track, and red plays first. On a turn chance rolls two dice, each 1, 2 or 3, and both players see them. The player plays the dice one at a time, in either order, each moving one checker forward by its number (a checker off the track enters by counting from the start). A checker may not land on a point with two or more enemy checkers; landing on a point with exactly one enemy checker sends that checker back to its start. Once all of a player's checkers are on their last three points or borne off, the player may bear a checker off with the exact number, or with a larger number if no checker of theirs is further back. A player must play both dice if they can; if only one can be played, and either could be, they must play the larger. A die that cannot be played is lost. The first player to bear off all three checkers wins.

## The statements

```
  0  role(red)
  1  role(blue)
  2  role(random)
  3  player(red)
  4  player(blue)
  5  opponent(red,blue)
  6  opponent(blue,red)
  7  succ(0,1)
  8  succ(1,2)
  9  succ(2,3)
 10  succ(3,4)
 11  succ(4,5)
 12  succ(5,6)
 13  succ(6,7)
 14  succ(7,8)
 15  succ(8,9)
 16  succ(9,10)
 17  succ(10,11)
 18  succ(11,12)
 19  succ(12,13)
 20  lower(K,I) :- succ(K,I)
 21  lower(K,I) :- succ(K,M) & lower(M,I)
 22  board(1)
 23  board(2)
 24  board(3)
 25  board(4)
 26  board(5)
 27  board(6)
 28  board(7)
 29  board(8)
 30  board(9)
 31  board(10)
 32  board(11)
 33  board(12)
 34  facing(1,12)
 35  facing(2,11)
 36  facing(3,10)
 37  facing(4,9)
 38  facing(5,8)
 39  facing(6,7)
 40  facing(7,6)
 41  facing(8,5)
 42  facing(9,4)
 43  facing(10,3)
 44  facing(11,2)
 45  facing(12,1)
 46  homept(10)
 47  homept(11)
 48  homept(12)
 49  outside(K) :- lower(K,10)
 50  face(1)
 51  face(2)
 52  face(3)
 53  bigger(2,1)
 54  bigger(3,1)
 55  bigger(3,2)
 56  to(I,1,J) :- succ(I,J)
 57  to(I,2,J) :- succ(I,K) & succ(K,J)
 58  to(I,3,J) :- succ(I,K) & succ(K,M) & succ(M,J)
 59  init(cnt(red,0,3))
 60  init(cnt(red,1,0))
 61  init(cnt(red,2,0))
 62  init(cnt(red,3,0))
 63  init(cnt(red,4,0))
 64  init(cnt(red,5,0))
 65  init(cnt(red,6,0))
 66  init(cnt(red,7,0))
 67  init(cnt(red,8,0))
 68  init(cnt(red,9,0))
 69  init(cnt(red,10,0))
 70  init(cnt(red,11,0))
 71  init(cnt(red,12,0))
 72  init(cnt(red,13,0))
 73  init(cnt(blue,0,3))
 74  init(cnt(blue,1,0))
 75  init(cnt(blue,2,0))
 76  init(cnt(blue,3,0))
 77  init(cnt(blue,4,0))
 78  init(cnt(blue,5,0))
 79  init(cnt(blue,6,0))
 80  init(cnt(blue,7,0))
 81  init(cnt(blue,8,0))
 82  init(cnt(blue,9,0))
 83  init(cnt(blue,10,0))
 84  init(cnt(blue,11,0))
 85  init(cnt(blue,12,0))
 86  init(cnt(blue,13,0))
 87  init(control(red))
 88  dicein :- true(slot(S,D))
 89  legal(random,roll(A,B)) :- ~dicein & face(A) & face(B)
 90  legal(random,noop) :- dicein
 91  legal(P,noop) :- player(P) & ~true(control(P))
 92  legal(P,noop) :- true(control(P)) & ~dicein
 93  next(slot(a,A)) :- does(random,roll(A,B))
 94  next(slot(b,B)) :- does(random,roll(A,B))
 95  sees(P,rolled(A,B)) :- player(P) & does(random,roll(A,B))
 96  occ(P,I) :- true(cnt(P,I,N)) & distinct(N,0) & distinct(I,13)
 97  twoplus(P,I) :- true(cnt(P,I,2))
 98  twoplus(P,I) :- true(cnt(P,I,3))
 99  blocked(P,J) :- facing(J,K) & opponent(P,Q) & twoplus(Q,K)
100  away(P) :- occ(P,K) & outside(K)
101  allhome(P) :- player(P) & ~away(P)
102  backer(P,I) :- occ(P,K) & lower(K,I)
103  exact(I,D) :- to(I,D,13)
104  over(I,D) :- face(D) & to(I,E,13) & bigger(D,E)
105  lands(I,D,J) :- to(I,D,J)
106  lands(I,D,13) :- over(I,D)
107  valid(P,I,D) :- occ(P,I) & to(I,D,J) & board(J) & ~blocked(P,J)
108  valid(P,I,D) :- occ(P,I) & exact(I,D) & allhome(P)
109  valid(P,I,D) :- occ(P,I) & over(I,D) & allhome(P) & ~backer(P,I)
110  oa(P,I1,D1,I2) :- occ(P,I1) & face(D1) & occ(P,I2) & distinct(I2,I1)
111  oa(P,I1,D1,I1) :- twoplus(P,I1) & face(D1)
112  oa(P,I1,D1,J1) :- occ(P,I1) & to(I1,D1,J1) & board(J1)
113  stray(P,I1) :- occ(P,I1) & occ(P,K) & outside(K) & distinct(K,I1)
114  ha(P,I1,D1) :- allhome(P) & occ(P,I1) & face(D1)
115  ha(P,I1,D1) :- true(cnt(P,I1,1)) & to(I1,D1,J1) & homept(J1) & ~stray(P,I1)
116  ba(P,I1,D1,I2) :- oa(P,I1,D1,K) & lower(K,I2)
117  va(P,I1,D1,I2,D2) :- oa(P,I1,D1,I2) & to(I2,D2,J2) & board(J2) & ~blocked(P,J2)
118  va(P,I1,D1,I2,D2) :- oa(P,I1,D1,I2) & exact(I2,D2) & ha(P,I1,D1)
119  va(P,I1,D1,I2,D2) :- oa(P,I1,D1,I2) & over(I2,D2) & ha(P,I1,D1) & ~ba(P,I1,D1,I2)
120  both :- true(slot(a,A)) & true(slot(b,B))
121  oneleft :- dicein & ~both
122  sequel(P,I,D) :- true(slot(S,D)) & true(slot(T,E)) & distinct(S,T) & valid(P,I,D) & va(P,I,D,I2,E)
123  canboth(P) :- sequel(P,I,D)
124  biggerplay(P,D) :- true(slot(S,D)) & true(slot(T,E)) & bigger(E,D) & valid(P,I,E)
125  anyvalid(P) :- true(slot(S,D)) & valid(P,I,D)
126  legal(P,move(I,D)) :- true(control(P)) & both & sequel(P,I,D)
127  legal(P,move(I,D)) :- true(control(P)) & both & ~canboth(P) & true(slot(S,D)) & valid(P,I,D) & ~biggerplay(P,D)
128  legal(P,move(I,D)) :- true(control(P)) & oneleft & true(slot(S,D)) & valid(P,I,D)
129  legal(P,pass) :- true(control(P)) & dicein & ~anyvalid(P)
130  spend(a) :- does(P,move(I,D)) & true(slot(a,D))
131  spend(b) :- does(P,move(I,D)) & true(slot(b,D)) & ~true(slot(a,D))
132  endturn :- does(P,pass)
133  endturn :- does(P,move(I,D)) & oneleft
134  next(slot(S,D)) :- true(slot(S,D)) & ~spend(S) & ~endturn
135  next(control(Q)) :- true(control(P)) & opponent(P,Q) & endturn
136  next(control(P)) :- true(control(P)) & ~endturn
137  next(cnt(P,I,M)) :- does(P,move(I,D)) & true(cnt(P,I,N)) & succ(M,N)
138  next(cnt(P,J,M)) :- does(P,move(I,D)) & lands(I,D,J) & true(cnt(P,J,N)) & succ(N,M)
139  hits(Q,K) :- does(P,move(I,D)) & to(I,D,J) & facing(J,K) & opponent(P,Q) & true(cnt(Q,K,1))
140  next(cnt(Q,K,0)) :- hits(Q,K)
141  next(cnt(Q,0,M)) :- hits(Q,K) & true(cnt(Q,0,N)) & succ(N,M)
142  changed(P,I) :- does(P,move(I,D))
143  changed(P,J) :- does(P,move(I,D)) & lands(I,D,J)
144  changed(Q,K) :- hits(Q,K)
145  changed(Q,0) :- hits(Q,K)
146  next(cnt(P,I,N)) :- true(cnt(P,I,N)) & ~changed(P,I)
147  home(P) :- true(cnt(P,13,3))
148  terminal :- home(P)
149  goal(P,100) :- home(P)
150  goal(P,0) :- opponent(P,Q) & home(Q)
151  goal(P,0) :- player(P) & ~home(P) & opponent(P,Q) & ~home(Q)
152  goal(random,0)
```

## Comparison P1

A has 14 groups, B has 17.

COMMON to A and B:
- C1: statements 0, 1, 2
- C2: statements 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 99
- C3: statements 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45
- C4: statements 56, 57, 58, 105, 106, 107, 108, 109, 120, 121, 122, 123, 124, 126, 127, 128, 130, 131, 133, 137, 138, 139, 142, 143
- C5: statements 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86, 87
- C6: statements 125, 129, 132
- C7: statements 135, 136

Only in A:
- A1: statements 3, 4
- A2: statements 5, 6, 147, 148, 149, 150, 151, 152
- A3: statements 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 141
- A4: statements 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 96, 97, 98, 100, 101, 102, 103, 104, 110, 111, 112, 113, 114, 115, 116, 117, 118, 119
- A5: statements 88, 90, 91, 92
- A6: statements 89, 93, 94, 95, 134
- A7: statements 140, 144, 145, 146
- in A, listed apart as shared by several groups (each also in at most one group above): statements 49, 93, 94, 95, 97, 98, 101, 102, 103, 104, 106, 107, 110, 112, 115, 116, 117, 118, 119, 122, 123, 125, 130, 131, 133, 137, 138, 139, 141, 142, 143, 146

Only in B:
- B1: statements 3, 4, 49, 100, 101
- B2: statements 5, 6, 149, 150, 151, 152
- B3: statements 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 103
- B4: statements 46, 47, 48
- B5: statements 50, 51, 52, 53, 54, 55, 102, 104, 110, 111, 112, 113, 114, 115, 116
- B6: statements 88, 117, 118, 119, 134
- B7: statements 89, 93, 94, 95
- B8: statements 90, 91, 92
- B9: statements 96, 97, 98, 140, 141, 144, 145, 146
- B10: statements 147, 148
- in B, listed apart as shared by several groups (each also in at most one group above): statements 49, 93, 94, 95, 96, 97, 98, 100, 101, 102, 104, 106, 108, 109, 110, 112, 115, 116, 117, 118, 119, 130, 131, 133, 137, 138, 139, 141, 142, 143, 146, 147

