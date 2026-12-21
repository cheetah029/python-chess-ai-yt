# Fixed tables: rule or language

Paper A, #400. This is the user's decision 3, option (c), a **post-freeze amendment** to the setup/language reference. The frozen reference (`kinds.yaml`) is kept, and its numbers are reported beside the amended ones.

- **Coded cut** (`lgref.bench.setup.fixed_table_candidates`): the predicate is a fixed table, meaning it is state-free at every depth. It is listed only if a legal, goal, terminal or next statement reads it, directly or through helpers.
- **Judged per entry**: whether the board geometry also uses it. No syntactic test separates a game's content from its vocabulary. Read as "no other table calls it", the test would make `opponent`, `forward` and `index` rules.
- **The principle applied**: a table is *language* when it encodes the board's coordinates, adjacency, directions or arithmetic, or generic vocabulary (players, cards, opponents) that would be the same in any game on that board. It is a *rule* when its content is specific to one rule of this game: which row wins, how a piece moves, the sowing order, the showdown ranking.
- Every verdict was written by Claude and is provisional. **The user may veto any entry**: edit `lgref/bench/references/fixed_tables.yaml` and re-run `python -m lgref.bench.setup --fixed-tables`. It refuses to drop the sections written by hand (the held-out games, which it may not read): edit those here directly.

## tictactoe

No fixed table shapes play.

## nim

| table | reaches | verdict | why |
|---|---|---|---|
| `atleast2` | legal | **language** | counting arithmetic: "at least two" over the pile sizes |
| `positive` | legal | **language** | counting arithmetic: "at least one" |
| `succ` | legal, next | **language** | successor table: arithmetic |

## corridor

| table | reaches | verdict | why |
|---|---|---|---|
| `inside` | legal | **rule** | the corridor limit IS the boundary rule (squares 0-7); not geometry any other rule needs |
| `plus2` | legal, next | **language** | arithmetic: two steps along the corridor |
| `succ` | legal, next | **language** | successor table: the corridor's geometry |

## breakthrough5

| table | reaches | verdict | why |
|---|---|---|---|
| `beside` | goal, legal, terminal | **language** | board geometry: adjacent columns |
| `forward` | goal, legal, terminal | **language** | board geometry: the row ahead for each side (moved to language in #363 under the user's convention) |
| `goalrow` | goal, terminal | **rule** | which row wins: the far-row win rule itself |
| `index` | goal, legal, terminal | **language** | board coordinates |
| `opponent` | goal, legal, terminal | **language** | vocabulary: who the other player is |

## othello4

| table | reaches | verdict | why |
|---|---|---|---|
| `after` | goal | **language** | counting order over the squares (scoring arithmetic) |
| `delta` | legal, next, terminal | **language** | board geometry: the eight directions |
| `fewer` | goal | **language** | counting comparison |
| `index` | goal, legal, next, terminal | **language** | board coordinates |
| `opponent` | goal, legal, next, terminal | **language** | vocabulary: who the other player is |
| `shift` | legal, next, terminal | **language** | board geometry: one step along a direction |
| `step` | legal, next, terminal | **language** | board geometry: the square one step away |
| `succ` | goal, legal, next, terminal | **language** | successor table: geometry and counting |

## dropthree

| table | reaches | verdict | why |
|---|---|---|---|
| `below` | legal, next | **language** | board geometry: the cell below |
| `right` | goal, terminal | **language** | board geometry: the column to the right |

## montyhall

| table | reaches | verdict | why |
|---|---|---|---|
| `door` | legal | **language** | vocabulary: the three doors |

## homestead

| table | reaches | verdict | why |
|---|---|---|---|
| `atleast` | goal, legal, next, terminal | **language** | counting comparison |
| `cost` | legal, next | **rule** | what each building costs: part of that building's rule |
| `food` | legal | **rule** | what may feed a house (and be given): the feeding rule's content |
| `gain` | next | **rule** | a gain capped at 4: the storage limit, not plain arithmetic |
| `goods` | legal | **rule** | which goods may be traded: the trading rule's content |
| `less` | goal, legal, next, terminal | **language** | counting comparison |
| `num` | goal, legal, next, terminal | **language** | the numbers |
| `once` | next | **rule** | which buildings are built once: part of those buildings' rules |
| `opponent` | goal, legal, next | **language** | vocabulary: who the other player is |
| `plus` | goal, legal, next | **language** | addition |
| `renown` | next | **rule** | the fame each building gives: rule content |
| `season` | legal, next | **rule** | which season each round is in: the calendar rule itself |
| `stored` | next | **rule** | at most 4 of a good: the storage limit |
| `succ` | goal, legal, next, terminal | **language** | successor table: counting |

The three development games below (#559, 2026-12-14) were added by hand, from the cut's definition above, without running `lgref.bench.setup`.

## breakthrough

| table | reaches | verdict | why |
|---|---|---|---|
| `beside` | goal, legal, terminal | **language** | board geometry: adjacent columns |
| `forward` | goal, legal, terminal | **language** | board geometry: the row ahead for each side (as for breakthrough5) |
| `goalrow` | goal, terminal | **rule** | which row wins: the far-row win rule itself |
| `opponent` | goal, legal, terminal | **language** | vocabulary: who the other player is |

## kriegtictactoe

| table | reaches | verdict | why |
|---|---|---|---|
| `symbol` | legal, next | **language** | vocabulary: each player's mark |

## kriegmnk_5_5_4

| table | reaches | verdict | why |
|---|---|---|---|
| `symbol` | legal, next | **language** | vocabulary: each player's mark |

## skirmish

| table | reaches | verdict | why |
|---|---|---|---|
| `close` | legal | **language** | board geometry: adjacent coordinates |
| `coord` | legal | **language** | board coordinates |
| `kingstep` | legal | **rule** | how the guard moves (one square in any direction): the guard's movement rule, not shared geometry |
| `opponent` | goal | **language** | vocabulary: who the other player is |
| `succ` | legal | **language** | successor table: geometry |

## muddychildren

| table | reaches | verdict | why |
|---|---|---|---|
| `child` | goal, legal | **language** | vocabulary: the children |
| `oneMuddy` | legal | **rule** | the dealing constraint (at least one child is muddy): rule content |
| `yesno` | legal | **language** | vocabulary: the two answers |

## kuhnpoker

| table | reaches | verdict | why |
|---|---|---|---|
| `card` | legal | **language** | vocabulary: the cards |
| `higher` | goal | **rule** | which card beats which: the showdown rule |
| `opponent` | goal, legal, next | **language** | vocabulary: who the other player is |
| `player` | legal | **language** | vocabulary: the players |

## leducholdem

| table | reaches | verdict | why |
|---|---|---|---|
| `amount` | next | **rule** | the bet amounts per round: betting rule content |
| `card` | legal | **language** | vocabulary: the cards |
| `higher` | goal | **rule** | which rank beats which: the showdown rule |
| `opponent` | goal, legal, next | **language** | vocabulary: who the other player is |
| `payoff` | goal | **rule** | the payoff table: the scoring rule |
| `player` | goal, legal | **language** | vocabulary: the players |
| `rank` | goal | **language** | vocabulary: the rank of each card |
| `succ` | next | **language** | successor table: arithmetic |

## russiancards

| table | reaches | verdict | why |
|---|---|---|---|
| `addmod` | legal | **language** | modular arithmetic |
| `card` | goal, legal | **language** | vocabulary: the cards |
| `lt` | legal | **language** | order over cards: arithmetic |
| `player` | goal, legal | **language** | vocabulary: the players |

## cherylsbirthday

| table | reaches | verdict | why |
|---|---|---|---|
| `date` | legal | **rule** | the ten candidate dates: the puzzle's content |
| `listener` | goal, legal | **language** | vocabulary: who is told what |

## kalah_mini

| table | reaches | verdict | why |
|---|---|---|---|
| `ahead` | next | **rule** | sowing distance along the ring: built from `ring`, so part of the sowing rule |
| `atmost` | next | **language** | counting comparison |
| `more` | goal, legal, next, terminal | **language** | counting comparison |
| `num` | goal, next | **language** | the numbers |
| `opponent` | goal, legal, next | **language** | vocabulary: who the other player is |
| `opposite` | next | **rule** | which pit faces which: used only by capture, so part of the capture rule |
| `ring` | next | **rule** | the sowing order, including which store each side skips: the sowing rule |
| `side` | goal, legal, next, terminal | **language** | board layout: which pits belong to which side |
| `storeof` | next | **language** | board layout: each side's store |
| `succ` | goal, legal, next, terminal | **language** | successor table: counting |
| `sum` | goal, next | **language** | counting arithmetic |
| `trio` | goal | **language** | board layout: each side's three pits |

## dotsboxes_2x2

| table | reaches | verdict | why |
|---|---|---|---|
| `bounds` | next | **language** | board geometry: the four lines around a box |
| `box` | next | **language** | board geometry: the boxes |
| `line` | goal, legal, terminal | **language** | board geometry: the lines |
| `more` | goal | **language** | counting comparison |
| `opponent` | goal, legal, next | **language** | vocabulary: who the other player is |
| `plus2` | next | **language** | counting arithmetic |
| `succ` | goal, next | **language** | successor table: counting |

## hex_3x3

| table | reaches | verdict | why |
|---|---|---|---|
| `firstedge` | goal, terminal | **rule** | which edge each player must connect from: the win rule |
| `index` | goal, legal, terminal | **language** | board coordinates |
| `lastedge` | goal, terminal | **rule** | which edge each player must connect to: the win rule |
| `opponent` | goal | **language** | vocabulary: who the other player is |
| `succ` | goal, terminal | **language** | successor table: geometry |
| `touches` | goal, terminal | **language** | board geometry: hex adjacency |

## checkers_4x4

| table | reaches | verdict | why |
|---|---|---|---|
| `code` | goal, next, terminal | **language** | vocabulary: a symbol for each kind of piece, to write a position down |
| `dark` | goal, next, terminal | **language** | board coordinates: the eight squares pieces stand on |
| `farrow` | next | **rule** | the promotion row: the promotion rule |
| `forward` | goal, legal, terminal | **language** | board geometry: the row ahead for each side |
| `heading` | goal, legal, terminal | **rule** | which way men and kings may move: the movement rule, not shared geometry |
| `index` | goal, legal, terminal | **language** | board coordinates |
| `near` | goal, legal, terminal | **language** | board geometry: adjacent coordinates |
| `opponent` | goal, legal, terminal | **language** | vocabulary: who the other player is |
| `straddle` | goal, legal, next, terminal | **language** | board geometry: the square jumped over |

## foxgeese_mini

| table | reaches | verdict | why |
|---|---|---|---|
| `beside` | goal, legal, terminal | **language** | board geometry: adjacent coordinates |
| `hop` | goal, legal, next, terminal | **language** | board geometry: a jump over one square |
| `index` | goal, legal, next, terminal | **language** | board coordinates |
| `orth` | goal, legal, terminal | **language** | board geometry: orthogonal neighbours |
| `straddle` | goal, legal, next, terminal | **language** | board geometry: the square jumped over |
| `succ` | next | **language** | successor table: geometry |
| `up` | goal, legal, terminal | **language** | board geometry: the row ahead |
| `waddle` | goal, legal, terminal | **rule** | how geese move (forward or sideways, never back): the geese movement rule |

## chomp_3x3

| table | reaches | verdict | why |
|---|---|---|---|
| `atmost` | next | **language** | board geometry: the order of rows and columns |
| `opponent` | goal | **language** | vocabulary: who the other player is |

## synth_independent

| table | reaches | verdict | why |
|---|---|---|---|
| `opponent` | goal, legal, next | **language** | vocabulary: who the other player is |
| `plus` | legal, next | **language** | addition table |

## synth_shared

| table | reaches | verdict | why |
|---|---|---|---|
| `opponent` | goal, legal, next | **language** | vocabulary: who the other player is |
| `plus` | legal, next | **language** | addition table |

## synth_redundant

| table | reaches | verdict | why |
|---|---|---|---|
| `opponent` | goal, legal, next | **language** | vocabulary: who the other player is |
| `plus` | legal, next | **language** | addition table |

The six held-out games below (#534, 2026-12-08) were added by hand by the blind reference author, from the cut's definition above, without running `lgref.bench.setup`.

## lightsout_3x3

| table | reaches | verdict | why |
|---|---|---|---|
| `beside` | next | **language** | board geometry: adjacent rows or columns |
| `cell` | legal | **language** | board coordinates: the nine lights of the panel |

## goofspiel_3

| table | reaches | verdict | why |
|---|---|---|---|
| `greater` | goal, next | **language** | counting comparison: the higher card, the higher score |
| `opponent` | goal, next | **language** | vocabulary: who the other player is |
| `plus` | next | **language** | addition table |
| `prize` | next | **rule** | what each round is worth (3, 1, 2): the scoring rule's content |
| `succ` | next | **language** | successor table: counting the rounds |

## pentago_lite

| table | reaches | verdict | why |
|---|---|---|---|
| `inquadrant` | next | **rule** | which cells a quadrant holds, read off the turn table: the turning rule |
| `opponent` | goal, legal, next | **language** | vocabulary: who the other player is |
| `quadrant` | legal | **rule** | the quadrants that may be turned: the turning rule's content |
| `stone` | goal, next, terminal | **language** | vocabulary: each player's colour |
| `succ` | goal, terminal | **language** | board geometry: adjacent cells along a line |
| `turns` | next | **rule** | where a quarter turn sends each cell: the turning rule itself |

## battleship_mini

| table | reaches | verdict | why |
|---|---|---|---|
| `cell` | legal | **language** | board coordinates: the nine cells of a sea |
| `fits` | legal | **rule** | where a two-cell ship may lie, across or upright: the placement rule's content |
| `opponent` | goal, legal, next | **language** | vocabulary: who the other player is |
| `succ` | next | **language** | board geometry: the next cell |

## snakesladders_mini

| table | reaches | verdict | why |
|---|---|---|---|
| `die` | legal | **rule** | the die shows 1 or 2: the rolling rule's content |
| `jumps` | next | **rule** | the ladder's foot and the snake's head: read off those two rules |
| `ladder` | next | **rule** | the ladder from 3 to 6: the ladder rule itself |
| `moves` | next | **rule** | whether a roll stays on the track: the overshoot rule's test |
| `opponent` | goal, legal, next | **language** | vocabulary: who the other player is |
| `plain` | next | **rule** | an ordinary square, neither ladder nor snake: the moving rule's landing case |
| `player` | goal | **language** | vocabulary: which roles are players |
| `plus` | next | **language** | addition table along the track |
| `snake` | next | **rule** | the snake from 8 to 4: the snake rule itself |
| `square` | next | **language** | board coordinates: the squares of the track |

## domineering_4x4

| table | reaches | verdict | why |
|---|---|---|---|
| `opponent` | goal, legal, next | **language** | vocabulary: who the other player is |
| `succ` | goal, legal, next, terminal | **language** | board geometry: the next row or column |

The six development games of batch 3 below (#578, 2026-12-14) were added by hand, from the cut's definition above; the candidates were then checked against `setup.fixed_table_candidates` (a syntactic computation, not a grouping).

## connect_four

| table | reaches | verdict | why |
|---|---|---|---|
| `col` | goal, terminal | **language** | board coordinates: the seven columns |
| `four` | goal, terminal | **language** | board geometry: four cells in a line |
| `row` | goal, terminal | **language** | board coordinates: the six rows |
| `succ` | goal, legal, next, terminal | **language** | board geometry: the next row or column |

## drop_shogi_mini

| table | reaches | verdict | why |
|---|---|---|---|
| `barred` | goal, legal, terminal | **rule** | a soldier may not be dropped on its far row: the dropping rule's content |
| `base` | next | **rule** | a captured captain returns to the hand as a soldier: the hand rule's content |
| `code` | goal, next, terminal | **language** | vocabulary: a name for each piece, to record positions |
| `count` | next | **language** | successor table: counting pieces in hand and repetitions |
| `farrow` | goal, legal, next, terminal | **rule** | which row promotes a soldier and bars its drop: the promotion and dropping rules' content |
| `forward` | goal, legal, terminal | **language** | board geometry: forward for each side |
| `kingstep` | goal, legal, terminal | **rule** | one step in any direction: the chief's and the captain's move |
| `near` | goal, legal, terminal | **language** | board geometry: the next row or column either way |
| `opponent` | goal, legal, next | **language** | vocabulary: who the other player is |
| `square` | goal, legal, next, terminal | **language** | board coordinates: the twelve squares |
| `succ` | goal, legal, terminal | **language** | board geometry: the next row or column |
| `two` | goal, legal, terminal | **language** | board geometry: two rows or columns apart |

## dobutsu_shogi

| table | reaches | verdict | why |
|---|---|---|---|
| `base` | next | **rule** | a captured hen returns to the hand as a chick: the hand rule's content |
| `code` | goal, next, terminal | **language** | vocabulary: a name for each piece, to record positions |
| `count` | next | **language** | successor table: counting pieces in hand |
| `diagstep` | goal, legal, terminal | **language** | board geometry: one step diagonally |
| `farrow` | goal, next, terminal | **rule** | which row promotes a chick and wins by the try: the promotion and try rules' content |
| `forward` | goal, legal, terminal | **language** | board geometry: forward for each side |
| `near` | goal, legal, terminal | **language** | board geometry: the next row or column either way |
| `opponent` | goal, legal, next, terminal | **language** | vocabulary: who the other player is |
| `orthstep` | goal, legal, terminal | **language** | board geometry: one step along a row or a column |
| `reach` | goal, legal, terminal | **rule** | how each kind of piece moves: the movement rules themselves |
| `square` | goal, legal, next, terminal | **language** | board coordinates: the twelve squares |
| `succ` | goal, legal, terminal | **language** | board geometry: the next row or column |

## race_dice

| table | reaches | verdict | why |
|---|---|---|---|
| `bigger` | legal, next | **language** | counting order: the larger die |
| `board` | legal | **language** | track coordinates: the twelve points |
| `exact` | legal | **language** | arithmetic: a number that carries a checker exactly off |
| `face` | legal, next | **rule** | the dice show 1, 2 or 3: the rolling rule's content |
| `facing` | legal, next | **language** | track geometry: each player's point I is the other's 13-I |
| `homept` | legal | **rule** | the last three points: the bearing-off rule's content |
| `lands` | next | **language** | arithmetic: where a checker ends, the track or off |
| `lower` | legal | **language** | counting order over the points |
| `opponent` | goal, legal, next | **language** | vocabulary: who the other player is |
| `outside` | legal | **rule** | the points before the last three: the bearing-off rule's content |
| `over` | legal, next | **language** | arithmetic: a number larger than needed to bear off |
| `player` | goal, legal | **language** | vocabulary: which roles are players |
| `succ` | legal, next | **language** | successor table: points and counts |
| `to` | legal, next | **language** | addition: a point plus a die |

## tricks_mini

| table | reaches | verdict | why |
|---|---|---|---|
| `card` | legal | **rule** | the nine-card deck: the dealing rule's content |
| `fewer` | next | **language** | successor table: counting down the deal |
| `higher` | next | **rule** | the order of the ranks: which card beats which |
| `player` | legal | **language** | vocabulary: which roles are players |
| `rank` | legal | **language** | vocabulary: the three ranks |
| `recipient` | next | **rule** | who receives each card of the deal: the dealing rule's content |
| `seat` | next | **language** | vocabulary: who sits next to whom |
| `share` | goal | **rule** | the payoff for each number of tricks: the scoring rule's content |
| `succ` | next | **language** | successor table: counting tricks |
| `suit` | legal | **language** | vocabulary: the three suits |

## light_cycles_3p

| table | reaches | verdict | why |
|---|---|---|---|
| `heading` | legal | **language** | vocabulary: the four directions |
| `index` | next | **language** | board coordinates |
| `step` | next | **language** | board geometry: the next cell in a direction |
| `succ` | next | **language** | board geometry: the next row or column |

## peg_solitaire

| table | reaches | verdict | why |
|---|---|---|---|
| `fewer` | next | **language** | successor table: counting pegs down |
| `index` | legal, next, terminal | **language** | board coordinates |
| `line` | legal, next, terminal | **language** | board geometry: three holes in a row or a column |
| `scored` | goal | **rule** | which peg counts score above 0: the scoring rule |
| `succ` | legal, next, terminal | **language** | board geometry: the next row or column |
| `worth` | goal | **rule** | the payoff for each number of pegs left: the scoring rule's content |
The six held-out games of the second batch below (#560, 2026-12-14) were added by hand, from the cut's definition above, without running `lgref.bench.setup`.

## mastermind_mini

| table | reaches | verdict | why |
|---|---|---|---|
| `colour` | legal | **language** | vocabulary: the three colours of a peg |
| `succ` | next | **language** | successor table: counting the guesses |

## pig_dice

| table | reaches | verdict | why |
|---|---|---|---|
| `face` | legal | **rule** | the die shows 1, 2 or 3: the rolling rule's content |
| `opponent` | goal, next | **language** | vocabulary: who the other player is |
| `player` | goal, legal | **language** | vocabulary: which roles are players |
| `plus` | goal, next, terminal | **language** | addition, defined from the successor table |
| `reaches` | goal, terminal | **rule** | the target of 8: the winning rule's content |
| `succ` | goal, next, terminal | **language** | successor table: counting points |

## liarsdice_mini

| table | reaches | verdict | why |
|---|---|---|---|
| `below` | legal | **language** | counting order over the bid ranks |
| `face` | legal | **rule** | the faces a die shows and a bid names: rolling and bidding |
| `less` | legal | **language** | counting order: the next rank |
| `opponent` | legal, next | **language** | vocabulary: who the other player is |
| `order` | legal | **rule** | the ranking of bids: the raising rule itself |
| `player` | goal, legal | **language** | vocabulary: which roles are players |
| `quantity` | legal | **rule** | a bid names 1 or 2 dice: the bidding rule's content |

## konane_mini

| table | reaches | verdict | why |
|---|---|---|---|
| `beside` | legal | **language** | board geometry: orthogonally adjacent cells |
| `index` | goal, legal, next, terminal | **language** | board coordinates |
| `line` | goal, legal, next, terminal | **language** | board geometry: three cells in a row or a column |
| `opening` | legal | **rule** | the corners and the centre black may open from: the opening rule's content |
| `opponent` | goal, legal, next, terminal | **language** | vocabulary: who the other player is |
| `succ` | goal, legal, next, terminal | **language** | board geometry: the next row or column |

## atarigo_3x3

| table | reaches | verdict | why |
|---|---|---|---|
| `index` | goal, terminal | **language** | board coordinates |
| `opponent` | goal, legal, next | **language** | vocabulary: who the other player is |
| `stone` | goal, terminal | **language** | vocabulary: the two colours of stone |
| `succ` | goal, terminal | **language** | board geometry: the next row or column |
| `touches` | goal, terminal | **language** | board geometry: orthogonally adjacent points |

## property_mini

| table | reaches | verdict | why |
|---|---|---|---|
| `card` | legal | **rule** | the four chance cards: the chance rule's content |
| `colour` | legal, next | **rule** | which streets form a set: the set rule's content |
| `die` | legal | **rule** | the die shows 1, 2 or 3: the rolling rule's content |
| `fare` | next | **rule** | station rent for one station or both: the station rule's content |
| `opponent` | goal, legal, next | **language** | vocabulary: who the other player is |
| `partner` | legal, next | **rule** | the other street of a set: the set rule |
| `player` | legal, next | **language** | vocabulary: which roles are players |
| `plus` | legal, next | **language** | addition, defined from the successor table |
| `price` | legal, next | **rule** | what each property costs: the buying rule's content |
| `rent` | next | **rule** | the rent by street and level: the rent, set and house rules |
| `site` | legal, next | **language** | board vocabulary: the squares that are properties |
| `square` | next | **language** | board coordinates: the fourteen squares of the ring |
| `station` | legal, next | **language** | board vocabulary: which square is which station |
| `street` | legal, next | **language** | board vocabulary: which square is which street |
| `succ` | legal, next | **language** | successor table: coins and squares |
| `wrap` | next | **language** | board geometry: the ring closes after square 13 |

The two test games added after the V1-V2.2 freezes (#588, 2026-12-15) were added by hand, mirroring their families' verdicts (checkers_4x4, leducholdem); the candidates were checked against `setup.fixed_table_candidates`.

## checkers_8x8

| table | reaches | verdict | why |
|---|---|---|---|
| `code` | goal, next, terminal | **language** | vocabulary: a name for each piece, to record positions |
| `farrow` | next | **rule** | the promotion row: the crowning rule |
| `forward` | goal, legal, next, terminal | **language** | board geometry: the row ahead for each side |
| `heading` | goal, legal, next, terminal | **rule** | which way men and kings may move: the movement rule, not shared geometry |
| `index` | goal, legal, next, terminal | **language** | board coordinates |
| `near` | goal, legal, next, terminal | **language** | board geometry: adjacent coordinates |
| `opponent` | goal, legal, next, terminal | **language** | vocabulary: who the other player is |
| `straddle` | goal, legal, next, terminal | **language** | board geometry: the square jumped over |

## holdem_mini

| table | reaches | verdict | why |
|---|---|---|---|
| `atmost3` | legal, next | **language** | counting: at most three bets |
| `card` | legal | **language** | vocabulary: the cards |
| `higher` | goal | **rule** | which rank beats which: the showdown rule |
| `nextround` | next | **language** | counting: the next round |
| `opponent` | goal, legal, next | **language** | vocabulary: who the other player is |
| `payoff` | goal | **rule** | the payoff: the scoring of folds and showdowns |
| `player` | goal, legal | **language** | vocabulary: the players |
| `plus` | goal, next | **language** | addition, defined from the successor table |
| `rank` | goal | **language** | vocabulary: the rank of each card |
| `size` | next | **rule** | the bet size of each round: the stakes rule |
| `succ` | goal, next | **language** | successor table: arithmetic |
| `times` | next | **language** | multiplication by a count |

The held-out games of batch 3 below (#584, 2026-12-15) were added by hand, from the cut's definition above; the candidates were then checked against `setup.fixed_table_candidates` (a syntactic computation, not a grouping).

## go_5x5

| table | reaches | verdict | why |
|---|---|---|---|
| `differs` | legal, next | **language** | board geometry: two different points |
| `index` | goal, legal, next | **language** | board coordinates |
| `more` | goal | **language** | counting order: a larger score |
| `opponent` | goal, legal, next | **language** | vocabulary: who the other player is |
| `point` | goal | **language** | board coordinates: the points in counting order |
| `stone` | goal, legal, next | **language** | vocabulary: the two colours of stone |
| `succ` | goal, legal, next | **language** | successor table: coordinates and counts |
| `touches` | goal, legal, next | **language** | board geometry: orthogonally adjacent points |

## gardner_minichess

| table | reaches | verdict | why |
|---|---|---|---|
| `code` | goal, next, terminal | **language** | vocabulary: a name for each piece, to record positions |
| `count` | next | **language** | successor table: counting repetitions |
| `diag` | goal, legal, terminal | **language** | vocabulary: the four diagonal directions |
| `differs` | goal, legal, terminal | **language** | board geometry: two different squares |
| `forward` | goal, legal, terminal | **language** | board geometry: forward for each side |
| `index` | goal, legal, next, terminal | **language** | board coordinates |
| `lastrow` | legal | **rule** | the row where a pawn promotes: the promotion rule's content |
| `leap` | goal, legal, terminal | **rule** | the knight's jump: the knight's move itself |
| `one` | goal, legal, terminal | **language** | board geometry: the next row or column either way |
| `opponent` | goal, legal, next, terminal | **language** | vocabulary: who the other player is |
| `orth` | goal, legal, terminal | **language** | vocabulary: the four straight directions |
| `promo` | legal | **rule** | the pieces a pawn may become: the promotion rule's content |
| `slides` | goal, legal, terminal | **rule** | which pieces slide in which directions: the rook, bishop and queen moves |
| `step` | goal, legal, terminal | **language** | board geometry: the next square in a direction |
| `succ` | goal, legal, terminal | **language** | board geometry: the next row or column |
| `tick` | next | **language** | successor table: counting plies |
| `two` | goal, legal, terminal | **language** | board geometry: two rows or columns apart |

## stratego_mini

| table | reaches | verdict | why |
|---|---|---|---|
| `arrangement` | legal | **rule** | the orders a side may set up in: the setup rule |
| `beats` | next | **rule** | the order of the ranks: the attack rule's content |
| `code` | goal, next, terminal | **language** | vocabulary: a name for each piece, to record positions |
| `home` | next | **rule** | each side's home row: the setup rule's content |
| `index` | goal, legal, next, terminal | **language** | board coordinates |
| `opponent` | goal, legal, next, terminal | **language** | vocabulary: who the other player is |
| `piece` | legal | **rule** | the four pieces of a side: the setup rule's content |
| `soldier` | goal, legal, terminal | **rule** | which pieces may move (not the flag): the moving rule's content |
| `step` | goal, legal, terminal | **language** | board geometry: orthogonally adjacent squares |
| `succ` | goal, legal, terminal | **language** | board geometry: the next row or column |

## colonel_blotto_mini

| table | reaches | verdict | why |
|---|---|---|---|
| `more` | goal, next | **language** | counting order |
| `opponent` | goal, next | **language** | vocabulary: who the other player is |
| `plus` | legal, next | **language** | addition, defined from the successor table |
| `succ` | goal, legal, next | **language** | successor table: counting troops and rounds |
| `troops` | legal, next | **language** | the numbers 0 to 5 |

## dominoes_double3

| table | reaches | verdict | why |
|---|---|---|---|
| `dealto` | next | **rule** | who receives each tile of the deal: the dealing rule's content |
| `more` | goal | **language** | counting order |
| `opponent` | goal, legal, next | **language** | vocabulary: who the other player is |
| `order` | goal | **language** | the tiles in counting order, to add up pips |
| `player` | goal, legal, terminal | **language** | vocabulary: which roles are players |
| `plus` | goal | **language** | addition, defined from the successor table |
| `succ` | goal, next | **language** | successor table: counting |
| `tile` | goal, legal, next, terminal | **rule** | the double-three set: the tiles dealt and laid |

## sealed_bid_auction

| table | reaches | verdict | why |
|---|---|---|---|
| `bidder` | goal, legal | **language** | vocabulary: which roles bid |
| `coin` | legal | **language** | the numbers 0 to 4: the possible bids |
| `more` | goal, legal, next | **language** | counting order |
| `opponent` | goal, next | **language** | vocabulary: who the other bidder is |
| `plus` | goal, next | **language** | addition, defined from the successor table |
| `succ` | goal, legal, next | **language** | successor table: counting |
| `value` | legal | **rule** | the values 1 to 3: the valuing rule's content |

## yahtzee

| table | reaches | verdict | why |
|---|---|---|---|
| `atleast` | legal, next | **language** | counting order: at least |
| `atleast63` | next | **rule** | 63 or more: the upper bonus rule's content |
| `below` | next | **language** | counting order over the dice |
| `bit` | legal, next | **language** | vocabulary: kept or rerolled |
| `box` | legal, terminal | **rule** | the thirteen boxes of the scorecard |
| `dieidx` | legal, next | **language** | vocabulary: the five dice |
| `digit` | next | **language** | the decimal digits |
| `dsum` | next | **language** | adding two digits with a carry |
| `face` | legal, next | **rule** | the faces of a die: the rolling rule's content |
| `lowerbox` | legal, terminal | **rule** | the lower boxes of the scorecard |
| `more` | goal, legal, next | **language** | counting order |
| `opponent` | goal, legal, next | **language** | vocabulary: who the other player is |
| `player` | goal, legal, terminal | **language** | vocabulary: which roles are players |
| `plus` | next | **language** | addition, defined from the successor table |
| `same` | next | **language** | equality of digits |
| `succ` | goal, legal, next | **language** | successor table: counting |
| `tens` | next | **language** | a number written as two digits |
| `times` | next | **language** | multiplication by a count |
| `upperbox` | legal, next, terminal | **rule** | which number each upper box counts |
| `upperone` | legal, next | **rule** | the upper boxes |
| `zero` | legal | **rule** | a reroll rerolls at least one die |

## monopoly

| table | reaches | verdict | why |
|---|---|---|---|
| `advance` | next | **rule** | where each advance card sends the player: the card rule's content |
| `bit` | goal, legal, next | **language** | a carry: 0 or 1 |
| `building_value` | goal | **rule** | houses and hotels at their purchase price: the time limit's count |
| `card` | legal, next | **rule** | the cards of each deck |
| `collect` | next | **rule** | what each money card pays |
| `deck_at` | legal, next | **rule** | which squares draw from which deck |
| `dice_rent` | legal, next | **rule** | 4 or 10 times the dice: the utility rent |
| `die` | legal | **rule** | the faces of a die: the dice rule's content |
| `digit` | goal, legal, next | **language** | the decimal digits |
| `dsum` | goal, legal, next | **language** | adding two digits with a carry |
| `fee` | next | **rule** | what each fee card charges |
| `follows` | goal, legal, next | **language** | board geometry: the next square clockwise |
| `house_price` | legal, next | **rule** | the house price of each colour group |
| `house_refund` | next | **rule** | half the house price: what a building sells back for |
| `increment` | legal, next | **rule** | the raises allowed in an auction: 1, 10 or 100 |
| `kind` | legal, next | **rule** | the railroads and utilities |
| `lot` | goal, legal, next | **rule** | the lots and their colour groups |
| `more` | goal, legal, next | **language** | counting order |
| `mortgage_value` | goal, next | **rule** | the mortgage value of each property |
| `nearest` | next | **rule** | what each nearest card looks for |
| `opponent` | goal, legal, next | **language** | vocabulary: who the other player is |
| `player` | goal, legal, next | **language** | vocabulary: which roles are players |
| `plus` | goal, legal, next | **language** | addition, defined from the successor table |
| `price` | goal, legal, next | **rule** | the printed price of each property |
| `purchasable` | legal, next | **rule** | the squares that can be bought |
| `railroad_rent` | legal, next | **rule** | the railroad rent by the number held |
| `rent` | legal, next | **rule** | the printed rents of each lot |
| `repair` | next | **rule** | what each repair card charges a house and a hotel |
| `repairs` | next | **rule** | the repair cards |
| `step` | next | **language** | board geometry: the next square clockwise, go after Boardwalk |
| `succ` | goal, legal, next | **language** | successor table: counting |
| `tax` | legal, next | **rule** | what each tax square charges |
| `unmortgage_price` | legal, next | **rule** | the mortgage value plus 10%, rounded up |
| `utility_times` | legal, next | **rule** | the utility multiplier by the number held |

## Effect on metric 11 (setup/language classification)

LGREF's two verdicts are scored for "language, not an ablation candidate": the frozen reference first, then the amended one. The last column lists the rule statements that the definitive indicator (no state dependence at any depth) still marks as language. Under the amendment those are errors.

These numbers were recorded at #400. Skirmish, checkers_4x4 and foxgeese_mini changed later (#575, no artificial limits), so their rows are computed on the copies frozen before that change (`lgref/bench/frozen/before575/`, read through `catalog.as_of('before575')`). On the current files their numbers differ; `python -m lgref.bench.setup` reports those.

| game | definitive indicator P / R: frozen -> amended | #202 cluster verdict P / R: frozen -> amended | rules the indicator marks language (amended) |
|---|---|---|---|
| tictactoe | n/a / n/a -> n/a / n/a | n/a / n/a -> n/a / n/a | none |
| nim | 1.00 / 1.00 -> 1.00 / 1.00 | 1.00 / 1.00 -> 1.00 / 1.00 | none |
| corridor | 0.50 / 1.00 -> 0.50 / 1.00 | 0.50 / 1.00 -> 0.50 / 1.00 | inside#15, inside#16, inside#17, inside#18, inside#19, inside#20, inside#21, inside#22 |
| breakthrough5 | 0.92 / 1.00 -> 0.92 / 1.00 | n/a / 0.00 -> n/a / 0.00 | goalrow#41, goalrow#42 |
| othello4 | 1.00 / 1.00 -> 1.00 / 1.00 | 1.00 / 0.71 -> 1.00 / 0.71 | none |
| dropthree | 1.00 / 1.00 -> 1.00 / 1.00 | n/a / 0.00 -> n/a / 0.00 | none |
| montyhall | 1.00 / 1.00 -> 1.00 / 1.00 | n/a / 0.00 -> n/a / 0.00 | none |
| homestead | 0.31 / 1.00 -> 0.31 / 1.00 | 0.00 / 0.00 -> 0.00 / 0.00 | stored#22, stored#23, gain#24, season#25, season#26, season#27, season#28, season#29, season#30, season#31, season#32, goods#127, goods#128, goods#129, cost#135, cost#136, cost#137, cost#138, cost#139, cost#140, cost#141, cost#142, cost#143, cost#144, cost#145, cost#146, cost#147, cost#148, once#164, once#165, once#166, once#167, once#168, once#169, food#207, food#208, renown#237, renown#238, renown#239, renown#240, renown#241, renown#242, renown#243, renown#244 |
| skirmish | 0.86 / 1.00 -> 0.86 / 1.00 | 0.85 / 0.89 -> 0.85 / 0.89 | kingstep#15, kingstep#16, kingstep#17 |
| muddychildren | 0.67 / 1.00 -> 0.67 / 1.00 | n/a / 0.00 -> n/a / 0.00 | oneMuddy#9, oneMuddy#10 |
| kuhnpoker | 0.79 / 1.00 -> 0.79 / 1.00 | 0.50 / 0.27 -> 0.50 / 0.27 | higher#10, higher#11, higher#12 |
| leducholdem | 0.51 / 1.00 -> 0.51 / 1.00 | 0.42 / 0.70 -> 0.42 / 0.70 | higher#19, higher#20, higher#21, amount#27, amount#28, amount#29, amount#30, amount#31, amount#32, amount#33, amount#34, amount#35, amount#36, amount#37, amount#38, payoff#41, payoff#42, payoff#43, payoff#44, payoff#45, payoff#46, payoff#47 |
| russiancards | 1.00 / 1.00 -> 1.00 / 1.00 | 1.00 / 0.88 -> 1.00 / 0.88 | none |
| cherylsbirthday | 0.17 / 1.00 -> 0.17 / 1.00 | 0.00 / 0.00 -> 0.00 / 0.00 | date#4, date#5, date#6, date#7, date#8, date#9, date#10, date#11, date#12, date#13 |
| kalah_mini | 0.67 / 1.00 -> 0.55 / 1.00 | 0.36 / 0.24 -> 0.09 / 0.07 | opposite#12, opposite#13, opposite#14, opposite#15, opposite#16, opposite#17, ring#35, ring#36, ring#37, ring#38, ring#39, ring#40, ring#41, ring#42, ring#43, ring#44, ring#45, ring#46, ring#47, ring#48, ahead#50, ahead#51 |
| dotsboxes_2x2 | 1.00 / 1.00 -> 1.00 / 1.00 | 1.00 / 0.68 -> 1.00 / 0.68 | none |
| hex_3x3 | 0.76 / 1.00 -> 0.76 / 1.00 | 0.71 / 0.77 -> 0.71 / 0.77 | firstedge#23, firstedge#24, lastedge#25, lastedge#26 |
| checkers_4x4 | 0.90 / 1.00 -> 0.90 / 1.00 | 0.96 / 0.58 -> 0.96 / 0.58 | heading#27, heading#28, farrow#41, farrow#42 |
| foxgeese_mini | 0.95 / 1.00 -> 0.95 / 1.00 | 1.00 / 0.68 -> 1.00 / 0.68 | waddle#26, waddle#27 |
| chomp_3x3 | 1.00 / 1.00 -> 1.00 / 1.00 | 1.00 / 0.75 -> 1.00 / 0.75 | none |
| synth_independent | 1.00 / 1.00 -> 1.00 / 1.00 | 1.00 / 0.85 -> 1.00 / 0.85 | none |
| synth_shared | 1.00 / 1.00 -> 1.00 / 1.00 | 1.00 / 0.46 -> 1.00 / 0.46 | none |
| synth_redundant | 1.00 / 1.00 -> 1.00 / 1.00 | 1.00 / 0.85 -> 1.00 / 0.85 | none |
