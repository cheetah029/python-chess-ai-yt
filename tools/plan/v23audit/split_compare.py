"""The removal check under its two procedures: the ownership split, and deleting the whole group (#648).

    python tools/plan/v23audit/split_compare.py RECORDS_DIR OUT.json

RECORDS_DIR holds the removal records disp_<game>_<method>.json of the 18 development games, whose rows
carry both procedures. For 12k (V2.3 before the order-free amendment) against each older version: wins,
ties and losses in rules, working first, under each procedure, and how many removals leave a working
game. Nothing is played.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path[:0] = [REPO, os.path.join(REPO, 'src')]
A = 'lgref_v23_c3f12k'
OLD = {'V0': 'random_matched', 'V1': 'lgref', 'V2.0': 'lgref_v2', 'V2.1': 'lgref_v21_ra', 'V2.2': 'lgref_v22'}


def main(folder, out):
    from lgref.bench import final_verdict as fv, removal_touching as rt
    sizes = json.load(open(os.path.join(REPO, 'docs/paper-a/runs/reference_sizes_dev.json')))
    fv.A, fv.VERSIONS = A, dict(OLD)
    res = {p: {'against': {n: [0, 0, 0] for n in OLD}, 'working': [0, 0]} for p in ('ownership', 'delete_group')}
    for game in fv.GAMES:
        rec, st = fv.display_record(folder, game), rt.rule_statements(game)
        for p, got in res.items():
            rows = [r for r in rec['rows'] if r['method'] == A and r['procedure'] == p]
            got['working'][0] += sum(bool(rt._valid(r)) for r in rows)
            got['working'][1] += len(rows)
            for name, m in OLD.items():
                d = rt.score(rec, A, m, game, 'working_first', st, procedure=p, sizes=sizes.get(game))
                for i, k in enumerate(('wins', 'ties', 'losses')):
                    got['against'][name][i] += d[k]
    json.dump({'method': A, 'games': list(fv.GAMES), 'procedures': res}, open(out, 'w'), indent=1, sort_keys=True)
    print(json.dumps(res))


if __name__ == '__main__':
    main(*sys.argv[1:3])
