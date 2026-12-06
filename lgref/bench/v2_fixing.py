"""Fixing V2's open settings on the DEVELOPMENT set only (#423).

The declaration (`docs/paper-a/lgref-v2-declaration.md`) names three
open settings and the rule that fixes each. This module computes each
rule's inputs from development games, and refuses test games.

  C5 threshold    `threshold_rows`: Experiment 4's consistency of V2's
                  community level at every threshold of the grid. Pick:
                  highest mean over the 7 games; within 0.001, lowest t.
  C9 split rule   rated blind per pair (`lgref.bench.v2_review`); the
                  tally decides, ties to (a).
  C6 tie break    `tie_break_scores`: the budget-matched development
                  result against V1, ownership, Metric 1, wins minus
                  losses; ties to 'fewer_atoms'.

    python -m lgref.bench.v2_fixing threshold --out RUN.json
"""

import argparse
import json
import sys
import time

from lgref.bench import catalog, metrics
from lgref.bench import experiments as ex
from lgref.identify import v2

#: V2's settings were fixed on the development set of the time (#491).
DEV = catalog.FROZEN_DEV


def _dev_only(games):
    bad = [g for g in games if catalog.game(g).split != 'dev']
    if bad:
        raise ValueError('V2 settings are fixed on development games '
                         'only; not on {}'.format(', '.join(bad)))
    return games


def threshold_rows(games=DEV, seeds=range(5), grid=v2.THRESHOLD_GRID,
                   rewrite_seed=0):
    """Rows {game, rewrite, seed, threshold, f1, identical}: V2's
    community level on each rewrite projected onto the original, against
    the original's, by Experiment 4's measure (extended BCubed F1, with
    unclustered statements as their own groups). The co-assignment of a
    description at a seed does not depend on the threshold, so it is
    computed once and reused for every threshold."""
    from ggp.infix import parse_infix

    from lgref.bench import methods, rewrites
    from lgref.identify.clauses import normalize

    rows = []
    for game in _dev_only(list(games)):
        with open(catalog.game_path(game)) as handle:
            forms = parse_infix(handle.read())
        nodes = normalize(forms)
        for seed in seeds:
            base_together = v2.co_assignment(nodes, seed=seed)
            for name in rewrites.REWRITES:
                new_forms, provenance = rewrites.rewrite(name, forms,
                                                         seed=rewrite_seed)
                new_nodes = normalize(new_forms)
                together = v2.co_assignment(new_nodes, seed=seed)
                for t in grid:
                    before = methods.v2_community_level(
                        nodes, seed=seed, threshold=t,
                        together=base_together)
                    after = methods.v2_community_level(
                        new_nodes, seed=seed, threshold=t,
                        together=together)
                    reference = ex._with_singletons({
                        i: {('g', g) for g in groups} for i, groups in
                        enumerate(before.membership()[n.node_id]
                                  for n in nodes)})
                    projected = ex._with_singletons(
                        ex.project(after, provenance, len(nodes)))
                    score = metrics.bcubed(projected, reference,
                                           list(range(len(nodes))))
                    rows.append({'game': game, 'rewrite': name,
                                 'seed': seed, 'threshold': t,
                                 'f1': score['f1'],
                                 'identical': ex._partition(projected)
                                 == ex._partition(reference)})
            ex._progress('{} seed {}'.format(game, seed))
    return rows


def consistency_by_threshold(rows):
    """{threshold: mean over games of the per-game mean F1}, as
    Experiment 4's consistency is averaged."""
    per = {}
    for row in rows:
        per.setdefault(row['threshold'], {}).setdefault(
            row['game'], []).append(row['f1'])
    return {t: sum(sum(v) / len(v) for v in games.values()) / len(games)
            for t, games in per.items()}


def pick_threshold(scores, margin=0.001):
    """The declared rule: the highest mean; every threshold within
    `margin` of it ties, and the lowest of those is taken."""
    best = max(scores.values())
    return min(t for t, s in scores.items() if s >= best - margin - 1e-12)


def tie_break_scores(record, budget_method='lgref'):
    """{tie break: wins - losses of the budget-matched V2 against V1}
    over the targeted development rules, ownership, Metric 1. A rule
    with no valid ablation loses to any value; two missing tie."""
    from lgref.bench import report
    from lgref.bench import v2_budget as vb

    _dev_only([g for g in record['games'] if g in record['setup']])
    targeted = report._targeted(record)
    out = {}
    for tie in vb.TIE_BREAKS:
        rec = vb.with_top_k(record, tie_break=tie,
                            budget_method=budget_method)
        closest = report.closest_ablation(rec, 'ownership')
        score = 0
        for game, change in targeted:
            a = closest.get((game, vb.LABEL, change))
            b = closest.get((game, budget_method, change))
            a = None if a is None else a[1]['exactness']
            b = None if b is None else b[1]['exactness']
            if a == b:
                continue
            if b is None or (a is not None and a < b):
                score += 1
            else:
                score -= 1
        out[tie] = score
    return out


def pick_tie_break(scores, default='fewer_atoms'):
    """The highest score; a tie that includes the default keeps it,
    otherwise the first in `TIE_BREAKS` order."""
    from lgref.bench import v2_budget as vb
    best = max(scores.values())
    tied = [t for t in vb.TIE_BREAKS if scores[t] == best]
    return default if default in tied else tied[0]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = parser.add_subparsers(dest='what', required=True)
    p = sub.add_parser('threshold')
    p.add_argument('--out', required=True)
    p.add_argument('--seeds', type=int, default=5)
    args = parser.parse_args(argv)
    started = time.time()
    record = {'commit': ex.commit(), 'games': list(DEV),
              'command': ' '.join(sys.argv)}
    if args.what == 'threshold':
        record['seeds'] = list(range(args.seeds))
        record['grid'] = list(v2.THRESHOLD_GRID)
        record['rows'] = threshold_rows(seeds=range(args.seeds))
    record['seconds'] = round(time.time() - started, 1)
    with open(args.out, 'w') as handle:
        json.dump(record, handle, indent=1, sort_keys=True)
    ex._progress('wrote {} ({:.0f}s)'.format(args.out, record['seconds']))


if __name__ == '__main__':
    main()
