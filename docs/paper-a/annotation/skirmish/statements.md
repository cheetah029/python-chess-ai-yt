# skirmish -- statements to label

## The rules of play

A 4x4 board. Each side has a guard and a lancer: white's on (1,1) and (2,1), black's on (4,4) and (3,4); white moves first. A guard steps one square in any direction. A lancer slides any distance along a row or a column through empty squares. A piece may move onto an empty square, or onto an enemy piece, which is captured. Taking the enemy guard wins.

## The statements, numbered as on the sheet

`~` is "not", `&` is "and", and `true(...)` reads the current position, `does(...)` the move being played, and `next(...)` what holds after it. Capitalised words are variables.

```
  0  role(white)
  1  role(black)
  2  coord(1)
  3  coord(2)
  4  coord(3)
  5  coord(4)
  6  succ(1,2)
  7  succ(2,3)
  8  succ(3,4)
  9  occupied(X,Y) :- true(at(P,T,X,Y))
 10  empty(X,Y) :- coord(X) & coord(Y) & ~occupied(X,Y)
 11  enemy_at(P,X,Y) :- true(at(Q,T,X,Y)) & distinct(P,Q)
 12  struck(U,V) :- does(P,move(T,X,Y,U,V))
 13  close(A,B) :- succ(A,B)
 14  close(A,B) :- succ(B,A)
 15  kingstep(X,Y,U,V) :- close(X,U) & close(Y,V)
 16  kingstep(X,Y,U,Y) :- close(X,U) & coord(Y)
 17  kingstep(X,Y,X,V) :- coord(X) & close(Y,V)
 18  legal(P,move(guard,X,Y,U,V)) :- true(control(P)) & true(at(P,guard,X,Y)) & kingstep(X,Y,U,V) & empty(U,V)
 19  legal(P,move(guard,X,Y,U,V)) :- true(control(P)) & true(at(P,guard,X,Y)) & kingstep(X,Y,U,V) & enemy_at(P,U,V)
 20  north(X,Y,X,V) :- coord(X) & succ(Y,V)
 21  north(X,Y,X,V) :- succ(Y,W) & empty(X,W) & north(X,W,X,V)
 22  south(X,Y,X,V) :- coord(X) & succ(V,Y)
 23  south(X,Y,X,V) :- succ(W,Y) & empty(X,W) & south(X,W,X,V)
 24  east(X,Y,U,Y) :- coord(Y) & succ(X,U)
 25  east(X,Y,U,Y) :- succ(X,W) & empty(W,Y) & east(W,Y,U,Y)
 26  west(X,Y,U,Y) :- coord(Y) & succ(U,X)
 27  west(X,Y,U,Y) :- succ(W,X) & empty(W,Y) & west(W,Y,U,Y)
 28  slide(X,Y,U,V) :- north(X,Y,U,V)
 29  slide(X,Y,U,V) :- south(X,Y,U,V)
 30  slide(X,Y,U,V) :- east(X,Y,U,V)
 31  slide(X,Y,U,V) :- west(X,Y,U,V)
 32  legal(P,move(lancer,X,Y,U,V)) :- true(control(P)) & true(at(P,lancer,X,Y)) & slide(X,Y,U,V) & empty(U,V)
 33  legal(P,move(lancer,X,Y,U,V)) :- true(control(P)) & true(at(P,lancer,X,Y)) & slide(X,Y,U,V) & enemy_at(P,U,V)
 34  vacated(X,Y) :- does(P,move(T,X,Y,U,V))
 35  next(at(P,T,U,V)) :- does(P,move(T,X,Y,U,V))
 36  next(at(Q,S,A,B)) :- true(at(Q,S,A,B)) & ~vacated(A,B) & ~struck(A,B)
 37  legal(white,noop) :- true(control(black))
 38  legal(black,noop) :- true(control(white))
 39  next(control(white)) :- true(control(black))
 40  next(control(black)) :- true(control(white))
 41  opponent(white,black)
 42  opponent(black,white)
 43  hasguard(P) :- true(at(P,guard,X,Y))
 44  guardless(P) :- role(P) & ~hasguard(P)
 45  terminal :- guardless(P)
 46  goal(P,100) :- opponent(P,Q) & guardless(Q)
 47  init(at(white,guard,1,1))
 48  init(at(white,lancer,2,1))
 49  init(at(black,guard,4,4))
 50  init(at(black,lancer,3,4))
 51  init(control(white))
```
