"""The full property test on a COMMITTED method: METHOD CLONE OUT.json GAME[,GAME...]. The clone's lgref is
imported first and checked, because invariance_property puts its own repository in front."""
import json
import os
import sys

if __name__ == '__main__':
    method, clone, out, games = sys.argv[1:5]
    clone = os.path.abspath(clone)
    os.chdir(clone)
    sys.path[:0] = [clone, os.path.join(clone, 'src')]
    import lgref.bench.experiments                                      # noqa: F401
    import lgref.bench.methods
    import lgref.identify.v23_order as order
    here = os.path.dirname(os.path.abspath(order.__file__))
    assert here.startswith(clone), here
    assert method in lgref.bench.methods.V2_METHODS
    sys.path.insert(2, '/Users/ag/Code/python-chess-ai-yt/.agents/v23audit/tools/plan/v23audit')
    import invariance_property as ip
    ip.METHOD = method
    rows = ip.run(games=tuple(games.split(',')), trials=10, log=lambda s: print(s, flush=True))
    with open(out, 'w') as f:
        json.dump({'method': method, 'lgref': here, 'runs': order.RUNS, 'share': order.SHARE, 'rows': rows}, f)
    print('PROPERTY %s: %d of %d cases with differences' % (method, sum(1 for r in rows if r['n_changed']), len(rows)))
