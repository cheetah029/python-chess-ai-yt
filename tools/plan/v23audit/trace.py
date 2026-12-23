"""Trace the lines V2.3 (lgref_v23_c3f12l, the order-free amendment) executes (#648).

    python tools/plan/v23audit/trace.py OUT.json [GAME ...] [--rewrites a,b,...] [--cache DIR]

With --cache, each game's original is traced whole; on the rewrites the consensus counts
(v2.co_assignment, nearly all the time) come from a cache keyed by their exact input, or are computed
untraced. `consensus_gaps.py` then lists every line of the consensus code that no original reached.

Groups each game's original (seed 0) and, with --rewrites, each rewrite of it, under a line tracer
restricted to files under lgref/ and ggp/. Only the method's own work is traced: normalizing the
statements and grouping them. Parsing the file and applying the rewrite (measurement code) are
not. The output maps each file to its sorted executed lines, with the games and rewrites traced.
Resumable: an existing OUT is merged into, and (game, rewrite) pairs already done are skipped.
"""
import dis
import json
import os
import sys
import threading
import time

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path[:0] = [REPO, os.path.join(REPO, 'src')]
ROOTS = tuple(os.path.join(REPO, d) + os.sep for d in ('lgref', 'ggp'))
METHOD = 'lgref_v23_c3f12l'
DEV = ('tictactoe', 'nim', 'corridor', 'breakthrough5', 'othello4', 'dropthree', 'montyhall',
       'homestead', 'breakthrough', 'kriegtictactoe', 'kriegmnk_5_5_4', 'connect_four',
       'dobutsu_shogi', 'drop_shogi_mini', 'light_cycles_3p', 'peg_solitaire', 'race_dice',
       'tricks_mini')

LINES = {}
_LEFT = {}          # code object -> its lines not recorded yet


def _left(code):
    """The lines of `code` that are not recorded yet. A code object with none left can add nothing,
    so it is not traced again: the line set is the same, only faster."""
    left = _LEFT.get(code)
    if left is None:
        left = _LEFT[code] = {ln for _, ln in dis.findlinestarts(code)}
    left -= LINES[code.co_filename]
    return left


def _local(frame, event, arg):
    if event == 'line':
        LINES[frame.f_code.co_filename].add(frame.f_lineno)
    return _local


def _global(frame, event, arg):
    name = frame.f_code.co_filename
    if not name.startswith(ROOTS) or os.sep + 'tests' + os.sep in name:
        return None
    LINES.setdefault(name, set()).add(frame.f_code.co_firstlineno)
    return _local if _left(frame.f_code) else None


def traced(fn, *args, **kw):
    sys.settrace(_global)
    threading.settrace(_global)
    try:
        return fn(*args, **kw)
    finally:
        sys.settrace(None)
        threading.settrace(None)


def main(argv):
    out = argv[0]
    rest = argv[1:]
    rws = []
    if '--rewrites' in rest:
        i = rest.index('--rewrites')
        rws = [r for r in rest[i + 1].split(',') if r]
        rest = rest[:i] + rest[i + 2:]
    cache = None
    if '--cache' in rest:
        i = rest.index('--cache')
        cache = rest[i + 1]
        rest = rest[:i] + rest[i + 2:]
    games = rest or list(DEV)
    from ggp.infix import parse_infix
    from lgref.bench import catalog, rewrites
    from lgref.bench.experiments import grouping_for
    from lgref.identify.clauses import normalize
    from lgref.identify import v2
    real, quick = v2.co_assignment, None
    if cache:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import older_methods

        def untraced(*args, **kw):
            sys.settrace(None)
            try:
                return real(*args, **kw)
            finally:
                sys.settrace(_global)
        os.makedirs(cache, exist_ok=True)
        quick = older_methods.cached(untraced, cache, {'hit': 0, 'miss': 0})
    done = set()
    if os.path.exists(out):
        old = json.load(open(out))
        for f, ls in old['lines'].items():
            LINES.setdefault(os.path.join(REPO, f), set()).update(ls)
        done = {tuple(x) for x in old['done']}
    for game in games:
        forms = parse_infix(open(catalog.game_path(game)).read())
        for rw in ['original'] + rws:
            if (game, rw) in done:
                continue
            t = time.time()
            f2 = forms if rw == 'original' else rewrites.rewrite(rw, forms, seed=0)[0]
            v2.co_assignment = quick if quick and rw != 'original' else real
            nodes = traced(normalize, f2)
            traced(grouping_for, METHOD, nodes, 0)
            done.add((game, rw))
            rec = {'method': METHOD, 'done': sorted(done),
                   'lines': {os.path.relpath(f, REPO): sorted(ls) for f, ls in sorted(LINES.items())}}
            with open(out + '.tmp', 'w') as h:
                json.dump(rec, h)
            os.replace(out + '.tmp', out)
            print('%s %s %.1fs lines=%d' % (game, rw, time.time() - t,
                                            sum(len(v) for v in LINES.values())), flush=True)


if __name__ == '__main__':
    main(sys.argv[1:])
