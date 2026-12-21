"""Plain-Python implementations of the pilot games, for checking the GDL.

A GDL description can load, play and terminate and still encode the
wrong game: a flip that misses a direction, a capture allowed straight
ahead. So each pilot is written a SECOND time here, in ordinary Python
from the rules in the game file's header, and `lgref.bench.wellformed`
compares the two in every state it visits: same legal moves for each
role, same successor state for each joint move, same ending, same
payoff.

The two encodings were written by the same author (Claude), so an
agreement rules out encoding slips, not a misreading of the rules that
both share. The rules themselves are short enough to check by eye.

States use the GDL's own facts -- tuples such as ('cell', '2', '3',
'black') and ('control', 'white') -- so no translation sits between
the two implementations.
"""


class Breakthrough(object):
    """Breakthrough on an n x n board: two home rows each side."""

    roles = ('black', 'white')

    def __init__(self, size=5):
        self.size = size

    def initial(self):
        n = self.size
        facts = {('control', 'white')}
        for x in range(1, n + 1):
            for y in (1, 2):
                facts.add(('cell', str(x), str(y), 'white'))
            for y in (n - 1, n):
                facts.add(('cell', str(x), str(y), 'black'))
        return frozenset(facts)

    @staticmethod
    def _board(state):
        return {(int(f[1]), int(f[2])): f[3] for f in state
                if f[0] == 'cell'}

    @staticmethod
    def _mover(state):
        return next(f[1] for f in state if f[0] == 'control')

    def _moves_of(self, board, player):
        n = self.size
        dy = 1 if player == 'white' else -1
        enemy = 'black' if player == 'white' else 'white'
        out = []
        for (x, y), owner in board.items():
            if owner != player:
                continue
            y2 = y + dy
            if not 1 <= y2 <= n:
                continue
            if (x, y2) not in board:
                out.append((x, y, x, y2))
            for x2 in (x - 1, x + 1):
                if not 1 <= x2 <= n:
                    continue
                there = board.get((x2, y2))
                if there is None or there == enemy:
                    out.append((x, y, x2, y2))
        return out

    def _arrived(self, board):
        return {owner for (x, y), owner in board.items()
                if (owner == 'white' and y == self.size)
                or (owner == 'black' and y == 1)}

    def legal(self, state, role):
        board, mover = self._board(state), self._mover(state)
        if role != mover:
            return ['noop']
        return sorted(('move',) + tuple(str(v) for v in m)
                      for m in self._moves_of(board, role))

    def terminal(self, state):
        board, mover = self._board(state), self._mover(state)
        return bool(self._arrived(board)) or not self._moves_of(board,
                                                                mover)

    def goals(self, state):
        board, mover = self._board(state), self._mover(state)
        arrived = self._arrived(board)
        stuck = set() if self._moves_of(board, mover) else {mover}
        out = {}
        for role in self.roles:
            other = 'black' if role == 'white' else 'white'
            values = set()
            if role in arrived or other in stuck:
                values.add(100)
            if other in arrived or role in stuck:
                values.add(0)
            out[role] = values
        return out

    def next(self, state, moves):
        board, mover = self._board(state), self._mover(state)
        move = moves[mover]
        x, y, x2, y2 = (int(v) for v in move[1:])
        board = dict(board)
        del board[(x, y)]
        board[(x2, y2)] = mover
        other = 'black' if mover == 'white' else 'white'
        facts = {('control', other)}
        for (a, b), owner in board.items():
            facts.add(('cell', str(a), str(b), owner))
        return frozenset(facts)


DIRECTIONS = ((0, 1), (0, -1), (1, 0), (-1, 0),
              (1, 1), (-1, 1), (1, -1), (-1, -1))


class Othello(object):
    """Othello on an n x n board, with passing."""

    roles = ('black', 'white')

    def __init__(self, size=4):
        self.size = size

    def initial(self):
        return frozenset({('cell', '2', '2', 'white'),
                          ('cell', '3', '3', 'white'),
                          ('cell', '2', '3', 'black'),
                          ('cell', '3', '2', 'black'),
                          ('control', 'black')})

    _board = staticmethod(Breakthrough._board)
    _mover = staticmethod(Breakthrough._mover)

    def _flips(self, board, player, x, y):
        """Every disc placing at (x, y) would flip, over all lines."""
        if (x, y) in board:
            return set()
        enemy = 'white' if player == 'black' else 'black'
        n = self.size
        out = set()
        for dx, dy in DIRECTIONS:
            run = []
            a, b = x + dx, y + dy
            while 1 <= a <= n and 1 <= b <= n and board.get((a, b)) == enemy:
                run.append((a, b))
                a, b = a + dx, b + dy
            if run and 1 <= a <= n and 1 <= b <= n \
                    and board.get((a, b)) == player:
                out.update(run)
        return out

    def _placements(self, board, player):
        n = self.size
        return [(x, y) for x in range(1, n + 1) for y in range(1, n + 1)
                if self._flips(board, player, x, y)]

    def legal(self, state, role):
        board, mover = self._board(state), self._mover(state)
        if role != mover:
            return ['noop']
        spots = self._placements(board, role)
        if not spots:
            return ['pass']
        return sorted(('place', str(x), str(y)) for x, y in spots)

    def terminal(self, state):
        board = self._board(state)
        return not any(self._placements(board, p) for p in self.roles)

    def goals(self, state):
        board = self._board(state)
        count = {p: sum(1 for o in board.values() if o == p)
                 for p in self.roles}
        out = {}
        for role in self.roles:
            other = 'white' if role == 'black' else 'black'
            if count[role] > count[other]:
                out[role] = {100}
            elif count[role] < count[other]:
                out[role] = {0}
            else:
                out[role] = {50}
        return out

    def next(self, state, moves):
        board, mover = self._board(state), self._mover(state)
        move = moves[mover]
        board = dict(board)
        if move != 'pass':
            x, y = int(move[1]), int(move[2])
            for spot in self._flips(board, mover, x, y):
                board[spot] = mover
            board[(x, y)] = mover
        other = 'white' if mover == 'black' else 'black'
        facts = {('control', other)}
        for (a, b), owner in board.items():
            facts.add(('cell', str(a), str(b), owner))
        return frozenset(facts)


def _facts(*items):
    return frozenset(items)


def _num(value):
    return str(value)


class Chomp(object):
    """Chomp on a 3x3 bar; (1,1) is poisoned and eating it loses."""

    roles = ('first', 'second')

    def initial(self):
        squares = {('square', _num(x), _num(y))
                   for x in (1, 2, 3) for y in (1, 2, 3)}
        return frozenset(squares | {('control', 'first')})

    @staticmethod
    def _squares(state):
        return {(int(f[1]), int(f[2])) for f in state if f[0] == 'square'}

    _mover = staticmethod(Breakthrough._mover)

    def legal(self, state, role):
        if role != self._mover(state):
            return ['noop']
        return sorted(('bite', _num(x), _num(y))
                      for x, y in self._squares(state))

    def terminal(self, state):
        return (1, 1) not in self._squares(state)

    def goals(self, state):
        mover = self._mover(state)
        return {r: ({100} if r == mover else {0}) for r in self.roles}

    def next(self, state, moves):
        mover = self._mover(state)
        _b, x, y = moves[mover]
        x, y = int(x), int(y)
        left = {(a, b) for a, b in self._squares(state)
                if not (a >= x and b >= y)}
        other = 'second' if mover == 'first' else 'first'
        return frozenset({('square', _num(a), _num(b)) for a, b in left}
                         | {('control', other)})


class Hex(object):
    """Hex on a 3x3 rhombus: red joins Y=1 to Y=3, blue X=1 to X=3."""

    roles = ('blue', 'red')
    NEIGHBOURS = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, -1), (-1, 1))

    def initial(self):
        return frozenset({('control', 'red')})

    _board = staticmethod(Breakthrough._board)
    _mover = staticmethod(Breakthrough._mover)

    def _joined(self, board, player):
        if player == 'red':
            frontier = [(x, 1) for x in (1, 2, 3)
                        if board.get((x, 1)) == player]
        else:
            frontier = [(1, y) for y in (1, 2, 3)
                        if board.get((1, y)) == player]
        seen = set(frontier)
        while frontier:
            x, y = frontier.pop()
            far = y if player == 'red' else x
            if far == 3:
                return True
            for dx, dy in self.NEIGHBOURS:
                cell = (x + dx, y + dy)
                if cell not in seen and board.get(cell) == player:
                    seen.add(cell)
                    frontier.append(cell)
        return False

    def legal(self, state, role):
        if role != self._mover(state):
            return ['noop']
        board = self._board(state)
        return sorted(('place', _num(x), _num(y)) for x in (1, 2, 3)
                      for y in (1, 2, 3) if (x, y) not in board)

    def terminal(self, state):
        board = self._board(state)
        return any(self._joined(board, p) for p in self.roles)

    def goals(self, state):
        board = self._board(state)
        out = {}
        for role in self.roles:
            other = 'red' if role == 'blue' else 'blue'
            values = set()
            if self._joined(board, role):
                values.add(100)
            if self._joined(board, other):
                values.add(0)
            out[role] = values
        return out

    def next(self, state, moves):
        mover = self._mover(state)
        _p, x, y = moves[mover]
        other = 'red' if mover == 'blue' else 'blue'
        facts = {f for f in state if f[0] == 'cell'}
        facts.add(('cell', x, y, mover))
        facts.add(('control', other))
        return frozenset(facts)


class Kalah(object):
    """Kalah with three pits a side, one seed each, no wrap-around."""

    roles = ('north', 'south')
    PITS = {'south': ('s1', 's2', 's3'), 'north': ('n1', 'n2', 'n3')}
    STORE = {'south': 'sstore', 'north': 'nstore'}
    OPPOSITE = {'s1': 'n3', 's2': 'n2', 's3': 'n1',
                'n1': 's3', 'n2': 's2', 'n3': 's1'}

    def initial(self):
        facts = {('seeds', p, '1') for side in self.PITS.values()
                 for p in side}
        facts |= {('store', 'south', '0'), ('store', 'north', '0'),
                  ('control', 'south')}
        return frozenset(facts)

    @staticmethod
    def _read(state):
        pits = {f[1]: int(f[2]) for f in state if f[0] == 'seeds'}
        stores = {f[1]: int(f[2]) for f in state if f[0] == 'store'}
        mover = next(f[1] for f in state if f[0] == 'control')
        return pits, stores, mover

    def _order(self, player):
        other = 'north' if player == 'south' else 'south'
        return (list(self.PITS[player]) + [self.STORE[player]]
                + list(self.PITS[other]))

    def legal(self, state, role):
        pits, _stores, mover = self._read(state)
        if role != mover:
            return ['noop']
        return sorted(('sow', p) for p in self.PITS[role] if pits[p])

    def terminal(self, state):
        pits, _stores, mover = self._read(state)
        return not any(pits[p] for p in self.PITS[mover])

    def goals(self, state):
        pits, stores, _mover = self._read(state)
        total = {r: stores[r] + sum(pits[p] for p in self.PITS[r])
                 for r in self.roles}
        out = {}
        for role in self.roles:
            other = 'north' if role == 'south' else 'south'
            if total[role] > total[other]:
                out[role] = {100}
            elif total[role] < total[other]:
                out[role] = {0}
            else:
                out[role] = {50}
        return out

    def next(self, state, moves):
        pits, stores, mover = self._read(state)
        pits, stores = dict(pits), dict(stores)
        pit = moves[mover][1]
        ring = self._order(mover)
        count, pits[pit] = pits[pit], 0
        position = ring.index(pit)
        place = None
        for _seed in range(count):
            position = (position + 1) % len(ring)
            place = ring[position]
            if place == pit:
                raise ValueError('a sowing came round to its own pit')
            if place == self.STORE[mover]:
                stores[mover] += 1
            else:
                pits[place] += 1
        again = place == self.STORE[mover]
        if place in self.PITS[mover] and pits[place] == 1:
            facing = self.OPPOSITE[place]
            if pits[facing]:
                stores[mover] += 1 + pits[facing]
                pits[place] = pits[facing] = 0
        other = 'north' if mover == 'south' else 'south'
        facts = {('seeds', p, _num(n)) for p, n in pits.items()}
        facts |= {('store', r, _num(n)) for r, n in stores.items()}
        facts.add(('control', mover if again else other))
        return frozenset(facts)


class DotsBoxes(object):
    """Dots and boxes on a 3x3 grid of dots (four boxes)."""

    roles = ('a', 'b')

    def __init__(self):
        self.lines = ([('h', _num(i), _num(y)) for i in (1, 2)
                       for y in (1, 2, 3)]
                      + [('v', _num(x), _num(j)) for x in (1, 2, 3)
                         for j in (1, 2)])
        self.boxes = {}
        for i in (1, 2):
            for j in (1, 2):
                self.boxes[(i, j)] = {('h', _num(i), _num(j)),
                                      ('h', _num(i), _num(j + 1)),
                                      ('v', _num(i), _num(j)),
                                      ('v', _num(i + 1), _num(j))}

    def initial(self):
        return frozenset({('score', 'a', '0'), ('score', 'b', '0'),
                          ('control', 'a')})

    @staticmethod
    def _read(state):
        drawn = {f[1] for f in state if f[0] == 'drawn'}
        score = {f[1]: int(f[2]) for f in state if f[0] == 'score'}
        mover = next(f[1] for f in state if f[0] == 'control')
        return drawn, score, mover

    def legal(self, state, role):
        drawn, _score, mover = self._read(state)
        if role != mover:
            return ['noop']
        return sorted(('draw', line) for line in self.lines
                      if line not in drawn)

    def terminal(self, state):
        drawn, _score, _mover = self._read(state)
        return len(drawn) == len(self.lines)

    def goals(self, state):
        _drawn, score, _mover = self._read(state)
        out = {}
        for role in self.roles:
            other = 'b' if role == 'a' else 'a'
            if score[role] > score[other]:
                out[role] = {100}
            elif score[role] < score[other]:
                out[role] = {0}
            else:
                out[role] = {50}
        return out

    def next(self, state, moves):
        drawn, score, mover = self._read(state)
        line = moves[mover][1]
        after = drawn | {line}
        made = sum(1 for sides in self.boxes.values()
                   if line in sides and sides <= after)
        score = dict(score)
        score[mover] += made
        other = 'b' if mover == 'a' else 'a'
        facts = {('drawn', d) for d in after}
        facts |= {('score', r, _num(n)) for r, n in score.items()}
        facts.add(('control', mover if made else other))
        return frozenset(facts)


class Checkers(object):
    """Checkers on 4x4: forced single jumps, kings; a position's third
    occurrence with the same player to move draws (threefold
    repetition, #575, replacing a 16-turn limit). A capture or a man's
    step clears the record, since neither can be undone."""

    roles = ('black', 'white')
    DARK = ((2, 1), (4, 1), (1, 2), (3, 2), (2, 3), (4, 3), (1, 4), (3, 4))
    CODE = {('white', 'man'): 'wm', ('white', 'king'): 'wk',
            ('black', 'man'): 'bm', ('black', 'king'): 'bk'}

    def initial(self):
        return frozenset({('at', 'white', 'man', '2', '1'),
                          ('at', 'white', 'man', '4', '1'),
                          ('at', 'black', 'man', '1', '4'),
                          ('at', 'black', 'man', '3', '4'),
                          ('control', 'white')})

    @staticmethod
    def _read(state):
        pieces = {(int(f[3]), int(f[4])): (f[1], f[2]) for f in state
                  if f[0] == 'at'}
        mover = next(f[1] for f in state if f[0] == 'control')
        seen = {f[1]: f[2] for f in state if f[0] == 'seen'}
        return pieces, mover, seen

    def _position(self, pieces, mover):
        return ('pos',) + tuple(self.CODE[pieces[sq]] if sq in pieces
                                else 'e' for sq in self.DARK) + (mover,)

    @staticmethod
    def _rows(player, kind):
        if kind == 'king':
            return (1, -1)
        return (1,) if player == 'white' else (-1,)

    def _moves(self, pieces, player):
        steps, jumps = [], []
        for (x, y), (owner, kind) in pieces.items():
            if owner != player:
                continue
            for dy in self._rows(player, kind):
                for dx in (1, -1):
                    a, b = x + dx, y + dy
                    if not (1 <= a <= 4 and 1 <= b <= 4):
                        continue
                    if (a, b) not in pieces:
                        steps.append((x, y, a, b))
                        continue
                    c, d = a + dx, b + dy
                    if pieces[(a, b)][0] != player \
                            and 1 <= c <= 4 and 1 <= d <= 4 \
                            and (c, d) not in pieces:
                        jumps.append((x, y, c, d))
        return steps, jumps

    def legal(self, state, role):
        pieces, mover, _seen = self._read(state)
        if role != mover:
            return ['noop']
        steps, jumps = self._moves(pieces, role)
        out = [('jump',) + tuple(_num(v) for v in m) for m in jumps]
        if not jumps:
            out += [('step',) + tuple(_num(v) for v in m) for m in steps]
        return sorted(out)

    def _stuck(self, state):
        pieces, mover, _seen = self._read(state)
        steps, jumps = self._moves(pieces, mover)
        return not steps and not jumps

    def _repeated(self, state):
        pieces, mover, seen = self._read(state)
        return seen.get(self._position(pieces, mover)) == '2'

    def terminal(self, state):
        return self._stuck(state) or self._repeated(state)

    def goals(self, state):
        _pieces, mover, _seen = self._read(state)
        if self._stuck(state):
            return {r: ({0} if r == mover else {100}) for r in self.roles}
        return {r: {50} for r in self.roles}

    def next(self, state, moves):
        pieces, mover, seen = self._read(state)
        kind, x, y, a, b = moves[mover]
        x, y, a, b = int(x), int(y), int(a), int(b)
        here = self._position(pieces, mover)
        pieces = dict(pieces)
        owner, rank = pieces.pop((x, y))
        irreversible = kind == 'jump' or rank == 'man'
        if kind == 'jump':
            del pieces[((x + a) // 2, (y + b) // 2)]
        if (owner == 'white' and b == 4) or (owner == 'black' and b == 1):
            rank = 'king'
        pieces[(a, b)] = (owner, rank)
        if irreversible:
            seen = {}
        else:
            seen = dict(seen)
            seen[here] = '2' if seen.get(here) == '1' else '1'
        other = 'black' if mover == 'white' else 'white'
        facts = {('at', o, k, _num(p), _num(q))
                 for (p, q), (o, k) in pieces.items()}
        facts |= {('seen', pos, n) for pos, n in seen.items()}
        facts.add(('control', other))
        return frozenset(facts)


class FoxGeese(object):
    """Fox and geese on 4x4: four geese, a jumping fox; no turn limit, and
    the fox wins once every goose left is on the far row (#575)."""

    roles = ('fox', 'geese')

    def initial(self):
        facts = {('goose', _num(x), '1') for x in (1, 2, 3, 4)}
        facts |= {('fox', '3', '4'), ('lost', '0'), ('control', 'geese')}
        return frozenset(facts)

    @staticmethod
    def _read(state):
        geese = {(int(f[1]), int(f[2])) for f in state if f[0] == 'goose'}
        fox = [(int(f[1]), int(f[2])) for f in state if f[0] == 'fox']
        lost = next(int(f[1]) for f in state if f[0] == 'lost')
        mover = next(f[1] for f in state if f[0] == 'control')
        return geese, fox, lost, mover

    @staticmethod
    def _inside(x, y):
        return 1 <= x <= 4 and 1 <= y <= 4

    def _moves(self, state, role):
        geese, fox, _lost, _mover = self._read(state)
        full = geese | set(fox)
        out = []
        if role == 'geese':
            for x, y in geese:
                for dx, dy in ((0, 1), (1, 0), (-1, 0)):
                    a, b = x + dx, y + dy
                    if self._inside(a, b) and (a, b) not in full:
                        out.append(('glide', x, y, a, b))
            return out
        for x, y in fox:
            for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                a, b = x + dx, y + dy
                if not self._inside(a, b):
                    continue
                if (a, b) not in full:
                    out.append(('step', x, y, a, b))
                elif (a, b) in geese:
                    c, d = a + dx, b + dy
                    if self._inside(c, d) and (c, d) not in full:
                        out.append(('jump', x, y, c, d))
        return out

    def legal(self, state, role):
        mover = self._read(state)[3]
        if role != mover:
            return ['noop']
        return sorted((m[0],) + tuple(_num(v) for v in m[1:])
                      for m in self._moves(state, role))

    def _winner(self, state):
        _geese, _fox, lost, mover = self._read(state)
        stuck = not self._moves(state, mover)
        if stuck and mover == 'fox':
            return 'geese'
        geese = self._read(state)[0]
        no_trap_left = all(y == 4 for _x, y in geese)
        if lost == 2 or (stuck and mover == 'geese') or no_trap_left:
            return 'fox'
        return None

    def terminal(self, state):
        return self._winner(state) is not None

    def goals(self, state):
        winner = self._winner(state)
        return {r: ({100} if r == winner else {0}) for r in self.roles}

    def next(self, state, moves):
        geese, fox, lost, mover = self._read(state)
        kind, x, y, a, b = moves[mover]
        x, y, a, b = int(x), int(y), int(a), int(b)
        geese = set(geese)
        if kind == 'glide':
            geese.discard((x, y))
            geese.add((a, b))
        else:
            fox = [(a, b)]
            if kind == 'jump':
                geese.discard(((x + a) // 2, (y + b) // 2))
                lost += 1
        other = 'fox' if mover == 'geese' else 'geese'
        facts = {('goose', _num(p), _num(q)) for p, q in geese}
        facts |= {('fox', _num(p), _num(q)) for p, q in fox}
        facts |= {('lost', _num(lost)), ('control', other)}
        return frozenset(facts)


class TallyRace(object):
    """The synthetic race (lgref/bench/synth.py): step +1, jump +2 once,
    light a lamp once; whoever makes the tally exactly 6 wins. All
    three synthetic descriptions describe this one game."""

    roles = ('blue', 'red')

    def initial(self):
        return frozenset({('tally', '0'), ('token', 'red'),
                          ('token', 'blue'), ('control', 'red')})

    @staticmethod
    def _read(state):
        tally = next(int(f[1]) for f in state if f[0] == 'tally')
        tokens = {f[1] for f in state if f[0] == 'token'}
        lit = {f[1] for f in state if f[0] == 'lit'}
        mover = next(f[1] for f in state if f[0] == 'control')
        return tally, tokens, lit, mover

    def legal(self, state, role):
        tally, tokens, lit, mover = self._read(state)
        if role != mover:
            return ['noop']
        out = []
        if tally + 1 <= 6:
            out.append(('add', '1'))
        if tally + 2 <= 6 and role in tokens:
            out.append(('add', '2'))
        if role not in lit:
            out.append('light')
        return sorted(out, key=repr)

    def terminal(self, state):
        return self._read(state)[0] == 6

    def goals(self, state):
        mover = self._read(state)[3]
        return {r: ({0} if r == mover else {100}) for r in self.roles}

    def next(self, state, moves):
        tally, tokens, lit, mover = self._read(state)
        move = moves[mover]
        tokens, lit = set(tokens), set(lit)
        if move == 'light':
            lit.add(mover)
        else:
            tally += int(move[1])
            if move[1] == '2':
                tokens.discard(mover)
        other = 'blue' if mover == 'red' else 'red'
        facts = {('tally', _num(tally)), ('control', other)}
        facts |= {('token', t) for t in tokens}
        facts |= {('lit', p) for p in lit}
        return frozenset(facts)


class Homestead(object):
    """Homestead (#491), the large economy game: written a second time
    from the rules in plain words (the description's header)."""

    roles = ('red', 'blue')
    RES = ('wood', 'stone', 'grain', 'coin', 'wool', 'fruit', 'cloth')
    SEASON = {1: 'spring', 2: 'spring', 3: 'summer', 4: 'summer',
              5: 'autumn', 6: 'autumn', 7: 'winter', 8: 'winter'}
    COST = {'farm': {'wood': 2}, 'house': {'wood': 1, 'stone': 2},
            'well': {'stone': 2, 'coin': 1}, 'wall': {'wood': 3},
            'mill': {'wood': 2, 'stone': 1}, 'boat': {'wood': 2},
            'orchard': {'wood': 1, 'grain': 1},
            'chapel': {'wood': 2, 'stone': 2, 'coin': 1}}
    FAME = {'farm': 1, 'house': 2, 'well': 1, 'wall': 1, 'mill': 1,
            'boat': 0, 'orchard': 1, 'chapel': 3}
    ONCE = ('well', 'wall', 'mill', 'boat', 'orchard', 'chapel')
    FLAGS = ('hired', 'guarded', 'sailed', 'celebrated', 'gifted',
             'borrowed', 'repaid')

    def initial(self):
        start = {'wood': 2, 'stone': 1, 'grain': 1, 'coin': 1}
        s = {'control': 'red', 'feeding': False, 'round': 1, 'forest': 4,
             'price': 2, 'has': {}, 'farms': {}, 'houses': {},
             'flock': {}, 'fame': {}, 'built': set(), 'flags': set()}
        for p in self.roles:
            for r in self.RES:
                s['has'][(p, r)] = start.get(r, 0)
            for key in ('farms', 'houses', 'flock', 'fame'):
                s[key][p] = 0
        return self._encode(s)

    # ---- state <-> facts
    def _decode(self, state):
        s = {'control': None, 'feeding': False, 'has': {}, 'farms': {},
             'houses': {}, 'flock': {}, 'fame': {}, 'built': set(),
             'flags': set()}
        for f in state:
            k = f[0]
            if k == 'control':
                s['control'] = f[1]
            elif k == 'phase':
                s['feeding'] = True
            elif k in ('round', 'forest', 'price'):
                s[k] = int(f[1])
            elif k == 'has':
                s['has'][(f[1], f[2])] = int(f[3])
            elif k in ('farms', 'houses', 'flock', 'fame'):
                s[k][f[1]] = int(f[2])
            elif k == 'built':
                s['built'].add((f[1], f[2]))
            elif k in self.FLAGS:
                s['flags'].add((k, f[1]))
        return s

    def _encode(self, s):
        facts = {('round', _num(s['round'])), ('forest', _num(s['forest'])),
                 ('price', _num(s['price']))}
        if s['feeding']:
            facts.add(('phase', 'feeding'))
        else:
            facts.add(('control', s['control']))
        for (p, r), n in s['has'].items():
            facts.add(('has', p, r, _num(n)))
        for key in ('farms', 'houses', 'flock', 'fame'):
            for p, n in s[key].items():
                facts.add((key, p, _num(n)))
        facts |= {('built', p, b) for p, b in s['built']}
        facts |= {(k, p) for k, p in s['flags']}
        return frozenset(facts)

    @staticmethod
    def _other(p):
        return 'blue' if p == 'red' else 'red'

    def _season(self, s):
        return self.SEASON.get(s['round'])

    def _price(self, s, p, r):
        if r == 'grain':
            return s['price'] + (1 if (p, 'mill') in s['built'] else 0)
        return {'wood': 1, 'wool': 2, 'fruit': 1, 'cloth': 3}.get(r)

    def _cut(self, s):
        return 1 if self._season(s) == 'winter' else 2

    # ---- the rules
    def legal(self, state, role):
        s = self._decode(state)
        h = s['has']
        if s['feeding']:
            if s['houses'][role] == 0:
                return ['noop']
            out = [('feed', r) for r in ('grain', 'fruit') if h[(role, r)]]
            return sorted(out, key=repr) or ['starve']
        if s['control'] != role:
            return ['noop']
        p, season, flags = role, self._season(s), s['flags']
        out = ['rest', 'quarry']
        if s['forest'] >= self._cut(s):
            out.append('chop')
        if season != 'winter' and s['farms'][p] >= 1:
            out.append('harvest')
        boat = (p, 'boat') in s['built']
        if boat and season != 'winter':
            out.append('fish')
        if boat and season == 'summer' and ('sailed', p) not in flags:
            out.append('voyage')
        if ('guarded', p) in flags and season == 'winter':
            out.append('hunt')
        if h[(p, 'wool')] >= 2:
            out.append('weave')
        for r in ('grain', 'wood', 'wool', 'fruit', 'cloth'):
            if h[(p, r)] >= 1:
                out.append(('sell', r))
        if h[(p, 'coin')] >= 2:
            out.append(('buy', 'stone'))
            if s['flock'][p] < 3:
                out.append(('buy', 'sheep'))
            if ('hired', p) not in flags:
                out.append(('buy', 'woodcutter'))
            if ('guarded', p) not in flags:
                out.append(('buy', 'dog'))
        for r in ('wood', 'stone', 'grain'):
            if h[(p, r)] >= 2:
                out += [('trade', r, x) for x in ('wood', 'stone', 'grain')
                        if x != r]
        for b, cost in self.COST.items():
            if any(h[(p, r)] < k for r, k in cost.items()):
                continue
            if b == 'farm' and s['farms'][p] >= 2:
                continue
            if b == 'house' and s['houses'][p] >= 3:
                continue
            if b in self.ONCE and (p, b) in s['built']:
                continue
            if b == 'chapel' and s['houses'][p] < 2:
                continue
            out.append(('build', b))
        q = self._other(p)
        if (season in ('summer', 'autumn') and (q, 'wall') not in s['built']
                and h[(q, 'grain')] >= 1 and h[(p, 'coin')] >= 1):
            out.append('raid')
        if (('celebrated', p) not in flags and h[(p, 'grain')] >= 2
                and h[(p, 'coin')] >= 2):
            out.append('festival')
        if ('gifted', p) not in flags:
            out += [('gift', r) for r in ('grain', 'fruit') if h[(p, r)]]
        if ('borrowed', p) not in flags:
            out.append('borrow')
        elif ('repaid', p) not in flags and h[(p, 'coin')] >= 3:
            out.append('repay')
        return sorted(out, key=repr)

    def _standing(self, s, p):
        value = s['fame'][p] + (1 if s['has'][(p, 'cloth')] >= 2 else 0)
        if ('borrowed', p) in s['flags'] and ('repaid', p) not in s['flags']:
            value = max(value - 2, 0)
        return value

    def terminal(self, state):
        s = self._decode(state)
        return s['round'] == 9 or any(v >= 8 for v in s['fame'].values())

    def goals(self, state):
        s = self._decode(state)
        a, b = (self._standing(s, p) for p in self.roles)
        if a == b:
            a, b = (s['has'][(p, 'coin')] for p in self.roles)
        if a == b:
            return {p: {50} for p in self.roles}
        win = self.roles[0] if a > b else self.roles[1]
        return {p: ({100} if p == win else {0}) for p in self.roles}

    def next(self, state, moves):
        s = self._decode(state)
        h = dict(s['has'])
        s['has'] = h
        flags = set(s['flags'])
        s['flags'] = flags

        def add(p, r, k):
            h[(p, r)] = min(h[(p, r)] + k, 4)

        if s['feeding']:
            season = self._season(s)
            for p in self.roles:
                move = moves[p]
                hurt = 0
                if move == ('feed', 'grain'):
                    h[(p, 'grain')] -= 1
                if move == 'starve':
                    hurt += 1
                if season == 'winter' and s['houses'][p] >= 1:
                    if h[(p, 'wood')] >= 1:
                        h[(p, 'wood')] -= 1
                    else:
                        hurt += 1
                s['fame'][p] = max(s['fame'][p] - hurt, 0)
                fruit = h[(p, 'fruit')] - (1 if move == ('feed', 'fruit')
                                           else 0)
                ripe = ((p, 'orchard') in s['built'] and season != 'winter')
                h[(p, 'fruit')] = min(fruit + (1 if ripe else 0), 4)
                add(p, 'wool', s['flock'][p])
                if season == 'spring' and s['flock'][p] == 2:
                    s['flock'][p] = 3
                elif (season == 'winter' and s['flock'][p] >= 1
                      and (p, 'wall') not in s['built']
                      and ('guarded', p) not in flags):
                    s['flock'][p] -= 1
                coins = h[(p, 'coin')]
                toll = 0
                if ('hired', p) in flags:
                    if coins >= 1:
                        toll += 1
                    else:
                        flags.discard(('hired', p))
                if (season == 'autumn' and coins >= 3
                        and (p, 'chapel') not in s['built']):
                    toll += 1
                if (s['round'] == 4 and coins >= 1
                        and (p, 'wall') not in s['built']):
                    toll += 1
                h[(p, 'coin')] = max(coins - toll, 0)
            if season != 'winter':
                s['forest'] = min(s['forest'] + 1, 4)
            s['price'] = 2
            s['round'] += 1
            s['feeding'] = False
            s['control'] = 'red'
            return self._encode(s)

        p = s['control']
        q = self._other(p)
        move = moves[p]
        name = move if isinstance(move, str) else move[0]
        season = self._season(s)
        if name == 'rest':
            add(p, 'coin', 1)
        elif name == 'chop':
            cut = self._cut(s)
            if s['forest'] == cut:
                s['fame'][p] = max(s['fame'][p] - 1, 0)
            s['forest'] -= cut
            add(p, 'wood', cut + (1 if ('hired', p) in flags else 0))
        elif name == 'quarry':
            add(p, 'stone', 2 if season == 'summer' else 1)
        elif name == 'harvest':
            y = (s['farms'][p] + (1 if (p, 'well') in s['built'] else 0)
                 + (1 if season == 'autumn' else 0)
                 - (1 if s['round'] == 3 else 0))
            add(p, 'grain', y)
        elif name in ('fish', 'hunt'):
            add(p, 'grain', 1)
        elif name == 'voyage':
            add(p, 'coin', 3)
            add(p, 'stone', 1)
            flags.add(('sailed', p))
        elif name == 'weave':
            h[(p, 'wool')] -= 2
            add(p, 'cloth', 1)
        elif name == 'sell':
            r = move[1]
            price = self._price(s, p, r)
            h[(p, r)] -= 1
            add(p, 'coin', price)
            if r == 'grain':
                s['price'] = 1
        elif name == 'buy':
            h[(p, 'coin')] -= 2
            good = move[1]
            if good == 'stone':
                add(p, 'stone', 1)
            elif good == 'sheep':
                s['flock'][p] += 1
            elif good == 'woodcutter':
                flags.add(('hired', p))
            else:
                flags.add(('guarded', p))
        elif name == 'trade':
            h[(p, move[1])] -= 2
            add(p, move[2], 1)
        elif name == 'build':
            b = move[1]
            for r, k in self.COST[b].items():
                h[(p, r)] -= k
            if b == 'farm':
                s['farms'][p] += 1
            elif b == 'house':
                s['houses'][p] += 1
            else:
                s['built'] = s['built'] | {(p, b)}
            s['fame'][p] += self.FAME[b]
        elif name == 'raid':
            h[(p, 'coin')] -= 1
            add(p, 'grain', 1)
            h[(q, 'grain')] -= 1
        elif name == 'festival':
            h[(p, 'grain')] -= 2
            h[(p, 'coin')] -= 2
            s['fame'][p] += 2
            flags.add(('celebrated', p))
        elif name == 'gift':
            r = move[1]
            h[(p, r)] -= 1
            add(q, r, 1)
            s['fame'][p] += 1
            flags.add(('gifted', p))
        elif name == 'borrow':
            add(p, 'coin', 3)
            flags.add(('borrowed', p))
        elif name == 'repay':
            h[(p, 'coin')] -= 3
            flags.add(('repaid', p))
        if p == 'blue':
            s['feeding'] = True
        else:
            s['control'] = 'blue'
        return self._encode(s)


SIMULATORS = {
    'breakthrough5': lambda: Breakthrough(5),
    'othello4': lambda: Othello(4),
    'chomp_3x3': Chomp,
    'hex_3x3': Hex,
    'kalah_mini': Kalah,
    'dotsboxes_2x2': DotsBoxes,
    'checkers_4x4': Checkers,
    'foxgeese_mini': FoxGeese,
    'synth_independent': TallyRace,
    'synth_shared': TallyRace,
    'synth_redundant': TallyRace,
    'homestead': Homestead,
}


# ---- held-out games (2026-12-08): never grouped before V2.3's freeze ------

class LightsOut(object):
    """Lights Out 3x3: one solver toggles a cell and its orthogonal
    neighbours; all lights off ends the game and wins. No press limit
    (#575)."""

    roles = ('solver',)

    def initial(self):
        return frozenset({('lit', '1', '1'), ('lit', '2', '2'),
                          ('lit', '3', '2'), ('lit', '2', '3')})

    @staticmethod
    def _read(state):
        return {(int(f[1]), int(f[2])) for f in state if f[0] == 'lit'}

    def legal(self, state, role):
        return sorted(('press', _num(x), _num(y))
                      for x in (1, 2, 3) for y in (1, 2, 3))

    def terminal(self, state):
        return not self._read(state)

    def goals(self, state):
        return {'solver': set() if self._read(state) else {100}}

    def next(self, state, moves):
        lit = self._read(state)
        _p, x, y = moves['solver']
        x, y = int(x), int(y)
        toggled = {(x, y)} | {(a, b) for a, b in
                              ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                              if 1 <= a <= 3 and 1 <= b <= 3}
        return frozenset({('lit', _num(a), _num(b)) for a, b in lit ^ toggled})


class Goofspiel(object):
    """Goofspiel with cards 1-3, prizes 3, 1, 2, simultaneous bids."""

    roles = ('east', 'west')
    PRIZES = {1: 3, 2: 1, 3: 2}

    def initial(self):
        return frozenset({('hand', p, _num(c)) for p in self.roles
                          for c in (1, 2, 3)}
                         | {('score', p, '0') for p in self.roles}
                         | {('round', '1')})

    @staticmethod
    def _read(state):
        hands = {(f[1], int(f[2])) for f in state if f[0] == 'hand'}
        scores = {f[1]: int(f[2]) for f in state if f[0] == 'score'}
        rnd = [int(f[1]) for f in state if f[0] == 'round'][0]
        return hands, scores, rnd

    def legal(self, state, role):
        hands, _s, _r = self._read(state)
        return sorted(('bid', _num(c)) for p, c in hands if p == role)

    def terminal(self, state):
        return self._read(state)[2] == 4

    def goals(self, state):
        _h, s, _r = self._read(state)
        e, w = s['east'], s['west']
        if e == w:
            return {'east': {50}, 'west': {50}}
        return {'east': {100 if e > w else 0}, 'west': {100 if w > e else 0}}

    def next(self, state, moves):
        hands, scores, rnd = self._read(state)
        bid = {p: int(moves[p][1]) for p in self.roles}
        hands = {(p, c) for p, c in hands if bid[p] != c}
        if bid['east'] != bid['west']:
            win = 'east' if bid['east'] > bid['west'] else 'west'
            scores = dict(scores)
            scores[win] += self.PRIZES[rnd]
        return frozenset({('hand', p, _num(c)) for p, c in hands}
                         | {('score', p, _num(v)) for p, v in scores.items()}
                         | {('round', _num(rnd + 1))})


class PentagoLite(object):
    """4x4, place a stone then turn a 2x2 quadrant clockwise; three in
    a row after a turn."""

    roles = ('white', 'black')
    STONE = {'white': 'w', 'black': 'b'}
    QUAD = {1: (1, 1), 2: (3, 1), 3: (1, 3), 4: (3, 3)}

    def initial(self):
        return frozenset({('cell', _num(x), _num(y), 'e')
                          for x in range(1, 5) for y in range(1, 5)}
                         | {('control', 'white'), ('phase', 'place')})

    @staticmethod
    def _read(state):
        board = {(int(f[1]), int(f[2])): f[3] for f in state
                 if f[0] == 'cell'}
        control = [f[1] for f in state if f[0] == 'control'][0]
        phase = [f[1] for f in state if f[0] == 'phase'][0]
        return board, control, phase

    @staticmethod
    def _line(board, s):
        for x in range(1, 5):
            for y in range(1, 5):
                for dx, dy in ((1, 0), (0, 1), (1, 1), (1, -1)):
                    cells = [(x + k * dx, y + k * dy) for k in range(3)]
                    if all(board.get(c) == s for c in cells):
                        return True
        return False

    def legal(self, state, role):
        board, control, phase = self._read(state)
        if role != control:
            return ['noop']
        if phase == 'place':
            return sorted(('place', _num(x), _num(y))
                          for (x, y), v in board.items() if v == 'e')
        return sorted(('turn', _num(q)) for q in (1, 2, 3, 4))

    def terminal(self, state):
        board, _c, phase = self._read(state)
        if phase != 'place':
            return False
        return (self._line(board, 'w') or self._line(board, 'b')
                or 'e' not in board.values())

    def goals(self, state):
        board, _c, _p = self._read(state)
        lw, lb = self._line(board, 'w'), self._line(board, 'b')
        if lw == lb:
            return {'white': {50}, 'black': {50}}
        return {'white': {100 if lw else 0}, 'black': {100 if lb else 0}}

    def next(self, state, moves):
        board, control, phase = self._read(state)
        board = dict(board)
        move = moves[control]
        if phase == 'place':
            board[(int(move[1]), int(move[2]))] = self.STONE[control]
            nphase, ncontrol = 'turn', control
        else:
            x0, y0 = self.QUAD[int(move[1])]
            a, b, c, d = ((x0, y0), (x0, y0 + 1), (x0 + 1, y0 + 1),
                          (x0 + 1, y0))       # clockwise: a->b->c->d->a
            va, vb, vc, vd = board[a], board[b], board[c], board[d]
            board[b], board[c], board[d], board[a] = va, vb, vc, vd
            nphase = 'place'
            ncontrol = 'black' if control == 'white' else 'white'
        return frozenset({('cell', _num(x), _num(y), v)
                          for (x, y), v in board.items()}
                         | {('control', ncontrol), ('phase', nphase)})


class BattleshipMini(object):
    """Two hidden 3x3 seas, one 2-cell ship each, alternate shots."""

    roles = ('red', 'blue')

    def initial(self):
        return frozenset({('phase', 'setup')})

    @staticmethod
    def _read(state):
        ships = {(f[1], int(f[2]), int(f[3])) for f in state
                 if f[0] == 'ship'}
        shots = {(f[1], int(f[2]), int(f[3])) for f in state
                 if f[0] == 'shot'}
        control = [f[1] for f in state if f[0] == 'control']
        phase = [f[1] for f in state if f[0] == 'phase'][0]
        return ships, shots, (control[0] if control else None), phase

    @staticmethod
    def _other(p):
        return 'blue' if p == 'red' else 'red'

    def _sunk(self, state, p):
        ships, shots, _c, phase = self._read(state)
        return phase == 'play' and all((p, x, y) in shots
                                       for q, x, y in ships if q == p)

    def legal(self, state, role):
        ships, shots, control, phase = self._read(state)
        if phase == 'setup':
            out = [('place', '1', _num(y), 'h') for y in (1, 2, 3)]
            out += [('place', '2', _num(y), 'h') for y in (1, 2, 3)]
            out += [('place', _num(x), '1', 'v') for x in (1, 2, 3)]
            out += [('place', _num(x), '2', 'v') for x in (1, 2, 3)]
            return sorted(out)
        if role != control:
            return ['noop']
        q = self._other(role)
        return sorted(('shoot', _num(x), _num(y))
                      for x in (1, 2, 3) for y in (1, 2, 3)
                      if (q, x, y) not in shots)

    def terminal(self, state):
        return any(self._sunk(state, p) for p in self.roles)

    def goals(self, state):
        out = {}
        for p in self.roles:
            if self._sunk(state, p):
                out[p] = {0}
            elif self._sunk(state, self._other(p)):
                out[p] = {100}
            else:
                out[p] = {0}
        return out

    def next(self, state, moves):
        ships, shots, control, phase = self._read(state)
        if phase == 'setup':
            for p in self.roles:
                _m, x, y, d = moves[p]
                x, y = int(x), int(y)
                ships.add((p, x, y))
                ships.add((p, x + 1, y) if d == 'h' else (p, x, y + 1))
            control = 'red'
        else:
            _m, x, y = moves[control]
            shots.add((self._other(control), int(x), int(y)))
            control = self._other(control)
        return frozenset({('ship', p, _num(x), _num(y)) for p, x, y in ships}
                         | {('shot', p, _num(x), _num(y))
                            for p, x, y in shots}
                         | {('control', control), ('phase', 'play')})


class SnakesLadders(object):
    """Track 1-9, die 1-2 rolled by nature, ladder 3->6, snake 8->4,
    exact finish. No turn limit (#575)."""

    roles = ('amber', 'green', 'random')
    JUMP = {3: 6, 8: 4}

    def initial(self):
        return frozenset({('at', 'amber', '1'), ('at', 'green', '1'),
                          ('control', 'amber')})

    @staticmethod
    def _read(state):
        at = {f[1]: int(f[2]) for f in state if f[0] == 'at'}
        control = [f[1] for f in state if f[0] == 'control'][0]
        return at, control

    def legal(self, state, role):
        _a, control = self._read(state)
        if role == 'random':
            return [('roll', '1'), ('roll', '2')]
        return ['go'] if role == control else ['noop']

    def terminal(self, state):
        return 9 in self._read(state)[0].values()

    def goals(self, state):
        at, _c = self._read(state)
        home = {p for p, s in at.items() if s == 9}
        out = {'random': {0}}
        for p in ('amber', 'green'):
            out[p] = {100} if p in home else ({0} if home else set())
        return out

    def next(self, state, moves):
        at, control = self._read(state)
        at = dict(at)
        target = at[control] + int(moves['random'][1])
        if target <= 9:
            at[control] = self.JUMP.get(target, target)
        other = 'green' if control == 'amber' else 'amber'
        return frozenset({('at', p, _num(s)) for p, s in at.items()}
                         | {('control', other)})


class Domineering(object):
    """Domineering 4x4: upright covers (x,y),(x,y+1); across covers
    (x,y),(x+1,y); a player who cannot move loses."""

    roles = ('upright', 'across')

    def initial(self):
        return frozenset({('free', _num(x), _num(y))
                          for x in range(1, 5) for y in range(1, 5)}
                         | {('control', 'upright')})

    @staticmethod
    def _read(state):
        free = {(int(f[1]), int(f[2])) for f in state if f[0] == 'free'}
        control = [f[1] for f in state if f[0] == 'control'][0]
        return free, control

    @staticmethod
    def _covers(free, role):
        dx, dy = (0, 1) if role == 'upright' else (1, 0)
        return sorted((x, y) for x, y in free if (x + dx, y + dy) in free)

    def legal(self, state, role):
        free, control = self._read(state)
        if role != control:
            return ['noop']
        return sorted(('cover', _num(x), _num(y))
                      for x, y in self._covers(free, role))

    def terminal(self, state):
        free, control = self._read(state)
        return not self._covers(free, control)

    def goals(self, state):
        _f, control = self._read(state)
        other = 'across' if control == 'upright' else 'upright'
        return {control: {0}, other: {100}}

    def next(self, state, moves):
        free, control = self._read(state)
        _m, x, y = moves[control]
        x, y = int(x), int(y)
        dx, dy = (0, 1) if control == 'upright' else (1, 0)
        free = free - {(x, y), (x + dx, y + dy)}
        other = 'across' if control == 'upright' else 'upright'
        return frozenset({('free', _num(a), _num(b)) for a, b in free}
                         | {('control', other)})


SIMULATORS.update({
    'lightsout_3x3': LightsOut,
    'goofspiel_3': Goofspiel,
    'pentago_lite': PentagoLite,
    'battleship_mini': BattleshipMini,
    'snakesladders_mini': SnakesLadders,
    'domineering_4x4': Domineering,
})


class Skirmish(object):
    """Skirmish (lgref/identify/testgames/skirmish.gdl): a guard that
    steps one square in any direction and a lancer that slides along a
    row or column, each side; landing on an enemy captures it; taking
    the enemy guard wins. No turn limit (#575)."""

    roles = ('white', 'black')

    def initial(self):
        return frozenset({('at', 'white', 'guard', '1', '1'),
                          ('at', 'white', 'lancer', '2', '1'),
                          ('at', 'black', 'guard', '4', '4'),
                          ('at', 'black', 'lancer', '3', '4'),
                          ('control', 'white')})

    @staticmethod
    def _read(state):
        pieces = {(int(f[3]), int(f[4])): (f[1], f[2]) for f in state
                  if f[0] == 'at'}
        mover = next(f[1] for f in state if f[0] == 'control')
        return pieces, mover

    def _moves(self, pieces, p):
        out = []
        for (x, y), (owner, kind) in pieces.items():
            if owner != p:
                continue
            if kind == 'guard':
                targets = [(x + dx, y + dy) for dx in (-1, 0, 1)
                           for dy in (-1, 0, 1) if (dx, dy) != (0, 0)]
            else:
                targets = []
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    a, b = x + dx, y + dy
                    while 1 <= a <= 4 and 1 <= b <= 4:
                        targets.append((a, b))
                        if (a, b) in pieces:
                            break
                        a, b = a + dx, b + dy
            for a, b in targets:
                if 1 <= a <= 4 and 1 <= b <= 4 and \
                        pieces.get((a, b), (None,))[0] != p:
                    out.append(('move', kind, _num(x), _num(y), _num(a),
                                _num(b)))
        return sorted(out)

    def legal(self, state, role):
        pieces, mover = self._read(state)
        return self._moves(pieces, role) if role == mover else ['noop']

    def _guardless(self, state):
        pieces, _m = self._read(state)
        return {p for p in self.roles
                if (p, 'guard') not in pieces.values()}

    def terminal(self, state):
        return bool(self._guardless(state))

    def goals(self, state):
        lost = self._guardless(state)
        # the loser's 0 (#603, the #579 fix)
        return {p: ({100} if (set(self.roles) - {p}) & lost
                    else {0} if p in lost else set())
                for p in self.roles}

    def next(self, state, moves):
        pieces, mover = self._read(state)
        _m, kind, x, y, a, b = moves[mover]
        pieces = dict(pieces)
        del pieces[(int(x), int(y))]
        pieces[(int(a), int(b))] = (mover, kind)
        other = 'black' if mover == 'white' else 'white'
        return frozenset({('at', o, k, _num(p), _num(q))
                          for (p, q), (o, k) in pieces.items()}
                         | {('control', other)})


SIMULATORS['skirmish'] = Skirmish


# ---- relatives of dev games, development since 2026-12-14 (#559) ----------

class BreakthroughMini(object):
    """3x4 Breakthrough (lgref/identify/testgames/breakthrough.gdl): one
    home row each side; a pawn ADVANCES straight onto an empty square or
    CAPTURES diagonally onto an enemy (never diagonally onto an empty
    square). The far row wins; a player to move with no move loses. As
    written, the loser has no goal value: only the winner's 100 is
    stated."""

    roles = ('white', 'black')
    COLUMNS, ROWS = 3, 4

    def initial(self):
        facts = {('control', 'white')}
        for c in range(1, self.COLUMNS + 1):
            for r in range(1, self.ROWS + 1):
                who = 'white' if r == 1 else 'black' if r == self.ROWS else 'e'
                facts.add(('cell', str(c), str(r), who))
        return frozenset(facts)

    @staticmethod
    def _read(state):
        board = {(int(f[1]), int(f[2])): f[3] for f in state
                 if f[0] == 'cell'}
        mover = next(f[1] for f in state if f[0] == 'control')
        return board, mover

    def _moves(self, board, player):
        dy = 1 if player == 'white' else -1
        enemy = 'black' if player == 'white' else 'white'
        out = []
        for (c, r), who in sorted(board.items()):
            if who != player or not 1 <= r + dy <= self.ROWS:
                continue
            if board.get((c, r + dy)) == 'e':
                out.append(('advance', str(c), str(r), str(r + dy)))
            for d in (c - 1, c + 1):
                if board.get((d, r + dy)) == enemy:
                    out.append(('capture', str(c), str(r), str(d),
                                str(r + dy)))
        return out

    def _arrived(self, board):
        return {who for (c, r), who in board.items()
                if (who, r) in (('white', self.ROWS), ('black', 1))}

    def legal(self, state, role):
        board, mover = self._read(state)
        return sorted(self._moves(board, role)) if role == mover \
            else ['noop']

    def _blocked(self, board, mover):
        return not self._moves(board, mover)

    def terminal(self, state):
        board, mover = self._read(state)
        return bool(self._arrived(board)) or self._blocked(board, mover)

    def goals(self, state):
        board, mover = self._read(state)
        arrived = self._arrived(board)
        out = {}
        for role in self.roles:
            other = 'black' if role == 'white' else 'white'
            won = role in arrived or (other == mover and
                                      self._blocked(board, mover))
            # the loser's 0 (#603, the #579 fix)
            lost = other in arrived or (role == mover and
                                        self._blocked(board, mover))
            out[role] = {100} if won else ({0} if lost else set())
        return out

    def next(self, state, moves):
        board, mover = self._read(state)
        move = moves[mover]
        c, r = int(move[1]), int(move[2])
        dest = (c, int(move[3])) if move[0] == 'advance' else \
            (int(move[3]), int(move[4]))
        board = dict(board)
        board[(c, r)] = 'e'
        board[dest] = mover
        other = 'black' if mover == 'white' else 'white'
        return frozenset({('cell', str(a), str(b), w)
                          for (a, b), w in board.items()}
                         | {('control', other)})


class KriegMNK(object):
    """Kriegspiel m,n,k on an n x n grid, k in a line wins
    (kriegtictactoe: 3,3,3; kriegmnk_5_5_4). A player names a cell not
    their own and not found taken before; a blank cell gets their mark,
    an opponent's cell is recorded as tried; the turn passes either way.
    A line of k ends and wins (100/0); a full grid without one is a draw
    (50 each). Percepts are not compared."""

    roles = ('xplayer', 'oplayer')
    SYMBOL = {'xplayer': 'x', 'oplayer': 'o'}

    def __init__(self, n=3, k=3):
        self.n, self.k = n, k
        cells = [(m, c) for m in range(1, n + 1) for c in range(1, n + 1)]
        self.lines = []
        for m, c in cells:
            for dm, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
                run = [(m + i * dm, c + i * dc) for i in range(k)]
                if all(1 <= a <= n and 1 <= b <= n for a, b in run):
                    self.lines.append(run)

    def initial(self):
        return frozenset({('cell', str(m), str(c), 'b')
                          for m in range(1, self.n + 1)
                          for c in range(1, self.n + 1)}
                         | {('control', 'xplayer')})

    @staticmethod
    def _read(state):
        grid = {(int(f[1]), int(f[2])): f[3] for f in state
                if f[0] == 'cell'}
        tried = {(f[1], int(f[2]), int(f[3])) for f in state
                 if f[0] == 'tried'}
        mover = next(f[1] for f in state if f[0] == 'control')
        return grid, tried, mover

    def _line(self, grid, mark):
        return any(all(grid.get(p) == mark for p in run)
                   for run in self.lines)

    def legal(self, state, role):
        grid, tried, mover = self._read(state)
        if role != mover:
            return ['noop']
        mine = self.SYMBOL[role]
        return sorted(('mark', str(m), str(c))
                      for (m, c), w in grid.items()
                      if w != mine and (role, m, c) not in tried)

    def terminal(self, state):
        grid, _t, _m = self._read(state)
        return (self._line(grid, 'x') or self._line(grid, 'o')
                or 'b' not in grid.values())

    def goals(self, state):
        grid, _t, _m = self._read(state)
        x, o = self._line(grid, 'x'), self._line(grid, 'o')
        out = {}
        for role, mine, theirs in (('xplayer', x, o), ('oplayer', o, x)):
            values = set()
            if mine:
                values.add(100)
            if theirs:
                values.add(0)
            if not mine and not theirs:
                values.add(50)
            out[role] = values
        return out

    def next(self, state, moves):
        grid, tried, mover = self._read(state)
        _mark, m, c = moves[mover]
        m, c = int(m), int(c)
        grid = dict(grid)
        if grid[(m, c)] == 'b':
            grid[(m, c)] = self.SYMBOL[mover]
        else:
            tried.add((mover, m, c))
        other = 'oplayer' if mover == 'xplayer' else 'xplayer'
        return frozenset({('cell', str(a), str(b), w)
                          for (a, b), w in grid.items()}
                         | {('tried', p, str(a), str(b))
                            for p, a, b in tried}
                         | {('control', other)})


SIMULATORS.update({
    'breakthrough': BreakthroughMini,
    'kriegtictactoe': lambda: KriegMNK(3, 3),
    'kriegmnk_5_5_4': lambda: KriegMNK(5, 4),
})


# ---- held-out games, second batch (2026-12-14, #560): never grouped
# before V2.3's freeze ------------------------------------------------------

class MastermindMini(object):
    """A secret two-peg code in three colours; three guesses, each
    answered by black (right place) and white (right colour, wrong
    place) pegs."""

    roles = ('coder', 'breaker')
    COLOURS = ('red', 'green', 'blue')

    def initial(self):
        return frozenset({('phase', 'setting')})

    @staticmethod
    def _get(state, name):
        return [f for f in state if f[0] == name]

    @staticmethod
    def score(guess, code):
        blacks = sum(1 for g, c in zip(guess, code) if g == c)
        left_g = [g for g, c in zip(guess, code) if g != c]
        left_c = [c for g, c in zip(guess, code) if g != c]
        whites = 0
        for g in left_g:
            if g in left_c:
                left_c.remove(g)
                whites += 1
        return blacks, whites

    def legal(self, state, role):
        phase = self._get(state, 'phase')[0][1]
        mover = 'coder' if phase == 'setting' else 'breaker'
        if role != mover:
            return ['noop']
        name = 'set' if phase == 'setting' else 'guess'
        return sorted((name, x, y) for x in self.COLOURS
                      for y in self.COLOURS)

    def _broken(self, state):
        return any(f[2] == '2' for f in self._get(state, 'pegs'))

    def terminal(self, state):
        return self._broken(state) or ('guesses', '3') in state

    def goals(self, state):
        won = self._broken(state)
        return {'breaker': {100 if won else 0},
                'coder': {0 if won else 100}}

    def next(self, state, moves):
        phase = self._get(state, 'phase')[0][1]
        if phase == 'setting':
            _s, x, y = moves['coder']
            return frozenset({('code', x, y), ('phase', 'guessing'),
                              ('guesses', '0')})
        out = {f for f in state if f[0] in ('code', 'phase', 'row', 'pegs')}
        n = int(self._get(state, 'guesses')[0][1]) + 1
        _g, x, y = moves['breaker']
        code = self._get(state, 'code')[0][1:]
        b, w = self.score((x, y), code)
        out |= {('guesses', str(n)), ('row', str(n), x, y),
                ('pegs', str(n), str(b), str(w))}
        return frozenset(out)


class Pig(object):
    """Pig with a three-sided die: roll or hold; a 1 busts the turn's
    total; score plus turn total of 8 or more wins at once."""

    roles = ('red', 'blue', 'random')
    TARGET = 8

    def initial(self):
        return frozenset({('control', 'red'), ('score', 'red', '0'),
                          ('score', 'blue', '0'), ('pot', '0')})

    @staticmethod
    def _read(state):
        score = {f[1]: int(f[2]) for f in state if f[0] == 'score'}
        pots = [int(f[1]) for f in state if f[0] == 'pot']
        # A state with no turn total is not one of this game's: read it
        # as an impossible total, so the comparison reports it.
        pot = pots[0] if pots else -100
        mover = [f[1] for f in state if f[0] == 'control'][0]
        return score, pot, mover, ('rolling',) in state

    def _winner(self, state):
        score, pot, mover, _r = self._read(state)
        return mover if score[mover] + pot >= self.TARGET else None

    def legal(self, state, role):
        _s, pot, mover, rolling = self._read(state)
        if role == 'random':
            return [('throw', str(n)) for n in (1, 2, 3)] if rolling \
                else ['noop']
        if role != mover or rolling:
            return ['noop']
        return ['hold', 'roll'] if pot else ['roll']

    def terminal(self, state):
        return self._winner(state) is not None

    def goals(self, state):
        w = self._winner(state)
        return {'red': {100 if w == 'red' else 0},
                'blue': {100 if w == 'blue' else 0}, 'random': {0}}

    def next(self, state, moves):
        score, pot, mover, rolling = self._read(state)
        other = 'blue' if mover == 'red' else 'red'
        rolling_next = False
        if rolling:
            n = int(moves['random'][1])
            if n == 1:
                pot, mover = 0, other
            else:
                pot += n
        elif moves[mover] == 'roll':
            rolling_next = True
        else:
            score[mover] += pot
            pot, mover = 0, other
        out = {('score', p, str(v)) for p, v in score.items()}
        out |= {('pot', str(pot)), ('control', mover)}
        if rolling_next:
            out.add(('rolling',))
        return frozenset(out)


class LiarsDice(object):
    """One three-sided die each, hidden; rising bids "at least Q dice
    show F" on both dice; a called bid is settled by counting."""

    roles = ('left', 'right', 'random')

    def initial(self):
        return frozenset({('rolling',)})

    @staticmethod
    def _read(state):
        dice = {f[1]: int(f[2]) for f in state if f[0] == 'die'}
        last = [(int(f[1]), int(f[2]), f[3]) for f in state
                if f[0] == 'last']
        control = [f[1] for f in state if f[0] == 'control']
        called = [f[1] for f in state if f[0] == 'called']
        return (dice, last[0] if last else None,
                control[0] if control else None, called)

    @staticmethod
    def _other(p):
        return 'right' if p == 'left' else 'left'

    def legal(self, state, role):
        dice, last, control, _c = self._read(state)
        if ('rolling',) in state:
            if role == 'random':
                return sorted(('roll', str(a), str(b))
                              for a in (1, 2, 3) for b in (1, 2, 3))
            return ['noop']
        if role != control:
            return ['noop']
        rank = (last[0] - 1) * 3 + last[1] if last else 0
        out = [('bid', str(q), str(f)) for q in (1, 2) for f in (1, 2, 3)
               if (q - 1) * 3 + f > rank]
        if last:
            out.append('call')
        return sorted(out, key=repr)

    def terminal(self, state):
        return bool(self._read(state)[3])

    def goals(self, state):
        dice, last, _c, called = self._read(state)
        out = {'random': {0}, 'left': {0}, 'right': {0}}
        if called:
            q, f, bidder = last
            honest = sum(1 for v in dice.values() if v == f) >= q
            winner = bidder if honest else called[0]
            out[winner] = {100}
        return out

    def next(self, state, moves):
        dice, last, control, _c = self._read(state)
        if ('rolling',) in state:
            _r, a, b = moves['random']
            return frozenset({('die', 'left', a), ('die', 'right', b),
                              ('control', 'left')})
        out = {('die', p, str(v)) for p, v in dice.items()}
        move = moves[control]
        if move == 'call':
            out.add(('called', control))
        else:
            last = (int(move[1]), int(move[2]), control)
        if last:
            out.add(('last', str(last[0]), str(last[1]), last[2]))
        out.add(('control', self._other(control)))
        return frozenset(out)


class KonaneMini(object):
    """Konane on a 4x4 checkerboard: two opening removals, then single
    orthogonal jumping captures; no move loses."""

    roles = ('black', 'white')
    N = 4
    OPENING = ((1, 1), (4, 4), (2, 2), (3, 3))
    STEPS = ((1, 0), (-1, 0), (0, 1), (0, -1))

    def initial(self):
        facts = {('control', 'black'), ('phase', 'first')}
        for x in range(1, self.N + 1):
            for y in range(1, self.N + 1):
                facts.add(('cell', str(x), str(y),
                           'black' if (x + y) % 2 == 0 else 'white'))
        return frozenset(facts)

    @staticmethod
    def _read(state):
        board = {(int(f[1]), int(f[2])): f[3] for f in state
                 if f[0] == 'cell'}
        control = [f[1] for f in state if f[0] == 'control'][0]
        phase = [f[1] for f in state if f[0] == 'phase'][0]
        return board, control, phase

    @staticmethod
    def _other(p):
        return 'white' if p == 'black' else 'black'

    def _jumps(self, board, p):
        out = []
        for (x, y), c in board.items():
            if c != p:
                continue
            for dx, dy in self.STEPS:
                over, to = (x + dx, y + dy), (x + 2 * dx, y + 2 * dy)
                if board.get(over) == self._other(p) and \
                        board.get(to) == 'empty':
                    out.append(('jump', str(x), str(y), str(to[0]),
                                str(to[1])))
        return out

    def legal(self, state, role):
        board, control, phase = self._read(state)
        if role != control:
            return ['noop']
        if phase == 'first':
            return sorted(('remove', str(x), str(y)) for x, y in self.OPENING)
        if phase == 'second':
            out = set()
            for (x, y), c in board.items():
                if c == 'white' and any(
                        board.get((x + dx, y + dy)) == 'empty'
                        for dx, dy in self.STEPS):
                    out.add(('remove', str(x), str(y)))
            return sorted(out)
        return sorted(self._jumps(board, role))

    def _stuck(self, state):
        board, control, phase = self._read(state)
        return phase == 'play' and not self._jumps(board, control)

    def terminal(self, state):
        return self._stuck(state)

    def goals(self, state):
        _b, control, _p = self._read(state)
        if self._stuck(state):
            return {control: {0}, self._other(control): {100}}
        return {'black': {50}, 'white': {50}}

    def next(self, state, moves):
        board, control, phase = self._read(state)
        move = moves[control]
        board = dict(board)
        if move[0] == 'remove':
            board[(int(move[1]), int(move[2]))] = 'empty'
        else:
            x, y, x3, y3 = (int(v) for v in move[1:])
            board[(x, y)] = 'empty'
            board[((x + x3) // 2, (y + y3) // 2)] = 'empty'
            board[(x3, y3)] = control
        phase = {'first': 'second', 'second': 'play'}.get(phase, 'play')
        return frozenset({('cell', str(a), str(b), c)
                          for (a, b), c in board.items()}
                         | {('control', self._other(control)),
                            ('phase', phase)})


class AtariGo(object):
    """Atari Go on 3x3: place stones; the game ends when a group has no
    liberty; capturing wins, filling one's own last liberty loses."""

    roles = ('black', 'white')
    N = 3

    def initial(self):
        return frozenset({('cell', str(x), str(y), 'empty')
                          for x in range(1, self.N + 1)
                          for y in range(1, self.N + 1)}
                         | {('control', 'black')})

    @staticmethod
    def _read(state):
        board = {(int(f[1]), int(f[2])): f[3] for f in state
                 if f[0] == 'cell'}
        control = [f[1] for f in state if f[0] == 'control'][0]
        return board, control

    @staticmethod
    def _other(p):
        return 'white' if p == 'black' else 'black'

    def _dead_colours(self, board):
        """Colours with a group that has no liberty (flood fill)."""
        dead, seen = set(), set()
        for start, colour in board.items():
            if colour == 'empty' or start in seen:
                continue
            group, stack, free = {start}, [start], False
            while stack:
                x, y = stack.pop()
                for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if board.get(n) == 'empty':
                        free = True
                    elif board.get(n) == colour and n not in group:
                        group.add(n)
                        stack.append(n)
            seen |= group
            if not free:
                dead.add(colour)
        return dead

    def legal(self, state, role):
        board, control = self._read(state)
        if role != control:
            return ['noop']
        return sorted(('place', str(x), str(y))
                      for (x, y), c in board.items() if c == 'empty')

    def terminal(self, state):
        return bool(self._dead_colours(self._read(state)[0]))

    def goals(self, state):
        board, control = self._read(state)
        dead = self._dead_colours(board)
        mover = self._other(control)
        if control in dead:            # the mover captured
            return {mover: {100}, control: {0}}
        if mover in dead:              # the mover's own group died
            return {mover: {0}, control: {100}}
        return {'black': {50}, 'white': {50}}

    def next(self, state, moves):
        board, control = self._read(state)
        _p, x, y = moves[control]
        board = dict(board)
        board[(int(x), int(y))] = control
        return frozenset({('cell', str(a), str(b), c)
                          for (a, b), c in board.items()}
                         | {('control', self._other(control))})


class PropertyMini(object):
    """The property-trading game of property_mini.gdl's header: fourteen
    squares, three colour sets, two stations, houses, mortgages, tax and
    toll, four chance cards, jail with bail; no salary, so it ends by
    bankruptcy alone."""

    roles = ('red', 'blue', 'random')
    START = 8
    STREETS = {1: 'elm', 3: 'oak', 7: 'pine', 9: 'cedar', 11: 'birch',
               13: 'maple'}
    STATIONS = {4: 'north', 8: 'south'}
    PRICE = {'elm': 2, 'oak': 2, 'pine': 3, 'cedar': 3, 'birch': 4,
             'maple': 4, 'north': 2, 'south': 2}
    PARTNER = {'elm': 'oak', 'oak': 'elm', 'pine': 'cedar',
               'cedar': 'pine', 'birch': 'maple', 'maple': 'birch'}
    RENT = {'elm': (1, 2, 4), 'oak': (1, 2, 4), 'pine': (1, 3, 5),
            'cedar': (1, 3, 5), 'birch': (2, 4, 6), 'maple': (2, 4, 6)}
    CARDS = ('fine', 'jail', 'repairs', 'birthday')

    def initial(self):
        return frozenset({('control', 'red'), ('phase', 'roll'),
                          ('at', 'red', '0'), ('at', 'blue', '0'),
                          ('cash', 'red', str(self.START)),
                          ('cash', 'blue', str(self.START))})

    @staticmethod
    def _other(p):
        return 'blue' if p == 'red' else 'red'

    def _read(self, state):
        s = {'cash': {}, 'at': {}, 'owns': {}, 'house': set(),
             'jailed': set(), 'bankrupt': set(), 'mortgaged': set()}
        for f in state:
            if f[0] == 'cash':
                s['cash'][f[1]] = int(f[2])
            elif f[0] == 'at':
                s['at'][f[1]] = int(f[2])
            elif f[0] == 'owns':
                s['owns'][f[2]] = f[1]
            elif f[0] in ('house', 'jailed', 'bankrupt', 'mortgaged'):
                s[f[0]].add(f[1])
            elif f[0] in ('control', 'phase'):
                s[f[0]] = f[1]
        return s

    def _full(self, s, p, prop):
        return (prop in self.PARTNER and s['owns'].get(prop) == p and
                s['owns'].get(self.PARTNER[prop]) == p)

    def _dues(self, s, prop):
        owner = s['owns'][prop]
        if prop in self.RENT:
            plain, whole, house = self.RENT[prop]
            if prop in s['house']:
                return house
            return whole if self._full(s, owner, prop) else plain
        both = all(s['owns'].get(x) == owner for x in ('north', 'south'))
        return 3 if both else 1

    def legal(self, state, role):
        s = self._read(state)
        p = s['control']
        if role == 'random':
            if s['phase'] == 'roll':
                return [('throw', str(n)) for n in (1, 2, 3)]
            if s['at'][p] == 2:
                return [('draw_card', k) for k in self.CARDS]
            return ['noop']
        if role != p:
            return ['noop']
        cash = s['cash'][p]
        if s['phase'] == 'roll':
            if p in s['jailed']:
                return ['wait'] + (['bail'] if cash >= 1 else [])
            out = ['roll']
            for prop, owner in s['owns'].items():
                if owner != p:
                    continue
                if (self._full(s, p, prop) and prop not in s['house']
                        and prop not in s['mortgaged'] and cash >= 2):
                    out.append(('build', prop))
                if prop in s['house']:
                    out.append(('sell', prop))
                if prop not in s['mortgaged'] and prop not in s['house']:
                    out.append(('mortgage', prop))
                if prop in s['mortgaged'] and cash >= 2:
                    out.append(('redeem', prop))
            return sorted(out, key=repr)
        square = s['at'][p]
        prop = self.STREETS.get(square) or self.STATIONS.get(square)
        if prop:
            owner = s['owns'].get(prop)
            if owner is None:
                return (['buy'] if cash >= self.PRICE[prop] else []) + \
                    ['decline']
            if (owner == p or owner in s['jailed']
                    or prop in s['mortgaged']):
                return ['rest']
            return ['pay_rent']
        return {0: ['rest'], 6: ['rest'], 5: ['pay_tax'],
                12: ['pay_toll'], 2: ['draw'], 10: ['go_to_jail']}[square]

    def terminal(self, state):
        return any(f[0] == 'bankrupt' for f in state)

    def goals(self, state):
        bankrupt = {f[1] for f in state if f[0] == 'bankrupt'}
        out = {'random': {0}}
        for p in ('red', 'blue'):
            q = self._other(p)
            values = set()
            if p in bankrupt:
                values.add(0)
            if q in bankrupt:
                values.add(100)
            out[p] = values
        return out

    def next(self, state, moves):
        s = self._read(state)
        p = s['control']
        move = moves[p]
        delta = {}
        end_turn = False
        phase = s['phase']
        sent = False
        if move == 'roll':
            n = int(moves['random'][1])
            s['at'][p] = (s['at'][p] + n) % 14
            phase = 'land'
        elif move == 'wait':
            s['jailed'].discard(p)
            end_turn = True
        elif move == 'bail':
            s['jailed'].discard(p)
            delta[p] = -1
        elif move[0] == 'build':
            s['house'].add(move[1])
            delta[p] = -2
        elif move[0] == 'sell':
            s['house'].discard(move[1])
            delta[p] = 1
        elif move[0] == 'mortgage':
            s['mortgaged'].add(move[1])
            delta[p] = 1
        elif move[0] == 'redeem':
            s['mortgaged'].discard(move[1])
            delta[p] = -2
        else:
            end_turn = True
            square = s['at'][p]
            prop = self.STREETS.get(square) or self.STATIONS.get(square)
            if move == 'buy':
                s['owns'][prop] = p
                delta[p] = -self.PRICE[prop]
            elif move == 'pay_rent':
                r = self._dues(s, prop)
                delta[p], delta[s['owns'][prop]] = -r, r
            elif move == 'pay_tax':
                delta[p] = -2
            elif move == 'pay_toll':
                delta[p] = -3
            elif move == 'go_to_jail':
                sent = True
            elif move == 'draw':
                card = moves['random'][1]
                if card == 'fine':
                    delta[p] = -2
                elif card == 'jail':
                    sent = True
                elif card == 'repairs':
                    n = sum(1 for x in s['house'] if s['owns'].get(x) == p)
                    if n:
                        delta[p] = -n
                else:
                    delta[p], delta[self._other(p)] = 1, -1
        if sent:
            s['at'][p] = 6
            s['jailed'].add(p)
        for q, d in delta.items():
            if s['cash'][q] + d < 0:
                s['bankrupt'].add(q)
                del s['cash'][q]
            else:
                s['cash'][q] += d
        if end_turn:
            phase = 'roll'
            p = self._other(p)
        out = {('control', p), ('phase', phase)}
        out |= {('cash', q, str(v)) for q, v in s['cash'].items()}
        out |= {('at', q, str(v)) for q, v in s['at'].items()}
        out |= {('owns', q, x) for x, q in s['owns'].items()}
        out |= {(k, x) for k in ('house', 'jailed', 'bankrupt', 'mortgaged')
                for x in s[k]}
        return frozenset(out)


SIMULATORS.update({
    'mastermind_mini': MastermindMini,
    'pig_dice': Pig,
    'liarsdice_mini': LiarsDice,
    'konane_mini': KonaneMini,
    'atarigo_3x3': AtariGo,
    'property_mini': PropertyMini,
})


# ---- test games added after the V1-V2.2 freezes (batch 3, 2026-12-15,
# #588) ----------------------------------------------------------------------

class Checkers8(object):
    """English draughts on 8x8: men forward, kings both ways, forced
    capture, multiple jumps with the same piece (one jump per ply), a
    crowning ends the move; no move loses; a third repetition draws."""

    roles = ('black', 'white')
    OTHER = {'black': 'white', 'white': 'black'}
    FWD = {'black': 1, 'white': -1}
    FAR = {'black': 8, 'white': 1}
    CODE = {('black', 'man'): 'bm', ('black', 'king'): 'bk',
            ('white', 'man'): 'wm', ('white', 'king'): 'wk'}

    def initial(self):
        facts = {('control', 'black')}
        for y in range(1, 9):
            for x in range(1, 9):
                if (x + y) % 2 == 1 and y <= 3:
                    facts.add(('at', 'black', 'man', _num(x), _num(y)))
                elif (x + y) % 2 == 1 and y >= 6:
                    facts.add(('at', 'white', 'man', _num(x), _num(y)))
        return frozenset(facts)

    def _read(self, state):
        board = {(int(f[3]), int(f[4])): (f[1], f[2]) for f in state
                 if f[0] == 'at'}
        control = [f[1] for f in state if f[0] == 'control'][0]
        chain = [(int(f[1]), int(f[2])) for f in state if f[0] == 'chain']
        seen = {f[1]: int(f[2]) for f in state if f[0] == 'seen'}
        return board, control, chain[0] if chain else None, seen

    def _dirs(self, p, kind):
        dys = (self.FWD[p],) if kind == 'man' else (1, -1)
        return [(dx, dy) for dx in (1, -1) for dy in dys]

    @staticmethod
    def _on(x, y):
        return 1 <= x <= 8 and 1 <= y <= 8

    def _jumps_from(self, board, p, x, y):
        kind = board[(x, y)][1]
        out = []
        for dx, dy in self._dirs(p, kind):
            over, to = (x + dx, y + dy), (x + 2 * dx, y + 2 * dy)
            if self._on(*to) and board.get(over, (None,))[0] == \
                    self.OTHER[p] and to not in board:
                out.append(('jump', _num(x), _num(y), _num(to[0]),
                            _num(to[1])))
        return out

    def _moves(self, board, p, chain):
        if chain:
            return self._jumps_from(board, p, *chain)
        jumps = [m for (x, y), (q, _k) in board.items() if q == p
                 for m in self._jumps_from(board, p, x, y)]
        if jumps:
            return jumps
        out = []
        for (x, y), (q, k) in board.items():
            if q != p:
                continue
            for dx, dy in self._dirs(p, k):
                to = (x + dx, y + dy)
                if self._on(*to) and to not in board:
                    out.append(('step', _num(x), _num(y), _num(to[0]),
                                _num(to[1])))
        return out

    def _position(self, board, control, chain):
        rows = []
        for y in range(1, 9):
            rows.append(('r',) + tuple(
                self.CODE[board[(x, y)]] if (x, y) in board else 'e'
                for x in range(1, 9) if (x + y) % 2 == 1))
        where = ('c', _num(chain[0]), _num(chain[1])) if chain else 'none'
        return ('pos',) + tuple(rows) + (control, where)

    def legal(self, state, role):
        board, control, chain, _s = self._read(state)
        if role != control:
            return ['noop']
        return sorted(self._moves(board, role, chain))

    def _stuck(self, state):
        board, control, chain, _s = self._read(state)
        return not self._moves(board, control, chain)

    def _repeated(self, state):
        board, control, chain, seen = self._read(state)
        return seen.get(self._position(board, control, chain)) == 2

    def terminal(self, state):
        return self._stuck(state) or self._repeated(state)

    def goals(self, state):
        board, control, _c, _s = self._read(state)
        if self._stuck(state):
            return {control: {0}, self.OTHER[control]: {100}}
        return {'black': {50}, 'white': {50}}

    def next(self, state, moves):
        board, control, chain, seen = self._read(state)
        move = moves[control]
        x, y, a, b = (int(v) for v in move[1:])
        p, kind = board[(x, y)]
        irreversible = move[0] == 'jump' or kind == 'man'
        here = self._position(board, control, chain)
        seen = {} if irreversible else dict(seen)
        if not irreversible:
            seen[here] = seen.get(here, 0) + 1
        board = dict(board)
        del board[(x, y)]
        crowned = kind == 'man' and b == self.FAR[p]
        board[(a, b)] = (p, 'king' if crowned else kind)
        nxt = None
        if move[0] == 'jump':
            del board[((x + a) // 2, (y + b) // 2)]
            if not crowned and self._jumps_from(board, p, a, b):
                nxt = (a, b)
        facts = {('control', control if nxt else self.OTHER[control])}
        if nxt:
            facts.add(('chain', _num(a), _num(b)))
        facts |= {('at', q, k, _num(i), _num(j))
                  for (i, j), (q, k) in board.items()}
        facts |= {('seen', s, _num(n)) for s, n in seen.items()}
        return frozenset(facts)


class HoldemMini(object):
    """A small hold'em: eight cards (ranks 1-4, two suits), antes of 1,
    three betting rounds (bets 2, 4, 4; one bet and two raises at most),
    two public cards; a pair with a public card beats no pair."""

    roles = ('player1', 'player2', 'random')
    PLAYERS = ('player1', 'player2')
    OTHER = {'player1': 'player2', 'player2': 'player1'}
    CARDS = tuple('c{}{}'.format(r, s) for r in range(1, 5) for s in 'ab')
    SIZE = {1: 2, 2: 4, 3: 4}

    def initial(self):
        return frozenset({('dealing',), ('stake', '1')})

    def _read(self, state):
        s = {'holds': {}, 'board': set()}
        for f in state:
            if f[0] == 'holds':
                s['holds'][f[1]] = f[2]
            elif f[0] == 'board':
                s['board'].add(f[1])
            elif len(f) == 1:
                s[f[0]] = True
            elif f[0] in ('stake', 'round', 'bets'):
                s[f[0]] = int(f[1])
            elif f[0] in ('control', 'bet_by'):
                s[f[0]] = f[1]
            elif f[0] == 'showdown':
                s['showdown'] = int(f[1])
            elif f[0] == 'folded':
                s['folded'] = (f[1], int(f[2]))
        return s

    def legal(self, state, role):
        s = self._read(state)
        if role == 'random':
            if s.get('dealing'):
                return sorted(('deal', c, d) for c in self.CARDS
                              for d in self.CARDS if c != d)
            if s.get('revealing'):
                used = set(s['holds'].values()) | s['board']
                return sorted(('reveal', c) for c in self.CARDS
                              if c not in used)
            return ['noop']
        if s.get('control') != role:
            return ['noop']
        if s.get('bet_by') == self.OTHER[role]:
            out = ['call', 'fold']
            if s['bets'] < 3:
                out.append('raise')
            return sorted(out)
        return ['bet', 'check']

    def terminal(self, state):
        s = self._read(state)
        return 'showdown' in s or 'folded' in s

    def _rank(self, card):
        return int(card[1])

    def _value(self, s, p):
        mine = self._rank(s['holds'][p])
        pair = any(self._rank(b) == mine for b in s['board'])
        return (1 if pair else 0, mine)

    def goals(self, state):
        s = self._read(state)
        if 'folded' in s:
            loser, x = s['folded']
            return {loser: {50 - x}, self.OTHER[loser]: {50 + x},
                    'random': {0}}
        x = s['showdown']
        a, b = self._value(s, 'player1'), self._value(s, 'player2')
        if a == b:
            return {'player1': {50}, 'player2': {50}, 'random': {0}}
        w = 'player1' if a > b else 'player2'
        return {w: {50 + x}, self.OTHER[w]: {50 - x}, 'random': {0}}

    def next(self, state, moves):
        s = self._read(state)
        facts = {('holds', p, c) for p, c in s['holds'].items()}
        facts |= {('board', c) for c in s['board']}
        if s.get('dealing'):
            _d, c, d = moves['random']
            return frozenset({('holds', 'player1', c), ('holds', 'player2', d),
                              ('round', '1'), ('control', 'player1'),
                              ('bets', '0'), ('stake', '1')})
        if s.get('revealing'):
            facts.add(('board', moves['random'][1]))
            facts |= {('round', _num(s['round'] + 1)),
                      ('control', 'player1'), ('bets', '0'),
                      ('stake', _num(s['stake']))}
            return frozenset(facts)
        p = s['control']
        move = moves[p]
        rnd, stake, bets = s['round'], s['stake'], s['bets']
        size = self.SIZE[rnd]
        if move == 'fold':
            facts.add(('folded', p, _num(stake + (bets - 1) * size)))
            facts |= {('round', _num(rnd)), ('stake', _num(stake))}
            return frozenset(facts)
        ends = move == 'call' or (move == 'check' and p == 'player2')
        if move == 'call':
            stake += bets * size
        facts.add(('stake', _num(stake)))
        facts.add(('round', _num(rnd)))
        if ends:
            if rnd == 3:
                facts.add(('showdown', _num(stake)))
            else:
                facts.add(('revealing',))
            return frozenset(facts)
        facts.add(('control', self.OTHER[p]))
        if move == 'check':
            facts.add(('bets', '0'))
        elif move == 'bet':
            facts |= {('bets', '1'), ('bet_by', p)}
        else:
            facts |= {('bets', _num(bets + 1)), ('bet_by', p)}
        return frozenset(facts)


SIMULATORS.update({
    'checkers_8x8': Checkers8,
    'holdem_mini': HoldemMini,
})


# ---- held-out games, batch 3 (2026-12-15, #584): never grouped before
# V2.3's freeze -------------------------------------------------------------

class GoFive(object):
    """Go on 5x5: captures, no suicide, simple ko, two passes end, area
    scoring without komi; a third occurrence of a position draws."""

    roles = ('black', 'white')
    N = 5
    OTHER = {'black': 'white', 'white': 'black'}
    POINTS = tuple((x, y) for y in range(1, 6) for x in range(1, 6))

    def initial(self):
        return frozenset({('cell', _num(x), _num(y), 'empty')
                          for x, y in self.POINTS} | {('control', 'black')})

    def _read(self, state):
        board = {(int(f[1]), int(f[2])): f[3] for f in state
                 if f[0] == 'cell'}
        control = [f[1] for f in state if f[0] == 'control'][0]
        ko = {(int(f[1]), int(f[2])) for f in state if f[0] == 'ko'}
        seen = {f[1]: int(f[2]) for f in state if f[0] == 'seen'}
        return board, control, ko, seen

    def _near(self, x, y):
        return [(a, b) for a, b in ((x + 1, y), (x - 1, y), (x, y + 1),
                                    (x, y - 1))
                if 1 <= a <= self.N and 1 <= b <= self.N]

    def _group(self, board, x, y):
        colour, group, todo = board[(x, y)], {(x, y)}, [(x, y)]
        while todo:
            for n in self._near(*todo.pop()):
                if board[n] == colour and n not in group:
                    group.add(n)
                    todo.append(n)
        return group

    def _liberties(self, board, group):
        return {n for p in group for n in self._near(*p)
                if board[n] == 'empty'}

    def _place(self, board, p, x, y):
        """(board after, stones removed) or None if suicide."""
        board = dict(board)
        board[(x, y)] = p
        removed = set()
        for n in self._near(x, y):
            if board[n] == self.OTHER[p]:
                g = self._group(board, *n)
                if not self._liberties(board, g):
                    removed |= g
        for s in removed:
            board[s] = 'empty'
        if not self._liberties(board, self._group(board, x, y)):
            return None
        return board, removed

    def _position(self, board, control):
        return ('pos',) + tuple(
            ('r',) + tuple(board[(x, y)] for x in range(1, 6))
            for y in range(1, 6)) + (control,)

    def legal(self, state, role):
        board, control, ko, _s = self._read(state)
        if role != control:
            return ['noop']
        out = ['pass']
        for (x, y), c in board.items():
            if c == 'empty' and (x, y) not in ko and \
                    self._place(board, role, x, y):
                out.append(('place', _num(x), _num(y)))
        return out

    def _repeated(self, state):
        board, control, _k, seen = self._read(state)
        return seen.get(self._position(board, control)) == 2

    def terminal(self, state):
        return ('passedtwice',) in state or self._repeated(state)

    def _area(self, board, p):
        n = sum(1 for c in board.values() if c == p)
        done = set()
        for pt, c in board.items():
            if c != 'empty' or pt in done:
                continue
            region, todo, touch = {pt}, [pt], set()
            while todo:
                for m in self._near(*todo.pop()):
                    if board[m] == 'empty':
                        if m not in region:
                            region.add(m)
                            todo.append(m)
                    else:
                        touch.add(board[m])
            done |= region
            if touch == {p}:
                n += len(region)
        return n

    def goals(self, state):
        board, _c, _k, _s = self._read(state)
        if self._repeated(state):
            return {'black': {50}, 'white': {50}}
        b, w = self._area(board, 'black'), self._area(board, 'white')
        if b == w:
            return {'black': {50}, 'white': {50}}
        return {'black': {100 if b > w else 0},
                'white': {100 if w > b else 0}}

    def next(self, state, moves):
        board, control, _ko, seen = self._read(state)
        seen = dict(seen)
        here = self._position(board, control)
        seen[here] = seen.get(here, 0) + 1
        move = moves[control]
        facts = {('control', self.OTHER[control])}
        if move == 'pass':
            facts.add(('passedtwice',) if ('passed',) in state
                      else ('passed',))
        else:
            x, y = int(move[1]), int(move[2])
            near = self._near(x, y)
            alone = all(board[n] == self.OTHER[control] for n in near)
            board, removed = self._place(board, control, x, y)
            if len(removed) == 1 and alone:
                (a, b), = removed
                facts.add(('ko', _num(a), _num(b)))
        facts |= {('cell', _num(x), _num(y), c) for (x, y), c in board.items()}
        facts |= {('seen', s, _num(n)) for s, n in seen.items()}
        return frozenset(facts)


class StrategoMini(object):
    """Stratego, a mini version: 4x4, a flag and soldiers of ranks 1-3 a
    side, a hidden simultaneous setup; the higher rank wins an attack,
    equal ranks both go; taking the flag or leaving the enemy unable to
    move wins; a third occurrence of a position draws."""

    roles = ('south', 'north')
    OTHER = {'south': 'north', 'north': 'south'}
    HOME = {'south': 1, 'north': 4}
    PIECES = ('flag', '1', '2', '3')
    SQUARES = tuple((x, y) for y in range(1, 5) for x in range(1, 5))

    def initial(self):
        return frozenset({('control', 'setup')})

    def _read(self, state):
        board = {(int(f[1]), int(f[2])): (f[3], f[4]) for f in state
                 if f[0] == 'at'}
        control = [f[1] for f in state if f[0] == 'control'][0]
        seen = {f[1]: int(f[2]) for f in state if f[0] == 'seen'}
        return board, control, seen

    def _moves(self, board, p):
        out = []
        for (x, y), (q, k) in board.items():
            if q != p or k == 'flag':
                continue
            for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 1 <= a <= 4 and 1 <= b <= 4 and \
                        board.get((a, b), (None,))[0] != p:
                    out.append(('move', _num(x), _num(y), _num(a), _num(b)))
        return out

    def _position(self, board, control):
        def code(s):
            return board[s][0][0] + board[s][1][0] if s in board else 'e'
        return ('pos',) + tuple(code(s) for s in self.SQUARES) + (control,)

    def legal(self, state, role):
        board, control, _s = self._read(state)
        if control == 'setup':
            import itertools
            return sorted(('arrange',) + perm
                          for perm in itertools.permutations(self.PIECES))
        if role != control:
            return ['noop']
        return sorted(self._moves(board, role))

    def _loser(self, state):
        board, control, _s = self._read(state)
        if control == 'setup':
            return None
        for p in self.roles:
            if (p, 'flag') not in board.values():
                return p
        if not self._moves(board, control):
            return control
        return None

    def _repeated(self, state):
        board, control, seen = self._read(state)
        return control != 'setup' and \
            seen.get(self._position(board, control)) == 2

    def terminal(self, state):
        return self._loser(state) is not None or self._repeated(state)

    def goals(self, state):
        loser = self._loser(state)
        if loser:
            return {loser: {0}, self.OTHER[loser]: {100}}
        return {p: {50} for p in self.roles}

    def next(self, state, moves):
        board, control, seen = self._read(state)
        seen = dict(seen)
        board = dict(board)
        if control == 'setup':
            for p in self.roles:
                for x, k in enumerate(moves[p][1:], 1):
                    board[(x, self.HOME[p])] = (p, k)
            control = 'north'          # so that south moves next
        else:
            here = self._position(board, control)
            seen[here] = seen.get(here, 0) + 1
            x, y, a, b = (int(v) for v in moves[control][1:])
            mover = board.pop((x, y))
            if (a, b) not in board:
                board[(a, b)] = mover
            else:
                k, j = mover[1], board[(a, b)][1]
                if j == 'flag' or k > j:
                    board[(a, b)] = mover
                elif k == j:
                    del board[(a, b)]
        facts = {('control', self.OTHER[control])}
        facts |= {('at', _num(x), _num(y), p, k)
                  for (x, y), (p, k) in board.items()}
        facts |= {('seen', s, _num(n)) for s, n in seen.items()}
        return frozenset(facts)


class ColonelBlottoMini(object):
    """Colonel Blotto, a mini version: three rounds, five troops over
    three battlefields at once; the most battlefields win a round, the
    most rounds win the game."""

    roles = ('red', 'blue')

    def initial(self):
        return frozenset({('round', '1'), ('won', 'red', '0'),
                          ('won', 'blue', '0')})

    def _read(self, state):
        won = {f[1]: int(f[2]) for f in state if f[0] == 'won'}
        rnd = [int(f[1]) for f in state if f[0] == 'round'][0]
        return won, rnd

    def legal(self, state, role):
        return [('allocate', _num(a), _num(b), _num(5 - a - b))
                for a in range(6) for b in range(6 - a)]

    def terminal(self, state):
        return self._read(state)[1] == 4

    def goals(self, state):
        won, _r = self._read(state)
        r, b = won['red'], won['blue']
        if r == b:
            return {'red': {50}, 'blue': {50}}
        return {'red': {100 if r > b else 0}, 'blue': {100 if b > r else 0}}

    def next(self, state, moves):
        won, rnd = self._read(state)
        red = [int(v) for v in moves['red'][1:]]
        blue = [int(v) for v in moves['blue'][1:]]
        fr = sum(1 for a, b in zip(red, blue) if a > b)
        fb = sum(1 for a, b in zip(red, blue) if b > a)
        won = dict(won)
        if fr > fb:
            won['red'] += 1
        elif fb > fr:
            won['blue'] += 1
        return frozenset({('round', _num(rnd + 1))}
                         | {('won', p, _num(n)) for p, n in won.items()})


class DominoesDouble3(object):
    """The draw game with a double-three set: three tiles each, four in
    the boneyard; match an open end; draw until able or the boneyard is
    empty, then pass; first out wins; a blocked game goes to fewer pips."""

    roles = ('north', 'south', 'random')
    PLAYERS = ('north', 'south')
    OTHER = {'north': 'south', 'south': 'north'}
    TILES = tuple((a, b) for a in range(4) for b in range(a, 4))
    DEAL = {6: 'north', 5: 'south', 4: 'north', 3: 'south', 2: 'north',
            1: 'south'}

    def initial(self):
        return frozenset({('yard', _num(a), _num(b)) for a, b in self.TILES}
                         | {('todeal', '6')})

    def _read(self, state):
        hands = {p: set() for p in self.PLAYERS}
        yard = set()
        ends, todeal, control = None, 0, None
        for f in state:
            if f[0] == 'hand':
                hands[f[1]].add((int(f[2]), int(f[3])))
            elif f[0] == 'yard':
                yard.add((int(f[1]), int(f[2])))
            elif f[0] == 'ends':
                ends = (int(f[1]), int(f[2]))
            elif f[0] == 'todeal':
                todeal = int(f[1])
            elif f[0] == 'control':
                control = f[1]
        return hands, yard, ends, todeal, control

    @staticmethod
    def _fits(tile, ends):
        a, b = tile
        out = []
        for side, v in (('left', ends[0]), ('right', ends[1])):
            if a == v:
                out.append((side, b))
            if b == v:
                out.append((side, a))
        return out

    def _plays(self, hands, ends, p):
        if ends is None:
            return [('lay', _num(a), _num(b), 'left') for a, b in hands[p]]
        return sorted({('lay', _num(a), _num(b), s) for a, b in hands[p]
                       for s, _e in self._fits((a, b), ends)})

    def _must_draw(self, state):
        hands, yard, ends, todeal, control = self._read(state)
        if todeal or ends is None:
            return None
        if not self._plays(hands, ends, control) and yard:
            return control
        return None

    def legal(self, state, role):
        hands, yard, ends, todeal, control = self._read(state)
        drawer = self._must_draw(state)
        if role == 'random':
            if todeal:
                return sorted(('deal', _num(a), _num(b)) for a, b in yard)
            if drawer:
                return sorted(('give', _num(a), _num(b)) for a, b in yard)
            return ['noop']
        if todeal or role != control:
            return ['noop']
        if drawer:
            return ['draw']
        plays = self._plays(hands, ends, role)
        return plays if plays else ['pass']

    def _winner(self, state):
        hands, yard, ends, todeal, control = self._read(state)
        if todeal:
            return None, False
        for p in self.PLAYERS:
            if not hands[p]:
                return p, True
        if ends is not None and not yard and \
                not any(self._plays(hands, ends, p) for p in self.PLAYERS):
            pips = {p: sum(a + b for a, b in hands[p]) for p in self.PLAYERS}
            if pips['north'] == pips['south']:
                return None, True
            return min(self.PLAYERS, key=lambda p: pips[p]), True
        return None, False

    def terminal(self, state):
        return self._winner(state)[1]

    def goals(self, state):
        w, _t = self._winner(state)
        if w is None:
            return {'north': {50}, 'south': {50}, 'random': {0}}
        return {w: {100}, self.OTHER[w]: {0}, 'random': {0}}

    def next(self, state, moves):
        hands, yard, ends, todeal, control = self._read(state)
        hands = {p: set(h) for p, h in hands.items()}
        yard = set(yard)
        facts = set()
        if todeal:
            t = (int(moves['random'][1]), int(moves['random'][2]))
            yard.discard(t)
            hands[self.DEAL[todeal]].add(t)
            if todeal > 1:
                facts.add(('todeal', _num(todeal - 1)))
            else:
                control = 'north'
        else:
            move = moves[control]
            if move == 'draw':
                t = (int(moves['random'][1]), int(moves['random'][2]))
                yard.discard(t)
                hands[control].add(t)
            else:
                if move != 'pass':
                    a, b, side = int(move[1]), int(move[2]), move[3]
                    hands[control].discard((a, b))
                    if ends is None:
                        ends = (a, b)
                    else:
                        e = dict(self._fits((a, b), ends))[side]
                        ends = (e, ends[1]) if side == 'left' else (ends[0], e)
                control = self.OTHER[control]
        if control:
            facts.add(('control', control))
        if ends is not None:
            facts.add(('ends', _num(ends[0]), _num(ends[1])))
        facts |= {('yard', _num(a), _num(b)) for a, b in yard}
        for p, h in hands.items():
            facts |= {('hand', p, _num(a), _num(b)) for a, b in h}
        return frozenset(facts)


class SealedBidAuction(object):
    """Two items sold in turn by a first-price sealed-bid auction; private
    values 1-3 from chance; 4 coins each, no income; a coin breaks ties;
    value won plus coins left decides."""

    roles = ('red', 'blue', 'random')
    OTHER = {'red': 'blue', 'blue': 'red'}

    def initial(self):
        return frozenset({('item', '1'), ('phase', 'valuing'),
                          ('coins', 'red', '4'), ('coins', 'blue', '4'),
                          ('gained', 'red', '0'), ('gained', 'blue', '0')})

    def _read(self, state):
        def get(name):
            return {f[1]: int(f[2]) for f in state if f[0] == name}
        phase = [f[1] for f in state if f[0] == 'phase'][0]
        item = [int(f[1]) for f in state if f[0] == 'item'][0]
        return get('coins'), get('gained'), get('worth'), phase, item

    def legal(self, state, role):
        coins, _g, _w, phase, _i = self._read(state)
        if phase == 'valuing':
            if role == 'random':
                return [('values', _num(a), _num(b)) for a in (1, 2, 3)
                        for b in (1, 2, 3)]
            return ['noop']
        if role == 'random':
            return [('toss', 'red'), ('toss', 'blue')]
        return [('bid', _num(b)) for b in range(coins[role] + 1)]

    def terminal(self, state):
        return self._read(state)[4] == 3

    def goals(self, state):
        coins, gained, _w, _p, _i = self._read(state)
        tot = {p: coins[p] + gained[p] for p in ('red', 'blue')}
        if tot['red'] == tot['blue']:
            return {'red': {50}, 'blue': {50}, 'random': {0}}
        w = max(tot, key=tot.get)
        return {w: {100}, self.OTHER[w]: {0}, 'random': {0}}

    def next(self, state, moves):
        coins, gained, worth, phase, item = self._read(state)
        facts = set()
        if phase == 'valuing':
            _v, a, b = moves['random']
            worth = {'red': int(a), 'blue': int(b)}
            facts |= {('phase', 'bidding'), ('item', _num(item))}
        else:
            r, b = int(moves['red'][1]), int(moves['blue'][1])
            w = 'red' if r > b else 'blue' if b > r else moves['random'][1]
            coins = dict(coins)
            gained = dict(gained)
            coins[w] -= r if w == 'red' else b
            gained[w] += worth[w]
            facts |= {('phase', 'valuing'), ('item', _num(item + 1))}
        facts |= {('coins', p, _num(n)) for p, n in coins.items()}
        facts |= {('gained', p, _num(n)) for p, n in gained.items()}
        if phase == 'valuing':
            facts |= {('worth', p, _num(n)) for p, n in worth.items()}
        return frozenset(facts)


class GardnerMinichess(object):
    """Gardner's 5x5 minichess: chess moves without castling, double
    step or en passant; promotion to queen, rook, bishop or knight; a
    move may not leave one's king attacked; checkmate wins, stalemate
    draws; FIDE's automatic fivefold repetition and 75-move rules draw."""

    roles = ('white', 'black')
    OTHER = {'white': 'black', 'black': 'white'}
    BACK = ('rook', 'knight', 'bishop', 'queen', 'king')
    CODE = {'king': 'k', 'queen': 'q', 'rook': 'r', 'bishop': 'b',
            'knight': 'n', 'pawn': 'p'}
    KNIGHT = ((1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2),
              (-2, -1))
    ORTH = ((1, 0), (-1, 0), (0, 1), (0, -1))
    DIAG = ((1, 1), (1, -1), (-1, 1), (-1, -1))
    QUIET_END = 150

    def initial(self):
        facts = {('control', 'white'), ('quiet', '0')}
        for x, k in enumerate(self.BACK, 1):
            facts.add(('at', _num(x), '1', 'white', k))
            facts.add(('at', _num(x), '5', 'black', k))
            facts.add(('at', _num(x), '2', 'white', 'pawn'))
            facts.add(('at', _num(x), '4', 'black', 'pawn'))
        return frozenset(facts)

    def _read(self, state):
        board = {(int(f[1]), int(f[2])): (f[3], f[4]) for f in state
                 if f[0] == 'at'}
        control = [f[1] for f in state if f[0] == 'control'][0]
        quiet = [int(f[1]) for f in state if f[0] == 'quiet'][0]
        seen = {f[1]: int(f[2]) for f in state if f[0] == 'seen'}
        return board, control, quiet, seen

    @staticmethod
    def _on(x, y):
        return 1 <= x <= 5 and 1 <= y <= 5

    def _attacks(self, board, p, tx, ty):
        """Does a piece of p attack (tx,ty)?"""
        fwd = 1 if p == 'white' else -1
        for (x, y), (q, k) in board.items():
            if q != p:
                continue
            dx, dy = tx - x, ty - y
            if k == 'pawn' and dy == fwd and abs(dx) == 1:
                return True
            if k == 'knight' and (dx, dy) in self.KNIGHT:
                return True
            if k == 'king' and max(abs(dx), abs(dy)) == 1:
                return True
            if k in ('rook', 'queen', 'bishop') and (dx or dy):
                straight = dx == 0 or dy == 0
                diagonal = abs(dx) == abs(dy)
                if (straight and k in ('rook', 'queen')) or \
                        (diagonal and k in ('bishop', 'queen')):
                    sx = (dx > 0) - (dx < 0)
                    sy = (dy > 0) - (dy < 0)
                    cx, cy = x + sx, y + sy
                    while (cx, cy) != (tx, ty) and (cx, cy) not in board:
                        cx, cy = cx + sx, cy + sy
                    if (cx, cy) == (tx, ty):
                        return True
        return False

    def _pseudo(self, board, p):
        fwd = 1 if p == 'white' else -1
        last = 5 if p == 'white' else 1
        out = []
        for (x, y), (q, k) in board.items():
            if q != p:
                continue
            targets = []
            if k == 'pawn':
                if self._on(x, y + fwd) and (x, y + fwd) not in board:
                    targets.append((x, y + fwd))
                for dx in (-1, 1):
                    t = (x + dx, y + fwd)
                    if t in board and board[t][0] != p:
                        targets.append(t)
            elif k in ('knight', 'king'):
                steps = self.KNIGHT if k == 'knight' else self.ORTH + self.DIAG
                targets = [(x + a, y + b) for a, b in steps]
            else:
                dirs = {'rook': self.ORTH, 'bishop': self.DIAG,
                        'queen': self.ORTH + self.DIAG}[k]
                for a, b in dirs:
                    cx, cy = x + a, y + b
                    while self._on(cx, cy):
                        targets.append((cx, cy))
                        if (cx, cy) in board:
                            break
                        cx, cy = cx + a, cy + b
            for t in targets:
                if not self._on(*t) or board.get(t, (None,))[0] == p:
                    continue
                if k == 'pawn' and t[1] == last:
                    for promo in ('queen', 'rook', 'bishop', 'knight'):
                        out.append(('promote', _num(x), _num(y), _num(t[0]),
                                    _num(t[1]), promo))
                else:
                    out.append(('move', _num(x), _num(y), _num(t[0]),
                                _num(t[1])))
        return out

    def _apply(self, board, p, move):
        board = dict(board)
        x, y, a, b = (int(v) for v in move[1:5])
        piece = board.pop((x, y))
        board[(a, b)] = (p, move[5]) if move[0] == 'promote' else piece
        return board

    def _king(self, board, p):
        return [s for s, v in board.items() if v == (p, 'king')][0]

    def _moves(self, board, p):
        out = []
        for m in self._pseudo(board, p):
            after = self._apply(board, p, m)
            if not self._attacks(after, self.OTHER[p], *self._king(after, p)):
                out.append(m)
        return out

    def _position(self, board, control):
        rows = []
        for y in range(1, 6):
            cells = []
            for x in range(1, 6):
                v = board.get((x, y))
                cells.append(v[0][0] + self.CODE[v[1]] if v else 'e')
            rows.append(('r',) + tuple(cells))
        return ('pos',) + tuple(rows) + (control,)

    def legal(self, state, role):
        board, control, _q, _s = self._read(state)
        if role != control:
            return ['noop']
        return sorted(self._moves(board, role), key=repr)

    def _status(self, state):
        board, control, quiet, seen = self._read(state)
        if not self._moves(board, control):
            if self._attacks(board, self.OTHER[control],
                             *self._king(board, control)):
                return 'mate'
            return 'draw'
        if seen.get(self._position(board, control)) == 4 or \
                quiet >= self.QUIET_END:
            return 'draw'
        return None

    def terminal(self, state):
        return self._status(state) is not None

    def goals(self, state):
        board, control, _q, _s = self._read(state)
        if self._status(state) == 'mate':
            return {control: {0}, self.OTHER[control]: {100}}
        return {'white': {50}, 'black': {50}}

    def next(self, state, moves):
        board, control, quiet, seen = self._read(state)
        move = moves[control]
        x, y, a, b = (int(v) for v in move[1:5])
        reset = board[(x, y)][1] == 'pawn' or (a, b) in board
        here = self._position(board, control)
        seen = {} if reset else dict(seen)
        if not reset:
            seen[here] = seen.get(here, 0) + 1
        board = self._apply(board, control, move)
        quiet = 0 if reset else quiet + 1
        facts = {('control', self.OTHER[control]), ('quiet', _num(quiet))}
        facts |= {('at', _num(x), _num(y), p, k)
                  for (x, y), (p, k) in board.items()}
        facts |= {('seen', s, _num(n)) for s, n in seen.items()}
        return frozenset(facts)


SIMULATORS.update({
    'go_5x5': GoFive,
    'gardner_minichess': GardnerMinichess,
    'stratego_mini': StrategoMini,
    'colonel_blotto_mini': ColonelBlottoMini,
    'dominoes_double3': DominoesDouble3,
    'sealed_bid_auction': SealedBidAuction,
})


class Yahtzee(object):
    """Yahtzee for two players, the real rules: five dice rolled by
    chance one at a time, up to two rerolls of any dice, thirteen boxes,
    the upper bonus of 35 at 63, the yahtzee bonus of 100 and the joker
    rules; totals as decimal digits."""

    roles = ('red', 'blue', 'random')
    PLAYERS = ('red', 'blue')
    OTHER = {'red': 'blue', 'blue': 'red'}
    UPPER = ('ones', 'twos', 'threes', 'fours', 'fives', 'sixes')
    LOWER = ('three_kind', 'four_kind', 'full_house', 'small_straight',
             'large_straight', 'yahtzee', 'chance')

    @staticmethod
    def _digits(n, k):
        return tuple(_num(int(c)) for c in str(n).rjust(k, '0'))

    def initial(self):
        facts = {('control', 'red'), ('rolls', '1')}
        facts |= {('tofill', _num(i)) for i in range(1, 6)}
        for p in self.PLAYERS:
            facts.add(('upper', p) + self._digits(0, 3))
            facts.add(('total', p) + self._digits(0, 4))
        return frozenset(facts)

    def _read(self, state):
        s = {'dice': {}, 'tofill': set(),
             'filled': {p: set() for p in self.PLAYERS},
             'fifty': set(), 'bonused': set(), 'upper': {}, 'total': {}}
        for f in state:
            if f[0] == 'die':
                s['dice'][int(f[1])] = int(f[2])
            elif f[0] == 'tofill':
                s['tofill'].add(int(f[1]))
            elif f[0] == 'filled':
                s['filled'][f[1]].add(f[2])
            elif f[0] in ('fifty', 'bonused'):
                s[f[0]].add(f[1])
            elif f[0] == 'upper':
                s['upper'][f[1]] = int(''.join(f[2:]))
            elif f[0] == 'total':
                s['total'][f[1]] = int(''.join(f[2:]))
            elif f[0] == 'control':
                s['control'] = f[1]
            elif f[0] == 'rolls':
                s['rolls'] = int(f[1])
        return s

    def _boxes(self):
        return self.UPPER + self.LOWER

    def _yahtzee(self, dice):
        return len(set(dice.values())) == 1

    def _joker(self, s):
        return self._yahtzee(s['dice']) and \
            'yahtzee' in s['filled'][s['control']]

    def _allowed(self, s):
        p = s['control']
        free = [b for b in self._boxes() if b not in s['filled'][p]]
        if not self._joker(s):
            return free
        face = list(s['dice'].values())[0]
        own = self.UPPER[face - 1]
        if own in free:
            return [own]
        lower = [b for b in free if b in self.LOWER]
        return lower if lower else free

    def _worth(self, s, box):
        dice = list(s['dice'].values())
        counts = sorted((dice.count(f) for f in set(dice)), reverse=True)
        faces = set(dice)
        joker = self._joker(s)
        if box in self.UPPER:
            face = self.UPPER.index(box) + 1
            return face * dice.count(face)
        if box == 'three_kind':
            return sum(dice) if counts[0] >= 3 else 0
        if box == 'four_kind':
            return sum(dice) if counts[0] >= 4 else 0
        if box == 'full_house':
            return 25 if counts[:2] == [3, 2] or joker else 0
        if box == 'small_straight':
            run = any(set(r) <= faces for r in ((1, 2, 3, 4), (2, 3, 4, 5),
                                                (3, 4, 5, 6)))
            return 30 if run or joker else 0
        if box == 'large_straight':
            run = faces in ({1, 2, 3, 4, 5}, {2, 3, 4, 5, 6})
            return 40 if run or joker else 0
        if box == 'yahtzee':
            return 50 if counts[0] == 5 else 0
        return sum(dice)

    def legal(self, state, role):
        s = self._read(state)
        filling = bool(s['tofill'])
        if role == 'random':
            return [('roll', _num(v)) for v in range(1, 7)] if filling \
                else ['noop']
        if filling or role != s['control']:
            return ['noop']
        out = [('score', b) for b in self._allowed(s)]
        if s['rolls'] < 3:
            import itertools
            out += [('reroll',) + tuple(_num(b) for b in bits)
                    for bits in itertools.product((0, 1), repeat=5)
                    if any(bits)]
        return out

    def terminal(self, state):
        s = self._read(state)
        return all(len(s['filled'][p]) == 13 for p in self.PLAYERS)

    def goals(self, state):
        t = self._read(state)['total']
        if t['red'] == t['blue']:
            return {'red': {50}, 'blue': {50}, 'random': {0}}
        w = max(t, key=t.get)
        return {w: {100}, self.OTHER[w]: {0}, 'random': {0}}

    def next(self, state, moves):
        s = self._read(state)
        p = s['control']
        dice, tofill = dict(s['dice']), set(s['tofill'])
        filled = {q: set(v) for q, v in s['filled'].items()}
        upper, total = dict(s['upper']), dict(s['total'])
        fifty, bonused = set(s['fifty']), set(s['bonused'])
        rolls, control = s['rolls'], p
        if tofill:
            i = min(tofill)
            tofill.discard(i)
            dice[i] = int(moves['random'][1])
        else:
            move = moves[p]
            if move[0] == 'reroll':
                for i, b in enumerate(move[1:], 1):
                    if b == '1':
                        tofill.add(i)
                        dice.pop(i, None)
                rolls += 1
            else:
                box = move[1]
                v = self._worth(s, box)
                if self._yahtzee(dice) and p in fifty:
                    total[p] += 100
                if box == 'yahtzee' and v == 50:
                    fifty.add(p)
                if box in self.UPPER:
                    upper[p] += v
                    if upper[p] >= 63 and p not in bonused:
                        bonused.add(p)
                        total[p] += 35
                total[p] += v
                filled[p].add(box)
                dice, tofill, rolls = {}, {1, 2, 3, 4, 5}, 1
                control = self.OTHER[p]
        facts = {('control', control), ('rolls', _num(rolls))}
        facts |= {('tofill', _num(i)) for i in tofill}
        facts |= {('die', _num(i), _num(v)) for i, v in dice.items()}
        for q in self.PLAYERS:
            facts |= {('filled', q, b) for b in filled[q]}
            facts.add(('upper', q) + self._digits(upper[q], 3))
            facts.add(('total', q) + self._digits(total[q], 4))
        facts |= {('fifty', q) for q in fifty}
        facts |= {('bonused', q) for q in bonused}
        return frozenset(facts)


SIMULATORS.update({
    'yahtzee': Yahtzee,
})


class Monopoly(object):
    """Monopoly for two players, car and hat: the real board, prices,
    rents, houses and hotels, the 2008-2021 US Chance and Community
    Chest cards, jail, mortgages, auctions, debts and bankruptcy, and
    the rulebook's time-limit game at 400 turns (the richer player wins,
    assets as the rulebook counts them). No trading; management only on
    the player's own turn (and while owing or deciding to buy). Money as
    six decimal digits, turns as three."""

    roles = ('car', 'hat', 'random')
    PLAYERS = ('car', 'hat')
    OTHER = {'car': 'hat', 'hat': 'car'}
    SQUARES = (
        'go', 'mediterranean_avenue', 'community_chest_1', 'baltic_avenue',
        'income_tax', 'reading_railroad', 'oriental_avenue', 'chance_1',
        'vermont_avenue', 'connecticut_avenue', 'jail', 'st_charles_place',
        'electric_company', 'states_avenue', 'virginia_avenue',
        'pennsylvania_railroad', 'st_james_place', 'community_chest_2',
        'tennessee_avenue', 'new_york_avenue', 'free_parking',
        'kentucky_avenue', 'chance_2', 'indiana_avenue', 'illinois_avenue',
        'b_and_o_railroad', 'atlantic_avenue', 'ventnor_avenue',
        'water_works', 'marvin_gardens', 'go_to_jail', 'pacific_avenue',
        'north_carolina_avenue', 'community_chest_3', 'pennsylvania_avenue',
        'short_line', 'chance_3', 'park_place', 'luxury_tax', 'boardwalk')
    # lot: group, price, rent unimproved / 1-4 houses / hotel
    LOTS = {
        'mediterranean_avenue': ('brown', 60, (2, 10, 30, 90, 160, 250)),
        'baltic_avenue': ('brown', 60, (4, 20, 60, 180, 320, 450)),
        'oriental_avenue': ('light_blue', 100, (6, 30, 90, 270, 400, 550)),
        'vermont_avenue': ('light_blue', 100, (6, 30, 90, 270, 400, 550)),
        'connecticut_avenue': ('light_blue', 120,
                               (8, 40, 100, 300, 450, 600)),
        'st_charles_place': ('pink', 140, (10, 50, 150, 450, 625, 750)),
        'states_avenue': ('pink', 140, (10, 50, 150, 450, 625, 750)),
        'virginia_avenue': ('pink', 160, (12, 60, 180, 500, 700, 900)),
        'st_james_place': ('orange', 180, (14, 70, 200, 550, 750, 950)),
        'tennessee_avenue': ('orange', 180, (14, 70, 200, 550, 750, 950)),
        'new_york_avenue': ('orange', 200, (16, 80, 220, 600, 800, 1000)),
        'kentucky_avenue': ('red', 220, (18, 90, 250, 700, 875, 1050)),
        'indiana_avenue': ('red', 220, (18, 90, 250, 700, 875, 1050)),
        'illinois_avenue': ('red', 240, (20, 100, 300, 750, 925, 1100)),
        'atlantic_avenue': ('yellow', 260, (22, 110, 330, 800, 975, 1150)),
        'ventnor_avenue': ('yellow', 260, (22, 110, 330, 800, 975, 1150)),
        'marvin_gardens': ('yellow', 280, (24, 120, 360, 850, 1025, 1200)),
        'pacific_avenue': ('green', 300, (26, 130, 390, 900, 1100, 1275)),
        'north_carolina_avenue': ('green', 300,
                                  (26, 130, 390, 900, 1100, 1275)),
        'pennsylvania_avenue': ('green', 320,
                                (28, 150, 450, 1000, 1200, 1400)),
        'park_place': ('dark_blue', 350, (35, 175, 500, 1100, 1300, 1500)),
        'boardwalk': ('dark_blue', 400, (50, 200, 600, 1400, 1700, 2000)),
    }
    HOUSE_PRICE = {'brown': 50, 'light_blue': 50, 'pink': 100,
                   'orange': 100, 'red': 150, 'yellow': 150, 'green': 200,
                   'dark_blue': 200}
    RAILROADS = ('reading_railroad', 'pennsylvania_railroad',
                 'b_and_o_railroad', 'short_line')
    UTILITIES = ('electric_company', 'water_works')
    TAX = {'income_tax': 200, 'luxury_tax': 100}
    DECK_AT = {'chance_1': 'chance', 'chance_2': 'chance',
               'chance_3': 'chance', 'community_chest_1': 'community_chest',
               'community_chest_2': 'community_chest',
               'community_chest_3': 'community_chest'}
    DECKS = {
        'chance': ('advance_to_boardwalk', 'advance_to_go',
                   'advance_to_illinois_avenue',
                   'advance_to_st_charles_place', 'nearest_railroad_a',
                   'nearest_railroad_b', 'nearest_utility', 'bank_dividend',
                   'get_out_of_jail_free', 'go_back_three', 'go_to_jail',
                   'general_repairs', 'speeding_fine',
                   'trip_to_reading_railroad', 'chairman_of_the_board',
                   'building_loan'),
        'community_chest': ('advance_to_go', 'bank_error', 'doctors_fee',
                            'sale_of_stock', 'get_out_of_jail_free',
                            'go_to_jail', 'holiday_fund',
                            'income_tax_refund', 'birthday',
                            'life_insurance', 'hospital_fees', 'school_fees',
                            'consultancy_fee', 'street_repairs',
                            'beauty_contest', 'inheritance')}
    COLLECT = {'bank_dividend': 50, 'building_loan': 150, 'bank_error': 200,
               'sale_of_stock': 50, 'holiday_fund': 100,
               'income_tax_refund': 20, 'life_insurance': 100,
               'consultancy_fee': 25, 'beauty_contest': 10,
               'inheritance': 100}
    FEE = {'speeding_fine': 15, 'doctors_fee': 50, 'hospital_fees': 100,
           'school_fees': 50}
    ADVANCE = {'advance_to_go': 'go', 'advance_to_boardwalk': 'boardwalk',
               'advance_to_illinois_avenue': 'illinois_avenue',
               'advance_to_st_charles_place': 'st_charles_place',
               'trip_to_reading_railroad': 'reading_railroad'}
    NEAREST = {'nearest_railroad_a': 'railroad',
               'nearest_railroad_b': 'railroad', 'nearest_utility': 'utility'}
    REPAIR = {'general_repairs': (25, 100), 'street_repairs': (40, 115)}
    LIMIT = 400

    # ---- reading and writing states -----------------------------------

    def price(self, s):
        if s in self.LOTS:
            return self.LOTS[s][1]
        return 200 if s in self.RAILROADS else 150

    def mortgage_value(self, s):
        return self.price(s) // 2

    def unmortgage_price(self, s):
        return -(-self.mortgage_value(s) * 11 // 10)

    def kind(self, s):
        if s in self.LOTS:
            return 'lot'
        if s in self.RAILROADS:
            return 'railroad'
        if s in self.UTILITIES:
            return 'utility'
        return None

    @staticmethod
    def _digits(n, k):
        text = str(n).rjust(k, '0')
        if len(text) != k:
            raise ValueError('{} does not fit {} digits'.format(n, k))
        return tuple(text)

    def initial(self):
        facts = {('opening',), ('bankhouses', '32'), ('bankhotels', '12'),
                 ('played', '0', '0', '0')}
        for p in self.PLAYERS:
            facts.add(('pos', p, 'go'))
            facts.add(('cash', p) + self._digits(1500, 6))
        for d, cards in self.DECKS.items():
            facts |= {('unused', d, c) for c in cards}
        return frozenset(facts)

    def _read(self, state):
        s = {'pos': {}, 'cash': {}, 'unused': {d: set() for d in self.DECKS},
             'owner': {}, 'houses': {}, 'hotel': set(), 'mortgaged': set(),
             'jailed': {}, 'holds': set(), 'bonus': set(), 'doubles': 0,
             'flags': set(), 'bankrupt': set()}
        for f in state:
            k = f[0]
            if len(f) == 1:
                s['flags'].add(k)
            elif k in ('pos', 'owner', 'jailed'):
                s[k][f[1]] = int(f[2]) if k == 'jailed' else f[2]
            elif k == 'cash':
                s['cash'][f[1]] = int(''.join(f[2:]))
            elif k == 'unused':
                s['unused'][f[1]].add(f[2])
            elif k == 'houses':
                s['houses'][f[1]] = int(f[2])
            elif k in ('hotel', 'mortgaged', 'bonus', 'bankrupt'):
                s[k].add(f[1])
            elif k == 'holds':
                s['holds'].add((f[1], f[2]))
            elif k in ('bankhouses', 'bankhotels', 'doubles'):
                s[k] = int(f[1])
            elif k == 'played':
                s['played'] = int(''.join(f[1:]))
            elif k in ('rolled', 'thrown'):
                s[k] = (int(f[1]), int(f[2]))
            elif k == 'owe':
                s['owe'] = (f[1], f[2], int(''.join(f[3:])))
            elif k == 'bid':
                s['bid'] = int(''.join(f[1:]))
            elif k in ('turn', 'auction', 'bidder', 'leader'):
                s[k] = f[1]
            else:
                raise ValueError(f)
        return s

    def _write(self, s):
        facts = {(flag,) for flag in s['flags']}
        for p, sq in s['pos'].items():
            facts.add(('pos', p, sq))
        for p, n in s['cash'].items():
            if n < 0:
                raise ValueError('negative cash {}'.format(n))
            facts.add(('cash', p) + self._digits(n, 6))
        for d, cards in s['unused'].items():
            facts |= {('unused', d, c) for c in cards}
        facts |= {('owner', sq, p) for sq, p in s['owner'].items()}
        facts |= {('houses', sq, str(n)) for sq, n in s['houses'].items()}
        facts |= {('hotel', sq) for sq in s['hotel']}
        facts |= {('mortgaged', sq) for sq in s['mortgaged']}
        facts |= {('jailed', p, str(n)) for p, n in s['jailed'].items()}
        facts |= {('holds', p, d) for p, d in s['holds']}
        facts |= {('bonus', k) for k in s['bonus']}
        facts |= {('bankrupt', p) for p in s['bankrupt']}
        facts.add(('bankhouses', str(s['bankhouses'])))
        facts.add(('bankhotels', str(s['bankhotels'])))
        facts.add(('played',) + self._digits(s['played'], 3))
        if s['doubles']:
            facts.add(('doubles', str(s['doubles'])))
        for k in ('rolled', 'thrown'):
            if s.get(k):
                facts.add((k, str(s[k][0]), str(s[k][1])))
        if s.get('owe'):
            p, c, n = s['owe']
            facts.add(('owe', p, c) + self._digits(n, 6))
        if s.get('bid') is not None:
            facts.add(('bid',) + self._digits(s['bid'], 6))
        for k in ('turn', 'auction', 'bidder', 'leader'):
            if s.get(k):
                facts.add((k, s[k]))
        return frozenset(facts)

    # ---- what the state says ------------------------------------------

    def _level(self, s, sq):
        if sq in s['hotel']:
            return 5
        return s['houses'].get(sq, 0)

    def _group(self, sq):
        g = self.LOTS[sq][0]
        return [t for t in self.LOTS if self.LOTS[t][0] == g]

    def _monopoly(self, s, p, sq):
        return all(s['owner'].get(t) == p for t in self._group(sq))

    def _here(self, s):
        return s['pos'][s['turn']]

    def _settling(self, s):
        return 'arrived' in s['flags'] and not s.get('owe')

    def _offer(self, s):
        if not self._settling(s):
            return None
        sq = self._here(s)
        if self.kind(sq) and sq not in s['owner']:
            return sq
        return None

    def _charging(self, s):
        """(owner, square) when the player on turn must pay rent here."""
        if not self._settling(s):
            return None
        sq = self._here(s)
        q = s['owner'].get(sq)
        if q is None or q == s['turn'] or sq in s['mortgaged']:
            return None
        return q, sq

    def _count(self, s, q, kind):
        group = self.RAILROADS if kind == 'railroad' else self.UTILITIES
        return sum(1 for t in group if s['owner'].get(t) == q)

    def _needthrow(self, s):
        c = self._charging(s)
        return bool(c and c[1] in self.UTILITIES and
                    'utility' in s['bonus'] and not s.get('thrown'))

    def _fare(self, s):
        c = self._charging(s)
        if not c:
            return None
        q, sq = c
        if sq in self.LOTS:
            level = self._level(s, sq)
            rent = self.LOTS[sq][2][level]
            if level == 0 and self._monopoly(s, q, sq):
                rent *= 2
            return rent
        if sq in self.RAILROADS:
            rent = {1: 25, 2: 50, 3: 100, 4: 200}[
                self._count(s, q, 'railroad')]
            return rent * 2 if 'railroad' in s['bonus'] else rent
        if 'utility' in s['bonus']:
            return 10 * sum(s['thrown']) if s.get('thrown') else None
        times = {1: 4, 2: 10}[self._count(s, q, 'utility')]
        return times * sum(s['rolled'])

    def _needdraw(self, s):
        if not self._settling(s):
            return None
        return self.DECK_AT.get(self._here(s))

    def _debt(self, s):
        """(debtor, creditor, amount) or None."""
        if s.get('owe'):
            return s['owe']
        fare = self._fare(s)
        if fare is not None:
            return s['turn'], self._charging(s)[0], fare
        if self._settling(s) and self._here(s) in self.TAX:
            return s['turn'], 'bank', self.TAX[self._here(s)]
        return None

    def _busy(self, s):
        return bool({'opening', 'rolling'} & s['flags'] or s.get('auction')
                    or self._needthrow(s) or self._needdraw(s) or
                    self._offer(s) or self._debt(s))

    def _behind(self, s, sq):
        return any(self._level(s, t) < self._level(s, sq)
                   for t in self._group(sq))

    def _ahead(self, s, sq):
        return any(self._level(s, t) > self._level(s, sq)
                   for t in self._group(sq))

    def _mortgageable(self, s, p):
        out = []
        for sq, o in s['owner'].items():
            if o != p or sq in s['mortgaged']:
                continue
            if sq in self.LOTS and any(
                    self._level(s, t) for t in self._group(sq)):
                continue
            out.append(sq)
        return out

    def _raising(self, s, p):
        """The ways `p` may raise money: sell a house, a hotel, mortgage."""
        out = []
        for sq, o in s['owner'].items():
            if o != p:
                continue
            if s['houses'].get(sq) and not self._ahead(s, sq):
                out.append(('sell_house', sq))
            if sq in s['hotel'] and s['bankhouses'] >= 4:
                out.append(('sell_hotel', sq))
        out += [('mortgage', sq) for sq in self._mortgageable(s, p)]
        return out

    def legal(self, state, role):
        s = self._read(state)
        if role == 'random':
            if 'opening' in s['flags']:
                return [('first', p) for p in self.PLAYERS]
            if 'rolling' in s['flags'] or self._needthrow(s):
                return [('dice', str(a), str(b)) for a in range(1, 7)
                        for b in range(1, 7)]
            deck = self._needdraw(s)
            if deck:
                left = s['unused'][deck]
                if not left:
                    left = set(self.DECKS[deck]) - (
                        {'get_out_of_jail_free'}
                        if any(d == deck for _p, d in s['holds']) else set())
                return [('draw', c) for c in sorted(left)]
            return ['noop']
        p = role
        out = []
        busy = self._busy(s)
        idle = s.get('turn') == p and not busy
        debt = self._debt(s)
        indebt = bool(debt and debt[0] == p)
        deciding = bool(self._offer(s) and s.get('turn') == p)
        cash = s['cash'][p]
        if idle:
            mayroll = 'mayroll' in s['flags']
            out.append('roll' if mayroll else 'end')
            if mayroll and p in s['jailed']:
                if cash >= 50:
                    out.append('pay_fine')
                out += [('use_card', d) for q, d in s['holds'] if q == p]
            for sq, o in s['owner'].items():
                if o != p:
                    continue
                if sq in s['mortgaged']:
                    if cash >= self.unmortgage_price(sq):
                        out.append(('unmortgage', sq))
                    continue
                if sq not in self.LOTS or not self._monopoly(s, p, sq):
                    continue
                if any(t in s['mortgaged'] for t in self._group(sq)):
                    continue
                level = self._level(s, sq)
                supply = (level < 4 and s['bankhouses'] > 0) or \
                    (level == 4 and s['bankhotels'] > 0)
                if supply and not self._behind(s, sq) and \
                        cash >= self.HOUSE_PRICE[self.LOTS[sq][0]]:
                    out.append(('build', sq))
        if idle or indebt or deciding:
            out += self._raising(s, p)
        if deciding:
            out.append('decline')
            if cash >= self.price(self._here(s)):
                out.append('buy')
        if indebt:
            if cash >= debt[2]:
                out.append('pay')
            elif not self._raising(s, p):
                out.append('bankrupt')
        if s.get('bidder') == p:
            out.append('drop')
            out += [('raise', str(k)) for k in (1, 10, 100)
                    if s['bid'] + k <= cash]
        return out or ['noop']

    def terminal(self, state):
        s = self._read(state)
        return bool(s['bankrupt']) or s['played'] == self.LIMIT

    def assets(self, s, p):
        total = s['cash'][p]
        for sq, o in s['owner'].items():
            if o != p:
                continue
            if sq in s['mortgaged']:
                total += self.mortgage_value(sq)
            else:
                total += self.price(sq)
                if sq in self.LOTS:
                    total += self._level(s, sq) * \
                        self.HOUSE_PRICE[self.LOTS[sq][0]]
        return total

    def goals(self, state):
        s = self._read(state)
        if s['bankrupt']:
            loser = list(s['bankrupt'])[0]
            return {loser: {0}, self.OTHER[loser]: {100}, 'random': {0}}
        a = {p: self.assets(s, p) for p in self.PLAYERS}
        if a['car'] == a['hat']:
            return {'car': {50}, 'hat': {50}, 'random': {0}}
        w = max(a, key=a.get)
        return {w: {100}, self.OTHER[w]: {0}, 'random': {0}}

    # ---- moves ----------------------------------------------------------

    def _ahead_squares(self, start, stop):
        """Squares from the one after `start` up to the first for which
        stop(square) holds."""
        i = self.SQUARES.index(start)
        out = []
        while True:
            i = (i + 1) % 40
            out.append(self.SQUARES[i])
            if stop(self.SQUARES[i]):
                return out

    def _repairs(self, s, p, card):
        house, hotel = self.REPAIR[card]
        total = 0
        for sq, o in s['owner'].items():
            if o == p and sq in self.LOTS:
                level = self._level(s, sq)
                total += hotel if level == 5 else house * level
        return total

    def next(self, state, moves):
        s = self._read(state)
        old = self._read(state)
        flags = s['flags']
        p = s.get('turn')
        delta = {}
        keep = False
        arrive = None          # a square the player on turn arrives at
        jailing = False
        mr = moves['random']
        act = [(q, moves[q]) for q in self.PLAYERS if moves[q] != 'noop']
        mover, move = act[0] if act else (None, None)
        name = move if isinstance(move, str) else (move[0] if move else None)
        debt = self._debt(old)
        if old.get('owe'):
            keep = True
        if self._needthrow(old):
            keep = True
        if debt and name != 'pay':
            keep = True
        if self._offer(old) and name not in ('buy', 'decline'):
            keep = True
        flags.discard('opening')
        flags.discard('rolling')
        if not keep:
            flags.discard('arrived')
            s['bonus'] = set()
            s['thrown'] = None
        if mr != 'noop' and mr[0] == 'first':
            s['turn'] = mr[1]
            flags.add('mayroll')
        elif mr != 'noop' and mr[0] == 'dice' and 'rolling' in old['flags']:
            a, b = int(mr[1]), int(mr[2])
            s['rolled'] = (a, b)
            jailed = p in old['jailed']
            n = old['jailed'].get(p)
            staysin = a != b and jailed and n < 2
            forced = a != b and jailed and n == 2
            speeding = a == b and old['doubles'] == 2
            s['doubles'] = 0
            s['jailed'].pop(p, None)
            if staysin:
                s['jailed'][p] = n + 1
            if forced:
                s['owe'] = (p, 'bank', 50)
            if speeding:
                jailing = True
            elif not staysin:
                i = self.SQUARES.index(old['pos'][p])
                if i + a + b >= 40:
                    delta[p] = 200
                dest = self.SQUARES[(i + a + b) % 40]
                if dest == 'go_to_jail':
                    jailing = True
                else:
                    arrive = dest
                    if a == b and not jailed:
                        s['doubles'] = old['doubles'] + 1
                        flags.add('mayroll')
        elif mr != 'noop' and mr[0] == 'dice':
            s['thrown'] = (int(mr[1]), int(mr[2]))
        elif mr != 'noop' and mr[0] == 'draw':
            card = mr[1]
            deck = self._needdraw(old)
            if not old['unused'][deck]:
                s['unused'][deck] = set(self.DECKS[deck]) - (
                    {'get_out_of_jail_free'}
                    if any(d == deck for _q, d in old['holds']) else set())
            s['unused'][deck].discard(card)
            q = self.OTHER[p]
            here = old['pos'][p]
            if card == 'get_out_of_jail_free':
                s['holds'].add((p, deck))
            elif card in self.COLLECT:
                delta[p] = self.COLLECT[card]
            elif card in self.FEE:
                s['owe'] = (p, 'bank', self.FEE[card])
            elif card == 'chairman_of_the_board':
                s['owe'] = (p, q, 50)
            elif card == 'birthday':
                s['owe'] = (q, p, 10)
            elif card == 'go_to_jail':
                jailing = True
            elif card == 'go_back_three':
                arrive = self.SQUARES[self.SQUARES.index(here) - 3]
            elif card in self.REPAIR:
                bill = self._repairs(old, p, card)
                if bill:
                    s['owe'] = (p, 'bank', bill)
            else:
                if card in self.ADVANCE:
                    target = self.ADVANCE[card]
                    path = self._ahead_squares(here, lambda t: t == target)
                else:
                    kind = self.NEAREST[card]
                    path = self._ahead_squares(
                        here, lambda t: self.kind(t) == kind)
                    s['bonus'].add(kind)
                if 'go' in path:
                    delta[p] = 200
                arrive = path[-1]
        if move is not None:
            q = mover
            if name == 'roll':
                flags.add('rolling')
                flags.discard('mayroll')
            elif name == 'end':
                s['turn'] = self.OTHER[q]
                flags.add('mayroll')
                s['played'] += 1
                s['doubles'] = 0
                s['rolled'] = None
            elif name == 'pay_fine':
                delta[q] = -50
                s['jailed'].pop(q)
            elif name == 'use_card':
                s['holds'].discard((q, move[1]))
                s['jailed'].pop(q)
            elif name == 'build':
                sq = move[1]
                delta[q] = -self.HOUSE_PRICE[self.LOTS[sq][0]]
                level = self._level(old, sq)
                if level == 4:
                    del s['houses'][sq]
                    s['hotel'].add(sq)
                    s['bankhouses'] += 4
                    s['bankhotels'] -= 1
                else:
                    s['houses'][sq] = level + 1
                    s['bankhouses'] -= 1
            elif name == 'sell_house':
                sq = move[1]
                delta[q] = self.HOUSE_PRICE[self.LOTS[sq][0]] // 2
                s['houses'][sq] -= 1
                if not s['houses'][sq]:
                    del s['houses'][sq]
                s['bankhouses'] += 1
            elif name == 'sell_hotel':
                sq = move[1]
                delta[q] = self.HOUSE_PRICE[self.LOTS[sq][0]] // 2
                s['hotel'].discard(sq)
                s['houses'][sq] = 4
                s['bankhouses'] -= 4
                s['bankhotels'] += 1
            elif name == 'mortgage':
                delta[q] = self.mortgage_value(move[1])
                s['mortgaged'].add(move[1])
            elif name == 'unmortgage':
                delta[q] = -self.unmortgage_price(move[1])
                s['mortgaged'].discard(move[1])
            elif name == 'buy':
                sq = old['pos'][q]
                s['owner'][sq] = q
                delta[q] = -self.price(sq)
            elif name == 'decline':
                s['auction'] = old['pos'][q]
                s['bid'] = 0
                s['bidder'] = self.OTHER[q]
            elif name in ('raise', 'drop'):
                sq = old['auction']
                last = 'lastcall' in old['flags']
                flags.discard('lastcall')
                s['leader'] = None
                close = None
                if name == 'raise':
                    bid = old['bid'] + int(move[1])
                    if last:
                        close = (q, bid)
                    else:
                        s['bid'], s['leader'] = bid, q
                elif old.get('leader'):
                    close = (old['leader'], old['bid'])
                elif last:
                    close = (None, 0)
                else:
                    flags.add('lastcall')
                if close:
                    s['auction'] = s['bid'] = s['bidder'] = None
                    if close[0]:
                        s['owner'][sq] = close[0]
                        delta[close[0]] = -close[1]
                else:
                    s['bidder'] = self.OTHER[q]
            elif name == 'pay':
                debtor, creditor, amount = debt
                delta[debtor] = -amount
                if creditor in self.PLAYERS:
                    delta[creditor] = amount
                if old.get('owe'):
                    s['owe'] = None
            elif name == 'bankrupt':
                s['bankrupt'].add(q)
        if jailing:
            s['pos'][p] = 'jail'
            s['jailed'][p] = 0
            flags.discard('mayroll')
            s['doubles'] = 0
        if arrive is not None:
            s['pos'][p] = arrive
            flags.add('arrived')
        for q, d in delta.items():
            s['cash'][q] += d
        return self._write(s)


SIMULATORS.update({
    'monopoly': Monopoly,
})


# ---- development games, batch 3 (2026-12-14, #578) -------------------------

class PegSolitaire(object):
    """Peg solitaire on the 33-hole English cross (7x7 without the 2x2
    corners); the centre starts empty. Payoff 100 for one peg, 10 less
    per further peg, never below 0."""

    roles = ('player',)
    HOLES = tuple((x, y) for x in range(1, 8) for y in range(1, 8)
                  if not (x in (1, 2, 6, 7) and y in (1, 2, 6, 7)))
    STEPS = ((1, 0), (-1, 0), (0, 1), (0, -1))

    def initial(self):
        facts = {('cell', _num(x), _num(y),
                  'empty' if (x, y) == (4, 4) else 'peg')
                 for x, y in self.HOLES}
        return frozenset(facts | {('pegs', '32')})

    @staticmethod
    def _read(state):
        board = {(int(f[1]), int(f[2])): f[3] for f in state
                 if f[0] == 'cell'}
        pegs = [int(f[1]) for f in state if f[0] == 'pegs']
        return board, pegs[0] if pegs else -1

    def _jumps(self, board):
        out = []
        for (x, y), c in board.items():
            if c != 'peg':
                continue
            for dx, dy in self.STEPS:
                if board.get((x + dx, y + dy)) == 'peg' and \
                        board.get((x + 2 * dx, y + 2 * dy)) == 'empty':
                    out.append(('jump', _num(x), _num(y), _num(x + 2 * dx),
                                _num(y + 2 * dy)))
        return out

    def legal(self, state, role):
        return sorted(self._jumps(self._read(state)[0]))

    def terminal(self, state):
        return not self._jumps(self._read(state)[0])

    def goals(self, state):
        pegs = self._read(state)[1]
        return {'player': {max(0, 100 - 10 * (pegs - 1))
                           if 1 <= pegs <= 10 else 0}}

    def next(self, state, moves):
        board, pegs = self._read(state)
        _j, x, y, x3, y3 = moves['player']
        x, y, x3, y3 = int(x), int(y), int(x3), int(y3)
        board = dict(board)
        board[(x, y)] = 'empty'
        board[((x + x3) // 2, (y + y3) // 2)] = 'empty'
        board[(x3, y3)] = 'peg'
        facts = {('cell', _num(a), _num(b), c) for (a, b), c in board.items()}
        if pegs > 1:
            facts.add(('pegs', _num(pegs - 1)))
        return frozenset(facts)


SIMULATORS.update({
    'peg_solitaire': PegSolitaire,
})


class ConnectFour(object):
    """Four in a row on a 7-column, 6-row board with gravity; a full
    board with no line is drawn."""

    roles = ('red', 'yellow')
    COLS, ROWS = 7, 6
    MARK = {'red': 'r', 'yellow': 'y'}
    LINES = ((1, 0), (0, 1), (1, 1), (1, -1))

    def initial(self):
        return frozenset({('cell', _num(c), _num(r), 'b')
                          for c in range(1, 8) for r in range(1, 7)}
                         | {('control', 'red')})

    @staticmethod
    def _read(state):
        board = {(int(f[1]), int(f[2])): f[3] for f in state
                 if f[0] == 'cell'}
        return board, [f[1] for f in state if f[0] == 'control'][0]

    def _line(self, board, w):
        for (c, r), v in board.items():
            if v != w:
                continue
            for dc, dr in self.LINES:
                if all(board.get((c + k * dc, r + k * dr)) == w
                       for k in range(1, 4)):
                    return True
        return False

    def _landing(self, board, c):
        for r in range(1, self.ROWS + 1):
            if board.get((c, r)) == 'b':
                return r
        return None

    def legal(self, state, role):
        board, control = self._read(state)
        if role != control:
            return ['noop']
        return [('drop', _num(c)) for c in range(1, self.COLS + 1)
                if self._landing(board, c)]

    def terminal(self, state):
        board, _c = self._read(state)
        return (self._line(board, 'r') or self._line(board, 'y')
                or 'b' not in board.values())

    def goals(self, state):
        board, _c = self._read(state)
        if self._line(board, 'r'):
            return {'red': {100}, 'yellow': {0}}
        if self._line(board, 'y'):
            return {'red': {0}, 'yellow': {100}}
        return {'red': {50}, 'yellow': {50}}

    def next(self, state, moves):
        board, control = self._read(state)
        c = int(moves[control][1])
        board = dict(board)
        board[(c, self._landing(board, c))] = self.MARK[control]
        other = 'yellow' if control == 'red' else 'red'
        return frozenset({('cell', _num(a), _num(b), v)
                          for (a, b), v in board.items()}
                         | {('control', other)})


SIMULATORS.update({
    'connect_four': ConnectFour,
})


class LightCycles(object):
    """Three light cycles on a 5x5 grid, moving at once; every visited
    cell is a wall; the last rider left wins, riders crashing together
    at the end share 50."""

    roles = ('red', 'green', 'blue')
    N = 5
    STEP = {'north': (0, 1), 'south': (0, -1), 'east': (1, 0),
            'west': (-1, 0)}

    def initial(self):
        starts = {'red': (1, 1), 'green': (5, 1), 'blue': (3, 5)}
        facts = {('at', p, _num(x), _num(y)) for p, (x, y) in starts.items()}
        facts |= {('wall', _num(x), _num(y)) for x, y in starts.values()}
        return frozenset(facts)

    @staticmethod
    def _read(state):
        at = {f[1]: (int(f[2]), int(f[3])) for f in state if f[0] == 'at'}
        walls = {(int(f[1]), int(f[2])) for f in state if f[0] == 'wall'}
        fell = {f[1] for f in state if f[0] == 'fell'}
        return at, walls, fell

    def legal(self, state, role):
        at, _w, _f = self._read(state)
        if role not in at:
            return ['noop']
        return sorted(('move', d) for d in self.STEP)

    def terminal(self, state):
        return len(self._read(state)[0]) <= 1

    def goals(self, state):
        at, _w, fell = self._read(state)
        if at:
            return {p: {100 if p in at else 0} for p in self.roles}
        return {p: {50 if p in fell else 0} for p in self.roles}

    def next(self, state, moves):
        at, walls, _f = self._read(state)
        target = {}
        for p, (x, y) in at.items():
            dx, dy = self.STEP[moves[p][1]]
            target[p] = (x + dx, y + dy)
        crashed = set()
        for p, (x, y) in target.items():
            if not (1 <= x <= self.N and 1 <= y <= self.N) \
                    or (x, y) in walls \
                    or any(q != p and t == (x, y) for q, t in target.items()):
                crashed.add(p)
        facts = {('wall', _num(x), _num(y)) for x, y in walls}
        for p, (x, y) in target.items():
            if p in crashed:
                facts.add(('fell', p))
            else:
                facts |= {('at', p, _num(x), _num(y)),
                          ('wall', _num(x), _num(y))}
        return frozenset(facts)


SIMULATORS.update({
    'light_cycles_3p': LightCycles,
})


class TricksMini(object):
    """Three players, nine cards (three suits of ranks 1-3) dealt by
    chance; follow suit; hearts are trumps; three tricks; the payoff is
    100 x tricks / 3, rounded."""

    roles = ('north', 'east', 'west', 'random')
    PLAYERS = ('north', 'east', 'west')
    SEAT = {'north': 'east', 'east': 'west', 'west': 'north'}
    DEAL_TO = {9: 'north', 8: 'east', 7: 'west', 6: 'north', 5: 'east',
               4: 'west', 3: 'north', 2: 'east', 1: 'west'}
    CARDS = tuple((s, r) for s in ('clubs', 'hearts', 'spades')
                  for r in ('1', '2', '3'))
    SHARE = {0: 0, 1: 33, 2: 67, 3: 100}

    def initial(self):
        return frozenset({('todeal', '9')}
                         | {('won', p, '0') for p in self.PLAYERS})

    @staticmethod
    def _one(state, name):
        got = [f[1] for f in state if f[0] == name]
        return got[0] if got else None

    def _read(self, state):
        hands = {p: set() for p in self.PLAYERS}
        for f in state:
            if f[0] == 'hand':
                hands[f[1]].add((f[2], f[3]))
        played = {f[1]: (f[2], f[3]) for f in state if f[0] == 'played'}
        won = {f[1]: int(f[2]) for f in state if f[0] == 'won'}
        todeal = self._one(state, 'todeal')
        return (hands, played, won, int(todeal) if todeal else None,
                self._one(state, 'control'), self._one(state, 'leader'),
                self._one(state, 'led'))

    def legal(self, state, role):
        hands, _p, _w, todeal, control, _l, led = self._read(state)
        if todeal:
            if role == 'random':
                dealt = set().union(*hands.values())
                return sorted(('deal',) + c for c in self.CARDS
                              if c not in dealt)
            return ['noop']
        if role != control:
            return ['noop']
        hand = hands[role]
        if led and any(s == led for s, _r in hand):
            hand = {c for c in hand if c[0] == led}
        return sorted(('play',) + c for c in hand)

    def terminal(self, state):
        hands, _p, _w, todeal, _c, _l, _led = self._read(state)
        return not todeal and not any(hands.values())

    def goals(self, state):
        won = self._read(state)[2]
        out = {p: {self.SHARE[won[p]]} for p in self.PLAYERS}
        out['random'] = {0}
        return out

    @staticmethod
    def _winner(cards, led):
        def key(item):
            _p, (s, r) = item
            return (s == 'hearts', s == led, r)
        return max(cards.items(), key=key)[0]

    def next(self, state, moves):
        hands, played, won, todeal, control, leader, led = \
            self._read(state)
        hands = {p: set(h) for p, h in hands.items()}
        facts = set()
        if todeal:
            card = moves['random'][1:]
            hands[self.DEAL_TO[todeal]].add(card)
            if todeal > 1:
                facts.add(('todeal', _num(todeal - 1)))
            else:
                facts |= {('control', 'north'), ('leader', 'north')}
        else:
            card = moves[control][1:]
            hands[control].discard(card)
            played = dict(played)
            played[control] = card
            led = led or card[0]
            if self.SEAT[control] == leader:
                w = self._winner(played, led)
                won = dict(won)
                won[w] += 1
                facts |= {('control', w), ('leader', w)}
            else:
                facts |= {('control', self.SEAT[control]),
                          ('leader', leader), ('led', led)}
                facts |= {('played', p) + c for p, c in played.items()}
        for p, h in hands.items():
            facts |= {('hand', p) + c for c in h}
        facts |= {('won', p, _num(n)) for p, n in won.items()}
        return frozenset(facts)


SIMULATORS.update({
    'tricks_mini': TricksMini,
})


class RaceDice(object):
    """A backgammon-like race: three checkers each over twelve points in
    opposite directions, two dice of 1-3 played one at a time, blocks of
    two, hits of a single checker, bearing off from the last three
    points; both dice must be played if possible, else the larger."""

    roles = ('red', 'blue', 'random')
    PLAYERS = ('red', 'blue')
    OTHER = {'red': 'blue', 'blue': 'red'}

    def initial(self):
        facts = {('control', 'red')}
        for p in self.PLAYERS:
            for i in range(14):
                facts.add(('cnt', p, _num(i), '3' if i == 0 else '0'))
        return frozenset(facts)

    def _read(self, state):
        cnt = {p: [0] * 14 for p in self.PLAYERS}
        for f in state:
            if f[0] == 'cnt':
                cnt[f[1]][int(f[2])] = int(f[3])
        slots = {f[1]: int(f[2]) for f in state if f[0] == 'slot'}
        control = [f[1] for f in state if f[0] == 'control'][0]
        return cnt, slots, control

    def _apply(self, cnt, p, i, d):
        """The counts after p moves a checker from i by d (no checks)."""
        cnt = {q: list(v) for q, v in cnt.items()}
        j = min(i + d, 13)
        cnt[p][i] -= 1
        cnt[p][j] += 1
        q = self.OTHER[p]
        if j <= 12 and cnt[q][13 - j] == 1:
            cnt[q][13 - j] = 0
            cnt[q][0] += 1
        return cnt

    def _moves(self, cnt, p, d):
        """Checkers (their points) that can move by d."""
        mine, theirs = cnt[p], cnt[self.OTHER[p]]
        home = all(mine[k] == 0 for k in range(10))
        out = []
        for i in range(13):
            if not mine[i]:
                continue
            j = i + d
            if j <= 12:
                if theirs[13 - j] < 2:
                    out.append(i)
            elif home and (j == 13 or not any(mine[k] for k in range(i))):
                out.append(i)
        return out

    def _plays(self, cnt, p, slots):
        values = sorted(slots.values())
        if len(values) == 1:
            return [(i, values[0]) for i in self._moves(cnt, p, values[0])]
        firsts = {(i, d) for d, e in ((values[0], values[1]),
                                      (values[1], values[0]))
                  for i in self._moves(cnt, p, d)
                  if self._moves(self._apply(cnt, p, i, d), p, e)}
        if firsts:
            return sorted(firsts)
        for d in sorted(set(values), reverse=True):
            single = self._moves(cnt, p, d)
            if single:
                return [(i, d) for i in single]
        return []

    def legal(self, state, role):
        cnt, slots, control = self._read(state)
        if role == 'random':
            if slots:
                return ['noop']
            return sorted(('roll', _num(a), _num(b)) for a in (1, 2, 3)
                          for b in (1, 2, 3))
        if role != control or not slots:
            return ['noop']
        plays = self._plays(cnt, role, slots)
        if not plays:
            return ['pass']
        return sorted(('move', _num(i), _num(d)) for i, d in plays)

    def _winner(self, state):
        cnt = self._read(state)[0]
        won = [p for p in self.PLAYERS if cnt[p][13] == 3]
        return won[0] if won else None

    def terminal(self, state):
        return self._winner(state) is not None

    def goals(self, state):
        w = self._winner(state)
        return {'red': {100 if w == 'red' else 0},
                'blue': {100 if w == 'blue' else 0}, 'random': {0}}

    def next(self, state, moves):
        cnt, slots, control = self._read(state)
        slots = dict(slots)
        if not slots:
            _r, a, b = moves['random']
            slots = {'a': int(a), 'b': int(b)}
        else:
            move = moves[control]
            if move == 'pass':
                slots = {}
            else:
                i, d = int(move[1]), int(move[2])
                cnt = self._apply(cnt, control, i, d)
                del slots['a' if slots.get('a') == d else 'b']
            if not slots:
                control = self.OTHER[control]
        facts = {('control', control)}
        facts |= {('slot', s, _num(v)) for s, v in slots.items()}
        for p in self.PLAYERS:
            facts |= {('cnt', p, _num(i), _num(n))
                      for i, n in enumerate(cnt[p])}
        return frozenset(facts)


SIMULATORS.update({
    'race_dice': RaceDice,
})


class DropShogiMini(object):
    """Our own drop shogi on 3 columns x 4 rows: chief, runner, leaper,
    soldier (promoting to captain on the far row); captures go to the
    hand and may be dropped; capturing the chief wins; no move loses;
    a fourth occurrence of a position draws."""

    roles = ('south', 'north')
    OTHER = {'south': 'north', 'north': 'south'}
    KING = tuple((dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                 if (dx, dy) != (0, 0))
    CODE = {('south', 'chief'): 'sc', ('south', 'runner'): 'sr',
            ('south', 'leaper'): 'sl', ('south', 'soldier'): 'ss',
            ('south', 'captain'): 'sk', ('north', 'chief'): 'nc',
            ('north', 'runner'): 'nr', ('north', 'leaper'): 'nl',
            ('north', 'soldier'): 'ns', ('north', 'captain'): 'nk'}
    HAND = ('runner', 'leaper', 'soldier')
    SQUARES = tuple((x, y) for y in range(1, 5) for x in range(1, 4))

    def initial(self):
        facts = {('control', 'south')}
        for x, y, p, k in ((1, 1, 'south', 'runner'), (2, 1, 'south', 'chief'),
                           (3, 1, 'south', 'leaper'),
                           (3, 2, 'south', 'soldier'),
                           (3, 4, 'north', 'runner'), (2, 4, 'north', 'chief'),
                           (1, 4, 'north', 'leaper'),
                           (1, 3, 'north', 'soldier')):
            facts.add(('at', _num(x), _num(y), p, k))
        facts |= {('hand', p, k, '0') for p in self.roles for k in self.HAND}
        return frozenset(facts)

    def _read(self, state):
        board = {(int(f[1]), int(f[2])): (f[3], f[4]) for f in state
                 if f[0] == 'at'}
        hand = {(f[1], f[2]): int(f[3]) for f in state if f[0] == 'hand'}
        control = [f[1] for f in state if f[0] == 'control'][0]
        seen = {f[1]: int(f[2]) for f in state if f[0] == 'seen'}
        return board, hand, control, seen

    @staticmethod
    def _on(x, y):
        return 1 <= x <= 3 and 1 <= y <= 4

    def _targets(self, board, p, x, y, kind):
        if kind in ('chief', 'captain'):
            cands = [(x + dx, y + dy) for dx, dy in self.KING]
        elif kind == 'soldier':
            cands = [(x, y + (1 if p == 'south' else -1))]
        elif kind == 'leaper':
            cands = [(x + dx, y + dy) for dx in (-2, 2) for dy in (-2, 2)]
        else:
            cands = []
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                a, b = x + dx, y + dy
                while self._on(a, b):
                    cands.append((a, b))
                    if (a, b) in board:
                        break
                    a, b = a + dx, b + dy
        return [(a, b) for a, b in cands if self._on(a, b)
                and board.get((a, b), (None,))[0] != p]

    def _far(self, p):
        return 4 if p == 'south' else 1

    def _moves(self, board, hand, p):
        out = []
        for (x, y), (q, k) in board.items():
            if q == p:
                out += [('move', _num(x), _num(y), _num(a), _num(b))
                        for a, b in self._targets(board, p, x, y, k)]
        for k in self.HAND:
            if hand[(p, k)]:
                out += [('drop', k, _num(x), _num(y))
                        for x, y in self.SQUARES if (x, y) not in board
                        and not (k == 'soldier' and y == self._far(p))]
        return out

    def _position(self, board, hand, control):
        cells = tuple(self.CODE[board[s]] if s in board else 'e'
                      for s in self.SQUARES)
        hands = tuple(_num(hand[(p, k)]) for p in self.roles
                      for k in self.HAND)
        return ('pos',) + cells + hands + (control,)

    def _loser(self, state):
        board, hand, control, seen = self._read(state)
        for p in self.roles:
            if (p, 'chief') not in board.values():
                return p
        if not self._moves(board, hand, control):
            return control
        return None

    def _repeated(self, state):
        board, hand, control, seen = self._read(state)
        return seen.get(self._position(board, hand, control)) == 3

    def legal(self, state, role):
        board, hand, control, _s = self._read(state)
        if role != control:
            return ['noop']
        return sorted(self._moves(board, hand, role))

    def terminal(self, state):
        return self._loser(state) is not None or self._repeated(state)

    def goals(self, state):
        loser = self._loser(state)
        if loser:
            return {loser: {0}, self.OTHER[loser]: {100}}
        return {p: {50} for p in self.roles}

    def next(self, state, moves):
        board, hand, control, seen = self._read(state)
        here = self._position(board, hand, control)
        seen = dict(seen)
        seen[here] = seen.get(here, 0) + 1
        board, hand = dict(board), dict(hand)
        move = moves[control]
        if move[0] == 'drop':
            _d, k, x, y = move
            board[(int(x), int(y))] = (control, k)
            hand[(control, k)] -= 1
        else:
            x, y, a, b = (int(v) for v in move[1:])
            _p, kind = board.pop((x, y))
            if (a, b) in board:
                taken = board[(a, b)][1]
                taken = 'soldier' if taken == 'captain' else taken
                if taken != 'chief':
                    hand[(control, taken)] += 1
            if kind == 'soldier' and b == self._far(control):
                kind = 'captain'
            board[(a, b)] = (control, kind)
        facts = {('control', self.OTHER[control])}
        facts |= {('at', _num(x), _num(y), p, k)
                  for (x, y), (p, k) in board.items()}
        facts |= {('hand', p, k, _num(n)) for (p, k), n in hand.items()}
        facts |= {('seen', s, _num(n)) for s, n in seen.items()}
        return frozenset(facts)


SIMULATORS.update({
    'drop_shogi_mini': DropShogiMini,
})


class DobutsuShogi(DropShogiMini):
    """Dobutsu shogi, the real rules (pieces named by their moves):
    lion, giraffe, elephant, chick promoting to hen; drops anywhere empty;
    catching the lion or a lion safe on the far row wins; no move loses;
    a third occurrence of a position draws."""

    CODE = {('south', 'lion'): 'sl', ('south', 'giraffe'): 'sg',
            ('south', 'elephant'): 'se', ('south', 'chick'): 'sc',
            ('south', 'hen'): 'sh', ('north', 'lion'): 'nl',
            ('north', 'giraffe'): 'ng', ('north', 'elephant'): 'ne',
            ('north', 'chick'): 'nc', ('north', 'hen'): 'nh'}
    HAND = ('giraffe', 'elephant', 'chick')
    ORTH = ((1, 0), (-1, 0), (0, 1), (0, -1))
    DIAG = ((1, 1), (1, -1), (-1, 1), (-1, -1))

    def initial(self):
        facts = {('control', 'south')}
        for x, y, p, k in ((1, 1, 'south', 'elephant'),
                           (2, 1, 'south', 'lion'),
                           (3, 1, 'south', 'giraffe'),
                           (2, 2, 'south', 'chick'),
                           (3, 4, 'north', 'elephant'),
                           (2, 4, 'north', 'lion'),
                           (1, 4, 'north', 'giraffe'),
                           (2, 3, 'north', 'chick')):
            facts.add(('at', _num(x), _num(y), p, k))
        facts |= {('hand', p, k, '0') for p in self.roles for k in self.HAND}
        return frozenset(facts)

    def _targets(self, board, p, x, y, kind):
        fwd = 1 if p == 'south' else -1
        steps = {'lion': self.ORTH + self.DIAG, 'giraffe': self.ORTH,
                 'elephant': self.DIAG, 'chick': ((0, fwd),),
                 'hen': self.ORTH + ((1, fwd), (-1, fwd))}[kind]
        return [(x + dx, y + dy) for dx, dy in steps
                if self._on(x + dx, y + dy)
                and board.get((x + dx, y + dy), (None,))[0] != p]

    def _moves(self, board, hand, p):
        out = []
        for (x, y), (q, k) in board.items():
            if q == p:
                out += [('move', _num(x), _num(y), _num(a), _num(b))
                        for a, b in self._targets(board, p, x, y, k)]
        for k in self.HAND:
            if hand[(p, k)]:
                out += [('drop', k, _num(x), _num(y))
                        for x, y in self.SQUARES if (x, y) not in board]
        return out

    def _loser(self, state):
        board, hand, control, _s = self._read(state)
        for p in self.roles:
            if (p, 'lion') not in board.values():
                return p
        for (x, y), (q, k) in board.items():
            if q == control and k == 'lion' and y == self._far(control):
                return self.OTHER[control]
        if not self._moves(board, hand, control):
            return control
        return None

    def _repeated(self, state):
        board, hand, control, seen = self._read(state)
        return seen.get(self._position(board, hand, control)) == 2

    def next(self, state, moves):
        board, hand, control, seen = self._read(state)
        here = self._position(board, hand, control)
        seen = dict(seen)
        seen[here] = seen.get(here, 0) + 1
        board, hand = dict(board), dict(hand)
        move = moves[control]
        if move[0] == 'drop':
            _d, k, x, y = move
            board[(int(x), int(y))] = (control, k)
            hand[(control, k)] -= 1
        else:
            x, y, a, b = (int(v) for v in move[1:])
            _p, kind = board.pop((x, y))
            if (a, b) in board:
                taken = board[(a, b)][1]
                taken = 'chick' if taken == 'hen' else taken
                if taken != 'lion':
                    hand[(control, taken)] += 1
            if kind == 'chick' and b == self._far(control):
                kind = 'hen'
            board[(a, b)] = (control, kind)
        facts = {('control', self.OTHER[control])}
        facts |= {('at', _num(x), _num(y), p, k)
                  for (x, y), (p, k) in board.items()}
        facts |= {('hand', p, k, _num(n)) for (p, k), n in hand.items()}
        facts |= {('seen', s, _num(n)) for s, n in seen.items()}
        return frozenset(facts)


SIMULATORS.update({
    'dobutsu_shogi': DobutsuShogi,
})
