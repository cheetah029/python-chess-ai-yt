"""The boulder on the central intersection cannot be captured or
interacted with (issue #464).

User-confirmed rule: while the boulder is still on the central
intersection, where it starts, nothing can capture it or interact with
it, except that it blocks diagonal lines. This lasts until it is moved
off the intersection. That includes the king, which is the only piece
that may capture the boulder once it stands on a square.

The engine holds an intersection boulder in `board.boulder` with
`on_intersection` set, and on no square, so no square-based rule can
see it. These tests pin that down from the outside: every legal turn,
played out, leaves the intersection boulder exactly as it was, unless
the turn is a boulder move. The GDL side is in
tests/test_gdl_boulder_intersection.py.

Squares: a1 is (row 7, col 0); the intersection is the corner shared
by d4, d5, e4 and e5.
"""

import copy
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')

import pygame  # noqa: E402
pygame.init()

import pytest  # noqa: E402

from engine import GameEngine  # noqa: E402
from piece import (Bishop, Boulder, King, Knight, Pawn, Queen,  # noqa: E402
                   Rook)
from square import Square  # noqa: E402

CENTRE = ('d4', 'd5', 'e4', 'e5')


def _sq(name):
    return 8 - int(name[1]), ord(name[0]) - ord('a')


def _name(rc):
    r, c = rc
    return 'abcdefgh'[c] + str(8 - r)


def _engine(pieces, mover='white', boulder='intersection', captured=None):
    """An engine on a board holding exactly `pieces`.

    boulder='intersection': a fresh, unmoved boulder on the intersection.
    boulder=<square name>: a boulder that has already moved there, off
    cooldown. boulder=None: no boulder at all (a control).
    """
    engine = GameEngine(enable_tiny_endgame=False)
    board = engine.board
    for r in range(8):
        for c in range(8):
            board.squares[r][c] = Square(r, c)
    board.boulder = None
    if boulder == 'intersection':
        b = Boulder()
        b.on_intersection = True
        board.boulder = b
    elif boulder is not None:
        b = Boulder()
        b.first_move = False
        b.on_intersection = False
        r, c = _sq(boulder)
        board.squares[r][c] = Square(r, c, b)
    board.turn_number = 20
    engine.turn_number = 20
    board.captured_pieces = captured or {'white': [], 'black': []}
    for name, piece in pieces.items():
        r, c = _sq(name)
        board.squares[r][c] = Square(r, c, piece)
    engine.current_player = mover
    return engine


def _boulder_fingerprint(engine):
    b = engine.board.boulder
    on_squares = [(r, c) for r in range(8) for c in range(8)
                  if isinstance(engine.board.squares[r][c].piece, Boulder)]
    if b is None:
        return None, on_squares
    return (b.on_intersection, b.first_move, b.cooldown,
            b.last_square), on_squares


def _assert_untouched_by_every_turn(engine, plies=1):
    """Play every legal turn (and, for plies=2, every reply) on copies.

    A non-boulder turn must leave the intersection boulder exactly as it
    was, and must not record a boulder capture. Returns how many turns
    were checked, so a caller can see the test did real work.
    """
    before = _boulder_fingerprint(engine)
    assert before[0] is not None and before[0][0], 'no intersection boulder'
    assert before[1] == []
    checked = 0
    n = len(engine.get_all_legal_turns())
    for i in range(n):
        e2 = copy.deepcopy(engine)
        turn = e2.get_all_legal_turns()[i]
        record = e2.execute_turn(turn)
        checked += 1
        if turn.turn_type == 'boulder':
            continue
        assert record.captured_piece_type != 'boulder', turn
        assert _boulder_fingerprint(e2) == before, (
            turn.turn_type, turn.piece.name, turn.from_sq, turn.to_sq)
        if plies > 1 and e2.winner is None:
            checked += _assert_untouched_by_every_turn(e2, plies - 1)
    return checked


# ---------------------------------------------------------------------------
# The king, the only piece that may ever take the boulder
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('square', CENTRE)
@pytest.mark.parametrize('colour', ['white', 'black'])
def test_a_king_beside_the_intersection_cannot_take_or_reach_it(square,
                                                                colour):
    enemy = 'black' if colour == 'white' else 'white'
    far = 'h8' if colour == 'white' else 'a1'
    engine = _engine({square: King(colour), far: King(enemy)}, mover=colour)
    turns = engine.get_all_legal_turns()
    king_turns = [t for t in turns if t.turn_type == 'move'
                  and t.from_sq == _sq(square)]
    # One square in any direction, minus the diagonal step across the
    # intersection, which the boulder blocks: 8 - 1 = 7.
    assert len(king_turns) == 7
    assert not any(t.is_capture for t in king_turns)
    assert _assert_untouched_by_every_turn(engine) == len(turns)


def test_the_king_cannot_step_diagonally_across_the_intersection():
    opposite = {'d4': 'e5', 'e5': 'd4', 'd5': 'e4', 'e4': 'd5'}
    for frm, to in opposite.items():
        engine = _engine({frm: King('white'), 'h8': King('black')})
        dests = {t.to_sq for t in engine.get_all_legal_turns()
                 if t.from_sq == _sq(frm)}
        assert _sq(to) not in dests, frm
        # Control: with no boulder the same step is legal.
        control = _engine({frm: King('white'), 'h8': King('black')},
                          boulder=None)
        dests = {t.to_sq for t in control.get_all_legal_turns()
                 if t.from_sq == _sq(frm)}
        assert _sq(to) in dests, frm


# ---------------------------------------------------------------------------
# Every other piece, and two plies so reactive captures, jump captures and
# manipulations all get their turn
# ---------------------------------------------------------------------------

def test_no_piece_of_either_side_interacts_with_it_over_two_plies():
    """Every kind of piece around the intersection, both colours, both
    royal queens in base form (so manipulation is on), and captured
    pieces on both sides (so every transformation is available). Two
    plies: every white turn, then every black reply."""
    captured = {'white': ['rook', 'bishop', 'knight'],
                'black': ['rook', 'bishop', 'knight']}
    pieces = {
        'd4': King('white'), 'e4': Queen('white'), 'c3': Knight('white'),
        'f3': Bishop('white'), 'c5': Rook('white'), 'b2': Pawn('white'),
        'e5': King('black'), 'd5': Queen('black'), 'f6': Knight('black'),
        'c6': Bishop('black'), 'f4': Rook('black'), 'g7': Pawn('black'),
    }
    engine = _engine(pieces, captured=captured)
    checked = _assert_untouched_by_every_turn(engine, plies=2)
    assert checked > 500


def test_transformed_queens_do_not_interact_with_it():
    """Queens already in rook, bishop and knight form, beside the
    intersection, for both sides."""
    captured = {'white': ['rook', 'bishop', 'knight'],
                'black': ['rook', 'bishop', 'knight']}
    for form in (Rook, Bishop, Knight):
        wq, bq = form('white'), form('black')
        for q in (wq, bq):
            q.is_transformed = True
            q.is_royal = True
        pieces = {'d4': wq, 'e5': bq, 'a1': King('white'),
                  'h8': King('black'), 'd5': Pawn('black'),
                  'e4': Pawn('white')}
        for mover in ('white', 'black'):
            engine = _engine(pieces, mover=mover, captured=captured)
            assert _assert_untouched_by_every_turn(engine, plies=2) > 0


def test_a_knight_vault_beside_it_gets_no_support_from_it():
    """A knight that leaps an enemy needs a friendly piece or the boulder
    beside its landing square. The intersection boulder is not on a
    square, so landing next to it is not support."""
    def vault(support):
        pieces = {'b4': Knight('white'), 'c4': Rook('black'),
                  'a1': King('white'), 'h8': King('black')}
        if support:
            pieces['e3'] = Rook('white')
        engine = _engine(pieces)
        turn = next(t for t in engine.get_all_legal_turns()
                    if t.from_sq == _sq('b4') and t.to_sq == _sq('d4'))
        engine.execute_turn(turn)
        r, c = _sq('d4')
        return engine.board.squares[r][c].piece.invulnerable

    assert vault(support=False) is False
    assert vault(support=True) is True       # control: real support works


# ---------------------------------------------------------------------------
# It still blocks diagonals
# ---------------------------------------------------------------------------

def test_it_blocks_the_bishop_reactive_line_and_the_queen_line():
    # Black bishop c3 looks up the diagonal d4-e5-f6; the intersection
    # blocks it between d4 and e5. White's rook on f6 moves to f7.
    def reactive(boulder):
        engine = _engine({'c3': Bishop('black'), 'f6': Rook('white'),
                          'a1': King('white'), 'h1': King('black')},
                         boulder=boulder)
        move = next(t for t in engine.get_all_legal_turns()
                    if t.from_sq == _sq('f6') and t.to_sq == _sq('f7'))
        engine.execute_turn(move)
        return [t for t in engine.get_all_legal_turns()
                if t.from_sq == _sq('c3') and t.to_sq == _sq('f7')]

    assert reactive('intersection') == []
    assert reactive(None)                   # control: the line is open

    # A white base queen on c3 cannot manipulate a black rook on f6
    # across the intersection.
    def manipulations(boulder):
        engine = _engine({'c3': Queen('white'), 'f6': Rook('black'),
                          'a1': King('white'), 'h1': King('black')},
                         boulder=boulder)
        return [t for t in engine.get_all_legal_turns()
                if t.turn_type == 'manipulation'
                and t.from_sq == _sq('f6')]

    assert manipulations('intersection') == []
    assert manipulations(None)              # control


# ---------------------------------------------------------------------------
# Once it stands on a square, the king may take it, and only the king
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('colour', ['white', 'black'])
def test_once_on_a_square_the_king_can_take_it(colour):
    enemy = 'black' if colour == 'white' else 'white'
    engine = _engine({'c3': King(colour), 'e4': Queen(colour),
                      'h8': King(enemy)}, mover=colour, boulder='d4')
    onto = [t for t in engine.get_all_legal_turns()
            if t.to_sq == _sq('d4') and t.turn_type == 'move']
    assert [_name(t.from_sq) for t in onto] == ['c3']   # the queen cannot
    engine.execute_turn(onto[0])
    assert _boulder_fingerprint(engine) == (None, [])
    r, c = _sq('d4')
    assert isinstance(engine.board.squares[r][c].piece, King)


def test_the_first_boulder_move_then_lets_the_king_take_it():
    """The full path: a king on c3 cannot touch the intersection boulder,
    black moves it to d4, and then the king can take it."""
    engine = _engine({'c3': King('white'), 'h8': King('black'),
                      'a2': Pawn('white'), 'h7': Pawn('black')},
                     mover='black')
    first = next(t for t in engine.get_all_legal_turns()
                 if t.turn_type == 'boulder' and t.to_sq == _sq('d4'))
    engine.execute_turn(first)
    assert engine.board.boulder is None
    take = [t for t in engine.get_all_legal_turns()
            if t.from_sq == _sq('c3') and t.to_sq == _sq('d4')]
    assert len(take) == 1
    engine.execute_turn(take[0])
    assert _boulder_fingerprint(engine) == (None, [])
