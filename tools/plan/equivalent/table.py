"""The table of docs/paper-a/runs/equivalent: V2.3 against the committed version, 16 rewordings, five seeds, and the 15 by meaning.

    python tools/plan/equivalent/table.py docs/paper-a/runs/equivalent/rows.json
"""
import collections
import json
import sys


def table(rows):
    """Markdown lines: for every rewording how many games are better, the same and worse, and both means."""
    cells = collections.defaultdict(dict)
    for r in rows:
        cells[r['rewrite']][r['game']] = r['new'], r['committed']
    lines = ['| Rewording | better | same | worse | V2.3 | committed |', '|---|---|---|---|---|---|']
    total = []
    for name, games in [*sorted(cells.items()), ('all', None)]:
        pairs = list(games.values()) if games else total
        total += pairs if games else []
        better, worse = (sum(sign * (a - b) > 1e-9 for a, b in pairs) for sign in (1, -1))
        lines.append('| %s | %d | %d | %d | %.4f | %.4f |' % (
            name, better, len(pairs) - better - worse, worse, *(sum(p[k] for p in pairs) / len(pairs) for k in (0, 1))))
    return lines


def by_meaning(rows, versions=('v23', 'v22', 'v21_ra', 'v2')):
    """Markdown lines: the rewordings by meaning, one seed, the mean of each version and V2.3's games won, tied and lost."""
    lines = ['| Rewording | games | V2.3 | V2.2 | V2.1 | V2.0 | against V2.2 | V2.1 | V2.0 |',
             '|---|---|---|---|---|---|---|---|---|']
    names = sorted({r['rewrite'] for r in rows})
    for name in [*names, 'all']:
        mine = [r for r in rows if name in (r['rewrite'], 'all')]
        cells = ['%.4f' % (sum(r[v] for r in mine) / len(mine)) for v in versions]
        for v in versions[1:]:
            better, worse = (sum(sign * (r['v23'] - r[v]) > 1e-6 for r in mine) for sign in (1, -1))
            cells.append('%d/%d/%d' % (better, len(mine) - better - worse, worse))
        lines.append('| %s | %d | %s |' % (name, len(mine), ' | '.join(cells)))
    return lines


if __name__ == '__main__':
    with open(sys.argv[1]) as handle:
        data = json.load(handle)
    print('V2.3 at %s against %s, mean of seeds %s\n' % (data['new'], data['committed'], data['seeds']))
    print('\n'.join(table(data['rows'])))
    print('\nRewordings by meaning, seed 0 (better/same/worse for V2.3)\n')
    print('\n'.join(by_meaning(data['by_meaning'])))
