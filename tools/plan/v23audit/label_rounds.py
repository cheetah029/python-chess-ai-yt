"""V2.3's LABEL_ROUNDS (content-label refinement rounds, lgref.identify.v23_order) varied (#648).

    python tools/plan/v23audit/label_rounds.py OUT.json ROUNDS [GAME ...]

ROUNDS is a number, or 'stable': double it from 8 until twice as many rounds separate no more
statements (one round without a new class is not enough: a difference can travel through slots and
constants for several rounds before it reaches a statement). Groups each
development original (seed 0) and records the groups, the number of label classes and the rounds
used. `LABEL_ROUNDS` is bound as the default of `slot_labels`, so the default is replaced, not only
the constant. START_ROUNDS (the start order) is passed explicitly and stays as it is. No game is
played.
"""
import json
import os
import sys
import time

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path[:0] = [REPO, os.path.join(REPO, 'src'), os.path.dirname(os.path.abspath(__file__))]
METHOD = 'lgref_v23_c3f12l'


def set_rounds(rounds):
    """Make `rounds` the label rounds; returns the list the rounds used are logged to."""
    from lgref.identify import v23_order as o
    plain, used = o.slot_labels, []
    default = o.LABEL_ROUNDS

    def labels(nodes, rounds_=None):
        if rounds_ is not None:                 # the start order's own rounds
            return plain(nodes, rounds=rounds_)
        if rounds != 'stable':
            used.append(int(rounds))
            return plain(nodes, rounds=int(rounds))
        k, lab = 8, plain(nodes, rounds=8)
        while True:
            nxt = plain(nodes, rounds=2 * k)
            if len(set(nxt.values())) == len(set(lab.values())):
                used.append(k)
                return lab
            k, lab = 2 * k, nxt

    def slot_labels(nodes, rounds=None):
        return labels(nodes, rounds)
    o.slot_labels = slot_labels
    assert default == plain.__defaults__[0]
    return used


def main(argv):
    from invariance_property import DEV
    out, rounds, games = argv[0], argv[1], argv[2:] or DEV
    used = set_rounds(rounds)
    from lgref.bench import experiments as ex
    from lgref.identify import v23_order as o
    rec = {'method': METHOD, 'rounds': rounds, 'games': {}}
    for game in games:
        t = time.time()
        del used[:]
        nodes = ex._nodes(game)
        g = ex.grouping_for(METHOD, nodes, 0)
        pos = {n.node_id: n.index for n in nodes}
        rec['games'][game] = {
            'groups': sorted(sorted(pos[s] for s in grp) for grp in g.groups if grp),
            'classes': len(set(o.slot_labels(o.ranked_nodes([n.raw for n in nodes])).values())),
            'statements': len(nodes), 'rounds_used': sorted(set(used))}
        print('%s %s rounds=%s classes=%d/%d %.1fs' % (rounds, game, rec['games'][game]['rounds_used'],
              rec['games'][game]['classes'], len(nodes), time.time() - t), flush=True)
        with open(out, 'w') as h:
            json.dump(rec, h)


if __name__ == '__main__':
    main(sys.argv[1:])
