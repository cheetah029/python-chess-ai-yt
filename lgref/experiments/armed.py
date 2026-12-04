"""Consequences ARMED against a move: `next` rules relaxed over `does`.

Issue #460, declared before this code in
`docs/armed-relaxations-declaration.md` (the claim, the cost limit and
the race rule are there).

THE GAP, from the user's own game against V7. The real losses were
pins: a bishop teleports onto a diagonal holding an enemy piece, and
that piece can then not move without being captured on the bishop's
next turn. The GDL features (`gdl.features`, read through
`gdl_engine`) see the state's fluents, and a pin is not a fluent. The
description says it only as a CONSEQUENCE of a move:

    next(reactive_armed(BF,BR,TF,TR)) :- does(MOVER,move(PIECE,FF,FR,TF,TR))
        & distinct(PIECE,boulder) & opponent(MOVER,ENEMY)
        & true(cell(BF,BR,ENEMY,bishop)) & bishop_diag_los(BF,BR,FF,FR)
        & ~turn_captures_at(BF,BR)

THE RELAXATION. Drop the `does` literal and ask what is left of the
body in the CURRENT state, with the move's variables bound by the state
instead of by a move. What binds them is read from the description
too: the `legal` rules for that move say which state a move like it
starts from -- `legal(PLAYER,move(king,FF,FR,TF,TR)) :- ...
true(cell(FF,FR,PLAYER,king)) ...` -- and that GUARD replaces `does`.
The rule above, guarded by the king's legal rule, then reads "a king of
MOVER stands at (FF,FR) on the diagonal line of sight of an enemy
bishop": the king is pinned. Nothing here knows what a bishop, a king
or a pin is.

PRECISELY, for every `next` rule with exactly one `does(R, M)` literal
and every `legal` rule whose head unifies with `legal(R, M)`:

1. GUARD: the legal rule's positive `true(...)` literals that mention a
   variable of the move other than the role (where the move starts),
   plus any other literal of the legal rule whose variables those bind
   and that does not depend on `does` (`queen_los(QF,QR,EF,ER)`, "not
   frozen"). A literal naming an unbound part of the move -- the
   destination, the choice not yet made -- is dropped, and so is one
   naming only the role (`true(control(P))`): a pin matters to the side
   NOT to move as much as to the side to move. No guard, no rule.
2. REST: the next rule's other literals, minus every literal whose
   relation depends on `does` (it describes the move being made) and
   every literal naming an unbound move variable; and only those
   CONNECTED to the move through a chain of positive relations from
   the guard's move variables. `distinct` and `not` link nothing; they
   are kept as filters when their variables are already linked.
3. SOMETHING BESIDES THE MOVER: REST must read the state at a variable
   the guard does not bind, in a fluent other than one the guard
   already reads (a literal of the same relation that agrees with a
   guard literal wherever both are bound is the same fluent instance,
   e.g. the queen's own form carried along with it). Otherwise the
   relaxation only re-counts what the fluent features count.
4. COUNT: the number of distinct groundings of GUARD & REST.
5. OWNER: the role R, the side whose move would trigger the
   consequence. NAME: `armed:<next fluent>|<action>[.<constant>...]`,
   the constants being the unified move term's, which come from the
   description (`move.king`). Rules sharing a name are summed.

NO ORDERING, NO SIGN, as `gdl.relaxations` insists: each count is its
own feature, and whether being pinned is bad is for the learner to
find. Every name gets an explicit zero for every role.

COST. The relaxed rules are compiled by `ggp.fast` with ONLY the rules
they depend on, and every state-dependent relation they read is
evaluated on demand, so a state computes the diagonals of the squares
a bishop stands on rather than all 64. Answers are REMEMBERED ACROSS
STATES (`_Remembering`) and forgotten exactly when a fact they read
changes, and each rule is cut into a chain of such answers
(`Armed._chain`), so a search's next sibling position recomputes only
what its move touched. None of this changes a count; the tests compare
every remembered count with the state evaluated on its own.
"""

import collections

from ggp import fast
from ggp.kb import canonical

#: Prefix of every feature this module writes.
PREFIX = 'armed:'


def _is_var(term):
    return isinstance(term, str) and term.startswith('?')


def _vars(term, out=None):
    out = [] if out is None else out
    if _is_var(term):
        if term not in out:
            out.append(term)
    elif isinstance(term, (tuple, list)):
        for item in term:
            _vars(item, out)
    return out


def _pred(literal):
    if isinstance(literal, tuple) and literal:
        if literal[0] == 'not' and len(literal) == 2:
            return _pred(literal[1])
        return literal[0]
    return literal


def _rename(term, suffix):
    if _is_var(term):
        return term + suffix
    if isinstance(term, tuple):
        return tuple(_rename(item, suffix) for item in term)
    if isinstance(term, list):
        return [_rename(item, suffix) for item in term]
    return term


def _walk(term, env):
    while _is_var(term) and term in env:
        term = env[term]
    return term


def _unify(a, b, env):
    a, b = _walk(a, env), _walk(b, env)
    if a == b:
        return env
    if _is_var(a):
        out = dict(env)
        out[a] = b
        return out
    if _is_var(b):
        out = dict(env)
        out[b] = a
        return out
    if (isinstance(a, tuple) and isinstance(b, tuple)
            and len(a) == len(b)):
        for x, y in zip(a, b):
            env = _unify(x, y, env)
            if env is None:
                return None
        return env
    return None


def _subst(term, env):
    term = _walk(term, env)
    if isinstance(term, tuple):
        return tuple(_subst(item, env) for item in term)
    return term


def _rules(kb):
    """Every rule of `kb` as (head, flat body), `or` expanded."""
    out = []
    for name in kb.all_predicates():
        for head, body in kb.rules_for(name) or ():
            for flat in fast._dnf([canonical(lit) for lit in body]):
                out.append((canonical(head), flat))
    return out


def _depends_on_does(rules):
    """Relations whose value depends, transitively, on `does`."""
    reads = collections.defaultdict(set)
    for head, body in rules:
        for literal in body:
            reads[_pred(head)].add(_pred(literal))
    found = {'does'}
    changed = True
    while changed:
        changed = False
        for name, used in reads.items():
            if name not in found and used & found:
                found.add(name)
                changed = True
    return found


def _reads_state(rules):
    """Relations whose value depends, transitively, on `true`."""
    reads = collections.defaultdict(set)
    for head, body in rules:
        for literal in body:
            reads[_pred(head)].add(_pred(literal))
    found = {'true'}
    changed = True
    while changed:
        changed = False
        for name, used in reads.items():
            if name not in found and used & found:
                found.add(name)
                changed = True
    return found


def _move_constants(term):
    """The constants of a move term, in order, as a name suffix."""
    out = []

    def walk(value):
        if isinstance(value, tuple):
            for item in value[1:]:
                walk(item)
        elif not _is_var(value):
            out.append(str(value))

    walk(term)
    return out


class Relaxed(object):
    """One relaxed rule: a feature name, the role term, a body."""

    __slots__ = ('name', 'role', 'body', 'variables', 'head', 'join')

    def __init__(self, name, role, body, head, join=None):
        self.name = name
        self.role = role
        self.body = body
        self.variables = tuple(_vars(body))
        self.head = head
        #: The same literals in the order to join them: the rest (the
        #: OTHER piece, usually rarer) before the guard. See `_eager`.
        self.join = list(join) if join is not None else list(body)

    def key(self):
        """Identity up to variable names, for de-duplication."""
        names = {}
        for index, variable in enumerate(self.variables):
            names[variable] = '?v{0}'.format(index)
        return (self.name, _subst(self.role, names),
                tuple(_subst(lit, names) for lit in self.body))


def relax(kb):
    """The relaxed rules of a description. See the module docstring."""
    rules = _rules(kb)
    on_does = _depends_on_does(rules)
    on_state = _reads_state(rules)
    legal = [(h, b) for h, b in rules if _pred(h) == 'legal']
    out, seen = [], set()
    for rule_index, (head, body) in enumerate(rules):
        if _pred(head) != 'next':
            continue
        does = [lit for lit in body
                if isinstance(lit, tuple) and lit and lit[0] == 'does']
        if len(does) != 1:
            continue
        _, role, move = does[0]
        fluent = head[1]
        for legal_index, (lhead, lbody) in enumerate(legal):
            suffix = '_L{0}'.format(legal_index)
            lhead = _rename(lhead, suffix)
            lbody = _rename(lbody, suffix)
            env = _unify(('legal', role, move), lhead, {})
            if env is None:
                continue
            move_now = _subst(move, env)
            role_now = _subst(role, env)
            role_vars = set(_vars(role_now))
            move_vars = set(_vars(move_now)) - role_vars
            guard = []
            for literal in lbody:
                if not (isinstance(literal, tuple) and literal
                        and literal[0] == 'true'):
                    continue
                bound = _subst(literal, env)
                if set(_vars(bound)) & move_vars and bound not in guard:
                    guard.append(bound)
            if not guard:
                continue
            guarded = set()
            for literal in guard:
                guarded.update(_vars(literal))
            free = move_vars - guarded
            # THE REST OF THE PRECONDITION THAT DOES NOT NAME THE CHOICE.
            # A literal of the legal rule whose variables are all bound
            # by the guard (or the role) says something about where the
            # move starts -- `queen_los(QF,QR,EF,ER)`, "not frozen" --
            # and is kept. One that names an unbound part of the move
            # (the destination) is the choice not yet made, and goes.
            # So does one that names only the role (`control`).
            for literal in lbody:
                if _pred(literal) in on_does:
                    continue
                bound = _subst(literal, env)
                names = set(_vars(bound))
                if not names & move_vars:
                    continue
                if not names <= guarded | role_vars:
                    continue
                if bound not in guard:
                    guard.append(bound)
            candidates = []
            for literal in body:
                if literal is does[0]:
                    continue
                if _pred(literal) in on_does:
                    continue
                bound = _subst(literal, env)
                if set(_vars(bound)) & free:
                    continue
                if bound in guard or bound in candidates:
                    continue
                candidates.append(bound)
            # CONNECTED TO THE MOVE, or it is not a consequence OF the
            # move. A literal sharing no variable with where the move
            # starts (through a chain of other literals; the role does
            # not count as a link, since it links everything) multiplies
            # the count by an unrelated factor -- "a pawn that could
            # move" times "any cell" -- and says nothing about the move.
            # Only a positive relation links: `distinct` and `not` are
            # filters on variables something else binds, and a filter
            # whose variables are all linked is kept as one.
            linked = (guarded & move_vars) - role_vars
            positive = [lit for lit in candidates
                        if not (isinstance(lit, tuple)
                                and lit[0] in ('not', 'distinct'))]
            rest = []
            grew = True
            while grew:
                grew = False
                for literal in positive:
                    if literal in rest:
                        continue
                    names = set(_vars(literal)) - role_vars
                    if names & linked:
                        rest.append(literal)
                        linked |= names
                        grew = True
            known = linked | role_vars | guarded
            for literal in candidates:
                if literal in rest or literal in positive:
                    continue
                if set(_vars(literal)) <= known:
                    rest.append(literal)
            rest = [lit for lit in candidates if lit in rest]
            # SOMETHING BESIDES THE MOVER. A consequence that reads only
            # the moving piece's own fluents -- its royal mark carried to
            # the destination -- re-counts a fluent the state features
            # already count. It must read the state at a variable the
            # guard does not bind: another piece, another square.
            reads = any(_another(lit, guard, guarded | role_vars,
                                 on_state) for lit in rest)
            if not reads:
                continue
            # A ROLE THE GUARD DOES NOT BIND is bound by the `role`
            # facts, so the count is per role rather than undefined.
            new_body = list(guard) + rest
            if _is_var(role_now) and role_now not in guarded and not any(
                    role_now in _vars(lit) for lit in rest
                    if not (isinstance(lit, tuple) and lit[0] in (
                        'not', 'distinct'))):
                new_body = [('role', role_now)] + new_body
            name = '{0}{1}|{2}'.format(
                PREFIX, _pred(fluent),
                '.'.join([_pred(move_now)] + _move_constants(move_now)))
            join = [lit for lit in new_body if lit not in guard] + [
                lit for lit in new_body if lit in guard]
            relaxed = Relaxed(name, role_now, new_body, fluent, join)
            key = relaxed.key()
            if key in seen:
                continue
            seen.add(key)
            out.append(relaxed)
    return out


def _is_check(literal):
    return isinstance(literal, tuple) and bool(literal) and literal[0] in (
        'not', 'distinct')


def _another(literal, guard, bound, on_state):
    """True when `literal` reads the state about something the guard
    does not already hold: a positive state-reading literal with a
    variable the guard leaves unbound, that is not the same fluent
    instance as a guard literal (same relation, equal wherever both
    are bound)."""
    if _is_check(literal) or _pred(literal) not in on_state:
        return False
    if not set(_vars(literal)) - bound:
        return False
    for held in guard:
        if _is_check(held) or len(held) != len(literal) or \
                held[0] != literal[0]:
            continue
        if held[0] == 'true':
            if not (isinstance(held[1], tuple)
                    and isinstance(literal[1], tuple)
                    and len(held[1]) == len(literal[1])
                    and held[1][0] == literal[1][0]):
                continue
            pairs = zip(held[1][1:], literal[1][1:])
        else:
            pairs = zip(held[1:], literal[1:])
        same = True
        for a, b in pairs:
            a_bound = not _is_var(a) or a in bound
            b_bound = not _is_var(b) or b in bound
            if a_bound and b_bound and a != b:
                same = False
                break
        if same:
            return False
    return True


def _eager(body, demand):
    """A join order for a relaxed body: positive literals in the given
    order, except that an on-demand relation is CALLED AS SOON AS ONE
    of its arguments is bound (and enumerates the rest), and every
    check goes in as soon as its variables are bound.

    `ggp.fast` defers an on-demand literal until all its arguments are
    bound, which is right for a check but makes a link like
    `bishop_diag_los(BF,BR,FF,FR)` a test of every (bishop, piece)
    pair, each walking its own ray. Called from the bishop's square, it
    walks each ray once. Same answers: the order of a conjunction does
    not change its groundings, and `test_on_demand_equals_forward`
    checks it."""
    def is_check(lit):
        return _is_check(lit)

    pending = list(body)
    ordered, bound = [], set()
    while pending:
        placed = False
        for lit in list(pending):
            if is_check(lit) and set(_vars(lit)) <= bound:
                ordered.append(lit)
                pending.remove(lit)
                placed = True
        if placed:
            continue
        pick = None
        for lit in pending:
            if is_check(lit):
                continue
            names = set(_vars(lit))
            if _pred(lit) in demand and (names & bound or not names):
                pick = lit
                break
        if pick is None:
            for lit in pending:
                if not is_check(lit) and _pred(lit) not in demand:
                    pick = lit
                    break
        if pick is None:
            for lit in pending:
                if not is_check(lit):
                    pick = lit
                    break
        if pick is None:
            ordered.extend(pending)
            break
        ordered.append(pick)
        pending.remove(pick)
        bound.update(_vars(pick))
    return ordered


def _demand_program(lazy):
    """A `fast.Program` that evaluates the relations in `lazy` on demand
    as well as those the compiler already must."""

    class Program(fast.Program):
        @staticmethod
        def _find_demand(raw):
            return fast.Program._find_demand(raw) | lazy

    return Program


_KEYS = {}


def _key(paths):
    """`fact -> tuple(fast._at(fact, q) for q in paths)`, compiled: the
    index key `fast.Model.table` files a fact under. None where the
    fact has no atom at a path (`fast._at` gives an empty frozenset
    there, which no lookup ever asks for, so such a fact is never an
    answer and is left out of the index)."""
    key = _KEYS.get(paths)
    if key is not None:
        return key
    shapes = set((q[0], q[2]) for q in paths if len(q) == 3)
    if len(shapes) == 1 and all(len(q) == 3 for q in paths):
        (i, n), = shapes
        picks = [q[1] for q in paths]

        def key(fact):
            if type(fact) is tuple and len(fact) > i:
                inner = fact[i]
                if type(inner) is tuple and len(inner) == n:
                    return tuple([inner[j] for j in picks])
            return None
    else:
        def key(fact):
            out = tuple([fast._at(fact, q) for q in paths])
            return None if fast._EMPTY in out else out
    _KEYS[paths] = key
    return key


class _Memory(object):
    """What `_Remembering` keeps from one state to the next.

    `answers` holds on-demand answers, and `rules` each relaxed rule's
    groundings, ALL TRUE OF THE LAST STATE. Each is filed under what it
    read (`by_lookup`, `by_member`, `by_whole`) and under the calls it
    made (`parents`), so that when the next state arrives, the facts
    that changed name exactly what to forget."""

    __slots__ = ('answers', 'rules', 'by_lookup', 'by_member', 'by_whole',
                 'parents', 'last', 'filed', 'indexes')

    def __init__(self, rules):
        self.rules = [None] * rules
        self.last = {}
        self.forget()

    def forget(self):
        """Forget everything (always safe: it is all recomputed)."""
        self.answers = {}
        self.rules = [None] * len(self.rules)
        self.by_lookup = {}     # pred -> {paths -> {values -> owners}}
        self.by_member = {}     # (pred, fact) -> owners
        self.by_whole = {}      # pred -> owners
        self.parents = {}       # call key -> owners
        self.filed = 0
        #: Indexes of the state-dependent relations, as `fast.Model`
        #: builds them, kept up to date with the changed facts instead
        #: of rebuilt for every state.
        self.indexes = {}       # pred -> {paths -> {values -> facts}}
        self.last = {}

    def changed(self, rel, fixed):
        """Move to the state whose relations are `rel`: forget every
        answer that read a fact that differs, and what read that."""
        last = self.last
        now = {p: facts for p, facts in rel.items() if p not in fixed}
        dirty = []
        for pred in set(now) | set(last):
            was = last.get(pred, fast._EMPTY)
            new = now.get(pred, fast._EMPTY)
            if was is new:
                continue
            diff = was ^ new if isinstance(was, frozenset) else (
                set(was) ^ set(new))
            if not diff:
                continue
            dirty.extend(self.by_whole.get(pred, ()))
            for fact in diff:
                dirty.extend(self.by_member.get((pred, fact), ()))
            lookups = self.by_lookup.get(pred, {})
            for paths, index in self.indexes.get(pred, {}).items():
                key = _key(paths)
                filed = lookups.get(paths)
                for fact in diff:
                    at = key(fact)
                    if at is None:
                        continue
                    if fact in new:
                        index.setdefault(at, set()).add(fact)
                    else:
                        bucket = index[at]
                        bucket.discard(fact)
                        if not bucket:
                            del index[at]
                    if filed:
                        owners = filed.get(at)
                        if owners:
                            dirty.extend(owners)
        self.last = {p: frozenset(facts) for p, facts in now.items()}
        answers, parents, rules = self.answers, self.parents, self.rules
        gone = set()
        while dirty:
            owner = dirty.pop()
            if owner in gone:
                continue
            gone.add(owner)
            if type(owner) is int:
                rules[owner] = None
                continue
            answers.pop(owner, None)
            above = parents.pop(owner, None)
            if above:
                dirty.extend(above)


class _LoggedTable(object):
    """One index of a state-dependent relation; files each lookup under
    the computation making it (`bound.owners[-1]`)."""

    __slots__ = ('table', 'filed', 'owners')

    def __init__(self, table, filed, owners):
        self.table = table
        self.filed = filed
        self.owners = owners

    def get(self, vals, default=()):
        owners = self.filed.get(vals)
        if owners is None:
            self.filed[vals] = {self.owners[-1]}
        else:
            owners.add(self.owners[-1])
        found = self.table.get(vals)
        return default if found is None else found


class _LoggedSet(object):
    """A state-dependent relation read whole or by membership; files
    the read under the computation making it."""

    __slots__ = ('items', 'memory', 'pred', 'owners')

    def __init__(self, items, memory, pred, owners):
        self.items = items
        self.memory = memory
        self.pred = pred
        self.owners = owners

    def __contains__(self, fact):
        files = self.memory.by_member
        key = (self.pred, fact)
        owners = files.get(key)
        if owners is None:
            files[key] = {self.owners[-1]}
        else:
            owners.add(self.owners[-1])
        return fact in self.items

    def __iter__(self):
        self.memory.by_whole.setdefault(self.pred, set()).add(
            self.owners[-1])
        return iter(self.items)


class _Remembering(fast._Bound):
    """`fast._Bound` that REMEMBERS ACROSS STATES, exactly.

    A computation -- one on-demand call, or one relaxed rule -- is a
    deterministic function of what it reads: the state's facts it looks
    up and the answers of the calls it makes. Every such read is filed
    under the computation (`_Memory`). When the next state arrives, the
    facts that differ from the last state are matched against the
    files: a computation that looked up a changed fact, or a call whose
    answer was forgotten, is forgotten. Everything left read only facts
    that are the same, so it would replay step for step with the same
    answer: keeping it changes no answer, only the cost. A search
    evaluates sibling positions one after another, a square or two
    apart, so most line-of-sight rays are kept.

    Anything that took part in a tabled cycle (a call re-entering
    itself) is never kept, nor is anything that read it: its answer is
    a fixpoint, not a replay."""

    __slots__ = ('fixed', 'memory', 'owners', 'tainted', 'base_table',
                 'proxy', 'aux', 'tables', 'depends')

    def __init__(self, model, program, memory, aux=None):
        fast._Bound.__init__(self, model, program)
        #: `Armed._chain`'s relations: {(name, bound positions): rules}.
        self.aux = aux or {}
        self.fixed = model.fixed
        self.memory = memory
        self.owners = [None]
        self.tainted = [False]
        self.base_table = model.table
        self.table = self._table
        self.tables = {}
        self.depends = program.depends
        # What compiled rules get as M: the model's relations, with each
        # one a state can change read through a `_LoggedSet` -- also
        # those this state happens to leave empty. A relation the
        # program neither has facts of nor derives is empty in every
        # state, so reading it needs no filing.
        rel = model.rel
        self.proxy = proxy = dict(rel)
        watched = set(p for p in rel if p not in self.fixed)
        watched.update(p for p in program.heads
                       if p not in self.fixed and p not in program.demand)
        watched.add('true')
        for pred in watched:
            proxy[pred] = _LoggedSet(rel.get(pred, fast._EMPTY), memory,
                                     pred, self.owners)

    def _table(self, pred, paths):
        logged = self.tables.get((pred, paths))
        if logged is not None:
            return logged
        if pred in self.fixed:
            return self.base_table(pred, paths)
        indexes = self.memory.indexes.setdefault(pred, {})
        table = indexes.get(paths)
        if table is None:
            table = indexes[paths] = {}
            key = _key(paths)
            for fact in self.model.rel.get(pred, fast._EMPTY):
                at = key(fact)
                if at is not None:
                    table.setdefault(at, set()).add(fact)
        files = self.memory.by_lookup.setdefault(pred, {})
        filed = files.get(paths)
        if filed is None:
            filed = files[paths] = {}
        self.memory.filed += 1
        logged = self.tables[(pred, paths)] = _LoggedTable(
            table, filed, self.owners)
        return logged

    def run(self, index, rule):
        """Rule number `index`'s groundings in this state."""
        memory = self.memory
        out = memory.rules[index]
        if out is not None:
            return out
        self.owners.append(index)
        self.tainted.append(False)
        out = set()
        try:
            rule(self.proxy, self, fast._EMPTY, out, None)
        finally:
            self.owners.pop()
            tainted = self.tainted.pop()
        if not tainted:
            memory.rules[index] = out
        return out

    def call(self, pred, pos, vals):
        depends = self.depends.get(pred)
        if depends is not None and not depends:
            return fast._Bound.call(self, pred, pos, vals)
        key = (pred, pos, vals)
        memory = self.memory
        found = memory.answers.get(key)
        if found is not None:
            above = memory.parents.get(key)
            if above is None:
                memory.parents[key] = {self.owners[-1]}
            else:
                above.add(self.owners[-1])
            return found
        found = self.memo.get(key)
        if found is not None:
            # Answered in this state from a tabled cycle: not kept.
            self.tainted[-1] = True
            return found
        at = self.active.get(key)
        if at is not None:
            self.tainted[-1] = True
            self.lows[-1] = min(self.lows[-1], at)
            self.reentered.add(key)
            return self.partial[key]
        self.owners.append(key)
        self.tainted.append(False)
        depth = len(self.lows)
        self.active[key] = depth
        self.lows.append(depth)
        self.partial[key] = ()
        rounds = 0
        try:
            while True:
                rounds += 1
                out = self._answer(pred, pos, vals)
                if self.lows[depth] < depth or key not in self.reentered \
                        or out == set(self.partial[key]):
                    break
                self.partial[key] = tuple(out)
                self.reentered.discard(key)
        finally:
            self.owners.pop()
            tainted = self.tainted.pop()
            low = self.lows.pop()
            del self.active[key]
            del self.partial[key]
            self.reentered.discard(key)
            if self.lows:
                self.lows[-1] = min(self.lows[-1], low)
        found = tuple(out)
        if tainted or rounds > 1 or low < depth:
            self.tainted[-1] = True
            if low >= depth:
                self.memo[key] = found
        else:
            memory.answers[key] = found
            memory.parents.setdefault(key, set()).add(self.owners[-1])
        return found

    def _answer(self, pred, pos, vals):
        # A relation's own facts are the description's, the same in
        # every state, so reading them is not filed.
        out = set()
        rel = self.model.rel.get(pred)
        if rel:
            if pos:
                paths = tuple((i + 1,) for i in pos)
                out.update(self.base_table(pred, paths).get(vals, ()))
            else:
                out.update(rel)
        rules = self.aux.get((pred, pos))
        if rules is None:
            rules = self.program.demand_fns(pred, pos)
        for rule in rules:
            rule(self.proxy, self, fast._EMPTY, out, vals)
        return out

    def answers(self, pattern):
        p = _pred(pattern)
        args = pattern[1:] if isinstance(pattern, tuple) else ()
        if p in self.program.demand:
            pos = tuple(i for i, x in enumerate(args)
                        if not fast._vars(x, set()))
            source = self.call(p, pos, tuple(args[i] for i in pos))
        else:
            paths = fast._index_paths(pattern, set())
            if paths:
                source = self.table(p, tuple(q for q, _ in paths)).get(
                    tuple(v for _, v in paths), ())
            else:
                source = self.proxy.get(p, fast._EMPTY)
        return [g for g in source if fast._match(pattern, g, {}) is not None]


class Armed(object):
    """The relaxed rules of one description, compiled once."""

    def __init__(self, kb, roles):
        self.roles = sorted(str(r) for r in roles)
        self.relaxed = relax(kb)
        self.names = sorted(set(r.name for r in self.relaxed))
        rules = _rules(kb)
        heads = []
        extra = []
        for index, relaxed in enumerate(self.relaxed):
            head_name = 'lgref_armed_{0}'.format(index)
            head = (head_name,) + tuple([relaxed.role]) + tuple(
                v for v in relaxed.variables if v != relaxed.role)
            heads.append(head_name)
            extra.append((head, relaxed.body))
        needed = set()
        frontier = set()
        for _head, body in extra:
            frontier.update(_pred(lit) for lit in body)
        by_head = collections.defaultdict(list)
        for head, body in rules:
            by_head[_pred(head)].append((head, body))
        while frontier:
            name = frontier.pop()
            if name in needed:
                continue
            needed.add(name)
            for _head, body in by_head.get(name, ()):
                frontier.update(_pred(lit) for lit in body)
        kept = [(h, b) for h, b in rules if _pred(h) in needed
                and _pred(h) not in ('next', 'legal', 'goal', 'terminal',
                                     'sees')]
        facts = []
        for name in kb.all_predicates():
            if name in needed and name != 'init':
                facts.extend(canonical(f) for f in kb.facts_for(name))
        self._heads = heads
        self._arity = [len([v for v in r.variables if v != r.role])
                       for r in self.relaxed]
        self.forward = fast.Program(kept + extra, facts)
        # ON DEMAND, NOT FORWARD. Computed forward, a derived relation
        # is built for every argument -- every diagonal ray from all 64
        # squares -- when the relaxed rules ask about a handful (the
        # rays from the squares a bishop stands on). Making every
        # state-dependent relation they read an on-demand relation
        # (`ggp.fast` tables it per call pattern) computes only what is
        # asked. Same answers, `test_on_demand_equals_forward` checks.
        on_state = _reads_state(rules)
        lazy = frozenset(name for name in needed
                         if name in on_state and name != 'true'
                         and name in set(_pred(h) for h, _ in kept))
        # The relaxed rules themselves are NOT part of this program: each
        # is compiled below in two join orders, and `counts` runs them
        # against the program's model of the state.
        self.program = _demand_program(lazy)(kept, facts)
        demand = self.program.demand
        self._rules = []
        self._split = []
        self._aux = {}
        for index, relaxed in enumerate(self.relaxed):
            head = (self._heads[index], relaxed.role) + tuple(
                v for v in relaxed.variables if v != relaxed.role)
            # Every positive stored relation first, so a rare fluent
            # (a transformed queen's form) prunes before any derived
            # relation is called.
            stored = [lit for lit in relaxed.body if not _is_check(lit)
                      and _pred(lit) not in demand]
            orders = [
                fast._order(relaxed.body, demand),
                _eager(relaxed.join, demand),
                fast._order(stored + [lit for lit in relaxed.body
                                      if lit not in stored], demand),
                _eager(relaxed.body, demand),
            ]
            self._rules.append([fast._build(fast._compile(
                head, order, demand)) for order in orders])
            self._split.append([
                self._chain(head, order, demand, '{0}_{1}'.format(index, w))
                for w, order in enumerate(orders)])
        #: Across states (`_Remembering`): each on-demand call's last
        #: answer with what it read, and each relaxed rule's.
        self._memory = _Memory(len(self.relaxed))
        #: Which order each rule runs in, chosen by `_calibrate`.
        self._choice = None
        self._calibration = []

    #: Reads filed before the memory across states starts afresh.
    LIMIT = 2000000

    #: How many states `counts` calibrates the join orders on.
    CALIBRATE = 12

    def _chain(self, head, order, demand, tag):
        """`order` (a rule body, ordered) cut into a CHAIN OF ON-DEMAND
        RELATIONS, one cut before each stored relation that binds a new
        variable: `H :- A & B & C` becomes `H :- A & aux1(...)`,
        `aux1(...) :- B & aux2(...)`, `aux2(...) :- C`, each aux taking
        the variables bound so far that are still needed, and giving
        back the head's variables bound after it. The same join in the
        same order, so the same groundings; but each aux answer is a
        call, remembered across states (`_Remembering`) for the binding
        it was called with. A move then recomputes only the bindings
        whose facts changed -- the piece that moved -- instead of the
        whole rule. Returns the compiled top rule."""
        cuts = [0]
        bound = set()
        for k, lit in enumerate(order):
            if k and not _is_check(lit) and _pred(lit) not in demand \
                    and not set(_vars(lit)) <= bound:
                cuts.append(k)
            if not _is_check(lit):
                bound.update(_vars(lit))
        segments = [order[x:y] for x, y in zip(cuts, cuts[1:] + [len(order)])]
        wanted = set(_vars(head))
        before = [set() for _ in segments]
        bound = set()
        for j, segment in enumerate(segments):
            before[j] = set(bound)
            for lit in segment:
                if not _is_check(lit):
                    bound.update(_vars(lit))
        calls = [None] * len(segments)
        for j in range(1, len(segments)):
            later = set()
            for segment in segments[j:]:
                for lit in segment:
                    later.update(_vars(lit))
            ins = [v for v in _vars(order) if v in before[j]
                   and (v in later or v in wanted)]
            outs = [v for v in _vars(order) if v in wanted
                    and v not in before[j]]
            name = 'lgref_aux_{0}_{1}'.format(tag, j)
            calls[j] = ((name,) + tuple(ins) + tuple(outs), len(ins))
        aux = demand | frozenset(c[0][0] for c in calls if c)
        for j in range(len(segments) - 1, 0, -1):
            literal, size = calls[j]
            body = list(segments[j])
            if j + 1 < len(segments):
                body.append(calls[j + 1][0])
            self._aux[(literal[0], tuple(range(size)))] = [fast._build(
                fast._compile(literal, body, aux,
                              call_pos=tuple(range(size)), ordered=True))]
        body = list(segments[0])
        if len(segments) > 1:
            body.append(calls[1][0])
        return fast._build(fast._compile(head, body, aux))

    def _calls(self, state, rule):
        """On-demand calls `rule` makes on `state`, from a fresh model."""
        made = [0]
        answer = fast._Bound._answer

        class Counting(fast._Bound):
            __slots__ = ()

            def _answer(self, pred, pos, vals):
                made[0] += 1
                return answer(self, pred, pos, vals)

        model = self.program.state_model(state)
        rule(model.rel, Counting(model, self.program), fast._EMPTY, set(),
             None)
        return made[0]

    def _calibrate(self):
        """THE JOIN ORDER IS CHOSEN BY COUNTING, per rule. Both orders
        give the same groundings (a conjunction's order does not change
        its answers), so the choice changes only the cost. `_eager`
        calls a link from the side already bound, which walks each ray
        once from a bishop -- or, from the wrong side, walks rays
        backwards from everywhere. Rather than guess which side is
        which, each rule runs in every order on the first states seen,
        and keeps the one that made the fewest on-demand calls (ties
        keep the earlier: the compiler's own order first). The third
        order puts every stored relation first. Deterministic: a count, not a
        clock."""
        totals = [[0] * len(variants) for variants in self._rules]
        for state in self._calibration:
            for index, variants in enumerate(self._rules):
                for which, rule in enumerate(variants):
                    totals[index][which] += self._calls(state, rule)
        self._choice = [min(range(len(row)), key=lambda w, r=row: (r[w], w))
                        for row in totals]
        self._calibration = []

    def counts(self, state, program=None):
        """`{(role, name): count}` for a state (an iterable of fluents).
        `program` is for the tests: `self.forward` evaluates every
        relation forward, and must give the same counts."""
        state = frozenset(canonical(f) for f in state)
        counts = {}
        for role in self.roles:
            for name in self.names:
                counts[(role, name)] = 0
        if program is not None:
            model = program.state_model(state)
            for relaxed, head, arity in zip(self.relaxed, self._heads,
                                            self._arity):
                pattern = (head, '?r') + tuple(
                    '?a{0}'.format(i) for i in range(arity))
                for answer in program.ask(model, pattern):
                    key = (str(answer[1]), relaxed.name)
                    counts[key] = counts.get(key, 0) + 1
            return counts
        if self._choice is None:
            self._calibration.append(state)
            if len(self._calibration) >= self.CALIBRATE:
                self._calibrate()
        choice = self._choice or [0] * len(self._rules)
        model = self.program.state_model(state)
        memory = self._memory
        if memory.filed > self.LIMIT:
            memory.forget()
        memory.changed(model.rel, model.fixed)
        bound = _Remembering(model, self.program, memory, self._aux)
        for index, (relaxed, variants, which) in enumerate(zip(
                self.relaxed, self._split, choice)):
            out = bound.run(index, variants[which])
            for answer in out:
                key = (str(answer[1]), relaxed.name)
                counts[key] = counts.get(key, 0) + 1
        return counts


def describe(kb):
    """Each relaxed rule, readably, for the declaration and tests."""
    lines = []
    for relaxed in relax(kb):
        lines.append('{0}  [{1}]  {2}'.format(
            relaxed.name, relaxed.role,
            ' & '.join(repr(lit) for lit in relaxed.body)))
    return lines
