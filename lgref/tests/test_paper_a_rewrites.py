"""Behaviour-preserving rewrites for Experiment 4 (Paper A).

Each rewrite must (1) change the writing, (2) keep the game -- checked
on every reachable state of the small dev games -- and (3) carry a
provenance map that covers every original statement. `verify` itself
must catch a rewrite that does change the game.
"""

import pytest

import lgref  # noqa: F401
from lgref.bench import gdl_valid
from lgref.bench import rewrites as R
from lgref.bench import wellformed
from lgref.bench.catalog import game_path

SMALL = ('tictactoe', 'nim', 'corridor')


def _text(game):
    with open(game_path(game)) as handle:
        return handle.read()


def _forms(game):
    from ggp.infix import parse_infix
    return parse_infix(_text(game))


@pytest.mark.parametrize('game', SMALL)
@pytest.mark.parametrize('name', R.REWRITES)
def test_rewrite_preserves_behaviour_on_every_reachable_state(game, name):
    text = _text(game)
    states, mode = wellformed.walk(text, exhaustive=True, limit=10000)
    assert mode == 'exhaustive'
    assert R.verify(name, text, states) == []


@pytest.mark.parametrize('game', ('breakthrough5', 'othello4'))
@pytest.mark.parametrize('name', R.REWRITES)
def test_rewrite_preserves_behaviour_on_the_pilots(game, name):
    text = _text(game)
    states, _mode = wellformed.walk(text, games=15, seed=9)
    assert R.verify(name, text, states) == []


@pytest.mark.parametrize('name', R.REWRITES)
def test_rewrite_changes_the_writing(name):
    forms = _forms('othello4')
    new, _prov = R.rewrite(name, forms)
    assert new != forms


@pytest.mark.parametrize('name', R.REWRITES)
def test_provenance_covers_every_original_statement(name):
    forms = _forms('breakthrough5')
    new, provenance = R.rewrite(name, forms)
    assert set(provenance) == set(range(len(new)))
    covered = set()
    for sources in provenance.values():
        covered |= sources
    assert covered == set(range(len(forms)))


def test_count_changing_rewrites_change_the_count():
    forms = _forms('othello4')
    for name in ('extract', 'inline', 'duplicate'):
        new, _prov = R.rewrite(name, forms)
        assert len(new) != len(forms), name


def test_verify_catches_a_rewrite_that_changes_the_game(monkeypatch):
    """Drop one statement while claiming to rewrite: verify must say so."""
    text = _text('tictactoe')
    original = R.FUNCTIONS['permute']

    def broken(forms, seed=0):
        new, prov = original(forms, seed)
        return new[:-2] + new[-1:], prov

    monkeypatch.setitem(R.FUNCTIONS, 'permute', broken)
    states, _ = wellformed.walk(text, games=10, seed=0)
    assert R.verify('permute', text, states)


def test_helpers_exclude_state_and_keywords():
    names = R.helpers(_forms('breakthrough5'))
    assert 'cell' not in names and 'legal' not in names
    assert 'capture' in names and 'forward' in names


def test_verify_sees_percepts():
    """A rewrite that drops Monty Hall's `sees` rule changes what the
    candidate is told and nothing else; verify must notice."""
    text = _text('montyhall')
    original = R.FUNCTIONS['permute']

    def drop_sees(forms, seed=0):
        new, prov = original(forms, seed)
        keep = [i for i, f in enumerate(new)
                if not (isinstance(f, tuple) and f[0] == '<='
                        and f[1][0] == 'sees')]
        return [new[i] for i in keep], {j: prov[i]
                                        for j, i in enumerate(keep)}

    states, _ = wellformed.walk(text, games=20, seed=0)
    import pytest
    with pytest.MonkeyPatch.context() as mp:
        mp.setitem(R.FUNCTIONS, 'permute', drop_sees)
        found = R.verify('permute', text, states)
        assert any('percepts' in p for p in found)
    assert R.verify('permute', text, states) == []


def test_permute_leaves_an_action_named_like_a_helper_alone():
    """#386: checkers' helper `jump/5` shares its name with the action
    `jump/4`. Rotating every term named `jump` rotated the action inside
    `legal` and `does`, so the rewritten game had different moves."""
    from ggp.infix import parse_infix
    text = '\n'.join([
        'role(a)', 'init(at(1))', 'init(control(a))',
        'jump(P,X,Y) :- true(at(X)) & succ(X,Y) & role(P)',
        'succ(1,2)', 'succ(2,3)',
        'legal(P,jump(X,Y)) :- true(control(P)) & jump(P,X,Y)',
        'next(at(Y)) :- does(P,jump(X,Y))',
        'next(control(a)) :- true(control(a))',
        'terminal :- true(at(3))', 'goal(a,100) :- true(at(3))'])
    new, _prov = R.rewrite('permute', parse_infix(text))
    does = [g for f in new if f[0] == '<=' for g in f[2:]
            if g[0] == 'does']
    legal = [f[1] for f in new if f[0] == '<=' and f[1][0] == 'legal']
    actions = does + legal
    assert all(t[2] == ('jump', '?x', '?y') for t in actions), actions
    states, _ = wellformed.walk(text, exhaustive=True)
    assert R.verify('permute', text, states) == []


@pytest.mark.parametrize('game', ['checkers_4x4', 'foxgeese_mini',
                                  'kalah_mini', 'dotsboxes_2x2', 'hex_3x3',
                                  'chomp_3x3', 'synth_independent',
                                  'synth_shared', 'synth_redundant',
                                  'skirmish'])
@pytest.mark.parametrize('name', R.REWRITES)
def test_rewrite_preserves_behaviour_on_the_test_games(game, name):
    """#386: verify had only ever run on the development games, where no
    helper shares an action's name."""
    text = _text(game)
    states, _mode = wellformed.walk(text, games=8, seed=9)
    assert R.verify(name, text, states) == []


# ---- representation rewrites (#526, finish plan step 3a) ------------------

ALL_DEV = ('tictactoe', 'nim', 'corridor', 'breakthrough5', 'othello4',
           'dropthree', 'montyhall', 'homestead')
KNOWLEDGE = ('muddychildren', 'cherylsbirthday', 'russiancards')


def test_the_six_rewrites_are_unchanged():
    """Experiment 4 and every saved run keep their meaning."""
    assert R.REWRITES == ('scramble', 'reorder', 'extract', 'inline',
                          'duplicate', 'permute')
    assert not set(R.REPRESENTATION_REWRITES) & set(R.REWRITES)
    assert set(R.REPRESENTATION_REWRITES) <= set(R.FUNCTIONS)


@pytest.mark.parametrize('game', SMALL)
@pytest.mark.parametrize('name', R.REPRESENTATION_REWRITES)
def test_representation_rewrite_exact_on_every_reachable_state(game, name):
    text = _text(game)
    states, mode = wellformed.walk(text, exhaustive=True, limit=10000)
    assert mode == 'exhaustive'
    assert R.verify(name, text, states) == []


@pytest.mark.parametrize('game', ('breakthrough5', 'othello4', 'dropthree',
                                  'montyhall', 'homestead', 'leducholdem',
                                  'kuhnpoker', 'checkers_4x4', 'skirmish')
                         + KNOWLEDGE)
@pytest.mark.parametrize('name', R.REPRESENTATION_REWRITES)
def test_representation_rewrite_exact_on_played_states(game, name):
    text = _text(game)
    states, _mode = wellformed.walk(text, games=8, seed=9)
    assert R.verify(name, text, states) == []


@pytest.mark.parametrize('game', ALL_DEV)
@pytest.mark.parametrize('name', R.REPRESENTATION_REWRITES)
def test_representation_provenance(game, name):
    """Every new statement has a provenance entry; every original is
    covered; plumbing (bridges, call stubs) has none."""
    forms = _forms(game)
    new, provenance = R.rewrite(name, forms)
    assert set(provenance) == set(range(len(new)))
    covered = set()
    for sources in provenance.values():
        assert sources <= set(range(len(forms)))
        covered |= sources
    assert covered == set(range(len(forms)))


@pytest.mark.parametrize('game', ALL_DEV)
def test_representation_rewrites_change_the_writing_or_say_why(game):
    forms = _forms(game)
    for name in R.REPRESENTATION_REWRITES:
        new, _p = R.rewrite(name, forms)
        if name == 'permute_does' and not R.does_readers(forms):
            assert new == forms            # no helper reads a move
        else:
            assert new != forms, name


def _game(*lines):
    return '\n'.join(lines) + '\n'


#: Two roles move at once; the successor depends on BOTH moves; a frame
#: axiom reads no move; a zero-arity fluent (the Leduc case); a
#: does-reading helper called plainly (threadable) and one called under
#: `not` (left as written); an existing predicate named `after`.
HAND = _game(
    'role(a)', 'role(b)',
    'init(score(0))', 'init(open)',
    'after(1,0)', 'after(2,1)',
    'legal(a,go(N)) :- true(open) & after(N,M)',
    'legal(b,go(N)) :- true(open) & after(N,M)',
    'legal(a,stop) :- true(open)',
    'legal(b,stop) :- true(open)',
    'both_go(N) :- does(a,go(N))',
    'stopping :- does(P,stop)',
    'next(score(N)) :- both_go(N) & does(b,go(N))',
    'next(score(S)) :- true(score(S)) & ~both_go(1) & ~both_go(2)',
    'next(open) :- true(open) & ~stopping',
    'terminal :- ~true(open)',
    'goal(a,100) :- true(score(2))', 'goal(a,0) :- ~true(score(2))',
    'goal(b,50)')


def test_hand_built_game_every_representation_rewrite_is_exact():
    states, mode = wellformed.walk(HAND, exhaustive=True)
    assert mode == 'exhaustive' and len(states) > 2
    for name in R.REPRESENTATION_REWRITES:
        assert R.verify(name, HAND, states) == [], name


def test_hand_built_threading_and_names():
    from ggp.infix import parse_infix
    forms = parse_infix(HAND)
    assert R.does_readers(forms) == {'both_go', 'stopping'}
    # both_go is called under `not`, stopping has zero arity: neither is
    # threaded, so both stay exactly as written.
    assert R._threadable(forms) == set()
    new, _p = R.rewrite('successor_relation', forms)
    heads = {f[1][0] for f in new if f[0] == '<='}
    assert 'after_' in heads            # `after` was taken
    assert 'after_atom' in heads        # next(open) has no arguments
    bridges = [f for f in new if f[0] == '<=' and f[1][0] == 'next']
    assert len(bridges) == 2            # one general, one for `open`


def test_threaded_helper_takes_the_move_as_arguments():
    from ggp.infix import parse_infix
    text = _game(
        'role(a)', 'init(n(0))', 'succ(0,1)', 'succ(1,2)',
        'legal(a,inc) :- true(n(X)) & succ(X,Y)', 'legal(a,stay)',
        'stepped(Y) :- does(a,inc) & true(n(X)) & succ(X,Y)',
        'next(n(Y)) :- stepped(Y)',
        'next(n(X)) :- true(n(X)) & does(a,stay)',
        'terminal :- true(n(2))', 'goal(a,100)')
    forms = parse_infix(text)
    assert R._threadable(forms) == {'stepped'}
    new, _p = R.rewrite('successor_relation', forms)
    defs = [f for f in new if f[0] == '<=' and f[1][0] == 'stepped']
    assert defs and all(len(f[1]) == 4 for f in defs)   # Y, role, move
    assert not any(g[0] == 'does' for f in defs for g in f[2:])
    states, mode = wellformed.walk(text, exhaustive=True)
    for name in R.REPRESENTATION_REWRITES:
        assert R.verify(name, text, states) == [], name


def _broken(name, forms, function):
    """A deliberately wrong version of each representation rewrite."""
    new, prov = function(forms)
    if name == 'successor_relation':      # the bridge dropped
        keep = [i for i, f in enumerate(new)
                if not (f[0] == '<=' and f[1][0] == 'next')]
    elif name == 'successor_block':       # an ORIGINAL next rule dropped
        first = next(i for i, f in enumerate(new)
                     if f[0] == '<=' and f[1][0] == 'next')
        keep = [i for i in range(len(new)) if i != first]
    elif name in ('next_helper', 'legal_helper'):   # one body dropped
        prefix = 'next_via_' if name == 'next_helper' else 'legal_via_'
        first = next(i for i, f in enumerate(new) if f[0] == '<='
                     and str(R._name(f[1])).startswith(prefix))
        keep = [i for i in range(len(new)) if i != first]
    else:                                  # definitions only, not calls
        readers = R.does_readers(forms)
        out = []
        for f in forms:
            if f[0] == '<=' and R._name(f[1]) in readers \
                    and isinstance(f[1], tuple) and len(f[1]) > 2:
                f = ('<=', (f[1][0],) + tuple(reversed(f[1][1:]))) + f[2:]
            out.append(f)
        return out, R._identity(out)
    return [new[i] for i in keep], {j: prov[i] for j, i in enumerate(keep)}


@pytest.mark.parametrize('name', R.REPRESENTATION_REWRITES)
def test_verify_catches_a_broken_representation_rewrite(name, monkeypatch):
    game = 'breakthrough5' if name == 'permute_does' else 'tictactoe'
    text = _text(game)
    states, _ = wellformed.walk(text, games=10, seed=0)
    assert R.verify(name, text, states) == []
    original = R.FUNCTIONS[name]
    monkeypatch.setitem(R.FUNCTIONS, name,
                        lambda forms, seed=0: _broken(name, forms, original))
    # a dropped definition leaves a relation undefined: refused when the rewording is made (#663) ...
    if name in ('next_helper', 'legal_helper'):
        with pytest.raises(gdl_valid.InvalidGDL):
            R.verify(name, text, states)
        monkeypatch.setattr(gdl_valid, 'require', lambda forms, what='': forms)
    # ... and the comparison of play finds it too, without that check
    assert R.verify(name, text, states), name
    monkeypatch.setitem(R.FUNCTIONS, name, original)


def test_invariance_rows_take_the_representation_rewrites():
    from lgref.bench import experiments as E
    rows = E.invariance_rows(['nim'], ['lgref_v2'], seeds=(0,),
                             rewrite_names=R.REPRESENTATION_REWRITES)
    assert [r['rewrite'] for r in rows] == list(R.REPRESENTATION_REWRITES)
    assert all(0.0 <= r['f1'] <= 1.0 for r in rows)
    default = E.invariance_rows(['nim'], ['lgref_v2'], seeds=(0,))
    assert [r['rewrite'] for r in default] == list(R.REWRITES)
