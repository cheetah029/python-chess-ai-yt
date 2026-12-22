"""The measurement stages of V2.3's test and held-out runs, game by game
(v23-heldout-and-test-run-plan.md, sections 1 and 7).

The run's shell drivers (copies of the dev final run's `tools/plan/*.sh`,
adapted as the plan's section 7 says) take each game's stages from here,
so which game skips what is decided in one place and tested:

- a game in `v22_display.NO_REMOVAL_GAMES` (Monopoly, #644) has no removal
  stage, and so no #551 equal-count stage (built from the removal rows) and
  no validity (measured inside the removal rows);
- Experiment 1 runs only on the split's games with targeted variants
  (`final_verdict.exp1_games`; none on the held-out games);
- every game has invariance, Experiment 2 and the snapshot. The pair check
  and the one-statement groups are read from the groupings when scoring.
- invariance runs V2.3 and the versions it is compared with
  (`invariance_methods`): frozen V2.2 and C3F, and on a game with no removal
  check also V0, V1, V2.0 and V2.1 (user decision 2026-12-22,
  `final_verdict.inv_versions`).

    python -m lgref.bench.run_stages --split heldout

prints one line per game: the game, then its stages in order, the
invariance stage as `invariance:<method,method,...>`.
"""

import argparse
import sys

#: Every stage, in the order a stream runs them (V2.2's test run's order,
#: with the dev final run's #551 after the removal check).
STAGES = ('removal', 'equal_count', 'experiment1', 'invariance',
          'experiment2', 'snapshot')

#: What each stage runs (for the drivers; the plan gives the options).
RUNNERS = {
    'removal': 'lgref.bench.v22_display run (removal rows, validity included)',
    'equal_count': 'lgref.bench.equal_count (#551, K1 and K2)',
    'experiment1': 'lgref.bench.experiments interventions (targeted changes)',
    'invariance': 'lgref.bench.experiments invariance (17 rewrites, 5 seeds)',
    'experiment2': 'lgref.bench.experiments groupings (BCubed, 30 null draws)',
    'snapshot': 'lgref.bench.v23_snapshot',
}

#: The stages that need the game's removal records.
NEEDS_REMOVAL = ('removal', 'equal_count')


def stages(game, split):
    """The stages of `game` in a `split` run ('test' or 'heldout'), in order."""
    from lgref.bench import final_verdict, v22_display
    if split not in ('test', 'heldout'):
        raise ValueError('stages are for the test and held-out runs, not %r' % split)
    out = list(STAGES)
    if game in v22_display.NO_REMOVAL_GAMES:
        out = [s for s in out if s not in NEEDS_REMOVAL]
    if game not in final_verdict.exp1_games(split):
        out.remove('experiment1')
    return out


def invariance_methods(game, split):
    """The methods of `game`'s invariance stage: V2.3 first, then the versions it is compared with."""
    from lgref.bench import final_verdict as fv
    a, versions, inv, _x, _g, _e = fv.configure(split)
    saved = fv.VERSIONS, fv.INV_VERSIONS
    fv.VERSIONS, fv.INV_VERSIONS = versions, inv
    try:
        names = fv.inv_versions(game)
    finally:
        fv.VERSIONS, fv.INV_VERSIONS = saved
    return [a] + [versions[n] for n in names]


def plan(split):
    """{game: stages} for every game of the split, in the catalog's order."""
    from lgref.bench import catalog
    return {g: stages(g, split) for g in catalog.in_split(split)}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('--split', required=True, choices=('test', 'heldout'))
    args = p.parse_args(argv)
    for game, st in plan(args.split).items():
        words = ['invariance:' + ','.join(invariance_methods(game, args.split)) if s_ == 'invariance' else s_
                 for s_ in st]
        sys.stdout.write('%s %s\n' % (game, ' '.join(words)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
