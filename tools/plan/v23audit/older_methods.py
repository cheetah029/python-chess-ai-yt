"""Are V2.3's older versions unchanged by the shared code's edits? (#653, #648)

    python older_methods.py run  TREE OUT.json CACHE_DIR [--games a,b] [--seeds N]
    python older_methods.py plain TREE OUT.json [--games a,b]
    python older_methods.py compare OLD.json NEW.json

`run` groups every development game, as written and under the 17 rewrites, with the six older
methods at seeds 0..N-1, using the code in TREE, and records a hash of the groups per case.
The consensus runs take nearly all the time, so `v2.co_assignment` is cached on disk under a hash
of everything it reads: every field of every statement node in order, the seed, runs and weights.
A cached count is reused by another method, or by the other tree, only for an identical input.
That is sound only if both trees' co_assignment, graph.py and cluster.py do the same: the two files
are identical by git diff, and `plain` checks co_assignment itself, uncached, in each tree.
"""
import hashlib
import json
import os
import pickle  # nosec B403: this tool's own cache files
import sys
import time

METHODS = ('lgref', 'lgref_v2', 'lgref_v21_ra', 'lgref_v22', 'lgref_v23_c3f', 'lgref_v23_c3f12k')
DEV = ('tictactoe', 'nim', 'corridor', 'montyhall', 'dropthree', 'kriegtictactoe', 'light_cycles_3p',
       'breakthrough', 'tricks_mini', 'othello4', 'breakthrough5', 'kriegmnk_5_5_4', 'connect_four',
       'peg_solitaire', 'dobutsu_shogi', 'drop_shogi_mini', 'race_dice', 'homestead')


def _stable(x):
    """A text of `x` that does not depend on set or dict order."""
    if isinstance(x, dict):
        return '{%s}' % ','.join(sorted(_stable(k) + ':' + _stable(v) for k, v in x.items()))
    if isinstance(x, (set, frozenset)):
        return '<%s>' % ','.join(sorted(_stable(v) for v in x))
    if isinstance(x, (list, tuple)):
        return '[%s]' % ','.join(_stable(v) for v in x)
    return repr(x)


def node_text(n):
    fields = {}
    for cls in type(n).__mro__:
        for s in getattr(cls, '__slots__', ()):
            if s not in ('_context', '__dict__', '__weakref__') and hasattr(n, s):
                fields[s] = getattr(n, s)
    fields.update({k: v for k, v in getattr(n, '__dict__', {}).items() if k != '_context'})
    return n.node_id + '|' + _stable(fields)


def cached(real, folder, count):
    def co_assignment(nodes, seed=0, runs=None, weights=None):
        text = '\n'.join(node_text(n) for n in nodes)
        key = hashlib.sha256(('%s|%s|%s|%s' % (text, seed, runs, _stable(weights))).encode('utf-8')).hexdigest()
        path = os.path.join(folder, key[:40] + '.pkl')
        if os.path.exists(path):
            count['hit'] += 1
            with open(path, 'rb') as h:
                return pickle.load(h)  # nosec B301: written below by this tool
        count['miss'] += 1
        got = real(nodes, seed=seed, weights=weights) if runs is None else real(nodes, seed=seed, runs=runs,
                                                                                weights=weights)
        with open(path + '.tmp%d' % os.getpid(), 'wb') as h:
            pickle.dump(got, h)
        os.replace(path + '.tmp%d' % os.getpid(), path)
        return got
    return co_assignment


def _text(t):
    return hashlib.sha256(json.dumps(t).encode('utf-8')).hexdigest()[:16]


def _games(argv):
    return argv[argv.index('--games') + 1].split(',') if '--games' in argv else DEV


def run(tree, out, folder, games, seeds):
    sys.path[:0] = [tree, os.path.join(tree, 'src')]
    from ggp.infix import parse_infix
    from lgref.bench import catalog, rewrites
    from lgref.bench.experiments import grouping_for
    from lgref.identify import clauses, v2
    assert v2.__file__.startswith(os.path.abspath(tree)), v2.__file__
    os.makedirs(folder, exist_ok=True)
    count = {'hit': 0, 'miss': 0}
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import reach
    ties = reach.install()
    v2.co_assignment = cached(v2.co_assignment, folder, count)
    names = ['original'] + sorted(rewrites.REWRITES) + sorted(set(rewrites.REPRESENTATION_REWRITES)
                                                              - set(rewrites.REWRITES))
    cells = json.load(open(out))['cells'] if os.path.exists(out) else {}
    for game in games:
        t = time.time()
        forms = parse_infix(open(catalog.game_path(game), encoding='utf-8').read())
        for rw in names:
            if '%s|%s|%s|%d' % (METHODS[-1], game, rw, seeds - 1) in cells:
                continue
            new = forms if rw == 'original' else rewrites.rewrite(rw, forms, seed=0)[0]
            for method in METHODS:
                for seed in range(seeds):
                    nodes = clauses.normalize(new)
                    at = {n.node_id: n.index for n in nodes}
                    g = grouping_for(method, nodes, seed)
                    cells['%s|%s|%s|%d' % (method, game, rw, seed)] = _text(
                        [sorted(sorted(at[s] for s in x) for x in g.groups), sorted(at[s] for s in g.unclustered())])
            with open(out + '.tmp', 'w') as h:
                json.dump({'tree': tree, 'cells': cells}, h)
            os.replace(out + '.tmp', out)
        print('%s cells=%d cache %s definition ties %s %.0fs' % (game, len(cells), count, ties, time.time() - t),
              flush=True)


def plain(tree, out, games):
    sys.path[:0] = [tree, os.path.join(tree, 'src')]
    from ggp.infix import parse_infix
    from lgref.bench import catalog
    from lgref.identify import clauses, v2
    cells = {}
    for game in games:
        nodes = clauses.normalize(parse_infix(open(catalog.game_path(game), encoding='utf-8').read()))
        for seed in (0, 1):
            got = v2.co_assignment(nodes, seed=seed)
            cells['%s|%d' % (game, seed)] = _text(sorted((sorted(k), v) for k, v in got.items()))
        print(game, flush=True)
    json.dump({'tree': tree, 'cells': cells}, open(out, 'w'))


def main(argv):
    if argv[0] == 'compare':
        a, b = (json.load(open(p))['cells'] for p in argv[1:3])
        diff = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
        print('%d and %d cases; %d differ: %s' % (len(a), len(b), len(diff), diff[:20]))
        return 1 if diff else 0
    if argv[0] == 'plain':
        plain(os.path.abspath(argv[1]), argv[2], _games(argv))
    else:
        seeds = int(argv[argv.index('--seeds') + 1]) if '--seeds' in argv else 5
        run(os.path.abspath(argv[1]), argv[2], argv[3], _games(argv), seeds)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
