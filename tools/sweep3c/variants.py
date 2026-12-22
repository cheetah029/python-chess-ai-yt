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
        elif kind == 'algo':
            cluster._base_communities = _igraph_detector(name)
            notes.append('algo=' + name)
        else:
            raise ValueError(kind)
    return '; '.join(notes)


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
    for a in ('leiden', 'infomap', 'walktrap', 'fastgreedy', 'label_propagation', 'leading_eigenvector'):
        out['algo_' + a] = [('algo', a, '')]
    return out


ALL = None


def get(name):
    global ALL
    if ALL is None:
        ALL = build()
    return ALL[name]
