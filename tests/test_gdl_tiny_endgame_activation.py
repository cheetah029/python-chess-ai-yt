"""The Tiny Endgame activation stated in the GDL (#539).

RULEBOOK.md, Tiny Endgame Rule. The rule applies when there are no
pawns, at most 6 non-king non-neutral pieces (boulder excluded, kings
ignored), and the position balances under cancel-queens + 1-to-2. The
GDL's `tiny_position_in(S)` must say exactly what the engine's
`Board.is_tiny_endgame()` says. It is read on the position a turn
RESULTS in, (after_turn ?role ?move), so the description must stay
stratified: no relation may depend on its own negation.
"""

import collections
import os
import random
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'src'))
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')

import pygame  # noqa: E402
pygame.init()

from ggp.infix import parse_infix  # noqa: E402
from ggp.lockstep_scenarios import from_position  # noqa: E402
from piece import Bishop, King, Knight, Pawn, Queen, Rook  # noqa: E402

GDL = os.environ.get('TINY_ACTIVATION_GDL') or os.path.join(
    HERE, '..', 'docs', 'gdl', 'integrated.gdl')


def _qualifies(ggp):
    return bool(list(ggp._ask(ggp._model(), ('tiny_position_in', 'now'))))


def _both(pieces, **kw):
    engine, ggp = from_position(GDL, pieces, **kw)
    return engine.board.is_tiny_endgame(), _qualifies(ggp), ggp


def _k(extra):
    out = {'a1': King('white'), 'h8': King('black')}
    out.update(extra)
    return out


def _transformed_queen(colour, form):
    piece = {'rook': Rook, 'knight': Knight, 'bishop': Bishop}[form](colour)
    piece.is_transformed = True
    return piece


# (pieces, expected): hand-built positions whose answers follow from the
# rulebook's numbers.
CASES = {
    'two lone kings (r=0, 0=0)': (_k({}), True),
    'KQ v KR (r=1, diff 1)': (_k({'d4': Queen('white'),
                                  'a8': Rook('black')}), True),
    'KQ v KRR (r=1, diff 2)': (_k({'d4': Queen('white'), 'a8': Rook('black'),
                                   'b8': Rook('black')}), True),
    'KQ v KRRR (diff 3 > 2r)': (_k({'d4': Queen('white'), 'a8': Rook('black'),
                                    'b8': Rook('black'),
                                    'c8': Rook('black')}), False),
    'KQ v K (diff 0 < r)': (_k({'d4': Queen('white')}), False),
    'KR v KR (r=0, equal)': (_k({'d4': Rook('white'),
                                 'a8': Rook('black')}), True),
    'KRN v KR (r=0, unequal)': (_k({'d4': Rook('white'), 'e4': Knight('white'),
                                    'a8': Rook('black')}), False),
    'a pawn remains': (_k({'d4': Rook('white'), 'a8': Rook('black'),
                           'b2': Pawn('white')}), False),
    '7 non-king pieces': (_k({'d4': Rook('white'), 'a8': Rook('black'),
                              'b8': Knight('black'), 'c1': Knight('white'),
                              'd1': Bishop('white'), 'e8': Bishop('black'),
                              'f1': Rook('white')}), False),
    'queens cancel (QQ v Q+RR)': (_k({'d4': Queen('white'),
                                      'e4': Queen('white'),
                                      'd5': Queen('black'),
                                      'a8': Rook('black'),
                                      'b8': Rook('black')}), True),
    'a transformed queen counts as a queen': (
        _k({'d4': _transformed_queen('white', 'rook'),
            'a8': Rook('black')}), True),
}


@pytest.mark.parametrize('name', sorted(CASES))
def test_hand_built_positions(name):
    pieces, expected = CASES[name]
    engine_says, gdl_says, _ = _both(pieces)
    assert engine_says == expected, (name, 'engine')
    assert gdl_says == expected, (name, 'gdl')


def test_the_boulder_is_not_counted():
    def boulder(board):
        from piece import Boulder
        b = Boulder()
        b.first_move = False
        board.squares[4][3].piece = b          # d4
    engine_says, gdl_says, _ = _both(_k({'e4': Rook('white'),
                                         'a8': Rook('black')}),
                                     prepare=boulder)
    assert engine_says and gdl_says


def test_random_positions_agree_with_the_engine():
    rng = random.Random(5)
    squares = [f + str(r) for f in 'abcdefgh' for r in range(1, 9)]
    qualifying = 0
    for _ in range(150):
        sq = rng.sample(squares, 10)
        pieces = {sq[0]: King('white'), sq[1]: King('black')}
        for j in range(rng.randint(0, 7)):
            cls = rng.choice([Queen, Rook, Knight, Bishop, Queen, Rook])
            pieces[sq[2 + j]] = cls(rng.choice(['white', 'black']))
        if rng.random() < 0.1:
            pieces[sq[9]] = Pawn(rng.choice(['white', 'black']))
        engine_says, gdl_says, _ = _both(pieces)
        assert engine_says == gdl_says, sorted(
            (s, type(p).__name__, p.color) for s, p in pieces.items())
        qualifying += engine_says
    assert qualifying >= 20          # both answers are exercised


def test_one_count_answer_per_state():
    _, _, ggp = _both(_k({'d4': Queen('white'), 'a8': Rook('black')}))
    answers = list(ggp._ask(ggp._model(),
                            ('tiny_counts_in', 'now', '?a', '?b', '?c', '?d')))
    assert len(answers) == 1
    assert [answers[0][2:]] == [('1', '0', '0', '1')]


def test_the_description_is_stratified():
    """No relation depends on its own negation, through any chain."""
    def pred(term):
        return term[0] if isinstance(term, tuple) and term else term

    def literals(body, neg=False):
        for lit in body:
            if isinstance(lit, tuple) and lit and lit[0] == 'not':
                yield from literals([lit[1]], True)
            elif isinstance(lit, tuple) and lit and lit[0] in ('or', 'and'):
                yield from literals(lit[1:], neg)
            else:
                yield pred(lit), neg

    edges = collections.defaultdict(set)
    for form in parse_infix(open(GDL).read()):
        if isinstance(form, tuple) and form and form[0] == '<=':
            for p, neg in literals(form[2:]):
                edges[pred(form[1])].add((p, neg))

    def reaches(start, goal):
        seen, todo = set(), [start]
        while todo:
            node = todo.pop()
            if node == goal:
                return True
            if node in seen:
                continue
            seen.add(node)
            todo.extend(w for w, _neg in edges.get(node, ()))
        return False

    bad = [(v, w) for v in list(edges) for w, neg in edges[v]
           if neg and reaches(w, v)]
    assert bad == []


def _rulebook(qw, qb, nw, nb):
    """RULEBOOK.md's activation numbers: total at most 6; cancel-queens
    + 1-to-2. M is the side with more queens (white if equal)."""
    if qw + qb + nw + nb > 6:
        return False
    r = abs(qw - qb)
    n_m, n_l = (nw, nb) if qw >= qb else (nb, nw)
    if r == 0:
        return n_m == n_l
    return r <= n_l - n_m <= 2 * r


def test_every_count_combination_follows_the_rulebook():
    """All 8**4 counter values (7 = seven or more): the GDL's tiny_few +
    tiny_balanced say exactly what the rulebook's numbers say. This pins
    every row of the small arithmetic tables, including those a played
    position can never reach (#539 mutation testing)."""
    _, _, ggp = _both(_k({}))
    model = ggp._model()
    wrong = []
    for qw in range(8):
        for qb in range(8):
            for nw in range(8):
                for nb in range(8):
                    args = tuple(str(x) for x in (qw, qb, nw, nb))
                    gdl = (bool(list(ggp._ask(model, ('tiny_few',) + args)))
                           and bool(list(ggp._ask(
                               model, ('tiny_balanced',) + args))))
                    if gdl != _rulebook(qw, qb, nw, nb):
                        wrong.append((qw, qb, nw, nb, gdl))
    assert wrong == []


def test_the_counter_tables_are_complete():
    """tiny_inc caps at 7; tiny_add adds 0 or 1 to every value; every
    sum tiny_plus can need (two values up to 7, capped) has one answer."""
    _, _, ggp = _both(_k({}))
    model = ggp._model()

    def answers(*pattern):
        return sorted(ggp._ask(model, pattern))
    for n in range(8):
        assert answers('tiny_inc', str(n), '?m') == [
            ('tiny_inc', str(n), str(min(n + 1, 7)))]
        assert answers('tiny_add', str(n), '0', '?m') == [
            ('tiny_add', str(n), '0', str(n))]
        for m in range(8):
            assert answers('tiny_plus', str(n), str(m), '?s') == [
                ('tiny_plus', str(n), str(m), str(min(n + m, 7)))]
