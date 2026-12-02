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

A 4x4 board. Four geese start on the bottom row and the fox near the top; the geese move first. The geese player moves one goose one square up or sideways onto an empty square. The fox steps one square up, down, left or right onto an empty square, or jumps over an adjacent goose onto the empty square beyond, capturing it. The fox wins by capturing two geese, or by lasting 20 turns. A side with no legal move on its turn loses.

## The statements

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
 50  succ(2,3)
 51  succ(3,4)
 52  succ(4,5)
 53  succ(5,6)
 54  succ(6,7)
 55  succ(7,8)
 56  succ(8,9)
 57  succ(9,10)
 58  succ(10,11)
 59  succ(11,12)
 60  succ(12,13)
 61  succ(13,14)
 62  succ(14,15)
 63  succ(15,16)
 64  succ(16,17)
 65  succ(17,18)
 66  succ(18,19)
 67  succ(19,20)
 68  next(tick(N2)) :- true(tick(N)) & succ(N,N2)
 69  mobile(geese) :- glide(X,Y,X2,Y2)
 70  mobile(fox) :- stride(X,Y,X2,Y2)
 71  mobile(fox) :- leap(X,Y,X2,Y2)
 72  stuck(P) :- true(control(P)) & ~mobile(P)
 73  foxwins :- true(lost(2))
 74  foxwins :- stuck(geese)
 75  foxwins :- true(tick(20)) & ~stuck(fox)
 76  geesewin :- stuck(fox)
 77  terminal :- foxwins
 78  terminal :- geesewin
 79  goal(fox,100) :- foxwins
 80  goal(geese,0) :- foxwins
 81  goal(geese,100) :- geesewin
 82  goal(fox,0) :- geesewin
 83  init(goose(1,1))
 84  init(goose(2,1))
 85  init(goose(3,1))
 86  init(goose(4,1))
 87  init(fox(3,4))
 88  init(lost(0))
 89  init(control(geese))
 90  init(tick(0))
```

## Comparison P1

A has 10 groups, B has 31.

COMMON to A and B:
- C1: statements 0, 1

Only in A:
- A1: statements 2, 3, 4, 5, 6, 7, 8, 15, 16, 17, 18, 19, 20, 21, 22, 25, 26, 27, 39
- A2: statements 9, 10, 11, 12, 13, 14, 19, 20, 27
- A3: statements 23, 24, 25, 28, 30, 31, 32, 35, 37, 39, 40, 83, 84, 85, 86
- A4: statements 24, 29, 30, 31, 33, 34, 35, 36, 37, 38, 39, 40, 41, 44, 45, 87
- A5: statements 41, 42, 43, 73, 88
- A6: statements 42, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68
- A7: statements 43, 68, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 90
- A8: statements 46, 47, 89
- A9: statements 69, 70, 71, 72

Only in B:
- B1: statements 2, 3, 4, 5
- B2: statements 6
- B3: statements 7
- B4: statements 8
- B5: statements 9, 10, 11, 12, 13, 14
- B6: statements 15, 16, 17, 18
- B7: statements 19, 20
- B8: statements 21, 22
- B9: statements 23
- B10: statements 24
- B11: statements 25
- B12: statements 26, 27
- B13: statements 28
- B14: statements 29, 34, 38, 44, 45
- B15: statements 32
- B16: statements 33
- B17: statements 36
- B18: statements 37
- B19: statements 42, 43
- B20: statements 46, 47
- B21: statements 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67
- B22: statements 68
- B23: statements 69, 70, 71
- B24: statements 72
- B25: statements 73
- B26: statements 74, 75
- B27: statements 76
- B28: statements 77, 78
- B29: statements 79, 80, 81, 82
- B30: statements 83, 84, 85, 86, 87, 88, 89, 90
- in B, listed apart as shared by several groups (each also in at most one group above): statements 19, 20, 21, 22, 24, 25, 26, 27, 30, 31, 35, 37, 39, 40, 41, 42, 68, 73, 74

