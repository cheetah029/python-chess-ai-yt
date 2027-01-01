"""The value items of the steps added on 2026-12-24 and 12-25 (#648, #653), keyed by the line's own text, so that an
edit elsewhere in the file does not move them. `entries()` gives decisions.TABLE's form: {'path:line:value': decision}.
A text that is missing, or on two lines without a count here, is an error."""
import os

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
S = 'structural'
ONE = 'exactly one: with none or several there is no single place, and nothing is picked'
MANY = 'more than one: a single one is not a choice, or not a group'
KEYWORD = 'an option of an existing function, set as the method itself sets it'
ZERO = 'nothing counted yet, or no such pair'
FORM = 'the shape of a GDL term: how many parts it has'
O, V2, V23, CL, ME = ('lgref/identify/v23_order.py', 'lgref/identify/v2.py', 'lgref/identify/v23.py',
                      'lgref/identify/clauses.py', 'lgref/bench/methods.py')
LO, RUN = 'lgref/identify/louvain.py', 'docs/paper-a/runs/unexamined/README.md'
HEADS = 'docs/paper-a/runs/sweep_3c/extra/new_choices.json# "heads_name_only"'
LIB = "networkx's formula, step for step"


def part(key):
    return ('varied', 'part of choice:' + key, 'docs/paper-a/runs/final_screen/README.md', '')


def part2(key):
    return ('varied', 'part of choice:' + key, 'docs/paper-a/runs/equivalent/README.md', '')


def half():
    return ('varied', 'varied 12-31: any share, more than half, all: the 18 originals, 60 hand-made texts and 250 random games', 'docs/paper-a/runs/equivalent/README.md', '')


def same43():
    return ('varied', 'varied 12-31 (review 43): any share, more than half, all: the same groups in the 18 originals, 85 hand-made texts and 200 random games', 'docs/paper-a/runs/equivalent/README.md', '')


def same46():
    return ('varied', 'varied 2027-01-01 (review 46): any share, more than half, all: the same groups in the 18 originals, 85 hand-made texts, 240 random games and 94 games of review 46; '
            'one reworded game (ludo, the turn told by the move) needs more than half for what stays', 'docs/paper-a/runs/equivalent/README.md', '')


def same48():
    return ('varied', 'varied 2027-01-01 (review 48): any share, more than half, all: the same groups in the 18 originals, 85 hand-made texts, 140 random games and 66 games of '
            'review 48', 'docs/paper-a/runs/equivalent/README.md', '')


def s(why):
    return (S, why, '', '')


ITEMS = [
    (ME, 'def _v23_after(grouping, view, rules, nodes=None, seed=0, aside=None):', {'0': s('the default seed; every caller passes its own')}),
    (CL, 'if len(fits) > 1:', {'1': part('o_alias_ambiguous')}),
    (V2, "mentioned = named if len(named) == 1 or n.head_kind != 'legal' else mentioned", {'1': part('o_named_by_move')}),
    (V2, 'if max(homes.values(), default=0) == len(members) and \\', {'0': s(ZERO)}),
    (V2, 'sum(c == len(members) for c in homes.values()) > 1:', {'1': s('whole in two or more groups: an exact tie')}),
    (V23, 'if len(tied) == 1 and 2 * top > len(members):', {'2': part('o_passed_on_half')}),
    (O, 'if size[color[a]] == 1:', {'1': s('already singled out: refining further changes nothing')}),
    (O, 'steps, now = [color[a]], {k: 2 * c + (k == a) for k, c in color.items()}', {
        '2': s('doubles the colour numbers so that the marked one gets a number of its own')}),
    (O, 'for x, y in itertools.combinations(sorted(nodes, key=lambda n: n.node_id), 2):', {'2': s('pairs of statements')}),
    (O, 'sums[c] += together.get(pair, 0)', {'0': s('a pair never together counts zero')}),
    (O, "if h == 'knows' and len(t) in (2, 3):", {'2': s(FORM), '3': s(FORM)}),
    (O, "alias = isinstance(head, tuple) and node.head_kind == 'derived' and head[0] != 'sees' and len(body) == 1 \\", {
        '1': s('a statement with one condition only repeats it')}),
    (O, 'if None in about or len(about) > 1 or len(read) < FAMILY_MOVES or 2 * len(read) <= len(moves):', {
        '1': s(ONE), '2': part('o_shared_rules')}),
    (O, 'keys = v2.rule_keys(nodes, exclusions=True, parts=True)', {'True': s(KEYWORD)}),
    (O, 'if len(home) != 1:', {'1': s(ONE)}),
    (O, "elif isinstance(term, tuple) and term[0] in ('legal', 'does') and len(term) > 2:", {'2': s(FORM)}),
    (O, 'if len(where) == 1 and (len(piece) == 1 or 2 * len(piece & facts) <= len(piece)) \\', {
        '1': s(ONE), '2': part('o_divide')}),
    (O, 'keys = v2.rule_keys(view if view is not None else nodes, exclusions=True, parts=True)', {'True': s(KEYWORD)}),
    (O, 'texts=v2.structural_keys(nodes), strict=True, secondary=True, pool_unkeyed=set(),', {'True': s(KEYWORD)}),
    (O, 'if sum(len(p) > 1 for p in pieces) > 1:', {'1': s(MANY)}),
    (O, 'level = [p for g in groups for p in parts.get(g, [g]) if len(p) > 1 or g not in parts]', {'1': s(MANY)}),
    (O, 'stuck = [g for g in parts if any(len(p) == 1 and home(*p, level) is None for p in parts[g])]', {
        '1': s('a piece of a single statement')}),
    (O, 'lone, out = [s for pieces in parts.values() for p in pieces if len(p) == 1 for s in p], list(level)', {
        '1': s('a piece of a single statement')}),
    (O, 'keys, groups = v2.rule_keys(view, exclusions=True, parts=True), [frozenset(g) for g in groups]', {
        'True': s(KEYWORD)}),
    (O, '] if about_move(g) and len(f) == 1 and s in keys else []', {'1': s('a rule sets exactly one fluent')}),
    (O, 'if len(to) == 1:', {'1': s(ONE)}),
    (O, "if of <= g and all(n.head_kind == 'derived' and len(_head(n)) == 1 for n in defs[name]) \\", {
        '1': s('a helper without arguments')}),
    (O, '(homes if 2 * len(own | (facts(g) if len(own) > 1 else set())) > len(g) > 1 else rest).append(g)', {
        '1': part('o_join_endings'), '2': part('o_join_endings')}),
    (O, 'if len(near) == 1 and len(g - go) > 1:', {'1': s(ONE)}),
    (O, 'go = more if len(g - more) > 1 else go', {'1': s('no group is left with a single statement')}),
    (O, 'apart = [d for d in apart if len(d) > 1 and not d <= mere and not one_rule(d) and not two_cases(d)]', {
        '1': s('no group is left with a single statement')}),
    (O, "if name not in ('next', 'init', 'legal') or len(_head(node)) == 1:", {
        '1': s('a head without arguments')}),
    (O, 'if len(to) == 1 and to[0] != k and not any(s in keys for s in defined) \\', {'1': s(ONE)}),
    ('lgref/identify/clauses.py', 'if len(rules) != 1 or len(rules[0][1]) != 1:', {
        '1': s('another name has one rule with one condition')}),
    (O, "if isinstance(t, tuple) and (t[0] == word or t[0] in ('and', 'or') and len(t) == 2):", {
        '2': s('a connective with a single part is that part')}),
    (O, 'return parts[0] if len(parts) == 1 else (h,) + parts', {'1': s('a connective with a single part is that part')}),
    (O, 'for size in sorted({len(d) for d, _h in moves}, reverse=True):', {'True': s('the larger set goes first')}),
    (O, 'rule = forms[min(callers[name])] if len(rules) == 1 else ()', {'1': s('stated for one rule alone')}),
    (O, 'return rules.pop() if len(rule) == 3 and rule[2][0] == name and any(', {
        '3': s('a rule with one condition: the sign, the head and that condition')}),
    (O, 'if None not in rules.values() and len(set(rules.values())) > 1:', {'1': s('stated for different rules')}),
    (O, 'lost = [m for m in ends if len({e[m] for e in circle}) > 1]', {'1': s('a move in a circle has more than one end')}),
    (O, 'large = [ks for ks in joined.values() if len(ks) > 1 and sum(len(pieces[k]) for k in ks) >= JOINED]', {
        '1': s('a piece that nothing joins stays, whatever its size')}),
    (O, 'homes = [g for g in groups if len(g) > 1 and g & ends]', {'1': s(MANY)}),
    (O, 'if len(homes) != 1:', {'1': s(ONE)}),
    (O, 'lone = {s for g in groups if len(g) == 1 for s in g & ends', {'1': s('a statement alone in its group')}),
    (O, 'return [g | lone if g == homes[0] else g for g in groups if not (len(g) == 1 and g <= lone)]', {
        '1': s('a statement alone in its group')}),
    (O, 'keys, groups = v2.rule_keys(view, exclusions=True, parts=True), [set(g) for g in groups]', {'True': s(KEYWORD)}),
    (O, 'if len(at) != 1 or not outside or not outside <= set(of):', {'1': s(ONE)}),
    (O, 'or len(where[s]) != 1 for s in members):', {'1': s('a statement in several groups (an exact tie) stays')}),
    (O, 'alone = {k for k, g in enumerate(after) if len(g) == 1 and len(groups[k]) > 1}', {
        '1': s('no group is left with a single statement')}),
    (O, 'keys, flow = v2.rule_keys(view, exclusions=True, parts=True), v23_lone.Flow(nodes)', {'True': s(KEYWORD)}),
    (O, 'if len(others) == 1 and others & effects and len(writers) == 1:', {'1': s(ONE)}),
    # pieces 14 to 18 (2026-12-26, #660)
    (O, 'PULLED_OUT = 0.06', {'0.06': ('varied', 'part of choice:o_within_their_user',
                                       'docs/paper-a/runs/unexamined/README.md', '')}),
    (O, 'uses[name].append((k, t[0] == name and len(f) > 3 and len(t) == _arity(forms, defs, name)))', {
        '3': s(FORM + ': a rule with a condition beside this one')}),
    (O, "if name.startswith('r:') and not more and f[0] == '<=' and len(uses[name]) == 1:", {
        '1': s('used once: a condition of one rule')}),
    (O, 'return len(heads[0]) if len(heads) == 1 else None', {'1': s(ONE)}),
    (O, 'def made(groups, moves, alone=lambda left: len(left) == 1):', {
        '1': s('no group is left with a single statement')}),
    (O, 'def moved(groups, moves, alone=lambda left: len(left) == 1):', {
        '1': s('no group is left with a single statement')}),
    (O, 'head, (defs, use, denied) = {}, (collections.defaultdict(set) for _ in range(3))', {
        '3': s('three empty tables, one for each name')}),
    (O, 'and len({head[s] for s in denied[h] - defs[h]}) == 1 and size[h] <= len(denied[h] - defs[h])}', {
        '1': s('one other relation uses it')}),
    (O, 'if len(to) == 1 and users <= groups[to[0]] and whole and not defs[name] <= groups[to[0]]:', {
        '1': s(ONE), '0': s('the one group found')}),
    (O, 'if not users or d <= facts or len(home) != 1 or home[0] - mere <= d or users & home[0] \\', {
        '1': s(ONE), '0': s('the one group found')}),
    (O, 'if read and all(len(_head(by[s])) == 1 for s in d) \\', {'1': s('a head without arguments')}),
    (O, 'to = [k for k, g in enumerate(groups) if 2 * len(users & g) > len(users)] \\', {
        '2': ('varied', 'part of choice:o_strangers_home', 'docs/paper-a/runs/unexamined/README.md', '')}),
    (O, 'def _calls(term, no=False):', {'False': s('at the top of a condition nothing is denied yet')}),
    (O, "if term[0] == 'knows' and len(term) in (2, 3):", {'2': s(FORM), '3': s(FORM)}),
    (O, 'if len(values) > 1 and min(shared.values(), default=0) > 1:', {
        '1': s('more than one value; and a rule shared with at least one other value'), '0': s(ZERO)}),
    (O, 'return len(rest) == 1 or len(rest - own) == 1', {'1': s('a single rule')}),
    (O, "roles = {n.node_id for n in nodes if n.head_kind == 'role' or n.head_kind == 'derived' and len(n.raw) == 3", {
        '3': s(FORM + ': a rule with one condition')}),
    (O, 'and sum(m.head_predicate == n.head_predicate for m in nodes) == 1}', {'1': s(ONE)}),
    (ME, 'out = v23_order.with_twins(out, other, nodes, copies=False)', {'False': s(KEYWORD)}),
    (ME, 'lone = lambda g: {s for x in g.groups if len(x) == 1 for s in x}', {'1': s('a statement alone')}),
    (ME, 'def reading(own=frozenset(), tables=False):', {'False': s(KEYWORD)}),
    (ME, 'many = len(set(own) - pairs) >= v23_order.PULLED_OUT * rules and (every or any(len(c) > 2 and c & set(own) for c in alike))', {
        '2': ('varied', 'part of choice:o_within_their_user', 'docs/paper-a/runs/unexamined/README.md', '')}),
    (ME, 'own = v23_order.within_their_user(plain, tables=True)[1]', {'True': s(KEYWORD)}),
    (ME, 'every, group, again_copied = reading(frozenset(plain[i][1][0] for i in own), tables=True)', {'True': s(KEYWORD)}),
    (O, 'def within_their_user(forms, only=None, tables=False):', {'False': s(KEYWORD)}),
    (O, 'if len(d) > 1 and len(home) == 1 and users & home[0] and (listed or d & facts and all(', {
        '1': s('a table has more than one fact, so it is a group and not a statement alone; ' + ONE)}),
    (O, 'there = 2 * sum(Fraction(1, cases[defined[s]]) for s in users & g)', {
        '1': s('each definition has one vote, shared among its cases'),
        '2': ('varied', 'part of choice:o_strangers_home', 'docs/paper-a/runs/unexamined/README.md', '')}),
    # networkx's Louvain step with a certain end
    (LO, 'moves, improvement, seen, places = 1, False, set(), collections.Counter()', {'1': s('so that a first sweep runs')}),
    (LO, 'remove_cost = -weights2com[best_com] / m + resolution * (total[best_com] * degree) / (2 * m**2)', {'2': s(LIB)}),
    (LO, 'gain = remove_cost + wt / m - resolution * (total[nbr_com] * degree) / (2 * m**2)', {'2': s(LIB)}),
    (LO, 'if state in seen or places[state[0]] == 100:', {
        '100': s('only for totals that drift by rounding without repeating; never reached in 28,291 random graphs')}),
    (LO, "def louvain_communities(graph, weight='weight', resolution=1, seed=None, threshold=1e-07):", {
        "'weight'": s(KEYWORD), '1': s(KEYWORD + '; every caller passes its own'),
        '1e-07': ('varied', "networkx's default: 0, 1e-10, 1e-5, 1e-3", RUN, '')}),
    (LO, 'level.add_weighted_edges_from(graph.edges(data=weight, default=1))', {'1': s(LIB)}),
    # pieces 20 and 21 (2026-12-26, #660)
    (O, 'WRITTEN_OUT = 0.03', {'0.03': ('varied', 'part of choice:o_fold_cases', RUN, '')}),
    (O, 'tables = {k: rows for k, rows in tables.items() if len(rows) > 2}', {
        '2': ('varied', 'part of choice:o_fold_cases', RUN, '')}),
    (O, 'for i in members if len(members) > 2 else ():', {'2': s('fewer rules than a table has rows')}),
    (O, 'if len(rule) == 2 and set(rule[1][1:]) == set(_cases(size)):', {'2': s(FORM + ': a head without a condition')}),
    (O, 'if len(ways) > 1 or any(made & other and len(other) >= len(made) for other in found if other != made):', {
        '1': s(ONE)}),
    (O, "return [f[0] == '<=' and any(not _names_range(g, tables) for g in f[2:])", {
        '2': s(FORM + ': where the conditions of a rule begin')}),
    (O, 'NAMED = 0.2', {'0.2': ('varied', 'part of choice:o_read_names', RUN, '')}),
    (O, 'more = {forms[defs[name][0]][2][0] for name in denied if len(defs.get(name, ())) == 1 and len(', {
        '1': s('one rule: a name')}),
    (O, "forms[defs[name][0]]) == 3 and forms[defs[name][0]][0] == '<='} & set(defs) - denied", {
        '3': s(FORM + ': a rule with one condition')}),
    (O, "if more or f[0] != '<=' or len(f) != 3 or name in inside or i in use[name] or len(use[name]) < 2:", {
        '3': s(FORM + ': a rule with one condition'),
        '2': s('with one user it is a condition of that rule, which piece 18 reads')}),
    (O, 'TURNS = 200', {'200': ('varied', 'part of choice:o_argument_orders', 'docs/paper-a/runs/unexamined/README.md', '')}),
    (O, 'TRIALS = 1000', {'1000': ('varied', 'part of choice:o_argument_orders',
                                   'docs/paper-a/runs/unexamined/README.md', '')}),
    (O, "def __init__(self, forms, named=lambda name: name.startswith('r:')):", {
        "'r:'": s('the mark of a defined relation in `category_names`')}),
    (O, 'self.free[k] = {frozenset(p) for p in self.parts[k] if len(p) > 1}', {'1': s(MANY)}),
    (O, 'return any(len(p) > 1 and frozenset(p) not in self.free[k] for p in self.parts[k])', {'1': s(MANY)}),
    (O, 'if all(len(s) == 1 for s in slots):', {'1': s('every argument is told apart already')}),
    (O, "by[repr(sorted(seen[x])) if len(slot) > 1 else ''].append(x)", {'1': s(MANY)}),
    (O, 'if len(split[self.kind[k]]) == 1:', {'1': s('still one kind: nothing was told apart')}),
    (O, 'return go(orders, 0)', {'0': s('from the first step')}),
    (O, 'upto = [{x: max([n for y, n in level[:i + 1] if y == x] or [0]) for x in kinds} for i in range(len(level))]', {
        '0': s('no place is fixed yet')}),
    (O, 'if all(len(m) <= 2 for m in members.values()):', {
        '2': s('an original and its copy; more of one kind that call each other take too long and are not compared')}),
    (O, 'if any(len(m) == 2 for m in members.values()) and all(len(m) <= 2 for m in members.values()):', {
        '2': s('an original and its copy, as above')}),
    (O, 'm = todo.pop(0)', {'0': s('first in, first out: a called relation comes after its caller')}),
    (O, 'for x, y in itertools.combinations(range(begin, begin + len(part)), 2):', {'2': s('every pair')}),
    (O, 'alone = exchange(k, x, y, True) if len(orders) > 1 else None', {
        '1': s('with one relation the joint search is the same search'), 'True': s(KEYWORD)}),
    (O, 'own = [p for p in sorted(maps[0]) if p < maps[0][p]] if len(maps) == 1 else sorted(', {
        '1': s('two blocks change places: one exchange')}),
    (O, 'said = 1', {'1': s('the empty product')}),
    (O, 'return sets, (blocks, () if len(every) in (1, said) or len(every) > self.TURNS else tuple(sorted(every)))', {
        '1': s('only the order as it is')}),
    (O, "('and',) + tuple(args[i] for i in part) if len(part) > 1 else args[part[0]] for part in self.parts[k]]))", {
        '1': s(MANY)}),
    # piece 2 and the comparison of heads; keyed by line number until 2026-12-27
    (O, 'leaf(t[0], slot + ((f, 0),), si)', {'0': s('the name of a term is its place 0')}),
    (O, 'for i, c in enumerate(t[1:], 1):', {'1': s('arguments are counted from 1 (after the name)')}),
    (O, "step = (f, 'b') if (f == '<=' and i > 1) or f in UNORDERED else (f, i)", {
        '1': s('a rule: head, then its conditions, which have no order')}),
    (O, 'width = len(str(max(len(nodes) - 1, 0)))', {
        '0': s('the width of the largest rank; an empty description gives 0')}),
    (O, 'return int(a == b or (_var(a) and _var(b))), 1', {
        '1': ('varied', 'every place of a conclusion counts the same', HEADS, '')}),
    (O, 'return 0, 1', {
        '1': ('varied', 'a place where a name meets a term counts as one disagreeing place', HEADS, '')}),
    (O, 'open_ = [(len(v), c) for c, v in classes.items() if len(v) > 1]', {'1': s('more than one name looks alike')}),
    (O, 'return sorted((x for x in names if size[new[x]] == 1 and was[color[x]] > 1), key=new.__getitem__)', {
        '1': s('told apart from all others, and was not before')}),
    (O, 'result, text = best(ways[0]), len(ways) > 1 and one_way(ways[0])[0]', {'1': s('there is another way to compare')}),
    (ME, 'def run(method, nodes, seed=0, **kw):', {'0': s('the default seed; every caller passes its own')}),
    # pieces 22 and 23, and the repairs of pieces 12 and 16 (2026-12-27, #660)
    (ME, 'out = v23_order.with_twins(out, inside, nodes, copies=False)', {'False': s(KEYWORD)}),
    (ME, 'out = v23_order.with_twins(out, v23_order.with_most_users(out, spare, nodes), nodes, copies=False,', {
        'False': s(KEYWORD)}),
    (ME, 'out = v23_order.with_twins(out, v23_order.with_most_users(out, names, nodes), nodes, copies=False,', {
        'False': s(KEYWORD)}),
    (ME, 'leaves=False)', {'False': s(KEYWORD)}),
    (O, 'def with_twins(grouping, twin, nodes, copies=True, leaves=True):', {'True': s(KEYWORD)}),
    (O, 'if g & set(ends) and len(there) == 1 and len(g - (go := g & set(ends) | facts(g))) > 1:', {
        '1': s(ONE + '; and no group is left with a single statement')}),
    (O, 'plain = [f for f in said if len(f) > 2 and all(isinstance(a, str) and _var(a) for a in f[1][1:])', {
        '2': s(FORM + ': a rule with a condition')}),
    (O, 'if None not in made and len(made) == len(out) > 1:', {'1': s('a helper with one definition writes out one rule: '
                                                                  'nothing shows that there was a helper')}),
    (O, 'def of(names, rules=True):', {'True': s(KEYWORD)}),
    (O, 'return [i for i, n in enumerate(name) if n in names and (len(whole[i]) > 2 or not rules)]', {
        '2': s(FORM + ': a rule with a condition')}),
    (O, "kept = {_head_name(whole[i][1][1]) for i in of({'next', 'init'}, rules=False)", {'False': s(KEYWORD)}),
    (O, 'alike = {k: Fraction(2 * sum((here & words(k)).values()), sum(here.values()) + sum(words(k).values())) for k in among}', {
        '2': s("Dice's formula: twice what both say, over what each says")}),
    (O, "out, changes = {}, of({'next'}, rules=False)", {'False': s(KEYWORD)}),
    (O, 'rules, helpers = of({n}, rules=False), of((reached({n}) - {n}) & set(unused))', {'False': s(KEYWORD)}),
    (O, 'rules = of({n}, rules=False)', {'False': s(KEYWORD)}),
    (O, 'if all(len(k) == 1 for k in same.values()):', {'1': s(ONE)}),
    (O, 'elif len(rules) == 1 and len(whole[rules[0]]) == 3:', {
        '1': s('another name has one rule'), '3': s(FORM + ': a rule with one condition')}),
    # valid GDL, tables and messages (2026-12-27, #663)
    (ME, 'return v23_order.with_twins(out, v23_order.with_handed(out, handed, nodes), nodes, copies=False,', {'False': s(KEYWORD)}),
    (O, "if f[0] != '<=' or name(f[1]) != 'legal' or len(f) < 4:", {'4': s(FORM + ': a rule with two conditions or more')}),
    (O, 'if whole and not (len(use) == 1 and all(s in helper and len(by[s].raw) == 3', {
        '1': part('o_with_their_users'), '3': s(FORM + ': a rule with one condition')}),
    (O, 'single[head[0]].add(not body and len(head) == 2 and not _variables(head, set()))', {
        '2': s(FORM + ': a relation of one argument')}),
    (O, 'go = frozenset().union(*(g & told for g in groups if len(g - told) != 1))', {'1': part('o_messages')}),
    (O, 'if len(go) < 2:', {'2': part('o_messages')}),
    (O, 'leave = [frozenset(d) for (home, _to), d in leave.items() if len(home - gone[home]) > 1]', {'1': part('o_strangers_home')}),
    (O, 'while users and len(home) == 1 and not d <= facts:', {'1': s(ONE)}),
    (O, 'if len(d) > 1:', {'1': s('no group of one statement is made')}),
    (O, 'out += [frozenset(d) for d in tables] if g <= facts and len(tables) > 1 and all(len(d) > 1 for d in tables) \\', {
        '1': s('more than one table, and no group of one statement is made')}),
    # the last review (2026-12-28)
    (O, 'if a[0] == b[0] or len(a) == 2:', {'2': s(FORM + ': a term of one argument, where there is no order')}),
    (O, 'best = {0: (0, 0)}', {'0': s('no argument is paired yet and no leaf agrees')}),
    (O, 'if not done >> k & 1:', {'1': s('one bit for each argument that is paired')}),
    (O, 'after[done | 1 << k] = max(got, after.get(done | 1 << k, got))', {'1': s('one bit for each argument that is paired')}),
    (O, 'single = {s for g in grouping.groups if len(g) == 1 for s in g}', {'1': s('a statement alone')}),
    (O, 'to = {(g[0], g[1] == move) for g in f[2:] if g[1:] in ((who, move), (move, who)) and g[0].startswith(\'r:\')', {
        '1': s('the first argument of a relation, which is the move or the player')}),
    (O, 'and used[g[0]] == 1 and listed(g[0], g.index(move, 1))}', {'1': s(ONE + '; and the search begins at the first argument')}),
    (O, 'most, net = 1 + sum(q for _p, q in ways.values()), nx.Graph()', {'1': s('more than all leaves together, so that agreeing '
                                                                               'leaves count first')}),
    (O, 'return sum(p for p, _ in pairs), 1 + sum(q for _, q in pairs)', {'1': s('the name itself is a leaf')}),
    (O, 'PAIRED = 12', {'12': s('decides only the time: both ways of pairing give the same numbers (180 random pairs)')}),
    (O, 'pairs = [ways[min(e), max(e)] for e in nx.max_weight_matching(net, maxcardinality=True)]', {
        'True': s('every argument must be paired: False leaves some out and miscounts the leaves (810 of 1,000 random pairs; True: 0)')}),
    (O, 'JOINED = 25', {'25': ('varied', 'the size below which the pieces of a divided group are joined again: 20, 22, 25, 27, 28 and 30 on Royal Chess '
                                         '(25 and 27: the endgame rule as the rulebook has it); 0 of 1,620 development runs change, one game reaches the step',
                               'docs/paper-a/runs/unexamined/README.md', '')}),
    (O, "less = {forms.get(form(n.raw[:k] + n.raw[k + 1:])) for k in range(2, len(n.raw)) if n.raw[k][0] != 'does'} - {None}", {
        '2': s('the conditions of a rule begin after `<=` and the head')}),
    (O, 'return found[0] if len(found) == 1 else None', {'1': s(ONE)}),
    (O, 'go = [d for name, d in defs.items() if len(d) > 1 and d <= facts and d < g and use[name] - d and not use[name] & g - d]', {
        '1': s('a table has two facts or more, as in the rest of the step')}),
    (O, 'if go and len(left) > 1 and not left <= facts:', {'1': s('nobody is left alone')}),
    (V23, 'def _rule_fluent_flow(work, views, plumbing=None, again=False):', {'False': s('the first pass; the later ones say so')}),
    # the steps of 2026-12-29 (docs/paper-a/runs/equivalent)
    (ME, 'out = v23_order.with_twins(out, v23_order.with_most_users(out, rows, nodes), nodes, copies=False,', {
        'False': s(KEYWORD)}),
    (ME, 'out = v23_order.with_twins(out, v23_order.with_most_users(out, denials, nodes), nodes, copies=False,', {
        'False': s(KEYWORD)}),
    (O, 'size[k], members[k] = 1, [s]', {
        '1': s('a single statement')}),
    (O, 'return round(linked[a][b] / (size[a] * size[b]), 9)', {
        '9': s('mean shares are compared after rounding, so that float noise parts no tie: shares differ by 1/32 over the pairs at least')}),
    (O, "if 2 * sum(name in asked(('move', m)) for m in read) >= len(read):", {
        '2': part2('o_turn_records')}),
    (O, 'if len(rules) > 1 and len(read) >= FAMILY_MOVES and 2 * len(read) > len(moves) and len(said) == len(rules) \\', {
        '1': s(MANY), '2': part2('o_turn_records')}),
    (O, 'and len(constants) == 1 and all(n.actions_read and name not in {f[2:] for f in behind(n)} for n in rules):', {
        '1': s('all rules leave the same constants behind')}),
    (O, "if n.raw[0] == '<=' and len(n.raw) == 3 and n.node_id not in ids and n.fluents_written:", {
        '3': s(FORM)}),
    (O, 'if len(to) == 1 and len(home) == 1 and s not in groups[to[0]] and not denied & moving:', {
        '1': s(ONE)}),
    (O, "effects -= {s for s in effects if len(by[s].raw) == 3 and by[s].raw[2][0] != 'true'", {
        '3': s(FORM)}),
    (O, 'if len(to) == 1 and k not in to and not any(defs[name] & g for name in asked):', {
        '1': s(ONE)}),
    (O, "players = sorted({f[1] for f in raw.values() if f[0] == 'role' and len(f) == 2 and isinstance(f[1], str)})", {
        '2': s(FORM)}),
    (O, "return len(players) == 2 and len(rules) == 2 and all(r[0] == '<=' for r in rules) and exchanged(*rules, players)", {
        '2': s('the two players: with more, a rule about them is no pair of cases')}),
    (O, 'return any(2 * len(users & g) > len(users) for g in groups if g != home)', {
        '2': s('more than half of its users: the same majority as in the rest of the step')}),
    (O, 'view, _views, aside = v23.analyse(nodes, v23.RULES_C3F12L, with_twins=True)', {
        'True': s(KEYWORD)}),
    (O, 'if turned == a or not mine or len(mine) != len(other) or len(mine) > 3 or set(mine) & set(other):', {
        '3': s('up to three facts are paired in every way, six at most; rules of two cases name fewer')}),
    (O, "players = sorted({f[1] for f in by.values() if f[0] == 'role' and len(f) == 2 and isinstance(f[1], str)})", {
        '2': s(FORM)}),
    (O, 'if len(g) == 1:', {
        '1': s('a single statement')}),
    (O, 'if len(g) != 2 or len(players) != 2 or not g <= set(by):', {
        '2': s('the two players: with more, a rule about them is no pair of cases')}),
    (O, 'if reads and (len(to) == 1 or all(len(groups[j] - aside) == 1 for j in to)):', {
        '1': s(ONE)}),
    (O, "players = sorted({f[1] for f in forms if f[0] == 'role' and len(f) == 2 and isinstance(f[1], str)})", {
        '2': s(FORM)}),
    (O, "elif f[0].startswith('r:') and len(f) in (2, 3) and all(isinstance(x, str) for x in f):", {
        '2': s(FORM), '3': s(FORM)}),
    (O, 'if name in ruled or len(players) != 2 or len(rows) != 2 or sum(n == name for n, _s in facts) > 1:', {
        '1': s('one relation has one number of arguments here'), '2': s('the two players: with more, a rule about them is no pair of cases')}),
    (O, 'if set(rows.values()) == ({(a, b), (b, a)} if size == 2 else {(a,), (b,)}):', {
        '2': s(FORM)}),
    (O, "if f[0] != '<=' and len(f) == 2 and (f[0] == 'role' or f[0].startswith('r:')) and f[0] not in ruled \\", {
        '2': s(FORM)}),
    (O, "if kind == 'does' and len(term) == 3:", {
        '3': s(FORM)}),
    (O, "yield ('does', '', 0, 0), term[1]", {
        '0': s('a key for the player of a move, not a number')}),
    (O, "yield (kind, '?', 0, 0), inner", {
        '0': s('a key for a fact given as a variable, not a number')}),
    (O, 'def kept(x, body, told=True):', {
        'True': s(KEYWORD)}),
    (O, 'rest = tuple(g for g in f[2:] if not (g[0] in lists and len(g) == 2 and isinstance(g[1], str) and _var(g[1])', {
        '2': s(FORM)}),
    (O, 'and g[0] in kept(g[1], f[2:], told=False)))', {
        'False': s(KEYWORD)}),
    (O, "players = {f[1] for f in forms if f[0] == 'role' and len(f) == 2 and isinstance(f[1], str)}", {
        '2': s(FORM)}),
    (O, "if term[0] in ('true', 'next', 'init') and len(term) == 2:", {
        '2': s(FORM)}),
    (O, 'if size.setdefault(name, len(inner) if isinstance(inner, tuple) else 1) != (', {
        '1': s(FORM)}),
    (O, 'len(inner) if isinstance(inner, tuple) else 1):', {
        '1': s(FORM)}),
    (O, 'if len(players) < 2:', {
        '2': s('with one player there is nothing to tell apart')}),
    (O, 'if len(best) == 1:', {
        '1': s(ONE)}),
    (O, 'return size[a] == size[b] and own[a] != own[b] and 2 * both > max(sum(used[a].values()), sum(used[b].values())) \\', {
        '2': part2('o_equivalent_readings')}),
    (O, 'if len(no) != 1 or not rest or len(set(args)) < len(args) or _variables(no[0], set()) - set(args) \\', {
        '1': s('one denial: with more it is a condition of its own')}),
    (O, 'def _states_read(term, no=False):', {
        'False': s('no condition is under `not` at the start')}),
    (O, "if term and term[0] == 'true' and len(term) == 2:", {
        '2': s(FORM)}),
    (O, 'and len({_left_behind(n) for n in those}) == 1:', {
        '1': s('all rules leave the same constants behind')}),
    (O, 'if len(facts) == 1 and facts <= short and any(d <= g for g in groups) \\', {
        '1': s('every user of the helper sets one and the same fact')}),
    (O, 'and not any(2 * len(users & g) > len(users) for g in groups):', {
        '2': part2('o_one_state')}),
    (O, 'if len(found) > 1 and not any(g & go and rest and one_rule(rest) for g, rest in zip(groups, left)):', {
        '1': part2('o_one_state')}),
    (O, 'own = {s for d in defs.values() if len(d) == 1 or all(len(_head(by[s])) == 1 for s in d) for s in d}', {
        '1': part2('o_whole_endings')}),
    (O, 'pair = next(((a, b) for a, b in itertools.combinations(sorted(pure, key=sorted), 2)', {
        '2': s('pairs of groups')}),
    (O, "if term and term[0] == 'does' and len(term) == 3:", {
        '3': s(FORM)}),
    (O, "players = {n.raw[1] for n in nodes if n.head_kind == 'role' and len(n.raw) == 2 and isinstance(n.raw[1], str)}", {
        '2': s(FORM)}),
    (O, "if g[0] == 'true' and isinstance(g[1], tuple) and g[1][0] == name and len(g[1]) == 2:", {
        '2': s('a fact with one argument, the player')}),
    (O, 'if not all(isinstance(f, tuple) and len(f) == 2 and asked for f, asked in said):', {
        '2': s('a fact with one argument, the player')}),
    (O, "if n.head_kind == 'legal' and n.raw[0] == '<=' and len(n.raw[1]) == 3 and isinstance(n.raw[1][2], str) \\", {
        '3': s(FORM)}),
    (O, 'and len(g - go - beside) > 1 and not one_rule(g - go - beside):', {
        '1': part2('o_turn_rules')}),
    (O, 'if any(g & passes for g in alone) and len(alone) > 1:', {
        '1': s(MANY)}),
    (O, 'elif len(alone) == 1 and passes <= alone[0] and not alone[0] & idle:', {
        '1': s(ONE)}),
    (O, "return {t[1] for t in rule[1:] if isinstance(t, tuple) and len(t) > 1 and t[0] in ('legal', 'goal', 'does', 'role')}", {
        '1': s(FORM)}),
    (O, "if g[0] == 'true' and isinstance(g[1], tuple) and len(g[1]) == 2 and g[1][1] in _who(n.raw)}", {
        '2': s('a fact with one argument, the player')}),
    (O, "if n.head_kind == 'legal' and n.raw[0] == '<=' and len(n.raw[1]) == 3:", {
        '3': s(FORM)}),
    (O, 'if len(moves) < 2:', {
        '2': s('a single move has nothing to be parted from')}),
    (O, 'if set(seen) != rest - beside or any(k > 1 and s not in inline for s, k in seen.items()):', {
        '1': s('used by two moves or more')}),
    (O, 'return parts + ([rest & beside] if rest & beside else []) if len(parts) > 1 else [rest]', {
        '1': s('nothing was parted')}),
    (O, "inline = {n.node_id for n in nodes if n.head_kind == 'derived' and rules[_head_name(n.raw)] == 1 and _head_name(n.raw) not in needed}", {
        '1': s('a helper of one rule: with two it is a choice between them and cannot stand in one rule')}),
    (O, 'home = told if len(told) == 1 else made', {
        '1': s(ONE)}),
    (O, 'if len(home) == 1:', {
        '1': s(ONE)}),
    (O, 'facts[OTHER, 2] = {-1: tuple(players), -2: tuple(players[::-1])}', {
        '2': s('a table with two arguments')}),
    (O, "players = tuple(sorted({f[1] for f in forms if f[0] == 'role' and len(f) == 2 and isinstance(f[1], str)}))", {
        '2': s(FORM)}),
    (O, 'if len(players) != 2:', {
        '2': s('the other player: there are exactly two')}),
    (O, 'if not isinstance(head, tuple) or len(head) != 2 or not all(isinstance(x, str) for x in head):', {
        '2': s('a fact with one argument, the player')}),
    (O, 'if set(about) & set().union(*(_variables(g, set()) for g in free)) or len(about) > 4 \\', {
        '4': part2('o_turn_by_table')}),
    (O, 'return len(g[1]) == 2 and put.get(g[1][1], g[1][1]) == has', {
        '2': s('a fact with one argument, the player')}),
    (O, "return said[0] in players if g[0] == 'role' else len(said) == 2 and said[0] != said[1]", {
        '2': s('a table with two arguments, or `distinct`')}),
    (O, "if len(start[name]) != 1 or start[name][0][0] != 'init' or len(start[name][0][1]) != 2 or start[name][0][1][1] not in players:", {
        '2': s('a fact with one argument, the player')}),
    (O, 'if not players or len(tables) > 1 or not any(', {
        '1': s(ONE)}),
    (O, "return g[0] == 'true' and _head_name(g[1]) in turns and isinstance(g[1], tuple) and len(g[1]) == 2", {
        '2': s('a fact with one argument, the player')}),
    (O, 'who, has = denied[0][1][1][1], _cases(1)[0]', {
        '1': s('one new variable')}),
    (O, 'elif len(said) == 1 and not denied and len(apart) == 1 and said[0][1][1] in apart[0][1:] and len(set(apart[0][1:])) == 2:', {
        '2': s('two different terms')}),
    (O, 'if len(tables) != 1:', {
        '1': s(ONE)}),
    (O, 'rule = _put(forms[first], dict(zip(players, _cases(2))))', {
        '2': s('one variable for each player')}),
    (O, 'inside = [x for x in _cases(2) if x not in _variables(rule[1], set())] or [_cases(2)[0]]', {
        '2': s('one variable for each player')}),
    (O, 'out[first] = rule + ((tables[0], inside[0], next(x for x in _cases(2) if x != inside[0])),)', {
        '2': s('one variable for each player')}),
    (O, "names = {f[1][0] for f in forms if f[0] == '<=' and len(f) == 3 and isinstance(f[1], tuple) and len(f[1]) == 2 and f[1][0].startswith('r:')", {
        '2': s(FORM), '3': s(FORM)}),
    (O, "if term and term[0] in names and len(term) == 2 and isinstance(term[1], str) and term[1].startswith('o:'):", {
        '2': s(FORM)}),
    (O, "if f[0] == '<=' and len(f) == 3 and isinstance(f[1], tuple) and f[1][0].startswith('r:') and f[2][0] != 'not' \\", {
        '3': s(FORM)}),
    (O, 'and all(isinstance(x, str) and _var(x) for x in f[1][1:]) and len(set(f[1][1:])) == len(f[1]) - 1 >= 1 \\', {
        '1': s('at least one argument, all different')}),
    (O, "if f[0] == '<=' and len(f) == 3 and isinstance(f[1], tuple) and f[1][0].startswith('r:'):", {
        '3': s(FORM)}),
    (ME, 'out = v23_order.with_twins(out, special, nodes, copies=False)', {
        'False': s(KEYWORD)}),
    (O, 'if isinstance(term, tuple) and len(term) == 1:', {
        '1': s('a name with a prefix is cut once: what stands behind it is the word')}),
    (O, 'if names[a] & asked[b] or names[b] & asked[a] or len(pure) == 2), None)', {
        '2': part2('o_whole_endings')}),
    (O, 'if len({there for _g, _go, there in moves}) == 1 and moves[0][2] not in [g for g, _go, _there in moves]:', {
        '1': s(ONE)}),
    (O, 'both = {n.node_id for n in nodes if count[n.node_id] > 1}', {
        '1': s('in two groups or more')}),
    (O, 'and not any(2 * len(go & g) > len(go) for g in groups) \\', {
        '2': part2('o_one_state')}),
    (O, "if len(of) == 1 and ('true', said) in of[0].raw[2:]:", {
        '1': s('exactly one rule says so')}),
    (O, "who = t[1] if t[0] == 'does' and len(t) == 3 and not _var(str(t[1])) else ''", {
        '3': s(FORM)}),
    (O, "if raw[0] == '<=' and len(raw) == 3 and _head_name(raw) == 'next' and raw[2][0] not in ('not', 'true', 'does'):", {
        '3': s(FORM)}),
    (O, 'if len(now) == 1 and any({s} | why <= set(g) for g in before) and not why <= now[0]:', {
        '1': s(ONE)}),
    (O, "if len(names) < 2 or any(by[s].head_kind != 'derived' or not users[s] & g for s in helpers.difference(*whys.values())) \\", {
        '2': s('one fact alone is one memory already')}),
    (O, 'for a, b in itertools.combinations(sorted(names), 2):', {
        '2': s('every pair')}),
    (O, 'if ends[a] == ends[b] and len(ends[a]) == 1 and None not in ends[a] and ends[a] != {frozenset()}:', {
        '1': s(ONE)}),
    (O, 'if len(parts) < 2:', {
        '2': s('nothing to divide')}),
    (O, 'if len(piece & kept - handed) == 1 and len(there) == 1:', {
        '1': s('the one rule of a fact, in one place')}),
    (O, 'if any(len(piece) == 1 for _of, piece in pieces):', {
        '1': s('a single statement would be left alone')}),
    (O, 'home = [k for k, g in enumerate(groups) if 2 * len(ids & g) > len(ids)]', {
        '2': part2('o_one_per_memory')}),
    (O, 'if len(home) != 1 or ids <= groups[home[0]] or groups[home[0]] & allowed:', {
        '1': s(ONE)}),
    (O, 'if len(go) < 2 or True not in kinds or False in kinds or not only_denied(f):', {
        '2': s('a single statement would stand alone')}),
    (O, "if len(home) == 1 and all(n.head_kind == 'derived' or n.node_id in go for n in view if n.node_id in home[0]):", {
        '1': s(ONE)}),
    (O, 'if len(parts) < 2 or sum(len(part) for _k, part in parts) != len(defs[name]) or users[name] <= effects:', {
        '2': s('it is split: two parts or more')}),
    (O, 'if len(to) != 1:', {
        '1': s(ONE)}),
    (O, "if len(home) != 1 or any(by[s].raw[0] != '<=' for s in d) or asking & groups[home[0]]:", {
        '1': s(ONE)}),
    (O, 'if len(there) != 2 or len({len(groups[k] & asking) for k in there}) != 1 or groups[there[0]] & groups[there[1]] & asking:', {
        '2': s('two other groups; with one or three nothing is shared by two')}),
    (O, 'if all(len(_head(by[s])) == 1 for s in d) and set().union(*(by[s].fluents_read for s in d)) & set().union(', {
        '1': s('a name alone: no arguments')}),
    (O, 'if len(d - mere) > 1:', {
        '1': part2('o_shared_by_two')}),
    (O, 'return moved(groups, moves, lambda left: len(left) == 1 or len(left - helpers) == 1)', {
        '1': s('a single statement would be left alone')}),
    (O, "bare = {_head_name(n.raw) for n in view if n.head_kind == 'derived' and len(_head(n)) == 1}", {
        '1': s('a name alone: no arguments')}),
    (O, 'if len(those) != 2:', {
        '2': s('exactly two groups; three wait for `whole_endings`')}),
    (O, "if d[0] == '<=' and isinstance(d[1], tuple) and d[1][0] in dropped and len(d[1]) == 2 and isinstance(d[1][1], tuple):", {
        '2': s(FORM)}),
    (O, 'lambda left: one_rule(left) or one_rule(left - helpers) or len(left - defined) == 1)', {
        '1': s('a single rule would be left alone')}),
    (O, "players, out = {n.raw[1] for n in view if n.head_kind == 'role' and len(n.raw) == 2}, {}", {
        '2': s(FORM)}),
    (O, "return g[0] == 'true' and isinstance(g[1], tuple) and g[1][0] == name and len(g[1]) == 2", {
        '2': s(FORM)}),
    (O, 'more = {(c, k) for c, ds in defs.items() if ds for k in range(1, len(_head(ds[0])) if isinstance(_head(ds[0]), tuple) else 0)', {
        '0': s(FORM), '1': s(FORM)}),
    (O, 'or any((g[0], k) in known and x == who for k, x in enumerate(g[1:], 1)) for g in body)', {
        '1': s(FORM)}),
    (O, 'have = {f[1] if isinstance(f, tuple) and len(f) == 2 else None for f in start[name]}', {
        '2': s(FORM)}),
    (O, "theirs = players & proved.get(('fact', name, 2, 1), players)", {
        '1': s(FORM), '2': s(FORM)}),
    (O, 'if len(who) < 2 or not have <= who or len(have) not in (1, len(who) - 1):', {
        '2': s('two players at least: a single one has no turn; one has it, or all but one')}),
    (O, 'if len(have) != (len(who) - 1 if waits else 1) or unsaid and waits:', {
        '1': s('one player has the turn')}),
    (O, "if not players or not legal or any(f[0] != '<=' or len(f[1]) != 3 for f in legal) or not any(", {
        '3': s(FORM)}),
    (O, "return goal[1][1] if goal[0] == 'true' and isinstance(goal[1], tuple) and goal[1][0] == name and len(goal[1]) == 2 else None", {
        '2': s(FORM)}),
    (O, "if users and users <= set(passing) and all(forms[i][0] == '<=' and len(forms[i]) == 3 and forms[i][2][0] == 'does' and forms[i][1][1:] == (forms[i][2][1],)", {
        '3': s(FORM)}),
    (O, "if goal[0] in ('true', 'next', 'init') and len(goal) == 2:", {
        '2': s(FORM)}),
    (O, "return [(('fact', what[0], len(what), k), x) for k, x in enumerate(what[1:], 1)] if isinstance(what, tuple) else []", {
        '1': s(FORM)}),
    (O, "if goal[0] in ('does', 'legal') and len(goal) == 3:", {
        '3': s(FORM)}),
    (O, "return [(('mover', kind), goal[1])] * (not _var(kind)) + ([(('move', what[0], len(what), k), x) for k, x in enumerate(what[1:], 1)] if isinstance(what, tuple) else [])", {
        '1': s(FORM)}),
    (O, "return [((goal[0], len(goal), k), x) for k, x in enumerate(goal[1:], 1)] if goal[0] not in ('distinct', 'not', 'or', 'and', 'goal') else []", {
        '1': s(FORM)}),
    (O, "if head[0] == 'legal' and len(head) == 3 and isinstance(head[2], str) and _var(head[2]):", {
        '3': s(FORM)}),
    (O, "for rows in {frozenset((x,) for x in v) for slot, v in proved.items() if slot[0] == 'move' and len(v) > 2} - listed:", {
        '2': part2('o_fold_moves')}),
    (O, "kinds = [proved.get(slot) for g in rule[2:] if isinstance(g, tuple) for slot, x in _slots(g) if slot[0] == 'move' and x == _cases(1)[0]]", {
        '1': s(FORM)}),
    (O, 'WIDELY, ASKING = 3, 6', {
        '3': part2('o_settled'), '6': part2('o_settled')}),
    (ME, 'pairs = set().union(*(c for c in alike if len(c) == 2 and not c <= set(own)))', {
        '2': s('written twice; three or more equal ones are the sign of conditions pulled out of rules')}),
    (O, 'shared = {ids[i] for i in handed if sum(ids[i] in g for g in out) > 1}', {
        '1': s('a rule of two groups; and not if a single rule would be left')}),
    (O, 'alone = {s for s in shared if all(len(g - shared) > 1 for g in out if s in g)}', {
        '1': s('a rule of two groups; and not if a single rule would be left')}),
    (O, 'if len(d) < 2 or len(home) != 1 or not table(name, defs[name]) or not any(users[c] & home[0] for c in (name, *same)):', {
        '1': s('exactly one group'), '2': s('a table of two facts or more')}),
    (O, 'one = len(rest) == 1 or None not in names and all(len(defs[c]) == 1 for c in names) and names <= set(alike.get(min(names), ()))', {
        '1': s('a single rule, or one definition with its copies')}),
    (O, 'if one and asking(name, home[0], same) > 1:', {
        '1': part2('o_settled')}),
    # the repairs of 12-31 (reviews 38 to 41)
    (O, 'if goals and not goals & g and len(home) == 1:', {'1': s(ONE)}),
    (O, "if n.head_kind == 'derived' and n.raw[0] == '<=' and len(_head(n)) == 1:", {'1': s('a definition without arguments')}),
    (O, "over = {c: d for c, d in defs.items() if users[next(iter(d))] and all(by[u].head_kind == 'terminal' and len(by[u].raw) == 3 for u in users[next(iter(d))])}", {'3': s('one condition, which names the definition')}),
    (O, 'if len(there) == len(home) == 1 and there != home:', {'1': s(ONE)}),
    (O, 'def _phase(body, turn, some=False, tables=()):', {'False': s(KEYWORD)}),
    (O, "if g[0] == 'true' and isinstance(g[1], tuple) and len(g[1]) == 2 and isinstance(g[1][1], str) and not _var(g[1][1]):", {'2': s('a fact with one value'), '1': s('its value')}),
    (O, "elif g[0] == 'true' and isinstance(g[1], tuple) and len(g[1]) == 1:", {'1': s('a fact without a value')}),
    (O, 'have |= named if len(named) == 1 else set()', {'1': s(ONE)}),
    (O, 'def idle_chance(view, groups, only=False, nodes=(), handing=()):', {'False': s(KEYWORD)}),
    (O, "players, legal = {n.raw[1] for n in view if n.head_kind == 'role' and len(n.raw) == 2}, [n for n in view if n.head_kind == 'legal']", {'2': s('`role(p)`'), '1': s('its name')}),
    (O, "turns = [proved.get(('fact', name, 2, 1)) for name in {f for n in legal for f in n.fluents_read}]", {'2': s('a fact with one value'), '1': s('its value')}),
    (O, 'turns = [set().union(*(t for t in turns if t and len(t) > 1 and t < players))]', {'1': s('more than one player: a turn goes round')}),
    (O, 'home = [k for k, g in enumerate(groups) if 2 * len(g & real) > len(real)]', {'2': half()}),
    (O, 'return set().union(*(d for d, _h in moves)) if only else moved(groups, moves, lambda left: one_rule(left) or len(set(left) - defined) == 1)', {'1': s('a single rule would be left')}),
    (O, 'if g and g <= keeps and len({rules[s] for s in g}) == 1:', {'1': s('rules about one fact')}),
    (O, 'home = [k for k, q in enumerate(groups) if 2 * len(q & others) > len(others)]', {'2': half()}),
    (O, 'moves += [(g, home[0])] if len(home) == 1 else []', {'1': s(ONE)}),
    (O, 'home = [k for k, q in enumerate(left) if k != i and 2 * len(q & need) > len(need)]', {'2': half()}),
    (O, 'to |= {i: home[0]} if len(home) == 1 else {}', {'1': s(ONE)}),
    (O, 'home = [k for k, q in enumerate(left) if 2 * len(q & of) > len(of)]', {'2': half()}),
    (O, 'if len(home) == 1:', {'1': s(ONE)}),
    (O, 'go = set() if any(one_rule(rest) and not (len(rest) > 1 and rest <= defined) for rest in left) else roles', {'1': s('a definition of several rules is no single rule')}),
    (O, "if len(here) > 1 and here <= {one, *others} and all(defs[c] <= g for c in here) and any(by[s].raw[0] == '<=' for s in g) and any(", {'1': s('two definitions or more')}),
    (O, 'pure += [g for g in groups if g & ends and len(rest := g - ends - own - listed) == 1 and g not in pure and all(', {'1': s('one rule beside the endings: "all may always wait"')}),
    (O, 'aside = {s for s in helps - asked if len(defs[_head_name(by[s].raw)]) == 1 and not users[s] & rest}', {'1': s('a name defined once')}),
    (O, 'if len(most) == 1:', {'1': s(ONE)}),
    (O, 'if len(pure) + len(go) < 2 or not pure:', {'2': s('two groups at least: one alone has nothing to join')}),
    (O, 'apart = [frozenset(t) for t in tables.values() if len(t) > 1]', {'1': s(MANY)}),
    (O, 'if len(of) == 1 and isinstance(of[0], tuple) and len(of[0]) == 3 and sum(x in players for x in of[0][1:]) == 1:', {'1': s('holds once at the start, and one of the two is a player'), '3': s(FORM)}),
    (O, 'where[name] = 1 if of[0][1] in players else 2', {'1': s(FORM), '2': s(FORM)}),
    (O, "if term[0] in ('true', 'next', 'init') and len(term) == 2 and isinstance(term[1], tuple) and term[1][0] in where and len(term[1]) == 3:", {'2': s(FORM), '3': s(FORM)}),
    (O, "elif (sides or name in wide) and g[0] not in inside and len(g) == 2 and len(defined[g[0]]) == 1 and defined[g[0]][0][0] == '<=' \\", {'1': s('a name defined once'), '2': s(FORM)}),
    (O, 'if len(asked) == 2 and not here & of - {s} and len(home) == 1 and of - {s} <= home[0] \\', {'1': s(ONE), '2': s('the step is about rules that ask two moves')}),
    (O, 'and sum(bool(allow[m] & here) for m in asked) == 1 and any(allow[m] <= home[0] for m in asked):', {'1': s('it stands with one of the two')}),
    (O, 'alone = {next(iter(g)) for g in groups if len(g) == 1 and g <= set(by)}', {'1': s('a group of one statement')}),
    (O, 'if len(pair) == 1:', {'1': s(ONE)}),
    (O, 'if len({rules[s] for s in g & keeps}) > 1 and g <= keeps:', {'1': s('two facts at least')}),
    (O, 'if len({rules[s] for s in bare}) < 2:', {'2': s('one fact that nothing sets; of two there is no telling'), '1': s(ONE)}),
    (O, 'if g not in groups or not others or len(home) != 1 or home[0] == g or not others <= home[0]:', {'1': s(ONE)}),
    (O, 'if len(where) == 1 and asked:', {'1': s(ONE)}),
    (O, 'elif not any(g & passes for g in alone) and idle and sum(bool(g & passes) for g in groups) == 1 and not any(g >= both for g in groups):', {'1': s(ONE)}),
    (O, 'home = [q for q in groups if q is not g and 2 * len(q & does) > len(does)]', {'2': same43()}),
    (O, 'stage = len(asked) == len(start) == 1 and not _atoms_in(start[0], set()) & players', {'1': s('one fact for the whole game: a stage')}),
    (O, 'if stage and len(home) == 1:', {'1': s(ONE)}),
    (O, 'beside, used, made = (collections.defaultdict(collections.Counter) for _k in range(3))', {'3': s('three counters')}),
    # the repairs after review 44
    (O, 'return {name: k for name, of in rows.items() for k in (0, 1) if name not in ruled and all(len(row) == 2 for row in of)', {'1': s('the two columns of a table of two, `side(P, T)`: a form'), '2': s('the two columns of a table of two, `side(P, T)`: a form')}),
    (O, 'and len({row[k] for row in of}) == len(of) > 1 and players - apart <= {row[k] for row in of} <= players', {'1': s('two players on a side at least')}),
    (O, 'and not {row[1 - k] for row in of} & players and len({row[1 - k] for row in of}) > 1}', {'1': s('two sides at least: with one there is no turn')}),
    (O, "on = {n.raw[2 - sides[_head_name(n.raw)]] for n in nodes if n.head_kind == 'fact' and _head_name(n.raw) in sides}", {'2': s('the two columns of a table of two, `side(P, T)`: a form')}),
    (O, "turns = {_head(n)[1][0] for n in nodes if n.raw[0] == 'init' and isinstance(n.raw[1], tuple) and len(n.raw[1]) == 2 and n.raw[1][1] in on}", {'2': s('a fact with one value')}),
    (O, 'of[g[2 - sides[g[0]]]].add(g[1 + sides[g[0]]])', {'2': s('the two columns of a table of two, `side(P, T)`: a form')}),
    (O, 'one = {side: min(who & set(head) if len(who) > 1 else who) for side, who in of.items() if len(who) == 1 or len(who & set(head)) == 1}', {'1': s('of two players on one side, the one the statement is about')}),
    (O, "if isinstance(t, tuple) and t[0] == 'true' and isinstance(t[1], tuple) and len(t[1]) == 2 and t[1][0] in turns and t[1][1] in one:", {'2': s('a fact with one value')}),
    (O, 'nodes, wide = _turns_alone(nodes, players | {n.raw[2 - k] for name, k in _sides(nodes, players).items() for n in nodes if _head_name(n.raw) == name})', {'2': s('the two columns of a table of two, `side(P, T)`: a form')}),
    (O, 'of[goal[2 - sides[goal[0]]]].add(goal[1 + sides[goal[0]]])', {'2': s('the two columns of a table of two, `side(P, T)`: a form')}),
    (O, 'if len(({f[1] for f, _a in said} | first) & players) > 1:', {'1': s('more than one player: a turn goes round')}),
    (O, "view = _turns_alone(view, {n.raw[1] for n in view if n.head_kind == 'role' and len(n.raw) == 2 and isinstance(n.raw[1], str)})[0]", {'2': s('`role(p)`')}),
    (O, "seats = {n.raw[1] for n in view if n.head_kind == 'role' and len(n.raw) == 2 and isinstance(n.raw[1], str)}", {'2': s('`role(p)`')}),
    (O, "turns += [proved.get(('fact', name, 3, k)) for name in {f for n in legal for f in n.fluents_read} for k in (1, 2)]", {'2': s('a fact with two values'), '3': s('a fact with two values')}),
    (O, 'if rest != g and rest and (one_rule(rest) or len(rest - defined) == 1) and not only and any(', {'1': s('a single rule would be left')}),
    (O, 'if len(home) == 1 and reads:', {'1': s(ONE)}),
    # the repairs after review 45
    (O, 'if len(g - copied) == 1 and g <= defined and (asked := users[next(iter(g - copied))]):', {'1': s('a group of one statement')}),
    (O, 'if len(home) > 1 and g - copied <= theirs:', {'1': s('asked in several groups')}),
    (O, 'if len(home) == 1 and home[0] & ends:', {'1': s(ONE)}),
    (O, "if n.head_kind == 'fact' and table not in ruled and table not in tables and len({x for row in rows[table] for x in row} & players) > 1:", {'1': s('more than one player: a turn goes round')}),
    (O, "first = {_head(n)[1][1] for n in nodes if n.raw[0] == 'init' and isinstance(n.raw[1], tuple) and len(n.raw[1]) == 2 and n.raw[1][0] == name}", {'2': s('a fact with one value')}),
    (O, "if g & go and rest & listed and len(rest - listed) == 1 and _home_of_a_move(rest - listed, view, left, go, name) == 'turn':", {'1': s('a single statement would be left')}),
    (O, 'elif len(home := [j for j, q in enumerate(left) if j != k and q and q <= beside and all(asking[s] and asking[s] <= left[k] for s in q)]) == 1:', {'1': s(ONE)}),
    (O, 'if len(here) == 1 and lone:', {'1': s(ONE)}),
    (O, "return _facts_of_each(forms, {n.raw[2 - sides[_head_name(n.raw)]] for n in said if n.head_kind == 'fact' and _head_name(n.raw) in sides})", {'2': s('the two columns of a table of two, `side(P, T)`: a form')}),
    (O, 'for k, g in enumerate(f[2:], 2):', {'2': s('the conditions of `<= head conditions` begin at place 2')}),
    (O, 'if all(x and x[0] for x in each) and len({x[1] for x in each}) == 1:', {'1': s(ONE)}),
    # the repairs after review 48
    (O, "if len({by[s].head_kind for s in ends}) == 2 and any(_moves_asked(by[s].raw[2:]) for s in g - ends if by[s].raw[0] == '<='):", {'2': s('both kinds: when the game ends, and who wins')}),
    (O, 'places, sizes, asked, parents = (collections.defaultdict(set) for _k in range(4))', {'4': s('four tables')}),
    (O, 'for k, x in enumerate(term[1:], 1):', {'1': s('the arguments of `(name, ...)` begin at place 1')}),
    (O, 'places[(str(at[0]), at[1], len(term), k)].add((x[0], len(x)) if isinstance(x, tuple) and len(x) > 1 else None)', {'1': s('a name with arguments')}),
    (O, 'strip = {at: wrap for at, of in places.items() if len(of) == 1 and (wrap := next(iter(of))) and wrap[0] not in heads', {'1': s('one kind of term in every use of the place'), '2': s('the lengths count the names, which are two')}),
    (O, 'home = [j for j, q in enumerate(groups) if 2 * len(q & does) > len(does) and not q & allowed]', {'2': same48()}),
    (O, 'to |= {s: home[0] for s in of & g - turn if len(home) == 1 and player(s) not in here}', {'1': s(ONE)}),
    (O, 'if len(who) == 1 and None not in who:', {'1': s(ONE)}),
    (O, 'if len(homes) != 1 or not told <= keeps or len(facts) != 1 or 2 * len(groups[min(homes)] & of) <= len(of):', {'1': s(ONE), '2': same48()}),
    (O, 'home = [k for k, g in enumerate(groups) if 2 * len(g & others) > len(others)]', {'2': same48()}),
    (O, 'if at and len(home) == 1 and not any(groups[k] & others for k in at) and all(groups[k] - listed - allowed for k in at):', {'1': s(ONE)}),
    # the repairs after review 46
    (O, "if len(allow) != 1 or any(n.head_kind not in ('legal', 'derived', 'fact') for n in rules):", {'1': s('one rule that allows a move')}),
    (O, 'home = most if len(most) == 1 else []', {'1': s(ONE)}),
    (O, 'most = [k for k, q in enumerate(left) if 2 * len(q & others) > len(others)]', {'2': same46()}),
    (O, "return home[0] if len(home) == 1 else 'turn'", {'1': s(ONE)}),
    (O, 'home = [k for k, q in enumerate(left) if 2 * len(q & real) > len(real)]', {'2': same46()}),
    (O, "if f[0] == '<=' and f[1][0] == 'legal' and f[1][1] in players and (f[1][2] if isinstance(f[1][2], str) else f[1][2][0]) in acts:", {'2': s('`legal(player, move)`')}),
    (O, 'whose = {**own, **{name: min(ps) for name, ps in movers.items() if len(ps) == 1}}', {'1': s('one player alone can act')}),
    (O, 'return home[0] if len(home) == 1 else None', {'1': s(ONE)}),
    (O, 'if len(facts) != 1 or not rest <= set(changed) | defined:', {'1': s('rules about one fact')}),
    (O, 'go = {g: g & may & legal for g in groups if g & ends and g & may & legal and not one_rule(g - (may & legal))} if len(home) == 1 and idle else {}', {'1': s(ONE)}),
    (O, 'copied = {s for s in g if len(g) > 1 and any(s in q for q in groups if q != g)}', {'1': s('more than one statement: a lone one has no copy to leave out')}),
    (O, "if len(have) == 1 and not have & (players | on) and sum(isinstance(x, str) and (x in players or _var(x)) for x in {_head(n)[1][1] for n in of}) > 1:", {'1': s('more than one value that is a player: a turn goes round')}),
    (O, 'if len(have) > 1 and have == tossed.keys() and all(tossed.values()) and len({m[0] for ms in tossed.values() for m in ms}) == 1 \\', {'1': s('two or more could start, but one move of chance decides it: the same move, and no outcome for two of them')}),
    (O, 'if g <= keeps and len({rules[s] for s in g}) > 1 and all(done[s] for s in g):', {'1': s('more than one fact: they can part')}),
    (O, 'if sum(not any(2 * len(q & x) > len(x) for q in groups) for x in sets) < 2:', {'2': ('varied', same46()[1] + '; and at most one fact is left without a place: of two there is no telling', same46()[2], '')}),
    (O, 'bare |= {s for s in g if not (len(home[s]) == 1 and sets[s] <= home[s][0])}', {'1': s(ONE)}),
    (O, "if f[0] == '<=' and f[1][0] == 'next' and len(names := facts(f[1], set())) == 1:", {'1': s('a rule that sets one fact')}),
    (O, 'while len(after[x]) == 1 and after[x][0] and len(after[x][0]) == 1 and (x := min(after[x][0])) not in ring:', {'1': s('set by one rule, from one fact: the turn only passes')}),
    (O, 'return frozenset(ring) if x == a and len(ring) > 1 and len({whose[y] for y in ring if y in whose}) == len(ring) else None', {'1': s('a circle has two facts or more, each of another player')}),
]


def entries():
    out, text = {}, {}
    for path, line, decided in ITEMS:
        if path not in text:
            with open(os.path.join(REPO, path), encoding='utf-8') as h:
                text[path] = [x.split('  #')[0].strip() for x in h.read().split('\n')]
        at = [i for i, x in enumerate(text[path], 1) if x == line]
        if not at:
            raise KeyError('%s: no line %r' % (path, line))
        for i in at:
            for value, decision in decided.items():
                out['%s:%d:%s' % (path, i, value)] = decision
    return out
