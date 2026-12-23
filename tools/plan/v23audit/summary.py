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
                where = e['key'] if e['kind'] == 'choice' else '%s:%d' % (e['file'].split('/')[-1], e['line'])
                by.setdefault((e['note'], e.get('earlier', '')), []).append(where)
        for (note, earlier), where in by.items():
            print('- %s. At %s.%s' % (note, ', '.join(sorted(set(where))),
                                      (' Varied for an older version: `%s`.' % earlier) if earlier else ''))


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


if __name__ == '__main__':
    main(sys.argv[1])
    nonnumeric(sys.argv[1])
