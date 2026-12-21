"""Paper A's held-out games of BATCH 3 (#584, 2026-12-15): Go on 5x5,
Gardner's minichess, a mini Stratego, a mini Colonel Blotto, dominoes
with a double-three set and a sealed-bid auction. Each agrees with its
plain-Python simulator, the comparison fails on mutants, hand-built
positions give the answers the rules in plain words give, every game
ends by its own rules, and no number table is reached at its top. The
guard, fingerprints, plain words and packets are pinned in
test_paper_a_heldout_games.py, the sheets in
test_paper_a_heldout_references.py.

No ply limit is used anywhere here: every game ends by its own rules.
Lengths over 1,000 simulator games to their natural end (median / p95 /
longest plies): Go 34 / 71 / 114, minichess 211 / 346 / 561, Stratego
28 / 53 / 89, Blotto 3 / 3 / 3, dominoes 12 / 18 / 22, Yahtzee 297 / 320
/ 339, auction 4 / 4 / 4.

Both implementations of each game were written by Claude, so agreement
rules out encoding slips, not a shared misreading of the rules. No
grouping method is run here, and none may be (the guard refuses).
"""

import random

import pytest

import lgref  # noqa: F401  (puts src/ on the path)
from lgref.bench import catalog, probes, wellformed
from lgref.bench.simulators import SIMULATORS
from lgref.identify.clauses import load

BATCH3 = ('go_5x5', 'gardner_minichess', 'stratego_mini',
          'colonel_blotto_mini', 'dominoes_double3', 'yahtzee',
          'sealed_bid_auction', 'monopoly')
STATEMENTS = {'go_5x5': 145, 'gardner_minichess': 300, 'stratego_mini': 81,
              'colonel_blotto_mini': 39, 'dominoes_double3': 131,
              'sealed_bid_auction': 64, 'yahtzee': 262, 'monopoly': 796}
#: Every reachable state, visited exhaustively.
REACHABLE = {'colonel_blotto_mini': 20, 'sealed_bid_auction': 585}
#: Random games compared with the simulator, each to its natural end.
GAMES = {'go_5x5': 60, 'gardner_minichess': 25, 'stratego_mini': 150,
         'dominoes_double3': 150, 'yahtzee': 25}
NO_LIMIT = 10 ** 6


def _text(game):
    with open(catalog.game_path(game)) as handle:
        return handle.read()


def _gdl_at(game, facts):
    return wellformed.at(wellformed.open_game(_text(game)),
                         frozenset(probes._state(facts)))


def test_the_third_batch():
    assert catalog.HELDOUT_BATCH_3 == BATCH3
    assert all(catalog.game(g).split == 'heldout' for g in BATCH3)
    families = {catalog.game(g).family for g in BATCH3}
    assert len(families) == 8
    others = {g.family for g in catalog.GAMES
              if g.name not in BATCH3 and g.split != 'heldout'}
    assert not families & others


@pytest.mark.parametrize('game', BATCH3)
def test_infix_loads_and_starts_open(game):
    text = _text(game)
    assert '(<=' not in text and 'HELD-OUT' in text and '#584' in text
    assert len(load(catalog.game_path(game))) == STATEMENTS[game]
    start = wellformed.open_game(text)
    assert not start.is_terminal()
    assert all(start.legal_moves(r) for r in start.roles)


@pytest.mark.parametrize('game', sorted(REACHABLE))
def test_agrees_with_simulator_on_every_reachable_state(game):
    text = _text(game)
    states, mode = wellformed.walk(text, exhaustive=True, limit=NO_LIMIT)
    assert mode == 'exhaustive' and len(states) == REACHABLE[game]
    assert wellformed.check(text, states, SIMULATORS[game]()) == []


@pytest.mark.parametrize('game', sorted(GAMES))
def test_agrees_with_simulator_on_random_games(game):
    text = _text(game)
    states, _mode = wellformed.walk(text, games=GAMES[game], seed=3,
                                    max_plies=NO_LIMIT)
    assert len(states) > 900
    assert wellformed.check(text, states, SIMULATORS[game]()) == []


@pytest.mark.parametrize('game,old,new', [
    ('go_5x5', ' & ~true(ko(A,B))', ''),
    ('go_5x5', 'area(P,X,Y) :- true(cell(X,Y,P)) & stone(P)\n', ''),
    ('gardner_minichess', 'promo(knight)\n', ''),
    ('gardner_minichess', 'slides(bishop,D) :- diag(D)',
     'slides(bishop,D) :- orth(D)'),
    ('stratego_mini', 'beats(3,1)\n', ''),
    ('stratego_mini', 'wins(P) :- attack(P,K,Q,flag)\n', ''),
    ('colonel_blotto_mini', 'more(M,N) :- succ(K,M) & more(K,N)\n', ''),
    ('colonel_blotto_mini', 'plus(S,C,5)', 'plus(S,C,4)'),
    ('dominoes_double3', 'dealto(3,south)', 'dealto(3,north)'),
    ('dominoes_double3', 'lighter(P) :- pips(P,10,S) & opponent(P,Q) & '
     'pips(Q,10,T) & more(T,S)', 'lighter(P) :- pips(P,10,S) & '
     'opponent(P,Q) & pips(Q,10,T) & more(S,T)'),
    ('yahtzee', 'run4 :- has(3) & has(4) & has(5) & has(6)\n', ''),
    ('yahtzee', 'tens(5,0,5)', 'tens(5,0,4)'),
    ('sealed_bid_auction', 'coin(4)\n', ''),
    ('sealed_bid_auction', 'does(Q,bid(A)) & does(random,toss(P))',
     'does(Q,bid(A)) & does(random,toss(Q))'),
])
def test_simulator_comparison_fails_on_a_mutant(game, old, new):
    text = _text(game)
    assert text.count(old) == 1
    mutant = text.replace(old, new)
    states, mode = wellformed.walk(mutant, exhaustive=True, limit=3000)
    if mode != 'exhaustive':
        states, _mode = wellformed.walk(mutant, games=GAMES.get(game, 40),
                                        seed=0, max_plies=NO_LIMIT)
    assert wellformed.check(mutant, states, SIMULATORS[game]())


# ---- natural ends and number tables ----------------------------------------

def _play(game, n):
    sim = SIMULATORS[game]()
    out = []
    for i in range(n):
        rng = random.Random(9000 + i)
        state, plies = sim.initial(), 0
        while not sim.terminal(state):
            state = sim.next(state, {r: rng.choice(sim.legal(state, r))
                                     for r in sim.roles})
            plies += 1
        out.append((plies, state))
    return out


def test_bounded_games_end_by_their_structure():
    """Blotto has three rounds, the auction two items; dominoes cannot
    outlast its ten tiles (each ply deals, lays or draws one, or passes,
    and two passes in a row block the game)."""
    assert {p for p, _s in _play('colonel_blotto_mini', 100)} == {3}
    assert {p for p, _s in _play('sealed_bid_auction', 100)} == {4}
    assert max(p for p, _s in _play('dominoes_double3', 300)) <= 30


def test_repetition_games_end_and_their_tables_are_never_topped():
    """Go, minichess and Stratego have finitely many positions and a
    repetition rule, so every play ends. Minichess's 75-move count stops
    at 150 (its table goes to 151), its record at four earlier
    occurrences; Go's area count stays within 25 (the table goes to
    26)."""
    sim = SIMULATORS['gardner_minichess']()
    for _p, state in _play('gardner_minichess', 60):
        _b, _c, quiet, seen = sim._read(state)
        assert quiet <= 150 and max(list(seen.values()) + [0]) <= 4
    go = SIMULATORS['go_5x5']()
    for _p, state in _play('go_5x5', 200):
        board = go._read(state)[0]
        assert go._area(board, 'black') + go._area(board, 'white') <= 25
    assert max(p for p, _s in _play('stratego_mini', 300)) < 1000


# ---- hand-built positions whose answers follow from the rules -------------

def _go(stones, control='black', extra=''):
    cells = ['cell({},{},{})'.format(x, y, stones.get((x, y), 'empty'))
             for x in range(1, 6) for y in range(1, 6)]
    return ' '.join(cells + ['control({})'.format(control)] + extra.split())


def test_go_capture_ko_and_suicide():
    # a ko: black takes the white stone on (2,1) by playing (1,1)... set
    # up so that the capture leaves the capturing stone in atari
    stones = {(2, 1): 'white', (3, 1): 'black', (2, 2): 'black',
              (1, 2): 'white'}
    game = _gdl_at('go_5x5', _go(stones))
    assert ('place', '1', '1') in game.legal_moves('black')
    after = wellformed.successor(game, game.state, {
        'black': ('place', '1', '1'), 'white': 'noop'})
    assert ('cell', '2', '1', 'empty') in after
    assert ('ko', '2', '1') in after
    wellformed.at(game, after)
    assert ('place', '2', '1') not in game.legal_moves('white')
    # suicide is not allowed
    game = _gdl_at('go_5x5', _go({(2, 1): 'white', (1, 2): 'white'}))
    assert ('place', '1', '1') not in game.legal_moves('black')


def test_go_area_scoring_after_two_passes():
    wall = {(3, y): 'black' for y in range(1, 6)}
    wall.update({(4, y): 'white' for y in range(1, 6)})
    game = _gdl_at('go_5x5', _go(wall, extra='passedtwice'))
    assert game.is_terminal()
    # black: 5 stones + 10 points; white: 5 stones + 5 points
    assert wellformed.goal_values(game, 'black') == {100}
    assert wellformed.goal_values(game, 'white') == {0}


def _chess(pieces, control='white', extra=''):
    facts = ['at({},{},{},{})'.format(x, y, c, k)
             for (x, y), (c, k) in pieces.items()]
    return ' '.join(facts + ['control({})'.format(control), 'quiet(0)'] +
                    extra.split())


def test_minichess_mate_stalemate_pin_and_promotion():
    mate = {(1, 5): ('black', 'king'), (2, 4): ('white', 'queen'),
            (3, 3): ('white', 'king')}
    game = _gdl_at('gardner_minichess', _chess(mate, 'black'))
    assert game.is_terminal()
    assert wellformed.goal_values(game, 'white') == {100}
    stale = {(1, 5): ('black', 'king'), (2, 3): ('white', 'queen'),
             (3, 3): ('white', 'king')}
    game = _gdl_at('gardner_minichess', _chess(stale, 'black'))
    assert game.is_terminal()
    assert wellformed.goal_values(game, 'black') == {50}
    pin = {(1, 1): ('white', 'king'), (1, 2): ('white', 'rook'),
           (1, 5): ('black', 'rook'), (5, 5): ('black', 'king')}
    game = _gdl_at('gardner_minichess', _chess(pin))
    assert ('move', '1', '2', '2', '2') not in game.legal_moves('white')
    assert ('move', '1', '2', '1', '5') in game.legal_moves('white')
    promo = {(5, 1): ('white', 'king'), (1, 4): ('white', 'pawn'),
             (5, 5): ('black', 'king')}
    game = _gdl_at('gardner_minichess', _chess(promo))
    moves = game.legal_moves('white')
    assert ('move', '1', '4', '1', '5') not in moves
    assert {m[5] for m in moves if m[0] == 'promote'} == {
        'queen', 'rook', 'bishop', 'knight'}


def test_minichess_75_moves_and_a_pawn_move_resets():
    pieces = {(5, 1): ('white', 'king'), (1, 2): ('white', 'pawn'),
              (5, 5): ('black', 'king')}
    game = _gdl_at('gardner_minichess', _chess(pieces).replace(
        'quiet(0)', 'quiet(149)'))
    after = wellformed.successor(game, game.state, {
        'white': ('move', '5', '1', '4', '1'), 'black': 'noop'})
    assert ('quiet', '150') in after
    wellformed.at(game, after)
    assert game.is_terminal()
    assert wellformed.goal_values(game, 'black') == {50}
    game = _gdl_at('gardner_minichess', _chess(pieces).replace(
        'quiet(0)', 'quiet(149)'))
    after = wellformed.successor(game, game.state, {
        'white': ('move', '1', '2', '1', '3'), 'black': 'noop'})
    assert ('quiet', '0') in after


def test_stratego_battles():
    board = ('at(1,1,south,flag) at(2,2,south,2) at(2,3,north,2) '
             'at(4,4,north,flag) control(south)')
    game = _gdl_at('stratego_mini', board)
    after = wellformed.successor(game, game.state, {
        'south': ('move', '2', '2', '2', '3'), 'north': 'noop'})
    assert not any(f[0] == 'at' and f[1:3] in (('2', '2'), ('2', '3'))
                   for f in after)
    board = ('at(1,1,south,flag) at(3,4,south,1) at(4,4,north,flag) '
             'at(1,4,north,3) control(south)')
    game = _gdl_at('stratego_mini', board)
    after = wellformed.successor(game, game.state, {
        'south': ('move', '3', '4', '4', '4'), 'north': 'noop'})
    wellformed.at(game, after)
    assert game.is_terminal()
    assert wellformed.goal_values(game, 'south') == {100}


def test_dominoes_draw_then_block():
    facts = ('hand(north,0,1) hand(north,2,2) hand(south,0,0) '
             'hand(south,3,3) yard(1,1) ends(1,2) control(south)')
    game = _gdl_at('dominoes_double3', facts)
    assert game.legal_moves('south') == ['draw']
    assert game.legal_moves('random') == [('give', '1', '1')]
    after = wellformed.successor(game, game.state, {
        'south': 'draw', 'random': ('give', '1', '1'), 'north': 'noop'})
    assert ('hand', 'south', '1', '1') in after
    assert ('control', 'south') in after
    blocked = ('hand(north,0,3) hand(south,0,0) hand(south,3,3) ends(1,2) '
               'control(north)')
    game = _gdl_at('dominoes_double3', blocked)
    assert game.is_terminal()
    assert wellformed.goal_values(game, 'north') == {100}


def test_auction_ties_go_to_the_coin():
    state = ('item(1) phase(bidding) coins(red,4) coins(blue,4) '
             'gained(red,0) gained(blue,0) worth(red,3) worth(blue,1)')
    game = _gdl_at('sealed_bid_auction', state)
    after = wellformed.successor(game, game.state, {
        'red': ('bid', '2'), 'blue': ('bid', '2'),
        'random': ('toss', 'blue')})
    assert ('coins', 'blue', '2') in after and ('gained', 'blue', '1') in after
    assert ('coins', 'red', '4') in after


def _yz(dice, filled='', upper='0,0,0', total='0,0,0,0', extra=''):
    facts = ['control(red)', 'rolls(1)']
    facts += ['die({},{})'.format(i, v) for i, v in enumerate(dice, 1)]
    facts += ['filled(red,{})'.format(b) for b in filled.split()]
    facts += ['upper(red,{})'.format(upper), 'upper(blue,0,0,0)',
              'total(red,{})'.format(total), 'total(blue,0,0,0,0)']
    return ' '.join(facts + extra.split())


def _yscore(state, box):
    game = _gdl_at('yahtzee', state)
    after = wellformed.successor(game, game.state, {
        'red': ('score', box), 'blue': 'noop', 'random': 'noop'})
    sim = SIMULATORS['yahtzee']()
    assert after == sim.next(frozenset(probes._state(state)), {
        'red': ('score', box), 'blue': 'noop', 'random': 'noop'})
    return after


def test_yahtzee_upper_bonus_at_63():
    after = _yscore(_yz([6, 6, 6, 2, 1], upper='0,6,0', total='0,0,6,0'),
                    'sixes')
    assert ('upper', 'red', '0', '7', '8') in after
    assert ('total', 'red', '0', '1', '1', '3') in after      # 60+18+35
    assert ('bonused', 'red') in after


def test_yahtzee_joker_and_bonus():
    state = _yz([4, 4, 4, 4, 4], filled='yahtzee', total='0,0,5,0',
                extra='fifty(red)')
    game = _gdl_at('yahtzee', state)
    assert [m for m in game.legal_moves('red') if m[0] == 'score'] == [
        ('score', 'fours')]
    after = _yscore(state, 'fours')
    assert ('total', 'red', '0', '1', '7', '0') in after      # 50+20+100
    # with fours filled, a lower box counts in full: a full house is 25
    state = _yz([4, 4, 4, 4, 4], filled='yahtzee fours', total='0,0,5,0')
    after = _yscore(state, 'full_house')
    assert ('total', 'red', '0', '0', '7', '5') in after
    # a zero in the yahtzee box: joker rules, but no bonus
    state = _yz([2, 2, 2, 2, 2], filled='yahtzee twos ' + ' '.join(
        ('three_kind', 'four_kind', 'full_house', 'small_straight',
         'large_straight', 'chance')))
    game = _gdl_at('yahtzee', state)
    boxes = {m[1] for m in game.legal_moves('red') if m[0] == 'score'}
    assert boxes == {'ones', 'threes', 'fours', 'fives', 'sixes'}


def test_yahtzee_totals_compare_by_digits():
    full = ' '.join('filled({},{})'.format(p, b) for p in ('red', 'blue')
                    for b in ('ones', 'twos', 'threes', 'fours', 'fives',
                              'sixes', 'three_kind', 'four_kind',
                              'full_house', 'small_straight',
                              'large_straight', 'yahtzee', 'chance'))
    state = ('control(red) rolls(1) tofill(1) tofill(2) tofill(3) tofill(4) '
             'tofill(5) upper(red,0,0,0) upper(blue,0,0,0) '
             'total(red,0,1,0,9) total(blue,0,0,9,9) ' + full)
    game = _gdl_at('yahtzee', state)
    assert game.is_terminal()
    assert wellformed.goal_values(game, 'red') == {100}


def test_yahtzee_whole_scorecard_removal_starts_terminal():
    meta, _c = probes.load_full_variants('yahtzee')
    assert 'scorecard' in meta['not_covered']
    text = probes.apply_edits(_text('yahtzee'), [
        {'remove': 'box(C) :- upperbox(F,C)\n'},
        {'remove': 'box(C) :- lowerbox(C)\n'}])
    assert wellformed.open_game(text).is_terminal()


# ---- the "not covered" claims of the full-coverage removals ---------------

def test_dominoes_whole_deal_removal_starts_terminal():
    meta, _c = probes.load_full_variants('dominoes_double3')
    assert 'dealing' in meta['not_covered']
    text = probes.apply_edits(_text('dominoes_double3'),
                              [{'remove': 'init(todeal(6))\n'}])
    assert wellformed.open_game(text).is_terminal()


def test_minichess_whole_moving_removal_is_ill_formed():
    """Without ordinary moves white has none at the start (no pawn can
    promote), but the no-move test reads the safety test, not the legal
    moves, so the start is not over: a non-terminal state with no legal
    move."""
    meta, _c = probes.load_full_variants('gardner_minichess')
    assert 'moving' in meta['not_covered']
    text = probes.apply_edits(_text('gardner_minichess'), [
        {'remove': 'legal(P,move(X,Y,X2,Y2)) :- safe(P,X,Y,X2,Y2) & '
                   '~promoting(P,X,Y,Y2)\n'}])
    start = wellformed.open_game(text)
    assert not start.is_terminal()
    assert start.legal_moves('white') == []
