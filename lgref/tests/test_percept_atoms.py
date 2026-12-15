"""Percepts are behaviour (#565).

A change to what a player is TOLD (a GDL-II `sees` rule) is a rule
change. Before #565 the atom set held only legal, next, terminal and
goal, so such a change was invisible. These hand-built games have known
answers.
"""

import pickle

from lgref.bench import ablation_metrics as am
from lgref.bench import behaviour as bh

# One player guesses a hidden coin (set by `random`), then is told
# whether the guess was right. Two plies: random hides, then p guesses.
BASE = """
role(random)
role(p)
init(stage(hide))
legal(random, hide(C)) :- true(stage(hide)) & coin(C)
legal(p, noop) :- true(stage(hide))
legal(random, noop) :- true(stage(guess))
legal(p, guess(C)) :- true(stage(guess)) & coin(C)
coin(heads)
coin(tails)
next(stage(guess)) :- true(stage(hide))
next(stage(done)) :- true(stage(guess))
next(hidden(C)) :- does(random, hide(C))
next(hidden(C)) :- true(hidden(C))
next(right) :- does(p, guess(C)) & true(hidden(C))
sees(p, told(right)) :- does(p, guess(C)) & true(hidden(C))
sees(p, told(wrong)) :- does(p, guess(C)) & ~true(hidden(C))
terminal :- true(stage(done))
goal(p, 100) :- true(right)
goal(p, 0) :- ~true(right)
goal(random, 0)
"""

# The same game, but p is never told the outcome: only `sees` changed.
SILENT = '\n'.join(line for line in BASE.splitlines()
                   if not line.startswith('sees('))

# A game with no percepts at all.
PLAIN = """
role(p)
init(step(0))
legal(p, go)
next(step(1)) :- true(step(0))
terminal :- true(step(1))
goal(p, 100) :- true(step(1))
goal(p, 0) :- ~true(step(1))
"""


def _states(text):
    from lgref.bench import wellformed
    found, _mode = wellformed.walk(text, exhaustive=True, limit=1000)
    return sorted(found, key=lambda s: sorted(map(repr, s)))


def test_has_percepts_reads_rules_not_comments():
    assert bh.has_percepts(BASE)
    assert not bh.has_percepts(SILENT)
    assert not bh.has_percepts(PLAIN)
    assert not bh.has_percepts('% sees(p, x) is only a comment\n' + PLAIN)
    assert not bh.has_percepts(PLAIN + '\nforesees(x)\n')
    assert bh.has_percepts('(<= (sees p x) (true y))')


def test_percepts_are_recorded_where_next_is():
    states = _states(BASE)
    beh = bh.behaviour(BASE, states)
    assert beh.loads and not beh.error
    told = {v for v in beh.sees.values() if v}
    assert told == {frozenset([('told', 'right')]),
                    frozenset([('told', 'wrong')])}
    # every percept key is a (state, joint) that also has a successor
    assert {(i, j) for i, j, _r in beh.sees} == set(beh.next)


def test_a_change_only_to_percepts_is_now_visible():
    states = _states(BASE)
    base = bh.behaviour(BASE, states)
    silent = bh.behaviour(SILENT, states)
    assert bh.changes_anything(base, silent)
    # and ONLY percept atoms changed
    diff = am.atoms(base) ^ am.atoms(silent)
    kinds = am.kind_counts(diff)
    assert kinds['sees'] > 0
    assert kinds['legal'] == kinds['next'] == kinds['terminal'] == 0
    assert kinds['goal'] == 0


def test_the_percept_only_change_is_scored_exact_against_itself():
    states = _states(BASE)
    base = bh.behaviour(BASE, states)
    silent = bh.behaviour(SILENT, states)
    scores = bh.agreement(base, silent, silent)
    assert scores['changed_ref'] > 0
    assert scores['precision'] == scores['recall'] == 1.0
    result = am.compare(am.atoms(silent), am.atoms(silent), am.atoms(base))
    assert result['exactness'] == 0


def test_a_game_without_percepts_has_no_percept_atoms():
    states = _states(PLAIN)
    beh = bh.behaviour(PLAIN, states)
    assert beh.sees == {}
    assert all(atom[0] != 'sees' for atom in am.atoms(beh))


def test_a_behaviour_pickled_before_565_still_compares():
    states = _states(BASE)
    base = bh.behaviour(BASE, states)
    old = bh.Behaviour()
    for name in ('loads', 'error', 'legal', 'terminal', 'goal', 'next',
                 'roles'):
        setattr(old, name, getattr(base, name))
    del old.sees                       # as a pre-#565 pickle loads
    old = pickle.loads(pickle.dumps(old))
    assert not bh.changes_anything(old, old)
    assert all(atom[0] != 'sees' for atom in am.atoms(old))


def test_percept_atoms_name_the_action_like_successors():
    atom = ('sees', 0, ('noop', ('guess', 'heads')), 'p', ('told', 'right'))
    assert am.action_type(atom) == 'guess'
