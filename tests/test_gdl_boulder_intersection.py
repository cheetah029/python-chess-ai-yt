"""The GDL agrees: the boulder on the central intersection cannot be
captured or interacted with (issue #464).

User-confirmed rule: while the boulder is still on the central
intersection, where it starts, nothing can capture it or interact with
it, except that it blocks diagonal lines. This lasts until it is moved
off the intersection. That includes the king, which is the only piece
that may capture the boulder once it stands on a square.

In docs/gdl/integrated.gdl the intersection boulder is the fact
boulder_at(intersection), never a cell(F,R,none,boulder), so no rule
that reads cells can see it; its only reader besides the boulder's own
moves is center_crossing_blocked. These tests play every legal move from
hand-built positions through the LGREF reasoner and check that the
intersection boulder survives unchanged. The engine side is in
tests/test_boulder_intersection_untouchable.py.
"""

import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'src'))

from ggp.game import GGPGame  # noqa: E402

INTEGRATED = os.path.join(HERE, '..', 'docs', 'gdl', 'integrated.gdl')
CENTRE = ('d4', 'd5', 'e4', 'e5')
INTERSECTION = {('boulder_at', 'intersection'), ('boulder_first_move',),
                ('boulder_cooldown', '0')}


@pytest.fixture(scope='module')
def game():
    return GGPGame.from_file(INTEGRATED)


def _state(pieces, mover='white', boulder='intersection', extra=()):
    """pieces: {'d4': ('white', 'king')}; queens get base form, royal.
    boulder='intersection', a square name (moved, off cooldown) or None."""
    state = {('control', mover), ('turn_number', '2')}
    for name, (colour, kind) in pieces.items():
        f, r = name[0], name[1]
        state.add(('cell', f, r, colour, kind))
        if kind == 'queen':
            state.add(('queen_form', f, r, 'base'))
            state.add(('queen_royal', f, r))
    if boulder == 'intersection':
        state |= INTERSECTION
    elif boulder is not None:
        state |= {('cell', boulder[0], boulder[1], 'none', 'boulder'),
                  ('boulder_cooldown', '0')}
    return state | set(extra)


def _boulder_facts(state):
    return {f for f in state
            if f[0].startswith('boulder') or (f[0] == 'cell'
                                              and f[-1] == 'boulder')}


def _moves(g, state, player):
    g.state = set(state)
    return [m for m in g.legal_moves(player) if m != 'noop']


def _after(g, state, player, move):
    g.state = set(state)
    other = 'black' if player == 'white' else 'white'
    g.step({player: move, other: 'noop'})
    return g.state


def _assert_untouched_by_every_move(g, state, player):
    moves = _moves(g, state, player)
    before = _boulder_facts(state)
    for move in moves:
        if move[1] == 'boulder':
            continue
        after = _after(g, state, player, move)
        # Cooldown is 0 and stays 0; every boulder fact survives as is.
        assert _boulder_facts(after) == before, move
    return len(moves)


@pytest.mark.parametrize('square', CENTRE)
@pytest.mark.parametrize('colour', ['white', 'black'])
def test_a_king_beside_the_intersection_cannot_take_or_reach_it(
        game, square, colour):
    enemy = 'black' if colour == 'white' else 'white'
    far = 'h8' if colour == 'white' else 'a1'
    state = _state({square: (colour, 'king'), far: (enemy, 'king')},
                   mover=colour)
    king = [m for m in _moves(game, state, colour)
            if m[1] == 'king' and m[2:4] == (square[0], square[1])]
    # 8 steps minus the diagonal across the intersection.
    assert len(king) == 7
    opposite = {'d4': 'e5', 'e5': 'd4', 'd5': 'e4', 'e4': 'd5'}[square]
    assert ('move', 'king', square[0], square[1],
            opposite[0], opposite[1]) not in king
    assert _assert_untouched_by_every_move(game, state, colour) >= 7


@pytest.mark.parametrize('mover', ['white', 'black'])
def test_no_piece_of_either_side_interacts_with_it(game, mover):
    """Every kind of piece around the intersection, base queens (so
    manipulation is on) and captured pieces (so every transformation is
    open)."""
    pieces = {
        'd4': ('white', 'king'), 'e4': ('white', 'queen'),
        'c3': ('white', 'knight'), 'f3': ('white', 'bishop'),
        'c5': ('white', 'rook'), 'b2': ('white', 'pawn'),
        'e5': ('black', 'king'), 'd5': ('black', 'queen'),
        'f6': ('black', 'knight'), 'c6': ('black', 'bishop'),
        'f4': ('black', 'rook'), 'g7': ('black', 'pawn'),
    }
    extra = {('captured_friendly', side, kind)
             for side in ('white', 'black')
             for kind in ('rook', 'bishop', 'knight')}
    state = _state(pieces, mover=mover, extra=extra)
    assert _assert_untouched_by_every_move(game, state, mover) > 30


@pytest.mark.parametrize('form', ['rook', 'bishop', 'knight'])
def test_transformed_queens_do_not_interact_with_it(game, form):
    pieces = {'d4': ('white', 'queen'), 'e5': ('black', 'queen'),
              'a1': ('white', 'king'), 'h8': ('black', 'king')}
    state = _state(pieces)
    state -= {('queen_form', 'd', '4', 'base'),
              ('queen_form', 'e', '5', 'base')}
    state |= {('queen_form', 'd', '4', form), ('queen_form', 'e', '5', form)}
    for mover in ('white', 'black'):
        s = (state - {('control', 'white')}) | {('control', mover)}
        assert _assert_untouched_by_every_move(game, s, mover) > 0


def test_a_knight_vault_beside_it_gets_no_support_from_it(game):
    """Leaping an enemy needs a friendly piece or the boulder beside the
    landing; the intersection boulder is on no square, so it is not."""
    def invulnerable(support):
        pieces = {'b4': ('white', 'knight'), 'c4': ('black', 'rook'),
                  'a1': ('white', 'king'), 'h8': ('black', 'king')}
        if support:
            pieces['e3'] = ('white', 'rook')
        state = _state(pieces)
        move = ('move', 'knight', 'b', '4', 'd', '4')
        assert move in _moves(game, state, 'white')
        after = _after(game, state, 'white', move)
        return ('invulnerable', 'd', '4') in after

    assert invulnerable(support=False) is False
    assert invulnerable(support=True) is True    # control


def test_it_blocks_the_bishop_line_and_the_queen_line(game):
    # Black bishop c3, white rook f6 -> f7: armed only if the c3-f6
    # diagonal is open, and the intersection closes it.
    def armed(boulder):
        state = _state({'c3': ('black', 'bishop'), 'f6': ('white', 'rook'),
                        'a1': ('white', 'king'), 'h1': ('black', 'king')},
                       boulder=boulder)
        after = _after(game, state, 'white',
                       ('move', 'rook', 'f', '6', 'f', '7'))
        return {f for f in after if f[0] == 'reactive_armed'}

    assert armed('intersection') == set()
    assert armed(None)                            # control

    def manipulations(boulder):
        state = _state({'c3': ('white', 'queen'), 'f6': ('black', 'rook'),
                        'a1': ('white', 'king'), 'h1': ('black', 'king')},
                       boulder=boulder)
        return [m for m in _moves(game, state, 'white')
                if m[0] == 'manipulate' and m[3:5] == ('f', '6')]

    assert manipulations('intersection') == []
    assert manipulations(None)                    # control


@pytest.mark.parametrize('colour', ['white', 'black'])
def test_once_on_a_square_only_the_king_can_take_it(game, colour):
    enemy = 'black' if colour == 'white' else 'white'
    state = _state({'c3': (colour, 'king'), 'e4': (colour, 'queen'),
                    'h8': (enemy, 'king')}, mover=colour, boulder='d4')
    onto = [m for m in _moves(game, state, colour)
            if m[0] == 'move' and m[-2:] == ('d', '4')]
    assert onto == [('move', 'king', 'c', '3', 'd', '4')]
    after = _after(game, state, colour, onto[0])
    assert ('cell', 'd', '4', colour, 'king') in after
    assert not [f for f in after if f[-1] == 'boulder' or
                f[0] == 'boulder_at']


def test_the_first_boulder_move_then_lets_the_king_take_it(game):
    state = _state({'c3': ('white', 'king'), 'h8': ('black', 'king'),
                    'a2': ('white', 'pawn'), 'h7': ('black', 'pawn')},
                   mover='black')
    after = _after(game, state, 'black',
                   ('move', 'boulder', 'intersection', 'd', '4'))
    assert ('cell', 'd', '4', 'none', 'boulder') in after
    take = ('move', 'king', 'c', '3', 'd', '4')
    assert take in _moves(game, after, 'white')
    final = _after(game, after, 'white', take)
    assert ('cell', 'd', '4', 'white', 'king') in final
    assert not [f for f in final if f[-1] == 'boulder']
