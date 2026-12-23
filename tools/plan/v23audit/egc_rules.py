"""Equal count's full-tie rule (#650), two order-free versions against the recorded one:
(a) stop at a full tie; (b) merge every fully tied best pair at once (connected components of the
tied pairs). Reports how far each lands from k, per dev game, K1 pair and K2.

    python tools/plan/v23audit/egc_rules.py OUT.json
"""
import json
import sys

sys.path[:0] = ['.', 'src']
from lgref.bench import equal_count as ec  # noqa: E402

ORIG = ec.merge_down


def make(rule):
    def merge_down(groups, k, g, keys):
        groups = [frozenset(x) for x in groups]

        def gkey(x):
            return tuple(sorted(repr(keys[s]) for s in x))
        while len(groups) > max(k, 1):
            ranks = []
            for i in range(len(groups)):
                for j in range(i + 1, len(groups)):
                    a, b = groups[i], groups[j]
                    total = ec._pair_weight(a, b, g)
                    mean = round(total / float(len(a) * len(b)), 9)
                    pair = tuple(sorted((gkey(a), gkey(b))))
                    ranks.append(((-mean, -round(total, 9), len(a | b), pair), i, j))
            best = min(r[0] for r in ranks)
            tied = [(i, j) for r, i, j in ranks if r == best]
            if len(tied) == 1:
                i, j = tied[0]
                merged = groups[i] | groups[j]
                groups = [x for n, x in enumerate(groups) if n not in (i, j)] + [merged]
                continue
            if rule == 'stop':
                break
            if rule == 'capped':
                # merge every tied pair only if the result stays at or above k; else stop
                parent0 = list(range(len(groups)))

                def f0(x):
                    while parent0[x] != x:
                        x = parent0[x]
                    return x
                for i, j in tied:
                    ri, rj = f0(i), f0(j)
                    if ri != rj:
                        parent0[rj] = ri
                if len({f0(n) for n in range(len(groups))}) < max(k, 1):
                    break
            parent = list(range(len(groups)))

            def find(x):
                while parent[x] != x:
                    parent[x] = parent[parent[x]]
                    x = parent[x]
                return x
            for i, j in tied:
                parent[find(j)] = find(i)
            comps = {}
            for n in range(len(groups)):
                comps.setdefault(find(n), []).append(n)
            new = [frozenset().union(*(groups[n] for n in c)) for c in comps.values()]
            groups = sorted(new, key=lambda x: (gkey(x), sorted(x)))
        return groups
    return merge_down


def main(out):
    from lgref.bench import experiments as ex, final_verdict as fv
    from lgref.identify import v2
    V = ['lgref_v23_c3f12k', 'random_matched', 'lgref', 'lgref_v2', 'lgref_v21_ra', 'lgref_v22', 'lgref_v23_c3f']
    res = {}
    for game in (sys.argv[2].split(',') if len(sys.argv) > 2 else fv.GAMES):
        nodes = ex._nodes(game)
        gs = {m: ex.grouping_for(m, nodes, 0) for m in V}
        g = ec._graph(nodes)
        keys = v2.structural_keys(nodes)
        row = {}
        for rule in ('recorded', 'stop', 'merge_all', 'capped'):
            ec.merge_down = ORIG if rule == 'recorded' else make({'stop': 'stop', 'merge_all': 'all',
                                                                    'capped': 'capped'}[rule])
            try:
                cells = {}
                for b in V[1:]:
                    k, pair = ec.pairwise(gs, V[0], b, nodes, g, keys)
                    cells['K1 ' + b] = {lab: [len(ec.displayed(x)), k] for lab, x in pair.items()} | {
                        'groups': {lab: sorted(sorted(s) for s in x.groups) for lab, x in pair.items()}}
                k, sm = ec.smallest(gs, nodes, g, keys)
                cells['K2'] = {lab: [len(ec.displayed(x)), k] for lab, x in sm.items()} | {
                    'groups': {lab: sorted(sorted(s) for s in x.groups) for lab, x in sm.items()}}
            finally:
                ec.merge_down = ORIG
            row[rule] = cells
        res[game] = row
        off = {rule: sum(1 for c in row[rule].values() for lab, v in c.items()
                         if lab != 'groups' and v[0] != v[1]) for rule in row}
        diff = {rule: sorted(c for c in row[rule] if row[rule][c]['groups'] != row['recorded'][c]['groups'])
                for rule in ('stop', 'merge_all', 'capped')}
        cnt = {}
        for rule in row:
            at = above = below = 0
            for c in row[rule].values():
                for lab, v in c.items():
                    if lab == 'groups':
                        continue
                    at += v[0] == v[1]
                    above += v[0] > v[1]
                    below += v[0] < v[1]
            cnt[rule] = (at, above, below)
        print(game, 'at/above/below k:', cnt, flush=True)
        print(game, 'not at k:', off, 'changed vs recorded:', diff, flush=True)
    json.dump(res, open(out, 'w'))


if __name__ == '__main__':
    main(sys.argv[1])
