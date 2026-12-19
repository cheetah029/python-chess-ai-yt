"""Experiment 1's second analysis (removal-measure-reachable-declaration.md
section 8): for each version and targeted change, the 10 interventions
closest under the PRIMARY measure (by exactness, valid and non-empty) are
re-scored on the states the change's variant can reach; the best of them
is reported, and a change whose best is the 10th is widened to 20.

The interventions are rebuilt from the version's grouping (procedure and
group index, as the stored rows name them); each rebuilt text's full
comparison must equal the stored exactness (checked)."""

import argparse
import json
import sys

from lgref.bench import ablation_metrics as am
from lgref.bench import behaviour, catalog, probes, reachable
from lgref.bench import experiments as ex
from lgref.bench import interventions as _iv
from lgref.bench import v22_reach as vr

WINDOW, WIDE = 10, 20


def ranked(rows, cid):
    """[(exactness, procedure, group)] of valid, non-empty, changing rows,
    by exactness then (procedure, group)."""
    out = []
    for r in rows:
        if not r['valid'] or r['empty'] or not r['changes']:
            continue
        ab = (r['changes_by_ref'].get(cid) or {}).get('ablation')
        if ab is None:
            continue
        out.append((ab['exactness'], r['procedure'], r['group']))
    return sorted(set(out))


def rescore(game, method, rows, seed=0):
    with open(catalog.game_path(game)) as handle:
        base_text = handle.read()
    nodes = ex._nodes(game)
    states, how = behaviour.state_set(game, base_text)
    exhaustive = 'reachable states' in how
    base_atoms = am.atoms(behaviour.behaviour(base_text, states))
    changes = {c.id: c for c in probes.load_variants(game)[1]}
    grouping = ex.grouping_for(method, nodes, seed)
    texts = {}
    for procedure in _iv.PROCEDURES:
        for item in _iv.build(nodes, grouping, procedure):
            texts[(procedure, item.group)] = item.text
    n = len(states)
    out = {}
    for cid, change in sorted(changes.items()):
        vtext = probes.variant_text(base_text, change)
        cr = am.changed(am.atoms(behaviour.behaviour(vtext, states)),
                        base_atoms)
        reach = reachable.reach_sets(states, vtext, exhaustive,
                                     behaviour.EXHAUSTIVE_LIMIT,
                                     behaviour.VARIANT_GAMES)
        crs = {a: reachable.restrict(cr, reach[a], n) for a in vr.ANALYSES}
        order = ranked(rows, cid)
        scored, size = [], WINDOW
        while True:
            for exact, procedure, group in order[len(scored):size]:
                cand = behaviour.behaviour(texts[(procedure, group)], states)
                ca = am.changed(am.atoms(cand), base_atoms)
                index = reachable.by_state(ca)
                entry = {'procedure': procedure, 'group': group,
                         'stored': exact, 'full': len(ca ^ cr)}
                for a in vr.ANALYSES:
                    entry[a] = len(reachable.restrict(ca, reach[a], n, index)
                                   ^ crs[a])
                scored.append(entry)
            best = {a: min(range(len(scored)), key=lambda i, a=a: (
                scored[i][a], i)) for a in vr.ANALYSES} if scored else {}
            edge = any(i == len(scored) - 1 for i in best.values())
            if edge and size < WIDE and len(order) > size:
                size = WIDE
                continue
            break
        out[cid] = {'mode': reach['mode'],
                    'n_primary': len(reach['primary']),
                    'n_sampled': len(reach['sampled']),
                    'window': size, 'n_ranked': len(order),
                    'scored': scored,
                    'best': {a: scored[i] for a, i in best.items()},
                    'best_rank': {a: i + 1 for a, i in best.items()},
                    'mismatches': [e for e in scored
                                   if e['full'] != e['stored']]}
        ex._progress('{} {} {}: window {}, best ranks {}'.format(
            game, method, cid, size, out[cid]['best_rank']))
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--record', required=True,
                        help='a primary Experiment 1 record (JSON)')
    parser.add_argument('--method', required=True,
                        help='method label in the record')
    parser.add_argument('--grouping', help='method to rebuild the '
                        'grouping with, if it differs from the label')
    parser.add_argument('--games', required=True)
    parser.add_argument('--out', required=True)
    args = parser.parse_args(argv)
    import gzip
    opener = gzip.open if args.record.endswith('.gz') else open
    with opener(args.record, 'rt') as handle:
        record = json.load(handle)
    result = {'record': args.record, 'method': args.method,
              'grouping': args.grouping or args.method, 'games': {}}
    for game in args.games.split(','):
        rows = [r for r in record['rows']
                if r['game'] == game and r['method'] == args.method]
        result['games'][game] = rescore(game, args.grouping or args.method,
                                        rows)
        with open(args.out, 'w') as handle:
            json.dump(result, handle, indent=1, sort_keys=True,
                      default=list)


if __name__ == '__main__':
    sys.exit(main())
