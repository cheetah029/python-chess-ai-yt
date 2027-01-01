"""Review 47 (2027-01-01): a fact whose only argument is a term stopped the method; an opening in which all act at once, then turns that the move decides;
a reason for the end left with the move it measures."""
import functools
import json
import os

import pytest

from ggp.infix import forms_to_infix_lines, parse_infix
from lgref.bench import experiments, gdl_valid
from lgref.identify import v23_order
from lgref.identify.clauses import normalize

HERE = os.path.join(os.path.dirname(__file__), 'games')
with open(os.path.join(HERE, 'review47.json')) as _handle:
    GAMES = json.load(_handle)
with open(os.path.join(HERE, 'review46.json')) as _handle:
    OTHERS = json.load(_handle)


def lines(forms):
    """Each statement without spaces."""
    return ['\n'.join(forms_to_infix_lines([f])).replace(' ', '') for f in forms]


def grouped(forms):
    """The groups as sets of positions."""
    nodes = normalize(forms)
    at = {n.node_id: n.index for n in nodes}
    return {frozenset(at[s] for s in g) for g in experiments.grouping_for('lgref_v23', nodes, 0).groups}


@functools.lru_cache(maxsize=None)
def texts(game):
    """The groups as sets of statements without spaces."""
    forms = parse_infix(GAMES[game])
    assert not gdl_valid.faults(forms)
    said = lines(forms)
    return tuple(frozenset(said[k] for k in g) for g in grouped(forms))


def where(game, *starts):
    return [g for g in texts(game) if any(t.startswith(starts) for t in g)]


def as_terms(term, kind):
    """`cell(1, 2, b)` as `cell(at(1, 2, b))`, or also `control(ann)` as `control(is(ann))`."""
    if not isinstance(term, tuple):
        return term
    if term[0] in ('true', 'next', 'init') and len(term) == 2 and isinstance(term[1], tuple) and len(term[1]) > (1 if kind == 'one' else 2):
        return term[0], (term[1][0], ('at', *term[1][1:]))
    return tuple(as_terms(t, kind) for t in term)


@pytest.mark.parametrize('kind', ['one', 'all'])
@pytest.mark.parametrize('game', sorted({**GAMES, **OTHERS}))
def test_facts_written_as_terms(game, kind):
    """No statement is lost, nothing stops, and the order does not matter."""
    forms = [as_terms(f, kind) for f in parse_infix({**OTHERS, **GAMES}[game])]
    groups, last = grouped(forms), len(forms) - 1
    assert set().union(*groups) == set(range(len(forms)))
    assert groups == {frozenset(last - k for k in g) for g in grouped(forms[::-1])}


def test_what_a_variable_is():
    assert v23_order._var('?x') and not v23_order._var('x') and not v23_order._var(('pos', '?x', '1'))


@pytest.mark.parametrize('game, fact', [('battleship', 'phase'), ('until', 'phase'), ('setupfirst', 'stage'), ('sep_loose', 'stage')])
def test_the_turn_after_all_have_placed_their_ships(game, fact):
    """The move decides who is next; all rules of the turn and "nothing to do" are one group, without the moves."""
    turn = where(game, 'next(%s(' % fact)
    assert len(turn) == 1 and where(game, 'legal(P,noop)') == turn
    assert not any(t.startswith(('legal(P,place', 'legal(P,hide', 'legal(P,fire', 'legal(P,aim', 'terminal', 'goal')) for t in turn[0])


@pytest.mark.parametrize('game, reason', [('rowing', 'home:-'), ('rowing', 'aground:-'), ('mountaineers', 'starving:-'), ('mountaineers', 'summit:-'),
                                          ('publicgoods', 'built:-'), ('lighthouse', 'dark:-'), ('lighthouse', 'saved:-')])
def test_a_reason_for_the_end_stands_with_the_end(game, reason):
    assert where(game, reason) == where(game, 'goal(') and not any(t.startswith('legal(') for t in where(game, reason)[0])


def joined(*rules):
    """The groups of `reasons_join`: one rule a letter, `m` for the move's group, `e` for the endings'."""
    nodes = normalize(parse_infix('\n'.join(r for _g, r in rules)))
    groups = {g: frozenset(n.node_id for n in nodes if rules[n.index][0] == g) for g, _r in rules}
    at = {n.node_id: n.index for n in nodes}
    return sorted(sorted(at[s] for s in g) for g in v23_order.reasons_join(nodes, list(groups.values())))


COOK = [('m', 'legal(P, cook) :- role(P)'), ('m', 'next(food(M)) :- does(P, cook) & true(food(N)) & inc(M, N)'), ('m', 'starving :- true(food(0))')]
ENDS = [('e', 'terminal :- starving'), ('e', 'goal(P, 0) :- role(P) & starving')]


def test_which_reasons_go_to_the_endings():
    assert joined(*COOK, *ENDS) == [[0, 1], [2, 3, 4]]
    assert joined(*COOK, *ENDS, ('x', 'legal(P, beg) :- role(P) & starving')) == [[0, 1, 2], [3, 4], [5]]              # also a move asks it
    assert joined(COOK[0], COOK[2], *ENDS) == [[0, 1], [2, 3]]                                                          # a single rule would be left
    clock = [('m', 'next(step(N)) :- true(step(M)) & inc(M, N)'), ('m', 'next(step(9)) :- true(step(9))'), ('m', 'late :- true(step(9))')]
    assert joined(*clock, ('e', 'terminal :- late'), ('e', 'goal(P, 0) :- role(P) & late')) == [[0, 1, 2], [3, 4]]      # a clock keeps the ending it brings
