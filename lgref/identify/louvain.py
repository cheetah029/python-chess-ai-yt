"""networkx's Louvain communities with an end that is certain.

networkx moves nodes between communities until a whole sweep moves none. Gains are compared as floating-point numbers,
so a node whose gains in two communities are equal but for the rounding can move back and forth for ever: with other
link weights (five of twenty random draws, 2026-12-26) the grouping of a small game never ended. A sweep depends only on
where the nodes are and on the communities' total degrees. If both are, after a sweep, what they were after an earlier
one, the same moves follow again, and the level ends there. A run that ends by itself never comes back to an earlier
state, or it would not end, so its result is networkx's. The totals could in principle drift without repeating: a level
also ends when the nodes are in the same places for the hundredth time.
"""
import collections

from lgref.core.deps import require

nx = require('networkx', 'grouping statements')


def _one_level(graph, m, partition, resolution, seed):
    """networkx 3.2.1's `_one_level` for undirected graphs, step for step, with the check for a repeated state."""
    from networkx.algorithms.community.louvain import _neighbor_weights
    node2com = {u: i for i, u in enumerate(graph.nodes())}
    inner_partition = [{u} for u in graph.nodes()]
    degrees = dict(graph.degree(weight='weight'))
    total = list(degrees.values())
    nbrs = {u: {v: data['weight'] for v, data in graph[u].items() if v != u} for u in graph}
    rand_nodes = list(graph.nodes)
    seed.shuffle(rand_nodes)
    moves, improvement, seen, places = 1, False, set(), collections.Counter()
    while moves > 0:
        moves = 0
        for u in rand_nodes:
            best_mod, best_com = 0, node2com[u]
            weights2com = _neighbor_weights(nbrs[u], node2com)
            degree = degrees[u]
            total[best_com] -= degree
            remove_cost = -weights2com[best_com] / m + resolution * (total[best_com] * degree) / (2 * m**2)
            for nbr_com, wt in weights2com.items():
                gain = remove_cost + wt / m - resolution * (total[nbr_com] * degree) / (2 * m**2)
                if gain > best_mod:
                    best_mod, best_com = gain, nbr_com
            total[best_com] += degree
            if best_com != node2com[u]:
                com = graph.nodes[u].get('nodes', {u})
                partition[node2com[u]].difference_update(com)
                inner_partition[node2com[u]].remove(u)
                partition[best_com].update(com)
                inner_partition[best_com].add(u)
                improvement = True
                moves += 1
                node2com[u] = best_com
        state = tuple(node2com.values()), tuple(total)
        places[state[0]] += 1
        if state in seen or places[state[0]] == 100:
            break
        seen.add(state)
    return list(filter(len, partition)), list(filter(len, inner_partition)), improvement


def louvain_communities(graph, weight='weight', resolution=1, seed=None, threshold=1e-07):
    """`nx.community.louvain_communities` for an undirected graph without parallel edges."""
    from networkx.algorithms.community import louvain
    from networkx.utils import create_py_random_state
    if graph.is_directed() or graph.is_multigraph():
        return nx.community.louvain_communities(graph, weight, resolution, threshold, seed)
    seed, partition = create_py_random_state(seed), [{u} for u in graph.nodes()]
    if nx.is_empty(graph):
        return partition
    mod = nx.community.modularity(graph, partition, resolution=resolution, weight=weight)
    level = graph.__class__()
    level.add_nodes_from(graph)
    level.add_weighted_edges_from(graph.edges(data=weight, default=1))
    m = level.size(weight='weight')
    partition, inner, improvement = _one_level(level, m, partition, resolution, seed)
    improvement = True
    while improvement:
        found = [s.copy() for s in partition]
        new_mod = nx.community.modularity(level, inner, resolution=resolution, weight='weight')
        if new_mod - mod <= threshold:
            break
        mod, level = new_mod, louvain._gen_graph(level, inner)
        partition, inner, improvement = _one_level(level, m, partition, resolution, seed)
    return found
