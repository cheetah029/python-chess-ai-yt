"""Finalist report (#645): a variant against 12k on the dev games.

    python tools/sweep3c/report.py VARIANT [INV_TAG]

- removal check (working first) on the games with a stage-3 record (.out/s3_<v>_<game>.json);
  every other game's groups equal 12k's, so its removal rows are 12k's (a tie);
- recovery: how many of 12k's rule losses to V0, V1, V2.0, V2.1 and V2.2 the variant turns
  into a tie or a win;
- invariance: cells better / noise / worse against 12k (fv.classify_cell over the seeds both
  records have), and the mean change;
- one-statement groups (stage 1, seed 0).
"""
import glob
import json
import os
import sys

sys.path[:0] = ['.', 'src']
from lgref.bench import final_verdict as fv, removal_touching as rt  # noqa: E402

F12K = '/Users/ag/Code/python-chess-ai-yt/.agents/final12k'
A = 'lgref_v23_c3f12k'
OLD = {'V0': 'random_matched', 'V1': 'lgref', 'V2.0': 'lgref_v2', 'V2.1': 'lgref_v21_ra',
       'V2.2': 'lgref_v22'}
SIZES = json.load(open('docs/paper-a/runs/reference_sizes_dev.json'))


def removal(v):
    out = {}
    from tools.sweep3c.stage1 import DEV
    for path in sorted(glob.glob('.out/s3_%s_*.json' % v)):
        game = path[len('.out/s3_%s_' % v):-5]
        if game not in DEV:       # another variant whose name extends this one's
            continue
        mine = json.load(open(path))
        rows = [dict(r, method='sweep') for r in mine['rows'] if r['game'] == game]
        fv.A = A
        fv.VERSIONS = dict(OLD)
        rec = fv.display_record(os.path.join(F12K, 'out'), game)
        if mine['setup'][game]['changes'] != rec['setup'][game]['changes']:
            raise ValueError('reference changes differ on ' + game)
        rec['rows'] += rows
        st = rt.rule_statements(game)
        d = rt.score(rec, 'sweep', A, game, 'working_first', st, sizes=SIZES.get(game))
        rec_old = {}
        for name, m in OLD.items():
            a = rt.score(rec, A, m, game, 'working_first', st, sizes=SIZES.get(game))['rules']
            b = rt.score(rec, 'sweep', m, game, 'working_first', st, sizes=SIZES.get(game))['rules']
            rec_old[name] = (sum(1 for r in a if a[r] == -1 and b[r] >= 0),
                             sum(1 for r in a if a[r] >= 0 and b[r] == -1))
        out[game] = {'vs12k': (d['wins'], d['ties'], d['losses']), 'old': rec_old}
    return out


def invariance(v, tag):
    base, mine = {}, {}
    for f in glob.glob(os.path.join(F12K, 'inv12k_*.json')):
        for r in json.load(open(f))['rows']:
            base.setdefault((r['game'], r['rewrite']), {})[r['seed']] = r['f1']
    for r in json.load(open('.out/%s_%s.json' % (tag, v)))['rows']:
        mine.setdefault((r['game'], r['rewrite']), {})[r['seed']] = r['f1']
    cells = {'better': 0, 'noise': 0, 'worse': 0}
    per_game, diffs = {}, []
    for k, s in mine.items():
        seeds = sorted(s)
        if len(seeds) == 1:      # screening: one seed has no spread, so use the screen's margin
            d = s[seeds[0]] - base[k][seeds[0]]
            c = 'better' if d > 0.01 else 'worse' if d < -0.01 else 'noise'
        else:
            c = fv.classify_cell([s[i] for i in seeds], [base[k][i] for i in seeds])
        cells[c] += 1
        per_game.setdefault(k[0], {'better': 0, 'worse': 0})
        if c != 'noise':
            per_game[k[0]][c] += 1
        diffs.append(sum(s[i] - base[k][i] for i in seeds) / len(seeds))
    return cells, per_game, sum(diffs) / len(diffs), len(seeds)


def main(v, tag='s2'):
    s1 = json.load(open('.out/s1_%s.json' % v))['games']
    b1 = json.load(open('.out/s1_base.json'))['games']
    rem = removal(v)
    cells, per_game, mean, nseeds = invariance(v, tag)
    win = lose = 0
    lines = ['| game | removal vs 12k W/T/L | invariance better/worse cells | one-statement change | game verdict |',
             '|---|---|---|---|---|']
    for g in b1:
        r = rem.get(g, {}).get('vs12k', (0, 0, 0))
        inv = per_game.get(g, {'better': 0, 'worse': 0})
        one = s1[g]['singletons'] - b1[g]['singletons']
        wins = (r[0] > 0) + (inv['better'] > 0) + (one < 0)
        losses = (r[2] > 0) + (inv['worse'] > 0) + (one > 0)
        verdict = 'better' if wins and not losses else 'worse' if losses and not wins else (
            'mixed' if wins else 'equal')
        win += verdict == 'better'
        lose += verdict in ('worse', 'mixed')
        if verdict != 'equal':
            lines.append('| %s | %d/%d/%d | %d/%d | %+d | %s |' % (g, r[0], r[1], r[2], inv['better'],
                                                               inv['worse'], one, verdict))
    rec = {n: [sum(x['old'][n][0] for x in rem.values()), sum(x['old'][n][1] for x in rem.values())]
           for n in OLD}
    tot = [sum(x['vs12k'][i] for x in rem.values()) for i in range(3)]
    print('## %s (invariance at %d seed(s))\n' % (v, nseeds))
    print('- games better / worse-or-mixed against 12k: %d / %d' % (win, lose))
    print('- removal rule totals against 12k (games with new groups): %d/%d/%d' % tuple(tot))
    print('- invariance cells: %(better)d better, %(noise)d noise, %(worse)d worse' % cells
          + '; mean F1 change %+.4f' % mean)
    print('- of 12k\'s rule losses to the older versions, recovered / newly lost: '
          + ', '.join('%s %d/%d' % (n, a, b) for n, (a, b) in rec.items()))
    print()
    print('\n'.join(lines))


if __name__ == '__main__':
    main(*sys.argv[1:])
