# colonel_blotto_mini -- statements to label

## The rules of play

Two players, red and blue, play three rounds. In each round both secretly and at the same time split five troops over three battlefields. A battlefield goes to whoever sent more troops there (equal: nobody). Whoever takes more battlefields wins the round (equal: nobody). After three rounds, whoever won more rounds wins; an equal count is a draw.

## The statements, numbered as on the sheet

`~` is "not", `&` is "and", and `true(...)` reads the current position, `does(...)` the move being played, and `next(...)` what holds after it. Capitalised words are variables.

```
  0  role(red)
  1  role(blue)
  2  opponent(red,blue)
  3  opponent(blue,red)
  4  troops(0)
  5  troops(1)
  6  troops(2)
  7  troops(3)
  8  troops(4)
  9  troops(5)
 10  succ(0,1)
 11  succ(1,2)
 12  succ(2,3)
 13  succ(3,4)
 14  succ(4,5)
 15  plus(A,0,A) :- troops(A)
 16  plus(A,B2,C2) :- succ(B,B2) & plus(A,B,C) & succ(C,C2)
 17  more(M,N) :- succ(N,M)
 18  more(M,N) :- succ(K,M) & more(K,N)
 19  init(round(1))
 20  init(won(red,0))
 21  init(won(blue,0))
 22  legal(P,allocate(A,B,C)) :- role(P) & troops(A) & troops(B) & plus(A,B,S) & plus(S,C,5)
 23  sent(P,1,A) :- does(P,allocate(A,B,C))
 24  sent(P,2,B) :- does(P,allocate(A,B,C))
 25  sent(P,3,C) :- does(P,allocate(A,B,C))
 26  takes(P,F) :- sent(P,F,N) & opponent(P,Q) & sent(Q,F,M) & more(N,M)
 27  point(P,F,1) :- takes(P,F)
 28  point(P,F,0) :- sent(P,F,N) & ~takes(P,F)
 29  fields(P,N) :- point(P,1,A) & point(P,2,B) & point(P,3,C) & plus(A,B,S) & plus(S,C,N)
 30  roundwin(P) :- fields(P,N) & opponent(P,Q) & fields(Q,M) & more(N,M)
 31  next(won(P,M)) :- roundwin(P) & true(won(P,N)) & succ(N,M)
 32  next(won(P,N)) :- true(won(P,N)) & ~roundwin(P)
 33  next(round(M)) :- true(round(N)) & succ(N,M)
 34  terminal :- true(round(4))
 35  ahead(P) :- true(won(P,N)) & opponent(P,Q) & true(won(Q,M)) & more(N,M)
 36  goal(P,100) :- ahead(P)
 37  goal(P,0) :- opponent(P,Q) & ahead(Q)
 38  goal(P,50) :- role(P) & ~ahead(P) & opponent(P,Q) & ~ahead(Q)
```
