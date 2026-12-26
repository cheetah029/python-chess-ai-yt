"""The MEASURES' registry (#648 phase 2): every literal and decision-bearing node on the lines the
measures run (traced on one dev game through every stream stage, the scorer and the review builder)
is classified or mapped, the entered functions are pinned, and the ARBITRARY decisions are listed."""
import json
import os
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, 'tools', 'plan', 'v23audit'))
import check  # noqa: E402
import measures_registry as mr  # noqa: E402
import nodes as nd  # noqa: E402

REGISTRY = os.path.join(REPO, 'docs', 'paper-a', 'v23-measures-registry.json')


@pytest.fixture(scope='module')
def registry():
    with open(REGISTRY, encoding='utf-8') as handle:
        return json.load(handle)


@pytest.fixture(scope='module')
def rebuilt(registry):
    return mr.build({'lines': registry['lines'], 'game': registry['trace_game'], 'steps': registry['steps']})


def test_every_stage_was_traced(registry):
    steps = {s[0]: s[1] for s in registry['steps']}
    for stage in ('removal', 'equal_count', 'experiment1', 'invariance', 'experiment2', 'snapshot', 'scorer',
                  'review'):
        assert steps.get(stage) == 'ok', stage


def test_every_item_is_classified(registry):
    bad = [e['key'] for e in registry['items'] if e['cls'] not in check.CLASSES]
    assert bad == []
    for e in registry['items']:
        assert e['note'], e['key']
        if e['cls'] == 'varied':
            assert check.record_exists(e['record']), e['key']


def test_the_registry_is_the_one_the_code_gives(registry, rebuilt):
    assert sorted(e['key'] for e in registry['items']) == sorted(e['key'] for e in rebuilt['items'])
    assert sorted((n['key'], n['col'], n['detail']) for n in registry['nodes']) == \
        sorted((n['key'], n['col'], n['detail']) for n in rebuilt['nodes'])


def test_every_decision_node_is_mapped(rebuilt):
    assert [n['key'] for n in rebuilt['nodes'] if not n['how'][0]] == []
    keys = {e['key'] for e in rebuilt['items']}
    for n in rebuilt['nodes']:
        if n['how'][0] == 'part of' and not n['how'][1].startswith('its comparisons'):
            assert n['how'][1] in keys, n


def test_measure_functions_are_pinned(registry):
    cache = {}
    for p in registry['functions']:
        if p['file'] not in cache:
            cache[p['file']] = {(name, a): h for name, a, _b, h, _e in nd.functions(p['file'], set())}
        assert cache[p['file']].get((p['function'], p['line'])) == p['sha256_16'], (p['file'], p['function'])


def test_arbitrary_decisions_are_listed(registry):
    arb = {e['key'] for e in registry['items'] if e.get('arbitrary')}
    for key in ('measure:sampler_move_order', 'measure:resolver_move_order'):
        assert key in arb
    assert 'measure:equal_count_full_tie' not in arb           # resolved by #650
