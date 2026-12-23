"""Protocol margins varied on the dev records (#648 item 4): the scorer is rerun with
(a) classify_cell = mean difference beyond 2 standard errors; (b) classify_cell = majority of
paired seeds; (c) NET_PAIR_VERSIONS = every version; (d) EXP1_VERSIONS = every version.
Per game, the verdict against each version is compared with the recorded rule's.

    python tools/plan/v23audit/protocol_margins.py WORK
"""
import json
import math
import os
import statistics as st
import sys

sys.path[:0] = ['.', 'src']
from lgref.bench import final_verdict as fv  # noqa: E402

F12K = '/Users/ag/Code/python-chess-ai-yt/.agents/final12k/out'
SIZES = 'docs/paper-a/runs/reference_sizes_dev.json'
ORIG = fv.classify_cell


def se_rule(ours, theirs):
    d = st.mean(ours) - st.mean(theirs)
    se = math.sqrt(st.pvariance(ours) / len(ours) + st.pvariance(theirs) / len(theirs))
    if se == 0:
        return 'better' if d > 0 else 'worse' if d < 0 else 'noise'
    return 'better' if d > 2 * se else 'worse' if d < -2 * se else 'noise'


def majority_rule(ours, theirs):
    up = sum(o > t for o, t in zip(ours, theirs))
    down = sum(o < t for o, t in zip(ours, theirs))
    n = len(ours)
    return 'better' if 2 * up > n else 'worse' if 2 * down > n else 'noise'


_CONF = fv.configure


def _exp1_all():
    def conf(*a, **k):
        A, V, inv, _e1, games, e1g = _CONF(*a, **k)
        return A, V, inv, tuple(V), games, e1g
    fv.configure = conf


def run(work, label, patch):
    saved = (fv.classify_cell, fv.NET_PAIR_VERSIONS, fv.EXP1_VERSIONS, fv.configure)
    try:
        patch()
        out = os.path.join(work, label)
        fv.main(['--split', 'dev', '--sizes', SIZES, F12K, out])
        s = json.load(open(os.path.join(out, 'final_scores.json')))
        return {g: {n: v['verdict'] for n, v in s[g]['verdict'].items()} for g in s}
    finally:
        fv.classify_cell, fv.NET_PAIR_VERSIONS, fv.EXP1_VERSIONS, fv.configure = saved


def main(work):
    os.makedirs(work, exist_ok=True)
    base = run(work, 'recorded', lambda: None)
    variants = {
        'cell_2se': lambda: setattr(fv, 'classify_cell', se_rule),
        'cell_majority': lambda: setattr(fv, 'classify_cell', majority_rule),
        'net_pairs_all': lambda: setattr(fv, 'NET_PAIR_VERSIONS', ('V0', 'V1', 'V2.0', 'V2.1', 'V2.2', 'C3F')),
        'exp1_all': _exp1_all,
    }
    res = {'recorded': base}
    for label, patch in variants.items():
        got = run(work, label, patch)
        res[label] = got
        changes = [(g, n, base[g][n], got[g][n]) for g in base for n in base[g] if got[g].get(n) != base[g][n]]
        print(label, 'verdict changes:', len(changes), changes, flush=True)
    json.dump(res, open(os.path.join(work, 'margins.json'), 'w'), indent=1)


if __name__ == '__main__':
    main(sys.argv[1])
