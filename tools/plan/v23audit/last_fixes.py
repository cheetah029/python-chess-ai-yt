"""The last fixes tried before the freeze (#653, 2026-12-25), on e7a9559. 'z_a+z_b' applies both.

z_home:  a helper definition none of whose users is in its own group, and all of whose users are in ONE other group, joins it;
z_homeM: the same, only out of a group that holds something else's users too (never empties a group);
z_homeT, z_homeA: z_home, only if the definition's total (mean) link weight to that group is larger than to the rest of its own;
z_end: a left-over `terminal` or `goal` statement joins, of the groups it is linked to, one that holds such statements;
z_end2: a lone `terminal` or `goal` statement joins the one other group that holds such statements, if there is one;
z_end3: z_end2, only if an ending statement there reads a fluent, or uses a relation, that it does too;
z_state: a helper definition about no move that is the only reader, outside one group, of a fluent whose `next` rules are all
in that group joins that group; z_state1: only if it reads no other fluent; z_state2, z_state3: the same two, only into a group about no move;
z_state4: z_state3 for any number of such helpers, if they are all the readers outside that group;
z_ways: a group whose `terminal` rules name two or more different condition relations is split by them, if every statement but
plain facts belongs to exactly one condition and each part has a `goal` rule; facts for several stay together;
z_generic: a statement that reads a move whose own arguments name no subject is about no subject (`does(R, move(P, ...))`);
z_absorb: when a large group is divided, a piece all of whose users outside it are in one other piece joins that piece;
z_absorbR: z_absorb for pieces of which at most half are facts (a table stays apart), all joined at once until nothing changes
(so no order); z_absorbU: the same without the condition on facts;
z_stray: z_home for a definition that no statement of its group uses and that uses none of them;
z_stray2: z_stray, only if at least two other statements stay behind;
z_absorbN: the same, for pieces of at most N statements."""
import collections


def patch(name):
    from lgref.identify import v2, v23_order as o
    import new_choices
    for part in name.split('+'):
        if part == 'z_ways':
            whole = o.divide
            o.divide = lambda groups, nodes, seed, view=None, whole=whole: whole(ways(groups, nodes), nodes, seed, view)
        elif part in ('z_state', 'z_state1', 'z_state2', 'z_state3', 'z_state4'):
            whole = o.divide

            if part == 'z_state4':
                o.divide = lambda groups, nodes, seed, view=None, whole=whole: whole(
                    state_helpers(groups, view or nodes, v2), nodes, seed, view)
                continue

            def divide(groups, nodes, seed, view=None, whole=whole, single=part in ('z_state1', 'z_state3'), free=part in ('z_state2', 'z_state3')):
                return whole(keepers(groups, nodes, view or nodes, v2, single, free), nodes, seed, view)
            o.divide = divide
        elif part in ('z_end2', 'z_end3'):
            from lgref.identify import v23_lone
            plain_lone = v23_lone.place_lone

            def place_lone(nodes, groups, setup, share=part == 'z_end3'):
                flow = v23_lone.Flow(nodes)
                body = {n.node_id: flow.reads.get(n.node_id, set()) | set(n.body_predicates) for n in nodes}
                ends = {n.node_id for n in nodes if n.head_kind in ('terminal', 'goal')}
                groups = [set(g) for g in groups]
                lone = [k for k, g in enumerate(groups) if len(g) == 1 and g <= ends]
                homes = [k for k, g in enumerate(groups) if len(g) > 1 and g & ends]
                if len(homes) == 1:
                    for k in lone:
                        if share and not any(body[s] & body[e] for s in groups[k] for e in groups[homes[0]] & ends):
                            continue
                        groups[homes[0]] |= groups[k]
                        groups[k] = set()
                return plain_lone(nodes, [frozenset(g) for g in groups if g], setup)
            v23_lone.place_lone = place_lone
        elif part == 'z_end':
            v2.__dict__['_ENDS'] = set()
            new_choices.source_edit('attach', '        for j, other in enumerate(targets):\n            if f in other:\n                continue\n',
                                    '        near = [bool(f in _ENDS and other & _ENDS and affinity_weight(frozenset([f]), other, None, g) > (0.0,))'
                                    ' for other in targets]\n'
                                    '        for j, other in enumerate(targets):\n            if f in other or any(near) and not near[j]:\n                continue\n')
            plain_attach = v2.attach

            def attach(level, setup, ids, g, *a, **k):
                v2.__dict__['_ENDS'] = {n.node_id for n in k.get('pool_nodes') or () if n.head_kind in ('terminal', 'goal')}
                return plain_attach(level, setup, ids, g, *a, **k)
            v2.attach = attach
        elif part in ('z_homeT', 'z_homeA'):
            whole = o.divide

            def divide(groups, nodes, seed, whole=whole, mean=part == 'z_homeA'):
                from lgref.identify import cluster
                from lgref.identify.graph import ClauseGraph
                g = cluster.weighted_graph(ClauseGraph(list(nodes)), v2.WEIGHTS)

                def stronger(d, home, there):
                    def w(q):
                        t = sum(g[a][b]['weight'] for a in d for b in q if g.has_edge(a, b))
                        return round(t / max(len(q), 1) if mean else t, 9)
                    return w(there) > w(home - d)
                return go_home(whole(groups, nodes, seed), nodes, v2, False, stronger)
            o.divide = divide
        elif part == 'z_generic':
            new_choices.source_edit('rule_keys', '            mentioned = named if len(named) == 1 else mentioned\n',
                                    '            mentioned = named if len(named) == 1 or (n.actions_read and '
                                    "n.head_kind != 'legal') else mentioned\n")
        elif part in ('z_home', 'z_homeM'):
            whole, only = o.divide, part == 'z_homeM'

            def divide(groups, nodes, seed, whole=whole, only=only):
                return go_home(whole(groups, nodes, seed), nodes, v2, only)
            o.divide = divide
        elif part in ('z_stray', 'z_stray2'):
            whole = o.divide

            def divide(groups, nodes, seed, whole=whole, strict=part == 'z_stray2'):
                callers = v2.callers_of(nodes)

                def apart(d, home, there):
                    rest = home - d
                    if strict and len(rest) < 2:
                        return False
                    return not any(callers.get(r, set()) & d for r in rest) and not any(callers.get(s, set()) & rest for s in d)
                return go_home(whole(groups, nodes, seed), nodes, v2, False, apart)
            o.divide = divide
        elif part in ('z_absorbR', 'z_absorbU'):
            plain = o.whole_definitions
            o.whole_definitions = lambda pieces, nodes, plain=plain, tables=part == 'z_absorbR': gather(
                plain(pieces, nodes), nodes, v2, tables)
        elif part.startswith('z_absorb'):
            size, plain = int(part[8:] or 10 ** 6), o.whole_definitions
            o.whole_definitions = lambda pieces, nodes, size=size, plain=plain: absorb(plain(pieces, nodes), nodes, v2, size)
        else:
            raise ValueError(name)


def users_of(statements, callers):
    return set().union(*(callers.get(s, set()) for s in statements)) - set(statements)


def go_home(groups, nodes, v2, only, ok=None):
    callers, groups = v2.callers_of(nodes), [set(g) for g in groups]
    defs, keys = collections.defaultdict(set), v2.rule_keys(nodes, exclusions=True, parts=True)
    for n in nodes:
        if n.head_kind in ('derived', 'fact') and n.head_predicate:
            defs[n.head_predicate].add(n.node_id)
    moves = []
    for _name, d in sorted(defs.items(), key=lambda kv: sorted(kv[1])):
        home = [k for k, g in enumerate(groups) if d & g]
        if len(home) != 1 or not d <= groups[home[0]] or any(s in keys for s in d):
            continue
        use = users_of(d, callers)
        where = {k for k, g in enumerate(groups) if use & g}
        rest = groups[home[0]] - d
        if ok and not (len(where) == 1 and ok(d, groups[home[0]], groups[next(iter(where))])):
            continue
        if use and len(where) == 1 and home[0] not in where and (not only or users_of(rest, callers) or len(rest) > 1):
            # it stays if it uses, or is about, what is left of its group more than its user does
            moves.append((d, home[0], next(iter(where))))
    for d, a, b in moves:
        groups[a] -= d
        groups[b] |= d
    return [frozenset(g) for g in groups if g]


def absorb(pieces, nodes, v2, size):
    callers, pieces = v2.callers_of(nodes), [set(p) for p in pieces]
    while True:
        for k, p in enumerate(pieces):
            use = users_of(p, callers) & set().union(*pieces)
            where = [j for j, q in enumerate(pieces) if j != k and use & q]
            if use and len(where) == 1 and len(p) <= size:
                pieces[where[0]] |= p
                del pieces[k]
                break
        else:
            return [frozenset(p) for p in pieces]


def gather(pieces, nodes, v2, tables):
    by_name = collections.defaultdict(set)          # who uses each relation; `v2.callers_of` leaves facts out
    for n in nodes:
        for name in n.body_predicates:
            by_name[name].add(n.node_id)
    callers = {n.node_id: by_name[n.head_predicate] for n in nodes if n.head_kind not in v2._NOT_DEFINITIONS}
    pieces = [set(p) for p in pieces]
    facts = {n.node_id for n in nodes if n.head_kind == 'fact'}
    while True:
        inside, to = set().union(*pieces), {}
        for k, p in enumerate(pieces):
            use = users_of(p, callers) & inside
            where = [j for j, q in enumerate(pieces) if j != k and use & q]
            if len(where) == 1 and not (tables and len(p) > 1 and 2 * len(p & facts) > len(p)):
                to[k] = where[0]
        if not to:
            return [frozenset(p) for p in pieces]
        root = list(range(len(pieces)))

        def find(x):
            while root[x] != x:
                x = root[x]
            return x
        for a, b in to.items():
            ra, rb = find(a), find(b)
            if ra != rb:
                root[max(ra, rb)] = min(ra, rb)
        joined = {}
        for k, p in enumerate(pieces):
            joined.setdefault(find(k), set()).update(p)
        pieces = list(joined.values())


def keepers(groups, nodes, view, v2, single, free=False):
    keys, groups = v2.rule_keys(view, exclusions=True, parts=True), [set(g) for g in groups]
    where, defs = collections.defaultdict(set), collections.defaultdict(set)
    reads, writes = collections.defaultdict(set), collections.defaultdict(set)
    by = {n.node_id: n for n in view}
    for k, g in enumerate(groups):
        for s in g:
            where[s].add(k)
    for n in view:
        for f in n.fluents_read:
            reads[f].add(n.node_id)
        if n.head_kind != 'fluent_init':
            for f in n.fluents_written:
                writes[f].add(n.node_id)
        if n.head_kind == 'derived' and n.head_predicate:
            defs[n.head_predicate].add(n.node_id)
    moves = []
    for _name, d in sorted(defs.items(), key=lambda kv: sorted(kv[1])):
        home = set().union(*(where[s] for s in d))
        if len(home) != 1 or any(s in keys or by[s].fluents_written for s in d):
            continue
        read, to = set().union(*(by[s].fluents_read for s in d)), set()
        if single and len(read) != 1:
            continue
        for f in read:
            at = set().union(*(where[s] for s in writes[f])) if writes[f] else set()
            if len(at) == 1 and at != home and all(s in d or where[s] == at for s in reads[f] | writes[f]):
                if not (free and any(s in keys for s in groups[next(iter(at))])):
                    to |= at
        if len(to) == 1 and len(groups[next(iter(home))] - d) != 1:
            moves.append((d, next(iter(home)), next(iter(to))))
    for d, a, b in moves:
        groups[a] -= d
        groups[b] |= d
    return [frozenset(g) for g in groups if g]


def state_helpers(groups, view, v2):
    keys, groups = v2.rule_keys(view, exclusions=True, parts=True), [set(g) for g in groups]
    where, defs = collections.defaultdict(set), collections.defaultdict(set)
    reads, writes = collections.defaultdict(set), collections.defaultdict(set)
    for k, g in enumerate(groups):
        for s in g:
            where[s].add(k)
    for n in view:
        for f in n.fluents_read:
            reads[f].add(n.node_id)
        for f in n.fluents_written if n.head_kind != 'fluent_init' else ():
            writes[f].add(n.node_id)
        if n.head_kind == 'derived' and n.head_predicate:
            defs[n.head_predicate].add(n.node_id)
    of, by = {s: d for d, ss in defs.items() for s in ss}, {n.node_id: n for n in view}
    moves = []
    for f in sorted(writes):
        at = set().union(*(where[s] for s in writes[f]))
        if len(at) != 1:
            continue
        (home,) = at
        outside = {s for s in reads[f] if where[s] != at}
        helpers = {of.get(s) for s in outside}
        if not outside or None in helpers or any(s in keys for s in groups[home]):
            continue
        members = set().union(*(defs[d] for d in helpers))
        if any(s in keys or by[s].fluents_written or not by[s].fluents_read <= {f} for s in members):
            continue
        old = set().union(*(where[s] for s in members))
        if any(len(where[s]) != 1 for s in members) or any(len(groups[k] - members) == 1 for k in old):
            continue
        moves.append((members, home))
    for members, home in moves:
        for g in groups:
            g -= members
        groups[home] |= members
    return [frozenset(g) for g in groups if g]


def ways(groups, nodes):
    by, out = {n.node_id: n for n in nodes}, []
    defs = collections.defaultdict(set)
    for n in nodes:
        if n.head_kind in ('derived', 'fact') and n.head_predicate:
            defs[n.head_predicate].add(n.node_id)
    for g in groups:
        ends = [by[s] for s in g if by[s].head_kind == 'terminal']
        names = {n.node_id: set(n.body_predicates) for n in ends}
        ways_ = set().union(*names.values()) if ends else set()
        if len(ways_) < 2 or any(len(v) != 1 for v in names.values()) or any(not defs[w] <= set(g) for w in ways_):
            out.append(g)
            continue
        part = {w: set(defs[w]) | {s for s, v in names.items() if v == {w}} for w in ways_}
        for w in ways_:                                          # what the condition is built from, inside the group
            todo = list(defs[w])
            while todo:
                for name in by[todo.pop()].body_predicates:
                    for s in defs[name] & set(g) - part[w]:
                        part[w].add(s)
                        todo.append(s)
        for s in g:
            if by[s].head_kind == 'goal':
                for w in ways_:
                    if w in by[s].body_predicates:
                        part[w].add(s)
        count = collections.Counter(s for p in part.values() for s in p)
        rest = set(g) - set(count)
        several = {s for s, c in count.items() if c > 1}
        if any(by[s].head_kind != 'fact' for s in rest | several) or any(
                not any(by[s].head_kind == 'goal' for s in p) for p in part.values()):
            out.append(g)
            continue
        pieces = [frozenset(p - several) for p in part.values()] + ([frozenset(rest | several)] if rest | several else [])
        out += pieces if min(map(len, pieces)) > 1 else [g]
    return out
