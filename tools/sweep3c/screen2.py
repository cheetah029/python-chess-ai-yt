"""Stage-2 screen (#645): each variant's seed-0 invariance cells against 12k's seed-0 cells.
A variant passes if no cell is more than MARGIN below 12k's. usage: screen2.py [TAG]"""
import glob, json, sys
MARGIN = 0.01
# relaxed pass (user rule 2026-12-22, "better significantly more often than not"): clearly-better
# cells at least twice the clearly-worse ones, and no dip larger than SMALL
SMALL = 0.03
TAG = sys.argv[1] if len(sys.argv) > 1 else 's2'
base = {}
for f in glob.glob('/Users/ag/Code/python-chess-ai-yt/.agents/final12k/inv12k_*.json'):
    for r in json.load(open(f))['rows']:
        if r['seed'] == 0:
            base[(r['game'], r['rewrite'])] = r['f1']
s1 = {}
for f in glob.glob('.out/s1_*.json'):
    v = json.load(open(f)); s1[v['variant']] = v
for f in sorted(glob.glob('.out/%s_*.json' % TAG)):
    v = f[len('.out/%s_' % TAG):-5]
    rows = json.load(open(f))['rows']
    cells = {(r['game'], r['rewrite']): r['f1'] for r in rows if r['seed'] == 0}
    assert set(cells) == set(base), (v, len(cells))
    worse = sorted((round(cells[k] - base[k], 4), k) for k in cells if cells[k] < base[k] - MARGIN)
    dips = sum(cells[k] < base[k] - 1e-9 for k in cells)
    better = sum(cells[k] > base[k] + MARGIN for k in cells)
    tag = 'PASS' if not worse else ('pass~' if better >= 2 * len(worse) and min(d for d, _ in worse) >= -SMALL else 'out ')
    print('%-26s %s  better>%.2f: %3d  any dip: %3d  worse>%.2f: %3d %s' % (
        v, tag, MARGIN, better, dips, MARGIN, len(worse), worse[:3]))
