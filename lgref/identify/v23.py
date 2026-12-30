"""LGREF V2.3, amendment 1: the value-flow reading (#532).

`lgref-v23-declaration.md`. V2.2 reads every feature of a statement from
the literal keywords: a transition only if its head is `next(...)`,
legality only if it is `legal(...)`, an action only through
`does(P, X(...))`. A logically equivalent description that moves those
keywords away from the statements they describe changes the grouping.

`semantic_view` gives each statement a VIEW FORM in the standard keyword
shape, derived from how values flow into the keywords, and reads the
features from it. A statement keeps its identity (`node_id`), its text
(`raw`) and its position. A statement with no view form is read exactly
as before, and with no view form anywhere the nodes are returned as
they are, so V2.3 is V2.2.

The four rules (the declaration's names):

  1  pass-through stubs   a relation EVERY occurrence of which is the
                          call of a pass-through stub with a `next`
                          (`legal`) head is a transition (legality)
                          relation; each of its rules is viewed as the
                          stub composed with it
  2  move-carrying        a relation EVERY call of which passes, at two
                          fixed positions, the role and move variables
                          of one `does` literal of the calling body is
                          viewed as reading that `does` itself
  3  transition copies    an unreachable relation with a fluent-shaped
                          argument in every rule head is viewed as a
                          transition (read, never executed)
  4  vocabulary           derived from the view forms

Only GDL keywords and call structure are read; no predicate or game name.
"""

import collections
import itertools

from lgref.identify import clauses

KEYWORD_HEADS = ('legal', 'next', 'terminal', 'goal', 'sees', 'init')
_NOT_RELATIONS = frozenset({
    'true', 'does', 'distinct', 'not', 'or', 'and', 'next', 'legal',
    'init', 'goal', 'terminal', 'role', 'sees', 'knows', 'base', 'input'})

RULES = ('stubs', 'moves', 'copies')
#: amendment 2: (a) plumbing out, (b) classes, (c) no variable actions
RULES_R2 = RULES + ('plumbing', 'classes', 'varmove')
#: amendment 3: copies set aside with their twins
RULES_R3 = RULES_R2 + ('twins',)
#: amendment 4: aliases read as their condition (full or narrow), and an
#: implied legal(R, M) beside does(R, M) not read
RULES_R4 = RULES_R3 + ('aliases', 'implied')
RULES_R4N = RULES_R3 + ('aliases_narrow', 'implied')
#: amendment 6: only aliases of a keyword read (true, does, legal), and B
RULES_R6K = RULES_R3 + ('aliases_keyword', 'implied')
KEYWORD_READS = ('true', 'does', 'legal')
#: amendment 8: Full A + P1 / P2, with B and amendment 7
RULES_C1 = RULES_R4 + ('fluentflow', 'p1')
RULES_C2 = RULES_R4 + ('fluentflow', 'p2')
RULES_C3 = RULES_R4 + ('fluentflow', 'p1', 'p2')
#: amendment 9: F1 ('connected', read by methods) and F2 ('plumb_action')
RULES_C3F = RULES_C3 + ('connected', 'plumb_action')
#: amendment 10: K, families withheld below a floor (k = 1; varied k = 2)
RULES_C3FK = RULES_C3F + ('family_floor_1',)
RULES_C3FK2 = RULES_C3F + ('family_floor_2',)
#: amendment 10c: K3t (toggle pair), K4 (lone statement apart), combinations
RULES_C3FT = RULES_C3F + ('toggle_pair',)
RULES_C3FKT = RULES_C3FK + ('toggle_pair',)
RULES_C3FK2T = RULES_C3FK2 + ('toggle_pair',)
RULES_C3F4 = RULES_C3F + ('lone_apart',)
RULES_C3F4T = RULES_C3F4 + ('toggle_pair',)
#: amendment 10f: K4 only for statements reading their action positively
RULES_C3F4P = RULES_C3F + ('lone_apart_pos',)
RULES_C3F4PT = RULES_C3F4P + ('toggle_pair',)
#: amendment 11: fish without a trade-off
RULES_C3F11A = RULES_C3F + ('no_cross_attach',)
RULES_C3F11B = RULES_C3F + ('k_own_state',)
RULES_C3F11BP = RULES_C3F + ('k_any_state',)
RULES_C3F11C = RULES_C3F + ('no_cross_attach', 'k_own_state')
# Amendment 12: 12a checked K, 12b unkeyed fragment pooling, 12c both.
RULES_C3F12A = RULES_C3F + ('k_checked',)
RULES_C3F12B = RULES_C3F + ('pool_unkeyed',)
RULES_C3F12C = RULES_C3F + ('k_checked', 'pool_unkeyed')
# Amendment 12a′: 12c with a pooled group required to own something (12d),
# or with static table entries never pooled (12e).
RULES_C3F12D = RULES_C3F + ('k_checked', 'pool_unkeyed', 'pool_owns')
RULES_C3F12E = RULES_C3F + ('k_checked', 'pool_unkeyed', 'pool_static')
# Amendment 12a″: 12f = 12d with K withholding only state changes; 12g =
# 12f in one pass (no reader check), K's floor counting positive readers.
RULES_C3F12F = RULES_C3F12D + ('k_change',)
# Amendment 12a‴: 12f with a frame statement whose enders share one group
# kept out of the pool (12i).
RULES_C3F12I = RULES_C3F12F + ('pool_frame_ender',)
# Amendment 12a⁗ (#612): 12i with a pooled component kept only if at least
# one member is tie-placed (v2.POOL_TIE_EPS).
RULES_C3F12J = RULES_C3F12I + ('pool_tie_guard',)
# Amendment 12k (#634): 12j with statements left alone in a group placed where
# their users, or the fluent they read, say they belong (lgref.identify.v23_lone).
RULES_C3F12K = RULES_C3F12J + ('lone_placement',)
#: V2.3 final amendment (#653): 12k read order-free (lgref.identify.v23_order).
RULES_C3F12L = RULES_C3F12K + ('order_free',)
RULES_C3F12G = RULES_C3F + ('k_own_state', 'k_change', 'k_pos',
                            'pool_unkeyed', 'pool_owns')
#: amendment 7 on top of each alias candidate
RULES_R7A = RULES_R4 + ('fluentflow',)
RULES_R7C = RULES_R4N + ('fluentflow',)
RULES_R7D = RULES_R6K + ('fluentflow',)


def _is_rule(form):
    return isinstance(form, tuple) and form and form[0] == '<='


def _head(form):
    return form[1] if _is_rule(form) else form


def _body(form):
    return list(form[2:]) if _is_rule(form) else []


def _name(term):
    if isinstance(term, tuple) and term:
        return term[0] if isinstance(term[0], str) else None
    return term if isinstance(term, str) else None


def _is_var(term):
    return clauses.is_variable(term)


def _vars(term, out=None):
    out = set() if out is None else out
    if _is_var(term):
        out.add(term)
    elif isinstance(term, tuple):
        for child in term:
            _vars(child, out)
    return out


def _subst(term, mapping):
    if _is_var(term):
        while term in mapping:
            term = mapping[term]
        return term
    if isinstance(term, tuple):
        return tuple(_subst(c, mapping) for c in term)
    return term


def _unify(a, b, mapping):
    a, b = _subst(a, mapping), _subst(b, mapping)
    if a == b:
        return mapping
    if _is_var(a):
        out = dict(mapping)
        out[a] = b
        return out
    if _is_var(b):
        out = dict(mapping)
        out[b] = a
        return out
    if isinstance(a, tuple) and isinstance(b, tuple) and len(a) == len(b):
        for x, y in zip(a, b):
            mapping = _unify(x, y, mapping)
            if mapping is None:
                return None
        return mapping
    return None


def _rename(form, tag):
    mapping = {v: '{}__{}'.format(v, tag) for v in _vars(form)}
    return _subst(form, mapping)


def _occurrences(forms):
    """{relation: [(form index, top-level body position or None)]}: every
    place a relation is called; position None means nested under a
    connective, inside a `knows`, or anywhere other than top level."""
    out = {}

    def nested(term, index):
        if isinstance(term, tuple) and term:
            name = _name(term)
            if name and name not in _NOT_RELATIONS:
                out.setdefault(name, []).append((index, None))
            for child in term[1:]:
                nested(child, index)
        elif isinstance(term, str) and term not in _NOT_RELATIONS \
                and not _is_var(term):
            out.setdefault(term, []).append((index, None))

    for index, form in enumerate(forms):
        for position, goal in enumerate(_body(form)):
            name = _name(goal)
            if name in ('not', 'or', 'and', 'knows'):
                for child in goal[1:]:
                    nested(child, index)
            elif name and name not in _NOT_RELATIONS:
                out.setdefault(name, []).append((index, position))
                # arguments are terms, not calls
    return out


def _defined(forms):
    out = {}
    for index, form in enumerate(forms):
        name = _name(_head(form))
        if name and name not in _NOT_RELATIONS:
            out.setdefault(name, []).append(index)
    return out


def _replaced(term, name_of):
    """`term` with every name `t` replaced by `name_of(t)`; variables stay."""
    if isinstance(term, tuple):
        return tuple(_replaced(c, name_of) for c in term)
    return term if _is_var(term) else name_of(term)


def _exact(form):
    """A text equal for two statements exactly when they differ only in variable names and in the order
    of conditions (`v23_order.canonical_body`)."""
    from lgref.identify import v23_order
    if _is_rule(form):
        return repr(v23_order.canonical_body(form[1], form[2:]))
    return repr(v23_order.canonical_body(form, ()))


def _canonical_rules(forms, indices, names, rep=None):
    """The rules at `indices` with every name in `names` replaced by one
    placeholder, every other name by its class representative `rep`, and
    variables renamed in order of first appearance, as a sorted tuple (a
    multiset). In V2.3's final amendment (#653) by `canonical_body`."""
    from lgref.identify import v23_order
    rep = rep or {}
    if v23_order.active():
        return tuple(sorted(_exact(_replaced(forms[i], lambda t: '\x00self' if t in names else rep.get(t, t)))
                            for i in indices))
    out = []
    for i in indices:
        mapping = {}

        def walk(term):
            if _is_var(term):
                if term not in mapping:
                    mapping[term] = '?v{}'.format(len(mapping))
                return mapping[term]
            if isinstance(term, tuple):
                return tuple(walk(c) for c in term)
            if term in names:
                return '\x00self'
            return rep.get(term, term)
        out.append(repr(walk(forms[i])))
    return tuple(sorted(out))


def same_up_to_name(forms):
    """{relation: frozenset of the relations identical to it up to name}
    (amendment 2 (b)). Two relations are identical when they have the same
    arity and the same rules once both names are one placeholder and every
    other relation is replaced by its class: a fixed point, so copies
    whose bodies call other copies (or, recursively, the original) match.
    """
    defined = _defined(forms)
    arity = {}
    for name, where in defined.items():
        heads = {len(_head(forms[i])) if isinstance(_head(forms[i]), tuple)
                 else 0 for i in where}
        arity[name] = heads.pop() if len(heads) == 1 else None
    names = sorted(defined)
    classes = {n: {n} for n in names}
    changed = True
    while changed:
        changed = False
        rep = {n: min(c) for n, c in classes.items()}
        for i, p in enumerate(names):
            for q in names[i + 1:]:
                if q in classes[p] or arity[p] is None or \
                        arity[p] != arity[q] or \
                        len(defined[p]) != len(defined[q]):
                    continue
                pair = classes[p] | classes[q]
                if _canonical_rules(forms, defined[p], pair, rep) == \
                        _canonical_rules(forms, defined[q], pair, rep):
                    joined = classes[p] | classes[q]
                    for n in joined:
                        classes[n] = joined
                    changed = True
    return {n: frozenset(c) for n, c in classes.items()}


def _class_places(occurrences, classes, name):
    places = []
    for member in sorted(classes.get(name, {name})):
        places.extend(occurrences.get(member, []))
    return places


def _stub(form):
    """(kind, call position, does positions) if `form` is a pass-through
    stub, else None."""
    if not _is_rule(form):
        return None
    head = _head(form)
    kind = _name(head)
    if kind not in ('next', 'legal') or not isinstance(head, tuple):
        return None
    body = _body(form)
    calls, does = [], []
    for position, goal in enumerate(body):
        name = _name(goal)
        if name == 'does' and isinstance(goal, tuple) and len(goal) == 3:
            does.append(position)
        elif name and name not in _NOT_RELATIONS and isinstance(goal, tuple):
            calls.append(position)
        elif name and name not in _NOT_RELATIONS:
            calls.append(position)          # zero-arity call
        else:
            return None
    if len(calls) != 1:
        return None
    call = body[calls[0]]
    args = call[1:] if isinstance(call, tuple) else ()
    if not all(_is_var(a) for a in args):
        return None
    reach = set(args)
    for position in does:
        _vars(body[position], reach)
    if not _vars(head) <= reach:
        return None
    return kind, calls[0], does


def _drop_implied_legal(body, does_literals):
    pairs = {(d[1], d[2]) for d in does_literals}
    return [g for g in body if not (
        isinstance(g, tuple) and len(g) == 3 and g[0] == 'legal'
        and (g[1], g[2]) in pairs)]


def _without_free_moves(head, does, rest):
    """Drop a composed `does(R, M)` whose move is a variable occurring
    nowhere else: it says only "some role moves", which every joint move
    does, and the literal reading would take the variable for an action
    name. (A `next` frame axiom written through a bridge.)"""
    out = []
    for i, d in enumerate(does):
        others = [head] + [x for j, x in enumerate(does) if j != i] + rest
        if _is_var(d[2]) and not any(d[2] in _vars(x) for x in others):
            continue
        out.append(d)
    return out


def _compose(stub_form, stub_info, rule_form, tag):
    """The view of `rule_form` reached through `stub_form`, or None."""
    _kind, call_at, does_at = stub_info
    stub = _rename(stub_form, 's' + tag)
    rule = _rename(rule_form, 'r' + tag)
    body = _body(stub)
    call = body[call_at]
    mapping = _unify(call, _head(rule), {})
    if mapping is None:
        return None
    does = [_subst(body[i], mapping) for i in does_at]
    rest = [_subst(g, mapping) for g in _body(rule)]
    rest = _drop_implied_legal(rest, does)
    head = _subst(_head(stub), mapping)
    does = _without_free_moves(head, does, rest)
    return ('<=', head) + tuple(does + rest) if does or rest else head


def _representative(composed, written):
    """The one form of a rule read through several callers that later steps go on with. In V2.3's
    final amendment (#653), when the callers read it differently, it is the rule as written, since
    none of them has a claim over the others; every reading stays in the view. Before it: the first."""
    from lgref.identify import v23_order
    if v23_order.active():
        if len({_exact(f) for f in composed}) > 1:
            return written
    return composed[0]


def _rule1(work, views, classes=None, plumbing=None):
    """Pass-through stubs. Returns True if anything changed. `plumbing`
    collects {stub index: callee relation} (amendment 2 (a))."""
    occurrences = _occurrences(work)
    defined = _defined(work)
    changed = False
    for name in sorted(defined):
        places = (_class_places(occurrences, classes, name) if classes
                  else occurrences.get(name, []))
        if not places:
            continue
        stubs = []
        for index, position in places:
            info = _stub(work[index])
            if position is None or info is None or info[1] != position:
                stubs = None
                break
            stubs.append((index, info))
        if not stubs:
            continue
        for rule_index in defined[name]:
            if rule_index in views:
                continue
            composed = []
            for n, (stub_index, info) in enumerate(stubs):
                got = _compose(work[stub_index], info, work[rule_index],
                               '{}_{}'.format(rule_index, n))
                if got is not None:
                    composed.append(got)
            if composed:
                views[rule_index] = composed
                work[rule_index] = _representative(composed, work[rule_index])
                changed = True
        if plumbing is not None and any(i in views for i in defined[name]):
            for stub_index, _info in stubs:
                if _name(_body(work[stub_index])[_info[1]]) == name:
                    plumbing.setdefault(stub_index, name)
    return changed


def _rule_fluent_flow(work, views, plumbing=None, again=False):
    """Amendment 7: a relation that a rule headed `next(F)` passes the
    whole variable fluent `F` into (or that a rule headed `next(c)`, `c`
    ground, calls with move variables only) is a transition relation,
    whatever other conditions the bridge has and whoever else calls the
    relation. Each of its rules is read as the bridge's head and `does`
    composed with it (guards not copied); the bridge is plumbing.
    `again`: a later pass, in which only bridges headed `next(F)` count."""
    from lgref.identify import v23_order
    defined = _defined(work)
    bridges = {}
    for b, form in enumerate(work):
        head = _head(form)
        if not _is_rule(form) or _name(head) != 'next' \
                or not isinstance(head, tuple) or len(head) != 2:
            continue
        fluent, body = head[1], _body(form)
        does_at = [i for i, g in enumerate(body)
                   if isinstance(g, tuple) and len(g) == 3
                   and g[0] == 'does']
        move_vars = set()
        for i in does_at:
            _vars(body[i], move_vars)
        for pos, goal in enumerate(body):
            name = _name(goal)
            if name not in defined or name in _NOT_RELATIONS \
                    or not isinstance(goal, tuple):
                continue
            args = goal[1:]
            if v23_order.active() and not _is_var(fluent) and (again or not any(
                    _is_rule(work[i]) for i in defined[name])):
                continue        # V2.3 final amendment: a table of facts says nothing of what a move brings about (2026-12-28)
            if _is_var(fluent):
                flows = fluent in args
            else:
                flows = (not _vars(fluent) and args
                         and all(_is_var(a) and a in move_vars
                                 for a in args))
            if flows:
                bridges.setdefault(name, []).append((b, pos, does_at))
    changed = False
    for name in sorted(bridges):
        for rule_index in defined[name]:
            if rule_index in views or rule_index in [
                    b for b, _p, _d in bridges[name]]:
                continue
            composed = []
            for n, (b, pos, does_at) in enumerate(bridges[name]):
                got = _compose(work[b], ('next', pos, does_at),
                               work[rule_index],
                               'f{}_{}'.format(rule_index, n))
                if got is not None:
                    composed.append(got)
            if composed:
                views[rule_index] = composed
                work[rule_index] = _representative(composed, work[rule_index])
                changed = True
        if plumbing is not None:
            for b, _p, _d in bridges[name]:
                plumbing.setdefault(b, name)
    if plumbing is not None and v23_order.active():
        # V2.3 final amendment (#653): a bridge feeding several relations goes to the one with
        # the most rules; on a tie it stays in the grouping (no alphabetical pick)
        feeds = collections.defaultdict(set)
        for name in bridges:
            for b, _p, _d in bridges[name]:
                feeds[b].add(name)
        for b, names in feeds.items():   # rule counts as written (before the views replace them)
            if len(names) < 2 or b not in plumbing:
                continue
            top = max(len(defined[n]) for n in names)
            best = [n for n in names if len(defined[n]) == top]
            if len(best) == 1:
                plumbing[b] = best[0]
            else:
                del plumbing[b]
    return changed


def _rule2(work, views, classes=None):
    """Move-carrying relations. Returns True if anything changed."""
    occurrences = _occurrences(work)
    defined = _defined(work)
    changed = False
    for name in sorted(defined):
        places = (_class_places(occurrences, classes, name) if classes
                  else occurrences.get(name, []))
        if not places or any(p is None for _i, p in places):
            continue
        pairs = None
        for index, position in places:
            body = _body(work[index])
            call = body[position]
            if not isinstance(call, tuple):
                pairs = set()
                break
            here = set()
            for goal in body:
                if isinstance(goal, tuple) and len(goal) == 3 \
                        and goal[0] == 'does' and _is_var(goal[1]) \
                        and _is_var(goal[2]):
                    for i, j in itertools.permutations(
                            range(1, len(call)), 2):
                        if call[i] == goal[1] and call[j] == goal[2]:
                            here.add((i, j))
            pairs = here if pairs is None else pairs & here
            if not pairs:
                break
        if not pairs or len(pairs) != 1:
            continue
        i, j = next(iter(pairs))
        for rule_index in defined[name]:
            if rule_index in views:
                continue
            form = work[rule_index]
            head = _head(form)
            if not isinstance(head, tuple) or len(head) <= max(i, j):
                continue
            does = ('does', head[i], head[j])
            body = _drop_implied_legal(_body(form), [does])
            view = ('<=', head, does) + tuple(body)
            views[rule_index] = [view]
            work[rule_index] = view
            changed = True
    return changed


def _shapes(forms):
    """Fluent shapes (functor, arity), action functors and roles, read
    from `true`/`next`/`init`, `legal` and `role`."""
    fluents, actions, roles = set(), set(), set()

    def walk(term):
        if isinstance(term, tuple) and term:
            if term[0] in ('true', 'next', 'init') and len(term) == 2:
                inner = term[1]
                if isinstance(inner, tuple):
                    fluents.add((inner[0], len(inner) - 1))
                elif isinstance(inner, str) and not _is_var(inner):
                    fluents.add((inner, 0))
            for child in term:
                walk(child)

    for form in forms:
        walk(form)
        head = _head(form)
        if isinstance(head, tuple) and head[0] == 'legal' and len(head) == 3:
            move = head[2]
            if isinstance(move, tuple):
                actions.add(move[0])
            elif isinstance(move, str) and not _is_var(move):
                actions.add(move)
        if isinstance(head, tuple) and head[0] == 'role' and len(head) == 2:
            roles.add(head[1])
    return fluents, actions, roles


def _reachable(forms):
    defined = _defined(forms)
    seen = set()
    frontier = []
    for form in forms:
        if _name(_head(form)) in KEYWORD_HEADS:
            frontier.append(form)
    while frontier:
        form = frontier.pop()
        found = set()
        for goal in _body(form):
            _collect(goal, found)
        for name in found:
            if name in defined and name not in seen:
                seen.add(name)
                frontier.extend(forms[i] for i in defined[name])
    return seen


def _collect(term, out):
    if isinstance(term, tuple) and term:
        if isinstance(term[0], str) and term[0] not in _NOT_RELATIONS:
            out.add(term[0])
        for child in term[1:]:
            _collect(child, out)
    elif isinstance(term, str) and not _is_var(term) \
            and term not in _NOT_RELATIONS:
        out.add(term)


def _fluent_like(term, fluents):
    if isinstance(term, tuple) and term:
        return (term[0], len(term) - 1) in fluents
    return isinstance(term, str) and (term, 0) in fluents


def _rule3(work, views, copies=None, exclude=()):
    """Unused transition copies. Returns True if anything changed.
    `copies`, if a set, collects the viewed indices (amendment 3);
    relations defined at `exclude` (aliases, amendment 4) are skipped."""
    fluents, actions, roles = _shapes(work)
    live = _reachable(work)
    defined = _defined(work)
    skip = {_name(_head(work[i])) for i in exclude}
    changed = False
    for name in sorted(defined):
        if name in live or name in skip:
            continue
        rules = [work[i] for i in defined[name]]
        heads = [_head(f) for f in rules]
        if not all(isinstance(h, tuple) for h in heads):
            continue
        arity = len(heads[0]) - 1
        if any(len(h) - 1 != arity for h in heads):
            continue
        fluent_at = [p for p in range(1, arity + 1)
                     if all(_fluent_like(h[p], fluents) for h in heads)]
        if len(fluent_at) != 1:
            continue
        f = fluent_at[0]
        # As declared: a move position holds action terms or variables
        # (at least one action term); a role position holds roles or
        # variables. Move first, so an all-variable position is a role.
        move_at = [p for p in range(1, arity + 1)
                   if p != f and all(
                       _is_var(h[p]) or _name(h[p]) in actions
                       for h in heads)
                   and any(_name(h[p]) in actions for h in heads)]
        role_at = [p for p in range(1, arity + 1)
                   if p != f and p not in move_at and all(
                       _is_var(h[p]) or h[p] in roles for h in heads)]
        for index in defined[name]:
            if index in views:
                continue
            form = work[index]
            head = _head(form)
            does = []
            if len(role_at) == 1 and len(move_at) == 1:
                does = [('does', head[role_at[0]], head[move_at[0]])]
            body = _drop_implied_legal(_body(form), does)
            does = _without_free_moves(('next', head[f]), does, body)
            view = (('<=', ('next', head[f])) + tuple(does + body)
                    if does or body else ('next', head[f]))
            if copies is not None:
                copies.add(index)
            views[index] = [view]
            work[index] = view
            changed = True
    return changed


def view_forms(forms, rules=RULES, plumbing=None, copies=None,
               exclude=()):
    """{statement index: [view forms]} for the statements whose reading
    changes. Empty when none does. `rules` switches rules off (tests);
    'classes' in `rules` (amendment 2 (b)) checks the guards over
    relations identical up to name. `plumbing`, if a dict, collects the
    plumbing statements (amendment 2 (a))."""
    work = list(forms)
    views = {}
    classes = same_up_to_name(forms) if 'classes' in rules else None
    if 'fluentflow' in rules:                  # amendment 7, first
        from lgref.identify import v23_order
        # V2.3 final amendment: again until nothing changes, so that a bridge behind another name, `next(F) :- w(F)` with
        # `w(F) :- does(R, M) & after(F, R, M)`, is read like the bridge itself (2026-12-28)
        again = False
        while _rule_fluent_flow(work, views, plumbing, again) and v23_order.active():
            again = True
    for _round in range(len(forms) + 1):
        changed = False
        if 'stubs' in rules:
            changed |= _rule1(work, views, classes, plumbing)
        if 'moves' in rules:
            changed |= _rule2(work, views, classes)
        if not changed:
            break
    if 'copies' in rules:
        _rule3(work, views, copies, exclude)
    return views


class ViewNode(clauses.ClauseNode):
    """A ClauseNode whose features come from its view form. Its identity
    (`node_id`) is the original statement's, and so is `original_raw`;
    `raw` is the view form, because parts of V2.2 read features from the
    form itself (subject constants, structural signatures, action
    families), and those must read the view too."""

    __slots__ = ('_original_id', 'original_raw')

    @property
    def node_id(self):
        return self._original_id


def _union_features(node, others):
    from lgref.identify import v23_order
    types = {x.action_type for x in [node] + list(others)} - {None}
    several = v23_order.active() and len(types) > 1     # #653: several action types, so none of them
    for other in others:
        for attr in ('body_predicates', 'fluents_read', 'fluents_written',
                     'actions_read', 'knowledge_read', 'piece_types',
                     'action_subjects', 'negated_goals'):
            getattr(node, attr).update(getattr(other, attr))
        node.generic_effect = node.generic_effect or other.generic_effect
        node.terminal_dependency = (node.terminal_dependency
                                    or other.terminal_dependency)
        if node.action_type is None:
            node.action_type = other.action_type
    if several:
        node.action_type = None


def semantic_view(nodes, rules=RULES):
    """(nodes, views): the nodes read through their view forms, and the
    {index: [view forms]} used. With no view the nodes come back as they
    are (the same objects)."""
    forms = [n.raw for n in nodes]
    views = view_forms(forms, rules)
    if not views:
        return nodes, views
    return _read(nodes, views)


def _read(nodes, views):
    forms = [n.raw for n in nodes]
    first = [_representative(views[i], f) if i in views else f for i, f in enumerate(forms)]
    vocabulary = clauses.Vocabulary.derive(first)
    out = []
    for i, node in enumerate(nodes):
        if i in views:
            made = []
            readings = views[i]
            if first[i] is not readings[0]:      # read differently by its callers (#653): its text
                readings = [first[i]] + list(readings)      # stays as written, with all their features
            for form in readings:
                v = ViewNode(node.index, form, vocabulary)
                v._original_id = node.node_id
                v.original_raw = node.raw
                made.append(v)
            _union_features(made[0], made[1:])
            out.append(made[0])
        else:
            v = ViewNode(node.index, node.raw, vocabulary)
            v._original_id = node.node_id
            v.original_raw = node.raw
            out.append(v)
    return out, views


# ---- amendment 2 ------------------------------------------------------------

def _variable_actions(node):
    return any(_is_var(a) for a in node.actions_read) or (
        node.action_type is not None and _is_var(node.action_type))


def _no_variable_actions(node):
    """Amendment 2 (c): a variable is never an action name."""
    node.actions_read = {a for a in node.actions_read if not _is_var(a)}
    if node.action_type is not None and _is_var(node.action_type):
        node.action_type = None


def _canonical_form(form, rep):
    """The form with relation names replaced by their class and variables
    renamed in order of first appearance, the body taken in a fixed order
    (sorted by each literal's shape with variables blanked), so neither
    variable names nor literal order matter. In V2.3's final amendment (#653)
    by `canonical_body`, which is exact also for literals of one shape."""
    from lgref.identify import v23_order
    if v23_order.active():
        return _exact(_replaced(form, lambda t: rep.get(t, t)))

    def shape(term):
        if _is_var(term):
            return '?'
        if isinstance(term, tuple):
            return '(' + ','.join(shape(c) for c in term) + ')'
        return rep.get(term, term)

    if _is_rule(form):
        body = sorted(_body(form), key=shape)
        form = ('<=', _head(form)) + tuple(body)
    mapping = {}

    def walk(term):
        if _is_var(term):
            if term not in mapping:
                mapping[term] = '?v{}'.format(len(mapping))
            return mapping[term]
        if isinstance(term, tuple):
            return tuple(walk(c) for c in term)
        return rep.get(term, term)
    return repr(walk(form))


def aliases(forms, narrow=False, keyword_only=False):
    """Amendment 4 (A): {name: (head, literal, index)} for every relation
    defined by exactly one statement, a rule whose body is one positive
    literal (not a connective, not `distinct`, not the relation itself)
    and whose head arguments are distinct variables, exactly the
    literal's variables. `narrow`: only a literal with no constants."""
    defined = _defined(forms)
    out = {}
    for name, where in defined.items():
        if len(where) != 1:
            continue
        form = forms[where[0]]
        if not _is_rule(form) or len(_body(form)) != 1:
            continue
        head, literal = _head(form), _body(form)[0]
        lname = _name(literal)
        if lname is None or lname in ('not', 'or', 'and', 'distinct') \
                or lname == name:
            continue
        args = list(head[1:]) if isinstance(head, tuple) else []
        if not all(_is_var(a) for a in args) or len(set(args)) != len(args):
            continue
        if set(args) != _vars(literal):
            continue
        if narrow and _has_constant(literal):
            continue
        if keyword_only and lname not in KEYWORD_READS:
            continue
        out[name] = (head, literal, where[0])
    return out


def kept_by_p1_p2(forms, table, p1=True, p2=True):
    """Amendment 8: the aliases kept as written.
    P1: every caller (a statement other than the alias's definition
    whose body mentions it) has a `terminal` or `goal` head.
    P2: the alias's literal calls a derived relation (defined by at
    least one rule, not a keyword) that some statement other than the
    alias's definition also mentions in its body."""
    mentions = []
    for form in forms:
        found = set()
        for goal in _body(form):
            _collect(goal, found)
        mentions.append(found)
    rule_defined = {_name(_head(f)) for f in forms if _is_rule(f)}
    alias_at = {i: n for n, (_h, _l, i) in table.items()}

    def callers_of(name, seen=()):
        """Callers through chains of aliases (the aliases left out)."""
        out = []
        for i, m in enumerate(mentions):
            if name not in m or i == table[name][2]:
                continue
            if i in alias_at and alias_at[i] not in seen:
                out.extend(callers_of(alias_at[i], seen + (name,)))
            elif i not in alias_at:
                out.append(i)
        return out

    from lgref.identify import v23_order
    kept, words = set(), set()
    while v23_order.active():       # V2.3 final amendment (#653): `holds(F) :- true(F)` is only another word for `true`
        more = {n for n, (_h, t, _i) in table.items() if n not in words and (_name(t) in ('true', 'does') or _name(t) in words)
                and all(_is_var(x) for x in t[1:])}
        if not more:
            break
        words |= more
    for name, (_head_, literal, index) in table.items():
        callers = callers_of(name)
        if p1 and callers and all(
                _name(_head(forms[i])) in ('terminal', 'goal')
                for i in callers):
            kept.add(name)
            continue
        lname = _name(literal)
        if p2 and lname not in words and lname in rule_defined and lname not in _NOT_RELATIONS \
                and any(lname in m for i, m in enumerate(mentions)
                        if i != index):
            kept.add(name)
    return kept


def _has_constant(term):
    if isinstance(term, tuple):
        return any(_has_constant(c) for c in term[1:])
    return isinstance(term, str) and not _is_var(term)


def _unfold_aliases(form, table, counter):
    """`form` with every call to an alias (top level or inside a
    connective) replaced by the alias's literal, repeatedly (chains)."""
    def goal(term):
        name = _name(term)
        if name in ('not', 'or', 'and') and isinstance(term, tuple):
            return (term[0],) + tuple(goal(t) for t in term[1:])
        if name in table:
            head, literal, _i = table[name]
            counter[0] += 1
            tag = 'al{}'.format(counter[0])
            head_r, literal_r = _rename(head, tag), _rename(literal, tag)
            mapping = _unify(head_r, term, {})
            if mapping is not None:
                return goal(_subst(literal_r, mapping))
        return term

    if not _is_rule(form):
        return form
    return ('<=', _head(form)) + tuple(goal(g) for g in _body(form))


def _drop_implied(form):
    """Amendment 4 (B): a `legal(R, M)` beside a positive `does(R, M)`
    with the same arguments is not read."""
    if not _is_rule(form):
        return form
    body = _body(form)
    does = [g for g in body if isinstance(g, tuple) and len(g) == 3
            and g[0] == 'does']
    kept = _drop_implied_legal(body, does)
    if len(kept) == len(body):
        return form
    return ('<=', _head(form)) + tuple(kept) if kept else _head(form)


def preprocess(forms, rules, keep_aliases=()):
    """Amendment 4: (forms read through the aliases and without implied
    legal, {changed index}, {alias statement index: [caller indices]})."""
    full, narrow = 'aliases' in rules, 'aliases_narrow' in rules
    keyword = 'aliases_keyword' in rules
    table = aliases(forms, narrow=narrow and not full,
                    keyword_only=keyword and not full) \
        if (full or narrow or keyword) else {}
    for name in keep_aliases:                # amendment 5: kept as written
        table.pop(name, None)
    if 'p1' in rules or 'p2' in rules:       # amendment 8
        for name in kept_by_p1_p2(forms, table, 'p1' in rules,
                                  'p2' in rules):
            table.pop(name, None)
    alias_at = {i for _h, _l, i in table.values()}
    out, changed, callers = [], set(), {i: [] for i in alias_at}
    counter = [0]
    for index, form in enumerate(forms):
        new = form
        if index not in alias_at:
            if table:
                found = set()
                for g in _body(form):
                    _collect(g, found)
                for name in found & set(table):
                    callers[table[name][2]].append(index)
                new = _unfold_aliases(new, table, counter)
            if 'implied' in rules:
                new = _drop_implied(new)
        if new != form:
            changed.add(index)
        out.append(new)
    return out, changed, callers


def twins(forms, views, copies, skip=()):
    """Amendment 3: {copy index: twin index} for the unused copies whose
    canonical view equals exactly one live statement's canonical form
    (its view if it has one); variables renamed, relation names replaced
    by their class (amendment 2 (b))."""
    classes = same_up_to_name(forms)
    rep = {n: min(c) for n, c in classes.items()}
    unused = set(_defined(forms)) - _reachable(forms)
    candidates = set(copies) | {
        i for i in views if _name(_head(forms[i])) in unused}
    live = {}
    for j, form in enumerate(forms):
        if j in candidates or j in skip:
            continue
        key = _canonical_form(_representative(views[j], form) if j in views else form, rep)
        live.setdefault(key, []).append(j)
    out = {}
    for i in sorted(candidates):
        key = _canonical_form(_representative(views[i], forms[i]) if i in views else forms[i], rep)
        match = live.get(key, [])
        if len(match) == 1:
            out[i] = match[0]
    return out


def analyse(nodes, rules=RULES_R2, with_twins=False, keep_aliases=()):
    """(nodes read through amendments 1 and 2, {index: view forms},
    {set-aside statement index: what it joins}). Plumbing joins its
    callee relation (a name); with `with_twins` (amendment 3) a copy
    joins its twin (an index). With nothing to change the nodes come
    back as they are (the same objects)."""
    forms = [n.raw for n in nodes]
    pre, pre_changed, alias_callers = preprocess(forms, rules, keep_aliases)
    plumbing = {} if 'plumbing' in rules else None
    copies = set()
    views = view_forms(pre, rules, plumbing, copies,
                       exclude=set(alias_callers))
    for index in pre_changed:
        views.setdefault(index, [pre[index]])
    plumbing = plumbing or {}
    if 'plumb_action' in rules:                # amendment 9 (F2)
        for index in [i for i in plumbing if _names_an_action(pre[i])]:
            del plumbing[index]
    for index, callers in alias_callers.items():
        plumbing[index] = ('callers', callers)
    if with_twins and 'twins' in rules:
        plumbing.update(twins(pre, views, copies, skip=plumbing))
    varmove = 'varmove' in rules and any(_variable_actions(n)
                                         for n in nodes)
    if not views and not plumbing and not varmove:
        return nodes, views, plumbing
    if views:
        view, _v = _read(nodes, views)
    else:
        view = []
        for node in nodes:
            v = ViewNode(node.index, node.raw, node._context)
            v._original_id = node.node_id
            v.original_raw = node.raw
            view.append(v)
    if 'varmove' in rules:
        for node in view:
            _no_variable_actions(node)
    return view, views, plumbing


def _names_an_action(form):
    """Amendment 9 (F2): does a stub's `does` name an action (a move that
    is not a bare variable)?"""
    return any(isinstance(g, tuple) and len(g) == 3 and g[0] == 'does'
               and not _is_var(g[2]) for g in _body(form))


def attacher(view, plumbing):
    """A function giving the rule level with every plumbing statement in
    the displayed group holding most of its callee relation's rules (ties:
    the group holding the lowest-positioned such rule)."""
    by_index = {n.index: n for n in view}
    defined = {}
    for n in view:
        head = _name(_head(getattr(n, 'original_raw', n.raw)))
        if head:
            defined.setdefault(head, []).append(n.index)

    from lgref.identify import v23_order
    order_free = v23_order.active()      # V2.3 final amendment (#653)

    def attach(groups):
        groups = [set(g) for g in groups]
        if order_free:
            from lgref.identify import cluster as _c, v2 as _v2
            from lgref.identify.graph import ClauseGraph as _CG
            wg = _c.weighted_graph(_CG(list(view)), _v2.WEIGHTS)
        for stub_index in sorted(plumbing):
            callee = plumbing[stub_index]
            if isinstance(callee, int):          # amendment 3: a twin
                members = [by_index[callee].node_id]
            elif isinstance(callee, tuple):      # amendment 4: an alias
                members = [by_index[i].node_id for i in callee[1]
                           if i not in plumbing]
            else:
                members = [by_index[i].node_id
                           for i in sorted(defined.get(callee, []))
                           if i not in plumbing]
            node_id = by_index[stub_index].node_id
            if order_free:
                # the most callee rules, then the strongest total link weight to them; on an
                # exact tie the stub stays apart (no pick by position)
                counts = {k: sum(1 for m in members if m in gr) for k, gr in enumerate(groups)}
                top = max(counts.values()) if counts else 0
                tied = [k for k, c in counts.items() if c == top and c > 0]
                if len(tied) > 1:
                    def w(k):
                        return round(sum(wg[node_id][m]['weight'] for m in members
                                         if m in groups[k] and wg.has_edge(node_id, m)), 12)
                    best_w = max(w(k) for k in tied)
                    tied = [k for k in tied if w(k) == best_w]
                if len(tied) == 1 and 2 * top > len(members):       # most of them, not only the most
                    groups[tied[0]].add(node_id)
                else:
                    groups.append({node_id})
                continue
            best = None
            for k, group in enumerate(groups):
                count = sum(1 for m in members if m in group)
                if not count:
                    continue
                first = min(members.index(m) for m in members if m in group)
                rank = (-count, first)
                if best is None or rank < best[0]:
                    best = (rank, k)
            if best is None:
                groups.append({node_id})
            else:
                groups[best[1]].add(node_id)
        return groups

    return attach


# ---- amendment 10b/10c: K3t (toggle pair) and K4 (lone statement apart) ----

_NOT_DEFINED = ('legal', 'does', 'next', 'true', 'not', 'distinct', 'or')


def _head_name(term):
    return term[0] if isinstance(term, tuple) else term


def _polar_reads(body, sign, defs, seen):
    """{(fluent name, sign)} that `body` reads, through rule-defined
    relations at any depth; a negation flips the sign."""
    out = set()
    for goal in body:
        s = sign
        if isinstance(goal, tuple) and goal[0] == 'not':
            goal, s = goal[1], -sign
        if not isinstance(goal, tuple):
            continue
        if goal[0] == 'true':
            out.add((_head_name(goal[1]), s))
        elif (goal[0] in defs and goal[0] not in _NOT_DEFINED
              and goal[0] not in seen):
            for d in defs[goal[0]]:
                out |= _polar_reads(d.raw[2:], s, defs, seen | {goal[0]})
    return out


def _matches(a, b):
    """True when two terms can name the same thing (a variable matches
    anything)."""
    if isinstance(a, str) and a.startswith('?'):
        return True
    if isinstance(b, str) and b.startswith('?'):
        return True
    if isinstance(a, tuple) and isinstance(b, tuple):
        return len(a) == len(b) and all(map(_matches, a, b))
    return a == b


def _blocks(rule, action):
    """True when a persistence statement's body has ~does(_, T) with T
    matching B's action term `action`."""
    for goal in rule.raw[2:]:
        if (isinstance(goal, tuple) and goal[0] == 'not'
                and isinstance(goal[1], tuple) and goal[1][0] == 'does'
                and _matches(goal[1][2], action)):
            return True
    return False


def _sets(rule):
    """True when a next statement reads an action positively (`does`
    not under a negation): it sets its fluent. One that reads an action
    only as ~does is a (blocked) persistence statement."""
    return any(isinstance(g, tuple) and g[0] == 'does' for g in rule.raw[2:])


def toggle_pairs(nodes):
    """Amendment 10b (K3t): [(B's legal id, A's legal id)] for every
    toggle pair. B's legal requires a condition C positively; C depends
    positively on a fluent F whose action-keyed next statements all carry
    the single key A != B; and B ends C: B sets a fluent G that C reads
    negatively, or F's persistence is blocked by ~does(_, B)."""
    from lgref.identify import v2
    keys = v2.rule_keys(nodes, exclusions=True, parts=True)
    rules = [n for n in nodes if n.kind == 'rule']
    defs = collections.defaultdict(list)
    setters = collections.defaultdict(set)
    persist = collections.defaultdict(list)
    legal = collections.defaultdict(list)
    for n in rules:
        head = n.raw[1]
        defs[_head_name(head)].append(n)
        if _head_name(head) == 'next' and isinstance(head, tuple):
            fluent = _head_name(head[1])
            if keys.get(n.node_id) and _sets(n):
                setters[fluent].add(keys[n.node_id])
            else:
                persist[fluent].append(n)
        elif _head_name(head) == 'legal' and keys.get(n.node_id):
            legal[keys[n.node_id]].append(n.node_id)
    out = []
    for n in rules:
        b = keys.get(n.node_id)
        if _head_name(n.raw[1]) != 'legal' or not b:
            continue
        for cond in n.raw[2:]:
            if isinstance(cond, tuple) and cond[0] == 'not':
                continue
            reads = _polar_reads([cond], 1, defs, set())
            neg = {f for f, s in reads if s < 0}
            for fluent in sorted(f for f, s in reads if s > 0):
                found = setters.get(fluent, set())
                if len(found) != 1 or b in found:
                    continue
                (a,) = found
                ends = any(b in setters.get(g, ()) for g in neg)
                blocked = any(_blocks(p, n.raw[1][2])
                              for p in persist.get(fluent, ()))
                if (ends or blocked) and legal.get(a):
                    out.append((n.node_id, sorted(legal[a])[0]))
    return sorted(set(out))


def reads_action_positively(node):
    """Amendment 10f: a `legal` statement, or one with a `does` not
    under a negation."""
    head = node.raw[1] if node.kind == 'rule' else node.raw
    if _head_name(head) == 'legal':
        return True
    return node.kind == 'rule' and _sets(node)


def lone_statements(nodes):
    """Amendment 10b (K4): {statement id: its key} for every action-keyed
    statement left alone in its key group by family extraction."""
    from lgref.identify import v2
    keys = v2.rule_keys(nodes, exclusions=True, parts=True)
    families = set(v2.action_families(nodes))
    by_key = collections.defaultdict(set)
    for n, key in keys.items():
        by_key[key].add(n)
    out = {}
    for key, members in by_key.items():
        left = members - families
        if len(left) == 1 and members & families:
            out[next(iter(left))] = key
    return out
