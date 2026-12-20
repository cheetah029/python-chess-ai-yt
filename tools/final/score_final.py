"""Score the final measurement run (docs/paper-a/final-run-plan.md): the 18-game strictly-better verdict of
V2.3 (lgref_v23_c3f12i) against V0, V1, V2.0, V2.1, frozen V2.2 and C3F.

Inputs:
- the run's records in OUT (`.agents/final/out`): disp_<game>_<method>.json (removal check),
  egc_<game>.json (#551), inv_<game>.json (invariance), exp1_<game>_<method>.json (Experiment 1);
- the run's code, i.e. this tree at 3c0d3f6, for the groupings (pair check, singletons, pool size).

Outputs: final_scores.json and final_tables.md in the output directory.

usage (from the tree's root): python tools/final/score_final.py OUT_DIR RESULT_DIR

The pure functions below (classify_cell, pair_check, singletons, closest, compare_closest, verdict) carry the
rules and are tested on hand-built cases in tools/final/test_score_final.py."""

import collections
import itertools
import json
import math
import os
import statistics as st
import sys

A = 'lgref_v23_c3f12i'
VERSIONS = collections.OrderedDict([
    ('V0', 'random_matched'), ('V1', 'lgref'), ('V2.0', 'lgref_v2'), ('V2.1', 'lgref_v21_ra'),
    ('V2.2', 'lgref_v22'), ('C3F', 'lgref_v23_c3f')])
GAMES = ('tictactoe', 'nim', 'corridor', 'breakthrough5', 'othello4', 'dropthree', 'montyhall', 'homestead',
         'breakthrough', 'kriegtictactoe', 'kriegmnk_5_5_4', 'connect_four', 'dobutsu_shogi', 'drop_shogi_mini',
         'light_cycles_3p', 'peg_solitaire', 'race_dice', 'tricks_mini')
EXP1_GAMES = ('tictactoe', 'nim', 'corridor', 'breakthrough5', 'othello4', 'breakthrough', 'homestead')
EXP1_VERSIONS = ('V0', 'V1', 'V2.1', 'V2.2', 'C3F')          # V2.0 was not in the decided Experiment 1 set
INV_VERSIONS = ('V2.2', 'C3F')                               # the invariance battery's comparisons
FAMILIES = collections.OrderedDict([
    ('old6', ('scramble', 'reorder', 'extract', 'inline', 'duplicate', 'permute')),
    ('new5', ('successor_relation', 'successor_block', 'next_helper', 'legal_helper', 'permute_does')),
    ('dev5', ('case_split', 'unfold_cases', 'implied_legal', 'keyword_reads', 'share_condition')),
    ('guarded', ('guarded_successor',))])


# ---- pure rules (tested) ---------------------------------------------------

def classify_cell(ours, theirs):
    """Invariance cell, as for every V2.3 battery: 'better' if every seed of ours is above every seed of theirs,
    'worse' if every seed of ours is below every seed of theirs, else 'noise' (seed ranges overlap)."""
    if min(ours) > max(theirs):
        return 'better'
    if max(ours) < min(theirs):
        return 'worse'
    return 'noise'


def pair_check(ours, theirs, labels):
    """Sheet pairs. `ours`/`theirs`: {statement index: group id}; `labels`: {statement index: set of sheet rules}
    (only labelled statements count). A pair is right if the two statements share a sheet rule.
    Returns right/wrong counts of ours and theirs, and ours' new wrong pairs and lost right pairs against theirs."""
    def pairs(assign):
        by = collections.defaultdict(list)
        for i, k in assign.items():
            if i in labels:
                by[k].append(i)
        return {tuple(sorted(p)) for v in by.values() for p in itertools.combinations(v, 2)}
    ok = lambda p: bool(labels[p[0]] & labels[p[1]])
    po, pt = pairs(ours), pairs(theirs)
    return {'right': sum(map(ok, po)), 'wrong': sum(not ok(p) for p in po),
            'their_right': sum(map(ok, pt)), 'their_wrong': sum(not ok(p) for p in pt),
            'new_wrong': sum(not ok(p) for p in po - pt), 'lost_right': sum(ok(p) for p in pt - po),
            'gained_right': sum(ok(p) for p in po - pt), 'removed_wrong': sum(not ok(p) for p in pt - po)}


def singletons(groups, setup=frozenset()):
    """One-statement displayed groups (the setup group excluded)."""
    return sum(1 for g in groups if len(g) == 1 and frozenset(g) != setup)


def closest(rows, n_pool, scope):
    """Experiment 1: per targeted change, the closest valid intervention (smallest exactness, then collateral).
    scope 'pool' keeps rows with group < n_pool; 'pool+groups' keeps all."""
    best = {}
    for r in rows:
        if not r['valid'] or r['empty'] or not r['changes']:
            continue
        if scope == 'pool' and r['group'] >= n_pool:
            continue
        for cid, agree in r['changes_by_ref'].items():
            ab = (agree or {}).get('ablation')
            if ab is None:
                continue
            key = (ab['exactness'], ab['collateral'])
            if cid not in best or key < best[cid]:
                best[cid] = key
    return best


def compare_closest(ours, theirs):
    """Wins/ties/losses of ours by exactness, a missing valid intervention being worse than any value."""
    w = t = l = 0
    for c in sorted(set(ours) | set(theirs)):
        a = (1, 0) if c not in ours else (0, ours[c][0])
        b = (1, 0) if c not in theirs else (0, theirs[c][0])
        w += a < b
        l += a > b
        t += a == b
    return w, t, l


def verdict(parts):
    """`parts`: {part name: (wins, losses)} for one game and one opponent (absent parts omitted).
    'strictly better' if no part loses and one wins; 'equal' if none wins or loses; 'loses' if any part loses."""
    losses = {k: v[1] for k, v in parts.items() if v[1]}
    wins = {k: v[0] for k, v in parts.items() if v[0]}
    if losses:
        return 'loses', losses, wins
    return ('strictly better' if wins else 'equal'), losses, wins


# ---- reading the run --------------------------------------------------------

def _load(path):
    with open(path) as handle:
        return json.load(handle)


def display_record(out, game):
    """One removal-check record for the game: the rows of the 7 methods' records; their setups must agree."""
    rows, setup = [], None
    for m in [A] + list(VERSIONS.values()):
        r = _load(os.path.join(out, 'disp_%s_%s.json' % (game, m)))
        s = r['setup'][game]
        if setup is None:
            setup = s
        elif s['changes'] != setup['changes']:
            raise ValueError('reference changes differ between records of %s' % game)
        rows += [x for x in r['rows'] if x['game'] == game]
    return {'rows': rows, 'setup': {game: setup}}


def score_game(out, game, groupings, labels, setup_ids):
    from lgref.bench import v22_display as vd
    from lgref.bench import v23_alias_variants as av
    from lgref.bench import equal_count as ec
    res = {'game': game}
    rec = display_record(out, game)
    res['n_rules'] = len(vd.rules_of(rec, [game]))
    res['validity'] = {name: vd.validity_by_game(rec, m, 'ownership')[0].get(game)
                       for name, m in [('V2.3', A)] + list(VERSIONS.items())}
    res['removal'] = {}
    for name, m in VERSIONS.items():
        d = vd.d_b(rec, A, m, 'ownership', games=[game])
        res['removal'][name] = {'plain': (d['wins'], d['ties'], d['losses']),
                                'coverage': tuple(av.coverage_d(rec, A, m, game))}
    egc = _load(os.path.join(out, 'egc_%s.json' % game))
    sc = ec.score(egc, A, list(VERSIONS.values()), game)
    res['egc'] = {'k': egc['setup'][game]['k'], 'counts': egc['setup'][game].get('counts'),
                  'scores': {name: sc[m] for name, m in VERSIONS.items()}}
    # invariance
    inv = _load(os.path.join(out, 'inv_%s.json' % game))['rows']
    per = collections.defaultdict(list)
    for r in inv:
        per[(r['method'], r['rewrite'])].append(r['f1'])
    res['invariance'] = {}
    rewrites = sorted({rw for (_m, rw) in per})
    for name in INV_VERSIONS:
        m = VERSIONS[name]
        cells = {rw: classify_cell(per[(A, rw)], per[(m, rw)]) for rw in rewrites}
        res['invariance'][name] = {
            'better': sum(v == 'better' for v in cells.values()), 'worse': sum(v == 'worse' for v in cells.values()),
            'noise': sum(v == 'noise' for v in cells.values()),
            'worse_cells': {rw: (round(st.mean(per[(A, rw)]), 4), round(st.mean(per[(m, rw)]), 4))
                            for rw, v in cells.items() if v == 'worse'}}
    res['invariance_means'] = {
        fam: {name: round(st.mean(st.mean(per[(m, rw)]) for rw in rws if (m, rw) in per), 4)
              for name, m in [('V2.3', A)] + [(n, VERSIONS[n]) for n in INV_VERSIONS]}
        for fam, rws in FAMILIES.items()}
    # pair check and singletons
    idx = lambda s: int(s.split('#')[1])
    assign = {m: {idx(s): k for k, g in enumerate(groupings[m].groups) for s in g} for m in groupings}
    res['pairs'] = {name: pair_check(assign[A], assign[m], labels) for name, m in VERSIONS.items()}
    res['singletons'] = {name: singletons(groupings[m].groups, setup_ids.get(m, frozenset()))
                         for name, m in [('V2.3', A)] + list(VERSIONS.items())}
    # Experiment 1
    if game in EXP1_GAMES:
        res['exp1'] = {}
        mine = {}
        for name, m in [('V2.3', A)] + [(n, VERSIONS[n]) for n in EXP1_VERSIONS]:
            r = _load(os.path.join(out, 'exp1_%s_%s.json' % (game, m)))
            rows = [x for x in r['rows'] if x['game'] == game and x['method'] == m]
            n_pool = (getattr(groupings[m], 'info', None) or {}).get('n_pool', math.inf)
            mine[name] = {sc_: closest(rows, n_pool, sc_) for sc_ in ('pool', 'pool+groups')}
        res['exp1_closest'] = {n: {s: {c: v for c, v in sorted(d.items())} for s, d in v.items()}
                               for n, v in mine.items()}
        for name in EXP1_VERSIONS:
            res['exp1'][name] = {s: compare_closest(mine['V2.3'][s], mine[name][s]) for s in ('pool', 'pool+groups')}
    # verdict per opponent
    res['verdict'] = {}
    for name in VERSIONS:
        parts = {}
        p = res['removal'][name]
        parts['removal (plain)'] = (p['plain'][0], p['plain'][2])
        parts['removal (coverage)'] = (p['coverage'][0], p['coverage'][2])
        if name in res['invariance']:
            parts['invariance'] = (res['invariance'][name]['better'], res['invariance'][name]['worse'])
        pc = res['pairs'][name]
        parts['pairs'] = (int(pc['gained_right'] + pc['removed_wrong'] > 0),
                          pc['new_wrong'] + pc['lost_right'])
        s_ours, s_them = res['singletons']['V2.3'], res['singletons'][name]
        parts['singletons'] = (int(s_ours < s_them), max(0, s_ours - s_them))
        if 'exp1' in res and name in res['exp1']:
            e = res['exp1'][name]
            parts['Experiment 1'] = (e['pool'][0] + e['pool+groups'][0], e['pool'][2] + e['pool+groups'][2])
        v, losses, wins = verdict(parts)
        # Variation for the older versions: the strict pair rule (no new wrong, no lost right) flags every
        # different partition; here the pair part is the net count instead (a loss if V2.3 has fewer right pairs
        # and more wrong pairs at once, a win if it has more right and fewer wrong).
        net = dict(parts)
        net['pairs'] = (int(pc['right'] >= pc['their_right'] and pc['wrong'] <= pc['their_wrong']
                            and (pc['right'], -pc['wrong']) != (pc['their_right'], -pc['their_wrong'])),
                        int(pc['right'] <= pc['their_right'] and pc['wrong'] >= pc['their_wrong']
                            and (pc['right'], -pc['wrong']) != (pc['their_right'], -pc['their_wrong'])))
        v2_, losses2, wins2 = verdict(net)
        res['verdict'][name] = {'verdict': v, 'losses': losses, 'wins': wins, 'parts': parts,
                                'net_pairs_verdict': v2_, 'net_pairs_losses': losses2}
    return res


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    out, result = argv[0], argv[1]
    games = argv[2].split(',') if len(argv) > 2 else GAMES
    sys.path[:0] = ['.', 'src']
    from lgref.bench import annotation
    from lgref.bench import experiments as ex
    os.makedirs(result, exist_ok=True)
    scores = {}
    for game in games:
        nodes = ex._nodes(game)
        groupings = {m: ex.grouping_for(m, nodes, 0) for m in [A] + list(VERSIONS.values())}
        setup_ids = {m: frozenset((getattr(g, 'info', None) or {}).get('setup') or ()) for m, g in groupings.items()}
        labels = {r['index']: set(r['rules']) for r in annotation.reference(game).rows if r['rules']}
        scores[game] = score_game(out, game, groupings, labels, setup_ids)
        sys.stdout.write('%s: %s\n' % (game, {n: v['verdict'] for n, v in scores[game]['verdict'].items()}))
        sys.stdout.flush()
    with open(os.path.join(result, 'final_scores.json'), 'w') as handle:
        json.dump(scores, handle, indent=1, sort_keys=True, default=list)
    return 0


if __name__ == '__main__':
    sys.exit(main())
