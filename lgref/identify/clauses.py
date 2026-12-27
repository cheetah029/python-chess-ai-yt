"""Normalise GDL clauses into typed nodes for the dependency graph.

Phase 1 step one (issue #187): formal clauses -> rules. A *formal clause*
is one statement in a GDL file; a *rule* is a gameplay provision
implemented by one or more of them.

GAME-INDEPENDENCE IS A REQUIREMENT, NOT A NICETY

LGREF is a framework for evaluating rules in ANY GDL game. Royal Chess is
the case study, not the subject. So nothing in this module may name a
Royal Chess concept: no list of piece types, no list of action names, no
knowledge that `queen_form` or `boulder_cooldown` exist.

Everything game-specific is DERIVED from the description being analysed:

  action names        from the action terms of `legal(P, X(...))`
  action subjects     constants in an action term's discriminator slot
                      (Royal Chess puts piece names there; another game
                      might put card suits or unit classes)
  fluents             from `true(X(...))` and `next(X(...))`
  terminal predicates from `terminal` and `goal`, which ARE universal
                      GDL keywords, plus whatever feeds them transitively

The GDL keywords (`<=`, `true`, `next`, `does`, `init`, `legal`, `goal`,
`terminal`, `role`, `distinct`, `not`, `or`, `and`) are the only fixed
vocabulary, and they are fixed by the GDL specification rather than by
this game.

DIALECTS (issue #280). GDL-II's `sees` and `random` are read as the
ordinary relation and role they look like, exactly as before #280: a
`sees` rule is a derived predicate here. GDL-III's `knows` is different
and cannot be: it is a KEYWORD whose argument is a reified atom, so
`knows(C, isMuddy(C))` depends on `isMuddy`, not on a predicate called
`knows` that no description defines. Read as a predicate it was
undefined, and every cluster resting on it came out UNDETERMINED when
it is the most state-dependent thing in the game -- knowledge is a
function of the whole play history. `knowledge_read` records it.

STRUCTURAL FACTS THAT SHAPE NODE TYPES

1. DERIVED PREDICATES AND FLUENTS ARE DIFFERENT THINGS. `foo() :- ...`
   defines a predicate recomputed on demand; `true(foo)` reads a
   fluent carried in game state, written by `next(foo)`. A fluent
   creates a TEMPORAL edge from writer to reader; a derived predicate an
   immediate one. Conflating them was a real defect in this project's
   GDL (#177 B4) and would mistype that cluster regardless.

2. SOME DESCRIPTIONS CONTAIN MECHANICALLY DERIVED PREDICATE VARIANTS.
   Royal Chess's GDL has `occupied_except` alongside `occupied` — same
   body with one extra excluded square, an encoding workaround for GDL's
   inability to evaluate in a hypothetical state. Treating such a variant
   as a separate concept doubles the apparent size of the rule using it.

   Rather than hardcoding that suffix, variants are DETECTED from
   structure alone (#320): a predicate whose statements become another's
   once its extra arguments are dropped is an alias of it. No name is
   read, so a game renamed throughout gives the same aliases. The
   detection reports what it found so the decision is auditable rather
   than silent.

Nothing here reasons about strategic function. Clauses are tagged by what
they DO, never by what that behaviour might be FOR — grouping by function
would require knowing a rule's function before finding its boundaries,
and Phase 2 infers function FROM those boundaries.
"""

import collections


# GDL's own reserved vocabulary. Fixed by the GDL specification, not by
# any particular game, so hardcoding these is not a game assumption.
CONTROL_FORMS = frozenset({
    '<=', 'not', 'or', 'and', 'distinct', 'true', 'next', 'does', 'init',
    'base', 'input',
})

#: GDL-III's one keyword: `knows(R, P)` and `knows(P)`.
KNOWS = 'knows'


def _known_atom(goal):
    """The reified atom of a `knows` goal, or None if it is not one."""
    if goal[0] != KNOWS or len(goal) not in (2, 3):
        return None
    return goal[-1]


# Keywords every GDL description must define. `terminal` and `goal` mark
# the ending condition in ANY game; `lost`, by contrast, is a Royal Chess
# predicate and is discovered transitively rather than named here.
ROLE_FORMS = frozenset({'role', 'legal', 'goal', 'terminal', 'init', 'next'})
UNIVERSAL_TERMINAL_FORMS = frozenset({'terminal', 'goal'})


def canonical_predicate(name, aliases=None):
    """Map a predicate onto its canonical form via a detected alias map.

    `aliases` comes from `detect_predicate_aliases`, which finds
    mechanically derived variants structurally rather than by matching a
    hardcoded suffix. With no alias map the name is returned unchanged,
    so a description without such variants is unaffected.
    """
    if not aliases:
        return name
    seen = set()
    while name in aliases and name not in seen:
        seen.add(name)
        name = aliases[name]
    return name


def detect_predicate_aliases(forms):
    """Find predicates that are mechanically derived variants of others.

    A VARIANT V of a base B takes more arguments than B, and dropping
    those extra arguments turns V's statements into B's statements. Royal
    Chess's `occupied_except(F, R, XF, XR)` is `occupied(F, R)` with an
    excluded square threaded through -- an encoding workaround for GDL's
    inability to evaluate a body in a hypothetical state -- and treating
    it as a separate concept doubles the apparent size of the rule using
    it.

    THE TEST READS STRUCTURE ONLY, NEVER A NAME (#320). It used to require
    that V's name extend B's, so an opaque renaming of the game (every
    name replaced by a code) hid all five Royal Chess variants and
    changed the rules found. Now, for a choice of which of V's argument
    positions are the extra ones:

      1. every extra position in every head of V holds a variable;
      2. in each statement of V, calls to V itself and to variants
         already found are mapped to their bases with the extra
         arguments removed, and any literal that still mentions an extra
         variable is dropped -- it is the condition on the threaded
         argument, `distinct(F, XF)` -- provided it mentions only the
         head's variables. A condition reaching into the body, as in
         `enemy_at(MOVER, F, R) :- true(cell(F, R, OTHER, P)) &
         opponent(MOVER, OTHER)`, changes what the statement means:
         `enemy_at` is not `occupied` with an argument threaded through;
      3. what is left is, up to renaming variables, one of B's
         statements, and every statement of B is matched by one of V's.

    Variants found feed later checks (`empty_except` calls
    `occupied_except`), so the search runs to a fixpoint. Facts are not
    considered: a variant is about threading an argument through rules.

    Both directions of 3 matter. Matching V into B alone would let a
    predicate that covers one case of B pass as B; B into V alone would
    accept a V that adds unrelated cases.

    Returns {variant: base}.
    """
    import itertools

    clauses = collections.OrderedDict()
    for form in forms:
        if not (isinstance(form, tuple) and len(form) > 2
                and form[0] == '<='):
            continue
        head = form[1]
        pred = head_predicate(head)
        if not pred or pred in CONTROL_FORMS or pred in ROLE_FORMS:
            continue
        args = tuple(head[1:]) if isinstance(head, tuple) else ()
        clauses.setdefault(pred, []).append((args, tuple(form[2:])))
    arity = {}
    for pred, cs in list(clauses.items()):
        sizes = {len(a) for a, _b in cs}
        if len(sizes) != 1:
            del clauses[pred]      # one predicate, several arities: skip
        else:
            arity[pred] = sizes.pop()

    canon_base = {p: {_canonical_clause(a, b) for a, b in cs}
                  for p, cs in clauses.items()}

    from lgref.identify import v23_order
    if v23_order.active():            # V2.3 final amendment (#653)
        return _aliases_unambiguous(clauses, arity)
    found = {}        # variant -> (base, extra positions)
    changed = True
    while changed:
        changed = False
        for variant in clauses:
            if variant in found:
                continue
            for base in clauses:
                if base == variant or base in found and \
                        found[base][0] == variant:
                    continue
                extra_n = arity[variant] - arity[base]
                if extra_n <= 0:
                    continue
                for extra in itertools.combinations(
                        range(arity[variant]), extra_n):
                    trial = dict(found)
                    trial[variant] = (base, extra)
                    if _is_variant(clauses[variant], extra,
                                   canon_base[base], trial):
                        found[variant] = (base, extra)
                        changed = True
                        break
                if variant in found:
                    break
    return {v: b for v, (b, _e) in found.items()}


def _aliases_unambiguous(clauses, arity):
    """V2.3 final amendment (#653): `detect_predicate_aliases` without a pick. A variant that fits two or
    more BASES in one pass gets no base (instead of the first in file order), and keeps none for the rest
    of the search. One that fits a single base with several sets of argument positions keeps that base:
    which base it varies is not in doubt. Later relations built on it are tried with each of its fits.
    Every relation of a pass is judged by the variants found in the passes before it, so the relations'
    order plays no part. The mutual-variant guard is unchanged. A relation that is only another name for one
    condition (`_only_a_name`) is no base and no variant: nothing varies a name. The order in which a relation lists
    its arguments plays no part either: only the extra ones are chosen, and what is left is compared through
    `v23_order.ArgumentOrders`."""
    import itertools

    from lgref.identify import v23_order
    clauses = {name: rules for name, rules in clauses.items() if not _only_a_name(rules)}
    write = v23_order.ArgumentOrders([('<=', (name,) + args) + body for name, rules in clauses.items()
                                      for args, body in rules], clauses.__contains__)
    bases = {name: _written(rules, {}, write, name) for name, rules in clauses.items()}
    looks = {name: _look(rules, name) for name, rules in bases.items()}
    told = {name: [_calls_in(body, {}) for _args, body in rules] for name, rules in clauses.items()}
    found, dead = {}, set()               # variant -> (base, [_Kept, ...]): its arguments, as the base orders them
    changed = True
    while changed:
        changed, new = False, {}
        for variant in clauses:
            if variant in found or variant in dead:
                continue
            called = set()
            for _args, body in clauses[variant]:
                _names_in(body, called)
            open_ = sorted(n for n in called if n in found)
            fits = {}
            for base in clauses:
                if base == variant or base in found and found[base][0] == variant:
                    continue
                if arity[variant] <= arity[base] or len(clauses[variant]) < len(bases[base]):
                    continue
                calls = [(n, found[n][0]) for n in open_] + [(variant, base)]
                as_base = {(n, arity[n]): (b, arity[b]) for n, b in calls}
                said = [_calls_in(body, as_base) for _args, body in clauses[variant]]
                if not all(any(not b - v for b in told[base]) for v in said) or \
                        not all(any(not b - v for v in said) for b in told[base]):
                    continue                    # dropping conditions cannot make one of the other
                for places in itertools.combinations(range(arity[variant]), arity[base]):
                    fitting = [[kept for kept in found[n][1] if _calls_left(
                        clauses[variant], places, n, _Kept(kept, arity[n]), told[base], as_base[n, arity[n]],
                        [m for m in as_base if as_base[m] == as_base[n, arity[n]]])]
                        for n in open_]
                    for pick in itertools.product(*fitting):
                        known = {n: (found[n][0], kept) for n, kept in zip(open_, pick)}
                        kept = _fit(clauses[variant], variant, _Kept(places, arity[variant]), known, bases[base], base,
                                    looks[base], write)
                        if kept is not None:
                            fits.setdefault(base, []).append(kept)
                            break
            if len(fits) > 1:
                dead.add(variant)
            elif fits:
                new[variant] = next(iter(fits.items()))
                changed = True
        found.update(new)
    return {v: b for v, (b, _e) in found.items()}


class _Kept(tuple):
    """The positions of a variant's arguments that its base has too, and `of`, the number of its arguments. The others
    are extra. A term with another number of arguments is not a call of it, but a move or a fact of the same name."""

    def __new__(cls, places, of):
        self = super(_Kept, cls).__new__(cls, places)
        self.of = of
        return self


#: What a relation under comparison is called in its own rules, so that calls of itself can be told from others.
_BASE, _VARIANT = 'r:base', 'r:variant'


def _written(rules, mapping, write, base, name=_BASE):
    """`rules` with the calls in `mapping` stripped, those of `base` called `name`, all others with their arguments
    in the order of `write`; each rule once."""
    from lgref.identify import v23_order
    out, whole = {}, _Kept(range(len(rules[0][0])), len(rules[0][0]))
    for args, body in rules:
        body = tuple(write.compare(_strip_variants(g, dict(mapping, **{base: (name, whole)})), (_BASE, _VARIANT))
                     for g in body)
        out.setdefault(v23_order.canonical_body(args, body), (args, body))
    return list(out.values())


def _calls_in(term, called, out=None):
    """How often each (name, number of arguments) stands in `term`, with those in `called` as given there."""
    out = collections.Counter() if out is None else out
    if isinstance(term, tuple) and term:
        if isinstance(term[0], str) and not is_variable(term[0]):
            out[called.get((term[0], len(term) - 1), (term[0], len(term) - 1))] += 1
        for x in term if isinstance(term[0], tuple) else term[1:]:
            _calls_in(x, called, out)
    return out


def _calls_left(rules, places, name, kept, base, as_base, same):
    """Whether as many calls of the near-copy `name` can be left as `base` has of `as_base`, if the arguments not in
    `places` go: a call goes if it still names one of them without its own extra arguments. Fewer are enough if the rule
    has other calls that count as `as_base` or stand inside another condition."""
    for args, body in rules:
        extra, count, seen = {args[i] for i in set(range(len(args))) - set(places)}, 0, 0
        for goal in body:
            goal = goal[1] if isinstance(goal, tuple) and goal[0] == 'not' else goal
            if isinstance(goal, tuple) and goal[0] == name and len(goal) - 1 == kept.of:
                seen += 1
                count += not _mentions(tuple(goal[1:][i] for i in kept), extra)
        others = seen != _calls_in(body, dict.fromkeys(same, as_base))[as_base]
        if not any(b[as_base] >= count if others else b[as_base] == count for b in base):
            return False
    return True


def _look(rules, base):
    """What the rules look like whatever the order of arguments: the names their conditions use, rule by rule."""
    def names(term):
        if not isinstance(term, tuple) or not term:
            return []
        name = _BASE if term[0] == _VARIANT else term[0]
        name = name if isinstance(name, str) and not is_variable(name) else '?'
        return [name] + [n for x in term[1:] for n in names(x)]
    return {tuple(sorted(n for g in body for n in names(g))) for _args, body in rules}


def _fit(rules, variant, places, known, base_rules, base, look, write):
    """The `_Kept` under which `variant` without the arguments that are not in `places` says what `base` says, or
    None: the same positions, in the base's order."""
    from lgref.identify import v23_order
    kept_rules = []
    for args, body in rules:
        extra = {args[i] for i in set(range(len(args))) - set(places)}
        kept_args = tuple(args[i] for i in places)
        if not all(isinstance(v, str) and is_variable(v) for v in extra) or _mentions(kept_args, extra):
            return None
        head_vars = set()
        _variables_in(args, head_vars)
        stripped = []
        for goal in (_strip_variants(g, dict(known, **{variant: (_VARIANT, places)})) for g in body):
            if not _mentions(goal, extra):
                stripped.append(goal)
                continue
            # as in `_is_variant`: a condition that reaches into the body changes what the statement means
            mentioned = set()
            _variables_in(goal, mentioned)
            if not mentioned <= head_vars:
                return None
        if not stripped:
            return None
        kept_rules.append((kept_args, tuple(stripped)))
    kept_rules = _written(kept_rules, {}, write, base)
    if len(kept_rules) != len(base_rules) or _look(kept_rules, base) != look:
        return None
    both = v23_order.ArgumentOrders([('<=', (name,) + args) + body for name, group in (
        (_BASE, base_rules), (_VARIANT, kept_rules)) for args, body in group])
    of_base, of_variant = (_BASE, len(places)), (_VARIANT, len(places))
    if not both.same(of_base, of_variant):
        return None
    out = [None] * len(places)
    for i, k in zip(both.order(of_base), both.order(of_variant)):
        out[i] = places[k]
    return _Kept(out, places.of)


def _only_a_name(rules):
    """A relation with one rule, whose body is one condition over the same variables, without constants, such as
    `free(X, Y) :- open(X, Y)`."""
    if len(rules) != 1 or len(rules[0][1]) != 1:
        return False
    (args, (goal,)) = rules[0]
    if not isinstance(goal, tuple) or goal[0] in ('not', 'or', 'and', 'distinct', 'knows'):
        return False
    said = goal[1:]
    if goal[0] in ('true', 'does', 'legal') and isinstance(goal[-1], tuple):
        said = goal[1:-1] + goal[-1][1:]
    names = [a for a in args if isinstance(a, str) and is_variable(a)]
    return len(names) == len(args) == len(set(args)) == len(said) and set(said) == set(args)


def _names_in(term, out):
    if isinstance(term, tuple):
        for t in term:
            _names_in(t, out)
    elif isinstance(term, str):
        out.add(term)


def _strip_variants(term, mapping):
    """`term` with every call to a known variant replaced by its base and
    the variant's extra arguments removed: `mapping` gives the base and the extra positions, or a
    `_Kept`."""
    if not isinstance(term, tuple) or not term:
        return term
    name = term[0]
    if isinstance(name, str) and name in mapping:
        base, extra = mapping[name]
        if isinstance(extra, _Kept) and extra.of != len(term) - 1:
            return (name,) + tuple(_strip_variants(a, mapping) for a in term[1:])
        kept = ([term[1:][i] for i in extra] if isinstance(extra, _Kept)
                else [a for i, a in enumerate(term[1:]) if i not in extra])
        return (base,) + tuple(_strip_variants(a, mapping) for a in kept)
    return tuple(_strip_variants(a, mapping) for a in term)


def _variables_in(term, out):
    if isinstance(term, tuple):
        for t in term:
            _variables_in(t, out)
    elif is_variable(term):
        out.add(term)


def _mentions(term, names):
    if isinstance(term, tuple):
        return any(_mentions(t, names) for t in term)
    return term in names


def _is_variant(variant_clauses, extra, base_canon, mapping):
    matched = set()
    for args, body in variant_clauses:
        extra_vars = {args[i] for i in extra}
        if not all(is_variable(v) for v in extra_vars):
            return False
        kept_args = tuple(a for i, a in enumerate(args) if i not in extra)
        if _mentions(kept_args, extra_vars):
            return False
        head_vars = set()
        _variables_in(args, head_vars)
        stripped = []
        for goal in (_strip_variants(g, mapping) for g in body):
            if not _mentions(goal, extra_vars):
                stripped.append(goal)
                continue
            # A dropped condition may relate the threaded argument only
            # to the HEAD's arguments (`distinct(F, XF)`: not the
            # excluded square). One that reaches into the body
            # (`opponent(MOVER, OTHER)`: the piece found there is an
            # enemy's) changes what the statement means, so the
            # predicate is a different concept, not a variant.
            mentioned = set()
            _variables_in(goal, mentioned)
            if not mentioned <= head_vars:
                return False
        stripped = tuple(stripped)
        if not stripped:
            return False
        canon = _canonical_clause(kept_args, stripped)
        if canon not in base_canon:
            return False
        matched.add(canon)
    return matched == base_canon


def _canonical_clause(args, body):
    """A statement up to variable renaming: variables numbered by first
    appearance in the head, then in the body taken in a fixed order that
    does not depend on the variables' own names."""
    from lgref.identify import v23_order
    if v23_order.active():            # V2.3 final amendment (#653): exact, also for literals of one shape
        return v23_order.canonical_body(tuple(args), tuple(body))
    def shape(term):
        if isinstance(term, tuple):
            return tuple(shape(t) for t in term)
        return '?' if is_variable(term) else term

    names = {}

    def number(term):
        if isinstance(term, tuple):
            return tuple(number(t) for t in term)
        if is_variable(term):
            if term not in names:
                names[term] = '?v%d' % len(names)
            return names[term]
        return term

    head = number(tuple(args))
    ordered = sorted(body, key=lambda g: repr(shape(g)))
    return head, tuple(sorted(repr(number(g)) for g in ordered))


def _order_free():
    from lgref.identify import v23_order
    return v23_order.active()


def _collect_body_predicates(goals, out):
    """Predicate names a body calls, ignoring GDL control forms."""
    for goal in goals:
        if not isinstance(goal, tuple) or not goal:
            continue
        name = goal[0]
        if name in ('not', 'or', 'and'):
            _collect_body_predicates(list(goal[1:]), out)
        elif name in ('true', 'next', 'init'):
            if len(goal) > 1 and isinstance(goal[1], tuple) and not _order_free():
                out.add(goal[1][0])     # a fluent name (old bug #11: kept out in the amendment)
        elif name in ('does',):
            continue
        elif name == 'distinct':
            continue
        elif _known_atom(goal) is not None:
            atom = head_predicate(_known_atom(goal))
            if atom:
                out.add(atom)
        else:
            out.add(name)


def is_variable(term):
    return isinstance(term, str) and term.startswith('?')


def head_predicate(term):
    """Predicate name of a head or goal term, or None."""
    if isinstance(term, tuple) and term:
        return term[0] if isinstance(term[0], str) else None
    if isinstance(term, str):
        return term
    return None


def _unnamed(term):
    """V2.3 final amendment (#653), an old bug: a term that is only a variable, as F in `next(F)` or M
    in `does(R, M)`, has no name of its own; its spelling was read as one."""
    return _order_free() and isinstance(term, str) and is_variable(term)


def _named(term):
    return None if _unnamed(term) else head_predicate(term)


class ClauseNode(object):
    """One formal clause, typed for graph construction.

    Attributes describe WHAT THE CLAUSE DOES, never what it is for:

        index               position in the source file, for stable ids
        kind                'rule' | 'fact'
        head_predicate      predicate this clause defines
        head_kind           'derived' | 'fluent_write' | 'legal' | 'fact' ...
        body_predicates     derived predicates the body calls
        fluents_read        fluents read via true(X(...))
        fluents_written     fluents written via next(X(...))
        actions_read        actions inspected via does(P, X(...))
        knowledge_read      atoms whose KNOWLEDGE is read via
                            knows(R, X(...)) or knows(X(...)) (GDL-III)
        action_type         action this clause makes legal, if any
        piece_types         piece names mentioned
        negated_goals       goals appearing under (not ...)
        terminal_dependency clause participates in terminal/goal/lost
        arity               head arity
    """

    __slots__ = ('index', 'kind', 'raw', 'head_predicate', 'head_kind',
                 'body_predicates', 'fluents_read', 'fluents_written',
                 'actions_read', 'action_type', 'piece_types',
                 'negated_goals', 'terminal_dependency', 'arity',
                 'generic_effect', '_context', 'action_subjects',
                 'knowledge_read')

    def __init__(self, index, form, context=None):
        context = context or Vocabulary.empty()
        self._context = context
        self.index = index
        self.raw = form
        self.kind = 'rule' if (isinstance(form, tuple) and form
                               and form[0] == '<=') else 'fact'
        head = form[1] if self.kind == 'rule' else form
        body = list(form[2:]) if self.kind == 'rule' else []

        self.body_predicates = set()
        self.fluents_read = set()
        self.fluents_written = set()
        self.actions_read = set()
        self.knowledge_read = set()
        self.piece_types = set()
        self.action_subjects = set()
        self.negated_goals = set()
        self.action_type = None
        self.generic_effect = False

        self._classify_head(head)
        for goal in body:
            self._walk_goal(goal, negated=False)
        self._collect_pieces(form)
        self.terminal_dependency = self._is_terminal_related()

    # ---- head ------------------------------------------------------------

    def _classify_head(self, head):
        pred = head_predicate(head)
        self.arity = (len(head) - 1) if isinstance(head, tuple) else 0

        if pred == 'next' and isinstance(head, tuple) and len(head) > 1:
            inner = head[1]
            name = canonical_predicate(_named(inner) or 'next',
                                       self._context.aliases)
            # V2.3 final amendment: a fluent's writers are named in their own namespace, so a
            # relation that shares the fluent's name is not merged with them (a name dependence)
            self.head_predicate = ('fluent:' + name) if _order_free() else name
            self.head_kind = 'fluent_write'
            if not _unnamed(inner):
                self.fluents_written.add(name)
            return
        if pred == 'init' and isinstance(head, tuple) and len(head) > 1:
            name = canonical_predicate(_named(head[1]) or 'init',
                                       self._context.aliases)
            self.head_predicate = ('fluent:' + name) if _order_free() else name
            self.head_kind = 'fluent_init'
            if not _unnamed(head[1]):
                self.fluents_written.add(name)
            return
        if pred == 'legal' and isinstance(head, tuple) and len(head) > 2:
            self.head_predicate = 'legal'
            self.head_kind = 'legal'
            action = head[2]
            action_name = _named(action)
            # Any action name the description uses. Royal Chess happens
            # to use move/transform/manipulate; another game will use
            # something else entirely, and that is not this module's
            # business.
            if action_name:
                self.action_type = action_name
                # The discriminator slot: a CONSTANT there names the
                # action's subject (a piece in Royal Chess, a unit or
                # card elsewhere). A variable means the clause is generic
                # over subjects. WHICH argument that is, is discovered
                # from the description (#314), never assumed.
                for position in self._context.subject_positions(action):
                    term = action[position]
                    if isinstance(term, str) and not is_variable(term):
                        self.action_subjects.add(term)
            return
        if pred in ('terminal', 'goal', 'role'):
            self.head_predicate = pred
            self.head_kind = pred
            return

        self.head_predicate = (
            canonical_predicate(pred, self._context.aliases)
            if pred else None)
        self.head_kind = 'derived' if self.kind == 'rule' else 'fact'

    # ---- body ------------------------------------------------------------

    def _walk_goal(self, goal, negated):
        if not isinstance(goal, tuple) or not goal:
            return
        name = goal[0]

        if name == 'not':
            for sub in goal[1:]:
                self._walk_goal(sub, negated=True)
            return
        if name in ('or', 'and'):
            for sub in goal[1:]:
                self._walk_goal(sub, negated)
            return
        if name == 'true' and len(goal) > 1:
            fluent = canonical_predicate(
                _named(goal[1]) or '', self._context.aliases)
            if fluent:
                self.fluents_read.add(fluent)
                if negated:
                    self.negated_goals.add(fluent)
            return
        if name == 'does' and len(goal) > 2:
            action = goal[2]
            action_name = _named(action)
            if action_name:
                self.actions_read.add(action_name)
            # A `does` term whose discriminator slot holds a VARIABLE
            # applies to every value of it. `does(M, move(PIECE, ...))`
            # is the board-update machinery every piece's move rule
            # relies on; `does(M, move(knight, ...))` would be specific
            # to knights.
            #
            # This matters for clustering, not for legality: such a
            # clause is SHARED infrastructure, and letting it sit inside
            # one cluster merges every rule that produces the action.
            # Measured before this was recognised: a single community of
            # 88-91 clauses survived every resolution setting, spanning
            # five unrelated action types, anchored on these clauses
            # (weighted degree 262 against a median of 21).
            if self._context.fixes_no_subject(action):
                self.generic_effect = True
            return
        if name == 'distinct':
            return
        if _known_atom(goal) is not None:
            # GDL-III. The atom is a DEPENDENCY -- knowing isMuddy(C)
            # needs isMuddy's definition -- so it joins body_predicates
            # and the predicate edges follow. It is not added to
            # negated_goals: not knowing P is not believing not-P.
            atom = _known_atom(goal)
            known = canonical_predicate(head_predicate(atom) or '',
                                        self._context.aliases)
            if known:
                self.knowledge_read.add(known)
                self.body_predicates.add(known)
            if isinstance(atom, tuple):
                for sub in atom[1:]:
                    if isinstance(sub, tuple):
                        self._walk_goal(sub, negated)
            return

        canonical = canonical_predicate(name, self._context.aliases)
        self.body_predicates.add(canonical)
        if negated:
            self.negated_goals.add(canonical)
        for sub in goal[1:]:
            if isinstance(sub, tuple):
                self._walk_goal(sub, negated)

    # ---- tagging ---------------------------------------------------------

    def _collect_pieces(self, form):
        """Tag the clause with the action subjects it mentions.

        `piece_types` keeps its name for continuity but holds whatever
        constants the description uses as action discriminators —
        discovered from the game, never a hardcoded list. In Royal Chess
        these are piece names; in another game they might be unit
        classes or card suits.
        """
        subjects = self._context.action_subjects
        if not subjects:
            return

        def walk(term):
            if isinstance(term, str):
                if term in subjects:
                    self.piece_types.add(term)
            elif isinstance(term, tuple):
                for child in term:
                    walk(child)
        walk(form)

    def _is_terminal_related(self):
        """Does this clause feed the ending condition?

        `terminal` and `goal` are universal GDL keywords. Everything else
        is discovered: a predicate reaching them transitively is terminal
        too. Royal Chess's `lost` qualifies that way rather than by being
        named here.
        """
        terminal_preds = self._context.terminal_predicates
        if self.head_kind in UNIVERSAL_TERMINAL_FORMS:
            return True
        if self.head_predicate in terminal_preds:
            return True
        return bool(terminal_preds & self.body_predicates)

    # ---- identity --------------------------------------------------------

    @property
    def node_id(self):
        """Stable id: predicate plus source index.

        The index is included because a predicate is defined by several
        clauses (the disjunction), and those clauses can belong to
        different rules — `legal` alone covers every piece's moves.
        """
        return '{}#{}'.format(self.head_predicate or '?', self.index)

    def __repr__(self):
        return '<ClauseNode {} kind={} pieces={}>'.format(
            self.node_id, self.head_kind, sorted(self.piece_types) or '-')


def discover_subject_slots(actions):
    """Which argument of each action names its SUBJECT (#314).

    `actions` are the action terms of the description's `legal` heads.
    Returns ({name: {arity: frozenset(positions)}}, subject constants).

    NOTHING IS ASSUMED ABOUT ARGUMENT ORDER. Royal Chess writes
    `move(knight, FF, FR, TF, TR)`; an equivalent description could write
    `move(FF, FR, TF, TR, knight)`, and the analysis must not change. So
    the slot is read off the constants the description actually puts in
    its legal heads:

      1. For each action name, collect the constants at every
         (arity, position) of its legal heads.
      2. Positions that share a constant hold the same KIND of thing --
         the 4- and 5-argument `move` forms both carry `boulder` -- so
         they are joined into one class.
      3. The subject slot is the class with the most distinct constants,
         and it needs at least TWO: one constant is a fixed tag
         (`transform(?, ?, base)`), not a choice among subjects. A tie
         between classes is ambiguous and yields no slot rather than a
         guess.

    Every description in the repository gets the slot the earlier
    first-argument rule gave it, so nothing measured before changes; what
    changes is that the answer no longer depends on where the subject
    happens to be written.

    V2.3's final amendment (#653) asks for `v23_order.SUBJECT_FLOOR` distinct
    constants instead of two.
    """
    from lgref.identify import v23_order
    floor = v23_order.SUBJECT_FLOOR if v23_order.active() else 2
    seen = collections.defaultdict(
        lambda: collections.defaultdict(set))
    for action in actions:
        if not (isinstance(action, tuple) and len(action) > 1):
            continue
        for position, term in enumerate(action[1:], start=1):
            if isinstance(term, str) and not is_variable(term):
                seen[action[0]][(len(action) - 1, position)].add(term)

    slots, subjects = {}, set()
    for name in sorted(seen):
        places = seen[name]
        parent = {place: place for place in places}

        def find(place):
            while parent[place] != place:
                parent[place] = parent[parent[place]]
                place = parent[place]
            return place

        owner = {}
        for place in sorted(places):
            for constant in sorted(places[place]):
                if constant in owner:
                    parent[find(place)] = find(owner[constant])
                else:
                    owner[constant] = place
        classes = collections.defaultdict(set)
        for place in places:
            classes[find(place)].add(place)
        sized = sorted(
            (len(set().union(*(places[p] for p in members))),
             tuple(sorted(members)))
            for members in classes.values())
        best_size, best = sized[-1]
        if best_size < floor or (len(sized) > 1
                             and sized[-2][0] == best_size):
            continue
        by_arity = collections.defaultdict(set)
        for arity, position in best:
            by_arity[arity].add(position)
            subjects |= places[(arity, position)]
        slots[name] = {arity: frozenset(p)
                       for arity, p in by_arity.items()}
    return slots, subjects


class Vocabulary(object):
    """Game vocabulary DERIVED from one GDL description.

    Every game-specific name LGREF uses comes from here, discovered by
    reading the description, so the same code analyses a different game
    without edits. Only GDL's own reserved words are fixed.
    """

    __slots__ = ('aliases', 'action_names', 'action_subjects',
                 'terminal_predicates', 'subject_slots')

    def __init__(self, aliases, action_names, action_subjects,
                 terminal_predicates, subject_slots=None):
        self.aliases = aliases
        self.action_names = action_names
        self.action_subjects = action_subjects
        self.terminal_predicates = terminal_predicates
        #: {action name: {arity: frozenset of argument positions}} -- the
        #: subject slot of each form of each action, discovered by
        #: `discover_subject_slots`. Absent means the action has none.
        self.subject_slots = subject_slots or {}

    @classmethod
    def empty(cls):
        return cls({}, frozenset(), frozenset(), frozenset())

    def subject_positions(self, action):
        """The argument positions of `action` that name its subject."""
        if not (isinstance(action, tuple) and len(action) > 1):
            return ()
        slots = self.subject_slots.get(action[0], {})
        return tuple(sorted(slots.get(len(action) - 1, ())))

    def fixes_no_subject(self, action):
        """Does this action term apply to EVERY subject?

        With a subject slot: when a variable fills it. Without one: when
        no argument is a constant at all -- the term names no particular
        anything. Neither reading depends on where the arguments sit, so
        reordering them changes nothing (#314). On every description in
        the repository this reproduces the earlier first-argument test
        exactly.
        """
        if not (isinstance(action, tuple) and len(action) > 1):
            return False
        positions = self.subject_positions(action)
        if positions:
            return any(is_variable(action[p]) for p in positions)
        return all(not (isinstance(term, str) and not is_variable(term))
                   for term in action[1:])

    @classmethod
    def derive(cls, forms):
        aliases = detect_predicate_aliases(forms)

        action_names = set()
        actions = []
        for form in forms:
            head = form[1] if (isinstance(form, tuple) and form
                               and form[0] == '<=') else form
            if not (isinstance(head, tuple) and len(head) > 2
                    and head[0] == 'legal'):
                continue
            action = head[2]
            name = head_predicate(action)
            if name:
                action_names.add(name)
                actions.append(action)
        slots, action_subjects = discover_subject_slots(actions)
        from lgref.identify import v23_order
        if v23_order.active():
            alike = v23_order.alike_values(forms, slots)
            if alike:
                slots, action_subjects = discover_subject_slots([a for a in actions if head_predicate(a) not in alike])

        terminal = cls._terminal_closure(forms, aliases)
        return cls(aliases, frozenset(action_names),
                   frozenset(action_subjects), frozenset(terminal), slots)

    @staticmethod
    def _terminal_closure(forms, aliases, depth=1):
        """Predicates reaching `terminal` or `goal` transitively.

        `terminal` and `goal` are universal GDL keywords; everything that
        feeds them is game-specific and discovered. Royal Chess's `lost`
        is found this way rather than named.
        """
        callers = {}
        for form in forms:
            if not (isinstance(form, tuple) and form and form[0] == '<='):
                continue
            pred = head_predicate(form[1])
            if not pred:
                continue
            pred = canonical_predicate(pred, aliases)
            used = set()
            _collect_body_predicates(list(form[2:]), used)
            callers.setdefault(pred, set()).update(
                canonical_predicate(u, aliases) for u in used)

        # Walk downward from the universal keywords, but only `depth`
        # hops. The ending condition's DIRECT feeders identify it; the
        # unbounded closure does not, because in a connected ruleset it
        # reaches everything.
        #
        # Measured on Royal Chess: unbounded closure marked 451 of 488
        # clauses terminal-dependent, via
        # terminal -> lost -> legal_after_tiny_filter -> legal -> ...
        # A signal true of 92% of clauses distinguishes nothing.
        #
        # Depth 1 finds `lost` (because `terminal :- lost(P)`)
        # without naming it — which is exactly the game-specific
        # discovery this replaces a hardcoded list with.
        terminal = set(UNIVERSAL_TERMINAL_FORMS)
        frontier = set(terminal)
        for _ in range(depth):
            nxt = set()
            for pred in frontier:
                for used in callers.get(pred, ()):
                    if used not in terminal:
                        terminal.add(used)
                        nxt.add(used)
            frontier = nxt
            if not frontier:
                break
        return terminal


def normalize(forms, vocabulary=None):
    """Turn parsed GDL forms into ClauseNodes, source order preserved.

    The vocabulary is derived from `forms` unless supplied, so analysing
    a different game needs no configuration.
    """
    vocabulary = vocabulary or Vocabulary.derive(forms)
    return [ClauseNode(i, form, vocabulary) for i, form in enumerate(forms)]


def load(path):
    """Parse an infix-HRF GDL file and normalise it.

    Infix HRF is this project's OFFICIAL dialect (issue #190):

        legal(P, move(boulder, FF, FR, TF, TR)) :- true(control(P)) & ...

    Prefix KIF is an outdated dialect kept only as a generated
    artifact, and LGREF does not accept it. Handing this function a
    prefix file is a mistake worth naming loudly rather than parsing
    silently, because the two dialects differ in statement count --
    prefix `(or A B)` bodies expand to one rule per branch in infix --
    so a silent fallback would change every clause count in the report
    without saying so.
    """
    from ggp.infix import parse_infix
    with open(path) as handle:
        text = handle.read()
    if '(<=' in text:
        raise ValueError(
            '{} looks like prefix KIF, which LGREF does not accept. '
            'The official dialect is infix HRF; convert with '
            'docs/gdl/build_integrated.py (issue #190).'.format(path))
    return normalize(parse_infix(text))
