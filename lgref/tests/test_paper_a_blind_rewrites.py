"""The BLIND behaviour-preserving rewrites (#535).

Five rewrite families written by an agent blind to every grouping, to
the method and to every result, from GDL keywords and rule shapes only
(`rewrites.BLIND_REWRITES`). What is pinned here:

  - they sit in their own list and table: `REWRITES`,
    `REPRESENTATION_REWRITES` and `FUNCTIONS` are exactly as before;
  - each is exact (`rewrites.verify`): on every reachable state of the
    development games small enough to enumerate, and on played states of
    the large ones and of some hidden-information test games;
  - provenance: every new statement has an entry, every original is
    covered, plumbing has none;
  - each changes the writing of the development games, except where the
    game has nothing it applies to (pinned);
  - hand-built cases give exactly the expected text;
  - a deliberately broken version of each is caught by `verify`.
"""

import pytest

import lgref  # noqa: F401
from lgref.bench import gdl_valid
from lgref.bench import rewrites as R
from lgref.bench import wellformed
from lgref.bench.catalog import game_path

#: Development games whose reachable states number under 10,000.
EXHAUSTIVE = ('tictactoe', 'nim', 'corridor', 'dropthree', 'montyhall')
LARGE = ('breakthrough5', 'othello4', 'homestead')
ALL_DEV = EXHAUSTIVE + LARGE
#: Hidden information and knowledge (GDL-II, GDL-III) and the largest
#: test games: behaviour only, no grouping is run.
OTHER = ('kuhnpoker', 'leducholdem', 'muddychildren', 'cherylsbirthday',
         'russiancards', 'checkers_4x4', 'skirmish')

#: Where a rewrite has nothing to apply to, it leaves the game as is.
UNCHANGED = {('tictactoe', 'case_split'),      # no rule reads a fact table
             ('nim', 'unfold_cases'),          # no helper with two cases
             ('corridor', 'unfold_cases'),
             ('montyhall', 'unfold_cases'),
             ('breakthrough5', 'unfold_cases')}


def _text(game):
    with open(game_path(game)) as handle:
        return handle.read()


def _forms(text):
    from ggp.infix import parse_infix
    return parse_infix(text)


def _lines(forms):
    return R.to_text(forms).strip().split('\n')


def test_the_blind_list_is_separate():
    assert R.BLIND_REWRITES == ('case_split', 'unfold_cases',
                                'implied_legal', 'keyword_reads',
                                'share_condition')
    assert set(R.BLIND_FUNCTIONS) == set(R.BLIND_REWRITES)
    assert R.REWRITES == ('scramble', 'reorder', 'extract', 'inline',
                          'duplicate', 'permute')
    assert R.REPRESENTATION_REWRITES == (
        'successor_relation', 'successor_block', 'next_helper',
        'legal_helper', 'permute_does')
    # V2.3's guarded rewrite (GUARDED_REWRITES) is development data too.
    assert set(R.FUNCTIONS) == set(R.REWRITES) | set(
        R.REPRESENTATION_REWRITES) | set(R.GUARDED_REWRITES)
    assert not set(R.BLIND_REWRITES) & set(R.FUNCTIONS)


@pytest.mark.parametrize('game', EXHAUSTIVE)
@pytest.mark.parametrize('name', R.BLIND_REWRITES)
def test_exact_on_every_reachable_state(game, name):
    text = _text(game)
    states, mode = wellformed.walk(text, exhaustive=True, limit=10000)
    assert mode == 'exhaustive'
    assert R.verify(name, text, states) == []


@pytest.mark.parametrize('game', LARGE + OTHER)
@pytest.mark.parametrize('name', R.BLIND_REWRITES)
def test_exact_on_played_states(game, name):
    text = _text(game)
    states, _mode = wellformed.walk(text, games=8, seed=9)
    assert R.verify(name, text, states) == []


@pytest.mark.parametrize('game', ALL_DEV)
@pytest.mark.parametrize('name', R.BLIND_REWRITES)
def test_provenance(game, name):
    forms = _forms(_text(game))
    new, provenance = R.rewrite(name, forms)
    assert set(provenance) == set(range(len(new)))
    covered = set()
    for sources in provenance.values():
        assert sources <= set(range(len(forms)))
        covered |= sources
    assert covered == set(range(len(forms)))


@pytest.mark.parametrize('game', ALL_DEV)
@pytest.mark.parametrize('name', R.BLIND_REWRITES)
def test_changes_the_writing_or_says_why(game, name):
    forms = _forms(_text(game))
    new, _p = R.rewrite(name, forms)
    assert (new == forms) == ((game, name) in UNCHANGED)


# ---- hand-built cases with known answers --------------------------------

COUNTER = '\n'.join([
    'role(a)', 'init(n(0))', 'step(0,1)', 'step(1,2)',
    'legal(a,inc) :- true(n(X)) & step(X,Y)',
    'legal(a,inc) :- true(n(5)) & step(5,Y)',
    'next(n(Y)) :- true(n(X)) & step(X,Y)',
    'terminal :- true(n(2))', 'goal(a,100) :- true(n(2))']) + '\n'


def test_case_split_by_hand():
    forms = _forms(COUNTER)
    new, prov = R.rewrite('case_split', forms)
    assert _lines(new) == [
        'role(a)', 'init(n(0))', 'step(0,1)', 'step(1,2)',
        'legal(a,inc) :- true(n(0))', 'legal(a,inc) :- true(n(1))',
        'legal(a,inc) :- true(n(5)) & step(5,Y)',    # no fact unifies
        'next(n(1)) :- true(n(0))', 'next(n(2)) :- true(n(1))',
        'terminal :- true(n(2))', 'goal(a,100) :- true(n(2))']
    assert prov[4] == prov[5] == {4} and prov[6] == {5}
    assert prov[7] == prov[8] == {6}
    assert R.fact_tables(forms) == {'step': [(2, ('step', '0', '1')),
                                             (3, ('step', '1', '2'))]}
    states, _mode = wellformed.walk(COUNTER, exhaustive=True)
    assert R.verify('case_split', COUNTER, states) == []


SWITCH = '\n'.join([
    'role(a)', 'init(on)', 'init(k(1))',
    'legal(a,go)', 'legal(a,wait)',
    'moved :- does(a,go)', 'moved :- true(k(2))',
    'kind(1)', 'kind(K) :- true(k(K))',
    'next(off) :- moved',
    'next(on) :- true(on) & ~moved',
    'next(k(2)) :- kind(K) & does(a,wait)',
    'terminal :- true(off)', 'goal(a,100)']) + '\n'


def test_unfold_cases_by_hand():
    forms = _forms(SWITCH)
    new, prov = R.rewrite('unfold_cases', forms)
    lines = _lines(new)
    # `moved` is still called under `not`, so its definitions stay;
    # `kind` is called nowhere else, so its definitions go.
    assert 'next(off) :- does(a,go)' in lines
    assert 'next(off) :- true(k(2))' in lines
    assert 'next(on) :- true(on) & ~moved' in lines
    assert 'moved :- does(a,go)' in lines
    assert 'next(k(2)) :- does(a,wait)' in lines
    assert not any(line.startswith('kind(') for line in lines)
    assert any(len(s) == 2 for s in prov.values())
    states, mode = wellformed.walk(SWITCH, exhaustive=True)
    assert mode == 'exhaustive'
    assert R.verify('unfold_cases', SWITCH, states) == []


def test_implied_legal_by_hand():
    new, prov = R.rewrite('implied_legal', _forms(SWITCH))
    lines = _lines(new)
    assert 'moved :- does(a,go) & legal(a,go)' in lines
    assert 'next(k(2)) :- kind(K) & does(a,wait) & legal(a,wait)' in lines
    assert prov == R._identity(_forms(SWITCH))
    states, _mode = wellformed.walk(SWITCH, exhaustive=True)
    assert R.verify('implied_legal', SWITCH, states) == []


def test_keyword_reads_by_hand():
    new, prov = R.rewrite('keyword_reads', _forms(SWITCH))
    lines = _lines(new)
    assert 'next(on) :- holds(on) & ~moved' in lines
    assert 'moved :- played(a,go)' in lines
    assert 'terminal :- holds(off)' in lines
    # fluents of no arguments get their own constant-headed definition
    assert lines[-4:] == ['holds(F) :- true(F)',
                          'holds(on) :- true(on)',
                          'holds(off) :- true(off)',
                          'played(R,M) :- does(R,M)']
    assert [prov[i] for i in range(len(new) - 4, len(new))] == [set()] * 4
    states, _mode = wellformed.walk(SWITCH, exhaustive=True)
    assert R.verify('keyword_reads', SWITCH, states) == []


def test_keyword_reads_takes_fresh_names():
    text = SWITCH + 'holds(1)\n'
    new, _p = R.rewrite('keyword_reads', _forms(text))
    assert 'holds_(F) :- true(F)' in _lines(new)


def test_share_condition_by_hand():
    text = '\n'.join([
        'role(a)', 'init(n(0))', 'init(on)',
        'legal(a,go) :- true(on) & true(n(X))',
        'legal(a,stop) :- true(on)',
        'next(n(Y)) :- true(n(Y)) & does(a,stop)',
        'next(n(1)) :- does(a,go)',
        'terminal :- ~true(on)', 'goal(a,100)']) + '\n'
    new, prov = R.rewrite('share_condition', _forms(text))
    assert _lines(new) == [
        'role(a)', 'init(n(0))', 'init(on)',
        'legal(a,go) :- cond_0 & cond_1(X)',
        'legal(a,stop) :- cond_0',
        'next(n(Y)) :- cond_1(Y) & does(a,stop)',
        'next(n(1)) :- does(a,go)',
        'terminal :- ~true(on)', 'goal(a,100)',
        'cond_0 :- true(on)', 'cond_1(S0) :- true(n(S0))']
    assert prov[9] == prov[10] == set()
    states, _mode = wellformed.walk(text, exhaustive=True)
    assert R.verify('share_condition', text, states) == []


# ---- broken versions must be caught ---------------------------------------

def _drop_one_copy(new, prov):
    """Drop one of the copies a split made: the second statement made
    from the same original (case_split), or the first made from two
    (an unfolded copy: caller and definition)."""
    seen = {}
    for i in range(len(new)):
        key = frozenset(prov[i])
        if len(key) == 2 or (key and key in seen):
            keep = [j for j in range(len(new)) if j != i]
            return ([new[j] for j in keep],
                    {k: prov[j] for k, j in enumerate(keep)})
        seen[key] = i
    raise AssertionError('no statement was split')


def _broken(name, forms, function):
    new, prov = function(forms)
    if name in ('case_split', 'unfold_cases'):    # one case lost
        return _drop_one_copy(new, prov)
    if name == 'implied_legal':                   # the guard negated
        out = []
        for form in new:
            if R._is_rule(form):
                body = [('not', g) if isinstance(g, tuple) and g[0] ==
                        'legal' else g for g in R._body(form)]
                form = R._rule(R._head(form), body)
            out.append(form)
        return out, prov
    # keyword_reads, share_condition: the first plumbing definition lost
    first = next(i for i in range(len(new)) if prov[i] == set())
    keep = [j for j in range(len(new)) if j != first]
    return [new[j] for j in keep], {k: prov[j] for k, j in enumerate(keep)}


@pytest.mark.parametrize('name', R.BLIND_REWRITES)
def test_verify_catches_a_broken_version(name, monkeypatch):
    game = 'nim' if name == 'case_split' else 'tictactoe'
    text = _text(game)
    states, _ = wellformed.walk(text, games=10, seed=0)
    assert R.verify(name, text, states) == []
    original = R.BLIND_FUNCTIONS[name]
    monkeypatch.setitem(R.BLIND_FUNCTIONS, name,
                        lambda forms, seed=0: _broken(name, forms, original))
    # a dropped definition leaves a relation undefined: refused when the rewording is made (#663) ...
    if name in ('keyword_reads', 'share_condition'):
        with pytest.raises(gdl_valid.InvalidGDL):
            R.verify(name, text, states)
        monkeypatch.setattr(gdl_valid, 'require', lambda forms, what='': forms)
    # ... and the comparison of play finds it too, without that check
    assert R.verify(name, text, states), name
