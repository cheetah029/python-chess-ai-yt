"""LGREF V2.1 (#453): C11, the completion of the rule level
(docs/paper-a/lgref-v21-declaration.md).

Hand-built cases whose answer is known, the two invariants (I1: every
statement in exactly one group; I2: a one-statement group only when no
merge is available), order independence, and the certificate's premise
on the development games: V2.1's candidates and contexts are V2.0's.
"""

import itertools
import random

import networkx as nx
import pytest

from lgref.bench import catalog, methods
from lgref.bench import v2_review as vr
from lgref.identify import v2
from lgref.identify.clauses import load

#: V2.1 was certified on the development set of its freeze (#491).
DEV = catalog.FROZEN_DEV
R = v2.CONSENSUS_RUNS


def _together(pairs):
    return {frozenset(p): count for p, count in pairs.items()}


def _graph(edges, nodes):
    g = nx.Graph()
    g.add_nodes_from(nodes)
    for (a, b), w in edges.items():
        g.add_edge(a, b, weight=w)
    return g


def _complete(rule_level, setup, nodes, together=None, edges=None):
    groups, ties, bridges = v2.complete(rule_level, setup, nodes,
                                        _together(together or {}),
                                        _graph(edges or {}, nodes))
    assert bridges <= ties
    return sorted(sorted(g) for g in groups), (ties, bridges)


# ---- hand-built cases -------------------------------------------------------

def test_fragment_joins_the_group_it_was_most_often_with():
    nodes = ['a', 'b', 'c', 'd', 'f']
    groups, ties = _complete([{'a', 'b'}, {'c', 'd'}, {'f'}], set(), nodes,
                             together={('f', 'a'): 4, ('f', 'b'): 4,
                                       ('f', 'c'): 12})
    # mean share with {a, b} is 4/16, with {c, d} it is 6/16
    assert groups == [['a', 'b'], ['c', 'd', 'f']] and ties[0] == 0


def test_share_comes_before_edge_weight():
    nodes = ['a', 'b', 'c', 'd', 'f']
    groups, _ = _complete([{'a', 'b'}, {'c', 'd'}, {'f'}], set(), nodes,
                          together={('f', 'a'): 1},
                          edges={('f', 'c'): 9.0, ('f', 'd'): 9.0})
    assert groups == [['a', 'b', 'f'], ['c', 'd']]


def test_edge_weight_decides_a_share_tie():
    nodes = ['a', 'b', 'c', 'd', 'f']
    groups, ties = _complete([{'a', 'b'}, {'c', 'd'}, {'f'}], set(), nodes,
                             together={('f', 'a'): 8, ('f', 'c'): 8},
                             edges={('f', 'c'): 1.0})
    assert groups == [['a', 'b'], ['c', 'd', 'f']] and ties[0] == 0


def test_never_placed_statement_joins_by_edge_weight():
    """A generic board update: share 0 with everything (held out of every
    consensus run), but edges to the groups it serves."""
    nodes = ['a', 'b', 'c', 'd', 'gen']
    groups, _ = _complete([{'a', 'b'}, {'c', 'd'}], set(), nodes,
                          edges={('gen', 'a'): 1.0, ('gen', 'c'): 2.0})
    assert groups == [['a', 'b'], ['c', 'd', 'gen']]


def test_statement_in_no_group_is_placed():
    nodes = ['a', 'b', 'loose']
    groups, _ = _complete([{'a', 'b'}], set(), nodes,
                          together={('loose', 'b'): 3})
    assert groups == [['a', 'b', 'loose']]


def test_isolated_statement_stays_alone():
    """No share and no edge with anything: no merge is available, and the
    statement is still shown, as a group of its own (I1)."""
    nodes = ['a', 'b', 'iso']
    groups, _ = _complete([{'a', 'b'}], set(), nodes)
    assert groups == [['a', 'b'], ['iso']]


def test_setup_group_is_untouched_and_never_a_target():
    nodes = ['i1', 'i2', 'a', 'b', 'f']
    groups, _ = _complete([{'i1', 'i2'}, {'a', 'b'}, {'f'}], {'i1', 'i2'},
                          nodes, together={('f', 'i1'): 16})
    assert ['i1', 'i2'] in groups and ['f'] in groups


def test_a_tie_joins_every_tied_unit():
    nodes = ['a', 'b', 'c', 'd', 'f']
    groups, ties = _complete([{'a', 'b'}, {'c', 'd'}, {'f'}], set(), nodes,
                             together={('f', 'a'): 8, ('f', 'c'): 8})
    assert groups == [['a', 'b', 'c', 'd', 'f']] and ties == (1, 1)


def test_a_tie_between_fragments_is_not_a_bridge():
    nodes = ['a', 'b', 'f', 't', 'u']
    groups, ties = _complete([{'a', 'b'}, {'f'}, {'t'}, {'u'}], set(), nodes,
                             edges={('f', 't'): 1.0, ('f', 'u'): 1.0})
    assert groups == [['a', 'b'], ['f', 't', 'u']] and ties == (1, 0)


def test_groups_of_two_never_start_a_join():
    nodes = ['a', 'b', 'c', 'd']
    groups, _ = _complete([{'a', 'b'}, {'c', 'd'}], set(), nodes,
                          together={('a', 'c'): 16, ('b', 'd'): 16})
    assert groups == [['a', 'b'], ['c', 'd']]


def test_fragments_pair_up_and_chain():
    """f's best is t, t's best is the group: all decided at once, so all
    three end together; two fragments that pick each other pair up."""
    nodes = ['a', 'b', 'f', 't', 'p', 'q']
    groups, _ = _complete([{'a', 'b'}, {'f'}, {'t'}, {'p'}, {'q'}], set(),
                          nodes,
                          together={('f', 't'): 10, ('t', 'a'): 12,
                                    ('t', 'b'): 12, ('f', 'a'): 1,
                                    ('p', 'q'): 5})
    assert groups == [['a', 'b', 'f', 't'], ['p', 'q']]


def test_no_completion_without_fragments():
    nodes = ['a', 'b', 'c', 'd']
    groups, ties = _complete([{'a', 'b'}, {'c', 'd'}], set(), nodes,
                             together={('a', 'c'): 16})
    assert groups == [['a', 'b'], ['c', 'd']] and ties[0] == 0


# ---- invariants on random hand-built inputs ---------------------------------

def _check_invariants(groups, setup, nodes, together, g):
    seen = [n for grp in groups for n in grp]
    assert sorted(seen) == sorted(nodes)                     # I1
    for grp in groups:
        if len(grp) == 1 and set(grp) != set(setup):
            (s,) = grp
            for other in nodes:
                if other == s or other in setup:
                    continue
                assert v2.affinity({s}, {other}, together, g) == (0.0, 0.0)


def _random_case(rng):
    n = rng.randint(2, 12)
    nodes = ['s{}'.format(i) for i in range(n)]
    order = list(nodes)
    rng.shuffle(order)
    setup = set(order[:rng.randint(0, 2)])
    rest = order[len(setup):]
    level, i = [], 0
    while i < len(rest):
        size = rng.randint(1, 3)
        if rng.random() < 0.8:
            level.append(set(rest[i:i + size]))
        i += size                       # the rest are in no group
    if setup:
        level.append(set(setup))
    together = {frozenset(p): rng.choice([0, 0, 0, 1, 8, 16])
                for p in itertools.combinations(nodes, 2)}
    edges = {p: rng.choice([0, 0, 0.5, 1.0])
             for p in itertools.combinations(nodes, 2)}
    g = _graph({p: w for p, w in edges.items() if w}, nodes)
    return level, setup, nodes, together, g


@pytest.mark.parametrize('case', range(300))
def test_invariants_on_random_cases(case):
    rng = random.Random(case)
    level, setup, nodes, together, g = _random_case(rng)
    groups, _, _ = v2.complete(level, setup, nodes, together, g)
    _check_invariants(groups, setup, nodes, together, g)
    # order independence: shuffled inputs give the same groups
    shuffled_level = list(level)
    rng.shuffle(shuffled_level)
    shuffled_nodes = list(nodes)
    rng.shuffle(shuffled_nodes)
    again, _, _ = v2.complete(shuffled_level, setup, shuffled_nodes,
                              together, g)
    assert sorted(sorted(x) for x in again) == \
        sorted(sorted(x) for x in groups)
    # every non-setup group of the input lies inside one output group
    for grp in level:
        if grp != setup:
            assert any(grp <= set(out) for out in groups)


# ---- the development games -------------------------------------------------

@pytest.fixture(scope='module')
def dev_pairs():
    out = {}
    for game in DEV:
        nodes = load(catalog.game_path(game))
        out[game] = (nodes, methods.lgref_v2(nodes),
                     methods.lgref_v21(nodes))
    return out


def test_candidates_and_contexts_are_v20s(dev_pairs):
    """The CONFINED premise: C11 changes only the rule level."""
    for game, (_nodes, old, new) in dev_pairs.items():
        assert [(c.core, c.shared, c.level, c.context)
                for c in old.candidates] == \
            [(c.core, c.shared, c.level, c.context)
             for c in new.candidates], game
        assert old.contexts == new.contexts, game
        assert old.info['shared_apart'] == new.info['shared_apart'], game
        assert old.info['setup'] == new.info['setup'], game
        assert new.info['rule_level_v20'] == \
            [sorted(g) for g in old.groups], game


def test_invariants_on_development_games(dev_pairs):
    for game, (nodes, _old, new) in dev_pairs.items():
        result = v2.identify(nodes, completion=True)
        g = v2._cluster.weighted_graph(v2.ClauseGraph(nodes), v2.WEIGHTS)
        _check_invariants(result.rule_level, result.setup,
                          [n.node_id for n in nodes], result.together, g)
        groups, free, shared = vr.canon(new)
        assert free == [], game
        grouped = {i for grp in groups for i in grp}
        assert all(s in grouped for s in shared), game


def test_completion_only_joins_v20_groups(dev_pairs):
    """Every V2.0 group (setup included) lies inside one V2.1 group: C11
    never splits."""
    for game, (_nodes, old, new) in dev_pairs.items():
        for grp in old.groups:
            assert any(set(grp) <= set(out) for out in new.groups), game


def test_v20_unchanged_by_default(dev_pairs):
    for game, (nodes, old, _new) in dev_pairs.items():
        result = v2.identify(nodes)
        assert result.rule_level == result.rule_level_v20, game
        assert sorted(map(sorted, result.rule_level)) == \
            sorted(map(sorted, old.groups)), game
        assert result.completion_ties == result.completion_bridges == 0
        assert 'rule_level_v20' not in old.info
        assert old.method == 'lgref_v2'


def test_null_for_v21_permutes_v21():
    nodes = load(catalog.game_path('nim'))
    new = methods.lgref_v21(nodes)
    null = methods.random_matched_v21(nodes, seed=3)
    assert null.method == 'random_matched_v21'
    assert sorted(len(g) for g in null.groups) == \
        sorted(len(g) for g in new.groups)
    assert methods.random_matched_v2(nodes, seed=3).method == \
        'random_matched_v2'


def test_review_studies_for_v21_are_blind_and_new():
    one = methods.Grouping('x', [{'a#0', 'b#1'}], ['a#0', 'b#1', 'c#2'])
    two = methods.Grouping('x', [{'a#0', 'b#1', 'c#2'}],
                           ['a#0', 'b#1', 'c#2'])
    for study, names in (('v21_v2', {'lgref_v21', 'lgref_v2'}),
                         ('v21_v1', {'lgref_v21', 'lgref'})):
        text, key = vr.build(study, 'nim', one, two)
        assert {key['A'], key['B']} == names
        assert 'v2' not in text.lower() and 'lgref' not in text.lower()
        # its own folders: V2.0's published packets are never overwritten
        assert vr.folder(study, 'nim') != vr.folder('v2_v1', 'nim')


# ---- amendment 1: the edge weight alone -------------------------------------

def _complete_w(rule_level, setup, nodes, together=None, edges=None):
    groups, ties, bridges = v2.complete(
        rule_level, setup, nodes, _together(together or {}),
        _graph(edges or {}, nodes), affinity_of=v2.affinity_weight)
    return sorted(sorted(g) for g in groups), (ties, bridges)


def test_a1_ignores_the_share():
    nodes = ['a', 'b', 'c', 'd', 'f']
    groups, _ = _complete_w([{'a', 'b'}, {'c', 'd'}, {'f'}], set(), nodes,
                            together={('f', 'a'): 16, ('f', 'b'): 16},
                            edges={('f', 'c'): 0.5})
    assert groups == [['a', 'b'], ['c', 'd', 'f']]


def test_a1_share_only_is_no_merge():
    """With the share unread, a fragment with no edge has no merge
    available, whatever the runs said."""
    nodes = ['a', 'b', 'f']
    groups, _ = _complete_w([{'a', 'b'}, {'f'}], set(), nodes,
                            together={('f', 'a'): 16})
    assert groups == [['a', 'b'], ['f']]


def test_a1_average_linkage_and_ties():
    nodes = ['a', 'b', 'c', 'd', 'f']
    # mean weight 2/2 = 1.0 with {a, b} against 1.5/2 with {c, d}
    groups, ties = _complete_w([{'a', 'b'}, {'c', 'd'}, {'f'}], set(), nodes,
                               edges={('f', 'a'): 2.0, ('f', 'c'): 1.5})
    assert groups == [['a', 'b', 'f'], ['c', 'd']] and ties == (0, 0)
    groups, ties = _complete_w([{'a', 'b'}, {'c', 'd'}, {'f'}], set(), nodes,
                               edges={('f', 'a'): 2.0, ('f', 'c'): 2.0})
    assert groups == [['a', 'b', 'c', 'd', 'f']] and ties == (1, 1)


def _check_invariants_w(groups, setup, nodes, g):
    assert sorted(n for grp in groups for n in grp) == sorted(nodes)
    for grp in groups:
        if len(grp) == 1 and set(grp) != set(setup):
            (s,) = grp
            for other in nodes:
                if other != s and other not in setup:
                    assert not g.has_edge(s, other) or \
                        g[s][other]['weight'] == 0


@pytest.mark.parametrize('case', range(200))
def test_a1_invariants_and_order_on_random_cases(case):
    rng = random.Random(1000 + case)
    level, setup, nodes, together, g = _random_case(rng)
    groups, _, _ = v2.complete(level, setup, nodes, together, g,
                               affinity_of=v2.affinity_weight)
    _check_invariants_w(groups, setup, nodes, g)
    # the share is not read: any other co-assignment gives the same
    other = {p: rng.choice([0, 16]) for p in together}
    again, _, _ = v2.complete(list(reversed(level)), setup,
                              list(reversed(nodes)), other, g,
                              affinity_of=v2.affinity_weight)
    assert sorted(sorted(x) for x in again) == \
        sorted(sorted(x) for x in groups)


def test_a1_on_development_games(dev_pairs):
    for game, (nodes, old, _first) in dev_pairs.items():
        new = methods.lgref_v21_a1(nodes)
        assert new.method == 'lgref_v21_a1'
        assert [(c.core, c.shared, c.level, c.context)
                for c in old.candidates] == \
            [(c.core, c.shared, c.level, c.context)
             for c in new.candidates], game
        assert old.contexts == new.contexts, game
        assert vr.canon(new)[1] == [], game
        g = v2._cluster.weighted_graph(v2.ClauseGraph(nodes), v2.WEIGHTS)
        _check_invariants_w([set(x) for x in new.groups],
                            set(new.info['setup']),
                            [n.node_id for n in nodes], g)
        for grp in old.groups:
            assert any(set(grp) <= set(out) for out in new.groups), game


# ---- the V2.1 retry: no C9 split, edge-weight completion --------------------

def test_retry_without_token_split_keeps_communities_whole(dev_pairs):
    for game, (nodes, old, _first) in dev_pairs.items():
        new = methods.lgref_v21_ra(nodes)
        assert new.method == 'lgref_v21_ra'
        setup = set(new.info['setup'])
        for core in new.info['communities']:
            rest = set(core) - setup
            if rest:
                assert any(rest <= set(g) for g in new.groups), game
        assert [(c.core, c.shared, c.level, c.context)
                for c in old.candidates] == \
            [(c.core, c.shared, c.level, c.context)
             for c in new.candidates], game
        assert old.contexts == new.contexts, game
        assert vr.canon(new)[1] == [], game
        g = v2._cluster.weighted_graph(v2.ClauseGraph(nodes), v2.WEIGHTS)
        _check_invariants_w([set(x) for x in new.groups], setup,
                            [n.node_id for n in nodes], g)
        assert setup in [set(x) for x in new.groups] or not setup


def test_token_split_off_by_hand():
    """identify(token_split=False) shows a community whole where C9 would
    split it by token."""
    nodes = load(catalog.game_path('nim'))
    split = v2.identify(nodes)
    whole = v2.identify(nodes, token_split=False)
    assert len(whole.rule_level) <= len(split.rule_level)
    for core, _s in whole.communities:
        rest = core - whole.setup
        if rest:
            assert any(rest <= set(g) for g in whole.rule_level)
