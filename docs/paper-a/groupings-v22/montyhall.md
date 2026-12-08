# montyhall -- groupings

File: `lgref/identify/testgames/montyhall.gdl`. Line numbers are lines of that file.

- **lgref**: 7 groups, 0 statements in no group
- **lgref_v21_ra**: 10 groups, 0 statements in no group
- **lgref_v22**: 11 groups, 0 statements in no group

## Side by side

| line | statement | lgref | lgref_v21_ra | lgref_v22 |
|---|---|---|---|---|
| 8 | `role(candidate)` | G06 | G07 | G08 |
| 9 | `role(random)` | G06 | G07 | G08 |
| 10 | `door(1)` | G02 | G02 | G01 |
| 11 | `door(2)` | G02 | G02 | G01 |
| 12 | `door(3)` | G02 | G02 | G01 |
| 13 | `init(closed(1))` | G04 | G01 | G00 |
| 14 | `init(closed(2))` | G04 | G01 | G00 |
| 15 | `init(closed(3))` | G04 | G01 | G00 |
| 16 | `init(step(1))` | G03 | G01 | G00 |
| 17 | `legal(random,hide_car(D)) :- true(step(1)) & door(D)` | G00, G02 | G03 | G02 |
| 18 | `legal(random,open_door(D)) :- true(step(2)) & true(closed(D)) & ~true(car(D)) & ~true(chosen(D))` | G00 | G00 | G03 |
| 19 | `legal(random,noop) :- true(step(3))` | G00 | G00 | G04 |
| 20 | `legal(candidate,choose(D)) :- true(step(1)) & door(D)` | G00, G02 | G08 | G09 |
| 21 | `legal(candidate,noop) :- true(step(2))` | G00 | G00 | G04 |
| 22 | `legal(candidate,noop) :- true(step(3))` | G00 | G00 | G04 |
| 23 | `legal(candidate,switch) :- true(step(3))` | G00, G05 | G04 | G05 |
| 24 | `sees(candidate,opened(D)) :- does(random,open_door(D))` | G00 | G00 | G03 |
| 25 | `next(car(D)) :- does(random,hide_car(D))` | G00, G01, G03, G05 | G03 | G02 |
| 26 | `next(car(D)) :- true(car(D))` | G01, G03 | G03 | G02 |
| 27 | `next(closed(D)) :- true(closed(D)) & ~does(random,open_door(D))` | G00, G04 | G00 | G03 |
| 28 | `next(chosen(D)) :- does(candidate,choose(D))` | G01, G02, G03, G05 | G08 | G09 |
| 29 | `next(chosen(D)) :- true(chosen(D)) & ~does(candidate,switch)` | G01, G05 | G04 | G05 |
| 30 | `next(chosen(D)) :- does(candidate,switch) & true(closed(D)) & ~true(chosen(D))` | G01, G05 | G04 | G05 |
| 31 | `next(step(2)) :- true(step(1))` | G03 | G05 | G06 |
| 32 | `next(step(3)) :- true(step(2))` | G03 | G05 | G06 |
| 33 | `next(step(4)) :- true(step(3))` | G03 | G05 | G06 |
| 34 | `terminal :- true(step(4))` | G01, G03 | G09 | G10 |
| 35 | `goal(candidate,100) :- true(chosen(D)) & true(car(D))` | G01 | G06 | G07 |
| 36 | `goal(candidate,0) :- true(chosen(D)) & ~true(car(D))` | G01 | G06 | G07 |
| 37 | `goal(random,0)` | G01 | G06 | G07 |

## lgref by group

### lgref G00 (10 statements)

- line 17: `legal(random,hide_car(D)) :- true(step(1)) & door(D)` (also in G02)
- line 18: `legal(random,open_door(D)) :- true(step(2)) & true(closed(D)) & ~true(car(D)) & ~true(chosen(D))`
- line 19: `legal(random,noop) :- true(step(3))`
- line 20: `legal(candidate,choose(D)) :- true(step(1)) & door(D)` (also in G02)
- line 21: `legal(candidate,noop) :- true(step(2))`
- line 22: `legal(candidate,noop) :- true(step(3))`
- line 23: `legal(candidate,switch) :- true(step(3))` (also in G05)
- line 24: `sees(candidate,opened(D)) :- does(random,open_door(D))`
- line 25: `next(car(D)) :- does(random,hide_car(D))` (also in G01, G03, G05)
- line 27: `next(closed(D)) :- true(closed(D)) & ~does(random,open_door(D))` (also in G04)

### lgref G01 (9 statements)

- line 25: `next(car(D)) :- does(random,hide_car(D))` (also in G00, G03, G05)
- line 26: `next(car(D)) :- true(car(D))` (also in G03)
- line 28: `next(chosen(D)) :- does(candidate,choose(D))` (also in G02, G03, G05)
- line 29: `next(chosen(D)) :- true(chosen(D)) & ~does(candidate,switch)` (also in G05)
- line 30: `next(chosen(D)) :- does(candidate,switch) & true(closed(D)) & ~true(chosen(D))` (also in G05)
- line 34: `terminal :- true(step(4))` (also in G03)
- line 35: `goal(candidate,100) :- true(chosen(D)) & true(car(D))`
- line 36: `goal(candidate,0) :- true(chosen(D)) & ~true(car(D))`
- line 37: `goal(random,0)`

### lgref G02 (6 statements)

- line 10: `door(1)`
- line 11: `door(2)`
- line 12: `door(3)`
- line 17: `legal(random,hide_car(D)) :- true(step(1)) & door(D)` (also in G00)
- line 20: `legal(candidate,choose(D)) :- true(step(1)) & door(D)` (also in G00)
- line 28: `next(chosen(D)) :- does(candidate,choose(D))` (also in G01, G03, G05)

### lgref G03 (8 statements)

- line 16: `init(step(1))`
- line 25: `next(car(D)) :- does(random,hide_car(D))` (also in G00, G01, G05)
- line 26: `next(car(D)) :- true(car(D))` (also in G01)
- line 28: `next(chosen(D)) :- does(candidate,choose(D))` (also in G01, G02, G05)
- line 31: `next(step(2)) :- true(step(1))`
- line 32: `next(step(3)) :- true(step(2))`
- line 33: `next(step(4)) :- true(step(3))`
- line 34: `terminal :- true(step(4))` (also in G01)

### lgref G04 (4 statements)

- line 13: `init(closed(1))`
- line 14: `init(closed(2))`
- line 15: `init(closed(3))`
- line 27: `next(closed(D)) :- true(closed(D)) & ~does(random,open_door(D))` (also in G00)

### lgref G05 (5 statements)

- line 23: `legal(candidate,switch) :- true(step(3))` (also in G00)
- line 25: `next(car(D)) :- does(random,hide_car(D))` (also in G00, G01, G03)
- line 28: `next(chosen(D)) :- does(candidate,choose(D))` (also in G01, G02, G03)
- line 29: `next(chosen(D)) :- true(chosen(D)) & ~does(candidate,switch)` (also in G01)
- line 30: `next(chosen(D)) :- does(candidate,switch) & true(closed(D)) & ~true(chosen(D))` (also in G01)

### lgref G06 (2 statements)

- line 8: `role(candidate)`
- line 9: `role(random)`


## lgref_v21_ra by group

### lgref_v21_ra G00 (6 statements)

- line 18: `legal(random,open_door(D)) :- true(step(2)) & true(closed(D)) & ~true(car(D)) & ~true(chosen(D))`
- line 19: `legal(random,noop) :- true(step(3))`
- line 21: `legal(candidate,noop) :- true(step(2))`
- line 22: `legal(candidate,noop) :- true(step(3))`
- line 24: `sees(candidate,opened(D)) :- does(random,open_door(D))`
- line 27: `next(closed(D)) :- true(closed(D)) & ~does(random,open_door(D))`

### lgref_v21_ra G01 (4 statements)

- line 13: `init(closed(1))`
- line 14: `init(closed(2))`
- line 15: `init(closed(3))`
- line 16: `init(step(1))`

### lgref_v21_ra G02 (3 statements)

- line 10: `door(1)`
- line 11: `door(2)`
- line 12: `door(3)`

### lgref_v21_ra G03 (3 statements)

- line 17: `legal(random,hide_car(D)) :- true(step(1)) & door(D)`
- line 25: `next(car(D)) :- does(random,hide_car(D))`
- line 26: `next(car(D)) :- true(car(D))`

### lgref_v21_ra G04 (3 statements)

- line 23: `legal(candidate,switch) :- true(step(3))`
- line 29: `next(chosen(D)) :- true(chosen(D)) & ~does(candidate,switch)`
- line 30: `next(chosen(D)) :- does(candidate,switch) & true(closed(D)) & ~true(chosen(D))`

### lgref_v21_ra G05 (3 statements)

- line 31: `next(step(2)) :- true(step(1))`
- line 32: `next(step(3)) :- true(step(2))`
- line 33: `next(step(4)) :- true(step(3))`

### lgref_v21_ra G06 (3 statements)

- line 35: `goal(candidate,100) :- true(chosen(D)) & true(car(D))`
- line 36: `goal(candidate,0) :- true(chosen(D)) & ~true(car(D))`
- line 37: `goal(random,0)`

### lgref_v21_ra G07 (2 statements)

- line 8: `role(candidate)`
- line 9: `role(random)`

### lgref_v21_ra G08 (2 statements)

- line 20: `legal(candidate,choose(D)) :- true(step(1)) & door(D)`
- line 28: `next(chosen(D)) :- does(candidate,choose(D))`

### lgref_v21_ra G09 (1 statements)

- line 34: `terminal :- true(step(4))`


## lgref_v22 by group

### lgref_v22 G00 (4 statements)

- line 13: `init(closed(1))`
- line 14: `init(closed(2))`
- line 15: `init(closed(3))`
- line 16: `init(step(1))`

### lgref_v22 G01 (3 statements)

- line 10: `door(1)` (also used by G02, G09)
- line 11: `door(2)` (also used by G02, G09)
- line 12: `door(3)` (also used by G02, G09)

### lgref_v22 G02 (3 statements)

- line 17: `legal(random,hide_car(D)) :- true(step(1)) & door(D)` (also used by G03, G04)
- line 25: `next(car(D)) :- does(random,hide_car(D))`
- line 26: `next(car(D)) :- true(car(D))`

### lgref_v22 G03 (3 statements)

- line 18: `legal(random,open_door(D)) :- true(step(2)) & true(closed(D)) & ~true(car(D)) & ~true(chosen(D))`
- line 24: `sees(candidate,opened(D)) :- does(random,open_door(D))` (also used by G04)
- line 27: `next(closed(D)) :- true(closed(D)) & ~does(random,open_door(D))` (also used by G00, G04)

### lgref_v22 G04 (3 statements)

- line 19: `legal(random,noop) :- true(step(3))`
- line 21: `legal(candidate,noop) :- true(step(2))`
- line 22: `legal(candidate,noop) :- true(step(3))`

### lgref_v22 G05 (3 statements)

- line 23: `legal(candidate,switch) :- true(step(3))` (also used by G03, G04)
- line 29: `next(chosen(D)) :- true(chosen(D)) & ~does(candidate,switch)`
- line 30: `next(chosen(D)) :- does(candidate,switch) & true(closed(D)) & ~true(chosen(D))`

### lgref_v22 G06 (3 statements)

- line 31: `next(step(2)) :- true(step(1))`
- line 32: `next(step(3)) :- true(step(2))`
- line 33: `next(step(4)) :- true(step(3))`

### lgref_v22 G07 (3 statements)

- line 35: `goal(candidate,100) :- true(chosen(D)) & true(car(D))`
- line 36: `goal(candidate,0) :- true(chosen(D)) & ~true(car(D))`
- line 37: `goal(random,0)`

### lgref_v22 G08 (2 statements)

- line 8: `role(candidate)`
- line 9: `role(random)`

### lgref_v22 G09 (2 statements)

- line 20: `legal(candidate,choose(D)) :- true(step(1)) & door(D)` (also used by G03, G04)
- line 28: `next(chosen(D)) :- does(candidate,choose(D))` (also used by G05)

### lgref_v22 G10 (1 statements)

- line 34: `terminal :- true(step(4))`

