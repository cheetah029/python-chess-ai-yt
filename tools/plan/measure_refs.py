"""The removal check's reference side on one game, streamed (#627).

The two halves of `v22_display._load_stream_refs`, timed apart: the state
set S written to disk (`full_state_chunks`), then the base behaviour and
each full-coverage reference's changed atoms (`_StreamRefs`). Groups
nothing, so it may be run on any game to measure cost; it prints counts,
seconds and sizes only. Run it under `/usr/bin/time -l` for the peak.

    python -u tools/plan/measure_refs.py GAME DIR [BASE_GAMES VARIANT_GAMES]

The optional counts replace `behaviour.BASE_GAMES` and `VARIANT_GAMES`
for a smaller sample, to measure the cost per state of a behaviour.
"""

import os
import shutil
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from lgref.bench import behaviour, catalog  # noqa: E402
from lgref.bench import v22_display as vd  # noqa: E402


def size_mb(directory):
    return sum(os.path.getsize(os.path.join(directory, f))
               for f in os.listdir(directory)) / 2.0 ** 20


def main(game, directory):
    text = open(catalog.game_path(game)).read()
    shutil.rmtree(directory, ignore_errors=True)
    os.makedirs(directory)
    started = time.time()
    n, how = vd.full_state_chunks(game, text,
                                  os.path.join(directory, 'states.pkl'))
    first = time.time() - started
    print('states {} ({}), {:.1f}s, {:.0f} MB on disk'.format(
        n, how, first, size_mb(directory)), flush=True)
    t0 = time.time()
    refs = vd._StreamRefs(
        game, text, None, directory, progress=lambda m: print(
            '  {} at {:.0f}s'.format(m, time.time() - t0), flush=True))
    second = time.time() - t0
    per = second / (len(refs.changes) + 1)
    print('references {} ({} load), {:.1f}s, {:.0f} MB on disk; '
          'per behaviour {:.1f}s, {:.2f} ms per state'.format(
              len(refs.changes), len(refs.cids), second, size_mb(directory),
              per, 1000.0 * per / max(n, 1)), flush=True)
    shutil.rmtree(directory, ignore_errors=True)


if __name__ == '__main__':
    if len(sys.argv) > 3:
        behaviour.BASE_GAMES = int(sys.argv[3])
        behaviour.VARIANT_GAMES = int(sys.argv[4])
    main(sys.argv[1], sys.argv[2])
