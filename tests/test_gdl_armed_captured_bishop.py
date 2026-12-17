"""A bishop the turn captures is not left reactive-armed (issue #431)."""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'src'))

from ggp.game import GGPGame  # noqa: E402

INTEGRATED = os.path.join(HERE, '..', 'docs', 'gdl', 'integrated.gdl')

BASE = [('cell', 'a', '1', 'white', 'king'),
        ('cell', 'h', '8', 'black', 'king'),
        ('cell', 'c', '3', 'white', 'queen'), ('queen_form', 'c', '3', 'base'),
        ('queen_royal', 'c', '3'), ('turn_number', '20'), ('control', 'white')]


def _armed(extra, move):
    g = GGPGame.from_file(INTEGRATED)
    g.state = set(BASE + extra)
    assert move in g.legal_moves('white'), move
    g.step({'white': move, 'black': 'noop'})
    return {f for f in g.state if f[0] == 'reactive_armed'}


def test_an_uncaptured_bishop_is_armed():
    """Control: the rook leaves the black bishop's diagonal (d8-e7)
    without capturing it, and the bishop is armed on the destination."""
    assert _armed([('cell', 'e', '7', 'white', 'rook'),
                   ('cell', 'd', '8', 'black', 'bishop')],
                  ('move', 'rook', 'e', '7', 'd', '7')) == {
        ('reactive_armed', 'd', '8', 'd', '7')}
    assert _armed([('cell', 'e', '7', 'white', 'rook'),
                   ('cell', 'd', '8', 'black', 'bishop')],
                  ('move', 'rook', 'e', '7', 'e', '8')) == {
        ('reactive_armed', 'd', '8', 'e', '8')}


def test_capturing_the_armed_bishop_itself_arms_nothing():
    """The rook on e7 (on the bishop's d6-e7 diagonal) goes e6 and then
    west to d6, capturing that bishop: nothing is left armed."""
    g_facts = [('cell', 'e', '7', 'white', 'rook'),
               ('cell', 'd', '6', 'black', 'bishop')]
    assert _armed(g_facts, ('move', 'rook', 'e', '7', 'd', '6')) == set()


def test_another_armed_bishop_still_arms():
    facts = [('cell', 'e', '7', 'white', 'rook'),
             ('cell', 'd', '6', 'black', 'bishop'),
             ('cell', 'f', '8', 'black', 'bishop')]
    assert _armed(facts, ('move', 'rook', 'e', '7', 'd', '6')) == {
        ('reactive_armed', 'f', '8', 'd', '6')}


def test_every_arming_rule_carries_the_guard():
    """Including the manipulated-knight jump-capture's (#429): no
    reactive_armed rule may arm a bishop the turn captures."""
    text = open(INTEGRATED).read()
    heads = ('next(reactive_armed(', 'after(reactive_armed(')
    rules = [line for line in text.splitlines() if line.startswith(heads)]
    assert len(rules) >= 14
    # The generated candidate-turn copies (#450, option B) call the
    # renamed helper turn_captures_at_after, with the turn's two
    # parameters added.
    assert all('~turn_captures_at(BF,BR' in line
               or '~turn_captures_at_after(BF,BR' in line
               for line in rules), rules
