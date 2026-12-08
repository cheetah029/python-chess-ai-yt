# homestead -- groupings

File: `lgref/bench/games/homestead.gdl`. Line numbers are lines of that file.

- **lgref**: 28 groups, 16 statements in no group
- **lgref_v21_ra**: 27 groups, 0 statements in no group
- **lgref_v22**: 45 groups, 0 statements in no group

## Side by side

| line | statement | lgref | lgref_v21_ra | lgref_v22 |
|---|---|---|---|---|
| 66 | `role(red)` | G03 | G07 | G14 |
| 67 | `role(blue)` | G03 | G07 | G14 |
| 68 | `opponent(red,blue)` | G03 | G20 | G41 |
| 69 | `opponent(blue,red)` | G03 | G20 | G41 |
| 71 | `num(0)` | G00 | G02 | G02 |
| 72 | `num(N) :- succ(M,N)` | G00 | G02 | G02 |
| 73 | `succ(0,1)` | G00 | G02 | G02 |
| 74 | `succ(1,2)` | G00 | G02 | G02 |
| 75 | `succ(2,3)` | G00 | G02 | G02 |
| 76 | `succ(3,4)` | G00 | G02 | G02 |
| 77 | `succ(4,5)` | G00 | G02 | G02 |
| 78 | `succ(5,6)` | G00 | G02 | G02 |
| 79 | `succ(6,7)` | G00 | G02 | G02 |
| 80 | `succ(7,8)` | G00 | G02 | G02 |
| 81 | `succ(8,9)` | G00 | G02 | G02 |
| 82 | `succ(9,10)` | G00 | G02 | G02 |
| 83 | `succ(10,11)` | G00 | G02 | G02 |
| 84 | `less(A,B) :- succ(A,B)` | G00 | G02 | G02 |
| 85 | `less(A,C) :- succ(A,B) & less(B,C)` | G00 | G02 | G02 |
| 86 | `plus(A,0,A) :- num(A)` | G00 | G02 | G02 |
| 87 | `plus(A,B,C) :- succ(B0,B) & succ(A,A1) & plus(A1,B0,C)` | G00 | G02 | G02 |
| 88 | `atleast(N,K) :- num(N) & num(K) & ~less(N,K)` | G00 | G02 | G02 |
| 90 | `stored(N,N) :- num(N) & ~less(4,N)` | G00 | G02 | G02 |
| 91 | `stored(N,4) :- less(4,N)` | G00 | G02 | G02 |
| 92 | `gain(N,K,M) :- plus(N,K,S) & stored(S,M)` | G20 | G25 | G26 |
| 94 | `season(1,spring)` | G12 | G10 | G13 |
| 95 | `season(2,spring)` | G12 | G10 | G13 |
| 96 | `season(3,summer)` | G12 | G10 | G13 |
| 97 | `season(4,summer)` | G12 | G10 | G13 |
| 98 | `season(5,autumn)` | G12 | G10 | G13 |
| 99 | `season(6,autumn)` | G12 | G10 | G13 |
| 100 | `season(7,winter)` | G12 | G10 | G13 |
| 101 | `season(8,winter)` | G12 | G10 | G13 |
| 102 | `now(S) :- true(round(N)) & season(N,S)` | G06 | G04 | G05 |
| 103 | `next(round(N2)) :- true(phase(feeding)) & true(round(N)) & succ(N,N2)` | G06 | G04 | G05 |
| 104 | `next(round(N)) :- true(round(N)) & ~true(phase(feeding))` | G06 | G04 | G05 |
| 106 | `next(control(blue)) :- true(control(red))` | G07 | G00 | G31 |
| 107 | `next(phase(feeding)) :- true(control(blue))` | G07 | G00 | G31 |
| 108 | `next(control(red)) :- true(phase(feeding))` | G07 | G00 | G31 |
| 109 | `legal(P,noop) :- true(control(Q)) & opponent(P,Q)` | G02 | G05 | G42 |
| 111 | `next(has(P,R,N)) :- true(has(P,R,N)) & ~alters(P,R)` | G05 | G00 | G27 |
| 113 | `legal(P,rest) :- true(control(P))` | G02 | G05 | G32 |
| 114 | `alters(P,coin) :- does(P,rest)` | G01 | G00 | G32 |
| 115 | `next(has(P,coin,M)) :- does(P,rest) & true(has(P,coin,N)) & gain(N,1,M)` | G05, G20 | G00 | G32 |
| 117 | `cut(1) :- now(winter)` | G06, G13 | G13 | G08 |
| 118 | `cut(2) :- true(round(N)) & ~now(winter)` | G06 | G04 | G08 |
| 119 | `legal(P,chop) :- true(control(P)) & cut(K) & true(forest(F)) & atleast(F,K)` | G02, G13 | G13 | G08 |
| 120 | `handbonus(P,1) :- true(hired(P))` | G07, G08 | G21 | G28 |
| 121 | `handbonus(P,0) :- role(P) & ~true(hired(P))` | G03 | G21 | G28 |
| 122 | `woodyield(P,Y) :- cut(K) & handbonus(P,H) & plus(K,H,Y)` | G00, G24 | G00 | G08 |
| 123 | `alters(P,wood) :- does(P,chop)` | G01 | G00 | G08 |
| 124 | `next(has(P,wood,M)) :- does(P,chop) & woodyield(P,Y) & true(has(P,wood,N)) & gain(N,Y,M)` | G05, G24 | G00 | G08 |
| 125 | `felled :- does(P,chop)` | G13 | G13 | G08 |
| 126 | `next(forest(M)) :- does(P,chop) & cut(K) & true(forest(F)) & plus(M,K,F)` | G13 | G13 | G08 |
| 128 | `regrows :- true(phase(feeding)) & ~now(winter)` | G07 | G00 | G33 |
| 129 | `next(forest(M)) :- regrows & true(forest(F)) & gain(F,1,M)` | G13 | G13 | G33 |
| 130 | `next(forest(F)) :- true(forest(F)) & ~felled & ~regrows` | G13 | G13 | G33 |
| 132 | `dig(2) :- now(summer)` | G06 | G04 | G18 |
| 133 | `dig(1) :- true(round(N)) & ~now(summer)` | G06 | G04 | G18 |
| 134 | `legal(P,quarry) :- true(control(P))` | G02 | G05 | G18 |
| 135 | `alters(P,stone) :- does(P,quarry)` | G01 | G00 | G18 |
| 136 | `next(has(P,stone,M)) :- does(P,quarry) & dig(K) & true(has(P,stone,N)) & gain(N,K,M)` | G05 | G00 | G18 |
| 138 | `wellbonus(P,1) :- true(built(P,well))` | G14 | G06 | G15 |
| 139 | `wellbonus(P,0) :- role(P) & ~true(built(P,well))` | G03 | G06 | G15 |
| 140 | `autumnbonus(1) :- now(autumn)` | G06, G16 | G04 | G05 |
| 141 | `autumnbonus(0) :- true(round(N)) & ~now(autumn)` | G06 | G04 | G05 |
| 142 | `drought(1) :- true(round(3))` | G06 | G04 | G05 |
| 143 | `drought(0) :- true(round(N)) & distinct(N,3)` | G06 | G04 | G05 |
| 144 | `crop(P,Y) :- true(farms(P,F)) & wellbonus(P,W) & autumnbonus(A) & drought(D) & plus(F,W,S) & plus(S,A,T) & plus(Y,D,T)` | G16 | G15 | G29 |
| 145 | `legal(P,harvest) :- true(control(P)) & true(farms(P,F)) & distinct(F,0) & ~now(winter)` | G02, G16 | G15 | G29 |
| 146 | `alters(P,grain) :- does(P,harvest)` | G01 | G00 | G29 |
| 147 | `next(has(P,grain,M)) :- does(P,harvest) & crop(P,Y) & true(has(P,grain,N)) & gain(N,Y,M)` | G05, G25 | G00 | G29 |
| 149 | `legal(P,voyage) :- true(control(P)) & true(built(P,boat)) & now(summer) & ~true(sailed(P))` | G02, G14 | G06 | G16 |
| 150 | `alters(P,coin) :- does(P,voyage)` | G01 | G00 | G16 |
| 151 | `alters(P,stone) :- does(P,voyage)` | G01 | G00 | G16 |
| 152 | `next(has(P,coin,M)) :- does(P,voyage) & true(has(P,coin,N)) & gain(N,3,M)` | G05, G26 | G00 | G16 |
| 153 | `next(has(P,stone,M)) :- does(P,voyage) & true(has(P,stone,N)) & gain(N,1,M)` | G05, G20 | G25 | G16 |
| 154 | `next(sailed(P)) :- does(P,voyage)` | G14 | G06 | G16 |
| 155 | `next(sailed(P)) :- true(sailed(P))` | G14 | G06 | G15 |
| 157 | `legal(P,fish) :- true(control(P)) & true(built(P,boat)) & ~now(winter)` | G02, G14 | G06 | G34 |
| 158 | `alters(P,grain) :- does(P,fish)` | G01 | G00 | G34 |
| 159 | `next(has(P,grain,M)) :- does(P,fish) & true(has(P,grain,N)) & gain(N,1,M)` | G05, G26 | G00 | G34 |
| 161 | `legal(P,hunt) :- true(control(P)) & true(guarded(P)) & now(winter)` | G02 | G00 | G26 |
| 162 | `alters(P,grain) :- does(P,hunt)` | G01 | G00 | G26 |
| 163 | `next(has(P,grain,M)) :- does(P,hunt) & true(has(P,grain,N)) & gain(N,1,M)` | G05, G20 | G00 | G26 |
| 165 | `millbonus(P,1) :- true(built(P,mill))` | G14 | G06 | G14 |
| 166 | `millbonus(P,0) :- role(P) & ~true(built(P,mill))` | G03 | G06 | G14 |
| 167 | `price(P,grain,K) :- true(price(B)) & millbonus(P,M) & plus(B,M,K)` | G09 | G07 | G04 |
| 168 | `price(P,wood,1) :- role(P)` | G03, G09 | G07 | G04 |
| 169 | `price(P,wool,2) :- role(P)` | G03, G09 | G07 | G04 |
| 170 | `price(P,fruit,1) :- role(P)` | G03, G09 | G07 | G04 |
| 171 | `price(P,cloth,3) :- role(P)` | G03, G09 | G07 | G04 |
| 172 | `legal(P,weave) :- true(control(P)) & true(has(P,wool,N)) & atleast(N,2)` | G02 | G05 | G19 |
| 173 | `alters(P,wool) :- does(P,weave)` | G01 | G00 | G19 |
| 174 | `alters(P,cloth) :- does(P,weave)` | G01 | G00 | G19 |
| 175 | `next(has(P,wool,M)) :- does(P,weave) & true(has(P,wool,N)) & plus(M,2,N)` | G05 | G00 | G19 |
| 176 | `next(has(P,cloth,M)) :- does(P,weave) & true(has(P,cloth,N)) & gain(N,1,M)` | G05, G20 | G00 | G19 |
| 177 | `legal(P,sell(R)) :- true(control(P)) & price(P,R,K) & true(has(P,R,N)) & distinct(N,0)` | G02 | G00 | G04 |
| 178 | `alters(P,R) :- does(P,sell(R))` | G01, G02, G07 | G00 | G04 |
| 179 | `alters(P,coin) :- does(P,sell(R))` | G01, G02, G07 | G00 | G04 |
| 180 | `next(has(P,R,M)) :- does(P,sell(R)) & true(has(P,R,N)) & succ(M,N)` | G00, G02, G05, G08, G10, G19, G20, G21, G22, G24, G25, G26 | G00 | G04 |
| 181 | `next(has(P,coin,M)) :- does(P,sell(R)) & price(P,R,K) & true(has(P,coin,N)) & gain(N,K,M)` | G02, G05, G08, G09, G10, G19, G20, G21, G22, G24, G25, G26 | G00 | G04 |
| 183 | `grainsold :- does(P,sell(grain))` | G02, G09 | G07 | G04 |
| 184 | `next(price(1)) :- grainsold` | G09 | G07 | G14 |
| 185 | `next(price(2)) :- true(phase(feeding))` | G07, G09 | G07 | G14 |
| 186 | `next(price(B)) :- true(price(B)) & ~grainsold & ~true(phase(feeding))` | G09 | G07 | G14 |
| 188 | `purse(P) :- true(has(P,coin,N)) & atleast(N,2)` | G08 | G00 | G35 |
| 189 | `legal(P,buy(stone)) :- true(control(P)) & purse(P)` | G02, G08 | G00 | G36 |
| 190 | `legal(P,buy(sheep)) :- true(control(P)) & purse(P) & true(flock(P,S)) & less(S,3)` | G02, G10 | G11 | G20 |
| 191 | `legal(P,buy(woodcutter)) :- true(control(P)) & purse(P) & ~true(hired(P))` | G02, G08 | G00 | G35 |
| 192 | `legal(P,buy(dog)) :- true(control(P)) & purse(P) & ~true(guarded(P))` | G02, G08 | G22 | G37 |
| 193 | `alters(P,coin) :- does(P,buy(G))` | G01, G07, G08, G10 | G00 | G27 |
| 194 | `next(has(P,coin,M)) :- does(P,buy(G)) & true(has(P,coin,N)) & plus(M,2,N)` | G00, G05, G08, G10, G19, G20, G21, G22, G24, G25, G26 | G00 | G27 |
| 195 | `alters(P,stone) :- does(P,buy(stone))` | G01 | G00 | G36 |
| 196 | `next(has(P,stone,M)) :- does(P,buy(stone)) & true(has(P,stone,N)) & gain(N,1,M)` | G05, G08 | G00 | G36 |
| 197 | `next(hired(P)) :- does(P,buy(woodcutter))` | G08 | G00 | G35 |
| 198 | `next(hired(P)) :- true(hired(P)) & ~quits(P)` | G07, G08 | G21 | G28 |
| 199 | `next(guarded(P)) :- does(P,buy(dog))` | G08 | G22 | G37 |
| 200 | `next(guarded(P)) :- true(guarded(P))` | G02, G08 | G22 | G37 |
| 202 | `next(flock(P,M)) :- does(P,buy(sheep)) & true(flock(P,S)) & succ(S,M)` | G10 | G11 | G20 |
| 203 | `wolves(P) :- true(phase(feeding)) & now(winter) & true(flock(P,S)) & distinct(S,0) & ~true(built(P,wall)) & ~true(guarded(P))` | G07, G10 | G11 | G20 |
| 204 | `next(flock(P,M)) :- wolves(P) & true(flock(P,S)) & succ(M,S)` | G10 | G11 | G38 |
| 205 | `lambs(P) :- true(phase(feeding)) & now(spring) & true(flock(P,2))` | G07, G10 | G11 | G20 |
| 206 | `next(flock(P,3)) :- lambs(P)` | G10 | G11 | G38 |
| 207 | `next(flock(P,S)) :- true(flock(P,S)) & ~does(P,buy(sheep)) & ~wolves(P) & ~lambs(P)` | G10 | G11 | G20 |
| 208 | `alters(P,wool) :- true(phase(feeding)) & role(P)` | G01, G07 | G00 | G17 |
| 209 | `next(has(P,wool,M)) :- true(phase(feeding)) & true(flock(P,S)) & true(has(P,wool,N)) & gain(N,S,M)` | G10 | G11 | G38 |
| 211 | `goods(wood)` | G23 | G23 | G39 |
| 212 | `goods(stone)` | G23 | G23 | G39 |
| 213 | `goods(grain)` | G23 | G23 | G39 |
| 214 | `legal(P,trade(R,S)) :- true(control(P)) & goods(R) & goods(S) & distinct(R,S) & true(has(P,R,N)) & atleast(N,2)` | G02 | G05 | G21 |
| 215 | `alters(P,R) :- does(P,trade(R,S))` | G01, G02, G07 | G00 | G21 |
| 216 | `alters(P,S) :- does(P,trade(R,S))` | G01, G02, G07 | G00 | G21 |
| 217 | `next(has(P,R,M)) :- does(P,trade(R,S)) & true(has(P,R,N)) & plus(M,2,N)` | G00, G02, G05, G08, G10, G19, G20, G21, G22, G24, G25, G26 | G00 | G21 |
| 218 | `next(has(P,S,M)) :- does(P,trade(R,S)) & true(has(P,S,N)) & gain(N,1,M)` | G02, G05, G08, G10, G19, G20, G21, G22, G24, G25, G26 | G00 | G21 |
| 220 | `cost(farm,wood,2)` | G04 | G03 | G03 |
| 221 | `cost(house,wood,1)` | G04 | G03 | G03 |
| 222 | `cost(house,stone,2)` | G04 | G03 | G03 |
| 223 | `cost(well,stone,2)` | G04 | G03 | G03 |
| 224 | `cost(well,coin,1)` | G04 | G03 | G03 |
| 225 | `cost(wall,wood,3)` | G04 | G03 | G03 |
| 226 | `cost(mill,wood,2)` | G04 | G03 | G03 |
| 227 | `cost(mill,stone,1)` | G04 | G03 | G03 |
| 228 | `cost(boat,wood,2)` | G04 | G03 | G03 |
| 229 | `cost(orchard,wood,1)` | G04 | G03 | G03 |
| 230 | `cost(orchard,grain,1)` | G04 | G03 | G03 |
| 231 | `cost(chapel,wood,2)` | G04 | G03 | G03 |
| 232 | `cost(chapel,stone,2)` | G04 | G03 | G03 |
| 233 | `cost(chapel,coin,1)` | G04 | G03 | G03 |
| 234 | `short(P,B) :- cost(B,R,K) & true(has(P,R,N)) & less(N,K)` | G04 | G03 | G03 |
| 235 | `legal(P,build(farm)) :- true(control(P)) & ~short(P,farm) & true(farms(P,N)) & less(N,2)` | G02, G16 | G15 | G40 |
| 236 | `legal(P,build(house)) :- true(control(P)) & ~short(P,house) & true(houses(P,N)) & less(N,3)` | G02, G17 | G16 | G22 |
| 237 | `legal(P,build(well)) :- true(control(P)) & ~short(P,well) & ~true(built(P,well))` | G02 | G05 | G01 |
| 238 | `legal(P,build(wall)) :- true(control(P)) & ~short(P,wall) & ~true(built(P,wall))` | G02 | G05 | G01 |
| 239 | `legal(P,build(mill)) :- true(control(P)) & ~short(P,mill) & ~true(built(P,mill))` | G02 | G05 | G01 |
| 240 | `legal(P,build(boat)) :- true(control(P)) & ~short(P,boat) & ~true(built(P,boat))` | G02 | G00 | G01 |
| 241 | `legal(P,build(orchard)) :- true(control(P)) & ~short(P,orchard) & ~true(built(P,orchard))` | G02 | G05 | G01 |
| 242 | `legal(P,build(chapel)) :- true(control(P)) & ~short(P,chapel) & ~true(built(P,chapel)) & true(houses(P,H)) & atleast(H,2)` | G02, G17 | G16 | G22 |
| 243 | `alters(P,R) :- does(P,build(B)) & cost(B,R,K)` | G01, G02, G04, G07, G16, G17 | G00 | G01 |
| 244 | `next(has(P,R,M)) :- does(P,build(B)) & cost(B,R,K) & true(has(P,R,N)) & plus(M,K,N)` | G00, G02, G04, G05, G08, G10, G16, G17, G19, G20, G21, G22, G24, G25, G26 | G00 | G01 |
| 245 | `next(farms(P,M)) :- does(P,build(farm)) & true(farms(P,N)) & succ(N,M)` | G16 | G15 | G40 |
| 246 | `next(farms(P,N)) :- true(farms(P,N)) & ~does(P,build(farm))` | G02, G16 | G15 | G40 |
| 247 | `next(houses(P,M)) :- does(P,build(house)) & true(houses(P,N)) & succ(N,M)` | G17 | G16 | G22 |
| 248 | `next(houses(P,N)) :- true(houses(P,N)) & ~does(P,build(house))` | G02, G17 | G16 | G22 |
| 249 | `once(well)` | - | G00 | G01 |
| 250 | `once(wall)` | - | G00 | G01 |
| 251 | `once(mill)` | - | G00 | G01 |
| 252 | `once(boat)` | - | G00 | G01 |
| 253 | `once(orchard)` | - | G00 | G01 |
| 254 | `once(chapel)` | - | G00 | G01 |
| 255 | `next(built(P,B)) :- does(P,build(B)) & once(B)` | G02, G03, G06, G07, G10, G14, G16, G17, G21 | G00 | G01 |
| 256 | `next(built(P,B)) :- true(built(P,B))` | G14 | G06 | G15 |
| 258 | `lawless :- now(summer)` | G06, G21 | G26 | G09 |
| 259 | `lawless :- now(autumn)` | G06, G21 | G26 | G09 |
| 260 | `legal(P,raid) :- true(control(P)) & lawless & opponent(P,Q) & ~true(built(Q,wall)) & true(has(Q,grain,G)) & distinct(G,0) & true(has(P,coin,C)) & distinct(C,0)` | G02, G21 | G00 | G09 |
| 261 | `alters(P,coin) :- does(P,raid)` | G01 | G00 | G09 |
| 262 | `alters(P,grain) :- does(P,raid)` | G01 | G00 | G09 |
| 263 | `alters(Q,grain) :- does(P,raid) & opponent(P,Q)` | G01 | G00 | G09 |
| 264 | `next(has(P,coin,M)) :- does(P,raid) & true(has(P,coin,N)) & succ(M,N)` | G05, G21 | G00 | G09 |
| 265 | `next(has(P,grain,M)) :- does(P,raid) & true(has(P,grain,N)) & gain(N,1,M)` | G05, G21 | G00 | G09 |
| 266 | `next(has(Q,grain,M)) :- does(P,raid) & opponent(P,Q) & true(has(Q,grain,N)) & succ(M,N)` | G05 | G20 | G09 |
| 268 | `legal(P,festival) :- true(control(P)) & ~true(celebrated(P)) & true(has(P,grain,G)) & atleast(G,2) & purse(P)` | G02, G22 | G24 | G10 |
| 269 | `alters(P,grain) :- does(P,festival)` | G01 | G00 | G10 |
| 270 | `alters(P,coin) :- does(P,festival)` | G01 | G00 | G10 |
| 271 | `next(has(P,grain,M)) :- does(P,festival) & true(has(P,grain,N)) & plus(M,2,N)` | G05, G22 | G00 | G10 |
| 272 | `next(has(P,coin,M)) :- does(P,festival) & true(has(P,coin,N)) & plus(M,2,N)` | G05, G22 | G00 | G10 |
| 273 | `next(celebrated(P)) :- does(P,festival)` | G22 | G24 | G10 |
| 274 | `next(celebrated(P)) :- true(celebrated(P))` | G22 | G24 | G10 |
| 276 | `legal(P,gift(R)) :- true(control(P)) & food(R) & true(has(P,R,N)) & distinct(N,0) & ~true(gifted(P))` | G02 | G05 | G11 |
| 277 | `alters(P,R) :- does(P,gift(R))` | G01, G02, G07 | G00 | G11 |
| 278 | `alters(Q,R) :- does(P,gift(R)) & opponent(P,Q)` | G01, G02, G03, G06, G07, G09, G11, G21 | G00 | G11 |
| 279 | `next(has(P,R,M)) :- does(P,gift(R)) & true(has(P,R,N)) & succ(M,N)` | G00, G02, G05, G08, G10, G19, G20, G21, G22, G24, G25, G26 | G00 | G11 |
| 280 | `next(has(Q,R,M)) :- does(P,gift(R)) & opponent(P,Q) & true(has(Q,R,N)) & gain(N,1,M)` | G01, G02, G03, G05, G06, G07, G08, G09, G10, G11, G19, G20, G21, G22, G24, G25, G26 | G00 | G11 |
| 281 | `next(gifted(P)) :- does(P,gift(R))` | G02 | G05 | G11 |
| 282 | `next(gifted(P)) :- true(gifted(P))` | G02 | G05 | G11 |
| 284 | `legal(P,borrow) :- true(control(P)) & ~true(borrowed(P))` | G02 | G00 | G30 |
| 285 | `alters(P,coin) :- does(P,borrow)` | G01 | G00 | G30 |
| 286 | `next(has(P,coin,M)) :- does(P,borrow) & true(has(P,coin,N)) & gain(N,3,M)` | G05, G25 | G00 | G30 |
| 287 | `next(borrowed(P)) :- does(P,borrow)` | G02, G15 | G17 | G30 |
| 288 | `next(borrowed(P)) :- true(borrowed(P))` | G15 | G17 | G43 |
| 289 | `indebt(P) :- true(borrowed(P)) & ~true(repaid(P))` | G15 | G17 | G23 |
| 290 | `legal(P,repay) :- true(control(P)) & indebt(P) & true(has(P,coin,N)) & atleast(N,3)` | G02 | G05 | G23 |
| 291 | `alters(P,coin) :- does(P,repay)` | G01 | G00 | G23 |
| 292 | `next(has(P,coin,M)) :- does(P,repay) & true(has(P,coin,N)) & plus(M,3,N)` | G05 | G00 | G23 |
| 293 | `next(repaid(P)) :- does(P,repay)` | G02, G15 | G17 | G23 |
| 294 | `next(repaid(P)) :- true(repaid(P))` | G15 | G17 | G43 |
| 296 | `housed(P) :- true(houses(P,N)) & distinct(N,0)` | G17 | G16 | G22 |
| 297 | `food(grain)` | G02, G27 | G18 | G44 |
| 298 | `food(fruit)` | G02, G27 | G18 | G44 |
| 299 | `legal(P,feed(R)) :- true(phase(feeding)) & housed(P) & food(R) & true(has(P,R,N)) & distinct(N,0)` | G02, G27 | G18 | G24 |
| 300 | `legal(P,starve) :- true(phase(feeding)) & housed(P) & true(has(P,grain,0)) & true(has(P,fruit,0))` | G02, G18 | G19 | G25 |
| 301 | `legal(P,noop) :- true(phase(feeding)) & role(P) & ~housed(P)` | - | G00 | G42 |
| 302 | `alters(P,grain) :- does(P,feed(grain))` | G01 | G00 | G24 |
| 303 | `next(has(P,grain,M)) :- does(P,feed(grain)) & true(has(P,grain,N)) & succ(M,N)` | G05 | G00 | G24 |
| 305 | `ripe(P,1) :- true(built(P,orchard)) & ~now(winter)` | G14 | G06 | G15 |
| 306 | `ripe(P,0) :- role(P) & ~true(built(P,orchard))` | G03 | G06 | G15 |
| 307 | `ripe(P,0) :- role(P) & now(winter)` | G03 | G06 | G15 |
| 308 | `eaten(P,1) :- does(P,feed(fruit))` | G03, G27 | G18 | G24 |
| 309 | `eaten(P,0) :- role(P) & ~does(P,feed(fruit))` | G03 | G18 | G24 |
| 310 | `alters(P,fruit) :- true(phase(feeding)) & role(P)` | G01, G07 | G00 | G17 |
| 311 | `next(has(P,fruit,M)) :- true(phase(feeding)) & true(has(P,fruit,N)) & eaten(P,E) & plus(L,E,N) & ripe(P,K) & gain(L,K,M)` | - | G00 | G17 |
| 313 | `heats(P) :- true(phase(feeding)) & now(winter) & housed(P) & true(has(P,wood,N)) & distinct(N,0)` | G07 | G00 | G17 |
| 314 | `freezes(P) :- true(phase(feeding)) & now(winter) & housed(P) & true(has(P,wood,0))` | G07 | G00 | G25 |
| 315 | `alters(P,wood) :- heats(P)` | G01 | G00 | G17 |
| 316 | `next(has(P,wood,M)) :- heats(P) & true(has(P,wood,N)) & succ(M,N)` | G05 | G00 | G27 |
| 318 | `taxed(P) :- true(phase(feeding)) & now(autumn) & true(has(P,coin,N)) & atleast(N,3) & ~true(built(P,chapel))` | G07 | G00 | G06 |
| 320 | `robbed(P) :- true(phase(feeding)) & true(round(4)) & ~true(built(P,wall)) & true(has(P,coin,N)) & distinct(N,0)` | G06, G07 | G04 | G06 |
| 321 | `wage(P) :- true(phase(feeding)) & true(hired(P)) & true(has(P,coin,N)) & distinct(N,0)` | G07 | G00 | G06 |
| 322 | `quits(P) :- true(phase(feeding)) & true(hired(P)) & true(has(P,coin,0))` | G07 | G00 | G28 |
| 323 | `toll(P,2) :- wage(P) & taxed(P)` | G19 | G14 | G06 |
| 324 | `toll(P,2) :- wage(P) & robbed(P)` | G19 | G14 | G06 |
| 325 | `toll(P,1) :- wage(P) & ~taxed(P) & ~robbed(P)` | G19 | G14 | G06 |
| 326 | `toll(P,1) :- taxed(P) & ~wage(P)` | G19 | G14 | G06 |
| 327 | `toll(P,1) :- robbed(P) & ~wage(P)` | G19 | G14 | G06 |
| 328 | `alters(P,coin) :- toll(P,K)` | G01 | G00 | G17 |
| 329 | `next(has(P,coin,M)) :- toll(P,K) & true(has(P,coin,N)) & plus(M,K,N)` | G05, G19 | G14 | G06 |
| 330 | `next(has(P,coin,0)) :- toll(P,K) & true(has(P,coin,N)) & less(N,K)` | G05, G19 | G14 | G06 |
| 332 | `renown(farm,1)` | - | G08 | G01 |
| 333 | `renown(house,2)` | - | G08 | G01 |
| 334 | `renown(well,1)` | - | G08 | G01 |
| 335 | `renown(wall,1)` | - | G08 | G01 |
| 336 | `renown(mill,1)` | - | G08 | G01 |
| 337 | `renown(boat,0)` | - | G08 | G01 |
| 338 | `renown(orchard,1)` | - | G08 | G01 |
| 339 | `renown(chapel,3)` | - | G08 | G01 |
| 340 | `famed(P) :- does(P,build(B))` | G02, G11, G16, G17, G18 | G00 | G01 |
| 341 | `famed(P) :- does(P,festival)` | G18, G22 | G00 | G10 |
| 342 | `famed(P) :- clearcut(P)` | G18 | G00 | G12 |
| 343 | `famed(P) :- does(P,gift(R))` | G02, G11, G18 | G00 | G11 |
| 344 | `famed(P) :- hurt(P,L)` | G18 | G00 | G12 |
| 345 | `next(fame(P,M)) :- does(P,build(B)) & renown(B,K) & true(fame(P,N)) & plus(N,K,M)` | G00, G02, G11, G16, G17 | G08 | G01 |
| 346 | `next(fame(P,M)) :- does(P,festival) & true(fame(P,N)) & plus(N,2,M)` | G11 | G12 | G10 |
| 347 | `next(fame(P,M)) :- does(P,gift(R)) & true(fame(P,N)) & succ(N,M)` | G00, G02, G11 | G08 | G11 |
| 348 | `hurt(P,2) :- does(P,starve) & freezes(P)` | G18 | G19 | G25 |
| 349 | `hurt(P,1) :- does(P,starve) & ~freezes(P)` | G18 | G19 | G25 |
| 350 | `hurt(P,1) :- freezes(P) & ~does(P,starve)` | G18 | G19 | G25 |
| 351 | `next(fame(P,M)) :- hurt(P,L) & true(fame(P,N)) & plus(M,L,N)` | G11 | G12 | G12 |
| 352 | `next(fame(P,0)) :- hurt(P,L) & true(fame(P,N)) & less(N,L)` | G11 | G12 | G12 |
| 353 | `clearcut(P) :- does(P,chop) & cut(K) & true(forest(K))` | G13 | G13 | G08 |
| 354 | `next(fame(P,M)) :- clearcut(P) & true(fame(P,N)) & succ(M,N)` | G11 | G12 | G12 |
| 355 | `next(fame(P,0)) :- clearcut(P) & true(fame(P,0))` | G11 | G12 | G12 |
| 356 | `next(fame(P,N)) :- true(fame(P,N)) & ~famed(P)` | G11 | G12 | G12 |
| 358 | `famous(P) :- true(fame(P,N)) & atleast(N,8)` | G11 | G12 | G05 |
| 359 | `terminal :- true(round(9))` | G06 | G04 | G05 |
| 360 | `terminal :- famous(P)` | G03 | G04 | G05 |
| 362 | `clothbonus(P,1) :- true(has(P,cloth,N)) & atleast(N,2)` | G00, G11 | G02 | G12 |
| 363 | `clothbonus(P,0) :- true(has(P,cloth,N)) & less(N,2)` | G00 | G02 | G12 |
| 364 | `worth(P,W) :- true(fame(P,F)) & clothbonus(P,B) & plus(F,B,W)` | G11 | G12 | G07 |
| 365 | `standing(P,W) :- worth(P,W) & ~indebt(P)` | G03, G15 | G09 | G07 |
| 366 | `standing(P,S) :- indebt(P) & worth(P,W) & plus(S,2,W)` | G15 | G09 | G07 |
| 367 | `standing(P,0) :- indebt(P) & worth(P,W) & less(W,2)` | G15 | G09 | G07 |
| 368 | `ahead(P) :- opponent(P,Q) & standing(P,A) & standing(Q,B) & less(B,A)` | G03 | G09 | G07 |
| 369 | `ahead(P) :- opponent(P,Q) & standing(P,A) & standing(Q,A) & true(has(P,coin,C)) & true(has(Q,coin,D)) & less(D,C)` | G03 | G09 | G07 |
| 370 | `decided :- ahead(P)` | G03 | G09 | G07 |
| 371 | `goal(P,100) :- ahead(P)` | G03 | G09 | G07 |
| 372 | `goal(P,0) :- opponent(P,Q) & ahead(Q)` | G03 | G09 | G07 |
| 373 | `goal(P,50) :- role(P) & ~decided` | G03 | G09 | G07 |
| 375 | `init(control(red))` | G07 | G01 | G00 |
| 376 | `init(round(1))` | G06 | G01 | G00 |
| 377 | `init(forest(4))` | G13 | G01 | G00 |
| 378 | `init(price(2))` | G09 | G01 | G00 |
| 379 | `init(has(red,wood,2))` | G05 | G01 | G00 |
| 380 | `init(has(red,stone,1))` | G05 | G01 | G00 |
| 381 | `init(has(red,grain,1))` | G05 | G01 | G00 |
| 382 | `init(has(red,coin,1))` | G05 | G01 | G00 |
| 383 | `init(has(red,wool,0))` | G05 | G01 | G00 |
| 384 | `init(has(red,fruit,0))` | G05 | G01 | G00 |
| 385 | `init(has(red,cloth,0))` | G05 | G01 | G00 |
| 386 | `init(has(blue,wood,2))` | G05 | G01 | G00 |
| 387 | `init(has(blue,stone,1))` | G05 | G01 | G00 |
| 388 | `init(has(blue,grain,1))` | G05 | G01 | G00 |
| 389 | `init(has(blue,coin,1))` | G05 | G01 | G00 |
| 390 | `init(has(blue,wool,0))` | G05 | G01 | G00 |
| 391 | `init(has(blue,fruit,0))` | G05 | G01 | G00 |
| 392 | `init(has(blue,cloth,0))` | G05 | G01 | G00 |
| 393 | `init(farms(red,0))` | G16 | G01 | G00 |
| 394 | `init(farms(blue,0))` | G16 | G01 | G00 |
| 395 | `init(houses(red,0))` | G17 | G01 | G00 |
| 396 | `init(houses(blue,0))` | G17 | G01 | G00 |
| 397 | `init(flock(red,0))` | G10 | G01 | G00 |
| 398 | `init(flock(blue,0))` | G10 | G01 | G00 |
| 399 | `init(fame(red,0))` | G11 | G01 | G00 |
| 400 | `init(fame(blue,0))` | G11 | G01 | G00 |

## lgref by group

### lgref G00 (30 statements)

- line 71: `num(0)`
- line 72: `num(N) :- succ(M,N)`
- line 73: `succ(0,1)`
- line 74: `succ(1,2)`
- line 75: `succ(2,3)`
- line 76: `succ(3,4)`
- line 77: `succ(4,5)`
- line 78: `succ(5,6)`
- line 79: `succ(6,7)`
- line 80: `succ(7,8)`
- line 81: `succ(8,9)`
- line 82: `succ(9,10)`
- line 83: `succ(10,11)`
- line 84: `less(A,B) :- succ(A,B)`
- line 85: `less(A,C) :- succ(A,B) & less(B,C)`
- line 86: `plus(A,0,A) :- num(A)`
- line 87: `plus(A,B,C) :- succ(B0,B) & succ(A,A1) & plus(A1,B0,C)`
- line 88: `atleast(N,K) :- num(N) & num(K) & ~less(N,K)`
- line 90: `stored(N,N) :- num(N) & ~less(4,N)`
- line 91: `stored(N,4) :- less(4,N)`
- line 122: `woodyield(P,Y) :- cut(K) & handbonus(P,H) & plus(K,H,Y)` (also in G24)
- line 180: `next(has(P,R,M)) :- does(P,sell(R)) & true(has(P,R,N)) & succ(M,N)` (also in G02, G05, G08, G10, G19, G20, G21, G22, G24, G25, G26)
- line 194: `next(has(P,coin,M)) :- does(P,buy(G)) & true(has(P,coin,N)) & plus(M,2,N)` (also in G05, G08, G10, G19, G20, G21, G22, G24, G25, G26)
- line 217: `next(has(P,R,M)) :- does(P,trade(R,S)) & true(has(P,R,N)) & plus(M,2,N)` (also in G02, G05, G08, G10, G19, G20, G21, G22, G24, G25, G26)
- line 244: `next(has(P,R,M)) :- does(P,build(B)) & cost(B,R,K) & true(has(P,R,N)) & plus(M,K,N)` (also in G02, G04, G05, G08, G10, G16, G17, G19, G20, G21, G22, G24, G25, G26)
- line 279: `next(has(P,R,M)) :- does(P,gift(R)) & true(has(P,R,N)) & succ(M,N)` (also in G02, G05, G08, G10, G19, G20, G21, G22, G24, G25, G26)
- line 345: `next(fame(P,M)) :- does(P,build(B)) & renown(B,K) & true(fame(P,N)) & plus(N,K,M)` (also in G02, G11, G16, G17)
- line 347: `next(fame(P,M)) :- does(P,gift(R)) & true(fame(P,N)) & succ(N,M)` (also in G02, G11)
- line 362: `clothbonus(P,1) :- true(has(P,cloth,N)) & atleast(N,2)` (also in G11)
- line 363: `clothbonus(P,0) :- true(has(P,cloth,N)) & less(N,2)`

### lgref G01 (32 statements)

- line 114: `alters(P,coin) :- does(P,rest)`
- line 123: `alters(P,wood) :- does(P,chop)`
- line 135: `alters(P,stone) :- does(P,quarry)`
- line 146: `alters(P,grain) :- does(P,harvest)`
- line 150: `alters(P,coin) :- does(P,voyage)`
- line 151: `alters(P,stone) :- does(P,voyage)`
- line 158: `alters(P,grain) :- does(P,fish)`
- line 162: `alters(P,grain) :- does(P,hunt)`
- line 173: `alters(P,wool) :- does(P,weave)`
- line 174: `alters(P,cloth) :- does(P,weave)`
- line 178: `alters(P,R) :- does(P,sell(R))` (also in G02, G07)
- line 179: `alters(P,coin) :- does(P,sell(R))` (also in G02, G07)
- line 193: `alters(P,coin) :- does(P,buy(G))` (also in G07, G08, G10)
- line 195: `alters(P,stone) :- does(P,buy(stone))`
- line 208: `alters(P,wool) :- true(phase(feeding)) & role(P)` (also in G07)
- line 215: `alters(P,R) :- does(P,trade(R,S))` (also in G02, G07)
- line 216: `alters(P,S) :- does(P,trade(R,S))` (also in G02, G07)
- line 243: `alters(P,R) :- does(P,build(B)) & cost(B,R,K)` (also in G02, G04, G07, G16, G17)
- line 261: `alters(P,coin) :- does(P,raid)`
- line 262: `alters(P,grain) :- does(P,raid)`
- line 263: `alters(Q,grain) :- does(P,raid) & opponent(P,Q)`
- line 269: `alters(P,grain) :- does(P,festival)`
- line 270: `alters(P,coin) :- does(P,festival)`
- line 277: `alters(P,R) :- does(P,gift(R))` (also in G02, G07)
- line 278: `alters(Q,R) :- does(P,gift(R)) & opponent(P,Q)` (also in G02, G03, G06, G07, G09, G11, G21)
- line 280: `next(has(Q,R,M)) :- does(P,gift(R)) & opponent(P,Q) & true(has(Q,R,N)) & gain(N,1,M)` (also in G02, G03, G05, G06, G07, G08, G09, G10, G11, G19, G20, G21, G22, G24, G25, G26)
- line 285: `alters(P,coin) :- does(P,borrow)`
- line 291: `alters(P,coin) :- does(P,repay)`
- line 302: `alters(P,grain) :- does(P,feed(grain))`
- line 310: `alters(P,fruit) :- true(phase(feeding)) & role(P)` (also in G07)
- line 315: `alters(P,wood) :- heats(P)`
- line 328: `alters(P,coin) :- toll(P,K)`

### lgref G02 (59 statements)

- line 109: `legal(P,noop) :- true(control(Q)) & opponent(P,Q)`
- line 113: `legal(P,rest) :- true(control(P))`
- line 119: `legal(P,chop) :- true(control(P)) & cut(K) & true(forest(F)) & atleast(F,K)` (also in G13)
- line 134: `legal(P,quarry) :- true(control(P))`
- line 145: `legal(P,harvest) :- true(control(P)) & true(farms(P,F)) & distinct(F,0) & ~now(winter)` (also in G16)
- line 149: `legal(P,voyage) :- true(control(P)) & true(built(P,boat)) & now(summer) & ~true(sailed(P))` (also in G14)
- line 157: `legal(P,fish) :- true(control(P)) & true(built(P,boat)) & ~now(winter)` (also in G14)
- line 161: `legal(P,hunt) :- true(control(P)) & true(guarded(P)) & now(winter)`
- line 172: `legal(P,weave) :- true(control(P)) & true(has(P,wool,N)) & atleast(N,2)`
- line 177: `legal(P,sell(R)) :- true(control(P)) & price(P,R,K) & true(has(P,R,N)) & distinct(N,0)`
- line 178: `alters(P,R) :- does(P,sell(R))` (also in G01, G07)
- line 179: `alters(P,coin) :- does(P,sell(R))` (also in G01, G07)
- line 180: `next(has(P,R,M)) :- does(P,sell(R)) & true(has(P,R,N)) & succ(M,N)` (also in G00, G05, G08, G10, G19, G20, G21, G22, G24, G25, G26)
- line 181: `next(has(P,coin,M)) :- does(P,sell(R)) & price(P,R,K) & true(has(P,coin,N)) & gain(N,K,M)` (also in G05, G08, G09, G10, G19, G20, G21, G22, G24, G25, G26)
- line 183: `grainsold :- does(P,sell(grain))` (also in G09)
- line 189: `legal(P,buy(stone)) :- true(control(P)) & purse(P)` (also in G08)
- line 190: `legal(P,buy(sheep)) :- true(control(P)) & purse(P) & true(flock(P,S)) & less(S,3)` (also in G10)
- line 191: `legal(P,buy(woodcutter)) :- true(control(P)) & purse(P) & ~true(hired(P))` (also in G08)
- line 192: `legal(P,buy(dog)) :- true(control(P)) & purse(P) & ~true(guarded(P))` (also in G08)
- line 200: `next(guarded(P)) :- true(guarded(P))` (also in G08)
- line 214: `legal(P,trade(R,S)) :- true(control(P)) & goods(R) & goods(S) & distinct(R,S) & true(has(P,R,N)) & atleast(N,2)`
- line 215: `alters(P,R) :- does(P,trade(R,S))` (also in G01, G07)
- line 216: `alters(P,S) :- does(P,trade(R,S))` (also in G01, G07)
- line 217: `next(has(P,R,M)) :- does(P,trade(R,S)) & true(has(P,R,N)) & plus(M,2,N)` (also in G00, G05, G08, G10, G19, G20, G21, G22, G24, G25, G26)
- line 218: `next(has(P,S,M)) :- does(P,trade(R,S)) & true(has(P,S,N)) & gain(N,1,M)` (also in G05, G08, G10, G19, G20, G21, G22, G24, G25, G26)
- line 235: `legal(P,build(farm)) :- true(control(P)) & ~short(P,farm) & true(farms(P,N)) & less(N,2)` (also in G16)
- line 236: `legal(P,build(house)) :- true(control(P)) & ~short(P,house) & true(houses(P,N)) & less(N,3)` (also in G17)
- line 237: `legal(P,build(well)) :- true(control(P)) & ~short(P,well) & ~true(built(P,well))`
- line 238: `legal(P,build(wall)) :- true(control(P)) & ~short(P,wall) & ~true(built(P,wall))`
- line 239: `legal(P,build(mill)) :- true(control(P)) & ~short(P,mill) & ~true(built(P,mill))`
- line 240: `legal(P,build(boat)) :- true(control(P)) & ~short(P,boat) & ~true(built(P,boat))`
- line 241: `legal(P,build(orchard)) :- true(control(P)) & ~short(P,orchard) & ~true(built(P,orchard))`
- line 242: `legal(P,build(chapel)) :- true(control(P)) & ~short(P,chapel) & ~true(built(P,chapel)) & true(houses(P,H)) & atleast(H,2)` (also in G17)
- line 243: `alters(P,R) :- does(P,build(B)) & cost(B,R,K)` (also in G01, G04, G07, G16, G17)
- line 244: `next(has(P,R,M)) :- does(P,build(B)) & cost(B,R,K) & true(has(P,R,N)) & plus(M,K,N)` (also in G00, G04, G05, G08, G10, G16, G17, G19, G20, G21, G22, G24, G25, G26)
- line 246: `next(farms(P,N)) :- true(farms(P,N)) & ~does(P,build(farm))` (also in G16)
- line 248: `next(houses(P,N)) :- true(houses(P,N)) & ~does(P,build(house))` (also in G17)
- line 255: `next(built(P,B)) :- does(P,build(B)) & once(B)` (also in G03, G06, G07, G10, G14, G16, G17, G21)
- line 260: `legal(P,raid) :- true(control(P)) & lawless & opponent(P,Q) & ~true(built(Q,wall)) & true(has(Q,grain,G)) & distinct(G,0) & true(has(P,coin,C)) & distinct(C,0)` (also in G21)
- line 268: `legal(P,festival) :- true(control(P)) & ~true(celebrated(P)) & true(has(P,grain,G)) & atleast(G,2) & purse(P)` (also in G22)
- line 276: `legal(P,gift(R)) :- true(control(P)) & food(R) & true(has(P,R,N)) & distinct(N,0) & ~true(gifted(P))`
- line 277: `alters(P,R) :- does(P,gift(R))` (also in G01, G07)
- line 278: `alters(Q,R) :- does(P,gift(R)) & opponent(P,Q)` (also in G01, G03, G06, G07, G09, G11, G21)
- line 279: `next(has(P,R,M)) :- does(P,gift(R)) & true(has(P,R,N)) & succ(M,N)` (also in G00, G05, G08, G10, G19, G20, G21, G22, G24, G25, G26)
- line 280: `next(has(Q,R,M)) :- does(P,gift(R)) & opponent(P,Q) & true(has(Q,R,N)) & gain(N,1,M)` (also in G01, G03, G05, G06, G07, G08, G09, G10, G11, G19, G20, G21, G22, G24, G25, G26)
- line 281: `next(gifted(P)) :- does(P,gift(R))`
- line 282: `next(gifted(P)) :- true(gifted(P))`
- line 284: `legal(P,borrow) :- true(control(P)) & ~true(borrowed(P))`
- line 287: `next(borrowed(P)) :- does(P,borrow)` (also in G15)
- line 290: `legal(P,repay) :- true(control(P)) & indebt(P) & true(has(P,coin,N)) & atleast(N,3)`
- line 293: `next(repaid(P)) :- does(P,repay)` (also in G15)
- line 297: `food(grain)` (also in G27)
- line 298: `food(fruit)` (also in G27)
- line 299: `legal(P,feed(R)) :- true(phase(feeding)) & housed(P) & food(R) & true(has(P,R,N)) & distinct(N,0)` (also in G27)
- line 300: `legal(P,starve) :- true(phase(feeding)) & housed(P) & true(has(P,grain,0)) & true(has(P,fruit,0))` (also in G18)
- line 340: `famed(P) :- does(P,build(B))` (also in G11, G16, G17, G18)
- line 343: `famed(P) :- does(P,gift(R))` (also in G11, G18)
- line 345: `next(fame(P,M)) :- does(P,build(B)) & renown(B,K) & true(fame(P,N)) & plus(N,K,M)` (also in G00, G11, G16, G17)
- line 347: `next(fame(P,M)) :- does(P,gift(R)) & true(fame(P,N)) & succ(N,M)` (also in G00, G11)

### lgref G03 (26 statements)

- line 66: `role(red)`
- line 67: `role(blue)`
- line 68: `opponent(red,blue)`
- line 69: `opponent(blue,red)`
- line 121: `handbonus(P,0) :- role(P) & ~true(hired(P))`
- line 139: `wellbonus(P,0) :- role(P) & ~true(built(P,well))`
- line 166: `millbonus(P,0) :- role(P) & ~true(built(P,mill))`
- line 168: `price(P,wood,1) :- role(P)` (also in G09)
- line 169: `price(P,wool,2) :- role(P)` (also in G09)
- line 170: `price(P,fruit,1) :- role(P)` (also in G09)
- line 171: `price(P,cloth,3) :- role(P)` (also in G09)
- line 255: `next(built(P,B)) :- does(P,build(B)) & once(B)` (also in G02, G06, G07, G10, G14, G16, G17, G21)
- line 278: `alters(Q,R) :- does(P,gift(R)) & opponent(P,Q)` (also in G01, G02, G06, G07, G09, G11, G21)
- line 280: `next(has(Q,R,M)) :- does(P,gift(R)) & opponent(P,Q) & true(has(Q,R,N)) & gain(N,1,M)` (also in G01, G02, G05, G06, G07, G08, G09, G10, G11, G19, G20, G21, G22, G24, G25, G26)
- line 306: `ripe(P,0) :- role(P) & ~true(built(P,orchard))`
- line 307: `ripe(P,0) :- role(P) & now(winter)`
- line 308: `eaten(P,1) :- does(P,feed(fruit))` (also in G27)
- line 309: `eaten(P,0) :- role(P) & ~does(P,feed(fruit))`
- line 360: `terminal :- famous(P)`
- line 365: `standing(P,W) :- worth(P,W) & ~indebt(P)` (also in G15)
- line 368: `ahead(P) :- opponent(P,Q) & standing(P,A) & standing(Q,B) & less(B,A)`
- line 369: `ahead(P) :- opponent(P,Q) & standing(P,A) & standing(Q,A) & true(has(P,coin,C)) & true(has(Q,coin,D)) & less(D,C)`
- line 370: `decided :- ahead(P)`
- line 371: `goal(P,100) :- ahead(P)`
- line 372: `goal(P,0) :- opponent(P,Q) & ahead(Q)`
- line 373: `goal(P,50) :- role(P) & ~decided`

### lgref G04 (17 statements)

- line 220: `cost(farm,wood,2)`
- line 221: `cost(house,wood,1)`
- line 222: `cost(house,stone,2)`
- line 223: `cost(well,stone,2)`
- line 224: `cost(well,coin,1)`
- line 225: `cost(wall,wood,3)`
- line 226: `cost(mill,wood,2)`
- line 227: `cost(mill,stone,1)`
- line 228: `cost(boat,wood,2)`
- line 229: `cost(orchard,wood,1)`
- line 230: `cost(orchard,grain,1)`
- line 231: `cost(chapel,wood,2)`
- line 232: `cost(chapel,stone,2)`
- line 233: `cost(chapel,coin,1)`
- line 234: `short(P,B) :- cost(B,R,K) & true(has(P,R,N)) & less(N,K)`
- line 243: `alters(P,R) :- does(P,build(B)) & cost(B,R,K)` (also in G01, G02, G07, G16, G17)
- line 244: `next(has(P,R,M)) :- does(P,build(B)) & cost(B,R,K) & true(has(P,R,N)) & plus(M,K,N)` (also in G00, G02, G05, G08, G10, G16, G17, G19, G20, G21, G22, G24, G25, G26)

### lgref G05 (45 statements)

- line 111: `next(has(P,R,N)) :- true(has(P,R,N)) & ~alters(P,R)`
- line 115: `next(has(P,coin,M)) :- does(P,rest) & true(has(P,coin,N)) & gain(N,1,M)` (also in G20)
- line 124: `next(has(P,wood,M)) :- does(P,chop) & woodyield(P,Y) & true(has(P,wood,N)) & gain(N,Y,M)` (also in G24)
- line 136: `next(has(P,stone,M)) :- does(P,quarry) & dig(K) & true(has(P,stone,N)) & gain(N,K,M)`
- line 147: `next(has(P,grain,M)) :- does(P,harvest) & crop(P,Y) & true(has(P,grain,N)) & gain(N,Y,M)` (also in G25)
- line 152: `next(has(P,coin,M)) :- does(P,voyage) & true(has(P,coin,N)) & gain(N,3,M)` (also in G26)
- line 153: `next(has(P,stone,M)) :- does(P,voyage) & true(has(P,stone,N)) & gain(N,1,M)` (also in G20)
- line 159: `next(has(P,grain,M)) :- does(P,fish) & true(has(P,grain,N)) & gain(N,1,M)` (also in G26)
- line 163: `next(has(P,grain,M)) :- does(P,hunt) & true(has(P,grain,N)) & gain(N,1,M)` (also in G20)
- line 175: `next(has(P,wool,M)) :- does(P,weave) & true(has(P,wool,N)) & plus(M,2,N)`
- line 176: `next(has(P,cloth,M)) :- does(P,weave) & true(has(P,cloth,N)) & gain(N,1,M)` (also in G20)
- line 180: `next(has(P,R,M)) :- does(P,sell(R)) & true(has(P,R,N)) & succ(M,N)` (also in G00, G02, G08, G10, G19, G20, G21, G22, G24, G25, G26)
- line 181: `next(has(P,coin,M)) :- does(P,sell(R)) & price(P,R,K) & true(has(P,coin,N)) & gain(N,K,M)` (also in G02, G08, G09, G10, G19, G20, G21, G22, G24, G25, G26)
- line 194: `next(has(P,coin,M)) :- does(P,buy(G)) & true(has(P,coin,N)) & plus(M,2,N)` (also in G00, G08, G10, G19, G20, G21, G22, G24, G25, G26)
- line 196: `next(has(P,stone,M)) :- does(P,buy(stone)) & true(has(P,stone,N)) & gain(N,1,M)` (also in G08)
- line 217: `next(has(P,R,M)) :- does(P,trade(R,S)) & true(has(P,R,N)) & plus(M,2,N)` (also in G00, G02, G08, G10, G19, G20, G21, G22, G24, G25, G26)
- line 218: `next(has(P,S,M)) :- does(P,trade(R,S)) & true(has(P,S,N)) & gain(N,1,M)` (also in G02, G08, G10, G19, G20, G21, G22, G24, G25, G26)
- line 244: `next(has(P,R,M)) :- does(P,build(B)) & cost(B,R,K) & true(has(P,R,N)) & plus(M,K,N)` (also in G00, G02, G04, G08, G10, G16, G17, G19, G20, G21, G22, G24, G25, G26)
- line 264: `next(has(P,coin,M)) :- does(P,raid) & true(has(P,coin,N)) & succ(M,N)` (also in G21)
- line 265: `next(has(P,grain,M)) :- does(P,raid) & true(has(P,grain,N)) & gain(N,1,M)` (also in G21)
- line 266: `next(has(Q,grain,M)) :- does(P,raid) & opponent(P,Q) & true(has(Q,grain,N)) & succ(M,N)`
- line 271: `next(has(P,grain,M)) :- does(P,festival) & true(has(P,grain,N)) & plus(M,2,N)` (also in G22)
- line 272: `next(has(P,coin,M)) :- does(P,festival) & true(has(P,coin,N)) & plus(M,2,N)` (also in G22)
- line 279: `next(has(P,R,M)) :- does(P,gift(R)) & true(has(P,R,N)) & succ(M,N)` (also in G00, G02, G08, G10, G19, G20, G21, G22, G24, G25, G26)
- line 280: `next(has(Q,R,M)) :- does(P,gift(R)) & opponent(P,Q) & true(has(Q,R,N)) & gain(N,1,M)` (also in G01, G02, G03, G06, G07, G08, G09, G10, G11, G19, G20, G21, G22, G24, G25, G26)
- line 286: `next(has(P,coin,M)) :- does(P,borrow) & true(has(P,coin,N)) & gain(N,3,M)` (also in G25)
- line 292: `next(has(P,coin,M)) :- does(P,repay) & true(has(P,coin,N)) & plus(M,3,N)`
- line 303: `next(has(P,grain,M)) :- does(P,feed(grain)) & true(has(P,grain,N)) & succ(M,N)`
- line 316: `next(has(P,wood,M)) :- heats(P) & true(has(P,wood,N)) & succ(M,N)`
- line 329: `next(has(P,coin,M)) :- toll(P,K) & true(has(P,coin,N)) & plus(M,K,N)` (also in G19)
- line 330: `next(has(P,coin,0)) :- toll(P,K) & true(has(P,coin,N)) & less(N,K)` (also in G19)
- line 379: `init(has(red,wood,2))`
- line 380: `init(has(red,stone,1))`
- line 381: `init(has(red,grain,1))`
- line 382: `init(has(red,coin,1))`
- line 383: `init(has(red,wool,0))`
- line 384: `init(has(red,fruit,0))`
- line 385: `init(has(red,cloth,0))`
- line 386: `init(has(blue,wood,2))`
- line 387: `init(has(blue,stone,1))`
- line 388: `init(has(blue,grain,1))`
- line 389: `init(has(blue,coin,1))`
- line 390: `init(has(blue,wool,0))`
- line 391: `init(has(blue,fruit,0))`
- line 392: `init(has(blue,cloth,0))`

### lgref G06 (19 statements)

- line 102: `now(S) :- true(round(N)) & season(N,S)`
- line 103: `next(round(N2)) :- true(phase(feeding)) & true(round(N)) & succ(N,N2)`
- line 104: `next(round(N)) :- true(round(N)) & ~true(phase(feeding))`
- line 117: `cut(1) :- now(winter)` (also in G13)
- line 118: `cut(2) :- true(round(N)) & ~now(winter)`
- line 132: `dig(2) :- now(summer)`
- line 133: `dig(1) :- true(round(N)) & ~now(summer)`
- line 140: `autumnbonus(1) :- now(autumn)` (also in G16)
- line 141: `autumnbonus(0) :- true(round(N)) & ~now(autumn)`
- line 142: `drought(1) :- true(round(3))`
- line 143: `drought(0) :- true(round(N)) & distinct(N,3)`
- line 255: `next(built(P,B)) :- does(P,build(B)) & once(B)` (also in G02, G03, G07, G10, G14, G16, G17, G21)
- line 258: `lawless :- now(summer)` (also in G21)
- line 259: `lawless :- now(autumn)` (also in G21)
- line 278: `alters(Q,R) :- does(P,gift(R)) & opponent(P,Q)` (also in G01, G02, G03, G07, G09, G11, G21)
- line 280: `next(has(Q,R,M)) :- does(P,gift(R)) & opponent(P,Q) & true(has(Q,R,N)) & gain(N,1,M)` (also in G01, G02, G03, G05, G07, G08, G09, G10, G11, G19, G20, G21, G22, G24, G25, G26)
- line 320: `robbed(P) :- true(phase(feeding)) & true(round(4)) & ~true(built(P,wall)) & true(has(P,coin,N)) & distinct(N,0)` (also in G07)
- line 359: `terminal :- true(round(9))`
- line 376: `init(round(1))`

### lgref G07 (28 statements)

- line 106: `next(control(blue)) :- true(control(red))`
- line 107: `next(phase(feeding)) :- true(control(blue))`
- line 108: `next(control(red)) :- true(phase(feeding))`
- line 120: `handbonus(P,1) :- true(hired(P))` (also in G08)
- line 128: `regrows :- true(phase(feeding)) & ~now(winter)`
- line 178: `alters(P,R) :- does(P,sell(R))` (also in G01, G02)
- line 179: `alters(P,coin) :- does(P,sell(R))` (also in G01, G02)
- line 185: `next(price(2)) :- true(phase(feeding))` (also in G09)
- line 193: `alters(P,coin) :- does(P,buy(G))` (also in G01, G08, G10)
- line 198: `next(hired(P)) :- true(hired(P)) & ~quits(P)` (also in G08)
- line 203: `wolves(P) :- true(phase(feeding)) & now(winter) & true(flock(P,S)) & distinct(S,0) & ~true(built(P,wall)) & ~true(guarded(P))` (also in G10)
- line 205: `lambs(P) :- true(phase(feeding)) & now(spring) & true(flock(P,2))` (also in G10)
- line 208: `alters(P,wool) :- true(phase(feeding)) & role(P)` (also in G01)
- line 215: `alters(P,R) :- does(P,trade(R,S))` (also in G01, G02)
- line 216: `alters(P,S) :- does(P,trade(R,S))` (also in G01, G02)
- line 243: `alters(P,R) :- does(P,build(B)) & cost(B,R,K)` (also in G01, G02, G04, G16, G17)
- line 255: `next(built(P,B)) :- does(P,build(B)) & once(B)` (also in G02, G03, G06, G10, G14, G16, G17, G21)
- line 277: `alters(P,R) :- does(P,gift(R))` (also in G01, G02)
- line 278: `alters(Q,R) :- does(P,gift(R)) & opponent(P,Q)` (also in G01, G02, G03, G06, G09, G11, G21)
- line 280: `next(has(Q,R,M)) :- does(P,gift(R)) & opponent(P,Q) & true(has(Q,R,N)) & gain(N,1,M)` (also in G01, G02, G03, G05, G06, G08, G09, G10, G11, G19, G20, G21, G22, G24, G25, G26)
- line 310: `alters(P,fruit) :- true(phase(feeding)) & role(P)` (also in G01)
- line 313: `heats(P) :- true(phase(feeding)) & now(winter) & housed(P) & true(has(P,wood,N)) & distinct(N,0)`
- line 314: `freezes(P) :- true(phase(feeding)) & now(winter) & housed(P) & true(has(P,wood,0))`
- line 318: `taxed(P) :- true(phase(feeding)) & now(autumn) & true(has(P,coin,N)) & atleast(N,3) & ~true(built(P,chapel))`
- line 320: `robbed(P) :- true(phase(feeding)) & true(round(4)) & ~true(built(P,wall)) & true(has(P,coin,N)) & distinct(N,0)` (also in G06)
- line 321: `wage(P) :- true(phase(feeding)) & true(hired(P)) & true(has(P,coin,N)) & distinct(N,0)`
- line 322: `quits(P) :- true(phase(feeding)) & true(hired(P)) & true(has(P,coin,0))`
- line 375: `init(control(red))`

### lgref G08 (19 statements)

- line 120: `handbonus(P,1) :- true(hired(P))` (also in G07)
- line 180: `next(has(P,R,M)) :- does(P,sell(R)) & true(has(P,R,N)) & succ(M,N)` (also in G00, G02, G05, G10, G19, G20, G21, G22, G24, G25, G26)
- line 181: `next(has(P,coin,M)) :- does(P,sell(R)) & price(P,R,K) & true(has(P,coin,N)) & gain(N,K,M)` (also in G02, G05, G09, G10, G19, G20, G21, G22, G24, G25, G26)
- line 188: `purse(P) :- true(has(P,coin,N)) & atleast(N,2)`
- line 189: `legal(P,buy(stone)) :- true(control(P)) & purse(P)` (also in G02)
- line 191: `legal(P,buy(woodcutter)) :- true(control(P)) & purse(P) & ~true(hired(P))` (also in G02)
- line 192: `legal(P,buy(dog)) :- true(control(P)) & purse(P) & ~true(guarded(P))` (also in G02)
- line 193: `alters(P,coin) :- does(P,buy(G))` (also in G01, G07, G10)
- line 194: `next(has(P,coin,M)) :- does(P,buy(G)) & true(has(P,coin,N)) & plus(M,2,N)` (also in G00, G05, G10, G19, G20, G21, G22, G24, G25, G26)
- line 196: `next(has(P,stone,M)) :- does(P,buy(stone)) & true(has(P,stone,N)) & gain(N,1,M)` (also in G05)
- line 197: `next(hired(P)) :- does(P,buy(woodcutter))`
- line 198: `next(hired(P)) :- true(hired(P)) & ~quits(P)` (also in G07)
- line 199: `next(guarded(P)) :- does(P,buy(dog))`
- line 200: `next(guarded(P)) :- true(guarded(P))` (also in G02)
- line 217: `next(has(P,R,M)) :- does(P,trade(R,S)) & true(has(P,R,N)) & plus(M,2,N)` (also in G00, G02, G05, G10, G19, G20, G21, G22, G24, G25, G26)
- line 218: `next(has(P,S,M)) :- does(P,trade(R,S)) & true(has(P,S,N)) & gain(N,1,M)` (also in G02, G05, G10, G19, G20, G21, G22, G24, G25, G26)
- line 244: `next(has(P,R,M)) :- does(P,build(B)) & cost(B,R,K) & true(has(P,R,N)) & plus(M,K,N)` (also in G00, G02, G04, G05, G10, G16, G17, G19, G20, G21, G22, G24, G25, G26)
- line 279: `next(has(P,R,M)) :- does(P,gift(R)) & true(has(P,R,N)) & succ(M,N)` (also in G00, G02, G05, G10, G19, G20, G21, G22, G24, G25, G26)
- line 280: `next(has(Q,R,M)) :- does(P,gift(R)) & opponent(P,Q) & true(has(Q,R,N)) & gain(N,1,M)` (also in G01, G02, G03, G05, G06, G07, G09, G10, G11, G19, G20, G21, G22, G24, G25, G26)

### lgref G09 (13 statements)

- line 167: `price(P,grain,K) :- true(price(B)) & millbonus(P,M) & plus(B,M,K)`
- line 168: `price(P,wood,1) :- role(P)` (also in G03)
- line 169: `price(P,wool,2) :- role(P)` (also in G03)
- line 170: `price(P,fruit,1) :- role(P)` (also in G03)
- line 171: `price(P,cloth,3) :- role(P)` (also in G03)
- line 181: `next(has(P,coin,M)) :- does(P,sell(R)) & price(P,R,K) & true(has(P,coin,N)) & gain(N,K,M)` (also in G02, G05, G08, G10, G19, G20, G21, G22, G24, G25, G26)
- line 183: `grainsold :- does(P,sell(grain))` (also in G02)
- line 184: `next(price(1)) :- grainsold`
- line 185: `next(price(2)) :- true(phase(feeding))` (also in G07)
- line 186: `next(price(B)) :- true(price(B)) & ~grainsold & ~true(phase(feeding))`
- line 278: `alters(Q,R) :- does(P,gift(R)) & opponent(P,Q)` (also in G01, G02, G03, G06, G07, G11, G21)
- line 280: `next(has(Q,R,M)) :- does(P,gift(R)) & opponent(P,Q) & true(has(Q,R,N)) & gain(N,1,M)` (also in G01, G02, G03, G05, G06, G07, G08, G10, G11, G19, G20, G21, G22, G24, G25, G26)
- line 378: `init(price(2))`

### lgref G10 (20 statements)

- line 180: `next(has(P,R,M)) :- does(P,sell(R)) & true(has(P,R,N)) & succ(M,N)` (also in G00, G02, G05, G08, G19, G20, G21, G22, G24, G25, G26)
- line 181: `next(has(P,coin,M)) :- does(P,sell(R)) & price(P,R,K) & true(has(P,coin,N)) & gain(N,K,M)` (also in G02, G05, G08, G09, G19, G20, G21, G22, G24, G25, G26)
- line 190: `legal(P,buy(sheep)) :- true(control(P)) & purse(P) & true(flock(P,S)) & less(S,3)` (also in G02)
- line 193: `alters(P,coin) :- does(P,buy(G))` (also in G01, G07, G08)
- line 194: `next(has(P,coin,M)) :- does(P,buy(G)) & true(has(P,coin,N)) & plus(M,2,N)` (also in G00, G05, G08, G19, G20, G21, G22, G24, G25, G26)
- line 202: `next(flock(P,M)) :- does(P,buy(sheep)) & true(flock(P,S)) & succ(S,M)`
- line 203: `wolves(P) :- true(phase(feeding)) & now(winter) & true(flock(P,S)) & distinct(S,0) & ~true(built(P,wall)) & ~true(guarded(P))` (also in G07)
- line 204: `next(flock(P,M)) :- wolves(P) & true(flock(P,S)) & succ(M,S)`
- line 205: `lambs(P) :- true(phase(feeding)) & now(spring) & true(flock(P,2))` (also in G07)
- line 206: `next(flock(P,3)) :- lambs(P)`
- line 207: `next(flock(P,S)) :- true(flock(P,S)) & ~does(P,buy(sheep)) & ~wolves(P) & ~lambs(P)`
- line 209: `next(has(P,wool,M)) :- true(phase(feeding)) & true(flock(P,S)) & true(has(P,wool,N)) & gain(N,S,M)`
- line 217: `next(has(P,R,M)) :- does(P,trade(R,S)) & true(has(P,R,N)) & plus(M,2,N)` (also in G00, G02, G05, G08, G19, G20, G21, G22, G24, G25, G26)
- line 218: `next(has(P,S,M)) :- does(P,trade(R,S)) & true(has(P,S,N)) & gain(N,1,M)` (also in G02, G05, G08, G19, G20, G21, G22, G24, G25, G26)
- line 244: `next(has(P,R,M)) :- does(P,build(B)) & cost(B,R,K) & true(has(P,R,N)) & plus(M,K,N)` (also in G00, G02, G04, G05, G08, G16, G17, G19, G20, G21, G22, G24, G25, G26)
- line 255: `next(built(P,B)) :- does(P,build(B)) & once(B)` (also in G02, G03, G06, G07, G14, G16, G17, G21)
- line 279: `next(has(P,R,M)) :- does(P,gift(R)) & true(has(P,R,N)) & succ(M,N)` (also in G00, G02, G05, G08, G19, G20, G21, G22, G24, G25, G26)
- line 280: `next(has(Q,R,M)) :- does(P,gift(R)) & opponent(P,Q) & true(has(Q,R,N)) & gain(N,1,M)` (also in G01, G02, G03, G05, G06, G07, G08, G09, G11, G19, G20, G21, G22, G24, G25, G26)
- line 397: `init(flock(red,0))`
- line 398: `init(flock(blue,0))`

### lgref G11 (17 statements)

- line 278: `alters(Q,R) :- does(P,gift(R)) & opponent(P,Q)` (also in G01, G02, G03, G06, G07, G09, G21)
- line 280: `next(has(Q,R,M)) :- does(P,gift(R)) & opponent(P,Q) & true(has(Q,R,N)) & gain(N,1,M)` (also in G01, G02, G03, G05, G06, G07, G08, G09, G10, G19, G20, G21, G22, G24, G25, G26)
- line 340: `famed(P) :- does(P,build(B))` (also in G02, G16, G17, G18)
- line 343: `famed(P) :- does(P,gift(R))` (also in G02, G18)
- line 345: `next(fame(P,M)) :- does(P,build(B)) & renown(B,K) & true(fame(P,N)) & plus(N,K,M)` (also in G00, G02, G16, G17)
- line 346: `next(fame(P,M)) :- does(P,festival) & true(fame(P,N)) & plus(N,2,M)`
- line 347: `next(fame(P,M)) :- does(P,gift(R)) & true(fame(P,N)) & succ(N,M)` (also in G00, G02)
- line 351: `next(fame(P,M)) :- hurt(P,L) & true(fame(P,N)) & plus(M,L,N)`
- line 352: `next(fame(P,0)) :- hurt(P,L) & true(fame(P,N)) & less(N,L)`
- line 354: `next(fame(P,M)) :- clearcut(P) & true(fame(P,N)) & succ(M,N)`
- line 355: `next(fame(P,0)) :- clearcut(P) & true(fame(P,0))`
- line 356: `next(fame(P,N)) :- true(fame(P,N)) & ~famed(P)`
- line 358: `famous(P) :- true(fame(P,N)) & atleast(N,8)`
- line 362: `clothbonus(P,1) :- true(has(P,cloth,N)) & atleast(N,2)` (also in G00)
- line 364: `worth(P,W) :- true(fame(P,F)) & clothbonus(P,B) & plus(F,B,W)`
- line 399: `init(fame(red,0))`
- line 400: `init(fame(blue,0))`

### lgref G12 (8 statements)

- line 94: `season(1,spring)`
- line 95: `season(2,spring)`
- line 96: `season(3,summer)`
- line 97: `season(4,summer)`
- line 98: `season(5,autumn)`
- line 99: `season(6,autumn)`
- line 100: `season(7,winter)`
- line 101: `season(8,winter)`

### lgref G13 (8 statements)

- line 117: `cut(1) :- now(winter)` (also in G06)
- line 119: `legal(P,chop) :- true(control(P)) & cut(K) & true(forest(F)) & atleast(F,K)` (also in G02)
- line 125: `felled :- does(P,chop)`
- line 126: `next(forest(M)) :- does(P,chop) & cut(K) & true(forest(F)) & plus(M,K,F)`
- line 129: `next(forest(M)) :- regrows & true(forest(F)) & gain(F,1,M)`
- line 130: `next(forest(F)) :- true(forest(F)) & ~felled & ~regrows`
- line 353: `clearcut(P) :- does(P,chop) & cut(K) & true(forest(K))`
- line 377: `init(forest(4))`

### lgref G14 (9 statements)

- line 138: `wellbonus(P,1) :- true(built(P,well))`
- line 149: `legal(P,voyage) :- true(control(P)) & true(built(P,boat)) & now(summer) & ~true(sailed(P))` (also in G02)
- line 154: `next(sailed(P)) :- does(P,voyage)`
- line 155: `next(sailed(P)) :- true(sailed(P))`
- line 157: `legal(P,fish) :- true(control(P)) & true(built(P,boat)) & ~now(winter)` (also in G02)
- line 165: `millbonus(P,1) :- true(built(P,mill))`
- line 255: `next(built(P,B)) :- does(P,build(B)) & once(B)` (also in G02, G03, G06, G07, G10, G16, G17, G21)
- line 256: `next(built(P,B)) :- true(built(P,B))`
- line 305: `ripe(P,1) :- true(built(P,orchard)) & ~now(winter)`

### lgref G15 (8 statements)

- line 287: `next(borrowed(P)) :- does(P,borrow)` (also in G02)
- line 288: `next(borrowed(P)) :- true(borrowed(P))`
- line 289: `indebt(P) :- true(borrowed(P)) & ~true(repaid(P))`
- line 293: `next(repaid(P)) :- does(P,repay)` (also in G02)
- line 294: `next(repaid(P)) :- true(repaid(P))`
- line 365: `standing(P,W) :- worth(P,W) & ~indebt(P)` (also in G03)
- line 366: `standing(P,S) :- indebt(P) & worth(P,W) & plus(S,2,W)`
- line 367: `standing(P,0) :- indebt(P) & worth(P,W) & less(W,2)`

### lgref G16 (13 statements)

- line 140: `autumnbonus(1) :- now(autumn)` (also in G06)
- line 144: `crop(P,Y) :- true(farms(P,F)) & wellbonus(P,W) & autumnbonus(A) & drought(D) & plus(F,W,S) & plus(S,A,T) & plus(Y,D,T)`
- line 145: `legal(P,harvest) :- true(control(P)) & true(farms(P,F)) & distinct(F,0) & ~now(winter)` (also in G02)
- line 235: `legal(P,build(farm)) :- true(control(P)) & ~short(P,farm) & true(farms(P,N)) & less(N,2)` (also in G02)
- line 243: `alters(P,R) :- does(P,build(B)) & cost(B,R,K)` (also in G01, G02, G04, G07, G17)
- line 244: `next(has(P,R,M)) :- does(P,build(B)) & cost(B,R,K) & true(has(P,R,N)) & plus(M,K,N)` (also in G00, G02, G04, G05, G08, G10, G17, G19, G20, G21, G22, G24, G25, G26)
- line 245: `next(farms(P,M)) :- does(P,build(farm)) & true(farms(P,N)) & succ(N,M)`
- line 246: `next(farms(P,N)) :- true(farms(P,N)) & ~does(P,build(farm))` (also in G02)
- line 255: `next(built(P,B)) :- does(P,build(B)) & once(B)` (also in G02, G03, G06, G07, G10, G14, G17, G21)
- line 340: `famed(P) :- does(P,build(B))` (also in G02, G11, G17, G18)
- line 345: `next(fame(P,M)) :- does(P,build(B)) & renown(B,K) & true(fame(P,N)) & plus(N,K,M)` (also in G00, G02, G11, G17)
- line 393: `init(farms(red,0))`
- line 394: `init(farms(blue,0))`

### lgref G17 (12 statements)

- line 236: `legal(P,build(house)) :- true(control(P)) & ~short(P,house) & true(houses(P,N)) & less(N,3)` (also in G02)
- line 242: `legal(P,build(chapel)) :- true(control(P)) & ~short(P,chapel) & ~true(built(P,chapel)) & true(houses(P,H)) & atleast(H,2)` (also in G02)
- line 243: `alters(P,R) :- does(P,build(B)) & cost(B,R,K)` (also in G01, G02, G04, G07, G16)
- line 244: `next(has(P,R,M)) :- does(P,build(B)) & cost(B,R,K) & true(has(P,R,N)) & plus(M,K,N)` (also in G00, G02, G04, G05, G08, G10, G16, G19, G20, G21, G22, G24, G25, G26)
- line 247: `next(houses(P,M)) :- does(P,build(house)) & true(houses(P,N)) & succ(N,M)`
- line 248: `next(houses(P,N)) :- true(houses(P,N)) & ~does(P,build(house))` (also in G02)
- line 255: `next(built(P,B)) :- does(P,build(B)) & once(B)` (also in G02, G03, G06, G07, G10, G14, G16, G21)
- line 296: `housed(P) :- true(houses(P,N)) & distinct(N,0)`
- line 340: `famed(P) :- does(P,build(B))` (also in G02, G11, G16, G18)
- line 345: `next(fame(P,M)) :- does(P,build(B)) & renown(B,K) & true(fame(P,N)) & plus(N,K,M)` (also in G00, G02, G11, G16)
- line 395: `init(houses(red,0))`
- line 396: `init(houses(blue,0))`

### lgref G18 (9 statements)

- line 300: `legal(P,starve) :- true(phase(feeding)) & housed(P) & true(has(P,grain,0)) & true(has(P,fruit,0))` (also in G02)
- line 340: `famed(P) :- does(P,build(B))` (also in G02, G11, G16, G17)
- line 341: `famed(P) :- does(P,festival)` (also in G22)
- line 342: `famed(P) :- clearcut(P)`
- line 343: `famed(P) :- does(P,gift(R))` (also in G02, G11)
- line 344: `famed(P) :- hurt(P,L)`
- line 348: `hurt(P,2) :- does(P,starve) & freezes(P)`
- line 349: `hurt(P,1) :- does(P,starve) & ~freezes(P)`
- line 350: `hurt(P,1) :- freezes(P) & ~does(P,starve)`

### lgref G19 (15 statements)

- line 180: `next(has(P,R,M)) :- does(P,sell(R)) & true(has(P,R,N)) & succ(M,N)` (also in G00, G02, G05, G08, G10, G20, G21, G22, G24, G25, G26)
- line 181: `next(has(P,coin,M)) :- does(P,sell(R)) & price(P,R,K) & true(has(P,coin,N)) & gain(N,K,M)` (also in G02, G05, G08, G09, G10, G20, G21, G22, G24, G25, G26)
- line 194: `next(has(P,coin,M)) :- does(P,buy(G)) & true(has(P,coin,N)) & plus(M,2,N)` (also in G00, G05, G08, G10, G20, G21, G22, G24, G25, G26)
- line 217: `next(has(P,R,M)) :- does(P,trade(R,S)) & true(has(P,R,N)) & plus(M,2,N)` (also in G00, G02, G05, G08, G10, G20, G21, G22, G24, G25, G26)
- line 218: `next(has(P,S,M)) :- does(P,trade(R,S)) & true(has(P,S,N)) & gain(N,1,M)` (also in G02, G05, G08, G10, G20, G21, G22, G24, G25, G26)
- line 244: `next(has(P,R,M)) :- does(P,build(B)) & cost(B,R,K) & true(has(P,R,N)) & plus(M,K,N)` (also in G00, G02, G04, G05, G08, G10, G16, G17, G20, G21, G22, G24, G25, G26)
- line 279: `next(has(P,R,M)) :- does(P,gift(R)) & true(has(P,R,N)) & succ(M,N)` (also in G00, G02, G05, G08, G10, G20, G21, G22, G24, G25, G26)
- line 280: `next(has(Q,R,M)) :- does(P,gift(R)) & opponent(P,Q) & true(has(Q,R,N)) & gain(N,1,M)` (also in G01, G02, G03, G05, G06, G07, G08, G09, G10, G11, G20, G21, G22, G24, G25, G26)
- line 323: `toll(P,2) :- wage(P) & taxed(P)`
- line 324: `toll(P,2) :- wage(P) & robbed(P)`
- line 325: `toll(P,1) :- wage(P) & ~taxed(P) & ~robbed(P)`
- line 326: `toll(P,1) :- taxed(P) & ~wage(P)`
- line 327: `toll(P,1) :- robbed(P) & ~wage(P)`
- line 329: `next(has(P,coin,M)) :- toll(P,K) & true(has(P,coin,N)) & plus(M,K,N)` (also in G05)
- line 330: `next(has(P,coin,0)) :- toll(P,K) & true(has(P,coin,N)) & less(N,K)` (also in G05)

### lgref G20 (13 statements)

- line 92: `gain(N,K,M) :- plus(N,K,S) & stored(S,M)`
- line 115: `next(has(P,coin,M)) :- does(P,rest) & true(has(P,coin,N)) & gain(N,1,M)` (also in G05)
- line 153: `next(has(P,stone,M)) :- does(P,voyage) & true(has(P,stone,N)) & gain(N,1,M)` (also in G05)
- line 163: `next(has(P,grain,M)) :- does(P,hunt) & true(has(P,grain,N)) & gain(N,1,M)` (also in G05)
- line 176: `next(has(P,cloth,M)) :- does(P,weave) & true(has(P,cloth,N)) & gain(N,1,M)` (also in G05)
- line 180: `next(has(P,R,M)) :- does(P,sell(R)) & true(has(P,R,N)) & succ(M,N)` (also in G00, G02, G05, G08, G10, G19, G21, G22, G24, G25, G26)
- line 181: `next(has(P,coin,M)) :- does(P,sell(R)) & price(P,R,K) & true(has(P,coin,N)) & gain(N,K,M)` (also in G02, G05, G08, G09, G10, G19, G21, G22, G24, G25, G26)
- line 194: `next(has(P,coin,M)) :- does(P,buy(G)) & true(has(P,coin,N)) & plus(M,2,N)` (also in G00, G05, G08, G10, G19, G21, G22, G24, G25, G26)
- line 217: `next(has(P,R,M)) :- does(P,trade(R,S)) & true(has(P,R,N)) & plus(M,2,N)` (also in G00, G02, G05, G08, G10, G19, G21, G22, G24, G25, G26)
- line 218: `next(has(P,S,M)) :- does(P,trade(R,S)) & true(has(P,S,N)) & gain(N,1,M)` (also in G02, G05, G08, G10, G19, G21, G22, G24, G25, G26)
- line 244: `next(has(P,R,M)) :- does(P,build(B)) & cost(B,R,K) & true(has(P,R,N)) & plus(M,K,N)` (also in G00, G02, G04, G05, G08, G10, G16, G17, G19, G21, G22, G24, G25, G26)
- line 279: `next(has(P,R,M)) :- does(P,gift(R)) & true(has(P,R,N)) & succ(M,N)` (also in G00, G02, G05, G08, G10, G19, G21, G22, G24, G25, G26)
- line 280: `next(has(Q,R,M)) :- does(P,gift(R)) & opponent(P,Q) & true(has(Q,R,N)) & gain(N,1,M)` (also in G01, G02, G03, G05, G06, G07, G08, G09, G10, G11, G19, G21, G22, G24, G25, G26)

### lgref G21 (15 statements)

- line 180: `next(has(P,R,M)) :- does(P,sell(R)) & true(has(P,R,N)) & succ(M,N)` (also in G00, G02, G05, G08, G10, G19, G20, G22, G24, G25, G26)
- line 181: `next(has(P,coin,M)) :- does(P,sell(R)) & price(P,R,K) & true(has(P,coin,N)) & gain(N,K,M)` (also in G02, G05, G08, G09, G10, G19, G20, G22, G24, G25, G26)
- line 194: `next(has(P,coin,M)) :- does(P,buy(G)) & true(has(P,coin,N)) & plus(M,2,N)` (also in G00, G05, G08, G10, G19, G20, G22, G24, G25, G26)
- line 217: `next(has(P,R,M)) :- does(P,trade(R,S)) & true(has(P,R,N)) & plus(M,2,N)` (also in G00, G02, G05, G08, G10, G19, G20, G22, G24, G25, G26)
- line 218: `next(has(P,S,M)) :- does(P,trade(R,S)) & true(has(P,S,N)) & gain(N,1,M)` (also in G02, G05, G08, G10, G19, G20, G22, G24, G25, G26)
- line 244: `next(has(P,R,M)) :- does(P,build(B)) & cost(B,R,K) & true(has(P,R,N)) & plus(M,K,N)` (also in G00, G02, G04, G05, G08, G10, G16, G17, G19, G20, G22, G24, G25, G26)
- line 255: `next(built(P,B)) :- does(P,build(B)) & once(B)` (also in G02, G03, G06, G07, G10, G14, G16, G17)
- line 258: `lawless :- now(summer)` (also in G06)
- line 259: `lawless :- now(autumn)` (also in G06)
- line 260: `legal(P,raid) :- true(control(P)) & lawless & opponent(P,Q) & ~true(built(Q,wall)) & true(has(Q,grain,G)) & distinct(G,0) & true(has(P,coin,C)) & distinct(C,0)` (also in G02)
- line 264: `next(has(P,coin,M)) :- does(P,raid) & true(has(P,coin,N)) & succ(M,N)` (also in G05)
- line 265: `next(has(P,grain,M)) :- does(P,raid) & true(has(P,grain,N)) & gain(N,1,M)` (also in G05)
- line 278: `alters(Q,R) :- does(P,gift(R)) & opponent(P,Q)` (also in G01, G02, G03, G06, G07, G09, G11)
- line 279: `next(has(P,R,M)) :- does(P,gift(R)) & true(has(P,R,N)) & succ(M,N)` (also in G00, G02, G05, G08, G10, G19, G20, G22, G24, G25, G26)
- line 280: `next(has(Q,R,M)) :- does(P,gift(R)) & opponent(P,Q) & true(has(Q,R,N)) & gain(N,1,M)` (also in G01, G02, G03, G05, G06, G07, G08, G09, G10, G11, G19, G20, G22, G24, G25, G26)

### lgref G22 (14 statements)

- line 180: `next(has(P,R,M)) :- does(P,sell(R)) & true(has(P,R,N)) & succ(M,N)` (also in G00, G02, G05, G08, G10, G19, G20, G21, G24, G25, G26)
- line 181: `next(has(P,coin,M)) :- does(P,sell(R)) & price(P,R,K) & true(has(P,coin,N)) & gain(N,K,M)` (also in G02, G05, G08, G09, G10, G19, G20, G21, G24, G25, G26)
- line 194: `next(has(P,coin,M)) :- does(P,buy(G)) & true(has(P,coin,N)) & plus(M,2,N)` (also in G00, G05, G08, G10, G19, G20, G21, G24, G25, G26)
- line 217: `next(has(P,R,M)) :- does(P,trade(R,S)) & true(has(P,R,N)) & plus(M,2,N)` (also in G00, G02, G05, G08, G10, G19, G20, G21, G24, G25, G26)
- line 218: `next(has(P,S,M)) :- does(P,trade(R,S)) & true(has(P,S,N)) & gain(N,1,M)` (also in G02, G05, G08, G10, G19, G20, G21, G24, G25, G26)
- line 244: `next(has(P,R,M)) :- does(P,build(B)) & cost(B,R,K) & true(has(P,R,N)) & plus(M,K,N)` (also in G00, G02, G04, G05, G08, G10, G16, G17, G19, G20, G21, G24, G25, G26)
- line 268: `legal(P,festival) :- true(control(P)) & ~true(celebrated(P)) & true(has(P,grain,G)) & atleast(G,2) & purse(P)` (also in G02)
- line 271: `next(has(P,grain,M)) :- does(P,festival) & true(has(P,grain,N)) & plus(M,2,N)` (also in G05)
- line 272: `next(has(P,coin,M)) :- does(P,festival) & true(has(P,coin,N)) & plus(M,2,N)` (also in G05)
- line 273: `next(celebrated(P)) :- does(P,festival)`
- line 274: `next(celebrated(P)) :- true(celebrated(P))`
- line 279: `next(has(P,R,M)) :- does(P,gift(R)) & true(has(P,R,N)) & succ(M,N)` (also in G00, G02, G05, G08, G10, G19, G20, G21, G24, G25, G26)
- line 280: `next(has(Q,R,M)) :- does(P,gift(R)) & opponent(P,Q) & true(has(Q,R,N)) & gain(N,1,M)` (also in G01, G02, G03, G05, G06, G07, G08, G09, G10, G11, G19, G20, G21, G24, G25, G26)
- line 341: `famed(P) :- does(P,festival)` (also in G18)

### lgref G23 (3 statements)

- line 211: `goods(wood)`
- line 212: `goods(stone)`
- line 213: `goods(grain)`

### lgref G24 (10 statements)

- line 122: `woodyield(P,Y) :- cut(K) & handbonus(P,H) & plus(K,H,Y)` (also in G00)
- line 124: `next(has(P,wood,M)) :- does(P,chop) & woodyield(P,Y) & true(has(P,wood,N)) & gain(N,Y,M)` (also in G05)
- line 180: `next(has(P,R,M)) :- does(P,sell(R)) & true(has(P,R,N)) & succ(M,N)` (also in G00, G02, G05, G08, G10, G19, G20, G21, G22, G25, G26)
- line 181: `next(has(P,coin,M)) :- does(P,sell(R)) & price(P,R,K) & true(has(P,coin,N)) & gain(N,K,M)` (also in G02, G05, G08, G09, G10, G19, G20, G21, G22, G25, G26)
- line 194: `next(has(P,coin,M)) :- does(P,buy(G)) & true(has(P,coin,N)) & plus(M,2,N)` (also in G00, G05, G08, G10, G19, G20, G21, G22, G25, G26)
- line 217: `next(has(P,R,M)) :- does(P,trade(R,S)) & true(has(P,R,N)) & plus(M,2,N)` (also in G00, G02, G05, G08, G10, G19, G20, G21, G22, G25, G26)
- line 218: `next(has(P,S,M)) :- does(P,trade(R,S)) & true(has(P,S,N)) & gain(N,1,M)` (also in G02, G05, G08, G10, G19, G20, G21, G22, G25, G26)
- line 244: `next(has(P,R,M)) :- does(P,build(B)) & cost(B,R,K) & true(has(P,R,N)) & plus(M,K,N)` (also in G00, G02, G04, G05, G08, G10, G16, G17, G19, G20, G21, G22, G25, G26)
- line 279: `next(has(P,R,M)) :- does(P,gift(R)) & true(has(P,R,N)) & succ(M,N)` (also in G00, G02, G05, G08, G10, G19, G20, G21, G22, G25, G26)
- line 280: `next(has(Q,R,M)) :- does(P,gift(R)) & opponent(P,Q) & true(has(Q,R,N)) & gain(N,1,M)` (also in G01, G02, G03, G05, G06, G07, G08, G09, G10, G11, G19, G20, G21, G22, G25, G26)

### lgref G25 (10 statements)

- line 147: `next(has(P,grain,M)) :- does(P,harvest) & crop(P,Y) & true(has(P,grain,N)) & gain(N,Y,M)` (also in G05)
- line 180: `next(has(P,R,M)) :- does(P,sell(R)) & true(has(P,R,N)) & succ(M,N)` (also in G00, G02, G05, G08, G10, G19, G20, G21, G22, G24, G26)
- line 181: `next(has(P,coin,M)) :- does(P,sell(R)) & price(P,R,K) & true(has(P,coin,N)) & gain(N,K,M)` (also in G02, G05, G08, G09, G10, G19, G20, G21, G22, G24, G26)
- line 194: `next(has(P,coin,M)) :- does(P,buy(G)) & true(has(P,coin,N)) & plus(M,2,N)` (also in G00, G05, G08, G10, G19, G20, G21, G22, G24, G26)
- line 217: `next(has(P,R,M)) :- does(P,trade(R,S)) & true(has(P,R,N)) & plus(M,2,N)` (also in G00, G02, G05, G08, G10, G19, G20, G21, G22, G24, G26)
- line 218: `next(has(P,S,M)) :- does(P,trade(R,S)) & true(has(P,S,N)) & gain(N,1,M)` (also in G02, G05, G08, G10, G19, G20, G21, G22, G24, G26)
- line 244: `next(has(P,R,M)) :- does(P,build(B)) & cost(B,R,K) & true(has(P,R,N)) & plus(M,K,N)` (also in G00, G02, G04, G05, G08, G10, G16, G17, G19, G20, G21, G22, G24, G26)
- line 279: `next(has(P,R,M)) :- does(P,gift(R)) & true(has(P,R,N)) & succ(M,N)` (also in G00, G02, G05, G08, G10, G19, G20, G21, G22, G24, G26)
- line 280: `next(has(Q,R,M)) :- does(P,gift(R)) & opponent(P,Q) & true(has(Q,R,N)) & gain(N,1,M)` (also in G01, G02, G03, G05, G06, G07, G08, G09, G10, G11, G19, G20, G21, G22, G24, G26)
- line 286: `next(has(P,coin,M)) :- does(P,borrow) & true(has(P,coin,N)) & gain(N,3,M)` (also in G05)

### lgref G26 (10 statements)

- line 152: `next(has(P,coin,M)) :- does(P,voyage) & true(has(P,coin,N)) & gain(N,3,M)` (also in G05)
- line 159: `next(has(P,grain,M)) :- does(P,fish) & true(has(P,grain,N)) & gain(N,1,M)` (also in G05)
- line 180: `next(has(P,R,M)) :- does(P,sell(R)) & true(has(P,R,N)) & succ(M,N)` (also in G00, G02, G05, G08, G10, G19, G20, G21, G22, G24, G25)
- line 181: `next(has(P,coin,M)) :- does(P,sell(R)) & price(P,R,K) & true(has(P,coin,N)) & gain(N,K,M)` (also in G02, G05, G08, G09, G10, G19, G20, G21, G22, G24, G25)
- line 194: `next(has(P,coin,M)) :- does(P,buy(G)) & true(has(P,coin,N)) & plus(M,2,N)` (also in G00, G05, G08, G10, G19, G20, G21, G22, G24, G25)
- line 217: `next(has(P,R,M)) :- does(P,trade(R,S)) & true(has(P,R,N)) & plus(M,2,N)` (also in G00, G02, G05, G08, G10, G19, G20, G21, G22, G24, G25)
- line 218: `next(has(P,S,M)) :- does(P,trade(R,S)) & true(has(P,S,N)) & gain(N,1,M)` (also in G02, G05, G08, G10, G19, G20, G21, G22, G24, G25)
- line 244: `next(has(P,R,M)) :- does(P,build(B)) & cost(B,R,K) & true(has(P,R,N)) & plus(M,K,N)` (also in G00, G02, G04, G05, G08, G10, G16, G17, G19, G20, G21, G22, G24, G25)
- line 279: `next(has(P,R,M)) :- does(P,gift(R)) & true(has(P,R,N)) & succ(M,N)` (also in G00, G02, G05, G08, G10, G19, G20, G21, G22, G24, G25)
- line 280: `next(has(Q,R,M)) :- does(P,gift(R)) & opponent(P,Q) & true(has(Q,R,N)) & gain(N,1,M)` (also in G01, G02, G03, G05, G06, G07, G08, G09, G10, G11, G19, G20, G21, G22, G24, G25)

### lgref G27 (4 statements)

- line 297: `food(grain)` (also in G02)
- line 298: `food(fruit)` (also in G02)
- line 299: `legal(P,feed(R)) :- true(phase(feeding)) & housed(P) & food(R) & true(has(P,R,N)) & distinct(N,0)` (also in G02)
- line 308: `eaten(P,1) :- does(P,feed(fruit))` (also in G03)

### lgref: statements in no group

- line 249: `once(well)`
- line 250: `once(wall)`
- line 251: `once(mill)`
- line 252: `once(boat)`
- line 253: `once(orchard)`
- line 254: `once(chapel)`
- line 301: `legal(P,noop) :- true(phase(feeding)) & role(P) & ~housed(P)`
- line 311: `next(has(P,fruit,M)) :- true(phase(feeding)) & true(has(P,fruit,N)) & eaten(P,E) & plus(L,E,N) & ripe(P,K) & gain(L,K,M)`
- line 332: `renown(farm,1)`
- line 333: `renown(house,2)`
- line 334: `renown(well,1)`
- line 335: `renown(wall,1)`
- line 336: `renown(mill,1)`
- line 337: `renown(boat,0)`
- line 338: `renown(orchard,1)`
- line 339: `renown(chapel,3)`


## lgref_v21_ra by group

### lgref_v21_ra G00 (91 statements)

- line 106: `next(control(blue)) :- true(control(red))`
- line 107: `next(phase(feeding)) :- true(control(blue))`
- line 108: `next(control(red)) :- true(phase(feeding))`
- line 111: `next(has(P,R,N)) :- true(has(P,R,N)) & ~alters(P,R)`
- line 114: `alters(P,coin) :- does(P,rest)`
- line 115: `next(has(P,coin,M)) :- does(P,rest) & true(has(P,coin,N)) & gain(N,1,M)`
- line 122: `woodyield(P,Y) :- cut(K) & handbonus(P,H) & plus(K,H,Y)`
- line 123: `alters(P,wood) :- does(P,chop)`
- line 124: `next(has(P,wood,M)) :- does(P,chop) & woodyield(P,Y) & true(has(P,wood,N)) & gain(N,Y,M)`
- line 128: `regrows :- true(phase(feeding)) & ~now(winter)`
- line 135: `alters(P,stone) :- does(P,quarry)`
- line 136: `next(has(P,stone,M)) :- does(P,quarry) & dig(K) & true(has(P,stone,N)) & gain(N,K,M)`
- line 146: `alters(P,grain) :- does(P,harvest)`
- line 147: `next(has(P,grain,M)) :- does(P,harvest) & crop(P,Y) & true(has(P,grain,N)) & gain(N,Y,M)`
- line 150: `alters(P,coin) :- does(P,voyage)`
- line 151: `alters(P,stone) :- does(P,voyage)`
- line 152: `next(has(P,coin,M)) :- does(P,voyage) & true(has(P,coin,N)) & gain(N,3,M)`
- line 158: `alters(P,grain) :- does(P,fish)`
- line 159: `next(has(P,grain,M)) :- does(P,fish) & true(has(P,grain,N)) & gain(N,1,M)`
- line 161: `legal(P,hunt) :- true(control(P)) & true(guarded(P)) & now(winter)`
- line 162: `alters(P,grain) :- does(P,hunt)`
- line 163: `next(has(P,grain,M)) :- does(P,hunt) & true(has(P,grain,N)) & gain(N,1,M)`
- line 173: `alters(P,wool) :- does(P,weave)`
- line 174: `alters(P,cloth) :- does(P,weave)`
- line 175: `next(has(P,wool,M)) :- does(P,weave) & true(has(P,wool,N)) & plus(M,2,N)`
- line 176: `next(has(P,cloth,M)) :- does(P,weave) & true(has(P,cloth,N)) & gain(N,1,M)`
- line 177: `legal(P,sell(R)) :- true(control(P)) & price(P,R,K) & true(has(P,R,N)) & distinct(N,0)`
- line 178: `alters(P,R) :- does(P,sell(R))`
- line 179: `alters(P,coin) :- does(P,sell(R))`
- line 180: `next(has(P,R,M)) :- does(P,sell(R)) & true(has(P,R,N)) & succ(M,N)`
- line 181: `next(has(P,coin,M)) :- does(P,sell(R)) & price(P,R,K) & true(has(P,coin,N)) & gain(N,K,M)`
- line 188: `purse(P) :- true(has(P,coin,N)) & atleast(N,2)`
- line 189: `legal(P,buy(stone)) :- true(control(P)) & purse(P)`
- line 191: `legal(P,buy(woodcutter)) :- true(control(P)) & purse(P) & ~true(hired(P))`
- line 193: `alters(P,coin) :- does(P,buy(G))`
- line 194: `next(has(P,coin,M)) :- does(P,buy(G)) & true(has(P,coin,N)) & plus(M,2,N)`
- line 195: `alters(P,stone) :- does(P,buy(stone))`
- line 196: `next(has(P,stone,M)) :- does(P,buy(stone)) & true(has(P,stone,N)) & gain(N,1,M)`
- line 197: `next(hired(P)) :- does(P,buy(woodcutter))`
- line 208: `alters(P,wool) :- true(phase(feeding)) & role(P)`
- line 215: `alters(P,R) :- does(P,trade(R,S))`
- line 216: `alters(P,S) :- does(P,trade(R,S))`
- line 217: `next(has(P,R,M)) :- does(P,trade(R,S)) & true(has(P,R,N)) & plus(M,2,N)`
- line 218: `next(has(P,S,M)) :- does(P,trade(R,S)) & true(has(P,S,N)) & gain(N,1,M)`
- line 240: `legal(P,build(boat)) :- true(control(P)) & ~short(P,boat) & ~true(built(P,boat))`
- line 243: `alters(P,R) :- does(P,build(B)) & cost(B,R,K)`
- line 244: `next(has(P,R,M)) :- does(P,build(B)) & cost(B,R,K) & true(has(P,R,N)) & plus(M,K,N)`
- line 249: `once(well)`
- line 250: `once(wall)`
- line 251: `once(mill)`
- line 252: `once(boat)`
- line 253: `once(orchard)`
- line 254: `once(chapel)`
- line 255: `next(built(P,B)) :- does(P,build(B)) & once(B)`
- line 260: `legal(P,raid) :- true(control(P)) & lawless & opponent(P,Q) & ~true(built(Q,wall)) & true(has(Q,grain,G)) & distinct(G,0) & true(has(P,coin,C)) & distinct(C,0)`
- line 261: `alters(P,coin) :- does(P,raid)`
- line 262: `alters(P,grain) :- does(P,raid)`
- line 263: `alters(Q,grain) :- does(P,raid) & opponent(P,Q)`
- line 264: `next(has(P,coin,M)) :- does(P,raid) & true(has(P,coin,N)) & succ(M,N)`
- line 265: `next(has(P,grain,M)) :- does(P,raid) & true(has(P,grain,N)) & gain(N,1,M)`
- line 269: `alters(P,grain) :- does(P,festival)`
- line 270: `alters(P,coin) :- does(P,festival)`
- line 271: `next(has(P,grain,M)) :- does(P,festival) & true(has(P,grain,N)) & plus(M,2,N)`
- line 272: `next(has(P,coin,M)) :- does(P,festival) & true(has(P,coin,N)) & plus(M,2,N)`
- line 277: `alters(P,R) :- does(P,gift(R))`
- line 278: `alters(Q,R) :- does(P,gift(R)) & opponent(P,Q)`
- line 279: `next(has(P,R,M)) :- does(P,gift(R)) & true(has(P,R,N)) & succ(M,N)`
- line 280: `next(has(Q,R,M)) :- does(P,gift(R)) & opponent(P,Q) & true(has(Q,R,N)) & gain(N,1,M)`
- line 284: `legal(P,borrow) :- true(control(P)) & ~true(borrowed(P))`
- line 285: `alters(P,coin) :- does(P,borrow)`
- line 286: `next(has(P,coin,M)) :- does(P,borrow) & true(has(P,coin,N)) & gain(N,3,M)`
- line 291: `alters(P,coin) :- does(P,repay)`
- line 292: `next(has(P,coin,M)) :- does(P,repay) & true(has(P,coin,N)) & plus(M,3,N)`
- line 301: `legal(P,noop) :- true(phase(feeding)) & role(P) & ~housed(P)`
- line 302: `alters(P,grain) :- does(P,feed(grain))`
- line 303: `next(has(P,grain,M)) :- does(P,feed(grain)) & true(has(P,grain,N)) & succ(M,N)`
- line 310: `alters(P,fruit) :- true(phase(feeding)) & role(P)`
- line 311: `next(has(P,fruit,M)) :- true(phase(feeding)) & true(has(P,fruit,N)) & eaten(P,E) & plus(L,E,N) & ripe(P,K) & gain(L,K,M)`
- line 313: `heats(P) :- true(phase(feeding)) & now(winter) & housed(P) & true(has(P,wood,N)) & distinct(N,0)`
- line 314: `freezes(P) :- true(phase(feeding)) & now(winter) & housed(P) & true(has(P,wood,0))`
- line 315: `alters(P,wood) :- heats(P)`
- line 316: `next(has(P,wood,M)) :- heats(P) & true(has(P,wood,N)) & succ(M,N)`
- line 318: `taxed(P) :- true(phase(feeding)) & now(autumn) & true(has(P,coin,N)) & atleast(N,3) & ~true(built(P,chapel))`
- line 321: `wage(P) :- true(phase(feeding)) & true(hired(P)) & true(has(P,coin,N)) & distinct(N,0)`
- line 322: `quits(P) :- true(phase(feeding)) & true(hired(P)) & true(has(P,coin,0))`
- line 328: `alters(P,coin) :- toll(P,K)`
- line 340: `famed(P) :- does(P,build(B))`
- line 341: `famed(P) :- does(P,festival)`
- line 342: `famed(P) :- clearcut(P)`
- line 343: `famed(P) :- does(P,gift(R))`
- line 344: `famed(P) :- hurt(P,L)`

### lgref_v21_ra G01 (26 statements)

- line 375: `init(control(red))`
- line 376: `init(round(1))`
- line 377: `init(forest(4))`
- line 378: `init(price(2))`
- line 379: `init(has(red,wood,2))`
- line 380: `init(has(red,stone,1))`
- line 381: `init(has(red,grain,1))`
- line 382: `init(has(red,coin,1))`
- line 383: `init(has(red,wool,0))`
- line 384: `init(has(red,fruit,0))`
- line 385: `init(has(red,cloth,0))`
- line 386: `init(has(blue,wood,2))`
- line 387: `init(has(blue,stone,1))`
- line 388: `init(has(blue,grain,1))`
- line 389: `init(has(blue,coin,1))`
- line 390: `init(has(blue,wool,0))`
- line 391: `init(has(blue,fruit,0))`
- line 392: `init(has(blue,cloth,0))`
- line 393: `init(farms(red,0))`
- line 394: `init(farms(blue,0))`
- line 395: `init(houses(red,0))`
- line 396: `init(houses(blue,0))`
- line 397: `init(flock(red,0))`
- line 398: `init(flock(blue,0))`
- line 399: `init(fame(red,0))`
- line 400: `init(fame(blue,0))`

### lgref_v21_ra G02 (22 statements)

- line 71: `num(0)`
- line 72: `num(N) :- succ(M,N)`
- line 73: `succ(0,1)`
- line 74: `succ(1,2)`
- line 75: `succ(2,3)`
- line 76: `succ(3,4)`
- line 77: `succ(4,5)`
- line 78: `succ(5,6)`
- line 79: `succ(6,7)`
- line 80: `succ(7,8)`
- line 81: `succ(8,9)`
- line 82: `succ(9,10)`
- line 83: `succ(10,11)`
- line 84: `less(A,B) :- succ(A,B)`
- line 85: `less(A,C) :- succ(A,B) & less(B,C)`
- line 86: `plus(A,0,A) :- num(A)`
- line 87: `plus(A,B,C) :- succ(B0,B) & succ(A,A1) & plus(A1,B0,C)`
- line 88: `atleast(N,K) :- num(N) & num(K) & ~less(N,K)`
- line 90: `stored(N,N) :- num(N) & ~less(4,N)`
- line 91: `stored(N,4) :- less(4,N)`
- line 362: `clothbonus(P,1) :- true(has(P,cloth,N)) & atleast(N,2)`
- line 363: `clothbonus(P,0) :- true(has(P,cloth,N)) & less(N,2)`

### lgref_v21_ra G03 (15 statements)

- line 220: `cost(farm,wood,2)`
- line 221: `cost(house,wood,1)`
- line 222: `cost(house,stone,2)`
- line 223: `cost(well,stone,2)`
- line 224: `cost(well,coin,1)`
- line 225: `cost(wall,wood,3)`
- line 226: `cost(mill,wood,2)`
- line 227: `cost(mill,stone,1)`
- line 228: `cost(boat,wood,2)`
- line 229: `cost(orchard,wood,1)`
- line 230: `cost(orchard,grain,1)`
- line 231: `cost(chapel,wood,2)`
- line 232: `cost(chapel,stone,2)`
- line 233: `cost(chapel,coin,1)`
- line 234: `short(P,B) :- cost(B,R,K) & true(has(P,R,N)) & less(N,K)`

### lgref_v21_ra G04 (13 statements)

- line 102: `now(S) :- true(round(N)) & season(N,S)`
- line 103: `next(round(N2)) :- true(phase(feeding)) & true(round(N)) & succ(N,N2)`
- line 104: `next(round(N)) :- true(round(N)) & ~true(phase(feeding))`
- line 118: `cut(2) :- true(round(N)) & ~now(winter)`
- line 132: `dig(2) :- now(summer)`
- line 133: `dig(1) :- true(round(N)) & ~now(summer)`
- line 140: `autumnbonus(1) :- now(autumn)`
- line 141: `autumnbonus(0) :- true(round(N)) & ~now(autumn)`
- line 142: `drought(1) :- true(round(3))`
- line 143: `drought(0) :- true(round(N)) & distinct(N,3)`
- line 320: `robbed(P) :- true(phase(feeding)) & true(round(4)) & ~true(built(P,wall)) & true(has(P,coin,N)) & distinct(N,0)`
- line 359: `terminal :- true(round(9))`
- line 360: `terminal :- famous(P)`

### lgref_v21_ra G05 (13 statements)

- line 109: `legal(P,noop) :- true(control(Q)) & opponent(P,Q)`
- line 113: `legal(P,rest) :- true(control(P))`
- line 134: `legal(P,quarry) :- true(control(P))`
- line 172: `legal(P,weave) :- true(control(P)) & true(has(P,wool,N)) & atleast(N,2)`
- line 214: `legal(P,trade(R,S)) :- true(control(P)) & goods(R) & goods(S) & distinct(R,S) & true(has(P,R,N)) & atleast(N,2)`
- line 237: `legal(P,build(well)) :- true(control(P)) & ~short(P,well) & ~true(built(P,well))`
- line 238: `legal(P,build(wall)) :- true(control(P)) & ~short(P,wall) & ~true(built(P,wall))`
- line 239: `legal(P,build(mill)) :- true(control(P)) & ~short(P,mill) & ~true(built(P,mill))`
- line 241: `legal(P,build(orchard)) :- true(control(P)) & ~short(P,orchard) & ~true(built(P,orchard))`
- line 276: `legal(P,gift(R)) :- true(control(P)) & food(R) & true(has(P,R,N)) & distinct(N,0) & ~true(gifted(P))`
- line 281: `next(gifted(P)) :- does(P,gift(R))`
- line 282: `next(gifted(P)) :- true(gifted(P))`
- line 290: `legal(P,repay) :- true(control(P)) & indebt(P) & true(has(P,coin,N)) & atleast(N,3)`

### lgref_v21_ra G06 (12 statements)

- line 138: `wellbonus(P,1) :- true(built(P,well))`
- line 139: `wellbonus(P,0) :- role(P) & ~true(built(P,well))`
- line 149: `legal(P,voyage) :- true(control(P)) & true(built(P,boat)) & now(summer) & ~true(sailed(P))`
- line 154: `next(sailed(P)) :- does(P,voyage)`
- line 155: `next(sailed(P)) :- true(sailed(P))`
- line 157: `legal(P,fish) :- true(control(P)) & true(built(P,boat)) & ~now(winter)`
- line 165: `millbonus(P,1) :- true(built(P,mill))`
- line 166: `millbonus(P,0) :- role(P) & ~true(built(P,mill))`
- line 256: `next(built(P,B)) :- true(built(P,B))`
- line 305: `ripe(P,1) :- true(built(P,orchard)) & ~now(winter)`
- line 306: `ripe(P,0) :- role(P) & ~true(built(P,orchard))`
- line 307: `ripe(P,0) :- role(P) & now(winter)`

### lgref_v21_ra G07 (11 statements)

- line 66: `role(red)`
- line 67: `role(blue)`
- line 167: `price(P,grain,K) :- true(price(B)) & millbonus(P,M) & plus(B,M,K)`
- line 168: `price(P,wood,1) :- role(P)`
- line 169: `price(P,wool,2) :- role(P)`
- line 170: `price(P,fruit,1) :- role(P)`
- line 171: `price(P,cloth,3) :- role(P)`
- line 183: `grainsold :- does(P,sell(grain))`
- line 184: `next(price(1)) :- grainsold`
- line 185: `next(price(2)) :- true(phase(feeding))`
- line 186: `next(price(B)) :- true(price(B)) & ~grainsold & ~true(phase(feeding))`

### lgref_v21_ra G08 (10 statements)

- line 332: `renown(farm,1)`
- line 333: `renown(house,2)`
- line 334: `renown(well,1)`
- line 335: `renown(wall,1)`
- line 336: `renown(mill,1)`
- line 337: `renown(boat,0)`
- line 338: `renown(orchard,1)`
- line 339: `renown(chapel,3)`
- line 345: `next(fame(P,M)) :- does(P,build(B)) & renown(B,K) & true(fame(P,N)) & plus(N,K,M)`
- line 347: `next(fame(P,M)) :- does(P,gift(R)) & true(fame(P,N)) & succ(N,M)`

### lgref_v21_ra G09 (9 statements)

- line 365: `standing(P,W) :- worth(P,W) & ~indebt(P)`
- line 366: `standing(P,S) :- indebt(P) & worth(P,W) & plus(S,2,W)`
- line 367: `standing(P,0) :- indebt(P) & worth(P,W) & less(W,2)`
- line 368: `ahead(P) :- opponent(P,Q) & standing(P,A) & standing(Q,B) & less(B,A)`
- line 369: `ahead(P) :- opponent(P,Q) & standing(P,A) & standing(Q,A) & true(has(P,coin,C)) & true(has(Q,coin,D)) & less(D,C)`
- line 370: `decided :- ahead(P)`
- line 371: `goal(P,100) :- ahead(P)`
- line 372: `goal(P,0) :- opponent(P,Q) & ahead(Q)`
- line 373: `goal(P,50) :- role(P) & ~decided`

### lgref_v21_ra G10 (8 statements)

- line 94: `season(1,spring)`
- line 95: `season(2,spring)`
- line 96: `season(3,summer)`
- line 97: `season(4,summer)`
- line 98: `season(5,autumn)`
- line 99: `season(6,autumn)`
- line 100: `season(7,winter)`
- line 101: `season(8,winter)`

### lgref_v21_ra G11 (8 statements)

- line 190: `legal(P,buy(sheep)) :- true(control(P)) & purse(P) & true(flock(P,S)) & less(S,3)`
- line 202: `next(flock(P,M)) :- does(P,buy(sheep)) & true(flock(P,S)) & succ(S,M)`
- line 203: `wolves(P) :- true(phase(feeding)) & now(winter) & true(flock(P,S)) & distinct(S,0) & ~true(built(P,wall)) & ~true(guarded(P))`
- line 204: `next(flock(P,M)) :- wolves(P) & true(flock(P,S)) & succ(M,S)`
- line 205: `lambs(P) :- true(phase(feeding)) & now(spring) & true(flock(P,2))`
- line 206: `next(flock(P,3)) :- lambs(P)`
- line 207: `next(flock(P,S)) :- true(flock(P,S)) & ~does(P,buy(sheep)) & ~wolves(P) & ~lambs(P)`
- line 209: `next(has(P,wool,M)) :- true(phase(feeding)) & true(flock(P,S)) & true(has(P,wool,N)) & gain(N,S,M)`

### lgref_v21_ra G12 (8 statements)

- line 346: `next(fame(P,M)) :- does(P,festival) & true(fame(P,N)) & plus(N,2,M)`
- line 351: `next(fame(P,M)) :- hurt(P,L) & true(fame(P,N)) & plus(M,L,N)`
- line 352: `next(fame(P,0)) :- hurt(P,L) & true(fame(P,N)) & less(N,L)`
- line 354: `next(fame(P,M)) :- clearcut(P) & true(fame(P,N)) & succ(M,N)`
- line 355: `next(fame(P,0)) :- clearcut(P) & true(fame(P,0))`
- line 356: `next(fame(P,N)) :- true(fame(P,N)) & ~famed(P)`
- line 358: `famous(P) :- true(fame(P,N)) & atleast(N,8)`
- line 364: `worth(P,W) :- true(fame(P,F)) & clothbonus(P,B) & plus(F,B,W)`

### lgref_v21_ra G13 (7 statements)

- line 117: `cut(1) :- now(winter)`
- line 119: `legal(P,chop) :- true(control(P)) & cut(K) & true(forest(F)) & atleast(F,K)`
- line 125: `felled :- does(P,chop)`
- line 126: `next(forest(M)) :- does(P,chop) & cut(K) & true(forest(F)) & plus(M,K,F)`
- line 129: `next(forest(M)) :- regrows & true(forest(F)) & gain(F,1,M)`
- line 130: `next(forest(F)) :- true(forest(F)) & ~felled & ~regrows`
- line 353: `clearcut(P) :- does(P,chop) & cut(K) & true(forest(K))`

### lgref_v21_ra G14 (7 statements)

- line 323: `toll(P,2) :- wage(P) & taxed(P)`
- line 324: `toll(P,2) :- wage(P) & robbed(P)`
- line 325: `toll(P,1) :- wage(P) & ~taxed(P) & ~robbed(P)`
- line 326: `toll(P,1) :- taxed(P) & ~wage(P)`
- line 327: `toll(P,1) :- robbed(P) & ~wage(P)`
- line 329: `next(has(P,coin,M)) :- toll(P,K) & true(has(P,coin,N)) & plus(M,K,N)`
- line 330: `next(has(P,coin,0)) :- toll(P,K) & true(has(P,coin,N)) & less(N,K)`

### lgref_v21_ra G15 (5 statements)

- line 144: `crop(P,Y) :- true(farms(P,F)) & wellbonus(P,W) & autumnbonus(A) & drought(D) & plus(F,W,S) & plus(S,A,T) & plus(Y,D,T)`
- line 145: `legal(P,harvest) :- true(control(P)) & true(farms(P,F)) & distinct(F,0) & ~now(winter)`
- line 235: `legal(P,build(farm)) :- true(control(P)) & ~short(P,farm) & true(farms(P,N)) & less(N,2)`
- line 245: `next(farms(P,M)) :- does(P,build(farm)) & true(farms(P,N)) & succ(N,M)`
- line 246: `next(farms(P,N)) :- true(farms(P,N)) & ~does(P,build(farm))`

### lgref_v21_ra G16 (5 statements)

- line 236: `legal(P,build(house)) :- true(control(P)) & ~short(P,house) & true(houses(P,N)) & less(N,3)`
- line 242: `legal(P,build(chapel)) :- true(control(P)) & ~short(P,chapel) & ~true(built(P,chapel)) & true(houses(P,H)) & atleast(H,2)`
- line 247: `next(houses(P,M)) :- does(P,build(house)) & true(houses(P,N)) & succ(N,M)`
- line 248: `next(houses(P,N)) :- true(houses(P,N)) & ~does(P,build(house))`
- line 296: `housed(P) :- true(houses(P,N)) & distinct(N,0)`

### lgref_v21_ra G17 (5 statements)

- line 287: `next(borrowed(P)) :- does(P,borrow)`
- line 288: `next(borrowed(P)) :- true(borrowed(P))`
- line 289: `indebt(P) :- true(borrowed(P)) & ~true(repaid(P))`
- line 293: `next(repaid(P)) :- does(P,repay)`
- line 294: `next(repaid(P)) :- true(repaid(P))`

### lgref_v21_ra G18 (5 statements)

- line 297: `food(grain)`
- line 298: `food(fruit)`
- line 299: `legal(P,feed(R)) :- true(phase(feeding)) & housed(P) & food(R) & true(has(P,R,N)) & distinct(N,0)`
- line 308: `eaten(P,1) :- does(P,feed(fruit))`
- line 309: `eaten(P,0) :- role(P) & ~does(P,feed(fruit))`

### lgref_v21_ra G19 (4 statements)

- line 300: `legal(P,starve) :- true(phase(feeding)) & housed(P) & true(has(P,grain,0)) & true(has(P,fruit,0))`
- line 348: `hurt(P,2) :- does(P,starve) & freezes(P)`
- line 349: `hurt(P,1) :- does(P,starve) & ~freezes(P)`
- line 350: `hurt(P,1) :- freezes(P) & ~does(P,starve)`

### lgref_v21_ra G20 (3 statements)

- line 68: `opponent(red,blue)`
- line 69: `opponent(blue,red)`
- line 266: `next(has(Q,grain,M)) :- does(P,raid) & opponent(P,Q) & true(has(Q,grain,N)) & succ(M,N)`

### lgref_v21_ra G21 (3 statements)

- line 120: `handbonus(P,1) :- true(hired(P))`
- line 121: `handbonus(P,0) :- role(P) & ~true(hired(P))`
- line 198: `next(hired(P)) :- true(hired(P)) & ~quits(P)`

### lgref_v21_ra G22 (3 statements)

- line 192: `legal(P,buy(dog)) :- true(control(P)) & purse(P) & ~true(guarded(P))`
- line 199: `next(guarded(P)) :- does(P,buy(dog))`
- line 200: `next(guarded(P)) :- true(guarded(P))`

### lgref_v21_ra G23 (3 statements)

- line 211: `goods(wood)`
- line 212: `goods(stone)`
- line 213: `goods(grain)`

### lgref_v21_ra G24 (3 statements)

- line 268: `legal(P,festival) :- true(control(P)) & ~true(celebrated(P)) & true(has(P,grain,G)) & atleast(G,2) & purse(P)`
- line 273: `next(celebrated(P)) :- does(P,festival)`
- line 274: `next(celebrated(P)) :- true(celebrated(P))`

### lgref_v21_ra G25 (2 statements)

- line 92: `gain(N,K,M) :- plus(N,K,S) & stored(S,M)`
- line 153: `next(has(P,stone,M)) :- does(P,voyage) & true(has(P,stone,N)) & gain(N,1,M)`

### lgref_v21_ra G26 (2 statements)

- line 258: `lawless :- now(summer)`
- line 259: `lawless :- now(autumn)`


## lgref_v22 by group

### lgref_v22 G00 (26 statements)

- line 375: `init(control(red))`
- line 376: `init(round(1))`
- line 377: `init(forest(4))`
- line 378: `init(price(2))`
- line 379: `init(has(red,wood,2))`
- line 380: `init(has(red,stone,1))`
- line 381: `init(has(red,grain,1))`
- line 382: `init(has(red,coin,1))`
- line 383: `init(has(red,wool,0))`
- line 384: `init(has(red,fruit,0))`
- line 385: `init(has(red,cloth,0))`
- line 386: `init(has(blue,wood,2))`
- line 387: `init(has(blue,stone,1))`
- line 388: `init(has(blue,grain,1))`
- line 389: `init(has(blue,coin,1))`
- line 390: `init(has(blue,wool,0))`
- line 391: `init(has(blue,fruit,0))`
- line 392: `init(has(blue,cloth,0))`
- line 393: `init(farms(red,0))`
- line 394: `init(farms(blue,0))`
- line 395: `init(houses(red,0))`
- line 396: `init(houses(blue,0))`
- line 397: `init(flock(red,0))`
- line 398: `init(flock(blue,0))`
- line 399: `init(fame(red,0))`
- line 400: `init(fame(blue,0))`

### lgref_v22 G01 (24 statements)

- line 237: `legal(P,build(well)) :- true(control(P)) & ~short(P,well) & ~true(built(P,well))`
- line 238: `legal(P,build(wall)) :- true(control(P)) & ~short(P,wall) & ~true(built(P,wall))`
- line 239: `legal(P,build(mill)) :- true(control(P)) & ~short(P,mill) & ~true(built(P,mill))`
- line 240: `legal(P,build(boat)) :- true(control(P)) & ~short(P,boat) & ~true(built(P,boat))` (also used by G11, G18, G19, G21, G23, G32, G42)
- line 241: `legal(P,build(orchard)) :- true(control(P)) & ~short(P,orchard) & ~true(built(P,orchard))`
- line 243: `alters(P,R) :- does(P,build(B)) & cost(B,R,K)` (also used by G00, G03, G08, G09, G10, G11, G16, G17, G18, G19, G21, G22, G23, G24, G26, G27, G29, G30, G32, G34, G36, G40, G42)
- line 244: `next(has(P,R,M)) :- does(P,build(B)) & cost(B,R,K) & true(has(P,R,N)) & plus(M,K,N)` (also used by G00, G02, G03, G06, G09, G11, G12, G16, G18, G19, G20, G21, G22, G23, G26, G29, G32, G38, G40, G41, G42)
- line 249: `once(well)`
- line 250: `once(wall)`
- line 251: `once(mill)`
- line 252: `once(boat)`
- line 253: `once(orchard)`
- line 254: `once(chapel)`
- line 255: `next(built(P,B)) :- does(P,build(B)) & once(B)` (also used by G00, G05, G06, G08, G11, G14, G15, G16, G17, G18, G19, G20, G21, G22, G23, G25, G28, G29, G31, G32, G33, G34, G38, G40, G42)
- line 332: `renown(farm,1)`
- line 333: `renown(house,2)`
- line 334: `renown(well,1)`
- line 335: `renown(wall,1)`
- line 336: `renown(mill,1)`
- line 337: `renown(boat,0)`
- line 338: `renown(orchard,1)`
- line 339: `renown(chapel,3)`
- line 340: `famed(P) :- does(P,build(B))` (also used by G00, G05, G07, G10, G11, G12, G18, G19, G21, G22, G23, G29, G32, G40, G42)
- line 345: `next(fame(P,M)) :- does(P,build(B)) & renown(B,K) & true(fame(P,N)) & plus(N,K,M)` (also used by G00, G02, G05, G07, G10, G11, G12, G18, G19, G21, G22, G23, G29, G32, G40, G42)

### lgref_v22 G02 (20 statements)

- line 71: `num(0)`
- line 72: `num(N) :- succ(M,N)`
- line 73: `succ(0,1)` (also used by G04, G05, G09, G11, G12, G20, G22, G24, G27, G38, G40)
- line 74: `succ(1,2)` (also used by G04, G05, G09, G11, G12, G20, G22, G24, G27, G38, G40)
- line 75: `succ(2,3)` (also used by G04, G05, G09, G11, G12, G20, G22, G24, G27, G38, G40)
- line 76: `succ(3,4)` (also used by G04, G05, G09, G11, G12, G20, G22, G24, G27, G38, G40)
- line 77: `succ(4,5)` (also used by G04, G05, G09, G11, G12, G20, G22, G24, G27, G38, G40)
- line 78: `succ(5,6)` (also used by G04, G05, G09, G11, G12, G20, G22, G24, G27, G38, G40)
- line 79: `succ(6,7)` (also used by G04, G05, G09, G11, G12, G20, G22, G24, G27, G38, G40)
- line 80: `succ(7,8)` (also used by G04, G05, G09, G11, G12, G20, G22, G24, G27, G38, G40)
- line 81: `succ(8,9)` (also used by G04, G05, G09, G11, G12, G20, G22, G24, G27, G38, G40)
- line 82: `succ(9,10)` (also used by G04, G05, G09, G11, G12, G20, G22, G24, G27, G38, G40)
- line 83: `succ(10,11)` (also used by G04, G05, G09, G11, G12, G20, G22, G24, G27, G38, G40)
- line 84: `less(A,B) :- succ(A,B)` (also used by G03, G06, G07, G12, G20, G22, G40)
- line 85: `less(A,C) :- succ(A,B) & less(B,C)` (also used by G03, G06, G07, G12, G20, G22, G40)
- line 86: `plus(A,0,A) :- num(A)` (also used by G01, G04, G06, G07, G08, G10, G12, G17, G19, G21, G23, G26, G27, G29)
- line 87: `plus(A,B,C) :- succ(B0,B) & succ(A,A1) & plus(A1,B0,C)` (also used by G01, G04, G06, G07, G08, G10, G12, G17, G19, G21, G23, G26, G27, G29)
- line 88: `atleast(N,K) :- num(N) & num(K) & ~less(N,K)` (also used by G05, G06, G08, G10, G12, G19, G21, G22, G23, G35)
- line 90: `stored(N,N) :- num(N) & ~less(4,N)` (also used by G26)
- line 91: `stored(N,4) :- less(4,N)` (also used by G26)

### lgref_v22 G03 (15 statements)

- line 220: `cost(farm,wood,2)` (also used by G01)
- line 221: `cost(house,wood,1)` (also used by G01)
- line 222: `cost(house,stone,2)` (also used by G01)
- line 223: `cost(well,stone,2)` (also used by G01)
- line 224: `cost(well,coin,1)` (also used by G01)
- line 225: `cost(wall,wood,3)` (also used by G01)
- line 226: `cost(mill,wood,2)` (also used by G01)
- line 227: `cost(mill,stone,1)` (also used by G01)
- line 228: `cost(boat,wood,2)` (also used by G01)
- line 229: `cost(orchard,wood,1)` (also used by G01)
- line 230: `cost(orchard,grain,1)` (also used by G01)
- line 231: `cost(chapel,wood,2)` (also used by G01)
- line 232: `cost(chapel,stone,2)` (also used by G01)
- line 233: `cost(chapel,coin,1)` (also used by G01)
- line 234: `short(P,B) :- cost(B,R,K) & true(has(P,R,N)) & less(N,K)` (also used by G01, G22, G40)

### lgref_v22 G04 (11 statements)

- line 167: `price(P,grain,K) :- true(price(B)) & millbonus(P,M) & plus(B,M,K)`
- line 168: `price(P,wood,1) :- role(P)`
- line 169: `price(P,wool,2) :- role(P)`
- line 170: `price(P,fruit,1) :- role(P)`
- line 171: `price(P,cloth,3) :- role(P)`
- line 177: `legal(P,sell(R)) :- true(control(P)) & price(P,R,K) & true(has(P,R,N)) & distinct(N,0)` (also used by G01, G11, G18, G19, G21, G23, G32, G42)
- line 178: `alters(P,R) :- does(P,sell(R))` (also used by G08, G09, G10, G16, G17, G18, G19, G23, G24, G26, G27, G29, G30, G32, G34, G36)
- line 179: `alters(P,coin) :- does(P,sell(R))` (also used by G08, G09, G10, G16, G17, G18, G19, G23, G24, G26, G27, G29, G30, G32, G34, G36)
- line 180: `next(has(P,R,M)) :- does(P,sell(R)) & true(has(P,R,N)) & succ(M,N)` (also used by G00, G02, G06, G09, G12, G16, G20, G26, G38, G41)
- line 181: `next(has(P,coin,M)) :- does(P,sell(R)) & price(P,R,K) & true(has(P,coin,N)) & gain(N,K,M)` (also used by G00, G06, G09, G14, G16, G20, G26, G38, G41)
- line 183: `grainsold :- does(P,sell(grain))` (also used by G14)

### lgref_v22 G05 (10 statements)

- line 102: `now(S) :- true(round(N)) & season(N,S)` (also used by G06, G08, G09, G15, G16, G17, G18, G20, G25, G26, G29, G33, G34)
- line 103: `next(round(N2)) :- true(phase(feeding)) & true(round(N)) & succ(N,N2)`
- line 104: `next(round(N)) :- true(round(N)) & ~true(phase(feeding))`
- line 140: `autumnbonus(1) :- now(autumn)` (also used by G00, G29, G40)
- line 141: `autumnbonus(0) :- true(round(N)) & ~now(autumn)` (also used by G29)
- line 142: `drought(1) :- true(round(3))` (also used by G29)
- line 143: `drought(0) :- true(round(N)) & distinct(N,3)` (also used by G29)
- line 358: `famous(P) :- true(fame(P,N)) & atleast(N,8)`
- line 359: `terminal :- true(round(9))`
- line 360: `terminal :- famous(P)` (also used by G00, G07, G10, G12)

### lgref_v22 G06 (10 statements)

- line 318: `taxed(P) :- true(phase(feeding)) & now(autumn) & true(has(P,coin,N)) & atleast(N,3) & ~true(built(P,chapel))`
- line 320: `robbed(P) :- true(phase(feeding)) & true(round(4)) & ~true(built(P,wall)) & true(has(P,coin,N)) & distinct(N,0)` (also used by G00, G17, G25, G28, G31, G33, G42)
- line 321: `wage(P) :- true(phase(feeding)) & true(hired(P)) & true(has(P,coin,N)) & distinct(N,0)`
- line 323: `toll(P,2) :- wage(P) & taxed(P)` (also used by G17)
- line 324: `toll(P,2) :- wage(P) & robbed(P)` (also used by G17)
- line 325: `toll(P,1) :- wage(P) & ~taxed(P) & ~robbed(P)` (also used by G17)
- line 326: `toll(P,1) :- taxed(P) & ~wage(P)` (also used by G17)
- line 327: `toll(P,1) :- robbed(P) & ~wage(P)` (also used by G17)
- line 329: `next(has(P,coin,M)) :- toll(P,K) & true(has(P,coin,N)) & plus(M,K,N)` (also used by G00)
- line 330: `next(has(P,coin,0)) :- toll(P,K) & true(has(P,coin,N)) & less(N,K)` (also used by G00)

### lgref_v22 G07 (10 statements)

- line 364: `worth(P,W) :- true(fame(P,F)) & clothbonus(P,B) & plus(F,B,W)`
- line 365: `standing(P,W) :- worth(P,W) & ~indebt(P)`
- line 366: `standing(P,S) :- indebt(P) & worth(P,W) & plus(S,2,W)`
- line 367: `standing(P,0) :- indebt(P) & worth(P,W) & less(W,2)`
- line 368: `ahead(P) :- opponent(P,Q) & standing(P,A) & standing(Q,B) & less(B,A)`
- line 369: `ahead(P) :- opponent(P,Q) & standing(P,A) & standing(Q,A) & true(has(P,coin,C)) & true(has(Q,coin,D)) & less(D,C)`
- line 370: `decided :- ahead(P)`
- line 371: `goal(P,100) :- ahead(P)`
- line 372: `goal(P,0) :- opponent(P,Q) & ahead(Q)` (also used by G09, G41)
- line 373: `goal(P,50) :- role(P) & ~decided` (also used by G00, G04, G14)

### lgref_v22 G08 (9 statements)

- line 117: `cut(1) :- now(winter)` (also used by G00, G05, G06, G18)
- line 118: `cut(2) :- true(round(N)) & ~now(winter)`
- line 119: `legal(P,chop) :- true(control(P)) & cut(K) & true(forest(F)) & atleast(F,K)`
- line 122: `woodyield(P,Y) :- cut(K) & handbonus(P,H) & plus(K,H,Y)` (also used by G02, G12, G28)
- line 123: `alters(P,wood) :- does(P,chop)` (also used by G27)
- line 124: `next(has(P,wood,M)) :- does(P,chop) & woodyield(P,Y) & true(has(P,wood,N)) & gain(N,Y,M)` (also used by G00)
- line 125: `felled :- does(P,chop)` (also used by G33)
- line 126: `next(forest(M)) :- does(P,chop) & cut(K) & true(forest(F)) & plus(M,K,F)`
- line 353: `clearcut(P) :- does(P,chop) & cut(K) & true(forest(K))` (also used by G12)

### lgref_v22 G09 (9 statements)

- line 258: `lawless :- now(summer)` (also used by G00, G05, G06, G08, G18)
- line 259: `lawless :- now(autumn)` (also used by G00, G05, G06, G08, G18)
- line 260: `legal(P,raid) :- true(control(P)) & lawless & opponent(P,Q) & ~true(built(Q,wall)) & true(has(Q,grain,G)) & distinct(G,0) & true(has(P,coin,C)) & distinct(C,0)` (also used by G01, G11, G18, G19, G21, G23, G32, G42)
- line 261: `alters(P,coin) :- does(P,raid)` (also used by G27)
- line 262: `alters(P,grain) :- does(P,raid)` (also used by G27)
- line 263: `alters(Q,grain) :- does(P,raid) & opponent(P,Q)` (also used by G27)
- line 264: `next(has(P,coin,M)) :- does(P,raid) & true(has(P,coin,N)) & succ(M,N)` (also used by G00)
- line 265: `next(has(P,grain,M)) :- does(P,raid) & true(has(P,grain,N)) & gain(N,1,M)` (also used by G00)
- line 266: `next(has(Q,grain,M)) :- does(P,raid) & opponent(P,Q) & true(has(Q,grain,N)) & succ(M,N)` (also used by G00)

### lgref_v22 G10 (9 statements)

- line 268: `legal(P,festival) :- true(control(P)) & ~true(celebrated(P)) & true(has(P,grain,G)) & atleast(G,2) & purse(P)` (also used by G01, G11, G18, G19, G21, G23, G32, G42)
- line 269: `alters(P,grain) :- does(P,festival)` (also used by G27)
- line 270: `alters(P,coin) :- does(P,festival)` (also used by G27)
- line 271: `next(has(P,grain,M)) :- does(P,festival) & true(has(P,grain,N)) & plus(M,2,N)` (also used by G00)
- line 272: `next(has(P,coin,M)) :- does(P,festival) & true(has(P,coin,N)) & plus(M,2,N)` (also used by G00)
- line 273: `next(celebrated(P)) :- does(P,festival)`
- line 274: `next(celebrated(P)) :- true(celebrated(P))`
- line 341: `famed(P) :- does(P,festival)` (also used by G12)
- line 346: `next(fame(P,M)) :- does(P,festival) & true(fame(P,N)) & plus(N,2,M)`

### lgref_v22 G11 (9 statements)

- line 276: `legal(P,gift(R)) :- true(control(P)) & food(R) & true(has(P,R,N)) & distinct(N,0) & ~true(gifted(P))`
- line 277: `alters(P,R) :- does(P,gift(R))` (also used by G01, G08, G09, G10, G16, G17, G18, G19, G21, G23, G24, G26, G27, G29, G30, G32, G34, G36, G42)
- line 278: `alters(Q,R) :- does(P,gift(R)) & opponent(P,Q)` (also used by G01, G08, G09, G10, G16, G17, G18, G19, G21, G23, G24, G26, G27, G29, G30, G32, G34, G36, G41, G42)
- line 279: `next(has(P,R,M)) :- does(P,gift(R)) & true(has(P,R,N)) & succ(M,N)` (also used by G00, G01, G02, G06, G09, G12, G16, G18, G19, G20, G21, G23, G26, G32, G38, G41, G42)
- line 280: `next(has(Q,R,M)) :- does(P,gift(R)) & opponent(P,Q) & true(has(Q,R,N)) & gain(N,1,M)` (also used by G00, G01, G06, G09, G16, G18, G19, G20, G21, G23, G26, G32, G38, G41, G42)
- line 281: `next(gifted(P)) :- does(P,gift(R))` (also used by G01, G18, G19, G21, G23, G32, G42)
- line 282: `next(gifted(P)) :- true(gifted(P))`
- line 343: `famed(P) :- does(P,gift(R))` (also used by G00, G01, G05, G07, G10, G12, G18, G19, G21, G23, G32, G42)
- line 347: `next(fame(P,M)) :- does(P,gift(R)) & true(fame(P,N)) & succ(N,M)` (also used by G00, G01, G02, G05, G07, G10, G12, G18, G19, G21, G23, G32, G42)

### lgref_v22 G12 (9 statements)

- line 342: `famed(P) :- clearcut(P)`
- line 344: `famed(P) :- hurt(P,L)` (also used by G25)
- line 351: `next(fame(P,M)) :- hurt(P,L) & true(fame(P,N)) & plus(M,L,N)`
- line 352: `next(fame(P,0)) :- hurt(P,L) & true(fame(P,N)) & less(N,L)`
- line 354: `next(fame(P,M)) :- clearcut(P) & true(fame(P,N)) & succ(M,N)`
- line 355: `next(fame(P,0)) :- clearcut(P) & true(fame(P,0))`
- line 356: `next(fame(P,N)) :- true(fame(P,N)) & ~famed(P)`
- line 362: `clothbonus(P,1) :- true(has(P,cloth,N)) & atleast(N,2)` (also used by G00, G05, G07, G10)
- line 363: `clothbonus(P,0) :- true(has(P,cloth,N)) & less(N,2)` (also used by G07)

### lgref_v22 G13 (8 statements)

- line 94: `season(1,spring)` (also used by G05)
- line 95: `season(2,spring)` (also used by G05)
- line 96: `season(3,summer)` (also used by G05)
- line 97: `season(4,summer)` (also used by G05)
- line 98: `season(5,autumn)` (also used by G05)
- line 99: `season(6,autumn)` (also used by G05)
- line 100: `season(7,winter)` (also used by G05)
- line 101: `season(8,winter)` (also used by G05)

### lgref_v22 G14 (7 statements)

- line 66: `role(red)` (also used by G15, G16, G34)
- line 67: `role(blue)` (also used by G15, G16, G34)
- line 165: `millbonus(P,1) :- true(built(P,mill))` (also used by G04)
- line 166: `millbonus(P,0) :- role(P) & ~true(built(P,mill))` (also used by G00, G04)
- line 184: `next(price(1)) :- grainsold`
- line 185: `next(price(2)) :- true(phase(feeding))` (also used by G00, G06, G17, G25, G28, G31, G33, G42)
- line 186: `next(price(B)) :- true(price(B)) & ~grainsold & ~true(phase(feeding))`

### lgref_v22 G15 (7 statements)

- line 138: `wellbonus(P,1) :- true(built(P,well))` (also used by G29)
- line 139: `wellbonus(P,0) :- role(P) & ~true(built(P,well))` (also used by G00, G04, G14, G29)
- line 155: `next(sailed(P)) :- true(sailed(P))`
- line 256: `next(built(P,B)) :- true(built(P,B))`
- line 305: `ripe(P,1) :- true(built(P,orchard)) & ~now(winter)` (also used by G17)
- line 306: `ripe(P,0) :- role(P) & ~true(built(P,orchard))` (also used by G17)
- line 307: `ripe(P,0) :- role(P) & now(winter)` (also used by G00, G04, G14, G17)

### lgref_v22 G16 (6 statements)

- line 149: `legal(P,voyage) :- true(control(P)) & true(built(P,boat)) & now(summer) & ~true(sailed(P))`
- line 150: `alters(P,coin) :- does(P,voyage)` (also used by G27)
- line 151: `alters(P,stone) :- does(P,voyage)` (also used by G27)
- line 152: `next(has(P,coin,M)) :- does(P,voyage) & true(has(P,coin,N)) & gain(N,3,M)` (also used by G00)
- line 153: `next(has(P,stone,M)) :- does(P,voyage) & true(has(P,stone,N)) & gain(N,1,M)` (also used by G00)
- line 154: `next(sailed(P)) :- does(P,voyage)`

### lgref_v22 G17 (6 statements)

- line 208: `alters(P,wool) :- true(phase(feeding)) & role(P)` (also used by G27)
- line 310: `alters(P,fruit) :- true(phase(feeding)) & role(P)` (also used by G27)
- line 311: `next(has(P,fruit,M)) :- true(phase(feeding)) & true(has(P,fruit,N)) & eaten(P,E) & plus(L,E,N) & ripe(P,K) & gain(L,K,M)`
- line 313: `heats(P) :- true(phase(feeding)) & now(winter) & housed(P) & true(has(P,wood,N)) & distinct(N,0)` (also used by G27)
- line 315: `alters(P,wood) :- heats(P)` (also used by G27)
- line 328: `alters(P,coin) :- toll(P,K)` (also used by G27)

### lgref_v22 G18 (5 statements)

- line 132: `dig(2) :- now(summer)`
- line 133: `dig(1) :- true(round(N)) & ~now(summer)`
- line 134: `legal(P,quarry) :- true(control(P))`
- line 135: `alters(P,stone) :- does(P,quarry)` (also used by G27)
- line 136: `next(has(P,stone,M)) :- does(P,quarry) & dig(K) & true(has(P,stone,N)) & gain(N,K,M)` (also used by G00)

### lgref_v22 G19 (5 statements)

- line 172: `legal(P,weave) :- true(control(P)) & true(has(P,wool,N)) & atleast(N,2)`
- line 173: `alters(P,wool) :- does(P,weave)` (also used by G27)
- line 174: `alters(P,cloth) :- does(P,weave)` (also used by G27)
- line 175: `next(has(P,wool,M)) :- does(P,weave) & true(has(P,wool,N)) & plus(M,2,N)` (also used by G00)
- line 176: `next(has(P,cloth,M)) :- does(P,weave) & true(has(P,cloth,N)) & gain(N,1,M)` (also used by G00)

### lgref_v22 G20 (5 statements)

- line 190: `legal(P,buy(sheep)) :- true(control(P)) & purse(P) & true(flock(P,S)) & less(S,3)`
- line 202: `next(flock(P,M)) :- does(P,buy(sheep)) & true(flock(P,S)) & succ(S,M)`
- line 203: `wolves(P) :- true(phase(feeding)) & now(winter) & true(flock(P,S)) & distinct(S,0) & ~true(built(P,wall)) & ~true(guarded(P))` (also used by G00, G06, G17, G25, G28, G31, G33, G38, G42)
- line 205: `lambs(P) :- true(phase(feeding)) & now(spring) & true(flock(P,2))` (also used by G00, G06, G17, G25, G28, G31, G33, G38, G42)
- line 207: `next(flock(P,S)) :- true(flock(P,S)) & ~does(P,buy(sheep)) & ~wolves(P) & ~lambs(P)`

### lgref_v22 G21 (5 statements)

- line 214: `legal(P,trade(R,S)) :- true(control(P)) & goods(R) & goods(S) & distinct(R,S) & true(has(P,R,N)) & atleast(N,2)`
- line 215: `alters(P,R) :- does(P,trade(R,S))` (also used by G01, G08, G09, G10, G11, G16, G17, G18, G19, G23, G24, G26, G27, G29, G30, G32, G34, G36, G42)
- line 216: `alters(P,S) :- does(P,trade(R,S))` (also used by G01, G08, G09, G10, G11, G16, G17, G18, G19, G23, G24, G26, G27, G29, G30, G32, G34, G36, G42)
- line 217: `next(has(P,R,M)) :- does(P,trade(R,S)) & true(has(P,R,N)) & plus(M,2,N)` (also used by G00, G01, G02, G06, G09, G11, G12, G16, G18, G19, G20, G23, G26, G32, G38, G41, G42)
- line 218: `next(has(P,S,M)) :- does(P,trade(R,S)) & true(has(P,S,N)) & gain(N,1,M)` (also used by G00, G01, G06, G09, G11, G16, G18, G19, G20, G23, G26, G32, G38, G41, G42)

### lgref_v22 G22 (5 statements)

- line 236: `legal(P,build(house)) :- true(control(P)) & ~short(P,house) & true(houses(P,N)) & less(N,3)`
- line 242: `legal(P,build(chapel)) :- true(control(P)) & ~short(P,chapel) & ~true(built(P,chapel)) & true(houses(P,H)) & atleast(H,2)`
- line 247: `next(houses(P,M)) :- does(P,build(house)) & true(houses(P,N)) & succ(N,M)`
- line 248: `next(houses(P,N)) :- true(houses(P,N)) & ~does(P,build(house))`
- line 296: `housed(P) :- true(houses(P,N)) & distinct(N,0)` (also used by G17, G24, G25, G42)

### lgref_v22 G23 (5 statements)

- line 289: `indebt(P) :- true(borrowed(P)) & ~true(repaid(P))` (also used by G07)
- line 290: `legal(P,repay) :- true(control(P)) & indebt(P) & true(has(P,coin,N)) & atleast(N,3)`
- line 291: `alters(P,coin) :- does(P,repay)` (also used by G27)
- line 292: `next(has(P,coin,M)) :- does(P,repay) & true(has(P,coin,N)) & plus(M,3,N)` (also used by G00)
- line 293: `next(repaid(P)) :- does(P,repay)` (also used by G01, G11, G18, G19, G21, G32, G42)

### lgref_v22 G24 (5 statements)

- line 299: `legal(P,feed(R)) :- true(phase(feeding)) & housed(P) & food(R) & true(has(P,R,N)) & distinct(N,0)`
- line 302: `alters(P,grain) :- does(P,feed(grain))` (also used by G27)
- line 303: `next(has(P,grain,M)) :- does(P,feed(grain)) & true(has(P,grain,N)) & succ(M,N)` (also used by G00)
- line 308: `eaten(P,1) :- does(P,feed(fruit))` (also used by G17)
- line 309: `eaten(P,0) :- role(P) & ~does(P,feed(fruit))` (also used by G00, G04, G14, G17)

### lgref_v22 G25 (5 statements)

- line 300: `legal(P,starve) :- true(phase(feeding)) & housed(P) & true(has(P,grain,0)) & true(has(P,fruit,0))`
- line 314: `freezes(P) :- true(phase(feeding)) & now(winter) & housed(P) & true(has(P,wood,0))`
- line 348: `hurt(P,2) :- does(P,starve) & freezes(P)` (also used by G12)
- line 349: `hurt(P,1) :- does(P,starve) & ~freezes(P)` (also used by G12)
- line 350: `hurt(P,1) :- freezes(P) & ~does(P,starve)` (also used by G12)

### lgref_v22 G26 (4 statements)

- line 92: `gain(N,K,M) :- plus(N,K,S) & stored(S,M)` (also used by G04, G08, G09, G11, G16, G17, G18, G19, G21, G29, G30, G32, G33, G34, G36, G38)
- line 161: `legal(P,hunt) :- true(control(P)) & true(guarded(P)) & now(winter)` (also used by G01, G11, G18, G19, G21, G23, G32, G42)
- line 162: `alters(P,grain) :- does(P,hunt)` (also used by G27)
- line 163: `next(has(P,grain,M)) :- does(P,hunt) & true(has(P,grain,N)) & gain(N,1,M)` (also used by G00)

### lgref_v22 G27 (4 statements)

- line 111: `next(has(P,R,N)) :- true(has(P,R,N)) & ~alters(P,R)` (also used by G00)
- line 193: `alters(P,coin) :- does(P,buy(G))` (also used by G00, G08, G09, G10, G16, G17, G18, G19, G20, G23, G24, G26, G29, G30, G32, G34, G36, G37, G38)
- line 194: `next(has(P,coin,M)) :- does(P,buy(G)) & true(has(P,coin,N)) & plus(M,2,N)` (also used by G00, G02, G06, G09, G12, G16, G20, G26, G37, G38, G41)
- line 316: `next(has(P,wood,M)) :- heats(P) & true(has(P,wood,N)) & succ(M,N)` (also used by G00)

### lgref_v22 G28 (4 statements)

- line 120: `handbonus(P,1) :- true(hired(P))` (also used by G00, G06, G08, G17, G25, G31, G33, G42)
- line 121: `handbonus(P,0) :- role(P) & ~true(hired(P))` (also used by G00, G04, G08, G14)
- line 198: `next(hired(P)) :- true(hired(P)) & ~quits(P)` (also used by G00, G06, G17, G25, G31, G33, G42)
- line 322: `quits(P) :- true(phase(feeding)) & true(hired(P)) & true(has(P,coin,0))`

### lgref_v22 G29 (4 statements)

- line 144: `crop(P,Y) :- true(farms(P,F)) & wellbonus(P,W) & autumnbonus(A) & drought(D) & plus(F,W,S) & plus(S,A,T) & plus(Y,D,T)`
- line 145: `legal(P,harvest) :- true(control(P)) & true(farms(P,F)) & distinct(F,0) & ~now(winter)` (also used by G01, G11, G18, G19, G21, G23, G32, G42)
- line 146: `alters(P,grain) :- does(P,harvest)` (also used by G27)
- line 147: `next(has(P,grain,M)) :- does(P,harvest) & crop(P,Y) & true(has(P,grain,N)) & gain(N,Y,M)` (also used by G00)

### lgref_v22 G30 (4 statements)

- line 284: `legal(P,borrow) :- true(control(P)) & ~true(borrowed(P))` (also used by G01, G11, G18, G19, G21, G23, G32, G42)
- line 285: `alters(P,coin) :- does(P,borrow)` (also used by G27)
- line 286: `next(has(P,coin,M)) :- does(P,borrow) & true(has(P,coin,N)) & gain(N,3,M)` (also used by G00)
- line 287: `next(borrowed(P)) :- does(P,borrow)`

### lgref_v22 G31 (3 statements)

- line 106: `next(control(blue)) :- true(control(red))`
- line 107: `next(phase(feeding)) :- true(control(blue))`
- line 108: `next(control(red)) :- true(phase(feeding))`

### lgref_v22 G32 (3 statements)

- line 113: `legal(P,rest) :- true(control(P))`
- line 114: `alters(P,coin) :- does(P,rest)` (also used by G27)
- line 115: `next(has(P,coin,M)) :- does(P,rest) & true(has(P,coin,N)) & gain(N,1,M)` (also used by G00)

### lgref_v22 G33 (3 statements)

- line 128: `regrows :- true(phase(feeding)) & ~now(winter)`
- line 129: `next(forest(M)) :- regrows & true(forest(F)) & gain(F,1,M)`
- line 130: `next(forest(F)) :- true(forest(F)) & ~felled & ~regrows`

### lgref_v22 G34 (3 statements)

- line 157: `legal(P,fish) :- true(control(P)) & true(built(P,boat)) & ~now(winter)`
- line 158: `alters(P,grain) :- does(P,fish)` (also used by G27)
- line 159: `next(has(P,grain,M)) :- does(P,fish) & true(has(P,grain,N)) & gain(N,1,M)` (also used by G00)

### lgref_v22 G35 (3 statements)

- line 188: `purse(P) :- true(has(P,coin,N)) & atleast(N,2)` (also used by G10, G20, G36, G37)
- line 191: `legal(P,buy(woodcutter)) :- true(control(P)) & purse(P) & ~true(hired(P))` (also used by G01, G11, G18, G19, G21, G23, G32, G42)
- line 197: `next(hired(P)) :- does(P,buy(woodcutter))` (also used by G28)

### lgref_v22 G36 (3 statements)

- line 189: `legal(P,buy(stone)) :- true(control(P)) & purse(P)` (also used by G01, G11, G18, G19, G21, G23, G32, G42)
- line 195: `alters(P,stone) :- does(P,buy(stone))` (also used by G27)
- line 196: `next(has(P,stone,M)) :- does(P,buy(stone)) & true(has(P,stone,N)) & gain(N,1,M)` (also used by G00)

### lgref_v22 G37 (3 statements)

- line 192: `legal(P,buy(dog)) :- true(control(P)) & purse(P) & ~true(guarded(P))` (also used by G01, G11, G18, G19, G21, G23, G32, G42)
- line 199: `next(guarded(P)) :- does(P,buy(dog))`
- line 200: `next(guarded(P)) :- true(guarded(P))`

### lgref_v22 G38 (3 statements)

- line 204: `next(flock(P,M)) :- wolves(P) & true(flock(P,S)) & succ(M,S)`
- line 206: `next(flock(P,3)) :- lambs(P)`
- line 209: `next(has(P,wool,M)) :- true(phase(feeding)) & true(flock(P,S)) & true(has(P,wool,N)) & gain(N,S,M)`

### lgref_v22 G39 (3 statements)

- line 211: `goods(wood)` (also used by G21)
- line 212: `goods(stone)` (also used by G21)
- line 213: `goods(grain)` (also used by G21)

### lgref_v22 G40 (3 statements)

- line 235: `legal(P,build(farm)) :- true(control(P)) & ~short(P,farm) & true(farms(P,N)) & less(N,2)`
- line 245: `next(farms(P,M)) :- does(P,build(farm)) & true(farms(P,N)) & succ(N,M)`
- line 246: `next(farms(P,N)) :- true(farms(P,N)) & ~does(P,build(farm))`

### lgref_v22 G41 (2 statements)

- line 68: `opponent(red,blue)` (also used by G07, G09, G11, G42)
- line 69: `opponent(blue,red)` (also used by G07, G09, G11, G42)

### lgref_v22 G42 (2 statements)

- line 109: `legal(P,noop) :- true(control(Q)) & opponent(P,Q)`
- line 301: `legal(P,noop) :- true(phase(feeding)) & role(P) & ~housed(P)`

### lgref_v22 G43 (2 statements)

- line 288: `next(borrowed(P)) :- true(borrowed(P))`
- line 294: `next(repaid(P)) :- true(repaid(P))`

### lgref_v22 G44 (2 statements)

- line 297: `food(grain)` (also used by G01, G11, G18, G19, G21, G23, G24, G32, G42)
- line 298: `food(fruit)` (also used by G01, G11, G18, G19, G21, G23, G24, G32, G42)

