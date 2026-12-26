"""Plain-words summary of V2.3's value registry (#648): counts by class, and every setting that is
NOT VARIED or being screened, merged by note (one line per setting, with its places).

    python tools/plan/v23audit/summary.py docs/paper-a/v23-value-registry.json
"""
import collections
import json
import sys


def main(path):
    reg = json.load(open(path, encoding='utf-8'))
    items = reg['items']
    counts = collections.Counter(e['cls'] for e in items)
    print('Traced: %d runs (%d games x original and %d rewrites); %d executed lines in %d files; %d items.'
          % (len(reg['traced']), len({g for g, _ in reg['traced']}), len({r for _, r in reg['traced']}) - 1,
             sum(len(v) for v in reg['lines'].values()), len(reg['lines']), len(items)))
    print()
    print('| class | items |\n|---|---|')
    for c in ('varied', 'structural', 'moot', 'being screened', 'NOT VARIED'):
        print('| %s | %d |' % (c, counts.get(c, 0)))
    for cls in ('NOT VARIED', 'being screened'):
        print('\n### %s\n' % cls)
        by = collections.OrderedDict()
        for e in items:
            if e['cls'] == cls:
                where = e['key'] if 'file' not in e else '%s:%d' % (e['file'].split('/')[-1], e['line'])
                by.setdefault((e['note'], e.get('earlier', '')), []).append(where)
        for (note, earlier), where in by.items():
            print('- %s. At %s.%s' % (note, ', '.join(sorted(set(where))),
                                      (' Varied for an older version: `%s`.' % earlier) if earlier else ''))


def results(path):
    """Every varied method decision with what its alternatives did, the amendment's own first."""
    reg = json.load(open(path, encoding='utf-8'))
    rows = [e for e in reg['items'] if e.get('results')]
    rows.sort(key=lambda e: (not e['key'].startswith('choice:o_'), e['key']))
    print('\n### What each alternative changed (one seed unless said; nothing here is adopted)\n')
    print('| decision | varied on | alternatives and results | decision taken |')
    print('|---|---|---|---|')
    for e in rows:
        name = e['key'] if e['kind'] == 'choice' else '%s:%d' % (e['file'].split('/')[-1], e['line'])
        taken = '; '.join(e.get('decisions', [])
                          + ['%s: decision pending' % n for n in e.get('decision_pending', [])]) or 'kept'
        note = e['note'] + (' Limit: %s.' % e['limits'] if e.get('limits') else '')
        print('| %s: %s | %s | %s | %s |' % (name, note.replace('|', '/'), ', '.join(e.get('varied_on', [])) or '-',
                                             '; '.join(e['results']).replace('|', '/'), taken))


def replaced(path):
    reg = json.load(open(path, encoding='utf-8'))
    by = {e['key']: e for e in reg['items']}
    print('\n### Steps of 12k that read the writing order, a name or an arbitrary pick, and what V2.3 does now\n')
    print('| step of 12k | V2.3 now |')
    print('|---|---|')
    for e in reg['items']:
        if e.get('resolved_by'):
            print('| %s: %s | %s |' % (e['key'], e['note'].replace('|', '/'), by[e['resolved_by']]['note']))


def nonnumeric(path):
    reg = json.load(open(path, encoding='utf-8'))
    rows = sorted((e for e in reg['items'] if e.get('priority')), key=lambda e: (e['priority'], e['key']))
    print('\n### Non-numeric decisions (priority 1 = position-dependent tie)\n')
    print('| priority | decision | where | depends on order? | exposed by | varied? | alternatives (principled first) |')
    print('|---|---|---|---|---|---|---|')
    for e in rows:
        varied = e['cls'] + ((' (older: %s)' % e['earlier']) if e.get('earlier') else '')
        print('| %d | %s | %s | %s | %s | %s | %s |' % (e['priority'], e['note'], e['where'], e['order'],
                                                    e['exposed'], varied, '; '.join(e['alternatives'])))


def reconciliation(path):
    reg = json.load(open(path, encoding='utf-8'))
    by = {e['key']: e for e in reg['items']}
    ind = []
    for r in reg['independent']:
        e = by.get(r['key'], {})
        if r['status'] == 'matched' and e.get('priority'):
            r = dict(r, priority=e['priority'])
        ind.append(r)

    def rank(r):
        return (0 if r['bug'] else 1, r['priority'] if r['status'] != 'disputed' else 9, r['n'])
    print('\n### The independent reader\'s 108 decisions, reconciled (bugs, then order-dependent first)\n')
    print('| # | status | registry entry | bug? | priority | order or names | varied? | first alternative |')
    print('|---|---|---|---|---|---|---|---|')
    for r in sorted(ind, key=rank):
        varied = r['cls'] + (' (older: %s)' % r['earlier'] if r['earlier'] else '')
        print('| %d | %s | %s | %s | %s | %s | %s | %s |' % (
            r['n'], r['status'], r['key'] or r['why'], 'BUG' if r['bug'] else (r['declared'] or ''),
            r['priority'] if r['status'] != 'disputed' else '-', r['order'][:90], varied if r['status'] == 'new'
            else 'see entry', r['alternatives'][0] if r['status'] != 'disputed' else '-'))


if __name__ == '__main__':
    main(sys.argv[1])
    replaced(sys.argv[1])
    results(sys.argv[1])
    nonnumeric(sys.argv[1])
    reconciliation(sys.argv[1])
