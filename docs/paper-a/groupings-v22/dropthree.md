# dropthree -- groupings

File: `lgref/identify/testgames/dropthree.gdl`. Line numbers are lines of that file.

- **lgref**: 6 groups, 0 statements in no group
- **lgref_v21_ra**: 7 groups, 0 statements in no group
- **lgref_v22**: 8 groups, 0 statements in no group

## Side by side

| line | statement | lgref | lgref_v21_ra | lgref_v22 |
|---|---|---|---|---|
| 16 | `role(red)` | G05 | G05 | G04 |
| 17 | `role(yellow)` | G05 | G05 | G04 |
| 21 | `legal(P,drop(C)) :- true(control(P)) & landing(C,R)` | G02 | G02 | G02 |
| 22 | `next(cell(C,R,r)) :- does(red,drop(C)) & landing(C,R)` | G00, G02 | G04 | G02 |
| 23 | `next(cell(C,R,y)) :- does(yellow,drop(C)) & landing(C,R)` | G00, G02 | G04 | G02 |
| 24 | `next(cell(C,R,W)) :- true(cell(C,R,W)) & distinct(W,b)` | G00 | G04 | G02 |
| 25 | `next(cell(C,R,b)) :- true(cell(C,R,b)) & does(P,drop(D)) & distinct(C,D)` | G00, G02 | G04 | G02 |
| 26 | `next(cell(C,R,b)) :- true(cell(C,R,b)) & does(P,drop(C)) & ~landing(C,R)` | G00, G02 | G04 | G02 |
| 29 | `below(1,2)` | G02 | G02 | G05 |
| 30 | `below(2,3)` | G02 | G02 | G05 |
| 31 | `landing(C,1) :- true(cell(C,1,b))` | G02 | G02 | G02 |
| 32 | `landing(C,R) :- true(cell(C,R,b)) & below(Q,R) & ~true(cell(C,Q,b))` | G02 | G02 | G02 |
| 35 | `legal(red,noop) :- true(control(yellow))` | G02 | G02 | G06 |
| 36 | `legal(yellow,noop) :- true(control(red))` | G02 | G02 | G06 |
| 37 | `next(control(red)) :- true(control(yellow))` | G04 | G06 | G07 |
| 38 | `next(control(yellow)) :- true(control(red))` | G04 | G06 | G07 |
| 41 | `right(1,2)` | G03 | G03 | G03 |
| 42 | `right(2,3)` | G03 | G03 | G03 |
| 43 | `right(3,4)` | G03 | G03 | G03 |
| 44 | `hline(W) :- right(A,B) & right(B,C) & true(cell(A,R,W)) & true(cell(B,R,W)) & true(cell(C,R,W)) & distinct(W,b)` | G01, G03 | G03 | G00 |
| 45 | `vline(W) :- true(cell(C,1,W)) & true(cell(C,2,W)) & true(cell(C,3,W)) & distinct(W,b)` | G01 | G01 | G00 |
| 46 | `dline(W) :- right(A,B) & right(B,C) & true(cell(A,1,W)) & true(cell(B,2,W)) & true(cell(C,3,W)) & distinct(W,b)` | G03 | G03 | G00 |
| 47 | `dline(W) :- right(A,B) & right(B,C) & true(cell(A,3,W)) & true(cell(B,2,W)) & true(cell(C,1,W)) & distinct(W,b)` | G03 | G03 | G00 |
| 48 | `line(W) :- hline(W)` | G01 | G01 | G00 |
| 49 | `line(W) :- vline(W)` | G01 | G01 | G00 |
| 50 | `line(W) :- dline(W)` | G01 | G01 | G00 |
| 53 | `open :- true(cell(C,R,b))` | G01 | G01 | G00 |
| 54 | `terminal :- line(r)` | G01 | G01 | G00 |
| 55 | `terminal :- line(y)` | G01 | G01 | G00 |
| 56 | `terminal :- ~open` | G01 | G01 | G00 |
| 57 | `goal(red,100) :- line(r)` | G01 | G01 | G00 |
| 58 | `goal(yellow,100) :- line(y)` | G01 | G01 | G00 |
| 60 | `init(cell(1,1,b))` | G00 | G00 | G01 |
| 61 | `init(cell(1,2,b))` | G00 | G00 | G01 |
| 62 | `init(cell(1,3,b))` | G00 | G00 | G01 |
| 63 | `init(cell(2,1,b))` | G00 | G00 | G01 |
| 64 | `init(cell(2,2,b))` | G00 | G00 | G01 |
| 65 | `init(cell(2,3,b))` | G00 | G00 | G01 |
| 66 | `init(cell(3,1,b))` | G00 | G00 | G01 |
| 67 | `init(cell(3,2,b))` | G00 | G00 | G01 |
| 68 | `init(cell(3,3,b))` | G00 | G00 | G01 |
| 69 | `init(cell(4,1,b))` | G00 | G00 | G01 |
| 70 | `init(cell(4,2,b))` | G00 | G00 | G01 |
| 71 | `init(cell(4,3,b))` | G00 | G00 | G01 |
| 72 | `init(control(red))` | G04 | G00 | G01 |

## lgref by group

### lgref G00 (17 statements)

- line 22: `next(cell(C,R,r)) :- does(red,drop(C)) & landing(C,R)` (also in G02)
- line 23: `next(cell(C,R,y)) :- does(yellow,drop(C)) & landing(C,R)` (also in G02)
- line 24: `next(cell(C,R,W)) :- true(cell(C,R,W)) & distinct(W,b)`
- line 25: `next(cell(C,R,b)) :- true(cell(C,R,b)) & does(P,drop(D)) & distinct(C,D)` (also in G02)
- line 26: `next(cell(C,R,b)) :- true(cell(C,R,b)) & does(P,drop(C)) & ~landing(C,R)` (also in G02)
- line 60: `init(cell(1,1,b))`
- line 61: `init(cell(1,2,b))`
- line 62: `init(cell(1,3,b))`
- line 63: `init(cell(2,1,b))`
- line 64: `init(cell(2,2,b))`
- line 65: `init(cell(2,3,b))`
- line 66: `init(cell(3,1,b))`
- line 67: `init(cell(3,2,b))`
- line 68: `init(cell(3,3,b))`
- line 69: `init(cell(4,1,b))`
- line 70: `init(cell(4,2,b))`
- line 71: `init(cell(4,3,b))`

### lgref G01 (11 statements)

- line 44: `hline(W) :- right(A,B) & right(B,C) & true(cell(A,R,W)) & true(cell(B,R,W)) & true(cell(C,R,W)) & distinct(W,b)` (also in G03)
- line 45: `vline(W) :- true(cell(C,1,W)) & true(cell(C,2,W)) & true(cell(C,3,W)) & distinct(W,b)`
- line 48: `line(W) :- hline(W)`
- line 49: `line(W) :- vline(W)`
- line 50: `line(W) :- dline(W)`
- line 53: `open :- true(cell(C,R,b))`
- line 54: `terminal :- line(r)`
- line 55: `terminal :- line(y)`
- line 56: `terminal :- ~open`
- line 57: `goal(red,100) :- line(r)`
- line 58: `goal(yellow,100) :- line(y)`

### lgref G02 (11 statements)

- line 21: `legal(P,drop(C)) :- true(control(P)) & landing(C,R)`
- line 22: `next(cell(C,R,r)) :- does(red,drop(C)) & landing(C,R)` (also in G00)
- line 23: `next(cell(C,R,y)) :- does(yellow,drop(C)) & landing(C,R)` (also in G00)
- line 25: `next(cell(C,R,b)) :- true(cell(C,R,b)) & does(P,drop(D)) & distinct(C,D)` (also in G00)
- line 26: `next(cell(C,R,b)) :- true(cell(C,R,b)) & does(P,drop(C)) & ~landing(C,R)` (also in G00)
- line 29: `below(1,2)`
- line 30: `below(2,3)`
- line 31: `landing(C,1) :- true(cell(C,1,b))`
- line 32: `landing(C,R) :- true(cell(C,R,b)) & below(Q,R) & ~true(cell(C,Q,b))`
- line 35: `legal(red,noop) :- true(control(yellow))`
- line 36: `legal(yellow,noop) :- true(control(red))`

### lgref G03 (6 statements)

- line 41: `right(1,2)`
- line 42: `right(2,3)`
- line 43: `right(3,4)`
- line 44: `hline(W) :- right(A,B) & right(B,C) & true(cell(A,R,W)) & true(cell(B,R,W)) & true(cell(C,R,W)) & distinct(W,b)` (also in G01)
- line 46: `dline(W) :- right(A,B) & right(B,C) & true(cell(A,1,W)) & true(cell(B,2,W)) & true(cell(C,3,W)) & distinct(W,b)`
- line 47: `dline(W) :- right(A,B) & right(B,C) & true(cell(A,3,W)) & true(cell(B,2,W)) & true(cell(C,1,W)) & distinct(W,b)`

### lgref G04 (3 statements)

- line 37: `next(control(red)) :- true(control(yellow))`
- line 38: `next(control(yellow)) :- true(control(red))`
- line 72: `init(control(red))`

### lgref G05 (2 statements)

- line 16: `role(red)`
- line 17: `role(yellow)`


## lgref_v21_ra by group

### lgref_v21_ra G00 (13 statements)

- line 60: `init(cell(1,1,b))`
- line 61: `init(cell(1,2,b))`
- line 62: `init(cell(1,3,b))`
- line 63: `init(cell(2,1,b))`
- line 64: `init(cell(2,2,b))`
- line 65: `init(cell(2,3,b))`
- line 66: `init(cell(3,1,b))`
- line 67: `init(cell(3,2,b))`
- line 68: `init(cell(3,3,b))`
- line 69: `init(cell(4,1,b))`
- line 70: `init(cell(4,2,b))`
- line 71: `init(cell(4,3,b))`
- line 72: `init(control(red))`

### lgref_v21_ra G01 (10 statements)

- line 45: `vline(W) :- true(cell(C,1,W)) & true(cell(C,2,W)) & true(cell(C,3,W)) & distinct(W,b)`
- line 48: `line(W) :- hline(W)`
- line 49: `line(W) :- vline(W)`
- line 50: `line(W) :- dline(W)`
- line 53: `open :- true(cell(C,R,b))`
- line 54: `terminal :- line(r)`
- line 55: `terminal :- line(y)`
- line 56: `terminal :- ~open`
- line 57: `goal(red,100) :- line(r)`
- line 58: `goal(yellow,100) :- line(y)`

### lgref_v21_ra G02 (7 statements)

- line 21: `legal(P,drop(C)) :- true(control(P)) & landing(C,R)`
- line 29: `below(1,2)`
- line 30: `below(2,3)`
- line 31: `landing(C,1) :- true(cell(C,1,b))`
- line 32: `landing(C,R) :- true(cell(C,R,b)) & below(Q,R) & ~true(cell(C,Q,b))`
- line 35: `legal(red,noop) :- true(control(yellow))`
- line 36: `legal(yellow,noop) :- true(control(red))`

### lgref_v21_ra G03 (6 statements)

- line 41: `right(1,2)`
- line 42: `right(2,3)`
- line 43: `right(3,4)`
- line 44: `hline(W) :- right(A,B) & right(B,C) & true(cell(A,R,W)) & true(cell(B,R,W)) & true(cell(C,R,W)) & distinct(W,b)`
- line 46: `dline(W) :- right(A,B) & right(B,C) & true(cell(A,1,W)) & true(cell(B,2,W)) & true(cell(C,3,W)) & distinct(W,b)`
- line 47: `dline(W) :- right(A,B) & right(B,C) & true(cell(A,3,W)) & true(cell(B,2,W)) & true(cell(C,1,W)) & distinct(W,b)`

### lgref_v21_ra G04 (5 statements)

- line 22: `next(cell(C,R,r)) :- does(red,drop(C)) & landing(C,R)`
- line 23: `next(cell(C,R,y)) :- does(yellow,drop(C)) & landing(C,R)`
- line 24: `next(cell(C,R,W)) :- true(cell(C,R,W)) & distinct(W,b)`
- line 25: `next(cell(C,R,b)) :- true(cell(C,R,b)) & does(P,drop(D)) & distinct(C,D)`
- line 26: `next(cell(C,R,b)) :- true(cell(C,R,b)) & does(P,drop(C)) & ~landing(C,R)`

### lgref_v21_ra G05 (2 statements)

- line 16: `role(red)`
- line 17: `role(yellow)`

### lgref_v21_ra G06 (2 statements)

- line 37: `next(control(red)) :- true(control(yellow))`
- line 38: `next(control(yellow)) :- true(control(red))`


## lgref_v22 by group

### lgref_v22 G00 (13 statements)

- line 44: `hline(W) :- right(A,B) & right(B,C) & true(cell(A,R,W)) & true(cell(B,R,W)) & true(cell(C,R,W)) & distinct(W,b)`
- line 45: `vline(W) :- true(cell(C,1,W)) & true(cell(C,2,W)) & true(cell(C,3,W)) & distinct(W,b)`
- line 46: `dline(W) :- right(A,B) & right(B,C) & true(cell(A,1,W)) & true(cell(B,2,W)) & true(cell(C,3,W)) & distinct(W,b)`
- line 47: `dline(W) :- right(A,B) & right(B,C) & true(cell(A,3,W)) & true(cell(B,2,W)) & true(cell(C,1,W)) & distinct(W,b)`
- line 48: `line(W) :- hline(W)`
- line 49: `line(W) :- vline(W)`
- line 50: `line(W) :- dline(W)`
- line 53: `open :- true(cell(C,R,b))`
- line 54: `terminal :- line(r)`
- line 55: `terminal :- line(y)`
- line 56: `terminal :- ~open`
- line 57: `goal(red,100) :- line(r)`
- line 58: `goal(yellow,100) :- line(y)`

### lgref_v22 G01 (13 statements)

- line 60: `init(cell(1,1,b))`
- line 61: `init(cell(1,2,b))`
- line 62: `init(cell(1,3,b))`
- line 63: `init(cell(2,1,b))`
- line 64: `init(cell(2,2,b))`
- line 65: `init(cell(2,3,b))`
- line 66: `init(cell(3,1,b))`
- line 67: `init(cell(3,2,b))`
- line 68: `init(cell(3,3,b))`
- line 69: `init(cell(4,1,b))`
- line 70: `init(cell(4,2,b))`
- line 71: `init(cell(4,3,b))`
- line 72: `init(control(red))`

### lgref_v22 G02 (8 statements)

- line 21: `legal(P,drop(C)) :- true(control(P)) & landing(C,R)`
- line 22: `next(cell(C,R,r)) :- does(red,drop(C)) & landing(C,R)` (also used by G01, G05, G06)
- line 23: `next(cell(C,R,y)) :- does(yellow,drop(C)) & landing(C,R)` (also used by G01, G05, G06)
- line 24: `next(cell(C,R,W)) :- true(cell(C,R,W)) & distinct(W,b)`
- line 25: `next(cell(C,R,b)) :- true(cell(C,R,b)) & does(P,drop(D)) & distinct(C,D)` (also used by G01, G05, G06)
- line 26: `next(cell(C,R,b)) :- true(cell(C,R,b)) & does(P,drop(C)) & ~landing(C,R)` (also used by G01, G05, G06)
- line 31: `landing(C,1) :- true(cell(C,1,b))`
- line 32: `landing(C,R) :- true(cell(C,R,b)) & below(Q,R) & ~true(cell(C,Q,b))`

### lgref_v22 G03 (3 statements)

- line 41: `right(1,2)` (also used by G00)
- line 42: `right(2,3)` (also used by G00)
- line 43: `right(3,4)` (also used by G00)

### lgref_v22 G04 (2 statements)

- line 16: `role(red)`
- line 17: `role(yellow)`

### lgref_v22 G05 (2 statements)

- line 29: `below(1,2)` (also used by G02)
- line 30: `below(2,3)` (also used by G02)

### lgref_v22 G06 (2 statements)

- line 35: `legal(red,noop) :- true(control(yellow))`
- line 36: `legal(yellow,noop) :- true(control(red))`

### lgref_v22 G07 (2 statements)

- line 37: `next(control(red)) :- true(control(yellow))`
- line 38: `next(control(yellow)) :- true(control(red))`

