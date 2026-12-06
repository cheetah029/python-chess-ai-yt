# othello4 -- groupings

File: `lgref/bench/games/othello4.gdl`. Line numbers are lines of that file.

- **lgref**: 8 groups, 0 statements in no group
- **lgref_v21_ra**: 10 groups, 0 statements in no group
- **lgref_v22**: 10 groups, 0 statements in no group

## Side by side

| line | statement | lgref | lgref_v21_ra | lgref_v22 |
|---|---|---|---|---|
| 21 | `role(black)` | G04 | G04 | G03 |
| 22 | `role(white)` | G04 | G04 | G03 |
| 25 | `index(1)` | G02 | G02 | G05 |
| 26 | `index(2)` | G02 | G02 | G05 |
| 27 | `index(3)` | G02 | G02 | G05 |
| 28 | `index(4)` | G02 | G02 | G05 |
| 29 | `succ(0,1)` | G01 | G00 | G00 |
| 30 | `succ(1,2)` | G01 | G00 | G00 |
| 31 | `succ(2,3)` | G01 | G00 | G00 |
| 32 | `succ(3,4)` | G01 | G00 | G00 |
| 33 | `succ(4,5)` | G01 | G00 | G00 |
| 34 | `succ(5,6)` | G01 | G00 | G00 |
| 35 | `succ(6,7)` | G01 | G00 | G00 |
| 36 | `succ(7,8)` | G01 | G00 | G00 |
| 37 | `succ(8,9)` | G01 | G00 | G00 |
| 38 | `succ(9,10)` | G01 | G00 | G00 |
| 39 | `succ(10,11)` | G01 | G00 | G00 |
| 40 | `succ(11,12)` | G01 | G00 | G00 |
| 41 | `succ(12,13)` | G01 | G00 | G00 |
| 42 | `succ(13,14)` | G01 | G00 | G00 |
| 43 | `succ(14,15)` | G01 | G00 | G00 |
| 44 | `succ(15,16)` | G01 | G00 | G00 |
| 45 | `delta(n,0,1)` | G03 | G03 | G02 |
| 46 | `delta(s,0,m)` | G03 | G03 | G02 |
| 47 | `delta(e,1,0)` | G03 | G03 | G02 |
| 48 | `delta(w,m,0)` | G03 | G03 | G02 |
| 49 | `delta(ne,1,1)` | G03 | G03 | G02 |
| 50 | `delta(nw,m,1)` | G03 | G03 | G02 |
| 51 | `delta(se,1,m)` | G03 | G03 | G02 |
| 52 | `delta(sw,m,m)` | G03 | G03 | G02 |
| 53 | `shift(A,0,A) :- index(A)` | G02 | G02 | G02 |
| 54 | `shift(A,1,B) :- succ(A,B) & index(B)` | G01, G02 | G02 | G02 |
| 55 | `shift(A,m,B) :- succ(B,A) & index(B)` | G01, G02 | G02 | G02 |
| 56 | `step(X,Y,D,X2,Y2) :- delta(D,DX,DY) & shift(X,DX,X2) & shift(Y,DY,Y2)` | G00, G03 | G03 | G01 |
| 57 | `opponent(black,white)` | G00 | G01 | G01 |
| 58 | `opponent(white,black)` | G00 | G01 | G01 |
| 61 | `occupied(X,Y) :- true(cell(X,Y,C))` | G02 | G02 | G05 |
| 62 | `empty(X,Y) :- index(X) & index(Y) & ~occupied(X,Y)` | G02 | G02 | G07 |
| 66 | `closes(P,X,Y,D) :- step(X,Y,D,X2,Y2) & true(cell(X2,Y2,P))` | G00 | G01 | G01 |
| 67 | `closes(P,X,Y,D) :- step(X,Y,D,X2,Y2) & opponent(P,Q) & true(cell(X2,Y2,Q)) & closes(P,X2,Y2,D)` | G00 | G01 | G01 |
| 68 | `flanks(P,X,Y,D) :- step(X,Y,D,X2,Y2) & opponent(P,Q) & true(cell(X2,Y2,Q)) & closes(P,X2,Y2,D)` | G00 | G01 | G07 |
| 69 | `placeable(P,X,Y) :- empty(X,Y) & flanks(P,X,Y,D)` | G00, G02 | G05 | G04 |
| 72 | `legal(P,place(X,Y)) :- true(control(P)) & placeable(P,X,Y)` | G00 | G05 | G04 |
| 73 | `next(cell(X,Y,P)) :- does(P,place(X,Y))` | G00, G05 | G07 | G04 |
| 76 | `flipped(P,X,Y,D,X2,Y2) :- step(X,Y,D,X2,Y2) & opponent(P,Q) & true(cell(X2,Y2,Q)) & closes(P,X2,Y2,D)` | G00 | G01 | G04 |
| 77 | `flipped(P,X,Y,D,X3,Y3) :- flipped(P,X,Y,D,X2,Y2) & step(X2,Y2,D,X3,Y3) & opponent(P,Q) & true(cell(X3,Y3,Q)) & closes(P,X3,Y3,D)` | G00 | G01 | G04 |
| 78 | `flips(A,B) :- does(P,place(X,Y)) & flipped(P,X,Y,D,A,B)` | G00, G05 | G07 | G04 |
| 79 | `next(cell(A,B,P)) :- does(P,place(X,Y)) & flips(A,B)` | G00, G05 | G07 | G04 |
| 80 | `next(cell(A,B,C)) :- true(cell(A,B,C)) & ~flips(A,B)` | G05 | G07 | G04 |
| 83 | `canplace(P) :- placeable(P,X,Y)` | G00 | G05 | G07 |
| 84 | `legal(P,pass) :- true(control(P)) & ~canplace(P)` | G00 | G05 | G08 |
| 85 | `legal(black,noop) :- true(control(white))` | G00 | G05 | G08 |
| 86 | `legal(white,noop) :- true(control(black))` | G00 | G05 | G08 |
| 87 | `next(control(white)) :- true(control(black))` | G06 | G08 | G09 |
| 88 | `next(control(black)) :- true(control(white))` | G06 | G08 | G09 |
| 91 | `after(X,Y,X2,Y) :- succ(X,X2) & index(X2) & index(Y)` | G01, G02 | G02 | G03 |
| 92 | `after(4,Y,1,Y2) :- succ(Y,Y2) & index(Y2)` | G01, G02 | G02 | G03 |
| 93 | `tally(P,1,1,1) :- true(cell(1,1,P))` | G04 | G04 | G03 |
| 94 | `tally(P,1,1,0) :- role(P) & ~true(cell(1,1,P))` | G04 | G04 | G03 |
| 95 | `tally(P,X2,Y2,M) :- after(X,Y,X2,Y2) & tally(P,X,Y,N) & true(cell(X2,Y2,P)) & succ(N,M)` | G01, G04 | G04 | G03 |
| 96 | `tally(P,X2,Y2,N) :- after(X,Y,X2,Y2) & tally(P,X,Y,N) & ~true(cell(X2,Y2,P))` | G04 | G04 | G03 |
| 97 | `discs(P,N) :- tally(P,4,4,N)` | G00, G04 | G04 | G01 |
| 98 | `fewer(N,M) :- succ(N,M)` | G01, G07 | G09 | G00 |
| 99 | `fewer(N,M) :- succ(N,K) & fewer(K,M)` | G01, G07 | G09 | G01 |
| 100 | `ahead(P) :- opponent(P,Q) & discs(P,M) & discs(Q,N) & fewer(N,M)` | G00 | G01 | G01 |
| 101 | `level :- discs(black,N) & discs(white,N)` | G00 | G01 | G01 |
| 102 | `terminal :- ~canplace(black) & ~canplace(white)` | G00 | G05 | G07 |
| 103 | `goal(P,100) :- ahead(P)` | G00 | G01 | G01 |
| 104 | `goal(P,50) :- level` | G00 | G01 | G01 |
| 105 | `goal(P,0) :- opponent(P,Q) & ahead(Q)` | G00 | G01 | G01 |
| 107 | `init(cell(2,2,white))` | G05 | G06 | G06 |
| 108 | `init(cell(3,3,white))` | G05 | G06 | G06 |
| 109 | `init(cell(2,3,black))` | G05 | G06 | G06 |
| 110 | `init(cell(3,2,black))` | G05 | G06 | G06 |
| 111 | `init(control(black))` | G06 | G06 | G06 |

## lgref by group

### lgref G00 (24 statements)

- line 56: `step(X,Y,D,X2,Y2) :- delta(D,DX,DY) & shift(X,DX,X2) & shift(Y,DY,Y2)` (also in G03)
- line 57: `opponent(black,white)`
- line 58: `opponent(white,black)`
- line 66: `closes(P,X,Y,D) :- step(X,Y,D,X2,Y2) & true(cell(X2,Y2,P))`
- line 67: `closes(P,X,Y,D) :- step(X,Y,D,X2,Y2) & opponent(P,Q) & true(cell(X2,Y2,Q)) & closes(P,X2,Y2,D)`
- line 68: `flanks(P,X,Y,D) :- step(X,Y,D,X2,Y2) & opponent(P,Q) & true(cell(X2,Y2,Q)) & closes(P,X2,Y2,D)`
- line 69: `placeable(P,X,Y) :- empty(X,Y) & flanks(P,X,Y,D)` (also in G02)
- line 72: `legal(P,place(X,Y)) :- true(control(P)) & placeable(P,X,Y)`
- line 73: `next(cell(X,Y,P)) :- does(P,place(X,Y))` (also in G05)
- line 76: `flipped(P,X,Y,D,X2,Y2) :- step(X,Y,D,X2,Y2) & opponent(P,Q) & true(cell(X2,Y2,Q)) & closes(P,X2,Y2,D)`
- line 77: `flipped(P,X,Y,D,X3,Y3) :- flipped(P,X,Y,D,X2,Y2) & step(X2,Y2,D,X3,Y3) & opponent(P,Q) & true(cell(X3,Y3,Q)) & closes(P,X3,Y3,D)`
- line 78: `flips(A,B) :- does(P,place(X,Y)) & flipped(P,X,Y,D,A,B)` (also in G05)
- line 79: `next(cell(A,B,P)) :- does(P,place(X,Y)) & flips(A,B)` (also in G05)
- line 83: `canplace(P) :- placeable(P,X,Y)`
- line 84: `legal(P,pass) :- true(control(P)) & ~canplace(P)`
- line 85: `legal(black,noop) :- true(control(white))`
- line 86: `legal(white,noop) :- true(control(black))`
- line 97: `discs(P,N) :- tally(P,4,4,N)` (also in G04)
- line 100: `ahead(P) :- opponent(P,Q) & discs(P,M) & discs(Q,N) & fewer(N,M)`
- line 101: `level :- discs(black,N) & discs(white,N)`
- line 102: `terminal :- ~canplace(black) & ~canplace(white)`
- line 103: `goal(P,100) :- ahead(P)`
- line 104: `goal(P,50) :- level`
- line 105: `goal(P,0) :- opponent(P,Q) & ahead(Q)`

### lgref G01 (23 statements)

- line 29: `succ(0,1)`
- line 30: `succ(1,2)`
- line 31: `succ(2,3)`
- line 32: `succ(3,4)`
- line 33: `succ(4,5)`
- line 34: `succ(5,6)`
- line 35: `succ(6,7)`
- line 36: `succ(7,8)`
- line 37: `succ(8,9)`
- line 38: `succ(9,10)`
- line 39: `succ(10,11)`
- line 40: `succ(11,12)`
- line 41: `succ(12,13)`
- line 42: `succ(13,14)`
- line 43: `succ(14,15)`
- line 44: `succ(15,16)`
- line 54: `shift(A,1,B) :- succ(A,B) & index(B)` (also in G02)
- line 55: `shift(A,m,B) :- succ(B,A) & index(B)` (also in G02)
- line 91: `after(X,Y,X2,Y) :- succ(X,X2) & index(X2) & index(Y)` (also in G02)
- line 92: `after(4,Y,1,Y2) :- succ(Y,Y2) & index(Y2)` (also in G02)
- line 95: `tally(P,X2,Y2,M) :- after(X,Y,X2,Y2) & tally(P,X,Y,N) & true(cell(X2,Y2,P)) & succ(N,M)` (also in G04)
- line 98: `fewer(N,M) :- succ(N,M)` (also in G07)
- line 99: `fewer(N,M) :- succ(N,K) & fewer(K,M)` (also in G07)

### lgref G02 (12 statements)

- line 25: `index(1)`
- line 26: `index(2)`
- line 27: `index(3)`
- line 28: `index(4)`
- line 53: `shift(A,0,A) :- index(A)`
- line 54: `shift(A,1,B) :- succ(A,B) & index(B)` (also in G01)
- line 55: `shift(A,m,B) :- succ(B,A) & index(B)` (also in G01)
- line 61: `occupied(X,Y) :- true(cell(X,Y,C))`
- line 62: `empty(X,Y) :- index(X) & index(Y) & ~occupied(X,Y)`
- line 69: `placeable(P,X,Y) :- empty(X,Y) & flanks(P,X,Y,D)` (also in G00)
- line 91: `after(X,Y,X2,Y) :- succ(X,X2) & index(X2) & index(Y)` (also in G01)
- line 92: `after(4,Y,1,Y2) :- succ(Y,Y2) & index(Y2)` (also in G01)

### lgref G03 (9 statements)

- line 45: `delta(n,0,1)`
- line 46: `delta(s,0,m)`
- line 47: `delta(e,1,0)`
- line 48: `delta(w,m,0)`
- line 49: `delta(ne,1,1)`
- line 50: `delta(nw,m,1)`
- line 51: `delta(se,1,m)`
- line 52: `delta(sw,m,m)`
- line 56: `step(X,Y,D,X2,Y2) :- delta(D,DX,DY) & shift(X,DX,X2) & shift(Y,DY,Y2)` (also in G00)

### lgref G04 (7 statements)

- line 21: `role(black)`
- line 22: `role(white)`
- line 93: `tally(P,1,1,1) :- true(cell(1,1,P))`
- line 94: `tally(P,1,1,0) :- role(P) & ~true(cell(1,1,P))`
- line 95: `tally(P,X2,Y2,M) :- after(X,Y,X2,Y2) & tally(P,X,Y,N) & true(cell(X2,Y2,P)) & succ(N,M)` (also in G01)
- line 96: `tally(P,X2,Y2,N) :- after(X,Y,X2,Y2) & tally(P,X,Y,N) & ~true(cell(X2,Y2,P))`
- line 97: `discs(P,N) :- tally(P,4,4,N)` (also in G00)

### lgref G05 (8 statements)

- line 73: `next(cell(X,Y,P)) :- does(P,place(X,Y))` (also in G00)
- line 78: `flips(A,B) :- does(P,place(X,Y)) & flipped(P,X,Y,D,A,B)` (also in G00)
- line 79: `next(cell(A,B,P)) :- does(P,place(X,Y)) & flips(A,B)` (also in G00)
- line 80: `next(cell(A,B,C)) :- true(cell(A,B,C)) & ~flips(A,B)`
- line 107: `init(cell(2,2,white))`
- line 108: `init(cell(3,3,white))`
- line 109: `init(cell(2,3,black))`
- line 110: `init(cell(3,2,black))`

### lgref G06 (3 statements)

- line 87: `next(control(white)) :- true(control(black))`
- line 88: `next(control(black)) :- true(control(white))`
- line 111: `init(control(black))`

### lgref G07 (2 statements)

- line 98: `fewer(N,M) :- succ(N,M)` (also in G01)
- line 99: `fewer(N,M) :- succ(N,K) & fewer(K,M)` (also in G01)


## lgref_v21_ra by group

### lgref_v21_ra G00 (16 statements)

- line 29: `succ(0,1)`
- line 30: `succ(1,2)`
- line 31: `succ(2,3)`
- line 32: `succ(3,4)`
- line 33: `succ(4,5)`
- line 34: `succ(5,6)`
- line 35: `succ(6,7)`
- line 36: `succ(7,8)`
- line 37: `succ(8,9)`
- line 38: `succ(9,10)`
- line 39: `succ(10,11)`
- line 40: `succ(11,12)`
- line 41: `succ(12,13)`
- line 42: `succ(13,14)`
- line 43: `succ(14,15)`
- line 44: `succ(15,16)`

### lgref_v21_ra G01 (12 statements)

- line 57: `opponent(black,white)`
- line 58: `opponent(white,black)`
- line 66: `closes(P,X,Y,D) :- step(X,Y,D,X2,Y2) & true(cell(X2,Y2,P))`
- line 67: `closes(P,X,Y,D) :- step(X,Y,D,X2,Y2) & opponent(P,Q) & true(cell(X2,Y2,Q)) & closes(P,X2,Y2,D)`
- line 68: `flanks(P,X,Y,D) :- step(X,Y,D,X2,Y2) & opponent(P,Q) & true(cell(X2,Y2,Q)) & closes(P,X2,Y2,D)`
- line 76: `flipped(P,X,Y,D,X2,Y2) :- step(X,Y,D,X2,Y2) & opponent(P,Q) & true(cell(X2,Y2,Q)) & closes(P,X2,Y2,D)`
- line 77: `flipped(P,X,Y,D,X3,Y3) :- flipped(P,X,Y,D,X2,Y2) & step(X2,Y2,D,X3,Y3) & opponent(P,Q) & true(cell(X3,Y3,Q)) & closes(P,X3,Y3,D)`
- line 100: `ahead(P) :- opponent(P,Q) & discs(P,M) & discs(Q,N) & fewer(N,M)`
- line 101: `level :- discs(black,N) & discs(white,N)`
- line 103: `goal(P,100) :- ahead(P)`
- line 104: `goal(P,50) :- level`
- line 105: `goal(P,0) :- opponent(P,Q) & ahead(Q)`

### lgref_v21_ra G02 (11 statements)

- line 25: `index(1)`
- line 26: `index(2)`
- line 27: `index(3)`
- line 28: `index(4)`
- line 53: `shift(A,0,A) :- index(A)`
- line 54: `shift(A,1,B) :- succ(A,B) & index(B)`
- line 55: `shift(A,m,B) :- succ(B,A) & index(B)`
- line 61: `occupied(X,Y) :- true(cell(X,Y,C))`
- line 62: `empty(X,Y) :- index(X) & index(Y) & ~occupied(X,Y)`
- line 91: `after(X,Y,X2,Y) :- succ(X,X2) & index(X2) & index(Y)`
- line 92: `after(4,Y,1,Y2) :- succ(Y,Y2) & index(Y2)`

### lgref_v21_ra G03 (9 statements)

- line 45: `delta(n,0,1)`
- line 46: `delta(s,0,m)`
- line 47: `delta(e,1,0)`
- line 48: `delta(w,m,0)`
- line 49: `delta(ne,1,1)`
- line 50: `delta(nw,m,1)`
- line 51: `delta(se,1,m)`
- line 52: `delta(sw,m,m)`
- line 56: `step(X,Y,D,X2,Y2) :- delta(D,DX,DY) & shift(X,DX,X2) & shift(Y,DY,Y2)`

### lgref_v21_ra G04 (7 statements)

- line 21: `role(black)`
- line 22: `role(white)`
- line 93: `tally(P,1,1,1) :- true(cell(1,1,P))`
- line 94: `tally(P,1,1,0) :- role(P) & ~true(cell(1,1,P))`
- line 95: `tally(P,X2,Y2,M) :- after(X,Y,X2,Y2) & tally(P,X,Y,N) & true(cell(X2,Y2,P)) & succ(N,M)`
- line 96: `tally(P,X2,Y2,N) :- after(X,Y,X2,Y2) & tally(P,X,Y,N) & ~true(cell(X2,Y2,P))`
- line 97: `discs(P,N) :- tally(P,4,4,N)`

### lgref_v21_ra G05 (7 statements)

- line 69: `placeable(P,X,Y) :- empty(X,Y) & flanks(P,X,Y,D)`
- line 72: `legal(P,place(X,Y)) :- true(control(P)) & placeable(P,X,Y)`
- line 83: `canplace(P) :- placeable(P,X,Y)`
- line 84: `legal(P,pass) :- true(control(P)) & ~canplace(P)`
- line 85: `legal(black,noop) :- true(control(white))`
- line 86: `legal(white,noop) :- true(control(black))`
- line 102: `terminal :- ~canplace(black) & ~canplace(white)`

### lgref_v21_ra G06 (5 statements)

- line 107: `init(cell(2,2,white))`
- line 108: `init(cell(3,3,white))`
- line 109: `init(cell(2,3,black))`
- line 110: `init(cell(3,2,black))`
- line 111: `init(control(black))`

### lgref_v21_ra G07 (4 statements)

- line 73: `next(cell(X,Y,P)) :- does(P,place(X,Y))`
- line 78: `flips(A,B) :- does(P,place(X,Y)) & flipped(P,X,Y,D,A,B)`
- line 79: `next(cell(A,B,P)) :- does(P,place(X,Y)) & flips(A,B)`
- line 80: `next(cell(A,B,C)) :- true(cell(A,B,C)) & ~flips(A,B)`

### lgref_v21_ra G08 (2 statements)

- line 87: `next(control(white)) :- true(control(black))`
- line 88: `next(control(black)) :- true(control(white))`

### lgref_v21_ra G09 (2 statements)

- line 98: `fewer(N,M) :- succ(N,M)`
- line 99: `fewer(N,M) :- succ(N,K) & fewer(K,M)`


## lgref_v22 by group

### lgref_v22 G00 (17 statements)

- line 29: `succ(0,1)` (also used by G01, G02, G03)
- line 30: `succ(1,2)` (also used by G01, G02, G03)
- line 31: `succ(2,3)` (also used by G01, G02, G03)
- line 32: `succ(3,4)` (also used by G01, G02, G03)
- line 33: `succ(4,5)` (also used by G01, G02, G03)
- line 34: `succ(5,6)` (also used by G01, G02, G03)
- line 35: `succ(6,7)` (also used by G01, G02, G03)
- line 36: `succ(7,8)` (also used by G01, G02, G03)
- line 37: `succ(8,9)` (also used by G01, G02, G03)
- line 38: `succ(9,10)` (also used by G01, G02, G03)
- line 39: `succ(10,11)` (also used by G01, G02, G03)
- line 40: `succ(11,12)` (also used by G01, G02, G03)
- line 41: `succ(12,13)` (also used by G01, G02, G03)
- line 42: `succ(13,14)` (also used by G01, G02, G03)
- line 43: `succ(14,15)` (also used by G01, G02, G03)
- line 44: `succ(15,16)` (also used by G01, G02, G03)
- line 98: `fewer(N,M) :- succ(N,M)` (also used by G01)

### lgref_v22 G01 (12 statements)

- line 56: `step(X,Y,D,X2,Y2) :- delta(D,DX,DY) & shift(X,DX,X2) & shift(Y,DY,Y2)` (also used by G04, G07)
- line 57: `opponent(black,white)` (also used by G04, G07)
- line 58: `opponent(white,black)` (also used by G04, G07)
- line 66: `closes(P,X,Y,D) :- step(X,Y,D,X2,Y2) & true(cell(X2,Y2,P))` (also used by G04, G07)
- line 67: `closes(P,X,Y,D) :- step(X,Y,D,X2,Y2) & opponent(P,Q) & true(cell(X2,Y2,Q)) & closes(P,X2,Y2,D)` (also used by G04, G07)
- line 97: `discs(P,N) :- tally(P,4,4,N)` (also used by G04, G07)
- line 99: `fewer(N,M) :- succ(N,K) & fewer(K,M)` (also used by G00)
- line 100: `ahead(P) :- opponent(P,Q) & discs(P,M) & discs(Q,N) & fewer(N,M)` (also used by G00)
- line 101: `level :- discs(black,N) & discs(white,N)` (also used by G03)
- line 103: `goal(P,100) :- ahead(P)`
- line 104: `goal(P,50) :- level`
- line 105: `goal(P,0) :- opponent(P,Q) & ahead(Q)`

### lgref_v22 G02 (11 statements)

- line 45: `delta(n,0,1)` (also used by G01)
- line 46: `delta(s,0,m)` (also used by G01)
- line 47: `delta(e,1,0)` (also used by G01)
- line 48: `delta(w,m,0)` (also used by G01)
- line 49: `delta(ne,1,1)` (also used by G01)
- line 50: `delta(nw,m,1)` (also used by G01)
- line 51: `delta(se,1,m)` (also used by G01)
- line 52: `delta(sw,m,m)` (also used by G01)
- line 53: `shift(A,0,A) :- index(A)` (also used by G01)
- line 54: `shift(A,1,B) :- succ(A,B) & index(B)` (also used by G00, G01)
- line 55: `shift(A,m,B) :- succ(B,A) & index(B)` (also used by G00, G01)

### lgref_v22 G03 (8 statements)

- line 21: `role(black)`
- line 22: `role(white)`
- line 91: `after(X,Y,X2,Y) :- succ(X,X2) & index(X2) & index(Y)` (also used by G00)
- line 92: `after(4,Y,1,Y2) :- succ(Y,Y2) & index(Y2)` (also used by G00)
- line 93: `tally(P,1,1,1) :- true(cell(1,1,P))` (also used by G01)
- line 94: `tally(P,1,1,0) :- role(P) & ~true(cell(1,1,P))` (also used by G01)
- line 95: `tally(P,X2,Y2,M) :- after(X,Y,X2,Y2) & tally(P,X,Y,N) & true(cell(X2,Y2,P)) & succ(N,M)` (also used by G00, G01)
- line 96: `tally(P,X2,Y2,N) :- after(X,Y,X2,Y2) & tally(P,X,Y,N) & ~true(cell(X2,Y2,P))` (also used by G01)

### lgref_v22 G04 (8 statements)

- line 69: `placeable(P,X,Y) :- empty(X,Y) & flanks(P,X,Y,D)` (also used by G01, G02, G03, G05, G07)
- line 72: `legal(P,place(X,Y)) :- true(control(P)) & placeable(P,X,Y)`
- line 73: `next(cell(X,Y,P)) :- does(P,place(X,Y))` (also used by G06, G07, G08)
- line 76: `flipped(P,X,Y,D,X2,Y2) :- step(X,Y,D,X2,Y2) & opponent(P,Q) & true(cell(X2,Y2,Q)) & closes(P,X2,Y2,D)`
- line 77: `flipped(P,X,Y,D,X3,Y3) :- flipped(P,X,Y,D,X2,Y2) & step(X2,Y2,D,X3,Y3) & opponent(P,Q) & true(cell(X3,Y3,Q)) & closes(P,X3,Y3,D)`
- line 78: `flips(A,B) :- does(P,place(X,Y)) & flipped(P,X,Y,D,A,B)` (also used by G01, G06, G07, G08)
- line 79: `next(cell(A,B,P)) :- does(P,place(X,Y)) & flips(A,B)` (also used by G06, G07, G08)
- line 80: `next(cell(A,B,C)) :- true(cell(A,B,C)) & ~flips(A,B)`

### lgref_v22 G05 (5 statements)

- line 25: `index(1)` (also used by G02, G03, G07)
- line 26: `index(2)` (also used by G02, G03, G07)
- line 27: `index(3)` (also used by G02, G03, G07)
- line 28: `index(4)` (also used by G02, G03, G07)
- line 61: `occupied(X,Y) :- true(cell(X,Y,C))` (also used by G07)

### lgref_v22 G06 (5 statements)

- line 107: `init(cell(2,2,white))`
- line 108: `init(cell(3,3,white))`
- line 109: `init(cell(2,3,black))`
- line 110: `init(cell(3,2,black))`
- line 111: `init(control(black))`

### lgref_v22 G07 (4 statements)

- line 62: `empty(X,Y) :- index(X) & index(Y) & ~occupied(X,Y)` (also used by G04)
- line 68: `flanks(P,X,Y,D) :- step(X,Y,D,X2,Y2) & opponent(P,Q) & true(cell(X2,Y2,Q)) & closes(P,X2,Y2,D)` (also used by G04)
- line 83: `canplace(P) :- placeable(P,X,Y)` (also used by G08)
- line 102: `terminal :- ~canplace(black) & ~canplace(white)`

### lgref_v22 G08 (3 statements)

- line 84: `legal(P,pass) :- true(control(P)) & ~canplace(P)`
- line 85: `legal(black,noop) :- true(control(white))`
- line 86: `legal(white,noop) :- true(control(black))`

### lgref_v22 G09 (2 statements)

- line 87: `next(control(white)) :- true(control(black))`
- line 88: `next(control(black)) :- true(control(white))`

