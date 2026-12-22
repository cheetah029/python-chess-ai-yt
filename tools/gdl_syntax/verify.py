"""#637's proof: every dev game in every syntax variant (mechanical and, where present, hand-written) loads
to the official file's statements, and gives the official file's V2.3 grouping.

usage: python tools/gdl_syntax/verify.py OUT_DIR [--groupings lgref_v23_c3f12j[,lgref_v23_c3f12k]] [game ...]"""
import glob
import os
import sys
import time

sys.path[:0] = ['.', 'src', 'tools/gdl_syntax']
import write_dialects  # noqa: E402
from lgref import gdl_syntax as gs  # noqa: E402
from lgref.bench import catalog  # noqa: E402
from lgref.identify.clauses import load  # noqa: E402

HAND = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hand')


def signature(nodes):
    return [(n.index, n.node_id, n.raw) for n in nodes]


def main(argv):
    out = argv[0]
    methods = []
    if '--groupings' in argv:
        i = argv.index('--groupings')
        methods = argv[i + 1].split(',')
        argv = argv[:i] + argv[i + 2:]
    games = argv[1:] or catalog.in_split('dev')
    from lgref.bench import experiments as ex
    failures = 0
    for game in games:
        path = catalog.game_path(game)
        official = load(path)
        write_dialects.main(path, out)
        files = sorted(glob.glob(os.path.join(out, game + '.*.gdl')) +
                       glob.glob(os.path.join(HAND, game + '.*.gdl')))
        want = {m: [sorted(x) for x in ex.grouping_for(m, official, 0).groups] for m in methods}
        for f in files:
            t0 = time.time()
            text = open(f, newline='').read()
            nodes = gs.load(text)
            same = signature(nodes) == signature(official)
            line = '%s %s: dialect %s, %d statements, statements %s' % (
                game, os.path.basename(f), gs.detect(text), len(nodes), 'IDENTICAL' if same else 'DIFFERENT')
            for m in methods:
                got = [sorted(x) for x in ex.grouping_for(m, nodes, 0).groups]
                ok = got == want[m]
                same = same and ok
                line += ', %s grouping %s' % (m, 'IDENTICAL' if ok else 'DIFFERENT')
            failures += not same
            print('%s (%.1fs)' % (line, time.time() - t0))
            sys.stdout.flush()
    print('FAILURES %d' % failures)
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
