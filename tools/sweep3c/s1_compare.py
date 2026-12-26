"""Stage-1 comparison of variants with 12k (base): games whose groups differ, and the
one-statement count change."""
import json, sys
b = json.load(open('.out/s1_base.json'))['games']
for v in sys.argv[1:]:
    r = json.load(open('.out/s1_%s.json' % v))
    g = r['games']
    diff = [k for k in b if g[k]['hash'] != b[k]['hash']]
    one = sum(g[k]['singletons'] for k in b) - sum(b[k]['singletons'] for k in b)
    print('%-22s applied=%s | differ %d: %s | one-statement %+d' % (v, r['applied'], len(diff), ','.join(diff), one))
