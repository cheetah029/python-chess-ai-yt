"""Cluster formal clauses into candidate rules.

Phase 1 step three (issue #187). Takes the typed clause dependency graph
and proposes candidate RULES — groups of clauses that jointly implement
one gameplay provision.

GROUPING PRINCIPLE

Clauses are grouped by the BEHAVIOUR they jointly implement, never by a
shared strategic function. Two rules that both aid escape stay two rules.
This is not a stylistic preference: grouping by function would require
knowing a rule's function before finding its boundaries, and Phase 2
infers function FROM these boundaries. That would be circular, and the
resulting "discovery" would be an artefact of the assumption.

Nothing in this module may read the designer's labels. Enforced by
lgref/tests/test_label_isolation.py, which fails the build if anything
under identify/ so much as names that directory in a string.

OVERLAP IS EXPECTED

A clause may belong to several rules. `friend_at` is consulted by every
non-king move rule; `empty` by most. The audit found these shared helpers
directly. A partition that forces each clause into exactly one rule would
have to arbitrarily award such helpers to one owner, so membership here
is soft: a base partition plus explicit multi-assignment of connectors.

EDGE WEIGHTS ARE PARAMETERS, NOT CONSTANTS

The weights below are a stated starting point, exposed so they can be
varied and their influence reported. They are NOT tuned to make Royal
Chess come out nicely — that would fit the instrument to the answer.
Validation against games with hand-verifiable rule boundaries is what
justifies a weighting, and lives in the validation harness.

Rationale for the ordering:

  legality (3.0)  the strongest evidence available. A `legal` clause and
                  the `next` clause performing that action are two halves
                  of one provision by construction, and they are linked by
                  nothing else — they communicate through `does`, which
                  the game manager supplies.
  shared_state (2.5)  after the negation filter, these survive only for
                  rule-signature fluents (boulder_cooldown,
                  captured_friendly, reactive_armed), so they are highly
                  specific.
  temporal (1.5)  a real dependency across a turn boundary, but fluents
                  are read by many clauses, so it is less specific.
  predicate (1.0) the baseline relation; ubiquitous helpers make it the
                  least discriminating.
  terminal (0.5)  every ending condition touches it, so it says little
                  about which rule a clause belongs to.
  same_head (2.0) clauses defining one predicate are the disjunctive
                  cases of a single definition. Strong, but not
                  conclusive: Royal Chess defines `legal` across 44
                  clauses belonging to different rules, so the edge is
                  suppressed between subject-specific variants.
  co_activation (0.0) DISABLED BY DEFAULT, on measurement.

                  The brief asks for dynamic co-activation as a
                  clustering signal, so it was built and tested. Against
                  hand-verified boundaries it made identification WORSE
                  at every setting tried:

                      game        static only   + co-activation
                      tictactoe         0.687             0.663
                      nim               0.753             0.613

                  Raw co-occurrence was far worse still (0.301 and
                  0.251): every clause firing in a state forms a clique,
                  and with ~9 of 34 clauses satisfiable at once that
                  wires unrelated rules together wholesale. Requiring
                  consistent association (Jaccard >= 0.8) reduced the
                  damage without removing it.

                  The likely reason: in a well-formed game most clauses
                  are satisfiable in most states, so co-firing mostly
                  reports "the game is in a normal position" rather than
                  rule membership. The static graph already carries the
                  real relationships.

                  On Royal Chess the same filter still produced 3,737
                  edges from 16 states, and there is no ground truth
                  there to judge it against — which is exactly why the
                  validation games exist.

                  The machinery is kept, and the trace_only baseline
                  still runs, so the finding is reported rather than
                  hidden. Alone, with its own positive weight (#307 --
                  at this default of 0.0 it saw no edges and returned
                  no groups), co-activation is at chance: ARI 0.050 on
                  tic-tac-toe, -0.002 on nim, 0.010 on corridor, from
                  3 random games of 12 plies, seed 0. Twenty games do
                  not help (0.018 / -0.002 / 0.010): the Jaccard filter
                  keeps only 5-12 edges per game.

                  Raise the weight only with evidence from a game where
                  it measurably helps.
"""

import collections

from lgref.core.deps import require
from lgref.identify.clauses import (_collect_body_predicates,
                                    _known_atom, head_predicate,
                                    is_variable)
nx = require('networkx', 'community detection over the clause graph', 'networkx')


DEFAULT_WEIGHTS = {
    'legality': 3.0,
    'same_head': 2.0,
    'shared_state': 2.5,
    'co_activation': 0.0,   # measured to HURT -- see below
    'co_use': 0.0,          # held-out test: not adopted (#321)
    'temporal': 1.5,
    'predicate': 1.0,
    'terminal': 0.5,
}

# A clause connected into several communities is a shared helper rather
# than a member of one rule. This is the fraction of a clause's weighted
# degree that must fall inside a community for it to be counted a member
# of that community too.
DEFAULT_OVERLAP_THRESHOLD = 0.25


class CandidateRule(object):
    """A proposed rule: the clauses believed to implement it together."""

    __slots__ = ('rule_id', 'clause_ids', 'shared_clause_ids', 'graph',
                 'owned_clause_ids', 'protected_clause_ids',
                 'dependency_clause_ids', 'guard_predicates',
                 'relaxations')

    def __init__(self, rule_id, clause_ids, shared_clause_ids, graph):
        self.rule_id = rule_id
        self.clause_ids = set(clause_ids)
        self.shared_clause_ids = set(shared_clause_ids)
        self.graph = graph
        # R_i = (C_i, D_i), filled in by `assign_ownership` once every
        # rule of the partition exists. Until then the rule owns its
        # whole community, which is what ablation removed before #313.
        self.owned_clause_ids = set(self.clause_ids)
        self.protected_clause_ids = set()
        self.dependency_clause_ids = set(self.shared_clause_ids)
        self.guard_predicates = ()
        self.relaxations = {}

    @property
    def all_clause_ids(self):
        return self.clause_ids | self.shared_clause_ids

    def nodes(self):
        return [self.graph.by_id[c] for c in sorted(self.all_clause_ids)]

    def action_types(self):
        return sorted({n.action_type for n in self.nodes() if n.action_type})

    def piece_types(self):
        out = set()
        for node in self.nodes():
            out |= node.piece_types
        return sorted(out)

    def fluents(self):
        read, written = set(), set()
        for node in self.nodes():
            read |= node.fluents_read
            written |= node.fluents_written
        return sorted(read), sorted(written)

    def head_predicates(self):
        return sorted({n.head_predicate for n in self.nodes()
                       if n.head_predicate})

    def describe(self):
        """A behavioural summary — what these clauses DO.

        Deliberately not a name for what the rule is for. Naming it would
        smuggle in a functional claim that Phase 2 is supposed to infer
        and Phase 3 to test.
        """
        read, written = self.fluents()
        return {
            'rule_id': self.rule_id,
            'n_clauses': len(self.clause_ids),
            'n_shared': len(self.shared_clause_ids),
            'n_owned': len(self.owned_clause_ids),
            'n_protected': len(self.protected_clause_ids),
            'n_dependencies': len(self.dependency_clause_ids),
            'guards': list(self.guard_predicates),
            'action_types': self.action_types(),
            'piece_types': self.piece_types(),
            'fluents_written': written,
            'fluents_read': read,
            'head_predicates': self.head_predicates()[:12],
        }

    def __repr__(self):
        return '<CandidateRule {} clauses={}+{} actions={}>'.format(
            self.rule_id, len(self.clause_ids),
            len(self.shared_clause_ids), self.action_types() or '-')


def weighted_graph(clause_graph, weights=None):
    """Collapse the typed multigraph into one weighted undirected graph.

    Edge types are summed: two clauses linked by BOTH a legality and a
    shared-state edge are more strongly related than by either alone.

    Nodes and edges are inserted in SORTED order. The typed edges are
    held in sets, so iterating them directly makes networkx's internal
    node and adjacency order depend on string hashing, which varies per
    process. Louvain then partitions the same graph differently from one
    run to the next -- measured at 18/19/20 clusters over five values of
    PYTHONHASHSEED on the same description. Sorting also fixes the order
    of the float additions below, so the weights themselves are
    bit-identical between runs.

    SORTED BY POSITION IN THE DESCRIPTION, NOT BY ID (#314). An id
    carries its predicate's NAME, so sorting by id made Louvain's visiting
    order -- and with it the partition -- depend on what the game's
    author called things: renaming every predicate consistently, which
    changes nothing about the game, changed 32 of the 56 rules found in
    Royal Chess.
    Statement order is fixed by the file and survives any renaming.
    """
    weights = weights or DEFAULT_WEIGHTS
    order = position_order(clause_graph)
    g = nx.Graph(order=order)
    g.add_nodes_from(n.node_id for n in clause_graph.nodes)
    for kind in sorted(clause_graph.edges):
        edges = clause_graph.edges[kind]
        w = weights.get(kind, 0.0)
        if w <= 0:
            continue
        counts = None
        if getattr(clause_graph, 'counts', None) is not None and kind in ('temporal', 'shared_state'):
            counts = {key[1:]: share for key, share in clause_graph.counts.items() if key[0] == kind}
            edges = counts                                  # V2.3: links through a fluent fade out (`_fading`)
        for a, b in sorted(edges, key=lambda e: (order[e[0]], order[e[1]])):
            link = w * counts[a, b] if counts is not None else w
            if g.has_edge(a, b):
                g[a][b]['weight'] += link
            else:
                g.add_edge(a, b, weight=link)
    return g


def position_order(clause_graph):
    """{node id: position in the description} -- the one ordering this
    module uses, because it is the one a renaming cannot change."""
    return {n.node_id: i for i, n in enumerate(clause_graph.nodes)}


def _base_communities(g, resolution, seed):
    """Louvain partition of the weighted graph.

    Louvain maximises modularity, which asks whether a group is more
    densely connected internally than chance would predict — the right
    question for "do these clauses belong together". `resolution` trades
    cluster count against size and is exposed rather than fixed, because
    the right granularity is a research question: the boulder's movement,
    blocking and first-turn restriction could be one rule or three,
    depending on the declared analysis granularity.
    """
    from lgref.identify.louvain import louvain_communities  # networkx's, with an end that is certain
    communities = louvain_communities(
        g, weight='weight', resolution=resolution, seed=seed)
    # Return sorted members in a TOTAL order. `seed` alone does not make
    # this reproducible: louvain returns a list of sets, and sorting by
    # size alone leaves ties broken by set iteration order. Ordered by
    # position, not id, so rule numbering does not depend on names.
    order = g.graph.get('order') or {n: n for n in g.nodes}
    members = [sorted(c, key=order.__getitem__) for c in communities]
    return sorted(members,
                  key=lambda c: (-len(c), [order[n] for n in c]))


def _shared_members(g, communities, threshold):
    """Clauses that also belong to communities other than their own.

    A helper like `friend_at` is consulted by many rules. Assigning it to
    exactly one would misrepresent the structure and shrink every other
    rule that depends on it.
    """
    owner = {}
    for idx, comm in enumerate(communities):
        for node in comm:
            owner[node] = idx

    extra = collections.defaultdict(set)
    for node in g.nodes:
        total = sum(d['weight'] for _, _, d in g.edges(node, data=True))
        if total <= 0:
            continue
        per_comm = collections.Counter()
        for _, other, data in g.edges(node, data=True):
            per_comm[owner.get(other)] += data['weight']
        for comm_idx, w in sorted(per_comm.items(),
                                  key=lambda kv: (kv[0] is None, kv[0])):
            if comm_idx is None or comm_idx == owner.get(node):
                continue
            if w / total >= threshold:
                extra[comm_idx].add(node)
    return extra


# How much of the description may fall out of the partition, relative to
# the most any resolution achieves. Clauses that no longer group with
# anything are dropped as singletons, and past a point raising the
# resolution stops resolving rules and starts shredding them.
#
# Calibrated against hand-verified boundaries, where ARI collapses
# exactly when coverage does:
#
#   tic-tac-toe   88.6% coverage -> ARI 0.711;  60.0% -> 0.273
#   nim          100.0% coverage -> ARI 0.734;  59.1% -> 0.357
#
# An earlier version of this calibration targeted MEAN CLAUSES PER RULE
# instead, and was wrong: mean cluster size falls partly by ejecting
# clauses into singletons, so it rewarded exactly the shredding it
# should have penalised. It drove Royal Chess to resolution 33, where
# coverage is 56.7% and `rook_step`, `pawn_forward` and `invulnerable`
# are in no cluster at all. Measuring the granularity and not the cost
# of buying it is how that shipped.
COVERAGE_TOLERANCE = 0.03


def _coverage(clause_graph, resolution, **kw):
    rules, _ = cluster(clause_graph, resolution=resolution, **kw)
    if not rules:
        return 0.0
    return (sum(len(r.clause_ids) for r in rules)
            / max(len(clause_graph.nodes), 1))


def calibrate_resolution(clause_graph, tolerance=COVERAGE_TOLERANCE,
                         lo=0.5, hi=64.0, steps=10, **kw):
    """The finest resolution that still keeps the description together.

    Louvain `resolution` is a SCALE parameter measured against total
    graph weight, so a value tuned on a 22-34 clause game is
    systematically too coarse on a 522-clause one -- at the transferred
    1.0, Royal Chess produced an 80-clause cluster holding the movement
    rules of every piece. But raising it has a cost that has to be paid
    attention to: past a point it stops splitting rules apart and starts
    dropping clauses out of the partition entirely.

    So: take the coverage at the coarse end as the reference, and return
    the largest resolution whose coverage is still within `tolerance` of
    it. Geometric search, because resolution is a scale.
    """
    reference = _coverage(clause_graph, lo, **kw)
    if reference <= 0:
        return lo
    floor = reference - tolerance
    best = lo
    for _ in range(steps):
        mid = (lo * hi) ** 0.5
        if _coverage(clause_graph, mid, **kw) >= floor:
            best, lo = mid, mid
        else:
            hi = mid
    return best


def cluster(clause_graph, weights=None, resolution=1.0, seed=0,
            overlap_threshold=DEFAULT_OVERLAP_THRESHOLD, min_size=2,
            hold_out_generic=True):
    """Propose candidate rules from the typed clause graph.

    `min_size` drops singletons: a lone clause with no strong tie to
    anything is more likely an isolated helper than a gameplay provision.
    They are still reported by `unclustered` so nothing vanishes silently.

    `hold_out_generic` removes GENERIC EFFECT clauses from the base
    partition and adds them back afterwards as shared members of every
    rule they serve.

    These are the board-update clauses whose `does` term carries a
    VARIABLE in its discriminator slot — `does(M, move(PIECE, ...))`
    applies to every piece, so it is machinery every movement rule relies
    on rather than a member of any one of them. Leaving them in merges
    every rule that produces the action: measured, a single community of
    88-91 clauses spanning five unrelated action types survived EVERY
    resolution setting from 0.5 to 16.0, anchored on clauses with
    weighted degree 262 against a median of 21.

    The criterion is structural, not a tuned degree cut-off: a constant
    in that slot (`(move knight ...)`) means piece-specific, a variable
    means generic. 65 of 488 clauses qualify.
    """
    g = weighted_graph(clause_graph, weights)

    generic = set()
    if hold_out_generic:
        generic = {n.node_id for n in clause_graph.nodes if n.generic_effect}
    partition_graph = g.subgraph(
        [n for n in g.nodes if n not in generic]).copy() if generic else g

    # ONE ordering, fixed before either attachment step. `extra` used to
    # be indexed against the raw louvain order and `served` against the
    # size-sorted one, so whenever sorting moved a community -- which is
    # almost always -- shared helpers were attached to the wrong rules.
    ordered = _base_communities(partition_graph, resolution, seed)
    extra = _shared_members(partition_graph, ordered, overlap_threshold)
    served = _generic_service(g, ordered, generic) if generic else {}

    rules, dropped = [], set()
    for idx, comm in enumerate(ordered):
        if len(comm) < min_size:
            dropped |= set(comm)
            continue
        shared = set(extra.get(idx, set())) | served.get(idx, set())
        rules.append(CandidateRule(
            'R{:02d}'.format(len(rules)), comm, shared, clause_graph))
    assign_ownership(rules, clause_graph)
    return rules, sorted(dropped)


#: Head kinds whose clauses are HELPERS -- a derived predicate or a fact,
#: something other statements call. The GDL outputs (`legal`, `next`,
#: `init`, `terminal`, `goal`, `role`) are never helpers: a statement that
#: reads `legal`, such as a filter on the legal moves, CONSUMES a movement
#: rule's output, and removing the movement rule is meant to change what
#: it sees. That is the effect being measured, not collateral damage.
HELPER_KINDS = frozenset({'derived', 'fact'})

#: Body forms that are not calls to a relation and bind nothing a relaxed
#: test could have relied on.
_NON_BINDING = frozenset({'not', 'distinct', 'or', 'and'})


def _body(form):
    if isinstance(form, tuple) and form and form[0] == '<=':
        return list(form[2:])
    return []


def _head_name(form):
    head = form[1] if (isinstance(form, tuple) and form
                       and form[0] == '<=') else form
    return head_predicate(head)


def _variables(term, out):
    if is_variable(term):
        out.add(term)
    elif isinstance(term, tuple):
        for child in term:
            _variables(child, out)
    return out


def _test_sites(form):
    """For each top-level conjunct that is a pure TEST of a relation,
    its predicate; for every other call, None.

    A conjunct is a test when it only checks variables some OTHER
    positive conjunct binds: `inside(B)` after `succ(A, B)`. Dropping a
    test makes the statement easier to satisfy and nothing else -- the
    reference relaxation. A conjunct that BINDS a variable, like
    `succ(A, B)` itself, is a generator: dropping it leaves `B` unbound,
    so the statement cannot do without it. A negated relation is always
    a test, since GDL requires its variables bound elsewhere. The ONLY
    conjunct of a body is never one: dropping it makes the statement
    unconditional, which is not lifting a restriction but asserting the
    head outright.

    Returns [(index, predicate or None, called predicates)] over the body.
    """
    body = _body(form)
    binds = []
    for goal in body:
        bound = set()
        if (isinstance(goal, tuple) and goal
                and goal[0] not in _NON_BINDING):
            _variables(goal, bound)
        binds.append(bound)
    out = []
    for index, goal in enumerate(body):
        called = set()
        _collect_body_predicates([goal], called)
        tested = None
        inner = goal
        if isinstance(goal, tuple) and goal and goal[0] == 'not' \
                and len(goal) == 2:
            inner = goal[1]
        name = head_predicate(inner)
        if len(body) > 1 and name and name not in (
                'true', 'does', 'distinct', 'or', 'and', 'not', 'next',
                'init') and _known_atom(inner) is None:
            elsewhere = set()
            for other, bound in enumerate(binds):
                if other != index:
                    elsewhere |= bound
            if _variables(inner, set()) <= elsewhere:
                tested = name
        out.append((index, tested, called))
    return out


def sound_guards(guards, tested_at, form_of, copies=None):
    """`guards` without those that cannot be lifted together: in
    `r(X) :- a(X) & b(X)` each of a and b is a test, since the other binds
    X, but dropping both leaves the fact `r(X)`. A statement must keep a
    condition, and what binds a variable of its head or of its other
    conditions; if not, none of the guards tested in it is one, nor is a
    copy of such a guard (`copies`: {helper: one name for it and its
    copies})."""
    guards, copies = set(guards), copies or {}
    while True:
        dropped = collections.defaultdict(set)
        for name in guards:
            for clause_id, index in tested_at[name]:
                dropped[clause_id].add(index)
        unsound = set()
        for clause_id, out in dropped.items():
            form = form_of(clause_id)
            kept, bound, lost = [], set(), set()
            for index, goal in enumerate(_body(form)):
                if index not in out:
                    kept.append(goal)
                if (isinstance(goal, tuple) and goal
                        and goal[0] not in _NON_BINDING):
                    _variables(goal, lost if index in out else bound)
            needed = _variables((form[1],) + tuple(kept), set())
            if not kept or needed & (lost - bound):
                unsound.add(clause_id)
        bad = {name for name in guards
               if any(c in unsound for c, _i in tested_at[name])}
        if not bad:
            return guards
        bad = {copies.get(name, name) for name in bad}
        guards = {name for name in guards if copies.get(name, name) not in bad}


def assign_ownership(rules, clause_graph):
    """Split each rule into what it OWNS, what it GUARDS, and what it
    DEPENDS ON (#313).

    R_i = (C_i, D_i):

      owned        C_i  the rule's statements that nothing outside the
                        rule needs. An ablation DELETES them.
      guards            predicates the rule defines that exactly one other
                        unit (a rule, or a statement in no rule) consults
                        only as a TEST, never to bind a variable. An
                        ablation RELAXES them: drops the test at its call
                        sites, which lifts the restriction. Deleting a
                        guard's definition would do the opposite -- in
                        GDL an undefined relation is false, so the
                        restriction would become total
                        (the benchmarks' reference relaxations make the
                        same point).
      protected         statements in the community that something outside
                        it needs for anything else: a generator, or a
                        helper several other rules call. KEPT.
      dependencies D_i  everything else the rule's behaviour needs: the
                        protected statements, its shared members and the
                        helpers it calls that live elsewhere.

    WHY. A community is a statistical judgement about which statements
    belong together; a call is a fact. A helper can sit in the bishop's
    community and still be called by the queen's movement, and deleting
    the bishop's community then disables the queen as well -- the
    intervention would not isolate anything. Measured on Royal Chess
    before this split: 285 clustered statements were helpers called from
    outside their own rule (`rook_step`, `sweep_path`, `enemy_can_reach`,
    `can_capture_to` among them).

    A CONSTRAINT SEVERAL RULES CONSULT IS KEPT, deliberately: it cannot
    be told apart, structurally, from shared vocabulary such as an
    `empty` test every move rule makes, and relaxing that everywhere is
    the collateral damage this exists to prevent. Ablating its owner then
    leaves it in force, which the report shows as protected statements.

    STRUCTURAL ONLY: head kinds, body literals and variable binding. No
    name, no label, nothing about any one game.
    """
    nodes = clause_graph.nodes
    sites = {n.node_id: _test_sites(n.raw) for n in nodes}
    helpers_named = collections.defaultdict(set)
    for node in nodes:
        if node.head_kind in HELPER_KINDS:
            name = _head_name(node.raw)
            if name:
                helpers_named[name].add(node.node_id)
    unit = {}
    for rule in rules:
        for clause_id in rule.clause_ids:
            unit.setdefault(clause_id, rule.rule_id)

    def calls(node_id, skip=frozenset()):
        out = set()
        for _index, _tested, called in sites[node_id]:
            for name in called:
                if name not in skip:
                    out |= helpers_named.get(name, set())
        return out

    def closure(start, skip_outside=frozenset(), inside=frozenset()):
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

    everything = [n.node_id for n in nodes]
    for rule in rules:
        mine = rule.clause_ids
        outside = [c for c in everything if c not in mine]
        defined_here = {name for name, ids in helpers_named.items()
                        if ids and ids <= mine}
        # Every outside use of a predicate defined only here: a test
        # site, or a use that is not one.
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
        for name, where in tested_at.items():
            units = {unit.get(c, 'clause:' + c) for c, _i in where}
            if name not in used_otherwise and len(units) == 1:
                guards.add(name)
        guards = sound_guards(guards, tested_at,
                              lambda c: clause_graph.by_id[c].raw)
        relaxations = collections.defaultdict(set)
        for name in guards:
            for clause_id, index in tested_at[name]:
                relaxations[clause_id].add(index)

        called_from_outside = closure(outside, skip_outside=guards)
        rule.protected_clause_ids = mine & called_from_outside
        rule.owned_clause_ids = mine - rule.protected_clause_ids
        rule.guard_predicates = tuple(sorted(guards))
        rule.relaxations = {c: frozenset(i)
                            for c, i in sorted(relaxations.items())}
        rule.dependency_clause_ids = (
            (rule.shared_clause_ids | rule.protected_clause_ids
             | closure(mine)) - rule.owned_clause_ids)
    return rules


def _generic_service(g, communities, generic_ids):
    """Attach each held-out generic clause to the rules it serves.

    A generic board-update clause belongs to every rule whose clauses it
    is connected to — it is shared machinery, so it appears in several
    rules rather than being awarded to one.
    """
    owner = {}
    for idx, comm in enumerate(communities):
        for node in comm:
            owner[node] = idx

    served = collections.defaultdict(set)
    for node in sorted(generic_ids):
        if node not in g:
            continue
        touched = {owner[other] for _, other in g.edges(node)
                   if other in owner}
        for idx in sorted(touched):
            served[idx].add(node)
    return served


def summarize(rules):
    return [r.describe() for r in rules]
