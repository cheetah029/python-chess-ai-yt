"""#636: the removal check's rows with the engine's program cache bounded
(8, the default, and 1) against an unbounded cache, on dev games.

For each game, v22_display.game_rows (streamed, no row cache) of the
V2.3 candidate's and V2.2's displayed-group removals, three times:
_PROGRAM_CACHE = 10**6 (never evicts, the old behaviour), 8 and 1. The
rows must be byte-identical as sorted JSON. Development games only.

    python -u tools/codecheck/engine_cache_rows.py othello4 OUT.json
"""

import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from lgref.bench import catalog  # noqa: E402
from lgref.bench import experiments as ex  # noqa: E402
from lgref.bench import v22_display as vd  # noqa: E402
import ggp.game as gg  # noqa: E402  (src/ is on the path after lgref)

METHODS = ('lgref_v23_c3f12i', 'lgref_v22')


def main(games, out):
    result = {}
    for game in games:
        if catalog.game(game).split != 'dev':
            raise SystemExit('{} is not a development game'.format(game))
        nodes = ex._nodes(game)
        groupings = {m: ex.grouping_for(m, nodes, 0) for m in METHODS}
        got = {}
        for size in (10 ** 6, 8, 1):
            gg._PROGRAM_CACHE = size
            gg._PROGRAMS.clear()
            started = time.time()
            rows, setup = vd.game_rows(game, groupings)
            got[size] = (json.dumps(rows, sort_keys=True, default=list),
                         round(time.time() - started, 1),
                         len(gg._PROGRAMS))
        same = got[8][0] == got[10 ** 6][0] == got[1][0]
        result[game] = {'rows': len(json.loads(got[1][0])),
                        'identical': same,
                        'seconds': {str(k): v[1] for k, v in got.items()},
                        'programs_left': {str(k): v[2]
                                          for k, v in got.items()}}
        print(game, result[game], flush=True)
        with open(out, 'w') as handle:
            json.dump(result, handle, indent=1, sort_keys=True)
    return 0 if all(r['identical'] for r in result.values()) else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1].split(','), sys.argv[2]))
