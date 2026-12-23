"""A 5-seed record against another variant's 5-seed record (not 12k): strict cells better / worse
and mean, plus per-game counts.   python tools/sweep3c/vs_base.py TAG VARIANT BASE_TAG BASE_VARIANT"""
import collections, json, sys
sys.path[:0] = ['.', 'src']
from lgref.bench import final_verdict as fv
tag, v, btag, bv = sys.argv[1:5]
def load(t, x):
    out = {}
    for r in json.load(open('.out/%s_%s.json' % (t, x)))['rows']:
        out.setdefault((r['game'], r['rewrite']), {})[r['seed']] = r['f1']
    return out
a, b = load(tag, v), load(btag, bv)
c = collections.Counter(); diffs = []; games = collections.defaultdict(lambda: [0, 0])
for k in a:
    seeds = sorted(set(a[k]) & set(b[k]))
    o = [a[k][i] for i in seeds]; t = [b[k][i] for i in seeds]
    cl = fv.classify_cell(o, t)
    c[cl] += 1
    if cl == 'better': games[k[0]][0] += 1
    if cl == 'worse': games[k[0]][1] += 1
    diffs.append(sum(o) / len(o) - sum(t) / len(t))
print('%s vs %s: better %d / noise %d / worse %d, mean %+.4f; games %s' % (
    v, bv, c['better'], c['noise'], c['worse'], sum(diffs) / len(diffs),
    ', '.join('%s %d/%d' % (g, x, y) for g, (x, y) in sorted(games.items()))))
