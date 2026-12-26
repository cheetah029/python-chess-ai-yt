"""Does V2.3 treat a game with rules written twice as the game itself? (#653)

    python tools/plan/v23audit/copies_check.py GAME ...

For each development game, twice: every shared helper written a second time under another name (`rewrites.duplicate`), and
the whole file written twice. Prints whether the groups and the experiments (what is removed, which conditions are relaxed)
are those of the game, once each copy counts as its original.
"""
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path[:0] = [REPO, os.path.join(REPO, 'src')]


def made(forms, source):
    """(groups, experiments) of `forms`, each statement as source(its position)."""
    from lgref.bench import interventions, methods
    from lgref.identify.clauses import normalize
    nodes = normalize(forms)
    at = {n.node_id: source(i) for i, n in enumerate(nodes)}
    grouping = methods.lgref_v23_c3f12l(nodes)
    assert set(at) == {s for g in grouping.groups for s in g}
    return (sorted(sorted({at[s] for s in g}) for g in grouping.groups),
            sorted((sorted({at[s] for s in x.removed}), sorted({at[s] for s in x.relaxed}))
                   for x in interventions.build(nodes, grouping)))


def main(games):
    from ggp.infix import parse_infix
    from lgref.bench import catalog, rewrites
    bad = 0
    for game in games:
        with open(catalog.game_path(game)) as handle:
            forms = parse_infix(handle.read())
        copied, origin = rewrites.duplicate(forms)
        want = made(forms, lambda i: i)
        for what, got in (('helpers twice', made(copied, lambda i: min(origin[i]))),
                          ('file twice', made(forms + forms, lambda i: i % len(forms)))):
            same = [a == b for a, b in zip(got, want)]
            bad += not all(same)
            print('%s, %s: groups %s, %d experiments %s' % (game, what, *('the same' if s else 'DIFFERENT' for s in same[:1]),
                                                            len(want[1]), 'the same' if same[1] else 'DIFFERENT'), flush=True)
    return bad


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
