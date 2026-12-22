"""Do the removal check's verdicts change with the variant stop (#627)?

For one development game and each multiplier m, the removal check's
rows (v22_display.game_rows, streamed) of the V2.3 candidate and every
version it is compared with (final_verdict.A and VERSIONS), and the
touching score (removal_touching.score) of the candidate against each
version, per rule. Prints the state count and the wins/ties/losses per
version for each m, and which rule outcomes differ from the first m.
Development games only (it groups).

    python tools/plan/stop_sensitivity.py light_cycles_3p 1,2,4,8,32 OUT.json
"""

import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from lgref.bench import catalog, final_verdict, removal_touching  # noqa
from lgref.bench import experiments as ex  # noqa: E402
from lgref.bench import v22_display as vd  # noqa: E402


def main(game, multipliers, out):
    if catalog.game(game).split != 'dev':
        raise SystemExit('{} is not a development game'.format(game))
    nodes = ex._nodes(game)
    methods = [final_verdict.A] + list(final_verdict.VERSIONS.values())
    groupings = {m: ex.grouping_for(m, nodes, 0) for m in methods}
    result = {'game': game, 'by_m': {}}
    for m in multipliers:
        vd.VARIANT_STOP = m
        started = time.time()
        rows, setup = vd.game_rows(game, groupings)
        record = {'rows': rows, 'setup': {game: setup}}
        scores = {}
        for label, method in final_verdict.VERSIONS.items():
            for measure in ('touching', 'db'):
                got = removal_touching.score(record, final_verdict.A,
                                             method, game, measure)
                scores['{} {}'.format(label, measure)] = got
        result['by_m'][str(m)] = {
            'n_states': setup['n_states'], 'state_set': setup['state_set'],
            'seconds': round(time.time() - started, 1),
            'scores': scores}
        print('m={}: {} states, {:.0f}s, touching {}'.format(
            m, setup['n_states'], time.time() - started,
            {k: (v['wins'], v['ties'], v['losses'])
             for k, v in scores.items() if k.endswith('touching')}),
            flush=True)
        with open(out, 'w') as handle:
            json.dump(result, handle, indent=1, sort_keys=True)
    first = str(multipliers[0])
    for m in multipliers[1:]:
        for key, got in result['by_m'][str(m)]['scores'].items():
            base = result['by_m'][first]['scores'][key]['rules']
            changed = sorted(r for r, o in got['rules'].items()
                             if base.get(r) != o)
            print('m={} vs m={} {}: {} rule outcomes differ {}'.format(
                m, first, key, len(changed), changed), flush=True)


if __name__ == '__main__':
    main(sys.argv[1], [int(x) for x in sys.argv[2].split(',')], sys.argv[3])
