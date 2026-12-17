"""The removal check at an equal group count (#551,
docs/paper-a/equal-group-count-declaration.md).

A method's displayed groups are merged down to k groups by one rule, the
same for every method (M1): repeatedly merge the two groups with the
highest mean C7 edge weight between them (C11''s `affinity_weight` on the
statement graph). Ties: the highest total weight, then the smallest
merged group, then the smallest pair of structural keys (no name, no
order). The setup group is never merged.

K1 (the main check, user's decision 2026-12-16): pairwise; in a
comparison of A and B the method with more displayed groups is merged
down to the other's count. K2 (the variation): every version merged to
the smallest count of the game. The removal check itself (`v22_display`:
procedures, D(b), coverage correction) is unchanged."""

import argparse
import json
import os
import sys

from lgref.bench import experiments as ex
from lgref.bench import methods as _methods
from lgref.bench import v22_display as vd


def _graph(nodes):
    from lgref.identify import v2
    from lgref.identify import cluster as _cluster
    from lgref.identify.graph import ClauseGraph
    return _cluster.weighted_graph(ClauseGraph(nodes), v2.WEIGHTS)


def setup_of(grouping):
    info = getattr(grouping, 'info', None) or {}
    return frozenset(info.get('setup') or ())


def displayed(grouping):
    """The displayed groups (setup group excluded), in order."""
    setup = setup_of(grouping)
    return [frozenset(g) for g in grouping.groups
            if not (setup and frozenset(g) == setup)]


def _pair_weight(a, b, g):
    total = 0.0
    for x in a:
        for y in b:
            if g.has_edge(x, y):
                total += g[x][y]['weight']
    return total


def merge_down(groups, k, g, keys):
    """`groups` (displayed, frozensets) merged by M1 until k remain.
    `keys`: {statement id: structural key}. Returns a list of frozensets
    (the merged ones last, in merge order); fewer than k+1 groups: as
    given."""
    groups = [frozenset(x) for x in groups]

    def gkey(x):
        return tuple(sorted(repr(keys[s]) for s in x))

    while len(groups) > max(k, 1):
        best = None
        for i in range(len(groups)):
            for j in range(i + 1, len(groups)):
                a, b = groups[i], groups[j]
                total = _pair_weight(a, b, g)
                mean = round(total / float(len(a) * len(b)), 9)
                pair = tuple(sorted((gkey(a), gkey(b))))
                rank = (-mean, -round(total, 9), len(a | b), pair)
                if best is None or rank < best[0]:
                    best = (rank, i, j)
        _rank, i, j = best
        merged = groups[i] | groups[j]
        groups = [x for n, x in enumerate(groups) if n not in (i, j)]
        groups.append(merged)
    return groups


def merged_grouping(grouping, nodes, k, label=None, g=None, keys=None):
    """A `Grouping` with the displayed groups merged down to k (the setup
    group kept as it is); `info['setup']` and the merge count recorded."""
    from lgref.identify import v2
    g = g if g is not None else _graph(nodes)
    keys = keys if keys is not None else v2.structural_keys(nodes)
    shown = displayed(grouping)
    merged = merge_down(shown, k, g, keys)
    setup = setup_of(grouping)
    groups = merged + ([setup] if setup else [])
    info = {'setup': sorted(setup), 'merged_from': len(shown),
            'merged_to': len(merged)}
    return _methods.Grouping(label or grouping.method, groups,
                             [n.node_id for n in nodes], info=info)


def pairwise(groupings, a, b, nodes, g=None, keys=None):
    """K1: {label: Grouping} for the pair (a, b), the finer merged down to
    the coarser one's displayed count. Labels 'a|b' and 'b|a' keep each
    pair's groupings apart in one record."""
    na, nb = len(displayed(groupings[a])), len(displayed(groupings[b]))
    k = min(na, nb)
    return k, {'{}|{}'.format(a, b): merged_grouping(
                   groupings[a], nodes, k, '{}|{}'.format(a, b), g, keys),
               '{}|{}'.format(b, a): merged_grouping(
                   groupings[b], nodes, k, '{}|{}'.format(b, a), g, keys)}


def smallest(groupings, nodes, g=None, keys=None):
    """K2: every version merged to the smallest displayed count."""
    k = min(len(displayed(x)) for x in groupings.values())
    return k, {'{}@min'.format(m): merged_grouping(x, nodes, k,
                                                  '{}@min'.format(m), g, keys)
               for m, x in groupings.items()}


def run(game, methods, focus, out, cache=None, seed=0):
    """One game: K1 for `focus` against every other method, and K2 for all
    of them, in one record (rows as `v22_display.game_rows`)."""
    from lgref.identify import v2
    nodes = ex._nodes(game)
    g = _graph(nodes)
    keys = v2.structural_keys(nodes)
    base = {m: ex.grouping_for(m, nodes, seed) for m in methods}
    groupings, ks = {}, {'pairwise': {}}
    for other in methods:
        if other == focus:
            continue
        k, pair = pairwise(base, focus, other, nodes, g, keys)
        groupings.update(pair)
        ks['pairwise'][other] = k
    k2, allmin = smallest(base, nodes, g, keys)
    groupings.update(allmin)
    ks['smallest'] = k2
    rows, setup = vd.game_rows(game, groupings, cache)
    setup['k'] = ks
    setup['counts'] = {m: len(displayed(x)) for m, x in base.items()}
    record = {'commit': ex.commit(), 'games': [game], 'methods':
              sorted(groupings), 'focus': focus, 'seed': seed,
              'rows': rows, 'setup': {game: setup}}
    if out:
        with open(out, 'w') as handle:
            json.dump(record, handle, indent=1, sort_keys=True, default=list)
    return record


def coverage_d(record, a, b, game):
    """The removal check's coverage correction (amendment 9 of V2.3; the
    same rule as `v23_alias_variants.coverage_d`, which is not on this
    branch): per reference rule, the closest valid removals are compared
    first by the share of the rule's statements they touch, higher wins;
    equal coverage falls back to D(b)'s exactness comparison."""
    import collections as _c
    from lgref.bench import annotation
    rules = _c.defaultdict(set)
    for index, names in annotation.reference(game).membership().items():
        for name in names:
            rules[name].add(index)
    value = dict((m[0], m[2]) for m in vd.METRICS)['exact']
    ca = vd.closest_by_rule(record, a, 'ownership')
    cb = vd.closest_by_rule(record, b, 'ownership')
    wins = ties = losses = 0
    for key in sorted(set(ca) & set(cb)):
        if key[0] != game:
            continue
        st = rules[key[1]]
        xa = len(set(ca[key][0]['touched'] or ()) & st) / float(len(st))
        xb = len(set(cb[key][0]['touched'] or ()) & st) / float(len(st))
        o = (1 if xa > xb else -1) if xa != xb else vd.outcome(
            value(ca[key][1]), value(cb[key][1]))
        wins += o == 1
        ties += o == 0
        losses += o == -1
    return wins, ties, losses


def score(record, focus, others, game):
    """{other: {'pairwise': ((w, t, l), coverage), 'smallest': (...)}}."""
    av = sys.modules[__name__]
    out = {}
    for other in others:
        a, b = '{}|{}'.format(focus, other), '{}|{}'.format(other, focus)
        d = vd.d_b(record, a, b, 'ownership', games=[game])
        a2, b2 = '{}@min'.format(focus), '{}@min'.format(other)
        d2 = vd.d_b(record, a2, b2, 'ownership', games=[game])
        out[other] = {
            'pairwise': ((d['wins'], d['ties'], d['losses']),
                         av.coverage_d(record, a, b, game)),
            'smallest': ((d2['wins'], d2['ties'], d2['losses']),
                         av.coverage_d(record, a2, b2, game))}
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--game', required=True)
    parser.add_argument('--methods', required=True)
    parser.add_argument('--focus', required=True)
    parser.add_argument('--cache')
    parser.add_argument('--out', required=True)
    args = parser.parse_args(argv)
    methods = args.methods.split(',')
    record = run(args.game, methods, args.focus, args.out, args.cache)
    others = [m for m in methods if m != args.focus]
    for other, s in score(record, args.focus, others, args.game).items():
        sys.stdout.write('{} vs {}: {}\n'.format(args.focus, other, s))
    sys.stdout.write('k: {}\n'.format(record['setup'][args.game]['k']))
    return 0


if __name__ == '__main__':
    sys.exit(main())
