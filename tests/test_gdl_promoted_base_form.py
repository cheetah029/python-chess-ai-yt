"""A pawn promoted to a BASE-form queen is a working base-form queen
(issue #432). The promotion choice calls the base form `queen`; the
queen_form fluent calls it `base`, and the GDL used to copy the choice
verbatim, leaving a queen no movement rule could read."""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'src'))

from ggp.game import GGPGame  # noqa: E402

INTEGRATED = os.path.join(HERE, '..', 'docs', 'gdl', 'integrated.gdl')

BASE = [('cell', 'a', '1', 'white', 'king'), ('cell', 'h', '1', 'black', 'king'),
        ('cell', 'c', '7', 'white', 'pawn'), ('captured_friendly', 'white', 'rook'),
        ('turn_number', '20'), ('control', 'white')]


def _promote(form):
    g = GGPGame.from_file(INTEGRATED)
    g.state = set(BASE)
    g.step({'white': ('promote', 'c', '7', 'c', '8', form), 'black': 'noop'})
    return g


def test_base_promotion_sets_the_base_form_and_the_queen_moves():
    g = _promote('queen')
    assert ('queen_form', 'c', '8', 'base') in g.state
    assert ('queen_form', 'c', '8', 'queen') not in g.state
    g.state = (g.state - {('control', 'black')}) | {('control', 'white')}
    assert ('move', 'queen', 'c', '8', 'd', '7') in g.legal_moves('white')


def test_transformed_promotion_keeps_its_form():
    g = _promote('rook')
    assert ('queen_form', 'c', '8', 'rook') in g.state


def test_a_promoted_queen_is_not_royal():
    assert ('queen_royal', 'c', '8') not in _promote('queen').state
