"""K1/K2 verdict changes of equal count's tie rules (#650) against the recorded dev records.

    python tools/plan/v23audit/egc_compare.py RULE_OUT_DIR [GAME ...]
"""
import json
import os
import sys

sys.path[:0] = ['.', 'src']
from lgref.bench import final_verdict as fv, removal_touching as rt  # noqa: E402

REC = '/Users/ag/Code/python-chess-ai-yt/.agents/final12k/out'
A = 'lgref_v23_c3f12k'
VERSIONS = {'V0': 'random_matched', 'V1': 'lgref', 'V2.0': 'lgref_v2', 'V2.1': 'lgref_v21_ra', 'V2.2': 'lgref_v22',
            'C3F': 'lgref_v23_c3f'}
SIZES = json.load(open('docs/paper-a/runs/reference_sizes_dev.json'))


def scores(rec, game):
    st = rt.rule_statements(game)
    out = {}
    for name, m in VERSIONS.items():
        for label, a, b in (('K1', '%s|%s' % (A, m), '%s|%s' % (m, A)), ('K2', A + '@min', m + '@min')):
            for meas in ('working_first', 'touching'):
                d = rt.score(rec, a, b, game, meas, st, sizes=SIZES.get(game))
                out['%s %s %s' % (name, label, meas)] = ((d['wins'], d['ties'], d['losses']), d['rules'])
    return out


def main(d, *games):
    for game in games:
        path = os.path.join(d, 'egc_%s.json' % game)
        if not os.path.exists(path):
            print(game, 'not run')
            continue
        old = scores(json.load(open(os.path.join(REC, 'egc_%s.json' % game))), game)
        new = scores(json.load(open(path)), game)
        for k in sorted(old):
            if old[k] != new[k]:
                flips = sorted(r for r in old[k][1] if old[k][1][r] != new[k][1].get(r))
                print(game, k, 'W/T/L', old[k][0], '->', new[k][0], 'rules flipped:', flips)
        print(game, 'compared', flush=True)


if __name__ == '__main__':
    main(*sys.argv[1:])
