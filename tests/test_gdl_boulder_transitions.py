"""The GDL's OWN transitions on a boulder move (issue #425).

Found by evolving the GDL from `init` with nothing but its own `next`
(the lockstep check of #423). The older cross-validation injects the
engine's state before every comparison, so it never ran these rules.

Before the fix:
- every piece frame rule required (distinct PIECE boulder) and no rule
  covered a boulder move, so a boulder move removed every piece;
- no rule matched the FIRST move's term, move(boulder,intersection,TF,TR),
  so the first move emptied the board and left the boulder on the
  intersection;
- the first move could not capture a pawn, though RULEBOOK.md lets the
  boulder capture pawns (of either colour) and the engine allows it.
"""

import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'src'))

from ggp.game import GGPGame  # noqa: E402

INTEGRATED = os.path.join(HERE, '..', 'docs', 'gdl', 'integrated.gdl')


@pytest.fixture
def ggp():
    return GGPGame.from_file(INTEGRATED)


def _play(g, *moves):
    """Play moves alternately from the current state, white first."""
    for move in moves:
        player = next(f[1] for f in g.state if f[0] == 'control')
        assert move in g.legal_moves(player), (move, player)
        other = 'black' if player == 'white' else 'white'
        g.step({player: move, other: 'noop'})


def _cells(g):
    return {f[1:] for f in g.state if f[0] == 'cell'}


def test_the_first_boulder_move_keeps_every_piece(ggp):
    _play(ggp, ('move', 'pawn', 'a', '2', 'a', '3'))
    before = _cells(ggp)
    assert len(before) == 32
    _play(ggp, ('move', 'boulder', 'intersection', 'd', '4'))
    after = _cells(ggp)
    assert after == before | {('d', '4', 'none', 'boulder')}
    assert ('boulder_at', 'intersection') not in ggp.state
    assert ('boulder_first_move',) not in ggp.state
    assert ('boulder_cooldown', '2') in ggp.state
    assert not any(f[0] == 'boulder_last' for f in ggp.state)


def test_a_later_boulder_move_keeps_every_piece(ggp):
    _play(ggp,
          ('move', 'pawn', 'a', '2', 'a', '3'),
          ('move', 'boulder', 'intersection', 'd', '4'),
          ('move', 'pawn', 'h', '2', 'h', '3'),
          ('move', 'pawn', 'a', '7', 'a', '6'))
    assert ('boulder_cooldown', '0') in ggp.state
    before = _cells(ggp)
    _play(ggp, ('move', 'boulder', 'd', '4', 'd', '3'))
    after = _cells(ggp)
    assert after == (before - {('d', '4', 'none', 'boulder')}) \
        | {('d', '3', 'none', 'boulder')}
    assert ('boulder_last', 'd', '4') in ggp.state
    assert ('boulder_cooldown', '2') in ggp.state


def test_the_cooldown_counts_down_over_both_players_turns(ggp):
    _play(ggp, ('move', 'pawn', 'a', '2', 'a', '3'),
          ('move', 'boulder', 'intersection', 'd', '4'))
    assert ('boulder_cooldown', '2') in ggp.state
    _play(ggp, ('move', 'pawn', 'h', '2', 'h', '3'))
    assert ('boulder_cooldown', '1') in ggp.state
    assert not [m for m in ggp.legal_moves('black') if m[1] == 'boulder']
    _play(ggp, ('move', 'pawn', 'a', '7', 'a', '6'))
    assert ('boulder_cooldown', '0') in ggp.state
    assert [m for m in ggp.legal_moves('white') if m[1] == 'boulder']


def test_the_first_move_may_capture_a_pawn(ggp):
    """White plays d2-d3-d4; Black's boulder takes the pawn on d4."""
    _play(ggp,
          ('move', 'pawn', 'd', '2', 'd', '3'),
          ('move', 'pawn', 'a', '7', 'a', '6'),
          ('move', 'pawn', 'd', '3', 'd', '4'))
    take = ('move', 'boulder', 'intersection', 'd', '4')
    assert take in ggp.legal_moves('black')
    _play(ggp, take)
    assert ('d', '4', 'none', 'boulder') in _cells(ggp)
    assert ('d', '4', 'white', 'pawn') not in _cells(ggp)
    assert len(_cells(ggp)) == 32       # 31 pieces + the boulder
    assert ('captured_friendly', 'white', 'pawn') in ggp.state


def test_the_first_move_may_not_take_another_piece():
    """Only pawns: a piece other than a pawn on a central square blocks
    the boulder's first move there."""
    g = GGPGame.from_file(INTEGRATED)
    g.state = {('cell', 'd', '4', 'white', 'knight'),
               ('cell', 'a', '1', 'white', 'king'),
               ('cell', 'h', '8', 'black', 'king'),
               ('boulder_at', 'intersection'), ('boulder_first_move',),
               ('boulder_cooldown', '0'), ('control', 'black'),
               ('turn_number', '2')}
    firsts = {m[3:] for m in g.legal_moves('black') if m[1] == 'boulder'}
    assert firsts == {('d', '5'), ('e', '4'), ('e', '5')}


def test_the_engine_agrees_on_the_capturing_first_move():
    """The engine offers the same capture from the same opening."""
    os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
    from engine import GameEngine

    engine = GameEngine()
    for want in ((6, 3, 5, 3), (1, 0, 2, 0), (5, 3, 4, 3)):
        turn = next(t for t in engine.get_all_legal_turns()
                    if t.from_sq == want[:2] and t.to_sq == want[2:])
        engine.execute_turn(turn)
    boulder_turns = [t for t in engine.get_all_legal_turns()
                     if t.turn_type == 'boulder' and t.to_sq == (4, 3)]
    assert len(boulder_turns) == 1 and boulder_turns[0].is_capture
