"""V2.3's final amendment (#653): order-free grouping. Used ONLY by `lgref_v23_c3f12l`.

The user's decision of 2026-12-22: no decision may depend on the order of the statements, on
their names, or on any other arbitrary choice. The amendment is a set of order-free replacements,
each chosen on the development games (docs/paper-a/runs/sweep_3c/extra/). It is accepted only
if the invariance property test shows zero differences (18 games x 5 transforms x 10 trials).

Every replacement is switched on only inside `scope()`, which only `lgref_v23_c3f12l` enters.
With the scope closed, every shared function behaves exactly as before, so V0-V2.2, C3F and 12k
are unchanged.

The pieces:

1. Content labels (`slot_labels`): Weisfeiler-Lehman over five kinds of node.
   - statements, starting from V2.2's structural signature;
   - atoms (constants and relation names), starting as 'atom';
   - argument slots, a path of (functor, index) steps, starting as 'slot'. A body literal's
     place in its conjunction or disjunction is NOT a slot;
   - per-statement variables, starting as 'var';
   - occurrences, starting as 'occ'. Each links its statement, its slot and its atom or variable.
   The typed statement graph's edges are kept. A consistent permutation of a relation's
   arguments maps slots onto slots, and no name enters a label.
2. Content ids (`ranked_nodes`): each statement's id is its rank in the label order (6 rounds),
   zero-padded to the width of the description's size, then '#index'. The rank is unique and
   decides every comparison of ids. The index is kept only because measurement code reads a
   position from the id.
3. The consensus start order (`start_order`): a per-statement key, sha256(run seed | label after
   START_ROUNDS rounds), replaces the seeded shuffle of the file order. It is the run's seeded
   randomness, not an arbitrary pick. START_ROUNDS = 2 was chosen from 1, 2, 3 and 6: 1 fails
   the property test, and 2 is best on the local-edit rewrites.
4. Symmetrized co-assignment (`symmetrize`): statements whose 6-round labels are equal are
   interchangeable. The co-assignment counts are averaged over their classes, so nothing depends
   on which of them came first.
5. Names in their GDL category (`category_names`): the method reads the description with relation
   constants, function constants and object constants prefixed apart, which is the same game, so
   no step can match a fluent, an action or a constant with a relation of the same name.
6. The remaining tie rules switched by `active()`:
   - action families compare bodies sorted by shape;
   - C11' keeps the tied groups whose rules conclude something of the most similar form
     (`closest_heads`), and joins every group still tied after that (no hash pick);
   - the plumbing attacher takes the strongest total link weight, and on an exact tie the stub
     stays apart;
   - generic_group takes the group of strongest total weight, and on a tie none;
   - a predicate variant matching several bases gets no base;
   - a fluent-flow bridge feeding several relations goes to the one with the most rules, and on a
     tie stays in the grouping.
7. The consensus runs (`RUNS`) and share (`SHARE`): 32 and 0.95 instead of 12k's 16 and 0.9, which
   were tuned under the file-order start. Chosen from runs 16/32/64 x share 0.85/0.9/0.95: the
   fewest runs at which the most development games keep 12k's groups (64 gives the same groups).
"""
import collections
import contextlib
import hashlib
import itertools
from fractions import Fraction

RUNS = 32
SHARE = 0.95
START_ROUNDS = 2
LABEL_ROUNDS = 6

_STATE = {'on': False}


def active():
    return _STATE['on']


@contextlib.contextmanager
def scope():
    old = _STATE['on']
    _STATE['on'] = True
    try:
        yield
    finally:
        _STATE['on'] = old


def _sha(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def slot_labels(nodes, rounds=LABEL_ROUNDS):
    """{statement index: content label} (see the module doc, piece 1). Keyed by index, so it can
    be computed before ids are assigned."""
    from lgref.identify import v2
    from lgref.identify.graph import ClauseGraph
    cg = ClauseGraph(list(nodes))
    by_id = {n.node_id: n.index for n in nodes}
    nbr, label = {}, {}

    def add(a, b, e):
        nbr.setdefault(a, []).append((e, b))
        nbr.setdefault(b, []).append((e, a))
    for n in nodes:
        nbr.setdefault(('s', n.index), [])
        label[('s', n.index)] = v2.structural_signature(n)
    for kind in sorted(cg.edges):
        for a, b in cg.edges[kind]:
            add(('s', by_id[a]), ('s', by_id[b]), kind)
    count = [0]

    def leaf(t, slot, si):
        count[0] += 1
        o = ('o', count[0])
        label[o] = 'occ'
        add(o, ('s', si), 'in')
        label.setdefault(('slot', slot), 'slot')
        add(o, ('slot', slot), 'at')
        key = ('v', si, t) if t.startswith('?') else ('a', t)
        label.setdefault(key, 'var' if t.startswith('?') else 'atom')
        add(o, key, 'is')

    def walk(t, slot, si):
        if isinstance(t, str):
            leaf(t, slot, si)
            return
        if not t:
            return
        f = t[0] if isinstance(t[0], str) else '?'
        if isinstance(t[0], str):
            leaf(t[0], slot + ((f, 0),), si)
        for i, c in enumerate(t[1:], 1):
            step = (f, 'b') if (f == '<=' and i > 1) or f in ('and', 'or') else (f, i)
            walk(c, slot + (step,), si)
    for n in nodes:
        walk(n.raw, (), n.index)
    for _ in range(rounds):
        label = {k: _sha(label[k] + '|' + '|'.join(sorted(e + ':' + label[o] for e, o in nbr.get(k, ()))))
                 for k in label}
    return {n.index: label[('s', n.index)] for n in nodes}


def rank_ids(nodes):
    """{statement index: content id} (piece 2)."""
    lab = slot_labels(nodes)
    width = len(str(max(len(nodes) - 1, 0)))
    ordered = sorted(nodes, key=lambda n: lab[n.index])     # stable: equal labels keep file order
    return {n.index: 'n%0*d#%d' % (width, rank, n.index) for rank, n in enumerate(ordered)}


def start_order(nodes, seed):
    """The run's start order (piece 3)."""
    lab = slot_labels(nodes, rounds=START_ROUNDS)
    return sorted(nodes, key=lambda n: (_sha('%d|%s' % (seed, lab[n.index])), n.node_id))


def symmetrize(together, nodes):
    """Co-assignment counts averaged over the classes of equal labels (piece 4)."""
    lab = slot_labels(nodes)
    of = {n.node_id: lab[n.index] for n in nodes}
    if len(set(of.values())) == len(of):
        return together
    sums, cnts = collections.Counter(), collections.Counter()
    ids = sorted(of)
    for x, y in itertools.combinations(ids, 2):
        key = tuple(sorted((of[x], of[y])))
        sums[key] += together.get(frozenset((x, y)), 0)
        cnts[key] += 1
    out = collections.Counter()
    for x, y in itertools.combinations(ids, 2):
        key = tuple(sorted((of[x], of[y])))
        if sums[key]:
            out[frozenset((x, y))] = sums[key] / float(cnts[key])
    return out


def _agreement(a, b):
    """(agreeing leaves, all leaves) of two terms: the same name, or a variable in both."""
    if isinstance(a, tuple) and isinstance(b, tuple) and len(a) == len(b):
        pairs = [_agreement(x, y) for x, y in zip(a, b)]
        return sum(p for p, _ in pairs), sum(q for _, q in pairs)
    if isinstance(a, str) and isinstance(b, str):
        return int(a == b or (a.startswith('?') and b.startswith('?'))), 1
    return 0, 1


def closest_heads(fragment, tied, groups, nodes):
    """The groups of `tied` (indices into `groups`) whose statements conclude something of the most
    similar form to `fragment`: the mean, over the group's statements, of the share of head leaves
    that agree. Exact fractions, so no rounding makes or breaks a tie; an exact tie stays a tie.
    For example, "an unchanged cell keeps its content" joins the rules that put a piece on a cell,
    not the rules that empty one."""
    by_id = {n.node_id: n for n in nodes}

    def head(node_id):
        raw = by_id[node_id].raw
        return raw[1] if isinstance(raw, tuple) and raw[0] == '<=' else raw
    mine = head(fragment)
    score = {j: sum(Fraction(*_agreement(mine, head(o))) for o in groups[j]) / len(groups[j]) for j in tied}
    best = max(score.values())
    return [j for j in tied if score[j] == best]


def body_shape(term):
    """A literal's shape with variables blanked (the family body sort key)."""
    if isinstance(term, str):
        return '?' if term.startswith('?') else term
    return '(' + ','.join(body_shape(c) for c in term) + ')'


def shape_key(form):
    """A form's shape with every variable blanked to '?' and every name to '_'."""
    if isinstance(form, str):
        return '?' if form.startswith('?') else '_'
    return '(' + ','.join(shape_key(c) for c in form) + ')'


_KEY_REL = frozenset({'true', 'next', 'init', 'does', 'legal', 'goal', 'terminal', 'role', 'distinct',
                      'not', 'or', 'and', 'sees', 'base', 'input', '<='})


def category_names(forms):
    """`forms` with every name put in its GDL category: relation constants get 'r:', function
    constants 'f:', object constants 'o:' (numbers and the GDL keywords stay as they are). GDL keeps
    the three categories apart, so this is the same game. It stops any step from matching names
    across categories: a fluent, an action or a constant that shares a relation's name."""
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


def ranked_nodes(forms):
    """The statements of `forms`, with every name in its category (`category_names`), normalized
    inside the scope, with content ids."""
    from lgref.identify import clauses
    forms = category_names(forms)
    with scope():
        vocabulary = clauses.Vocabulary.derive(forms)
        plain = [clauses.ClauseNode(i, form, vocabulary) for i, form in enumerate(forms)]
        ids = rank_ids(plain)
        out = []
        for i, form in enumerate(forms):
            n = RankedNode(i, form, vocabulary)
            n._rid = ids[i]
            out.append(n)
    return out


def _remap(x, m):
    from lgref.identify.v2 import Candidate
    if isinstance(x, str):
        return m.get(x, x)
    if isinstance(x, frozenset):
        return frozenset(_remap(y, m) for y in x)
    if isinstance(x, set):
        return {_remap(y, m) for y in x}
    if isinstance(x, list):
        return [_remap(y, m) for y in x]
    if isinstance(x, tuple):
        return tuple(_remap(y, m) for y in x)
    if isinstance(x, dict):
        return {_remap(k, m): _remap(v, m) for k, v in x.items()}
    if isinstance(x, Candidate):
        return Candidate(_remap(x.core, m), _remap(x.shared, m), x.level, x.context)
    return x


def map_back(grouping, ranked, nodes):
    """`grouping` (over content ids) with every id replaced by the caller's original id."""
    m = {r.node_id: o.node_id for r, o in zip(ranked, nodes)}
    grouping.groups = [frozenset(_remap(g, m)) for g in grouping.groups]
    grouping.core = [frozenset(_remap(g, m)) for g in grouping.core]
    grouping.node_ids = [m.get(i, i) for i in grouping.node_ids]
    grouping.info = _remap(grouping.info, m)
    if hasattr(grouping, 'candidates'):
        grouping.candidates = [_remap(c, m) for c in grouping.candidates]
        grouping.contexts = [_remap(c, m) for c in grouping.contexts]
    return grouping


def _ranked_class():
    from lgref.identify.clauses import ClauseNode

    class RankedNode(ClauseNode):
        """A ClauseNode whose id is its content id (piece 2)."""
        __slots__ = ('_rid',)

        @property
        def node_id(self):
            try:
                return self._rid
            except AttributeError:
                return ClauseNode.node_id.fget(self)
    return RankedNode


RankedNode = _ranked_class()
