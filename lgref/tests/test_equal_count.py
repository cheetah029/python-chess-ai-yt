"""The equal-group-count removal check (#551): hand-built merges with known
answers, the setup group, K1 pairwise and K2 smallest."""

import networkx as nx

from ggp.infix import parse_infix

from lgref.bench import equal_count as ec
from lgref.bench import methods
from lgref.identify import v2
from lgref.identify.clauses import normalize


def _graph(edges):
    g = nx.Graph()
    for x, y, w in edges:
        g.add_edge(x, y, weight=w)
    return g


KEYS = {s: s for s in 'abcdefgh'}


def _sets(groups):
    return sorted(sorted(x) for x in groups)


def test_the_heaviest_pair_is_merged_first():
    g = _graph([('a', 'b', 5.0), ('b', 'c', 1.0), ('c', 'd', 2.0)])
    groups = [{'a'}, {'b'}, {'c'}, {'d'}]
    assert _sets(ec.merge_down(groups, 3, g, KEYS)) == [['a', 'b'], ['c'], ['d']]
    assert _sets(ec.merge_down(groups, 2, g, KEYS)) == [['a', 'b'], ['c', 'd']]


def test_mean_weight_not_total_decides():
    # {a,b} to c: total 4 over 2 pairs = 2; d to e: total 3 over 1 pair = 3
    g = _graph([('a', 'c', 2.0), ('b', 'c', 2.0), ('d', 'e', 3.0)])
    groups = [{'a', 'b'}, {'c'}, {'d'}, {'e'}]
    assert _sets(ec.merge_down(groups, 3, g, KEYS)) == [['a', 'b'], ['c'], ['d', 'e']]


def test_a_mean_tie_goes_to_the_larger_total():
    # {a,b}-{c,d}: mean 2 (total 8); e-f: mean 2 (total 2)
    g = _graph([('a', 'c', 2.0), ('a', 'd', 2.0), ('b', 'c', 2.0),
                ('b', 'd', 2.0), ('e', 'f', 2.0)])
    groups = [{'a', 'b'}, {'c', 'd'}, {'e'}, {'f'}]
    assert _sets(ec.merge_down(groups, 3, g, KEYS)) == [
        ['a', 'b', 'c', 'd'], ['e'], ['f']]


def test_a_full_tie_is_broken_by_structure_not_names_or_order():
    text = ('p(1)\nq(2)\nr(X) :- p(X)\ns(X) :- q(X) & p(X)\n')
    nodes = normalize(parse_infix(text))
    keys = v2.structural_keys(nodes)
    ids = [n.node_id for n in nodes]
    g = _graph([])                       # no weight at all: every pair ties
    for n in ids:
        g.add_node(n)
    groups = [{i} for i in ids]
    first = ec.merge_down(groups, 3, g, keys)
    again = ec.merge_down(list(reversed(groups)), 3, g, keys)
    assert _sets(first) == _sets(again)
    # renamed predicates: same structure, same merge
    text2 = ('pp(1)\nqq(2)\nrr(X) :- pp(X)\nss(X) :- qq(X) & pp(X)\n')
    nodes2 = normalize(parse_infix(text2))
    keys2 = v2.structural_keys(nodes2)
    ids2 = [n.node_id for n in nodes2]
    for n in ids2:
        g.add_node(n)
    pos = {a: i for i, a in enumerate(ids)}
    pos2 = {a: i for i, a in enumerate(ids2)}
    m2 = ec.merge_down([{i} for i in ids2], 3, g, keys2)
    assert sorted(sorted(pos[s] for s in x) for x in first) == \
        sorted(sorted(pos2[s] for s in x) for x in m2)


def test_k_at_the_current_count_changes_nothing():
    g = _graph([('a', 'b', 5.0)])
    groups = [frozenset('a'), frozenset('b'), frozenset('c')]
    assert ec.merge_down(groups, 3, g, KEYS) == groups
    assert ec.merge_down(groups, 5, g, KEYS) == groups


def _toy():
    text = ('init(on)\nrole(r)\nlegal(r,go) :- true(on)\n'
            'next(on) :- does(r,go)\nnext(off) :- does(r,stop)\n'
            'legal(r,stop) :- true(off)\nterminal :- true(off)\n'
            'goal(r,100) :- true(off)\n')
    return normalize(parse_infix(text))


def test_the_setup_group_is_never_merged():
    nodes = _toy()
    ids = [n.node_id for n in nodes]
    setup = frozenset([ids[0]])
    grp = methods.Grouping('x', [setup] + [frozenset([i]) for i in ids[1:]],
                           ids, info={'setup': sorted(setup)})
    m = ec.merged_grouping(grp, nodes, 2)
    assert setup in m.groups
    assert len(ec.displayed(m)) == 2
    assert m.info['merged_from'] == len(ids) - 1
    assert sorted(s for x in m.groups for s in x) == sorted(ids)


def test_k1_pairwise_merges_only_the_finer():
    nodes = _toy()
    ids = [n.node_id for n in nodes]
    fine = methods.Grouping('fine', [frozenset([i]) for i in ids], ids)
    coarse = methods.Grouping('coarse', [frozenset(ids[:4]),
                                         frozenset(ids[4:])], ids)
    k, pair = ec.pairwise({'fine': fine, 'coarse': coarse}, 'fine',
                          'coarse', nodes)
    assert k == 2
    assert _sets(pair['coarse|fine'].groups) == _sets(coarse.groups)
    assert len(ec.displayed(pair['fine|coarse'])) == 2


def test_k2_smallest_brings_everyone_to_the_minimum():
    nodes = _toy()
    ids = [n.node_id for n in nodes]
    a = methods.Grouping('a', [frozenset([i]) for i in ids], ids)
    b = methods.Grouping('b', [frozenset(ids[:3]), frozenset(ids[3:6]),
                               frozenset(ids[6:])], ids)
    k, out = ec.smallest({'a': a, 'b': b}, nodes)
    assert k == 3
    assert all(len(ec.displayed(x)) == 3 for x in out.values())


def test_a_full_tie_merges_every_tied_pair():
    # #650: a-b and c-d tie on every key, so both merge at once, in any group order (before: the
    # first pair in list order merged alone)
    g = _graph([('a', 'b', 2.0), ('c', 'd', 2.0)])
    same = {s: 'k' for s in 'abcd'}
    groups = [{'a'}, {'b'}, {'c'}, {'d'}]
    got = _sets(ec.merge_down(groups, 2, g, same))
    assert got == [['a', 'b'], ['c', 'd']]
    assert _sets(ec.merge_down(list(reversed(groups)), 2, g, same)) == got


def test_tied_pairs_sharing_a_group_merge_together():
    g = _graph([('a', 'b', 2.0), ('b', 'c', 2.0)])
    same = {s: 'k' for s in 'abcd'}
    assert _sets(ec.merge_down([{'a'}, {'b'}, {'c'}, {'d'}], 2, g, same)) == [['a', 'b', 'c'], ['d']]


def test_a_tie_broken_by_keys_still_merges_one_pair():
    g = _graph([('a', 'b', 2.0), ('c', 'd', 2.0)])
    keys = {'a': 'k1', 'b': 'k1', 'c': 'k2', 'd': 'k2'}
    groups = [{'a'}, {'b'}, {'c'}, {'d'}]
    assert _sets(ec.merge_down(groups, 3, g, keys)) == [['a', 'b'], ['c'], ['d']]


def test_a_full_tie_that_would_pass_k_stops():
    # #650: merging both tied pairs would leave 2 groups for k = 3, so nothing merges
    g = _graph([('a', 'b', 2.0), ('c', 'd', 2.0)])
    same = {s: 'k' for s in 'abcde'}
    groups = [{'a'}, {'b'}, {'c'}, {'d'}, {'e'}]
    got = _sets(ec.merge_down(groups, 4, g, same))
    assert got == [['a'], ['b'], ['c'], ['d'], ['e']]
    assert _sets(ec.merge_down(list(reversed(groups)), 4, g, same)) == got
    # with k = 3 the same tie fits exactly
    assert _sets(ec.merge_down(groups, 3, g, same)) == [['a', 'b'], ['c', 'd'], ['e']]
