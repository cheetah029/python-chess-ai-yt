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

## Comparison P1

A has 59 groups, B has 58.

COMMON to A and B:
- C1: statements 2, 3
- C2: statements 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23
- C3: statements 25, 26, 27, 28, 29, 30, 31, 32
- C4: statements 33, 34, 35, 64, 65, 66, 67, 262, 263, 264
- C5: statements 36, 37, 38
- C6: statements 39, 211
- C7: statements 41, 43
- C8: statements 42, 73, 99, 111, 175, 183, 196, 202
- C9: statements 44, 45, 46, 49, 50, 51, 52, 53, 258
- C10: statements 47, 48, 116, 228
- C11: statements 54, 55, 56
- C12: statements 57, 58, 59, 61
- C13: statements 60, 74, 113
- C14: statements 68, 69, 71
- C15: statements 70, 80, 83, 176, 182, 212
- C16: statements 72, 76, 77, 78
- C17: statements 79, 81
- C18: statements 82, 84
- C19: statements 87, 88, 89, 90, 91, 97, 101, 102
- C20: statements 92, 93, 94, 95, 96
- C21: statements 98, 131, 132, 189
- C22: statements 100, 191
- C23: statements 106, 108, 119, 124
- C24: statements 107, 114
- C25: statements 109, 115
- C26: statements 110, 117, 118
- C27: statements 112, 185
- C28: statements 120, 121, 122, 123, 126
- C29: statements 127, 128, 129
- C30: statements 130, 133, 134
- C31: statements 135, 136, 137, 138, 139, 140, 141, 142, 143, 144, 145, 146, 147, 148, 149
- C32: statements 150, 160, 237
- C33: statements 151, 162, 206, 238
- C34: statements 152, 164, 239
- C35: statements 153, 165, 240
- C36: statements 154, 166, 241
- C37: statements 155, 167, 242
- C38: statements 156, 168, 243
- C39: statements 158, 159, 161, 163, 170, 250
- C40: statements 172, 173, 174, 177, 178, 179, 180
- C41: statements 181, 184, 186, 187, 251
- C42: statements 188, 190, 192, 193, 194, 252
- C43: statements 207, 208
- C44: statements 209, 213, 217, 218
- C45: statements 210, 222, 253, 254, 255
- C46: statements 225, 226, 227, 229, 230, 231, 232, 233, 235, 236
- C47: statements 245, 246, 248
- C48: statements 247, 249, 256, 257, 259, 260, 261, 265, 266
- C49: statements 267, 268, 269, 270, 271, 272, 273, 274, 275, 276
- C50: statements 277, 278, 279, 280, 281, 282, 283, 284, 285, 286, 287, 288, 289, 290, 291, 292, 293, 294, 295, 296, 297, 298, 299, 300, 301, 302

Only in A:
- A1: statements 0, 1, 62, 63, 85, 86, 103, 104, 105
- A2: statements 24, 40, 75, 197
- A3: statements 125, 219, 223, 234
- A4: statements 157, 169, 171, 244
- A5: statements 195, 198
- A6: statements 199, 205
- A7: statements 200, 201, 203, 204
- A8: statements 214, 215, 216, 220
- A9: statements 221, 224
- in A, listed apart as shared by several groups (each also in at most one group above): statements 2, 3, 40, 43, 44, 48, 49, 51, 54, 61, 62, 64, 69, 71, 72, 75, 76, 81, 84, 95, 96, 97, 98, 99, 100, 101, 109, 110, 111, 112, 114, 118, 126, 131, 132, 133, 134, 149, 150, 152, 153, 154, 155, 156, 158, 159, 160, 161, 170, 172, 173, 174, 178, 179, 180, 181, 184, 185, 189, 190, 191, 192, 193, 195, 197, 203, 204, 207, 208, 209, 210, 213, 215, 216, 218, 220, 221, 224, 227, 235, 236, 245, 246, 248, 250, 252, 264, 265, 275, 276

Only in B:
- B1: statements 0, 1, 85, 86, 103, 104, 105
- B2: statements 24, 40, 220, 224
- B3: statements 62, 63, 171, 214, 215, 216
- B4: statements 75, 197
- B5: statements 125, 219, 221, 223, 234
- B6: statements 157, 169, 244
- B7: statements 195, 198, 199
- B8: statements 200, 201, 203, 204, 205
- in B, listed apart as shared by several groups (each also in at most one group above): statements 0, 1, 2, 3, 40, 43, 44, 47, 48, 49, 51, 61, 64, 71, 72, 75, 76, 81, 84, 95, 96, 97, 98, 99, 100, 101, 102, 104, 106, 109, 111, 112, 114, 115, 116, 120, 122, 131, 132, 133, 134, 157, 158, 159, 161, 163, 170, 172, 173, 178, 179, 180, 184, 185, 189, 190, 191, 192, 193, 195, 197, 201, 203, 205, 207, 208, 213, 216, 218, 224, 226, 235, 236, 245, 246, 248, 249, 250, 252, 264, 265, 275, 276

