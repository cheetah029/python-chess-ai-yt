"""Every rewording of every game of the paper is valid GDL (2026-12-28).

The check before the last freeze found five that were not, all on test or held-out games, so the final run would have stopped on
them: `inline` took away a helper that `knows` still asked about (three knowledge games), and `extract` pulled out the
condition by which a recursive rule asks itself again (go_5x5, yahtzee), which breaks GDL's limit on recursion."""
import pytest

from ggp.infix import parse_infix
from lgref.bench import catalog, gdl_valid, rewrites

ALL = [g for split in ('dev', 'test', 'heldout') for g in catalog.in_split(split)]
NAMES = ('scramble', 'reorder', 'extract', 'inline', 'duplicate', 'permute', 'successor_relation', 'successor_block',
         'next_helper', 'legal_helper', 'permute_does', 'case_split', 'unfold_cases', 'implied_legal', 'keyword_reads',
         'share_condition', 'guarded_successor')


@pytest.mark.parametrize('game', ALL)
def test_every_rewording_of_the_game_is_valid(game):
    with open(catalog.game_path(game)) as handle:
        forms = parse_infix(handle.read())
    assert gdl_valid.faults(forms) == []
    for name in NAMES:
        read, provenance = rewrites.rewrite(name, forms, seed=0)
        assert gdl_valid.faults(read) == [], name
        assert set(provenance) == set(range(len(read))), name


KNOWS = """
role(a)
role(b)
init(mark(a))
marked(P) :- true(mark(P))
next(mark(P)) :- marked(P)
legal(P, wait) :- marked(P)
legal(P, wait) :- role(P) & ~marked(b)
sees(P, seen(Q)) :- role(P) & true(mark(Q))
sure(P) :- knows(P, marked(a))
terminal :- sure(a)
goal(P, 100) :- role(P)"""


def test_a_helper_that_knows_asks_about_stays():
    text = KNOWS.replace('legal(P, wait) :- role(P) & ~marked(b)\n', 'legal(P, wait) :- role(P)\n')
    got = rewrites.to_text(rewrites.rewrite('inline', parse_infix(text))[0])
    assert 'knows(' in got and got.count('marked(') >= 2            # its definition and the question about it
    assert 'next(mark(' in got and 'next(mark(P)) :- marked' not in got.replace('P_1', 'P')


def test_a_rule_that_asks_itself_keeps_that_condition_beside_what_bounds_it():
    steps = """
        step(1, 2)
        step(2, 3)
        on(1)
        on(2)
        far(X, Y) :- step(X, Y)
        """
    # the only two conditions beside the pulled pair cannot bound Z any more: nothing is pulled out
    bad = parse_infix(steps + 'far(X, Y) :- on(X) & step(X, Z) & far(Z, Y)')
    assert rewrites.rewrite('extract', bad)[0] == bad or gdl_valid.faults(rewrites.rewrite('extract', bad)[0]) == []
    # with three others the last two of them go, and the question stays
    more = parse_infix(steps + 'far(X, Y) :- on(X) & on(Z) & step(X, Z) & on(Z) & far(Z, Y)')
    read = rewrites.rewrite('extract', more)[0]
    assert gdl_valid.faults(read) == [] and len(read) == len(more) + 1


def test_a_recursive_condition_is_still_pulled_out_where_the_limit_allows_it():
    """No other text of the paper changed with the repair: where the pulled pair is within the limit it is pulled as before."""
    text = """
        step(1, 2)
        num(1)
        num(2)
        sum(A, 1, A) :- num(A)
        sum(A, B, C) :- num(A) & num(C) & step(D, B) & sum(A, D, C)"""
    read = rewrites.rewrite('extract', parse_infix(text))[0]
    assert len(read) == 6 and 'aux0' in rewrites.to_text(read) and gdl_valid.faults(read) == []


def test_the_condition_that_bounds_a_recursive_one_stays_beside_it():
    """`q(f(Z))` keeps `p(f(Z))` within the limit; with r it would be pulled out."""
    text = 'q(f(1))\nok(1)\nr(1)\np(1)\np(X) :- p(f(Z)) & ok(Z) & q(f(Z)) & r(X)'
    forms = parse_infix(text)
    assert gdl_valid.faults(forms) == []
    assert gdl_valid.faults(rewrites.rewrite('extract', forms)[0]) == []


def test_what_knows_asks_about_stays_in_every_rewording():
    text = """
role(a)
role(b)
init(mark(a))
seen(P) :- true(mark(P)) & role(P)
seen(P) :- true(mark(P)) & true(late)
next(mark(P)) :- seen(P)
next(late) :- true(mark(P))
legal(P, wait) :- role(P)
sees(P, hint(Q)) :- role(P) & seen(Q)
sure(P) :- knows(P, seen(a))
terminal :- sure(a)
goal(P, 100) :- role(P)"""
    forms = parse_infix(text)
    assert gdl_valid.faults(forms) == []
    for name in NAMES:
        assert gdl_valid.faults(rewrites.rewrite(name, forms)[0]) == [], name


def test_or_is_refused_with_the_reason():
    forms = parse_infix('role(p)\na(1)\nb(1)\nx(X) :- a(X)')[:3] + [('<=', ('x', '?x'), ('or', ('a', '?x'), ('b', '?x')))]
    with pytest.raises(ValueError, match='one rule for each branch'):
        rewrites.rewrite('extract', forms)
