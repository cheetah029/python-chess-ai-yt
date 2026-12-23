"""property_variant.py on some of the games (so parts run side by side): VARIANT OUT.json GAME[,GAME...]"""
import json
import sys

sys.path[:0] = ['.', 'src', '/Users/ag/Code/python-chess-ai-yt/.agents/v23audit/tools/plan/v23audit']
from tools.sweep3c import variants  # noqa: E402

if __name__ == '__main__':
    v, out, games = sys.argv[1:4]
    note = variants.apply(variants.get(v))
    import invariance_property as ip
    rows = ip.run(games=tuple(games.split(',')), trials=10, log=lambda s: print(s, flush=True))
    with open(out, 'w') as f:
        json.dump({'variant': v, 'applied': note, 'trials': 10, 'rows': rows}, f)
    print('PROPERTY %s: %d of %d cases with differences' % (v, sum(1 for r in rows if r['n_changed']), len(rows)))
