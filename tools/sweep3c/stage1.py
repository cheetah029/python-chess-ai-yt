"""Stage 1 of the sweep (#645): group the 18 original development
descriptions with 12k under one variant (seed 0, as the verdict's
one-statement count uses). No game is played.

    python tools/sweep3c/stage1.py VARIANT OUT.json      (VARIANT 'base' = 12k)

Writes, per game: a hash of the groups (statement positions), the groups,
the one-statement count the verdict uses, and the seconds taken.
"""
import hashlib
import json
import sys
import time

sys.path[:0] = ['.', 'src']

from tools.sweep3c import variants  # noqa: E402

DEV = ('tictactoe', 'nim', 'corridor', 'breakthrough5', 'othello4', 'dropthree', 'montyhall',
       'homestead', 'breakthrough', 'kriegtictactoe', 'kriegmnk_5_5_4', 'connect_four',
       'dobutsu_shogi', 'drop_shogi_mini', 'light_cycles_3p', 'peg_solitaire', 'race_dice',
       'tricks_mini')
METHOD = 'lgref_v23_c3f12k'


def main(name, out, games=DEV):
    note = 'base' if name == 'base' else variants.apply(variants.get(name))
    from lgref.bench import experiments as ex
    from lgref.bench import final_verdict as fv
    rec = {'variant': name, 'applied': note, 'games': {}}
    for game in games:
        t = time.time()
        nodes = ex._nodes(game)
        pos = {n.node_id: i for i, n in enumerate(nodes)}
        g = ex.grouping_for(METHOD, nodes, 0)
        groups = sorted(sorted(pos[s] for s in grp) for grp in g.groups)
        setup = frozenset((getattr(g, 'info', None) or {}).get('setup') or ())
        rec['games'][game] = {
            'hash': hashlib.sha256(json.dumps(groups).encode()).hexdigest()[:16],
            'groups': groups,
            'singletons': fv.singletons(g.groups, setup),
            'seconds': round(time.time() - t, 1)}
        sys.stdout.write('%s %s %s %.1fs\n' % (name, game, rec['games'][game]['hash'],
                                              rec['games'][game]['seconds']))
        sys.stdout.flush()
    with open(out, 'w') as f:
        json.dump(rec, f)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], tuple(sys.argv[3:]) or DEV)
