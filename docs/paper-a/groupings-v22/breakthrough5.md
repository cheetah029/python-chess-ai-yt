# breakthrough5 -- groupings

File: `lgref/bench/games/breakthrough5.gdl`. Line numbers are lines of that file.

- **lgref**: 8 groups, 0 statements in no group
- **lgref_v21_ra**: 10 groups, 0 statements in no group
- **lgref_v22**: 9 groups, 0 statements in no group

## Side by side

| line | statement | lgref | lgref_v21_ra | lgref_v22 |
|---|---|---|---|---|
| 19 | `role(white)` | G07 | G06 | G06 |
| 20 | `role(black)` | G07 | G06 | G06 |
| 23 | `index(1)` | G04 | G04 | G05 |
| 24 | `index(2)` | G04 | G04 | G05 |
| 25 | `index(3)` | G04 | G04 | G05 |
| 26 | `index(4)` | G04 | G04 | G05 |
| 27 | `index(5)` | G04 | G04 | G05 |
| 28 | `forward(white,1,2)` | G02 | G03 | G03 |
| 29 | `forward(white,2,3)` | G02 | G03 | G03 |
| 30 | `forward(white,3,4)` | G02 | G03 | G03 |
| 31 | `forward(white,4,5)` | G02 | G03 | G03 |
| 32 | `forward(black,5,4)` | G02 | G03 | G03 |
| 33 | `forward(black,4,3)` | G02 | G03 | G03 |
| 34 | `forward(black,3,2)` | G02 | G03 | G03 |
| 35 | `forward(black,2,1)` | G02 | G03 | G03 |
| 36 | `beside(1,2)` | G03 | G02 | G04 |
| 37 | `beside(2,1)` | G03 | G02 | G04 |
| 38 | `beside(2,3)` | G03 | G02 | G04 |
| 39 | `beside(3,2)` | G03 | G02 | G04 |
| 40 | `beside(3,4)` | G03 | G02 | G04 |
| 41 | `beside(4,3)` | G03 | G02 | G04 |
| 42 | `beside(4,5)` | G03 | G02 | G04 |
| 43 | `beside(5,4)` | G03 | G02 | G04 |
| 44 | `opponent(white,black)` | G01 | G01 | G01 |
| 45 | `opponent(black,white)` | G01 | G01 | G01 |
| 48 | `occupied(X,Y) :- true(cell(X,Y,P))` | G04 | G04 | G05 |
| 49 | `empty(X,Y) :- index(X) & index(Y) & ~occupied(X,Y)` | G02, G04 | G04 | G03 |
| 52 | `straight(P,X,Y,X,Y2) :- true(cell(X,Y,P)) & forward(P,Y,Y2) & empty(X,Y2)` | G02 | G03 | G02 |
| 53 | `diagonal(P,X,Y,X2,Y2) :- true(cell(X,Y,P)) & forward(P,Y,Y2) & beside(X,X2) & empty(X2,Y2)` | G02, G03 | G02 | G02 |
| 54 | `capture(P,X,Y,X2,Y2) :- true(cell(X,Y,P)) & forward(P,Y,Y2) & beside(X,X2) & opponent(P,Q) & true(cell(X2,Y2,Q))` | G01, G02, G03 | G02 | G02 |
| 57 | `legal(P,move(X,Y,X2,Y2)) :- true(control(P)) & straight(P,X,Y,X2,Y2)` | G05 | G05 | G02 |
| 58 | `legal(P,move(X,Y,X2,Y2)) :- true(control(P)) & diagonal(P,X,Y,X2,Y2)` | G05 | G05 | G02 |
| 59 | `legal(P,move(X,Y,X2,Y2)) :- true(control(P)) & capture(P,X,Y,X2,Y2)` | G05 | G05 | G02 |
| 62 | `next(cell(X2,Y2,P)) :- does(P,move(X,Y,X2,Y2))` | G00, G05 | G07 | G02 |
| 63 | `touched(X,Y) :- does(P,move(X,Y,X2,Y2))` | G00, G05 | G08 | G02 |
| 64 | `touched(X2,Y2) :- does(P,move(X,Y,X2,Y2))` | G00, G05 | G08 | G02 |
| 65 | `next(cell(X,Y,Z)) :- true(cell(X,Y,Z)) & ~touched(X,Y)` | G00 | G07 | G02 |
| 68 | `legal(white,noop) :- true(control(black))` | G05 | G05 | G07 |
| 69 | `legal(black,noop) :- true(control(white))` | G05 | G05 | G07 |
| 70 | `next(control(white)) :- true(control(black))` | G06 | G09 | G08 |
| 71 | `next(control(black)) :- true(control(white))` | G06 | G09 | G08 |
| 74 | `goalrow(white,5)` | G01 | G01 | G01 |
| 75 | `goalrow(black,1)` | G01 | G01 | G01 |
| 76 | `arrived(P) :- goalrow(P,Y) & true(cell(X,Y,P))` | G01 | G01 | G01 |
| 77 | `mobile(P) :- straight(P,X,Y,X2,Y2)` | G01 | G01 | G01 |
| 78 | `mobile(P) :- diagonal(P,X,Y,X2,Y2)` | G01 | G01 | G01 |
| 79 | `mobile(P) :- capture(P,X,Y,X2,Y2)` | G01 | G01 | G01 |
| 80 | `stuck(P) :- true(control(P)) & ~mobile(P)` | G01 | G01 | G01 |
| 81 | `terminal :- arrived(P)` | G01 | G01 | G01 |
| 82 | `terminal :- stuck(P)` | G01 | G01 | G01 |
| 83 | `goal(P,100) :- arrived(P)` | G01 | G01 | G01 |
| 84 | `goal(P,100) :- opponent(P,Q) & stuck(Q)` | G01 | G01 | G01 |
| 85 | `goal(P,0) :- opponent(P,Q) & arrived(Q)` | G01 | G01 | G01 |
| 86 | `goal(P,0) :- stuck(P)` | G01 | G01 | G01 |
| 88 | `init(cell(1,1,white))` | G00 | G00 | G00 |
| 89 | `init(cell(2,1,white))` | G00 | G00 | G00 |
| 90 | `init(cell(3,1,white))` | G00 | G00 | G00 |
| 91 | `init(cell(4,1,white))` | G00 | G00 | G00 |
| 92 | `init(cell(5,1,white))` | G00 | G00 | G00 |
| 93 | `init(cell(1,2,white))` | G00 | G00 | G00 |
| 94 | `init(cell(2,2,white))` | G00 | G00 | G00 |
| 95 | `init(cell(3,2,white))` | G00 | G00 | G00 |
| 96 | `init(cell(4,2,white))` | G00 | G00 | G00 |
| 97 | `init(cell(5,2,white))` | G00 | G00 | G00 |
| 98 | `init(cell(1,4,black))` | G00 | G00 | G00 |
| 99 | `init(cell(2,4,black))` | G00 | G00 | G00 |
| 100 | `init(cell(3,4,black))` | G00 | G00 | G00 |
| 101 | `init(cell(4,4,black))` | G00 | G00 | G00 |
| 102 | `init(cell(5,4,black))` | G00 | G00 | G00 |
| 103 | `init(cell(1,5,black))` | G00 | G00 | G00 |
| 104 | `init(cell(2,5,black))` | G00 | G00 | G00 |
| 105 | `init(cell(3,5,black))` | G00 | G00 | G00 |
| 106 | `init(cell(4,5,black))` | G00 | G00 | G00 |
| 107 | `init(cell(5,5,black))` | G00 | G00 | G00 |
| 108 | `init(control(white))` | G06 | G00 | G00 |

## lgref by group

### lgref G00 (24 statements)

- line 62: `next(cell(X2,Y2,P)) :- does(P,move(X,Y,X2,Y2))` (also in G05)
- line 63: `touched(X,Y) :- does(P,move(X,Y,X2,Y2))` (also in G05)
- line 64: `touched(X2,Y2) :- does(P,move(X,Y,X2,Y2))` (also in G05)
- line 65: `next(cell(X,Y,Z)) :- true(cell(X,Y,Z)) & ~touched(X,Y)`
- line 88: `init(cell(1,1,white))`
- line 89: `init(cell(2,1,white))`
- line 90: `init(cell(3,1,white))`
- line 91: `init(cell(4,1,white))`
- line 92: `init(cell(5,1,white))`
- line 93: `init(cell(1,2,white))`
- line 94: `init(cell(2,2,white))`
- line 95: `init(cell(3,2,white))`
- line 96: `init(cell(4,2,white))`
- line 97: `init(cell(5,2,white))`
- line 98: `init(cell(1,4,black))`
- line 99: `init(cell(2,4,black))`
- line 100: `init(cell(3,4,black))`
- line 101: `init(cell(4,4,black))`
- line 102: `init(cell(5,4,black))`
- line 103: `init(cell(1,5,black))`
- line 104: `init(cell(2,5,black))`
- line 105: `init(cell(3,5,black))`
- line 106: `init(cell(4,5,black))`
- line 107: `init(cell(5,5,black))`

### lgref G01 (16 statements)

- line 44: `opponent(white,black)`
- line 45: `opponent(black,white)`
- line 54: `capture(P,X,Y,X2,Y2) :- true(cell(X,Y,P)) & forward(P,Y,Y2) & beside(X,X2) & opponent(P,Q) & true(cell(X2,Y2,Q))` (also in G02, G03)
- line 74: `goalrow(white,5)`
- line 75: `goalrow(black,1)`
- line 76: `arrived(P) :- goalrow(P,Y) & true(cell(X,Y,P))`
- line 77: `mobile(P) :- straight(P,X,Y,X2,Y2)`
- line 78: `mobile(P) :- diagonal(P,X,Y,X2,Y2)`
- line 79: `mobile(P) :- capture(P,X,Y,X2,Y2)`
- line 80: `stuck(P) :- true(control(P)) & ~mobile(P)`
- line 81: `terminal :- arrived(P)`
- line 82: `terminal :- stuck(P)`
- line 83: `goal(P,100) :- arrived(P)`
- line 84: `goal(P,100) :- opponent(P,Q) & stuck(Q)`
- line 85: `goal(P,0) :- opponent(P,Q) & arrived(Q)`
- line 86: `goal(P,0) :- stuck(P)`

### lgref G02 (12 statements)

- line 28: `forward(white,1,2)`
- line 29: `forward(white,2,3)`
- line 30: `forward(white,3,4)`
- line 31: `forward(white,4,5)`
- line 32: `forward(black,5,4)`
- line 33: `forward(black,4,3)`
- line 34: `forward(black,3,2)`
- line 35: `forward(black,2,1)`
- line 49: `empty(X,Y) :- index(X) & index(Y) & ~occupied(X,Y)` (also in G04)
- line 52: `straight(P,X,Y,X,Y2) :- true(cell(X,Y,P)) & forward(P,Y,Y2) & empty(X,Y2)`
- line 53: `diagonal(P,X,Y,X2,Y2) :- true(cell(X,Y,P)) & forward(P,Y,Y2) & beside(X,X2) & empty(X2,Y2)` (also in G03)
- line 54: `capture(P,X,Y,X2,Y2) :- true(cell(X,Y,P)) & forward(P,Y,Y2) & beside(X,X2) & opponent(P,Q) & true(cell(X2,Y2,Q))` (also in G01, G03)

### lgref G03 (10 statements)

- line 36: `beside(1,2)`
- line 37: `beside(2,1)`
- line 38: `beside(2,3)`
- line 39: `beside(3,2)`
- line 40: `beside(3,4)`
- line 41: `beside(4,3)`
- line 42: `beside(4,5)`
- line 43: `beside(5,4)`
- line 53: `diagonal(P,X,Y,X2,Y2) :- true(cell(X,Y,P)) & forward(P,Y,Y2) & beside(X,X2) & empty(X2,Y2)` (also in G02)
- line 54: `capture(P,X,Y,X2,Y2) :- true(cell(X,Y,P)) & forward(P,Y,Y2) & beside(X,X2) & opponent(P,Q) & true(cell(X2,Y2,Q))` (also in G01, G02)

### lgref G04 (7 statements)

- line 23: `index(1)`
- line 24: `index(2)`
- line 25: `index(3)`
- line 26: `index(4)`
- line 27: `index(5)`
- line 48: `occupied(X,Y) :- true(cell(X,Y,P))`
- line 49: `empty(X,Y) :- index(X) & index(Y) & ~occupied(X,Y)` (also in G02)

### lgref G05 (8 statements)

- line 57: `legal(P,move(X,Y,X2,Y2)) :- true(control(P)) & straight(P,X,Y,X2,Y2)`
- line 58: `legal(P,move(X,Y,X2,Y2)) :- true(control(P)) & diagonal(P,X,Y,X2,Y2)`
- line 59: `legal(P,move(X,Y,X2,Y2)) :- true(control(P)) & capture(P,X,Y,X2,Y2)`
- line 62: `next(cell(X2,Y2,P)) :- does(P,move(X,Y,X2,Y2))` (also in G00)
- line 63: `touched(X,Y) :- does(P,move(X,Y,X2,Y2))` (also in G00)
- line 64: `touched(X2,Y2) :- does(P,move(X,Y,X2,Y2))` (also in G00)
- line 68: `legal(white,noop) :- true(control(black))`
- line 69: `legal(black,noop) :- true(control(white))`

### lgref G06 (3 statements)

- line 70: `next(control(white)) :- true(control(black))`
- line 71: `next(control(black)) :- true(control(white))`
- line 108: `init(control(white))`

### lgref G07 (2 statements)

- line 19: `role(white)`
- line 20: `role(black)`


## lgref_v21_ra by group

### lgref_v21_ra G00 (21 statements)

- line 88: `init(cell(1,1,white))`
- line 89: `init(cell(2,1,white))`
- line 90: `init(cell(3,1,white))`
- line 91: `init(cell(4,1,white))`
- line 92: `init(cell(5,1,white))`
- line 93: `init(cell(1,2,white))`
- line 94: `init(cell(2,2,white))`
- line 95: `init(cell(3,2,white))`
- line 96: `init(cell(4,2,white))`
- line 97: `init(cell(5,2,white))`
- line 98: `init(cell(1,4,black))`
- line 99: `init(cell(2,4,black))`
- line 100: `init(cell(3,4,black))`
- line 101: `init(cell(4,4,black))`
- line 102: `init(cell(5,4,black))`
- line 103: `init(cell(1,5,black))`
- line 104: `init(cell(2,5,black))`
- line 105: `init(cell(3,5,black))`
- line 106: `init(cell(4,5,black))`
- line 107: `init(cell(5,5,black))`
- line 108: `init(control(white))`

### lgref_v21_ra G01 (15 statements)

- line 44: `opponent(white,black)`
- line 45: `opponent(black,white)`
- line 74: `goalrow(white,5)`
- line 75: `goalrow(black,1)`
- line 76: `arrived(P) :- goalrow(P,Y) & true(cell(X,Y,P))`
- line 77: `mobile(P) :- straight(P,X,Y,X2,Y2)`
- line 78: `mobile(P) :- diagonal(P,X,Y,X2,Y2)`
- line 79: `mobile(P) :- capture(P,X,Y,X2,Y2)`
- line 80: `stuck(P) :- true(control(P)) & ~mobile(P)`
- line 81: `terminal :- arrived(P)`
- line 82: `terminal :- stuck(P)`
- line 83: `goal(P,100) :- arrived(P)`
- line 84: `goal(P,100) :- opponent(P,Q) & stuck(Q)`
- line 85: `goal(P,0) :- opponent(P,Q) & arrived(Q)`
- line 86: `goal(P,0) :- stuck(P)`

### lgref_v21_ra G02 (10 statements)

- line 36: `beside(1,2)`
- line 37: `beside(2,1)`
- line 38: `beside(2,3)`
- line 39: `beside(3,2)`
- line 40: `beside(3,4)`
- line 41: `beside(4,3)`
- line 42: `beside(4,5)`
- line 43: `beside(5,4)`
- line 53: `diagonal(P,X,Y,X2,Y2) :- true(cell(X,Y,P)) & forward(P,Y,Y2) & beside(X,X2) & empty(X2,Y2)`
- line 54: `capture(P,X,Y,X2,Y2) :- true(cell(X,Y,P)) & forward(P,Y,Y2) & beside(X,X2) & opponent(P,Q) & true(cell(X2,Y2,Q))`

### lgref_v21_ra G03 (9 statements)

- line 28: `forward(white,1,2)`
- line 29: `forward(white,2,3)`
- line 30: `forward(white,3,4)`
- line 31: `forward(white,4,5)`
- line 32: `forward(black,5,4)`
- line 33: `forward(black,4,3)`
- line 34: `forward(black,3,2)`
- line 35: `forward(black,2,1)`
- line 52: `straight(P,X,Y,X,Y2) :- true(cell(X,Y,P)) & forward(P,Y,Y2) & empty(X,Y2)`

### lgref_v21_ra G04 (7 statements)

- line 23: `index(1)`
- line 24: `index(2)`
- line 25: `index(3)`
- line 26: `index(4)`
- line 27: `index(5)`
- line 48: `occupied(X,Y) :- true(cell(X,Y,P))`
- line 49: `empty(X,Y) :- index(X) & index(Y) & ~occupied(X,Y)`

### lgref_v21_ra G05 (5 statements)

- line 57: `legal(P,move(X,Y,X2,Y2)) :- true(control(P)) & straight(P,X,Y,X2,Y2)`
- line 58: `legal(P,move(X,Y,X2,Y2)) :- true(control(P)) & diagonal(P,X,Y,X2,Y2)`
- line 59: `legal(P,move(X,Y,X2,Y2)) :- true(control(P)) & capture(P,X,Y,X2,Y2)`
- line 68: `legal(white,noop) :- true(control(black))`
- line 69: `legal(black,noop) :- true(control(white))`

### lgref_v21_ra G06 (2 statements)

- line 19: `role(white)`
- line 20: `role(black)`

### lgref_v21_ra G07 (2 statements)

- line 62: `next(cell(X2,Y2,P)) :- does(P,move(X,Y,X2,Y2))`
- line 65: `next(cell(X,Y,Z)) :- true(cell(X,Y,Z)) & ~touched(X,Y)`

### lgref_v21_ra G08 (2 statements)

- line 63: `touched(X,Y) :- does(P,move(X,Y,X2,Y2))`
- line 64: `touched(X2,Y2) :- does(P,move(X,Y,X2,Y2))`

### lgref_v21_ra G09 (2 statements)

- line 70: `next(control(white)) :- true(control(black))`
- line 71: `next(control(black)) :- true(control(white))`


## lgref_v22 by group

### lgref_v22 G00 (21 statements)

- line 88: `init(cell(1,1,white))`
- line 89: `init(cell(2,1,white))`
- line 90: `init(cell(3,1,white))`
- line 91: `init(cell(4,1,white))`
- line 92: `init(cell(5,1,white))`
- line 93: `init(cell(1,2,white))`
- line 94: `init(cell(2,2,white))`
- line 95: `init(cell(3,2,white))`
- line 96: `init(cell(4,2,white))`
- line 97: `init(cell(5,2,white))`
- line 98: `init(cell(1,4,black))`
- line 99: `init(cell(2,4,black))`
- line 100: `init(cell(3,4,black))`
- line 101: `init(cell(4,4,black))`
- line 102: `init(cell(5,4,black))`
- line 103: `init(cell(1,5,black))`
- line 104: `init(cell(2,5,black))`
- line 105: `init(cell(3,5,black))`
- line 106: `init(cell(4,5,black))`
- line 107: `init(cell(5,5,black))`
- line 108: `init(control(white))`

### lgref_v22 G01 (15 statements)

- line 44: `opponent(white,black)` (also used by G02)
- line 45: `opponent(black,white)` (also used by G02)
- line 74: `goalrow(white,5)`
- line 75: `goalrow(black,1)`
- line 76: `arrived(P) :- goalrow(P,Y) & true(cell(X,Y,P))`
- line 77: `mobile(P) :- straight(P,X,Y,X2,Y2)`
- line 78: `mobile(P) :- diagonal(P,X,Y,X2,Y2)`
- line 79: `mobile(P) :- capture(P,X,Y,X2,Y2)`
- line 80: `stuck(P) :- true(control(P)) & ~mobile(P)`
- line 81: `terminal :- arrived(P)`
- line 82: `terminal :- stuck(P)`
- line 83: `goal(P,100) :- arrived(P)`
- line 84: `goal(P,100) :- opponent(P,Q) & stuck(Q)`
- line 85: `goal(P,0) :- opponent(P,Q) & arrived(Q)`
- line 86: `goal(P,0) :- stuck(P)`

### lgref_v22 G02 (10 statements)

- line 52: `straight(P,X,Y,X,Y2) :- true(cell(X,Y,P)) & forward(P,Y,Y2) & empty(X,Y2)` (also used by G01)
- line 53: `diagonal(P,X,Y,X2,Y2) :- true(cell(X,Y,P)) & forward(P,Y,Y2) & beside(X,X2) & empty(X2,Y2)` (also used by G01, G03, G04)
- line 54: `capture(P,X,Y,X2,Y2) :- true(cell(X,Y,P)) & forward(P,Y,Y2) & beside(X,X2) & opponent(P,Q) & true(cell(X2,Y2,Q))` (also used by G01, G03, G04)
- line 57: `legal(P,move(X,Y,X2,Y2)) :- true(control(P)) & straight(P,X,Y,X2,Y2)`
- line 58: `legal(P,move(X,Y,X2,Y2)) :- true(control(P)) & diagonal(P,X,Y,X2,Y2)`
- line 59: `legal(P,move(X,Y,X2,Y2)) :- true(control(P)) & capture(P,X,Y,X2,Y2)`
- line 62: `next(cell(X2,Y2,P)) :- does(P,move(X,Y,X2,Y2))` (also used by G00, G07)
- line 63: `touched(X,Y) :- does(P,move(X,Y,X2,Y2))` (also used by G00, G07)
- line 64: `touched(X2,Y2) :- does(P,move(X,Y,X2,Y2))` (also used by G00, G07)
- line 65: `next(cell(X,Y,Z)) :- true(cell(X,Y,Z)) & ~touched(X,Y)`

### lgref_v22 G03 (9 statements)

- line 28: `forward(white,1,2)` (also used by G02)
- line 29: `forward(white,2,3)` (also used by G02)
- line 30: `forward(white,3,4)` (also used by G02)
- line 31: `forward(white,4,5)` (also used by G02)
- line 32: `forward(black,5,4)` (also used by G02)
- line 33: `forward(black,4,3)` (also used by G02)
- line 34: `forward(black,3,2)` (also used by G02)
- line 35: `forward(black,2,1)` (also used by G02)
- line 49: `empty(X,Y) :- index(X) & index(Y) & ~occupied(X,Y)` (also used by G02)

### lgref_v22 G04 (8 statements)

- line 36: `beside(1,2)` (also used by G02)
- line 37: `beside(2,1)` (also used by G02)
- line 38: `beside(2,3)` (also used by G02)
- line 39: `beside(3,2)` (also used by G02)
- line 40: `beside(3,4)` (also used by G02)
- line 41: `beside(4,3)` (also used by G02)
- line 42: `beside(4,5)` (also used by G02)
- line 43: `beside(5,4)` (also used by G02)

### lgref_v22 G05 (6 statements)

- line 23: `index(1)` (also used by G03)
- line 24: `index(2)` (also used by G03)
- line 25: `index(3)` (also used by G03)
- line 26: `index(4)` (also used by G03)
- line 27: `index(5)` (also used by G03)
- line 48: `occupied(X,Y) :- true(cell(X,Y,P))` (also used by G03)

### lgref_v22 G06 (2 statements)

- line 19: `role(white)`
- line 20: `role(black)`

### lgref_v22 G07 (2 statements)

- line 68: `legal(white,noop) :- true(control(black))`
- line 69: `legal(black,noop) :- true(control(white))`

### lgref_v22 G08 (2 statements)

- line 70: `next(control(white)) :- true(control(black))`
- line 71: `next(control(black)) :- true(control(white))`

