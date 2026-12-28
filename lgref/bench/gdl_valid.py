"""Is a description valid GDL? The conditions on its text, read from the text alone (#663).

`wellformed` asks whether a description plays as it should in OUR reasoner, which accepts rules that a standard GDL
reasoner refuses. This module asks nothing of any reasoner. Sources: Ruan and Thielscher, UNSW-CSE-TR-201213 (2012),
Definition 1, which restates Love and others, LG-2006-01, for GDL and GDL-II; Thielscher, GDL-III (IJCAI 2017), section 3.

  unsafe      every variable of a rule, in the head, under `~` or in `distinct`, is in a positive condition that is a
              relation. A rule with `or` is one rule for each choice of branches, here and under `recursion`. A fact has
              no variables. A positive `knows` is such a condition: in
              the paper's own Muddy Children only `knows` gives `legal(C, say(yes))` its variable.
  arity       a relation has one number of arguments, a keyword the one that GDL gives it.
  undefined   a relation that a rule uses is defined. (Not in the definition: such a relation is just empty. It is nearly
              always a slip, so it is reported.)
  keyword     `true`, `does`, `distinct` (and `knows`) are never defined; `role` holds only facts; `init`, `next` and
              `sees` are in no body; `init` does not depend on `true`, `does`, `legal`, `terminal` or `goal`; `legal`,
              `goal` and `terminal` do not depend on `does`; `~` denies one relation, not a whole formula; no keyword is
              a term, as in `init(true(a))`; `knows` is about a defined relation, not about a keyword.
  negation    no relation depends on its own negation (the rules are stratified).
  recursion   in a rule of a relation that uses itself, directly or through others, each argument of the condition that
              leads back is ground, an argument of the head, or an argument of a condition that does not lead back.
  knowledge   what is known does not depend on knowing it, directly or through others.
  payoff      a payoff that is no variable is a whole number from 0 to 100.

What is known counts as used by the rule that asks for it: `legal` may not depend on `does` through it either.

Not checked: that there are players, moves and an ending at all (part of a description may be tested alone). Not checked,
because the text alone cannot show it: that every game ends, that players always have a move, and that each
player has one payoff at the end (`wellformed` samples these). `python -m lgref.bench.gdl_valid FILE ...` reports each fault.
"""
import collections
import sys

DEFINED_BY_MANAGER = frozenset({'true', 'does', 'distinct', 'knows'})       # `knows`: GDL-III, games of knowledge
CONNECTIVES = frozenset({'not', 'and', 'or'})
ARITIES = {'role': (1,), 'init': (1,), 'true': (1,), 'next': (1,), 'legal': (2,), 'does': (2,), 'goal': (2,), 'sees': (2,),
           'terminal': (0,), 'distinct': (2,), 'knows': (1, 2)}
NOT_BEFORE = (('init', ('true', 'does', 'legal', 'terminal', 'goal')), ('legal', ('does',)), ('goal', ('does',)), ('terminal', ('does',)))

KEYWORDS = frozenset(ARITIES) | CONNECTIVES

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


def alternatives(conditions):
    """The conditions without `and` and `or`: a tuple for each choice of branches."""
    out = [()]
    for goal in conditions:
        name = _name(goal)
        ways = alternatives(goal[1:]) if name == 'and' else [way for branch in goal[1:] for way in alternatives((branch,))] \
            if name == 'or' else [(goal,)]
        out = [before + way for before in out for way in ways]
    return out


def unbound(form):
    """The variables of a statement that, for some choice of branches, no positive condition gives a value."""
    head, body = _parts(form)
    return set().union(*((variables(head) | variables(way)) - set().union(
        *(variables(goal) for goal in way if _name(goal) not in ('not', 'distinct'))) for way in alternatives(body)))


def _nested_keyword(term, top=True):
    """A keyword used as a term inside `term`, or None."""
    if isinstance(term, str):
        return None
    if not top and term[0] in KEYWORDS:
        return term[0]
    return next((found for part in term[1:] for found in [_nested_keyword(part, False)] if found), None)


def _atoms(conditions, denied=False):
    """(condition, whether it is denied) for every condition inside `~`, `and` and `or`."""
    for goal in conditions:
        name = _name(goal)
        if name in CONNECTIVES:
            yield from _atoms(goal[1:], denied != (name == 'not'))
        else:
            yield goal, denied


def _denies_formula(goal):
    """Whether a `~` in the condition stands before `and`, `or` or another `~`."""
    return _name(goal) in CONNECTIVES and any(
        _name(goal) == 'not' and _name(part) in CONNECTIVES or _denies_formula(part) for part in _args(goal))


def _known(goal):
    """The condition that a `knows` is about."""
    return goal[-1] if _name(goal) == 'knows' and _args(goal) else None


def faults(forms):
    """Every fault of a description, as `Fault(kind, position of the statement or None, what is wrong)`."""
    out, arity, uses = [], collections.defaultdict(dict), collections.defaultdict(dict)
    parts, known = [_parts(f) for f in forms], {}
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
        if name == 'goal' and len(_args(head)) == 2 and not (isinstance(head[2], str) and (
                head[2].startswith('?') or head[2].isascii() and head[2].isdigit() and int(head[2]) <= 100)):
            out.append(Fault('payoff', i, '%s is no whole number from 0 to 100' % (head[2],)))
        if any(_denies_formula(goal) for goal in body):
            out.append(Fault('keyword', i, '~ denies a whole formula'))
        conditions = list(_atoms(body))
        for goal, denied in conditions:                     # what is known is used too, and may itself be `knows`
            if _known(goal) is not None:
                known.setdefault((name, _name(_known(goal))), i)
                conditions.append((_known(goal), denied))
        for term in [head] + [goal for goal, _denied in conditions if _name(goal) != 'knows']:
            if _nested_keyword(term):
                out.append(Fault('keyword', i, '%s is used as a term' % _nested_keyword(term)))
        for goal, _denied in conditions:
            if _known(goal) is not None and _name(_known(goal)) in KEYWORDS:
                out.append(Fault('keyword', i, 'knows is about a defined relation, not about %s' % _name(_known(goal))))
        for goal, denied in conditions:
            used = _name(goal)
            arity[used].setdefault(len(_args(goal)), i)
            uses[name].setdefault((used, denied), i)
            if used in ('init', 'next', 'sees'):
                out.append(Fault('keyword', i, '%s cannot be a condition' % used))
            elif used not in defined | DEFINED_BY_MANAGER:
                out.append(Fault('undefined', i, '%s is not defined' % used))
    for name, sizes in sorted(arity.items()):
        for size in set(sizes) - set(ARITIES.get(name, sizes)):
            out.append(Fault('arity', sizes[size], '%s with %d arguments' % (name, size)))
        if len(sizes) > 1 and name not in ARITIES:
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
    for (name, about), i in sorted(known.items(), key=lambda x: (x[1], x[0])):
        if leads_back(about, name):
            out.append(Fault('knowledge', i, '%s depends on knowing %s, which depends on %s' % (name, about, name)))
    for name, never in NOT_BEFORE:
        for used in never:
            if used in after.get(name, ()):
                out.append(Fault('keyword', None, '%s depends on %s' % (name, used)))
    for i, (head, body) in enumerate(parts):
        name, grows = _name(head), set()
        for way in alternatives(body):
            positive = [goal for goal in way if _name(goal) != 'not']
            back = [goal for goal in positive if leads_back(_name(goal), name)]
            given = set(_args(head)).union(*(_args(g) for g in positive if g not in back and _name(g) != 'distinct'))
            grows |= {_name(goal) for goal in back for arg in _args(goal) if variables(arg) and arg not in given}
        out += [Fault('recursion', i, 'an argument of %s may grow without end' % used) for used in sorted(grows)]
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
