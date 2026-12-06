"""The declared V2-against-V1 comparison (#423), from saved runs.

`docs/paper-a/lgref-v2-declaration.md`, "What decides V2 on the test
set": on a set's targeted rules, at each method's closest ablation
(`report.closest_ablation`),

  1. Metric 1 (rule changes, all kinds), ownership: V2 has more wins
     than losses against V1;
  2. Metrics 2, 3, 4 (legal moves, endings, payoffs), ownership: in none
     does V2 have more losses than wins.

A win is a smaller value. A rule with no valid ablation is worse than
any value; two missing values tie (as `version_tables.outcome`).

    python -m lgref.bench.v2_results --split test
"""

import argparse
import json
import os
import sys

from lgref.bench import report
from lgref.bench import v2_budget as vb

RUNS = os.path.join(os.path.dirname(__file__), '..', '..', 'docs',
                    'paper-a', 'runs')

PROCEDURES = ('ownership', 'delete_group')

#: (key, label, value of an ablation's metrics); lower is better.
METRICS = (
    ('exact', 'Metric 1: rule changes (all kinds)',
     lambda ab: ab['exactness']),
    ('legal', 'Metric 2: in legal moves',
     lambda ab: ab['exactness_by_kind']['legal']),
    ('terminal', 'Metric 3: in endings',
     lambda ab: ab['exactness_by_kind']['terminal']),
    ('goal', 'Metric 4: in payoffs',
     lambda ab: ab['exactness_by_kind']['goal']),
    ('next', 'Metric 5: in successors (representation-dependent)',
     lambda ab: ab['exactness_by_kind'].get('next', 0)),
    ('breakage', 'Metric 6: breakage (collateral > 0)',
     lambda ab: int(ab['collateral'] > 0)),
    ('fragility', 'Metric 7: fragility (other rules broken)',
     lambda ab: len(ab.get('rules_broken', ()))),
    ('shortfall', 'Metric 8: shortfall',
     lambda ab: ab['shortfall']),
)

DECIDING = ('exact', 'legal', 'terminal', 'goal')


def _read(name, runs=RUNS):
    with open(os.path.join(runs, name)) as handle:
        return json.load(handle)


def combined(split, runs=RUNS):
    """V1's rows (frozen run) with V2's, and the budget-matched rows.
    The two runs must have the same state sets and targeted rules."""
    v1 = _read('exp1_{}.json'.format(split), runs)
    v2 = _read('v2_exp1_{}.json'.format(split), runs)
    if v1['setup'] != v2['setup']:
        raise ValueError('the V1 and V2 runs of {} were measured on '
                         'different state sets'.format(split))
    record = dict(v1, rows=[r for r in v1['rows'] if r['method'] == 'lgref']
                  + v2['rows'])
    return vb.with_top_k(record)


def values(record, method, procedure, key):
    value = dict((m[0], m[2]) for m in METRICS)[key]
    closest = report.closest_ablation(record, procedure)
    out = {}
    for game, change in report._targeted(record):
        found = closest.get((game, method, change))
        out[(game, change)] = None if found is None else value(found[1])
    return out


def outcome(a, b):
    """+1 if a is better (smaller) than b, 0 a tie, -1 worse."""
    ra = (1, 0) if a is None else (0, a)
    rb = (1, 0) if b is None else (0, b)
    return (ra < rb) - (ra > rb)


def wins_ties_losses(record, method, procedure, key, baseline='lgref'):
    a = values(record, method, procedure, key)
    b = values(record, baseline, procedure, key)
    got = [outcome(a[r], b[r]) for r in a]
    return (got.count(1), got.count(0), got.count(-1))


def verdict(record, method='lgref_v2', procedure='ownership'):
    """(holds, {metric: (w, t, l)}) for the declared claim."""
    cells = {k: wins_ties_losses(record, method, procedure, k)
             for k in DECIDING}
    wins, _ties, losses = cells['exact']
    kinds_ok = all(cells[k][2] <= cells[k][0]
                   for k in ('legal', 'terminal', 'goal'))
    holds = wins > losses and kinds_ok
    return holds, cells


def summary(split, runs=RUNS):
    record = combined(split, runs)
    lines = ['V2 against V1 on the {} set: wins / ties / losses over {} '
             'targeted rules'.format(split, len(report._targeted(record)))]
    for method, label in (('lgref_v2', 'V2'),
                          (vb.LABEL, 'V2 budget-matched (top k)')):
        for procedure in PROCEDURES:
            holds, _cells = verdict(record, method, procedure)
            lines.append('{} · {}: claim {}'.format(
                label, procedure, 'HOLDS' if holds else 'does not hold'))
            for key, name, _f in METRICS:
                lines.append('  {}: {} / {} / {}'.format(
                    name, *wins_ties_losses(record, method, procedure, key)))
    return '\n'.join(lines)


def trace_rows(split, runs=RUNS, games=20, max_plies=60):
    """Play-outs (Metric 9) of V2's and budget-matched V2's closest
    ablations, as `experiments.trace_rows` plays every other method's.
    Both columns' interventions are V2's own, so both are rebuilt from
    V2's grouping."""
    from lgref.bench import experiments, methods
    record = combined(split, runs)
    record['rows'] = [r for r in record['rows']
                      if r['method'] in ('lgref_v2', vb.LABEL)]
    return experiments._trace_rows(
        record, games, max_plies, PROCEDURES,
        lambda _method, nodes: methods.lgref_v2(nodes, seed=0))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--split', default='dev')
    parser.add_argument('--traces', default=None,
                        help='write V2 play-outs to this file instead')
    args = parser.parse_args(argv)
    if args.traces:
        from lgref.bench import experiments
        record = {'commit': experiments.commit(), 'split': args.split,
                  'command': ' '.join(sys.argv),
                  'rows': trace_rows(args.split)}
        with open(args.traces, 'w') as handle:
            json.dump(record, handle, indent=1, sort_keys=True)
        return
    sys.stdout.write(summary(args.split) + '\n')


if __name__ == '__main__':
    main()


# ---- the blocks of docs/paper-a/results-v2.md ----------------------------

NAMES = {'lgref': 'V1 (V1.8)', 'lgref_v2': 'V2 (V2.0)',
         vb.LABEL: 'V2 top-k (budget-matched)'}


def claim_table(runs=RUNS):
    """The declared comparison, both sets, every procedure, V2 and the
    budget-matched V2: wins / ties / losses against V1 on Metrics 1-4 and
    whether the claim holds."""
    lines = ['| set | column | procedure | Metric 1: rule changes | '
             'Metric 2: legal moves | Metric 3: endings | Metric 4: '
             'payoffs | claim |', '|---' * 8 + '|']
    for split in ('test', 'dev'):
        record = combined(split, runs)
        for method in ('lgref_v2', vb.LABEL):
            for procedure in PROCEDURES:
                holds, cells = verdict(record, method, procedure)
                lines.append('| {} | {} | {} | {} | {} |'.format(
                    split, NAMES[method], procedure.replace('_', '-'),
                    ' | '.join('{} / {} / {}'.format(*cells[k])
                               for k in DECIDING),
                    'holds' if holds else 'does not hold'))
    return '\n'.join(lines)


def exact_table(runs=RUNS):
    """Exact rules and rules with a valid ablation, per column."""
    lines = ['| set | procedure | ' + ' | '.join(
        NAMES[m] for m in ('lgref', 'lgref_v2', vb.LABEL)) + ' |',
        '|---' * 5 + '|']
    for split in ('test', 'dev'):
        record = combined(split, runs)
        n = len(report._targeted(record))
        for procedure in PROCEDURES:
            cells = []
            for method in ('lgref', 'lgref_v2', vb.LABEL):
                v = values(record, method, procedure, 'exact')
                cells.append('{} exact, {} valid, of {}'.format(
                    sum(1 for x in v.values() if x == 0),
                    sum(1 for x in v.values() if x is not None), n))
            lines.append('| {} | {} | {} |'.format(
                split, procedure.replace('_', '-'), ' | '.join(cells)))
    return '\n'.join(lines)


def rating_table():
    """The blind per-pair rating, V2 against V1 (subjective)."""
    from lgref.bench import catalog
    from lgref.bench import v2_review
    short = {'lgref_v2': 'V2', 'lgref': 'V1', 'tie': 'tie',
             'identical': '='}
    lines = ['| set | games | V2 better | tie | V1 better | identical | '
             'per game |', '|---' * 7 + '|']
    for split in ('dev', 'test'):
        games = catalog.frozen_split(split)
        cells, counts = v2_review.tally('v2_v1', games)
        lines.append('| {} | {} | {} | {} | {} | {} | {} |'.format(
            split, len(games), counts[0], counts[1], counts[2], counts[3],
            ', '.join('{} {}'.format(g, short[cells[g]]) for g in games)))
    return '\n'.join(lines)


BLOCKS = {'claim': claim_table, 'exact': exact_table,
          'rating': rating_table}


def null_table(runs=RUNS):
    """V2 against V0 re-drawn to V2's shapes (30 draws): mean wins / ties
    / losses over draws on Metrics 1-4, and exact rules (V2; the null's
    mean over draws)."""
    from lgref.bench import version_tables as vt
    lines = ['| set | procedure | Metric 1 | Metric 2 | Metric 3 | Metric 4 '
             '| exact rules: V2 / V0 (V2 shapes), mean over draws |',
             '|---' * 7 + '|']
    for split in ('test', 'dev'):
        data = vt.load(runs, split)
        rules = vt.targeted(data)
        for procedure in PROCEDURES:
            cells = []
            for key in DECIDING:
                a = vt.rule_values(data, 'lgref_v2', procedure, key)
                b = vt.rule_values(data, 'random_matched_v2', procedure, key)
                cells.append('{:.1f} / {:.1f} / {:.1f}'.format(
                    *vt.wins_ties_losses(a, b, rules)))
            mine = vt.rule_values(data, 'lgref_v2', procedure, 'exact')[0]
            null = vt.rule_values(data, 'random_matched_v2', procedure,
                                  'exact')
            counts = [sum(1 for v in d.values() if v == 0) for d in null]
            lines.append('| {} | {} | {} | {} / {:.2f} of {} |'.format(
                split, procedure.replace('_', '-'), ' | '.join(cells),
                sum(1 for v in mine.values() if v == 0),
                sum(counts) / float(len(counts)), len(rules)))
    return '\n'.join(lines)


BLOCKS['null'] = null_table
