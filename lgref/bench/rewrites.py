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


# ---- second blind set (#547) ---------------------------------------------
#
# Four more behaviour-preserving families, written on 2026-12-16 by an
# agent that never saw the grouping method, its code or any of its
# outputs, from GDL keywords and rule shapes only. Like the first blind
# set they live in their own list and table, out of every earlier list;
# `rewrite` and `verify` find them by name.
#
#   chain_body      a rule with three or more body literals becomes a
#                   chain of helpers, each adding one literal to the
#                   previous link: L1, then link1 & L2, ..., and the
#                   original head reads the last link and the last
#                   literal
#   constant_table  every constant argument of a rule (head and body)
#                   becomes a fresh variable, bound by a one-fact table
#                   written for that rule and read first in its body
#   negation_union  two or more negated literals of a rule over the same
#                   variables, ~A & ~B, become one negated call
#                   ~anyof(V) to a helper defined by A and by B
#                   (De Morgan: not A and not B = not (A or B))
#   pack_args       every helper of arity two or more takes its
#                   arguments packed into one compound term, p(a,b,c)
#                   becoming p(tup(a,b,c)), at every definition and call
#
# Exactness: `chain_body` splits a conjunction at points where every
# variable needed later is passed on, so each link holds exactly when
# its prefix of the body does; `constant_table` binds each new variable
# to the one constant it replaced, before any literal reads it;
# `negation_union` is De Morgan over a helper whose definitions are the
# negated literals themselves; `pack_args` is a bijection on the helper's
# argument tuples, applied at every place the helper is defined or read.
# No statement is pure plumbing: every new statement holds content of
# exactly one original rule, which is its provenance. A literal that
# contains `knows` (GDL-III) is never moved or rewritten: no development
# game uses it, so `verify` could not check such a change.

BLIND2_REWRITES = ('chain_body', 'constant_table', 'negation_union',
                   'pack_args')

_CHECKS = ('not', 'distinct')


def _is_check(goal):
    return isinstance(goal, tuple) and bool(goal) and goal[0] in _CHECKS


def _vars_in_order(terms):
    """The variables of `terms`, each once, in order of first use."""
    out = []

    def walk(term):
        if is_variable(term):
            if term not in out:
                out.append(term)
        elif isinstance(term, tuple):
            for child in term:
                walk(child)

    for term in terms:
        walk(term)
    return out


def _atom(name, args):
    """A literal: a bare name in tuple form when it has no arguments."""
    return (name,) + tuple(args)


def _chainable(body):
    """A body is chained when it has three or more literals, no `or`,
    `and` or `knows`, and every check (`not`, `distinct`) reads only
    variables bound by the positive literals before it, so every prefix
    of the body is itself a safe rule body."""
    if len(body) < 3:
        return False
    bound = set()
    for goal in body:
        if isinstance(goal, tuple) and goal and goal[0] in ('or', 'and'):
            return False
        if _contains(goal, 'knows'):
            return False
        if _is_check(goal):
            if not _variables(goal) <= bound:
                return False
        else:
            _variables(goal, bound)
    return True


def chain_body(forms, seed=0):
    """Every rule with a chainable body of n >= 3 literals L1..Ln
    becomes n statements: link1(V1) :- L1, link_j(Vj) :- link_{j-1} &
    Lj, and head :- link_{n-1} & Ln. Vj is every variable of L1..Lj
    that the head or a later literal reads, in order of first use."""
    taken = _all_names(forms)
    out, provenance = [], {}
    for index, form in enumerate(forms):
        body = _body(form)
        if not _is_rule(form) or not _chainable(body):
            provenance[len(out)] = {index}
            out.append(form)
            continue
        head = _head(form)
        previous = None
        for j in range(len(body) - 1):
            needed = _variables(head)
            for goal in body[j + 1:]:
                _variables(goal, needed)
            args = [v for v in _vars_in_order(body[:j + 1]) if v in needed]
            name = _fresh_name('link{}_{}'.format(index, j + 1), taken)
            link = _atom(name, args)
            link_body = ([previous] if previous else []) + [body[j]]
            provenance[len(out)] = {index}
            out.append(_rule(link, link_body))
            previous = link
        provenance[len(out)] = {index}
        out.append(_rule(head, [previous, body[-1]]))
    return out, provenance


def _constants(term, out):
    """Constant leaves of the argument term `term`, in order of first
    use (a function symbol is not a leaf)."""
    if isinstance(term, tuple):
        for child in term[1:]:
            _constants(child, out)
    elif isinstance(term, str) and not is_variable(term):
        if term not in out:
            out.append(term)


def _literal_constants(goal, out):
    """Constant arguments of a literal (through `not`); a literal that
    contains `knows` is left alone."""
    if _contains(goal, 'knows'):
        return
    if isinstance(goal, tuple) and goal:
        if goal[0] == 'not':
            _literal_constants(goal[1], out)
            return
        for child in goal[1:]:
            _constants(child, out)


def _replace_constants(term, mapping):
    """`term` with its constant ARGUMENT leaves replaced by `mapping`
    (function symbols and literal names are kept)."""
    if isinstance(term, tuple) and term:
        return (term[0],) + tuple(
            mapping.get(child, child) if isinstance(child, str)
            and not is_variable(child) else
            _replace_constants(child, mapping)
            for child in term[1:])
    return term


def _replace_literal_constants(goal, mapping):
    if _contains(goal, 'knows'):
        return goal
    if isinstance(goal, tuple) and goal and goal[0] == 'not':
        return ('not', _replace_literal_constants(goal[1], mapping))
    return _replace_constants(goal, mapping)


def constant_table(forms, seed=0):
    """Every rule with constant arguments (in its head or body) reads
    them from a one-fact table instead: each distinct constant c becomes
    a fresh variable V, and the table fact `table_i(c1, ..., ck)` is
    written next to the rule and read FIRST in its body, so every V is
    bound to its constant before anything reads it."""
    taken = _all_names(forms)
    out, provenance = [], {}
    for index, form in enumerate(forms):
        if not _is_rule(form):
            provenance[len(out)] = {index}
            out.append(form)
            continue
        head, body = _head(form), _body(form)
        constants = []
        _literal_constants(head, constants)
        for goal in body:
            _literal_constants(goal, constants)
        if not constants:
            provenance[len(out)] = {index}
            out.append(form)
            continue
        used = _variables(form)
        mapping, number = {}, 0
        for constant in constants:
            while True:
                number += 1
                var = '?k{}'.format(number)
                if var not in used:
                    break
            mapping[constant] = var
        name = _fresh_name('table{}'.format(index), taken)
        fact = _atom(name, constants)
        read = _atom(name, [mapping[c] for c in constants])
        new_head = _replace_literal_constants(head, mapping)
        new_body = [read] + [_replace_literal_constants(g, mapping)
                             for g in body]
        provenance[len(out)] = {index}
        out.append(fact)
        provenance[len(out)] = {index}
        out.append(_rule(new_head, new_body))
    return out, provenance


def negation_union(forms, seed=0):
    """In every rule, each set of two or more negated literals ~A1 ..
    ~Ak (top level, no `knows`) whose inner literals read exactly the
    same variables V becomes ONE negated call ~anyof(V), placed where
    the last of them stood; `anyof(V) :- Aj` is written for each j,
    right after the rule (De Morgan)."""
    taken = _all_names(forms)
    out, provenance = [], {}
    for index, form in enumerate(forms):
        body = _body(form)
        groups = {}
        for position, goal in enumerate(body):
            if (isinstance(goal, tuple) and goal and goal[0] == 'not'
                    and not _contains(goal, 'knows')):
                key = frozenset(_variables(goal[1]))
                groups.setdefault(key, []).append(position)
        groups = sorted((p for p in groups.values() if len(p) >= 2),
                        key=lambda p: p[0])
        if not _is_rule(form) or not groups:
            provenance[len(out)] = {index}
            out.append(form)
            continue
        replace, drop, helpers_out = {}, set(), []
        for positions in groups:
            inners = [body[p][1] for p in positions]
            args = _vars_in_order(inners)
            name = _fresh_name('anyof{}_{}'.format(index, len(replace) + 1),
                               taken)
            call = _atom(name, args)
            for inner in inners:
                helpers_out.append(_rule(call, [inner]))
            drop.update(positions[:-1])
            replace[positions[-1]] = ('not', call)
        new_body = [replace.get(p, goal) for p, goal in enumerate(body)
                    if p not in drop]
        for statement in [_rule(_head(form), new_body)] + helpers_out:
            provenance[len(out)] = {index}
            out.append(statement)
    return out, provenance


def _literal_sites(form):
    """Every literal of a statement: its head, its body literals, and
    the literals under `not`, `or` and `and`."""
    sites = [_head(form)]

    def body_literal(goal):
        if isinstance(goal, tuple) and goal and goal[0] in (
                'not', 'or', 'and'):
            for child in goal[1:]:
                body_literal(child)
        else:
            sites.append(goal)

    for goal in _body(form):
        body_literal(goal)
    return sites


def _count_named(term, name):
    """How many compound terms named `name` occur in `term`."""
    if isinstance(term, tuple) and term:
        own = 1 if term[0] == name else 0
        return own + sum(_count_named(child, name) for child in term[1:])
    return 0


def packable(forms):
    """{helper: arity} for every helper of one arity >= 2 that occurs
    only as a literal (never inside a term, e.g. a move or `knows`)."""
    out = {}
    for name in helpers(forms):
        arities, at_sites, everywhere = set(), 0, 0
        for form in forms:
            for site in _literal_sites(form):
                if isinstance(site, tuple) and site and site[0] == name:
                    arities.add(len(site) - 1)
                    at_sites += 1
                elif site == name:
                    arities.add(0)
            everywhere += _count_named(form, name)
        if (len(arities) == 1 and min(arities) >= 2
                and at_sites == everywhere):
            out[name] = min(arities)
    return out


def _pack_literal(goal, names, functor):
    if isinstance(goal, tuple) and goal:
        if goal[0] in ('not', 'or', 'and'):
            return (goal[0],) + tuple(_pack_literal(g, names, functor)
                                      for g in goal[1:])
        if goal[0] in names:
            return (goal[0], (functor,) + tuple(goal[1:]))
    return goal


def pack_args(forms, seed=0):
    """Every packable helper p/n (n >= 2) becomes p/1: p(a1, .., an) is
    written p(tup(a1, .., an)) in every definition and at every call,
    with one fresh function symbol `tup` for all of them."""
    names = packable(forms)
    if not names:
        return list(forms), _identity(forms)
    functor = _fresh_name('tup', _all_names(forms))
    out = []
    for form in forms:
        head = _pack_literal(_head(form), names, functor)
        if _is_rule(form):
            out.append(_rule(head, [_pack_literal(g, names, functor)
                                    for g in _body(form)]))
        else:
            out.append(head)
    return out, _identity(forms)


BLIND2_FUNCTIONS = {
    'chain_body': chain_body,
    'constant_table': constant_table,
    'negation_union': negation_union,
    'pack_args': pack_args,
}


def rewrite(name, forms, seed=0):
    """(new forms, provenance) for one named rewrite (the blind ones,
    #535 and #547, are found by name too)."""
    if name in FUNCTIONS:
        function = FUNCTIONS[name]
    elif name in BLIND_FUNCTIONS:
        function = BLIND_FUNCTIONS[name]
    else:
        function = BLIND2_FUNCTIONS[name]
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
