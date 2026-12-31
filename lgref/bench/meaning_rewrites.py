"""Rewordings that keep the MEANING of a description and not only its form (2026-12-29, the user's request of 2026-12-28).

The rewrites of `rewrites.py` move conditions, names and helpers. These say the same rule in another way, as another
author might: a general rule with a table for cases written out, one rule for two by which a fact stays, a fact for each
player. In both directions where both exist:

  fold_table      rules alike but for constants -> one rule with a table (the reverse of `case_split`)
  turn_denied     "x may not move when it is o's turn", a rule for each player -> one rule with `role(P) & ~true(control(P))`
  turn_table      the same for the moves, and the next turn through a table of the two players
  split_keep      a rule by which a fact stays -> for one value, and for all others
  merge_keep      the reverse, where one value has rules of its own
  touch_keep      `distinct` from what the move touches, a rule for each argument -> one rule with `~touched`
  spread_keep     the reverse: `~changed(X, Y)` -> a rule for each way to be another place
  split_roles     a rule for `role(P)` -> one for each player
  reverse_facts   the arguments of the facts of the state in the opposite order
  reverse_moves   the arguments of the moves in the opposite order
  value_facts     `cell(M, N, x)` -> `cell_x(M, N)`, `control(x)` -> `control_x`
  no_blanks       "nothing is there" as a fact -> as no fact
  add_ranges      `true(cell(M, N, x))` -> with `index(M)`, which it implies
  drop_ranges     the reverse
  distinct_table  `distinct(X, Y)` -> a table of the different pairs
  table_distinct  the reverse, for a table of all different pairs
  named_not       `~p(X)` -> a helper that says so
  turn_by_action  `next(control(o)) :- true(control(x))` -> `:- does(x, mark(M, N))`, a rule for each kind of move
  turn_said       the same through a definition, `moved(x)`
  turn_by_noop    the one who did nothing has the turn: `next(control(P)) :- does(P, noop)`
  each_value      a rule about what was moved -> one for each value of the move
  named_does      `does(P, take(K))` -> a definition that says so

None is assumed to keep the game: `make` plays both descriptions from the same positions, translated where facts or moves
look different, and returns the reason instead of a rewording if they differ anywhere (`differences`).

Provenance is as in `rewrites.py`: {position of a new statement: positions of the original statements it stands for}.
Statements that a rewording leaves out (rules about blanks, a table that `distinct` replaces) are not scored: `score`
compares only the statements some new one stands for. A helper that several rules use stands for none of them, since
each of them is there itself.
"""
import collections
import itertools

from lgref.bench import rewrites

#: Joint moves tried from one position by `differences`.
JOINT_MOVES = 40
#: `value_facts` takes arguments with 2 to this many values; it is not made if the description would grow threefold.
VALUES = 4
#: `distinct_table` writes tables for at most this many values.
TABLE_VALUES = 5
#: How a value that says that nothing is there is called.
BLANKS = ('b', 'blank', 'empty', 'none', 'e')
STATE = ('true', 'next', 'init')

_rule, _put = rewrites._rule, rewrites._substitute
_is_rule, _head, _body, _name = rewrites._is_rule, rewrites._head, rewrites._body, rewrites._name


def _same(term):
    return term


def _is_var(term):
    return isinstance(term, str) and term.startswith('?')


def _vars(term):
    return set(rewrites._variables(term))


def _fresh(forms, base):
    """A name `base_<n>` that `forms` do not use."""
    names = set()
    for form in forms:
        rewrites._collect_all(form, names)
    return next(name for name in ('%s_%d' % (base, k) for k in itertools.count()) if name not in names)


def _tables(forms):
    return {name: {f[1:] for _i, f in facts} for name, facts in rewrites.fact_tables(forms).items()}


def _roles(forms):
    return [f[1] for f in forms if not _is_rule(f) and _name(f) == 'role']


def _shape(form):
    """A rule with its variables numbered and its constants hidden: rules alike but for constants have one shape."""
    seen = {}

    def go(term, top):
        if isinstance(term, str):
            return seen.setdefault(term, '?%d' % len(seen)) if _is_var(term) else term if top else '#'
        return (term[0],) + tuple(go(x, False) for x in term[1:])
    return go(form, True)


def _constants(term, path=()):
    """(place, constant) for every constant that stands as an argument."""
    if isinstance(term, str):
        if path and not _is_var(term):
            yield path, term
    else:
        for k, x in enumerate(term[1:], 1):
            yield from _constants(x, path + (k,))


def _at_places(term, new, path=()):
    if path in new:
        return new[path]
    return term if isinstance(term, str) else (term[0],) + tuple(
        _at_places(x, new, path + (k,)) for k, x in enumerate(term[1:], 1))


def _kept(form):
    """The fact that the rule keeps, `next(F) :- true(F) & ...`, or None."""
    if _is_rule(form) and _name(_head(form)) == 'next':
        fact = _head(form)[1]
        if isinstance(fact, tuple) and ('true', fact) in _body(form):
            return fact
    return None


def _state_terms(forms):
    """Every fact of the state that the rules speak of, as often as they do."""
    def go(term):
        if isinstance(term, tuple):
            if term[0] in STATE and len(term) == 2:
                yield term[1]
            for x in term[1:]:
                yield from go(x)
    for form in forms:
        yield from go(form)


def _with(out, prov, forms, stands_for=()):
    for form in forms:
        prov[len(out)] = set(stands_for)
        out.append(form)


def _is_fact(term, name, size):
    return isinstance(term, tuple) and term[0] == name and len(term) == size + 1


# ---- rules ----------------------------------------------------------------------------------------------------------------

def fold_table(forms, _reach):
    alike, done, tables = collections.defaultdict(list), {}, []
    for i, form in enumerate(forms):
        if _is_rule(form):
            alike[_shape(form)].append(i)
    for rules in alike.values():
        cases = [dict(_constants(forms[i])) for i in rules]
        columns, where = [], {}
        for place in [p for p in cases[0] if len({c[p] for c in cases}) > 1]:
            column = tuple(c[place] for c in cases)         # places that always change together are one variable
            if column not in columns:
                columns.append(column)
            where[place] = '?Case%d' % columns.index(column)
        rows = list(zip(*columns))
        if len(rules) < 2 or not columns or len(set(rows)) < len(rows):
            continue
        known = {n: r for n, r in _tables(list(forms) + tables).items() if len(next(iter(r))) == len(columns)}
        table = next(((name, order) for name in sorted(known) for order in itertools.permutations(range(len(columns)))
                      if known[name] == {tuple(row[k] for k in order) for row in rows}), None)
        if table is None:                                   # one table for the same rows, as an author writes it once
            table = _fresh(list(forms) + tables, 'case'), tuple(range(len(columns)))
            tables += [(table[0],) + row for row in rows]
        general = _at_places(forms[rules[0]], where) + ((table[0],) + tuple('?Case%d' % k for k in table[1]),)
        done.update({i: (rules[0], general, set(rules)) for i in rules})
    if not done:
        return
    out, prov = [], {}
    for i, form in enumerate(forms):
        if i not in done:
            _with(out, prov, [form], {i})
        elif done[i][0] == i:
            _with(out, prov, [done[i][1]], done[i][2])
    _with(out, prov, tables)
    yield out, prov, _same, _same


def split_roles(forms, _reach):
    out, prov, players = [], {}, _roles(forms)
    for i, form in enumerate(forms):
        of = next((g for g in _body(form) if _name(g) == 'role' and _is_var(g[1])), None) if _is_rule(form) else None
        _with(out, prov, [form] if of is None else [
            _rule(_put(_head(form), {of[1]: p}), [_put(g, {of[1]: p}) for g in _body(form) if g != of]) for p in players], {i})
    if len(out) != len(forms):
        yield out, prov, _same, _same


def _called(term, names):
    """`term` with other constants, by `names`; what stands before a bracket is no constant."""
    if isinstance(term, str):
        return names.get(term, term)
    return (term[0],) + tuple(_called(x, names) for x in term[1:])


def _free(forms, base):
    """A variable that `forms` do not use."""
    used = {v.lower() for f in forms for v in _vars(f)}      # written out, `Player` and `PLAYER` are one
    return next(v for v in itertools.chain([base], ('%s%d' % (base, k) for k in itertools.count(1))) if v.lower() not in used)


def _turn_pairs(forms):
    """[(position of a rule, position of the same rule for the other player, the rule with a variable for its player, the fact asked
    of the other one)] where two players have a rule each that asks `true` of a fact of the other: "x does nothing
    when it is o's turn". Only for facts that are passed on so themselves: "x has lost if o has won" is no turn."""
    players, out, player = _roles(forms), [], _free(forms, '?Player')
    if len(players) != 2:
        return out
    for mine, other in (players, players[::-1]):
        for i, form in enumerate(forms):
            if not _is_rule(form) or mine not in {c for _p, c in _constants(_head(form))}:
                continue
            asked = [g for g in _body(form) if _name(g) == 'true' and other in {c for _p, c in _constants(g)}]
            rest = [g for g in _body(form) if g not in asked]
            twin = _called(form, {mine: other, other: mine})
            if len(asked) != 1 or twin not in forms or mine in {c for _p, c in _constants(asked[0])} \
                    or other in {c for g in [_head(form), *rest] for _p, c in _constants(g)}:
                continue
            j = forms.index(twin)
            if i < j:
                out.append((i, j, _rule(_called(_head(form), {mine: player}), [_called(g, {mine: player}) for g in rest]),
                            _called(asked[0], {other: player})))
    passed = {asked[1][0] for i, _j, general, asked in out if _name(_head(general)) == 'next' and _head(general)[1] == asked[1]}
    return [pair for pair in out if pair[3][1][0] in passed]


def _by_denial(general, asked, player):
    return _rule(_head(general), [('role', player), ('not', asked), *_body(general)])


def turn_denied(forms, _reach):
    """`legal(x, noop) :- true(control(o))` and the same for o -> `legal(P, noop) :- role(P) & ~true(control(P))`."""
    pairs = {i: (j, _by_denial(general, asked, _free(forms, '?Player'))) for i, j, general, asked in _turn_pairs(forms)}
    out, prov, gone = [], {}, {j for j, _rule_ in pairs.values()}
    for i, form in enumerate(forms):
        if i in pairs:
            _with(out, prov, [pairs[i][1]], {i, pairs[i][0]})
        elif i not in gone:
            _with(out, prov, [form], {i})
    if pairs:
        yield out, prov, _same, _same


def turn_table(forms, _reach):
    """The same for the moves; whose turn it is next is written with a table of the two players."""
    pairs, players, table = {}, _roles(forms), None
    player, other = _free(forms, '?Player'), _free(forms, '?Other')
    for i, j, general, asked in _turn_pairs(forms):
        if _name(_head(general)) == 'legal':
            pairs[i] = j, _by_denial(general, asked, _free(forms, '?Player'))
        elif _name(_head(general)) == 'next':
            table = table or next((n for n, rows in sorted(_tables(forms).items()) if rows == {tuple(players), tuple(players[::-1])}),
                                  None) or _fresh(forms, 'other')
            pairs[i] = j, _rule(_head(general), [_put(asked, {player: other}), (table, other, player), *_body(general)])
    if not table:
        return
    out, prov, gone = [], {}, {j for j, _rule_ in pairs.values()}
    for i, form in enumerate(forms):
        if i in pairs:
            _with(out, prov, [pairs[i][1]], {i, pairs[i][0]})
        elif i not in gone:
            _with(out, prov, [form], {i})
    if table not in _tables(forms):
        _with(out, prov, [(table, *players), (table, *players[::-1])])
    yield out, prov, _same, _same


# ---- what stays -----------------------------------------------------------------------------------------------------------

def split_keep(forms, _reach):
    out, prov = [], {}
    for i, form in enumerate(forms):
        fact, pick = _kept(form), None
        for k in range(len(fact) - 1, 0, -1) if fact else ():
            told = any(_name(g) == 'distinct' and fact[k] in g for g in _body(form))
            if _is_var(fact[k]) and fact[1:].count(fact[k]) == 1 and not told:
                values = collections.Counter(t[k] for t in _state_terms(forms) if _is_fact(t, fact[0], len(fact) - 1)
                                             and isinstance(t[k], str) and not _is_var(t[k]))
                if values:
                    pick = fact[k], max(sorted(values), key=values.get)
                    break
        _with(out, prov, [form + (('distinct',) + pick,), _put(form, dict([pick]))] if pick else [form], {i})
    if len(out) != len(forms):
        yield out, prov, _same, _same


def _merged(forms):
    """(forms, provenance) of `merge_keep`, or None."""
    kept = {i: _kept(f) for i, f in enumerate(forms) if _kept(f)}
    gone, new = set(), {}
    for i, fact in kept.items():
        rest = [g for g in _body(forms[i]) if g != ('true', fact)]
        if len(rest) != 1 or _name(rest[0]) != 'distinct':
            continue
        var, value = rest[0][1:] if _is_var(rest[0][1]) else rest[0][:0:-1]
        if var not in fact or _is_var(value):
            continue
        k, mine = fact.index(var), {}
        for j, other in kept.items():
            if j != i and j not in new and other[0] == fact[0] and len(other) == len(fact) and other[k] == value:
                any_value = other[:k] + ('?Kept%d' % j,) + other[k + 1:]
                mine[j] = _rule(('next', any_value), [('true', any_value)] + [
                    g for g in _body(forms[j]) if g != ('true', other)]), {i, j}
        if mine:
            gone.add(i)
            new.update(mine)
    if not new:
        return None
    out, prov = [], {}
    for i, form in enumerate(forms):
        if i not in gone:
            _with(out, prov, *(([new[i][0]], new[i][1]) if i in new else ([form], {i})))
    return out, prov


def merge_keep(forms, _reach):
    """Another game if another value than the one can fail all the rules of its own: `make` finds that by play."""
    merged = _merged(forms)
    if merged:
        yield merged + (_same, _same)


def touch_keep(forms, _reach):
    """First with the rules of `merge_keep`, as in `next(cell(M, N, W)) :- true(cell(M, N, W)) & ~marked(M, N)`."""
    for start, origin in filter(None, (_merged(forms), (list(forms), {i: {i} for i in range(len(forms))}))):
        family = collections.defaultdict(list)
        for i, form in enumerate(start):
            fact = _kept(form)
            made = [g for g in _body(form) if _name(g) == 'does'] if fact else ()
            other = [g for g in _body(form) if _name(g) == 'distinct' and _is_var(g[1]) and _is_var(g[2])] if fact else ()
            if len(made) != 1 or len(other) != 1 or not isinstance(made[0][2], tuple):
                continue
            move, (a, b) = made[0][2], other[0][1:]
            a, b = (b, a) if b in fact else (a, b)
            rest = [g for g in _body(form) if g not in (made[0], other[0], ('true', fact))]
            if a in fact and b in move[1:] and b not in fact and not any(_vars(g) & _vars(made[0]) for g in rest):
                key = _shape(('<=', ('next', fact)) + tuple(rest)), move[0], len(move)
                family[key].append((i, fact, rest, made[0], fact.index(a), move.index(b)))
        done, helpers = {}, []
        for rules in family.values():
            i, fact, rest, made, _a, _b = rules[0]
            place = {b: a for *_x, a, b in rules}
            if set(place) != set(range(1, len(made[2]))) or len(set(place.values())) != len(rules):
                continue                                    # not a rule for each argument of the move
            name = _fresh(start + helpers, 'touched')
            helpers.append(_rule((name,) + made[2][1:], [made]))
            touched = (name,) + tuple(fact[place[b]] for b in sorted(place))
            whole = _rule(('next', fact), [('true', fact), *rest, ('not', touched)])
            done.update({r[0]: (i, whole, set().union(*(origin[q[0]] for q in rules))) for r in rules})
        if done:
            out, prov = [], {}
            for i, form in enumerate(start):
                if i not in done:
                    _with(out, prov, [form], origin[i])
                elif done[i][0] == i:
                    _with(out, prov, [done[i][1]], done[i][2])
            _with(out, prov, helpers, set().union(*(d[2] for d in done.values())))
            yield out, prov, _same, _same


def spread_keep(forms, _reach):
    defs, uses = collections.defaultdict(list), collections.Counter()

    def count(term):
        if isinstance(term, tuple):
            uses[term[0]] += 1
            for x in term[1:]:
                count(x)
    for form in forms:
        defs[_name(_head(form))].append(form)
        for goal in _body(form):
            count(goal)

    def ways(call):
        """The rules of the helper, if each says only that one kind of move was made, or None."""
        rules = defs.get(call[0], ())
        moves = [_body(r)[0][2] for r in rules if _is_rule(r) and len(_body(r)) == 1 and _name(_body(r)[0]) == 'does']
        if not rules or len(moves) != len(rules) or not all(isinstance(m, tuple) for m in moves) \
                or len({(m[0], len(m)) for m in moves}) != 1 \
                or any(set(_head(r)[1:]) - set(m[1:]) for m, r in zip(moves, rules)) \
                or not all(map(_is_var, call[1:] + sum((m[1:] + _head(r)[1:] for m, r in zip(moves, rules)), ()))):
            return None
        return moves[0], [[('distinct', x, '?Moved%d' % m.index(y)) for x, y in zip(call[1:], _head(r)[1:])]
                          for m, r in zip(moves, rules)]
    out, prov, gone = [], {}, set()
    for i, form in enumerate(forms):
        denied = [g for g in _body(form) if _name(g) == 'not' and isinstance(g[1], tuple) and g[1][0] in defs
                  ] if _kept(form) else ()
        found = ways(denied[0][1]) if len(denied) == 1 else None
        if not found:
            _with(out, prov, [form], {i})
            continue
        move, cases = found
        made = ('does', '?Mover', (move[0],) + tuple('?Moved%d' % k for k in range(1, len(move))))
        _with(out, prov, [_rule(_head(form), [g for g in _body(form) if g != denied[0]] + [made, *case])
                          for case in itertools.product(*cases)], {i})
        if uses[denied[0][1][0]] == 1:                      # nothing uses it any more
            gone.add(denied[0][1][0])
    keep = [k for k, form in enumerate(out) if _name(_head(form)) not in gone]
    if gone or len(out) != len(forms):
        yield [out[k] for k in keep], {n: prov[k] for n, k in enumerate(keep)}, _same, _same


# ---- facts and moves ------------------------------------------------------------------------------------------------------

def _turned(term):
    return (term[0],) + term[:0:-1] if isinstance(term, tuple) and len(term) > 2 else term


def _reverse(forms, where):
    def go(term):
        if not isinstance(term, tuple):
            return term
        if term[0] in ('<=', 'not', 'and', 'or'):
            return (term[0],) + tuple(map(go, term[1:]))
        return tuple(_turned(x) if where.get(term[0]) == k else x for k, x in enumerate(term))
    out = [go(form) for form in forms]
    return (out, {i: {i} for i in range(len(forms))}) if out != list(forms) else None


def reverse_facts(forms, _reach):
    made = _reverse(forms, dict.fromkeys(STATE, 1))
    if made:
        yield made + (_turned, _same)


def reverse_moves(forms, _reach):
    made = _reverse(forms, {'does': 2, 'legal': 2})
    if made:
        yield made + (_same, _turned)


def value_facts(forms, reach):
    terms = list(_state_terms(forms))
    if any(map(_is_var, terms)):
        return
    pick, tables, players = {}, _tables(forms), set(_roles(forms))
    for (name, size), seen in sorted(reach.items()):
        for k in range(size, 0, -1) if not name.startswith('#') else ():
            said = {t[k] for t in terms if _is_fact(t, name, size) and not _is_var(t[k])}
            values = set(seen[k]) | said
            if said and 2 <= len(values) <= VALUES and all(isinstance(v, str) and not v.isdigit() for v in values):
                pick[name] = k, sorted(values)
                break
    if not pick:
        return

    def fact(term):
        if not isinstance(term, tuple) or term[0] not in pick:
            return term
        k = pick[term[0]][0]
        return ('%s_%s' % (term[0], term[k]),) + term[1:k] + term[k + 1:]

    def said_so(term):
        if not isinstance(term, tuple):
            return term
        if term[0] in STATE and len(term) == 2:
            new = fact(term[1])
            return term[0], new[0] if isinstance(new, tuple) and len(new) == 1 else new
        return (term[0],) + tuple(map(said_so, term[1:]))

    def never(goal):
        """A condition that no row of a table fits, or a move of nobody: no author writes such a case."""
        if not isinstance(goal, tuple):
            return False
        if goal[0] in ('role', 'does'):
            return bool(players) and not _is_var(goal[1]) and goal[1] not in players
        if goal[0] == 'distinct':
            return goal[1] == goal[2]
        return goal[0] in tables and not any(len(row) == len(goal) - 1 and all(
            _is_var(a) or a == b for a, b in zip(goal[1:], row)) for row in tables[goal[0]])
    out, prov = [], {}
    for i, form in enumerate(forms):
        values = {}
        for term in _state_terms([form]):
            if isinstance(term, tuple) and term[0] in pick and _is_var(term[pick[term[0]][0]]):
                var = term[pick[term[0]][0]]
                values[var] = sorted(set(values.get(var, pick[term[0]][1])) & set(pick[term[0]][1]))
        for case in itertools.product(*values.values()):
            new = _put(form, dict(zip(values, case))) if values else form
            if _is_rule(new) and values:
                if any(map(never, _body(new))):
                    continue
                new = _rule(_head(new), [g for g in _body(new) if _name(g) != 'distinct' or _vars(g)])
            _with(out, prov, [said_so(new)], {i})
    if len(out) <= 3 * len(forms) and set().union(*prov.values()) == set(range(len(forms))):
        yield out, prov, fact, _same


def no_blanks(forms, reach):
    terms = list(_state_terms(forms))
    if any(map(_is_var, terms)):
        return
    found = None
    for name, size in sorted(key for key in reach if not key[0].startswith('#') and key[1] > 1):
        start = [f[1] for f in forms if _name(f) == 'init' and _is_fact(f[1], name, size)]
        for k in range(size, 0, -1):
            for blank in BLANKS:
                if not found and any(t[k] == blank for t in start):
                    found = name, size, k, blank, sorted({t[1:k] + t[k + 1:] for t in start})
    if not found:
        return
    name, size, k, blank, places = found
    place, filled = _fresh(forms, 'place'), _fresh(forms, 'filled')

    def reads(goal):
        return _name(goal) == 'true' and _is_fact(goal[1], name, size)

    def rest(term):
        return term[1:k] + term[k + 1:]
    out, prov = [], {}
    for i, form in enumerate(forms):
        head = _head(form)
        if _name(head) in ('init', 'next') and _is_fact(head[1], name, size) and head[1][k] == blank:
            continue
        if _is_rule(form):
            values, body = {g[1][k] for g in _body(form) if reads(g) and _is_var(g[1][k])}, []
            for goal in _body(form):
                if reads(goal) and goal[1][k] == blank:
                    body += [(place,) + rest(goal[1]), ('not', (filled,) + rest(goal[1]))]
                elif _name(goal) == 'not' and reads(goal[1]) and goal[1][1][k] == blank:
                    body.append((filled,) + rest(goal[1][1]))
                elif not (_name(goal) == 'distinct' and blank in goal[1:] and values & set(goal[1:])):
                    body.append(goal)
            form = _rule(_head(form), body)
        _with(out, prov, [form], {i})
    args = tuple('?A%d' % n for n in range(size - 1))
    whole = (name,) + args[:k - 1] + ('?Value',) + args[k - 1:]
    _with(out, prov, [_rule((filled,) + args, [('true', whole)])] + [(place,) + p for p in places])
    yield out, prov, lambda t: None if _is_fact(t, name, size) and t[k] == blank else t, _same


# ---- conditions -----------------------------------------------------------------------------------------------------------

def _lists(forms, reach):
    """{(fact, arguments, place): lists that have every value seen or written there, the smallest first}."""
    lists = {name: {row[0] for row in rows} for name, rows in _tables(forms).items() if len(next(iter(rows))) == 1}
    out = {}
    for (name, size), seen in reach.items():
        for k, values in seen.items():
            values = set(values) | {t[k] for t in _state_terms(forms) if _is_fact(t, name, size) and not _is_var(t[k])}
            fit = sorted((len(lists[u]), u) for u in lists if values <= lists[u])
            if fit:
                out[name, size, k] = [u for _n, u in fit]
    return out


def _implied(form, lists):
    """[(variable, the lists it is in)] for what the rule reads of the state."""
    return [(x, lists[g[1][0], len(g[1]) - 1, k]) for g in _body(form) if _name(g) == 'true' and isinstance(g[1], tuple)
            for k, x in enumerate(g[1][1:], 1) if _is_var(x) and (g[1][0], len(g[1]) - 1, k) in lists]


def add_ranges(forms, reach):
    lists, out, prov = _lists(forms, reach), [], {}
    for i, form in enumerate(forms):
        body = list(_body(form)) if _is_rule(form) else []
        for x, names in _implied(form, lists) if body else ():
            if not any((name, x) in body for name in names):
                body.append((names[0], x))
        _with(out, prov, [_rule(_head(form), body) if body else form], {i})
    if out != list(forms):
        yield out, prov, _same, _same


def drop_ranges(forms, reach):
    lists, out, prov = _lists(forms, reach), [], {}
    for i, form in enumerate(forms):
        if _is_rule(form):
            sure = {(name, x) for x, names in _implied(form, lists) for name in names}
            form = _rule(_head(form), [g for g in _body(form) if g not in sure])
        _with(out, prov, [form], {i})
    if out != list(forms):
        yield out, prov, _same, _same


def distinct_table(forms, reach):
    tables, players, names = _tables(forms), set(_roles(forms)), {}

    def values(x, body):
        """What the variable can be, as far as each condition says so."""
        found = None
        for goal in body:
            if not isinstance(goal, tuple):
                continue
            sets = []
            if goal[0] in ('role', 'does') and goal[1] == x:
                sets = [players]
            elif goal[0] in ('true', 'does') and isinstance(goal[-1], tuple):
                term = goal[-1]
                seen = reach.get((('#' if goal[0] == 'does' else '') + term[0], len(term) - 1), {})
                sets = [set(seen.get(k, ())) for k, y in enumerate(term[1:], 1) if y == x]
            elif goal[0] in tables:
                sets = [{row[k] for row in tables[goal[0]]} for k, y in enumerate(goal[1:]) if y == x]
            for one in sets:
                found = one if found is None else found & one
        return found or set()
    new = []
    for form in forms:
        body = []
        for goal in _body(form) if _is_rule(form) else ():
            if _name(goal) == 'distinct' and _is_var(goal[1]) and _is_var(goal[2]):
                one, two = values(goal[1], _body(form)), values(goal[2], _body(form))
                if one and two and 2 <= len(one | two) <= TABLE_VALUES and all(isinstance(v, str) for v in one | two):
                    key = tuple(sorted(one | two))
                    names.setdefault(key, None)
                    goal = ('#', key) + goal[1:]
            body.append(goal)
        new.append((_head(form), body) if _is_rule(form) else form)
    if not names:
        return
    rows = []
    for key in sorted(names):
        names[key] = _fresh(list(forms) + rows, 'different')
        rows += [(names[key], a, b) for a in key for b in key if a != b]
    out, prov = [], {}
    for i, (form, made) in enumerate(zip(forms, new)):
        _with(out, prov, [_rule(made[0], [(names[g[1]],) + g[2:] if g[0] == '#' else g for g in made[1]])
                          if _is_rule(form) else form], {i})
    _with(out, prov, rows)
    yield out, prov, _same, _same


def table_distinct(forms, _reach):
    tables, players, use = _tables(forms), set(_roles(forms)), {}
    for name, rows in tables.items():
        values = {x for row in rows for x in row}
        if len(next(iter(rows))) == 2 and rows == {(a, b) for a in values for b in values if a != b}:
            of = 'role' if values == players else next((t for t in sorted(tables) if tables[t] == {(v,) for v in values}), None)
            if of:
                use[name] = of
    if not use or any(_name(g) == 'not' and _name(g[1]) in use for f in forms for g in _body(f)):
        return
    out, prov = [], {}
    for i, form in enumerate(forms):
        if _is_rule(form):
            body = []
            for goal in _body(form):
                body += [(use[goal[0]], x) for x in goal[1:] if _is_var(x)] + [('distinct',) + goal[1:]] \
                    if _name(goal) in use else [goal]
            form = _rule(_head(form), list(dict.fromkeys(body)))
        elif _name(form) in use:
            continue
        _with(out, prov, [form], {i})
    yield out, prov, _same, _same


def named_not(forms, _reach):
    ruled = {_name(_head(f)) for f in forms if _is_rule(f)}
    out, prov, helpers, users = [], {}, {}, collections.defaultdict(set)
    for i, form in enumerate(forms):
        body = []
        for goal in _body(form) if _is_rule(form) else ():
            if _name(goal) == 'not' and isinstance(goal[1], tuple) and goal[1][0] in ruled and _vars(goal):
                says = next((g for g in _body(form) if isinstance(g, tuple) and g[0] not in (
                    'not', 'distinct', 'or', 'and', 'does', 'legal') and _vars(goal) <= _vars(g)), None)
                if says:
                    args = tuple(sorted(_vars(goal), key=repr(goal).index))
                    key = _shape(('<=', ('x',) + args, says, goal)), says[0], goal[1][0]
                    if key not in helpers:
                        name = _fresh(list(forms) + [h for _n, h in helpers.values()], 'no_' + goal[1][0])
                        helpers[key] = name, _rule((name,) + args, [says, goal])
                    users[key].add(i)
                    goal = (helpers[key][0],) + args
            body.append(goal)
        _with(out, prov, [_rule(_head(form), body) if _is_rule(form) else form], {i})
    for key, (_name_, helper) in helpers.items():
        _with(out, prov, [helper], users[key] if len(users[key]) == 1 else ())
    if helpers:
        yield out, prov, _same, _same


# ---- what is moved (the user's examples of 2026-12-30) -----------------------------------------------------------------------

def _turn_facts(forms):
    """{fact that a move needs of its mover: (moves that need it, as patterns with fresh variables; the moves that do not)}: whose turn it is."""
    out = {}
    legal = [f for f in forms if _is_rule(f) and _name(_head(f)) == 'legal' and len(_head(f)) == 3]
    for name in sorted({g[1][0] for f in legal for g in _body(f) if _name(g) == 'true' and isinstance(g[1], tuple) and g[1][1:] == (_head(f)[1],)}):
        real, idle = {}, set()
        for f in legal:
            who, move = _head(f)[1:]
            if ('true', (name, who)) not in _body(f):
                idle.add(move)
            elif isinstance(move, tuple):
                real[move[0], len(move)] = (move[0],) + tuple('?Any%d' % k for k in range(1, len(move)))
            else:
                real[move, 0] = move
        if not any(_is_var(m) for m in (*idle, *real.values())) and not {_name(m) for m in idle} & {_name(m) for m in real.values()}:
            out[name] = [real[k] for k in sorted(real)], sorted(idle, key=repr)
    return out


def _passing(forms, name):
    """[(position, the condition that asks who has the turn, that player)] of all rules for whose turn it is next, or [] if one of them is of another kind."""
    out = []
    for i, form in enumerate(forms):
        if _is_rule(form) and _name(_head(form)) == 'next' and _name(_head(form)[1]) == name:
            asked = [g for g in _body(form) if _name(g) == 'true' and _is_fact(g[1], name, 1)]
            if len(asked) != 1:
                return []
            out.append((i, asked[0], asked[0][1][1]))
    return out


def turn_by_action(forms, _reach):
    """`next(control(o)) :- true(control(x))` -> `next(control(o)) :- does(x, mark(M, N))`, a rule for each kind of move."""
    for name, (real, _idle) in _turn_facts(forms).items():
        at = {i: (asked, who) for i, asked, who in _passing(forms, name)}
        if at and real:
            out, prov = [], {}
            for i, form in enumerate(forms):
                _with(out, prov, [form] if i not in at else [
                    _rule(_head(form), [('does', at[i][1], m) if g == at[i][0] else g for g in _body(form)]) for m in real], {i})
            yield out, prov, _same, _same


def turn_said(forms, _reach):
    """The same through a definition: `moved(P) :- does(P, mark(M, N))` and `next(control(o)) :- moved(x)`."""
    for name, (real, _idle) in _turn_facts(forms).items():
        at = {i: (asked, who) for i, asked, who in _passing(forms, name)}
        if at and real:
            out, prov, says, player = [], {}, _fresh(forms, 'moved'), _free(forms, '?Player')
            for i, form in enumerate(forms):
                _with(out, prov, [form] if i not in at else [
                    _rule(_head(form), [(says, at[i][1]) if g == at[i][0] else g for g in _body(form)])], {i})
            _with(out, prov, [_rule((says, player), [('does', player, m)]) for m in real], at if len(at) == 1 else ())
            yield out, prov, _same, _same


def turn_by_noop(forms, _reach):
    """The one who did nothing has the turn: `next(control(P)) :- does(P, noop)` for all rules that pass it on."""
    for name, (_real, idle) in _turn_facts(forms).items():
        at = [i for i, _asked, _who in _passing(forms, name)]
        if at and len(idle) == 1 and isinstance(idle[0], str):
            out, prov, player = [], {}, _free(forms, '?Player')
            for i, form in enumerate(forms):
                if i == at[0]:
                    _with(out, prov, [_rule(('next', (name, player)), [('does', player, idle[0])])], at)
                elif i not in at:
                    _with(out, prov, [form], {i})
            yield out, prov, _same, _same


def each_value(forms, _reach):
    """Rules that ask what was moved, written out for each value: `does(P, take(K))` -> `does(P, take(1))` and `does(P, take(2))`. The
    values are all that the rules allow, not those that were seen: in homestead cloth can be sold, though nobody did in the
    games played, and a text without it is another game (2026-12-30). Where the rules prove no list, nothing is written out."""
    from lgref.identify.v23_order import values_of
    out, prov, proved = [], {}, values_of(forms)
    for i, form in enumerate(forms):
        pick = None
        for g in _body(form) if _is_rule(form) else ():
            if _name(g) == 'does' and isinstance(g[2], tuple):
                may = {k: proved.get(('move', g[2][0], len(g[2]), k), ()) for k in range(1, len(g[2]))}
                pick = pick or next(((x, sorted(may[k])) for k, x in enumerate(g[2][1:], 1) if _is_var(x) and 2 <= len(may[k]) <= VALUES), None)
        _with(out, prov, [form] if pick is None else [
            _rule(_put(_head(form), {pick[0]: v}), [_put(g, {pick[0]: v}) for g in _body(form)]) for v in pick[1]], {i})
    if len(forms) < len(out) <= 3 * len(forms):
        yield out, prov, _same, _same


def named_does(forms, _reach):
    """`does(P, take(K))` -> `did_take(P, K)`, a definition for each kind of move; the rules ask it instead."""
    out, prov, says, users = [], {}, {}, collections.defaultdict(set)

    def told(goal, i):
        if _name(goal) == 'not':
            return ('not', told(goal[1], i))
        if _name(goal) != 'does' or not isinstance(goal[2], tuple):
            return goal
        key = goal[2][0], len(goal[2]) - 1
        if key not in says:
            says[key] = _fresh(forms, 'did_' + key[0])
        users[key].add(i)
        return (says[key], goal[1]) + goal[2][1:]
    for i, form in enumerate(forms):
        _with(out, prov, [_rule(_head(form), [told(g, i) for g in _body(form)]) if _is_rule(form) else form], {i})
    for key, name in says.items():
        args = tuple('?A%d' % k for k in range(1, key[1] + 1))
        _with(out, prov, [_rule((name, '?P') + args, [('does', '?P', (key[0],) + args)])], users[key] if len(users[key]) == 1 else ())
    if says:
        yield out, prov, _same, _same


FUNCTIONS = {f.__name__: f for f in (
    fold_table, turn_denied, turn_table, split_keep, merge_keep, touch_keep, spread_keep, split_roles, reverse_facts, reverse_moves, value_facts,
    no_blanks, add_ranges, drop_ranges, distinct_table, table_distinct, named_not,
    turn_by_action, turn_said, turn_by_noop, each_value, named_does)}
MEANING_REWRITES = tuple(FUNCTIONS)


# ---- the same game ----------------------------------------------------------------------------------------------------------

def seen_values(text, states):
    """{(fact, arguments): {place: values}} in the given positions; under '#' and its name for a move that is allowed there."""
    from lgref.bench import wellformed
    out, game = collections.defaultdict(lambda: collections.defaultdict(set)), wellformed.open_game(text)

    def note(name, term):
        for k, x in enumerate(term[1:], 1):
            out[name, len(term) - 1][k].add(x)
    for state in states:
        for fact in state:
            if isinstance(fact, tuple):
                note(fact[0], fact)
        wellformed.at(game, state)
        for role in () if game.is_terminal() else game.roles:
            for move in game.legal_moves(role):
                if isinstance(move, tuple):
                    note('#' + move[0], move)
    return out


def differences(text, new_text, states, fact=_same, move=_same):
    """What differs between two descriptions, played from `states`: players, start, end, payoffs, moves, what comes next (up to
    JOINT_MOVES joint moves from a position) and what the players are told. `fact` and `move` translate from the first
    to the second; a fact that is translated to None is not there. Empty if nothing differs."""
    from lgref.bench import wellformed as w
    one, two, bad = w.open_game(text), w.open_game(new_text), set()

    def facts(state):
        return frozenset(f for f in map(fact, state) if f is not None)

    def there(state):
        if not isinstance(state, w.Position):
            return facts(state)
        return w.Position(facts(state), [tuple((r, move(m)) for r, m in joint) for joint in state.history])
    if list(one.roles) != list(two.roles):
        return ['players']
    if facts(one.state) != frozenset(two.state):
        bad.add('start')
    for state in states:
        w.at(one, state)
        w.at(two, there(state))
        if one.is_terminal() != two.is_terminal():
            bad.add('end')
            continue
        if one.is_terminal():
            bad |= {'payoffs' for r in one.roles if w.goal_values(one, r) != w.goal_values(two, r)}
            continue
        legal = {r: one.legal_moves(r) for r in one.roles}
        bad |= {'moves' for r in one.roles if sorted(map(move, legal[r]), key=repr) != sorted(two.legal_moves(r), key=repr)}
        if bad:
            break
        for joint in itertools.islice(itertools.product(*(legal[r] for r in one.roles)), JOINT_MOVES):
            moves = dict(zip(one.roles, joint))
            turned = {r: move(m) for r, m in moves.items()}
            if facts(w.successor(one, state, moves)) != frozenset(w.successor(two, there(state), turned)):
                bad.add('next state')
            w.at(one, state)
            w.at(two, there(state))
            for r in one.roles:                             # what a player is told can be the move itself or not
                told, new = frozenset(one.percepts(r, moves)), frozenset(two.percepts(r, turned))
                if new not in (told, frozenset(map(move, told))):
                    bad.add('percepts')
    return sorted(bad)


def make(name, text, states):
    """(forms, provenance) of the first form of the rewording `name` that is valid GDL and the same game on `states`, or the
    reason, as text, why there is none."""
    from ggp.infix import parse_infix
    from lgref.bench import gdl_valid
    forms, why = parse_infix(text), 'nothing to change'
    for new, prov, fact, move in FUNCTIONS[name](forms, seen_values(text, states)):
        new_text = rewrites.to_text(new)
        read = parse_infix(new_text)
        if len(read) != len(new):
            why = '%d statements became %d when read back' % (len(new), len(read))
            continue
        faults = gdl_valid.faults(read) if not gdl_valid.faults(forms) else ()
        bad = ['invalid: %s' % (faults[0],)] if faults else differences(text, new_text, states, fact, move)
        if not bad:
            return read, prov
        why = 'another game: ' + ', '.join(bad)
    return why


def score(before, after, prov, n_original):
    """BCubed F1 of the reworded grouping against the original's, over the statements that some new one stands for."""
    from lgref.bench import experiments, metrics
    order = {i: s for i, s in enumerate(before.membership()[n] for n in before.node_ids)}
    reference = experiments._with_singletons({i: {('g', g) for g in groups} for i, groups in order.items()})
    projected = experiments._with_singletons(experiments.project(after, prov, n_original))
    return metrics.bcubed(projected, reference, sorted(set().union(*prov.values())))['f1']


#: They say the same only while exactly one player has the turn, which one position can show to be wrong (review 26).
EVERY_POSITION = ('turn_denied', 'turn_table', 'turn_by_action', 'turn_said', 'turn_by_noop')


def spread(played, n):
    """At most `n` of the positions, evenly from the first to the last: a game may be another one only near its end (review 25)."""
    return played if len(played) <= n else [played[k * (len(played) - 1) // (n - 1)] for k in range(n)]


def meaning_rows(game, methods, seeds=(0,), names=None, walks=3, states=40):
    """One row for each rewording, method and seed: {'game', 'rewrite', 'method', 'seed', 'f1', 'scored'}, or {'game',
    'rewrite', 'why'} where there is no such rewording of the game."""
    from ggp.infix import parse_infix
    from lgref.bench import catalog, experiments, wellformed
    from lgref.identify.clauses import normalize
    with open(catalog.game_path(game)) as handle:
        text = handle.read()
    walked = list(wellformed.walk(text, games=walks, seed=0)[0])
    played = spread(walked, states)
    nodes, before, rows = normalize(parse_infix(text)), {}, []
    for name in names or MEANING_REWRITES:
        made = make(name, text, walked if name in EVERY_POSITION else played)
        if isinstance(made, str):
            rows.append({'game': game, 'rewrite': name, 'why': made})
            continue
        new, prov = made
        reworded = normalize(new)
        for method in methods:
            for seed in seeds:
                if (method, seed) not in before:
                    before[method, seed] = experiments.grouping_for(method, nodes, seed)
                after = experiments.grouping_for(method, reworded, seed)
                rows.append({'game': game, 'rewrite': name, 'method': method, 'seed': seed, 'n_after': len(new),
                             'scored': len(set().union(*prov.values())),
                             'f1': score(before[method, seed], after, prov, len(nodes))})
    return rows


def main(argv=None):
    """python -m lgref.bench.meaning_rewrites --split dev --games nim,corridor --methods lgref_v23,lgref_v22 --out rows.json

    Writes {'split', 'methods', 'seeds', 'rows', 'seconds': {game: s}, 'failed': {game: reason}, 'commits': {game: commit}} after every game and goes on where a
    file with the same methods and seeds stops. A held-out game is refused by `heldout_guard` until the final run is declared."""
    import argparse
    import json
    import os
    import time
    from lgref.bench import experiments
    parser = argparse.ArgumentParser(description=main.__doc__.split('\n')[0])
    parser.add_argument('--split', default='dev')
    parser.add_argument('--games', default='')
    parser.add_argument('--methods', default='lgref_v23,lgref_v22,lgref_v21_ra,lgref_v2')
    parser.add_argument('--seeds', type=int, default=1)
    parser.add_argument('--out', required=True)
    args = parser.parse_args(argv)
    methods = args.methods.split(',')
    done = {'split': args.split, 'methods': methods, 'seeds': args.seeds, 'rows': [], 'seconds': {}, 'failed': {}, 'commits': {}}
    if os.path.exists(args.out):
        with open(args.out) as handle:
            old = json.load(handle)
        if any(old[k] != done[k] for k in ('split', 'methods', 'seeds')):
            raise SystemExit('%s holds another split, other methods or seeds' % args.out)
        done = dict(old, failed={}, commits=old.get('commits', {}))
    for game in experiments._games(args.split, args.games):
        if game in done['seconds']:
            continue
        begun = time.time()
        try:
            done['rows'] += meaning_rows(game, methods, range(args.seeds))
            done['seconds'][game] = round(time.time() - begun, 1)
            done['commits'][game] = experiments.commit()
        except (ArithmeticError, LookupError, RecursionError, TypeError, ValueError) as error:       # the others go on; never silent
            done['failed'][game] = '%s: %s' % (type(error).__name__, error)
        with open(args.out + '.part', 'w') as handle:
            json.dump(done, handle)
        os.replace(args.out + '.part', args.out)
        print(game, done['seconds'].get(game, 'FAILED ' + done['failed'].get(game, '')), flush=True)
    return 1 if done['failed'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
