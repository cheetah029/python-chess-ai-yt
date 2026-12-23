"""One line per finished extra-screen job (#645): stage-2 cells against 12k, or 1R cells that
differ from 12k's hashes."""
import glob, json, os, sys
sys.path[:0] = ['.', 'src']
from lgref.bench import final_verdict as fv
base = {}
for f in glob.glob('/Users/ag/Code/python-chess-ai-yt/.agents/final12k/inv12k_*.json'):
    for r in json.load(open(f))['rows']:
        base.setdefault((r['game'], r['rewrite']), {})[r['seed']] = r['f1']
r1b = json.load(open('.out/r1_base.json'))['hashes'] if os.path.exists('.out/r1_base.json') else {}
for line in open('.out/q2_status'):
    p = line.split()
    if len(p) < 4 or p[1] != 'done':
        continue
    tag, v = p[2], p[3]
    if tag == 'r1':
        f = '.out/r1_%s.json' % v
        if not os.path.exists(f) or v == 'base':
            continue
        h = json.load(open(f))['hashes']
        d = sorted(k for k in r1b if h.get(k) != r1b[k])
        print('R1  %-32s differ %3d of %d cells %s' % (v, len(d), len(r1b), ' '.join(d[:6])))
        continue
    f = '.out/%s_%s.json' % (tag, v)
    if not os.path.exists(f):
        continue
    rows = json.load(open(f))['rows']
    mine = {}
    for r in rows:
        mine.setdefault((r['game'], r['rewrite']), {})[r['seed']] = r['f1']
    b = w = ch = 0; diffs = []; gb = {}; gw = {}
    for k, s in mine.items():
        seeds = sorted(s); o = [s[i] for i in seeds]; t = [base[k][i] for i in seeds]
        if o != t: ch += 1
        if len(seeds) == 1:
            d = o[0] - t[0]; c = 'better' if d > 0.01 else 'worse' if d < -0.01 else 'noise'
        else:
            c = fv.classify_cell(o, t)
        if c == 'better': b += 1; gb[k[0]] = 1
        if c == 'worse': w += 1; gw[k[0]] = 1
        diffs.append(sum(o) / len(o) - sum(t) / len(t))
    print('S2  %-32s %s seeds=%d cells +%d/-%d changed %d mean %+.4f  better-games %s worse-games %s'
          % (v, tag, len(seeds), b, w, ch, sum(diffs) / len(diffs), ','.join(sorted(gb)), ','.join(sorted(gw))))
