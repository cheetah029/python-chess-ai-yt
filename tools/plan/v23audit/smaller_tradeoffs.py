"""Narrower versions of two mixed changes (#653, 2026-12-25), looked for so that each costs as little as possible.

A family is a class of statements that say the same thing for different moves (V2.2, amendment 6). V2.3 lets a
statement's own move come first, which breaks every family up. Here a family keeps its statements when
- t_acts3, t_acts4: at least 3 (4) different moves share it;
- t_half: more than half of the game's moves share it;
- t_third: at least 3 moves and at least a third of the game's moves share it;
- t_whole: it holds every statement with a move that concludes about its fluent or relation;
- t_most3: at least 3 moves share it, and it holds more than half of those statements;
- t_state3: at least 3 moves share it, and it sets the state;
- t_shared: at least 3 moves, and more than half of the game's moves, share it;
- t_owned: as t_shared, and it holds everything each of its moves says about that fluent or relation;
- t_rule: as t_owned, and the family sets the state (`next`). t_rule_*: the same with other numbers of moves.
The legality link joins a permission to the statements that read its move:
- t_carry: only to `next` and to the helpers a `next` uses, directly or through other helpers;
- t_carry_pos: as t_carry, but only through helpers a statement uses positively: one used only under a `not`
  (`~alters(...)`) says what a move does not leave alone, not what the move does;
- t_no_sees: to all but the statements that only tell a player something (`sees`).
'a+b' applies both.
"""
import collections

FAMILY = ('t_acts3', 't_acts4', 't_half', 't_third', 't_whole', 't_most3', 't_state3', 't_shared', 't_owned') + (
    't_rule', 't_rule_2half', 't_rule_2', 't_rule_3', 't_rule_4', 't_rule_3third', 't_rule_all')
LINK = ('t_carry', 't_no_sees', 't_carry_pos')
NAMES = FAMILY + LINK


def about(node):
    raw = node.raw
    term = raw[1] if isinstance(raw, tuple) and raw[0] == '<=' else raw
    if isinstance(term, tuple) and term[0] == 'next':
        term = term[1]
        return 'state', term[0] if isinstance(term, tuple) else term
    return node.head_kind, term[0] if isinstance(term, tuple) else term


def kept(rule, families, nodes):
    """The statements whose family comes before their own move."""
    by_id, members = {n.node_id: n for n in nodes}, collections.defaultdict(list)
    for s, f in families.items():
        members[f].append(by_id[s])
    moves = {n.action_type for n in nodes if n.head_kind == 'legal' and n.action_type}
    total = collections.Counter(about(n) for n in nodes if n.actions_read)
    out = set()
    for f, ms in members.items():
        k = len(set().union(*(m.actions_read for m in ms)))
        share = len(ms) / total[about(ms[0])]
        mine, acts = {m.node_id for m in ms}, set().union(*(m.actions_read for m in ms))
        state = about(ms[0])[0] == 'state'
        whole = all(n.node_id in mine for n in nodes if about(n) == about(ms[0]) and acts & set(n.actions_read))
        if {'t_acts3': k >= 3, 't_acts4': k >= 4, 't_half': 2 * k > len(moves),
                't_third': k >= 3 and 3 * k >= len(moves), 't_whole': k >= 2 and share == 1,
                't_shared': k >= 3 and 2 * k > len(moves),
                't_rule': k >= 3 and 2 * k > len(moves) and whole and state,
                't_rule_2half': k >= 2 and 2 * k > len(moves) and whole and state,
                't_rule_2': k >= 2 and whole and state,
                't_rule_3': k >= 3 and whole and state,
                't_rule_4': k >= 4 and whole and state,
                't_rule_3third': k >= 3 and 3 * k >= len(moves) and whole and state,
                't_rule_all': k >= 3 and k == len(moves) and whole and state,
                't_owned': k >= 3 and 2 * k > len(moves) and whole,
                't_most3': k >= 3 and share > .5, 't_state3': k >= 3 and about(ms[0])[0] == 'state'}[rule]:
            out.update(m.node_id for m in ms)
    return out


def positive(term):
    """The names of a condition that hold when it does: nothing under a `not`."""
    if not isinstance(term, tuple) or term[0] == 'not':
        return set()
    return set().union(*(positive(t) for t in term[1:])) if term[0] in ('or', 'and') else {term[0]}


def carriers(nodes, only_positive=False):
    """The `next` statements and every helper one of them uses, directly or not."""
    defines, todo = collections.defaultdict(list), [n for n in nodes if n.head_kind == 'fluent_write']
    for n in nodes:
        if n.head_kind == 'derived' and n.head_predicate:
            defines[n.head_predicate].append(n)
    seen = {n.node_id for n in todo}
    while todo:
        n = todo.pop()
        used = n.body_predicates
        if only_positive:
            used = set(used) & set().union(*(positive(t) for t in n.raw[2:])) if len(n.raw) > 2 else ()
        for p in used:
            for d in defines.get(p, ()):
                if d.node_id not in seen:
                    seen.add(d.node_id)
                    todo.append(d)
    return seen


def patch(name):
    from lgref.identify import graph, v2
    import new_choices
    for part in name.split('+'):
        if part in FAMILY:
            v2.__dict__['_family_first'] = lambda families, nodes, rule=part: kept(rule, families, nodes)
            new_choices.source_edit(
                'identify', 'families = {s: f for s, f in families.items() if s not in keys}',
                'first = _family_first(families, nodes); '
                'families = {s: f for s, f in families.items() if s not in keys or s in first}')
        elif part in LINK:
            def edges(self, rule=part):
                by = collections.defaultdict(lambda: ([], []))
                ok = carriers(self.nodes, rule == 't_carry_pos') if rule != 't_no_sees' else {
                    n.node_id for n in self.nodes if n.head_predicate != 'sees'}
                for n in self.nodes:
                    if n.head_kind == 'legal' and n.action_type:
                        by[n.action_type][0].append(n)
                    for a in n.actions_read if n.node_id in ok else ():
                        by[a][1].append(n)
                for legals, readers in by.values():
                    for a in legals:
                        for b in readers:
                            self._add('legality', a, b, directed=False)
            graph.ClauseGraph._legality_edges = edges
        else:
            raise ValueError(name)
