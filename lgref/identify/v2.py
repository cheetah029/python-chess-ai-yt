"""LGREF V2: a hierarchy of candidate groups from single statements up
(#423; design: docs/paper-a/lgref-v2-proposal.md, components C1-C10;
settings: docs/paper-a/lgref-v2-declaration.md).

V1 (`lgref.identify.cluster`) is not changed by this module. V2 reads
V1's typed statement graph and reuses V1's own steps where the proposal
says so; what is new is what is built from the graph.

TWO OUTPUTS per game:

  candidates   the groups that become interventions (C1-C4): every
               single statement (C1), every merge of an agglomerative
               hierarchy inside each consensus community (C2), the
               consensus communities themselves, and the name-token
               groups (C3). Each carries the CONTEXT it is split against
               by the ownership procedure (C4; the declaration's
               "ownership context").
  rule level   the grouping shown as the game's rules (C8-C10): a setup
               group, every community split along name tokens, no
               overlap. Consistency, BCubed and the blind ratings read
               it; it never changes the candidates.

THE LABELS the proposal gives are kept here, as the declaration asks:

  C5   order and seed consensus                 objective (E5)
  C7   no terminal edge                         SUBJECTIVE SUPPORT ONLY
  C8   a separate setup group                   SUBJECTIVE SUPPORT ONLY
  C9   a finer rule level                       SUBJECTIVE SUPPORT ONLY
  C10  no overlap beyond V1's                   SUBJECTIVE SUPPORT ONLY
                                                (objectively neutral)
  C11  completion of the rule level (V2.1)      SUBJECTIVE SUPPORT ONLY
                                                (display only; off in
                                                V2.0)
  C12  rule keys: one group per action and      SUBJECTIVE SUPPORT ONLY
       subject (V2.2)                           (display only)
  C11' completion that never fuses groups       SUBJECTIVE SUPPORT ONLY
       (V2.2)                                   (display only)

No step here reads a statement's name except C3 and C9, which read
head-predicate name tokens by design (the `name_tokens` baseline), and
C12, which reads only the GDL keywords `legal` and `does` and V1's
discovered action subjects (never a predicate's own name), and
no step depends on statement order except through the consensus, which
averages it away.
"""

import collections
import random

from lgref.identify import cluster as _cluster
from lgref.identify.graph import ClauseGraph

#: C7 (SUBJECTIVE SUPPORT ONLY): V1's edge weights with the terminal
#: edge off, for every graph V2 builds its communities and hierarchy on.
WEIGHTS = dict(_cluster.DEFAULT_WEIGHTS, terminal=0.0)

#: C5: consensus runs, fixed a priori (declaration): shares in steps of
#: 1/16, finer than the threshold grid's 0.1.
CONSENSUS_RUNS = 16

#: C5: the share of runs two statements must be together in. Open in the
#: declaration; FIXED on the development set by the declared rule
#: (highest mean community-level consistency): 0.9, mean 0.9622 against
#: 0.9563-0.9586 for 0.5-0.8 (docs/paper-a/runs/v2_fix_threshold_dev.json;
#: lgref-v2-freeze.md).
CONSENSUS_THRESHOLD = 0.9
THRESHOLD_GRID = (0.5, 0.6, 0.7, 0.8, 0.9)

#: C9 (SUBJECTIVE SUPPORT ONLY): 'components' (a) or 'largest' (b).
#: Open in the declaration; FIXED on the development set by the declared
#: rule: (a) and (b) give the same rule level on all 7 development games
#: (at the fixed threshold), so no pair was rated and the declared tie
#: rule gives (a) (docs/paper-a/review-v2/c9/; lgref-v2-freeze.md).
SPLIT_RULE = 'components'
SPLIT_RULES = ('components', 'largest')

#: Similarities are compared after rounding, so float noise cannot
#: separate two merges that are tied.
_DIGITS = 12


class Candidate(object):
    """One ablation candidate.

    core      the statements an ablation may delete
    shared    members it lists but does not own (communities only)
    level     'leaf' | 'merge' | 'community' | 'name_token'
    context   index into the grouping's contexts: the units the
              ownership split is computed against (None for a leaf,
              which is only ever deleted)
    """

    __slots__ = ('core', 'shared', 'level', 'context')

    def __init__(self, core, shared=(), level='leaf', context=None):
        self.core = frozenset(core)
        self.shared = frozenset(shared)
        self.level = level
        self.context = context

    @property
    def statements(self):
        return self.core | self.shared

    def mapped(self, mapping):
        return Candidate({mapping[n] for n in self.core},
                         {mapping[n] for n in self.shared}, self.level,
                         self.context)

    def __repr__(self):
        return '<Candidate {} {}+{}>'.format(self.level, len(self.core),
                                             len(self.shared))


# ---- C5: the consensus community level ------------------------------------

def run_seeds(seed, runs=CONSENSUS_RUNS):
    return [runs * seed + i for i in range(runs)]


def co_assignment(nodes, seed=0, runs=None, weights=None):
    """{frozenset({a, b}): runs that put a and b in one community}, over
    `runs` runs of V1's pipeline (coverage-calibrated Louvain, generic
    board updates held out, communities of 2+), each on its own random
    statement order and Louvain seed."""
    from lgref.identify import v23_order
    weights = weights or WEIGHTS
    together = collections.Counter()
    order_free = v23_order.active()                 # V2.3 final amendment (#653)
    if runs is None:
        runs = v23_order.RUNS if order_free else CONSENSUS_RUNS
    for s in run_seeds(seed, runs):
        if order_free:
            order = v23_order.start_order(nodes, s)
        else:
            order = list(nodes)
            random.Random(s).shuffle(order)  # nosec B311: a seeded order
        graph = ClauseGraph(order)
        resolution = _cluster.calibrate_resolution(graph, seed=s,
                                                   weights=weights)
        rules, _ = _cluster.cluster(graph, weights=weights,
                                    resolution=resolution, seed=s)
        for rule in rules:
            members = sorted(rule.clause_ids)
            for i in range(len(members)):
                for j in range(i + 1, len(members)):
                    together[frozenset((members[i], members[j]))] += 1
    if order_free:
        together = v23_order.symmetrize(together, nodes)
    return together


def consensus_partition(nodes, together, runs=None,
                        threshold=None):
    """Connected components (2+ statements) of the pairs together in at
    least `threshold` of the runs, ordered by size, then position. V2.3's
    final amendment takes groups of average agreement instead
    (`v23_order.agreeing`), unless a `threshold` is asked for."""
    from lgref.identify import v23_order
    order_free = v23_order.active()                 # V2.3 final amendment (#653)
    if runs is None:
        runs = v23_order.RUNS if order_free else CONSENSUS_RUNS
    if threshold is None and not order_free:
        threshold = CONSENSUS_THRESHOLD
    position = {n.node_id: i for i, n in enumerate(nodes)}
    parent = {n.node_id: n.node_id for n in nodes}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    average = order_free and threshold is None
    for pair, count in () if average else together.items():
        if count / float(runs) >= threshold - 1e-12:
            a, b = sorted(pair, key=position.__getitem__)
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[rb] = ra
    groups = collections.defaultdict(list)
    for n in nodes:
        groups[find(n.node_id)].append(n.node_id)
    found = groups.values()
    if average:
        found = v23_order.agreeing([n.node_id for n in nodes], together, runs, v23_order.AGREE)
    parts = [sorted(g, key=position.__getitem__)
             for g in found if len(g) >= 2]
    if order_free:
        parts = [sorted(g, key=position.__getitem__)
                 for g in v23_order.join_mirrors(parts, nodes)]
    return sorted(parts, key=lambda g: (-len(g), [position[n] for n in g]))


def community_rules(nodes, partition, weights=None):
    """V1's steps on a given partition: the overlap step (25%) and the
    generic board updates reattached to every community they serve, then
    the ownership split. Exactly `methods.detect` with the partition in
    place of Louvain's."""
    from lgref.bench.methods import detect

    graph = ClauseGraph(nodes)
    rules, _ = detect(graph, lambda _g, _r, _s: [list(p) for p in partition],
                      None, 0, weights=weights or WEIGHTS)
    return rules


# ---- C2: the hierarchy inside a community ---------------------------------

def hierarchy(core, g):
    """Average-linkage merges of `core` on the weighted graph `g`.

    [(new clusters formed, clusters present after the step)], one entry
    per step. The similarity of two clusters is the total edge weight
    between them over the product of their sizes. Each step merges every
    pair at the highest positive similarity at once (tied pairs chain
    into one cluster), so no order breaks a tie. Stops when no two
    clusters are joined by an edge.
    """
    clusters = [frozenset([n]) for n in sorted(core)]
    steps = []
    while len(clusters) > 1:
        best, tied = 0.0, []
        for i in range(len(clusters)):
            for j in range(i + 1, len(clusters)):
                a, b = clusters[i], clusters[j]
                total = sum(g[x][y]['weight'] for x in a for y in b
                            if g.has_edge(x, y))
                if total <= 0:
                    continue
                sim = round(total / float(len(a) * len(b)), _DIGITS)
                if sim > best:
                    best, tied = sim, [(i, j)]
                elif sim == best:
                    tied.append((i, j))
        if not tied:
            break
        parent = list(range(len(clusters)))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for i, j in tied:
            ri, rj = find(i), find(j)
            if ri != rj:
                parent[max(ri, rj)] = min(ri, rj)
        merged = collections.defaultdict(set)
        for i in range(len(clusters)):
            merged[find(i)] |= clusters[i]
        new = [frozenset(merged[r]) for r in sorted(merged)
               if len([i for i in range(len(clusters))
                       if find(i) == r]) > 1]
        clusters = [frozenset(merged[r]) for r in sorted(merged)]
        steps.append((new, list(clusters)))
    return steps


# ---- C3/C9: name tokens ---------------------------------------------------

def tokens(node):
    """A statement's name tokens, as `name_tokens` reads them."""
    name = node.head_predicate or ''
    return frozenset('N:' + t for t in name.split('_') if len(t) > 2)


def split_by_tokens(members, token_of, rule=None):
    """C9 (SUBJECTIVE SUPPORT ONLY): one community's statements split
    along name tokens. `token_of` maps a statement to its tokens.

      'components' (a): statements sharing a token go together; groups
                        are the connected components.
      'largest'    (b): each statement keeps only its token(s) carried
                        by the most statements of the community (all of
                        them on a tie), then (a) on those tokens.

    A statement with no token is a group of its own. Neither rule
    depends on order or has a tie-break. Returns a list of sets.
    """
    rule = rule or SPLIT_RULE
    if rule not in SPLIT_RULES:
        raise ValueError('split rule must be one of {}'.format(SPLIT_RULES))
    members = sorted(members)
    kept = {n: set(token_of[n]) for n in members}
    if rule == 'largest':
        count = collections.Counter(t for n in members for t in kept[n])
        for n in members:
            if kept[n]:
                top = max(count[t] for t in kept[n])
                kept[n] = {t for t in kept[n] if count[t] == top}
    parent = {n: n for n in members}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    first = {}
    for n in members:
        for t in sorted(kept[n]):
            if t in first:
                ra, rb = find(first[t]), find(n)
                if ra != rb:
                    parent[max(ra, rb)] = min(ra, rb)
            else:
                first[t] = n
    out = collections.defaultdict(set)
    for n in members:
        out[find(n)].add(n)
    return list(out.values())


# ---- C11 (V2.1): completion of the rule level -----------------------------

def affinity(a, b, together, g, runs=CONSENSUS_RUNS):
    """C11's affinity of two units (sets of statements), compared as a
    tuple: (mean co-assignment share, mean C7 edge weight) over the
    pairs, each rounded so float noise cannot break a tie."""
    share = weight = 0.0
    for x in a:
        for y in b:
            share += together.get(frozenset((x, y)), 0)
            if g.has_edge(x, y):
                weight += g[x][y]['weight']
    pairs = float(len(a) * len(b))
    return (round(share / runs / pairs, _DIGITS),
            round(weight / pairs, _DIGITS))


def affinity_weight(a, b, together, g, runs=CONSENSUS_RUNS):
    """C11's affinity after amendment 1 (lgref-v21-declaration.md): the
    mean C7 edge weight over the pairs alone, rounded. The co-assignment
    share is not read, so the affinity does not depend on statement
    order. A one-element tuple, compared as `affinity` is."""
    weight = 0.0
    for x in a:
        for y in b:
            if g.has_edge(x, y):
                weight += g[x][y]['weight']
    return (round(weight / float(len(a) * len(b)), _DIGITS),)


#: C11's affinities: the first declared design (refused by R1 on the
#: development set, kept for the record) and amendment 1.
AFFINITIES = {'share_weight': affinity, 'weight': affinity_weight}


def complete(rule_level, setup, node_ids, together, g,
             runs=CONSENSUS_RUNS, affinity_of=None, bridge=True):
    """C11 (V2.1, SUBJECTIVE SUPPORT ONLY; lgref-v21-declaration.md).

    Units: every group of `rule_level` except the setup group, and every
    statement (outside the setup) in no group, alone. Each FRAGMENT (a
    unit of one statement) is joined, all at once, with every unit at its
    highest affinity, if that affinity is positive; the groups are the
    connected components of the joins. Units of 2+ never start a join.

    Returns (groups, ties, bridges): groups as sets, the setup group
    untouched; `ties` is the number of fragments joined to more than one
    unit, `bridges` the number of those whose tied units include two or
    more units of 2+ statements (a fragment that fuses existing groups).
    Afterwards every statement is in exactly one group (I1), and a group
    of one statement is left only when that statement has affinity 0
    with every statement outside the setup group (I2).
    """
    setup = frozenset(setup)
    units = [frozenset(u) for u in rule_level if frozenset(u) != setup]
    placed = set().union(*units) if units else set()
    for n in node_ids:
        if n not in placed and n not in setup:
            units.append(frozenset([n]))
    units.sort(key=lambda u: sorted(u))
    parent = list(range(len(units)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    affinity_of = affinity_of or affinity
    zero = None
    joins, ties, bridges = [], 0, 0
    for i, unit in enumerate(units):
        if len(unit) != 1:
            continue
        best, partners = None, []
        for j, other in enumerate(units):
            if j == i:
                continue
            a = affinity_of(unit, other, together, g, runs)
            if zero is None:
                zero = tuple(0.0 for _ in a)
            if a <= zero:
                continue
            if best is None or a > best:
                best, partners = a, [j]
            elif a == best:
                partners.append(j)
        if len(partners) > 1:
            ties += 1
            if sum(1 for j in partners if len(units[j]) > 1) > 1:
                bridges += 1
                if not bridge:
                    partners = [j for j in partners if len(units[j]) == 1]
        joins.extend((i, j) for j in partners)
    for i, j in joins:                    # all decided before any join
        ri, rj = find(i), find(j)
        if ri != rj:
            parent[max(ri, rj)] = min(ri, rj)
    out = collections.defaultdict(set)
    for i, unit in enumerate(units):
        out[find(i)] |= unit
    groups = list(out.values())
    if setup:
        groups.append(set(setup))
    return groups, ties, bridges


# ---- C12 and C11' (V2.2): one rule per displayed group --------------------

def positive_constants(node):
    """Amendment 6, change 3: the constants a statement mentions in its
    head and its positive literals, never inside `distinct(...)` or a
    negated literal."""
    out = set()

    def walk(term):
        if isinstance(term, str):
            if not term.startswith('?'):
                out.add(term)
            return
        if term and term[0] in ('not', 'distinct'):
            return
        for child in term[1:] if term and isinstance(term[0], str) \
                else term:
            walk(child)
    raw = node.raw
    if node.kind == 'rule':
        walk(raw[1])
        for goal in raw[2:]:
            walk(goal)
    else:
        walk(raw)
    return out


def _canonical_rule(raw):
    """Amendment 6, change 1: a statement's text with every action term
    inside does(R, A) replaced by one placeholder (whatever A's arity and
    arguments) and variables renamed by first occurrence."""
    names = {}

    def walk(term):
        if isinstance(term, str):
            if term.startswith('?'):
                names.setdefault(term, '?V{}'.format(len(names)))
                return names[term]
            return term
        if term and term[0] == 'does' and len(term) == 3:
            return ('does', walk(term[1]), '<ACTION>')
        return tuple(walk(t) for t in term)
    return repr(walk(raw))


def _condition_reads_the_move(raw):
    """True if a condition of the rule, other than `does`, uses a variable of the move in its `does`."""
    from lgref.identify.v23_order import _variables
    move, rest = set(), set()

    def walk(term):
        if isinstance(term, str):
            return
        if term and term[0] == 'does' and len(term) == 3:
            _variables(term[2], move)
        elif term and term[0] in ('not', 'or', 'and'):
            for t in term[1:]:
                walk(t)
        else:
            _variables(term, rest)
    for goal in raw[2:]:
        walk(goal)
    return bool(move & rest)


def _any_action(term):
    """`term` with the move of every does(R, M) replaced by one placeholder, as `_canonical_rule` does."""
    if isinstance(term, str):
        return term
    if term and term[0] == 'does' and len(term) == 3:
        return ('does', term[1], '<ACTION>')
    return tuple(_any_action(t) for t in term)


def _reads_does(term):
    if isinstance(term, str):
        return False
    if term and term[0] == 'does':
        return True
    return any(_reads_does(t) for t in term)


#: The key prefix of a family's group (amendment 6, change 1).
FAMILY = 'same rule:'


def action_families(nodes):
    """Amendment 6, change 1 (C14): {statement id: family key} for every
    class of two or more statements that read an action through `does`
    and are the same after `_canonical_rule`. A family's key is
    (FAMILY + a digest of its canonical form, None). In V2.3's final
    amendment (#653), statements of ONE action are no family if another
    condition uses a variable of the move: once the action is blanked,
    distinct(F, FF) no longer says which argument FF was, so different
    cases of one action would read alike."""
    import hashlib
    from lgref.identify import v23_order
    classes = collections.defaultdict(list)
    for n in nodes:
        if _reads_does(n.raw):
            raw = n.raw
            if v23_order.active() and isinstance(raw, tuple) and len(raw) > 2 \
                    and raw[0] == '<=':            # V2.3 final amendment: the conditions' order is not read
                raw = _any_action(raw)
                form = repr(v23_order.canonical_body(raw[1], raw[2:]))
            else:
                form = _canonical_rule(raw)
            classes[form].append(n.node_id)
    out = {}
    actions = {n.node_id: n.actions_read for n in nodes} if v23_order.active() else {}
    raws = {n.node_id: n.raw for n in nodes}
    for form, members in classes.items():
        if v23_order.active() and len(set().union(*(actions[m] for m in members))) < 2 \
                and any(_condition_reads_the_move(raws[m]) for m in members):
            continue        # V2.3 final amendment: cases of one action, see the docstring
        if len(members) > 1:
            key = (FAMILY + hashlib.sha256(form.encode('utf-8'))
                   .hexdigest()[:12], None)
            for m in members:
                out[m] = key
    return out


def _reads_own_state(node, any_fluent=False, change=False):
    """Amendment 11b: a `next` statement with a positive `true(h(...))`
    where h is the fluent its head sets (11b': any fluent). With
    `change` (amendment 12a″, 12f), also: its head term is not identical
    to a `true(...)` term it reads (persistence under an action does not
    change the state)."""
    if change and _reads_own_state(node, any_fluent):
        head = node.raw[1][1]
        return not any(isinstance(g, tuple) and g[0] == 'true'
                       and g[1] == head for g in node.raw[2:])
    raw = node.raw
    if not (isinstance(raw, tuple) and raw and raw[0] == '<='):
        return False
    head = raw[1]
    if not (isinstance(head, tuple) and head[0] == 'next'):
        return False
    target = head[1][0] if isinstance(head[1], tuple) else head[1]
    for goal in raw[2:]:
        if isinstance(goal, tuple) and goal[0] == 'true':
            name = goal[1][0] if isinstance(goal[1], tuple) else goal[1]
            if any_fluent or name == target:
                return True
    return False


def _reads_action_positively(node):
    """Amendment 12a″ (12g): a `legal` statement, or one with a `does`
    not under a negation (10d / 10f's notion)."""
    if node.head_kind == 'legal':
        return True
    return node.kind == 'rule' and any(
        isinstance(g, tuple) and g[0] == 'does' for g in node.raw[2:])


def withhold_families(families, keys, floor, shape=None, nodes=None,
                      only=None, positive=False):
    """V2.3 amendment 10 (K): families minus the statements of every
    action key whose own group would be left with `floor` or fewer
    statements once its family members are taken (but at least one).
    With `only` (amendment 12a), only the action keys in `only`. Shape
    'own_change' is 12f's; `positive` (12g) counts only the statements
    left that read the action positively."""
    by_key = collections.defaultdict(set)
    for n, key in keys.items():
        by_key[key].add(n)
    by_id = {x.node_id: x for x in (nodes or ())}
    out = dict(families)
    for key, members in by_key.items():
        if only is not None and key not in only:
            continue
        taken = members & set(families)
        left = members - taken
        if positive:
            left = {n for n in left if _reads_action_positively(by_id[n])}
        if taken and left and len(left) <= floor:
            for n in taken:
                if shape is None or _reads_own_state(
                        by_id[n], any_fluent=shape == 'any',
                        change=shape == 'own_change'):
                    out.pop(n, None)
    if shape is not None:               # a family of < 2 dissolves
        sizes = collections.Counter(out.values())
        out = {n: f for n, f in out.items() if sizes[f] > 1}
    return out


def _reads_action(node, action):
    """Amendment 12a: a `legal` statement for `action`, or one reading it
    through `does`."""
    return action in node.actions_read or (
        node.head_kind == 'legal' and node.action_type == action)


def k_needed(families, keys, floor, groups, nodes):
    """V2.3 amendment 12a (checked K): the action keys K would act on
    (some statements taken by families, 1 to `floor` left) for which a
    statement left is, in `groups` (the grouping without K), in a group
    where no other statement reads that action."""
    by_key = collections.defaultdict(set)
    for n, key in keys.items():
        by_key[key].add(n)
    by_id = {x.node_id: x for x in nodes}
    where = {}
    for g in groups:
        for s in g:
            where[s] = g
    out = set()
    for key, members in by_key.items():
        taken = members & set(families)
        left = members - taken
        if not (taken and left and len(left) <= floor):
            continue
        for s in left:
            others = set(where.get(s, ())) - {s}
            if not any(_reads_action(by_id[o], key[0]) for o in others):
                out.add(key)
                break
    return out


def _head_constants(node):
    head = node.raw[1] if node.kind == 'rule' else node.raw
    out = set()

    def walk(term):
        if isinstance(term, str):
            if not term.startswith('?'):
                out.add(term)
            return
        for child in term[1:]:
            walk(child)
    walk(head)
    return out


def subject_parts(nodes):
    """Amendment 9 (b): {statement: (predicate, subject, actions)} for
    the plain helper definitions (not action-linked, not legal / next /
    init / goal / terminal) whose every clause names exactly one
    discovered action subject among its head's constants, with at least
    two different subjects (three in V2.3's final amendment, #653);
    `actions` are the actions that subject belongs to."""
    from lgref.identify import v23_order
    floor = v23_order.PARTS_FLOOR if v23_order.active() else 2
    subjects = collections.defaultdict(set)
    for n in nodes:
        if n.head_kind == 'legal' and n.action_type:
            subjects[n.action_type] |= set(n.action_subjects)
    owner = collections.defaultdict(set)
    for action, ps in subjects.items():
        for p in ps:
            owner[p].add(action)
    linked = action_linked(nodes)
    defs = collections.defaultdict(list)
    for n in nodes:
        if n.head_kind not in _NOT_DEFINITIONS and n.head_predicate \
                and n.head_predicate not in linked:
            defs[n.head_predicate].append(n)
    out = {}
    for pred, clauses in defs.items():
        found = []
        for c in clauses:
            ps = _head_constants(c) & set(owner)
            if len(ps) != 1:
                break
            found.append(next(iter(ps)))
        else:
            if len(set(found)) >= floor and not (
                    v23_order.active() and v23_order.whole_table(pred, found, owner, nodes)):
                for c, p in zip(clauses, found):
                    out[c.node_id] = (pred, p, frozenset(owner[p]))
    return out


def rule_keys(nodes, exclusions=False, parts=False):
    """C12 (V2.2, SUBJECTIVE SUPPORT ONLY; lgref-v22-declaration.md):
    {statement id: (action, subject)} for every statement that is about
    exactly ONE action, read from the GDL keywords only: a `legal`
    statement is about the action it makes legal, and any statement is
    about the actions it reads through `does`. The subject is the one
    subject of that action the statement mentions (V1's discovered
    discriminator constants of the action, #314), or None when it
    mentions none or several. Statements about no action, or about two
    or more, have no key. Reads no name and no order. With `exclusions`
    (amendment 6, change 3), the subject is read from
    `positive_constants` only."""
    from lgref.identify import v23_order
    order_free = v23_order.active()
    subjects = collections.defaultdict(set)
    for n in nodes:
        if n.head_kind == 'legal' and n.action_type:
            subjects[n.action_type] |= set(n.action_subjects)
    keys = {}
    for n in nodes:
        about = set(n.actions_read)
        if n.head_kind == 'legal' and n.action_type:
            about.add(n.action_type)
        if len(about) != 1:
            continue
        action = next(iter(about))
        mentioned = (positive_constants(n) if exclusions
                     else set(n.piece_types)) & subjects.get(action, set())
        if order_free:                          # V2.3 final amendment (#653): the move's own subject first
            named = v23_order.named_by_move(n, mentioned) & subjects.get(action, set())
            # a statement that reads a move naming no subject is about any piece, whatever it mentions
            mentioned = named if len(named) == 1 or n.head_kind != 'legal' else mentioned
        keys[n.node_id] = (action, next(iter(mentioned))
                           if len(mentioned) == 1 else None)
    if parts:                                   # amendment 9 (b)
        import hashlib
        for s_id, (pred, p, actions) in subject_parts(nodes).items():
            if s_id in keys:
                continue
            keys[s_id] = (next(iter(actions)), p) if len(actions) == 1 \
                else ('part:' + hashlib.sha256(
                    (pred + '|' + p).encode('utf-8')).hexdigest()[:10],
                    None)
    return keys


def connected_pieces(part, adjacency):
    """V2.3 amendment 9 (F1): the connected pieces of `part` in the
    statement graph (`adjacency`: node id -> neighbour ids)."""
    todo, out = set(part), []
    for start in sorted(part):
        if start not in todo:
            continue
        todo.discard(start)
        piece, stack = {start}, [start]
        while stack:
            for y in adjacency.get(stack.pop(), ()):
                if y in todo:
                    todo.discard(y)
                    piece.add(y)
                    stack.append(y)
        out.append(piece)
    return out


def key_level(communities, setup, keys, adjacency=None):
    """C12: the rule level before completion. One group per key, of every
    statement outside the setup group with that key; each community's
    core keeps the statements that have no key. Setup statements are
    never keyed (C8 keeps them apart)."""
    setup = frozenset(setup)
    by_key = collections.defaultdict(set)
    for n, key in keys.items():
        if n not in setup:
            by_key[key].add(n)
    keyed = set().union(*by_key.values()) if by_key else set()
    parts = [by_key[k] for k in sorted(by_key, key=lambda k: (
        k[0], k[1] is not None, k[1] or ''))]
    for core, _shared in communities:
        rest = set(core) - setup - keyed
        if rest and adjacency is not None:      # V2.3 amendment 9 (F1)
            parts.extend(connected_pieces(rest, adjacency))
        elif rest:
            parts.append(rest)
    return parts


def callers_of(nodes):
    """{statement id: ids of the statements whose body calls the
    predicate it defines} (V1's `predicate` edge, derived statements and
    facts)."""
    defines = collections.defaultdict(set)
    for n in nodes:
        if n.head_kind in ('derived', 'fact') and n.head_predicate:
            defines[n.head_predicate].add(n.node_id)
    out = collections.defaultdict(set)
    for n in nodes:
        for predicate in n.body_predicates:
            for d in defines.get(predicate, ()):
                if d != n.node_id:
                    out[d].add(n.node_id)
    return out


def majority_action(statement, callers, keys):
    """Amendment 4: the action that a strict majority of the statement's
    KEYED direct callers are about (C12's keys), or None."""
    actions = collections.Counter(keys[c][0] for c in callers.get(
        statement, ()) if c in keys and c != statement)
    total = sum(actions.values())
    for action, count in actions.items():
        if 2 * count > total:
            return action
    return None


def generic_group(level, keys, action):
    """Index of the group of 2+ in `level` holding the action's
    subject-free keyed statements, (action, None), or None."""
    for k, unit in enumerate(level):
        if len(unit) > 1 and any(keys.get(s) == (action, None)
                                 for s in unit):
            return k
    return None


def consumer_place(level, setup, keys, nodes, majority=False):
    """C13 (V2.2, amendment 1; SUBJECTIVE SUPPORT ONLY): consumer
    placement, against pattern A.

    On the keyed level (C12's groups and each community's rest), a
    statement with no key, outside the setup group, that defines a
    DERIVED predicate moves to the group of its direct callers when,
    among the groups of 2+, those callers lie in exactly one; when they
    lie in several but its KEYED callers lie in exactly one, it moves
    there. Every move is decided on the level as given, at once, so no
    order matters. A group left with one statement is a fragment for
    C11'. With `majority` (amendment 4, alternative (i)), a statement
    whose callers lie in two or more groups, and that has a
    `majority_action` with a subject-free key group, moves there.
    Returns (level, {statement: index of the group it moved to})."""
    setup = set(setup)
    byid = {n.node_id: n for n in nodes}
    level = [set(u) for u in level]
    unit_of = {}
    for k, u in enumerate(level):
        if len(u) > 1:
            for s in u:
                unit_of[s] = k
    callers = callers_of(nodes)
    moves = {}
    for n in nodes:
        s = n.node_id
        if s in setup or s in keys or byid[s].head_kind != 'derived':
            continue
        cs = callers.get(s, set()) - {s}
        targets = {unit_of[c] for c in cs if c in unit_of}
        keyed = {unit_of[c] for c in cs if c in unit_of and c in keys}
        if len(targets) > 1 and len(keyed) == 1:
            targets = keyed
        if len(targets) == 1:
            t = next(iter(targets))
            if unit_of.get(s) != t:
                moves[s] = t
        elif len(targets) > 1 and majority:
            action = majority_action(s, callers, keys)
            t = generic_group(level, keys, action) if action else None
            if t is not None and unit_of.get(s) != t:
                moves[s] = t
    for s, t in moves.items():
        for u in level:
            u.discard(s)
        level[t].add(s)
    return [u for u in level if u], moves


def _strongest_generic(groups, keys, action, s, nodes):
    """V2.3 final amendment (#653): `generic_group` when several groups of 2+ hold the action's
    subject-free keyed statements: the one with the largest total C7 weight to `s`; on a tie,
    none."""
    cands = [k for k, u in enumerate(groups)
             if len(u) > 1 and any(keys.get(x) == (action, None) for x in u)]
    if len(cands) <= 1:
        return cands[0] if cands else None
    g = _cluster.weighted_graph(ClauseGraph(list(nodes)), WEIGHTS)

    def total(k):
        return round(sum(g[s][y]['weight'] for y in groups[k] if g.has_edge(s, y)), _DIGITS)
    best = max(total(k) for k in cands)
    top = [k for k in cands if total(k) == best]
    return top[0] if len(top) == 1 else None


#: The fragments C11' (`attach`) last left alone because the strict tie keys could not break
#: their tie. V2.2 amendment 4 (iii) declares that `place_alone` acts on these only; 12k applies
#: it to every one-statement group (old bug #76, corrected only for the V2.3 final amendment).
STRICT_ALONE = set()


def place_alone(groups, setup, keys, nodes):
    """Amendment 4, alternative (iii): a one-statement group (outside the
    setup group) whose statement has a `majority_action` with a
    subject-free key group of 2+ joins that group. All decided on the
    groups as given."""
    from lgref.identify import v23_order
    callers = callers_of(nodes)
    groups = [set(g) for g in groups]
    setup = set(setup)
    moves = []
    for k, g in enumerate(groups):
        if len(g) != 1 or g == setup:
            continue
        s = next(iter(g))
        if v23_order.active() and s not in STRICT_ALONE:
            continue        # V2.3 final amendment, old bug #76: only what the strict tie left alone
        action = majority_action(s, callers, keys)
        if action and v23_order.active():     # V2.3 final amendment: strongest group, else none
            t = _strongest_generic(groups, keys, action, s, nodes)
        else:
            t = generic_group(groups, keys, action) if action else None
        if t is not None and t != k:
            moves.append((k, s, t))
    for k, s, t in moves:
        groups[k].discard(s)
        groups[t].add(s)
    return [g for g in groups if g]


#: Heads that change 2 leaves to their action or fact grouping.
_NOT_DEFINITIONS = ('legal', 'fluent_write', 'fluent_init', 'goal',
                    'terminal')


def action_linked(nodes):
    """Amendment 7: the head predicates that are action-linked: some
    clause reads `does` directly, or calls a predicate all of whose
    clauses are action-linked (to a fixpoint)."""
    clauses = collections.defaultdict(list)
    for n in nodes:
        if n.head_predicate:
            clauses[n.head_predicate].append(n)
    linked_clause = {n.node_id: bool(n.actions_read) for n in nodes}
    changed = True
    while changed:
        changed = False
        linked = {p for p, cs in clauses.items()
                  if cs and all(linked_clause[c.node_id] for c in cs)}
        for n in nodes:
            if not linked_clause[n.node_id] and \
                    n.body_predicates & linked:
                linked_clause[n.node_id] = True
                changed = True
    return {p for p, cs in clauses.items()
            if any(linked_clause[c.node_id] for c in cs)}


def definitions_whole(groups, nodes, setup, g, texts, pure_only=False,
                      round6=False, round7=False):
    """Amendment 6, change 2: every definition (statements with the same
    head predicate, other than legal / next / init / goal / terminal
    statements) ends in one group. A definition split across groups
    moves whole to the group holding most of its statements; on a tie,
    the largest total C7 weight from its statements, then the largest
    group, then the smallest structural hash of (definition, group); if
    all tie, it becomes its own group (in V2.3's final amendment, at once
    when the first three tie: no hash decides; and a definition that is whole
    in two or more groups, which only an exact tie gives, stays as it is).
    All decided on the groups as given. With `pure_only` (amendment 7), action-linked predicates
    (`action_linked`) are left to the action and fact rules. With
    `round6` (amendment 9): definitions split by `subject_parts` are
    units per subject; (a) a unit already in a group holding one of its
    keyed direct callers moves whole to the group holding the most
    distinct keys among its keyed callers; (a') a plain helper left
    alone joins the group holding most of its direct callers. V2.3's
    final amendment (#653) leaves out (a): a definition goes to the group
    holding most of it, whatever actions its users name."""
    import hashlib
    from lgref.identify import v23_order
    order_free = v23_order.active()
    groups = [set(x) for x in groups]
    setup = set(setup)
    where = {}
    for k, x in enumerate(groups):
        for s in x:
            where[s] = k
    defs = collections.defaultdict(set)
    skip = action_linked(nodes) if pure_only else set()
    parts = subject_parts(nodes) if round6 else {}
    for n in nodes:
        if n.head_kind not in _NOT_DEFINITIONS and n.head_predicate \
                and n.node_id not in setup \
                and n.head_predicate not in skip:
            unit = (n.head_predicate, parts[n.node_id][1]) \
                if n.node_id in parts else (n.head_predicate, None)
            defs[unit].add(n.node_id)
    keys = rule_keys(nodes, exclusions=True, parts=True) if round6 else {}
    callers = callers_of(nodes) if round6 else {}
    moves = []
    for _name, members in sorted(defs.items(),
                                 key=lambda kv: sorted(kv[1])):
        homes = collections.Counter(where[s] for s in members if s in where)
        if order_free:                          # a tied statement is in several groups: count each
            homes = collections.Counter(k for k, x in enumerate(groups) for s in members & x)
            if max(homes.values(), default=0) == len(members) and \
                    sum(c == len(members) for c in homes.values()) > 1:
                continue                        # whole in each of the tied groups
        tied = None
        if round6:                              # amendment 9 (a)
            users = set().union(*(callers.get(m, set())
                                  for m in members)) - members
            by_group = collections.defaultdict(set)
            for c in users:
                if c in keys and c in where:
                    by_group[where[c]].add(keys[c])
            if set(homes) & set(by_group) and not order_free:
                top = max(len(v) for v in by_group.values())
                tied = [k for k, v in by_group.items() if len(v) == top]
                if len(tied) > 1:
                    best = max(homes.get(k, 0) for k in tied)
                    tied = [k for k in tied if homes.get(k, 0) == best]
        if tied is None:
            if len(homes) < 2:
                continue
            top = max(homes.values())
            tied = [k for k, c in homes.items() if c == top]
        if len(tied) > 1:
            def total(k):
                return round(sum(g[a][b]['weight'] for a in members
                                 for b in groups[k] - members
                                 if g.has_edge(a, b)), _DIGITS)
            best = max(total(k) for k in tied)
            tied = [k for k in tied if total(k) == best]
            size = max(len(groups[k]) for k in tied)
            tied = [k for k in tied if len(groups[k]) == size]
        if len(tied) > 1:
            def digest(k):
                h = hashlib.sha256()
                for t in sorted(texts[s] for s in members):
                    h.update(t.encode('utf-8') + b'\n')
                h.update(b'|')
                for t in sorted(texts[s] for s in groups[k] - members):
                    h.update(t.encode('utf-8') + b'\n')
                return h.hexdigest()
            ranked = sorted((digest(k), k) for k in tied)
            if order_free:      # V2.3 final amendment (#653): no pick by hash; its own group
                tied = []
            else:
                tied = [ranked[0][1]] if ranked[0][0] != ranked[1][0] else []
        target = tied[0] if tied else None
        if target is not None and set(homes) == {target}:
            continue
        moves.append((members, target))
    extra = []
    for members, target in moves:
        for x in groups:
            x -= members
        if target is None:
            extra.append(set(members))
        else:
            groups[target] |= members
    groups = [x for x in groups + extra if x]
    if round7:                                  # amendment 10
        groups = _to_main_user(groups, defs, keys, callers)
    if round6:                                  # amendment 9 (a')
        groups = _strays(groups, nodes, setup, skip)
    return groups


def _to_main_user(groups, defs, keys, callers):
    """Amendment 10 (round 7): a plain helper definition (unit of
    `defs`) whose groups hold none of its direct users moves whole to
    the group with strictly the most distinct keys among its keyed
    users, unless the move would leave a one-statement group. Decided
    at once on the groups as given."""
    where = {s: k for k, x in enumerate(groups) for s in x}
    moves = []
    for _unit, members in sorted(defs.items(),
                                 key=lambda kv: sorted(kv[1])):
        homes = {where[s] for s in members if s in where}
        users = set().union(*(callers.get(m, set())
                              for m in members)) - members
        if {where[c] for c in users if c in where} & homes:
            continue
        by_group = collections.defaultdict(set)
        for c in users:
            if c in keys and c in where:
                by_group[where[c]].add(keys[c])
        if not by_group:
            continue
        counts = sorted((len(v), k) for k, v in by_group.items())
        if len(counts) > 1 and counts[-1][0] == counts[-2][0]:
            continue                            # no clear majority
        target = counts[-1][1]
        if any(len(groups[h] - members) == 1 for h in homes):
            continue                            # would leave one alone
        moves.append((members, target))
    for members, target in moves:
        for x in groups:
            x -= members
        groups[target] |= members
    return [x for x in groups if x]


def _strays(groups, nodes, setup, skip):
    """Amendment 9 (a'): a plain helper statement left as a one-statement
    group joins the group holding most of its direct callers (ties: the
    larger group; otherwise it stays). Decided at once."""
    byid = {n.node_id: n for n in nodes}
    callers = callers_of(nodes)
    where = {s: k for k, x in enumerate(groups) for s in x}
    moves = []
    for k, x in enumerate(groups):
        if len(x) != 1:
            continue
        s = next(iter(x))
        n = byid[s]
        if s in setup or n.head_kind in _NOT_DEFINITIONS or \
                n.head_predicate in skip:
            continue
        count = collections.Counter(where[c] for c in callers.get(s, ())
                                    if c in where and where[c] != k)
        if not count:
            continue
        top = max(count.values())
        tied = [j for j, v in count.items() if v == top]
        if len(tied) > 1:
            size = max(len(groups[j]) for j in tied)
            tied = [j for j in tied if len(groups[j]) == size]
        if len(tied) == 1:
            moves.append((k, s, tied[0]))
    for k, s, t in moves:
        groups[k].discard(s)
        groups[t].add(s)
    return [x for x in groups if x]


def statement_texts(nodes):
    """{statement id: its text}, the content C11''s tie rule hashes."""
    from lgref.bench.interventions import to_text
    return {n.node_id: to_text([n.raw]).strip() for n in nodes}


def _shape(term):
    """A term's shape with every name dropped: a variable is 'v', a
    constant 'c', a compound ('f', arity, its children's shapes SORTED),
    so renaming and argument order are invisible."""
    if isinstance(term, str):
        return 'v' if term.startswith('?') else 'c'
    return ('f', len(term) - 1,
            tuple(sorted((_shape(t) for t in term[1:]), key=repr)))


def structural_signature(node):
    """V2.2 iteration 2 (amendment 2): a statement's signature with no
    text in it: head kind and form, body size, negations, the counts of
    predicates called, fluents read and written, actions read and
    subjects, and the name-free shapes of its head and body literals."""
    raw = node.raw
    rule = node.kind == 'rule'
    head = raw[1] if rule else raw
    body = list(raw[2:]) if rule else []
    negated = sum(1 for goal in body
                  if isinstance(goal, tuple) and goal and goal[0] == 'not')
    return repr((node.head_kind, node.kind, repr(_shape(head)), len(body),
                 negated, len(node.body_predicates), len(node.fluents_read),
                 len(node.fluents_written), len(node.actions_read),
                 len(node.action_subjects), len(node.piece_types),
                 tuple(sorted(repr(_shape(goal)) for goal in body))))


def structural_keys(nodes):
    """{statement id: `structural_signature`}: the tie keys of iteration
    2, which no renaming, reordering or argument permutation changes."""
    return {n.node_id: structural_signature(n) for n in nodes}


def tie_hash(texts, fragment, group):
    """C11' (corrected, V2.2): the order-free tie rule. A SHA-256 of
    the fragment's text and the sorted texts of the group's statements;
    of the tied groups, the fragment joins the one with the smallest
    hash. It reads content only, never a position or an id."""
    import hashlib
    h = hashlib.sha256(texts[fragment].encode('utf-8'))
    for text in sorted(texts[s] for s in group):
        h.update(b'\n' + text.encode('utf-8'))
    return h.hexdigest()


def _secondary(fragment, tied, big, g):
    """Round 3's order-free secondary tie key (amendment 3): of the
    tied groups, those with the largest total C7 edge weight to the
    fragment, then the largest. Reads no text and no order."""
    def total(j):
        return round(sum(g[fragment][y]['weight'] for y in big[j]
                         if g.has_edge(fragment, y)), _DIGITS)
    best = max(total(j) for j in tied)
    tied = [j for j in tied if total(j) == best]
    size = max(len(big[j]) for j in tied)
    return [j for j in tied if len(big[j]) == size]


def attach(rule_level, setup, node_ids, g, texts=None, strict=False,
           secondary=False, action_keys=None, pool_unkeyed=None,
           pool_mode=None, pool_nodes=None):
    """C11' (V2.2, SUBJECTIVE SUPPORT ONLY; lgref-v22-declaration.md),
    the completion that never fuses groups.

    Units: the groups of `rule_level` other than the setup group.
    FRAGMENTS: its one-statement groups and every statement (outside the
    setup) in no group. Each fragment joins, all at once, every group of
    2+ statements at its highest mean C7 edge weight, if that weight is
    positive; on a tie it becomes a member of EACH tied group (a shared
    member, listed apart), so a fragment never fuses two groups and
    never joins another fragment. A fragment with weight 0 to every
    group of 2+ (an ORPHAN) is joined with every orphan at its highest
    positive weight, and the orphans' groups are the connected
    components of those joins: no group of 2+ takes part, so no
    existing group grows. An orphan with weight 0 to every orphan stays
    alone.

    PRE-TEST CORRECTION (#499, 2026-12-05; the user chose no overlap):
    with `texts` given, a fragment tied between groups of 2+ joins ONE
    of them, the one with the smallest `tie_hash`, so every statement is
    in exactly one group. Without `texts` it is the withdrawn draft's rule
    (a shared member of each), kept for its saved runs.

    V2.3 amendment 12b (`pool_unkeyed`, the set of KEYED statement ids,
    families included): first, an unkeyed fragment whose highest mean
    C7 weight to another unkeyed fragment is positive and at least its
    highest weight to any group of 2+ is pooled; each pooled fragment
    joins the pooled fragments at its highest positive weight, and the
    connected components become groups. A pooled fragment with no
    positive pooled partner is attached as before. All decided at once.
    `pool_mode` (amendment 12a′, with `pool_nodes`): 'owns' drops a
    pooled component every member of which is called from outside it
    (12d); 'static' never pools a static table entry (12e).

    Returns (groups, shared, orphans): groups as sets (setup group
    last-in, untouched), `shared` the fragments that were tied between
    two or more groups (placed in all of them only in the first
    freeze), `orphans` the number of orphans. Every statement is in at
    least one group (I1); groups of 2+ never merge with each other; and
    the result does not depend on the order of anything.
    """
    from lgref.identify import v23_order
    order_free = v23_order.active()
    setup = frozenset(setup)
    units = [frozenset(u) for u in rule_level if frozenset(u) != setup]
    placed = set().union(*units) if units else set()
    big = sorted((u for u in units if len(u) > 1), key=sorted)
    fragments = sorted({next(iter(u)) for u in units if len(u) == 1}
                       | {n for n in node_ids
                          if n not in placed and n not in setup})

    def foreign(f, other):
        """Amendment 11a: `other`'s action-keyed statements all carry one
        single key different from fragment f's."""
        mine = action_keys.get(f)
        found = {action_keys[o] for o in other if action_keys.get(o)}
        return mine is not None and len(found) == 1 and mine not in found

    def best_of(f, targets):
        best, tied = None, []
        for j, other in enumerate(targets):
            if f in other:
                continue
            if action_keys is not None and foreign(f, other):
                continue
            a = affinity_weight(frozenset([f]), other, None, g)
            if a <= (0.0,):
                continue
            if best is None or a > best:
                best, tied = a, [j]
            elif a == best:
                tied.append(j)
        return tied

    pooled_groups = []
    if pool_unkeyed is not None:                # amendment 12b
        pooled_groups = pool_fragments(fragments, big, g, pool_unkeyed,
                                       mode=pool_mode, nodes=pool_nodes)
        joined = set().union(*pooled_groups) if pooled_groups else set()
        fragments = [f for f in fragments if f not in joined]
    added = collections.defaultdict(set)
    shared, orphans, alone = [], [], []
    STRICT_ALONE.clear()                # the fragments the strict tie leaves alone (#76)
    for f in fragments:                    # all decided before any join
        tied = best_of(f, big)
        if not tied:
            orphans.append(f)
            continue
        if len(tied) > 1:
            shared.append(f)
            if texts is not None:               # no overlap (corrected)
                if secondary:                   # round 3 (amendment 3)
                    tied = _secondary(f, tied, big, g)
                if order_free and len(tied) > 1 and pool_nodes is not None:
                    tied = v23_order.closest_heads(f, tied, big, pool_nodes)
                if len(tied) > 1:
                    ranked = sorted((tie_hash(texts, f, big[j]), j)
                                    for j in tied)
                    if order_free:      # V2.3 final amendment: every group still tied, no pick
                        pass
                    elif strict and ranked[0][0] == ranked[1][0]:
                        alone.append(f)         # iteration 2: no pick
                        STRICT_ALONE.add(f)
                        continue
                    else:
                        tied = [ranked[0][1]]
        for j in tied:
            added[j].add(f)
    groups = [set(u) | added[j] for j, u in enumerate(big)]
    lone = [frozenset([o]) for o in orphans]
    parent = list(range(len(orphans)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i, o in enumerate(orphans):
        for j in best_of(o, lone):
            ri, rj = find(i), find(j)
            if ri != rj:
                parent[max(ri, rj)] = min(ri, rj)
    comps = collections.defaultdict(set)
    for i, o in enumerate(orphans):
        comps[find(i)].add(o)
    groups.extend(comps[r] for r in sorted(comps))
    groups.extend({f} for f in alone)
    groups.extend(pooled_groups)
    if setup:
        groups.append(set(setup))
    return groups, sorted(shared), len(orphans)


def static_entries(nodes):
    """Amendment 12a′ (12e): ids of the static table entries: a ground
    head whose predicate is static (no definition reads a fluent or an
    action, or calls a non-static predicate, at any depth)."""
    defs = collections.defaultdict(list)
    for n in nodes:
        if n.head_predicate:
            defs[n.head_predicate].append(n)
    dynamic, changed = set(), True
    while changed:
        changed = False
        for pred, clauses in defs.items():
            if pred not in dynamic and any(
                    n.fluents_read or n.actions_read
                    or n.body_predicates & dynamic
                    or n.head_kind not in ('derived', 'fact')
                    for n in clauses):
                dynamic.add(pred)
                changed = True

    def ground(term):
        if isinstance(term, str):
            return not term.startswith('?')
        return all(ground(t) for t in term)
    return {n.node_id for n in nodes
            if n.head_kind in ('derived', 'fact')
            and n.head_predicate not in dynamic
            and ground(n.raw[1] if n.kind == 'rule' else n.raw)}


def _name_of(term):
    return term[0] if isinstance(term, tuple) else term


def is_frame(node):
    """A `next` statement whose head term equals a `true(...)` term it
    reads: persistence (amendment 12a″'s test, 12a‴)."""
    raw = node.raw
    if node.kind != 'rule' or not (isinstance(raw[1], tuple)
                                   and raw[1][0] == 'next'):
        return False
    return any(isinstance(g, tuple) and g[0] == 'true' and g[1] == raw[1][1]
               for g in raw[2:])


def frame_enders(node, nodes):
    """Amendment 12a‴ (12i): what ends or rewrites a frame statement's
    fluent: the clauses defining the relations it reads under negation,
    and the other non-frame `next` statements writing its fluent."""
    negated = set()
    for g in node.raw[2:]:
        if isinstance(g, tuple) and g[0] == 'not':
            inner = g[1]
            if _name_of(inner) not in ('true', 'does', 'distinct'):
                negated.add(_name_of(inner))
    fluent = _name_of(node.raw[1][1])
    out = set()
    for m in nodes:
        if m.node_id == node.node_id:
            continue
        head = m.raw[1] if m.kind == 'rule' else m.raw
        if _name_of(head) in negated:
            out.add(m.node_id)
        elif (isinstance(head, tuple) and head[0] == 'next'
              and _name_of(head[1]) == fluent and not is_frame(m)):
            out.add(m.node_id)
    return out


def owns_nothing(component, callers):
    """Amendment 12a′ (12d): every member of `component` is called from
    outside it, directly or through members so called (the closure the
    ownership split protects). `callers`: `callers_of`."""
    protected, changed = set(), True
    while changed:
        changed = False
        for s in component - protected:
            if (callers.get(s, set()) - {s}) - (component - protected):
                protected.add(s)
                changed = True
    return protected == set(component)


#: Amendment 12a⁗ (12j): a fragment counts as tie-placed when its best and
#: runner-up weights to groups of 2+ differ by at most this share of the
#: best. Every guard decision on the 18 dev games and Royal 776, under all 17
#: rewrites and 5 seeds, is the same for any value in [0, 0.0625); the first
#: flip is at 0.0625 (race_dice), and light_cycles_3p's component needs a
#: value below 0.40. 0.03 is the middle of the constant interval.
POOL_TIE_EPS = 0.03


def placement_gap(f, big, g):
    """Amendment 12a⁗: (best - runner-up) / best of fragment f's mean C7
    weight to the groups of 2+; 0 when the best is tied or not positive."""
    ws = sorted((affinity_weight(frozenset([f]), u, None, g)[0] for u in big),
                reverse=True)
    if not ws or ws[0] <= 0 or (len(ws) > 1 and ws[1] == ws[0]):
        return 0.0
    second = ws[1] if len(ws) > 1 else 0.0
    return (ws[0] - second) / ws[0]


def pool_fragments(fragments, big, g, keyed, mode=None, nodes=None,
                   tie_eps=None):
    """V2.3 amendment 12b: the groups the pooled unkeyed fragments form
    (see `attach`). `keyed` is the set of keyed statement ids. `mode`
    'owns' / 'static' are amendment 12a′'s 12d / 12e (need `nodes`)."""
    if mode == 'static':
        keyed = set(keyed) | static_entries(nodes)
    if mode in ('owns_frame', 'owns_frame_tie'):    # amendment 12a‴ (12i)
        by_id = {n.node_id: n for n in nodes}
        where = {s: k for k, u in enumerate(big) for s in u}
        stay = set()
        for f in fragments:
            if f in keyed or not is_frame(by_id[f]):
                continue
            ends = frame_enders(by_id[f], nodes)
            homes = {where.get(s) for s in ends}
            if ends and len(homes) == 1 and None not in homes:
                stay.add(f)
        keyed = set(keyed) | stay
    free = sorted(f for f in fragments if f not in keyed)

    def weight(f, other):
        return affinity_weight(frozenset([f]), other, None, g)

    zero = (0.0,)
    pooled = []
    for f in free:
        to_frag = max([weight(f, frozenset([h])) for h in free if h != f]
                      or [zero])
        to_group = max([weight(f, u) for u in big] or [zero])
        if to_frag > zero and to_frag >= to_group:
            pooled.append(f)
    parent = {f: f for f in pooled}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    joined = set()
    for f in pooled:
        scored = [(weight(f, frozenset([h])), h) for h in pooled if h != f]
        scored = [(a, h) for a, h in scored if a > zero]
        if not scored:
            continue
        best = max(a for a, _h in scored)
        for a, h in scored:
            if a == best:
                joined |= {f, h}
                rf, rh = find(f), find(h)
                if rf != rh:
                    parent[max(rf, rh)] = min(rf, rh)
    comps = collections.defaultdict(set)
    for f in joined:
        comps[find(f)].add(f)
    out = [comps[r] for r in sorted(comps)]
    if mode in ('owns', 'owns_frame', 'owns_frame_tie'):
        callers = callers_of(nodes)
        out = [c for c in out if not owns_nothing(c, callers)]
    if mode == 'owns_frame_tie':                # amendment 12a⁗ (12j)
        eps = POOL_TIE_EPS if tie_eps is None else tie_eps
        out = [c for c in out
               if any(placement_gap(f, big, g) <= eps for f in c)]
    return out


def also_used_by(nodes, groups, shared_apart=None, communities=None):
    """The "also used by" note (V2.2, pre-test correction; DISPLAY ONLY:
    it changes no membership, candidate, intervention or metric).

    {statement id: sorted indices of the OTHER displayed groups that
    directly depend on it}, only for statements that have any. A group
    depends on statement s when
      (a) one of its statements calls the predicate s defines (s is a
          derived statement or a fact; V1's `predicate` edge), or
      (b) s is shared infrastructure that V1's overlap step would have
          duplicated (`shared_apart`: s is a shared member of a
          consensus community) and the group holds part of that
          community's core.
    Direct dependents only, from the description's dependency structure;
    no name is read."""
    groups = [frozenset(g) for g in groups]
    group_of = {}
    for k, g in enumerate(groups):
        for n in g:
            group_of[n] = k
    defines = collections.defaultdict(set)
    for n in nodes:
        if n.head_kind in ('derived', 'fact') and n.head_predicate:
            defines[n.head_predicate].add(n.node_id)
    out = collections.defaultdict(set)
    for n in nodes:
        for predicate in n.body_predicates:
            for s in defines.get(predicate, ()):
                k = group_of.get(n.node_id)
                if k is not None and k != group_of.get(s):
                    out[s].add(k)
    for s, indices in (shared_apart or {}).items():
        for i in indices:
            core = communities[i][0]
            for k, g in enumerate(groups):
                if k != group_of.get(s) and g & core:
                    out[s].add(k)
    return {s: sorted(ks) for s, ks in out.items() if ks}


def fact_headings(nodes, groups):
    """Amendment 6's fact headings (DISPLAY ONLY: no group, intervention,
    pool or metric reads them). {fact: sorted indices of the displayed
    groups updating it}, for every fact two or more groups update. A
    group updates a fact when it holds a `next(...)` statement writing
    it, or a derived statement with that head that reads an action
    through `does`."""
    updates = collections.defaultdict(set)
    where = {}
    for k, g in enumerate(groups):
        for s in g:
            where[s] = k
    for n in nodes:
        if n.node_id not in where:
            continue
        if n.head_kind == 'fluent_write':
            for fact in n.fluents_written:
                updates[fact].add(where[n.node_id])
        elif n.head_kind == 'derived' and n.actions_read \
                and n.head_predicate:
            updates[n.head_predicate].add(where[n.node_id])
    return {fact: sorted(ks) for fact, ks in sorted(updates.items())
            if len(ks) > 1}


# ---- the whole method -----------------------------------------------------

class Result(object):
    """What V2 computes for one description."""

    __slots__ = ('communities', 'candidates', 'contexts', 'rule_level',
                 'shared_apart', 'setup', 'together', 'rule_level_v20',
                 'completion_ties', 'completion_bridges', 'keyed',
                 'attach_shared', 'orphans')

    def __init__(self, communities, candidates, contexts, rule_level,
                 shared_apart, setup, together, rule_level_v20=None,
                 completion_ties=0, completion_bridges=0, keyed=None,
                 attach_shared=(), orphans=0):
        self.communities = communities
        self.candidates = candidates
        self.contexts = contexts
        self.rule_level = rule_level
        self.shared_apart = shared_apart
        self.setup = setup
        self.together = together
        self.rule_level_v20 = (rule_level if rule_level_v20 is None
                               else rule_level_v20)
        self.completion_ties = completion_ties
        self.completion_bridges = completion_bridges
        self.keyed = dict(keyed or {})
        self.attach_shared = list(attach_shared)
        self.orphans = orphans


def identify(nodes, seed=0, threshold=None, split_rule=None,
             together=None, completion=False, affinity_name='share_weight',
             token_split=True, bridge=True, keyed=False, overlap=True,
             consumer=False, tie_keys='text', secondary=False,
             majority=None, round5=False, pure_only=False, round6=False,
             round7=False, connected=False, family_floor=None,
             family_shape=None, no_cross_attach=False, checked_k=False,
             pool_unkeyed=False, family_positive=False, _only=None):
    """V2 on a list of statements (`ClauseNode`s). `together` may be a
    precomputed `co_assignment` at this seed (the threshold sweep reuses
    it); it does not depend on the threshold. `completion` applies C11
    (V2.1) to the rule level, with the affinity `AFFINITIES[affinity_name]`;
    off, this is V2.0. `token_split=False` keeps each community whole
    instead of C9's split (the V2.1 retry); `bridge` is `complete`'s.
    `keyed=True` is V2.2 (lgref-v22-declaration.md): no C9, the rule
    level re-cut by C12's keys (`rule_keys`, `key_level`), then C11'
    (`attach`) in place of C11; `completion` and its options are then
    ignored. `overlap=False` is V2.2 as corrected before its test run
    (no overlap: a tie goes to one group by `tie_hash`); `overlap=True`
    is its withdrawn draft. `consumer=True` adds C13 (`consumer_place`)
    before C11'. `tie_keys` is what the no-overlap tie rule hashes:
    'text' (iteration 1) or 'structure' (iteration 2, amendment 2:
    `structural_keys`, and a tie the smallest hash cannot break leaves
    the fragment alone). `secondary` is round 3's tie key (amendment 3:
    total C7 weight, then group size, before the hash). `majority` is
    amendment 4's switch: 'all' (alternative (i), in C13) or 'alone'
    (alternative (iii), only for fragments the tie keys leave alone);
    None is round 3. `round5` adds amendment 6: subjects from positive
    literals only (3), action families as groups (1) and definitions
    kept whole (2); `pure_only` restricts (2) to predicates that are not
    action-linked (amendment 7, round 5b); `round6` adds amendment 9;
    `round7` adds amendment 10 on top of round 6. `checked_k`
    (V2.3 amendment 12a) applies K (`family_floor`) only to the action
    keys `k_needed` finds in the grouping without K, reusing its
    consensus; `pool_unkeyed` is amendment 12b (`attach`).
    None of these
    changes the candidates."""
    if checked_k and family_floor and keyed and round5 and _only is None:
        kw = dict(seed=seed, threshold=threshold, split_rule=split_rule,
                  completion=completion, affinity_name=affinity_name,
                  token_split=token_split, bridge=bridge, keyed=keyed,
                  overlap=overlap, consumer=consumer, tie_keys=tie_keys,
                  secondary=secondary, majority=majority, round5=round5,
                  pure_only=pure_only, round6=round6, round7=round7,
                  connected=connected, no_cross_attach=no_cross_attach,
                  pool_unkeyed=pool_unkeyed, family_positive=family_positive)
        first = identify(nodes, together=together, **kw)
        keys0 = rule_keys(nodes, exclusions=round5, parts=round6)
        only = k_needed(action_families(nodes), keys0, family_floor,
                        first.rule_level, nodes)
        return identify(nodes, together=first.together,
                        family_floor=family_floor, family_shape=family_shape,
                        _only=frozenset(only), **kw)
    position = {n.node_id: i for i, n in enumerate(nodes)}

    def ordered(groups):
        groups = [sorted(g, key=position.__getitem__) for g in groups if g]
        return sorted(groups, key=lambda g: (-len(g),
                                             [position[n] for n in g]))

    if together is None:
        together = co_assignment(nodes, seed=seed)
    partition = consensus_partition(nodes, together, threshold=threshold)
    rules = community_rules(nodes, partition)
    communities = [(frozenset(r.clause_ids), frozenset(r.shared_clause_ids))
                   for r in rules]
    g = _cluster.weighted_graph(ClauseGraph(nodes), WEIGHTS)

    # ---- candidates and their ownership contexts (C1-C4)
    contexts = [[c for c in communities]]           # 0: the communities
    leaves = [Candidate([n.node_id]) for n in nodes]
    merges, tops = [], []
    for index, (core, shared) in enumerate(communities):
        others = [c for i, c in enumerate(communities) if i != index]
        for new, present in hierarchy(core, g):
            contexts.append(others + [(c, frozenset()) for c in present])
            for cluster_ in sorted(new, key=lambda c: sorted(
                    position[n] for n in c)):
                merges.append(Candidate(cluster_, (), 'merge',
                                        len(contexts) - 1))
        tops.append(Candidate(core, shared, 'community', 0))
    token_of = {n.node_id: tokens(n) for n in nodes}
    by_token = collections.defaultdict(set)
    for n in nodes:
        for t in token_of[n.node_id]:
            by_token[t].add(n.node_id)
    token_groups = ordered(by_token.values())
    contexts.append([(frozenset(t), frozenset()) for t in token_groups])
    names = [Candidate(t, (), 'name_token', len(contexts) - 1)
             for t in token_groups]
    candidates = leaves + merges + tops + names

    # ---- the rule level (C8-C10, SUBJECTIVE SUPPORT ONLY)
    setup = frozenset(n.node_id for n in nodes
                      if n.head_kind == 'fluent_init')        # C8
    parts = []
    for core, _shared in communities:
        rest = core - setup
        if rest and token_split:
            parts.extend(split_by_tokens(rest, token_of, split_rule))  # C9
        elif rest:
            parts.append(set(rest))
    rule_level = ordered(([setup] if setup else []) + parts)
    shared_apart = collections.defaultdict(list)                # C10
    for index, (_core, shared) in enumerate(communities):
        for n in sorted(shared, key=position.__getitem__):
            shared_apart[n].append(index)
    rule_level_v20, ties, bridges = rule_level, 0, 0
    if keyed:                                                   # V2.2
        keys = rule_keys(nodes, exclusions=round5, parts=round6)  # C12
        if round5:                                  # amendment 6 (1)
            families = action_families(nodes)
            if family_floor:                        # V2.3 amendment 10/11b
                families = withhold_families(families, keys, family_floor,
                                             shape=family_shape, nodes=nodes,
                                             only=_only,
                                             positive=family_positive)
            from lgref.identify import v23_order
            if v23_order.active():              # V2.3 final amendment (#653): a statement's own move comes first
                shared = v23_order.shared_rules(families, nodes)    # unless most moves share the whole rule
                more = v23_order.with_one_more(families, shared, nodes)
                families = {s: f for s, f in families.items() if s not in keys or s in shared}
                families.update(more)
                families.update(v23_order.turn_records(nodes))
            keys.update(families)
        adjacency = None
        if connected:                       # V2.3 amendment 9 (F1)
            graph = ClauseGraph(nodes)
            adjacency = {n.node_id: set(graph.neighbours(n.node_id))
                         for n in nodes}
        level = key_level(communities, setup, keys, adjacency)
        if consumer:                                            # C13
            level, _moves = consumer_place(level, setup, keys, nodes,
                                           majority=majority == 'all')
        attached, shared, orphans = attach(                     # C11'
            level + ([setup] if setup else []), setup,
            [n.node_id for n in nodes], g,
            texts=None if overlap else (
                structural_keys(nodes) if tie_keys == 'structure'
                else statement_texts(nodes)),
            strict=tie_keys == 'structure', secondary=secondary,
            action_keys=(rule_keys(nodes, exclusions=round5, parts=round6)
                         if no_cross_attach else None),       # 11a
            pool_unkeyed=set(keys) if pool_unkeyed else None,  # 12b
            pool_mode=(pool_unkeyed if pool_unkeyed in ('owns', 'static',
                                                        'owns_frame',
                                                        'owns_frame_tie')
                       else None), pool_nodes=nodes)          # 12a′
        if majority == 'alone':                     # amendment 4 (iii)
            attached = place_alone(attached, setup, keys, nodes)
        if round5:                                  # amendment 6 (2)
            attached = definitions_whole(attached, nodes, setup, g,
                                         structural_keys(nodes),
                                         pure_only=pure_only,
                                         round6=round6 or round7,
                                         round7=round7)
            if v23_order.active():              # V2.3 final amendment (#653)
                attached = v23_order.join_frames(attached, nodes, setup)
        return Result(communities, candidates, contexts, ordered(attached),
                      dict(shared_apart), setup, together, rule_level_v20,
                      keyed=keys, attach_shared=shared, orphans=orphans)
    if completion:                                              # C11
        completed, ties, bridges = complete(
            rule_level, setup, [n.node_id for n in nodes], together, g,
            affinity_of=AFFINITIES[affinity_name], bridge=bridge)
        rule_level = ordered(completed)
    return Result(communities, candidates, contexts, rule_level,
                  dict(shared_apart), setup, together, rule_level_v20,
                  ties, bridges)


# ---- C4: the ownership split against a context ----------------------------

class OwnershipIndex(object):
    """Per-description data the ownership split needs, built once, so a
    candidate can be split against its own context without splitting
    every other group of that context too (`assign_ownership` does all
    of them; the tests check this gives the same answer).

    `info`: the grouping's notes. V2.3 lists what a description says
    twice there: `copies` ({helper: one name for it and its copies})
    and `twins` ({statement: the statement that says the same}). A
    helper written twice is one helper, so its copies are guards, and
    are protected, together or not at all; a rule written twice is one
    test of a guard.

    `alternatives` (#660, 2027-01-01, off unless asked for): a name told by rules in several groups, such as "a player has lost" by
    three ways to lose, keeps its meaning when one of these rules goes. So a rule of such a name is no helper that others need,
    and is removed with its group. Until then no such rule could be removed at all."""

    def __init__(self, nodes, info=None, alternatives=False):
        self.alternatives = alternatives
        self.copies = (info or {}).get('copies') or {}
        self.twins = (info or {}).get('twins') or {}
        self.graph = ClauseGraph(nodes)
        self.nodes = list(self.graph.nodes)
        self.raw = {n.node_id: n.raw for n in self.nodes}
        self.sites = {n.node_id: _cluster._test_sites(n.raw)
                      for n in self.nodes}
        self.helpers_named = collections.defaultdict(set)
        for node in self.nodes:
            if node.head_kind in _cluster.HELPER_KINDS:
                name = _cluster._head_name(node.raw)
                if name:
                    self.helpers_named[name].add(node.node_id)
        self.written_as = collections.defaultdict(set)
        for name, ids in self.helpers_named.items():
            self.written_as[self.copies.get(name, name)] |= ids
        self.everything = [n.node_id for n in self.nodes]

    def split(self, core, shared, context):
        """A `CandidateRule` for (core, shared), split as
        `assign_ownership` splits it when the rules present are
        `context`, a list of (core, shared) in rule order, which
        contains this candidate."""
        unit = {}
        for index, (c, _s) in enumerate(context):
            for clause_id in c:
                unit.setdefault(clause_id, 'U{}'.format(index))
        rule = _cluster.CandidateRule('V2', core, shared, self.graph)
        sites, helpers_named = self.sites, self.helpers_named

        def calls(node_id, skip=frozenset()):
            out = set()
            for _index, _tested, called in sites[node_id]:
                for name in called:
                    if name not in skip:
                        out |= self.written_as.get(
                            self.copies.get(name, name), set())
            return out

        def closure(start, skip_outside=frozenset()):
            reached, stack = set(), []
            for node_id in start:
                for found in calls(node_id, skip_outside):
                    if found not in reached:
                        reached.add(found)
                        stack.append(found)
            while stack:
                for found in calls(stack.pop()):
                    if found not in reached:
                        reached.add(found)
                        stack.append(found)
            return reached

        mine = rule.clause_ids
        outside = [c for c in self.everything if c not in mine]
        defined_here = {name for name, ids in helpers_named.items()
                        if ids and ids <= mine}
        tested_at = collections.defaultdict(list)
        used_otherwise = set()
        for clause_id in outside:
            for index, tested, called in sites[clause_id]:
                for name in called & defined_here:
                    if tested == name and called == {name}:
                        tested_at[name].append((clause_id, index))
                    else:
                        used_otherwise.add(name)
        guards = set()
        together = collections.defaultdict(set)     # a helper and its copies
        for name in helpers_named:
            together[self.copies.get(name, name)].add(name)
        for names in together.values():
            units = {unit.get(c, 'clause:' + self.twins.get(c, c))
                     for name in names for c, _i in tested_at.get(name, ())}
            if names <= defined_here and not names & used_otherwise \
                    and len(units) == 1:
                guards |= {name for name in names if name in tested_at}
        guards = _cluster.sound_guards(guards, tested_at, self.raw.get,
                                       self.copies)
        relaxations = collections.defaultdict(set)
        for name in guards:
            for clause_id, index in tested_at[name]:
                relaxations[clause_id].add(index)
        if self.alternatives:
            own = {c for name, ids in helpers_named.items() if ids & mine and ids - mine
                   for c in ids & mine if self.raw[c][0] == '<='}
            reached, stack = set(), [c for c in outside]
            first = set(outside)
            while stack:                        # as `closure`, but not through the rules that go
                at = stack.pop()
                for found in calls(at, guards if at in first else frozenset()):
                    if found not in reached and found not in own:
                        reached.add(found)
                        stack.append(found)
            called_from_outside = reached
        else:
            called_from_outside = closure(outside, skip_outside=guards)
        rule.protected_clause_ids = mine & called_from_outside
        rule.owned_clause_ids = mine - rule.protected_clause_ids
        rule.guard_predicates = tuple(sorted(guards))
        rule.relaxations = {c: frozenset(i)
                            for c, i in sorted(relaxations.items())}
        rule.dependency_clause_ids = (
            (rule.shared_clause_ids | rule.protected_clause_ids
             | closure(mine)) - rule.owned_clause_ids)
        return rule
