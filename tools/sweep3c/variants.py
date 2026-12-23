"""Sweep variants of frozen-candidate V2.3 (12k), applied in place before
grouping (#645). A variant is a list of (kind, name, value):

- ('weight', edge, w): v2.WEIGHTS[edge] = w (every V2 graph reads it);
- ('const', 'module.NAME', v): the module constant, AND every function
  default in that module whose parameter `param` is bound to the old
  value (defaults are bound at definition time, so setting the constant
  alone would not reach them);
- ('algo', name, ''): the community detector inside the same pipeline
  (cluster._base_communities), from igraph.

The registry `ALL` is the one-at-a-time list of the plan.
"""
import importlib
import inspect

from lgref.identify import cluster, v2

# constant -> (module, parameter names whose defaults carry it)
CONSTS = {
    'v2.CONSENSUS_RUNS': ('runs',),
    'v2.CONSENSUS_THRESHOLD': (),
    'v2.POOL_TIE_EPS': (),
    'cluster.COVERAGE_TOLERANCE': ('tolerance',),
    'cluster.DEFAULT_OVERLAP_THRESHOLD': ('overlap_threshold',),
    'graph.UBIQUITOUS_READ_FRACTION': (),
    'graph.MIN_CLAUSES_FOR_UBIQUITY_CUT': (),
    'v2.SPLIT_RULE': (),
}
# calibrate_resolution's bounds have no module constant
BOUNDS = ('lo', 'hi', 'steps')


def _module(short):
    return importlib.import_module('lgref.identify.' + short)


def _patch_defaults(mod, params, old, new):
    hit = 0
    for _, fn in inspect.getmembers(mod, inspect.isfunction):
        if fn.__module__ != mod.__name__ or not fn.__defaults__:
            continue
        names = list(inspect.signature(fn).parameters)
        pos = [n for n in names if inspect.signature(fn).parameters[n].default is not inspect._empty]
        d = list(fn.__defaults__)
        offset = len(d) - len(pos)
        for i, n in enumerate(pos):
            if n in params and d[offset + i] == old:
                d[offset + i] = new
                hit += 1
        fn.__defaults__ = tuple(d)
    return hit


def _igraph_detector(name):
    ig = importlib.import_module('igraph')

    def detect(g, resolution, seed):
        import random as _r
        order = g.graph.get('order') or {n: i for i, n in enumerate(g.nodes)}
        names = sorted(g.nodes, key=order.__getitem__)
        index = {n: i for i, n in enumerate(names)}
        edges, weights = [], []
        for a, b, data in sorted(g.edges(data=True), key=lambda e: (index[e[0]], index[e[1]])):
            edges.append((index[a], index[b]))
            weights.append(data['weight'])
        G = ig.Graph(n=len(names), edges=edges)
        G.es['weight'] = weights
        ig.set_random_number_generator(_r.Random(seed))
        try:
            if name == 'leiden':
                cl = G.community_leiden(objective_function='modularity', weights='weight',
                                        resolution=resolution, n_iterations=-1)
            elif name == 'infomap':
                cl = G.community_infomap(edge_weights='weight')
            elif name == 'walktrap':
                cl = G.community_walktrap(weights='weight').as_clustering()
            elif name == 'fastgreedy':
                cl = G.community_fastgreedy(weights='weight').as_clustering()
            elif name == 'label_propagation':
                cl = G.community_label_propagation(weights='weight')
            elif name == 'leading_eigenvector':
                cl = G.community_leading_eigenvector(weights='weight')
            else:
                raise ValueError(name)
        finally:
            ig.set_random_number_generator(_r)
        comms = [sorted((names[i] for i in c), key=order.__getitem__) for c in cl if c]
        covered = {n for c in comms for n in c}
        comms += [[n] for n in names if n not in covered]   # isolated nodes, as Louvain gives
        return sorted(comms, key=lambda c: (-len(c), order[c[0]]))
    return detect


def apply(spec):
    """Apply one variant; returns a short log line."""
    notes = []
    for kind, name, value in spec:
        if kind == 'weight':
            assert name in v2.WEIGHTS, name
            v2.WEIGHTS[name] = float(value)
            notes.append('%s=%s' % (name, value))
        elif kind == 'const':
            short, const = name.split('.')
            mod = _module(short)
            old = getattr(mod, const)
            new = type(old)(value)
            setattr(mod, const, new)
            hit = _patch_defaults(mod, CONSTS[name], old, new)
            notes.append('%s=%s (%d defaults)' % (name, new, hit))
        elif kind == 'bound':
            assert name in BOUNDS, name
            hit = _patch_defaults(cluster, (name,), {'lo': 0.5, 'hi': 64.0, 'steps': 10}[name],
                                  type({'lo': 0.5, 'hi': 64.0, 'steps': 10}[name])(value))
            assert hit == 1, hit
            notes.append('resolution %s=%s' % (name, value))
        elif kind == 'patch':
            _PATCHES[name]()
            notes.append('patch=' + name)
        elif kind == 'algo':
            cluster._base_communities = _igraph_detector(name)
            notes.append('algo=' + name)
        else:
            raise ValueError(kind)
    return '; '.join(notes)


# ---- amendment 9's declared alternatives (added 2026-12-22, after the freeze) ----
_F1 = {'pieces': [], 'singles': set()}


def _track_f1():
    """Wrap v2.key_level so the F1 split of each community's unkeyed remainder is recorded:
    'pieces' = the 2+ pieces other than the largest of a remainder that split, 'singles' = its
    one-statement pieces. Reset at every call (identify calls key_level once, then attach)."""
    from lgref.identify import v2
    if getattr(v2.key_level, '_sweep', False):
        return
    orig = v2.key_level

    def key_level(communities, setup, keys, adjacency=None):
        _F1['pieces'], _F1['singles'] = [], set()
        if adjacency is not None:
            setup_ = frozenset(setup)
            keyed = set()
            by_key = {}
            for n, key in keys.items():
                if n not in setup_:
                    by_key.setdefault(key, set()).add(n)
            keyed = set().union(*by_key.values()) if by_key else set()
            for core, _shared in communities:
                rest = set(core) - setup_ - keyed
                if not rest:
                    continue
                pieces = v2.connected_pieces(rest, adjacency)
                if len(pieces) < 2:
                    continue
                big = sorted((p for p in pieces if len(p) > 1), key=lambda p: (-len(p), sorted(p)))
                _F1['pieces'].extend(frozenset(p) for p in big[1:])
                _F1['singles'].update(next(iter(p)) for p in pieces if len(p) == 1)
        return orig(communities, setup, keys, adjacency)
    key_level._sweep = True
    v2.key_level = key_level


def _p_f1_positive():
    """Connectivity = only edges with positive C7 weight (the weighted graph), not any typed edge."""
    from lgref.identify import cluster, graph, v2
    orig = graph.ClauseGraph.neighbours

    def neighbours(self, node_id, kinds=None):
        wg = self.__dict__.get('_sweep_wg')
        if wg is None:
            wg = cluster.weighted_graph(self, v2.WEIGHTS)
            self.__dict__['_sweep_wg'] = wg
        return [y for y in orig(self, node_id, kinds)
                if wg.has_edge(node_id, y) and wg[node_id][y]['weight'] > 0]
    graph.ClauseGraph.neighbours = neighbours


def _p_f1_final():
    """F1 splits every group of the final level (after C11'), and C11' runs again on the pieces."""
    from lgref.identify import v2
    from lgref.identify.graph import ClauseGraph
    orig = v2.attach

    def attach(rule_level, setup, node_ids, g, **kw):
        groups, shared, orphans = orig(rule_level, setup, node_ids, g, **kw)
        nodes = kw.get('pool_nodes')
        if nodes is None:
            return groups, shared, orphans
        cg = ClauseGraph(nodes)
        adj = {n.node_id: set(cg.neighbours(n.node_id)) for n in nodes}
        setup_ = frozenset(setup)
        pieces = []
        for grp in groups:
            if frozenset(grp) == setup_:
                continue
            pieces.extend(v2.connected_pieces(set(grp), adj))
        if len(pieces) == len([x for x in groups if frozenset(x) != setup_]):
            return groups, shared, orphans
        return orig(pieces + ([set(setup_)] if setup_ else []), setup, node_ids, g, **kw)
    v2.attach = attach


def _p_f1_piece_unit():
    """A 2+ piece of a split remainder (all but the largest) is also re-attached through C11' as a
    unit: it joins the group of 2+ (not itself such a piece) at its highest positive mean C7
    weight; ties by the smallest sorted member list; all decided at once."""
    from lgref.identify import v2
    _track_f1()
    orig = v2.attach

    def attach(rule_level, setup, node_ids, g, **kw):
        marked = set(_F1['pieces'])
        setup_ = frozenset(setup)
        units = [frozenset(u) for u in rule_level]
        targets = [u for u in units if len(u) > 1 and u != setup_ and u not in marked]
        moves = {}
        for u in units:
            if u not in marked:
                continue
            best = None
            for t in targets:
                a = v2.affinity_weight(u, t, None, g)
                if a <= (0.0,):
                    continue
                if best is None or a > best[0] or (a == best[0] and sorted(t) < sorted(best[1])):
                    best = (a, t)
            if best is not None:
                moves[u] = best[1]
        if not moves:
            return orig(rule_level, setup, node_ids, g, **kw)
        grow = {}
        for u, t in moves.items():
            grow.setdefault(t, set()).update(u)
        level = []
        for u in units:
            if u in moves:
                continue
            level.append(set(u) | grow.get(u, set()))
        return orig(level, setup, node_ids, g, **kw)
    v2.attach = attach


def _p_f1_strongest():
    """A one-statement piece of a split remainder re-attaches to the group of its strongest single
    C7 edge (max, not mean). Applied through v2.affinity_weight for those fragments only."""
    from lgref.identify import v2
    _track_f1()
    orig = v2.affinity_weight

    def affinity_weight(a, b, together, g, runs=v2.CONSENSUS_RUNS):
        if len(a) == 1 and next(iter(a)) in _F1['singles']:
            x = next(iter(a))
            w = [g[x][y]['weight'] for y in b if g.has_edge(x, y)]
            return (round(max(w) if w else 0.0, v2._DIGITS),)
        return orig(a, b, together, g, runs)
    v2.affinity_weight = affinity_weight


def _p_f2_all():
    """F2's test: a stub is not plumbing only if EVERY `does` move is a term (declared: if any is).
    The declaration's table lists 'any' as the alternative, which is the declared rule itself
    (not plumbing unless every move is a variable = not plumbing if any move is a term); the
    distinct alternative is 'all'."""
    from lgref.identify import v23

    def _names_an_action(form):
        does = [g for g in v23._body(form) if isinstance(g, tuple) and len(g) == 3 and g[0] == 'does']
        return bool(does) and all(not v23._is_var(g[2]) for g in does)
    v23._names_an_action = _names_an_action


_PATCHES = {'f1_positive': _p_f1_positive, 'f1_final': _p_f1_final,
            'f1_piece_unit': _p_f1_piece_unit, 'f1_strongest': _p_f1_strongest,
            'f2_all': _p_f2_all}


def _w(edge, x):
    return ('weight', edge, x)


def build():
    """The one-at-a-time list (plan section 3): name -> spec."""
    out = {}
    base = dict(v2.WEIGHTS)
    for edge in ('legality', 'shared_state', 'same_head', 'temporal', 'predicate'):
        for f in (0.0, 0.5, 2.0):
            out['w_%s_x%s' % (edge, f)] = [_w(edge, base[edge] * f)]
    out['w_all_equal'] = [_w(e, 1.0) for e in ('legality', 'shared_state', 'same_head', 'temporal', 'predicate')]
    for edge, vals in (('terminal', (0.25, 0.5)), ('co_activation', (0.5, 1.0)), ('co_use', (0.5, 1.0))):
        for x in vals:
            out['w_%s_%s' % (edge, x)] = [_w(edge, x)]
    for x in (0.04, 0.06, 0.10, 0.12, 0.16):
        out['hub_%s' % x] = [('const', 'graph.UBIQUITOUS_READ_FRACTION', x)]
    for x in (0.0, 0.01, 0.02, 0.05, 0.10):
        out['cov_tol_%s' % x] = [('const', 'cluster.COVERAGE_TOLERANCE', x)]
    out['res_wide'] = [('bound', 'lo', 0.25), ('bound', 'hi', 128.0)]
    for s in (6, 14):
        out['res_steps_%d' % s] = [('bound', 'steps', s)]
    for r in (4, 8, 32, 64):
        out['runs_%d' % r] = [('const', 'v2.CONSENSUS_RUNS', r)]
    for t in (0.5, 0.6, 0.7, 0.8, 0.95, 1.0):
        out['share_%s' % t] = [('const', 'v2.CONSENSUS_THRESHOLD', t)]
    for e in (0.0, 0.0625, 0.1):
        out['tie_eps_%s' % e] = [('const', 'v2.POOL_TIE_EPS', e)]
    for x in (0.1, 0.5, 0.75):   # added 2026-12-22 after the freeze: never varied before
        out['overlap_%s' % x] = [('const', 'cluster.DEFAULT_OVERLAP_THRESHOLD', x)]
    for n in (10, 30, 40):
        out['ubiq_min_%d' % n] = [('const', 'graph.MIN_CLAUSES_FOR_UBIQUITY_CUT', n)]
    out['split_largest'] = [('const', 'v2.SPLIT_RULE', 'largest')]
    for name in _PATCHES:
        out['a9_' + name] = [('patch', name, '')]
    for a in ('leiden', 'infomap', 'walktrap', 'fastgreedy', 'label_propagation', 'leading_eigenvector'):
        out['algo_' + a] = [('algo', a, '')]
    return out


ALL = None


def get(name):
    global ALL
    if ALL is None:
        ALL = build()
    return ALL[name]
