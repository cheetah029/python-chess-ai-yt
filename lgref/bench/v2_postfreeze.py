"""Runs added after the freezes that measure the frozen V2 builds (#498,
approved by the user 2026-12-05). They change no frozen result.

- V2's community level (`v2_community_level`, C5 communities with V1's
  overlap step) consistency on the TEST set, which the V2 declaration
  promised beside the rule level (`runs/v2cl_exp4_test.json`).
- Protocol metric 10 (stability of the ablation metrics under
  behaviour-preserving rewrites) for V2 (`runs/v21r_exp10_{dev,test}.json`,
  method `lgref_v21_ra`, `--dedupe`). V2.0 and V2.1 build identical
  interventions on every rewrite of every dev and test game with
  reference variants (checked, `runs/v2_rewrite_candidates_equal.json`),
  so these rows are V2.0's as well.

    python -m lgref.bench.v2_postfreeze     # the tables in results-v2.md
"""

import json
import os

from lgref.bench import metrics, report

RUNS = os.path.join(os.path.dirname(__file__), '..', '..', 'docs',
                    'paper-a', 'runs')


def _read(name, runs=RUNS):
    with open(os.path.join(runs, name)) as handle:
        return json.load(handle)


def _per_game(rows, method):
    out = {}
    for row in rows:
        if row['method'] == method and row['f1'] is not None:
            out.setdefault(row['game'], []).append(row['f1'])
    return {g: sum(v) / len(v) for g, v in out.items()}


def community_table(runs=RUNS):
    """Test-set consistency: V2's community level beside V1 and the rule
    levels (V2.0, V2.1), mean over games with a 95% interval."""
    cl = _per_game(_read('v2cl_exp4_test.json', runs)['rows'],
                   'v2_community_level')
    v1 = _per_game(_read('exp4_test.json', runs)['rows'], 'lgref')
    v20 = _per_game(_read('v2_exp4_test.json', runs)['rows'], 'lgref_v2')
    v21 = _per_game(_read('v21r_exp4_test.json', runs)['rows'],
                    'lgref_v21_ra')
    lines = ['| set | games | V2 community level | V1 (V1.8) | V2.0 rule '
             'level | V2.1 rule level | community level − V1 [95%] |',
             '|---|---|---|---|---|---|---|']

    def mean(d):
        return sum(d.values()) / len(d)
    diff = metrics.bootstrap_interval(list(metrics.paired(cl, v1).values()))
    lines.append('| test | {} | {:.3f} | {:.3f} | {:.3f} | {:.3f} | '
                 '{:+.3f} [{:+.3f}, {:+.3f}] |'.format(
                     len(cl), mean(cl), mean(v1), mean(v20), mean(v21),
                     *diff))
    return '\n'.join(lines)


def stability_tables(runs=RUNS):
    """Protocol metric 10 for V2, per set and procedure, in the format of
    `report.rewrite_stability` (as for V1 in results-dev/test.md)."""
    out = []
    for split in ('dev', 'test'):
        record = _read('v21r_exp10_{}.json'.format(split), runs)
        exp1 = _read('exp1_{}.json'.format(split), runs)
        v2 = _read('v2_exp1_{}.json'.format(split), runs)
        original = {'rows': [dict(r, method='lgref_v21_ra')
                             for r in v2['rows']],
                    'games': exp1['games'], 'setup': exp1['setup']}
        for procedure in ('ownership', 'delete_group'):
            out.append('{}, procedure `{}`:\n\n{}'.format(
                split, procedure, report.rewrite_stability(
                    record, original, procedure, method='lgref_v21_ra')))
    return '\n\n'.join(out)


def main():
    print(community_table())
    print()
    print(stability_tables())


if __name__ == '__main__':
    main()
