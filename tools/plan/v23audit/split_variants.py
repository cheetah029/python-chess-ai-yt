"""The two never-varied choices about what a removal deletes, varied (#648, 2026-12-25).

    python split_variants.py groups GAME OUT.json                 (in a tree that has V2.3)
    python split_variants.py play GAME GROUPS.json ROWS.json CACHE (in the removal check's own tree)
    python split_variants.py score ROWS_DIR OUT.json              (in a tree that has V2.3)

Choices: `split_guard_one_unit` (a restriction is lifted only if exactly ONE other group or statement
tests it) and `split_test_site` (which conditions count as a pure test). Alternatives:
- units_2: one or two others; units_any: any number;
- only_not: only a negated condition is a test; any_call: every condition that calls a relation is one.
They change the measure for every version alike, so what matters is whether a comparison changes.
CACHE is a copy of the final run's cache, so only removals with a new text are played.
"""
import glob
import inspect
import json
import os
import sys
import textwrap

METHODS = ('lgref_v23_c3f12l', 'lgref_v22', 'lgref_v21_ra', 'random_matched')
NEW = 'len(units) == 1'
UNITS = {'units_2': 'len(units) <= 2', 'units_any': 'len(units) >= 1'}
VARIANTS = ('base',) + tuple(UNITS) + ('only_not', 'any_call')


def groups(game, out):
    from lgref.bench import experiments as ex
    nodes, res = ex._nodes(game), {}
    for m in METHODS:
        g = ex.grouping_for(m, nodes, 0)
        at = {n.node_id: n.index for n in nodes}
        res[m] = {'groups': [sorted(at[s] for s in x) for x in g.groups],
                  'setup': sorted(at[s] for s in (g.info.get('setup') or ()))}
    json.dump(res, open(out, 'w'))


def patched(name):
    """(split, _test_sites) of a variant."""
    from lgref.identify import cluster as c, v2
    split, sites = v2.OwnershipIndex.split, c._test_sites
    if name in UNITS:
        text = textwrap.dedent(inspect.getsource(split))
        if text.count(NEW) != 1:
            raise ValueError('the guard rule is not where it was')
        space = dict(v2.__dict__)
        exec(compile(text.replace(NEW, UNITS[name]), name, 'exec'), space)  # nosec B102: this repo's code
        return space['split'], sites

    def inner(goal):
        return goal[1] if isinstance(goal, tuple) and goal and goal[0] == 'not' and len(goal) == 2 else goal

    def only_not(form):
        body = c._body(form)
        return [(i, t if inner(body[i]) is not body[i] else None, k) for i, t, k in sites(form)]

    def any_call(form):
        body, res = c._body(form), []
        for i, _t, k in sites(form):
            name = c.head_predicate(inner(body[i]))
            call = len(body) > 1 and name and name not in ('true', 'does', 'distinct', 'or', 'and', 'not',
                                                           'next', 'init')
            res.append((i, name if call else None, k))
        return res
    return split, {'only_not': only_not, 'any_call': any_call}.get(name, sites)


class Groups(object):
    def __init__(self, rec, nodes):
        at = {n.index: n.node_id for n in nodes}
        self.groups = [frozenset(at[i] for i in g) for g in rec['groups']]
        self.info = {'setup': [at[i] for i in rec['setup']]}


def play(game, src, out, cache):
    from lgref.bench import experiments as ex, v22_display as vd
    from lgref.identify import cluster as c, v2
    key = os.path.basename(glob.glob(os.path.join(cache, 'refs_%s_*' % game))[0])[len('refs_%s_' % game):-7]
    vd.cache_key, vd.PROCEDURES = (lambda g, t: key), tuple(p for p in vd.PROCEDURES if p != 'delete_group')
    rec, nodes, plain, res = json.load(open(src)), ex._nodes(game), patched('base'), {}
    for v in VARIANTS:
        split, sites = patched(v)
        v2.OwnershipIndex.split, c._test_sites = split, sites
        try:
            rows, setup = vd.game_rows(game, {m: Groups(rec[m], nodes) for m in METHODS}, cache)
        finally:
            v2.OwnershipIndex.split, c._test_sites = plain
        res[v] = {'setup': {game: setup}, 'rows': rows}
        print(game, v, setup['removals_evaluated'], 'played', flush=True)
    json.dump(res, open(out, 'w'), default=list)


def score(folder, out):
    from lgref.bench import removal_touching as rt
    sizes = json.load(open('docs/paper-a/runs/reference_sizes_dev.json'))
    total, games, flips = {}, [], {}
    for path in sorted(glob.glob(os.path.join(folder, 'rows_*.json'))):
        game = os.path.basename(path)[5:-5]
        rec, st, base = json.load(open(path)), rt.rule_statements(game), {}
        games.append(game)
        for v in VARIANTS:
            t = total.setdefault(v, {'working': {}, 'against': {}})
            for m in METHODS:
                rows = [r for r in rec[v]['rows'] if r['method'] == m]
                w = t['working'].setdefault(m, [0, 0])
                w[0] += sum(bool(rt._valid(r)) for r in rows)
                w[1] += len(rows)
            for m in METHODS[1:]:
                d = rt.score(rec[v], METHODS[0], m, game, 'working_first', st, procedure='ownership',
                             sizes=sizes.get(game))
                a = t['against'].setdefault(m, [0, 0, 0])
                for i, k in enumerate(('wins', 'ties', 'losses')):
                    a[i] += d[k]
                base.setdefault(m, d['rules'])
                for rule, x in d['rules'].items():
                    if x != base[m][rule]:
                        flips.setdefault(v, []).append([game, m, rule, base[m][rule], x])
    json.dump({'games': games, 'total': total, 'rules_that_change': flips}, open(out, 'w'), indent=1, sort_keys=True)
    print(len(games), 'games')
    for v in VARIANTS:
        print(v, total[v], 'rules that change:', flips.get(v, []))


if __name__ == '__main__':
    dict(groups=groups, play=play, score=score)[sys.argv[1]](*sys.argv[2:])
