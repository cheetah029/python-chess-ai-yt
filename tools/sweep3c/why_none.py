"""For class-A losses: why has 12k no useful removal for the rule?"""
import json, sys
sys.path[:0] = ['.', 'src']
from lgref.bench import final_verdict as fv, removal_touching as rt
out, sizes = sys.argv[1], json.load(open(sys.argv[2]))
A = 'lgref_v23_c3f12k'; fv.A = A
fv.VERSIONS = {'V0': 'random_matched', 'V1': 'lgref', 'V2.0': 'lgref_v2', 'V2.1': 'lgref_v21_ra', 'V2.2': 'lgref_v22'}
L = [x for x in json.load(open('.out/losses.json')) if x['cls'] == 'A']
seen = {}
for x in L:
    g, rule = x['game'], x['rule']
    if (g, rule) in seen:
        continue
    rec = fv.display_record(out, g)
    st = rt.rule_statements(g).get(rule, set())
    ref = rt.reference_sizes(rec, g, sizes.get(g))
    rows = [r for r in rec['rows'] if r['method'] == A and r['procedure'] == 'ownership']
    touch = [r for r in rows if set(r.get('touched') or ()) & st]
    info = []
    for r in touch:
        for cid, m in (r.get('changes_by_ref') or {}).items():
            if rec['setup'][g]['changes'].get(cid, {}).get('rule') == rule:
                info.append((r['group'], len(r.get('touched') or ()), r['empty'], r['valid'], m['ablation']['exactness'] if 'ablation' in m else m.get('exactness'), ref.get(cid)))
    seen[(g, rule)] = {'statements': sorted(st), 'n_touching_groups': len(touch), 'touching': info[:6], 'untouched_rows': not touch}
for k, v in seen.items():
    print(k, v)
