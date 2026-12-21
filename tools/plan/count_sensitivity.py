"""Do the removal check's verdicts move with the number of random games (#631)?

For one development game and each (base games, variant games) setting,
the removal check's rows (v22_display.game_rows, streamed, no cache) of
the V2.3 candidate and every version it is compared with
(final_verdict.A and VERSIONS), and the touching and D(b) scores
(removal_touching.score) of the candidate against each version, per
rule. The first setting is the reference; every other setting reports
its wins/ties/losses and the rules whose outcome differs from it.
Fewer games are a prefix of the same seeded games (game index 0 to
n-1), and L is the longest of the base games kept. Development games
only (it groups).

    python tools/plan/count_sensitivity.py race_dice 200:50,100:25 OUT.json
"""

import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from lgref.bench import behaviour, catalog, final_verdict  # noqa: E402
from lgref.bench import removal_touching  # noqa: E402
from lgref.bench import experiments as ex  # noqa: E402
from lgref.bench import v22_display as vd  # noqa: E402

MEASURES = ('touching', 'db')


def scores_of(rows, setup, game):
    record = {'rows': rows, 'setup': {game: setup}}
    out = {}
    for label, method in final_verdict.VERSIONS.items():
        for measure in MEASURES:
            got = removal_touching.score(record, final_verdict.A, method,
                                         game, measure)
            out['{} {}'.format(label, measure)] = got
    return out


def main(game, settings, out):
    if catalog.game(game).split != 'dev':
        raise SystemExit('{} is not a development game'.format(game))
    nodes = ex._nodes(game)
    methods = [final_verdict.A] + list(final_verdict.VERSIONS.values())
    groupings = {m: ex.grouping_for(m, nodes, 0) for m in methods}
    result = {'game': game, 'settings': {}}
    if os.path.exists(out):
        with open(out) as handle:
            result = json.load(handle)
    for base_games, variant_games in settings:
        key = '{}:{}'.format(base_games, variant_games)
        if key in result['settings']:
            continue
        behaviour.BASE_GAMES = base_games
        behaviour.VARIANT_GAMES = variant_games
        started = time.time()
        rows, setup = vd.game_rows(game, groupings)
        result['settings'][key] = {
            'n_states': setup['n_states'], 'state_set': setup['state_set'],
            'seconds': round(time.time() - started, 1),
            'reference_seconds': setup['reference_seconds'],
            'removals': setup['removals_evaluated'],
            'scores': scores_of(rows, setup, game)}
        got = result['settings'][key]
        print('{} {}: {} states, {:.0f}s, touching {} db {}'.format(
            game, key, got['n_states'], got['seconds'],
            {k.split()[0]: (v['wins'], v['ties'], v['losses'])
             for k, v in got['scores'].items() if k.endswith('touching')},
            {k.split()[0]: (v['wins'], v['ties'], v['losses'])
             for k, v in got['scores'].items() if k.endswith('db')}),
            flush=True)
        with open(out, 'w') as handle:
            json.dump(result, handle, indent=1, sort_keys=True)
    first = '{}:{}'.format(*settings[0])
    for key, got in result['settings'].items():
        if key == first:
            continue
        for name, score in got['scores'].items():
            base = result['settings'][first]['scores'][name]['rules']
            changed = sorted(r for r, o in score['rules'].items()
                             if base.get(r) != o)
            if changed:
                print('{} {} vs {} {}: rules differ {}'.format(
                    game, key, first, name, changed), flush=True)
    print('{} done'.format(game), flush=True)


if __name__ == '__main__':
    main(sys.argv[1], [tuple(int(x) for x in s.split(':'))
                       for s in sys.argv[2].split(',')], sys.argv[3])
