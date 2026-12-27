"""V2.3's value registry (#648): every literal and hard-coded choice on the lines V2.3
(lgref_v23_c3f12l, the order-free amendment of #653) executes on the 18 dev games and their 17
rewrites is registered with exactly one class, and each 'varied' entry names a record that exists.

The traced line set is stored in the registry (tools/plan/v23audit/trace.py measured it). These
tests re-read the source, so a new constant, a moved line or a missing record fails here.
"""
import ast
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
    from lgref.bench import methods
    assert registry['method'] == methods.V23_FROZEN == 'lgref_v23_c3f12l'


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
    for name in ('DEFAULT_OVERLAP_THRESHOLD', 'MIN_CLAUSES_FOR_UBIQUITY_CUT', '_DIGITS', 'RUNS', 'SHARE',
                 'START_ROUNDS', 'SUBJECT_FLOOR', 'PARTS_FLOOR'):
        assert by[name] == {'varied'}, name


def test_nothing_is_still_being_screened(registry):
    assert [e['key'] for e in registry['items'] if e['cls'] == 'being screened'] == []


def test_the_amendments_decisions_are_registered(registry):
    import amendment
    by = {e['key']: e for e in registry['items']}
    for key, d in amendment.AMENDMENT.items():
        e = by[key]
        assert e['cls'] == d['cls'] and e['where'] == amendment.where(*d['places']), key
        assert e['alternatives'] and e['order'].startswith('no'), key
        if e['cls'] == 'varied':
            assert e['record'] and (e.get('results') or e.get('limits')), key
    # every function of the amendment's module is some entry's place, or only plumbing of the scope
    import nodes as nd
    named = {f for d in amendment.AMENDMENT.values() for _p, f in d['places']}
    with open(os.path.join(REPO, amendment.O), encoding='utf-8') as handle:         # a class stands for all in it
        classes = [c for c in ast.parse(handle.read()).body if isinstance(c, ast.ClassDef) and c.name in named]
    assert [c.name for c in classes] == ['ArgumentOrders']
    named |= {f.name for c in classes for f in ast.walk(c) if isinstance(f, ast.FunctionDef)}
    listed = {f for f, _a, _b, _h, ran in nd.functions(amendment.O, set(registry['lines'][amendment.O])) if ran}
    helpers = {'active', 'scope', '_sha', '_head_name', '_remap', '_ranked_class', 'node_id'}
    inner = {'add', 'leaf', 'walk', 'tied', 'split', 'step', 'one_way', 'best', 'text', 'link', 'build', 'head',
             'written', 'rule', 'swappable', 'normal', 'obj', 'term', 'lit'}
    inner |= set('about_move constants facts find moves beside after circle named reads said stated_for uses variable '
                      'one_rule read real'.split())
    assert listed - named - helpers - inner == set()


def test_order_dependent_steps_are_resolved(registry):
    """Each step of 12k that read the writing order or a name says what V2.3 does now."""
    by = {e['key']: e for e in registry['items']}
    order = [e['key'] for e in registry['items'] if e['kind'] == 'choice' and str(e.get('order')).startswith('yes')]
    assert order == []
    import amendment
    for key, now in amendment.RESOLVED.items():
        assert by[key]['resolved_by'] == now and by[now]['order'].startswith('no'), key


def test_evidence_is_read_from_the_committed_summaries(registry):
    import evidence
    by = {e['key']: e for e in registry['items']}
    for key, names in evidence.EVIDENCE.items():
        e = by[key]
        assert e['cls'] == 'varied' and [r.split(':')[0] for r in e['results']] == list(names), key
        assert check.record_exists(e['record']), key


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
    assert all(by[k]['order'].startswith('was: yes') and by[k]['resolved_by'] for k in top)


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


# ---- node-level coverage, function pins and the protocol section -----------------------------

def test_every_decision_node_is_mapped(registry):
    import nodemap
    nodes = nodemap.map_nodes(registry)
    assert len(nodes) > 1800
    assert [n['key'] for n in nodes if not n['mapped']] == []


def test_node_rules_on_a_hand_built_module(tmp_path):
    import nodemap
    import nodes as nd
    text = textwrap.dedent('''\
        def f(xs, w):
            best = max(xs, key=len)
            if isinstance(w, str):
                return best
            for x in xs:
                if x > w:
                    return x
            return sorted(xs)
        ''')
    (tmp_path / 'fake.py').write_text(text)
    found = nd.decision_nodes('fake.py', set(range(1, 10)), root=str(tmp_path))
    kinds = sorted({(n['kind'], n['detail']) for n in found})
    assert ('call', 'max(key=)') in kinds and ('firstmatch', 'for-loop with break/return') in kinds
    assert ('compare', 'Gt') in kinds and ('call', 'sorted') in kinds
    reg = {'items': [], 'lines': {'fake.py': list(range(1, 10))}}
    mapped = {(n['line'], n['kind']): n['mapped'] for n in nodemap.map_nodes(reg, root=str(tmp_path))}
    assert mapped[(3, 'test')] is not None              # the isinstance test is structural
    assert mapped[(6, 'compare')] is None               # x > w needs a judgement: unmapped
    assert mapped[(5, 'firstmatch')] is None


def test_a_changed_function_needs_re_review(tmp_path, registry):
    import shutil
    for rel in registry['lines']:
        dest = tmp_path / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(os.path.join(REPO, rel), dest)
    pin = next(p for p in registry['functions'] if p['function'] == 'place_lone')
    path = tmp_path / pin['file']
    text = path.read_text().split('\n')
    text[pin['line']] = text[pin['line']] + '  # edited'
    path.write_text('\n'.join(text))
    got = check.node_problems(registry, root=str(tmp_path))
    assert 'function source changed: %s place_lone' % pin['file'] in got


def test_every_traced_function_is_pinned(registry):
    pinned = {(p['file'], p['function']) for p in registry['functions']}
    assert ('lgref/identify/v23_lone.py', 'place_lone') in pinned
    assert ('lgref/identify/v2.py', 'attach') in pinned
    assert len(pinned) > 150


def test_protocol_decisions_are_registered(registry):
    proto = {e['key']: e for e in registry['items'] if e['kind'] == 'protocol'}
    for key in ('protocol:base_games', 'protocol:validity_games', 'protocol:own_play_stop', 'protocol:useful_bound',
                'protocol:working_first', 'protocol:verdict_three_parts', 'protocol:rewrite_set',
                'protocol:dev_games', 'protocol:reference_sheets', 'protocol:reviewer_setup',
                'protocol:invariance_seeds', 'protocol:exp2_draws'):
        assert key in proto, key
    for e in proto.values():
        assert e['cls'] in check.CLASSES
        assert e['cls'] != 'NOT VARIED' or e['disclosed']
        assert e['cls'] != 'varied' or check.record_exists(e['record'])


# ---- the invariance property guard (fast subset; the full run is tools/plan/v23audit/invariance_property.py)

#: (game, transformation, trial) where 12k's groups changed with the writing (#648). V2.3 must not
#: change on any of them; 12k still does, so the cases still test something.
ORDER_EFFECTS_OF_12K = (('tictactoe', 'order', 2), ('corridor', 'conjuncts', 2))


@pytest.mark.parametrize('case', ORDER_EFFECTS_OF_12K)
def test_12ks_order_effects_are_gone(case):
    import random
    import invariance_property as ip
    from ggp.infix import parse_infix
    from lgref.bench import catalog
    game, kind, trial = case
    forms = parse_infix(open(catalog.game_path(game)).read())
    new, back = ip.TRANSFORMS[kind](forms, random.Random('%s|%s|%d' % (game, kind, trial)))
    same = list(range(len(forms)))
    for method, changes in (('lgref_v23', False), ('lgref_v23_c3f12k', True)):
        got = ip.differences(ip.partition(forms, same, method), ip.partition(new, back, method))
        assert bool(got) == changes, method


@pytest.mark.parametrize('game', ['montyhall', 'nim', 'tictactoe'])
def test_renaming_never_changes_the_grouping(game):
    import random
    import invariance_property as ip
    from ggp.infix import parse_infix
    from lgref.bench import catalog
    forms = parse_infix(open(catalog.game_path(game)).read())
    base = ip.partition(forms, list(range(len(forms))))
    for kind in ('variables', 'names'):
        for trial in range(2):
            new, back = ip.TRANSFORMS[kind](forms, random.Random('%s|%s|%d' % (game, kind, trial)))
            assert ip.differences(base, ip.partition(new, back)) == [], (game, kind, trial)


def test_differences_compares_group_mates():
    import invariance_property as ip
    a = frozenset([frozenset([0, 1]), frozenset([2])])
    b = frozenset([frozenset([0]), frozenset([1, 2])])
    assert ip.differences(a, a) == []
    assert ip.differences(a, b) == [0, 1, 2]


def test_every_better_scoring_alternative_has_a_decision_or_is_pending(registry):
    """An alternative with more better than worse cells may not go unmentioned (i36 had been)."""
    import evidence
    with open(os.path.join(REPO, 'docs', 'paper-a', 'runs', 'sweep_3c', 'extra', 'audit_variants.json')) as h:
        got = json.load(h)
    used = {v for names in evidence.EVIDENCE.values() for v in names}
    better = {n for n, d in got.items() if n in used and 'invariance_seed0_vs_12k' in d
              and d['invariance_seed0_vs_12k']['better'] > d['invariance_seed0_vs_12k']['worse']}
    assert better - set(evidence.PENDING) - set(evidence.DECIDED) == set()
    by = {e['key']: e for e in registry['items']}
    for name, key in evidence.PENDING.items():
        assert name in by[key]['decision_pending'], name
    with open(os.path.join(REPO, evidence.DECISIONS), encoding='utf-8') as h:
        text = h.read()
    for name, (key, _why) in evidence.DECIDED.items():
        assert any(d.startswith(name + ':') for d in by[key]['decisions']) and '| %s |' % name in text, name


# ---- the tools that keep the registry on the code ----------------------------------------------

def test_line_map_moves_unchanged_lines_only():
    import remap
    old, new = ['a', 'b', 'c', 'd'], ['x', 'a', 'b', 'C', 'd']
    assert remap.line_map(old, new) == {1: 2, 2: 3, 4: 5}
    text, lost = remap.remap_text('lgref/a/b.py:2 lgref/a/b.py:3 lgref/a/b.py:1-4', lambda p: remap.line_map(old, new))
    assert text == 'lgref/a/b.py:3 lgref/a/b.py:3 lgref/a/b.py:2-5' and lost == ['lgref/a/b.py:3']


def test_older_methods_cache_key_reads_every_field():
    """Two nodes that differ in one field, or in order, must not share a cached consensus."""
    import older_methods as om
    from lgref.identify.clauses import normalize
    a, b = normalize([('p', 'a'), ('<=', ('q', '?x'), ('p', '?x'))])
    before = om.node_text(b)
    assert before != om.node_text(a) and before == om.node_text(b)
    b.fluents_read = set(b.fluents_read) | {'new'}
    assert om.node_text(b) != before
    calls, count = [], {'hit': 0, 'miss': 0}
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        f = om.cached(lambda nodes, seed=0, weights=None: calls.append(seed) or {'n': len(nodes)}, d, count)
        assert f([a, b], seed=1) == f([a, b], seed=1) == {'n': 2}
        f([b, a], seed=1)
        f([a, b], seed=2)
    assert calls == [1, 1, 2] and count == {'hit': 1, 'miss': 3}
