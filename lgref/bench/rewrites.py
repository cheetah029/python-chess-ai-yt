"""Behaviour-preserving rewrites of a GDL description (Experiment 4).

Each rewrite returns the new forms and a PROVENANCE map: for every new
statement, the set of original statement positions it came from. When a
rewrite changes the statement count (a helper extracted, a helper
inlined, a definition duplicated), groupings of the two descriptions are
compared through this map, never by position.

  scramble     every non-keyword, non-numeric symbol renamed to an
               opaque hash (`lgref.identify.robustness.rename_symbols`)
  reorder      the statements in a seeded random order
  extract      in every rule with three or more ordinary positive body
               literals, the last two become a new helper predicate
  inline       every helper defined by exactly one non-recursive rule,
               and never called under negation, is unfolded into its
               callers and its definition removed
  duplicate    every helper called from two or more places gets an
               identical copy, and every second call site uses the copy
  permute      every helper's arguments rotated by one, in its
               definitions and at every call

A HELPER is a predicate the description defines that is not a GDL
keyword and never appears inside `true`, `next` or `init`: renaming or
restructuring it cannot change a state.

`verify` checks a rewrite preserves behaviour: the same roles, the same
initial state, the same percepts (GDL-II `sees`), and the same legal
moves,
successors, endings and payoffs in every state given (exhaustively on
the small games, on the Paper A state set on the larger ones). Under
`scramble` the states are renamed with the same map before comparing.
"""

import random

from lgref.identify.clauses import is_variable
from lgref.identify.robustness import KEYWORDS, rename_symbols

REWRITES = ('scramble', 'reorder', 'extract', 'inline', 'duplicate',
            'permute')

_ORDINARY_EXCLUDED = frozenset({'not', 'does', 'distinct', 'or', 'and'})


def _is_rule(form):
    return isinstance(form, tuple) and form and form[0] == '<='


def _head(form):
    return form[1] if _is_rule(form) else form


def _body(form):
    return list(form[2:]) if _is_rule(form) else []


def _name(term):
    if isinstance(term, tuple) and term:
        return term[0]
    return term if isinstance(term, str) else None


def _variables(term, out=None):
    out = set() if out is None else out
    if is_variable(term):
        out.add(term)
    elif isinstance(term, tuple):
        for child in term:
            _variables(child, out)
    return out


def _state_names(forms):
    """Predicates that name state: inside true, next or init."""
    out = set()

    def walk(term):
        if isinstance(term, tuple) and term:
            if term[0] in ('true', 'next', 'init') and len(term) == 2:
                name = _name(term[1])
                if name:
                    out.add(name)
            for child in term:
                walk(child)

    for form in forms:
        walk(form)
    return out


def helpers(forms):
    """Defined predicates that are neither keywords nor state."""
    state = _state_names(forms)
    defined = {_name(_head(f)) for f in forms}
    return sorted(n for n in defined if n and n not in KEYWORDS
                  and n not in state and n not in ('role',))


def _identity(forms):
    return {i: {i} for i in range(len(forms))}


# ---- the rewrites ------------------------------------------------------

def scramble(forms, seed=0):
    return rename_symbols(forms, 'opaque'), _identity(forms)


def reorder(forms, seed=0):
    order = list(range(len(forms)))
    random.Random(seed).shuffle(order)  # nosec B311: a rewrite, not security
    return ([forms[i] for i in order],
            {new: {old} for new, old in enumerate(order)})


def _ordinary(goal, helper_names):
    """A positive literal safe to move into a helper: a call to a
    relation or a `true` read, not `does`, `distinct` or a negation."""
    name = _name(goal)
    return (isinstance(goal, tuple) and name not in _ORDINARY_EXCLUDED
            and name is not None)


def extract(forms, seed=0):
    names = set(helpers(forms))
    taken = {_name(_head(f)) for f in forms}
    out, provenance, counter = [], {}, 0
    for index, form in enumerate(forms):
        body = _body(form)
        picks = [i for i, g in enumerate(body) if _ordinary(g, names)]
        if not _is_rule(form) or len(picks) < 3:
            provenance[len(out)] = {index}
            out.append(form)
            continue
        chosen = picks[-2:]
        moved = [body[i] for i in chosen]
        rest = [g for i, g in enumerate(body) if i not in chosen]
        elsewhere = _variables(_head(form))
        for goal in rest:
            _variables(goal, elsewhere)
        exported = sorted(_variables(tuple(moved)) & elsewhere)
        while True:
            name = 'aux{}'.format(counter)
            counter += 1
            if name not in taken:
                break
        call = (name,) + tuple(exported) if exported else name
        provenance[len(out)] = {index}
        out.append(('<=', _head(form)) + tuple(rest + [call]))
        provenance[len(out)] = {index}
        out.append(('<=', call) + tuple(moved))
    return out, provenance


def _substitute(term, mapping):
    if is_variable(term):
        return mapping.get(term, term)
    if isinstance(term, tuple):
        return tuple(_substitute(child, mapping) for child in term)
    return term


def _unify(a, b, mapping):
    """Extend `mapping` so that a and b are equal, or return None."""
    a, b = _walk(a, mapping), _walk(b, mapping)
    if a == b:
        return mapping
    if is_variable(a):
        mapping = dict(mapping)
        mapping[a] = b
        return mapping
    if is_variable(b):
        mapping = dict(mapping)
        mapping[b] = a
        return mapping
    if (isinstance(a, tuple) and isinstance(b, tuple)
            and len(a) == len(b)):
        for x, y in zip(a, b):
            mapping = _unify(x, y, mapping)
            if mapping is None:
                return None
        return mapping
    return None


def _walk(term, mapping):
    while is_variable(term) and term in mapping:
        term = mapping[term]
    return term


def _resolve(term, mapping):
    term = _walk(term, mapping)
    if isinstance(term, tuple):
        return tuple(_resolve(child, mapping) for child in term)
    return term


def _negated_names(forms):
    out = set()

    def walk(term, negated):
        if isinstance(term, tuple) and term:
            if term[0] == 'not':
                for child in term[1:]:
                    walk(child, True)
                return
            if negated:
                name = _name(term)
                if name:
                    out.add(name)
            for child in term[1:]:
                walk(child, negated)
        elif negated and isinstance(term, str):
            out.add(term)

    for form in forms:
        for goal in _body(form):
            walk(goal, False)
    return out


def inline(forms, seed=0):
    names = set(helpers(forms))
    negated = _negated_names(forms)
    definitions = {}
    for index, form in enumerate(forms):
        name = _name(_head(form))
        if name in names:
            definitions.setdefault(name, []).append(index)
    targets = {}
    for name, where in definitions.items():
        if len(where) != 1 or name in negated:
            continue
        form = forms[where[0]]
        if not _is_rule(form):
            continue
        if any(_name(g) == name for g in _body(form)):
            continue        # directly recursive
        targets[name] = where[0]
    # Inline one level only: a target whose body calls another target is
    # left alone, so the result never depends on the order of unfolding.
    targets = {n: i for n, i in targets.items()
               if not any(_name(g) in targets for g in _body(forms[i]))}
    out, provenance, counter = [], {}, [0]

    def fresh(form):
        mapping = {}
        for var in sorted(_variables(form)):
            counter[0] += 1
            mapping[var] = '{}_{}'.format(var, counter[0])
        return _substitute(form, mapping)

    for index, form in enumerate(forms):
        name = _name(_head(form))
        if name in targets and targets[name] == index:
            continue
        if not _is_rule(form):
            provenance[len(out)] = {index}
            out.append(form)
            continue
        sources = {index}
        mapping, body, ok = {}, [], True
        for goal in _body(form):
            target = targets.get(_name(goal))
            if target is None:
                body.append(goal)
                continue
            definition = fresh(forms[target])
            mapping = _unify(_head(definition), goal, mapping)
            if mapping is None:
                ok = False
                break
            body.extend(_body(definition))
            sources.add(target)
        if not ok:
            provenance[len(out)] = {index}
            out.append(form)
            continue
        new = ('<=', _resolve(_head(form), mapping)) + tuple(
            _resolve(g, mapping) for g in body)
        provenance[len(out)] = sources
        out.append(new)
    # A helper with no caller left was inlined everywhere; one still
    # called (from a form whose unification failed) must stay.
    called = set()
    for form in out:
        for goal in _body(form):
            _collect_names(goal, called)
    for name, index in sorted(targets.items(), key=lambda kv: kv[1]):
        if name in called:
            provenance[len(out)] = {index}
            out.append(forms[index])
    return out, provenance


def _collect_names(term, out):
    if isinstance(term, tuple) and term:
        if term[0] in ('not', 'or', 'and'):
            for child in term[1:]:
                _collect_names(child, out)
            return
        out.add(term[0])
    elif isinstance(term, str):
        out.add(term)


def duplicate(forms, seed=0):
    names = set(helpers(forms))
    taken = {_name(_head(f)) for f in forms}
    calls = {}
    for form in forms:
        for goal in _body(form):
            found = set()
            _collect_names(goal, found)
            for name in found & names:
                calls[name] = calls.get(name, 0) + 1
    copies = {}
    for name in sorted(n for n, c in calls.items() if c >= 2):
        copy = name + '_dup'
        while copy in taken:
            copy += '_'
        copies[name] = copy
    seen = {}

    def rename_call(term):
        if isinstance(term, tuple) and term:
            if term[0] in ('not', 'or', 'and'):
                return (term[0],) + tuple(rename_call(c) for c in term[1:])
            name = term[0]
        elif isinstance(term, str):
            name = term
        else:
            return term
        if name not in copies:
            return term
        seen[name] = seen.get(name, 0) + 1
        if seen[name] % 2 == 0:
            if isinstance(term, tuple):
                return (copies[name],) + term[1:]
            return copies[name]
        return term

    out, provenance = [], {}
    for index, form in enumerate(forms):
        if _is_rule(form):
            form = ('<=', _head(form)) + tuple(rename_call(g)
                                               for g in _body(form))
        provenance[len(out)] = {index}
        out.append(form)
    for index, form in enumerate(forms):
        name = _name(_head(form))
        if name in copies:
            head = _head(form)
            new_head = ((copies[name],) + head[1:]
                        if isinstance(head, tuple) else copies[name])
            # A recursive definition's own calls stay on the original.
            new = (('<=', new_head) + tuple(_body(form))
                   if _is_rule(form) else new_head)
            provenance[len(out)] = {index}
            out.append(new)
    return out, provenance


def permute(forms, seed=0):
    """Rotate each helper's arguments where it is used AS A PREDICATE:
    statement heads, and body goals at the top level or under `not` /
    `or` / `and`. A term nested as an ARGUMENT is never touched, so an
    action that happens to share a helper's name -- checkers' action
    `jump(X,Y,X2,Y2)` and helper `jump(P,X,Y,X2,Y2)` -- keeps its form
    inside `legal` and `does` (#386: rotating it changed the moves)."""
    names = {n for n in helpers(forms)}

    def literal(term):
        if isinstance(term, tuple) and term:
            if term[0] in ('not', 'or', 'and'):
                return (term[0],) + tuple(literal(t) for t in term[1:])
            if term[0] in names and len(term) > 2:
                args = list(term[1:])
                return (term[0],) + tuple(args[1:] + args[:1])
        return term

    out = []
    for form in forms:
        if _is_rule(form):
            out.append(('<=', literal(_head(form)))
                       + tuple(literal(g) for g in _body(form)))
        else:
            out.append(literal(form))
    return out, _identity(forms)


# ---- representation rewrites (#526, finish plan step 3a) -----------------
#
# Five more behaviour-preserving rewrites, kept OUT of `REWRITES` so that
# Experiment 4 and every saved run keep their meaning. They change how
# transitions and legality are WRITTEN, which is where a grouping method
# that reads the keywords `does` and `next` literally can be fooled.
#
# Statements that are pure plumbing -- the `next` bridge of the
# successor relation, the call stubs of the helper rewrites -- get an
# EMPTY provenance: they come from no one original statement, so they
# never pull original statements' groups together.


def _fresh_name(base, taken):
    name = base
    while name in taken:
        name += '_'
    taken.add(name)
    return name


def _all_names(forms):
    out = set()
    for form in forms:
        _collect_all(form, out)
    return out


def _collect_all(term, out):
    if isinstance(term, tuple):
        for child in term:
            _collect_all(child, out)
    elif isinstance(term, str) and not is_variable(term):
        out.add(term)


def _contains(term, name):
    """Does `term` contain a literal named `name` anywhere?"""
    if isinstance(term, tuple) and term:
        if term[0] == name:
            return True
        return any(_contains(child, name) for child in term[1:])
    return term == name


def _calls(goal, names):
    found = set()
    _collect_names(goal, found)
    return found & names


def does_readers(forms):
    """Helpers that read `does`, directly or through another helper."""
    names = set(helpers(forms))
    readers = set()
    changed = True
    while changed:
        changed = False
        for form in forms:
            name = _name(_head(form))
            if name not in names or name in readers:
                continue
            body = _body(form)
            if any(_contains(g, 'does') for g in body) or any(
                    _calls(g, readers) for g in body):
                readers.add(name)
                changed = True
    return readers


def _called_under_connective(forms, name):
    """Is `name` called inside `not` / `or` / `and` anywhere?"""
    def walk(term, inside):
        if isinstance(term, tuple) and term:
            if term[0] in ('not', 'or', 'and'):
                return any(walk(c, True) for c in term[1:])
            return inside and term[0] == name
        return inside and term == name
    return any(walk(g, False) for f in forms for g in _body(f))


def _top_does(body):
    """Indices of the top-level positive `does` literals of a body."""
    return [i for i, g in enumerate(body)
            if isinstance(g, tuple) and g and g[0] == 'does']


def _bound_elsewhere(term, body, skip):
    """Are all of `term`'s variables bound by a positive literal of
    `body` other than position `skip` (not `not`, not `distinct`)?"""
    bound = set()
    for i, goal in enumerate(body):
        if i == skip or not isinstance(goal, tuple) or not goal:
            continue
        if goal[0] in ('not', 'distinct', 'or'):
            continue
        _variables(goal, bound)
    return _variables(term) <= bound


def _threadable(forms):
    """Does-reading helpers whose role and move can be passed in as two
    extra arguments exactly: every definition is a rule with exactly one
    top-level `does` and no other `does` anywhere, the helper is never
    called under a connective, and never calls itself."""
    out = set()
    for name in sorted(does_readers(forms)):
        defs = [f for f in forms if _name(_head(f)) == name]
        ok = bool(defs)
        for form in defs:
            body = _body(form)
            top = _top_does(body)
            if not _is_rule(form) or len(top) != 1:
                ok = False
                break
            rest = [g for i, g in enumerate(body) if i != top[0]]
            if any(_contains(g, 'does') for g in rest) or any(
                    name in _calls(g, {name}) for g in body):
                ok = False
                break
            if not isinstance(_head(form), tuple):
                ok = False      # zero arity: keep it simple, leave it
                break
        if ok and not _called_under_connective(forms, name):
            out.add(name)
    return out


def _guarded(head_args, body, skip):
    """The body with literal `skip` (a `does`) removed. If that leaves a
    head variable unbound, `legal(R, M)` binds it: exact, because the
    bridge (or the threaded call) requires `does(R, M)`, which implies
    `legal(R, M)`."""
    role, move = head_args
    rest = [g for i, g in enumerate(body) if i != skip]
    if _bound_elsewhere((role, move), body, skip):
        return rest
    return [('legal', role, move)] + rest


def _thread(forms, threaded, rename=None, counter=None):
    """Definitions of the threaded helpers with (role, move) as two extra
    arguments, and a function that rewrites a body's calls to them."""
    rename = rename or {}
    counter = counter if counter is not None else [0]

    def call(goal):
        name = _name(goal)
        if name not in threaded or not isinstance(goal, tuple):
            return [goal]
        counter[0] += 1
        role = '?thr_r{}'.format(counter[0])
        move = '?thr_m{}'.format(counter[0])
        return [('does', role, move),
                (rename.get(name, name),) + goal[1:] + (role, move)]

    def body_of(body):
        out = []
        for goal in body:
            out.extend(call(goal))
        return out

    def definition(form):
        head, body = _head(form), _body(form)
        index = _top_does(body)[0]
        does = body[index]
        new_head = (rename.get(head[0], head[0]),) + head[1:] + (does[1],
                                                                 does[2])
        new_body = _guarded((does[1], does[2]), body, index)
        return ('<=', new_head) + tuple(body_of(new_body))

    return definition, body_of


def _after_rule(form, after, body_of, counter, atom_after=None):
    """`next(F) :- body` as `after(F, R, M) :- body'`. A fluent of no
    arguments goes to `atom_after` instead: the engine holds `next(f)`
    as the fact ('f',) but a variable bound to `f` as the bare string, so
    it gets its own bridge with a constant head (found on Leduc)."""
    fluent, body = _head(form)[1], _body(form)
    if _is_atom(fluent) and atom_after:
        after = atom_after
    top = _top_does(body)
    if top:
        does = body[top[0]]
        role, move = does[1], does[2]
        new_body = _guarded((role, move), body, top[0])
    else:
        counter[0] += 1
        role = '?aft_r{}'.format(counter[0])
        move = '?aft_m{}'.format(counter[0])
        new_body = [('legal', role, move)] + body
    return ('<=', (after, fluent, role, move)) + tuple(body_of(new_body))


def _is_atom(fluent):
    """A fluent of no arguments (parsed as a string or a 1-tuple)."""
    return isinstance(fluent, str) or (isinstance(fluent, tuple)
                                       and len(fluent) == 1)


def _is_next_rule(form):
    head = _head(form)
    return (_is_rule(form) and isinstance(head, tuple) and head
            and head[0] == 'next')


def successor_relation(forms, seed=0):
    """Option A: every transition as `after(F, ROLE, MOVE)`, and `next`
    bridged: `next(F) :- does(R, M) & after(F, R, M)`. Threadable
    does-reading helpers take the role and move as arguments."""
    taken = _all_names(forms)
    after = _fresh_name('after', taken)
    atom_after = _fresh_name('after_atom', taken)
    threaded = _threadable(forms)
    counter = [0]
    definition, body_of = _thread(forms, threaded, counter=counter)
    out, provenance = [], {}
    atoms = []
    for index, form in enumerate(forms):
        if _is_next_rule(form):
            new = _after_rule(form, after, body_of, counter, atom_after)
            if _is_atom(_head(form)[1]) and _head(form)[1] not in atoms:
                atoms.append(_head(form)[1])
        elif _name(_head(form)) in threaded:
            new = definition(form)
        elif _is_rule(form):
            new = ('<=', _head(form)) + tuple(body_of(_body(form)))
        else:
            new = form
        provenance[len(out)] = {index}
        out.append(new)
    if any(_is_next_rule(f) and not _is_atom(_head(f)[1]) for f in forms):
        provenance[len(out)] = set()
        out.append(('<=', ('next', '?f'), ('does', '?r', '?m'),
                    (after, '?f', '?r', '?m')))
    for atom in atoms:
        provenance[len(out)] = set()
        out.append(('<=', ('next', atom), ('does', '?r', '?m'),
                    (atom_after, atom, '?r', '?m')))
    return out, provenance


def successor_block(forms, seed=0):
    """Option B: every rule kept as written, plus a candidate-turn copy
    of the transitions, `after(F, ROLE, MOVE)`, with copies of the
    threadable does-reading helpers under an `_after` suffix. Nothing
    calls the copy, so the game is unchanged."""
    taken = _all_names(forms)
    after = _fresh_name('after', taken)
    atom_after = _fresh_name('after_atom', taken)
    threaded = _threadable(forms)
    rename = {n: _fresh_name(n + '_after', taken) for n in sorted(threaded)}
    counter = [0]
    definition, body_of = _thread(forms, threaded, rename=rename,
                                  counter=counter)
    out = list(forms)
    provenance = _identity(forms)
    for index, form in enumerate(forms):
        if _is_next_rule(form):
            provenance[len(out)] = {index}
            out.append(_after_rule(form, after, body_of, counter,
                                   atom_after))
    for index, form in enumerate(forms):
        if _name(_head(form)) in threaded:
            provenance[len(out)] = {index}
            out.append(definition(form))
    return out, provenance


def _through_helper(forms, keyword, base):
    taken = _all_names(forms)
    out, provenance = [], {}
    for index, form in enumerate(forms):
        head = _head(form)
        if not (_is_rule(form) and isinstance(head, tuple) and head
                and head[0] == keyword):
            provenance[len(out)] = {index}
            out.append(form)
            continue
        name = _fresh_name('{}{}'.format(base, index), taken)
        exported = sorted(_variables(head))
        call = (name,) + tuple(exported) if exported else name
        provenance[len(out)] = set()
        out.append(('<=', head, call))
        provenance[len(out)] = {index}
        out.append(('<=', call) + tuple(_body(form)))
    return out, provenance


def next_helper(forms, seed=0):
    """Every `next(F) :- body` as `next(F) :- next_via_K(vars of F)`, the
    body moved into the helper. The stub gets no provenance."""
    return _through_helper(forms, 'next', 'next_via_')


def legal_helper(forms, seed=0):
    """Every `legal(R, M) :- body` through a helper `legal_via_K`."""
    return _through_helper(forms, 'legal', 'legal_via_')


def permute_does(forms, seed=0):
    """The arguments of every does-reading helper REVERSED (not rotated,
    so it differs from `permute`), where it is used as a predicate only
    (the #386 guard: an action term of the same name is untouched)."""
    names = does_readers(forms)

    def literal(term):
        if isinstance(term, tuple) and term:
            if term[0] in ('not', 'or', 'and'):
                return (term[0],) + tuple(literal(t) for t in term[1:])
            if term[0] in names and len(term) > 2:
                return (term[0],) + tuple(reversed(term[1:]))
        return term

    out = []
    for form in forms:
        if _is_rule(form):
            out.append(('<=', literal(_head(form)))
                       + tuple(literal(g) for g in _body(form)))
        else:
            out.append(literal(form))
    return out, _identity(forms)


REPRESENTATION_REWRITES = ('successor_relation', 'successor_block',
                           'next_helper', 'legal_helper', 'permute_does')


def guarded_successor(forms, seed=0):
    """Form A (`successor_relation`) as a complete description would write
    it (#532, amendment 7): every bridge also carries the exact guard
    `role(R)` (every role that moves is a role), and one unused statement
    also calls the transition relation, as identity machinery does:
    `observed(after_turn(R, M), F) :- after(F, R, M)` (fresh names).
    Bridges and the extra caller are plumbing: empty provenance."""
    out, provenance = successor_relation(forms, seed)
    taken = _all_names(out)
    observed = _fresh_name('observed', taken)
    turn = _fresh_name('after_turn', taken)
    after = None
    new_out, new_prov = [], {}
    for index, form in enumerate(out):
        head = _head(form)
        if _is_rule(form) and isinstance(head, tuple) and head \
                and head[0] == 'next' and not provenance[index]:
            body = _body(form)
            does = body[0]
            if after is None and len(body) == 2 and len(body[1]) == 4:
                after = body[1][0]
            form = ('<=', head, does, ('role', does[1])) + tuple(body[1:])
        new_prov[len(new_out)] = provenance[index]
        new_out.append(form)
    if after is not None:
        new_prov[len(new_out)] = set()
        new_out.append(('<=', (observed, (turn, '?r', '?m'), '?f'),
                        (after, '?f', '?r', '?m')))
    return new_out, new_prov


#: Amendment 7's dev rewrite (#532), kept in its own list.
GUARDED_REWRITES = ('guarded_successor',)


FUNCTIONS = {
    'scramble': scramble,
    'reorder': reorder,
    'extract': extract,
    'inline': inline,
    'duplicate': duplicate,
    'permute': permute,
    'successor_relation': successor_relation,
    'successor_block': successor_block,
    'next_helper': next_helper,
    'legal_helper': legal_helper,
    'permute_does': permute_does,
    'guarded_successor': guarded_successor,
}


# ---- blind rewrites (#535) -----------------------------------------------
#
# Five more behaviour-preserving families, written by an agent blind to
# every grouping, to the method and to every result, from GDL keywords
# and rule shapes only. They are kept in their OWN list and their own
# table, out of `REWRITES`, `REPRESENTATION_REWRITES` and `FUNCTIONS`, so
# that nothing that iterates those runs them unasked; `rewrite` and
# `verify` find them by name.
#
#   case_split       a rule that reads a small fixed table (a predicate
#                    defined only by ground facts) is split into one
#                    rule per fact, the table literal resolved away
#   unfold_cases     a call to a helper with several definitions is
#                    unfolded into one copy of the caller per definition
#   implied_legal    every `does(R, M)` read gets the redundant, implied
#                    condition `legal(R, M)` beside it
#   keyword_reads    every `true(F)` and `does(R, M)` read goes through a
#                    one-line helper (`holds(F)`, `played(R, M)`)
#   share_condition  a condition written in two or more rules (the same
#                    literal up to variable names) moves into ONE helper
#                    that all of them call
#
# Exactness: `case_split` and `unfold_cases` are one step of resolution
# on a positive literal against a predicate whose definition is kept
# (or dropped only once nothing calls it), so the rule's consequences
# are the same; `keyword_reads` and `share_condition` replace a literal
# by a call to its own one-rule definition; `implied_legal` adds a
# literal every played move satisfies (a move played is legal). Each is
# checked by `verify`. Plumbing (the helpers of `keyword_reads` and
# `share_condition`) gets EMPTY provenance, as in #526.

BLIND_REWRITES = ('case_split', 'unfold_cases', 'implied_legal',
                  'keyword_reads', 'share_condition')

#: A table with more facts than this is not split (a rule would become
#: dozens of copies); a helper with more definitions is not unfolded.
CASE_SPLIT_MAX = 8
UNFOLD_MAX = 8


def _rename_apart(form, counter, tag):
    """`form` with every variable renamed to a fresh one."""
    mapping = {}
    for var in sorted(_variables(form)):
        counter[0] += 1
        mapping[var] = '{}_{}{}'.format(var, tag, counter[0])
    return _substitute(form, mapping)


def _rule(head, body):
    """A statement: a bare fact when the body is empty."""
    return ('<=', head) + tuple(body) if body else head


def _positive_call(goal, names):
    """Is `goal` a top-level positive call to one of `names`?"""
    if isinstance(goal, tuple) and goal:
        return goal[0] in names
    return isinstance(goal, str) and goal in names


def fact_tables(forms):
    """{name: [(index, fact)]} for every predicate defined only by
    ground facts of one arity (at least one argument), that is not a
    GDL keyword, not `role` and never state."""
    state = _state_names(forms)
    out, bad = {}, set()
    for index, form in enumerate(forms):
        head = _head(form)
        name = _name(head)
        if not name or name in KEYWORDS or name in state:
            continue
        if (_is_rule(form) or not isinstance(head, tuple)
                or _variables(head)):
            bad.add(name)
            continue
        out.setdefault(name, []).append((index, head))
    tables = {}
    for name, facts in out.items():
        if name in bad or len({len(f) for _i, f in facts}) != 1:
            continue
        tables[name] = facts
    return tables


def case_split(forms, seed=0):
    """In every rule, the FIRST top-level positive call to a fact table
    of at most CASE_SPLIT_MAX facts is resolved against each fact: one
    copy of the rule per fact that unifies, the call removed. A rule no
    fact unifies with is kept as written (it never fires either way)."""
    tables = {n: f for n, f in fact_tables(forms).items()
              if len(f) <= CASE_SPLIT_MAX}
    out, provenance = [], {}
    for index, form in enumerate(forms):
        copies = []
        if _is_rule(form):
            body = _body(form)
            pick = next((i for i, g in enumerate(body)
                         if isinstance(g, tuple) and g and g[0] in tables
                         and len(g) == len(tables[g[0]][0][1])), None)
            if pick is not None:
                rest = [g for i, g in enumerate(body) if i != pick]
                for _fi, fact in tables[body[pick][0]]:
                    mapping = _unify(body[pick], fact, {})
                    if mapping is None:
                        continue
                    copies.append(_rule(
                        _resolve(_head(form), mapping),
                        [_resolve(g, mapping) for g in rest]))
        for new in copies or [form]:
            provenance[len(out)] = {index}
            out.append(new)
    return out, provenance


def _dependencies(forms):
    """{defined name: every name its bodies mention, at any depth of
    `not` / `or` / `and`}."""
    deps = {}
    for form in forms:
        found = deps.setdefault(_name(_head(form)), set())
        for goal in _body(form):
            _collect_names(goal, found)
    return deps


def _reaches(start, goal, deps):
    seen, todo = set(), list(deps.get(start, ()))
    while todo:
        name = todo.pop()
        if name == goal:
            return True
        if name not in seen:
            seen.add(name)
            todo.extend(deps.get(name, ()))
    return False


def unfold_cases(forms, seed=0):
    """Every rule's FIRST top-level positive call to a helper with two to
    UNFOLD_MAX definitions (at least one a rule; never recursive) is
    unfolded: one copy of the caller per definition whose head unifies
    with the call, that definition's body in place of the call. The
    helper's own definitions are left as written; once nothing calls the
    helper and every definition was used, they are dropped."""
    names = set(helpers(forms))
    where = {}
    for index, form in enumerate(forms):
        name = _name(_head(form))
        if name in names:
            where.setdefault(name, []).append(index)
    deps = _dependencies(forms)
    targets = {n for n, w in where.items()
               if 2 <= len(w) <= UNFOLD_MAX
               and any(_is_rule(forms[i]) for i in w)
               and not _reaches(n, n, deps)}
    counter, used, staged = [0], set(), []
    for index, form in enumerate(forms):
        copies = []
        if _is_rule(form) and _name(_head(form)) not in targets:
            body = _body(form)
            pick = next((i for i, g in enumerate(body)
                         if _positive_call(g, targets)), None)
            if pick is not None:
                for di in where[_name(body[pick])]:
                    definition = _rename_apart(forms[di], counter, 'u')
                    mapping = _unify(_head(definition), body[pick], {})
                    if mapping is None:
                        continue
                    new_body = (body[:pick] + _body(definition)
                                + body[pick + 1:])
                    copies.append((_rule(
                        _resolve(_head(form), mapping),
                        [_resolve(g, mapping) for g in new_body]),
                        {index, di}))
                    used.add(di)
        staged.extend(copies or [(form, {index})])
    # Drop a helper only when no statement that stays calls it -- the
    # definitions of another helper that stays included -- so drop to a
    # fixpoint, starting from nothing dropped.
    drop = set()
    while True:
        called = set()
        for form, _sources in staged:
            if _name(_head(form)) not in drop:
                for goal in _body(form):
                    _collect_names(goal, called)
        more = {n for n in targets - drop
                if n not in called and set(where[n]) <= used}
        if not more:
            break
        drop |= more
    out, provenance = [], {}
    for form, sources in staged:
        if _name(_head(form)) in drop:
            continue
        provenance[len(out)] = sources
        out.append(form)
    return out, provenance


def implied_legal(forms, seed=0):
    """Beside every top-level `does(R, M)` of a rule (other than a
    `legal` rule), the condition `legal(R, M)`, which every played move
    satisfies. Statement for statement, so the provenance is the
    identity."""
    out = []
    for form in forms:
        if not _is_rule(form) or _name(_head(form)) == 'legal':
            out.append(form)
            continue
        body, new = _body(form), []
        for goal in body:
            new.append(goal)
            if isinstance(goal, tuple) and len(goal) == 3 \
                    and goal[0] == 'does':
                guard = ('legal', goal[1], goal[2])
                if guard not in body:
                    new.append(guard)
        out.append(_rule(_head(form), new))
    return out, _identity(forms)


def keyword_reads(forms, seed=0):
    """Every `true(F)` read through `holds(F) :- true(F)` and every
    `does(R, M)` read through `played(R, M) :- does(R, M)`, at any depth
    of `not` / `or` / `and` (fresh names if those are taken). The two
    definitions are plumbing: empty provenance."""
    taken = _all_names(forms)
    holds = _fresh_name('holds', taken)
    played = _fresh_name('played', taken)
    used, atoms = set(), []

    def literal(term):
        if isinstance(term, tuple) and term:
            if term[0] in ('not', 'or', 'and'):
                return (term[0],) + tuple(literal(t) for t in term[1:])
            if term[0] == 'true' and len(term) == 2:
                # A fluent of no arguments gets its own definition with a
                # constant head: the engine holds `true(f)` as ('f',) but
                # binds a variable to the bare string (the Leduc case of
                # `_after_rule`; found on Kuhn poker).
                if _is_atom(term[1]):
                    if term[1] not in atoms:
                        atoms.append(term[1])
                else:
                    used.add(holds)
                return (holds, term[1])
            if term[0] == 'does' and len(term) == 3:
                used.add(played)
                return (played, term[1], term[2])
        return term

    out, provenance = [], {}
    for index, form in enumerate(forms):
        if _is_rule(form):
            form = _rule(_head(form), [literal(g) for g in _body(form)])
        provenance[len(out)] = {index}
        out.append(form)
    if holds in used:
        provenance[len(out)] = set()
        out.append(('<=', (holds, '?f'), ('true', '?f')))
    for atom in atoms:
        provenance[len(out)] = set()
        out.append(('<=', (holds, atom), ('true', atom)))
    if played in used:
        provenance[len(out)] = set()
        out.append(('<=', (played, '?r', '?m'), ('does', '?r', '?m')))
    return out, provenance


def _ordered_variables(term, out):
    if is_variable(term):
        if term not in out:
            out.append(term)
    elif isinstance(term, tuple):
        for child in term:
            _ordered_variables(child, out)
    return out


def _shape(goal):
    """A literal with its variables renamed by order of appearance, so
    two literals that differ only in variable names share a shape."""
    order = _ordered_variables(goal, [])
    return _substitute(goal, {v: '?s{}'.format(i)
                              for i, v in enumerate(order)}), order


def _shareable(goal):
    """A positive top-level literal that may move into a helper: not a
    connective, and not `distinct` (whose variables must be bound in the
    same body)."""
    if isinstance(goal, tuple) and goal:
        return goal[0] not in ('not', 'or', 'and', 'distinct')
    return isinstance(goal, str) and not is_variable(goal)


def share_condition(forms, seed=0):
    """Every literal shape written in two or more rules becomes ONE
    helper, `cond_K(variables) :- literal`, and every rule calls it
    instead (shapes numbered in order of first appearance)."""
    rules_with = {}
    for index, form in enumerate(forms):
        if not _is_rule(form):
            continue
        for goal in _body(form):
            if _shareable(goal):
                rules_with.setdefault(_shape(goal)[0], set()).add(index)
    shared = {}
    taken = _all_names(forms)
    for index, form in enumerate(forms):
        for goal in _body(form) if _is_rule(form) else ():
            if not _shareable(goal):
                continue
            shape = _shape(goal)[0]
            if len(rules_with[shape]) >= 2 and shape not in shared:
                shared[shape] = _fresh_name('cond_{}'.format(len(shared)),
                                            taken)

    def call(goal):
        if not _shareable(goal):
            return goal
        shape, order = _shape(goal)
        if shape not in shared:
            return goal
        return (shared[shape],) + tuple(order) if order else shared[shape]

    out, provenance = [], {}
    for index, form in enumerate(forms):
        if _is_rule(form):
            form = _rule(_head(form), [call(g) for g in _body(form)])
        provenance[len(out)] = {index}
        out.append(form)
    for shape, name in shared.items():
        order = _ordered_variables(shape, [])
        head = (name,) + tuple(order) if order else name
        provenance[len(out)] = set()
        out.append(('<=', head, shape))
    return out, provenance


BLIND_FUNCTIONS = {
    'case_split': case_split,
    'unfold_cases': unfold_cases,
    'implied_legal': implied_legal,
    'keyword_reads': keyword_reads,
    'share_condition': share_condition,
}


# ---- blind rewrites, third set (the final blind check) ---------------
#
# Six behaviour-preserving families, written blind to every grouping, to
# V2.3's code and to every result, from GDL keywords and rule shapes
# only: five in `BLIND3_REWRITES`, and one in `BLIND3_SEEN_REWRITES`
# because its description was seen before the freeze. Like the first
# blind set they live in their OWN lists and table (`BLIND3_FUNCTIONS`),
# out of every list that is iterated elsewhere; `rewrite` and `verify`
# find them by name. The full
# description, with the argument for exactness, is
# docs/paper-a/blind-set-3-families.md.
#
#   negated_cases   a negated call `~p(A)`, where p is ONE rule whose body
#                   variables all occur in its head, becomes one copy of
#                   the caller per way the body can fail: the first k-1
#                   body literals hold and the k-th does not
#   split_join      a variable shared by two positive body literals is
#                   renamed in the later one, and the equality restored
#                   by `~distinct(X, X2)`
#   dead_copy       (SEEN by the coordinator on 2026-12-19, so moved to
#                   BLIND3_SEEN_REWRITES) every rule gets a copy that
#                   also requires the negation of one of its own positive
#                   literals, so it can never fire
#   static_facts    a helper whose rules read only stored constants is
#                   replaced by the ground facts it derives
#   specialize_args a helper whose every call has the same position
#                   filled by a constant is split into one helper per
#                   constant, the position dropped and the constant
#                   substituted into each definition
#   role_cases      a rule with a variable that can only stand for a role
#                   becomes one copy per role
#
# Provenance: an unchanged statement keeps its own position; a rewritten
# caller keeps its own; a case of `negated_cases` comes from the caller
# AND the definition it unfolded; a copy of `dead_copy` from its source;
# a specialised definition of `specialize_args` from the definition it
# was made from; a copy of `role_cases` from its source; a written-out
# fact of `static_facts` from the helper's rules that derive it. No family
# adds plumbing, so no statement here has an EMPTY provenance.

BLIND3_REWRITES = ('negated_cases', 'split_join', 'specialize_args',
                   'role_cases', 'static_facts')

#: Families of this set whose description the coordinator saw before
#: the freeze (2026-12-19): kept, with their twins and tests, but out of
#: the blind list.
BLIND3_SEEN_REWRITES = ('dead_copy',)

#: GDL words that are never helpers (keywords and connectives).
_B3_KEYWORDS = frozenset({'role', 'init', 'true', 'next', 'legal', 'does',
                          'goal', 'terminal', 'distinct', 'not', 'or',
                          'and', 'base', 'input', 'sees', 'knows', '='})
#: The most body literals a negated definition may have.
NEGATED_CASES_MAX = 6


def _b3_rule(head, body):
    """A statement: a bare fact when the body is empty and the head is
    ground; a bodiless rule `('<=', head)` when it carries variables."""
    if body:
        return tuple(['<=', head] + list(body))
    if _b3_has_variable(head):
        return ('<=', head)
    return head


def _b3_has_variable(term):
    if isinstance(term, tuple):
        return any(_b3_has_variable(part) for part in term)
    return isinstance(term, str) and is_variable(term)


def _b3_vars(term, out):
    """Variables of `term` in order of first appearance."""
    if isinstance(term, tuple):
        for part in term:
            _b3_vars(part, out)
    elif isinstance(term, str) and is_variable(term) and term not in out:
        out.append(term)
    return out


def _b3_sub(term, mapping):
    if isinstance(term, tuple):
        return tuple(_b3_sub(part, mapping) for part in term)
    return mapping.get(term, term) if isinstance(term, str) else term


def _b3_literals(goal):
    """Every literal at a literal position of a body goal (through `not`,
    `or` and `and`), as (literal, negated)."""
    if isinstance(goal, tuple) and goal and goal[0] == 'not':
        for lit, neg in _b3_literals(goal[1]):
            yield lit, not neg
    elif isinstance(goal, tuple) and goal and goal[0] in ('or', 'and'):
        for part in goal[1:]:
            for item in _b3_literals(part):
                yield item
    else:
        yield goal, False


def _b3_map_literals(goal, function):
    """`goal` with every literal at a literal position replaced by
    function(literal)."""
    if isinstance(goal, tuple) and goal and goal[0] == 'not':
        return ('not', _b3_map_literals(goal[1], function))
    if isinstance(goal, tuple) and goal and goal[0] in ('or', 'and'):
        return tuple([goal[0]] + [_b3_map_literals(p, function)
                                  for p in goal[1:]])
    return function(goal)


def _b3_symbols(term, out):
    if isinstance(term, tuple):
        for part in term:
            _b3_symbols(part, out)
    elif isinstance(term, str):
        out.add(term)
    return out


def _b3_fresh(base, taken):
    """A name built from `base` that is not in `taken` (and is added)."""
    base = ''.join(c if c.isalnum() or c == '_' else '_'
                   for c in base.lower()) or 'h'
    if not base[0].isalpha():
        base = 'h' + base
    name, k = base, 1
    while name in taken:
        k += 1
        name = '{}_{}'.format(base, k)
    taken.add(name)
    return name


def _b3_fresh_var(base, taken):
    name, k = base + 'b', 1
    while name in taken:
        k += 1
        name = '{}b{}'.format(base, k)
    taken.add(name)
    return name


def _b3_defined(forms):
    """{helper name: [statement index]} for every name defined by a
    statement head that is not a GDL keyword."""
    out = {}
    for i, form in enumerate(forms):
        name = _name(_head(form))
        if name is not None and name not in _B3_KEYWORDS:
            out.setdefault(name, []).append(i)
    return out


def _b3_reaches(forms):
    """{name: every name its definitions mention at a literal position,
    directly or through other definitions}."""
    direct = {}
    for form in forms:
        if not _is_rule(form):
            continue
        name = _name(_head(form))
        bucket = direct.setdefault(name, set())
        for goal in _body(form):
            for lit, _neg in _b3_literals(goal):
                bucket.add(_name(lit))
    closed = {}
    for start in direct:
        seen, stack = set(), [start]
        while stack:
            for nxt in direct.get(stack.pop(), ()):
                if nxt not in seen:
                    seen.add(nxt)
                    stack.append(nxt)
        closed[start] = seen
    return closed


def _b3_unchanged(forms):
    return list(forms), {i: {i} for i in range(len(forms))}


def _b3_negate(literal):
    if isinstance(literal, tuple) and literal and literal[0] == 'not':
        return literal[1]
    return ('not', literal)


def _b3_negatable(forms, defined, reaches):
    """{helper: its one defining rule's index} for helpers that
    `negated_cases` may unfold under negation."""
    out = {}
    for name, where in defined.items():
        if len(where) != 1:
            continue
        form = forms[where[0]]
        body = _body(form)
        if not _is_rule(form) or not body or len(body) > NEGATED_CASES_MAX:
            continue
        head = _head(form)
        args = list(head[1:]) if isinstance(head, tuple) else []
        if not all(isinstance(a, str) and is_variable(a) for a in args) \
                or len(set(args)) != len(args):
            continue
        if any(isinstance(g, tuple) and g and g[0] in ('or', 'and')
               for g in body):
            continue
        if not set(_b3_vars(tuple(body), [])) <= set(args):
            continue
        if name in reaches.get(name, ()):
            continue
        out[name] = where[0]
    return out


def negated_cases(forms, seed=0, _flip_last_case=False):
    """Every rule's FIRST top-level negated call `~p(A)` to a helper p
    that is defined by exactly one rule, with distinct variables as head
    arguments, every body variable among them, no recursion and at most
    NEGATED_CASES_MAX body literals, is replaced by the ways the body
    can fail: copy k of the caller requires body literals 1..k-1 and the
    negation of literal k (De Morgan over a conjunction, made disjoint).
    The new literals go at the END of the body, where every variable of
    `A` is already bound. A definition no longer called is dropped.

    `_flip_last_case` builds the deliberately broken twin for the tests:
    the last case requires its literal to HOLD instead of to fail."""
    defined = _b3_defined(forms)
    reaches = _b3_reaches(forms)
    targets = _b3_negatable(forms, defined, reaches)
    out, prov, used = [], {}, set()
    pending = []
    for i, form in enumerate(forms):
        body = _body(form)
        hit = None
        if _is_rule(form) and _name(_head(form)) not in targets:
            for j, goal in enumerate(body):
                if isinstance(goal, tuple) and goal and goal[0] == 'not' \
                        and _name(goal[1]) in targets:
                    hit = j
                    break
        if hit is None:
            pending.append((form, {i}))
            continue
        call = body[hit][1]
        name = _name(call)
        source = targets[name]
        definition = forms[source]
        head = _head(definition)
        params = list(head[1:]) if isinstance(head, tuple) else []
        actual = list(call[1:]) if isinstance(call, tuple) else []
        if len(params) != len(actual):
            pending.append((form, {i}))
            continue
        mapping = dict(zip(params, actual))
        inner = [_b3_sub(g, mapping) for g in _body(definition)]
        rest = body[:hit] + body[hit + 1:]
        for k in range(len(inner)):
            fail = inner[k] if _flip_last_case and k == len(inner) - 1 \
                else _b3_negate(inner[k])
            new_body = rest + inner[:k] + [fail]
            pending.append((_b3_rule(_head(form), new_body), {i, source}))
        used.add(name)
    # A definition is dropped once no statement calls it any more.
    still = set()
    for form, _p in pending:
        for goal in _body(form):
            for lit, _neg in _b3_literals(goal):
                still.add(_name(lit))
    for form, origin in pending:
        name = _name(_head(form))
        if name in used and name not in still and origin == \
                {targets[name]}:
            continue
        prov[len(out)] = origin
        out.append(form)
    return out, prov


def _b3_fact_tables(forms):
    """Helpers defined only by ground facts (no rule at all)."""
    facts, ruled = set(), set()
    for form in forms:
        name = _name(_head(form))
        if name is None or name in _B3_KEYWORDS:
            continue
        (ruled if _is_rule(form) else facts).add(name)
    return facts - ruled


def split_join(forms, seed=0, _no_equality=False):
    """In every rule, each variable X that occurs in two or more top-level
    positive ordinary literals (not `distinct`) is renamed to a fresh
    variable X2 in the LAST of them that reads stored facts only -- a
    `true`, `does` or `role` literal or a fact table -- provided that is
    not X's first occurrence; `~distinct(X, X2)` is added right after
    that literal. The join becomes an explicit equality and every solution
    of the body is unchanged. Only a literal that reads stored facts is
    renamed, so no defined helper is ever called with an argument left
    unbound that its definition expects bound; X is still bound where it
    was before.

    `_no_equality` builds the broken twin: in every rule it splits, the
    equality of the first split variable is forgotten."""
    taken = set()
    for form in forms:
        _b3_symbols(form, taken)
    stored = _b3_fact_tables(forms) | {'true', 'does', 'role'}
    out, prov = [], {}
    for i, form in enumerate(forms):
        body = _body(form)
        binders = [j for j, g in enumerate(body)
                   if isinstance(g, tuple) and g
                   and g[0] not in ('not', 'distinct', 'or', 'and')]
        first, last = {}, {}
        for j in binders:
            for var in _b3_vars(body[j], []):
                first.setdefault(var, j)
                if _name(body[j]) in stored:
                    last[var] = j
        shared = [v for v in _b3_vars(tuple(body[j] for j in binders), [])
                  if v in last and last[v] != first[v]]
        if not _is_rule(form) or not shared:
            prov[len(out)] = {i}
            out.append(form)
            continue
        new_body = list(body)
        after = {}
        for var in shared:
            fresh = _b3_fresh_var(var, taken)
            j = last[var]
            new_body[j] = _b3_sub(new_body[j], {var: fresh})
            after.setdefault(j, []).append(
                ('not', ('distinct', var, fresh)))
        if _no_equality:
            # the twin forgets ONE equality per rule (the first split), so
            # its larger join stays small enough to evaluate
            del after[last[shared[0]]][0]
        # Each equality goes right after the literal it splits: X is bound
        # before it (that literal is not X's first occurrence) and X2 by
        # it, so the evaluator never builds the larger join that an
        # equality at the end of the body would filter.
        new_body = [g for j, goal in enumerate(new_body)
                    for g in [goal] + after.get(j, [])]
        prov[len(out)] = {i}
        out.append(_b3_rule(_head(form), new_body))
    return out, prov


def _b3_dead_literal(form, reaches, bound_elsewhere=False):
    """The index of the positive top-level literal of `form` that
    `dead_copy` negates: the first ordinary one (else the first
    `distinct`) whose predicate does not lead back to the rule's own
    head, so the copy adds no negative cycle. With `bound_elsewhere`,
    only a literal whose variables all occur in other positive literals
    qualifies (the broken twin needs that to stay safe)."""
    head = _name(_head(form))
    body = _body(form)
    best = None
    for j, goal in enumerate(body):
        if not isinstance(goal, tuple) or not goal or \
                goal[0] in ('not', 'or', 'and'):
            continue
        name = _name(goal)
        if name == head or head in reaches.get(name, ()):
            continue
        if bound_elsewhere:
            others = set()
            for k, g in enumerate(body):
                if k != j and isinstance(g, tuple) and g and \
                        g[0] not in ('not', 'or', 'and', 'distinct'):
                    others.update(_b3_vars(g, []))
            if not set(_b3_vars(goal, [])) <= others:
                continue
        if goal[0] != 'distinct':
            return j
        if best is None:
            best = j
    return best


def dead_copy(forms, seed=0, _flip=False):
    """Beside every rule, a copy that ALSO requires the negation of one
    of its own positive literals (appended at the end of the body). The
    copy can never fire, so every consequence is unchanged; it sits
    right after its source.

    `_flip` builds the broken twin: the copy has the literal REPLACED by
    its negation (only where that stays safe), so it fires exactly when
    the source's literal fails."""
    reaches = _b3_reaches(forms)
    out, prov = [], {}
    for i, form in enumerate(forms):
        prov[len(out)] = {i}
        out.append(form)
        if not _is_rule(form) or not _body(form):
            continue
        body = _body(form)
        j = _b3_dead_literal(form, reaches, bound_elsewhere=_flip)
        if j is None:
            continue
        if _flip:
            copy = body[:j] + body[j + 1:] + [('not', body[j])]
        else:
            copy = body + [('not', body[j])]
        prov[len(out)] = {i}
        out.append(_b3_rule(_head(form), copy))
    return out, prov


def _b3_specialisable(forms, defined):
    """{helper: argument position} for helpers whose every call, at any
    literal position, has the same position filled by a constant (an
    atom, not a variable and not a compound), and whose definitions and
    calls all have one arity."""
    calls = {}
    for form in forms:
        for goal in _body(form):
            for lit, _neg in _b3_literals(goal):
                name = _name(lit)
                if name in defined:
                    calls.setdefault(name, []).append(lit)
    out = {}
    for name, sites in calls.items():
        arities = {len(s) - 1 if isinstance(s, tuple) else 0 for s in sites}
        for i in defined[name]:
            head = _head(forms[i])
            arities.add(len(head) - 1 if isinstance(head, tuple) else 0)
        if len(arities) != 1:
            continue
        arity = arities.pop()
        for k in range(arity):
            if all(isinstance(s[k + 1], str) and not is_variable(s[k + 1])
                   for s in sites):
                out[name] = k
                break
    return out


def specialize_args(forms, seed=0, _lose_last=False):
    """Every helper p whose calls all fill position k with a constant is
    replaced by one helper per constant c used, named after p and c,
    with position k removed. Its definitions are each definition of p
    whose k-th head argument is c, or a variable then replaced by c
    throughout the statement; a definition whose k-th argument is
    another constant or a compound is not copied for c. Every call
    p(.., c, ..) becomes the new helper's call (partial evaluation by a
    constant argument).

    `_lose_last` builds the broken twin: each new helper loses its
    last definition."""
    defined = _b3_defined(forms)
    spec = _b3_specialisable(forms, defined)
    if not spec:
        return _b3_unchanged(forms)
    taken = set()
    for form in forms:
        _b3_symbols(form, taken)
    constants = {}
    for form in forms:
        for goal in _body(form):
            for lit, _neg in _b3_literals(goal):
                name = _name(lit)
                if name in spec:
                    c = lit[spec[name] + 1]
                    if c not in constants.setdefault(name, []):
                        constants[name].append(c)
    names = {(p, c): _b3_fresh('{}_{}'.format(p, c), taken)
             for p in spec for c in constants[p]}

    def rename(lit):
        name = _name(lit)
        if name not in spec:
            return lit
        k = spec[name]
        args = list(lit[1:])
        new = names[(name, args[k])]
        rest = args[:k] + args[k + 1:]
        return tuple([new] + rest)

    def calls_renamed(form):
        if not _is_rule(form):
            return form
        body = [_b3_map_literals(g, rename) for g in _body(form)]
        return _b3_rule(_head(form), body)

    out, prov = [], {}
    for i, form in enumerate(forms):
        name = _name(_head(form))
        if name not in spec:
            prov[len(out)] = {i}
            out.append(calls_renamed(form))
            continue
        k = spec[name]
        head = _head(form)
        for c in constants[name]:
            arg = head[k + 1]
            if isinstance(arg, str) and is_variable(arg):
                copy = _b3_sub(form, {arg: c}) if _is_rule(form) else \
                    _b3_sub(head, {arg: c})
            elif arg == c:
                copy = form
            else:
                continue
            new_head = _head(copy)
            args = list(new_head[1:])
            new_head = tuple([names[(name, c)]] + args[:k] + args[k + 1:])
            prov[len(out)] = {i}
            out.append(calls_renamed(_b3_rule(new_head, _body(copy))))
    if _lose_last:
        lastdef = {}
        for j, form in enumerate(out):
            if _name(_head(form)) in names.values():
                lastdef[_name(_head(form))] = j
        keep = [j for j in range(len(out)) if j not in lastdef.values()]
        return [out[j] for j in keep], {n: prov[j] for n, j in
                                        enumerate(keep)}
    return out, prov


#: Keywords whose FIRST head argument names a role: the game is asked
#: about them only for its roles.
_B3_ROLE_HEADS = ('legal', 'goal', 'sees')
#: The most copies `role_cases` makes of one rule.
ROLE_CASES_MAX = 16


def _b3_role_variables(form, role_heads):
    """Variables of `form` that can only ever stand for a role: the first
    head argument of a keyword in `role_heads`, or the first argument of
    a top-level positive `does` or `role` literal of the body."""
    out = []
    head = _head(form)
    if _name(head) in role_heads and isinstance(head, tuple) and \
            len(head) > 1:
        _b3_role_var(head[1], out)
    for goal in _body(form):
        if isinstance(goal, tuple) and len(goal) > 1 and \
                goal[0] in ('does', 'role'):
            _b3_role_var(goal[1], out)
    return out


def _b3_role_var(term, out):
    if isinstance(term, str) and is_variable(term) and term not in out:
        out.append(term)


def role_cases(forms, seed=0, _lose_first=False):
    """Every rule with a variable that can only stand for a role (see
    `_b3_role_variables`) becomes one copy per assignment of the game's
    roles to those variables (at most ROLE_CASES_MAX copies; a rule that
    would need more is kept as written). A `legal`, `goal` or `sees`
    head counts only when that keyword is never read in a body, so no
    rule can see the non-role instances the original might derive.

    `_lose_first` builds the broken twin: the copy for the first
    assignment (the first role listed) is lost. (Losing the LAST copy is
    not always a bug: in a game whose last role is a chance player, its
    copies of player rules never fire.)"""
    import itertools
    roles = [f[1] for f in forms if isinstance(f, tuple) and len(f) == 2
             and f[0] == 'role' and isinstance(f[1], str)]
    read = set()
    for form in forms:
        for goal in _body(form):
            for lit, _neg in _b3_literals(goal):
                read.add(_name(lit))
    role_heads = tuple(k for k in _B3_ROLE_HEADS if k not in read)
    out, prov = [], {}
    for i, form in enumerate(forms):
        variables = _b3_role_variables(form, role_heads) \
            if _is_rule(form) and roles else []
        if not variables or len(roles) ** len(variables) > ROLE_CASES_MAX:
            prov[len(out)] = {i}
            out.append(form)
            continue
        cases = list(itertools.product(roles, repeat=len(variables)))
        if _lose_first:
            cases = cases[1:]
        for case in cases:
            copy = _b3_sub(form, dict(zip(variables, case)))
            prov[len(out)] = {i}
            out.append(_b3_rule(_head(copy), _body(copy)))
    return out, prov


#: The most facts `static_facts` writes for one helper; a helper with a
#: larger extension is kept as written.
STATIC_FACTS_MAX = 200


def _b3_match(pattern, fact, binding):
    """`binding` extended so that `pattern` equals the ground `fact`, or
    None."""
    if isinstance(pattern, str) and is_variable(pattern):
        if pattern in binding:
            return binding if binding[pattern] == fact else None
        extended = dict(binding)
        extended[pattern] = fact
        return extended
    if isinstance(pattern, tuple):
        if not isinstance(fact, tuple) or len(pattern) != len(fact):
            return None
        for part, value in zip(pattern, fact):
            binding = _b3_match(part, value, binding)
            if binding is None:
                return None
        return binding
    return binding if pattern == fact else None


class _B3Unsafe(Exception):
    """A static rule left a variable unbound: it is not materialised."""


def _b3_derive(form, extension):
    """Every ground head `form` derives from `extension` ({name: set of
    ground facts}): its positive literals joined in order, then its
    `distinct` and negated literals checked once ground."""
    bindings = [{}]
    checks = []
    for goal in _body(form):
        if goal[0] in ('distinct', 'not'):
            checks.append(goal)
            continue
        bindings = [extended for b in bindings
                    for fact in extension.get(_name(goal), ())
                    for extended in [_b3_match(goal, fact, b)]
                    if extended is not None]
    out = set()
    for binding in bindings:
        ok = True
        for goal in checks:
            ground = _b3_sub(goal, binding)
            if _b3_has_variable(ground):
                raise _B3Unsafe(form)
            if ground[0] == 'distinct':
                ok = ground[1] != ground[2]
            else:
                ok = ground[1] not in extension.get(_name(ground[1]), ())
            if not ok:
                break
        if ok:
            head = _b3_sub(_head(form), binding)
            if _b3_has_variable(head):
                raise _B3Unsafe(form)
            out.add(head)
    return out


def _b3_static_extensions(forms):
    """({helper: its ground extension}, {helper: [rule index]}) for every
    helper whose rules read only stored constants: ground facts (of fact
    tables, of `role`, or of the helper itself), other such helpers,
    `distinct`, and negated fact tables. Recursion is allowed (the
    extension is a least fixpoint). A helper whose extension exceeds
    STATIC_FACTS_MAX or whose rule leaves a variable unbound is left
    out, and the rest recomputed without it."""
    facts, rules = {}, {}
    for i, form in enumerate(forms):
        name = _name(_head(form))
        if name is None:
            continue
        if _is_rule(form):
            if name not in _B3_KEYWORDS:
                rules.setdefault(name, []).append(i)
        elif name == 'role' or name not in _B3_KEYWORDS:
            facts.setdefault(name, set()).add(form)
    base = set(facts) - set(rules)

    def readable(goal, static):
        if not isinstance(goal, tuple) or not goal:
            return False
        if goal[0] == 'distinct':
            return True
        if goal[0] == 'not':
            return _name(goal[1]) in base
        return goal[0] not in ('or', 'and') and \
            (goal[0] in base or goal[0] in static)

    static = set(rules)
    while True:
        changed = True
        while changed:
            changed = False
            for name in sorted(static):
                if not all(_body(forms[i]) and
                           all(readable(g, static) for g in _body(forms[i]))
                           for i in rules[name]):
                    static.discard(name)
                    changed = True
        extension = {n: set(f) for n, f in facts.items()}
        for name in static:
            extension.setdefault(name, set())
        try:
            grew = True
            while grew:
                grew = False
                for name in sorted(static):
                    for i in rules[name]:
                        new = _b3_derive(forms[i], extension) - \
                            extension[name]
                        if new:
                            extension[name] |= new
                            grew = True
                    if len(extension[name]) > STATIC_FACTS_MAX:
                        raise _B3Unsafe(name)
        except _B3Unsafe as error:
            culprit = error.args[0]
            name = culprit if isinstance(culprit, str) else \
                _name(_head(culprit))
            static.discard(name)
            continue
        return ({n: extension[n] for n in static},
                {n: rules[n] for n in static})


def static_facts(forms, seed=0, _lose_half=False):
    """Every helper whose rules read only stored constants (see
    `_b3_static_extensions`) has its rules replaced by the ground facts
    they derive: its extension, written out. The new facts, in a fixed
    order, stand where the helper's first rule stood; facts it already
    had stay where they were.

    `_lose_half` builds the broken twin: each written-out helper loses
    every second new fact, starting with the first. (Losing only the
    first fact was tried first; on othello4, connect_four and
    peg_solitaire that fact is never read in the sampled play, and
    `verify` rightly accepted it.)"""
    extensions, rules = _b3_static_extensions(forms)
    if not extensions:
        return _b3_unchanged(forms)
    first = {rules[n][0]: n for n in extensions}
    dropped = {i for n in extensions for i in rules[n]}
    full = _b3_base(forms)
    full.update(extensions)
    derived_by = {i: _b3_derive(forms[i], full) for i in dropped}
    out, prov = [], {}
    for i, form in enumerate(forms):
        if i in first:
            name = first[i]
            old = {f for f in forms if not _is_rule(f) and
                   _name(f) == name}
            new = sorted(extensions[name] - old, key=repr)
            if _lose_half:
                new = new[1::2]
            for fact in new:
                prov[len(out)] = {r for r in rules[name]
                                  if fact in derived_by[r]}
                out.append(fact)
        if i in dropped:
            continue
        prov[len(out)] = {i}
        out.append(form)
    return out, prov


def _b3_base(forms):
    """{name: its ground facts} for every name with ground facts."""
    out = {}
    for form in forms:
        if not _is_rule(form):
            out.setdefault(_name(form), set()).add(form)
    return out


BLIND3_FUNCTIONS = {
    'negated_cases': negated_cases,
    'split_join': split_join,
    'dead_copy': dead_copy,
    'specialize_args': specialize_args,
    'role_cases': role_cases,
    'static_facts': static_facts,
}

#: The deliberately broken twin of each family, for the tests: `verify`
#: must reject every one.
BLIND3_BROKEN = {
    'negated_cases': lambda forms, seed=0: negated_cases(
        forms, seed, _flip_last_case=True),
    'split_join': lambda forms, seed=0: split_join(
        forms, seed, _no_equality=True),
    'dead_copy': lambda forms, seed=0: dead_copy(forms, seed, _flip=True),
    'specialize_args': lambda forms, seed=0: specialize_args(
        forms, seed, _lose_last=True),
    'role_cases': lambda forms, seed=0: role_cases(
        forms, seed, _lose_first=True),
    'static_facts': lambda forms, seed=0: static_facts(
        forms, seed, _lose_half=True),
}


def rewrite(name, forms, seed=0):
    """(new forms, provenance) for one named rewrite (the blind ones,
    #535 and the third set, are found by name too)."""
    if name in FUNCTIONS:
        function = FUNCTIONS[name]
    elif name in BLIND_FUNCTIONS:
        function = BLIND_FUNCTIONS[name]
    else:
        function = BLIND3_FUNCTIONS[name]
    return function(list(forms), seed=seed)


def state_map(name, forms):
    """How a rewrite renames state facts (identity except `scramble`)."""
    if name != 'scramble':
        return lambda state: state
    rename = rename_symbols

    def mapped(state):
        return frozenset(rename([fact])[0] for fact in state)

    return mapped


def to_text(forms):
    from ggp.infix import forms_to_infix_lines
    return '\n'.join(forms_to_infix_lines(forms)) + '\n'


def verify(name, text, states, seed=0):
    """Problems (strings) where the rewrite's behaviour differs from the
    original's on `states`. Empty means behaviour is preserved there."""
    from ggp.infix import parse_infix

    from lgref.bench import wellformed

    forms = parse_infix(text)
    new_forms, _prov = rewrite(name, forms, seed)
    mapping = state_map(name, forms)
    rename_move = (lambda m: m) if name != 'scramble' else (
        lambda m: rename_symbols([m])[0])
    original = wellformed.open_game(text)
    rewritten = wellformed.open_game(to_text(new_forms))
    roles = {r: rename_move(r) for r in original.roles}
    problems = []
    if sorted(roles.values()) != sorted(rewritten.roles):
        problems.append('roles differ')
        return problems
    state_only = mapping

    def mapping(state):
        """The rewrite's position for `state`: its facts renamed and,
        for a GDL-III position, its play history renamed into the
        rewritten game's roles and moves, in that game's role order
        (#513)."""
        facts = state_only(state)
        if not isinstance(state, wellformed.Position):
            return facts
        history = []
        for joint in state.history:
            moved = dict((roles[r], rename_move(m)) for r, m in joint)
            history.append(tuple((r, moved.get(r))
                                 for r in rewritten.roles))
        return wellformed.Position(facts, history)
    if mapping(frozenset(original.state)) != frozenset(rewritten.state):
        problems.append('initial state differs')
    for state in states:
        wellformed.at(original, state)
        wellformed.at(rewritten, mapping(state))
        if original.is_terminal() != rewritten.is_terminal():
            problems.append('terminal differs')
            continue
        legal = {}
        for role in original.roles:
            mine = sorted(map(rename_move, original.legal_moves(role)),
                          key=repr)
            theirs = sorted(rewritten.legal_moves(roles[role]), key=repr)
            if mine != theirs:
                problems.append('legal moves of {} differ'.format(role))
            legal[role] = original.legal_moves(role)
        if original.is_terminal():
            for role in original.roles:
                a = wellformed.goal_values(original, role)
                b = wellformed.goal_values(rewritten, roles[role])
                if a != b:
                    problems.append('goal of {} differs'.format(role))
            continue
        import itertools
        for joint in itertools.product(*[legal[r] for r in original.roles]):
            moves = dict(zip(original.roles, joint))
            after = wellformed.successor(original, state, moves)
            renamed = {roles[r]: rename_move(m) for r, m in moves.items()}
            other = wellformed.successor(rewritten, mapping(state), renamed)
            if mapping(after) != other:
                problems.append('successor differs')
            # GDL-II: what each role is told must survive the rewrite
            # too (the validation pass found `verify` blind to `sees`).
            for role in original.roles:
                wellformed.at(original, state)
                wellformed.at(rewritten, mapping(state))
                told = frozenset(rename_move(p) for p in
                                 original.percepts(role, moves))
                if told != rewritten.percepts(roles[role], renamed):
                    problems.append('percepts of {} differ'.format(role))
    return problems
