"""lgref.identify.louvain: networkx's communities, and an end where networkx's rounding goes round for ever."""
import random
import time

import networkx as nx
import pytest

from lgref.identify.louvain import louvain_communities

#: (edges, weight, resolution, seed) on which networkx 3.2.1 does not end
ENDLESS = [
    ([(0, 1), (0, 3), (2, 4), (3, 4)], 0.315, 0.93, 1411352),
    ([(0, 1), (0, 2), (0, 3), (1, 3), (1, 4)], 2.88, 1.53, 1215695),
    ([(0, 3), (0, 5), (1, 3), (2, 5)], 2.648, 1.02, 1100734)]


def _graph(size, edges):
    graph = nx.Graph()
    graph.add_nodes_from(range(size))
    graph.add_weighted_edges_from(edges)
    return graph


@pytest.mark.parametrize('edges, weight, resolution, seed', ENDLESS)
def test_a_node_between_two_equal_communities_does_not_move_for_ever(edges, weight, resolution, seed):
    size, start = max(map(max, edges)) + 1, time.process_time()
    graph = _graph(size, [(b, a, weight) for a, b in edges])
    found = louvain_communities(graph, resolution=resolution, seed=seed)
    assert time.process_time() - start < 5
    assert sorted(x for part in found for x in part) == list(range(size))


@pytest.mark.parametrize('part', range(4))
def test_the_result_is_that_of_networkx(part):
    """Whole and half weights: sums are exact there, so networkx ends as well."""
    for k in range(100 * part, 100 * part + 60):
        rng = random.Random(k)
        size, share = rng.randint(1, 40), rng.choice([0, .1, .3])
        graph = _graph(size, [(i, j, rng.choice([.5, 1, 2])) for i in range(size) for j in range(i)
                              if rng.random() < share])
        resolution = rng.choice([.5, 1, 1.5, 2])
        want = nx.community.louvain_communities(graph, weight='weight', resolution=resolution, seed=k)
        assert louvain_communities(graph, resolution=resolution, seed=k) == want


def test_every_grouping_uses_it():
    import inspect

    from lgref.identify import cluster
    assert 'nx.community.louvain_communities' not in inspect.getsource(cluster)
