"""Frozen copies of games changed after records were made on them
(#575, 2026-12-14: limits added only to force an end were removed from
five games).

No recorded number may change, and every recorded number must stay
reproducible. So the description, sheet, variants and kinds of each
changed game are kept as they were, under `lgref/bench/frozen/<stage>/`,
and code that reproduces a record made before the change reads them
under `catalog.as_of(stage)` (one mapping, `catalog.FROZEN_COPIES`).
The current files stay the games' official descriptions for everything
new; post-freeze reruns on the changed games are separate and labelled.

What is pinned here:
  - every frozen game has its frozen description, sheet, full-coverage
    variants, kinds and fixed-table entries (and targeted variants where
    it had them), and they are what the files were before #575 (each
    still carries its removed limit);
  - each frozen description differs from the current one, so the
    mapping is in use; outside `as_of` the current files are read;
  - under `as_of` the frozen sheets list exactly the frozen statements,
    and the frozen variants still apply and discriminate;
  - the V2.1 test-set snapshot is reproduced by the frozen copies and
    NOT by the current skirmish (whose groups differ);
  - the held-out guard refuses grouping methods on both the current and
    the frozen copies of the held-out games.
"""

import json
import os

import pytest
import yaml

import lgref  # noqa: F401  (puts src/ on the path)
from lgref.bench import annotation, catalog, probes, setup
from lgref.identify import heldout_guard as guard
from lgref.identify.clauses import load

STAGE = 'before575'
FROZEN = catalog.FROZEN_COPIES[STAGE]
#: The limit each game had before #575, as written in its description.
LIMIT = {'checkers_4x4': 'tick(16)', 'foxgeese_mini': 'tick(20)',
         'skirmish': 'tick(8)', 'lightsout_3x3': 'step(6)',
         'snakesladders_mini': 'turn(20)'}
#: Games with targeted variants before #575.
TARGETED = {'checkers_4x4', 'foxgeese_mini', 'skirmish'}


def _read(path):
    with open(path) as handle:
        return handle.read()


def test_the_mapping():
    assert set(FROZEN) == set(LIMIT)
    with pytest.raises(KeyError):
        with catalog.as_of('no-such-stage'):
            pass


@pytest.mark.parametrize('game', FROZEN)
def test_every_frozen_file_exists(game):
    f = lambda *p: catalog.frozen_file(STAGE, *p)  # noqa: E731
    assert os.path.exists(f('games', game + '.gdl'))
    assert os.path.exists(f('references', game + '.csv'))
    assert os.path.exists(f('variants_full', game + '.yaml'))
    assert os.path.exists(f('variants', game + '.yaml')) == \
        (game in TARGETED)
    for name, key in (('kinds.yaml', 'game_kinds'),
                      ('fixed_tables.yaml', 'fixed_tables')):
        assert game in yaml.safe_load(_read(f(name)))[key]


@pytest.mark.parametrize('game', FROZEN)
def test_frozen_copy_is_the_old_game_and_differs(game):
    current = catalog.game_path(game)
    frozen = catalog.frozen_game_path(game, STAGE)
    assert LIMIT[game] in _read(frozen)
    assert LIMIT[game] not in _read(current)
    with catalog.as_of(STAGE):
        assert catalog.game_path(game) == frozen
        assert annotation.reference(game).rows != []
    assert catalog.game_path(game) == current       # restored after


@pytest.mark.parametrize('game', FROZEN)
def test_frozen_sheet_and_variants_still_hold(game):
    with catalog.as_of(STAGE):
        sheet = annotation.reference(game)
        assert annotation.check_sheet(sheet) == []
        assert probes.check_full_references(game) == []
        if game in TARGETED:
            assert probes.check_references(game) == []
        kinds = setup.reference_kinds(game, load(catalog.game_path(game)))
        assert kinds
    # and the current files are a different description
    assert [r['statement'] for r in sheet.rows] != [
        r['statement'] for r in annotation.reference(game).rows]


def test_other_games_are_read_as_they_are():
    with catalog.as_of(STAGE):
        assert catalog.game_path('nim') == catalog.BY_NAME['nim'].path


def test_v21_snapshot_needs_the_frozen_copies():
    """The frozen V2.1 test-set snapshot was made on the old skirmish:
    the frozen copy reproduces it, the current skirmish does not."""
    from lgref.bench import v21_results as vr
    path = os.path.join(vr.RUNS, 'v21_rule_level_test.json')
    if not os.path.exists(path):
        pytest.skip('no test snapshot')
    saved = json.loads(_read(path))['games']['skirmish']
    assert vr.snapshot_game('skirmish') == saved
    assert vr._snapshot_game('skirmish') != saved


@pytest.mark.parametrize('game', [g for g in FROZEN
                                  if catalog.game(g).split == 'heldout'])
def test_guard_refuses_current_and_frozen_heldout_copies(game,
                                                         monkeypatch):
    from lgref.identify.graph import ClauseGraph
    monkeypatch.delenv(guard.ENV, raising=False)
    for path in (catalog.game_path(game),
                 catalog.frozen_game_path(game, STAGE)):
        with pytest.raises(guard.HeldOutGame):
            ClauseGraph(load(path))
