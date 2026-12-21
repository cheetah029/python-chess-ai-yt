"""LGREF V2.2 (#499): C12, the rule keys, and C11', the completion that
never fuses groups (docs/paper-a/lgref-v22-declaration.md).

Hand-built cases whose answer is known; the invariants (I1: every
statement in at least one group; no two groups of 2+ ever merge; a
fragment never joins a fragment while a group of 2+ is available);
order independence; and the certificate's premise on the development
games: V2.2's candidates and contexts are V2.0's.
"""

import itertools
import os
import json
import random

import networkx as nx
import pytest

from lgref.bench import catalog, methods
from lgref.bench.v21_results import _fingerprint
from lgref.identify import v2
from lgref.identify.clauses import load, normalize

DEV = tuple(catalog.FROZEN_DEV) + tuple(catalog.LARGE_DEV)


def _nodes(text):
    from ggp.infix import parse_infix
    return normalize(parse_infix(text))


def _graph(edges, nodes):
    g = nx.Graph()
    g.add_nodes_from(nodes)
    for (a, b), w in edges.items():
        g.add_edge(a, b, weight=w)
    return g


def _attach(level, nodes, edges=None, setup=()):
    groups, shared, orphans = v2.attach(level, set(setup), nodes,
                                        _graph(edges or {}, nodes))
    return sorted(sorted(g) for g in groups), shared, orphans


# ---- C12: the rule keys -----------------------------------------------------

GAME = """
role(red)
role(blue)
legal(P,rest) :- true(control(P))
legal(P,build(farm)) :- true(control(P)) & true(wood(P))
legal(P,build(mill)) :- true(control(P)) & true(stone(P))
next(farms(P)) :- does(P,build(farm))
next(mills(P)) :- does(P,build(mill))
next(spent(P)) :- does(P,build(B))
next(coin(P)) :- does(P,rest)
next(busy(P)) :- does(P,rest) & does(Q,build(farm))
renown(farm)
next(control(blue)) :- true(control(red))
init(control(red))
"""


def test_rule_keys_read_legal_does_and_the_subject():
    nodes = _nodes(GAME)
    keys = v2.rule_keys(nodes)
    by_text = {n.node_id: keys.get(n.node_id) for n in nodes}
    expect = {
        'role#0': None, 'role#1': None,
        'legal#2': ('rest', None),
        'legal#3': ('build', 'farm'),
        'legal#4': ('build', 'mill'),
        'farms#5': ('build', 'farm'),
        'mills#6': ('build', 'mill'),
        'spent#7': ('build', None),      # generic over the subject
        'coin#8': ('rest', None),
        'busy#9': None,                  # about two actions: no key
        'renown#10': None,               # about no action
        'control#11': None,
        'control#12': None,              # setup
    }
    assert by_text == expect


def test_rule_keys_do_not_depend_on_order():
    lines = [x for x in GAME.strip().split('\n')]
    base = v2.rule_keys(_nodes(GAME))
    by_raw = {}
    for n in _nodes(GAME):
        by_raw[str(n.raw)] = base.get(n.node_id)
    for seed in range(5):
        shuffled = list(lines)
        random.Random(seed).shuffle(shuffled)
        nodes = _nodes('\n'.join(shuffled))
        keys = v2.rule_keys(nodes)
        assert {str(n.raw): keys.get(n.node_id) for n in nodes} == by_raw


def test_key_level_pulls_keyed_statements_out_of_communities():
    keys = {'a1': ('x', None), 'a2': ('x', None), 'b1': ('y', 'p'),
            'b2': ('y', 'p'), 's': ('x', None)}
    communities = [(frozenset({'a1', 'b1', 'h1', 'h2'}), frozenset()),
                   (frozenset({'a2', 'b2', 'h3', 's'}), frozenset())]
    parts = v2.key_level(communities, {'s'}, keys)
    assert sorted(sorted(p) for p in parts) == [
        ['a1', 'a2'], ['b1', 'b2'], ['h1', 'h2'], ['h3']]


# ---- C11': the completion that never fuses groups ---------------------------

def test_fragment_joins_its_best_group():
    nodes = ['a', 'b', 'c', 'd', 'f']
    groups, shared, orphans = _attach(
        [{'a', 'b'}, {'c', 'd'}, {'f'}], nodes,
        {('f', 'a'): 1.0, ('f', 'c'): 2.0, ('f', 'd'): 2.0})
    assert groups == [['a', 'b'], ['c', 'd', 'f']]
    assert shared == [] and orphans == 0


def test_a_tie_shares_the_fragment_and_never_fuses():
    nodes = ['a', 'b', 'c', 'd', 'f']
    groups, shared, _ = _attach([{'a', 'b'}, {'c', 'd'}], nodes,
                                {('f', 'a'): 1.0, ('f', 'b'): 1.0,
                                 ('f', 'c'): 2.0})
    # mean weight 1.0 with each group: f is in both, the groups stay apart
    assert groups == [['a', 'b', 'f'], ['c', 'd', 'f']] and shared == ['f']


def test_no_chaining_of_fragments_across_communities():
    """V2.1's defect on homestead: f1-f2-f3 chain from one community to
    another. Here every fragment has a positive weight to some group of
    2+, so each joins a group and never a fragment, however strongly the
    fragments are linked to each other."""
    nodes = ['a', 'b', 'c', 'd', 'f1', 'f2', 'f3']
    edges = {('f1', 'a'): 5.0, ('f3', 'c'): 4.0, ('f2', 'd'): 0.25,
             ('f1', 'f2'): 2.0, ('f2', 'f3'): 2.0}
    groups, _, orphans = _attach([{'a', 'b'}, {'c', 'd'}], nodes, edges)
    assert groups == [['a', 'b', 'f1'], ['c', 'd', 'f2', 'f3']]
    assert orphans == 0
    # V2.1's C11 fuses all of them through the fragment chain
    old = v2.complete([{'a', 'b'}, {'c', 'd'}], set(), nodes, {},
                      _graph(edges, nodes),
                      affinity_of=v2.affinity_weight)[0]
    assert len(old) == 1


def test_orphans_join_each_other_only():
    nodes = ['a', 'b', 'o1', 'o2', 'o3', 'z']
    groups, _, orphans = _attach([{'a', 'b'}], nodes,
                                 {('o1', 'o2'): 1.0, ('o2', 'o3'): 2.0})
    assert groups == [['a', 'b'], ['o1', 'o2', 'o3'], ['z']]
    assert orphans == 4


def test_setup_is_untouched_and_never_a_target():
    nodes = ['a', 'b', 's1', 's2', 'f']
    groups, _, _ = _attach([{'a', 'b'}, {'s1', 's2'}], nodes,
                           {('f', 's1'): 9.0, ('f', 'a'): 0.5},
                           setup={'s1', 's2'})
    assert groups == [['a', 'b', 'f'], ['s1', 's2']]


def test_one_statement_group_is_a_fragment():
    nodes = ['a', 'b', 'f']
    groups, _, _ = _attach([{'a', 'b'}, {'f'}], nodes, {('f', 'b'): 1.0})
    assert groups == [['a', 'b', 'f']]


def _random_case(seed):
    rng = random.Random(seed)
    nodes = ['n{}'.format(i) for i in range(rng.randint(4, 14))]
    pool = list(nodes)
    rng.shuffle(pool)
    level, i = [], 0
    while i < len(pool):
        k = rng.choice([1, 1, 2, 3])
        if rng.random() < 0.25:
            i += 1                       # a statement in no group
            continue
        level.append(set(pool[i:i + k]))
        i += k
    edges = {}
    for a, b in itertools.combinations(nodes, 2):
        if rng.random() < 0.3:
            edges[(a, b)] = rng.choice([0.5, 1.0, 2.0])
    return nodes, level, edges


@pytest.mark.parametrize('case', range(60))
def test_invariants_and_order_on_random_cases(case):
    nodes, level, edges = _random_case(case)
    groups, shared, _ = _attach(level, nodes, edges)
    placed = [n for g in groups for n in g]
    assert set(placed) == set(nodes)                       # I1
    for n in nodes:                                        # only ties share
        assert (placed.count(n) > 1) == (n in shared)
    big = [g for g in level if len(g) > 1]
    for g in groups:                                       # no fusing
        assert sum(1 for b in big if b <= set(g)) <= 1
    for b in big:
        assert sum(1 for g in groups if b <= set(g)) == 1
    rng = random.Random(case)
    for _ in range(3):
        order = list(level)
        rng.shuffle(order)
        names = list(nodes)
        rng.shuffle(names)
        assert _attach(order, names, edges) == (groups, shared,
                                                _attach(level, nodes,
                                                        edges)[2])


# ---- pre-test corrections: no overlap, the note, displayed candidates

def test_a_tie_goes_to_one_group_by_content_hash():
    nodes = ['a', 'b', 'c', 'd', 'f']
    texts = {n: 'text of ' + n for n in nodes}
    edges = {('f', 'a'): 1.0, ('f', 'b'): 1.0, ('f', 'c'): 2.0}
    groups, shared, _ = v2.attach([{'a', 'b'}, {'c', 'd'}], set(), nodes,
                                  _graph(edges, nodes), texts=texts)
    groups = sorted(sorted(g) for g in groups)
    assert shared == ['f']
    want = min(({'a', 'b'}, {'c', 'd'}),
               key=lambda g: v2.tie_hash(texts, 'f', g))
    assert sorted(want | {'f'}) in groups
    assert sum(g.count('f') for g in groups) == 1


def test_tie_hash_reads_content_not_names_or_order():
    texts = {'x': 'p(1)', 'y': 'q(2)', 'z': 'r(3)', 'f': 's(4)'}
    renamed = {'x2': 'p(1)', 'y2': 'q(2)', 'z2': 'r(3)', 'f2': 's(4)'}
    assert v2.tie_hash(texts, 'f', {'x', 'y'}) == v2.tie_hash(
        renamed, 'f2', {'y2', 'x2'})
    assert v2.tie_hash(texts, 'f', {'x', 'y'}) != v2.tie_hash(
        texts, 'f', {'x', 'z'})


@pytest.mark.parametrize('case', range(60))
def test_no_overlap_and_order_on_random_cases(case):
    nodes, level, edges = _random_case(case)
    texts = {n: 'statement ' + n for n in nodes}

    def run(order, names):
        got = v2.attach(order, set(), names, _graph(edges, names),
                        texts=texts)
        return sorted(sorted(g) for g in got[0]), got[1], got[2]
    groups, _shared, _ = run(level, nodes)
    placed = [n for g in groups for n in g]
    assert sorted(placed) == sorted(nodes)          # exactly one group
    big = [g for g in level if len(g) > 1]
    for g in groups:
        assert sum(1 for b in big if b <= set(g)) <= 1
    rng = random.Random(case)
    for _ in range(3):
        order = list(level)
        rng.shuffle(order)
        names = list(nodes)
        rng.shuffle(names)
        assert run(order, names) == run(level, nodes)


NOTE_GAME = """
role(a)
role(b)
step(1,2)
step(2,3)
reach(X,Y) :- step(X,Y)
legal(P,go(Y)) :- true(at(P,X)) & reach(X,Y)
next(at(P,Y)) :- does(P,go(Y))
terminal :- true(at(a,3))
init(at(a,1))
"""


def test_also_used_by_lists_direct_dependents_only():
    nodes = _nodes(NOTE_GAME)
    ids = {n.node_id for n in nodes}
    groups = [{'step#2', 'step#3', 'reach#4'}, {'legal#5', 'at#6'},
              {'terminal#7'}, {'role#0', 'role#1'}, {'at#8'}]
    assert set().union(*groups) == ids
    note = v2.also_used_by(nodes, groups)
    # reach is called by legal (group 1); step only by reach, in its own
    # group, so it is not listed; nothing calls the others
    assert note == {'reach#4': [1]}


def test_also_used_by_lists_shared_infrastructure():
    nodes = _nodes(NOTE_GAME)
    groups = [{'step#2', 'step#3', 'reach#4'}, {'legal#5', 'at#6'},
              {'terminal#7', 'role#0', 'role#1', 'at#8'}]
    communities = [(frozenset({'legal#5', 'at#6'}), frozenset({'role#0'})),
                   (frozenset({'terminal#7'}), frozenset())]
    note = v2.also_used_by(nodes, groups, {'role#0': [0]}, communities)
    assert note['role#0'] == [1]


def _boom(*_args, **_kw):
    raise RuntimeError('cannot build this removal')


def test_failed_display_candidate_never_raises(monkeypatch):
    from lgref.bench import interventions as iv
    nodes = load(catalog.game_path('nim'))
    grouping = methods.lgref_v22(nodes, seed=0)
    first = grouping.info['n_pool']
    before = {p: iv.build(nodes, grouping, p) for p in iv.PROCEDURES}
    real = iv.ablate_forms

    def flaky(nodes_, removed, relaxed=None):
        if set(removed) == set(grouping.candidates[first].core):
            raise RuntimeError('cannot build this removal')
        return real(nodes_, removed, relaxed)
    monkeypatch.setattr(iv, 'ablate_forms', flaky)
    for procedure in iv.PROCEDURES:
        items = iv.build(nodes, grouping, procedure)
        failed = [i for i in items if i.group == first]
        if procedure == 'delete_group':
            assert len(failed) == 1 and failed[0].empty
            assert 'cannot build' in failed[0].error
        # every other intervention is built as before
        others = [(i.group, i.text) for i in items if i.group != first]
        assert others == [(i.group, i.text) for i in before[procedure]
                          if i.group != first]


def test_display_measure_never_raises(monkeypatch):
    from lgref.bench import v22_display as vd
    import lgref.bench.experiments as ex
    nodes = load(catalog.game_path('nim'))
    grouping = methods.lgref_v22(nodes, seed=0)
    monkeypatch.setattr(vd, 'ablate_forms', _boom)
    for procedure in vd.PROCEDURES:
        got = vd.display_interventions(nodes, grouping, procedure)
        assert got and all(item is None and 'cannot build' in error
                           for _k, item, error in got)
    monkeypatch.setattr(vd.behaviour, 'behaviour', _boom)
    import types
    refs = types.SimpleNamespace(states=[], base=None, base_atoms=None,
                                 changes={}, changed={}, touched={},
                                 owners={})
    out = vd.evaluate(refs, ('nim', 'm', 'ownership', 3, '', set(),
                             False, 0, 0, None))
    assert out['valid'] is False
    assert out['invalid_reason'].startswith('build failed')
    assert 'cannot build' in out['invalid_reason']
    del ex


def test_compare_from_changed_sets_equals_compare():
    from lgref.bench import ablation_metrics as am
    from lgref.bench import v22_display as vd
    rng = random.Random(7)
    universe = [('legal', i, 'r', 'm') for i in range(12)] + \
        [('terminal', i) for i in range(6)] + \
        [('goal', i, 'r', 100) for i in range(6)]
    for _ in range(50):
        base = frozenset(x for x in universe if rng.random() < 0.5)
        a = frozenset(x for x in universe if rng.random() < 0.5)
        r = frozenset(x for x in universe if rng.random() < 0.5)
        owners = {'o1': am.changed(r, base),
                  'o2': frozenset(x for x in universe if rng.random() < .3)}
        assert vd.compare_changed(am.changed(a, base), am.changed(r, base),
                                  owners, 'o1') == am.compare(
            a, r, base, owners, 'o1')


def test_light_evaluation_matches_experiment_one_on_nim():
    """The memory-light evaluator gives Experiment 1's validity and
    ablation metrics for the same removal and references."""
    from lgref.bench import behaviour, probes
    from lgref.bench import experiments as ex
    from lgref.bench import v22_display as vd
    game = 'nim'
    base_text = open(catalog.game_path(game)).read()
    nodes = load(catalog.game_path(game))
    states, _how = vd.full_state_set(game, base_text)
    refs = vd._Refs(game, base_text, states)
    full = {}
    for change in probes.load_full_variants(game)[1]:
        text = probes.variant_text(base_text, change)
        full[change.id] = (change, behaviour.behaviour(text, states),
                           ex.edited_statements(base_text, text))
    base_beh = behaviour.behaviour(base_text, states)
    base_beh.own_stop = behaviour.own_play_stop(base_text)
    ex._share(states, base_beh, full, False)
    grouping = methods.lgref_v22(nodes, seed=0)
    for procedure in vd.PROCEDURES:
        for k, item, _e in vd.display_interventions(nodes, grouping,
                                                    procedure):
            touched = {int(n.split('#')[1]) for n in item.removed}
            job = ('nim', 'm', procedure, k, item.text, touched,
                   item.empty, 0, 0, None)
            light, heavy = vd.evaluate(refs, job), ex._evaluate(job)
            for key in ('valid', 'invalid_reason', 'changes',
                        'n_changed_atoms', 'scatter'):
                assert light[key] == heavy[key], key
            for cid in full:
                a = light['changes_by_ref'][cid]
                b = heavy['changes_by_ref'][cid]
                assert a['ablation'] == b['ablation']
                assert a['probes_passed'] == b['probes_passed']


C13_GAME = """
role(a)
role(b)
step(1,2)
step(2,3)
reach(X,Y) :- step(X,Y)
far(X,Z) :- reach(X,Y) & reach(Y,Z)
legal(P,go(Y)) :- true(at(P,X)) & reach(X,Y)
next(at(P,Y)) :- does(P,go(Y))
stuck(P) :- true(at(P,X)) & ~reach(X,Y)
terminal :- stuck(a)
init(at(a,1))
"""


def test_consumer_place_moves_a_helper_to_its_callers():
    nodes = _nodes(C13_GAME)
    keys = v2.rule_keys(nodes)
    assert keys['legal#6'] == ('go', None) and keys['at#7'] == ('go', None)
    level = [{'legal#6', 'at#7'},                       # the go key
             {'step#2', 'step#3', 'reach#4', 'far#5'},  # relations
             {'stuck#8', 'terminal#9'}]
    placed, moves = v2.consumer_place(level, {'at#10'}, keys, nodes)
    # reach is called by far (relations), legal (go) and stuck (ending):
    # three groups, but its only KEYED caller is in the go group
    assert moves == {'reach#4': 0}
    # far has no callers; stuck's caller is in its own group; nothing else
    assert sorted(sorted(u) for u in placed) == [
        ['at#7', 'legal#6', 'reach#4'], ['far#5', 'step#2', 'step#3'],
        ['stuck#8', 'terminal#9']]


def test_consumer_place_is_one_pass_and_order_free():
    nodes = _nodes(C13_GAME)
    keys = v2.rule_keys(nodes)
    level = [{'legal#6', 'at#7'}, {'step#2', 'step#3', 'reach#4', 'far#5'},
             {'stuck#8', 'terminal#9'}]
    want = sorted(sorted(u) for u in v2.consumer_place(level, set(), keys,
                                                       nodes)[0])
    rng = random.Random(4)
    for _ in range(5):
        order = [set(u) for u in level]
        rng.shuffle(order)
        shuffled = list(nodes)
        rng.shuffle(shuffled)
        got = v2.consumer_place(order, set(), keys, shuffled)[0]
        assert sorted(sorted(u) for u in got) == want


def test_consumer_place_leaves_keyed_setup_and_facts():
    nodes = _nodes(C13_GAME)
    keys = v2.rule_keys(nodes)
    level = [{'legal#6', 'at#7'}, {'step#2', 'step#3'},
             {'reach#4', 'far#5', 'stuck#8', 'terminal#9'}]
    _placed, moves = v2.consumer_place(level, set(), keys, nodes)
    # step facts are facts, not derived: never moved
    assert 'step#2' not in moves and 'step#3' not in moves
    assert 'legal#6' not in moves and 'at#7' not in moves


def test_patterns_on_a_hand_built_case():
    from lgref.bench.v22_results import patterns
    nodes = _nodes(C13_GAME)
    pos = {n.node_id: i for i, n in enumerate(nodes)}
    rules = {'step#2': {'board'}, 'step#3': {'board'},
             'reach#4': {'moving'}, 'legal#6': {'moving'},
             'at#7': {'moving'}, 'far#5': {'board'},
             'stuck#8': {'ending'}, 'terminal#9': {'ending'},
             'role#0': {'roles'}, 'role#1': {'roles'}}
    member = {pos[s]: frozenset(r) for s, r in rules.items()}
    # A: reach sits with the step relations it is built from, shares no
    # rule with them, and shares 'moving' with its caller legal
    a, _b = patterns(nodes, [{'step#2', 'step#3', 'reach#4'},
                             {'legal#6', 'at#7'}], [], member)
    assert a == ['reach#4']
    a, _b = patterns(nodes, [{'step#2', 'step#3'},
                             {'legal#6', 'at#7', 'reach#4'}], [], member)
    assert a == []
    # B: role#0 attached to the ending group, which shares no rule with it
    pre = [{'stuck#8', 'terminal#9'}]
    _a, b = patterns(nodes, [{'stuck#8', 'terminal#9', 'role#0'}], pre,
                     member)
    assert b == ['role#0']
    _a, b = patterns(nodes, [{'stuck#8', 'terminal#9', 'far#5'}], pre,
                     {**member, pos['far#5']: frozenset({'ending'})})
    assert b == []


# ---- iteration 2 (amendment 2): a tie rule that reads no text

@pytest.mark.parametrize('game', ['nim', 'tictactoe', 'corridor'])
@pytest.mark.parametrize('rewrite', ['scramble', 'reorder', 'permute'])
def test_structural_keys_survive_rename_reorder_permute(game, rewrite):
    from ggp.infix import parse_infix
    from lgref.bench import rewrites
    forms = parse_infix(open(catalog.game_path(game)).read())
    nodes = normalize(forms)
    new_forms, provenance = rewrites.rewrite(rewrite, forms, seed=0)
    new_nodes = normalize(new_forms)
    before = v2.structural_keys(nodes)
    after = v2.structural_keys(new_nodes)
    ids = [n.node_id for n in nodes]
    for position, node in enumerate(new_nodes):
        for original in provenance.get(position, ()):
            assert after[node.node_id] == before[ids[original]]


def test_structural_keys_differ_by_structure_not_name():
    a = _nodes('p(X) :- q(X) & ~r(X)')[0]
    b = _nodes('s(Y) :- t(Y) & ~u(Y)')[0]
    c = _nodes('p(X) :- q(X) & r(X)')[0]
    assert v2.structural_signature(a) == v2.structural_signature(b)
    assert v2.structural_signature(a) != v2.structural_signature(c)


def test_strict_tie_between_identical_groups_leaves_the_fragment_alone():
    nodes = ['a', 'b', 'c', 'd', 'f']
    keys = {'a': 'K1', 'b': 'K2', 'c': 'K1', 'd': 'K2', 'f': 'F'}
    edges = {('f', 'a'): 1.0, ('f', 'c'): 1.0}
    groups, shared, _ = v2.attach([{'a', 'b'}, {'c', 'd'}], set(), nodes,
                                  _graph(edges, nodes), texts=keys,
                                  strict=True)
    assert sorted(sorted(g) for g in groups) == [['a', 'b'], ['c', 'd'],
                                                 ['f']]
    assert shared == ['f']
    # different structure: the smallest hash decides
    keys['d'] = 'K3'
    groups, _s, _ = v2.attach([{'a', 'b'}, {'c', 'd'}], set(), nodes,
                              _graph(edges, nodes), texts=keys, strict=True)
    want = min(({'a', 'b'}, {'c', 'd'}),
               key=lambda g: v2.tie_hash(keys, 'f', g))
    assert sorted(want | {'f'}) in sorted(sorted(g) for g in groups)


def test_iteration_one_kept_for_its_runs():
    nodes = load(catalog.game_path('nim'))
    together = v2.co_assignment(nodes, seed=0)
    one = methods.lgref_v22_i1(nodes, together=together)
    two = methods.lgref_v22(nodes, together=together)
    assert one.method == 'lgref_v22_i1' and two.method == 'lgref_v22'
    assert _fingerprint(_pool(one)) == _fingerprint(_pool(two))
    member = two.membership()
    assert all(len(member[n.node_id]) == 1 for n in nodes)


def test_cached_display_rows_equal_a_fresh_run(tmp_path):
    """The reference side and the rows read back from the cache give the
    same record as a fresh run (nim, two methods)."""
    from lgref.bench import v22_display as vd
    nodes = load(catalog.game_path('nim'))
    groupings = {'lgref_v21_ra': methods.lgref_v21_ra(nodes, seed=0),
                 'lgref_v22': methods.lgref_v22(nodes, seed=0)}
    fresh, fresh_setup = vd.game_rows('nim', groupings)
    cache = str(tmp_path)
    first, first_setup = vd.game_rows('nim', groupings, cache)
    again, again_setup = vd.game_rows('nim', groupings, cache)
    assert not first_setup['references_cached']
    assert again_setup['references_cached']
    assert again_setup['removals_evaluated'] == 0
    assert again_setup['removals_reused'] > 0

    def strip(setup):
        return {k: v for k, v in setup.items()
                if k in ('state_set', 'n_states', 'changes')}
    assert strip(fresh_setup) == strip(first_setup) == strip(again_setup)

    def as_json(rows):
        return json.loads(json.dumps(rows, default=list, sort_keys=True))
    assert as_json(fresh) == as_json(first) == as_json(again)


def test_cache_written_by_the_command_line_reads_back(tmp_path):
    """A reference cache written by `python -m lgref.bench.v22_display`
    (where the module is __main__) is read back by an import."""
    import subprocess
    import sys as _sys
    from lgref.bench import v22_display as vd
    root = os.path.join(os.path.dirname(__file__), '..', '..')
    cache = str(tmp_path / 'cache')
    out = str(tmp_path / 'nim.json')
    subprocess.run([_sys.executable, '-m', 'lgref.bench.v22_display', 'run',
                    '--games', 'nim', '--methods', 'lgref_v22',
                    '--cache', cache, '--out', out], cwd=root, check=True,
                   capture_output=True)
    nodes = load(catalog.game_path('nim'))
    rows, setup = vd.game_rows('nim', {'lgref_v22': methods.lgref_v22(
        nodes, seed=0)}, cache)
    assert setup['references_cached'] and setup['removals_evaluated'] == 0
    saved = json.load(open(out))['rows']
    assert json.loads(json.dumps(rows, default=list, sort_keys=True)) == \
        json.loads(json.dumps(saved, default=list, sort_keys=True))


def test_merge_keeps_every_game_once():
    from lgref.bench import v22_display as vd
    a = {'commit': 'x', 'methods': ['m'], 'seed': 0, 'games': ['nim'],
         'rows': [{'game': 'nim', 'k': 1}], 'setup': {'nim': {}}}
    b = {'commit': 'x', 'methods': ['m'], 'seed': 0,
         'games': ['tictactoe'], 'rows': [{'game': 'tictactoe', 'k': 2}],
         'setup': {'tictactoe': {}}}
    out = vd.merge([b, a])
    assert out['games'] == ['tictactoe', 'nim'] or out['games'] == [
        'nim', 'tictactoe']
    assert sorted(out['games']) == ['nim', 'tictactoe']
    assert len(out['rows']) == 2 and out['commit'] == 'x'
    with pytest.raises(ValueError):
        vd.merge([a, dict(b, seed=1)])


# ---- round 3 (amendment 3): a secondary tie key; D(b)

def test_secondary_key_prefers_total_weight_then_size():
    nodes = ['a', 'b', 'c', 'd', 'e', 'p', 'q', 'f']
    keys = {n: 'same' for n in nodes}
    # mean weight 1.0 to {a, b} (total 2.0) and to {c, d, e} only via
    # c, d, e each 1.0 (total 3.0): equal means, larger total wins
    edges = {('f', 'a'): 1.0, ('f', 'b'): 1.0, ('f', 'c'): 1.0,
             ('f', 'd'): 1.0, ('f', 'e'): 1.0}
    groups, _s, _o = v2.attach([{'a', 'b'}, {'c', 'd', 'e'}, {'p', 'q'}],
                               set(), nodes, _graph(edges, nodes),
                               texts=keys, strict=True, secondary=True)
    assert ['c', 'd', 'e', 'f'] in sorted(sorted(g) for g in groups)
    # equal total and size, identical structure: alone
    edges = {('f', 'a'): 1.0, ('f', 'p'): 1.0}
    groups, _s, _o = v2.attach([{'a', 'b'}, {'p', 'q'}], set(), nodes[:2]
                               + ['p', 'q', 'f'], _graph(edges, nodes),
                               texts=keys, strict=True, secondary=True)
    assert ['f'] in sorted(sorted(g) for g in groups)


@pytest.mark.parametrize('rewrite', ['scramble', 'reorder', 'permute'])
def test_round_three_grouping_survives_rename_reorder_permute(rewrite):
    """The displayed grouping of nim, projected back through each
    rewrite's provenance, is the same partition (seed 0)."""
    from ggp.infix import parse_infix
    from lgref.bench import experiments as ex
    from lgref.bench import rewrites
    forms = parse_infix(open(catalog.game_path('nim')).read())
    nodes = normalize(forms)
    new_forms, provenance = rewrites.rewrite(rewrite, forms, seed=0)
    new_nodes = normalize(new_forms)
    before = methods.lgref_v22(nodes, seed=0)
    after = methods.lgref_v22(new_nodes, seed=0)
    ref = ex._with_singletons({i: {('g', x) for x in gs} for i, gs in
                               enumerate(before.membership()[n.node_id]
                                         for n in nodes)})
    proj = ex._with_singletons(ex.project(after, provenance, len(nodes)))
    assert ex._partition(proj) == ex._partition(ref)


def test_d_both_valid_counts_only_rules_both_reach():
    from lgref.bench import v22_display as vd

    def row(method, game, group, valid, exact, cid):
        return {'method': method, 'procedure': 'ownership', 'game': game,
                'group': group, 'valid': valid, 'empty': False,
                'changes': True,
                'changes_by_ref': {cid: {'ablation': {
                    'exactness': exact, 'collateral': 0,
                    'exactness_by_kind': {'legal': exact, 'terminal': 0,
                                          'goal': 0},
                    'shortfall': 0}}}}
    record = {'setup': {'g': {'changes': {
        'r1': {'rule': 'one', 'kind': 'coverage'},
        'r2': {'rule': 'two', 'kind': 'coverage'},
        'r3': {'rule': 'three', 'kind': 'coverage'}}}},
        'rows': [row('A', 'g', 0, True, 1, 'r1'),
                 row('B', 'g', 0, True, 3, 'r1'),
                 row('A', 'g', 1, True, 0, 'r2'),
                 row('B', 'g', 1, False, 0, 'r2'),
                 row('A', 'g', 2, False, 0, 'r3'),
                 row('B', 'g', 2, False, 0, 'r3')]}
    w, t, lost, per_game = vd.wins_ties_losses_both_valid(
        record, 'A', 'B', 'ownership', 'exact')
    assert (w, t, lost) == (1, 0, 0) and per_game == {'g': 1}
    # the old D counts rule two as a win and rule three as a tie
    assert vd.wins_ties_losses(record, 'A', 'B', 'ownership',
                               'exact') == (2, 1, 0)
    rates, total = vd.validity_by_game(record, 'B', 'ownership')
    assert rates == {'g': (1, 3)} and total == (1, 3)


# ---- round 4 (amendment 4): the majority-action alternatives

MAJ_GAME = """
role(a)
role(b)
purse(P) :- true(coin(P))
legal(P,buy(x)) :- purse(P) & true(control(P))
legal(P,buy(y)) :- purse(P) & true(control(P))
legal(P,feast) :- purse(P)
next(coin(P)) :- does(P,buy(G))
next(spent(P)) :- does(P,buy(G))
next(fed(P)) :- does(P,feast)
next(had(P)) :- does(P,feast)
next(xs(P)) :- does(P,buy(x))
next(ys(P)) :- does(P,buy(y))
"""


def test_majority_action_is_a_strict_majority_of_keyed_callers():
    nodes = _nodes(MAJ_GAME)
    keys = v2.rule_keys(nodes)
    callers = v2.callers_of(nodes)
    assert v2.majority_action('purse#2', callers, keys) == 'buy'
    keys2 = dict(keys)
    keys2['legal#3'] = ('other', None)
    assert v2.majority_action('purse#2', callers, keys2) is None


def test_both_alternatives_place_the_helper_with_the_generic_group():
    nodes = _nodes(MAJ_GAME)
    keys = v2.rule_keys(nodes)
    level = v2.key_level([], set(), keys) + [
        {'purse#2', 'role#0', 'role#1'}]
    placed, moves = v2.consumer_place(level, set(), keys, nodes,
                                      majority=True)
    generic = [u for u in placed if 'coin#6' in u][0]
    assert 'purse#2' in generic and moves['purse#2'] is not None
    placed, moves = v2.consumer_place(level, set(), keys, nodes)
    assert 'purse#2' not in moves
    alone = v2.place_alone([{'purse#2'}, {'coin#6', 'spent#7'},
                            {'legal#3', 'xs#10'}, {'legal#4', 'ys#11'}],
                           set(), keys, nodes)
    assert sorted(sorted(g) for g in alone) == [
        ['coin#6', 'purse#2', 'spent#7'], ['legal#3', 'xs#10'],
        ['legal#4', 'ys#11']]


@pytest.mark.parametrize('method', ['lgref_v22_maj_all',
                                    'lgref_v22_maj_alone'])
@pytest.mark.parametrize('rewrite', ['scramble', 'reorder', 'permute'])
def test_round_four_survives_rename_reorder_permute(method, rewrite):
    from ggp.infix import parse_infix
    from lgref.bench import experiments as ex
    from lgref.bench import rewrites
    forms = parse_infix(open(catalog.game_path('nim')).read())
    nodes = normalize(forms)
    new_forms, provenance = rewrites.rewrite(rewrite, forms, seed=0)
    new_nodes = normalize(new_forms)
    before = methods.run(method, nodes, seed=0)
    after = methods.run(method, new_nodes, seed=0)
    ref = ex._with_singletons({i: {('g', x) for x in gs} for i, gs in
                               enumerate(before.membership()[n.node_id]
                                         for n in nodes)})
    proj = ex._with_singletons(ex.project(after, provenance, len(nodes)))
    assert ex._partition(proj) == ex._partition(ref)


@pytest.fixture(scope='module')
def homestead_together():
    nodes = load(catalog.game_path('homestead'))
    return nodes, v2.co_assignment(nodes, seed=0)


@pytest.mark.parametrize('method', ['lgref_v22_maj_all',
                                    'lgref_v22_maj_alone'])
def test_round_four_leaves_no_one_statement_group_on_homestead(
        method, homestead_together):
    nodes, together = homestead_together
    grouping = methods.run(method, nodes, seed=0, together=together)
    assert [g for g in grouping.groups if len(g) == 1] == []
    member = grouping.membership()
    assert all(len(member[n.node_id]) == 1 for n in nodes)
    # round 3 leaves purse alone
    round3 = methods.lgref_v22_r3(nodes, together=together)
    assert frozenset({'purse#106'}) in round3.groups


def test_neither_matches_ties_against_the_control():
    from lgref.bench import v22_display as vd

    def row(method, group, exact, cid='r1'):
        return {'method': method, 'procedure': 'ownership', 'game': 'g',
                'group': group, 'valid': True, 'empty': False,
                'changes': True, 'changes_by_ref': {cid: {'ablation': {
                    'exactness': exact, 'collateral': 0,
                    'exactness_by_kind': {'legal': exact, 'terminal': 0,
                                          'goal': 0}, 'shortfall': 0}}}}
    setup = {'g': {'changes': {'r1': {'rule': 'one', 'kind': 'coverage'}}}}
    record = {'setup': setup, 'rows': [row('A', 0, 50), row('B', 0, 60)]}
    plain = vd.d_b(record, 'A', 'B', 'ownership')
    assert (plain['wins'], plain['ties'], plain['losses']) == (1, 0, 0)
    control = {'setup': setup, 'rows': [row(vd.CONTROL, 0, 40)]}
    got = vd.d_b(record, 'A', 'B', 'ownership', control=control)
    assert (got['wins'], got['ties'], got['losses']) == (0, 1, 0)
    assert got['no_match'] == {'g': 1} and got['both'] == {'g': 1}
    control['rows'] = [row(vd.CONTROL, 0, 55)]   # A beats the control
    got = vd.d_b(record, 'A', 'B', 'ownership', control=control)
    assert (got['wins'], got['no_match']) == (1, {'g': 0})
    # equal to the control is not closer: neither matches
    control['rows'] = [row(vd.CONTROL, 0, 50)]
    got = vd.d_b(record, 'A', 'B', 'ownership', control=control)
    assert got['no_match'] == {'g': 1}


# ---- round 5 (amendment 6): families, whole definitions, exclusions

FAMILY_GAME = """
role(a)
role(b)
legal(P,rest) :- true(control(P))
legal(P,dig(X)) :- true(control(P)) & spot(X)
legal(P,fly(X,Y)) :- true(control(P)) & spot(X) & spot(Y)
moved(P) :- does(P,rest)
moved(P) :- does(P,dig(X))
moved(Q) :- does(Q,fly(X,Y))
next(gold(P)) :- does(P,dig(X)) & spot(X)
next(tired(P)) :- does(P,fly(X,Y))
spot(1)
spot(2)
"""


def test_families_ignore_the_action_term_and_variable_names():
    nodes = _nodes(FAMILY_GAME)
    fam = v2.action_families(nodes)
    # the three `moved` statements are one rule for different actions,
    # whatever the action's arity and the variables' names
    assert {fam.get('moved#5'), fam.get('moved#6'),
            fam.get('moved#7')} == {fam['moved#5']}
    assert fam['moved#5'][0].startswith(v2.FAMILY)
    # different bodies are not the same rule
    assert 'gold#8' not in fam and 'tired#9' not in fam


def test_family_is_its_own_group_and_needs_the_rule():
    nodes = _nodes(FAMILY_GAME)
    on = v2.identify(nodes, seed=0, keyed=True, overlap=False,
                     consumer=True, tie_keys='structure', secondary=True,
                     majority='alone', round5=True)
    groups = [set(g) for g in on.rule_level]
    family = {'moved#5', 'moved#6', 'moved#7'}
    assert any(family <= g for g in groups)
    off = v2.identify(nodes, seed=0, keyed=True, overlap=False,
                      consumer=True, tie_keys='structure', secondary=True,
                      majority='alone')
    assert not any(family <= set(g) for g in off.rule_level)  # mutation


def test_definitions_end_whole():
    nodes = ['h1', 'h2', 'h3', 'x', 'y', 'z', 'w']

    class N(object):
        def __init__(self, i, head, kind='derived'):
            self.node_id, self.head_predicate, self.head_kind = i, head, kind
    fake = [N('h1', 'h'), N('h2', 'h'), N('h3', 'h'), N('x', 'x'),
            N('y', 'y'), N('z', 'z', 'fluent_write'),
            N('w', 'z', 'fluent_write')]
    texts = {n: 't' + n for n in nodes}
    groups = [{'h1', 'h2', 'x'}, {'h3', 'y'}, {'z'}, {'w'}]
    got = v2.definitions_whole(groups, fake, set(), _graph({}, nodes),
                               texts)
    got = sorted(sorted(g) for g in got)
    assert ['h1', 'h2', 'h3', 'x'] in got and ['y'] in got
    # next(...) statements (fluent_write) are not merged by head
    assert ['w'] in got and ['z'] in got


def test_exclusion_mentions_do_not_set_the_subject():
    nodes = _nodes("""
role(a)
legal(P,buy(x)) :- true(c(P))
legal(P,buy(y)) :- true(c(P))
next(n(P)) :- does(P,buy(G)) & distinct(G,x)
next(m(P)) :- does(P,buy(G)) & ~same(G,y)
next(k(P)) :- does(P,buy(x))
same(y,y)
""")
    with_rule = v2.rule_keys(nodes, exclusions=True)
    without = v2.rule_keys(nodes)
    assert with_rule['n#3'] == ('buy', None)
    assert with_rule['m#4'] == ('buy', None)
    assert with_rule['k#5'] == ('buy', 'x')
    assert without['n#3'] == ('buy', 'x')      # mutation: the rule off
    assert without['m#4'] == ('buy', 'y')


@pytest.mark.parametrize('game', ['corridor', 'breakthrough5'])
@pytest.mark.parametrize('rewrite', ['scramble', 'reorder', 'permute'])
def test_round_five_survives_rename_reorder_permute(game, rewrite):
    from ggp.infix import parse_infix
    from lgref.bench import experiments as ex
    from lgref.bench import rewrites
    forms = parse_infix(open(catalog.game_path(game)).read())
    nodes = normalize(forms)
    new_forms, provenance = rewrites.rewrite(rewrite, forms, seed=0)
    new_nodes = normalize(new_forms)
    together = v2.co_assignment(nodes, seed=0)
    new_together = v2.co_assignment(new_nodes, seed=0)
    before = methods.lgref_v22_r5(nodes, together=together)
    after = methods.lgref_v22_r5(new_nodes, together=new_together)
    ref = ex._with_singletons({i: {('g', x) for x in gs} for i, gs in
                               enumerate(before.membership()[n.node_id]
                                         for n in nodes)})
    proj = ex._with_singletons(ex.project(after, provenance, len(nodes)))
    assert ex._partition(proj) == ex._partition(ref)


def test_fact_headings_list_groups_updating_one_fact():
    nodes = _nodes(FAMILY_GAME)
    ids = {n.node_id for n in nodes}
    groups = [{'moved#5', 'legal#2'}, {'moved#6', 'gold#8', 'legal#3'},
              {'moved#7', 'tired#9', 'legal#4'}, ids - {
                  'moved#5', 'legal#2', 'moved#6', 'gold#8', 'legal#3',
                  'moved#7', 'tired#9', 'legal#4'}]
    assert v2.fact_headings(nodes, groups) == {'moved': [0, 1, 2]}
    groups = [{'moved#5', 'moved#6', 'moved#7'}, ids - {
        'moved#5', 'moved#6', 'moved#7'}]
    assert v2.fact_headings(nodes, groups) == {}


def test_action_linked_predicates_keep_the_action_rules():
    nodes = _nodes(FAMILY_GAME + """
dir(1,2)
dir(2,1)
near(X,Y) :- dir(X,Y)
busy(P) :- moved(P)
""")
    linked = v2.action_linked(nodes)
    assert 'moved' in linked              # reads does directly
    assert 'busy' in linked               # calls an action-only helper
    assert 'dir' not in linked and 'near' not in linked and \
        'spot' not in linked
    ids = [n.node_id for n in nodes]
    moved = [i for i in ids if i.startswith('moved#')]
    dirs = [i for i in ids if i.startswith('dir#')]
    rest = [i for i in ids if i not in moved + dirs]
    groups = [{moved[0], dirs[0]}, {moved[1], moved[2], dirs[1]},
              set(rest)]
    texts = v2.structural_keys(nodes)
    g = _graph({}, ids)
    pure = v2.definitions_whole(groups, nodes, set(), g, texts,
                                pure_only=True)
    every = v2.definitions_whole(groups, nodes, set(), g, texts)
    # pure helpers (dir) end whole; action-linked `moved` stays split
    assert any(set(dirs) <= set(x) for x in pure)
    assert not any(set(moved) <= set(x) for x in pure)
    # mutation: without pure_only, `moved` is merged too
    assert any(set(moved) <= set(x) for x in every)


# ---- round 6 (amendment 9)

R6_GAME = """
role(a)
role(b)
legal(P,move(ox,X)) :- true(control(P)) & reach(ox,X) & step(X)
legal(P,move(cat,X)) :- true(control(P)) & reach(cat,X) & step(X)
next(at(P,X)) :- does(P,move(Q,X))
reach(ox,X) :- spot(X)
reach(cat,X) :- spot(X) & near(X)
step(X) :- spot(X)
near(X) :- spot(X)
spot(1)
spot(2)
"""


def test_subject_parts_split_a_per_subject_helper():
    nodes = _nodes(R6_GAME)
    parts = v2.subject_parts(nodes)
    assert parts['reach#5'][:2] == ('reach', 'ox')
    assert parts['reach#6'][:2] == ('reach', 'cat')
    assert 'step#7' not in parts and 'spot#9' not in parts
    keys = v2.rule_keys(nodes, exclusions=True, parts=True)
    assert keys['reach#5'] == ('move', 'ox')
    assert keys['reach#6'] == ('move', 'cat')
    off = v2.rule_keys(nodes, exclusions=True)       # mutation: parts off
    assert 'reach#5' not in off and 'reach#6' not in off


def test_round_six_places_parts_and_strays_with_their_users():
    nodes = _nodes(R6_GAME)
    together = v2.co_assignment(nodes, seed=0)
    on = methods.lgref_v22_r6(nodes, together=together)
    where = {s: k for k, g in enumerate(on.groups) for s in g}
    assert where['reach#5'] == where['legal#2']        # ox's part
    assert where['reach#6'] == where['legal#3']        # cat's part
    assert all(len(g) > 1 for g in on.groups)
    off = methods.lgref_v22_r5b(nodes, together=together)
    w = {s: k for k, g in enumerate(off.groups) for s in g}
    assert w['reach#5'] == w['reach#6']                # mutation: kept whole


def test_helper_goes_with_its_main_user_and_strays_follow():
    class N(object):
        def __init__(self, i, head, kind='derived', body=()):
            self.node_id, self.head_predicate, self.head_kind = i, head, kind
            self.body_predicates = set(body)
            self.actions_read = set()
            self.raw = ('h',)
            self.kind = 'fact'
            self.action_type = None
            self.action_subjects = set()
    fake = [N('ks#1', 'ks', body={'adj'}), N('ks#2', 'ks', body={'adj'}),
            N('adj#3', 'adj', kind='fact'),
            N('lk#4', 'legal', kind='legal', body={'ks'}),
            N('lq#5', 'legal', kind='legal', body={'ks'}),
            N('lb#6', 'legal', kind='legal', body={'ks'}),
            N('x#7', 'x', kind='fact'), N('y#8', 'y', kind='fact')]
    groups = [{'ks#1', 'ks#2', 'adj#3', 'lb#6', 'y#8'},
              {'lk#4', 'lq#5', 'x#7'}]
    import unittest.mock as mock
    keys = {'lk#4': ('move', 'k'), 'lq#5': ('move', 'q'),
            'lb#6': ('move', 'b')}
    with mock.patch.object(v2, 'rule_keys', lambda *a, **k: keys), \
            mock.patch.object(v2, 'subject_parts', lambda n: {}), \
            mock.patch.object(v2, 'action_linked', lambda n: set()):
        got = v2.definitions_whole(groups, fake, set(),
                                   _graph({}, [n.node_id for n in fake]),
                                   {n.node_id: n.node_id for n in fake},
                                   pure_only=True, round6=True)
        off = v2.definitions_whole(groups, fake, set(),
                                   _graph({}, [n.node_id for n in fake]),
                                   {n.node_id: n.node_id for n in fake},
                                   pure_only=True)
    got = {s: k for k, g in enumerate(got) for s in g}
    # ks has keyed users in both groups: 2 keys (k, q) beat 1 (b)
    assert got['ks#1'] == got['ks#2'] == got['lk#4']
    off = {s: k for k, g in enumerate(off) for s in g}
    assert off['ks#1'] == off['lb#6']                  # mutation
    # (a'): a plain helper left alone joins the group of its callers
    strays = v2._strays([{'adj#3'}, {'ks#1', 'ks#2'}, {'x#7', 'y#8'}],
                        fake, set(), set())
    assert sorted(sorted(g) for g in strays) == [
        ['adj#3', 'ks#1', 'ks#2'], ['x#7', 'y#8']]
    assert sorted(sorted(g) for g in v2._strays(
        [{'x#7'}, {'y#8', 'adj#3'}], fake, set(), set())) == [
        ['adj#3', 'y#8'], ['x#7']]                     # no callers: stays


@pytest.mark.parametrize('rewrite', ['scramble', 'reorder', 'permute'])
def test_round_six_survives_rename_reorder_permute_on_homestead(
        rewrite, homestead_together):
    from ggp.infix import parse_infix
    from lgref.bench import experiments as ex
    from lgref.bench import rewrites
    nodes, together = homestead_together
    forms = parse_infix(open(catalog.game_path('homestead')).read())
    new_forms, provenance = rewrites.rewrite(rewrite, forms, seed=0)
    new_nodes = normalize(new_forms)
    before = methods.lgref_v22_r6(nodes, together=together)
    after = methods.lgref_v22_r6(new_nodes, seed=0)
    ref = ex._with_singletons({i: {('g', x) for x in gs} for i, gs in
                               enumerate(before.membership()[n.node_id]
                                         for n in nodes)})
    proj = ex._with_singletons(ex.project(after, provenance, len(nodes)))
    # consensus can differ under a rewrite; the round-6 rules must not
    # add differences: the agreement equals round 5b's on the same pair
    base_before = methods.lgref_v22_r5b(nodes, together=together)
    base_after = methods.lgref_v22_r5b(new_nodes, seed=0)
    ref5 = ex._with_singletons({i: {('g', x) for x in gs} for i, gs in
                                enumerate(base_before.membership()[
                                    n.node_id] for n in nodes)})
    proj5 = ex._with_singletons(ex.project(base_after, provenance,
                                           len(nodes)))
    if ex._partition(proj5) == ex._partition(ref5):
        assert ex._partition(proj) == ex._partition(ref)


def test_round_seven_moves_only_on_a_clear_majority():
    keys = {'u1': ('move', 'a'), 'u2': ('move', 'b'), 'u3': ('move', 'c')}
    callers = {'h1': {'u1', 'u2', 'u3'}}
    defs = {('h', None): {'h1'}}
    groups = [{'h1', 'x', 'y'}, {'u1', 'u2', 'p'}, {'u3', 'q'}]
    got = v2._to_main_user([set(g) for g in groups], defs, keys, callers)
    assert sorted(sorted(g) for g in got) == [
        ['h1', 'p', 'u1', 'u2'], ['q', 'u3'], ['x', 'y']]
    tie = [{'h1', 'x', 'y'}, {'u1', 'p'}, {'u2', 'q'}]
    assert sorted(sorted(g) for g in v2._to_main_user(
        [set(g) for g in tie], defs, keys, callers)) == sorted(
        sorted(g) for g in tie)                        # no clear majority
    lone = [{'h1', 'x'}, {'u1', 'u2', 'p'}, {'u3', 'q'}]
    assert sorted(sorted(g) for g in v2._to_main_user(
        [set(g) for g in lone], defs, keys, callers)) == sorted(
        sorted(g) for g in lone)                       # would leave x alone
    with_user = [{'h1', 'u3'}, {'u1', 'u2', 'p'}]
    assert sorted(sorted(g) for g in v2._to_main_user(
        [set(g) for g in with_user], defs, keys, callers)) == sorted(
        sorted(g) for g in with_user)                  # already with a user


# ---- the development games

def _pool(grouping):
    """The ablation pool part of a V2.2 grouping, as a plain object
    `_fingerprint` reads."""
    class Pool(object):
        pass
    pool = Pool()
    pool.candidates = grouping.candidates[:grouping.info['n_pool']]
    pool.contexts = grouping.contexts[:grouping.info['n_pool_contexts']]
    return pool


@pytest.fixture(scope='module')
def dev_runs():
    out = {}
    for game in DEV:
        nodes = load(catalog.game_path(game))
        together = v2.co_assignment(nodes, seed=0)
        out[game] = (nodes, methods.lgref_v2(nodes, together=together),
                     methods.lgref_v22(nodes, together=together))
    return out


def test_pool_candidates_and_contexts_are_v20s(dev_runs):
    for game, (_nodes_, old, new) in dev_runs.items():
        assert _fingerprint(old) == _fingerprint(_pool(new)), game


def test_displayed_groups_are_the_extra_candidates(dev_runs):
    for game, (_nodes_, _old, new) in dev_runs.items():
        extra = new.candidates[new.info['n_pool']:]
        setup = frozenset(new.info['setup'])
        shown = sorted(sorted(g) for g in new.groups if g != setup)
        assert sorted(sorted(c.core) for c in extra) == shown, game
        assert all(c.level == 'display' and not c.shared for c in extra)
        assert {c.context for c in extra} == {len(new.contexts) - 1}
        assert sorted(sorted(c) for c, _s in new.contexts[-1]) == sorted(
            sorted(g) for g in new.groups)


def test_every_statement_in_exactly_one_group_on_development_games(
        dev_runs):
    for game, (nodes, _old, new) in dev_runs.items():
        member = new.membership()
        assert all(len(member[n.node_id]) == 1 for n in nodes), game
        setup = set(new.info['setup'])
        assert (not setup) or frozenset(setup) in set(new.groups), game


def test_keyed_statements_group_by_key(dev_runs):
    """Round 3 plus (iii) (V2.2's name before the freeze): every key of
    2+ statements outside the setup group is inside exactly one displayed
    group. Round 6, the frozen V2.2, splits per-subject helpers apart
    (amendment 9), so this holds for the earlier round only."""
    for game, (nodes, _old, _new) in dev_runs.items():
        new = methods.lgref_v22_maj_alone(nodes)
        keys = v2.rule_keys(nodes)
        setup = set(new.info['setup'])
        by_key = {}
        for n, k in keys.items():
            if n not in setup:
                by_key.setdefault(k, set()).add(n)
        for k, members in by_key.items():
            if len(members) < 2:
                continue
            holders = [g for g in new.groups if members <= g]
            assert len(holders) == 1, (game, k)


def test_note_changes_nothing_else(dev_runs):
    """The note is display only: without it, the groups, candidates,
    contexts and interventions are the same."""
    from lgref.bench import interventions as iv
    for game in ('nim', 'tictactoe'):
        nodes, _old, new = dev_runs[game]
        bare = methods.CandidateGrouping(
            'x', new.groups, new.node_ids, new.candidates, new.contexts,
            info=dict((k, v) for k, v in new.info.items()
                      if k not in ('also_used_by', 'fact_headings')))
        for procedure in iv.PROCEDURES:
            a = [(i.group, i.text) for i in iv.build(nodes, new, procedure)]
            b = [(i.group, i.text) for i in iv.build(nodes, bare,
                                                     procedure)]
            assert a == b
        assert bare.membership() == new.membership()


def test_withdrawn_draft_kept_for_its_runs(dev_runs):
    for game, (nodes, old, new) in dev_runs.items():
        first = methods.lgref_v22_f1(nodes)
        assert _fingerprint(first) == _fingerprint(old), game
        member = first.membership()
        assert all(member[n.node_id] for n in nodes), game


def test_frozen_v22_is_round_six(homestead_together, dev_runs):
    """The freeze (2026-12-07): `lgref_v22` is round 6 under V2.2's own
    name, on every development game, homestead included; the earlier
    rounds keep their own names."""
    nodes, together = homestead_together
    pairs = [(nodes, together)] + [
        (n, v2.co_assignment(n, seed=0)) for n, _o, _x in dev_runs.values()]
    for nodes, together in pairs:
        a = methods.lgref_v22(nodes, together=together)
        b = methods.lgref_v22_r6(nodes, together=together)
        assert sorted(map(sorted, a.groups)) == sorted(map(sorted, b.groups))
        assert [(c.core, c.shared, c.level) for c in a.candidates] == [
            (c.core, c.shared, c.level) for c in b.candidates]
        assert a.method == 'lgref_v22' and b.method == 'lgref_v22_r6'
    for name in ('lgref_v22_f1', 'lgref_v22_i1', 'lgref_v22_i2',
                 'lgref_v22_r3', 'lgref_v22_maj_all', 'lgref_v22_maj_alone',
                 'lgref_v22_r5', 'lgref_v22_r5b', 'lgref_v22_r6',
                 'lgref_v22_r7'):
        assert name in methods.V2_METHODS, name


def test_null_for_v22_permutes_v22():
    nodes = load(catalog.game_path('nim'))
    ref = methods.lgref_v22(nodes, seed=0)
    null = methods.random_matched_v22(nodes, seed=3, reference=ref)
    assert sorted(len(g) for g in null.groups) == sorted(
        len(g) for g in ref.groups)
    assert len(null.candidates) == len(ref.candidates)
    ident = methods.random_matched_v2(nodes, seed=3, reference=ref)
    assert sorted(map(sorted, ident.groups)) == sorted(
        map(sorted, null.groups))
