"""#631: a game listed in v22_display.FEWER_GAMES builds its removal-check
state set from the first FEWER_COUNTS games of the same seeded games."""

import types

import pytest

from lgref.bench import behaviour
from lgref.bench import v22_display as vd
from lgref.tests.test_paper_a_sampler_627 import counter


@pytest.fixture
def fake(monkeypatch):
    change = types.SimpleNamespace(id='full_no_end', probes=[])
    monkeypatch.setattr(vd.probes, 'load_full_variants',
                        lambda game: ({}, [change]))
    monkeypatch.setattr(vd.probes, 'variant_text',
                        lambda base, ch: counter(6, 40, ends=False))
    monkeypatch.setattr(behaviour, 'EXHAUSTIVE_LIMIT', 3)
    return counter(6, 40)


def test_counts_are_the_full_ones_unless_listed(monkeypatch):
    # the 24-hour bound (2026-12-21); Monopoly has no removal check (#644)
    assert vd.FEWER_GAMES == ('property_mini', 'gardner_minichess',
                              'yahtzee')
    assert vd.FEWER_COUNTS == (25, 1)          # user decision 2026-12-22 (was 25/6)
    assert vd.game_counts('yahtzee') == (25, 1)
    assert vd.game_counts('property_mini') == vd.game_counts('gardner_minichess') == (25, 1)
    assert vd.game_counts('monopoly') == (behaviour.BASE_GAMES,
                                          behaviour.VARIANT_GAMES)
    monkeypatch.setattr(vd, 'FEWER_GAMES', ('monopoly',))
    assert vd.game_counts('monopoly') == (25, 1)
    assert vd.game_counts('race_dice') == (200, 50)


def test_a_listed_game_plays_fewer_games(fake, monkeypatch):
    full, how_full = vd.full_state_set('fake', fake)
    monkeypatch.setattr(vd, 'FEWER_GAMES', ('fake',))
    fewer, how = vd.full_state_set('fake', fake)
    assert how.startswith('full probes + 25 base games')
    assert '+ 1 per full variant' in how and '(0 of 1 ended)' in how
    assert how.endswith('; fewer games (#631)')
    assert '200 base games' in how_full and 'fewer' not in how_full
    assert set(fewer) <= set(full)      # a prefix of the same games
