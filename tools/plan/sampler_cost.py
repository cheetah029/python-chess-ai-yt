"""What the removal check's new sampler (#627) would visit on one game.

Walks only (no grouping, no behaviour): the base description's
`behaviour.BASE_GAMES` random games to their natural end, then for each
full variant `--variant-games` random games (default
`behaviour.VARIANT_GAMES`) stopped after VARIANT_STOP x L moves. Counts
distinct states (as 128-bit digests, so memory stays small), moves
played and seconds, with a progress line per part. Safe on held-out
games: it measures cost only and prints no rule, state or move.

    python tools/plan/sampler_cost.py monopoly --out OUT.json
"""

import argparse
import json
import os
import resource
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from lgref.bench import behaviour, catalog, probes, wellformed  # noqa: E402
from lgref.bench import v22_display as vd  # noqa: E402


def rss_mb():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 2 ** 20


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument('game')
    parser.add_argument('--base-games', type=int,
                        default=behaviour.BASE_GAMES)
    parser.add_argument('--variant-games', type=int,
                        default=behaviour.VARIANT_GAMES)
    parser.add_argument('--multiplier', type=int, default=vd.VARIANT_STOP)
    parser.add_argument('--longest', type=int, default=None,
                        help='L from an earlier run: skip the base games')
    parser.add_argument('--out', required=True)
    args = parser.parse_args(argv)
    text = open(catalog.game_path(args.game)).read()
    keys, out = set(), {'game': args.game, 'parts': []}
    started = time.time()
    lengths = []

    def base_game(i, end, moves):
        lengths.append((end, moves))
        if (i + 1) % 10 == 0:
            print('base {} games, {} states, {:.0f}s, peak {} MB'.format(
                i + 1, len(keys), time.time() - started, rss_mb()),
                flush=True)

    if args.longest is None:
        wellformed.walk(text, games=args.base_games, seed=0, max_plies=None,
                        keep=False, on_game=base_game,
                        on_state=lambda i, p, s: keys.add(
                            behaviour.successor_key(s)))
        moves = sorted(m for _e, m in lengths)
        longest = moves[-1]
        out.update(base_states=len(keys),
                   base_ends=sorted({e for e, _m in lengths}),
                   base_longest=longest, base_median=moves[len(moves) // 2],
                   base_moves=sum(moves),
                   base_seconds=round(time.time() - started, 1))
        print(json.dumps(out), flush=True)
    else:
        longest = args.longest
    stop = args.multiplier * longest
    for change in probes.load_full_variants(args.game)[1]:
        t0, ends, before = time.time(), [], len(keys)
        wellformed.walk(probes.variant_text(text, change),
                        games=args.variant_games, seed=1,
                        max_plies=stop + 1, keep=False,
                        on_game=lambda i, e, m: ends.append((e, m)),
                        on_state=lambda i, p, s: keys.add(
                            behaviour.successor_key(s)))
        part = {'variant': len(out['parts']), 'games': len(ends),
                'natural': sum(1 for e, _m in ends if e != 'max_plies'),
                'moves': sum(min(m, stop) for _e, m in ends),
                'new_states': len(keys) - before,
                'seconds': round(time.time() - t0, 1)}
        out['parts'].append(part)
        print('variant {variant}: {natural}/{games} natural, {moves} moves, '
              '+{new_states} states, {seconds}s'.format(**part),
              'peak {} MB'.format(rss_mb()), flush=True)
        with open(args.out, 'w') as handle:
            json.dump(out, handle, indent=1)
    out.update(n_states=len(keys), stop=stop,
               seconds=round(time.time() - started, 1), peak_mb=rss_mb())
    with open(args.out, 'w') as handle:
        json.dump(out, handle, indent=1)
    print('total {} states, {:.0f}s, peak {} MB'.format(
        len(keys), time.time() - started, rss_mb()), flush=True)


if __name__ == '__main__':
    main()
