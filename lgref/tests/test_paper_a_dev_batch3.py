"""Paper A's development games of BATCH 3 (#578, 2026-12-14), added at
the user's decision before V2.3's development verdict: Connect Four
(drop-three's family), a small drop shogi of our own design and
Dobutsu shogi (its family), a dice race, a three-player trick-taking
game, three-player light cycles and peg solitaire on the 33-hole cross.

What is pinned here, and why:

  - the set: the seven are development games, the families are kept in
    one set, the records made before batch 3 are pinned to
    `catalog.DEV_BEFORE_578`;
  - each description is infix, loads and starts open, and agrees with an
    independent plain-Python implementation (`lgref.bench.simulators`) in
    every visited state (seeded random games played to their natural
    end: NO ply limit is used anywhere here). The comparison FAILS on
    mutated descriptions;
  - every game ends by its own rules alone, measured over simulator
    games to their natural end, and no number table is reached at its
    top; for the dice race (which could in principle go on) every
    reachable position can still reach an end (slow test);
  - hand-built positions whose answers follow from the rules in plain
    words, including a solution of peg solitaire replayed in the GDL
    and a fourfold repetition in the drop shogi;
  - the reference sheets (written blind, by hand), their rules, kinds,
    fixed-table verdicts, the "not covered" claim of the full-coverage
    removals, and the plain-words rules and packets.

Both implementations of each game were written by Claude, so agreement
rules out encoding slips, not a misreading of the rules both share.
No grouping method is run here.
"""

import os
import random
import statistics

import pytest
import yaml

import lgref  # noqa: F401  (puts src/ on the path)
from lgref.bench import annotation, catalog, probes, wellformed
from lgref.bench.simulators import SIMULATORS
from lgref.identify.clauses import load

BATCH3 = ('connect_four', 'drop_shogi_mini', 'dobutsu_shogi', 'race_dice',
          'tricks_mini', 'light_cycles_3p', 'peg_solitaire')
#: Statements in each description.
STATEMENTS = {'connect_four': 90, 'drop_shogi_mini': 119, 'dobutsu_shogi': 109,
              'race_dice': 153,
              'tricks_mini': 87, 'light_cycles_3p': 45, 'peg_solitaire': 107}
#: Random games compared with the simulator, each to its natural end.
GAMES = {'connect_four': 80, 'drop_shogi_mini': 80, 'dobutsu_shogi': 100,
         'race_dice': 25,
         'tricks_mini': 120, 'light_cycles_3p': 300, 'peg_solitaire': 60}
#: A bound on plies that no game here comes near; it bounds nothing.
NO_LIMIT = 10 ** 6

RULES = {
    'connect_four': {'dropping', 'gravity', 'alternation', 'lines', 'ending'},
    'drop_shogi_mini': {'chief', 'runner', 'leaper', 'soldier', 'promotion',
                        'moving', 'capturing', 'hand', 'dropping',
                        'alternation', 'repetition', 'chief_capture',
                        'no_move_loss'},
    'dobutsu_shogi': {'lion', 'giraffe', 'elephant', 'chick', 'promotion',
                      'moving', 'capturing', 'hand', 'dropping', 'alternation',
                      'repetition', 'lion_capture', 'try', 'no_move_loss'},
    'race_dice': {'rolling', 'seeing', 'moving', 'blocking', 'hitting',
                  'bearing_off', 'both_dice', 'larger_die', 'passing',
                  'using_dice', 'turns', 'winning'},
    'tricks_mini': {'dealing', 'seeing', 'playing', 'following_suit',
                    'trumps', 'trick_winning', 'leading', 'turns',
                    'scoring', 'ending'},
    'light_cycles_3p': {'moving', 'trails', 'crashing', 'elimination',
                        'winning', 'shared_end'},
    'peg_solitaire': {'jumping', 'ending', 'scoring'},
}

L, R = 'language', 'rule'
#: Fixed tables (state-free at every depth, read by a legal, goal,
#: terminal or next statement), listed by hand from the descriptions.
FIXED_TABLES = {
    'connect_four': {'col': L, 'four': L, 'row': L, 'succ': L},
    'drop_shogi_mini': {'barred': R, 'base': R, 'code': L, 'count': L,
                        'farrow': R, 'forward': L, 'kingstep': R, 'near': L,
                        'opponent': L, 'square': L, 'succ': L, 'two': L},
    'dobutsu_shogi': {'base': R, 'code': L, 'count': L, 'diagstep': L,
                      'farrow': R, 'forward': L, 'near': L, 'opponent': L,
                      'orthstep': L, 'reach': R, 'square': L, 'succ': L},
    'race_dice': {'bigger': L, 'board': L, 'exact': L, 'face': R,
                  'facing': L, 'homept': R, 'lands': L, 'lower': L,
                  'opponent': L, 'outside': R, 'over': L, 'player': L,
                  'succ': L, 'to': L},
    'tricks_mini': {'card': R, 'fewer': L, 'higher': R, 'player': L,
                    'rank': L, 'recipient': R, 'seat': L, 'share': R,
                    'succ': L, 'suit': L},
    'light_cycles_3p': {'heading': L, 'index': L, 'step': L, 'succ': L},
    'peg_solitaire': {'fewer': L, 'index': L, 'line': L, 'scored': R,
                      'succ': L, 'worth': R},
}

#: One way to leave a single peg, in the centre, on the 33-hole cross
#: (found by a depth-first search over the simulator, #578).
PEG_SOLUTION = [
    (2, 4, 4, 4), (3, 2, 3, 4), (1, 3, 3, 3), (1, 5, 1, 3), (3, 4, 3, 2),
    (3, 1, 3, 3), (3, 5, 1, 5), (3, 7, 3, 5), (4, 3, 2, 3), (1, 3, 3, 3),
    (4, 1, 4, 3), (4, 3, 2, 3), (4, 5, 2, 5), (1, 5, 3, 5), (4, 7, 4, 5),
    (4, 5, 2, 5), (6, 3, 4, 3), (5, 1, 5, 3), (5, 3, 3, 3), (2, 3, 4, 3),
    (4, 3, 4, 5), (5, 5, 3, 5), (2, 5, 4, 5), (5, 7, 5, 5), (5, 4, 5, 6),
    (7, 5, 5, 5), (4, 5, 6, 5), (7, 3, 7, 5), (7, 5, 5, 5), (5, 6, 5, 4),
    (6, 4, 4, 4)]


def _text(game):
    with open(catalog.game_path(game)) as handle:
        return handle.read()


def _gdl_at(game, facts):
    return wellformed.at(wellformed.open_game(_text(game)),
                         frozenset(probes._state(facts)))


# ---- the set ------------------------------------------------------------

def test_batch3_are_development_games():
    assert catalog.BATCH3_DEV == BATCH3
    for game in BATCH3:
        assert catalog.game(game).split == 'dev'
        assert game not in catalog.DEV_BEFORE_578
    assert set(catalog.in_split('dev')) == (set(catalog.DEV_BEFORE_578)
                                            | set(BATCH3))
    # each family stays in one set; Connect Four joins drop-three's
    assert catalog.game('connect_four').family == \
        catalog.game('dropthree').family
    families = {catalog.game(g).family for g in BATCH3}
    for game in catalog.GAMES:
        if game.family in families:
            assert game.split == 'dev', game


@pytest.mark.parametrize('game', BATCH3)
def test_infix_loads_and_starts_open(game):
    text = _text(game)
    assert '(<=' not in text and 'DEVELOPMENT' in text and '#578' in text
    assert len(load(catalog.game_path(game))) == STATEMENTS[game]
    start = wellformed.open_game(text)
    assert not start.is_terminal()
    assert all(start.legal_moves(r) for r in start.roles)


def test_kinds_of_game():
    hidden = [g for g in BATCH3 if 'sees(' in _text(g)]
    chance = [g for g in BATCH3 if 'role(random)' in _text(g)]
    assert hidden == chance == ['race_dice', 'tricks_mini']
    roles = {g: len(wellformed.open_game(_text(g)).roles) for g in BATCH3}
    assert roles['peg_solitaire'] == 1 and roles['light_cycles_3p'] == 3
    assert roles['tricks_mini'] == 4


# ---- the descriptions against the simulators ------------------------------

@pytest.mark.parametrize('game', BATCH3)
def test_agrees_with_simulator_on_random_games(game):
    text = _text(game)
    states, _mode = wellformed.walk(text, games=GAMES[game], seed=3,
                                    max_plies=NO_LIMIT)
    assert len(states) > 250
    assert wellformed.check(text, states, SIMULATORS[game]()) == []


def test_light_cycles_agree_on_the_first_three_thousand_states():
    text = _text('light_cycles_3p')
    states, mode = wellformed.walk(text, exhaustive=True, limit=3000)
    assert mode == 'truncated at 3000'
    sim = SIMULATORS['light_cycles_3p']()
    assert wellformed.check(text, states, sim) == []


@pytest.mark.parametrize('game,old,new', [
    ('connect_four', 'succ(R3,R4) & col(C)', 'col(C)'),
    ('connect_four', 'goal(yellow,0) :- line(r)\n', ''),
    ('drop_shogi_mini', 'base(captain,soldier)', 'base(captain,captain)'),
    ('drop_shogi_mini', ' & ~barred(P,K,Y)\nbarred', '\nbarred'),
    ('dobutsu_shogi', 'base(hen,chick)', 'base(hen,hen)'),
    ('dobutsu_shogi', 'farrow(north,1)', 'farrow(north,2)'),
    ('race_dice', ' & ~biggerplay(P,D)', ''),
    ('race_dice', 'bigger(3,1)\n', ''),
    ('tricks_mini', 'share(2,67)', 'share(2,66)'),
    ('tricks_mini', 'recipient(4,west)', 'recipient(4,east)'),
    ('light_cycles_3p', 'crash(P) :- target(P,X,Y) & target(Q,X,Y) & '
     'distinct(P,Q)\n', ''),
    ('light_cycles_3p', 'goal(P,50) :- true(fell(P)) & ~anyone',
     'goal(P,50) :- role(P) & ~anyone'),
    ('peg_solitaire', 'worth(6,50)', 'worth(6,40)'),
    ('peg_solitaire', 'line(X,Y,X,Y2,X,Y3) :- succ(Y2,Y) & succ(Y3,Y2) & '
     'index(X)\n', ''),
])
def test_simulator_comparison_fails_on_a_mutant(game, old, new):
    text = _text(game)
    assert text.count(old) == 1
    mutant = text.replace(old, new)
    states, _mode = wellformed.walk(mutant, games=GAMES[game], seed=0,
                                    max_plies=NO_LIMIT)
    assert wellformed.check(mutant, states, SIMULATORS[game]())


# ---- natural ends --------------------------------------------------------

def _play(game, n, seed):
    sim = SIMULATORS[game]()
    lengths, finals, peaks = [], [], {}
    for i in range(n):
        rng = random.Random(seed + i)
        state, plies = sim.initial(), 0
        while not sim.terminal(state):
            state = sim.next(state, {r: rng.choice(sim.legal(state, r))
                                     for r in sim.roles})
            plies += 1
            for f in state:
                if f[0] in ('hand', 'seen', 'cnt', 'pegs', 'won'):
                    peaks[f[0]] = max(peaks.get(f[0], 0), int(f[-1]))
        lengths.append(plies)
        finals.append(sim.goals(state))
    return lengths, finals, peaks


#: (median, longest bound) of plies, measured over 1,000 simulator games
#: to their natural end (seeds 9000-9999): peg 25 / 30, Connect Four
#: 21 / 42, light cycles 2 / 7, tricks 18 / 18, dice race 104 / 635,
#: drop shogi 12 / 90 (p95: 27, 34, 4, 18, 260, 37).
BOUNDED = {'connect_four': 42, 'light_cycles_3p': 23, 'tricks_mini': 18,
           'peg_solitaire': 31}


@pytest.mark.parametrize('game', sorted(BOUNDED))
def test_bounded_games_end_within_their_own_bound(game):
    """Each ply fills a cell, adds a wall to each surviving rider, plays
    or deals a card, or takes a peg off, so a game cannot outlast its
    board or its deck: 42 cells, 22 open cells, 9 deals and 9 plays, 31
    jumps."""
    lengths, _f, _p = _play(game, 200, 9000)
    assert max(lengths) <= BOUNDED[game]


def test_drop_shogi_ends_and_its_tables_are_never_topped():
    """Positions are finite and the fourfold rule ends any play that
    goes on, so every game ends. No hand ever holds three of a kind (the
    `count` table's top) and the record stops at three earlier
    occurrences, since a fourth ends the game."""
    lengths, finals, peaks = _play('drop_shogi_mini', 300, 9000)
    assert max(lengths) < 1000
    assert peaks['hand'] <= 2 and peaks.get('seen', 0) <= 3
    assert all(f['south'] | f['north'] for f in finals)


def test_dice_race_ends_in_random_play():
    lengths, finals, peaks = _play('race_dice', 200, 9000)
    assert statistics.median(lengths) < 200 and max(lengths) < 5000
    assert peaks['cnt'] <= 3
    assert all(100 in f['red'] | f['blue'] for f in finals)


def _race_turns(sim, key):
    """Every turn-start position reachable from `key` in one whole turn
    (any roll, any legal play of the dice)."""
    red, blue, mover = key
    cnt = {'red': list(red), 'blue': list(blue)}
    out = set()
    for a in (1, 2, 3):
        for b in (1, 2, 3):
            stack = [(cnt, {'a': a, 'b': b})]
            while stack:
                now, slots = stack.pop()
                plays = sim._plays(now, mover, slots)
                if not plays:
                    out.add((tuple(now['red']), tuple(now['blue']),
                             sim.OTHER[mover]))
                    continue
                for i, d in plays:
                    after = sim._apply(now, mover, i, d)
                    left = dict(slots)
                    del left['a' if left.get('a') == d else 'b']
                    if not left or after[mover][13] == 3:
                        out.add((tuple(after['red']), tuple(after['blue']),
                                 sim.OTHER[mover]))
                    else:
                        stack.append((after, left))
    return out


@pytest.mark.slow
def test_every_reachable_dice_race_position_can_end():
    """Measured once (#578): 379,341 reachable turn-start positions, 1,116
    of them ended, every one able to reach an end; about 80 s and 170 MB.
    A position in the middle of a turn reaches a turn-start position by
    finishing the turn, so this covers every reachable state."""
    sim = SIMULATORS['race_dice']()
    start = ((3,) + (0,) * 13, (3,) + (0,) * 13, 'red')
    index, order, preds = {start: 0}, [start], [[]]
    for i, key in enumerate(order):
        if key[0][13] == 3 or key[1][13] == 3:
            continue
        for nxt in _race_turns(sim, key):
            j = index.get(nxt)
            if j is None:
                j = index[nxt] = len(order)
                order.append(nxt)
                preds.append([])
            preds[j].append(i)
    good = [k[0][13] == 3 or k[1][13] == 3 for k in order]
    queue = [j for j, g in enumerate(good) if g]
    while queue:
        for q in preds[queue.pop()]:
            if not good[q]:
                good[q] = True
                queue.append(q)
    assert len(order) == 379341 and all(good)


# ---- hand-built positions whose answers follow from the rules -------------

def test_peg_solitaire_is_solved_in_the_gdl():
    game = wellformed.open_game(_text('peg_solitaire'))
    state = wellformed.position(game)
    for move in PEG_SOLUTION:
        wellformed.at(game, state)
        jump = ('jump',) + tuple(str(v) for v in move)
        assert jump in game.legal_moves('player')
        state = wellformed.successor(game, state, {'player': jump})
    wellformed.at(game, state)
    assert game.is_terminal()
    assert wellformed.goal_values(game, 'player') == {100}
    assert [f for f in state if f[-1] == 'peg'] == [('cell', '4', '4', 'peg')]


def _board(cells, control):
    facts = ['cell({},{},{})'.format(c, r, cells.get((c, r), 'b'))
             for c in range(1, 8) for r in range(1, 7)]
    return ' '.join(facts + ['control({})'.format(control)])


def test_connect_four_diagonal_wins_and_a_full_board_draws():
    diag = {(1, 1): 'y', (2, 1): 'r', (2, 2): 'y', (3, 1): 'r',
            (3, 2): 'r', (3, 3): 'y', (4, 1): 'r', (4, 2): 'r',
            (4, 3): 'r', (4, 4): 'y'}
    game = _gdl_at('connect_four', _board(diag, 'red'))
    assert game.is_terminal()
    assert wellformed.goal_values(game, 'yellow') == {100}
    full = {(c, r): 'r' if ((r - 1) // 2 + (c - 1)) % 2 == 0 else 'y'
            for c in range(1, 8) for r in range(1, 7)}
    game = _gdl_at('connect_four', _board(full, 'red'))
    assert game.is_terminal()
    assert wellformed.goal_values(game, 'red') == {50}
    assert wellformed.goal_values(game, 'yellow') == {50}


def test_light_cycles_swapping_cells_and_a_joint_end():
    # red and green next to each other swap cells: both crash; blue is
    # left alone and wins
    game = _gdl_at('light_cycles_3p', 'at(red,2,2) at(green,3,2) at(blue,3,5) '
                   'wall(2,2) wall(3,2) wall(3,5)')
    after = wellformed.successor(game, game.state, {
        'red': ('move', 'east'), 'green': ('move', 'west'),
        'blue': ('move', 'west')})
    assert ('fell', 'red') in after and ('fell', 'green') in after
    wellformed.at(game, after)
    assert game.is_terminal()
    assert wellformed.goal_values(game, 'blue') == {100}
    # the last two crash into one cell together: they share 50
    game = _gdl_at('light_cycles_3p', 'at(red,1,3) at(blue,3,3) wall(1,3) '
                   'wall(3,3)')
    after = wellformed.successor(game, game.state, {
        'red': ('move', 'east'), 'blue': ('move', 'west'),
        'green': 'noop'})
    wellformed.at(game, after)
    assert game.is_terminal()
    assert [wellformed.goal_values(game, r) for r in
            ('red', 'green', 'blue')] == [{50}, {0}, {50}]


TRICK = ('hand(north,clubs,3) hand(north,spades,2) hand(east,hearts,3) '
         'hand(east,spades,1) hand(west,clubs,2) hand(west,hearts,2) '
         'hand(west,spades,3) won(north,0) won(east,0) won(west,0) '
         'control(west) leader(north) led(clubs) played(north,clubs,1) '
         'played(east,hearts,1)')


def test_tricks_follow_suit_and_a_trump_wins():
    game = _gdl_at('tricks_mini', TRICK)
    assert game.legal_moves('west') == [('play', 'clubs', '2')]
    after = wellformed.successor(game, game.state, {
        'west': ('play', 'clubs', '2'), 'north': 'noop', 'east': 'noop',
        'random': 'noop'})
    assert ('won', 'east', '1') in after and ('control', 'east') in after
    assert not any(f[0] in ('played', 'led') for f in after)


def _race(red, blue, a=None, b=None):
    facts = ['control(red)']
    for who, d in (('red', red), ('blue', blue)):
        facts += ['cnt({},{},{})'.format(who, i, d.get(i, 0))
                  for i in range(14)]
    if a:
        facts.append('slot(a,{})'.format(a))
    if b:
        facts.append('slot(b,{})'.format(b))
    return ' '.join(facts)


def test_dice_race_must_use_both_dice_else_the_larger():
    # bearing the last checker off with the 3 would waste the 1: only
    # 11 to 12 is legal, after which the 3 bears it off
    game = _gdl_at('race_dice', _race({11: 1, 13: 2}, {0: 3}, 1, 3))
    assert game.legal_moves('red') == [('move', '11', '1')]
    # only one die can be played and either could be: the larger
    game = _gdl_at('race_dice', _race({1: 1, 12: 2}, {3: 1, 9: 2}, 2, 1))
    assert game.legal_moves('red') == [('move', '1', '2')]


def test_dice_race_hits_a_single_checker_and_two_block():
    game = _gdl_at('race_dice', _race({1: 1, 0: 2}, {10: 1, 0: 2}, 2, 3))
    after = wellformed.successor(game, game.state, {
        'red': ('move', '1', '2'), 'blue': 'noop', 'random': 'noop'})
    assert ('cnt', 'blue', '0', '3') in after
    assert ('cnt', 'blue', '10', '0') in after
    game = _gdl_at('race_dice', _race({1: 1, 0: 2}, {10: 2, 0: 1}, 2, 3))
    assert ('move', '1', '2') not in game.legal_moves('red')


def test_drop_shogi_promotion_and_drops():
    sim = SIMULATORS['drop_shogi_mini']()
    board = {(2, 1): ('south', 'chief'), (2, 4): ('north', 'chief'),
             (1, 3): ('south', 'soldier'), (3, 4): ('north', 'captain')}
    hands = {(p, k): 0 for p in sim.roles for k in sim.HAND}
    facts = ['at({},{},{},{})'.format(x, y, p, k)
             for (x, y), (p, k) in board.items()]
    facts += ['hand({},{},{})'.format(p, k, n) for (p, k), n in
              hands.items()]
    game = _gdl_at('drop_shogi_mini', ' '.join(facts + ['control(south)']))
    # the soldier steps onto the far row and becomes a captain
    after = wellformed.successor(game, game.state, {
        'south': ('move', '1', '3', '1', '4'), 'north': 'noop'})
    assert ('at', '1', '4', 'south', 'captain') in after
    # a soldier in hand may not be dropped on south's far row
    facts = ['at(2,1,south,chief)', 'at(2,4,north,chief)',
             'hand(south,soldier,1)', 'control(south)']
    facts += ['hand({},{},0)'.format(p, k) for p in sim.roles
              for k in sim.HAND if (p, k) != ('south', 'soldier')]
    game = _gdl_at('drop_shogi_mini', ' '.join(facts))
    drops = [m for m in game.legal_moves('south') if m[0] == 'drop']
    assert ('drop', 'soldier', '1', '3') in drops
    assert not [m for m in drops if m[3] == '4']


def test_drop_shogi_captain_returns_to_hand_as_soldier():
    facts = ['at(2,1,south,chief)', 'at(2,4,north,chief)',
             'at(1,1,south,runner)', 'at(1,3,north,captain)',
             'control(south)']
    facts += ['hand({},{},0)'.format(p, k) for p in ('south', 'north')
              for k in ('runner', 'leaper', 'soldier')]
    game = _gdl_at('drop_shogi_mini', ' '.join(facts))
    after = wellformed.successor(game, game.state, {
        'south': ('move', '1', '1', '1', '3'), 'north': 'noop'})
    assert ('hand', 'south', 'soldier', '1') in after
    assert ('at', '1', '3', 'south', 'runner') in after


def test_drop_shogi_fourth_occurrence_draws():
    """Both chiefs step out and back: the start occurs for the fourth
    time after twelve plies, and the game is drawn."""
    game = wellformed.open_game(_text('drop_shogi_mini'))
    state = wellformed.position(game)
    cycle = [('south', ('move', '2', '1', '2', '2')),
             ('north', ('move', '2', '4', '2', '3')),
             ('south', ('move', '2', '2', '2', '1')),
             ('north', ('move', '2', '3', '2', '4'))]
    for ply in range(12):
        wellformed.at(game, state)
        assert not game.is_terminal(), ply
        mover, move = cycle[ply % 4]
        other = 'north' if mover == 'south' else 'south'
        state = wellformed.successor(game, state, {mover: move,
                                                   other: 'noop'})
    wellformed.at(game, state)
    assert game.is_terminal()
    assert wellformed.goal_values(game, 'south') == {50}
    sim = SIMULATORS['drop_shogi_mini']()
    assert sim.terminal(state) and sim.goals(state)['north'] == {50}


def _dobutsu(board, control='south', hand=None):
    hands = {(p, k): 0 for p in ('south', 'north')
             for k in ('giraffe', 'elephant', 'chick')}
    hands.update(hand or {})
    facts = ['at({},{},{},{})'.format(x, y, p, k)
             for (x, y), (p, k) in board.items()]
    facts += ['hand({},{},{})'.format(p, k, n) for (p, k), n in hands.items()]
    return ' '.join(facts + ['control({})'.format(control)])


def test_dobutsu_try_wins_unless_the_king_is_taken():
    board = {(2, 3): ('south', 'lion'), (3, 2): ('north', 'lion'),
             (1, 4): ('north', 'giraffe')}
    game = _gdl_at('dobutsu_shogi', _dobutsu(board))
    after = wellformed.successor(game, game.state, {
        'south': ('move', '2', '3', '2', '4'), 'north': 'noop'})
    wellformed.at(game, after)
    assert not game.is_terminal()
    # north's giraffe can take the lion on (2,4): north wins
    assert ('move', '1', '4', '2', '4') in game.legal_moves('north')
    taken = wellformed.successor(game, after, {
        'north': ('move', '1', '4', '2', '4'), 'south': 'noop'})
    wellformed.at(game, taken)
    assert game.is_terminal()
    assert wellformed.goal_values(game, 'north') == {100}
    # if north does anything else, south's lion is still there: south wins
    other = wellformed.successor(game, after, {
        'north': ('move', '3', '2', '3', '1'), 'south': 'noop'})
    wellformed.at(game, other)
    assert game.is_terminal()
    assert wellformed.goal_values(game, 'south') == {100}
    sim = SIMULATORS['dobutsu_shogi']()
    assert sim.goals(other)['south'] == {100}


def test_dobutsu_gold_moves_and_a_pawn_dropped_on_the_far_row_stays():
    board = {(2, 2): ('south', 'hen'), (1, 1): ('south', 'lion'),
             (3, 4): ('north', 'lion')}
    game = _gdl_at('dobutsu_shogi',
                   _dobutsu(board, hand={('south', 'chick'): 1}))
    moves = game.legal_moves('south')
    hen = sorted(m[3:] for m in moves if m[:3] == ('move', '2', '2'))
    assert hen == [('1', '2'), ('1', '3'), ('2', '1'), ('2', '3'),
                   ('3', '2'), ('3', '3')]
    assert ('drop', 'chick', '1', '4') in moves
    after = wellformed.successor(game, game.state, {
        'south': ('drop', 'chick', '1', '4'), 'north': 'noop'})
    assert ('at', '1', '4', 'south', 'chick') in after


def test_dobutsu_third_occurrence_draws():
    """Both lions step out and back: the start occurs for the third time
    after eight plies, and the game is drawn."""
    game = wellformed.open_game(_text('dobutsu_shogi'))
    state = wellformed.position(game)
    cycle = [('south', ('move', '2', '1', '1', '2')),
             ('north', ('move', '2', '4', '3', '3')),
             ('south', ('move', '1', '2', '2', '1')),
             ('north', ('move', '3', '3', '2', '4'))]
    for ply in range(8):
        wellformed.at(game, state)
        assert not game.is_terminal(), ply
        mover, move = cycle[ply % 4]
        other = 'north' if mover == 'south' else 'south'
        state = wellformed.successor(game, state, {mover: move,
                                                   other: 'noop'})
    wellformed.at(game, state)
    assert game.is_terminal()
    assert wellformed.goal_values(game, 'north') == {50}


def test_dobutsu_ends_and_its_tables_are_never_topped():
    lengths, finals, peaks = _play('dobutsu_shogi', 300, 9000)
    assert max(lengths) < 1000
    assert peaks['hand'] <= 2 and peaks.get('seen', 0) <= 2


# ---- the reference sheets, kinds and fixed tables ------------------------

@pytest.mark.parametrize('game', BATCH3)
def test_sheet_matches_description_and_is_blind(game):
    sheet = annotation.reference(game)
    assert annotation.check_sheet(sheet) == []
    assert 'Claude' in sheet.author and 'NOT a human' in sheet.author
    assert 'blind' in sheet.author
    assert sheet.meta['issue'] == '#578'
    assert sheet.meta['date'] == '2026-12-14'


@pytest.mark.parametrize('game', BATCH3)
def test_sheet_rules(game):
    membership = annotation.reference(game).membership()
    assert set().union(*membership.values()) - {'setup'} == RULES[game]


def _table(name):
    with open(os.path.join(annotation.REFERENCE_DIR, name)) as handle:
        return yaml.safe_load(handle)


@pytest.mark.parametrize('game', BATCH3)
def test_language_unassigned_and_every_rule_statement_assigned(game):
    table = _table('kinds.yaml')['game_kinds'][game]
    language, ambiguous = set(table['language']), set(table['ambiguous'])
    sheet = annotation.reference(game)
    for row, node in zip(sheet.rows, load(catalog.game_path(game))):
        if node.head_kind == 'role' or node.head_predicate in language:
            assert row['rules'] == [], row
        elif node.head_predicate == 'goal' and 'random' in row['statement']:
            assert row['rules'] == [], row     # chance's fixed payoff
        else:
            assert row['rules'], row
            if node.head_predicate in ambiguous:
                assert 'setup' not in row['rules'], row


@pytest.mark.parametrize('game', BATCH3)
def test_kinds_and_fixed_table_verdicts_agree(game):
    table = _table('kinds.yaml')['game_kinds'][game]
    verdicts = _table('fixed_tables.yaml')['fixed_tables'][game]
    assert {k: v['verdict'] for k, v in verdicts.items()} == \
        FIXED_TABLES[game]
    assert set(table['language']) == {
        k for k, v in FIXED_TABLES[game].items() if v == L}
    assert set(table['ambiguous']) == {
        k for k, v in FIXED_TABLES[game].items() if v == R}


def test_tricks_whole_deal_removal_starts_terminal():
    """Without the deal (its counter, so no deal is ever under way) no
    hand ever holds a card: under the game's own ending the start is
    already terminal, so the whole removal is not a game."""
    meta, _changes = probes.load_full_variants('tricks_mini')
    assert 'dealing' in meta['not_covered']
    text = probes.apply_edits(_text('tricks_mini'),
                              [{'remove': 'init(todeal(9))\n'}])
    assert wellformed.open_game(text).is_terminal()


@pytest.mark.parametrize('game', BATCH3)
def test_plain_words_rules_and_packet(game):
    assert game in annotation.RULES
    words = annotation.RULES[game]
    assert 'WHAT IT ADDS' not in words and '(' not in words.split('.')[0]
    packet = os.path.join(annotation.PACKET_DIR, game)
    with open(os.path.join(packet, 'statements.md')) as handle:
        assert words in handle.read()
    blank = annotation.read_sheet(os.path.join(packet, 'sheet.csv'), game)
    assert all(not r['rules'] for r in blank.rows)
    assert len(blank.rows) == STATEMENTS[game]
