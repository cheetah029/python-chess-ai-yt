"""The subject slot's floor (clauses.discover_subject_slots): how many different constants an action's
argument must take in the legal rules to count as naming the subject. V2.3 used 2 up to 5e2a425, where the
runs in runs/sweep_3c/extra/slot_floor were made; since b1c8e1a it uses 4 (v23_order.SUBJECT_FLOOR). (#645, #648)

    python tools/plan/v23audit/slot_floor.py census OUT.json
    python tools/plan/v23audit/slot_floor.py originals OUT.json FLOOR
    python tools/plan/v23audit/slot_floor.py invariance OUT.json FLOOR GAME[,GAME...] [--seeds N] [--rewrites a,b]
    python tools/plan/v23audit/slot_floor.py order OUT.json FLOOR [--random N] [--trials T]

`census` groups nothing: for the 18 development games, as written and under the 17 rewrites, it runs the
steps that read the vocabulary and lists every action whose chosen slot has 2, 3 or 4 constants. Only
there can a floor of 3, 4 or 5 change anything: a larger class passes every floor, and a tie or a class of
one gives no slot at any floor. The other modes run V2.3 with the floor replaced in memory.
"""
import ast
import inspect
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path[:0] = [REPO, os.path.join(REPO, 'src'), HERE]
METHOD = 'lgref_v23_c3f12l'
LINE = 'if best_size < floor or (len(sized) > 1'


def rebuild(edit):
    """Replace clauses.discover_subject_slots by its own source after `edit`; every caller reads the module's."""
    from lgref.identify import clauses
    text = inspect.getsource(clauses.discover_subject_slots)
    if text.count(LINE) != 1:
        raise ValueError('the floor occurs %d times' % text.count(LINE))
    new = edit(text)
    ast.parse(new)
    exec(compile(new, clauses.__file__ + ' (floor)', 'exec'), clauses.__dict__)  # nosec B102: this repository's code


def set_floor(floor):
    from lgref.identify import v23_order
    v23_order.SUBJECT_FLOOR = floor


def rewrite_names():
    from invariance_property import REWRITES_17
    return ['original'] + list(REWRITES_17)


def forms_of(game, rewrite='original'):
    from ggp.infix import parse_infix
    from lgref.bench import catalog, rewrites
    forms = parse_infix(open(catalog.game_path(game), encoding='utf-8').read())
    return forms if rewrite == 'original' else rewrites.rewrite(rewrite, forms, seed=0)[0]


def census(out):
    from invariance_property import DEV
    from lgref.identify import clauses, v23, v23_order as o
    log = []
    clauses.__dict__['_floor_log'] = log
    rebuild(lambda t: t.replace(LINE, '_floor_log.append((name, best_size, len(sized) > 1 and sized[-2][0] == '
                                      'best_size, tuple(sorted(set().union(*(places[p] for p in best))))))\n        '
                                      + LINE))
    rec = {}
    for game in DEV:
        for rw in rewrite_names():
            del log[:]
            nodes = clauses.normalize(forms_of(game, rw))
            ranked = o.ranked_nodes(o.standard_form(o.category_names([n.raw for n in nodes]))[0])
            with o.scope():
                v23.analyse(ranked, v23.RULES_C3F12L, with_twins=True)
            small = sorted({(size, consts) for _n, size, tie, consts in log if not tie and 2 <= size < 5
                            and not consts[0].startswith(('o:', 'f:'))})
            sizes = sorted({size for _n, size, tie, _c in log if not tie and 2 <= size < 5})
            rec['%s|%s' % (game, rw)] = {'sizes': sizes, 'as_written': [list(c) for _s, c in small]}
        print(game, {rw: rec['%s|%s' % (game, rw)]['sizes'] for rw in rewrite_names()
                     if rec['%s|%s' % (game, rw)]['sizes']} or 'none', flush=True)
    json.dump(rec, open(out, 'w'))


def group(forms, seed=0):
    from lgref.bench.experiments import grouping_for
    from lgref.identify.clauses import normalize
    nodes = normalize(forms)
    at = {n.node_id: n.index for n in nodes}
    return sorted(sorted(at[s] for s in g) for g in grouping_for(METHOD, nodes, seed).groups if g)


def main(argv):
    mode, out = argv[0], argv[1]
    if mode == 'census':
        census(out)
        return
    floor = int(argv[2])
    set_floor(floor)
    if mode == 'originals':
        from invariance_property import DEV
        got = {}
        for game in DEV:
            t = time.time()
            got[game] = group(forms_of(game))
            print(floor, game, len(got[game]), '%.0fs' % (time.time() - t), flush=True)
        json.dump({'floor': floor, 'groups': got}, open(out, 'w'))
    elif mode == 'invariance':
        from lgref.bench import experiments
        seeds = argv[argv.index('--seeds') + 1] if '--seeds' in argv else '5'
        names = argv[argv.index('--rewrites') + 1] if '--rewrites' in argv else ','.join(rewrite_names()[1:])
        experiments.main(['invariance', '--split', 'dev', '--games', argv[3], '--methods', METHOD, '--seeds', seeds,
                          '--rewrites', names, '--out', out])
    elif mode == 'order':
        import order_free_check
        order_free_check.main([out] + argv[3:])
    else:
        raise SystemExit('unknown mode ' + mode)


if __name__ == '__main__':
    main(sys.argv[1:])
