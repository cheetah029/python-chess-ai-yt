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


# Comparison P1

## The game

Two players, south and north, on a board of three columns and four rows; south moves first. Each starts with a lion, a giraffe, an elephant and a chick: south has the elephant, lion and giraffe on its back row from left to right and the chick in front of the lion; north stands the same way, turned half round. A lion steps one square in any direction; a giraffe one square along a row or a column; an elephant one square diagonally; a chick one square straight forward. A chick that moves onto the far row becomes a hen, which steps one square along a row or a column or diagonally forward. No piece may move onto a piece of its own side; moving onto an enemy piece captures it, and the captured piece goes into the captor's hand (a hen as a chick). Instead of moving, a player may put a piece from their hand on any empty square. Capturing the enemy lion wins. A lion that reaches the far row and is not captured on the reply wins. A player with no legal move on their turn loses. If the same position (the board, both hands and the player to move) occurs for the third time, the game is drawn.

## The statements

```
  0  role(south)
  1  role(north)
  2  opponent(south,north)
  3  opponent(north,south)
  4  square(1,1)
  5  square(2,1)
  6  square(3,1)
  7  square(1,2)
  8  square(2,2)
  9  square(3,2)
 10  square(1,3)
 11  square(2,3)
 12  square(3,3)
 13  square(1,4)
 14  square(2,4)
 15  square(3,4)
 16  succ(1,2)
 17  succ(2,3)
 18  succ(3,4)
 19  near(A,B) :- succ(A,B)
 20  near(A,B) :- succ(B,A)
 21  forward(south,Y,Y2) :- succ(Y,Y2)
 22  forward(north,Y,Y2) :- succ(Y2,Y)
 23  farrow(south,4)
 24  farrow(north,1)
 25  init(at(1,1,south,elephant))
 26  init(at(2,1,south,lion))
 27  init(at(3,1,south,giraffe))
 28  init(at(2,2,south,chick))
 29  init(at(3,4,north,elephant))
 30  init(at(2,4,north,lion))
 31  init(at(1,4,north,giraffe))
 32  init(at(2,3,north,chick))
 33  init(hand(south,giraffe,0))
 34  init(hand(south,elephant,0))
 35  init(hand(south,chick,0))
 36  init(hand(north,giraffe,0))
 37  init(hand(north,elephant,0))
 38  init(hand(north,chick,0))
 39  init(control(south))
 40  occupied(X,Y) :- true(at(X,Y,P,K))
 41  own(P,X,Y) :- true(at(X,Y,P,K))
 42  orthstep(X,Y,X2,Y) :- square(X,Y) & near(X,X2) & square(X2,Y)
 43  orthstep(X,Y,X,Y2) :- square(X,Y) & near(Y,Y2) & square(X,Y2)
 44  diagstep(X,Y,X2,Y2) :- square(X,Y) & near(X,X2) & near(Y,Y2) & square(X2,Y2)
 45  reach(P,lion,X,Y,X2,Y2) :- role(P) & orthstep(X,Y,X2,Y2)
 46  reach(P,lion,X,Y,X2,Y2) :- role(P) & diagstep(X,Y,X2,Y2)
 47  reach(P,giraffe,X,Y,X2,Y2) :- role(P) & orthstep(X,Y,X2,Y2)
 48  reach(P,elephant,X,Y,X2,Y2) :- role(P) & diagstep(X,Y,X2,Y2)
 49  reach(P,chick,X,Y,X,Y2) :- forward(P,Y,Y2) & square(X,Y2)
 50  reach(P,hen,X,Y,X2,Y2) :- role(P) & orthstep(X,Y,X2,Y2)
 51  reach(P,hen,X,Y,X2,Y2) :- forward(P,Y,Y2) & near(X,X2) & square(X2,Y2) & square(X,Y)
 52  legal(P,move(X,Y,X2,Y2)) :- true(control(P)) & true(at(X,Y,P,K)) & reach(P,K,X,Y,X2,Y2) & ~own(P,X2,Y2)
 53  vacated(X,Y) :- does(P,move(X,Y,X2,Y2))
 54  vacated(X2,Y2) :- does(P,move(X,Y,X2,Y2))
 55  promotes(P,X,Y,X2,Y2) :- does(P,move(X,Y,X2,Y2)) & true(at(X,Y,P,chick)) & farrow(P,Y2)
 56  next(at(X2,Y2,P,K)) :- does(P,move(X,Y,X2,Y2)) & true(at(X,Y,P,K)) & ~promotes(P,X,Y,X2,Y2)
 57  next(at(X2,Y2,P,hen)) :- promotes(P,X,Y,X2,Y2)
 58  next(at(X,Y,P,K)) :- true(at(X,Y,P,K)) & ~vacated(X,Y)
 59  taken(P,K) :- does(P,move(X,Y,X2,Y2)) & opponent(P,Q) & true(at(X2,Y2,Q,K))
 60  base(giraffe,giraffe)
 61  base(elephant,elephant)
 62  base(chick,chick)
 63  base(hen,chick)
 64  count(0,1)
 65  count(1,2)
 66  count(2,3)
 67  gains(P,B) :- taken(P,K) & base(K,B)
 68  legal(P,drop(K,X,Y)) :- true(control(P)) & true(hand(P,K,N)) & distinct(N,0) & square(X,Y) & ~occupied(X,Y)
 69  next(at(X,Y,P,K)) :- does(P,drop(K,X,Y))
 70  next(hand(P,B,M)) :- gains(P,B) & true(hand(P,B,N)) & count(N,M)
 71  next(hand(P,K,M)) :- does(P,drop(K,X,Y)) & true(hand(P,K,N)) & count(M,N)
 72  handchange(P,B) :- gains(P,B)
 73  handchange(P,K) :- does(P,drop(K,X,Y))
 74  next(hand(P,K,N)) :- true(hand(P,K,N)) & ~handchange(P,K)
 75  legal(P,noop) :- opponent(P,Q) & true(control(Q))
 76  next(control(Q)) :- true(control(P)) & opponent(P,Q)
 77  code(south,lion,sl)
 78  code(south,giraffe,sg)
 79  code(south,elephant,se)
 80  code(south,chick,sc)
 81  code(south,hen,sh)
 82  code(north,lion,nl)
 83  code(north,giraffe,ng)
 84  code(north,elephant,ne)
 85  code(north,chick,nc)
 86  code(north,hen,nh)
 87  sq(X,Y,C) :- true(at(X,Y,P,K)) & code(P,K,C)
 88  sq(X,Y,e) :- square(X,Y) & ~occupied(X,Y)
 89  position(pos(A,B,C,D,E,F,G,H,I,J,K,L,O1,D1,P1,O2,D2,P2,P)) :- sq(1,1,A) & sq(2,1,B) & sq(3,1,C) & sq(1,2,D) & sq(2,2,E) & sq(3,2,F) & sq(1,3,G) & sq(2,3,H) & sq(3,3,I) & sq(1,4,J) & sq(2,4,K) & sq(3,4,L) & true(hand(south,giraffe,O1)) & true(hand(south,elephant,D1)) & true(hand(south,chick,P1)) & true(hand(north,giraffe,O2)) & true(hand(north,elephant,D2)) & true(hand(north,chick,P2)) & true(control(P))
 90  recorded(S) :- true(seen(S,N))
 91  next(seen(S,1)) :- position(S) & ~recorded(S)
 92  next(seen(S,2)) :- position(S) & true(seen(S,1))
 93  next(seen(S,N)) :- true(seen(S,N)) & ~position(S)
 94  repeated :- position(S) & true(seen(S,2))
 95  lionless(P) :- role(P) & ~true(at(X,Y,P,lion))
 96  tried(P) :- true(control(P)) & true(at(X,Y,P,lion)) & farrow(P,Y)
 97  canmove(P) :- true(at(X,Y,P,K)) & reach(P,K,X,Y,X2,Y2) & ~own(P,X2,Y2)
 98  canmove(P) :- true(hand(P,K,N)) & distinct(N,0) & square(X,Y) & ~occupied(X,Y)
 99  stuck(P) :- true(control(P)) & ~canmove(P) & ~tried(P)
100  lost(P) :- lionless(P)
101  lost(P) :- stuck(P)
102  lost(Q) :- tried(P) & opponent(P,Q)
103  decided :- lost(P)
104  terminal :- decided
105  terminal :- repeated
106  goal(P,0) :- lost(P)
107  goal(P,100) :- opponent(P,Q) & lost(Q)
108  goal(P,50) :- role(P) & repeated & ~decided
```

## Groupings

A has 16 groups, B has 16.

COMMON to A and B:
- C1: statements 0, 1
- C2: statements 2, 3, 95, 97, 98, 99, 100, 101, 102, 103, 104, 105, 106, 107, 108
- C3: statements 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15
- C4: statements 16, 17, 18
- C5: statements 19, 20
- C6: statements 23, 24
- C7: statements 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39
- C8: statements 40, 68, 69, 71, 73
- C9: statements 57, 58
- C10: statements 60, 61, 62, 63
- C11: statements 64, 65, 66
- C12: statements 75, 76, 96
- C13: statements 77, 78, 79, 80, 81, 82, 83, 84, 85, 86
- C14: statements 87, 88, 89, 90, 91, 92, 93, 94

Only in A:
- A1: statements 21, 22, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 59
- A2: statements 67, 70, 72, 74

Only in B:
- B1: statements 21, 22, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 59, 67
- B2: statements 70, 72, 74



# Comparison P2

## The game

Two settlers, red and blue, each hold wood, stone, grain, coin, wool, fruit and cloth, never more than 4 of any good (any extra is lost). Each starts with 2 wood, 1 stone, 1 grain and 1 coin. There are eight rounds: two of spring, two of summer, two of autumn, two of winter. In a round red acts, then blue, then both settlers have a feeding step. ACTIONS (one per turn): rest for 1 coin; chop 2 trees of the shared forest (it starts with 4; only 1 tree in winter) into wood, with 1 extra wood if you hired a woodcutter, losing 1 fame if the chop empties the forest; quarry 1 stone (2 in summer); harvest, if you have a farm and it is not winter, 1 grain per farm, plus 1 with a well, plus 1 in autumn, minus 1 in round 3 (a drought); fish 1 grain with a boat, not in winter; sail a voyage once with a boat in summer, for 3 coins and 1 stone; hunt 1 grain with a dog in winter; weave 2 wool into 1 cloth; sell one good for coins (grain at the market price, 2 coins until someone sells grain that round and then 1, plus 1 with a mill; wood 1, fruit 1, wool 2, cloth 3); pay 2 coins for a stone, a sheep (at most 3), a woodcutter (once) or a dog (once); trade 2 wood, stone or grain for 1 of another of those three; build a farm (2 wood, at most 2 farms, 1 fame), a house (1 wood and 2 stone, at most 3, 2 fame), or once each a well (2 stone and 1 coin), a wall (3 wood), a mill (2 wood and 1 stone), an orchard (1 wood and 1 grain), each worth 1 fame, a boat (2 wood, no fame) or, with 2 houses, a chapel (2 wood, 2 stone and 1 coin, 3 fame); raid in summer or autumn, paying 1 coin to take 1 grain from the other settler unless they have a wall; hold a festival once, paying 2 grain and 2 coins for 2 fame; give the other settler 1 grain or 1 fruit once, for 1 fame; borrow 3 coins once; repay a loan with 3 coins. THE FEEDING STEP: a settler with a house must feed it 1 grain or 1 fruit, and with neither starves, losing 1 fame; in winter a settler with a house also burns 1 wood, and with none freezes, losing 1 fame; fame never drops below 0. Each sheep gives 1 wool. An orchard gives 1 fruit, except in winter. In spring a flock of exactly 2 sheep gains a lamb. In winter, wolves take a sheep from a settler with neither a wall nor a dog. A hired woodcutter is paid 1 coin and leaves when there is none. In autumn a settler with 3 or more coins pays 1 coin of tax unless they have a chapel. At the end of round 4, bandits take 1 coin from a settler without a wall. Coins never drop below 0. Except in winter the forest regrows 1 tree (at most 4). The grain price goes back to 2. THE END: after the eighth feeding step, or as soon as a settler has 8 fame. Standing is fame, plus 1 for holding 2 or more cloth, minus 2 (not below 0) for a loan not repaid. Higher standing wins; at equal standing, more coins wins; otherwise it is a draw.

## The statements

```
  0  role(red)
  1  role(blue)
  2  opponent(red,blue)
  3  opponent(blue,red)
  4  num(0)
  5  num(N) :- succ(M,N)
  6  succ(0,1)
  7  succ(1,2)
  8  succ(2,3)
  9  succ(3,4)
 10  succ(4,5)
 11  succ(5,6)
 12  succ(6,7)
 13  succ(7,8)
 14  succ(8,9)
 15  succ(9,10)
 16  succ(10,11)
 17  less(A,B) :- succ(A,B)
 18  less(A,C) :- succ(A,B) & less(B,C)
 19  plus(A,0,A) :- num(A)
 20  plus(A,B,C) :- succ(B0,B) & succ(A,A1) & plus(A1,B0,C)
 21  atleast(N,K) :- num(N) & num(K) & ~less(N,K)
 22  stored(N,N) :- num(N) & ~less(4,N)
 23  stored(N,4) :- less(4,N)
 24  gain(N,K,M) :- plus(N,K,S) & stored(S,M)
 25  season(1,spring)
 26  season(2,spring)
 27  season(3,summer)
 28  season(4,summer)
 29  season(5,autumn)
 30  season(6,autumn)
 31  season(7,winter)
 32  season(8,winter)
 33  now(S) :- true(round(N)) & season(N,S)
 34  next(round(N2)) :- true(phase(feeding)) & true(round(N)) & succ(N,N2)
 35  next(round(N)) :- true(round(N)) & ~true(phase(feeding))
 36  next(control(blue)) :- true(control(red))
 37  next(phase(feeding)) :- true(control(blue))
 38  next(control(red)) :- true(phase(feeding))
 39  legal(P,noop) :- true(control(Q)) & opponent(P,Q)
 40  next(has(P,R,N)) :- true(has(P,R,N)) & ~alters(P,R)
 41  legal(P,rest) :- true(control(P))
 42  alters(P,coin) :- does(P,rest)
 43  next(has(P,coin,M)) :- does(P,rest) & true(has(P,coin,N)) & gain(N,1,M)
 44  cut(1) :- now(winter)
 45  cut(2) :- true(round(N)) & ~now(winter)
 46  legal(P,chop) :- true(control(P)) & cut(K) & true(forest(F)) & atleast(F,K)
 47  handbonus(P,1) :- true(hired(P))
 48  handbonus(P,0) :- role(P) & ~true(hired(P))
 49  woodyield(P,Y) :- cut(K) & handbonus(P,H) & plus(K,H,Y)
 50  alters(P,wood) :- does(P,chop)
 51  next(has(P,wood,M)) :- does(P,chop) & woodyield(P,Y) & true(has(P,wood,N)) & gain(N,Y,M)
 52  felled :- does(P,chop)
 53  next(forest(M)) :- does(P,chop) & cut(K) & true(forest(F)) & plus(M,K,F)
 54  regrows :- true(phase(feeding)) & ~now(winter)
 55  next(forest(M)) :- regrows & true(forest(F)) & gain(F,1,M)
 56  next(forest(F)) :- true(forest(F)) & ~felled & ~regrows
 57  dig(2) :- now(summer)
 58  dig(1) :- true(round(N)) & ~now(summer)
 59  legal(P,quarry) :- true(control(P))
 60  alters(P,stone) :- does(P,quarry)
 61  next(has(P,stone,M)) :- does(P,quarry) & dig(K) & true(has(P,stone,N)) & gain(N,K,M)
 62  wellbonus(P,1) :- true(built(P,well))
 63  wellbonus(P,0) :- role(P) & ~true(built(P,well))
 64  autumnbonus(1) :- now(autumn)
 65  autumnbonus(0) :- true(round(N)) & ~now(autumn)
 66  drought(1) :- true(round(3))
 67  drought(0) :- true(round(N)) & distinct(N,3)
 68  crop(P,Y) :- true(farms(P,F)) & wellbonus(P,W) & autumnbonus(A) & drought(D) & plus(F,W,S) & plus(S,A,T) & plus(Y,D,T)
 69  legal(P,harvest) :- true(control(P)) & true(farms(P,F)) & distinct(F,0) & ~now(winter)
 70  alters(P,grain) :- does(P,harvest)
 71  next(has(P,grain,M)) :- does(P,harvest) & crop(P,Y) & true(has(P,grain,N)) & gain(N,Y,M)
 72  legal(P,voyage) :- true(control(P)) & true(built(P,boat)) & now(summer) & ~true(sailed(P))
 73  alters(P,coin) :- does(P,voyage)
 74  alters(P,stone) :- does(P,voyage)
 75  next(has(P,coin,M)) :- does(P,voyage) & true(has(P,coin,N)) & gain(N,3,M)
 76  next(has(P,stone,M)) :- does(P,voyage) & true(has(P,stone,N)) & gain(N,1,M)
 77  next(sailed(P)) :- does(P,voyage)
 78  next(sailed(P)) :- true(sailed(P))
 79  legal(P,fish) :- true(control(P)) & true(built(P,boat)) & ~now(winter)
 80  alters(P,grain) :- does(P,fish)
 81  next(has(P,grain,M)) :- does(P,fish) & true(has(P,grain,N)) & gain(N,1,M)
 82  legal(P,hunt) :- true(control(P)) & true(guarded(P)) & now(winter)
 83  alters(P,grain) :- does(P,hunt)
 84  next(has(P,grain,M)) :- does(P,hunt) & true(has(P,grain,N)) & gain(N,1,M)
 85  millbonus(P,1) :- true(built(P,mill))
 86  millbonus(P,0) :- role(P) & ~true(built(P,mill))
 87  price(P,grain,K) :- true(price(B)) & millbonus(P,M) & plus(B,M,K)
 88  price(P,wood,1) :- role(P)
 89  price(P,wool,2) :- role(P)
 90  price(P,fruit,1) :- role(P)
 91  price(P,cloth,3) :- role(P)
 92  legal(P,weave) :- true(control(P)) & true(has(P,wool,N)) & atleast(N,2)
 93  alters(P,wool) :- does(P,weave)
 94  alters(P,cloth) :- does(P,weave)
 95  next(has(P,wool,M)) :- does(P,weave) & true(has(P,wool,N)) & plus(M,2,N)
 96  next(has(P,cloth,M)) :- does(P,weave) & true(has(P,cloth,N)) & gain(N,1,M)
 97  legal(P,sell(R)) :- true(control(P)) & price(P,R,K) & true(has(P,R,N)) & distinct(N,0)
 98  alters(P,R) :- does(P,sell(R))
 99  alters(P,coin) :- does(P,sell(R))
100  next(has(P,R,M)) :- does(P,sell(R)) & true(has(P,R,N)) & succ(M,N)
101  next(has(P,coin,M)) :- does(P,sell(R)) & price(P,R,K) & true(has(P,coin,N)) & gain(N,K,M)
102  grainsold :- does(P,sell(grain))
103  next(price(1)) :- grainsold
104  next(price(2)) :- true(phase(feeding))
105  next(price(B)) :- true(price(B)) & ~grainsold & ~true(phase(feeding))
106  purse(P) :- true(has(P,coin,N)) & atleast(N,2)
107  legal(P,buy(stone)) :- true(control(P)) & purse(P)
108  legal(P,buy(sheep)) :- true(control(P)) & purse(P) & true(flock(P,S)) & less(S,3)
109  legal(P,buy(woodcutter)) :- true(control(P)) & purse(P) & ~true(hired(P))
110  legal(P,buy(dog)) :- true(control(P)) & purse(P) & ~true(guarded(P))
111  alters(P,coin) :- does(P,buy(G))
112  next(has(P,coin,M)) :- does(P,buy(G)) & true(has(P,coin,N)) & plus(M,2,N)
113  alters(P,stone) :- does(P,buy(stone))
114  next(has(P,stone,M)) :- does(P,buy(stone)) & true(has(P,stone,N)) & gain(N,1,M)
115  next(hired(P)) :- does(P,buy(woodcutter))
116  next(hired(P)) :- true(hired(P)) & ~quits(P)
117  next(guarded(P)) :- does(P,buy(dog))
118  next(guarded(P)) :- true(guarded(P))
119  next(flock(P,M)) :- does(P,buy(sheep)) & true(flock(P,S)) & succ(S,M)
120  wolves(P) :- true(phase(feeding)) & now(winter) & true(flock(P,S)) & distinct(S,0) & ~true(built(P,wall)) & ~true(guarded(P))
121  next(flock(P,M)) :- wolves(P) & true(flock(P,S)) & succ(M,S)
122  lambs(P) :- true(phase(feeding)) & now(spring) & true(flock(P,2))
123  next(flock(P,3)) :- lambs(P)
124  next(flock(P,S)) :- true(flock(P,S)) & ~does(P,buy(sheep)) & ~wolves(P) & ~lambs(P)
125  alters(P,wool) :- true(phase(feeding)) & role(P)
126  next(has(P,wool,M)) :- true(phase(feeding)) & true(flock(P,S)) & true(has(P,wool,N)) & gain(N,S,M)
127  goods(wood)
128  goods(stone)
129  goods(grain)
130  legal(P,trade(R,S)) :- true(control(P)) & goods(R) & goods(S) & distinct(R,S) & true(has(P,R,N)) & atleast(N,2)
131  alters(P,R) :- does(P,trade(R,S))
132  alters(P,S) :- does(P,trade(R,S))
133  next(has(P,R,M)) :- does(P,trade(R,S)) & true(has(P,R,N)) & plus(M,2,N)
134  next(has(P,S,M)) :- does(P,trade(R,S)) & true(has(P,S,N)) & gain(N,1,M)
135  cost(farm,wood,2)
136  cost(house,wood,1)
137  cost(house,stone,2)
138  cost(well,stone,2)
139  cost(well,coin,1)
140  cost(wall,wood,3)
141  cost(mill,wood,2)
142  cost(mill,stone,1)
143  cost(boat,wood,2)
144  cost(orchard,wood,1)
145  cost(orchard,grain,1)
146  cost(chapel,wood,2)
147  cost(chapel,stone,2)
148  cost(chapel,coin,1)
149  short(P,B) :- cost(B,R,K) & true(has(P,R,N)) & less(N,K)
150  legal(P,build(farm)) :- true(control(P)) & ~short(P,farm) & true(farms(P,N)) & less(N,2)
151  legal(P,build(house)) :- true(control(P)) & ~short(P,house) & true(houses(P,N)) & less(N,3)
152  legal(P,build(well)) :- true(control(P)) & ~short(P,well) & ~true(built(P,well))
153  legal(P,build(wall)) :- true(control(P)) & ~short(P,wall) & ~true(built(P,wall))
154  legal(P,build(mill)) :- true(control(P)) & ~short(P,mill) & ~true(built(P,mill))
155  legal(P,build(boat)) :- true(control(P)) & ~short(P,boat) & ~true(built(P,boat))
156  legal(P,build(orchard)) :- true(control(P)) & ~short(P,orchard) & ~true(built(P,orchard))
157  legal(P,build(chapel)) :- true(control(P)) & ~short(P,chapel) & ~true(built(P,chapel)) & true(houses(P,H)) & atleast(H,2)
158  alters(P,R) :- does(P,build(B)) & cost(B,R,K)
159  next(has(P,R,M)) :- does(P,build(B)) & cost(B,R,K) & true(has(P,R,N)) & plus(M,K,N)
160  next(farms(P,M)) :- does(P,build(farm)) & true(farms(P,N)) & succ(N,M)
161  next(farms(P,N)) :- true(farms(P,N)) & ~does(P,build(farm))
162  next(houses(P,M)) :- does(P,build(house)) & true(houses(P,N)) & succ(N,M)
163  next(houses(P,N)) :- true(houses(P,N)) & ~does(P,build(house))
164  once(well)
165  once(wall)
166  once(mill)
167  once(boat)
168  once(orchard)
169  once(chapel)
170  next(built(P,B)) :- does(P,build(B)) & once(B)
171  next(built(P,B)) :- true(built(P,B))
172  lawless :- now(summer)
173  lawless :- now(autumn)
174  legal(P,raid) :- true(control(P)) & lawless & opponent(P,Q) & ~true(built(Q,wall)) & true(has(Q,grain,G)) & distinct(G,0) & true(has(P,coin,C)) & distinct(C,0)
175  alters(P,coin) :- does(P,raid)
176  alters(P,grain) :- does(P,raid)
177  alters(Q,grain) :- does(P,raid) & opponent(P,Q)
178  next(has(P,coin,M)) :- does(P,raid) & true(has(P,coin,N)) & succ(M,N)
179  next(has(P,grain,M)) :- does(P,raid) & true(has(P,grain,N)) & gain(N,1,M)
180  next(has(Q,grain,M)) :- does(P,raid) & opponent(P,Q) & true(has(Q,grain,N)) & succ(M,N)
181  legal(P,festival) :- true(control(P)) & ~true(celebrated(P)) & true(has(P,grain,G)) & atleast(G,2) & purse(P)
182  alters(P,grain) :- does(P,festival)
183  alters(P,coin) :- does(P,festival)
184  next(has(P,grain,M)) :- does(P,festival) & true(has(P,grain,N)) & plus(M,2,N)
185  next(has(P,coin,M)) :- does(P,festival) & true(has(P,coin,N)) & plus(M,2,N)
186  next(celebrated(P)) :- does(P,festival)
187  next(celebrated(P)) :- true(celebrated(P))
188  legal(P,gift(R)) :- true(control(P)) & food(R) & true(has(P,R,N)) & distinct(N,0) & ~true(gifted(P))
189  alters(P,R) :- does(P,gift(R))
190  alters(Q,R) :- does(P,gift(R)) & opponent(P,Q)
191  next(has(P,R,M)) :- does(P,gift(R)) & true(has(P,R,N)) & succ(M,N)
192  next(has(Q,R,M)) :- does(P,gift(R)) & opponent(P,Q) & true(has(Q,R,N)) & gain(N,1,M)
193  next(gifted(P)) :- does(P,gift(R))
194  next(gifted(P)) :- true(gifted(P))
195  legal(P,borrow) :- true(control(P)) & ~true(borrowed(P))
196  alters(P,coin) :- does(P,borrow)
197  next(has(P,coin,M)) :- does(P,borrow) & true(has(P,coin,N)) & gain(N,3,M)
198  next(borrowed(P)) :- does(P,borrow)
199  next(borrowed(P)) :- true(borrowed(P))
200  indebt(P) :- true(borrowed(P)) & ~true(repaid(P))
201  legal(P,repay) :- true(control(P)) & indebt(P) & true(has(P,coin,N)) & atleast(N,3)
202  alters(P,coin) :- does(P,repay)
203  next(has(P,coin,M)) :- does(P,repay) & true(has(P,coin,N)) & plus(M,3,N)
204  next(repaid(P)) :- does(P,repay)
205  next(repaid(P)) :- true(repaid(P))
206  housed(P) :- true(houses(P,N)) & distinct(N,0)
207  food(grain)
208  food(fruit)
209  legal(P,feed(R)) :- true(phase(feeding)) & housed(P) & food(R) & true(has(P,R,N)) & distinct(N,0)
210  legal(P,starve) :- true(phase(feeding)) & housed(P) & true(has(P,grain,0)) & true(has(P,fruit,0))
211  legal(P,noop) :- true(phase(feeding)) & role(P) & ~housed(P)
212  alters(P,grain) :- does(P,feed(grain))
213  next(has(P,grain,M)) :- does(P,feed(grain)) & true(has(P,grain,N)) & succ(M,N)
214  ripe(P,1) :- true(built(P,orchard)) & ~now(winter)
215  ripe(P,0) :- role(P) & ~true(built(P,orchard))
216  ripe(P,0) :- role(P) & now(winter)
217  eaten(P,1) :- does(P,feed(fruit))
218  eaten(P,0) :- role(P) & ~does(P,feed(fruit))
219  alters(P,fruit) :- true(phase(feeding)) & role(P)
220  next(has(P,fruit,M)) :- true(phase(feeding)) & true(has(P,fruit,N)) & eaten(P,E) & plus(L,E,N) & ripe(P,K) & gain(L,K,M)
221  heats(P) :- true(phase(feeding)) & now(winter) & housed(P) & true(has(P,wood,N)) & distinct(N,0)
222  freezes(P) :- true(phase(feeding)) & now(winter) & housed(P) & true(has(P,wood,0))
223  alters(P,wood) :- heats(P)
224  next(has(P,wood,M)) :- heats(P) & true(has(P,wood,N)) & succ(M,N)
225  taxed(P) :- true(phase(feeding)) & now(autumn) & true(has(P,coin,N)) & atleast(N,3) & ~true(built(P,chapel))
226  robbed(P) :- true(phase(feeding)) & true(round(4)) & ~true(built(P,wall)) & true(has(P,coin,N)) & distinct(N,0)
227  wage(P) :- true(phase(feeding)) & true(hired(P)) & true(has(P,coin,N)) & distinct(N,0)
228  quits(P) :- true(phase(feeding)) & true(hired(P)) & true(has(P,coin,0))
229  toll(P,2) :- wage(P) & taxed(P)
230  toll(P,2) :- wage(P) & robbed(P)
231  toll(P,1) :- wage(P) & ~taxed(P) & ~robbed(P)
232  toll(P,1) :- taxed(P) & ~wage(P)
233  toll(P,1) :- robbed(P) & ~wage(P)
234  alters(P,coin) :- toll(P,K)
235  next(has(P,coin,M)) :- toll(P,K) & true(has(P,coin,N)) & plus(M,K,N)
236  next(has(P,coin,0)) :- toll(P,K) & true(has(P,coin,N)) & less(N,K)
237  renown(farm,1)
238  renown(house,2)
239  renown(well,1)
240  renown(wall,1)
241  renown(mill,1)
242  renown(boat,0)
243  renown(orchard,1)
244  renown(chapel,3)
245  famed(P) :- does(P,build(B))
246  famed(P) :- does(P,festival)
247  famed(P) :- clearcut(P)
248  famed(P) :- does(P,gift(R))
249  famed(P) :- hurt(P,L)
250  next(fame(P,M)) :- does(P,build(B)) & renown(B,K) & true(fame(P,N)) & plus(N,K,M)
251  next(fame(P,M)) :- does(P,festival) & true(fame(P,N)) & plus(N,2,M)
252  next(fame(P,M)) :- does(P,gift(R)) & true(fame(P,N)) & succ(N,M)
253  hurt(P,2) :- does(P,starve) & freezes(P)
254  hurt(P,1) :- does(P,starve) & ~freezes(P)
255  hurt(P,1) :- freezes(P) & ~does(P,starve)
256  next(fame(P,M)) :- hurt(P,L) & true(fame(P,N)) & plus(M,L,N)
257  next(fame(P,0)) :- hurt(P,L) & true(fame(P,N)) & less(N,L)
258  clearcut(P) :- does(P,chop) & cut(K) & true(forest(K))
259  next(fame(P,M)) :- clearcut(P) & true(fame(P,N)) & succ(M,N)
260  next(fame(P,0)) :- clearcut(P) & true(fame(P,0))
261  next(fame(P,N)) :- true(fame(P,N)) & ~famed(P)
262  famous(P) :- true(fame(P,N)) & atleast(N,8)
263  terminal :- true(round(9))
264  terminal :- famous(P)
265  clothbonus(P,1) :- true(has(P,cloth,N)) & atleast(N,2)
266  clothbonus(P,0) :- true(has(P,cloth,N)) & less(N,2)
267  worth(P,W) :- true(fame(P,F)) & clothbonus(P,B) & plus(F,B,W)
268  standing(P,W) :- worth(P,W) & ~indebt(P)
269  standing(P,S) :- indebt(P) & worth(P,W) & plus(S,2,W)
270  standing(P,0) :- indebt(P) & worth(P,W) & less(W,2)
271  ahead(P) :- opponent(P,Q) & standing(P,A) & standing(Q,B) & less(B,A)
272  ahead(P) :- opponent(P,Q) & standing(P,A) & standing(Q,A) & true(has(P,coin,C)) & true(has(Q,coin,D)) & less(D,C)
273  decided :- ahead(P)
274  goal(P,100) :- ahead(P)
275  goal(P,0) :- opponent(P,Q) & ahead(Q)
276  goal(P,50) :- role(P) & ~decided
277  init(control(red))
278  init(round(1))
279  init(forest(4))
280  init(price(2))
281  init(has(red,wood,2))
282  init(has(red,stone,1))
283  init(has(red,grain,1))
284  init(has(red,coin,1))
285  init(has(red,wool,0))
286  init(has(red,fruit,0))
287  init(has(red,cloth,0))
288  init(has(blue,wood,2))
289  init(has(blue,stone,1))
290  init(has(blue,grain,1))
291  init(has(blue,coin,1))
292  init(has(blue,wool,0))
293  init(has(blue,fruit,0))
294  init(has(blue,cloth,0))
295  init(farms(red,0))
296  init(farms(blue,0))
297  init(houses(red,0))
298  init(houses(blue,0))
299  init(flock(red,0))
300  init(flock(blue,0))
301  init(fame(red,0))
302  init(fame(blue,0))
```

## Groupings

A has 51 groups, B has 51.

COMMON to A and B:
- C1: statements 0, 1, 103, 105
- C2: statements 2, 3
- C3: statements 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23
- C4: statements 24, 40, 220, 224
- C5: statements 25, 26, 27, 28, 29, 30, 31, 32
- C6: statements 36, 37, 38, 104
- C7: statements 39, 211
- C8: statements 41, 42, 43
- C9: statements 54, 55, 56
- C10: statements 57, 58, 59, 60, 61
- C11: statements 72, 73, 74, 75, 76, 77, 78
- C12: statements 79, 80, 81
- C13: statements 82, 83, 84
- C14: statements 85, 86, 87, 88, 89, 90, 91, 97, 98, 99, 100, 101, 102
- C15: statements 92, 93, 94, 95, 96
- C16: statements 106, 108, 119
- C17: statements 106, 109, 115
- C18: statements 106, 110, 117, 118
- C19: statements 107, 113, 114
- C20: statements 111, 112
- C21: statements 120, 121, 122, 123, 124, 126
- C22: statements 125, 219, 221, 223, 234
- C23: statements 127, 128, 129
- C24: statements 130, 131, 132, 133, 134
- C25: statements 135, 136, 137, 138, 139, 140, 141, 142, 143, 144, 145, 146, 147, 148, 149
- C26: statements 150, 160, 237
- C27: statements 151, 162, 206, 238
- C28: statements 152, 164, 239
- C29: statements 153, 165, 240
- C30: statements 154, 166, 241
- C31: statements 155, 167, 242
- C32: statements 156, 168, 243
- C33: statements 157, 169, 244
- C34: statements 158, 159, 161, 163, 170, 245, 250
- C35: statements 172, 173, 174, 175, 176, 177, 178, 179, 180
- C36: statements 181, 182, 183, 184, 185, 186, 187, 246, 251
- C37: statements 188, 189, 190, 191, 192, 193, 194, 248, 252
- C38: statements 195, 196, 197, 198, 199
- C39: statements 200, 201, 202, 203, 204, 205
- C40: statements 207, 208
- C41: statements 209, 212, 213, 217, 218
- C42: statements 210, 222, 253, 254, 255
- C43: statements 225, 226, 227, 229, 230, 231, 232, 233, 235, 236
- C44: statements 247, 249, 256, 257, 259, 260, 261
- C45: statements 265, 266, 267, 268, 269, 270, 271, 272, 273, 274, 275, 276
- C46: statements 277, 278, 279, 280, 281, 282, 283, 284, 285, 286, 287, 288, 289, 290, 291, 292, 293, 294, 295, 296, 297, 298, 299, 300, 301, 302

Only in A:
- A1: statements 33, 34, 35, 262, 263, 264
- A2: statements 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 258
- A3: statements 62, 63, 64, 65, 66, 67, 68, 69, 70, 71
- A4: statements 116, 228
- A5: statements 171, 214, 215, 216

Only in B:
- B1: statements 33, 34, 35, 64, 65, 66, 67, 262, 263, 264
- B2: statements 44, 45, 46, 49, 50, 51, 52, 53, 258
- B3: statements 47, 48, 116, 228
- B4: statements 62, 63, 171, 214, 215, 216
- B5: statements 68, 69, 70, 71



# Comparison P3

## The game

Three players, north, east and west, sit in that order. The deck has nine cards: clubs, hearts and spades, each of rank 1, 2 and 3; hearts are trumps. Chance deals the cards one at a time to north, east, west, and round again, three each, and each player sees only their own cards. North leads the first trick. In a trick each player in turn, starting with the leader, plays a card, which everyone sees. A player must play a card of the suit led if they have one. The highest heart wins the trick; if no heart was played, the highest card of the suit led wins. The winner of a trick leads the next. After three tricks the game ends, and each player scores by the tricks they won: none 0, one 33, two 67, three 100.

## The statements

```
  0  role(north)
  1  role(east)
  2  role(west)
  3  role(random)
  4  player(north)
  5  player(east)
  6  player(west)
  7  seat(north,east)
  8  seat(east,west)
  9  seat(west,north)
 10  suit(clubs)
 11  suit(hearts)
 12  suit(spades)
 13  rank(1)
 14  rank(2)
 15  rank(3)
 16  card(S,R) :- suit(S) & rank(R)
 17  higher(2,1)
 18  higher(3,1)
 19  higher(3,2)
 20  init(todeal(9))
 21  recipient(9,north)
 22  recipient(8,east)
 23  recipient(7,west)
 24  recipient(6,north)
 25  recipient(5,east)
 26  recipient(4,west)
 27  recipient(3,north)
 28  recipient(2,east)
 29  recipient(1,west)
 30  fewer(9,8)
 31  fewer(8,7)
 32  fewer(7,6)
 33  fewer(6,5)
 34  fewer(5,4)
 35  fewer(4,3)
 36  fewer(3,2)
 37  fewer(2,1)
 38  dealing :- true(todeal(N))
 39  dealt(S,R) :- true(hand(P,S,R))
 40  legal(random,deal(S,R)) :- dealing & card(S,R) & ~dealt(S,R)
 41  legal(P,noop) :- player(P) & dealing
 42  next(hand(P,S,R)) :- does(random,deal(S,R)) & true(todeal(N)) & recipient(N,P)
 43  next(todeal(M)) :- true(todeal(N)) & fewer(N,M)
 44  sees(P,dealt(S,R)) :- does(random,deal(S,R)) & true(todeal(N)) & recipient(N,P)
 45  legal(random,noop) :- ~dealing
 46  legal(P,noop) :- player(P) & ~dealing & ~true(control(P))
 47  next(control(north)) :- true(todeal(1))
 48  next(leader(north)) :- true(todeal(1))
 49  next(hand(P,S,R)) :- true(hand(P,S,R)) & ~does(P,play(S,R))
 50  next(played(P,S,R)) :- does(P,play(S,R)) & ~complete
 51  next(played(P,S,R)) :- true(played(P,S,R)) & ~complete
 52  next(control(Q)) :- true(control(P)) & seat(P,Q) & ~complete
 53  next(leader(L)) :- true(leader(L)) & ~complete
 54  sees(P,played(Q,S,R)) :- player(P) & does(Q,play(S,R))
 55  ledsome :- true(led(S))
 56  holds(P,S) :- true(hand(P,S,R))
 57  legal(P,play(S,R)) :- true(control(P)) & true(hand(P,S,R)) & ~ledsome
 58  legal(P,play(S,R)) :- true(control(P)) & true(hand(P,S,R)) & true(led(S))
 59  legal(P,play(S,R)) :- true(control(P)) & true(hand(P,S,R)) & true(led(L)) & ~holds(P,L)
 60  next(led(S)) :- does(P,play(S,R)) & ~ledsome
 61  next(led(S)) :- true(led(S)) & ~complete
 62  complete :- true(control(P)) & seat(P,Q) & true(leader(Q)) & ~dealing
 63  inplay(P,S,R) :- true(played(P,S,R))
 64  inplay(P,S,R) :- does(P,play(S,R))
 65  beaten(P) :- inplay(P,S,R) & inplay(Q,S,R2) & higher(R2,R)
 66  beaten(P) :- inplay(P,S,R) & distinct(S,hearts) & inplay(Q,hearts,R2)
 67  beaten(P) :- inplay(P,S,R) & true(led(L)) & distinct(S,L) & distinct(S,hearts)
 68  winner(P) :- complete & inplay(P,S,R) & ~beaten(P)
 69  next(control(W)) :- winner(W)
 70  next(leader(W)) :- winner(W)
 71  init(won(north,0))
 72  init(won(east,0))
 73  init(won(west,0))
 74  succ(0,1)
 75  succ(1,2)
 76  succ(2,3)
 77  next(won(P,M)) :- winner(P) & true(won(P,N)) & succ(N,M)
 78  next(won(P,N)) :- true(won(P,N)) & ~winner(P)
 79  cardsleft :- true(hand(P,S,R))
 80  terminal :- ~dealing & ~cardsleft
 81  share(0,0)
 82  share(1,33)
 83  share(2,67)
 84  share(3,100)
 85  goal(P,V) :- true(won(P,N)) & share(N,V)
 86  goal(random,0)
```

## Groupings

A has 18 groups, B has 19.

COMMON to A and B:
- C1: statements 0, 1, 2, 3
- C2: statements 4, 5, 6
- C3: statements 7, 8, 9, 47, 52, 69
- C4: statements 16, 39, 40, 42, 44
- C5: statements 17, 18, 19
- C6: statements 20, 71, 72, 73
- C7: statements 21, 22, 23, 24, 25, 26, 27, 28, 29
- C8: statements 30, 31, 32, 33, 34, 35, 36, 37, 43
- C9: statements 38, 79, 80
- C10: statements 41, 45, 46
- C11: statements 48, 53, 70
- C12: statements 49, 50, 54, 55, 56, 57, 58, 59, 60, 61, 62, 64
- C13: statements 51, 63, 65, 66, 67, 68
- C14: statements 74, 75, 76
- C15: statements 77, 78
- C16: statements 81, 82, 83, 84
- C17: statements 85, 86

Only in A:
- A1: statements 10, 11, 12, 13, 14, 15

Only in B:
- B1: statements 10, 11, 12
- B2: statements 13, 14, 15



# Comparison P4

## The game

Two players, south and north, on a board of three columns and four rows; south moves first. Each starts with a chief, a runner, a leaper and a soldier: south has the runner, chief and leaper on its back row from left to right and the soldier in front of the leaper; north stands the same way, turned half round. A chief steps one square in any direction. A runner moves any distance along a row or a column over empty squares. A leaper jumps exactly two squares diagonally, over anything. A soldier steps one square straight forward; when it ends a move on the far row it becomes a captain, which steps one square in any direction. No piece may move onto a piece of its own side; moving onto an enemy piece captures it, and the captured piece goes into the captor's hand (a captain as a soldier). Instead of moving, a player may put a piece from their hand on any empty square, but never a soldier on their far row. Capturing the enemy chief wins. A player with no legal move on their turn loses. If the same position (the board, both hands and the player to move) occurs for the fourth time, the game is drawn.

## The statements

```
  0  role(south)
  1  role(north)
  2  opponent(south,north)
  3  opponent(north,south)
  4  square(1,1)
  5  square(2,1)
  6  square(3,1)
  7  square(1,2)
  8  square(2,2)
  9  square(3,2)
 10  square(1,3)
 11  square(2,3)
 12  square(3,3)
 13  square(1,4)
 14  square(2,4)
 15  square(3,4)
 16  succ(1,2)
 17  succ(2,3)
 18  succ(3,4)
 19  near(A,B) :- succ(A,B)
 20  near(A,B) :- succ(B,A)
 21  two(A,B) :- succ(A,M) & succ(M,B)
 22  two(A,B) :- succ(B,M) & succ(M,A)
 23  forward(south,Y,Y2) :- succ(Y,Y2)
 24  forward(north,Y,Y2) :- succ(Y2,Y)
 25  farrow(south,4)
 26  farrow(north,1)
 27  init(at(1,1,south,runner))
 28  init(at(2,1,south,chief))
 29  init(at(3,1,south,leaper))
 30  init(at(3,2,south,soldier))
 31  init(at(3,4,north,runner))
 32  init(at(2,4,north,chief))
 33  init(at(1,4,north,leaper))
 34  init(at(1,3,north,soldier))
 35  init(hand(south,runner,0))
 36  init(hand(south,leaper,0))
 37  init(hand(south,soldier,0))
 38  init(hand(north,runner,0))
 39  init(hand(north,leaper,0))
 40  init(hand(north,soldier,0))
 41  init(control(south))
 42  occupied(X,Y) :- true(at(X,Y,P,K))
 43  own(P,X,Y) :- true(at(X,Y,P,K))
 44  kingstep(X,Y,X2,Y2) :- square(X,Y) & near(X,X2) & near(Y,Y2) & square(X2,Y2)
 45  kingstep(X,Y,X2,Y) :- square(X,Y) & near(X,X2) & square(X2,Y)
 46  kingstep(X,Y,X,Y2) :- square(X,Y) & near(Y,Y2) & square(X,Y2)
 47  reach(P,chief,X,Y,X2,Y2) :- role(P) & kingstep(X,Y,X2,Y2)
 48  reach(P,captain,X,Y,X2,Y2) :- role(P) & kingstep(X,Y,X2,Y2)
 49  reach(P,soldier,X,Y,X,Y2) :- forward(P,Y,Y2) & square(X,Y2)
 50  reach(P,leaper,X,Y,X2,Y2) :- role(P) & two(X,X2) & two(Y,Y2) & square(X,Y) & square(X2,Y2)
 51  east(X,Y,X2) :- succ(X,X2) & square(X2,Y)
 52  east(X,Y,X3) :- east(X,Y,X2) & ~occupied(X2,Y) & succ(X2,X3) & square(X3,Y)
 53  west(X,Y,X2) :- succ(X2,X) & square(X2,Y)
 54  west(X,Y,X3) :- west(X,Y,X2) & ~occupied(X2,Y) & succ(X3,X2) & square(X3,Y)
 55  up(X,Y,Y2) :- succ(Y,Y2) & square(X,Y2)
 56  up(X,Y,Y3) :- up(X,Y,Y2) & ~occupied(X,Y2) & succ(Y2,Y3) & square(X,Y3)
 57  down(X,Y,Y2) :- succ(Y2,Y) & square(X,Y2)
 58  down(X,Y,Y3) :- down(X,Y,Y2) & ~occupied(X,Y2) & succ(Y3,Y2) & square(X,Y3)
 59  reach(P,runner,X,Y,X2,Y) :- role(P) & east(X,Y,X2)
 60  reach(P,runner,X,Y,X2,Y) :- role(P) & west(X,Y,X2)
 61  reach(P,runner,X,Y,X,Y2) :- role(P) & up(X,Y,Y2)
 62  reach(P,runner,X,Y,X,Y2) :- role(P) & down(X,Y,Y2)
 63  legal(P,move(X,Y,X2,Y2)) :- true(control(P)) & true(at(X,Y,P,K)) & reach(P,K,X,Y,X2,Y2) & ~own(P,X2,Y2)
 64  vacated(X,Y) :- does(P,move(X,Y,X2,Y2))
 65  vacated(X2,Y2) :- does(P,move(X,Y,X2,Y2))
 66  promotes(P,X,Y,X2,Y2) :- does(P,move(X,Y,X2,Y2)) & true(at(X,Y,P,soldier)) & farrow(P,Y2)
 67  next(at(X2,Y2,P,K)) :- does(P,move(X,Y,X2,Y2)) & true(at(X,Y,P,K)) & ~promotes(P,X,Y,X2,Y2)
 68  next(at(X2,Y2,P,captain)) :- promotes(P,X,Y,X2,Y2)
 69  next(at(X,Y,P,K)) :- true(at(X,Y,P,K)) & ~vacated(X,Y)
 70  taken(P,K) :- does(P,move(X,Y,X2,Y2)) & opponent(P,Q) & true(at(X2,Y2,Q,K))
 71  base(runner,runner)
 72  base(leaper,leaper)
 73  base(soldier,soldier)
 74  base(captain,soldier)
 75  count(0,1)
 76  count(1,2)
 77  count(2,3)
 78  gains(P,B) :- taken(P,K) & base(K,B)
 79  legal(P,drop(K,X,Y)) :- true(control(P)) & true(hand(P,K,N)) & distinct(N,0) & square(X,Y) & ~occupied(X,Y) & ~barred(P,K,Y)
 80  barred(P,soldier,Y) :- farrow(P,Y)
 81  next(at(X,Y,P,K)) :- does(P,drop(K,X,Y))
 82  next(hand(P,B,M)) :- gains(P,B) & true(hand(P,B,N)) & count(N,M)
 83  next(hand(P,K,M)) :- does(P,drop(K,X,Y)) & true(hand(P,K,N)) & count(M,N)
 84  handchange(P,B) :- gains(P,B)
 85  handchange(P,K) :- does(P,drop(K,X,Y))
 86  next(hand(P,K,N)) :- true(hand(P,K,N)) & ~handchange(P,K)
 87  legal(P,noop) :- opponent(P,Q) & true(control(Q))
 88  next(control(Q)) :- true(control(P)) & opponent(P,Q)
 89  code(south,chief,sc)
 90  code(south,runner,sr)
 91  code(south,leaper,sl)
 92  code(south,soldier,ss)
 93  code(south,captain,sk)
 94  code(north,chief,nc)
 95  code(north,runner,nr)
 96  code(north,leaper,nl)
 97  code(north,soldier,ns)
 98  code(north,captain,nk)
 99  sq(X,Y,C) :- true(at(X,Y,P,K)) & code(P,K,C)
100  sq(X,Y,e) :- square(X,Y) & ~occupied(X,Y)
101  position(pos(A,B,C,D,E,F,G,H,I,J,K,L,R1,L1,S1,R2,L2,S2,P)) :- sq(1,1,A) & sq(2,1,B) & sq(3,1,C) & sq(1,2,D) & sq(2,2,E) & sq(3,2,F) & sq(1,3,G) & sq(2,3,H) & sq(3,3,I) & sq(1,4,J) & sq(2,4,K) & sq(3,4,L) & true(hand(south,runner,R1)) & true(hand(south,leaper,L1)) & true(hand(south,soldier,S1)) & true(hand(north,runner,R2)) & true(hand(north,leaper,L2)) & true(hand(north,soldier,S2)) & true(control(P))
102  recorded(S) :- true(seen(S,N))
103  next(seen(S,1)) :- position(S) & ~recorded(S)
104  next(seen(S,M)) :- position(S) & true(seen(S,N)) & count(N,M)
105  next(seen(S,N)) :- true(seen(S,N)) & ~position(S)
106  repeated :- position(S) & true(seen(S,3))
107  chiefless(P) :- role(P) & ~true(at(X,Y,P,chief))
108  canmove(P) :- true(at(X,Y,P,K)) & reach(P,K,X,Y,X2,Y2) & ~own(P,X2,Y2)
109  canmove(P) :- true(hand(P,K,N)) & distinct(N,0) & square(X,Y) & ~occupied(X,Y) & ~barred(P,K,Y)
110  stuck(P) :- true(control(P)) & ~canmove(P)
111  lost(P) :- chiefless(P)
112  lost(P) :- stuck(P)
113  decided :- lost(P)
114  terminal :- decided
115  terminal :- repeated
116  goal(P,0) :- lost(P)
117  goal(P,100) :- opponent(P,Q) & lost(Q)
118  goal(P,50) :- role(P) & repeated & ~decided
```

## Groupings

A has 14 groups, B has 14.

COMMON to A and B:
- C1: statements 0, 1, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15
- C2: statements 2, 3, 107, 108, 109, 110, 111, 112, 113, 114, 115, 116, 117, 118
- C3: statements 16, 17, 18
- C4: statements 19, 20
- C5: statements 25, 26
- C6: statements 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41
- C7: statements 42, 79, 80, 81, 83, 85
- C8: statements 68, 69
- C9: statements 71, 72, 73, 74
- C10: statements 75, 76, 77, 99, 100, 101, 102, 103, 104, 105, 106
- C11: statements 87, 88
- C12: statements 89, 90, 91, 92, 93, 94, 95, 96, 97, 98

Only in A:
- A1: statements 21, 22, 23, 24, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 70, 78
- A2: statements 82, 84, 86

Only in B:
- B1: statements 21, 22, 23, 24, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 70
- B2: statements 78, 82, 84, 86

