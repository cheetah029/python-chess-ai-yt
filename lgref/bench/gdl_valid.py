"""Is a description valid GDL? The static conditions of the specification (Love, Hinrichs, Haley, Schkufza, Genesereth:
General Game Playing: Game Description Language Specification), read from the text alone (#663).

`wellformed` asks whether a description plays as it should in OUR reasoner, which accepts rules that a standard GDL
reasoner refuses. This module asks nothing of any reasoner. The conditions:

  unsafe      every variable of a rule, in the head, under `~` or in `distinct`, is in a positive condition that is a
              relation; in every branch of an `or`. A fact has no variables.
              (`knows` is taken for such a condition. That is an assumption: the GDL-III papers were not checked for it.)
  arity       a relation has one number of arguments.
  undefined   a relation that a rule uses is defined.
  keyword     `true`, `does`, `distinct` (and `knows` of GDL-III) are never defined; `role` holds only facts; `init` and `next` are in no body;
              `init` depends on neither `true` nor `does`; `legal`, `goal` and `terminal` do not depend on `does`.
  negation    no relation depends on its own negation (the rules are stratified).
  recursion   in a rule of a relation that uses itself, directly or through others, each argument of the condition that
              leads back is ground, an argument of the head, or an argument of a condition that does not lead back.

Not checked, because the text alone cannot show it: that every game ends, that players always have a move, and that
payoffs are there and only rise (`wellformed` samples these). `python -m lgref.bench.gdl_valid FILE ...` reports each fault.
"""
import collections
import sys

DEFINED_BY_MANAGER = frozenset({'true', 'does', 'distinct', 'knows'})       # `knows`: GDL-III, games of knowledge
CONNECTIVES = frozenset({'not', 'and', 'or'})
NOT_BEFORE = (('init', ('true', 'does')), ('legal', ('does',)), ('goal', ('does',)), ('terminal', ('does',)))

Fault = collections.namedtuple('Fault', 'kind statement what')


class InvalidGDL(ValueError):
    """A description that breaks the specification."""


def _name(term):
    return term if isinstance(term, str) else term[0]


def _args(term):
    return () if isinstance(term, str) else term[1:]


def variables(term):
    if isinstance(term, str):
        return {term} if term.startswith('?') else set()
    return set().union(*map(variables, term)) if term else set()


def _parts(form):
    """(head, conditions) of a statement; a fact has none."""
    return (form[1], tuple(form[2:])) if isinstance(form, tuple) and form[0] == '<=' else (form, ())


def bound(conditions):
    """The variables that these conditions, taken together, give a value."""
    out = set()
    for goal in conditions:
        name = _name(goal)
        if name == 'and':
            out |= bound(goal[1:])
        elif name == 'or':
            out |= set.intersection(*(bound((branch,)) for branch in goal[1:]))
        elif name not in ('not', 'distinct'):
            out |= variables(goal)
    return out


def unbound(form):
    """The variables of a statement that no positive condition gives a value."""
    head, body = _parts(form)
    return (variables(head) | variables(body)) - bound(body)


def _atoms(conditions, denied=False):
    """(condition, whether it is denied) for every condition inside `~`, `and` and `or`."""
    for goal in conditions:
        name = _name(goal)
        if name in CONNECTIVES:
            yield from _atoms(goal[1:], denied != (name == 'not'))
        else:
            yield goal, denied


def faults(forms):
    """Every fault of a description, as `Fault(kind, position of the statement or None, what is wrong)`."""
    out, arity, uses = [], collections.defaultdict(dict), collections.defaultdict(dict)
    parts = [_parts(f) for f in forms]
    defined = {_name(head) for head, _body in parts}
    for i, (head, body) in enumerate(parts):
        free = unbound(forms[i])
        if free:
            out.append(Fault('unsafe', i, 'no positive condition gives a value to ' + ', '.join(sorted(free))))
        name = _name(head)
        if name in DEFINED_BY_MANAGER | CONNECTIVES:
            out.append(Fault('keyword', i, '%s cannot be defined' % name))
        if name == 'role' and body:
            out.append(Fault('keyword', i, 'role is given by facts only'))
        arity[name].setdefault(len(_args(head)), i)
        for goal, denied in _atoms(body):
            used = _name(goal)
            arity[used].setdefault(len(_args(goal)), i)
            uses[name].setdefault((used, denied), i)
            if used in ('init', 'next'):
                out.append(Fault('keyword', i, '%s cannot be a condition' % used))
            elif used not in defined | DEFINED_BY_MANAGER:
                out.append(Fault('undefined', i, '%s is not defined' % used))
    for name, sizes in sorted(arity.items()):
        if len(sizes) > 1 and name != 'knows':              # common knowledge has one argument less
            out.append(Fault('arity', max(sizes.values()), '%s has %s arguments' % (name, ' and '.join(map(str, sorted(sizes))))))

    def reached(start):
        found, todo = set(), [start]
        while todo:
            for used, _denied in uses.get(todo.pop(), ()):
                if used not in found:
                    found.add(used)
                    todo.append(used)
        return found
    after = {name: reached(name) for name in list(uses)}

    def leads_back(used, name):
        return used == name or name in after.get(used, ())
    for name, used in sorted(uses.items()):
        for (other, denied), i in sorted(used.items(), key=lambda x: (x[1], x[0])):
            if denied and leads_back(other, name):
                out.append(Fault('negation', i, '%s depends on its own negation through %s' % (name, other)))
    for name, never in NOT_BEFORE:
        for used in never:
            if used in after.get(name, ()):
                out.append(Fault('keyword', None, '%s depends on %s' % (name, used)))
    for i, (head, body) in enumerate(parts):
        name, positive = _name(head), [goal for goal, denied in _atoms(body) if not denied]
        back = [goal for goal in positive if leads_back(_name(goal), name)]
        given = set(_args(head)).union(*(_args(g) for g in positive if g not in back and _name(g) != 'distinct'))
        for goal in back:
            for arg in _args(goal):
                if variables(arg) and arg not in given:
                    out.append(Fault('recursion', i, 'an argument of %s may grow without end' % _name(goal)))
    return out


def require(forms, what='the description'):
    """`forms`, or `InvalidGDL` with every fault."""
    found = faults(forms)
    if found:
        raise InvalidGDL('%s is not valid GDL:\n' % what + '\n'.join(
            '  %s, statement %s: %s' % (f.kind, '-' if f.statement is None else f.statement, f.what) for f in found))
    return forms


def main(paths):
    from ggp.infix import parse_infix
    bad = 0
    for path in paths:
        with open(path) as handle:
            found = faults(parse_infix(handle.read()))
        bad += bool(found)
        print('%s: %s' % (path, 'no fault found' if not found else '%d faults' % len(found)))
        for f in found:
            print('  %-9s statement %s: %s' % (f.kind, f.statement, f.what))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
