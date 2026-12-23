"""One committed summary of every variant the sweep ran on the registry's decisions (#645, #648).

    python tools/plan/v23audit/collect_variants.py SWEEP_OUT_DIR OUT.json

From the sweep's run directory: stage 1 (s1_*: the 18 originals, seed 0), stage 1R (r1_*: originals
and 17 rewrites, seed 0, hashes only) and stage 2 (x*_*: invariance at 1 or 5 seeds). A variant is
compared with what it changes: 12k ('base'), or r32h (= 12l at 2c6aa35) for the r32h_* ablations and
the runs x share grid's last step. Written per variant: the games whose groups differ, new
one-statement groups, the (game, rewrite) inputs whose groups differ, and invariance cells better or
worse by more than 0.01 at seed 0 against 12k. Nothing is rerun.
"""
import glob
import json
import os
import re
import sys

F12K = '/Users/ag/Code/python-chess-ai-yt/.agents/final12k'


def _load(path):
    with open(path, encoding='utf-8') as h:
        return json.load(h)


def collect(out_dir, f12k=F12K):
    s1 = {os.path.basename(p)[3:-5]: _load(p)['games'] for p in glob.glob(os.path.join(out_dir, 's1_*.json'))
          if '.pre' not in p and 'buggy' not in p}
    r1 = {os.path.basename(p)[3:-5]: _load(p)['hashes'] for p in glob.glob(os.path.join(out_dir, 'r1_*.json'))}
    cells = {}
    for p in glob.glob(os.path.join(f12k, 'inv12k_*.json')):
        for r in _load(p)['rows']:
            if r['seed'] == 0:
                cells[(r['game'], r['rewrite'])] = r['f1']
    out = {}
    for name, games in sorted(s1.items()):
        against = 'r32h' if name.startswith('r32h_') else 'base'
        if name == against:
            continue
        ref = s1[against]
        out[name] = {
            'against': '12l at 2c6aa35' if against == 'r32h' else '12k', 'games_grouped': len(games),
            'originals_differ': sorted(g for g in games if games[g]['hash'] != ref[g]['hash']),
            'new_one_statement_groups': sum(games[g]['singletons'] - ref[g]['singletons'] for g in games)}
    for name, h in sorted(r1.items()):
        if name == 'base':
            continue
        diff = [k for k in r1['base'] if h.get(k) != r1['base'][k]]
        out.setdefault(name, {'against': '12k'})['inputs_differ'] = [len(diff), len(r1['base'])]
    for p in sorted(glob.glob(os.path.join(out_dir, 'x*_*.json'))):
        m = re.match(r'x\d+b?_(.*)\.json$', os.path.basename(p))
        rows = [r for r in _load(p).get('rows', []) if r['seed'] == 0 and (r['game'], r['rewrite']) in cells]
        if not m or not rows:
            continue
        d = [r['f1'] - cells[(r['game'], r['rewrite'])] for r in rows]
        out.setdefault(m.group(1), {'against': '12k'})['invariance_seed0_vs_12k'] = {
            'cells': len(d), 'better': sum(x > 0.01 for x in d), 'worse': sum(x < -0.01 for x in d),
            'mean': round(sum(d) / len(d), 4)}
    return out


if __name__ == '__main__':
    got = collect(sys.argv[1])
    with open(sys.argv[2], 'w', encoding='utf-8') as h:
        json.dump(got, h, indent=1, sort_keys=True)
        h.write('\n')
    print('%d variants' % len(got))
