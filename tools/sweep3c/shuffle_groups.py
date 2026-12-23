"""How often a method keeps its own reviewed groups when the file is shuffled, or the seed changed
(#645, 2026-12-23). Grouping only, development games only.

    python tools/sweep3c/shuffle_groups.py VARIANT GAME N OUT.json     (VARIANT 'base' = 12k)

For each group of the unshuffled seed-0 grouping: the share of N shuffles, and of N other seeds, whose
grouping contains exactly the same statements as one group.
"""
import json
import random
import sys

sys.path[:0] = ['.', 'src']


def main(variant, game, n, out):
    from tools.sweep3c import variants
    from tools.sweep3c.stage1 import DEV, METHOD
    assert game in DEV
    if variant != 'base':
        variants.apply(variants.get(variant))
    from lgref.bench import experiments as ex
    from lgref.identify import clauses
    nodes = ex._nodes(game)
    forms = [x.raw for x in nodes]

    def groups(order, seed):
        ns = clauses.build_nodes([forms[i] for i in order]) if hasattr(clauses, 'build_nodes') else None
        if ns is None:
            vocab = clauses.Vocabulary.derive([forms[i] for i in order])
            ns = [clauses.ClauseNode(k, forms[i], vocab) for k, i in enumerate(order)]
        back = {x.node_id: order[k] for k, x in enumerate(ns)}
        return {frozenset(back[s] for s in g) for g in ex.grouping_for(METHOD, ns, seed).groups}
    same = list(range(len(forms)))
    base = groups(same, 0)
    pos = {x.node_id: i for i, x in enumerate(nodes)}
    assert base == {frozenset(pos[s] for s in g) for g in ex.grouping_for(METHOD, nodes, 0).groups}
    shuffled, seeded = [], []
    for k in range(n):
        order = list(same)
        random.Random(9000 + k).shuffle(order)
        shuffled.append(groups(order, 0))
        seeded.append(groups(same, k + 1))
    rec = {'variant': variant, 'game': game, 'n': n, 'identical_shuffled': sum(x == base for x in shuffled),
           'identical_seeded': sum(x == base for x in seeded),
           'groups': [{'group': sorted(g), 'shuffled': sum(g in x for x in shuffled),
                       'seeded': sum(g in x for x in seeded)} for g in sorted(base, key=sorted)]}
    with open(out, 'w') as f:
        json.dump(rec, f, indent=1)
    print(variant, game, 'identical: shuffled %d/%d, other seeds %d/%d' % (rec['identical_shuffled'], n, rec['identical_seeded'], n))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4])
