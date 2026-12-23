"""Removal check (working first) of a variant against another variant, game by game, from their
stage-3 records.   python tools/sweep3c/removal_vs.py VARIANT BASE_VARIANT GAME [GAME ...]"""
import json, sys
sys.path[:0] = ['.', 'src']
from lgref.bench import removal_touching as rt
v, bv, games = sys.argv[1], sys.argv[2], sys.argv[3:]
SIZES = json.load(open('docs/paper-a/runs/reference_sizes_dev.json'))
tot = [0, 0, 0]
for g in games:
    a = json.load(open('.out/s3_%s_%s.json' % (v, g)))
    b = json.load(open('.out/s3_%s_%s.json' % (bv, g)))
    if a['setup'][g]['changes'] != b['setup'][g]['changes']:
        raise SystemExit('reference changes differ on ' + g)
    rec = {'setup': a['setup'], 'rows': [dict(r, method='A') for r in a['rows'] if r['game'] == g]
           + [dict(r, method='B') for r in b['rows'] if r['game'] == g]}
    d = rt.score(rec, 'A', 'B', g, 'working_first', rt.rule_statements(g), sizes=SIZES.get(g))
    print('%-16s W/T/L %d/%d/%d' % (g, d['wins'], d['ties'], d['losses']))
    tot = [tot[0] + d['wins'], tot[1] + d['ties'], tot[2] + d['losses']]
print('total %d/%d/%d' % tuple(tot))
