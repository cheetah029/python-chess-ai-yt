"""Per-rewrite mean F1 and perfect-cell counts of a stage-2 record against 12k (same seeds).
    python tools/sweep3c/per_rewrite.py TAG VARIANT"""
import collections, glob, json, sys
base = {}
for f in glob.glob('/Users/ag/Code/python-chess-ai-yt/.agents/final12k/inv12k_*.json'):
    for r in json.load(open(f))['rows']:
        base[(r['game'], r['rewrite'], r['seed'])] = r['f1']
rows = json.load(open('.out/%s_%s.json' % (sys.argv[1], sys.argv[2])))['rows']
by = collections.defaultdict(list)
for r in rows:
    by[r['rewrite']].append((r['f1'], base[(r['game'], r['rewrite'], r['seed'])]))
for k in sorted(by):
    v = by[k]
    a = sum(x for x, _ in v) / len(v); b = sum(y for _, y in v) / len(v)
    print('%-20s variant %.4f 12k %.4f diff %+.4f perfect %d vs %d of %d'
          % (k, a, b, a - b, sum(x == 1.0 for x, _ in v), sum(y == 1.0 for _, y in v), len(v)))
