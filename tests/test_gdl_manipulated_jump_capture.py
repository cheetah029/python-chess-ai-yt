"""The manipulated knight's jump-capture, the double-manipulation case
(issue #429).

RULEBOOK.md, Knight, "Manipulation and jump-capture": on turn N, A
manipulates B's piece P next to A's knight K; on turn N+1, B manipulates
K to jump over P. "The capture is offered to the manipulator (B), who
may accept or decline." The engine offers it. The GDL had no accepting
action, and the cross-validation translator dropped `jump_choice` on
manipulation turns, which hid the gap.
"""

import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'src'))
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')

import pygame  # noqa: E402
pygame.init()

from board import Board  # noqa: E402
from engine import GameEngine  # noqa: E402
from piece import King, Knight, Queen, Rook  # noqa: E402
from square import Square  # noqa: E402
from ggp.game import GGPGame  # noqa: E402
from ggp.cross_validation import (  # noqa: E402
    board_to_gdl_facts, compare_legal_moves, turn_to_gdl_move)
from ggp.lockstep_compat import comparable  # noqa: E402

INTEGRATED = os.path.join(HERE, '..', 'docs', 'gdl', 'integrated.gdl')


def _sq(name):
    return 8 - int(name[1]), ord(name[0]) - ord('a')


def _position(knight):
    """Black to move. White's knight on d4; Black's rook on e5, which
    White manipulated there last turn (so it moved, and it is frozen for
    this, Black's, turn). Black's base-form royal queen on a7 sees d4
    along the a7-d4 diagonal."""
    engine = GameEngine()
    board = engine.board
    for r in range(8):
        for c in range(8):
            board.squares[r][c] = Square(r, c)
    board.boulder = None
    board.turn_number = 30
    engine.turn_number = 30
    rook = Rook('black')
    rook.moved_last_turn = True
    rook.moved_by_queen = True
    for name, piece in (('a1', King('white')), ('h1', Queen('white')),
                        ('h8', King('black')), ('a7', Queen('black')),
                        ('d4', knight), ('e5', rook)):
        r, c = _sq(name)
        board.squares[r][c] = Square(r, c, piece)
    engine.current_player = 'black'
    return engine


def _knight():
    return Knight('white')


def _queen_as_knight():
    k = Knight('white')
    k.is_transformed = True
    k.is_royal = False
    return k


ACCEPT = ('manipulate_jump_capture', 'd', '4', 'f', '6', 'e', '5')


def _diff(engine):
    ggp = GGPGame.from_file(INTEGRATED)
    ggp.state = set(board_to_gdl_facts(engine.board, 'black'))
    return ggp, compare_legal_moves(types.SimpleNamespace(board=engine.board),
                                    ggp, 'black')


def test_the_accepting_manipulation_is_offered_by_both():
    for make in (_knight, _queen_as_knight):
        engine = _position(make())
        _ggp, d = _diff(engine)
        assert d['engine_only'] == [] and d['ggp_only'] == [], d
        assert ACCEPT in d['common']
        assert ('manipulate', 'd', '4', 'f', '6') in d['common']  # decline


def test_accepting_produces_the_same_state_in_both():
    for make in (_knight, _queen_as_knight):
        engine = _position(make())
        ggp, _d = _diff(engine)
        turn = next(t for t in engine.get_all_legal_turns()
                    if turn_to_gdl_move(t) == ACCEPT)
        gdl_move = next(m for m in ggp.legal_moves('black')
                        if m[0] == 'manipulate_jump_capture'
                        and m[3:] == ACCEPT[1:])
        engine.execute_turn(turn)
        ggp.step({'black': gdl_move, 'white': 'noop'})
        mine = comparable(board_to_gdl_facts(engine.board, 'white'))
        theirs = comparable(ggp.state)
        assert mine == theirs, (sorted(mine - theirs), sorted(theirs - mine))
        assert ('cell', 'e', '5', 'black', 'rook') not in ggp.state
        assert ('captured_friendly', 'black', 'rook') in ggp.state
        assert ('manipulation_freeze', 'f', '6') in ggp.state


def test_no_offer_when_the_jumped_piece_did_not_move():
    engine = _position(_knight())
    engine.board.squares[3][4].piece.moved_last_turn = False
    _ggp, d = _diff(engine)
    assert d['engine_only'] == [] and d['ggp_only'] == []
    assert not [m for m in d['common']
                if m[0] == 'manipulate_jump_capture']



def test_a_manipulated_promotion_translates_with_its_form():
    """The translator used to drop `promo_choice` on a manipulation, so
    every promotion form of a manipulated pawn collapsed onto one plain
    manipulate term and the GDL's manipulate_promote looked GGP-only.
    White's queen on c5 manipulates Black's pawn c2-c1; Black has lost a
    rook, so its pawn may promote to a base queen or a queen-as-rook."""
    from piece import Pawn
    engine = GameEngine()
    board = engine.board
    for r in range(8):
        for c in range(8):
            board.squares[r][c] = Square(r, c)
    board.boulder = None
    board.turn_number = 30
    engine.turn_number = 30
    board.captured_pieces = {'white': [], 'black': ['rook']}
    for name, piece in (('h3', King('white')), ('c5', Queen('white')),
                        ('h8', King('black')), ('a8', Queen('black')),
                        ('c2', Pawn('black'))):
        r, c = _sq(name)
        board.squares[r][c] = Square(r, c, piece)
    engine.current_player = 'white'
    ggp = GGPGame.from_file(INTEGRATED)
    ggp.state = set(board_to_gdl_facts(board, 'white'))
    d = compare_legal_moves(types.SimpleNamespace(board=board), ggp, 'white')
    assert d['engine_only'] == [] and d['ggp_only'] == [], d
    forms = {m[5] for m in d['common'] if m[0] == 'manipulate_promote'}
    assert forms == {'queen', 'rook'}
