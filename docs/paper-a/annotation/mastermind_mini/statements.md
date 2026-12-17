# mastermind_mini -- statements to label

## The rules of play

Two players, the coder and the breaker. First the coder secretly picks a code of two pegs, each red, green or blue (colours may repeat); the breaker does not see it. Then the breaker has up to three guesses of two coloured pegs. Each guess is answered on the board for both to see: a black peg for each peg of the right colour in the right place, and a white peg for each further peg whose colour is in the code but in the other place (each code peg counts once). The coder sees every guess. Two black pegs win for the breaker; if the third guess is not two black pegs, the coder wins.

## The statements, numbered as on the sheet

`~` is "not", `&` is "and", and `true(...)` reads the current position, `does(...)` the move being played, and `next(...)` what holds after it. Capitalised words are variables.

```
  0  role(coder)
  1  role(breaker)
  2  colour(red)
  3  colour(green)
  4  colour(blue)
  5  succ(0,1)
  6  succ(1,2)
  7  succ(2,3)
  8  init(phase(setting))
  9  legal(coder,set(X,Y)) :- true(phase(setting)) & colour(X) & colour(Y)
 10  legal(breaker,noop) :- true(phase(setting))
 11  next(code(X,Y)) :- does(coder,set(X,Y))
 12  next(code(X,Y)) :- true(code(X,Y))
 13  next(phase(guessing)) :- true(phase(setting))
 14  next(phase(guessing)) :- true(phase(guessing))
 15  next(guesses(0)) :- true(phase(setting))
 16  legal(breaker,guess(X,Y)) :- true(phase(guessing)) & colour(X) & colour(Y)
 17  legal(coder,noop) :- true(phase(guessing))
 18  next(guesses(N2)) :- true(guesses(N)) & does(breaker,guess(X,Y)) & succ(N,N2)
 19  next(row(N2,X,Y)) :- true(guesses(N)) & does(breaker,guess(X,Y)) & succ(N,N2)
 20  next(row(N,X,Y)) :- true(row(N,X,Y))
 21  sees(coder,guessed(X,Y)) :- does(breaker,guess(X,Y))
 22  blacks(2) :- does(breaker,guess(X,Y)) & true(code(X,Y))
 23  blacks(1) :- does(breaker,guess(X,Y)) & true(code(X,Z)) & distinct(Y,Z)
 24  blacks(1) :- does(breaker,guess(X,Y)) & true(code(Z,Y)) & distinct(X,Z)
 25  blacks(0) :- does(breaker,guess(X,Y)) & true(code(C,D)) & distinct(X,C) & distinct(Y,D)
 26  whites(2) :- does(breaker,guess(X,Y)) & true(code(Y,X)) & distinct(X,Y)
 27  whites(1) :- does(breaker,guess(X,Y)) & true(code(C,X)) & distinct(X,C) & distinct(Y,C) & distinct(Y,X)
 28  whites(1) :- does(breaker,guess(X,Y)) & true(code(Y,D)) & distinct(Y,D) & distinct(X,D) & distinct(X,Y)
 29  whites(0) :- blacks(B) & distinct(B,0)
 30  whites(0) :- does(breaker,guess(X,Y)) & true(code(C,D)) & distinct(X,C) & distinct(X,D) & distinct(Y,C) & distinct(Y,D)
 31  next(pegs(N2,B,W)) :- true(guesses(N)) & succ(N,N2) & blacks(B) & whites(W)
 32  next(pegs(N,B,W)) :- true(pegs(N,B,W))
 33  sees(breaker,answer(B,W)) :- blacks(B) & whites(W)
 34  broken :- true(pegs(N,2,0))
 35  terminal :- broken
 36  terminal :- true(guesses(3))
 37  goal(breaker,100) :- broken
 38  goal(coder,0) :- broken
 39  goal(breaker,0) :- ~broken
 40  goal(coder,100) :- ~broken
```
