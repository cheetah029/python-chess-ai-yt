"""Grouping methods compared in Paper A (Experiment 2), on one footing.

Every method takes the statements of a description (`ClauseNode`s, from
`lgref.identify.clauses.load`) and returns a `Grouping`: a list of
groups, each a set of statement ids, possibly overlapping. Statements in
no group are unclustered. The scoring (`lgref.bench.metrics`) and the
intervention builder (`lgref.bench.interventions`) see nothing else, so
no method is scored or intervened on differently from another.

THE METHODS

  lgref               production LGREF (`lgref.identify.cluster.cluster`
                      at the coverage-calibrated resolution): Louvain on
                      the typed, weighted graph, generic board updates
                      held out and reattached to every rule they serve,
                      and the overlap step (a statement also joins a
                      community holding >= 25% of its edge weight).
  louvain_hard        the same graph, the same resolution, NO overlap:
                      no reattachment, no overlap step, generic updates
                      left in the partition. Isolates what overlap adds.
  leiden              Leiden (igraph) in place of Louvain: the same
                      graph, the same modularity objective and
                      resolution, the same hold-out and overlap step.
  leiden_hard         Leiden with no overlap, as louvain_hard.
  link_communities    Ahn, Bagrow & Lehmann (Nature 2010) on the SAME
                      weighted graph: edges are clustered, so a statement
                      belongs to the community of each of its edges.
                      Overlap is native, not a post-processing step.
                      Weighted Tanimoto edge similarity, single linkage,
                      cut at the maximum partition density.
  dependency_louvain  basic dependency clustering: Louvain at resolution
                      1.0 on the plain call graph (`predicate` edges,
                      unweighted). No typed edges, no overlap.
  components          connected components of the typed graph -- what
                      GGP factoring would find on a single game.
  name_tokens         `lgref.identify.validate.baseline_name_similarity`:
                      statements sharing a head-predicate name token.
  singletons          one group per statement.
  one_group           every statement in one group.
  random_matched      LGREF's own grouping with the statements randomly
                      permuted (seeded): the same number of groups, the
                      same sizes, the same overlap, no information.

The Louvain and Leiden methods and the random baseline depend
on a seed; the rest are deterministic, and `SEEDED` says which.

GROUP ORDER is deterministic and never depends on statement names: by
size, then by position in the description, as in `cluster`.
"""

import collections
import random

from lgref.core.deps import require
from lgref.identify import cluster as _cluster
from lgref.identify.graph import ClauseGraph
from lgref.identify.validate import baseline_name_similarity

nx = require('networkx', 'community detection over the clause graph',
             'networkx')


class Grouping(object):
    """A method's answer: groups of statement ids, possibly overlapping.

    `core` is, for each group, the part that came from the base partition
    (what an ablation may delete); `groups` adds the shared members. For
    a method with no core/shared distinction the two are equal.
    """

    __slots__ = ('method', 'groups', 'core', 'node_ids', 'info')

    def __init__(self, method, groups, node_ids, core=None, info=None):
        self.method = method
        self.groups = [frozenset(g) for g in groups]
        self.core = [frozenset(c) for c in (core or groups)]
        self.node_ids = list(node_ids)
        self.info = dict(info or {})

    def membership(self):
        """{statement id: frozenset of group indices}, every statement
        present -- unclustered ones with the empty set."""
        out = {n: set() for n in self.node_ids}
        for index, group in enumerate(self.groups):
            for node in group:
                out[node].add(index)
        return {n: frozenset(g) for n, g in out.items()}

    def unclustered(self):
        return [n for n, g in self.membership().items() if not g]

    def __len__(self):
        return len(self.groups)

    def __repr__(self):
        return '<Grouping {} {} groups>'.format(self.method,
                                                len(self.groups))


def _order(nodes):
    return {n.node_id: i for i, n in enumerate(nodes)}


def _sorted_groups(groups, order):
    groups = [sorted(g, key=order.__getitem__) for g in groups if g]
    return sorted(groups, key=lambda g: (-len(g), [order[n] for n in g]))


def _from_rules(method, rules, nodes, info=None):
    return Grouping(method, [r.all_clause_ids for r in rules],
                    [n.node_id for n in nodes],
                    core=[r.clause_ids for r in rules], info=info)


# ---- the community-detection pipeline, with the detector pluggable -------

def louvain_detector(g, resolution, seed):
    return _cluster._base_communities(g, resolution, seed)


def leiden_detector(g, resolution, seed):
    """Leiden with the modularity objective, on the same weighted graph.

    igraph draws from Python's `random` interface; it is given its own
    seeded generator, so the call neither depends on nor disturbs any
    other random state. Nodes enter igraph in description order.
    """
    ig = require('igraph', 'Leiden community detection (Paper A)', 'igraph')
    order = g.graph.get('order') or {n: i for i, n in enumerate(g.nodes)}
    names = sorted(g.nodes, key=order.__getitem__)
    index = {n: i for i, n in enumerate(names)}
    edges, weights = [], []
    for a, b, data in sorted(g.edges(data=True),
                             key=lambda e: (index[e[0]], index[e[1]])):
        edges.append((index[a], index[b]))
        weights.append(data['weight'])
    graph = ig.Graph(n=len(names), edges=edges)
    ig.set_random_number_generator(random.Random(seed))  # nosec B311
    try:
        parts = graph.community_leiden(objective_function='modularity',
                                       weights=weights or None,
                                       resolution=resolution,
                                       n_iterations=-1)
    finally:
        ig.set_random_number_generator(random)
    groups = [[names[i] for i in members] for members in parts]
    return _sorted_groups(groups, order)


def detect(graph, detector, resolution, seed, overlap=True, weights=None,
           overlap_threshold=_cluster.DEFAULT_OVERLAP_THRESHOLD,
           min_size=2):
    """`lgref.identify.cluster.cluster` with the community detector
    swappable and the overlap machinery switchable.

    overlap=True is exactly `cluster`'s pipeline (tested equal for the
    Louvain detector). overlap=False partitions the WHOLE graph, generic
    statements included, and attaches nothing afterwards.
    """
    g = _cluster.weighted_graph(graph, weights)
    generic = set()
    if overlap:
        generic = {n.node_id for n in graph.nodes if n.generic_effect}
    partition_graph = g.subgraph(
        [n for n in g.nodes if n not in generic]).copy() if generic else g
    if 'order' not in partition_graph.graph:
        partition_graph.graph['order'] = g.graph['order']
    ordered = detector(partition_graph, resolution, seed)
    extra, served = {}, {}
    if overlap:
        extra = _cluster._shared_members(partition_graph, ordered,
                                         overlap_threshold)
        served = (_cluster._generic_service(g, ordered, generic)
                  if generic else {})
    rules, dropped = [], set()
    for idx, comm in enumerate(ordered):
        if len(comm) < min_size:
            dropped |= set(comm)
            continue
        shared = set(extra.get(idx, set())) | served.get(idx, set())
        rules.append(_cluster.CandidateRule(
            'R{:02d}'.format(len(rules)), comm, shared, graph))
    _cluster.assign_ownership(rules, graph)
    return rules, sorted(dropped)


def production_resolution(graph, seed=0):
    """The resolution production LGREF uses: the coverage rule."""
    return _cluster.calibrate_resolution(graph, seed=seed)


# ---- the methods --------------------------------------------------------

def lgref(nodes, seed=0, resolution=None, tolerance=None, **kw):
    """Production LGREF. Keyword arguments (`weights`,
    `overlap_threshold`) reach both the clustering and the coverage rule
    that picks the resolution, so a sensitivity variant is calibrated on
    the graph it clusters, as production would be."""
    graph = ClauseGraph(nodes)
    if resolution is None:
        calibrate = {k: v for k, v in kw.items()
                     if k in ('weights', 'overlap_threshold')}
        if tolerance is not None:
            calibrate['tolerance'] = tolerance
        resolution = _cluster.calibrate_resolution(graph, seed=seed,
                                                   **calibrate)
    rules, _ = detect(graph, louvain_detector, resolution, seed, **kw)
    return _from_rules('lgref', rules, nodes, {'resolution': resolution})


def louvain_hard(nodes, seed=0, resolution=None, **kw):
    graph = ClauseGraph(nodes)
    if resolution is None:
        resolution = production_resolution(graph, seed)
    rules, _ = detect(graph, louvain_detector, resolution, seed,
                      overlap=False, **kw)
    return _from_rules('louvain_hard', rules, nodes,
                       {'resolution': resolution})


def leiden(nodes, seed=0, resolution=None, **kw):
    graph = ClauseGraph(nodes)
    if resolution is None:
        resolution = production_resolution(graph, seed)
    rules, _ = detect(graph, leiden_detector, resolution, seed, **kw)
    return _from_rules('leiden', rules, nodes, {'resolution': resolution})


def leiden_hard(nodes, seed=0, resolution=None, **kw):
    graph = ClauseGraph(nodes)
    if resolution is None:
        resolution = production_resolution(graph, seed)
    rules, _ = detect(graph, leiden_detector, resolution, seed,
                      overlap=False, **kw)
    return _from_rules('leiden_hard', rules, nodes,
                       {'resolution': resolution})


def _tanimoto_vectors(g):
    """Each node's weighted adjacency vector, INCLUSIVE: a node's entry
    for itself is the mean weight of its edges (Ahn et al., weighted
    variant)."""
    vectors = {}
    for node in g.nodes:
        row = {other: data['weight'] for other, data in g[node].items()}
        if row:
            row[node] = sum(row.values()) / len(row)
        vectors[node] = row
    return vectors


def _tanimoto(a, b):
    dot = sum(w * b.get(k, 0.0) for k, w in a.items())
    na = sum(w * w for w in a.values())
    nb = sum(w * w for w in b.values())
    denominator = na + nb - dot
    return dot / denominator if denominator > 0 else 0.0


def link_communities(nodes, seed=0, weights=None, **_kw):
    """Ahn et al.'s link communities on the weighted statement graph."""
    graph = ClauseGraph(nodes)
    g = _cluster.weighted_graph(graph, weights)
    order = _order(nodes)
    communities, density = link_communities_of(g, order)
    groups = _sorted_groups(communities, order)
    return Grouping('link_communities', groups,
                    [n.node_id for n in nodes],
                    info={'partition_density': density,
                          'n_link_communities': len(groups)})


def link_communities_of(g, order):
    """(node communities, partition density) of a weighted graph.

    Edges sharing a node k are compared through the Tanimoto similarity
    of their other ends' inclusive weight vectors, merged by single
    linkage from the most similar down, and the dendrogram is cut where
    the partition density D = (2/M) sum_c m_c (m_c - n_c + 1) /
    ((n_c - 2)(n_c - 1)) is highest. Pairs tied in similarity are merged
    together, so the cut never separates them. A community of edges is
    returned as the set of nodes those edges touch.
    """
    def edge(a, b):
        return tuple(sorted((a, b), key=order.__getitem__))

    edges = sorted((edge(a, b) for a, b in g.edges()),
                   key=lambda e: (order[e[0]], order[e[1]]))
    if not edges:
        return [], 0.0
    edge_index = {e: i for i, e in enumerate(edges)}
    vectors = _tanimoto_vectors(g)

    pairs = []
    for k in sorted(g.nodes, key=order.__getitem__):
        incident = sorted(g[k], key=order.__getitem__)
        for x in range(len(incident)):
            for y in range(x + 1, len(incident)):
                i, j = incident[x], incident[y]
                s = _tanimoto(vectors[i], vectors[j])
                e1, e2 = edge_index[edge(k, i)], edge_index[edge(k, j)]
                pairs.append((-round(s, 12), min(e1, e2), max(e1, e2)))
    pairs.sort()

    parent = list(range(len(edges)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    members = {i: {i} for i in range(len(edges))}
    nodes_of = {i: set(edges[i]) for i in range(len(edges))}

    def term(m, n):
        return 0.0 if n <= 2 else m * (m - (n - 1)) / ((n - 2) * (n - 1.0))

    density = 0.0  # every community a single edge: n = 2, term 0
    best = (density, {i: set(m) for i, m in members.items()})
    position = 0
    while position < len(pairs):
        level = pairs[position][0]
        while position < len(pairs) and pairs[position][0] == level:
            _s, e1, e2 = pairs[position]
            position += 1
            r1, r2 = sorted((find(e1), find(e2)))
            if r1 == r2:
                continue
            density -= term(len(members[r1]), len(nodes_of[r1]))
            density -= term(len(members[r2]), len(nodes_of[r2]))
            parent[r2] = r1
            members[r1] |= members.pop(r2)
            nodes_of[r1] |= nodes_of.pop(r2)
            density += term(len(members[r1]), len(nodes_of[r1]))
        if density > best[0] + 1e-12:
            best = (density, {i: set(m) for i, m in members.items()})
    communities = [{n for e in m for n in edges[e]}
                   for m in best[1].values()]
    return communities, 2.0 * best[0] / len(edges)


def dependency_louvain(nodes, seed=0, resolution=1.0, **_kw):
    """Louvain on the plain call graph: predicate edges, unit weight."""
    graph = ClauseGraph(nodes)
    for kind in list(graph.edges):
        if kind != 'predicate':
            graph.edges[kind] = set()
    rules, _ = detect(graph, louvain_detector, resolution, seed,
                      overlap=False, weights={'predicate': 1.0})
    return _from_rules('dependency_louvain', rules, nodes,
                       {'resolution': resolution})


def components(nodes, seed=0, weights=None, **_kw):
    graph = ClauseGraph(nodes)
    g = _cluster.weighted_graph(graph, weights)
    order = _order(nodes)
    parts = [c for c in nx.connected_components(g) if len(c) >= 2]
    return Grouping('components', _sorted_groups(parts, order),
                    [n.node_id for n in nodes])


def name_tokens(nodes, seed=0, **_kw):
    assignment = baseline_name_similarity(nodes)
    by_token = collections.defaultdict(set)
    for node_id, tokens in assignment.items():
        for token in tokens:
            by_token[token].add(node_id)
    order = _order(nodes)
    return Grouping('name_tokens', _sorted_groups(by_token.values(), order),
                    [n.node_id for n in nodes])


def singletons(nodes, seed=0, **_kw):
    return Grouping('singletons', [{n.node_id} for n in nodes],
                    [n.node_id for n in nodes])


def one_group(nodes, seed=0, **_kw):
    return Grouping('one_group', [{n.node_id for n in nodes}],
                    [n.node_id for n in nodes])


def random_matched(nodes, seed=0, reference=None, **_kw):
    """LGREF's grouping under a seeded random permutation of statements.

    Keeps the number of groups, their sizes, the overlap pattern and the
    number of unclustered statements; destroys any information about
    WHICH statements go together. `reference` is the grouping to permute
    (default: LGREF at seed 0, so the shape does not vary with `seed`).
    """
    reference = reference or lgref(nodes, seed=0)
    ids = [n.node_id for n in nodes]
    shuffled = list(ids)
    random.Random(seed).shuffle(shuffled)  # nosec B311: a baseline
    mapping = dict(zip(ids, shuffled))
    return Grouping('random_matched',
                    [{mapping[n] for n in g} for g in reference.groups],
                    ids, core=[{mapping[n] for n in c}
                               for c in reference.core])


METHODS = collections.OrderedDict([
    ('lgref', lgref),
    ('louvain_hard', louvain_hard),
    ('leiden', leiden),
    ('leiden_hard', leiden_hard),
    ('link_communities', link_communities),
    ('dependency_louvain', dependency_louvain),
    ('components', components),
    ('name_tokens', name_tokens),
    ('singletons', singletons),
    ('one_group', one_group),
    ('random_matched', random_matched),
])

#: Methods whose answer depends on the seed.
SEEDED = frozenset({'lgref', 'louvain_hard', 'leiden', 'leiden_hard',
                    'dependency_louvain',
                    'random_matched'})


# ---- POST-FREEZE (#394) ---------------------------------------------------
#
# Methods added AFTER the freeze at ab7b33b, at the user's instruction.
# They are kept out of METHODS, so no default run -- and no frozen
# result -- includes them; they run only when named, and every report
# labels them POST-FREEZE beside the frozen numbers, never in their place.

def lgref_postfreeze_noterminal(nodes, seed=0, **kw):
    """Production LGREF with the TERMINAL edge weight set to 0. On the
    revised development sheets (a subjective metric) this beat
    production beyond its interval, +0.045 BCubed F1 [0.003, 0.090],
    after the freeze; the user asked for it to be run and reported."""
    weights = dict(_cluster.DEFAULT_WEIGHTS)
    weights['terminal'] = 0.0
    grouping = lgref(nodes, seed=seed, weights=weights, **kw)
    grouping.method = 'lgref_postfreeze_noterminal'
    return grouping


POSTFREEZE = collections.OrderedDict([
    ('lgref_postfreeze_noterminal', lgref_postfreeze_noterminal),
])

SEEDED = SEEDED | frozenset(POSTFREEZE)

#: The share of a statement's weighted degree that a group must hold for
#: `lgref_plus_overlap` to add the statement to it. Declared on #411
#: before any rating or score of the variant was seen: the value below
#: V1's 0.25 in Experiment 3's pre-existing overlap grid. Never tuned.
PLUS_OVERLAP_SHARE = 0.15


def lgref_plus_overlap(nodes, seed=0, **kw):
    """FOR RATING ONLY (#411): V1's grouping, unchanged, where each
    statement may also join ONE more group -- the group not already
    holding it that receives the largest share of its weighted degree in
    V1's own weighted statement graph -- if that share is at least
    PLUS_OVERLAP_SHARE. Ties go to the lower group index. Shares are
    computed on V1's groups, before any addition, so the order statements
    are visited in cannot matter. An added statement is a shared member
    (in `groups`, not in `core`), as V1's own overlap step makes it.

    It isolates overlap from fragmentation: link communities overlap AND
    split into many small groups, so their ratings cannot say which one
    the reviewers disliked. This variant has V1's groups exactly, plus
    overlap."""
    base = lgref(nodes, seed=seed, **kw)
    g = _cluster.weighted_graph(ClauseGraph(nodes), kw.get('weights'))
    groups = [set(x) for x in base.groups]
    added = []
    for node in sorted(g.nodes):
        degree = sum(d.get('weight', 1.0) for _u, _v, d in
                     g.edges(node, data=True))
        if degree <= 0:
            continue
        best = None
        for index, group in enumerate(base.groups):
            if node in group:
                continue
            share = sum(d.get('weight', 1.0) for _u, v, d in
                        g.edges(node, data=True) if v in group) / degree
            if share >= PLUS_OVERLAP_SHARE and (best is None
                                                or share > best[0]):
                best = (share, index)
        if best is not None:
            added.append((node, best[1]))
    for node, index in added:
        groups[index].add(node)
    out = Grouping('lgref_plus_overlap', groups, base.node_ids,
                   core=base.core, info=dict(base.info, added=len(added)))
    return out


#: Variants built only to be rated, never candidates for adoption.
RATING_ONLY = collections.OrderedDict([
    ('lgref_plus_overlap', lgref_plus_overlap),
])

SEEDED = SEEDED | frozenset(RATING_ONLY)


# ---- V2 (#423) --------------------------------------------------------------
#
# LGREF V2 (docs/paper-a/lgref-v2-proposal.md; settings in
# lgref-v2-declaration.md). A new major version, run only when named: it
# is in neither METHODS nor POSTFREEZE, so no V1 run changes. Its
# grouping has TWO outputs: `groups` is the rule level (C8-C10, what is
# shown and what consistency and BCubed read), and `candidates` the
# ablation candidates (C1-C4), which `interventions.build` turns into
# interventions instead of the groups.

class CandidateGrouping(Grouping):
    """A `Grouping` whose interventions come from `candidates`, each
    split against its own entry of `contexts` (see lgref.identify.v2)."""

    __slots__ = ('candidates', 'contexts')

    def __init__(self, method, groups, node_ids, candidates, contexts,
                 core=None, info=None):
        Grouping.__init__(self, method, groups, node_ids, core=core,
                          info=info)
        self.candidates = list(candidates)
        self.contexts = [list(c) for c in contexts]


def lgref_v2(nodes, seed=0, threshold=None, split_rule=None, together=None,
             _completion=False, _label='lgref_v2', _affinity='share_weight',
             _token_split=True, _bridge=True, **_kw):
    """LGREF V2.0. `threshold` (C5) and `split_rule` (C9) default to the
    values in lgref.identify.v2; they are arguments only so the
    development sweep can try the declared grid. (`_completion` and
    `_label` are for `lgref_v21` only.)"""
    from lgref.identify import v2
    result = v2.identify(nodes, seed=seed, threshold=threshold,
                         split_rule=split_rule, together=together,
                         completion=_completion, affinity_name=_affinity,
                         token_split=_token_split, bridge=_bridge)
    info_extra = {}
    if _completion:
        info_extra = {'rule_level_v20': [sorted(g) for g in
                                         result.rule_level_v20],
                      'completion_ties': result.completion_ties,
                      'completion_bridges': result.completion_bridges}
    return CandidateGrouping(
        _label, result.rule_level, [n.node_id for n in nodes],
        result.candidates, result.contexts,
        info={'communities': [sorted(c) for c, _s in result.communities],
              'shared_apart': result.shared_apart,
              'setup': sorted(result.setup),
              'n_candidates': len(result.candidates), **info_extra})


def lgref_v21(nodes, seed=0, together=None, **_kw):
    """LGREF V2.1 as FIRST declared (#453; lgref-v21-declaration.md): V2.0
    with C11, the completion of the rule level, affinity (co-assignment
    share, edge weight). REFUSED by its development gate R1 and kept for
    the record (runs/v21_exp4_dev.json). Its candidates and contexts are
    V2.0's; only the displayed rule level differs."""
    return lgref_v2(nodes, seed=seed, together=together, _completion=True,
                    _label='lgref_v21')


def lgref_v21_a1(nodes, seed=0, together=None, **_kw):
    """LGREF V2.1, amendment 1 (lgref-v21-declaration.md): C11 with the
    mean C7 edge weight alone as the affinity. Otherwise `lgref_v21`."""
    return lgref_v2(nodes, seed=seed, together=together, _completion=True,
                    _label='lgref_v21_a1', _affinity='weight')


def v2_community_level(nodes, seed=0, threshold=None, together=None, **_kw):
    """V2's consensus community level (C5, C7) as a grouping, with V1's
    shared members: what the C5 threshold is fixed on."""
    from lgref.identify import v2
    if together is None:
        together = v2.co_assignment(nodes, seed=seed)
    partition = v2.consensus_partition(nodes, together, threshold=threshold)
    rules = v2.community_rules(nodes, partition)
    return _from_rules('v2_community_level', rules, nodes)


def random_matched_v2(nodes, seed=0, reference=None, _label=None, **_kw):
    """V0 re-drawn to V2's shapes: V2's whole output (rule level, every
    candidate, every ownership context) under one seeded random
    permutation of the statements. `reference` defaults to V2 at seed
    0."""
    reference = reference or lgref_v2(nodes, seed=0)
    label = _label or 'random_matched_v2'
    ids = [n.node_id for n in nodes]
    shuffled = list(ids)
    random.Random(seed).shuffle(shuffled)  # nosec B311: a baseline
    mapping = dict(zip(ids, shuffled))
    return CandidateGrouping(
        label,
        [{mapping[n] for n in g} for g in reference.groups], ids,
        [c.mapped(mapping) for c in reference.candidates],
        [[(frozenset(mapping[n] for n in c), frozenset(mapping[n] for n in s))
          for c, s in context] for context in reference.contexts],
        core=[{mapping[n] for n in c} for c in reference.core])


def random_matched_v21(nodes, seed=0, reference=None, **_kw):
    """V0 re-drawn to V2.1's shapes: `random_matched_v2`'s permutation
    applied to V2.1's output. `reference` defaults to V2.1 at seed 0."""
    return random_matched_v2(nodes, seed=seed,
                             reference=reference or lgref_v21(nodes, seed=0),
                             _label='random_matched_v21')


def lgref_v21_ra(nodes, seed=0, together=None, **_kw):
    """LGREF V2.1, the retry (lgref-v21-declaration.md, "V2.1 retry"):
    V2.0's consensus communities kept whole (no C9 token split), the
    setup group apart, then C11 with the edge-weight affinity. Candidates
    and contexts are V2.0's."""
    return lgref_v2(nodes, seed=seed, together=together, _completion=True,
                    _label='lgref_v21_ra', _affinity='weight',
                    _token_split=False)


def random_matched_v21_ra(nodes, seed=0, reference=None, **_kw):
    """V0 re-drawn to the shapes of the V2.1 retry."""
    return random_matched_v2(
        nodes, seed=seed, reference=reference or lgref_v21_ra(nodes, seed=0),
        _label='random_matched_v21_ra')


def random_matched_v21_a1(nodes, seed=0, reference=None, **_kw):
    """V0 re-drawn to the shapes of V2.1 amendment 1."""
    return random_matched_v2(
        nodes, seed=seed, reference=reference or lgref_v21_a1(nodes, seed=0),
        _label='random_matched_v21_a1')


def lgref_v22_f1(nodes, seed=0, together=None, **_kw):
    """LGREF V2.2's withdrawn pre-decision draft (#499;
    lgref-v22-withdrawn-draft-freeze.md): C12 and C11' with a tied
    fragment shared by each tied group, and V2.0's candidates only.
    Kept so its saved runs (runs/v22_*_dev.json) keep meaning what they
    say; superseded by amendment 1 of lgref-v22-declaration.md."""
    from lgref.identify import v2
    result = v2.identify(nodes, seed=seed, together=together, keyed=True)
    return CandidateGrouping(
        'lgref_v22_f1', result.rule_level, [n.node_id for n in nodes],
        result.candidates, result.contexts,
        info={'communities': [sorted(c) for c, _s in result.communities],
              'shared_apart': result.shared_apart,
              'setup': sorted(result.setup),
              'n_candidates': len(result.candidates),
              'keyed': len(result.keyed),
              'attach_shared': list(result.attach_shared),
              'orphans': result.orphans})


def _lgref_v22(nodes, seed=0, together=None, _tie_keys='structure',
               _label='lgref_v22', _secondary=True, _majority=None,
               _round5=False, _pure_only=False, _round6=False,
               _round7=False, _all_nodes=None, _attach=None,
               _connected=False, _family_floor=None, _family_shape=None,
               _no_cross=False, _checked_k=False, _pool_unkeyed=False,
               _family_positive=False):
    """LGREF V2.2 (#499; lgref-v22-declaration.md with its pre-test
    corrections). The rule level: C12's rule keys (one group per action
    and subject, read from `legal` and `does`), the rest of each
    consensus community kept whole, the setup group apart, C13's
    consumer placement (a derived helper with its callers), then C11',
    which never fuses groups and, corrected, never overlaps: a tie goes
    to one group by a content hash.

    The ablation pool: V2.0's candidates and ownership contexts (the
    first `info['n_pool']` candidates and `info['n_pool_contexts']`
    contexts, equal to V2.0's), PLUS one candidate per displayed group
    other than the setup group (level 'display'), split by ownership
    against the rule level (the last context) or deleted whole. An
    intervention identical to an earlier one is made once, so a
    displayed group identical to a pool candidate is the pool's.

    `info['also_used_by']` is the display-only note (`v2.also_used_by`)."""
    from lgref.identify import v2
    result = v2.identify(nodes, seed=seed, together=together, keyed=True,
                         overlap=False, consumer=True, tie_keys=_tie_keys,
                         secondary=_secondary, majority=_majority,
                         round5=_round5, pure_only=_pure_only,
                         round6=_round6, round7=_round7,
                         connected=_connected, family_floor=_family_floor,
                         family_shape=_family_shape, no_cross_attach=_no_cross,
                         checked_k=_checked_k, pool_unkeyed=_pool_unkeyed,
                         family_positive=_family_positive)
    if _attach is not None:         # V2.3 amendment 2 (a): plumbing back
        result.rule_level = _attach(result.rule_level)
    nodes = _all_nodes or nodes
    contexts = list(result.contexts)
    level_context = [(frozenset(g), frozenset()) for g in result.rule_level]
    display = [v2.Candidate(g, (), 'display', len(contexts))
               for g in result.rule_level if frozenset(g) != result.setup]
    candidates = list(result.candidates) + display
    note = v2.also_used_by(nodes, result.rule_level, result.shared_apart,
                           result.communities)
    return CandidateGrouping(
        _label, result.rule_level, [n.node_id for n in nodes],
        candidates, contexts + [level_context],
        info={'communities': [sorted(c) for c, _s in result.communities],
              'shared_apart': result.shared_apart,
              'setup': sorted(result.setup),
              'n_candidates': len(candidates),
              'n_pool': len(result.candidates),
              'n_pool_contexts': len(contexts),
              'keyed': len(result.keyed),
              'ties': list(result.attach_shared),
              'orphans': result.orphans,
              'also_used_by': note,
              'fact_headings': v2.fact_headings(nodes, result.rule_level)})


def lgref_v22(nodes, seed=0, together=None, **_kw):
    """LGREF V2.2, FROZEN (2026-12-07, lgref-v22-freeze.md): development
    round 6 (amendment 9), the same grouping as `lgref_v22_r6` under
    V2.2's own name. Until the freeze this name was round 3 plus
    amendment 4's (iii); that method is `lgref_v22_maj_alone`, and the
    saved runs labelled `lgref_v22` before the freeze (stems v22c, v22i2,
    v22i3) keep their meaning through `v22_results.STEM_METHODS`."""
    return _lgref_v22(nodes, seed=seed, together=together,
                      _majority='alone', _round5=True, _pure_only=True,
                      _round6=True)


def lgref_v22_r5(nodes, seed=0, together=None, **_kw):
    """V2.2 development round 5 (amendment 6): V2.2 (round 3 plus (iii))
    with subjects from positive literals only, action families as their
    own groups, and definitions kept whole."""
    return _lgref_v22(nodes, seed=seed, together=together,
                      _label='lgref_v22_r5', _majority='alone',
                      _round5=True)


def lgref_v22_r5b(nodes, seed=0, together=None, **_kw):
    """V2.2 development round 5b (amendment 7): round 5 with change 2
    applied only to definitions that are not action-linked."""
    return _lgref_v22(nodes, seed=seed, together=together,
                      _label='lgref_v22_r5b', _majority='alone',
                      _round5=True, _pure_only=True)


def lgref_v22_r6(nodes, seed=0, together=None, **_kw):
    """V2.2 development round 6 (amendment 9): round 5b plus the subject
    split of per-subject helper definitions, a helper placed with its
    main user, and stray helpers following their users."""
    return _lgref_v22(nodes, seed=seed, together=together,
                      _label='lgref_v22_r6', _majority='alone',
                      _round5=True, _pure_only=True, _round6=True)


def lgref_v22_r7(nodes, seed=0, together=None, **_kw):
    """V2.2 development round 7 (amendment 10): round 6 plus a helper
    sitting with none of its users moving to its clear main user."""
    return _lgref_v22(nodes, seed=seed, together=together,
                      _label='lgref_v22_r7', _majority='alone',
                      _round5=True, _pure_only=True, _round6=True,
                      _round7=True)


def lgref_v22_r3(nodes, seed=0, together=None, **_kw):
    """LGREF V2.2 round 3 (amendment 3, 48ee0f0): C11''s tie between
    groups goes to the largest total C7 weight, then the largest group,
    then the structural hash. Kept for its runs (runs/v22i3_*, labelled
    lgref_v22)."""
    return _lgref_v22(nodes, seed=seed, together=together,
                      _label='lgref_v22_r3')


def lgref_v22_maj_all(nodes, seed=0, together=None, **_kw):
    """V2.2 round 4, amendment 4 alternative (i): round 3 plus C13's
    majority-action rule for every helper whose callers span groups."""
    return _lgref_v22(nodes, seed=seed, together=together,
                      _label='lgref_v22_maj_all', _majority='all')


def lgref_v22_maj_alone(nodes, seed=0, together=None, **_kw):
    """V2.2 round 4, amendment 4 alternative (iii): round 3 plus the
    majority-action rule for fragments the tie keys leave alone."""
    return _lgref_v22(nodes, seed=seed, together=together,
                      _label='lgref_v22_maj_alone', _majority='alone')


def lgref_v22_i2(nodes, seed=0, together=None, **_kw):
    """LGREF V2.2 development iteration 2 (amendment 2, d253a43): the
    structural hash without the secondary key. Kept for its runs
    (runs/v22i2_*_dev.json, labelled lgref_v22)."""
    return _lgref_v22(nodes, seed=seed, together=together,
                      _label='lgref_v22_i2', _secondary=False)


def lgref_v22_i1(nodes, seed=0, together=None, **_kw):
    """LGREF V2.2 development iteration 1 (amendment 1, d447c59): the tie
    rule hashes statement text. Kept so its runs (runs/v22c_*_dev.json,
    labelled lgref_v22) keep meaning what they say."""
    return _lgref_v22(nodes, seed=seed, together=together,
                      _tie_keys='text', _label='lgref_v22_i1',
                      _secondary=False)


def lgref_v23_r1(nodes, seed=0, together=None, **_kw):
    """LGREF V2.3 amendment 1 (#532, lgref-v23-declaration.md): frozen
    V2.2 (round 6) run on the value-flow reading of the statements
    (`lgref.identify.v23.semantic_view`). With no view form anywhere the
    nodes are unchanged and the grouping is V2.2's."""
    from lgref.identify import v23
    view, views = v23.semantic_view(nodes)
    if views:
        together = None     # a caller's co-assignment read the literal view
    grouping = _lgref_v22(view, seed=seed, together=together,
                          _label='lgref_v23_r1', _majority='alone',
                          _round5=True, _pure_only=True, _round6=True)
    grouping.info['views'] = sorted(views)
    return grouping


def lgref_v23_r2(nodes, seed=0, together=None, **_kw):
    """LGREF V2.3 amendment 2 (#532): amendment 1's value-flow reading,
    plus (a) plumbing statements left out of the grouping and re-attached
    to the displayed group holding most of their callee's rules, (b) the
    guards over relations identical up to name, (c) a variable never read
    as an action name. With nothing to view, no plumbing and no variable
    move the grouping is V2.2's."""
    from lgref.identify import v23
    view, views, plumbing = v23.analyse(nodes)
    if not views and not plumbing and view is nodes:
        return _lgref_v22(nodes, seed=seed, together=together,
                          _label='lgref_v23_r2', _majority='alone',
                          _round5=True, _pure_only=True, _round6=True)
    keep = [n for n in view if n.index not in plumbing]
    attach = v23.attacher(view, plumbing)
    grouping = _lgref_v22(keep, seed=seed, together=None,
                          _label='lgref_v23_r2', _majority='alone',
                          _round5=True, _pure_only=True, _round6=True,
                          _all_nodes=view, _attach=attach)
    grouping.info['views'] = sorted(views)
    grouping.info['plumbing'] = sorted(plumbing)
    return grouping


def lgref_v23_r3(nodes, seed=0, together=None, **_kw):
    """LGREF V2.3 amendment 3 (#532): amendment 2, plus each unused
    transition copy with a unique twin set aside during grouping and
    re-attached to its twin's group."""
    from lgref.identify import v23
    view, views, aside = v23.analyse(nodes, v23.RULES_R3, with_twins=True)
    if not views and not aside and view is nodes:
        return _lgref_v22(nodes, seed=seed, together=together,
                          _label='lgref_v23_r3', _majority='alone',
                          _round5=True, _pure_only=True, _round6=True)
    keep = [n for n in view if n.index not in aside]
    grouping = _lgref_v22(keep, seed=seed, together=None,
                          _label='lgref_v23_r3', _majority='alone',
                          _round5=True, _pure_only=True, _round6=True,
                          _all_nodes=view,
                          _attach=v23.attacher(view, aside))
    grouping.info['views'] = sorted(views)
    grouping.info['set_aside'] = sorted(aside)
    return grouping


def _lgref_v23_with(nodes, seed, together, rules, label, keep_aliases=()):
    from lgref.identify import v23
    view, views, aside = v23.analyse(nodes, rules, with_twins=True,
                                     keep_aliases=keep_aliases)
    connected = 'connected' in rules              # amendment 9 (F1)
    floor = (2 if 'family_floor_2' in rules else      # amendment 10 (K)
             1 if 'family_floor_1' in rules else None)
    shape = ('own' if 'k_own_state' in rules else      # amendment 11b
             'any' if 'k_any_state' in rules else None)
    if shape:
        floor = 1
    cross = 'no_cross_attach' in rules                # amendment 11a
    checked = 'k_checked' in rules                    # amendment 12a
    if checked:
        floor, shape = 1, 'own'
    if 'k_change' in rules:                           # amendment 12a″
        floor, shape = 1, 'own_change'
    positive = 'k_pos' in rules                       # amendment 12a″ (12g)
    pool = ('owns_frame_tie' if 'pool_tie_guard' in rules else  # 12a⁗
            'owns_frame' if 'pool_frame_ender' in rules else  # 12a‴
            'owns' if 'pool_owns' in rules else         # amendment 12a′
            'static' if 'pool_static' in rules else
            'pool_unkeyed' in rules)                  # amendment 12b
    if not views and not aside and view is nodes:
        return _v23_after(
            _lgref_v22(nodes, seed=seed, together=together,
                       _label=label, _majority='alone',
                       _round5=True, _pure_only=True, _round6=True,
                       _connected=connected, _family_floor=floor,
                       _family_shape=shape, _no_cross=cross,
                       _checked_k=checked, _pool_unkeyed=pool,
                       _family_positive=positive),
            nodes, rules, nodes, seed)
    keep = [n for n in view if n.index not in aside]
    grouping = _lgref_v22(keep, seed=seed, together=None, _label=label,
                          _majority='alone', _round5=True, _pure_only=True,
                          _round6=True, _all_nodes=view,
                          _attach=v23.attacher(view, aside),
                          _connected=connected, _family_floor=floor,
                          _family_shape=shape, _no_cross=cross,
                          _checked_k=checked, _pool_unkeyed=pool,
                          _family_positive=positive)
    grouping.info['views'] = sorted(views)
    grouping.info['set_aside'] = sorted(aside)
    return _v23_after(grouping, view, rules, nodes, seed, aside)


def _v23_after(grouping, view, rules, nodes=None, seed=0, aside=None):
    """Amendment 10b/10c's after-completion steps: K4 ('lone_apart')
    moves a lone action-keyed statement out of a group holding another
    action's keyed statements; K3t ('toggle_pair') merges a toggle
    pair's legal groups."""
    from lgref.identify import v2, v23
    lone = 'lone_apart' in rules or 'lone_apart_pos' in rules
    placing = 'lone_placement' in rules                 # amendment 12k
    if not lone and 'toggle_pair' not in rules and not placing:
        return grouping
    groups = [set(g) for g in grouping.groups]
    core = [set(g) for g in grouping.core]
    if lone:
        keys = v2.rule_keys(view, exclusions=True, parts=True)
        lones = v23.lone_statements(view)
        if 'lone_apart_pos' in rules:                   # amendment 10f
            by_id = {n.node_id: n for n in view}
            lones = {s: k for s, k in lones.items()
                     if v23.reads_action_positively(by_id[s])}
        for sid, key in sorted(lones.items()):
            i = next(j for j, g in enumerate(groups) if sid in g)
            if any(keys.get(o) not in (None, key) for o in groups[i] - {sid}):
                groups[i].discard(sid)
                core[i].discard(sid)
                groups.append({sid})
                core.append({sid})
    if 'toggle_pair' in rules:
        pairs = v23.toggle_pairs(view)
        for b, a in pairs:
            i = next(j for j, g in enumerate(groups) if b in g)
            j = next(k for k, g in enumerate(groups) if a in g)
            if i != j:
                groups[j] |= groups[i]
                core[j] |= core[i]
                groups[i], core[i] = set(), set()
        grouping.info['toggle_pairs'] = pairs
    players = frozenset()
    if placing:                                         # amendment 12k
        from lgref.identify import v23_lone, v23_order
        setup = frozenset(grouping.info.get('setup') or ())
        shown = [frozenset(g) for g in groups if g and not (setup and frozenset(g) == setup)]
        if any(g != c for g, c in zip(groups, core)):
            raise ValueError('12k expects core == groups (as 12j gives)')
        if v23_order.active():                          # V2.3 final amendment (#653)
            shown = v23_order.place_waiting(nodes if nodes is not None else view, view, shown)
            shown = v23_order.place_endings(nodes if nodes is not None else view, shown)
        placed, new_setup, moves = v23_lone.place_lone(nodes if nodes is not None else view,
                                                       shown, setup)
        if v23_order.active():                          # V2.3 final amendment (#653)
            placed = v23_order.join_endings(view, placed)
            placed = v23_order.whole_endings(nodes if nodes is not None else view, placed)
            placed = v23_order.place_stays(view, placed)
            placed = v23_order.place_kept(view, placed)
            placed = v23_order.place_state_helpers(view, placed)
            placed = v23_order.with_their_users(view, placed)
            undivided = [sorted(g) for g in placed]
            placed = v23_order.divide(placed, nodes if nodes is not None else view, seed, view)
            placed = v23_order.strangers_home(nodes if nodes is not None else view, placed)
            placed = v23_order.serve(nodes if nodes is not None else view, placed)
            placed = v23_order.with_carriers(view, placed, v23_order.endings_again(view, placed))
            placed = v23_order.one_state(nodes if nodes is not None else view, view, placed)
            placed = v23_order.lone_records(nodes if nodes is not None else view, placed)
            placed = v23_order.place_effects(view, placed)
            placed = v23_order.messages(nodes if nodes is not None else view, placed)
            placed = v23_order.join_turns(nodes if nodes is not None else view, placed, view, aside)
            placed = v23_order.with_carriers(view, placed, v23_order.one_per_memory(view, placed))
            placed = v23_order.with_carriers(view, placed, v23_order.records_home(view, placed))
            placed = v23_order.with_carriers(view, placed, v23_order.bans_apart(view, placed))
            placed = v23_order.with_carriers(view, placed, v23_order.definition_home(view, placed))
            placed = v23_order.shared_by_two(view, placed)
            placed = v23_order.turns_apart(view, placed, nodes if nodes is not None else (), aside)
            start = set(new_setup)
            placed, new_setup = v23_order.players_with_setup(nodes if nodes is not None else view, placed, new_setup)
            players = frozenset(set(new_setup) - start)
        groups = [set(g) for g in placed] + ([set(new_setup)] if new_setup else [])
        core = [set(g) for g in groups]
        grouping.info = dict(grouping.info)
        if v23_order.active():
            grouping.info['undivided'] = undivided
        grouping.info['setup'] = sorted(new_setup)
        grouping.info['lone_moves'] = [(s_, t if t == 'setup' else list(t)) for s_, t in moves]
    keep = [k for k, g in enumerate(groups) if g]
    groups = [groups[k] for k in keep]
    core = [core[k] for k in keep]
    if not isinstance(grouping, CandidateGrouping):
        return Grouping(grouping.method, groups, grouping.node_ids,
                        core=core, info=grouping.info)
    # keep the ablation pool; rebuild the display candidates and the
    # rule-level context from the changed groups (as _lgref_v22 does)
    from lgref.identify.v2 import Candidate
    info = dict(grouping.info)
    pool = grouping.candidates[:info['n_pool']]
    if players:                     # no candidate of the pool takes the players away either (piece 15)
        pool = [Candidate(c.core - players or c.core, c.shared, c.level, c.context) for c in pool]
    contexts = grouping.contexts[:info['n_pool_contexts']]
    setup = frozenset(info['setup'])
    level_context = [(frozenset(g), frozenset()) for g in groups]
    display = [Candidate(frozenset(g), (), 'display', len(contexts))
               for g in groups if frozenset(g) != setup]
    info['n_candidates'] = len(pool) + len(display)
    return CandidateGrouping(grouping.method, groups, grouping.node_ids,
                             pool + display, contexts + [level_context],
                             core=core, info=info)


def lgref_v23_r4(nodes, seed=0, together=None, **_kw):
    """LGREF V2.3 amendment 4 (#532): amendment 3, plus one-condition
    aliases read as their condition and set aside (full A), and an
    implied legal(R, M) beside does(R, M) not read (B)."""
    from lgref.identify import v23
    return _lgref_v23_with(nodes, seed, together, v23.RULES_R4,
                           'lgref_v23_r4')


def _lgref_v23_safeguarded(nodes, seed, together, rules, label):
    """Amendment 5's fixed point: an alias is read through and set aside
    only if none of its callers is left in a one-statement group."""
    from lgref.identify import v23
    table = v23.aliases([n.raw for n in nodes])
    by_id = {n.node_id: n for n in nodes}
    keep = set()
    while True:
        grouping = _lgref_v23_with(nodes, seed, together, rules, label,
                                   keep_aliases=keep)
        alone = {next(iter(g)) for g in grouping.groups if len(g) == 1}
        offenders = set()
        for name in set(table) - keep:
            for node_id in alone:
                found = set()
                for goal in v23._body(by_id[node_id].raw):
                    v23._collect(goal, found)
                if name in found:
                    offenders.add(name)
        if not offenders:
            grouping.info['kept_aliases'] = sorted(keep)
            return grouping
        keep |= offenders


def lgref_v23_r5(nodes, seed=0, together=None, **_kw):
    """LGREF V2.3 amendment 5 (#532): amendment 4 (full A + B), with the
    safeguard that an alias is read through and set aside only if none of
    its callers is left in a one-statement group; otherwise it is kept as
    written. A fixed point: each round keeps more aliases."""
    from lgref.identify import v23
    return _lgref_v23_safeguarded(nodes, seed, together, v23.RULES_R4,
                                  'lgref_v23_r5')


def lgref_v23_c1(nodes, seed=0, together=None, **_kw):
    """Amendment 8: Full A + P1 (ending-condition aliases kept), B, 7."""
    from lgref.identify import v23
    return _lgref_v23_with(nodes, seed, together, v23.RULES_C1,
                           'lgref_v23_c1')


def lgref_v23_c2(nodes, seed=0, together=None, **_kw):
    """Amendment 8: Full A + P2 (shared-helper aliases kept), B, 7."""
    from lgref.identify import v23
    return _lgref_v23_with(nodes, seed, together, v23.RULES_C2,
                           'lgref_v23_c2')


def lgref_v23_c3(nodes, seed=0, together=None, **_kw):
    """Amendment 8: Full A + P1 + P2, B, 7."""
    from lgref.identify import v23
    return _lgref_v23_with(nodes, seed, together, v23.RULES_C3,
                           'lgref_v23_c3')


def lgref_v23_c3f(nodes, seed=0, together=None, **_kw):
    """Amendment 9: C3 + F1 (no-action pieces of a community must be
    connected) + F2 (a stub naming an action is not plumbing)."""
    from lgref.identify import v23
    return _lgref_v23_with(nodes, seed, together, v23.RULES_C3F,
                           'lgref_v23_c3f')


def lgref_v23_c3fk(nodes, seed=0, together=None, **_kw):
    """Amendment 10: C3F + K (k = 1): an action's own statements withheld
    from families when they would leave it with 1 statement."""
    from lgref.identify import v23
    return _lgref_v23_with(nodes, seed, together, v23.RULES_C3FK,
                           'lgref_v23_c3fk')


def lgref_v23_c3fk2(nodes, seed=0, together=None, **_kw):
    """Amendment 10: K with k = 2."""
    from lgref.identify import v23
    return _lgref_v23_with(nodes, seed, together, v23.RULES_C3FK2,
                           'lgref_v23_c3fk2')


def lgref_v23_c3ft(nodes, seed=0, together=None, **_kw):
    """Amendment 10: C3F + K3t (toggle pair)."""
    from lgref.identify import v23
    return _lgref_v23_with(nodes, seed, together, v23.RULES_C3FT,
                           'lgref_v23_c3ft')


def lgref_v23_c3fkt(nodes, seed=0, together=None, **_kw):
    """Amendment 10: C3F + K (k = 1) + K3t."""
    from lgref.identify import v23
    return _lgref_v23_with(nodes, seed, together, v23.RULES_C3FKT,
                           'lgref_v23_c3fkt')


def lgref_v23_c3fk2t(nodes, seed=0, together=None, **_kw):
    """Amendment 10: C3F + K (k = 2) + K3t."""
    from lgref.identify import v23
    return _lgref_v23_with(nodes, seed, together, v23.RULES_C3FK2T,
                           'lgref_v23_c3fk2t')


def lgref_v23_c3f4(nodes, seed=0, together=None, **_kw):
    """Amendment 10: C3F + K4 (lone statement apart)."""
    from lgref.identify import v23
    return _lgref_v23_with(nodes, seed, together, v23.RULES_C3F4,
                           'lgref_v23_c3f4')


def lgref_v23_c3f4t(nodes, seed=0, together=None, **_kw):
    """Amendment 10: C3F + K4 + K3t."""
    from lgref.identify import v23
    return _lgref_v23_with(nodes, seed, together, v23.RULES_C3F4T,
                           'lgref_v23_c3f4t')


def lgref_v23_c3f4p(nodes, seed=0, together=None, **_kw):
    """Amendment 10f: C3F + K4, only for statements that read their
    action positively."""
    from lgref.identify import v23
    return _lgref_v23_with(nodes, seed, together, v23.RULES_C3F4P,
                           'lgref_v23_c3f4p')


def lgref_v23_c3f4pt(nodes, seed=0, together=None, **_kw):
    """Amendment 10f: C3F + K4 (positive reads only) + K3t."""
    from lgref.identify import v23
    return _lgref_v23_with(nodes, seed, together, v23.RULES_C3F4PT,
                           'lgref_v23_c3f4pt')


def lgref_v23_c3f11a(nodes, seed=0, together=None, **_kw):
    """Amendment 11: C3F + 11a (no cross-action attachment)."""
    from lgref.identify import v23
    return _lgref_v23_with(nodes, seed, together, v23.RULES_C3F11A,
                           'lgref_v23_c3f11a')


def lgref_v23_c3f11b(nodes, seed=0, together=None, **_kw):
    """Amendment 11: C3F + 11b (K for own-state updates only)."""
    from lgref.identify import v23
    return _lgref_v23_with(nodes, seed, together, v23.RULES_C3F11B,
                           'lgref_v23_c3f11b')


def lgref_v23_c3f11bp(nodes, seed=0, together=None, **_kw):
    """Amendment 11: C3F + 11b' (K for any-state updates)."""
    from lgref.identify import v23
    return _lgref_v23_with(nodes, seed, together, v23.RULES_C3F11BP,
                           'lgref_v23_c3f11bp')


def lgref_v23_c3f11c(nodes, seed=0, together=None, **_kw):
    """Amendment 11: C3F + 11a + 11b."""
    from lgref.identify import v23
    return _lgref_v23_with(nodes, seed, together, v23.RULES_C3F11C,
                           'lgref_v23_c3f11c')


def lgref_v23_c3f12a(nodes, seed=0, together=None, **_kw):
    """Amendment 12: C3F + 12a (checked K: 11b's K only for an action
    whose remaining statement sits with no reader of the action)."""
    from lgref.identify import v23
    return _lgref_v23_with(nodes, seed, together, v23.RULES_C3F12A,
                           'lgref_v23_c3f12a')


def lgref_v23_c3f12b(nodes, seed=0, together=None, **_kw):
    """Amendment 12: C3F + 12b (unkeyed fragment pooling)."""
    from lgref.identify import v23
    return _lgref_v23_with(nodes, seed, together, v23.RULES_C3F12B,
                           'lgref_v23_c3f12b')


def lgref_v23_c3f12c(nodes, seed=0, together=None, **_kw):
    """Amendment 12: C3F + 12a + 12b."""
    from lgref.identify import v23
    return _lgref_v23_with(nodes, seed, together, v23.RULES_C3F12C,
                           'lgref_v23_c3f12c')


def lgref_v23_c3f12d(nodes, seed=0, together=None, **_kw):
    """Amendment 12a′: 12c with a pooled group required to own
    something."""
    from lgref.identify import v23
    return _lgref_v23_with(nodes, seed, together, v23.RULES_C3F12D,
                           'lgref_v23_c3f12d')


def lgref_v23_c3f12e(nodes, seed=0, together=None, **_kw):
    """Amendment 12a′: 12c with static table entries never pooled."""
    from lgref.identify import v23
    return _lgref_v23_with(nodes, seed, together, v23.RULES_C3F12E,
                           'lgref_v23_c3f12e')


def lgref_v23_c3f12f(nodes, seed=0, together=None, **_kw):
    """Amendment 12a″: 12d with K withholding only statements that
    change their own state."""
    from lgref.identify import v23
    return _lgref_v23_with(nodes, seed, together, v23.RULES_C3F12F,
                           'lgref_v23_c3f12f')


def lgref_v23_c3f12g(nodes, seed=0, together=None, **_kw):
    """Amendment 12a″: 12f in one pass (no reader check), K's floor
    counting only statements that read the action positively."""
    from lgref.identify import v23
    return _lgref_v23_with(nodes, seed, together, v23.RULES_C3F12G,
                           'lgref_v23_c3f12g')


def lgref_v23_c3f12i(nodes, seed=0, together=None, **_kw):
    """Amendment 12a‴: 12f with a frame statement whose enders share one
    group kept out of the pool."""
    from lgref.identify import v23
    return _lgref_v23_with(nodes, seed, together, v23.RULES_C3F12I,
                           'lgref_v23_c3f12i')


def lgref_v23_c3f12j(nodes, seed=0, together=None, **_kw):
    """Amendment 12a⁗ (#612): 12i with a pooled component kept only if at
    least one member's placement is a tie (within POOL_TIE_EPS)."""
    from lgref.identify import v23
    return _lgref_v23_with(nodes, seed, together, v23.RULES_C3F12J,
                           'lgref_v23_c3f12j')


def lgref_v23_fine(nodes, seed=0, together=None, **_kw):
    """V2.3 with the finer rules asked for on 2027-01-01 (lgref.identify.v23_fine). DRAFT."""
    from lgref.identify import v23_fine
    from lgref.identify import v23_order
    from lgref.identify.clauses import normalize
    forms, gone = v23_fine.plain_logic([n.raw for n in nodes])
    kept = [i for i in range(len(nodes)) if i not in gone]
    if gone or any(forms[i] != nodes[i].raw for i in kept):
        plain = normalize([forms[i] for i in kept])
        out = lgref_v23_c3f12l(plain, seed=seed, fine=True)
        out = v23_order.map_back(out, plain, [nodes[i] for i in kept])
        out.groups = [set(g) for g in out.groups]
        for i in gone:                                      # with the rule it repeats
            k = i
            while k in gone:
                k = gone[k]
            for g in out.groups:
                if nodes[k].node_id in g:
                    g.add(nodes[i].node_id)
        out.node_ids = [n.node_id for n in nodes]
    else:
        out = lgref_v23_c3f12l(nodes, seed=seed, together=together, fine=True)
    return v23_fine.partition(out, nodes)


def lgref_v23_c3f12l(nodes, seed=0, together=None, fine=False, **_kw):
    """V2.3 final amendment (#653): 12k with every order-, name- and position-dependent decision
    replaced by an order-free one (lgref.identify.v23_order). The statements are read again inside
    the amendment's scope, each with its content id; the whole 12k chain runs inside the scope;
    the result is mapped back to the caller's ids. `together` is ignored: a co-assignment made
    outside the scope is over other ids and another start order."""
    from lgref.identify import v23, v23_order
    with v23_order.scope():
        plain, handed = v23_order.permissions(
            v23_order.players_facts(v23_order.facts_by_name(v23_order.category_names(v23_order.without_wrappers([n.raw for n in nodes])))))
        plain = v23_order.without_sure_ranges(plain)

        def reading(own=frozenset(), tables=False):
            """({helper that is a condition of one rule: that rule}, how to group with some of them read inside it,
            {copy: the statement it copies}), as the caller's positions. `own`: helpers not to be taken for copies."""
            named, twin = v23_order.without_copies(plain, own)
            named = dict(enumerate(named))
            once = [i for i in range(len(nodes)) if i not in twin and i not in handed]
            special = {once[i]: once[k] for i, k in v23_order.special_cases([named[i] for i in once]).items()}
            once = [i for i in once if i not in special]
            read, denials = v23_order.named_denials([named[i] for i in once])       # once copies have one name
            named, denials = {**named, **dict(zip(once, read))}, {
                once[i]: {once[k] for k in ks} for i, ks in denials.items()}
            once = [i for i in once if i not in denials]
            read, names = v23_order.read_names([named[i] for i in once])
            named, names = dict(zip(once, read)), {once[i]: {once[k] for k in ks} for i, ks in names.items()}
            once = [i for i in once if i not in names]
            again = {once[i]: once[k] for i, k in v23_order.equal_rules([named[i] for i in once]).items()}
            once = [i for i in once if i not in again]      # they differed only by such a name
            read, parts = v23_order.fold_values([named[i] for i in once])
            named, parts = {**named, **dict(zip(once, read))}, {once[i]: once[k] for i, k in parts.items()}
            once = [i for i in once if i not in parts]
            read, acts = v23_order.moves_as_turn([named[i] for i in once])
            named, acts = {**named, **dict(zip(once, read))}, {once[i]: once[k] for i, k in acts.items()}
            once = [i for i in once if i not in acts]
            read, sides = v23_order.one_for_both(v23_order.turn_by_table([named[i] for i in once]))
            named, sides = {**named, **dict(zip(once, read))}, {once[i]: once[k] for i, k in sides.items()}
            once = [i for i in once if i not in sides]
            whole = [named[i] for i in once]
            read, cases = v23_order.fold_cases(whole)
            # the table of a rule read from its cases may only repeat what the rule says of the variable
            sure = v23_order.without_sure_ranges(read) if cases else read
            read = [a if a == b else c for a, b, c in zip(read, whole, sure)]
            named, cases = {**named, **dict(zip(once, read))}, {once[i]: once[k] for i, k in cases.items()}
            once = [i for i in once if i not in cases]
            read, more = v23_order.fold_helpers([named[i] for i in once])
            named, more = {**named, **dict(zip(once, read))}, {once[i]: once[k] for i, k in more.items()}
            cases = {**{i: more.get(k, k) for i, k in cases.items()}, **more}
            sides = {i: cases.get(k, k) for i, k in sides.items()}
            parts = {i: sides.get(k, cases.get(k, k)) for i, k in parts.items()}
            acts = {i: sides.get(k, cases.get(k, k)) for i, k in acts.items()}
            once = [i for i in once if i not in more]
            spare = {once[i]: {once[k] for k in ks}
                     for i, ks in v23_order.unused_copies([named[i] for i in once]).items()}
            once = [i for i in once if i not in spare]      # nothing in the game uses them

            def within(only=None):
                read, inside = v23_order.within_their_user(
                    [named[i] for i in once], only and {k for k, i in enumerate(once) if i in only}, tables)
                return read, {once[i]: once[k] for i, k in inside.items()}

            def group(only):
                """The grouping with the helpers `only` read inside their rule, and each put beside it."""
                read, inside = within(only) if only else ([named[i] for i in once], {})
                kept = [i for i in once if i not in inside]
                forms = [f for i, f in zip(once, read) if i not in inside]
                view, aside = v23_order.understood(forms, [nodes[i].node_id for i in kept])
                forms, source, rows, about = v23_order.player_cases(forms, [n.raw for n in view])
                about = {nodes[kept[i]].node_id for i in about}
                rows, kept = {kept[i]: {kept[k] for k in ks} for i, ks in rows.items()}, [kept[i] for i in source]
                forms, order = v23_order.standard_form(forms)
                ranked = v23_order.ranked_nodes(forms)
                out = _lgref_v23_with(ranked, seed, None, v23.RULES_C3F12L, 'lgref_v23_c3f12l')
                if fine:
                    from lgref.identify import v23_fine
                    out = v23_fine.refine(out, ranked)
                out = v23_order.map_back(out, ranked, [nodes[kept[i]] for i in order])
                out.node_ids = list(dict.fromkeys(out.node_ids))     # a rule read as two cases is one statement
                out = v23_order.lone_cases(out, about, view, aside)
                out = v23_order.with_twins(out, v23_order.with_most_users(out, rows, nodes), nodes, copies=False,
                                           leaves=False)
                out = v23_order.with_twins(out, inside, nodes, copies=False)
                out = v23_order.with_twins(out, v23_order.with_most_users(out, spare, nodes), nodes, copies=False,
                                           leaves=False)
                for other in (cases, sides, acts, parts, again):         # a case is where the rule it is a case of is
                    out = v23_order.with_twins(out, other, nodes, copies=False)
                out = v23_order.with_twins(out, v23_order.with_most_users(out, names, nodes), nodes, copies=False,
                                           leaves=False)
                out = v23_order.with_twins(out, v23_order.with_most_users(out, denials, nodes), nodes, copies=False,
                                           leaves=False)
                out = v23_order.with_twins(out, special, nodes, copies=False)
                out = v23_order.with_twins(out, twin, nodes)
                return v23_order.with_twins(out, v23_order.with_handed(out, handed, nodes), nodes, copies=False,
                                            leaves=False)
            return within()[1], group, twin
        every, group, copies = reading()
        copied = copies
        grouping, ids = group(frozenset()), [n.node_id for n in nodes]
        near, rules = grouping.info['undivided'], sum(f[0] == '<=' for f in plain)
        own = v23_order.within_their_user(plain)[1]
        # helpers used once that are all copies of others are copied helpers, unless one is there three times or more
        alike = [{i for i, k in copies.items() if k == first} | {first} for first in set(copies.values())]
        # a copy of a helper that others use as well is not used once; two equal conditions, each pulled out of its rule, are (2026-12-30)
        pairs = set().union(*(c for c in alike if len(c) == 2 and not c <= set(own)))
        many = len(set(own) - pairs) >= v23_order.PULLED_OUT * rules and (every or any(len(c) > 2 and c & set(own) for c in alike))
        if many or any(not any(ids[i] in g and ids[k] in g for g in near) for i, k in every.items()):
            # many such helpers, or one that the grouping took from its rule: conditions pulled out of the rules under
            # names of their own have changed what looks alike, so they are all read inside; not if that leaves another
            # statement alone
            if many:
                own = v23_order.within_their_user(plain, tables=True)[1]
                every, group, again_copied = reading(frozenset(plain[i][1][0] for i in own), tables=True)
            whole = group(frozenset(every))
            lone = lambda g: {s for x in g.groups if len(x) == 1 for s in x}
            if lone(whole) <= lone(grouping):
                grouping, copied = whole, again_copied if many else copies
        grouping = v23_order.settle(grouping, nodes, copied, handed)
    place = {n.node_id: k for k, n in enumerate(nodes)}
    grouping.node_ids = sorted(grouping.node_ids, key=place.__getitem__)       # the caller's order
    # the display notes name groups by number: made again from the final groups, in the caller's names
    from lgref.identify import v2
    grouping.info['also_used_by'] = v2.also_used_by(nodes, grouping.groups)
    grouping.info['fact_headings'] = v2.fact_headings(nodes, grouping.groups)
    with v23_order.scope():
        return v23_order.shared_helpers(grouping, nodes)


def lgref_v23_c3f12k(nodes, seed=0, together=None, **_kw):
    """Amendment 12k (#634): 12j, then each statement left alone in a group
    joins the group of the statements that use it, or else the one group
    that changes a fluent it reads; a lone role fact joins the setup group
    (lgref.identify.v23_lone)."""
    from lgref.identify import v23
    return _lgref_v23_with(nodes, seed, together, v23.RULES_C3F12K,
                           'lgref_v23_c3f12k')


#: The development method frozen as V2.3 (lgref-v23-freeze.md): the one
#: place that says which it is. `lgref_v23` and `random_matched_v23`
#: follow it.
V23_FROZEN = 'lgref_v23_c3f12l'


def lgref_v23(nodes, seed=0, together=None, **_kw):
    """LGREF V2.3, FROZEN (lgref-v23-freeze.md): the development method
    named by `V23_FROZEN` (the order-free amendment 12l, #653), the same
    grouping under V2.3's own name. V2.3 was first frozen as 12k at
    e3e9d35 (#634); 12k keeps its development name and its records
    (runs/final_12k)."""
    grouping = V2_METHODS[V23_FROZEN](nodes, seed=seed, together=together)
    grouping.method = 'lgref_v23'
    return grouping


def lgref_v23_r7a(nodes, seed=0, together=None, **_kw):
    """Amendment 7 (fluent-flow reading) on r4 (full A + B)."""
    from lgref.identify import v23
    return _lgref_v23_with(nodes, seed, together, v23.RULES_R7A,
                           'lgref_v23_r7a')


def lgref_v23_r7b(nodes, seed=0, together=None, **_kw):
    """Amendment 7 on r5 (full A + safeguard + B)."""
    from lgref.identify import v23
    return _lgref_v23_safeguarded(nodes, seed, together, v23.RULES_R7A,
                                  'lgref_v23_r7b')


def lgref_v23_r7c(nodes, seed=0, together=None, **_kw):
    """Amendment 7 on r4n (narrow A + B)."""
    from lgref.identify import v23
    return _lgref_v23_with(nodes, seed, together, v23.RULES_R7C,
                           'lgref_v23_r7c')


def lgref_v23_r7d(nodes, seed=0, together=None, **_kw):
    """Amendment 7 on r6k (keyword-only A + B)."""
    from lgref.identify import v23
    return _lgref_v23_with(nodes, seed, together, v23.RULES_R7D,
                           'lgref_v23_r7d')


def lgref_v23_r6k(nodes, seed=0, together=None, **_kw):
    """LGREF V2.3 amendment 6 (#532): amendment 3, plus aliases read
    through only when their single literal is a keyword read (true, does,
    legal), and B."""
    from lgref.identify import v23
    return _lgref_v23_with(nodes, seed, together, v23.RULES_R6K,
                           'lgref_v23_r6k')


def lgref_v23_r4n(nodes, seed=0, together=None, **_kw):
    """Amendment 4's declared fallback: narrow A (aliases without
    constants only) and B."""
    from lgref.identify import v23
    return _lgref_v23_with(nodes, seed, together, v23.RULES_R4N,
                           'lgref_v23_r4n')


def random_matched_v22(nodes, seed=0, reference=None, **_kw):
    """V0 re-drawn to V2.2's shapes: `random_matched_v2`'s permutation
    applied to V2.2's output. `reference` defaults to V2.2 at seed 0."""
    return random_matched_v2(
        nodes, seed=seed, reference=reference or lgref_v22(nodes, seed=0),
        _label='random_matched_v22')


def random_matched_v23(nodes, seed=0, reference=None, **_kw):
    """V0 re-drawn to V2.3's shapes: `random_matched_v2`'s permutation
    applied to frozen V2.3's output. `reference` defaults to V2.3 at
    seed 0 (the experiments runner passes V2.3 at the same seed, as for
    `random_matched_v22`)."""
    return random_matched_v2(
        nodes, seed=seed, reference=reference or lgref_v23(nodes, seed=0),
        _label='random_matched_v23')


V2_METHODS = collections.OrderedDict([
    ('lgref_v2', lgref_v2),
    ('random_matched_v2', random_matched_v2),
    ('v2_community_level', v2_community_level),
    ('lgref_v21', lgref_v21),
    ('random_matched_v21', random_matched_v21),
    ('lgref_v21_a1', lgref_v21_a1),
    ('random_matched_v21_a1', random_matched_v21_a1),
    ('lgref_v21_ra', lgref_v21_ra),
    ('random_matched_v21_ra', random_matched_v21_ra),
    ('lgref_v22_f1', lgref_v22_f1),
    ('lgref_v22_i1', lgref_v22_i1),
    ('lgref_v22_i2', lgref_v22_i2),
    ('lgref_v22_r3', lgref_v22_r3),
    ('lgref_v22_r5', lgref_v22_r5),
    ('lgref_v22_r5b', lgref_v22_r5b),
    ('lgref_v22_r6', lgref_v22_r6),
    ('lgref_v22_r7', lgref_v22_r7),
    ('lgref_v23_r1', lgref_v23_r1),
    ('lgref_v23_r2', lgref_v23_r2),
    ('lgref_v23_r3', lgref_v23_r3),
    ('lgref_v23_r4', lgref_v23_r4),
    ('lgref_v23_r4n', lgref_v23_r4n),
    ('lgref_v23_r5', lgref_v23_r5),
    ('lgref_v23_r6k', lgref_v23_r6k),
    ('lgref_v23_r7a', lgref_v23_r7a),
    ('lgref_v23_r7b', lgref_v23_r7b),
    ('lgref_v23_r7c', lgref_v23_r7c),
    ('lgref_v23_r7d', lgref_v23_r7d),
    ('lgref_v23_c1', lgref_v23_c1),
    ('lgref_v23_c2', lgref_v23_c2),
    ('lgref_v23_c3', lgref_v23_c3),
    ('lgref_v23_c3f', lgref_v23_c3f),
    ('lgref_v23_c3fk', lgref_v23_c3fk),
    ('lgref_v23_c3fk2', lgref_v23_c3fk2),
    ('lgref_v23_c3ft', lgref_v23_c3ft),
    ('lgref_v23_c3fkt', lgref_v23_c3fkt),
    ('lgref_v23_c3fk2t', lgref_v23_c3fk2t),
    ('lgref_v23_c3f4', lgref_v23_c3f4),
    ('lgref_v23_c3f4t', lgref_v23_c3f4t),
    ('lgref_v23_c3f4p', lgref_v23_c3f4p),
    ('lgref_v23_c3f4pt', lgref_v23_c3f4pt),
    ('lgref_v23_c3f11a', lgref_v23_c3f11a),
    ('lgref_v23_c3f11b', lgref_v23_c3f11b),
    ('lgref_v23_c3f11bp', lgref_v23_c3f11bp),
    ('lgref_v23_c3f11c', lgref_v23_c3f11c),
    ('lgref_v23_c3f12a', lgref_v23_c3f12a),
    ('lgref_v23_c3f12b', lgref_v23_c3f12b),
    ('lgref_v23_c3f12c', lgref_v23_c3f12c),
    ('lgref_v23_c3f12d', lgref_v23_c3f12d),
    ('lgref_v23_c3f12e', lgref_v23_c3f12e),
    ('lgref_v23_c3f12f', lgref_v23_c3f12f),
    ('lgref_v23_c3f12g', lgref_v23_c3f12g),
    ('lgref_v23_c3f12i', lgref_v23_c3f12i),
    ('lgref_v23_c3f12j', lgref_v23_c3f12j),
    ('lgref_v23_c3f12k', lgref_v23_c3f12k),
    ('lgref_v23_c3f12l', lgref_v23_c3f12l),
    ('lgref_v23_fine', lgref_v23_fine),
    ('lgref_v22_maj_all', lgref_v22_maj_all),
    ('lgref_v22_maj_alone', lgref_v22_maj_alone),
    ('lgref_v22', lgref_v22),
    ('random_matched_v22', random_matched_v22),
    ('lgref_v23', lgref_v23),
    ('random_matched_v23', random_matched_v23),
])

SEEDED = SEEDED | frozenset(V2_METHODS)


def run(method, nodes, seed=0, **kw):
    from lgref.identify.heldout_guard import refuse_heldout
    refuse_heldout(nodes)       # Paper A's held-out games stay unseen
    if method in V2_METHODS:
        return V2_METHODS[method](nodes, seed=seed, **kw)
    if method in POSTFREEZE:
        return POSTFREEZE[method](nodes, seed=seed, **kw)
    if method in RATING_ONLY:
        return RATING_ONLY[method](nodes, seed=seed, **kw)
    return METHODS[method](nodes, seed=seed, **kw)
