"""Frozen copies of the four development games #579 changed (2026-12-15:
the missing goal values added), for records made before it.

Like #575's stage (test_paper_a_frozen_copies.py): no recorded number
may change, so the description, sheet, variants and kinds of tic-tac-toe,
Nim, Corridor and drop-three are kept as they were before #579, under
`lgref/bench/frozen/before579/`, and the code that reproduces a record
made before it (V2.1 and V2.2 snapshots, the V2.0/V2.1 reviews, the
human-check items) reads them under `catalog.as_of(*catalog.ALL_STAGES)`.

What is pinned here:
  - every frozen file exists and is the old game: no statement #579 added;
  - each frozen description differs from the current one;
  - `as_of` takes several stages, switches and restores (also after an
    error), and a game frozen at several stages in force reads its
    EARLIEST copy;
  - under `as_of` the frozen sheets and variants still check;
  - the recorded V2.1 and V2.2 snapshots are reproduced by the frozen
    copies and NOT by the current games.
"""

import json
import os

import pytest
import yaml

import lgref  # noqa: F401  (puts src/ on the path)
from lgref.bench import annotation, catalog, probes, setup
from lgref.identify.clauses import load

STAGE = 'before579'
FROZEN = catalog.FROZEN_COPIES[STAGE]
#: A statement #579 added to each game (none is in the frozen copy).
ADDED = {'tictactoe': 'goal(oplayer,0) :- line(x)',
         'nim': 'goal(P,0) :- empty_pile & role(P) & ~true(control(P))',
         'corridor': 'goal(P,0) :- home(Q) & role(P) & distinct(P,Q)',
         'dropthree': 'goal(yellow,0) :- line(r)'}
#: Games with targeted variants before #579.
TARGETED = {'tictactoe', 'nim', 'corridor'}
#: Games with fixed-table entries before #579 (tic-tac-toe has none).
FIXED = {'nim', 'corridor', 'dropthree'}


def _read(path):
    with open(path) as handle:
        return handle.read()


def test_the_mapping_and_the_order():
    assert set(FROZEN) == set(ADDED)
    # 'before627' (#627) and 'before630' (#630) freeze no file: they
    # keep the old samplers
    assert catalog.ALL_STAGES == ('before575', 'before579', 'before627',
                                  'before630', 'before663')
    assert catalog.FROZEN_COPIES['before627'] == ()
    assert catalog.FROZEN_COPIES['before630'] == ()
    # the two stages freeze different games; #663's games are in
    # test_gdl_valid.py
    assert not set(FROZEN) & set(catalog.FROZEN_COPIES['before575'])


@pytest.mark.parametrize('game', FROZEN)
def test_every_frozen_file_exists(game):
    f = lambda *p: catalog.frozen_file(STAGE, *p)  # noqa: E731
    assert os.path.exists(f('games', game + '.gdl'))
    assert os.path.exists(f('references', game + '.csv'))
    assert os.path.exists(f('variants_full', game + '.yaml'))
    assert os.path.exists(f('variants', game + '.yaml')) == \
        (game in TARGETED)
    assert game in yaml.safe_load(_read(f('kinds.yaml')))['game_kinds']
    assert (game in yaml.safe_load(
        _read(f('fixed_tables.yaml')))['fixed_tables']) == (game in FIXED)


@pytest.mark.parametrize('game', FROZEN)
def test_frozen_copy_is_the_old_game_and_differs(game):
    current = catalog.game_path(game)
    frozen = catalog.frozen_game_path(game, STAGE)
    assert ADDED[game] not in _read(frozen)
    assert ADDED[game] in _read(current)
    with catalog.as_of(STAGE):
        assert catalog.game_path(game) == frozen
        assert ADDED[game] not in [
            r['statement'] for r in annotation.reference(game).rows]
    assert catalog.game_path(game) == current       # restored after
    assert ADDED[game] in [
        r['statement'] for r in annotation.reference(game).rows]


@pytest.mark.parametrize('game', FROZEN)
def test_frozen_sheet_and_variants_still_hold(game):
    with catalog.as_of(STAGE):
        assert annotation.check_sheet(annotation.reference(game)) == []
        assert probes.check_full_references(game) == []
        if game in TARGETED:
            assert probes.check_references(game) == []
        assert setup.reference_kinds(game, load(catalog.game_path(game)))


def test_as_of_takes_several_stages_and_restores():
    old = catalog.frozen_game_path
    with catalog.as_of('before575', STAGE):
        assert catalog.game_path('nim') == old('nim', STAGE)
        assert catalog.game_path('skirmish') == old('skirmish', 'before575')
        assert catalog.game_path('hex_3x3') == catalog.BY_NAME[
            'hex_3x3'].path
    assert catalog._AS_OF == []
    with pytest.raises(RuntimeError):
        with catalog.as_of(STAGE):
            raise RuntimeError('inside')
    assert catalog._AS_OF == []
    with catalog.as_of(STAGE):
        with catalog.as_of('before575'):
            assert catalog.frozen_stage('nim') == STAGE
        assert catalog.frozen_stage('skirmish') is None
        assert catalog.frozen_stage('nim') == STAGE
    assert catalog.frozen_stage('nim') is None
    with pytest.raises(ValueError):
        with catalog.as_of():
            pass
    with pytest.raises(KeyError):
        with catalog.as_of(STAGE, 'no-such-stage'):
            pass
    assert catalog._AS_OF == []


def test_the_earliest_copy_in_force_wins(monkeypatch):
    """A game frozen at two stages reads the older copy, whatever order
    the stages are named or nested in."""
    monkeypatch.setitem(catalog.FROZEN_COPIES, 'before575',
                        catalog.FROZEN_COPIES['before575'] + ('nim',))
    for stages in (('before575', STAGE), (STAGE, 'before575')):
        with catalog.as_of(*stages):
            assert catalog.frozen_stage('nim') == 'before575'
    with catalog.as_of(STAGE):
        assert catalog.frozen_stage('nim') == STAGE
        with catalog.as_of('before575'):
            assert catalog.frozen_stage('nim') == 'before575'
        assert catalog.frozen_stage('nim') == STAGE


def test_v21_snapshot_needs_the_frozen_copies():
    """The V2.1 development snapshot was made on the old tic-tac-toe:
    the frozen copy reproduces it, the current game does not."""
    from lgref.bench import v21_results as vr
    path = os.path.join(vr.RUNS, 'v21_rule_level_dev.json')
    if not os.path.exists(path):
        pytest.skip('no development snapshot')
    saved = json.loads(_read(path))['games']['tictactoe']
    assert vr.snapshot_game('tictactoe') == saved
    assert vr._snapshot_game('tictactoe') != saved


def test_metric11_rows_of_the_four_games_are_unchanged_by_579():
    """Why the metric-11 table keeps reading 'before575' alone: the four
    games' rows are the same on the old and the fixed descriptions."""
    games = list(FROZEN)
    with catalog.as_of(STAGE):
        old = setup.format_amended(setup.report(games))
    assert setup.format_amended(setup.report(games)) == old
