"""The audit's invariance property test (tools/plan/v23audit/invariance_property.py in
.agents/v23audit, PR #649) run on a sweep variant: 18 dev games x 5 transforms (order, conjuncts,
variables, names, all) x TRIALS trials; a case passes when no statement's group-mates change.
    python tools/sweep3c/property_variant.py VARIANT OUT.json [TRIALS]"""
import json
import os
import sys

sys.path[:0] = ['.', 'src', '/Users/ag/Code/python-chess-ai-yt/.agents/v23audit/tools/plan/v23audit']
from tools.sweep3c import variants  # noqa: E402


def main(v, out, trials=10):
    if v.startswith('r32+') and os.path.exists('.out/skip_property_candidates'):
        # coordinator, 2026-12-23: the full property test runs once, on the final combination only
        print('PROPERTY %s: skipped (run once on the final combination)' % v)
        return
    note = 'base' if v == 'base' else variants.apply(variants.get(v))
    import invariance_property as ip
    rows = ip.run(trials=int(trials), log=lambda s: print(s, flush=True))
    bad = [r for r in rows if r['n_changed']]
    json.dump({'variant': v, 'applied': note, 'trials': int(trials), 'rows': rows}, open(out, 'w'))
    print('PROPERTY %s: %d of %d cases with differences' % (v, len(bad), len(rows)))
    by = {}
    for r in bad:
        by.setdefault((r['game'], r['kind']), 0)
        by[(r['game'], r['kind'])] += 1
    print(sorted(by.items()))


if __name__ == '__main__':
    main(*sys.argv[1:])
