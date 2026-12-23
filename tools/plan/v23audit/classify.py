"""Build V2.3's value registry from a trace (#648).

    python tools/plan/v23audit/classify.py TRACE.json > docs/paper-a/v23-value-registry.json

Every item from `extract` gets exactly one class from, in order: the item-by-item TABLE
(decisions.py), the module-constant table, 12k's rule chain, the structural rules (autoclass.py),
and two last rules for strings and orders. An item that none of these decides is 'UNDECIDED' and
the registry test fails on it.
"""
import ast
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import autoclass  # noqa: E402
import decisions as dec  # noqa: E402
import extract  # noqa: E402
import independent  # noqa: E402
import nodemap  # noqa: E402
import nodes as nd  # noqa: E402


def decide(item):
    f, line, kind, value = item['file'], item['line'], item['kind'], item['value']
    for key in ('%s:%d:%s' % (f, line, value), '%s:%d' % (f, line)):
        if key in dec.TABLE:
            return dec.TABLE[key]
    if not item.get('function_ran', True):
        return (dec.M, "in a function V2.3 never enters on the 324 traced runs (18 dev games, original and 17 "
                       'rewrites): an option V2.3 leaves off, or code of another method', '', '')
    if f == 'lgref/identify/heldout_guard.py':
        return dec.CONSTANTS[(f, '*')]
    if f == 'lgref/bench/experiments.py':
        return (dec.S, 'the bench dispatches on the method name', '', '')
    if kind == 'constant':
        name = item['role'].split(':', 1)[1]
        for key in ((f, '%s:%s' % (name, ast.literal_eval(value))), (f, name)):
            if key in dec.CONSTANTS:
                return dec.CONSTANTS[key]
    if f == 'lgref/identify/v23.py' and 40 <= line <= 106 and isinstance(ast.literal_eval(value), str):
        if line in dec.CHAIN:
            return (dec.V, "a rule of 12k's chain, switched on by %s and compared on and off there" % dec.CHAIN[line],
                    dec.D23 + '## ' + dec.CHAIN[line], '')
        return (dec.M, 'a rule set of another development method (not in 12k)', '', '')
    if kind == 'order':
        return dec.CHOICES['choice:order']
    if kind == 'random':
        return (dec.V, 'run seeds and seeded statement order in each consensus run; 5 seeds, every subset re-scored',
                dec.SEEDS, '')
    auto = autoclass.classify(item)
    if auto:
        return (auto[0], auto[1], '', '')
    if kind in ('literal', 'constant') and isinstance(ast.literal_eval(value), str):
        return (dec.S, 'a name, label or format (option names are registered where the option is set)', '', '')
    return ('UNDECIDED', '', '', '')


def build(trace):
    items = extract.extract(trace)
    defaults = {(i['file'], i['line'], i['value']) for i in items if i['kind'] == 'default'}
    constants = {(i['file'], i['line'], i['value']) for i in items if i['kind'] == 'constant'}
    out = []
    for it in items:
        if it['kind'] == 'literal' and it['role'] == 'signature':
            if (it['file'], it['line'], it['value']) in defaults:
                continue      # the same value is registered as the function's default
            cls, note, record, earlier = (dec.M, "a default of a function whose body never runs on V2.3's path "
                                          '(its definition line runs at import)', '', '')
        elif it['kind'] == 'literal' and (it['file'], it['line'], it['value']) in constants:
            continue          # the same value is registered as the module constant
        else:
            cls, note, record, earlier = decide(it)
        key = '%s:%d:%s:%s' % (it['file'], it['line'], it['kind'], it['value'])
        entry = dict(it, key=key, cls=cls, note=note, record=record)
        if earlier:
            entry['earlier'] = earlier
        if cls == dec.N:
            entry['disclosed'] = 'not varied for V2.3 (audit #648, 2026-12-22); ' + (
                'varied only for an older version: ' + earlier if earlier else 'never varied')
        out.append(entry)
    for key, (cls, note, record, earlier) in sorted(dec.CHOICES.items()):
        entry = {'key': key, 'kind': 'choice', 'cls': cls, 'note': note, 'record': record}
        if key in dec.NONNUMERIC:
            d = dec.NONNUMERIC[key]
            entry.update(where=d['where'], order=d['order'], exposed=d['exposed'],
                         alternatives=d['alternatives'], priority=d['priority'])
        if earlier:
            entry['earlier'] = earlier
        if cls == dec.N:
            entry['disclosed'] = 'not varied for V2.3 (audit #648, 2026-12-22); ' + (
                'varied only for an older version: ' + earlier if earlier else 'never varied')
        out.append(entry)
    # the independent reader's 108 decisions (#648): new ones become choice: entries; every entry
    # records which independent items it answers, or that the audit found it alone
    ind = independent.table()
    for r in ind:
        if r['status'] != 'new':
            continue
        entry = {'key': r['key'], 'kind': 'choice', 'cls': r['cls'], 'note': r['decides'], 'record': r['record'],
                 'where': r['where'], 'order': r['order'], 'exposed': r['exposed'],
                 'alternatives': r['alternatives'], 'priority': r['priority']}
        if r['earlier']:
            entry['earlier'] = r['earlier']
        if r['bug']:
            entry['bug'] = r['bug_why']
        if r['declared']:
            entry['declared'] = r['declared']
        if r['cls'] == dec.N:
            entry['disclosed'] = 'not varied for V2.3 (audit #648, 2026-12-22); ' + (
                'varied only for an older version: ' + r['earlier'] if r['earlier'] else 'never varied')
        out.append(entry)
    by_key = {e['key']: e for e in out}
    for r in ind:
        if r['status'] in ('new', 'matched'):
            e = by_key.get(r['key'])
            if e is None:
                raise KeyError('independent #%d maps to a missing entry %s' % (r['n'], r['key']))
            e.setdefault('independent', []).append(r['n'])
            if r['status'] == 'matched' and r['bug']:
                e['bug'] = r['bug_why']
            if r['status'] == 'matched' and r['declared']:
                e['declared'] = r['declared']
    for e in out:
        if e['kind'] == 'choice' and 'independent' not in e:
            e['found_by'] = 'audit'
    for key, (cls, note, record, earlier) in sorted(dec.PROTOCOL.items()):
        entry = {'key': key, 'kind': 'protocol', 'cls': cls, 'note': note, 'record': record}
        if cls == dec.N:
            entry['disclosed'] = 'not varied (audit #648, 2026-12-22): a protocol decision reported as fixed'
        out.append(entry)
    reg = {'items': out, 'lines': trace['lines']}
    node_rows = [{'key': n['key'], 'col': n['col'], 'detail': n['detail'], 'how': list(n['mapped'] or ('', ''))}
                 for n in nodemap.map_nodes(reg)]
    pins = []
    for rel, ls in sorted(trace['lines'].items()):
        for name, a, b, h, entered in nd.functions(rel, set(ls)):
            if entered:
                pins.append({'file': rel, 'function': name, 'line': a, 'end': b, 'sha256_16': h,
                             'nodes': sum(1 for n in node_rows if n['key'].startswith(rel + ':')
                                          and a <= int(n['key'].split(':')[1]) <= b)})
    return {'method': trace['method'], 'independent': ind, 'nodes': node_rows, 'functions': pins, 'frozen': 'e3e9d35465b1af439fb69f4a6a87a876726dd19a',
            'traced': trace['done'], 'lines': trace['lines'], 'items': out}


if __name__ == '__main__':
    json.dump(build(json.load(open(sys.argv[1]))), sys.stdout, indent=1, ensure_ascii=False)
