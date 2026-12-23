"""Compare stage-1R hashes of variants with 12k's: cells (game:rewrite) that differ."""
import json, sys
b = json.load(open('.out/r1_base.json'))['hashes']
for v in sys.argv[1:]:
    h = json.load(open('.out/r1_%s.json' % v))['hashes']
    d = sorted(k for k in b if h[k] != b[k])
    games = sorted({k.split(':')[0] for k in d})
    print('%-24s differ %d cells in %d games: %s' % (v, len(d), len(games), ' '.join(d[:12]) + (' ...' if len(d) > 12 else '')))
