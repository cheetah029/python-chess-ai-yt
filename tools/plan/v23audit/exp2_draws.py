"""Experiment 2's number of null draws (#648): V2.3 (seed 0) against the V2.3-shaped null
(random_matched_v23, seeds 0..N-1) by BCubed F1 against the sheets, for N = 10, 20, 30 (recorded)
and 50, on the dev games. Conclusions compared: V2.3 above the null's mean; V2.3 above every draw;
the share of draws at or above V2.3.

    python tools/plan/v23audit/exp2_draws.py OUT.json
"""
import json
import statistics as st
import sys

sys.path[:0] = ['.', 'src']
from lgref.bench import annotation, experiments as ex, final_verdict as fv, metrics  # noqa: E402


def main(out):
    res = {}
    for game in fv.GAMES:
        nodes = ex._nodes(game)
        ids = [n.node_id for n in nodes]
        sheet = annotation.reference(game)
        ours = metrics.score_grouping(ex.grouping_for('lgref_v23', nodes, 0), sheet, ids)['f1']
        draws = [metrics.score_grouping(ex.grouping_for('random_matched_v23', nodes, s), sheet, ids)['f1']
                 for s in range(50)]
        row = {'v23': ours, 'draws': draws}
        for n in (10, 20, 30, 50):
            d = draws[:n]
            row[n] = {'above_mean': ours > st.mean(d), 'above_all': ours > max(d),
                      'share_at_or_above': sum(x >= ours for x in d) / float(n)}
        res[game] = row
        print(game, round(ours, 3), {n: (row[n]['above_mean'], row[n]['above_all'], round(row[n]['share_at_or_above'], 2))
                                     for n in (10, 20, 30, 50)}, flush=True)
    json.dump(res, open(out, 'w'))
    for key in ('above_mean', 'above_all'):
        print(key, {n: sum(res[g][n][key] for g in res) for n in (10, 20, 30, 50)})


if __name__ == '__main__':
    main(sys.argv[1])
