# nim -- groupings

File: `lgref/identify/testgames/nim.gdl`. Line numbers are lines of that file.

- **lgref**: 8 groups, 0 statements in no group
- **lgref_v21_ra**: 8 groups, 0 statements in no group
- **lgref_v22**: 7 groups, 0 statements in no group

## Side by side

| line | statement | lgref | lgref_v21_ra | lgref_v22 |
|---|---|---|---|---|
| 6 | `role(first)` | G03 | G03 | G03 |
| 7 | `role(second)` | G03 | G03 | G03 |
| 8 | `legal(P,take(1)) :- true(control(P)) & true(pile(N)) & positive(N)` | G01, G04, G05 | G01 | G00 |
| 9 | `legal(P,take(2)) :- true(control(P)) & true(pile(N)) & atleast2(N)` | G01, G04, G05 | G01 | G01 |
| 10 | `legal(first,noop) :- true(control(second))` | G01, G04 | G04 | G04 |
| 11 | `legal(second,noop) :- true(control(first))` | G01, G04 | G04 | G04 |
| 12 | `next(pile(M)) :- does(P,take(1)) & true(pile(N)) & succ(M,N)` | G05 | G01 | G00 |
| 13 | `next(pile(M)) :- does(P,take(2)) & true(pile(N)) & succ(K,N) & succ(M,K)` | G04 | G01 | G01 |
| 14 | `succ(0,1)` | G02 | G00 | G01 |
| 15 | `succ(1,2)` | G02, G06 | G00 | G00 |
| 16 | `succ(2,3)` | G02, G06 | G00 | G00 |
| 17 | `succ(3,4)` | G02, G06 | G00 | G00 |
| 18 | `succ(4,5)` | G02, G06 | G00 | G01 |
| 19 | `positive(N) :- succ(M,N)` | G02, G06, G07 | G05 | G00 |
| 20 | `atleast2(N) :- succ(K,N) & positive(K)` | G02, G06, G07 | G05 | G01 |
| 21 | `next(control(first)) :- true(control(second))` | G00 | G06 | G05 |
| 22 | `next(control(second)) :- true(control(first))` | G00 | G06 | G05 |
| 23 | `empty_pile :- true(pile(0))` | G00 | G02 | G02 |
| 24 | `terminal :- empty_pile` | G00 | G02 | G02 |
| 25 | `goal(P,100) :- empty_pile & true(control(P))` | G00 | G02 | G02 |
| 26 | `init(pile(5))` | G04, G05 | G07 | G06 |
| 27 | `init(control(first))` | G00 | G07 | G06 |

## lgref by group

### lgref G00 (6 statements)

- line 21: `next(control(first)) :- true(control(second))`
- line 22: `next(control(second)) :- true(control(first))`
- line 23: `empty_pile :- true(pile(0))`
- line 24: `terminal :- empty_pile`
- line 25: `goal(P,100) :- empty_pile & true(control(P))`
- line 27: `init(control(first))`

### lgref G01 (4 statements)

- line 8: `legal(P,take(1)) :- true(control(P)) & true(pile(N)) & positive(N)` (also in G04, G05)
- line 9: `legal(P,take(2)) :- true(control(P)) & true(pile(N)) & atleast2(N)` (also in G04, G05)
- line 10: `legal(first,noop) :- true(control(second))` (also in G04)
- line 11: `legal(second,noop) :- true(control(first))` (also in G04)

### lgref G02 (7 statements)

- line 14: `succ(0,1)`
- line 15: `succ(1,2)` (also in G06)
- line 16: `succ(2,3)` (also in G06)
- line 17: `succ(3,4)` (also in G06)
- line 18: `succ(4,5)` (also in G06)
- line 19: `positive(N) :- succ(M,N)` (also in G06, G07)
- line 20: `atleast2(N) :- succ(K,N) & positive(K)` (also in G06, G07)

### lgref G03 (2 statements)

- line 6: `role(first)`
- line 7: `role(second)`

### lgref G04 (6 statements)

- line 8: `legal(P,take(1)) :- true(control(P)) & true(pile(N)) & positive(N)` (also in G01, G05)
- line 9: `legal(P,take(2)) :- true(control(P)) & true(pile(N)) & atleast2(N)` (also in G01, G05)
- line 10: `legal(first,noop) :- true(control(second))` (also in G01)
- line 11: `legal(second,noop) :- true(control(first))` (also in G01)
- line 13: `next(pile(M)) :- does(P,take(2)) & true(pile(N)) & succ(K,N) & succ(M,K)`
- line 26: `init(pile(5))` (also in G05)

### lgref G05 (4 statements)

- line 8: `legal(P,take(1)) :- true(control(P)) & true(pile(N)) & positive(N)` (also in G01, G04)
- line 9: `legal(P,take(2)) :- true(control(P)) & true(pile(N)) & atleast2(N)` (also in G01, G04)
- line 12: `next(pile(M)) :- does(P,take(1)) & true(pile(N)) & succ(M,N)`
- line 26: `init(pile(5))` (also in G04)

### lgref G06 (6 statements)

- line 15: `succ(1,2)` (also in G02)
- line 16: `succ(2,3)` (also in G02)
- line 17: `succ(3,4)` (also in G02)
- line 18: `succ(4,5)` (also in G02)
- line 19: `positive(N) :- succ(M,N)` (also in G02, G07)
- line 20: `atleast2(N) :- succ(K,N) & positive(K)` (also in G02, G07)

### lgref G07 (2 statements)

- line 19: `positive(N) :- succ(M,N)` (also in G02, G06)
- line 20: `atleast2(N) :- succ(K,N) & positive(K)` (also in G02, G06)


## lgref_v21_ra by group

### lgref_v21_ra G00 (5 statements)

- line 14: `succ(0,1)`
- line 15: `succ(1,2)`
- line 16: `succ(2,3)`
- line 17: `succ(3,4)`
- line 18: `succ(4,5)`

### lgref_v21_ra G01 (4 statements)

- line 8: `legal(P,take(1)) :- true(control(P)) & true(pile(N)) & positive(N)`
- line 9: `legal(P,take(2)) :- true(control(P)) & true(pile(N)) & atleast2(N)`
- line 12: `next(pile(M)) :- does(P,take(1)) & true(pile(N)) & succ(M,N)`
- line 13: `next(pile(M)) :- does(P,take(2)) & true(pile(N)) & succ(K,N) & succ(M,K)`

### lgref_v21_ra G02 (3 statements)

- line 23: `empty_pile :- true(pile(0))`
- line 24: `terminal :- empty_pile`
- line 25: `goal(P,100) :- empty_pile & true(control(P))`

### lgref_v21_ra G03 (2 statements)

- line 6: `role(first)`
- line 7: `role(second)`

### lgref_v21_ra G04 (2 statements)

- line 10: `legal(first,noop) :- true(control(second))`
- line 11: `legal(second,noop) :- true(control(first))`

### lgref_v21_ra G05 (2 statements)

- line 19: `positive(N) :- succ(M,N)`
- line 20: `atleast2(N) :- succ(K,N) & positive(K)`

### lgref_v21_ra G06 (2 statements)

- line 21: `next(control(first)) :- true(control(second))`
- line 22: `next(control(second)) :- true(control(first))`

### lgref_v21_ra G07 (2 statements)

- line 26: `init(pile(5))`
- line 27: `init(control(first))`


## lgref_v22 by group

### lgref_v22 G00 (6 statements)

- line 8: `legal(P,take(1)) :- true(control(P)) & true(pile(N)) & positive(N)` (also used by G04)
- line 12: `next(pile(M)) :- does(P,take(1)) & true(pile(N)) & succ(M,N)`
- line 15: `succ(1,2)` (also used by G01)
- line 16: `succ(2,3)` (also used by G01)
- line 17: `succ(3,4)` (also used by G01)
- line 19: `positive(N) :- succ(M,N)` (also used by G01)

### lgref_v22 G01 (5 statements)

- line 9: `legal(P,take(2)) :- true(control(P)) & true(pile(N)) & atleast2(N)` (also used by G04)
- line 13: `next(pile(M)) :- does(P,take(2)) & true(pile(N)) & succ(K,N) & succ(M,K)`
- line 14: `succ(0,1)` (also used by G00)
- line 18: `succ(4,5)` (also used by G00)
- line 20: `atleast2(N) :- succ(K,N) & positive(K)`

### lgref_v22 G02 (3 statements)

- line 23: `empty_pile :- true(pile(0))`
- line 24: `terminal :- empty_pile`
- line 25: `goal(P,100) :- empty_pile & true(control(P))`

### lgref_v22 G03 (2 statements)

- line 6: `role(first)`
- line 7: `role(second)`

### lgref_v22 G04 (2 statements)

- line 10: `legal(first,noop) :- true(control(second))`
- line 11: `legal(second,noop) :- true(control(first))`

### lgref_v22 G05 (2 statements)

- line 21: `next(control(first)) :- true(control(second))`
- line 22: `next(control(second)) :- true(control(first))`

### lgref_v22 G06 (2 statements)

- line 26: `init(pile(5))`
- line 27: `init(control(first))`

