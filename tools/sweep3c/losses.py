"""Per-rule removal-check losses of 12k under working_first (#645 audit).
usage: python tools/sweep3c/losses.py OUT_DIR SIZES.json"""
import json, os, sys
sys.path[:0] = ['.', 'src']
from lgref.bench import final_verdict as fv, removal_touching as rt
out, sizes = sys.argv[1], json.load(open(sys.argv[2]))
A = 'lgref_v23_c3f12k'
V = {'V0': 'random_matched', 'V1': 'lgref', 'V2.0': 'lgref_v2', 'V2.1': 'lgref_v21_ra', 'V2.2': 'lgref_v22'}
fv.A = A
fv.VERSIONS = dict(V)
res = []
for game in fv.GAMES:
    rec = fv.display_record(out, game)
    st = rt.rule_statements(game)
    ref = rt.reference_sizes(rec, game, sizes.get(game))
    ca = rt.all_candidates(rec, A, game)
    for name, m in V.items():
        cb = rt.all_candidates(rec, m, game)
        d = rt.score(rec, A, m, game, 'working_first', st, sizes=sizes.get(game))
        for rule, o in d['rules'].items():
            if o != -1:
                continue
            def best(c):
                s = st.get(rule, set())
                useful = [x for x in c.get(rule, []) if rt._touched(x[0]) & s and ref.get(x[3]) is not None and x[1]['exactness'] < ref[x[3]]]
                w = [x for x in useful if rt._valid(x[0])]
                pick = min(w or useful, key=lambda x: x[1]['exactness']) if useful else None
                return None if pick is None else {'exactness': pick[1]['exactness'], 'working': bool(w), 'group': pick[0]['group'], 'n_group': len(rt._touched(pick[0])), 'reason': (pick[0].get('invalid_reason') or '')[:90]}
            res.append({'game': game, 'vs': name, 'rule': rule, 'size': {k: ref[k] for k in ref if rec['setup'][game]['changes'][k]['rule'] == rule}, 'v23': best(ca), 'them': best(cb)})
json.dump(res, sys.stdout, indent=1)
