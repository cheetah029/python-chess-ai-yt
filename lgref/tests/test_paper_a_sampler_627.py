"""#627: the removal check's random games.

- Base games play to their natural end; full variants stop after
  VARIANT_STOP x L moves, L the longest base game (hand-built counter
  games whose lengths are known).
- Under catalog.as_of('before627') the old sampler (200 plies) is used,
  and the reference cache key differs.
"""

import types

import pytest

from lgref.bench import behaviour, catalog, wellformed
from lgref.bench import v22_display as vd


def counter(n, top=40, ends=True):
    """One role counts up by one each move, whatever it plays (a or b);
    the game ends at c(n), so every game is n moves long. Without the
    ending it counts on to c(top) and then has no state fact left."""
    lines = ['role(p)', 'init(c(0))']
    lines += ['succ({},{})'.format(i, i + 1) for i in range(top)]
    lines += ['legal(p,a) :- true(c(X))', 'legal(p,b) :- true(c(X))',
              'next(c(Y)) :- true(c(X)) & succ(X,Y)']
    if ends:
        lines += ['terminal :- true(c({}))'.format(n)]
    lines += ['goal(p,100) :- true(c({}))'.format(n),
              'goal(p,0) :- true(c(X)) & ~true(c({}))'.format(n)]
    return '\n'.join(lines) + '\n'


def counts(states):
    return sorted(int(f[1]) for s in states for f in s if f[0] == 'c')


# ---- wellformed.walk --------------------------------------------------------

def test_walk_without_a_limit_plays_to_the_natural_end():
    ends = []
    states, _m = wellformed.walk(counter(250, 300), games=3, seed=0,
                                 max_plies=None,
                                 on_game=lambda i, e, k: ends.append((e, k)))
    assert ends == [('terminal', 250)] * 3
    assert counts(states) == list(range(251))


def test_walk_default_still_stops_at_200():
    ends = []
    states, _m = wellformed.walk(counter(250, 300), games=2, seed=0,
                                 on_game=lambda i, e, k: ends.append(e))
    assert ends == ['max_plies'] * 2
    assert counts(states) == list(range(200))


def test_walk_callbacks_do_not_change_the_states():
    text = counter(7)
    plain, _m = wellformed.walk(text, games=5, seed=3)
    seen = []
    with_cb, _m = wellformed.walk(
        text, games=5, seed=3, on_state=lambda i, p, s: seen.append((i, p)),
        on_game=lambda *a: None)
    assert plain == with_cb
    assert seen == [(i, p) for i in range(5) for p in range(8)]


# ---- full_state_set's sampler -----------------------------------------------

@pytest.fixture
def fake_game(monkeypatch):
    """full_state_set over a counter game: base games 6 moves long, one
    full variant whose games never end."""
    change = types.SimpleNamespace(id='full_no_end', probes=[])
    monkeypatch.setattr(vd.probes, 'load_full_variants',
                        lambda game: ({}, [change]))
    monkeypatch.setattr(vd.probes, 'variant_text',
                        lambda base, ch: counter(6, 40, ends=False))
    monkeypatch.setattr(behaviour, 'EXHAUSTIVE_LIMIT', 3)
    monkeypatch.setattr(behaviour, 'BASE_GAMES', 4)
    monkeypatch.setattr(behaviour, 'VARIANT_GAMES', 2)
    return counter(6, 40)


def test_variant_games_stop_at_the_multiple_of_the_longest_base_game(
        fake_game, monkeypatch):
    for multiplier in (1, 2, 3):
        monkeypatch.setattr(vd, 'VARIANT_STOP', multiplier)
        states, how = vd.full_state_set('fake', fake_game)
        # the variant visits plies 0 to m x 6 and no further
        assert counts(states) == list(range(6 * multiplier + 1))
        assert 'longest 6 moves' in how
        assert '{} x 6 = {} moves (0 of 2 ended)'.format(
            multiplier, 6 * multiplier) in how


def test_a_variant_game_ending_at_the_stop_ends_naturally(fake_game,
                                                          monkeypatch):
    monkeypatch.setattr(vd.probes, 'variant_text',
                        lambda base, ch: counter(12, 40))
    monkeypatch.setattr(vd, 'VARIANT_STOP', 2)
    states, how = vd.full_state_set('fake', fake_game)
    assert counts(states) == list(range(13))
    assert '(2 of 2 ended)' in how


def test_base_games_longer_than_200_moves_are_played_out(
        fake_game, monkeypatch):
    """The base games are never cut: a 250-move base game is visited to
    its terminal state, and L = 250 sets the variant stop."""
    monkeypatch.setattr(vd.probes, 'variant_text',
                        lambda base, ch: counter(250, 300))
    monkeypatch.setattr(vd, 'VARIANT_STOP', 1)
    states, how = vd.full_state_set('fake', counter(250, 300))
    assert counts(states) == list(range(251))
    assert 'longest 250 moves' in how and '(2 of 2 ended)' in how


def test_the_old_sampler_is_kept_under_before627(fake_game, monkeypatch):
    monkeypatch.setattr(vd.probes, 'variant_text',
                        lambda base, ch: counter(6, 400, ends=False))
    with catalog.as_of('before627'):
        states, how = vd.full_state_set('fake', fake_game)
    assert counts(states) == list(range(200))
    assert how == 'full probes + 4 base games + 2 per full variant'
    with catalog.as_of(*catalog.ALL_STAGES):
        again, _how = vd.full_state_set('fake', fake_game)
    assert again == states
    new, _how = vd.full_state_set('fake', fake_game)
    assert counts(new) == list(range(6 * vd.VARIANT_STOP + 1))


def test_cache_key_names_the_sampler():
    text = open(catalog.game_path('nim')).read()
    now = vd.cache_key('nim', text)
    with catalog.as_of('before627'):
        old = vd.cache_key('nim', text)
    assert now != old
    assert catalog.stage_in_force('before627') is False
    with pytest.raises(KeyError):
        catalog.stage_in_force('before999')


def test_race_dice_base_games_all_end_naturally():
    """race_dice is the one development game the 200-ply stop cut (16 of
    its 200 base games). Played out, every game ends; the longest is
    324 moves, the median 104 (measured 2026-12-20)."""
    text = open(catalog.game_path('race_dice')).read()
    ends = []
    wellformed.walk(text, games=behaviour.BASE_GAMES, seed=0,
                    max_plies=None,
                    on_game=lambda i, e, k: ends.append((e, k)))
    assert {e for e, _k in ends} == {'terminal'}
    lengths = sorted(k for _e, k in ends)
    assert lengths[-1] == 324 and lengths[len(lengths) // 2] == 104
    assert sum(1 for k in lengths if k >= 200) == 16
