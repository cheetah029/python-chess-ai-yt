"""How the finalists' invariance cells depend on the number of seeds (#645).
Every subset of k of the 5 recorded seeds, k = 1..5; cells better/worse against 12k (fv.classify_cell;
k = 1 uses the screen's 0.01 margin). No new runs: the 5-seed records are re-read."""
import glob, itertools, json, os, sys
sys.path[:0] = ['.', 'src']
from lgref.bench import final_verdict as fv
F12K = '/Users/ag/Code/python-chess-ai-yt/.agents/final12k'
base = {}
for f in glob.glob(os.path.join(F12K, 'inv12k_*.json')):
    for r in json.load(open(f))['rows']:
        base.setdefault((r['game'], r['rewrite']), {})[r['seed']] = r['f1']
for v in sys.argv[1:]:
    mine = {}
    for r in json.load(open('.out/s3b_%s.json' % v))['rows']:
        mine.setdefault((r['game'], r['rewrite']), {})[r['seed']] = r['f1']
    print('##', v)
    for k in range(1, 6):
        res = []
        for sub in itertools.combinations(range(5), k):
            b = w = 0; gb = set(); gw = set()
            for key, s in mine.items():
                o = [s[i] for i in sub]; t = [base[key][i] for i in sub]
                if k == 1:
                    d = o[0] - t[0]; c = 'better' if d > 0.01 else 'worse' if d < -0.01 else 'noise'
                else:
                    c = fv.classify_cell(o, t)
                if c == 'better': b += 1; gb.add(key[0])
                if c == 'worse': w += 1; gw.add(key[0])
            res.append((b, w, len(gb), len(gw)))
        print('k=%d subsets=%d cells better %d-%d, worse %d-%d; games with a better cell %d-%d, with a worse cell %d-%d'
              % (k, len(res), min(r[0] for r in res), max(r[0] for r in res), min(r[1] for r in res),
                 max(r[1] for r in res), min(r[2] for r in res), max(r[2] for r in res),
                 min(r[3] for r in res), max(r[3] for r in res)))
