"""GDL transitions the injected cross-validation never ran (issue #430).

Found by evolving the GDL with its own `next` (#423):
1. a transformation emptied the board (no cell frame rule matched it);
2. a king taking the boulder left the boulder's cooldown and no-return
   memory behind with no boulder on the board.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'src'))

from ggp.game import GGPGame  # noqa: E402

INTEGRATED = os.path.join(HERE, '..', 'docs', 'gdl', 'integrated.gdl')

PIECES = [('cell', 'e', '1', 'white', 'king'), ('cell', 'h', '8', 'black', 'king'),
          ('cell', 'c', '3', 'white', 'queen'), ('queen_form', 'c', '3', 'base'),
          ('queen_royal', 'c', '3'), ('cell', 'a', '7', 'black', 'rook'),
          ('captured_friendly', 'white', 'knight'),
          ('turn_number', '20'), ('control', 'white')]


def _step(facts, move):
    g = GGPGame.from_file(INTEGRATED)
    g.state = set(facts)
    assert move in g.legal_moves('white'), move
    g.step({'white': move, 'black': 'noop'})
    return g


def _cells(facts):
    return {f for f in facts if f[0] == 'cell'}


def test_a_transformation_keeps_every_piece():
    g = _step(PIECES, ('transform', 'c', '3', 'knight'))
    assert _cells(g.state) == _cells(PIECES)
    assert ('queen_form', 'c', '3', 'knight') in g.state
    assert ('queen_royal', 'c', '3') in g.state
    assert ('control', 'black') in g.state


def test_reverting_to_base_keeps_every_piece():
    facts = [f for f in PIECES if f[:2] != ('queen_form', 'c')] + [
        ('queen_form', 'c', '3', 'knight')]
    g = _step(facts, ('transform', 'c', '3', 'base'))
    assert _cells(g.state) == _cells(facts)
    assert ('queen_form', 'c', '3', 'base') in g.state


def test_a_transformation_still_counts_down_the_boulder():
    facts = PIECES + [('cell', 'a', '1', 'none', 'boulder'),
                      ('boulder_cooldown', '2'), ('boulder_last', 'a', '2')]
    g = _step(facts, ('transform', 'c', '3', 'knight'))
    assert ('boulder_cooldown', '1') in g.state
    assert ('boulder_last', 'a', '2') in g.state
    assert ('cell', 'a', '1', 'none', 'boulder') in g.state


def test_the_boulder_state_goes_with_the_boulder():
    facts = PIECES + [('cell', 'e', '2', 'none', 'boulder'),
                      ('boulder_cooldown', '1'), ('boulder_last', 'e', '3')]
    g = _step(facts, ('move', 'king', 'e', '1', 'e', '2'))
    assert ('cell', 'e', '2', 'white', 'king') in g.state
    assert not [f for f in g.state
                if f[0] in ('boulder_cooldown', 'boulder_last')
                or f[-1] == 'boulder']


def test_another_capture_keeps_the_boulder_state():
    facts = PIECES + [('cell', 'g', '6', 'none', 'boulder'),
                      ('boulder_cooldown', '0'), ('boulder_last', 'g', '5'),
                      ('cell', 'e', '2', 'black', 'knight')]
    g = _step(facts, ('move', 'king', 'e', '1', 'e', '2'))
    assert ('boulder_cooldown', '0') in g.state
    assert ('boulder_last', 'g', '5') in g.state
