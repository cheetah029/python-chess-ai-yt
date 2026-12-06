"""LGREF V2.2 (#499): C12, the rule keys, and C11', the completion that
never fuses groups (docs/paper-a/lgref-v22-declaration.md).

Hand-built cases whose answer is known; the invariants (I1: every
statement in at least one group; no two groups of 2+ ever merge; a
fragment never joins a fragment while a group of 2+ is available);
order independence; and the certificate's premise on the development
games: V2.2's candidates and contexts are V2.0's.
"""

import itertools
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


# ---- the development games --------------------------------------------------

@pytest.fixture(scope='module')
def dev_runs():
    out = {}
    for game in DEV:
        nodes = load(catalog.game_path(game))
        together = v2.co_assignment(nodes, seed=0)
        out[game] = (nodes, methods.lgref_v2(nodes, together=together),
                     methods.lgref_v22(nodes, together=together))
    return out


def test_candidates_and_contexts_are_v20s(dev_runs):
    for game, (_nodes_, old, new) in dev_runs.items():
        assert _fingerprint(old) == _fingerprint(new), game


def test_every_statement_in_a_group_on_development_games(dev_runs):
    for game, (nodes, _old, new) in dev_runs.items():
        member = new.membership()
        assert all(member[n.node_id] for n in nodes), game       # I1
        setup = set(new.info['setup'])
        assert (not setup) or frozenset(setup) in set(new.groups), game


def test_only_ties_share_on_development_games(dev_runs):
    for game, (nodes, _old, new) in dev_runs.items():
        member = new.membership()
        multi = sorted(n.node_id for n in nodes
                       if len(member[n.node_id]) > 1)
        assert multi == sorted(new.info['attach_shared']), game


def test_keyed_statements_group_by_key(dev_runs):
    """Every keyed statement outside the setup group is in the group of
    its key (and in no other unless it is a tie-shared fragment)."""
    for game, (nodes, _old, new) in dev_runs.items():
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
