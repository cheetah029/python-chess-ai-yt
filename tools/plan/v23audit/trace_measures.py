"""Trace the lines the MEASURES run (#648 phase 2): every stage of a V2.3 stream on one small dev game,
in this process (workers=1), plus the official scorer on dev records, the blind-review packet builder
and the merge-down of equal count.

    python tools/plan/v23audit/trace_measures.py OUT.json WORK_DIR [GAME]

Only lgref/bench and lgref/identify lines run while a MEASURE runs are recorded; the grouping methods
themselves are audited by the V2.3 registry.
"""
import json
import os
import runpy
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import trace as tr  # noqa: E402

REPO = tr.REPO
tr.ROOTS = (os.path.join(REPO, 'lgref') + os.sep,)   # the game engine (ggp) is not a measure
F12K = '/Users/ag/Code/python-chess-ai-yt/.agents/final12k/out'


#: those records were made before #638 and carry no reference sizes; none of the three games has changed since
SIZES = os.path.join(REPO, 'docs', 'paper-a', 'runs', 'reference_sizes_dev.json')


def module(name, argv):
    old = sys.argv
    sys.argv = [name] + argv
    try:
        runpy.run_module(name, run_name='__main__', alter_sys=True)     # equal_count looks itself up by name
    except SystemExit as e:
        if e.code not in (0, None):
            raise
    finally:
        sys.argv = old


def main(out, work, game='tictactoe'):
    os.makedirs(work, exist_ok=True)
    cache = os.path.join(work, 'cache')
    methods = 'lgref_v23_c3f12k,lgref'
    steps = [
        ('removal', 'lgref.bench.v22_display', ['run', '--split', 'dev', '--games', game, '--methods', methods,
                                                '--cache', cache, '--out', os.path.join(work, 'disp.json')]),
        ('equal_count', 'lgref.bench.equal_count', ['--game', game, '--methods', methods, '--focus',
                                                    'lgref_v23_c3f12k', '--cache', cache,
                                                    '--out', os.path.join(work, 'egc.json')]),
        ('experiment1', 'lgref.bench.experiments', ['interventions', '--split', 'dev', '--games', game,
                                                    '--methods', 'lgref_v23_c3f12k', '--dedupe', '--workers', '1',
                                                    '--out', os.path.join(work, 'exp1.json')]),
        ('invariance', 'lgref.bench.experiments', ['invariance', '--split', 'dev', '--games', game, '--methods',
                                                   methods, '--seeds', '2', '--rewrites', 'reorder,scramble',
                                                   '--out', os.path.join(work, 'inv.json')]),
        ('experiment2', 'lgref.bench.experiments', ['groupings', '--split', 'dev', '--games', game, '--methods',
                                                    'lgref_v23_c3f12k,random_matched_v23', '--seeds', '3',
                                                    '--out', os.path.join(work, 'exp2.json')]),
        ('snapshot', 'lgref.bench.v23_snapshot', ['--split', 'dev', '--games', game,
                                                  '--out', os.path.join(work, 'snap.json')]),
        ('scorer', 'lgref.bench.final_verdict', ['--split', 'dev', F12K, os.path.join(work, 'result'),
                                                 'tictactoe,nim,montyhall', '--sizes', SIZES, '--unchecked']),      # old records
    ]
    done, failed = [], False
    for label, name, argv in steps:
        t = time.time()
        try:
            tr.traced(module, name, argv)
            status = 'ok'
        except Exception as e:  # a step that cannot run here is reported, not hidden
            status = 'failed: %r' % (e,)
        done.append((label, status, round(time.time() - t, 1)))
        failed = failed or status != 'ok'
        print(label, status, '%.1fs' % (time.time() - t), flush=True)
    # the blind-review packet builder on two real groupings

    def review():
        from lgref.bench import v2_review, experiments as ex
        nodes = ex._nodes(game)
        a = ex.grouping_for('lgref_v23_c3f12k', nodes, 0)
        b = ex.grouping_for('lgref', nodes, 0)
        v2_review.section(v2_review.canon(a), v2_review.canon(b), v2_review._side_seed('audit', game) % 2 == 0)

    def record_check():
        """The scorer's check of its records, on the ones just made. It finds something: they are cut short on purpose."""
        import shutil
        from lgref.bench import run_check, experiments as ex, final_verdict as fv
        ours, theirs = methods.split(',')
        for name, stems in (('disp', ['disp_%s_%s' % (game, m) for m in (ours, theirs)]), ('egc', ['egc_' + game]),
                            ('exp1', ['exp1_%s_%s' % (game, ours)]), ('inv', ['inv_' + game])):
            for stem in stems:
                shutil.copy(os.path.join(work, name + '.json'), os.path.join(work, stem + '.json'))
        nodes = ex._nodes(game)
        found = run_check.problems(work, game, ours, (theirs,), (theirs,), {m: ex.grouping_for(m, nodes, 0) for m in (ours, theirs)},
                                   nodes, [n for names in fv.FAMILIES.values() for n in names], (ours,))
        if not any('scores are missing' in x for x in found):
            raise ValueError('the record check did not see that the rewording record is cut short: %r' % (found,))
    for label, step in (('review', review), ('record check', record_check)):
        try:
            tr.traced(step)
            done.append((label, 'ok', 0))
        except Exception as e:
            done.append((label, 'failed: %r' % (e,), 0))
            failed = True
        print(*done[-1], flush=True)
    lines = {os.path.relpath(f, REPO): sorted(ls) for f, ls in tr.LINES.items()
             if '/lgref/bench/' in f or '/lgref/identify/' in f}
    json.dump({'game': game, 'steps': done, 'lines': lines}, open(out, 'w'), indent=0)
    if failed:
        sys.exit('a stage failed: the trace is incomplete')


if __name__ == '__main__':
    main(*sys.argv[1:4])
