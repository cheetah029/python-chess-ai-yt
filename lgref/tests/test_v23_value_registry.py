"""V2.3's value registry (#648): every literal and hard-coded choice on the lines V2.3
(lgref_v23_c3f12k, frozen at e3e9d35) executes on the 18 dev games and their 17 rewrites is
registered with exactly one class, and each 'varied' entry names a record that exists.

The traced line set is stored in the registry (tools/plan/v23audit/trace.py measured it). These
tests re-read the frozen source, so a new constant, a moved line or a missing record fails here.
"""
import json
import os
import sys
import textwrap

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, 'tools', 'plan', 'v23audit'))
import check  # noqa: E402

REGISTRY = os.path.join(REPO, 'docs', 'paper-a', 'v23-value-registry.json')


@pytest.fixture(scope='module')
def registry():
    with open(REGISTRY, encoding='utf-8') as handle:
        return json.load(handle)


def test_registry_has_no_problems(registry):
    assert check.problems(registry) == []


def test_registry_covers_the_traced_inputs(registry):
    games = {g for g, _ in registry['traced']}
    rewrites = {r for _, r in registry['traced']}
    assert len(games) == 18
    assert 'original' in rewrites and len(rewrites) == 18     # the original and the 17 rewrites
    assert len(registry['traced']) == 18 * 18
    assert registry['method'] == 'lgref_v23_c3f12k'


def test_every_entry_has_one_known_class(registry):
    for e in registry['items']:
        assert e['cls'] in check.CLASSES, e['key']
    keys = [e['key'] for e in registry['items']]
    assert len(keys) == len(set(keys))


def test_not_varied_entries_are_disclosed(registry):
    bad = [e['key'] for e in registry['items'] if e['cls'] == 'NOT VARIED' and not e.get('disclosed')]
    assert bad == []


def test_known_settings_are_registered_as_found(registry):
    by = {}
    for e in registry['items']:
        if e['kind'] == 'constant' and e['role'].startswith('module:'):
            by.setdefault(e['role'][7:], set()).add(e['cls'])
    assert by['CONSENSUS_RUNS'] == {'varied'}
    assert by['CONSENSUS_THRESHOLD'] == {'varied'}
    assert by['UBIQUITOUS_READ_FRACTION'] == {'varied'}
    assert by['DEFAULT_OVERLAP_THRESHOLD'] == {'being screened'}
    assert by['MIN_CLAUSES_FOR_UBIQUITY_CUT'] == {'being screened'}
    assert by['_DIGITS'] == {'NOT VARIED'}


# ---- hand-built cases: the check catches what it should --------------------------------------

FAKE = textwrap.dedent('''\
    LIMIT = 0.7
    NAMES = ('a', 'b')


    def f(xs, floor=3):
        if len(xs) > floor:
            return LIMIT * 2
        return 0
    ''')


def _fake(tmp_path, text=FAKE):
    (tmp_path / 'fake.py').write_text(text)
    lines = list(range(1, len(text.split('\n')) + 1))
    return {'lines': {'fake.py': lines}, 'items': [], 'traced': []}


def test_a_new_constant_is_unregistered(tmp_path):
    reg = _fake(tmp_path)
    got = check.unregistered(reg, root=str(tmp_path))
    assert 'fake.py:1:constant:0.7' in got        # the module constant LIMIT, read on line 7
    assert 'fake.py:5:default:3' in got           # the default floor
    assert 'fake.py:7:literal:2' in got           # a literal in an expression


def test_registering_every_item_clears_the_check(tmp_path):
    reg = _fake(tmp_path)
    for key in check.unregistered(reg, root=str(tmp_path)):
        f, line, kind, value = key.split(':', 3)
        reg['items'].append({'key': key, 'file': f, 'line': int(line), 'kind': kind, 'value': value,
                             'cls': 'structural', 'note': 'test',
                             'source': FAKE.split('\n')[int(line) - 1].strip()})
    assert check.unregistered(reg, root=str(tmp_path)) == []
    assert check.stale(reg, root=str(tmp_path)) == []


def test_a_changed_line_is_stale(tmp_path):
    reg = _fake(tmp_path)
    for key in check.unregistered(reg, root=str(tmp_path)):
        f, line, kind, value = key.split(':', 3)
        reg['items'].append({'key': key, 'file': f, 'line': int(line), 'kind': kind, 'value': value,
                             'cls': 'structural', 'note': 'test',
                             'source': FAKE.split('\n')[int(line) - 1].strip()})
    (tmp_path / 'fake.py').write_text(FAKE.replace('LIMIT = 0.7', 'LIMIT = 0.8'))
    assert 'fake.py:1:constant:0.7' in check.stale(reg, root=str(tmp_path))
    assert 'fake.py:1:constant:0.8' in check.unregistered(reg, root=str(tmp_path))


def test_an_unexecuted_function_is_not_audited(tmp_path):
    reg = _fake(tmp_path)
    reg['lines'] = {'fake.py': [1, 2, 5]}         # module lines and the def ran; the body never did
    got = check.unregistered(reg, root=str(tmp_path))
    assert 'fake.py:7:literal:2' not in got
    assert 'fake.py:5:default:3' not in got


def test_a_varied_entry_needs_an_existing_record():
    assert check.record_exists('docs/paper-a/lgref-v23-declaration.md### Amendment 12k')
    assert not check.record_exists('docs/paper-a/lgref-v23-declaration.md### Amendment 99')
    assert not check.record_exists('docs/paper-a/no-such-file.md')
    assert check.record_exists('tools/sweep3c/variants.py:hub_')
    assert not check.record_exists('tools/sweep3c/variants.py:no_such_variant')


def test_problems_reports_a_bad_entry(registry):
    reg = dict(registry, items=list(registry['items']))
    first = dict(reg['items'][0], cls='varied', record='docs/paper-a/no-such-file.md')
    reg['items'][0] = first
    assert any('varied without an existing record' in p for p in check.problems(reg))
    reg['items'][0] = dict(first, cls='NOT VARIED', disclosed='')
    assert any('NOT VARIED without a disclosure' in p for p in check.problems(reg))


def test_live_trace_of_one_game_is_inside_the_registry(registry):
    """The stored line set still describes the code: tracing one small game now reaches no line
    outside it."""
    sys.path.insert(0, os.path.join(REPO, 'tools', 'plan', 'v23audit'))
    import trace as tr
    tr.LINES.clear()
    from ggp.infix import parse_infix
    from lgref.bench import catalog
    from lgref.bench.experiments import grouping_for
    from lgref.identify.clauses import normalize
    forms = parse_infix(open(catalog.game_path('tictactoe')).read())
    nodes = tr.traced(normalize, forms)
    tr.traced(grouping_for, tr.METHOD, nodes, 0)
    stored = {f: set(v) for f, v in registry['lines'].items()}
    for path, got in tr.LINES.items():
        rel = os.path.relpath(path, REPO)
        assert got <= stored.get(rel, set()), (rel, sorted(got - stored.get(rel, set()))[:10])


def test_every_non_numeric_decision_is_described(registry):
    by = {e['key']: e for e in registry['items']}
    for key in check.NONNUMERIC_KEYS:
        e = by[key]
        assert e['where'] and e['order'] and e['exposed'] and e['alternatives'], key
        assert e['priority'] in (1, 2, 3), key
    top = [k for k in check.NONNUMERIC_KEYS if by[k]['priority'] == 1]
    assert 'choice:tie_plumbing_lowest_callee' in top
    assert all(by[k]['order'].startswith('yes') for k in top)


def test_a_non_numeric_decision_without_alternatives_fails(registry):
    items = [dict(e, alternatives=[]) if e['key'] == 'choice:alias_first_base' else e
             for e in registry['items']]
    got = check.problems(dict(registry, items=items))
    assert 'non-numeric choice without alternatives: choice:alias_first_base' in got


def test_every_independent_item_is_reconciled(registry):
    ind = registry['independent']
    assert [r['n'] for r in ind] == list(range(1, 109))
    keys = {e['key'] for e in registry['items']}
    for r in ind:
        assert r['status'] in ('new', 'matched', 'disputed'), r['n']
        if r['status'] == 'disputed':
            assert r['why'], r['n']
        else:
            assert r['key'] in keys, r['n']
    bugs = {r['n'] for r in ind if r['bug']}
    assert bugs == {11, 76}


def test_every_choice_has_a_source(registry):
    for e in registry['items']:
        if e['kind'] == 'choice':
            assert e.get('independent') or e.get('found_by') == 'audit', e['key']


def test_an_unmapped_independent_item_fails(registry):
    ind = [dict(r, key='choice:no_such') if r['n'] == 90 else r for r in registry['independent']]
    got = check.problems(dict(registry, independent=ind))
    assert 'independent #90 maps to no registry entry' in got
