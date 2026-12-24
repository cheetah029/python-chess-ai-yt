"""The removal check, working first, of the final V2.3 on the games it groups differently from 12k (#648).

    python tools/plan/v23audit/final_removal.py FINAL_ROWS_DIR F12K_OUT_DIR OUT.json GAME ...

FINAL_ROWS_DIR/parts3_<game>.json are the final method's rows (the sweep's stage 3 harness: the final run's
measuring code, groups asserted equal to the method's); F12K_OUT_DIR holds the recorded rows of every
version. On every other game the groups equal 12k's, so the rows and the result do too. Nothing is played.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path[:0] = [REPO, os.path.join(REPO, 'src')]
V = {'12k': 'lgref_v23_c3f12k', 'C3F': 'lgref_v23_c3f', 'V2.2': 'lgref_v22', 'V2.1': 'lgref_v21_ra',
     'V2.0': 'lgref_v2', 'V1': 'lgref', 'V0': 'random_matched'}


def main(rows, old, out, games):
    from lgref.bench import removal_touching as rt
    sizes = json.load(open(os.path.join(REPO, 'docs/paper-a/runs/reference_sizes_dev.json')))
    res = {}
    for g in games:
        a, res[g], st = json.load(open(os.path.join(rows, 'parts3_%s.json' % g))), {}, rt.rule_statements(g)
        k = json.load(open(os.path.join(old, 'disp_%s_%s.json' % (g, V['12k']))))
        for name, m in V.items():
            b = json.load(open(os.path.join(old, 'disp_%s_%s.json' % (g, m))))
            if a['setup'][g]['changes'] != b['setup'][g]['changes']:
                raise ValueError('reference changes differ: %s %s' % (g, name))

            def score(first):
                rec = {'setup': a['setup'], 'rows': [dict(r, method='A') for r in first['rows'] if r['game'] == g]
                       + [dict(r, method='B') for r in b['rows'] if r['game'] == g]}
                return rt.score(rec, 'A', 'B', g, 'working_first', st, sizes=sizes.get(g))
            d, was = score(a), score(k)
            res[g][name] = {'final': [d['wins'], d['ties'], d['losses']],
                            'won': sorted(r for r, x in d['rules'].items() if x == 1),
                            'lost': sorted(r for r, x in d['rules'].items() if x == -1),
                            '12k': [was['wins'], was['ties'], was['losses']]}
        print(g, {n: (r['final'], '12k was', r['12k'], 'lost', r['lost']) for n, r in res[g].items()})
    json.dump(res, open(out, 'w'), indent=1, sort_keys=True)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:])
