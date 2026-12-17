"""Item 8, displayed-group removals of V1, V2.0 and V2.1 (post-freeze
analysis): the document is the generator's output, every game has every
method exactly once, and V2.1 reproduces V2.2's own run of it."""

import os

from lgref.bench import catalog
from lgref.bench import displayed_removals as dr
from lgref.bench import v22_display as vd

DOC = os.path.join(os.path.dirname(__file__), '..', '..', 'docs',
                   'paper-a', 'results-displayed-removals.md')


def test_the_doc_is_what_the_generator_writes():
    with open(DOC) as handle:
        assert handle.read() == dr.build(), (
            'regenerate: python -m lgref.bench.displayed_removals > '
            'docs/paper-a/results-displayed-removals.md')


def test_every_game_has_every_method_once():
    """Every game of each set, as the set was when the record was made:
    the development record predates the three relatives of dev games,
    which joined development on 2026-12-14 (#559), so it is pinned to
    `catalog.DEV_BEFORE_559`."""
    for split in dr.SPLITS:
        record, present = dr.load(split)
        assert present == [m for m, _l in dr.METHODS]
        games = (catalog.DEV_BEFORE_559 if split == 'dev'
                 else catalog.TEST_BEFORE_588 if split == 'test'
                 else catalog.in_split(split))
        assert set(record['games']) == set(games) - set(dr.HELD)
        seen = {}
        for row in record['rows']:
            seen.setdefault((row['game'], row['method']), set()).add(
                (row['procedure'], row['group']))
        for game in record['games']:
            for method in present:
                assert seen.get((game, method)), (game, method)


def test_v21_reproduces_v22s_run_of_it():
    record, _p = dr.load('dev')
    frozen = set(catalog.FROZEN_DEV)
    sub = dict(record, rows=[r for r in record['rows']
                             if r['game'] in frozen])
    got = {p: vd.validity_by_game(sub, 'lgref_v21_ra', p)[1]
           for p in ('ownership', 'delete_group')}
    assert got == {'ownership': (15, 55), 'delete_group': (16, 55)}


def test_controls_are_present():
    for split in dr.SPLITS:
        assert dr.control(split) is not None
    assert dr.PENDING not in dr.sensitivity_table()


def test_read_handles_plain_and_gzipped(tmp_path):
    import gzip
    import json
    (tmp_path / 'a.json').write_text(json.dumps({'x': 1}))
    with gzip.open(str(tmp_path / 'b.json.gz'), 'wt') as handle:
        json.dump({'y': 2}, handle)
    assert dr._read(str(tmp_path / 'a.json')) == {'x': 1}
    assert dr._read(str(tmp_path / 'b.json')) == {'y': 2}
    assert dr._read(str(tmp_path / 'c.json')) is None
