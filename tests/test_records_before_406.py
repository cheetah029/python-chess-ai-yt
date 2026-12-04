"""Marking game records saved before the #406 fix, and the engine stamp
that dates every record made from now on.

05b9347 (PR #407) made a king capturing the boulder RESET the Tiny
Endgame distance counts; before it `GameEngine` incremented them. See
tools/records_before_406.py and docs/game-records.md.
"""

import gzip
import hashlib
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'src'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')

import pygame  # noqa: E402
pygame.init()

import pytest  # noqa: E402

import records_before_406 as rb  # noqa: E402
from engine import ENGINE_FIXES, GameEngine, engine_stamp  # noqa: E402
from piece import Boulder, King  # noqa: E402
from square import Square  # noqa: E402


def _sq(name):
    return 8 - int(name[1]), ord(name[0]) - ord('a')


def _turn(kind, piece, frm, to, active=True, counts=None, distance=4):
    return {'turn_type': kind, 'piece_type': piece,
            'from_sq': list(frm) if frm else None,
            'to_sq': list(to) if to else None,
            'tiny_endgame_active': active, 'royal_distance': distance,
            'distance_counts': counts or [0] * 15}


def _counts(**at):
    out = [0] * 15
    for key, value in at.items():
        out[int(key[1:])] = value
    return out


# ---------------------------------------------------------------------------
# The stamp
# ---------------------------------------------------------------------------

def test_every_engine_record_carries_the_stamp():
    record = GameEngine().get_game_record().to_dict()
    stamp = record['engine']
    assert rb.FIX_ID in stamp['fixes']
    assert list(ENGINE_FIXES) == stamp['fixes']
    # The engine is loaded from a git tree here: a full 40-hex commit.
    assert stamp['commit'] is None or (
        len(stamp['commit']) == 40
        and all(c in '0123456789abcdef' for c in stamp['commit']))
    assert stamp['dirty'] in (True, False, None)
    assert engine_stamp() == stamp          # cached, same every time
    json.dumps(record)                      # still plain JSON


def test_the_tool_and_the_engine_name_the_same_fix():
    assert rb.FIX_ID == '406-king-boulder-resets-counts'
    assert rb.FIX_ID in ENGINE_FIXES


def test_the_fix_time_is_the_fix_commits_time():
    import subprocess
    out = subprocess.run(['git', '-C', ROOT, 'show', '-s', '--format=%ct',
                          rb.FIX_COMMIT], capture_output=True, text=True)
    if out.returncode != 0:
        pytest.skip('no git history here')
    assert int(out.stdout.strip()) == rb.FIX_EPOCH


# ---------------------------------------------------------------------------
# Following the boulder without a replay
# ---------------------------------------------------------------------------

def test_the_boulder_is_followed_through_its_moves():
    turns = [
        _turn('boulder', 'boulder', None, (4, 3)),          # first move d4
        _turn('move', 'king', (5, 3), (4, 3)),              # Kd3 -> d4: takes
    ]
    assert rb.boulder_captures(turns) == [(1, True)]


def test_a_king_on_the_starting_squares_does_not_take_the_intersection():
    """The intersection boulder is on no square (#464): a king stepping
    onto d4 before the boulder moved takes nothing."""
    turns = [_turn('move', 'king', (5, 3), (4, 3))]
    assert rb.boulder_captures(turns) == []


def test_only_a_king_takes_it_and_only_once():
    turns = [
        _turn('boulder', 'boulder', None, (3, 4)),
        _turn('move', 'queen', (4, 4), (3, 4)),             # impossible, ignored
        _turn('boulder', 'boulder', (3, 4), (2, 4)),
        _turn('move', 'king', (2, 3), (2, 4), active=False),
        _turn('move', 'king', (2, 4), (2, 5)),
        _turn('move', 'king', (2, 5), (2, 4)),              # boulder gone
    ]
    # Turn 3: the turn before (2) was active, so it is inside the endgame.
    assert rb.boulder_captures(turns) == [(3, True)]


def test_active_before_reads_the_previous_turns_state():
    turns = [
        _turn('boulder', 'boulder', None, (4, 3), active=False),
        _turn('move', 'king', (5, 3), (4, 3), active=True),
    ]
    # Activated BY the capture turn: the count update did not run.
    assert rb.boulder_captures(turns) == [(1, False)]


# ---------------------------------------------------------------------------
# What the counts show
# ---------------------------------------------------------------------------

def _capture_after(before, after, distance=3):
    return [_turn('boulder', 'boulder', None, (4, 3), counts=before),
            _turn('move', 'king', (5, 3), (4, 3), counts=after,
                  distance=distance)]


def test_reset_counts_mean_the_fixed_engine():
    turns = _capture_after(_counts(d3=3, d4=2), _counts(d3=1))
    assert rb.counts_after_capture(turns, 1) == 'reset'


def test_incremented_counts_mean_the_old_engine():
    turns = _capture_after(_counts(d3=2, d4=2), _counts(d3=3, d4=2))
    assert rb.counts_after_capture(turns, 1) == 'incremented'


def test_anything_else_is_unclear():
    turns = _capture_after(_counts(d4=2), _counts(d5=7))
    assert rb.counts_after_capture(turns, 1) == 'unclear'


# ---------------------------------------------------------------------------
# Dating a record, best evidence first
# ---------------------------------------------------------------------------

def _record(turns, **extra):
    record = {'turns': turns}
    record.update(extra)
    return record


def test_the_stamp_wins():
    old = _capture_after(_counts(d3=2), _counts(d3=3))      # incremented
    stamped = _record(old, engine={'fixes': [rb.FIX_ID]})
    assert rb.classify(stamped, 0)['pre_fix'] is False
    unstamped = _record(old, engine={'fixes': []})
    assert rb.classify(unstamped, 2e9)['pre_fix'] is True


def test_the_counts_win_over_the_time():
    old = _record(_capture_after(_counts(d3=2), _counts(d3=3)))
    got = rb.classify(old, 2e9)
    assert got['pre_fix'] is True and got['affected'] == 1
    new = _record(_capture_after(_counts(d3=2), _counts(d3=1)))
    got = rb.classify(new, 0)
    assert got['pre_fix'] is False and got['affected'] == 0


def test_a_version_table_game_is_dated_by_its_referee():
    plain = _record([_turn('move', 'pawn', (6, 0), (5, 0), active=False)])
    holder = {'engine_record': plain, 'root_a': 'x', 'root_b': 'y'}
    got = rb.classify(plain, 2e9, holder)
    assert got['pre_fix'] is True and 'referee' in got['basis']


def test_otherwise_the_saved_time_decides():
    plain = _record([_turn('move', 'pawn', (6, 0), (5, 0), active=False)])
    assert rb.classify(plain, rb.FIX_EPOCH - 1)['pre_fix'] is True
    assert rb.classify(plain, rb.FIX_EPOCH + 1)['pre_fix'] is False


def test_engine_records_are_found_wherever_they_sit():
    rec = _record([_turn('move', 'pawn', (6, 0), (5, 0))])
    document = {'a': 'v7', 'engine_record': rec,
                'other': [{'game_record': rec}]}
    found = list(rb.engine_records(document))
    assert len(found) == 2
    assert {id(holder) for _r, holder in found} == {
        id(document), id(document['other'][0])}
    assert list(rb.engine_records({'turns': [{'cell': 3}]})) == []


# ---------------------------------------------------------------------------
# A real engine game, end to end
# ---------------------------------------------------------------------------

def _boulder_endgame():
    """Kings only (balanced, pawnless: the Tiny Endgame is on), the
    boulder still on the intersection. Black moves it to d5; White's
    king on d4 takes it."""
    engine = GameEngine()
    board = engine.board
    for r in range(8):
        for c in range(8):
            board.squares[r][c] = Square(r, c)
    boulder = Boulder()
    boulder.on_intersection = True
    board.boulder = boulder
    board.turn_number = engine.turn_number = 20
    board.captured_pieces = {'white': [], 'black': []}
    for name, piece in (('d4', King('white')), ('d8', King('black'))):
        r, c = _sq(name)
        board.squares[r][c] = Square(r, c, piece)
    board.tiny_endgame_active = True
    board.distance_counts = [0] * 15
    board.distance_counts[4] = 2
    engine.current_player = 'black'
    for want, origin in ((_sq('d5'), None), (_sq('d5'), _sq('d4'))):
        turn = next(t for t in engine.get_all_legal_turns()
                    if t.to_sq == want and (origin is None
                                            or t.from_sq == origin))
        engine.execute_turn(turn)
    return engine.get_game_record().to_dict()


def test_a_real_boulder_capture_is_found_and_dated_post_fix():
    record = _boulder_endgame()
    assert rb.boulder_captures(record['turns']) == [(1, True)]
    assert rb.counts_after_capture(record['turns'], 1) == 'reset'
    got = rb.classify(record, 0)
    assert got == {'pre_fix': False, 'basis': 'engine stamp',
                   'affected': 0, 'boulder_captures_in_tiny_endgame': 1}
    # Without the stamp the counts alone still say post-fix.
    del record['engine']
    assert rb.classify(record, 0)['basis'].startswith('counts (reset')


def test_the_same_game_with_the_old_counts_is_dated_pre_fix():
    record = _boulder_endgame()
    del record['engine']
    before = record['turns'][0]['distance_counts']
    old = list(before)
    old[record['turns'][1]['royal_distance']] += 1
    record['turns'][1]['distance_counts'] = old
    got = rb.classify(record, 2e9)
    assert got['pre_fix'] is True and got['affected'] == 1


# ---------------------------------------------------------------------------
# Marking never touches a record
# ---------------------------------------------------------------------------

def _digest(path):
    with open(path, 'rb') as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def test_marking_writes_only_the_sidecar(tmp_path):
    folder = tmp_path / 'royal' / 'v7_vs_v1'
    folder.mkdir(parents=True)
    old = folder / 'game1.json.gz'
    with gzip.open(str(old), 'wt') as handle:
        json.dump({'engine_record': _record(
            _capture_after(_counts(d3=2), _counts(d3=3))),
            'root_a': 'a', 'root_b': 'b'}, handle)
    new = tmp_path / 'new.json'
    new.write_text(json.dumps(_record(
        [_turn('move', 'pawn', (6, 0), (5, 0))],
        engine={'fixes': [rb.FIX_ID]})))
    before = {p: _digest(str(p)) for p in (old, new)}
    mtimes = {p: os.path.getmtime(str(p)) for p in (old, new)}

    files = rb.scan([str(tmp_path)])
    written = rb.mark(files)

    assert written == [str(folder / rb.SIDECAR)]
    assert {p: _digest(str(p)) for p in (old, new)} == before
    assert {p: os.path.getmtime(str(p)) for p in (old, new)} == mtimes
    note = (folder / rb.SIDECAR).read_text()
    assert 'game1.json.gz' in note and '| 1 | 1 |' in note
    totals = rb.summary(files)
    assert totals['records'] == 2 and totals['pre_fix_records'] == 1
    assert totals['pre_fix_records_with_differing_counts'] == 1
    # Marking twice gives the same note (the tool owns only that file).
    rb.mark(rb.scan([str(tmp_path)]))
    assert (folder / rb.SIDECAR).read_text() == note


def test_a_copy_of_a_tracked_record_keeps_its_commit_date(tmp_path):
    source = os.path.join(ROOT, 'data', 'variant_freeze_50_games.json')
    if not os.path.exists(source):
        pytest.skip('tracked record not present')
    copy = tmp_path / 'variant_freeze_50_games.json'
    shutil.copy(source, str(copy))                # a fresh file time
    when, basis = rb.saved_time(str(copy))
    if basis == 'file time':
        pytest.skip('not inside a git tree')
    assert basis == 'commit time of data/variant_freeze_50_games.json'
    assert when < rb.FIX_EPOCH
