"""Run the lockstep check (#450) at length: the engine and the GDL play
the same games, the GDL evolving its own state, compared at every ply.

    python3 tools/gdl_lockstep.py --games 200 --out runs/lockstep.jsonl
    python3 tools/gdl_lockstep.py --scenarios --seeds 20 --out ...

Every game's result is appended to --out as one JSON line as soon as it
finishes, so a long run can be stopped and resumed (games already in the
file are skipped). Run it through memguard and isolated.sh.
"""

import argparse
import json
import os
import random
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'src'))

from ggp import lockstep  # noqa: E402
from ggp.lockstep_scenarios import scenarios  # noqa: E402

GDL = os.path.join(ROOT, 'docs', 'gdl', 'integrated.gdl')


def _done(path):
    out = set()
    if os.path.exists(path):
        with open(path) as handle:
            for line in handle:
                rec = json.loads(line)
                out.add((rec['scenario'], rec['seed']))
    return out


def run(jobs, out, gdl=GDL, max_plies=None):
    finished = _done(out)
    table = scenarios()
    failures = 0
    for name, seed in jobs:
        if (name, seed) in finished:
            continue
        build = table[name][0]
        engine, ggp, policy = build(gdl, seed)
        started = time.time()
        rec = {'scenario': name, 'seed': seed}
        try:
            winner, seen = lockstep.play_tracked(engine, ggp, policy,
                                                 max_plies=max_plies)
            rec.update(ok=True, winner=winner, loss=engine.loss_reason,
                       seen=seen)
        except lockstep.Disagreement as d:
            failures += 1
            rec.update(ok=False, kind=d.kind, ply=d.ply,
                       detail=repr(d.detail)[:4000])
        rec['seconds'] = round(time.time() - started, 1)
        with open(out, 'a') as handle:
            handle.write(json.dumps(rec, sort_keys=True) + '\n')
        print(json.dumps(rec, sort_keys=True)[:300], flush=True)
    return failures


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--games', type=int, default=0,
                    help='seeded random games from the opening')
    ap.add_argument('--scenarios', action='store_true')
    ap.add_argument('--seeds', type=int, default=5)
    ap.add_argument('--max-plies', type=int, default=None)
    ap.add_argument('--out', required=True)
    args = ap.parse_args(argv)
    jobs = [('opening', s) for s in range(args.games)]
    if args.scenarios:
        jobs += [(name, s) for name in sorted(scenarios())
                 if name != 'opening' for s in range(args.seeds)]
    return 1 if run(jobs, args.out, max_plies=args.max_plies) else 0


if __name__ == '__main__':
    sys.exit(main())
