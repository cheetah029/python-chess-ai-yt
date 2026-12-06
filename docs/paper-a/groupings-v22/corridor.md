# corridor -- groupings

File: `lgref/identify/testgames/corridor.gdl`. Line numbers are lines of that file.

- **lgref**: 10 groups, 0 statements in no group
- **lgref_v21_ra**: 10 groups, 0 statements in no group
- **lgref_v22**: 10 groups, 0 statements in no group

## Side by side

| line | statement | lgref | lgref_v21_ra | lgref_v22 |
|---|---|---|---|---|
| 48 | `role(white)` | G07 | G08 | G08 |
| 49 | `role(black)` | G07 | G08 | G08 |
| 52 | `succ(0,1)` | G00 | G00 | G01 |
| 53 | `succ(1,2)` | G00 | G00 | G01 |
| 54 | `succ(2,3)` | G00 | G00 | G01 |
| 55 | `succ(3,4)` | G00 | G00 | G01 |
| 56 | `succ(4,5)` | G00 | G00 | G01 |
| 57 | `succ(5,6)` | G00 | G00 | G01 |
| 58 | `succ(6,7)` | G00 | G00 | G01 |
| 59 | `plus2(A,C) :- succ(A,B) & succ(B,C)` | G00 | G00 | G04 |
| 62 | `legal(P,step(1)) :- true(control(P)) & true(at(P,A)) & succ(A,B) & inside(B) & clear(P,B)` | G08 | G02 | G05 |
| 63 | `legal(P,step(2)) :- true(control(P)) & true(at(P,A)) & plus2(A,C) & inside(C) & clear(P,C) & true(fresh(P))` | G03, G09 | G02 | G04 |
| 64 | `legal(P,hold) :- true(control(P))` | G04 | G04 | G07 |
| 65 | `legal(white,wait) :- true(control(black))` | G04 | G04 | G02 |
| 66 | `legal(black,wait) :- true(control(white))` | G04 | G04 | G02 |
| 69 | `inside(0)` | G01 | G01 | G00 |
| 70 | `inside(1)` | G01 | G01 | G00 |
| 71 | `inside(2)` | G01 | G01 | G00 |
| 72 | `inside(3)` | G01 | G01 | G00 |
| 73 | `inside(4)` | G01 | G01 | G00 |
| 74 | `inside(5)` | G01 | G01 | G00 |
| 75 | `inside(6)` | G01 | G01 | G00 |
| 76 | `inside(7)` | G01 | G01 | G00 |
| 79 | `clear(P,S) :- true(at(Q,T)) & distinct(P,Q) & distinct(S,T)` | G08, G09 | G02 | G05 |
| 83 | `next(stale(P)) :- does(P,step(2))` | G04, G08, G09 | G02 | G04 |
| 84 | `next(stale(P)) :- does(P,wait) & true(stale(P))` | G04, G08 | G04 | G02 |
| 85 | `next(fresh(P)) :- does(P,step(1))` | G03, G09 | G06 | G05 |
| 86 | `next(fresh(P)) :- does(P,hold)` | G03 | G06 | G07 |
| 87 | `next(fresh(P)) :- does(P,wait) & true(fresh(P))` | G03, G04 | G06 | G02 |
| 93 | `next(at(P,B)) :- does(P,step(1)) & true(at(P,A)) & succ(A,B)` | G00, G02 | G02 | G05 |
| 94 | `next(at(P,C)) :- does(P,step(2)) & true(at(P,A)) & plus2(A,C)` | G02 | G07 | G04 |
| 95 | `next(at(P,A)) :- does(P,hold) & true(at(P,A))` | G02 | G07 | G07 |
| 96 | `next(at(P,A)) :- does(P,wait) & true(at(P,A))` | G02, G04 | G07 | G02 |
| 99 | `next(control(white)) :- true(control(black))` | G06 | G09 | G09 |
| 100 | `next(control(black)) :- true(control(white))` | G06 | G09 | G09 |
| 103 | `home(P) :- true(at(P,7))` | G05 | G05 | G06 |
| 104 | `terminal :- home(white)` | G05 | G05 | G06 |
| 105 | `terminal :- home(black)` | G05 | G05 | G06 |
| 106 | `goal(P,100) :- home(P)` | G05 | G05 | G06 |
| 108 | `init(at(white,0))` | G02 | G03 | G03 |
| 109 | `init(at(black,2))` | G02 | G03 | G03 |
| 110 | `init(fresh(white))` | G03 | G03 | G03 |
| 111 | `init(fresh(black))` | G03 | G03 | G03 |
| 112 | `init(control(white))` | G06 | G03 | G03 |

## lgref by group

### lgref G00 (9 statements)

- line 52: `succ(0,1)`
- line 53: `succ(1,2)`
- line 54: `succ(2,3)`
- line 55: `succ(3,4)`
- line 56: `succ(4,5)`
- line 57: `succ(5,6)`
- line 58: `succ(6,7)`
- line 59: `plus2(A,C) :- succ(A,B) & succ(B,C)`
- line 93: `next(at(P,B)) :- does(P,step(1)) & true(at(P,A)) & succ(A,B)` (also in G02)

### lgref G01 (8 statements)

- line 69: `inside(0)`
- line 70: `inside(1)`
- line 71: `inside(2)`
- line 72: `inside(3)`
- line 73: `inside(4)`
- line 74: `inside(5)`
- line 75: `inside(6)`
- line 76: `inside(7)`

### lgref G02 (6 statements)

- line 93: `next(at(P,B)) :- does(P,step(1)) & true(at(P,A)) & succ(A,B)` (also in G00)
- line 94: `next(at(P,C)) :- does(P,step(2)) & true(at(P,A)) & plus2(A,C)`
- line 95: `next(at(P,A)) :- does(P,hold) & true(at(P,A))`
- line 96: `next(at(P,A)) :- does(P,wait) & true(at(P,A))` (also in G04)
- line 108: `init(at(white,0))`
- line 109: `init(at(black,2))`

### lgref G03 (6 statements)

- line 63: `legal(P,step(2)) :- true(control(P)) & true(at(P,A)) & plus2(A,C) & inside(C) & clear(P,C) & true(fresh(P))` (also in G09)
- line 85: `next(fresh(P)) :- does(P,step(1))` (also in G09)
- line 86: `next(fresh(P)) :- does(P,hold)`
- line 87: `next(fresh(P)) :- does(P,wait) & true(fresh(P))` (also in G04)
- line 110: `init(fresh(white))`
- line 111: `init(fresh(black))`

### lgref G04 (7 statements)

- line 64: `legal(P,hold) :- true(control(P))`
- line 65: `legal(white,wait) :- true(control(black))`
- line 66: `legal(black,wait) :- true(control(white))`
- line 83: `next(stale(P)) :- does(P,step(2))` (also in G08, G09)
- line 84: `next(stale(P)) :- does(P,wait) & true(stale(P))` (also in G08)
- line 87: `next(fresh(P)) :- does(P,wait) & true(fresh(P))` (also in G03)
- line 96: `next(at(P,A)) :- does(P,wait) & true(at(P,A))` (also in G02)

### lgref G05 (4 statements)

- line 103: `home(P) :- true(at(P,7))`
- line 104: `terminal :- home(white)`
- line 105: `terminal :- home(black)`
- line 106: `goal(P,100) :- home(P)`

### lgref G06 (3 statements)

- line 99: `next(control(white)) :- true(control(black))`
- line 100: `next(control(black)) :- true(control(white))`
- line 112: `init(control(white))`

### lgref G07 (2 statements)

- line 48: `role(white)`
- line 49: `role(black)`

### lgref G08 (4 statements)

- line 62: `legal(P,step(1)) :- true(control(P)) & true(at(P,A)) & succ(A,B) & inside(B) & clear(P,B)`
- line 79: `clear(P,S) :- true(at(Q,T)) & distinct(P,Q) & distinct(S,T)` (also in G09)
- line 83: `next(stale(P)) :- does(P,step(2))` (also in G04, G09)
- line 84: `next(stale(P)) :- does(P,wait) & true(stale(P))` (also in G04)

### lgref G09 (4 statements)

- line 63: `legal(P,step(2)) :- true(control(P)) & true(at(P,A)) & plus2(A,C) & inside(C) & clear(P,C) & true(fresh(P))` (also in G03)
- line 79: `clear(P,S) :- true(at(Q,T)) & distinct(P,Q) & distinct(S,T)` (also in G08)
- line 83: `next(stale(P)) :- does(P,step(2))` (also in G04, G08)
- line 85: `next(fresh(P)) :- does(P,step(1))` (also in G03)


## lgref_v21_ra by group

### lgref_v21_ra G00 (8 statements)

- line 52: `succ(0,1)`
- line 53: `succ(1,2)`
- line 54: `succ(2,3)`
- line 55: `succ(3,4)`
- line 56: `succ(4,5)`
- line 57: `succ(5,6)`
- line 58: `succ(6,7)`
- line 59: `plus2(A,C) :- succ(A,B) & succ(B,C)`

### lgref_v21_ra G01 (8 statements)

- line 69: `inside(0)`
- line 70: `inside(1)`
- line 71: `inside(2)`
- line 72: `inside(3)`
- line 73: `inside(4)`
- line 74: `inside(5)`
- line 75: `inside(6)`
- line 76: `inside(7)`

### lgref_v21_ra G02 (5 statements)

- line 62: `legal(P,step(1)) :- true(control(P)) & true(at(P,A)) & succ(A,B) & inside(B) & clear(P,B)`
- line 63: `legal(P,step(2)) :- true(control(P)) & true(at(P,A)) & plus2(A,C) & inside(C) & clear(P,C) & true(fresh(P))`
- line 79: `clear(P,S) :- true(at(Q,T)) & distinct(P,Q) & distinct(S,T)`
- line 83: `next(stale(P)) :- does(P,step(2))`
- line 93: `next(at(P,B)) :- does(P,step(1)) & true(at(P,A)) & succ(A,B)`

### lgref_v21_ra G03 (5 statements)

- line 108: `init(at(white,0))`
- line 109: `init(at(black,2))`
- line 110: `init(fresh(white))`
- line 111: `init(fresh(black))`
- line 112: `init(control(white))`

### lgref_v21_ra G04 (4 statements)

- line 64: `legal(P,hold) :- true(control(P))`
- line 65: `legal(white,wait) :- true(control(black))`
- line 66: `legal(black,wait) :- true(control(white))`
- line 84: `next(stale(P)) :- does(P,wait) & true(stale(P))`

### lgref_v21_ra G05 (4 statements)

- line 103: `home(P) :- true(at(P,7))`
- line 104: `terminal :- home(white)`
- line 105: `terminal :- home(black)`
- line 106: `goal(P,100) :- home(P)`

### lgref_v21_ra G06 (3 statements)

- line 85: `next(fresh(P)) :- does(P,step(1))`
- line 86: `next(fresh(P)) :- does(P,hold)`
- line 87: `next(fresh(P)) :- does(P,wait) & true(fresh(P))`

### lgref_v21_ra G07 (3 statements)

- line 94: `next(at(P,C)) :- does(P,step(2)) & true(at(P,A)) & plus2(A,C)`
- line 95: `next(at(P,A)) :- does(P,hold) & true(at(P,A))`
- line 96: `next(at(P,A)) :- does(P,wait) & true(at(P,A))`

### lgref_v21_ra G08 (2 statements)

- line 48: `role(white)`
- line 49: `role(black)`

### lgref_v21_ra G09 (2 statements)

- line 99: `next(control(white)) :- true(control(black))`
- line 100: `next(control(black)) :- true(control(white))`


## lgref_v22 by group

### lgref_v22 G00 (8 statements)

- line 69: `inside(0)` (also used by G04, G05)
- line 70: `inside(1)` (also used by G04, G05)
- line 71: `inside(2)` (also used by G04, G05)
- line 72: `inside(3)` (also used by G04, G05)
- line 73: `inside(4)` (also used by G04, G05)
- line 74: `inside(5)` (also used by G04, G05)
- line 75: `inside(6)` (also used by G04, G05)
- line 76: `inside(7)` (also used by G04, G05)

### lgref_v22 G01 (7 statements)

- line 52: `succ(0,1)` (also used by G04, G05)
- line 53: `succ(1,2)` (also used by G04, G05)
- line 54: `succ(2,3)` (also used by G04, G05)
- line 55: `succ(3,4)` (also used by G04, G05)
- line 56: `succ(4,5)` (also used by G04, G05)
- line 57: `succ(5,6)` (also used by G04, G05)
- line 58: `succ(6,7)` (also used by G04, G05)

### lgref_v22 G02 (5 statements)

- line 65: `legal(white,wait) :- true(control(black))`
- line 66: `legal(black,wait) :- true(control(white))`
- line 84: `next(stale(P)) :- does(P,wait) & true(stale(P))` (also used by G04, G05)
- line 87: `next(fresh(P)) :- does(P,wait) & true(fresh(P))` (also used by G07)
- line 96: `next(at(P,A)) :- does(P,wait) & true(at(P,A))` (also used by G07)

### lgref_v22 G03 (5 statements)

- line 108: `init(at(white,0))`
- line 109: `init(at(black,2))`
- line 110: `init(fresh(white))`
- line 111: `init(fresh(black))`
- line 112: `init(control(white))`

### lgref_v22 G04 (4 statements)

- line 59: `plus2(A,C) :- succ(A,B) & succ(B,C)`
- line 63: `legal(P,step(2)) :- true(control(P)) & true(at(P,A)) & plus2(A,C) & inside(C) & clear(P,C) & true(fresh(P))` (also used by G02, G03, G05, G07)
- line 83: `next(stale(P)) :- does(P,step(2))` (also used by G02, G05, G07)
- line 94: `next(at(P,C)) :- does(P,step(2)) & true(at(P,A)) & plus2(A,C)`

### lgref_v22 G05 (4 statements)

- line 62: `legal(P,step(1)) :- true(control(P)) & true(at(P,A)) & succ(A,B) & inside(B) & clear(P,B)`
- line 79: `clear(P,S) :- true(at(Q,T)) & distinct(P,Q) & distinct(S,T)` (also used by G04)
- line 85: `next(fresh(P)) :- does(P,step(1))` (also used by G04)
- line 93: `next(at(P,B)) :- does(P,step(1)) & true(at(P,A)) & succ(A,B)` (also used by G01, G02, G03, G04, G07)

### lgref_v22 G06 (4 statements)

- line 103: `home(P) :- true(at(P,7))`
- line 104: `terminal :- home(white)`
- line 105: `terminal :- home(black)`
- line 106: `goal(P,100) :- home(P)`

### lgref_v22 G07 (3 statements)

- line 64: `legal(P,hold) :- true(control(P))`
- line 86: `next(fresh(P)) :- does(P,hold)`
- line 95: `next(at(P,A)) :- does(P,hold) & true(at(P,A))`

### lgref_v22 G08 (2 statements)

- line 48: `role(white)`
- line 49: `role(black)`

### lgref_v22 G09 (2 statements)

- line 99: `next(control(white)) :- true(control(black))`
- line 100: `next(control(black)) :- true(control(white))`

