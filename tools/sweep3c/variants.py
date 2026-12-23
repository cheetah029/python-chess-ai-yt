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
    # Import every module whose defaults bind module constants BEFORE any change, so a 'src' edit
    # and a 'const' change are never order-dependent (methods.detect binds
    # cluster.DEFAULT_OVERLAP_THRESHOLD at import).
    importlib.import_module('lgref.bench.methods')
    importlib.import_module('lgref.bench.experiments')
    notes, src_edits = [], []
    # Order of application: values and helpers first, then every source edit (batched below, before
    # any wrapper), then the wrappers ('patch', 'ident', 'plumbtie', 'algo'), so an edit is always
    # made to the original function and a wrapper always wraps the edited one.
    late = [x for x in spec if x[0] in ('patch', 'ident', 'plumbtie', 'algo')]
    spec = [x for x in spec if x[0] not in ('patch', 'ident', 'plumbtie', 'algo')]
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
        elif kind == 'src':                 # name: 'module:line', value: (old, new); applied together below
            mod_name, line = name.rsplit(':', 1)
            src_edits.append((mod_name, int(line), value[0], value[1]))
            notes.append('%s:%s %r->%r' % (mod_name, line, value[0], value[1]))
        elif kind == 'setattr':             # name: 'module:attr', value: an object
            mod_name, attr = name.rsplit(':', 1)
            setattr(importlib.import_module(mod_name), attr, value)
            notes.append('%s.%s set' % (mod_name, attr))
        elif kind == 'ident':               # force one v2.identify keyword on every call
            _force_identify(name, value)
            notes.append('identify(%s=%r)' % (name, value))
        elif kind == 'patch':
            (_PATCHES.get(name) or _PATCHES_LATE[name])()
            notes.append('patch=' + name)
        elif kind == 'plumbtie':
            notes.append(_plumb_tie_patch())
        elif kind == 'algo':
            cluster._base_communities = _igraph_detector(name)
            notes.append('algo=' + name)
        else:
            raise ValueError(kind)
    if src_edits:                           # every edit of one module recompiled at once
        from tools.sweep3c import srcpatch
        notes.append('rebound: ' + ','.join(srcpatch.patch(src_edits)))
    for kind, name, value in late:
        if kind == 'ident':
            _force_identify(name, value)
            notes.append('identify(%s=%r)' % (name, value))
        elif kind == 'patch':
            (_PATCHES.get(name) or _PATCHES_LATE[name])()
            notes.append('patch=' + name)
        elif kind == 'plumbtie':
            notes.append(_plumb_tie_patch())
        elif kind == 'algo':
            cluster._base_communities = _igraph_detector(name)
            notes.append('algo=' + name)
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


def _p_lone_writers_first():
    """12k: try the writer step before the users step (a lone statement with users that fails the
    writer step still tries the users step)."""
    from tools.sweep3c import srcpatch
    from lgref.identify import v23_lone

    def writer_ok(flow, groups, k, s):
        reads = flow.reads.get(s, set())
        writers = {j for j, grp in enumerate(groups)
                   if j != k and any(flow.writes.get(x, set()) & reads for x in grp)}
        return bool(reads) and len(writers) == 1 and len(groups[next(iter(writers))]) >= 2
    v23_lone._sweep_writer_ok = writer_ok
    srcpatch.patch([('lgref.identify.v23_lone', 159, 'if users:',
                     'if users and not _sweep_writer_ok(flow, groups, k, s):')])


_PATCHES = {'f1_positive': _p_f1_positive, 'f1_final': _p_f1_final,
            'f1_piece_unit': _p_f1_piece_unit, 'f1_strongest': _p_f1_strongest,
            'f2_all': _p_f2_all, 'lone_writers_first': _p_lone_writers_first}




# ---- amendment 2 (a)'s declared alternative (added 2026-12-22, after the freeze) ----
# 12k: a plumbing stub joins the group holding most of its callee's rules; a TIE goes to the group
# holding the lowest-positioned such rule. Alternative: on a tie, keep the stub in the grouping
# (not set aside), as F2 does for action-naming stubs. Two passes: pass 1 is 12k and records the
# tied stubs; pass 2 deletes them from the plumbing map (as `plumb_action` does), so they are
# grouped as ordinary statements.
_TIES = set()
_KEEP = set()


def _plumb_tie_patch():
    from lgref.identify import v23
    from lgref.bench import methods as M
    orig_analyse = v23.analyse

    def analyse(nodes, *a, **k):
        view, views, plumbing = orig_analyse(nodes, *a, **k)
        for i in list(plumbing):
            if i in _KEEP:
                del plumbing[i]
        return view, views, plumbing

    def attacher(view, plumbing):
        by_index = {n.index: n for n in view}
        defined = {}
        for n in view:
            head = v23._name(v23._head(getattr(n, 'original_raw', n.raw)))
            if head:
                defined.setdefault(head, []).append(n.index)

        def attach(groups):
            groups = [set(g) for g in groups]
            for stub_index in sorted(plumbing):
                callee = plumbing[stub_index]
                if isinstance(callee, int):
                    members = [by_index[callee].node_id]
                elif isinstance(callee, tuple):
                    members = [by_index[i].node_id for i in callee[1] if i not in plumbing]
                else:
                    members = [by_index[i].node_id for i in sorted(defined.get(callee, []))
                               if i not in plumbing]
                best, counts = None, []
                for kk, group in enumerate(groups):
                    count = sum(1 for m in members if m in group)
                    if not count:
                        continue
                    counts.append(count)
                    first = min(members.index(m) for m in members if m in group)
                    rank = (-count, first)
                    if best is None or rank < best[0]:
                        best = (rank, kk)
                if isinstance(callee, str) and counts and counts.count(max(counts)) > 1:
                    _TIES.add(stub_index)
                node_id = by_index[stub_index].node_id
                if best is None:
                    groups.append({node_id})
                else:
                    groups[best[1]].add(node_id)
            return groups
        return attach

    v23.analyse = analyse
    v23.attacher = attacher
    orig = M.V2_METHODS['lgref_v23_c3f12k']

    def two_pass(nodes, seed=0, together=None, **kw):
        _KEEP.clear(); _TIES.clear()
        first = orig(nodes, seed=seed, together=None, **kw)
        import sys as _s
        print('plumbing ties kept:', sorted(_TIES), file=_s.stderr, flush=True)
        if not _TIES:
            return first
        _KEEP.update(_TIES)
        try:
            return orig(nodes, seed=seed, together=None, **kw)
        finally:
            _KEEP.clear()
    M.V2_METHODS['lgref_v23_c3f12k'] = two_pass
    return 'plumbing tie: keep the stub in the grouping (two passes)'


def _force_identify(key, value):
    from lgref.identify import v2
    orig = v2.identify
    import inspect as _inspect
    assert key in _inspect.signature(orig).parameters, key

    def identify(nodes, **kw):
        kw[key] = value
        return orig(nodes, **kw)
    identify._sweep_forced = (key, value)
    v2.identify = identify


def _major_home(users, home):
    """12k step 1 alternative: the group holding more than half of the users, else None."""
    import collections as _c
    count = _c.Counter(j for x in users for j in home.get(x, ()))
    if not count:
        return None
    (j, n), = count.most_common(1)
    return j if 2 * n > len(users) and list(count.values()).count(n) == 1 else None


def _single_link(a, b, g):
    w = [g[x][y]['weight'] if g.has_edge(x, y) else 0.0 for x in a for y in b]
    return max(w) if w else 0.0


def _complete_link(a, b, g):
    w = [g[x][y]['weight'] if g.has_edge(x, y) else 0.0 for x in a for y in b]
    return min(w) if w else 0.0


def _affinity_link(fn):
    def affinity_weight(a, b, together, g, runs=None):
        from lgref.identify import v2
        return (round(fn(a, b, g), v2._DIGITS),)
    return affinity_weight


def _content_order(nodes, rounds=3):
    """Batch 3 (4): the statements sorted by a content key that reads no position and no name:
    V2.2's structural signature, refined `rounds` times by the sorted (edge type, neighbour key)
    pairs of the typed graph (Weisfeiler-Lehman). Statements whose keys still tie keep their
    file order (sorted() is stable): that residual order dependence is disclosed."""
    import hashlib
    from lgref.identify import v2
    from lgref.identify.graph import ClauseGraph
    cg = ClauseGraph(list(nodes))
    nbr = {n.node_id: [] for n in nodes}
    for kind in sorted(cg.edges):
        for a, b in cg.edges[kind]:
            nbr[a].append((kind, b))
            nbr[b].append((kind, a))
    label = {n.node_id: v2.structural_signature(n) for n in nodes}
    for _ in range(rounds):
        label = {i: hashlib.sha256((label[i] + '|' + '|'.join(sorted(k + ':' + label[o] for k, o in nbr[i])))
                                   .encode('utf-8')).hexdigest() for i in label}
    return sorted(nodes, key=lambda n: label[n.node_id])


def _group_hash(group, sig):
    import hashlib
    h = hashlib.sha256()
    for t in sorted(sig[x] for x in group):
        h.update(t.encode('utf-8') + b'\n')
    return h.hexdigest()


_WG = {}


def _wgraph(nodes):
    from lgref.identify import cluster, v2
    from lgref.identify.graph import ClauseGraph
    key = id(nodes)
    if key not in _WG:
        _WG.clear()
        _WG[key] = (cluster.weighted_graph(ClauseGraph(list(nodes)), v2.WEIGHTS),
                    {n.node_id: v2.structural_signature(n) for n in nodes}, nodes)
    return _WG[key]


def _gg_alt(mode):
    """Batch 3 (3): place_alone's generic_group when 2+ groups hold the action's subject-free keyed
    statements (12k takes the first in level order)."""
    def gg(groups, keys, action, s, nodes):
        cands = [k for k, u in enumerate(groups)
                 if len(u) > 1 and any(keys.get(x) == (action, None) for x in u)]
        if len(cands) <= 1:
            return cands[0] if cands else None
        if mode == 'unique':
            return None
        g, sig, _n = _wgraph(nodes)
        if mode == 'total':
            def tot(k):
                return round(sum(g[s][y]['weight'] for y in groups[k] if g.has_edge(s, y)), 12)
            best = max(tot(k) for k in cands)
            top = [k for k in cands if tot(k) == best]
            return top[0] if len(top) == 1 else None
        if mode == 'larger_hash':
            size = max(len(groups[k]) for k in cands)
            top = sorted((_group_hash(groups[k], sig), k) for k in cands if len(groups[k]) == size)
            return top[0][1] if len(top) == 1 or top[0][0] != top[1][0] else None
        raise ValueError(mode)
    return gg


import collections as _collections
_TIES = _collections.Counter()


def _attacher_alt(mode):
    """Batch 3 (1): v23.attacher with another tie rule when 2+ groups hold the most callee rules
    (12k: the group holding the lowest-positioned callee rule). Modes: 'weight' (largest total C7
    weight from the stub to the callee rules in the group, then content hash, exact tie: alone),
    'hash' (smallest content hash, exact tie: alone), 'alone' (the stub stays a group of its own),
    'larger' (larger group, then content hash, exact tie: alone)."""
    from lgref.identify import v23

    def attacher(view, plumbing):
        by_index = {n.index: n for n in view}
        defined = {}
        for n in view:
            head = v23._name(v23._head(getattr(n, 'original_raw', n.raw)))
            if head:
                defined.setdefault(head, []).append(n.index)

        def attach(groups):
            groups = [set(gr) for gr in groups]
            g, sig, _n = _wgraph(view)
            for stub_index in sorted(plumbing):
                callee = plumbing[stub_index]
                if isinstance(callee, int):
                    members = [by_index[callee].node_id]
                elif isinstance(callee, tuple):
                    members = [by_index[i].node_id for i in callee[1] if i not in plumbing]
                else:
                    members = [by_index[i].node_id for i in sorted(defined.get(callee, []))
                               if i not in plumbing]
                node_id = by_index[stub_index].node_id
                counts = {k: sum(1 for m in members if m in gr) for k, gr in enumerate(groups)}
                top = max(counts.values()) if counts else 0
                tied = [k for k, c in counts.items() if c == top and c > 0]
                pick = None
                if len(tied) == 1:
                    pick = tied[0]
                elif tied and mode != 'alone':
                    if mode == 'weight':
                        def w(k):
                            return round(sum(g[node_id][m]['weight'] for m in members
                                             if m in groups[k] and g.has_edge(node_id, m)), 12)
                        best = max(w(k) for k in tied)
                        tied = [k for k in tied if w(k) == best]
                    elif mode == 'larger':
                        size = max(len(groups[k]) for k in tied)
                        tied = [k for k in tied if len(groups[k]) == size]
                    elif mode in ('weight_alone', 'weight_both'):
                        def w(k):
                            return round(sum(g[node_id][m]['weight'] for m in members
                                             if m in groups[k] and g.has_edge(node_id, m)), 12)
                        best = max(w(k) for k in tied)
                        tied = [k for k in tied if w(k) == best]
                    if len(tied) == 1:
                        pick = tied[0]
                    elif mode == 'weight_both':
                        pick = list(tied)
                        _TIES['attacher_symmetric'] += 1
                    elif mode == 'weight_alone':
                        _TIES['attacher_symmetric'] += 1
                    else:
                        hs = sorted((_group_hash(groups[k], sig), k) for k in tied)
                        if hs[0][0] != hs[1][0]:
                            pick = hs[0][1]
                if pick is None:
                    groups.append({node_id})
                elif isinstance(pick, list):
                    for k in pick:
                        groups[k].add(node_id)
                else:
                    groups[pick].add(node_id)
            return groups
        return attach
    return attacher


def _canon_rule_sorted(orig):
    """#57: action families compare statements with the body sorted by each literal's shape
    (variables blanked), as v23._canonical_form does, so conjunct order cannot change a family."""
    def shape(t):
        if isinstance(t, str):
            return '?' if t.startswith('?') else t
        return '(' + ','.join(shape(c) for c in t) + ')'

    def canonical(raw):
        if isinstance(raw, tuple) and len(raw) > 2 and raw[0] == '<=':
            raw = ('<=', raw[1]) + tuple(sorted(raw[2:], key=shape))
        return orig(raw)
    return canonical


def _aliases_alt(mode):
    """Batch 3 (2), #2/#3: clauses.detect_predicate_aliases when a variant matches 2+ bases in one
    pass (12k: the first base in file order). Modes: 'none' (an ambiguous variant gets no base),
    'most_uses' (the base called most often; tie: none), 'hash' (the base whose name-free
    statement shapes sort first; tie: none). The mutual-variant guard is kept."""
    import collections as _c
    import itertools
    import re
    from lgref.identify import clauses as C

    def blank(c):
        return re.sub(r"'[^'?][^']*'", "'_'", repr(c))

    def detect(forms):
        clauses = _c.OrderedDict()
        for form in forms:
            if not (isinstance(form, tuple) and len(form) > 2 and form[0] == '<='):
                continue
            head = form[1]
            pred = C.head_predicate(head)
            if not pred or pred in C.CONTROL_FORMS or pred in C.ROLE_FORMS:
                continue
            args = tuple(head[1:]) if isinstance(head, tuple) else ()
            clauses.setdefault(pred, []).append((args, tuple(form[2:])))
        arity = {}
        for pred, cs in list(clauses.items()):
            sizes = {len(a) for a, _b in cs}
            if len(sizes) != 1:
                del clauses[pred]
            else:
                arity[pred] = sizes.pop()
        canon_base = {p: {C._canonical_clause(a, b) for a, b in cs} for p, cs in clauses.items()}
        uses = _c.Counter()
        for form in forms:
            if isinstance(form, tuple) and form and form[0] == '<=':
                for name in re.findall(r"\('([^'?][^']*)'", repr(form[2:])):
                    uses[name] += 1
        found, dead = {}, set()
        changed = True
        while changed:
            changed = False
            for variant in clauses:
                if variant in found or variant in dead:
                    continue
                cands = []
                for base in clauses:
                    if base == variant or base in found and found[base][0] == variant:
                        continue
                    extra_n = arity[variant] - arity[base]
                    if extra_n <= 0:
                        continue
                    for extra in itertools.combinations(range(arity[variant]), extra_n):
                        trial = dict(found)
                        trial[variant] = (base, extra)
                        if C._is_variant(clauses[variant], extra, canon_base[base], trial):
                            cands.append((base, extra))
                            break
                if not cands:
                    continue
                if len(cands) > 1:
                    if mode == 'none':
                        dead.add(variant)
                        continue
                    if mode == 'most_uses':
                        best = max(uses[b] for b, _e in cands)
                        top = [c for c in cands if uses[c[0]] == best]
                    else:
                        key = {b: sorted(blank(x) for x in canon_base[b]) for b, _e in cands}
                        best = min(key.values())
                        top = [c for c in cands if key[c[0]] == best]
                    if len(top) != 1:
                        dead.add(variant)
                        continue
                    cands = top
                found[variant] = cands[0]
                changed = True
        return {v: b for v, (b, _e) in found.items()}
    return detect


def _content_order_total(nodes, rounds=4, paths=True):
    """co_content_total: like _content_order, but the refinement also runs over the atoms
    (constants and relation names, labelled only as 'atom', with the argument path of each
    occurrence), so statements that differ only in which constants they share separate (succ(1,2)
    from succ(2,3) by the chain). Reads no position and no name; ties left are statements that
    are interchangeable under some renaming-and-reordering of the description."""
    import hashlib
    from lgref.identify import v2
    from lgref.identify.graph import ClauseGraph
    cg = ClauseGraph(list(nodes))
    nbr = {('s', n.node_id): [] for n in nodes}
    for kind in sorted(cg.edges):
        for a, b in cg.edges[kind]:
            nbr[('s', a)].append((kind, ('s', b)))
            nbr[('s', b)].append((kind, ('s', a)))

    def walk(t, path, out):
        if isinstance(t, str):
            if not t.startswith('?'):
                out.append((path, t))
            return
        for i, c in enumerate(t):
            walk(c, path + (i,), out)
    for n in nodes:
        occ = []
        walk(n.raw, (), occ)
        for path, atom in occ:
            key = ('a', atom)
            nbr.setdefault(key, [])
            lab = ('p' + '.'.join(map(str, path))) if paths else 'occ'
            nbr[('s', n.node_id)].append((lab, key))
            nbr[key].append((lab, ('s', n.node_id)))
    label = {k: (v2.structural_signature(next(n for n in nodes if n.node_id == k[1])) if k[0] == 's' else 'atom')
             for k in nbr}
    for _ in range(rounds):
        label = {k: hashlib.sha256((label[k] + '|' + '|'.join(sorted(e + ':' + label[o] for e, o in nbr[k])))
                                   .encode('utf-8')).hexdigest() for k in nbr}
    return sorted(nodes, key=lambda n: label[('s', n.node_id)])


def _shape_key(form):
    """A form's shape with every variable blanked to '?' and every name to '_': reads no position,
    no name and no variable spelling."""
    if isinstance(form, str):
        return '?' if form.startswith('?') else '_'
    return '(' + ','.join(_shape_key(c) for c in form) + ')'


def _p_bridge(mode):
    """#21: a fluent-flow bridge that passes the fluent into SEVERAL relations (12k: plumbing of the
    alphabetically first). 'most_rules': the relation with the most rules, tie by content key,
    exact tie: keep the bridge in the grouping; 'hash': smallest content key of the relation's
    rules, exact tie: keep; 'keep': the bridge stays in the grouping (not plumbing)."""
    def apply_():
        from tools.sweep3c import srcpatch
        from lgref.identify import v23
        seen = {}

        def note(plumbing, b, name):
            seen.setdefault(b, []).append(name)
            plumbing.setdefault(b, name)
        v23._sweep_bridge_note = note
        srcpatch.patch([('lgref.identify.v23', 448, 'plumbing.setdefault(b, name)',
                         '_sweep_bridge_note(plumbing, b, name)')])
        inner = v23._rule_fluent_flow

        def flow(work, views, plumbing=None):
            seen.clear()
            out = inner(work, views, plumbing)
            if plumbing is not None:
                defined = v23._defined(work)
                for b, names in seen.items():
                    names = sorted(set(names))
                    if len(names) < 2:
                        continue
                    key = {n: sorted(_shape_key(work[i]) for i in defined[n]) for n in names}
                    if mode == 'keep':
                        pick = None
                    else:
                        if mode in ('most_rules', 'most_rules_keep'):
                            top = max(len(defined[n]) for n in names)
                            names = [n for n in names if len(defined[n]) == top]
                        if mode == 'most_rules_keep':
                            pick = names[0] if len(names) == 1 else None
                        else:
                            best = min(key[n] for n in names)
                            tied = [n for n in names if key[n] == best]
                            pick = tied[0] if len(tied) == 1 else None
                    if pick is None:
                        del plumbing[b]
                    else:
                        plumbing[b] = pick
            return out
        v23._rule_fluent_flow = flow
    return apply_


_PATCHES_LATE = {'bridge_most_rules': _p_bridge('most_rules'), 'bridge_hash': _p_bridge('hash'),
                 'bridge_most_rules_keep': _p_bridge('most_rules_keep'),
                 'bridge_keep': _p_bridge('keep')}


def _positive_part(form):
    """#10: a statement's head and its positive body literals (negated literals dropped)."""
    if isinstance(form, tuple) and len(form) > 2 and form[0] == '<=':
        return (form[1],) + tuple(g for g in form[2:]
                                  if not (isinstance(g, tuple) and g and g[0] == 'not'))
    return form


def _strongest_communities(g, node, owner, touched):
    """#51: a held-out generic statement goes to the community it has the most total edge weight
    to; on an exact tie, to every tied one (no arbitrary pick)."""
    tot = {}
    for _, other, data in g.edges(node, data=True):
        if other in owner:
            tot[owner[other]] = tot.get(owner[other], 0.0) + data.get('weight', 0.0)
    if not tot:
        return sorted(touched)
    best = max(round(v, 12) for v in tot.values())
    return sorted(k for k, v in tot.items() if round(v, 12) == best)


def _most_writers(groups, writers, flow, reads):
    """#98: the lone statement joins the writer group with the most statements changing a fluent it
    reads; on a tie it stays (no arbitrary pick)."""
    if not reads or not writers:
        return None
    count = {j: sum(1 for x in groups[j] if flow.writes.get(x, set()) & reads) for j in writers}
    best = max(count.values())
    top = [j for j, c in count.items() if c == best]
    return top[0] if len(top) == 1 else None


_ALIAS = {}


def _set_aliases(nodes):
    """#95: the #320 alias map of the statements place_lone reads (variant -> base)."""
    from lgref.identify import clauses as C
    _ALIAS.clear()
    _ALIAS.update(C.detect_predicate_aliases([n.raw for n in nodes]))


def _al(name):
    seen = set()
    while name in _ALIAS and name not in seen:
        seen.add(name)
        name = _ALIAS[name]
    return name


def _ff_after(work, views, plumbing, rules):
    from lgref.identify import v23
    if 'fluentflow' in rules:
        v23._rule_fluent_flow(work, views, plumbing)
    return False


def _p_defs_before_attach():
    """#86: definitions kept whole BEFORE C11' attachment (12k: after attachment and place_alone).
    The level C11' receives is first passed through definitions_whole with 12k's flags; the later
    call becomes the identity."""
    from lgref.identify import v2
    dw, att = v2.definitions_whole, v2.attach

    def attach(rule_level, setup, node_ids, g, **kw):
        nodes = kw.get('pool_nodes')
        if nodes is not None:
            rule_level = dw([set(u) for u in rule_level], nodes, setup, g, v2.structural_keys(nodes),
                            pure_only=True, round6=True, round7=False)
        return att(rule_level, setup, node_ids, g, **kw)
    v2.attach = attach
    v2.definitions_whole = lambda attached, *a, **k: attached


_PATCHES_LATE['defs_before_attach'] = _p_defs_before_attach


def _or_conditional(node, goal, negated):
    """#8: the branches of an `or` are alternatives, so a read inside one is not a definite
    positive read: each branch is walked as a conditional (negated) read. Returns True."""
    for sub in goal[1:]:
        node._walk_goal(sub, True)
    return True


def _role_positions(heads, f, arity, roles):
    """#28 role first: positions (other than the fluent's) holding roles or variables in every head."""
    from lgref.identify import v23
    return {p for p in range(1, arity + 1)
            if p != f and all(v23._is_var(h[p]) or h[p] in roles for h in heads)}


_ATT = {'fn': None, 'used': False}


def _set_attach(fn):
    _ATT['fn'], _ATT['used'] = fn, False


def _attach_used():
    return _ATT['used']


def _p_plumb_before_defs():
    """#88: plumbing, twins and aliases are re-attached BEFORE definitions-whole and strays
    (12k: after them, at the end of _lgref_v22). definitions_whole first runs the pending
    attacher on its input; _lgref_v22 then skips its own re-attachment."""
    from lgref.identify import v2
    dw = v2.definitions_whole

    def definitions_whole(groups, *a, **k):
        if _ATT['fn'] is not None:
            groups = [set(g) for g in _ATT['fn'](groups)]
            _ATT['used'] = True
        return dw(groups, *a, **k)
    v2.definitions_whole = definitions_whole


_PATCHES_LATE['plumb_before_defs'] = _p_plumb_before_defs


_CID = {}
_KEEP = []


def _p_content_ids(order=None):
    """#1 with #47 (the audit's order-free ids): every statement's node id is its rank in the
    path-free content order (_content_order_total(paths=False)), 'n0000', 'n0001', ..., assigned
    when the description is normalized; statements equal under that order keep file order among
    themselves. The consensus start order then sorts by these ids."""
    import sys as _sys
    from lgref.identify import clauses, v2
    orig_norm, orig_id, orig_co = clauses.normalize, clauses.ClauseNode.node_id, v2.co_assignment

    def normalize(forms, *a, **k):
        nodes = orig_norm(forms, *a, **k)
        _KEEP.append(nodes)              # keep the objects alive so an id() is never reused
        for rank, n in enumerate((order or (lambda ns: _content_order_total(ns, paths=False)))(nodes)):
            # rank first (unique, so it alone orders the ids); '#index' kept only because the
            # measurement tools read a statement's position from its id
            _CID[id(n)] = 'n%04d#%d' % (rank, n.index)
        return nodes

    def node_id(self):
        return _CID.get(id(self)) or orig_id.fget(self)
    clauses.ClauseNode.node_id = property(node_id)
    for m in list(_sys.modules.values()):
        d = getattr(m, '__dict__', None)
        if d and (getattr(m, '__name__', '') or '').startswith(('lgref', 'tools')):
            for k2, v in list(d.items()):
                if v is orig_norm:
                    d[k2] = normalize

    def co(nodes, *a, **k):
        return orig_co(sorted(nodes, key=lambda n: n.node_id), *a, **k)
    v2.co_assignment = co


_PATCHES_LATE['content_ids'] = _p_content_ids


_LABEL = {}


def _content_labels_slots(nodes, rounds=6):
    """Option (a)'s labels: {node id: label}. Weisfeiler-Lehman over statements (start: structural
    signature), atoms (constants and relation names, start 'atom'), argument SLOTS (a path of
    (functor, index) steps, start 'slot'), per-statement variables (start 'var') and occurrences
    (start 'occ'; each links its statement, slot and atom or variable), plus the typed statement
    graph's edges. A slot is named by functor and index, so a consistent permutation of a relation's
    arguments maps slots onto slots and changes no label, and no name enters a label."""
    import hashlib
    from lgref.identify import v2
    from lgref.identify.graph import ClauseGraph
    cg = ClauseGraph(list(nodes))
    nbr, label = {}, {}

    def add(a, b, e):
        nbr.setdefault(a, []).append((e, b))
        nbr.setdefault(b, []).append((e, a))
    for n in nodes:
        nbr.setdefault(('s', n.node_id), [])
        label[('s', n.node_id)] = v2.structural_signature(n)
    for kind in sorted(cg.edges):
        for a, b in cg.edges[kind]:
            add(('s', a), ('s', b), kind)
    count = [0]

    def leaf(t, slot, sid):
        count[0] += 1
        o = ('o', count[0])
        label[o] = 'occ'
        add(o, ('s', sid), 'in')
        label.setdefault(('slot', slot), 'slot')
        add(o, ('slot', slot), 'at')
        key = ('v', sid, t) if t.startswith('?') else ('a', t)
        label.setdefault(key, 'var' if t.startswith('?') else 'atom')
        add(o, key, 'is')

    def walk(t, slot, sid):
        if isinstance(t, str):
            leaf(t, slot, sid)
            return
        if not t:
            return
        f = t[0] if isinstance(t[0], str) else '?'
        if isinstance(t[0], str):
            leaf(t[0], slot + ((f, 0),), sid)
        for i, c in enumerate(t[1:], 1):
            # a body literal's place in its conjunction (or disjunction) is no slot: conjunct
            # order must not enter a label
            step = (f, 'b') if (f == '<=' and i > 1) or f in ('and', 'or') else (f, i)
            walk(c, slot + (step,), sid)
    for n in nodes:
        walk(n.raw, (), n.node_id)
    for _ in range(rounds):
        label = {k: hashlib.sha256((label[k] + '|' + '|'.join(sorted(e + ':' + label[o] for e, o in nbr.get(k, ()))))
                                   .encode('utf-8')).hexdigest() for k in label}
    return {n.node_id: label[('s', n.node_id)] for n in nodes}


def _content_order_slots(nodes):
    lab = _content_labels_slots(nodes)
    return sorted(nodes, key=lambda n: lab[n.node_id])


def _head_key(f, tied, big, pool_nodes):
    """Keep the tied groups whose rules conclude something of the most similar form to statement `f`:
    the mean, over the group's statements, of the share of head positions that agree (the same
    constant, or a variable in both). Uses no order and no hash; a remaining tie stays a tie."""
    from fractions import Fraction
    nodes = pool_nodes if isinstance(pool_nodes, dict) else {n.node_id: n for n in pool_nodes}

    def head(i):
        raw = nodes[i].raw
        return raw[1] if isinstance(raw, tuple) and raw[0] == '<=' else raw

    def match(a, b):           # (agreeing leaves, all leaves)
        va, vb = (isinstance(t, str) and t.startswith('?') for t in (a, b))
        if isinstance(a, str) and isinstance(b, str):
            return (1 if a == b or (va and vb) else 0), 1
        if isinstance(a, tuple) and isinstance(b, tuple) and len(a) == len(b):
            got = [match(x, y) for x, y in zip(a, b)]
            return sum(x for x, _ in got), sum(y for _, y in got)
        return 0, 1

    def score(j):
        vals = [Fraction(*match(head(f), head(o))) for o in big[j]]
        return sum(vals) / len(vals)
    scores = {j: score(j) for j in tied}
    top = max(scores.values())
    return [j for j in tied if scores[j] == top]


def _p_symmetrize(labels_of, how='mean'):
    """(b'): after the consensus runs, the co-assignment counts are averaged over the residual tie
    classes (statements with equal content labels): every pair across classes A and B gets the mean
    count over all A x B pairs, every pair inside a class the mean over that class's internal pairs.
    Symmetric statements are then treated identically; nothing depends on which comes first."""
    import collections as _c
    import itertools
    from lgref.identify import v2
    orig = v2.co_assignment

    def co_assignment(nodes, *a, **k):
        together = orig(nodes, *a, **k)
        lab = labels_of(nodes)
        cls = _c.defaultdict(list)
        for n in nodes:
            cls[lab[n.node_id]].append(n.node_id)
        if all(len(v) == 1 for v in cls.values()):
            return together
        of = {i: lab[i] for i in lab}
        sums, cnts = _c.Counter(), _c.Counter()
        ids = [n.node_id for n in nodes]
        if how != 'mean':      # the class pair's min, max or median count: also independent of order
            vals = _c.defaultdict(list)
            for x, y in itertools.combinations(ids, 2):
                vals[tuple(sorted((of[x], of[y])))].append(together.get(frozenset((x, y)), 0))
            pick = {'min': min, 'max': max, 'median': lambda v: sorted(v)[len(v) // 2]}[how]
            one = {k: pick(v) for k, v in vals.items()}
            return _c.Counter({frozenset((x, y)): one[tuple(sorted((of[x], of[y])))]
                               for x, y in itertools.combinations(ids, 2) if one[tuple(sorted((of[x], of[y])))]})
        for x, y in itertools.combinations(ids, 2):
            key = tuple(sorted((of[x], of[y])))
            sums[key] += together.get(frozenset((x, y)), 0)
            cnts[key] += 1
        out = _c.Counter()
        for x, y in itertools.combinations(ids, 2):
            key = tuple(sorted((of[x], of[y])))
            if sums[key]:
                out[frozenset((x, y))] = sums[key] / float(cnts[key])
        return out
    v2.co_assignment = co_assignment


_PATCHES_LATE['content_ids_slots'] = lambda: _p_content_ids(_content_order_slots)
_PATCHES_LATE['symmetrize_slots'] = lambda: _p_symmetrize(_content_labels_slots)
for _how in ('min', 'max', 'median'):
    _PATCHES_LATE['symmetrize_slots_' + _how] = lambda _how=_how: _p_symmetrize(_content_labels_slots, _how)


def _fluent_key(f, tied, big, nodes):
    """C11' tie, a qualitative key after the secondary key: keep the tied groups holding a statement
    that WRITES a fluent the fragment reads or writes (for a frame axiom, the group that changes
    the same fluent). If none or all qualify, the tie is unchanged."""
    if len(tied) <= 1 or nodes is None:
        return tied
    by = {n.node_id: n for n in nodes}
    me = by.get(f)
    if me is None:
        return tied
    fl = set(me.fluents_read) | set(me.fluents_written)
    keep = [j for j in tied if any(fl & set(by[x].fluents_written) for x in big[j] if x in by and x != f)]
    return keep if keep else tied


def _local_order_fn(rounds):
    """The consensus start order as a per-statement key: sha256(run seed, the statement's own
    content label after `rounds` refinement rounds). A local edit changes only the keys of nearby
    statements, unlike one global sort followed by a seeded shuffle. Statements with equal labels
    get equal keys; (b') symmetrization makes the result independent of their order."""
    import hashlib

    def order(nodes, s):
        lab = _content_labels_slots(nodes, rounds=rounds)
        return sorted(nodes, key=lambda n: hashlib.sha256(('%d|%s' % (s, lab[n.node_id])).encode()).hexdigest())
    return order


_KEY_REL = frozenset({'true', 'next', 'init', 'does', 'legal', 'goal', 'terminal', 'role', 'distinct',
                      'not', 'or', 'and', 'sees', 'base', 'input', '<='})


def _category_names(forms):
    """As lgref.identify.v23_order.category_names on the amendment branch: relation constants
    'r:', function constants 'f:', object constants 'o:' (numbers and keywords unchanged)."""
    def obj(t):
        if t.startswith('?') or t.lstrip('-').isdigit():
            return t
        return 'o:' + t

    def term(t):
        if isinstance(t, str):
            return obj(t)
        return ('f:' + t[0],) + tuple(term(c) for c in t[1:])

    def lit(t):
        if isinstance(t, str):
            return t if t in _KEY_REL else 'r:' + t
        h = t[0]
        if h in ('not', 'or', 'and'):
            return (h,) + tuple(lit(c) for c in t[1:])
        if h in _KEY_REL:
            return (h,) + tuple(term(c) for c in t[1:])
        return ('r:' + h,) + tuple(term(c) for c in t[1:])
    out = []
    for f in forms:
        if isinstance(f, tuple) and f and f[0] == '<=':
            out.append(('<=', lit(f[1])) + tuple(lit(g) for g in f[2:]))
        else:
            out.append(lit(f))
    return out


def _p_cat_names():
    """The 12k method reads its statements with every name in its GDL category, and the result is
    mapped back by statement index (as the amendment's lgref_v23_c3f12l does)."""
    from lgref.bench import methods
    from lgref.identify import clauses
    from lgref.identify.v2 import Candidate
    inner = methods.V2_METHODS['lgref_v23_c3f12k']

    def remap(x, m):
        if isinstance(x, str):
            return m.get(x, x)
        if isinstance(x, frozenset):
            return frozenset(remap(y, m) for y in x)
        if isinstance(x, set):
            return {remap(y, m) for y in x}
        if isinstance(x, list):
            return [remap(y, m) for y in x]
        if isinstance(x, tuple):
            return tuple(remap(y, m) for y in x)
        if isinstance(x, dict):
            return {remap(k, m): remap(v, m) for k, v in x.items()}
        if isinstance(x, Candidate):
            return Candidate(remap(x.core, m), remap(x.shared, m), x.level, x.context)
        return x

    def method(nodes, seed=0, together=None, **kw):
        renamed = clauses.normalize(_category_names([n.raw for n in nodes]))
        g = inner(renamed, seed=seed, together=None)
        m = {r.node_id: o.node_id for r, o in zip(renamed, nodes)}
        g.groups = [frozenset(remap(x, m)) for x in g.groups]
        g.core = [frozenset(remap(x, m)) for x in g.core]
        g.node_ids = [m.get(i, i) for i in g.node_ids]
        g.info = remap(g.info, m)
        if hasattr(g, 'candidates'):
            g.candidates = [remap(c, m) for c in g.candidates]
            g.contexts = [remap(c, m) for c in g.contexts]
        return g
    methods.V2_METHODS['lgref_v23_c3f12k'] = method


_PATCHES_LATE['cat_names'] = _p_cat_names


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
    # ---- the value audit's NOT VARIED items (#648), screened after the freeze ----
    I, B = 'lgref.identify.', 'lgref.bench.'
    for x in (0.1, 0.5, 0.75):     # redo: methods.detect binds its own default (bug in the first screen)
        out['overlap2_%s' % x] = [('const', 'cluster.DEFAULT_OVERLAP_THRESHOLD', x),
                                  ('src', B + 'methods:151', ('_cluster.DEFAULT_OVERLAP_THRESHOLD', repr(x)))]
    detect3 = [('src', B + 'methods:152', ('min_size=2', 'min_size=3')),
               ('src', I + 'cluster:364', ('min_size=2', 'min_size=3'))]
    out['min3_detect'] = detect3
    out['min3_all'] = detect3 + [
        ('src', I + 'v2:168', ('len(g) >= 2', 'len(g) >= 3')),
        ('src', I + 'v2:470', ('len(members) > 1', 'len(members) > 2')),
        ('src', I + 'v2:540', ('sizes[f] > 1', 'sizes[f] > 2')),
        ('src', I + 'v2:743', ('len(unit) > 1', 'len(unit) > 2')),
        ('src', I + 'v2:769', ('len(u) > 1', 'len(u) > 2')),
        ('src', I + 'v2:1127', ('len(u) > 1', 'len(u) > 2')),
        ('src', I + 'v2:1128', ('next(iter(u)) for u in units if len(u) == 1',
                                'n for u in units if len(u) <= 2 for n in u')),
        ('src', I + 'v23_lone:165', ('>= 2', '>= 3')),
        ('src', I + 'v23_lone:173', ('>= 2', '>= 3'))]
    for n in (2, 4, 5):
        out['hubfloor_%d' % n] = [('src', I + 'graph:207', ('max(3,', 'max(%d,' % n))]
    for n in (1, 3):
        out['token_gt%d' % n] = [('src', I + 'v2:243', ('len(t) > 2', 'len(t) > %d' % n))]
    out['slotclass_3'] = [('src', I + 'clauses:626', ('best_size < 2', 'best_size < 3'))]
    out['subjparts_3'] = [('src', I + 'v2:623', ('>= 2', '>= 3'))]
    for d in (0, 2):
        out['termdepth_%d' % d] = [('src', I + 'clauses:713', ('depth=1', 'depth=%d' % d))]
    # batch 2
    out['bisect_arith'] = [('src', I + 'cluster:355', ('(lo * hi) ** 0.5', '(lo + hi) / 2.0'))]
    out['holdout_off'] = [('src', I + 'cluster:365', ('hold_out_generic=True', 'hold_out_generic=False'))]
    out['v1overlap_off'] = [('src', B + 'methods:150', ('overlap=True', 'overlap=False'))]
    for d in (6, 9):
        out['digits_%d' % d] = [('setattr', I + 'v2:_DIGITS', d)]
    for name, fn in (('single', _single_link), ('complete', _complete_link)):
        out['link_c11p_' + name] = [('setattr', I + 'v2:affinity_weight', _affinity_link(fn))]
        out['link_c2_' + name] = [('setattr', I + 'v2:_sweep_link', fn),
                                  ('src', I + 'v2:208', ('total / float(len(a) * len(b))', '_sweep_link(a, b, g)'))]
    for t in ('1e-4', '1e-10'):
        out['louvain_thr_' + t] = [('src', I + 'cluster:264', ('seed=seed)', 'seed=seed, threshold=%s)' % t))]
    out['lone_majority'] = [('setattr', I + 'v23_lone:_sweep_major_home', _major_home),
                            ('src', I + 'v23_lone:163', ('if len(homes) == 1:', 'if _sweep_major_home(users, home) is not None:')),
                            ('src', I + 'v23_lone:164', ('j = next(iter(homes))', 'j = _sweep_major_home(users, home)'))]
    out['lone_role_off'] = [('src', I + 'v23_lone:156', ("target[k] = 'setup'", 'pass'))]
    out['lone_writers_first'] = [('patch', 'lone_writers_first', '')]
    for key, val in (('tie_keys', 'text'), ('secondary', False), ('round7', True), ('keyed', False),
                     ('overlap', True), ('consumer', False), ('majority', 'all'), ('majority', None),
                     ('round5', False), ('pure_only', False), ('round6', False),
                     ('affinity_name', 'weight'), ('completion', True), ('token_split', False),
                     ('bridge', False)):
        out['opt_%s_%s' % (key, val)] = [('ident', key, val)]
    out['majority_ge_half'] = [('src', I + 'v2:734', ('2 * count > total', '2 * count >= total'))]
    # batch 3 (4): co_assignment's start order by content
    out['co_content_order'] = [('setattr', I + 'v2:_sweep_content_order', _content_order),
                               ('src', I + 'v2:129', ('order = list(nodes)', 'order = _sweep_content_order(nodes)'))]
    out['co_content_noshuffle'] = out['co_content_order'] + [
        ('src', I + 'v2:130', ('random.Random(s).shuffle(order)', 'None'))]
    for m in ('weight', 'hash', 'alone', 'larger', 'weight_alone', 'weight_both'):
        out['att_' + m] = [('setattr', 'lgref.identify.v23:attacher', _attacher_alt(m))]
    for m in ('unique', 'total', 'larger_hash'):
        out['gg_' + m] = [('setattr', I + 'v2:_sweep_gg', _gg_alt(m)),
                          ('src', I + 'v2:813', ('generic_group(groups, keys, action)',
                                                 '_sweep_gg(groups, keys, action, s, nodes)'))]
    from lgref.identify import v2 as _v2
    out['fam_body_sorted'] = [('setattr', I + 'v2:_canonical_rule', _canon_rule_sorted(_v2._canonical_rule))]
    for m in ('none', 'most_uses', 'hash'):
        out['alias_' + m] = [('setattr', I + 'clauses:detect_predicate_aliases', _aliases_alt(m))]
    out['co_content_total'] = [('setattr', I + 'v2:_sweep_content_order', _content_order_total),
                               ('src', I + 'v2:129', ('order = list(nodes)', 'order = _sweep_content_order(nodes)'))]
    # audit bugs (#649): corrected behaviour as a variant
    out['bug76_alone_only'] = [('setattr', I + 'v2:_sweep_alone', set()),
                               ('src', I + 'v2:1161', ('added = collections.defaultdict(set)',
                                                       'added = collections.defaultdict(set); _sweep_alone.clear()')),
                               ('src', I + 'v2:1177', ('alone.append(f)', 'alone.append(f); _sweep_alone.add(f)')),
                               ('src', I + 'v2:809', ('if len(g) != 1 or g == setup:',
                                                      'if len(g) != 1 or g == setup or next(iter(g)) not in _sweep_alone:'))]
    out['bug11_no_fluent_names'] = [('src', I + 'clauses:302', ('out.add(goal[1][0])', 'pass'))]
    out['i101_lone_reads_view'] = [('src', B + 'methods:953', ('nodes if nodes is not None else view', 'view'))]
    for m in ('most_rules', 'hash', 'keep'):
        out['bridge_' + m] = [('patch', 'bridge_' + m, '')]
    out['compose_canon'] = [('setattr', 'lgref.identify.v23:_sweep_shape', _shape_key),
                            ('src', 'lgref.identify.v23:385', ('work[rule_index] = composed[0]',
                                                               'work[rule_index] = min(composed, key=_sweep_shape)')),
                            ('src', 'lgref.identify.v23:444', ('work[rule_index] = composed[0]',
                                                               'work[rule_index] = min(composed, key=_sweep_shape)'))]
    out['c11p_tie_alone'] = [('src', I + 'v2:1176', ('ranked[0][0] == ranked[1][0]', 'True'))]
    out['c11p_tie_both'] = [('src', I + 'v2:1176', ('strict and ranked[0][0] == ranked[1][0]', 'False')),
                            ('src', I + 'v2:1179', ('tied = [ranked[0][1]]', 'pass'))]
    # independent reader's priority-3 items (first alternative each)
    C_ = I + 'clauses:'
    out['i4_next_head'] = [('src', C_ + '394', ('self.head_predicate = name', "self.head_predicate = 'next'")),
                           ('src', C_ + '401', ('self.head_predicate = name', "self.head_predicate = 'init'"))]
    out['i5_subject_all'] = [('src', C_ + '421', ('self._context.subject_positions(action)',
                                                  'range(1, len(action)) if isinstance(action, tuple) else ()'))]
    out['i6_slot_positions'] = [('src', C_ + '622', ('(len(set().union(*(places[p] for p in members))),',
                                                     '(len(members),'))]
    out['i7_generic_all'] = [('src', C_ + '685', ('return any(', 'return all('))]
    out['i10_pieces_positive'] = [('setattr', C_ + '_sweep_positive_part', _positive_part),
                                  ('src', C_ + '529', ('walk(form)', 'walk(_sweep_positive_part(form))'))]
    out['i15_alias_top_only'] = [('src', 'lgref.identify.v23:837', ('return (term[0],) + tuple(goal(t) for t in term[1:])', 'return term'))]
    out['i15b_alias_no_chain'] = [('src', 'lgref.identify.v23:845', ('return goal(_subst(literal_r, mapping))', 'return _subst(literal_r, mapping)'))]
    out['i29_reach_more_heads'] = [('src', 'lgref.identify.v23:535', ('in KEYWORD_HEADS:', "in KEYWORD_HEADS + ('role', 'base', 'input'):"))]
    out['i26_keep_free_moves'] = [('src', 'lgref.identify.v23:350', ('does = _without_free_moves(head, does, rest)', 'does = does'))]
    out['i24_rule1_any_occurrence'] = [('src', 'lgref.identify.v23:369', ('stubs = None', 'continue'))]
    out['i36_same_head_always'] = [('src', 'lgref.identify.graph:154', ('if subjects_a and subjects_b and not (subjects_a & subjects_b):', 'if False:'))]
    out['i39_shared_all_readers'] = [('src', 'lgref.identify.graph:234', ('positive = [n for n in readers if fluent not in n.negated_goals]', 'positive = list(readers)'))]
    out['i40_legality_next_only'] = [('src', 'lgref.identify.graph:250', ('for action in node.actions_read:', "for action in (node.actions_read if node.head_kind == 'fluent_write' else ()):"))]
    out['i48_coassign_shared'] = [('src', 'lgref.identify.v2:137', ('members = sorted(rule.clause_ids)', 'members = sorted(set(rule.clause_ids) | set(rule.shared_clause_ids))'))]
    out['i49_consensus_strict'] = [('src', 'lgref.identify.v2:159', ('if count / float(runs) >= threshold - 1e-12:', 'if count / float(runs) > threshold + 1e-12:'))]
    out['i52_setup_role'] = [('src', 'lgref.identify.v2:1567', ("if n.head_kind == 'fluent_init')        # C8", "if n.head_kind in ('fluent_init', 'role'))        # C8"))]
    out['i79_defs_no_role_sees'] = [('src', 'lgref.identify.v2:877', ('if n.head_kind not in _NOT_DEFINITIONS and n.head_predicate \\', "if n.head_kind not in _NOT_DEFINITIONS + ('role',) and n.head_predicate not in (None, 'sees') \\"))]
    out['i37_temporal_keep_hubs'] = [('src', I + 'graph:190', ('if fluent in ubiquitous:', 'if False:'))]
    out['i51_generic_strongest'] = [('setattr', I + 'cluster:_sweep_strongest', _strongest_communities),
                                    ('src', I + 'cluster:634', ('for idx in sorted(touched):',
                                                                'for idx in _sweep_strongest(g, node, owner, touched):'))]
    out['i99_flow_positive_reads'] = [('src', I + 'v23_lone:49', ("lit[0] in ('not', 'or')", "lit[0] in ('or',)"))]
    out['i99b_flow_flatten_and'] = [('src', I + 'v23_lone:49', ("lit[0] in ('not', 'or')", "lit[0] in ('not', 'or', 'and')"))]
    out['i96_ignore_setup_users'] = [('src', I + 'v23_lone:160', ('if any(x in setup for x in users):', 'if False:'))]
    out['i98_most_writers'] = [('setattr', I + 'v23_lone:_sweep_mw', _most_writers),
                               ('src', I + 'v23_lone:171', ('if reads and len(writers) == 1:',
                                                            'if _sweep_mw(groups, writers, flow, reads) is not None:')),
                               ('src', I + 'v23_lone:172', ('j = next(iter(writers))',
                                                            'j = _sweep_mw(groups, writers, flow, reads)'))]
    L_, V_ = I + 'v23_lone:', 'lgref.identify.v23:'
    out['i95_users_via_aliases'] = [('setattr', L_ + '_sweep_set_aliases', _set_aliases), ('setattr', L_ + '_sweep_al', _al),
                                    ('src', L_ + '139', ('flow = Flow(nodes)', 'flow = Flow(nodes); _sweep_set_aliases(nodes)')),
                                    ('src', L_ + '158', ('and h in flow.calls[x]]', 'and _sweep_al(h) in {_sweep_al(c) for c in flow.calls[x]}]'))]
    out['i18_ff_in_loop'] = [('src', V_ + '632', ('_rule_fluent_flow(work, views, plumbing)', 'pass')),
                             ('src', V_ + '634', ('changed = False', "changed = bool(_rule_fluent_flow(work, views, plumbing)) if 'fluentflow' in rules else False"))]
    out['i18b_ff_after_loop'] = [('setattr', V_ + '_sweep_ff', _ff_after),
                                 ('src', V_ + '632', ('_rule_fluent_flow(work, views, plumbing)', 'pass')),
                                 ('src', V_ + '641', ("if 'copies' in rules:", "if _sweep_ff(work, views, plumbing, rules) or 'copies' in rules:"))]
    out['i33_vocab_from_originals'] = [('src', V_ + '687', ('clauses.Vocabulary.derive(first)', 'clauses.Vocabulary.derive(forms)'))]
    out['i35_edge_max'] = [('src', I + 'cluster:240', ("g[a][b]['weight'] += w", "g[a][b]['weight'] = max(g[a][b]['weight'], w)"))]
    out['i60_merge_action_keys'] = [('src', I + 'v2:697', ('by_key[key].add(n)', 'by_key[(key[0], None)].add(n)'))]
    out['i56_subjparts_1'] = [('src', I + 'v2:623', ('>= 2', '>= 1'))]
    out['i72_pool_unique_best'] = [('src', I + 'v2:1359', ('if a == best:', 'if a == best and sum(1 for b_, _h in scored if b_ == best) == 1:'))]
    out['i67_orphans_alone'] = [('src', I + 'v2:1193', ('for j in best_of(o, lone):', 'for j in ():'))]
    out['i23_rule1_all_at_once'] = [
        ('src', V_ + '357', ('occurrences = _occurrences(work)', 'occurrences = _occurrences(work); _w0 = list(work)')),
        ('src', V_ + '367', ('_stub(work[index])', '_stub(_w0[index])')),
        ('src', V_ + '379', ('_compose(work[stub_index], info, work[rule_index],', '_compose(_w0[stub_index], info, _w0[rule_index],')),
        ('src', V_ + '389', ('_body(work[stub_index])', '_body(_w0[stub_index])'))]
    out['i12_rule3_in_loop'] = [
        ('src', V_ + '638', ('changed |= _rule2(work, views, classes)',
                             "changed |= _rule2(work, views, classes); changed |= bool(_rule3(work, views, copies, exclude)) if 'copies' in rules else False")),
        ('src', V_ + '641', ("if 'copies' in rules:", 'if False:'))]
    out['i86_defs_before_attach'] = [('patch', 'defs_before_attach', '')]
    out['i9_negated_only_if_never_positive'] = [
        ('setattr', C_ + '_sweep_pos', {}),
        ('src', C_ + '455', ('self.fluents_read.add(fluent)',
                             'self.fluents_read.add(fluent); (None if negated else _sweep_pos.setdefault(id(self), set()).add(fluent))')),
        ('src', C_ + '381', ('self._collect_pieces(form)',
                             'self.negated_goals -= _sweep_pos.pop(id(self), set()); self._collect_pieces(form)'))]
    out['i8_or_branches_conditional'] = [
        ('setattr', C_ + '_sweep_or', _or_conditional),
        ('src', C_ + '447', ("if name in ('or', 'and'):",
                             "if name == 'or' and _sweep_or(self, goal, negated):\n            return\n        if name in ('or', 'and'):"))]
    out['i19_bridge_any_shared_var'] = [
        ('src', V_ + '421', ('if _is_var(fluent):', 'if True:')),
        ('src', V_ + '422', ('flows = fluent in args', 'flows = bool((_vars(fluent) | move_vars) & set(args))'))]
    out['i20_bridge_copy_guards'] = [
        ('src', V_ + '437', ("('next', pos, does_at)", "('next', pos, [i for i in range(len(_body(work[b]))) if i != pos])")),
        ('src', V_ + '316', ('pairs = {(d[1], d[2]) for d in does_literals}',
                             "pairs = {(d[1], d[2]) for d in does_literals if len(d) == 3 and d[0] == 'does'}")),
        ('src', V_ + '330', ('if _is_var(d[2]) and not any', "if len(d) == 3 and d[0] == 'does' and _is_var(d[2]) and not any"))]
    out['i25_stub_guards'] = [
        ('src', V_ + '300', ('return None', 'does.append(position)')),
        ('src', V_ + '316', ('pairs = {(d[1], d[2]) for d in does_literals}',
                             "pairs = {(d[1], d[2]) for d in does_literals if len(d) == 3 and d[0] == 'does'}")),
        ('src', V_ + '330', ('if _is_var(d[2]) and not any', "if len(d) == 3 and d[0] == 'does' and _is_var(d[2]) and not any"))]
    out['i27_rule2_majority'] = [
        ('src', V_ + '462', ('pairs = None', 'pairs = None; _cnt = collections.Counter(); _n = [0]')),
        ('src', V_ + '478', ('pairs = here if pairs is None else pairs & here',
                             '_cnt.update(here); _n[0] += 1; pairs = here if pairs is None else pairs | here')),
        ('src', V_ + '481', ('if not pairs or len(pairs) != 1:',
                             'pairs = {p for p in _cnt if 2 * _cnt[p] > _n[0]} if pairs else pairs\n        if not pairs or len(pairs) != 1:'))]
    out['i27b_rule2_does_last'] = [('src', V_ + '493', ("view = ('<=', head, does) + tuple(body)",
                                                        "view = ('<=', head) + tuple(body) + (does,)"))]
    out['i28_rule3_role_first'] = [('setattr', V_ + '_sweep_roles', _role_positions),
                                   ('src', V_ + '594', ('if p != f and all(', 'if p != f and p not in _sweep_roles(heads, f, arity, roles) and all('))]
    out['co_content_total2'] = [('setattr', I + 'v2:_sweep_content_order',
                                 lambda nodes: _content_order_total(nodes, paths=False)),
                                ('src', I + 'v2:129', ('order = list(nodes)', 'order = _sweep_content_order(nodes)'))]
    out['i88_plumb_before_defs'] = [
        ('setattr', B + 'methods:_sweep_set_attach', _set_attach), ('setattr', B + 'methods:_sweep_attach_used', _attach_used),
        ('patch', 'plumb_before_defs', ''),
        ('src', B + 'methods:680', ('from lgref.identify import v2', 'from lgref.identify import v2; _sweep_set_attach(_attach)')),
        ('src', B + 'methods:691', ('result.rule_level = _attach(result.rule_level)',
                                    'result.rule_level = result.rule_level if _sweep_attach_used() else _attach(result.rule_level)'))]
    out['i30_twins_majority'] = [('src', V_ + '922', ('if len(match) == 1:',
                                                    "if len(match) > 1:\n            out[i] = ('twins', tuple(match))\n        if len(match) == 1:"))]
    out['i1_id_padded'] = [('src', C_ + '556', ("'{}#{}'.format(self.head_predicate or '?', self.index)",
                                              "'{}#{:06d}'.format(self.head_predicate or '?', self.index)"))]
    out['i1b_id_position_only'] = [('src', C_ + '556', ("'{}#{}'.format(self.head_predicate or '?', self.index)",
                                                      "'#{:06d}'.format(self.index)"))]
    out['bridge_most_rules_keep'] = [('patch', 'bridge_most_rules_keep', '')]
    # the qualitative-only combination of the order-dependent decisions (no hash or file-order pick)
    out['combo_qual'] = (out['co_content_order'] + out['att_weight_alone'] + out['c11p_tie_alone']
                         + out['gg_total'] + out['alias_none'] + [('patch', 'bridge_most_rules_keep', '')])
    out['combo_qual_both'] = (out['co_content_order'] + out['att_weight_both'] + out['c11p_tie_both']
                              + out['gg_total'] + out['alias_none'] + [('patch', 'bridge_most_rules_keep', '')])
    out['combo_qual2'] = ([('patch', 'content_ids', '')] + out['fam_body_sorted'] + out['att_weight_alone']
                          + out['c11p_tie_alone'] + out['gg_total'] + out['alias_none']
                          + [('patch', 'bridge_most_rules_keep', '')])
    core = [('patch', 'content_ids', '')] + out['fam_body_sorted']
    out['pc_core'] = core
    for extra in ('att_weight_alone', 'c11p_tie_alone', 'gg_total', 'alias_none'):
        out['pc_core+' + extra] = core + out[extra]
    out['pc_core+bridge'] = core + [('patch', 'bridge_most_rules_keep', '')]
    out['pa_slots'] = [('patch', 'content_ids_slots', '')] + out['fam_body_sorted']
    out['pb_sym'] = [('patch', 'content_ids', '')] + out['fam_body_sorted'] + [('patch', 'symmetrize_slots', '')]
    out['pab_slots_sym'] = [('patch', 'content_ids_slots', '')] + out['fam_body_sorted'] + [('patch', 'symmetrize_slots', '')]
    ties = (out['att_weight_alone'] + out['c11p_tie_alone'] + out['gg_total'] + out['alias_none']
            + [('patch', 'bridge_most_rules_keep', '')])
    out['combo_a'] = out['pa_slots'] + ties
    out['combo_ab'] = out['pab_slots_sym'] + ties
    ties_b = (out['att_weight_alone'] + out['c11p_tie_both'] + out['gg_total'] + out['alias_none']
              + [('patch', 'bridge_most_rules_keep', '')])
    out['combo_ab_c11both'] = out['pab_slots_sym'] + ties_b
    out['c11p_fluent_alone'] = [('setattr', I + 'v2:_sweep_fluent', _fluent_key),
                                ('src', I + 'v2:1172', ('tied = _secondary(f, tied, big, g)',
                                                        'tied = _sweep_fluent(f, _secondary(f, tied, big, g), big, pool_nodes)')),
                                ('src', I + 'v2:1176', ('ranked[0][0] == ranked[1][0]', 'True'))]
    out['combo_ab_c11fluent'] = out['pab_slots_sym'] + (out['att_weight_alone'] + out['c11p_fluent_alone'] + out['gg_total']
                                                       + out['alias_none'] + [('patch', 'bridge_most_rules_keep', '')])
    for r in (1, 2, 3, 6):
        local = [('setattr', I + 'v2:_sweep_local_order', _local_order_fn(r)),
                 ('src', I + 'v2:129', ('order = list(nodes)', 'order = _sweep_local_order(nodes, s)')),
                 ('src', I + 'v2:130', ('random.Random(s).shuffle(order)', 'None'))]
        base_ab = out['pab_slots_sym'] + local
        out['combo_local%d_alone' % r] = base_ab + ties
        out['combo_local%d_both' % r] = base_ab + ties_b
    for x in ('i6_slot_positions', 'slotclass_3', 'hubfloor_5', 'opt_majority_None', 'i10_pieces_positive',
              'bisect_arith', 'opt_majority_all', 'opt_round6_False'):
        out['cl2b+' + x] = out['combo_local2_both'] + out[x]
    out['cl2b+bugs'] = out['combo_local2_both'] + out['bug11_no_fluent_names'] + out['bug76_alone_only']
    out['fluent_ns'] = [('src', I + 'clauses:394', ('self.head_predicate = name', "self.head_predicate = 'fluent:' + name")),
                        ('src', I + 'clauses:401', ('self.head_predicate = name', "self.head_predicate = 'fluent:' + name"))]
    out['cl2b+bugs2'] = out['cl2b+bugs'] + out['fluent_ns']
    out['cl2b+bugs3'] = out['cl2b+bugs2'] + [('patch', 'cat_names', '')]
    local2 = [('setattr', I + 'v2:_sweep_local_order', _local_order_fn(2)),
              ('src', I + 'v2:129', ('order = list(nodes)', 'order = _sweep_local_order(nodes, s)')),
              ('src', I + 'v2:130', ('random.Random(s).shuffle(order)', 'None'))]
    parts = {
        'ids': [('patch', 'content_ids_slots', '')],
        'fam': out['fam_body_sorted'],
        'sym': [('patch', 'symmetrize_slots', '')],
        'local': local2,
        'att': out['att_weight_alone'],
        'c11': out['c11p_tie_both'],
        'ggab': out['gg_total'] + out['alias_none'] + [('patch', 'bridge_most_rules_keep', '')],
        'bug11ns': out['bug11_no_fluent_names'] + out['fluent_ns'],
        'bug76': out['bug76_alone_only'],
        'cat': [('patch', 'cat_names', '')],
    }
    full = [x for k in parts for x in parts[k]]
    out['abl_full'] = full
    for drop in ('sym', 'local', 'att', 'ggab', 'fam', 'cat', 'bug11ns'):
        out['abl_no_' + drop] = [x for k in parts if k != drop for x in parts[k]]
    out['abl_c11alone'] = [x for k in parts if k != 'c11' for x in parts[k]] + out['c11p_tie_alone']
    for r in (32, 64):
        out['abl_full_runs%d' % r] = full + [('const', 'v2.CONSENSUS_RUNS', r)]
        out['abl_nosym_runs%d' % r] = out['abl_no_sym'] + [('const', 'v2.CONSENSUS_RUNS', r)]
    for r in (16, 32, 64):
        for t in (0.85, 0.9, 0.95):
            out['cg_r%d_t%s' % (r, t)] = full + [('const', 'v2.CONSENSUS_RUNS', r), ('const', 'v2.CONSENSUS_THRESHOLD', t)]
    r32 = out['cg_r32_t0.95']
    out['r32+i6'] = r32 + out['i6_slot_positions']
    out['r32+hub5'] = r32 + out['hubfloor_5']
    out['r32+i6+slot3'] = r32 + out['i6_slot_positions'] + out['slotclass_3']
    out['r32+i6+hub5'] = r32 + out['i6_slot_positions'] + out['hubfloor_5']
    # Time-boxed fix of the four placements the blind reviewers objected to (user, 2026-12-23): C11' leaves an
    # exactly tied statement alone instead of joining every tied group; then one piece at a time.
    c95 = [('const', 'v2.CONSENSUS_RUNS', 32), ('const', 'v2.CONSENSUS_THRESHOLD', 0.95)]
    alone = lambda skip=(): [x for k in parts if k != 'c11' and k not in skip for x in parts[k]] + out['c11p_tie_alone'] + c95
    out['r32a'] = alone()
    out['r32a_nosym'] = alone(('sym',))
    out['r32a_nobug11ns'] = alone(('bug11ns',))
    out['r32a_nobug76'] = alone(('bug76',))
    headtie = [('setattr', I + 'v2:_sweep_head', _head_key),
               ('src', I + 'v2:1172', ('tied = _secondary(f, tied, big, g)',
                                       'tied = _sweep_head(f, _secondary(f, tied, big, g), big, pool_nodes)'))]
    head = lambda skip=(): [x for k in parts if k != 'c11' and k not in skip for x in parts[k]] + headtie + out['c11p_tie_both'] + c95
    out['r32h'] = head()
    for k in ('sym', 'bug11ns', 'bug76', 'att', 'ggab', 'local', 'fam', 'cat'):
        out['r32h_no_' + k] = head((k,))
    out['r32h_no_names'] = head(('bug11ns', 'cat'))
    out['r16h_no_sym'] = [x for x in head(('sym',)) if x not in c95]
    for how in ('min', 'max', 'median'):
        out['r32h_sym' + how] = head(('sym',)) + [('patch', 'symmetrize_slots_' + how, '')]
    for how in ('min', 'max', 'median'):
        out['r32a_sym' + how] = alone(('sym',)) + [('patch', 'symmetrize_slots_' + how, '')]
    out['split_largest'] = [('const', 'v2.SPLIT_RULE', 'largest')]
    for name in _PATCHES:
        out['a9_' + name] = [('patch', name, '')]
    out['a2_plumb_tie_keep'] = [('plumbtie', '', '')]
    for a in ('leiden', 'infomap', 'walktrap', 'fastgreedy', 'label_propagation', 'leading_eigenvector'):
        out['algo_' + a] = [('algo', a, '')]
    from tools.sweep3c import variants_audit   # the audit's multi-line alternatives (#648)
    variants_audit.add(out, _PATCHES_LATE)
    return out


ALL = None


def get(name):
    global ALL
    if ALL is None:
        ALL = build()
    return ALL[name]
