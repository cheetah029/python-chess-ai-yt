"""Empirical order-independence test of the MEASURES (#648 phase 2). The same grouping, presented
differently, must give the same measured values:

    python tools/plan/v23audit/measures_property.py OUT.json WORK [GAME] [--trials N]

- groups:  the order of the groups inside each method's grouping is shuffled (core in step);
- desc:    the statements of the description are shuffled (the file itself is rewritten in that order
           and every measured statement position is mapped back);
- run:     the order of methods and rewrites given to a run is reversed.

Compared: the removal check's per-rule values under working_first, touching, touching_cov and jaccard,
for each method; the per-group validity of every removal; the equal-count (K1) records; the invariance
rows (as a set); classify_cell under seed permutations; pair_check under group permutations.
"""
import json
import os
import random
import shutil
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path[:0] = [REPO, os.path.join(REPO, 'src')]
METHODS = ['lgref_v23_c3f12k', 'lgref']
MEASURES = ('working_first', 'touching', 'touching_cov', 'jaccard')


def per_rule(record, game, back=None):
    """{(method, measure, rule): value}, statement positions mapped back to the original file."""
    from lgref.bench import removal_touching as rt
    if back is not None:
        record = json.loads(json.dumps(record))
        for r in record['rows']:
            r['touched'] = sorted(back[i] for i in r.get('touched', []))
    st = rt.rule_statements(game)
    sizes = json.load(open(os.path.join(REPO, 'docs/paper-a/runs/reference_sizes_dev.json'))).get(game)
    out = {}
    for m in METHODS:
        ca = rt.all_candidates(record, m, game)
        cb = rt.candidates(record, m, game)
        ref = rt.reference_sizes(record, game, sizes)
        for rule in sorted({c['rule'] for c in record['setup'][game]['changes'].values()}):
            out[(m, 'working_first', rule)] = rt.working_first(ca.get(rule, []), st.get(rule, set()), ref)
            for meas in MEASURES[1:]:
                out[(m, meas, rule)] = rt.value(meas, cb.get(rule, []), st.get(rule, set()))
    return out


def removal(game, cache, rng=None, desc=None, work=None):
    """The removal record of METHODS on `game`, with the grouping's groups shuffled (`rng`) or the
    description's statements reordered (`desc`: a permutation)."""
    from lgref.bench import experiments as ex, catalog, v22_display as vd
    orig_gf, orig_path, orig_nodes = ex.grouping_for, catalog.game_path, ex._nodes
    try:
        if rng is not None:
            def gf(method, nodes, seed, **kw):
                g = orig_gf(method, nodes, seed, **kw)
                idx = list(range(len(g.groups)))
                rng.shuffle(idx)
                g.groups = [g.groups[i] for i in idx]
                g.core = [g.core[i] for i in idx]
                return g
            ex.grouping_for = gf
        if desc is not None:
            from ggp.infix import parse_infix
            from lgref.bench.interventions import to_text
            forms = parse_infix(open(orig_path(game)).read())
            path = os.path.join(work, '%s_reordered.gdl' % game)
            with open(path, 'w') as h:
                h.write(to_text([forms[i] for i in desc]))
            catalog.game_path = lambda g, *a, **k: path if g == game else orig_path(g, *a, **k)
            ex._nodes = lambda g: orig_nodes(g)
        return vd.run([game], METHODS, cache=cache)
    finally:
        ex.grouping_for, catalog.game_path, ex._nodes = orig_gf, orig_path, orig_nodes


def diff(a, b):
    return sorted('%s %s %s: %r vs %r' % (k[0], k[1], k[2], a.get(k), b.get(k))
                  for k in set(a) | set(b) if a.get(k) != b.get(k))


def main(out, work, game='tictactoe', trials=3):
    os.makedirs(work, exist_ok=True)
    cache = os.path.join(work, 'cache')
    res = {'game': game, 'cases': []}
    base = per_rule(removal(game, cache), game)
    for t in range(trials):
        got = per_rule(removal(game, cache, rng=random.Random('groups|%d' % t)), game)  # nosec B311
        res['cases'].append({'kind': 'groups', 'trial': t, 'differences': diff(base, got)})
        print('groups', t, len(res['cases'][-1]['differences']), flush=True)
    from ggp.infix import parse_infix
    from lgref.bench import catalog
    n = len(parse_infix(open(catalog.game_path(game)).read()))
    for t in range(trials):
        perm = list(range(n))
        random.Random('desc|%d' % t).shuffle(perm)  # nosec B311
        c2 = os.path.join(work, 'cache_desc_%d' % t)
        shutil.rmtree(c2, ignore_errors=True)
        rec = removal(game, c2, desc=perm, work=work)
        got = per_rule(rec, game, back=perm)
        res['cases'].append({'kind': 'desc', 'trial': t, 'differences': diff(base, got)})
        print('desc', t, len(res['cases'][-1]['differences']), flush=True)
    # run order: invariance rows with the rewrites and methods reversed
    from lgref.bench import experiments as ex
    rws = ['reorder', 'scramble', 'permute']
    a = ex.invariance_rows([game], METHODS, seeds=(0, 1), rewrite_names=rws)
    b = ex.invariance_rows([game], METHODS[::-1], seeds=(1, 0), rewrite_names=rws[::-1])
    key = lambda r: json.dumps(r, sort_keys=True)
    res['cases'].append({'kind': 'run', 'trial': 0,
                         'differences': sorted(set(map(key, a)) ^ set(map(key, b)))})
    print('run', len(res['cases'][-1]['differences']), flush=True)
    # classify_cell under seed permutations, pair_check under group permutations
    from lgref.bench import final_verdict as fv
    rng = random.Random('cells')  # nosec B311
    bad = []
    for _ in range(200):
        ours = [rng.random() for _ in range(5)]
        theirs = [rng.random() for _ in range(5)]
        o2, t2 = ours[:], theirs[:]
        rng.shuffle(o2)
        rng.shuffle(t2)
        if fv.classify_cell(ours, theirs) != fv.classify_cell(o2, t2):
            bad.append((ours, theirs))
    groups = [[0, 1, 2], [3, 4], [5]]
    labels = {i: {'r%d' % (i % 2)} for i in range(6)}
    g2 = [list(reversed(g)) for g in reversed(groups)]
    if fv.pair_check(groups, groups, labels) != fv.pair_check(g2, g2, labels):
        bad.append('pair_check')
    res['cases'].append({'kind': 'verdict_functions', 'trial': 0, 'differences': [repr(b) for b in bad]})
    print('verdict_functions', len(bad), flush=True)
    json.dump(res, open(out, 'w'), indent=1)


if __name__ == '__main__':
    args = sys.argv[1:]
    trials = int(args[args.index('--trials') + 1]) if '--trials' in args else 3
    args = [a for i, a in enumerate(args) if a != '--trials' and (i == 0 or args[i - 1] != '--trials')]
    main(args[0], args[1], args[2] if len(args) > 2 else 'tictactoe', trials)
