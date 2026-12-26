"""Fixes tried for the weak spots found by reading Royal Chess's groups (#653, 2026-12-25). 'x_a+x_b' applies both.

x_single: a helper is split by piece only if some piece has two or more of its statements;
x_single2: ... or some user of the helper is about a move those pieces belong to;
x_single3: ... or some statement about such a move uses the helper, directly or through other helpers;
x_single4: ... or nothing uses the helper at all;
x_move: a statement's subject is the one its own move names (`move(queen, ...)`), else the one it mentions, as before;
x_legal: a permission left over never joins a group about another move;
x_legal2: the same, but two left-over permissions may still join each other;
x_legal3: the same, only for groups that carry out another move (some statement in them reads a move);
x_legal4: the same, only for groups about a move that some statement reads (a move with an effect);
x_legal5: instead, a permission of a move nothing reads leaves a group about another move that has an effect for the one
group that changes what it reads, if there is exactly one;
x_stub: a statement that only passes on a helper joins the group with most of that helper's rules only if it holds more than half;
x_frame: a rule most moves share takes in the group of the same fluent's other `next` rules, if that group is about no move;
x_splitN: a finished group of N or more statements about no move is divided by the same consensus, run on it alone.
"""


def patch(name):
    from lgref.identify import v2, v23_order, v23_lone
    import new_choices
    for part in name.split('+'):
        if part == 'x_single':
            new_choices.source_edit('subject_parts', 'if len(set(found)) >= floor:',
                                    'if len(set(found)) >= floor and len(set(found)) < len(found):')
        elif part in ('x_single2', 'x_single3', 'x_single4'):
            v2.__dict__['_own_table'] = {'x_single2': own_table, 'x_single3': own_table_through}.get(part, own_or_unused)
            new_choices.source_edit('subject_parts', 'if len(set(found)) >= floor:',
                                    'if len(set(found)) >= floor and (len(set(found)) < len(found) or _own_table(pred, found, owner, nodes)):')
        elif part == 'x_move':
            v2.__dict__['_moves_own'] = moves_own
            new_choices.source_edit('rule_keys', '        keys[n.node_id] = (action,',
                                    '        named = _moves_own(n) & subjects.get(action, set())\n'
                                    '        if len(named) == 1:\n            mentioned = named\n'
                                    '        keys[n.node_id] = (action,')
        elif part in ('x_legal', 'x_legal2', 'x_legal3', 'x_legal4'):
            new_choices.source_edit('attach', 'if action_keys is not None and foreign(f, other):',
                                    'if f in _LEGAL and %sforeign(f, other):' % (
                                        {'x_legal': '', 'x_legal2': 'len(other) > 1 and ',
                                         'x_legal3': 'other & _READERS and ',
                                         'x_legal4': 'any(action_keys[o][0] in _READ for o in other if action_keys.get(o)) and '}[part]))
            new_choices.source_edit('identify', 'if no_cross_attach else None),', 'if True else None),')
            plain = v2.attach

            def attach(level, setup, ids, g, **k):
                v2.__dict__['_LEGAL'] = {n.node_id for n in k['pool_nodes'] if n.head_kind == 'legal'}
                v2.__dict__['_READERS'] = {n.node_id for n in k['pool_nodes'] if n.actions_read}
                v2.__dict__['_READ'] = set().union(*(n.actions_read for n in k['pool_nodes']))
                return plain(level, setup, ids, g, **k)
            v2.attach = attach
        elif part == 'x_legal5':
            inner = v23_lone.place_lone

            def place_waiting(nodes, groups, setup):
                return inner(nodes, waiting(nodes, groups, setup, v2, v23_lone), setup)
            v23_lone.place_lone = place_waiting
        elif part == 'x_stub':
            from lgref.identify import v23
            import inspect
            text = inspect.getsource(v23.attacher)
            old = 'if len(tied) == 1:'
            assert text.count(old) == 1
            exec(compile(text.replace(old, 'if len(tied) == 1 and 2 * top > len(members):'), 'x_stub', 'exec'), v23.__dict__)  # nosec
        elif part == 'x_frame':
            whole = v2.definitions_whole

            def definitions_whole(groups, nodes, setup, *a, **k):
                out = [set(x) for x in whole(groups, nodes, setup, *a, **k)]
                return join_frames(out, nodes, set(setup), v2, v23_order)
            v2.definitions_whole = definitions_whole
        elif part.startswith('x_split'):
            size, plain_lone = int(part[7:]), v23_lone.place_lone

            def place_lone(nodes, groups, setup):
                groups, setup, moves = plain_lone(nodes, groups, setup)
                return divide(groups, nodes, size, v2), setup, moves
            v23_lone.place_lone = place_lone
        else:
            raise ValueError(name)


def moves_own(node):
    """The constants inside the move a statement permits or reads."""
    out = set()

    def constants(t):
        if isinstance(t, str):
            if not t.startswith('?'):
                out.add(t)
        else:
            for c in t[1:]:
                constants(c)
    raw = node.raw
    for t in raw[1:] if raw[0] == '<=' else (raw,):
        if isinstance(t, tuple) and t[0] in ('legal', 'does') and len(t) > 2:
            constants(t[2])
    return out


def fluent(n):
    head = n.raw[1] if n.raw[0] == '<=' else n.raw
    if not (isinstance(head, tuple) and head[0] == 'next'):
        return None
    return head[1][0] if isinstance(head[1], tuple) else head[1]


def join_frames(groups, nodes, setup, v2, v23_order):
    by = {n.node_id: n for n in nodes}
    shared = v23_order.shared_rules(v2.action_families(nodes), nodes)
    keys = v2.rule_keys(nodes, exclusions=True, parts=True)
    for f in sorted({fluent(by[s]) for s in shared}):
        home = [g for g in groups if any(s in shared and fluent(by[s]) == f for s in g)]
        more = [g for g in groups if g not in home and g != setup and not any(s in keys for s in g)
                and {fluent(by[s]) for s in g} - {None} == {f}]
        if len(home) == 1:
            for g in more:
                home[0] |= g
                g.clear()
    return [g for g in groups if g]


def divide(groups, nodes, size, v2):       # seed 0 here; the built version uses the run's own seed
    keys, out = v2.rule_keys(nodes, exclusions=True, parts=True), []
    for g in groups:
        if len(g) < size or any(s in keys for s in g):
            out.append(g)
            continue
        part = [n for n in nodes if n.node_id in g]
        pieces = v2.consensus_partition(part, v2.co_assignment(part, seed=0))
        pieces = [frozenset(p) for p in pieces]
        out += pieces if len(pieces) > 1 and min(map(len, pieces)) > 1 else [g]
    return out


def waiting(nodes, groups, setup, v2, v23_lone):
    keys, flow = v2.rule_keys(nodes, exclusions=True, parts=True), v23_lone.Flow(nodes)
    effects = set().union(*(n.actions_read for n in nodes))
    groups, moves = [set(g) for g in groups], []
    for n in nodes:
        if n.head_kind != 'legal' or n.action_type in effects:
            continue
        home = next((k for k, g in enumerate(groups) if n.node_id in g), None)
        if home is None:
            continue
        others = {keys[s][0] for s in groups[home] - {n.node_id} if s in keys}
        writers = [k for k, g in enumerate(groups) if k != home
                   and any(flow.writes.get(s, set()) & flow.reads.get(n.node_id, set()) for s in g)]
        if len(others) == 1 and others & effects and len(writers) == 1:
            moves.append((n.node_id, home, writers[0]))
    for s, a, b in moves:
        groups[a].discard(s)
        groups[b].add(s)
    return [frozenset(g) for g in groups if g]


def own_table(pred, found, owner, nodes):
    moves = set().union(*(owner[p] for p in found))
    return any(pred in n.body_predicates and (set(n.actions_read) | ({n.action_type} if n.head_kind == 'legal' else set())) & moves
               for n in nodes)


def own_table_through(pred, found, owner, nodes):
    moves, reach = set().union(*(owner[p] for p in found)), {pred}
    while True:
        users = [n for n in nodes if n.body_predicates & reach]
        if any((set(n.actions_read) | ({n.action_type} if n.head_kind == 'legal' else set())) & moves for n in users):
            return True
        more = {n.head_predicate for n in users if n.head_kind == 'derived' and n.head_predicate} - reach
        if not more:
            return False
        reach |= more


def own_or_unused(pred, found, owner, nodes):
    return own_table_through(pred, found, owner, nodes) or not any(
        pred in n.body_predicates and n.head_predicate != pred for n in nodes)
