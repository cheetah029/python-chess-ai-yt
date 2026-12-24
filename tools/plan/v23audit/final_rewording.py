"""Rewording (invariance) of the final V2.3 against 12k, V2.2 and C3F, cell by cell (#648).

    python tools/plan/v23audit/final_rewording.py OUT.json FINAL.json[,FIX.json...] THEIRS.json ...

A cell is one of 18 games x 17 rewrites; a version wins it if every seed of its BCubed F1 is above every
seed of the other (final_verdict.classify_cell). FIX files replace single cells of FINAL.
"""
import collections
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path[:0] = [REPO, os.path.join(REPO, 'src')]
METHODS = {'12k': 'lgref_v23_c3f12k', 'V2.2': 'lgref_v22', 'C3F': 'lgref_v23_c3f'}
FINAL = 'lgref_v23_c3f12l'


def cells(paths, method):
    out = {}
    for p in paths:
        new = collections.defaultdict(dict)
        for r in json.load(open(p))['rows']:
            if r['method'] == method:
                new[(r['game'], r['rewrite'])][r['seed']] = r['f1']
        out.update(new)
    return out


def main(out, final, theirs):
    from lgref.bench import final_verdict as fv
    ours, res = cells(final.split(','), FINAL), {}
    if len(ours) != 306 or any(len(v) != 5 for v in ours.values()):
        raise ValueError('the final run has %d cells' % len(ours))
    for name, m in METHODS.items():
        b = cells(theirs, m)
        if set(b) != set(ours):
            raise ValueError('%s has %d cells' % (name, len(b)))
        kind = {k: fv.classify_cell([ours[k][s] for s in sorted(ours[k])], [b[k][s] for s in sorted(b[k])])
                for k in ours}
        diff = {k: sum(ours[k].values()) / len(ours[k]) - sum(b[k].values()) / len(b[k]) for k in ours}
        count = collections.Counter(kind.values())
        res[name] = {'better': count['better'], 'same': count['noise'],
                     'worse': {'%s %s' % k: round(diff[k], 4) for k, v in kind.items() if v == 'worse'},
                     'games_with_a_worse_cell': sorted({k[0] for k, v in kind.items() if v == 'worse'}),
                     'mean': round(sum(diff.values()) / 306, 5)}
        r = res[name]
        print('%s: %d better / %d no difference / %d worse, mean %+.5f; worse: %s' % (
            name, r['better'], r['same'], len(r['worse']), r['mean'], r['worse']))
    json.dump(res, open(out, 'w'), indent=1, sort_keys=True)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
