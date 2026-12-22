"""#630: no 200-ply limit in the targeted experiments' state set and in
`behaviour.validity`'s own-play games.

- `behaviour.state_set`: base games to their natural end, variant games
  stop after VARIANT_STOP x L (hand-built counter games).
- `validity`'s own-play games of a candidate stop after VARIANT_STOP x L
  of the BASE description (`own_play_stop`), a variant stop, not a cap.
- Under catalog.as_of('before630') (and 'before627', which implies it),
  both keep the old 200 plies, so old records reproduce.
- A caller that forgets the stop fails loudly.
"""

import types

import pytest

from lgref.bench import behaviour, catalog
from lgref.bench import v22_display as vd


def counter(n, top=40, ends=True, stuck_at=None):
    """One role counts up by one each move (a or b); the game ends at
    c(n). Without the ending it counts on; with `stuck_at` the role has
    no legal move at c(stuck_at), a defect a long enough game meets."""
    guard = ' & ~true(c({}))'.format(stuck_at) if stuck_at else ''
    lines = ['role(p)', 'init(c(0))']
    lines += ['succ({},{})'.format(i, i + 1) for i in range(top)]
    lines += ['legal(p,a) :- true(c(X))' + guard,
              'legal(p,b) :- true(c(X))' + guard,
              'next(c(Y)) :- true(c(X)) & succ(X,Y)']
    if ends:
        lines += ['terminal :- true(c({}))'.format(n)]
    lines += ['goal(p,100) :- true(c({}))'.format(n),
              'goal(p,0) :- true(c(X)) & ~true(c({}))'.format(n)]
    return '\n'.join(lines) + '\n'


def counts(states):
    return sorted(int(f[1]) for s in states for f in s if f[0] == 'c')


@pytest.fixture
def small(monkeypatch):
    monkeypatch.setattr(behaviour, 'BASE_GAMES', 3)
    monkeypatch.setattr(behaviour, 'VARIANT_GAMES', 2)
    monkeypatch.setattr(behaviour, 'VALIDITY_GAMES', 2)
    monkeypatch.setattr(behaviour, 'EXHAUSTIVE_LIMIT', 3)
    behaviour._LONGEST.clear()
    yield
    behaviour._LONGEST.clear()


# ---- own_play_stop and validity --------------------------------------------

def test_own_play_stop_is_four_times_the_longest_base_game(small):
    assert behaviour.longest_base_game(counter(6)) == 6
    assert behaviour.own_play_stop(counter(6)) == 24
    assert behaviour.own_play_stop(counter(250, 300)) == 1000
    for stage in ('before630', 'before627'):
        with catalog.as_of(stage):
            assert behaviour.own_play_stop(counter(6)) is None
    assert behaviour.VARIANT_STOP == vd.VARIANT_STOP == 2
    assert behaviour.OWN_PLAY_STOP == 4


def _validity(text, own_stop):
    game, cand = behaviour.open_for_behaviour(text)
    behaviour.behaviour_at(game, text, [], cand)
    return behaviour.validity_from(text, cand.loads, cand.error, None,
                                   ('p',), own_stop=own_stop)


def test_own_play_games_stop_at_the_given_stop(small):
    """A candidate that never ends and gets stuck at c(15): its own-play
    games meet the defect only if they run past 15 moves."""
    cand = counter(6, 40, ends=False, stuck_at=15)
    assert _validity(cand, 12) == (True, 'ok')
    assert _validity(cand, 14) == (True, 'ok')
    valid, reason = _validity(cand, 15)
    assert not valid and 'no legal move' in reason
    with catalog.as_of('before630'):
        valid, reason = _validity(cand, None)     # the old 200 plies
    assert not valid and 'no legal move' in reason


def test_a_missing_stop_fails_loudly(small):
    with pytest.raises(ValueError):
        _validity(counter(6), None)


def test_validity_reads_the_stop_from_the_base_behaviour(small):
    cand = counter(6, 40, ends=False, stuck_at=27)
    base = behaviour.behaviour(counter(6), [])
    base.own_stop = behaviour.own_play_stop(counter(6))
    assert behaviour.validity(cand, [], base=base) == (True, 'ok')
    base.own_stop = 30
    assert not behaviour.validity(cand, [], base=base)[0]
    # an explicit stop wins over the base's
    assert behaviour.validity(cand, [], base=base, own_stop=12)[0]


def test_removal_check_refs_carry_the_stop(small, tmp_path, monkeypatch):
    change = types.SimpleNamespace(id='full_x', probes=[], kind='x',
                                   rule='r')
    monkeypatch.setattr(vd.probes, 'load_full_variants',
                        lambda game: ({}, [change]))
    monkeypatch.setattr(vd.probes, 'variant_text',
                        lambda base, ch: counter(6, 40, ends=False))
    monkeypatch.setattr(vd.ex, 'edited_statements', lambda a, b: set())
    base = counter(6)
    states, _how = vd.full_state_set('fake', base)
    assert vd._Refs('fake', base, states).base.own_stop == 24
    stream = vd._StreamRefs('fake', base, states, str(tmp_path / 's'))
    assert stream.own_stop == 24 and 'own_stop' in stream.fields()
    with catalog.as_of('before630'):
        assert vd._Refs('fake', base, states).base.own_stop is None


def test_cache_key_names_the_validity_stage():
    text = open(catalog.game_path('nim')).read()
    now = vd.cache_key('nim', text)
    with catalog.as_of('before630'):
        assert vd.cache_key('nim', text) != now


# ---- behaviour.state_set ----------------------------------------------------

@pytest.fixture
def targeted(small, monkeypatch):
    change = types.SimpleNamespace(id='no_end', probes=[])
    monkeypatch.setattr(behaviour._probes, 'load_variants',
                        lambda game: ({}, [change]))
    monkeypatch.setattr(behaviour._probes, 'variant_text',
                        lambda base, ch: counter(6, 400, ends=False))


def test_state_set_base_games_play_to_their_end(targeted):
    states, how = behaviour.state_set('fake', counter(250, 400))
    # base 0..250; the variant counts on to 2 x 250 = 500 > 400 (stuck)
    assert counts(states) == list(range(401))
    assert 'natural end' in how and 'longest 250 moves' in how


def test_state_set_variant_games_stop_at_twice_the_longest(targeted):
    states, how = behaviour.state_set('fake', counter(6, 40))
    assert counts(states) == list(range(13))
    assert '2 x 6 = 12 moves' in how and '(13 states; 0 of 2 ended)' in how


def test_state_set_keeps_the_old_sampler_under_old_stages(targeted):
    for stage in ('before630', 'before627'):
        with catalog.as_of(stage):
            states, how = behaviour.state_set('fake', counter(6, 400))
        assert counts(states) == list(range(200))
        assert how == ('probes + 3 base random games (7 states) + 2 per '
                       'variant (200 states)')
