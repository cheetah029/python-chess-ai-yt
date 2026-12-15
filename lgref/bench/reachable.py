"""The second removal analysis (removal-measure-reachable-declaration.md):
which states of S a reference variant R can reach.

  exact(R)    small games: S intersected with an exhaustive walk of R
  static(R)   larger games, primary: S minus every state (probes included)
              holding a fact R can never produce
  sampled(R)  larger games, variation: S intersected with R's own 50
              seed-1 random games, plus R's initial state

static(R) is a fixed point over R's description:
  - an action term is UNPLAYABLE if no `legal` head of R can match it;
  - a `next` rule is DISABLED if it has a positive does(_, a) with a
    unplayable, or a positive true(g) with g unproducible;
  - a fact is PRODUCIBLE if it matches R's `init` or the head of an
    enabled `next` rule (variables match anything).
The fixed point is the LEAST one, grown from `init`: a persistence rule
`next(f) :- true(f)` cannot make f producible on its own.
"""


def _is_var(t):
    return isinstance(t, str) and t.startswith('?')


def _norm(t):
    """A fact as states hold it: a bare name is the 1-tuple."""
    return (t,) if isinstance(t, str) and not _is_var(t) else t


def match(a, b):
    """Can the two terms name the same ground thing? (Each variable is
    treated independently: a conservative over-approximation.)"""
    if _is_var(a) or _is_var(b):
        return True
    if isinstance(a, tuple) and isinstance(b, tuple):
        return len(a) == len(b) and all(map(match, a, b))
    return a == b


def _forms(text):
    from ggp.infix import parse_infix
    return parse_infix(text)


def producer(text):
    """A function fact -> True if R (its description `text`) can ever
    produce the fact, by the static fixed point."""
    forms = _forms(text)
    init, legal_moves, nexts = [], [], []
    for f in forms:
        rule = isinstance(f, tuple) and f and f[0] == '<='
        head = f[1] if rule else f
        body = list(f[2:]) if rule else []
        name = head[0] if isinstance(head, tuple) else head
        if name == 'init':
            init.append(_norm(head[1]))
        elif name == 'legal':
            legal_moves.append(head[2])
        elif name == 'next':
            nexts.append((_norm(head[1]), body))

    def playable(action):
        return any(match(action, m) for m in legal_moves)

    candidates = [(h, b) for h, b in nexts
                  if not any(isinstance(g, tuple) and g[0] == 'does'
                             and not playable(g[2]) for g in b)]
    heads = list(init)           # least fixed point, grown from init
    used = [False] * len(candidates)
    grew = True
    while grew:
        grew = False
        for k, (head, body) in enumerate(candidates):
            if used[k]:
                continue
            if all(any(match(_norm(g[1]), h) for h in heads) for g in body
                   if isinstance(g, tuple) and g[0] == 'true'):
                used[k] = True
                heads.append(head)
                grew = True
    return lambda fact: any(match(_norm(fact), h) for h in heads)


def static_indices(states, text):
    """{index of a state of `states` R can reach, statically}. Each
    distinct fact is decided once."""
    can = producer(text)
    known = {}

    def ok(fact):
        if fact not in known:
            known[fact] = can(fact)
        return known[fact]
    return {i for i, s in enumerate(states) if all(ok(f) for f in s)}


def sampled_indices(states, text, games, seed=1, initial=None):
    """{index of a state of `states` in R's own random games (or R's
    initial state)}."""
    from lgref.bench import wellformed
    found, _mode = wellformed.walk(text, games=games, seed=seed)
    found = set(found)
    if initial is not None:
        found.add(initial)
    return {i for i, s in enumerate(states) if s in found}


def exact_indices(states, text, limit):
    """(indices, ok): S intersected with an exhaustive walk of R; ok is
    False when R's walk passes `limit` (then the caller falls back)."""
    from lgref.bench import wellformed
    found, mode = wellformed.walk(text, exhaustive=True, limit=limit)
    if mode != 'exhaustive':
        return None, False
    found = set(found)
    return {i for i, s in enumerate(states) if s in found}, True


#: The declared minimum size of S_R; smaller ones are flagged (varied
#: over 10 / 20 / 50 in the report).
MIN_STATES = 20


def reach_sets(states, variant_text, exhaustive, limit, games):
    """{'primary': indices, 'sampled': indices, 'mode': ...} for one
    reference variant. Small games (`exhaustive` S): exact reachability,
    falling back to static if R's walk passes `limit`; sampled = primary.
    Larger games: static primary, sampled variation."""
    if exhaustive:
        found, ok = exact_indices(states, variant_text, limit)
        if ok:
            return {'primary': found, 'sampled': found, 'mode': 'exact'}
        primary = static_indices(states, variant_text)
        return {'primary': primary, 'sampled': primary,
                'mode': 'static (exact walk passed the limit)'}
    from lgref.bench import wellformed
    initial = wellformed.position(wellformed.open_game(variant_text))
    return {'primary': static_indices(states, variant_text),
            'sampled': sampled_indices(states, variant_text, games, seed=1,
                                       initial=initial),
            'mode': 'static'}


def by_state(atom_set):
    """{state index: [atoms evaluated there]}: built once per atom set,
    so restricting it to many index sets is cheap."""
    out = {}
    for a in atom_set:
        out.setdefault(a[1], []).append(a)
    return out


def restrict(atom_set, indices, n_states=None, index=None):
    """The atoms evaluated at a state of `indices` (atom[1] is the
    state's index for every kind). When `indices` is every state, the
    set itself; with `index` (from `by_state`), only the kept states'
    atoms are visited."""
    if n_states is not None and len(indices) >= n_states:
        return atom_set
    if index is not None:
        out = []
        for i in indices if len(indices) < len(index) else index:
            if i in index and i in indices:
                out.extend(index[i])
        return frozenset(out)
    return frozenset(a for a in atom_set if a[1] in indices)
