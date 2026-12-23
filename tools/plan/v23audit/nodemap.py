"""Map every decision-bearing node on V2.3's traced lines to a registry entry (#648).

Rules, in order (each mapping records the rule that made it):
1. on a line that holds a registry literal/default/constant entry -> part of that entry;
2. inside the line range of a choice: entry's `where` -> part of that choice;
3. a type, None, keyword-name or membership test (isinstance, `is None`, `in` against a name
   tuple/set, `==` against a string) -> structural: it reads the language or a record field;
4. a keyword argument whose value is not a literal -> structural: it passes a computed value on;
5. any/all, sorted without a key, sum used to count -> structural: existence, a canonical order,
   counting;
6. otherwise -> the item-by-item table NODE_TABLE in decisions.py (keyed file:line:kind), which must
   hold every remaining node.
"""
import ast
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import decisions as dec  # noqa: E402
import nodes as nd  # noqa: E402


def _ranges(items):
    out = []
    for e in items:
        for m in re.finditer(r'(lgref/[\w/]+\.py):(\d+)(?:-(\d+))?', e.get('where', '') or ''):
            out.append((m.group(1), int(m.group(2)), int(m.group(3) or m.group(2)), e['key']))
        for m in re.finditer(r'(?:^|[ (,])(\d+)(?:-(\d+))?', ''):
            pass
    return out


STRUCT_TEST = re.compile(r"isinstance\(|is None|is not None|\bin \(|\bnot in \(|== '|!= '|in KEYWORD|in _NOT|"
                         r"in CONTROL|in ROLE|in UNIVERSAL|in HELPER|\.startswith\(|hasattr\(|callable\(")


def map_nodes(registry, root=nd.REPO):
    items = registry['items']
    on_line = {}
    for e in items:
        if e.get('kind') in ('literal', 'default', 'constant'):
            on_line.setdefault((e['file'], e['line']), e['key'])
    ranges = _ranges(items)
    table = getattr(dec, 'NODE_TABLE', {})
    out = []
    for rel, ls in registry['lines'].items():
        for n in nd.decision_nodes(rel, set(ls), root):
            key = '%s:%d:%s' % (rel, n['line'], n['kind'])
            how = None
            if key in table:
                how = ('table', table[key])
            elif '%s:%d' % (rel, n['line']) in dec.NODE_LINES:
                how = dec.NODE_LINES['%s:%d' % (rel, n['line'])]
            elif (rel, n['line']) in on_line:
                how = ('part of', on_line[(rel, n['line'])])
            else:
                for f, a, b, k in ranges:
                    if f == rel and a <= n['line'] <= b:
                        how = ('part of', k)
                        break
            if how is None and n['kind'] in ('test', 'compare', 'boolop') and STRUCT_TEST.search(n['source']):
                how = ('structural', 'a type, None, name or membership test')
            if how is None and n['kind'] == 'keyword':
                how = ('structural', 'a keyword argument passing a computed value')
            if how is None and n['kind'] == 'default':
                names = [c for (f, c) in dec.CONSTANTS if f.endswith('.py')]
                hit = [e['key'] for e in items if e.get('kind') == 'constant'
                       and e.get('role', '').split(':', 1)[-1] in n['source']]
                if hit:
                    how = ('part of', hit[0])
                else:
                    how = ('structural', 'a default bound to a computed or registered value')
            if how is None and n['kind'] in ('test', 'boolop') and n['op_free']:
                how = ('structural', 'a truth or emptiness test of a computed value')
            if how is None and n['kind'] == 'compare' and n['detail'] in ('Eq', 'NotEq', 'In', 'NotIn', 'Is', 'IsNot'):
                how = ('structural', 'an equality or membership test of computed values (identity, not a threshold)')
            if how is None and n['kind'] == 'call' and n['detail'] in ('any', 'all', 'sorted', 'sum'):
                how = ('structural', 'existence, a canonical order or counting')
            if how is None and n['kind'] == 'call' and n['detail'] in ('sorted(key=)', 'sort(key=)'):
                how = ('part of', 'choice:order')
            out.append(dict(n, key=key, mapped=how))
    # a test or boolean operator that holds comparisons is part of them, when all on its line are mapped
    by_line = {}
    for n in out:
        if n['kind'] == 'compare':
            by_line.setdefault((n['file'], n['line']), []).append(n['mapped'])
    for n in out:
        if n['mapped'] is None and n['kind'] in ('test', 'boolop') and not n['op_free']:
            got = by_line.get((n['file'], n['line']), [])
            if got and all(got):
                n['mapped'] = ('part of', 'its comparisons on line %d' % n['line'])
    return out
