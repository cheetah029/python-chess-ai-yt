"""The third blind rewording set: five behaviour-preserving families in
`BLIND3_REWRITES`, plus one in `BLIND3_SEEN_REWRITES` (its description
was seen by the coordinator before the freeze), tested the same way.

Each family must be EXACT on every development game (`rewrites.verify`
finds no difference in roles, the initial state, terminality, legal
moves, goals, successors or percepts), and its deliberately broken twin
must be REJECTED wherever the family changes the game. Small games are
checked on every reachable state; the others on the states of 8 random
games (seed 9). Hand-built cases pin the exact output of each family.

The families are described in docs/paper-a/blind-set-3-families.md.
"""

import pytest

import lgref  # noqa: F401
from lgref.bench import rewrites as R
from lgref.bench import wellformed
from lgref.bench.catalog import game_path, in_split

#: The 18 development games of the split the set was written against.
DEV_GAMES = ('tictactoe', 'nim', 'corridor', 'breakthrough5', 'othello4',
             'dropthree', 'montyhall', 'homestead', 'connect_four',
             'drop_shogi_mini', 'dobutsu_shogi', 'race_dice', 'tricks_mini',
             'light_cycles_3p', 'peg_solitaire', 'breakthrough',
             'kriegtictactoe', 'kriegmnk_5_5_4')
#: Development games whose reachable states number under 10,000.
EXHAUSTIVE = ('tictactoe', 'nim', 'corridor', 'dropthree', 'montyhall')

#: Where a family has nothing to apply to it leaves the game as written
#: (and so does its twin). Measured; `test_unchanged_is_exactly_this`
#: keeps the list honest.
_NO_NEGATED_CASES = ('tictactoe', 'nim', 'corridor', 'breakthrough5',
                     'othello4', 'dropthree', 'montyhall', 'connect_four',
                     'tricks_mini', 'light_cycles_3p', 'peg_solitaire',
                     'breakthrough', 'kriegtictactoe', 'kriegmnk_5_5_4')
_NO_SPECIALIZE = ('nim', 'corridor', 'breakthrough5', 'othello4',
                  'montyhall', 'race_dice', 'tricks_mini', 'light_cycles_3p',
                  'peg_solitaire', 'breakthrough')
_NO_ROLE_CASES = ('montyhall', 'peg_solitaire')
_NO_STATIC_FACTS = ('tictactoe', 'breakthrough5', 'dropthree', 'montyhall',
                    'breakthrough', 'kriegtictactoe', 'kriegmnk_5_5_4')
UNCHANGED = frozenset(
    [(g, 'negated_cases') for g in _NO_NEGATED_CASES]
    + [(g, 'specialize_args') for g in _NO_SPECIALIZE]
    + [(g, 'role_cases') for g in _NO_ROLE_CASES]
    + [(g, 'static_facts') for g in _NO_STATIC_FACTS])

#: Every family of the set: the blind list, and the family whose
#: description the coordinator saw (kept, tested, out of the blind list).
ALL = R.BLIND3_REWRITES + R.BLIND3_SEEN_REWRITES

_STATES = {}


def _text(game):
    with open(game_path(game)) as handle:
        return handle.read()


def _states(game):
    if game not in _STATES:
        text = _text(game)
        if game in EXHAUSTIVE:
            states, mode = wellformed.walk(text, exhaustive=True,
                                           limit=10000)
            assert mode == 'exhaustive', (game, mode)
        else:
            states, _mode = wellformed.walk(text, games=8, seed=9)
        _STATES[game] = states
    return _STATES[game]


def _forms(text):
    from ggp.infix import parse_infix
    return parse_infix(text)


def _lines(forms):
    return R.to_text(forms).strip().split('\n')


def _verify_broken(name, text, states, monkeypatch):
    monkeypatch.setitem(R.BLIND3_FUNCTIONS, name, R.BLIND3_BROKEN[name])
    try:
        return R.verify(name, text, states)
    except Exception as error:    # a twin may also break the engine
        return ['raised {}'.format(type(error).__name__)]


# ---- the list --------------------------------------------------------------

def test_the_third_list_is_separate():
    assert R.BLIND3_REWRITES == ('negated_cases', 'split_join',
                                 'specialize_args', 'role_cases',
                                 'static_facts')
    assert R.BLIND3_SEEN_REWRITES == ('dead_copy',)
    assert not set(R.BLIND3_REWRITES) & set(R.BLIND3_SEEN_REWRITES)
    assert set(R.BLIND3_FUNCTIONS) == set(ALL)
    assert set(R.BLIND3_BROKEN) == set(ALL)
    earlier = (set(R.REWRITES) | set(R.REPRESENTATION_REWRITES)
               | set(R.GUARDED_REWRITES) | set(R.FUNCTIONS)
               | set(R.BLIND_REWRITES) | set(R.BLIND_FUNCTIONS))
    assert not earlier & set(ALL)


def test_the_earlier_lists_are_unchanged():
    assert R.REWRITES == ('scramble', 'reorder', 'extract', 'inline',
                          'duplicate', 'permute')
    assert R.BLIND_REWRITES == ('case_split', 'unfold_cases',
                                'implied_legal', 'keyword_reads',
                                'share_condition')


@pytest.mark.parametrize('name', ALL)
def test_rewrite_finds_the_family_by_name(name):
    forms = _forms(COUNTER)
    assert R.rewrite(name, forms) == R.BLIND3_FUNCTIONS[name](list(forms))


def test_the_dev_split_is_the_one_written_against():
    assert sorted(in_split('dev')) == sorted(DEV_GAMES)


# ---- hand-built cases -------------------------------------------------------

COUNTER = """
role(a)
role(b)
init(turn(a))
init(count(0))
num(0)
num(1)
num(2)
num(3)
succ(0,1)
succ(1,2)
succ(2,3)
legal(P,inc) :- true(turn(P)) & true(count(N)) & succ(N,M)
legal(P,pass) :- true(turn(P))
legal(P,wait) :- role(P) & ~true(turn(P))
next(count(M)) :- does(P,inc) & true(count(N)) & succ(N,M)
next(count(N)) :- does(P,pass) & true(count(N))
next(turn(b)) :- true(turn(a))
next(turn(a)) :- true(turn(b))
small(N) :- num(N) & distinct(N,3) & distinct(N,2)
ge(N,K) :- succ(K,N)
ge(N,N) :- num(N)
terminal :- true(count(N)) & ~small(N)
goal(P,100) :- true(turn(P)) & true(count(N)) & ge(N,2)
goal(P,0) :- role(P) & ~true(turn(P))
goal(P,50) :- true(turn(P)) & true(count(N)) & ~ge(N,2)
"""


def _changed(name, text=COUNTER):
    forms = _forms(text)
    new, prov = R.rewrite(name, forms)
    before = set(_lines(forms))
    return [line for line in _lines(new) if line not in before], new, prov


def _exact_and_twin_rejected(name, text, monkeypatch):
    states, mode = wellformed.walk(text, exhaustive=True)
    assert mode == 'exhaustive'
    assert R.verify(name, text, states) == []
    assert _verify_broken(name, text, states, monkeypatch)


def test_negated_cases_by_hand(monkeypatch):
    added, new, prov = _changed('negated_cases')
    assert added == [
        'terminal :- true(count(N)) & ~num(N)',
        'terminal :- true(count(N)) & num(N) & ~distinct(N,3)',
        'terminal :- true(count(N)) & num(N) & distinct(N,3)'
        ' & ~distinct(N,2)']
    # `small` is called nowhere else, so its definition is dropped; each
    # case comes from the caller (21) and the definition (18).
    assert not any(line.startswith('small(') for line in _lines(new))
    assert sorted(map(sorted, (p for p in prov.values() if len(p) > 1))) \
        == [[18, 21]] * 3
    _exact_and_twin_rejected('negated_cases', COUNTER, monkeypatch)


def test_negated_cases_leaves_local_variables_alone():
    """`~p(X)` where p's body has a variable not in its head cannot be
    split into literals (the local variable would be unbound)."""
    text = COUNTER.replace('small(N) :- num(N) & distinct(N,3) & '
                           'distinct(N,2)',
                           'small(N) :- succ(N,M) & distinct(M,3)')
    added, _new, _prov = _changed('negated_cases', text)
    assert added == []


def test_negated_cases_keeps_a_definition_still_called():
    text = COUNTER + 'goal(P,25) :- role(P) & small(3) & true(turn(Q))\n'
    _added, new, _prov = _changed('negated_cases', text)
    assert 'small(N) :- num(N) & distinct(N,3) & distinct(N,2)' in \
        _lines(new)


def test_split_join_by_hand(monkeypatch):
    added, _new, _prov = _changed('split_join')
    assert added == [
        'legal(P,inc) :- true(turn(P)) & true(count(N)) & succ(NB,M)'
        ' & ~distinct(N,NB)',
        'next(count(M)) :- does(P,inc) & true(count(N)) & succ(NB2,M)'
        ' & ~distinct(N,NB2)']
    _exact_and_twin_rejected('split_join', COUNTER, monkeypatch)


#: A helper that is safe only when called with its arguments bound: its
#: head variable P occurs only in `distinct` (as corridor's `clear`).
GUARDED = """
role(a)
role(b)
init(at(a,1))
init(at(b,3))
init(turn(a))
cell(1)
cell(2)
cell(3)
cell(4)
cell(5)
step(1,2)
step(2,3)
step(3,4)
step(4,5)
free(P,S) :- true(at(Q,T)) & distinct(P,Q) & distinct(S,T)
legal(P,go(S)) :- true(turn(P)) & true(at(P,T)) & step(T,S) & free(P,S)
legal(P,wait) :- role(P) & ~true(turn(P))
next(at(P,S)) :- does(P,go(S))
next(at(P,T)) :- true(at(P,T)) & does(P,wait)
next(turn(b)) :- true(turn(a))
next(turn(a)) :- true(turn(b))
terminal :- true(at(a,5))
terminal :- true(at(b,5))
goal(P,100) :- true(at(P,5))
goal(P,0) :- role(P) & ~true(at(P,5))
"""


def test_split_join_never_renames_inside_a_helper_call(monkeypatch):
    """Found on corridor while writing the family: renaming the last
    occurrence of P into `free(P, S)` calls `free` with P unbound, and
    the evaluator then reads `distinct` of an unbound variable. Only
    literals that read stored facts (`true`, `does`, `role`, a fact
    table) are renamed."""
    added, _new, _prov = _changed('split_join', GUARDED)
    assert 'legal(P,go(S)) :- true(turn(P)) & true(at(PB,T))' \
        ' & ~distinct(P,PB) & step(TB,S) & ~distinct(T,TB) & free(P,S)' \
        in added
    _exact_and_twin_rejected('split_join', GUARDED, monkeypatch)


def test_split_join_mutant_that_renames_helper_calls_is_caught(
        monkeypatch):
    """The mutation check: count every defined predicate as stored
    facts, so the last occurrence may be a helper call, and `verify`
    must reject the result."""
    states, _mode = wellformed.walk(GUARDED, exhaustive=True)
    monkeypatch.setattr(R, '_b3_fact_tables', lambda forms: {
        R._name(R._head(f)) for f in forms})
    assert R.verify('split_join', GUARDED, states)


def test_dead_copy_by_hand(monkeypatch):
    added, new, prov = _changed('dead_copy')
    assert 'terminal :- true(count(N)) & ~small(N) & ~true(count(N))' in \
        added
    assert 'ge(N,N) :- num(N) & ~num(N)' in added
    # one copy per rule, right after its source, from that source only
    forms = _forms(COUNTER)
    rules = [i for i, f in enumerate(forms) if R._is_rule(f)]
    assert len(new) == len(forms) + len(rules)
    for i in rules:
        assert [k for k, p in prov.items() if p == {i}] == \
            [k for k in range(len(new)) if prov[k] == {i}]
        assert len([k for k, p in prov.items() if p == {i}]) == 2
    _exact_and_twin_rejected('dead_copy', COUNTER, monkeypatch)


def test_dead_copy_never_negates_a_literal_that_leads_back():
    """A recursive call is not negated (that would add a negative
    cycle); the next literal is."""
    text = COUNTER + ('reach(N) :- num(N) & distinct(N,0)\n'
                      'reach(M) :- reach(N) & succ(N,M)\n')
    added, _new, _prov = _changed('dead_copy', text)
    assert 'reach(M) :- reach(N) & succ(N,M) & ~succ(N,M)' in added


def test_specialize_args_by_hand(monkeypatch):
    added, new, prov = _changed('specialize_args')
    assert added == ['ge_2(N) :- succ(2,N)', 'ge_2(2) :- num(2)',
                     'goal(P,100) :- true(turn(P)) & true(count(N))'
                     ' & ge_2(N)',
                     'goal(P,50) :- true(turn(P)) & true(count(N))'
                     ' & ~ge_2(N)']
    assert not any(line.startswith('ge(') for line in _lines(new))
    _exact_and_twin_rejected('specialize_args', COUNTER, monkeypatch)


def test_specialize_args_drops_a_definition_that_cannot_match():
    text = COUNTER.replace('ge(N,N) :- num(N)', 'ge(N,N) :- num(N)\n'
                           'ge(3,1)')
    _added, new, _prov = _changed('specialize_args', text)
    assert 'ge_2(3)' not in _lines(new)


def test_role_cases_by_hand(monkeypatch):
    added, new, prov = _changed('role_cases')
    assert 'legal(a,inc) :- true(turn(a)) & true(count(N)) & succ(N,M)' \
        in added
    assert 'next(count(N)) :- does(b,pass) & true(count(N))' in added
    assert 'goal(b,0) :- role(b) & ~true(turn(b))' in added
    # rules with no role variable are untouched
    assert 'next(turn(b)) :- true(turn(a))' in _lines(new)
    _exact_and_twin_rejected('role_cases', COUNTER, monkeypatch)


def test_role_cases_leaves_a_keyword_read_in_a_body_alone():
    """If a rule reads `legal(R, M)`, a non-role instance could matter,
    so `legal` heads are not instantiated."""
    text = COUNTER + 'stuck :- role(R) & ~legal(R,inc)\n'
    added, _new, _prov = _changed('role_cases', text)
    assert not any(line.startswith('legal(a,inc)') for line in added)
    # a `role(P)` literal still makes P a role variable
    assert 'legal(a,wait) :- role(a) & ~true(turn(a))' in added


def test_static_facts_by_hand(monkeypatch):
    added, new, prov = _changed('static_facts')
    assert added == ['small(0)', 'small(1)', 'ge(0,0)', 'ge(1,0)',
                     'ge(1,1)', 'ge(2,1)', 'ge(2,2)', 'ge(3,2)', 'ge(3,3)']
    lines = _lines(new)
    assert not any(':-' in line for line in lines
                   if line.startswith(('small(', 'ge(')))
    # each fact comes from the rule(s) that derive it: ge(1,0) from the
    # succ rule (19) only, ge(1,1) from the num rule (20) only
    forms = _forms(COUNTER)
    index = {R.to_text([f]).strip(): k for k, f in enumerate(new)}
    assert prov[index['ge(1,0)']] == {19}
    assert prov[index['ge(1,1)']] == {20}
    assert prov[index['small(0)']] == {18}
    assert R._is_rule(forms[19]) and R._is_rule(forms[20])
    _exact_and_twin_rejected('static_facts', COUNTER, monkeypatch)


def test_static_facts_keeps_what_reads_the_state_or_is_unsafe():
    """A helper that reads `true` (or `does`) depends on the position; a
    rule whose head variable is bound only through `distinct` has no
    finite extension to write out; a helper calling either stays too."""
    text = COUNTER + ('mine(N) :- true(count(N))\n'
                      'apart(P,S) :- num(S) & distinct(P,S)\n'
                      'uses(S) :- apart(a,S)\n')
    added, new, _prov = _changed('static_facts', text)
    lines = _lines(new)
    assert 'mine(N) :- true(count(N))' in lines
    assert 'apart(P,S) :- num(S) & distinct(P,S)' in lines
    assert 'uses(S) :- apart(a,S)' in lines
    assert 'small(0)' in added


def test_static_facts_reaches_a_recursive_fixpoint(monkeypatch):
    text = COUNTER + ('above(N,M) :- succ(M,N)\n'
                      'above(N,M) :- succ(K,N) & above(K,M)\n'
                      'goal(P,75) :- true(turn(P)) & true(count(N))'
                      ' & above(N,0) & ~ge(N,2)\n')
    added, _new, _prov = _changed('static_facts', text)
    assert sorted(a for a in added if a.startswith('above(')) == [
        'above(1,0)', 'above(2,0)', 'above(2,1)', 'above(3,0)',
        'above(3,1)', 'above(3,2)']


def test_static_facts_mutant_that_skips_distinct_is_caught(monkeypatch):
    """The mutation check: an evaluator that ignores `distinct` writes
    out too many facts, and `verify` must reject the result."""
    states, _mode = wellformed.walk(COUNTER, exhaustive=True)
    derive = R._b3_derive

    def careless(form, extension):
        body = [g for g in R._body(form) if g[0] != 'distinct']
        return derive(R._b3_rule(R._head(form), body), extension)
    monkeypatch.setattr(R, '_b3_derive', careless)
    assert R.verify('static_facts', COUNTER, states)


def test_static_facts_leaves_a_large_extension_alone(monkeypatch):
    monkeypatch.setattr(R, 'STATIC_FACTS_MAX', 3)
    added, new, _prov = _changed('static_facts')
    assert 'ge(N,K) :- succ(K,N)' in _lines(new)
    assert added == ['small(0)', 'small(1)']


# ---- every dev game ---------------------------------------------------------

@pytest.mark.parametrize('game', DEV_GAMES)
@pytest.mark.parametrize('name', ALL)
def test_provenance_conventions(game, name):
    forms = _forms(_text(game))
    new, prov = R.rewrite(name, forms)
    assert sorted(prov) == list(range(len(new)))
    for k, origin in prov.items():
        assert origin, 'this set adds no plumbing'
        assert origin <= set(range(len(forms)))
    for k, form in enumerate(new):
        if form in forms and len(prov[k]) == 1:
            assert forms[next(iter(prov[k]))] == form or \
                name == 'dead_copy'


@pytest.mark.parametrize('game', DEV_GAMES)
@pytest.mark.parametrize('name', ALL)
def test_unchanged_is_exactly_this(game, name):
    forms = _forms(_text(game))
    new, _prov = R.rewrite(name, forms)
    assert (_lines(new) == _lines(forms)) == ((game, name) in UNCHANGED)


@pytest.mark.parametrize('game', DEV_GAMES)
@pytest.mark.parametrize('name', ALL)
def test_exact_on_every_dev_game(game, name):
    assert R.verify(name, _text(game), _states(game)) == []


@pytest.mark.parametrize('game', DEV_GAMES)
@pytest.mark.parametrize('name', ALL)
def test_broken_twin_is_rejected(game, name, monkeypatch):
    text = _text(game)
    if (game, name) in UNCHANGED:
        twin, _prov = R.BLIND3_BROKEN[name](_forms(text))
        assert _lines(twin) == _lines(_forms(text))
        return
    assert _verify_broken(name, text, _states(game), monkeypatch), \
        (game, name)
