"""#627: the streamed reference side of the removal check.

The streamed reference side and evaluation (`v22_display._StreamRefs`,
`evaluate_stream`) give the same rows as the in-memory ones, on
hand-built candidates and real removals, for several chunk sizes.
"""

import json
import os
import random

import pytest

from lgref.bench import ablation_metrics as am
from lgref.bench import catalog, probes
from lgref.bench import v22_display as vd


# ---- scatter in parts -------------------------------------------------------

def test_scatter_from_parts_equals_scatter():
    rng = random.Random(3)
    universe = ([('legal', i, 'r', ('m', str(i % 3))) for i in range(30)]
                + [('next', i, (('r', ('m', str(i % 4))),), b'x')
                   for i in range(30)] + [('terminal', i) for i in range(9)])
    for _ in range(40):
        change = {x for x in universe if rng.random() < 0.4}
        owners = {'o{}'.format(k): {x for x in universe
                                    if rng.random() < 0.2}
                  for k in range(3)}
        parts = [{x for x in change if x[1] % 3 == j} for j in range(3)]
        by_type, rules = {}, set()
        for part in parts:
            t, r = am.scatter_parts(part, owners)
            for key, n in t.items():
                by_type[key] = by_type.get(key, 0) + n
            rules |= r
        assert am.scatter_from(by_type, rules) == am.scatter(change, owners)
    assert am.scatter(set()) == am.scatter_from({}, set())


# ---- streaming against the in-memory removal check --------------------------

def _rows_equal(refs, stream, jobs):
    for job in jobs:
        a = json.dumps(vd.evaluate(refs, job), sort_keys=True, default=list)
        b = json.dumps(vd.evaluate(stream, job), sort_keys=True,
                       default=list)
        assert a == b, job[:4]


@pytest.fixture(scope='module')
def tictactoe():
    """tictactoe's state set and in-memory reference side, built once."""
    game = 'tictactoe'
    base = open(catalog.game_path(game)).read()
    states, _how = vd.full_state_set(game, base)
    return game, base, states, vd._Refs(game, base, states)


def _job(game, text, k, empty=False):
    return (game, 'hand', 'ownership', k, text, {1, 2}, empty, 0, 0, None)


@pytest.mark.parametrize('chunk', [1, 7, 1000000])
def test_streamed_rows_equal_in_memory_rows_on_hand_built_removals(
        tmp_path, chunk, tictactoe):
    """tictactoe (5,478 states, exhaustive), with removals whose answers
    are known: one that does not load, the base itself (changes
    nothing), a reference variant itself (exact against it), an empty
    one, and one with no legal move for a role (a caused defect)."""
    game, base, states, refs = tictactoe
    stream = vd._StreamRefs(game, base, states, str(tmp_path / 's'), chunk)
    change = probes.load_full_variants(game)[1][0]
    variant = probes.variant_text(base, change)
    # no mark is legal once x holds the centre: a role then has no
    # legal move in many states, though not at the start
    mark = 'legal(P,mark(M,N)) :- true(control(P)) & true(cell(M,N,b))'
    assert mark in base
    no_legal = base.replace(mark, mark + ' & ~true(cell(2,2,x))')
    jobs = [_job(game, 'role(', 0), _job(game, base, 1),
            _job(game, variant, 2), _job(game, base, 3, empty=True),
            _job(game, no_legal, 4)]
    _rows_equal(refs, stream, jobs)
    rows = [vd.evaluate(stream, job) for job in jobs]
    assert rows[0]['invalid_reason'].startswith('does not load')
    assert rows[0]['scatter'] is None and rows[0]['changes']
    assert rows[1]['changes'] is False and rows[1]['n_changed_atoms'] == 0
    assert rows[2]['changes_by_ref'][change.id]['ablation'][
        'exactness'] == 0
    assert rows[3]['invalid_reason'] == 'empty'
    assert rows[4]['valid'] is False
    assert rows[4]['invalid_reason'].startswith('state ')
    assert rows[4]['invalid_reason'].endswith('has no legal move')


def test_streamed_rows_equal_in_memory_rows_on_real_removals(tmp_path):
    """race_dice (random games, the game #627 changes), the displayed
    removals of V2.2, chunk 997, over every 8th state of its state set
    (the equality does not need all 34,599; the whole set is checked by
    tools/codecheck/stream_equality.py, docs/paper-a/
    issue-627-sampler-streaming.md)."""
    from lgref.bench import experiments as ex
    from lgref.bench import methods
    game = 'race_dice'
    base = open(catalog.game_path(game)).read()
    states, how = vd.full_state_set(game, base)
    assert 'natural end' in how
    states = states[::8]
    refs = vd._Refs(game, base, states)
    stream = vd._StreamRefs(game, base, states, str(tmp_path / 's'), 997)
    nodes = ex._nodes(game)
    grouping = methods.lgref_v22(nodes, seed=0)
    jobs = []
    for procedure in vd.PROCEDURES:
        for k, item, _e in vd.display_interventions(nodes, grouping,
                                                    procedure)[:2]:
            touched = {int(n.split('#')[1]) for n in item.removed}
            jobs.append((game, 'lgref_v22', procedure, k, item.text,
                         touched, item.empty, 0, 0, None))
    _rows_equal(refs, stream, jobs)


def test_stream_refs_hold_the_same_changed_atoms(tmp_path, tictactoe):
    game, base, states, refs = tictactoe
    stream = vd._StreamRefs(game, base, states, str(tmp_path / 's'), 500)
    merged = {cid: set() for cid in stream.cids}
    seen = []
    for start, part, base_c, crs in stream.parts():
        seen.extend(part)
        assert set(base_c.terminal) == set(range(start, start + len(part)))
        for cid, cr in crs.items():
            merged[cid] |= cr
    assert seen == states
    assert merged == {cid: set(c) for cid, c in refs.owners.items()}
    reopened = vd._StreamRefs.opened(stream.directory, stream.fields())
    assert [p[0] for p in reopened.parts()] == stream.starts


# ---- S built on disk --------------------------------------------------------

@pytest.mark.parametrize('game,run,chunk', [('nim', 3, 4),
                                            ('breakthrough5', 500, 333)])
def test_state_chunks_equal_the_state_set_in_order(tmp_path, game, run,
                                                   chunk):
    """full_state_chunks writes exactly full_state_set's states, in its
    order, in chunks of `chunk`, through sorted runs of `run` states
    (nim: enumerated; breakthrough5: random games, 14 runs)."""
    base = open(catalog.game_path(game)).read()
    states, how = vd.full_state_set(game, base)
    path = str(tmp_path / 'states.pkl')
    n, how2 = vd.full_state_chunks(game, base, path, chunk=chunk, run=run)
    parts = list(vd._read_stream(path))
    assert how2 == how and n == len(states)
    assert [s for part in parts for s in part] == states
    assert all(len(p) == chunk for p in parts[:-1])
    assert os.listdir(str(tmp_path)) == ['states.pkl']   # runs removed
    refs = vd._StreamRefs(game, base, None, str(tmp_path), chunk)
    assert refs.n_states == len(states)
    assert refs.starts == list(range(0, len(states), chunk))


def test_stream_and_in_memory_reference_sizes_agree(tmp_path, tictactoe):
    # #638: each reference change's size (removing nothing scores it) is the same streamed or in memory.
    game, base, states, refs = tictactoe
    stream = vd._StreamRefs(game, base, states, str(tmp_path / 's'), 333)
    sizes = vd.reference_sizes(refs)
    assert sizes == vd.reference_sizes(stream)
    assert sizes == {cid: (None if c is None else len(c)) for cid, c in refs.changed.items()}
    assert any(n for n in sizes.values())
