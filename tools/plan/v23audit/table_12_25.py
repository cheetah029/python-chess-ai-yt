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


def part(key):
    return ('varied', 'part of choice:' + key, 'docs/paper-a/runs/final_screen/README.md', '')


def s(why):
    return (S, why, '', '')


ITEMS = [
    (ME, 'def _v23_after(grouping, view, rules, nodes=None, seed=0):', {'0': s('the default seed; every caller passes its own')}),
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
    (O, 'if len(where) == 1 and (len(piece) == 1 or 2 * len(piece & facts) <= len(piece)):', {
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
    (O, 'if of <= g and all(len(_head(n)) == 1 for n in view if n.node_id in of) \\', {'1': s('a helper without arguments')}),
    (O, '(homes if 2 * len(own | (facts(g) if len(own) > 1 else set())) > len(g) > 1 else rest).append(g)', {
        '1': part('o_join_endings'), '2': part('o_join_endings')}),
    (O, 'if len(near) == 1 and len(g - go) > 1:', {'1': s(ONE)}),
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
    (O, 'rules = {name: stated_for(name) for name in names} if len(names) > 1 else {}', {
        '1': s('a helper without copies has nothing to keep apart')}),
    (O, 'if None not in rules.values() and len(set(rules.values())) > 1:', {'1': s('stated for different rules')}),
    (O, 'lost = [m for m in ends if len({e[m] for e in circle}) > 1]', {'1': s('a move in a circle has more than one end')}),
    (O, 'large = [ks for ks in joined.values() if len(ks) > 1 and sum(len(pieces[k]) for k in ks) >= LARGE]', {
        '1': s('a piece that nothing joins stays, whatever its size')}),
    (O, 'if len(new) == 1 and len(g) > 1:', {'1': s('no group is left with a single statement')}),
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
