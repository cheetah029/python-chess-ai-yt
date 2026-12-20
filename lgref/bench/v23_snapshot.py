"""The snapshot of frozen V2.3 on a set of games (lgref-v23-freeze.md;
v23-heldout-and-test-run-plan.md, "What is measured").

`v22_results snapshot` checks V2.2's own claims (its invariants I1-I4
and claim (a), pool-only candidates equal V2.0's) on the games as they
were before #575 and #579. Neither fits V2.3: its view changes the
statements the pool is built from (declaration, amendment 2), and its
runs read the current descriptions. This snapshot records, per game and
method, on the current descriptions:

- the displayed groups (statement ids, sorted);
- the counts a blind packet shows (`v21_results.counts`);
- purity against the reference sheet (`v22_results.purity`) and BCubed
  F1 (Metric 12);
- `exactly_one`: every statement in exactly one group;
- one-statement groups, the setup group left out
  (`final_verdict.singletons`);
- the ablation pool's size and the number of display candidates.

It groups each game with each method at seed 0, through
`experiments.grouping_for` (so `lgref.identify.heldout_guard` refuses a
held-out game outside the declared final run).

    python -m lgref.bench.v23_snapshot --split test --out RUN.json
        [--games a,b] [--methods lgref_v23,lgref_v22]
"""

import argparse
import json
import sys

#: Frozen V2.3, with frozen V2.2 beside it.
METHODS = ('lgref_v23', 'lgref_v22')


def snapshot_game(game, methods=METHODS):
    """{method: snapshot} for one game, on its current description."""
    from lgref.bench import annotation, catalog, metrics
    from lgref.bench import experiments as ex
    from lgref.bench.final_verdict import singletons
    from lgref.bench.v21_results import counts
    from lgref.bench.v22_results import purity
    from lgref.identify.clauses import load
    nodes = load(catalog.game_path(game))
    ids = [n.node_id for n in nodes]
    sheet = annotation.reference(game)
    out = {}
    for method in methods:
        grouping = ex.grouping_for(method, nodes, 0)
        info = getattr(grouping, 'info', None) or {}
        setup = frozenset(info.get('setup') or ())
        member = grouping.membership()
        n_pool = info.get('n_pool')
        out[method] = {
            'groups': sorted(sorted(g) for g in grouping.groups),
            'setup': sorted(setup),
            'counts': counts(grouping),
            'purity': purity(grouping, sheet),
            'bcubed': metrics.score_grouping(grouping, sheet, ids)['f1'],
            'exactly_one': all(len(member[n]) == 1 for n in ids),
            'singletons': singletons(grouping.groups, setup),
            'n_pool': n_pool,
            'n_display_candidates': (
                len(grouping.candidates) - n_pool
                if n_pool is not None and hasattr(grouping, 'candidates')
                else None)}
    return out


def snapshot(split, games=None, methods=METHODS):
    from lgref.bench import catalog
    from lgref.bench import experiments as ex
    games = list(games) if games else catalog.in_split(split)
    stray = [g for g in games if catalog.game(g).split != split]
    if stray:
        raise ValueError('not {} games: {}'.format(split, ', '.join(stray)))
    return {'commit': ex.commit(), 'split': split, 'methods': list(methods),
            'descriptions': 'current',
            'games': {g: snapshot_game(g, methods) for g in games}}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--split', required=True,
                        choices=('dev', 'test', 'heldout'))
    parser.add_argument('--games', default='')
    parser.add_argument('--methods', default=','.join(METHODS))
    parser.add_argument('--out', required=True)
    args = parser.parse_args(argv)
    record = snapshot(args.split,
                      games=args.games.split(',') if args.games else None,
                      methods=tuple(args.methods.split(',')))
    record['command'] = ' '.join(sys.argv if argv is None else argv)
    with open(args.out, 'w') as handle:
        json.dump(record, handle, indent=1, sort_keys=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
