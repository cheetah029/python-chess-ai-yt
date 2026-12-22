"""Amendment 12k (#634, user decision 2026-12-21): placing statements left alone in a group.

In plain words: after V2.3 has grouped a game's statements, a few statements can end up in a group of
their own (for example montyhall's "the game ends at step 4", or peg solitaire's "there is one
player"). Such a one-statement group is not a rule. This step finds each one and, where the game's
own structure says where it belongs, moves it there:

1. **Its users first.** If other statements use the lone statement's predicate (it is a helper), and
   all of those users sit in one group, it joins that group.
2. **Else the fluent it watches.** If nothing uses it (it states an ending, a score, a legal move or
   what a player sees), it joins the group that changes a fluent it reads, if exactly one group
   changes that fluent.
3. **A lone role fact** ("this player exists") joins the setup group, the starting description that
   is never removed.
4. Otherwise it stays alone.

"Reads a fluent" and "changes a fluent" are traced through helpers, so a game that writes
`holds(step(4))` with `holds(X) :- true(X)` reads `step` exactly as `true(step(4))` does, and a fact
`after(step(4), R, M)` used by `next(F) :- does(R, M) & after(F, R, M)` changes `step` exactly as
`next(step(4))` does. That keeps the step the same under the invariance rewrites.

**Order does not matter.** Every decision is made from the grouping as V2.3 left it, and a lone
statement only ever joins a group of two or more statements (never another lone one). So the
result is the same in whatever order the lone groups are looked at (tested).

The rule reads only the statements' terms and the groups; it never reads a statement's name or a
game's identity."""

import collections

#: game keywords: a statement whose head is one of these has no users inside the description
KEYWORDS = frozenset({'terminal', 'goal', 'legal', 'next', 'sees', 'init', 'true', 'does', 'distinct',
                      'not', 'or', 'base', 'input', 'role'})


def _is_var(t):
    return isinstance(t, str) and t.startswith('?')


def _head_body(raw):
    if isinstance(raw, tuple) and raw and raw[0] == '<=':
        return raw[1], list(raw[2:])
    return raw, []


def _literals(body):
    out = []
    for lit in body:
        if isinstance(lit, tuple) and lit and lit[0] in ('not', 'or'):
            out.extend(_literals(list(lit[1:])))
        else:
            out.append(lit)
    return out


def _pred(t):
    return t[0] if isinstance(t, tuple) else t


def _args(t):
    return list(t[1:]) if isinstance(t, tuple) else []


def _functor(t):
    if _is_var(t):
        return None
    return t[0] if isinstance(t, tuple) else t


class Flow(object):
    """Which fluents each statement reads and changes, traced through helpers.

    An argument position is a READ position if its value reaches the argument of `true` (through shared
    variables, at any depth), and a WRITE position if it reaches the argument of a `next` head. A
    statement reads fluent f if a body literal holds a term named f at a read position, or calls a
    predicate whose statements read f; it changes f if its head holds a term named f at a write position
    (a `next` head included)."""

    def __init__(self, nodes):
        clauses = [(n.node_id,) + _head_body(n.raw) for n in nodes]
        read, write = {('true', 0)}, set()
        for _sid, h, b in clauses:
            if _pred(h) == 'next' and _args(h) and _is_var(_args(h)[0]):
                v = _args(h)[0]
                for lit in _literals(b):
                    write.update((_pred(lit), j) for j, x in enumerate(_args(lit)) if x == v)
        changed = True
        while changed:
            changed = False
            for _sid, h, b in clauses:
                for i, a in enumerate(_args(h)):
                    if not _is_var(a):
                        continue
                    for lit in _literals(b):
                        for j, x in enumerate(_args(lit)):
                            if x != a:
                                continue
                            if (_pred(lit), j) in read and (_pred(h), i) not in read:
                                read.add((_pred(h), i))
                                changed = True
                            if (_pred(h), i) in write and (_pred(lit), j) not in write:
                                write.add((_pred(lit), j))
                                changed = True
        direct = {}
        self.writes, self.heads, self.calls = {}, {}, {}
        for sid, h, b in clauses:
            self.heads[sid] = _pred(h)
            self.calls[sid] = {_pred(lit) for lit in _literals(b)}
            direct[sid] = {_functor(x) for lit in _literals(b) for j, x in enumerate(_args(lit))
                           if (_pred(lit), j) in read and _functor(x) is not None}
            w = set()
            if _pred(h) == 'next' and _args(h) and _functor(_args(h)[0]) is not None:
                w.add(_functor(_args(h)[0]))
            w.update(_functor(a) for i, a in enumerate(_args(h))
                     if (_pred(h), i) in write and _functor(a) is not None)
            self.writes[sid] = w
        by_pred = collections.defaultdict(set)
        changed = True
        while changed:
            changed = False
            for sid in direct:
                r = set(direct[sid])
                for q in self.calls[sid]:
                    if q != self.heads[sid]:
                        r |= by_pred[q]
                if not r <= by_pred[self.heads[sid]]:
                    by_pred[self.heads[sid]] |= r
                    changed = True
        self.reads = {sid: set(direct[sid]).union(*[by_pred[q] for q in self.calls[sid]
                                                    if q != self.heads[sid]])
                      for sid in direct}


def place_lone(nodes, groups, setup):
    """`groups`: the displayed groups (frozensets of statement ids, the setup group excluded); `setup`: the
    setup group (a frozenset, possibly empty). Returns (groups, setup, moves): the new displayed groups (in
    the same order, emptied lone groups dropped), the new setup group, and [(statement, 'setup' or the
    sorted members of the group it joined)]. Decisions read the input grouping only (order-independent)."""
    flow = Flow(nodes)
    groups = [frozenset(g) for g in groups]
    setup = frozenset(setup or ())
    home = {}
    for k, g in enumerate(groups):
        for s in g:
            home.setdefault(s, set()).add(k)
    target = {}
    for k, g in enumerate(groups):
        if len(g) != 1:
            continue
        (s,) = tuple(g)
        h = flow.heads.get(s)
        if h is None:
            continue
        if h == 'role':
            if setup:
                target[k] = 'setup'
            continue
        users = [x for x in flow.heads if x != s and h not in KEYWORDS and h in flow.calls[x]]
        if users:
            if any(x in setup for x in users):
                continue
            homes = set().union(*[home.get(x, set()) for x in users])
            if len(homes) == 1:
                j = next(iter(homes))
                if len(groups[j]) >= 2:
                    target[k] = j
            continue
        reads = flow.reads.get(s, set())
        writers = {j for j, grp in enumerate(groups)
                   if j != k and any(flow.writes.get(x, set()) & reads for x in grp)}
        if reads and len(writers) == 1:
            j = next(iter(writers))
            if len(groups[j]) >= 2:
                target[k] = j
    out = [set(g) for g in groups]
    moves = []
    new_setup = set(setup)
    for k in sorted(target):
        (s,) = tuple(groups[k])
        if target[k] == 'setup':
            new_setup.add(s)
            moves.append((s, 'setup'))
        else:
            out[target[k]].add(s)
            moves.append((s, sorted(groups[target[k]])))
        out[k] = set()
    return [frozenset(g) for g in out if g], frozenset(new_setup), moves
