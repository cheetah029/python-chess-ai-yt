"""A manipulation freeze is never stale, and the repetition state agrees
with it (issue #428).

RULEBOOK.md, Manipulation, Restriction 1: the manipulated piece may not
make a spatial move on its immediately next turn, which is its OWNER's
turn. The user confirmed (2026-11-28) that an enemy piece is therefore
NEVER frozen on a player's turn, so the bishop's teleport-safety check
always sees unfrozen enemies.

Two engine defects followed from a freeze outliving its turn:
- GameEngine._next_turn recorded the state BEFORE the just-moved
  player's freeze expired (only `_start_generation` cleared it), so a
  position reached through a manipulation was a different repetition
  state from the same position reached otherwise;
- Board.would_cause_repetition kept the mover's own freezes in the
  simulated successor, which the recorded state does not carry.
"""

import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'src'))
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')

import pygame  # noqa: E402
pygame.init()
pygame.font.init()

from board import Board  # noqa: E402
from engine import GameEngine  # noqa: E402


def _stale(board, mover):
    """Opponent pieces carrying a freeze at the start of `mover`'s turn."""
    return [(r, c) for r in range(8) for c in range(8)
            if board.squares[r][c].piece is not None
            and board.squares[r][c].piece.color not in (mover, 'none')
            and board.squares[r][c].piece.moved_by_queen]


def _choose(rng, turns):
    """Prefer a manipulation a third of the time, so freezes are common."""
    manips = [t for t in turns if t.turn_type == 'manipulation']
    pool = manips if manips and rng.random() < 0.33 else turns
    return pool[rng.randrange(len(pool))]


def test_no_enemy_is_frozen_when_a_turn_starts():
    """INVARIANT, on the state as RECORDED after each turn, before move
    generation touches it. The old engine left the just-moved player's
    freeze on until generation."""
    froze = 0
    for seed in range(6):
        rng = random.Random(seed)
        engine = GameEngine(max_turns=100000)
        for _ in range(160):
            if engine.is_game_over():
                break
            turns = engine.get_all_legal_turns()
            if not turns:
                break
            engine.execute_turn(_choose(rng, turns))
            board = engine.board
            assert _stale(board, engine.current_player) == [], seed
            froze += any(sq.piece is not None and sq.piece.moved_by_queen
                         for row in board.squares for sq in row)
    assert froze > 20, 'the games must actually contain freezes'


def test_the_simulated_successor_is_the_recorded_state():
    """would_cause_repetition hashes the successor it simulates; that
    hash must equal the state the WINDOW records after the turn
    (Game.next_turn), or a repetition is missed. Played through
    AIController, which applies engine turns to a live Game. Jump-capture
    and promotion sub-choices are left out: the simulation judges the
    move before the choice."""
    from ai_controller import AIController
    from game import Game

    real = Board.get_state_hash
    compared, mismatches = 0, []
    for seed in range(4):
        rng = random.Random(seed)
        game = Game()
        for _ in range(120):
            if game.winner is not None:
                break
            picked = {}

            class Chooser(object):
                def choose_turn(self, turns, engine=None):
                    turn = _choose(rng, turns)
                    picked['turn'] = turn
                    return turn

            player = game.next_player
            ctrl = AIController(player, player=Chooser())
            turns = ctrl.legal_turns(game)
            if not turns:
                break
            turn = _choose(rng, turns)
            simulated = None
            if (turn.move_obj is not None and not turn.has_jump_offer
                    and turn.promo_choice is None):
                seen = []

                def spy(self, next_player):
                    state = real(self, next_player)
                    seen.append(state)
                    return state
                Board.get_state_hash = spy
                try:
                    game.board.would_cause_repetition(
                        turn.piece, turn.move_obj, player)
                finally:
                    Board.get_state_hash = real
                simulated = seen[-1] if seen else None
            ctrl._apply_turn(game, turn)
            if simulated is not None and game.winner is None:
                compared += 1
                recorded = game.board.get_state_hash(game.next_player)
                if recorded != simulated:
                    mismatches.append((seed, str(turn)))
    assert compared > 150
    assert mismatches == [], mismatches[:5]
