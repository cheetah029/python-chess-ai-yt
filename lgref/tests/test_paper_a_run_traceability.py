"""Runs whose recorded commit vanished were re-run on main and matched
row for row (2026-12-05); the record and the docs say so."""

import json
import os

ROOT = os.path.join(os.path.dirname(__file__), '..', '..', 'docs',
                    'paper-a')


def test_reproduced_runs_are_identical_and_name_their_commits():
    with open(os.path.join(ROOT, 'runs', 'reproduced-2026-12-05.json')) as h:
        record = json.load(h)
    assert len(record['runs']) == 6
    for run in record['runs']:
        assert run['identical'] and run['rows'] == run['rerun_rows']
        with open(os.path.join(ROOT, '..', '..', run['file'])) as h:
            saved = json.load(h)
        assert saved['commit'] == run['recorded_commit']
        assert len(saved['rows']) == run['rows']
        assert saved['commit'][:7] in ('22a83aa', '7e08c2c')


def test_docs_name_the_tags():
    for name in ('results-dev.md', 'results-test.md'):
        with open(os.path.join(ROOT, name)) as h:
            text = h.read()
        for sha in ('6a659b9', 'b3f7f95', '4935333', 'd452253', '594e0a1',
                    'bc99428'):
            assert 'paper-a-run-' + sha in text
        assert 'reproduced-2026-12-05.json' in text
