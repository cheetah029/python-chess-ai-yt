"""The evidence for the removal check's variant stop (#627).

For each game whose reachable states exceed `behaviour.EXHAUSTIVE_LIMIT`,
the removal check's state set is built from random games
(`v22_display.full_state_set`): `behaviour.BASE_GAMES` games of the base
description (seed 0), played to their natural end, and
`behaviour.VARIANT_GAMES` games (seed 1) of each full-coverage removal,
which may never end and so stop after m x L moves, L being the longest
base game. This survey plays each variant game once, up to the largest
multiplier, and derives every smaller one from the same games: a walk
stopped earlier visits exactly a prefix of each game.

For each multiplier it reports the share of variant games that end
naturally (terminal or stuck) within m x L moves, and the size of the
state set. It groups nothing, so it is safe on any game; run it on
development games only (the choice of m is made on them).

    python -m lgref.bench.variant_stop --games race_dice --out OUT.json
"""

import argparse
import json
import sys
import time

from lgref.bench import behaviour, catalog, probes, wellformed

MULTIPLIERS = (1, 2, 4, 8, 32)

#: A base game longer than this is reported as not ending, not waited for.
BASE_SAFETY = 1000000


def _key(state):
    return behaviour.successor_key(state)


def survey(game, multipliers=MULTIPLIERS, progress=print):
    """The survey row of one game (see the module's docstring)."""
    with open(catalog.game_path(game)) as handle:
        base_text = handle.read()
    row = {'game': game}
    started = time.time()
    found, mode = wellformed.walk(base_text, exhaustive=True,
                                  limit=behaviour.EXHAUSTIVE_LIMIT)
    row['exhaustive'] = mode == 'exhaustive'
    if row['exhaustive']:
        row['n_reachable'] = len(found)
        return row
    _meta, changes = probes.load_full_variants(game)
    probe_keys = {_key(frozenset(probes._state(p['state'])))
                  for c in changes for p in c.probes}

    base_keys, base_ends = set(), []
    wellformed.walk(base_text, games=behaviour.BASE_GAMES, seed=0,
                    max_plies=BASE_SAFETY, keep=False,
                    on_game=lambda i, end, moves: base_ends.append(
                        (end, moves)),
                    on_state=lambda i, ply, s: base_keys.add(_key(s)))
    longest = max(moves for _e, moves in base_ends)
    row.update(base_seconds=round(time.time() - started, 1),
               base_ends=sorted({e for e, _m in base_ends}),
               base_longest=longest,
               base_median=sorted(m for _e, m in base_ends)[
                   len(base_ends) // 2],
               n_base_states=len(base_keys))
    # the old sampler: every walk stopped after 200 visited states
    old_base = set()
    wellformed.walk(base_text, games=behaviour.BASE_GAMES, seed=0,
                    keep=False,
                    on_state=lambda i, ply, s: old_base.add(_key(s)))
    old_keys = set(old_base) | probe_keys
    row['old_base_reaching_200'] = sum(1 for _e, m in base_ends if m >= 200)

    # play at least the old sampler's 200 plies, so its S is complete
    # even where the largest stop is shorter (light_cycles_3p: 32 x 6)
    top = max(max(multipliers) * longest, 199)
    first_ply = {}                    # digest -> earliest ply, all variants
    ends = {m: [0, 0] for m in multipliers}   # m -> [natural, games]
    variants = []
    for change in changes:
        text = probes.variant_text(base_text, change)
        t0 = time.time()
        game_ends = []

        def seen(i, ply, s, _f=first_ply):
            k = _key(s)
            if ply < _f.get(k, ply + 1):
                _f[k] = ply
            if ply < 200:
                old_keys.add(k)

        wellformed.walk(text, games=behaviour.VARIANT_GAMES, seed=1,
                        max_plies=top + 1, keep=False,
                        on_game=lambda i, end, moves: game_ends.append(
                            (end, moves)),
                        on_state=seen)
        natural = [moves for end, moves in game_ends if end != 'max_plies']
        info = {'change': change.id, 'seconds': round(time.time() - t0, 1),
                'natural': len(natural), 'games': len(game_ends),
                'longest_natural': max(natural) if natural else None}
        for m in multipliers:
            n = sum(1 for x in natural if x <= m * longest)
            info['natural_by_{}'.format(m)] = n
            ends[m][0] += n
            ends[m][1] += len(game_ends)
        variants.append(info)
        progress('{} {}: {}/{} natural, longest {}, {:.0f}s'.format(
            game, change.id, len(natural), len(game_ends),
            info['longest_natural'], info['seconds']), flush=True)
    base_all = base_keys | probe_keys
    row['variants'] = variants
    row['n_old_states'] = len(old_keys)
    row['by_multiplier'] = {}
    for m in multipliers:
        extra = {k for k, p in first_ply.items() if p <= m * longest}
        row['by_multiplier'][str(m)] = {
            'stop': m * longest,
            'natural_share': ends[m][0] / float(ends[m][1]) if ends[m][1]
            else None,
            'natural_games': ends[m][0], 'variant_games': ends[m][1],
            'n_states': len(base_all | extra),
            'added_by_variants': len(extra - base_all)}
    row['seconds'] = round(time.time() - started, 1)
    return row


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--games', default='')
    parser.add_argument('--out', required=True)
    args = parser.parse_args(argv)
    games = args.games.split(',') if args.games else catalog.in_split('dev')
    for game in games:
        if catalog.game(game).split != 'dev':
            raise SystemExit('{} is not a development game'.format(game))
    rows = []
    for game in games:
        row = survey(game)
        rows.append(row)
        print('{}: {}'.format(game, json.dumps(
            {k: v for k, v in row.items() if k != 'variants'})), flush=True)
        with open(args.out, 'w') as handle:
            json.dump(rows, handle, indent=1, sort_keys=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
