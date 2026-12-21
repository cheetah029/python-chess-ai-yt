"""Streamed removal check against the in-memory one (#627), same states.

For each game: the state set (`v22_display.full_state_set`, the sampler
in force), the reference side both ways (`_Refs` in memory,
`_StreamRefs` on disk in chunks of `--chunk` states), and up to `--jobs`
displayed-group removals of each method and procedure evaluated both
ways. Prints one line per game; exits 1 on any difference. Development
games only (it groups).

    python tools/codecheck/stream_equality.py --games nim,race_dice \
        --chunk 997 --out OUT.json
"""

import argparse
import json
import os
import shutil
import sys
import tempfile
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from lgref.bench import catalog  # noqa: E402
from lgref.bench import experiments as ex  # noqa: E402
from lgref.bench import v22_display as vd  # noqa: E402


def as_json(row):
    return json.loads(json.dumps(row, default=list, sort_keys=True))


def jobs_of(game, methods, limit):
    nodes = ex._nodes(game)
    out = []
    for method in methods:
        grouping = ex.grouping_for(method, nodes, 0)
        for procedure in vd.PROCEDURES:
            got = [(k, item) for k, item, _e in vd.display_interventions(
                nodes, grouping, procedure) if item is not None]
            for k, item in got[:limit]:
                touched = {int(n.split('#')[1]) for n in item.removed}
                touched |= {int(n.split('#')[1]) for n in item.relaxed}
                out.append((game, method, procedure, k, item.text, touched,
                            item.empty,
                            sum(len(p) for p in item.relaxed.values()),
                            len(item.protected), None))
    return out


def check(game, methods, limit, chunk):
    if catalog.game(game).split != 'dev':
        raise SystemExit('{} is not a development game'.format(game))
    base_text = open(catalog.game_path(game)).read()
    started = time.time()
    states, how = vd.full_state_set(game, base_text)
    t_states = time.time() - started
    old = vd._Refs(game, base_text, states)
    t_old = time.time() - started - t_states
    directory = tempfile.mkdtemp(prefix='stream_eq_')
    try:
        new = vd._StreamRefs(game, base_text, states, directory, chunk)
        t_new = time.time() - started - t_states - t_old
        # the reference side itself: owners and changed atoms
        same_refs = (
            set(new.cids) == set(old.owners)
            and new.n_states == len(states)
            and new.touched == old.touched
            and new.base_roles == old.base.roles)
        merged = {cid: set() for cid in new.cids}
        for _s, _st, _b, crs in new.parts():
            for cid, cr in crs.items():
                merged[cid] |= cr
        same_refs = same_refs and all(
            merged[cid] == old.owners[cid] for cid in new.cids)
        jobs = jobs_of(game, methods, limit)
        diffs, t_eval_old, t_eval_new = [], 0.0, 0.0
        for job in jobs:
            t0 = time.time()
            a = vd.evaluate(old, job)
            t1 = time.time()
            b = vd.evaluate(new, job)
            t2 = time.time()
            t_eval_old += t1 - t0
            t_eval_new += t2 - t1
            if as_json(a) != as_json(b):
                diffs.append({'job': job[:4], 'old': as_json(a),
                              'new': as_json(b)})
    finally:
        shutil.rmtree(directory, ignore_errors=True)
    return {'game': game, 'how': how, 'n_states': len(states),
            'chunk': chunk, 'n_jobs': len(jobs), 'same_refs': same_refs,
            'n_diffs': len(diffs), 'diffs': diffs[:3],
            'seconds': {'states': round(t_states, 1),
                        'refs_old': round(t_old, 1),
                        'refs_new': round(t_new, 1),
                        'eval_old': round(t_eval_old, 1),
                        'eval_new': round(t_eval_new, 1)}}


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument('--games', required=True)
    parser.add_argument('--methods', default='lgref_v21_ra,lgref_v22')
    parser.add_argument('--jobs', type=int, default=4,
                        help='removals per method and procedure')
    parser.add_argument('--chunk', type=int, default=997)
    parser.add_argument('--out', required=True)
    args = parser.parse_args(argv)
    rows, bad = [], 0
    for game in args.games.split(','):
        row = check(game, args.methods.split(','), args.jobs, args.chunk)
        rows.append(row)
        bad += row['n_diffs'] + (not row['same_refs'])
        print('{game}: {n_states} states, {n_jobs} removals, refs same '
              '{same_refs}, {n_diffs} differing rows, {seconds}'.format(
                  **row), flush=True)
        with open(args.out, 'w') as handle:
            json.dump(rows, handle, indent=1, sort_keys=True, default=list)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
