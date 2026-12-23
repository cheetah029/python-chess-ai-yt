"""Invariance-only summary of a stage-2 record against 12k at the same seeds: cells better /
equal / noise / worse (1 seed: the 0.01 margin), mean F1 change, cells that changed at all,
and per-rewrite means.   python tools/sweep3c/inv_summary.py TAG VARIANT [...]"""
import collections, glob, json, sys
sys.path[:0] = ['.', 'src']
from lgref.bench import final_verdict as fv
base = {}
for f in glob.glob('/Users/ag/Code/python-chess-ai-yt/.agents/final12k/inv12k_*.json'):
    for r in json.load(open(f))['rows']:
        base.setdefault((r['game'], r['rewrite']), {})[r['seed']] = r['f1']
tag = sys.argv[1]
for v in sys.argv[2:]:
    mine = {}
    for r in json.load(open('.out/%s_%s.json' % (tag, v)))['rows']:
        mine.setdefault((r['game'], r['rewrite']), {})[r['seed']] = r['f1']
    c = collections.Counter(); diffs = []; changed = []; games = collections.defaultdict(lambda: [0, 0])
    for k, s in mine.items():
        seeds = sorted(s)
        o = [s[i] for i in seeds]; t = [base[k][i] for i in seeds]
        if o != t:
            changed.append(k)
        if len(seeds) == 1:
            d = o[0] - t[0]; cl = 'better' if d > 0.01 else 'worse' if d < -0.01 else 'noise'
        else:
            cl = fv.classify_cell(o, t)
        c[cl] += 1
        if cl == 'better': games[k[0]][0] += 1
        if cl == 'worse': games[k[0]][1] += 1
        diffs.append(sum(o) / len(o) - sum(t) / len(t))
    print('%s [%s, %d seed(s)]: cells better %d / noise %d / worse %d; mean %+.4f; cells changed %d of %d; games +/-: %s'
          % (v, tag, len(seeds), c['better'], c['noise'], c['worse'], sum(diffs) / len(diffs), len(changed), len(mine),
             ', '.join('%s %d/%d' % (g, b, w) for g, (b, w) in sorted(games.items()))))
    if changed:
        print('   changed cells: ' + ' '.join('%s:%s' % k for k in sorted(changed)[:20]))
