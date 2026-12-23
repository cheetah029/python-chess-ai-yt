"""Property test on one game and transform for a variant (bisecting a failure).
    python tools/sweep3c/prop_quick.py VARIANT GAME KIND [TRIALS]"""
import sys
sys.path[:0] = ['.', 'src', '/Users/ag/Code/python-chess-ai-yt/.agents/v23audit/tools/plan/v23audit']
from tools.sweep3c import variants  # noqa: E402
v, game, kind = sys.argv[1:4]
trials = int(sys.argv[4]) if len(sys.argv) > 4 else 10
if v != 'base':
    variants.apply(variants.get(v))
import invariance_property as ip  # noqa: E402
rows = ip.run(games=(game,), kinds=(kind,), trials=trials, log=lambda s: None)
print(v, game, kind, 'failing trials', sum(1 for r in rows if r['n_changed']), 'of', len(rows),
      [r['n_changed'] for r in rows])
