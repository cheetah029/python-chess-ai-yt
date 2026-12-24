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
import amendment as am  # noqa: E402
import decisions as dec  # noqa: E402
import evidence as ev  # noqa: E402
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


AUDIT_VARIANTS = 'docs/paper-a/runs/sweep_3c/extra/audit_variants.json'
NEW_CHOICES = 'docs/paper-a/runs/sweep_3c/extra/new_choices.json'


def _results(names, tables):
    """(result lines, record) of the named variants, read from the committed summaries."""
    lines, record = [], ''
    for name in names:
        if name in tables[AUDIT_VARIANTS]:
            r, path = tables[AUDIT_VARIANTS][name], AUDIT_VARIANTS
            text = 'against ' + r['against']
            if 'originals_differ' in r:
                text += ': groups differ on %d of %d originals' % (len(r['originals_differ']), r['games_grouped'])
                if r['new_one_statement_groups']:
                    text += ', %+d one-statement groups' % r['new_one_statement_groups']
            if 'inputs_differ' in r:
                text += '%s %d of %d originals and rewrites' % (
                    ',' if 'originals_differ' in r else ': groups differ on', *r['inputs_differ'])
            if 'invariance_seed0_vs_12k' in r:
                i = r['invariance_seed0_vs_12k']
                text += '; invariance at one seed %d cells better, %d worse of %d' % (
                    i['better'], i['worse'], i['cells'])
        elif name in tables[NEW_CHOICES]:
            r, path = tables[NEW_CHOICES][name], NEW_CHOICES
            text = 'against V2.3 (12l): groups differ on %d of %d originals' % (len(r['originals_differ']), r['games'])
            if 'inputs_differ' in r:
                i = r['invariance_seed0']
                text += ', %d of %d originals and rewrites' % tuple(r['inputs_differ'])
                text += ('; no effect' if not r['inputs_differ'][0] else
                         '; invariance at one seed %d cells better, %d worse of %d' % (
                             i['better'], i['worse'], i['cells']))
        else:
            raise KeyError('no result for variant ' + name)
        lines.append('%s: %s' % (name, text))
        record = record or '%s# "%s"' % (path, name)
    return lines, record


def add_evidence(out, tables):
    """Mark every entry the sweep varied, add the amendment's decisions, and mark the steps it replaced."""
    by = {e['key']: e for e in out}
    for key, names in ev.EVIDENCE.items():
        e = by[key]                                     # a key that no longer exists is an error
        e['cls'], e['results'] = dec.V, _results(names, tables)[0]
        e['record'] = _results(names, tables)[1]
        e.pop('disclosed', None)
        e['varied_on'] = sorted({('V2.3 (12l)' if n in tables[NEW_CHOICES] and n not in tables[AUDIT_VARIANTS]
                                  else tables[AUDIT_VARIANTS][n]['against']) for n in names})
    for key, d in am.AMENDMENT.items():
        new = [p for p in d['places'] if p not in am.SHARED]
        e = {'key': key, 'kind': 'choice', 'cls': d['cls'], 'note': d['decides'], 'record': d['record'],
             'where': am.where(*d['places']), 'node_where': am.where(*new) if new else '',
             'order': 'no: decided by content only', 'exposed': 'none', 'priority': 3, 'found_by': 'audit',
             'alternatives': d['alternatives']}
        if d['evidence']:
            e['results'], record = _results(d['evidence'], tables)
            e['record'] = e['record'] or record
        if d['limits']:
            e['limits'] = d['limits']
        out.append(e)
        by[key] = e
    for name, key in ev.PENDING.items():
        by[key].setdefault('decision_pending', []).append(name)
    for name, (key, text) in ev.DECIDED.items():
        by[key].setdefault('decisions', []).append('%s: %s (%s)' % (name, text, ev.DECISIONS))
    for key, now in am.RESOLVED.items():
        by[key]['resolved_by'] = now
        by[key]['order'] = 'was: %s; V2.3 (12l) no longer takes this step (%s)' % (by[key].get('order', ''), now)
        if now not in by:
            raise KeyError(now)
    return out


def build(trace, tables=None):
    if tables is None:
        tables = {p: json.load(open(os.path.join(nd.REPO, p), encoding='utf-8'))
                  for p in (AUDIT_VARIANTS, NEW_CHOICES)}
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
    add_evidence(out, tables)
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
    return {'method': trace['method'], 'independent': ind, 'nodes': node_rows, 'functions': pins,
            'code': trace.get('commit', ''),
            'traced': trace['done'], 'lines': trace['lines'], 'items': out}


if __name__ == '__main__':
    json.dump(build(json.load(open(sys.argv[1]))), sys.stdout, indent=1, ensure_ascii=False)
