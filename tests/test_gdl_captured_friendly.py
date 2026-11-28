"""Every capture unlocks the captured piece's form for its owner (#427).

RULEBOOK.md (Transformation; Promotion): a form is available "provided
a friendly piece of that type has been captured earlier" -- by ANY
capturer. A king may capture its own pieces, so a king taking its own
rook unlocks queen-as-rook. The GDL used to record only captures by the
opponent. These tests evolve the GDL by its own `next`.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'src'))

from ggp.game import GGPGame  # noqa: E402

INTEGRATED = os.path.join(HERE, '..', 'docs', 'gdl', 'integrated.gdl')

BASE = [('cell', 'e', '1', 'white', 'king'), ('cell', 'h', '8', 'black', 'king'),
        ('cell', 'c', '3', 'white', 'queen'), ('queen_form', 'c', '3', 'base'),
        ('queen_royal', 'c', '3'), ('turn_number', '20'), ('control', 'white')]


def _after(extra, move):
    g = GGPGame.from_file(INTEGRATED)
    g.state = set(BASE + extra)
    assert move in g.legal_moves('white'), move
    g.step({'white': move, 'black': 'noop'})
    return g


def test_king_taking_its_own_rook_unlocks_the_rook_form():
    g = _after([('cell', 'e', '2', 'white', 'rook')],
               ('move', 'king', 'e', '1', 'e', '2'))
    assert ('captured_friendly', 'white', 'rook') in g.state
    # ... and the queen may now transform into a rook on white's next turn.
    g.state = (g.state - {('control', 'black')}) | {('control', 'white')}
    assert ('transform', 'c', '3', 'rook') in g.legal_moves('white')


def test_king_taking_its_own_piece_unlocks_nothing_for_the_enemy():
    g = _after([('cell', 'e', '2', 'white', 'knight')],
               ('move', 'king', 'e', '1', 'e', '2'))
    assert ('captured_friendly', 'white', 'knight') in g.state
    assert ('captured_friendly', 'black', 'knight') not in g.state


def test_an_enemy_capture_still_counts():
    g = _after([('cell', 'e', '2', 'black', 'bishop')],
               ('move', 'king', 'e', '1', 'e', '2'))
    assert ('captured_friendly', 'black', 'bishop') in g.state


def test_taking_the_boulder_records_nothing():
    g = _after([('cell', 'e', '2', 'none', 'boulder'),
                ('boulder_cooldown', '0')],
               ('move', 'king', 'e', '1', 'e', '2'))
    assert not any(f[0] == 'captured_friendly' for f in g.state)


def test_the_engine_records_the_same():
    os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
    from board import Board
    from move import Move
    from piece import King, Rook
    from square import Square
    board = Board()
    for r in range(8):
        for c in range(8):
            board.squares[r][c] = Square(r, c)
    board.boulder = None
    king, rook = King('white'), Rook('white')
    board.squares[7][4] = Square(7, 4, king)
    board.squares[6][4] = Square(6, 4, rook)
    board.captured_pieces = {'white': [], 'black': []}
    board.move(king, Move(Square(7, 4), Square(6, 4)))
    assert board.captured_pieces['white'] == ['rook']
