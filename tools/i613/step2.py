"""#613 step 2 (scoring only): D(b) with the "neither matches" control. Plain removal check: control = V0's rows of
the same record. K2: control = V0 merged to the same smallest count ('random_matched@min'). K1: control = V0 at
min(V0, V2.3) groups ('random_matched|V2.3') -- the same count as the K1 pair only when the opponent is V0 or has
V0's count (noted). Against V0 itself the control is circular (V2.3 cannot lose)."""
import sys, json, collections
sys.path[:0] = ['.', 'src', 'tools/final']
from lgref.bench import v22_display as vd
import score_final as sf
out = sys.argv[1]
A = sf.A
def relabel(rec, frm, to):
    rows = [dict(r, method=to) for r in rec['rows'] if r['method'] == frm]
    return {'rows': rows, 'setup': rec['setup']}
tot = collections.defaultdict(lambda: [0, 0, 0])
for game in sf.GAMES:
    rec = sf.display_record(out, game)
    egc = json.load(open('%s/egc_%s.json' % (out, game)))
    ctl_plain = relabel(rec, 'random_matched', vd.CONTROL)
    ctl_k2 = relabel(egc, 'random_matched@min', vd.CONTROL)
    ctl_k1 = relabel(egc, 'random_matched|' + A, vd.CONTROL)
    for name, m in sf.VERSIONS.items():
        for label, r, a, b, c in [('plain', rec, A, m, ctl_plain), ('K1', egc, '%s|%s' % (A, m), '%s|%s' % (m, A), ctl_k1),
                                  ('K2', egc, A + '@min', m + '@min', ctl_k2)]:
            d = vd.d_b(r, a, b, 'ownership', control=c, games=[game])
            for i, k in enumerate(('wins', 'ties', 'losses')):
                tot[(label, name)][i] += d[k]
for label in ('plain', 'K1', 'K2'):
    print(label, ' '.join('%s %d/%d/%d' % ((n,) + tuple(tot[(label, n)])) for n in sf.VERSIONS))
