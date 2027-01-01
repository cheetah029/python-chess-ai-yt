"""Review 48 (2027-01-01): a move's permission with an unrelated move; a reason for the end where the
rules are told through `after`; names that only wrap a value, `control(is(ann))`."""
import functools
import json
import os

import pytest

from ggp.infix import forms_to_infix_lines, parse_infix
from lgref.bench import experiments, gdl_valid
from lgref.identify import v23_order
from lgref.identify.clauses import normalize

with open(os.path.join(os.path.dirname(__file__), 'games', 'review48.json')) as _handle:
    GAMES = json.load(_handle)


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
    groups = grouped(forms)
    assert set().union(*groups) == set(range(len(forms)))
    return tuple(frozenset(said[k] for k in g) for g in groups)


def where(game, *starts):
    return [g for g in texts(game) if any(t.startswith(starts) for t in g)]


@pytest.mark.parametrize('game, allowed, effect', [
    ('triage', 'legal(random,worsen(X))', 'next(sick(X,M))'), ('triage', 'legal(doctor,fetch)', 'next(bandages(C)):-does(doctor,fetch)'),
    ('snap', 'legal(P,snap)', 'next(score(P,M))'), ('snap', 'legal(random,turnup(K))', 'next(face(K)):-does'),
    ('highjump', 'legal(P,jump)', 'next(lives(P,M))'), ('hailfarm', 'legal(random,hail)', 'next(crop(M)):-damaged')])
def test_a_permission_stands_with_what_its_move_brings(game, allowed, effect):
    assert where(game, allowed) == where(game, effect)


def test_an_option_without_effect_goes_along():
    assert where('triage', 'legal(random,calm)') == where('triage', 'legal(random,worsen(X))')


def test_the_turn_is_whole_where_two_rules_say_when_it_ends():
    """If the player stops, or throws a farkle: each of the two may stand with its move (a known limit), the turn change and "nothing to do" are one."""
    turn = where('farkle', 'next(shooter(')
    assert len(turn) == 1 and turn == where('farkle', 'legal(P,noop)')


@pytest.mark.parametrize('game', ['hogan', 'hogan_after'])
def test_a_reason_for_the_end_also_where_rules_are_told_through_after(game):
    assert where(game, 'strikerwins:-') == where(game, 'goal(')


def unwrapped(*rules):
    """What is read for these rules, without spaces, `('p', 'ann')` as it is named."""
    forms = parse_infix('\n'.join(rules))
    read = v23_order.without_wrappers(forms)
    return None if read == forms else lines(read)


def test_a_name_that_only_wraps_a_value_is_not_read():
    assert unwrapped('init(up(is(ann)))', 'next(up(is(Q))) :- true(up(is(P))) & after(P, Q)') == ['init(up(ann))', 'next(up(Q)):-true(up(P))&after(P,Q)']
    assert unwrapped('init(king(at(1, 2)))', 'next(king(at(X, Y))) :- does(P, go(to(X, Y)))') == ['init(king(1,2))', 'next(king(X,Y)):-does(P,go(X,Y))']
    assert unwrapped('init(up(is(so(ann))))', 'next(up(is(so(P)))) :- does(P, go)') == ['init(up(ann))', 'next(up(P)):-does(P,go)']


@pytest.mark.parametrize('rules', [
    ('init(c(f(1)))', 'next(c(X)) :- true(c(X))', 'next(c(f(Y))) :- t(Y)', 't(1)'),                   # a variable stands there too
    ('init(c(f(1)))', 'init(c(g(1)))', 'next(c(f(Y))) :- true(c(g(Y)))', 'next(c(g(Y))) :- true(c(f(Y)))'),  # two kinds of term
    ('init(c(at(1, 2)))', 'init(c(1, 2))', 'next(c(at(X, Y))) :- true(c(at(X, Y)))'),                 # it would look like the other fact
    ('init(c(1))', 'next(c(X)) :- true(c(X))'),
    ('init(c(1))', 'hidden(N) :- true(c(N))', 'common :- knows(hidden(1))')])                           # a name that a rule defines
def test_a_name_that_says_something_is_read(rules):
    assert unwrapped(*rules) is None


def test_a_player_named_by_a_term_is_one_name():
    """The same name everywhere, also where no variable ties it to the player."""
    read = unwrapped('role(p(ann))', 'role(p(bob))', 'init(up(p(ann)))', 'next(up(p(bob))) :- true(up(p(ann)))')
    ann = read[0][len('role('):-1]
    assert read[2] == 'init(up(%s))' % ann and read[3].endswith('true(up(%s))' % ann) and ann not in read[1]


def test_a_fact_and_a_relation_may_share_a_name():
    assert unwrapped('init(played(at(1, 2)))', 'played(1, 2, 3)', 'next(played(at(X, Y))) :- true(played(at(X, Y)))')[0] == 'init(played(1,2))'


def wrap(term, kind, players):
    """`control(ann)` as `control(is(ann))`, or the player ann as `p(ann)`."""
    if not isinstance(term, tuple):
        return ('p', term) if kind == 'player' and term in players else term
    if kind == 'fact' and term[0] in ('true', 'next', 'init') and isinstance(term[1], tuple) and len(term[1]) > 1:
        return term[0], (term[1][0], ('is', *term[1][1:]))
    return (term[0], *(wrap(t, kind, players) for t in term[1:]))


@pytest.mark.parametrize('kind', ['fact', 'player'])
@pytest.mark.parametrize('game', sorted(GAMES))
def test_the_groups_are_those_of_the_plain_text(game, kind):
    forms = parse_infix(GAMES[game])
    players = {f[1] for f in forms if f[0] == 'role' and f[1] != 'random'}
    assert grouped([wrap(f, kind, players) for f in forms]) == grouped(forms)
