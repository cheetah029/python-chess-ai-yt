"""Cross-category name transforms for the invariance property test (#653). GDL keeps relation
constants, function constants and object constants apart, so renaming one category's symbol
without the others' preserves the game.
- split_names: every relation, function and object name gets a category prefix, which separates
  every name shared across categories (a fluent and a relation called 'price' become two names);
- clash_names: one function name (a fluent's or an action's) and one object constant are renamed
  to an existing relation name used ONLY as a relation, which creates clashes across categories.
    python tools/sweep3c/name_transforms.py OUT.json [TRIALS]   (lgref_v23_c3f12l, 18 dev games)"""
import json
import random
import sys

KEY_REL = {'true', 'next', 'init', 'does', 'legal', 'goal', 'terminal', 'role', 'distinct', 'not',
           'or', 'and', 'sees', 'base', 'input'}


def _is_var(t):
    return isinstance(t, str) and t.startswith('?')


def rename(forms, rel, fun, obj):
    """`forms` with relation names mapped by rel(name), function names by fun(name), object
    constants by obj(name) (each a function returning the new name)."""
    def term(t):
        if isinstance(t, str):
            return t if _is_var(t) else obj(t)
        return (fun(t[0]),) + tuple(term(c) for c in t[1:])

    def lit(t):
        if isinstance(t, str):
            return t if t in KEY_REL else rel(t)
        h = t[0]
        if h in ('not', 'or', 'and'):
            return (h,) + tuple(lit(c) for c in t[1:])
        if h in KEY_REL:
            return (h,) + tuple(term(c) for c in t[1:])
        return (rel(h),) + tuple(term(c) for c in t[1:])

    out = []
    for f in forms:
        if isinstance(f, tuple) and f and f[0] == '<=':
            out.append(('<=', lit(f[1])) + tuple(lit(g) for g in f[2:]))
        else:
            out.append(lit(f))
    return out


def names(forms):
    """{'rel': set, 'fun': set, 'obj': set, 'fluent': set, 'action': set} of the names used."""
    found = {k: set() for k in ('rel', 'fun', 'obj', 'fluent', 'action')}

    def term(t, role=None):
        if isinstance(t, str):
            if not _is_var(t):
                found['obj'].add(t)
            return
        found['fun'].add(t[0])
        if role:
            found[role].add(t[0])
        for c in t[1:]:
            term(c)

    def lit(t):
        if isinstance(t, str):
            if t not in KEY_REL:
                found['rel'].add(t)
            return
        h = t[0]
        if h in ('not', 'or', 'and'):
            for c in t[1:]:
                lit(c)
            return
        if h not in KEY_REL:
            found['rel'].add(h)
        for i, c in enumerate(t[1:], 1):
            r = 'fluent' if h in ('true', 'next', 'init') else 'action' if h in ('does', 'legal') and i == 2 else None
            term(c, r)
    for f in forms:
        if isinstance(f, tuple) and f and f[0] == '<=':
            lit(f[1])
            for g in f[2:]:
                lit(g)
        else:
            lit(f)
    return found


def split_names(forms, rng=None):
    return rename(forms, lambda n: 'r_' + n, lambda n: 'f_' + n, lambda n: 'o_' + n)


def clash_names(forms, rng):
    """One function name (a fluent's or an action's) and one object constant renamed to an
    existing relation name used only as a relation. Only ONE function name per trial: renaming two
    function names of one arity to the same name would merge two symbols, which is not an
    equivalent game."""
    n = names(forms)
    only_rel = sorted(n['rel'] - n['fun'] - n['obj'] - KEY_REL)
    funs = sorted((n['fluent'] | n['action']) - n['rel'])
    objs = sorted(n['obj'] - n['rel'] - n['fun'])
    if not (only_rel and funs and objs):
        return forms
    target = rng.choice(only_rel)
    f = rng.choice(funs)
    o = rng.choice(objs)
    return rename(forms, lambda x: x,
                  lambda x: target if x == f else x,
                  lambda x: target if x == o else x)


def main(out, trials=10, method='lgref_v23_c3f12l'):
    sys.path[:0] = ['.', 'src']
    from ggp.infix import parse_infix
    from lgref.bench import catalog
    from lgref.bench.experiments import grouping_for
    from lgref.identify.clauses import normalize
    DEV = ('tictactoe', 'nim', 'corridor', 'breakthrough5', 'othello4', 'dropthree', 'montyhall',
           'homestead', 'breakthrough', 'kriegtictactoe', 'kriegmnk_5_5_4', 'connect_four',
           'dobutsu_shogi', 'drop_shogi_mini', 'light_cycles_3p', 'peg_solitaire', 'race_dice',
           'tricks_mini')

    def mates(forms):
        nodes = normalize(forms)
        g = grouping_for(method, nodes, 0)
        pos = {x.node_id: x.index for x in nodes}
        m = {}
        for grp in g.groups:
            for s in grp:
                m.setdefault(pos[s], set()).update(pos[t] for t in grp)
        return m
    rows = []
    for game in DEV:
        forms = parse_infix(open(catalog.game_path(game)).read())
        base = mates(forms)
        for kind, n in (('split_names', 1), ('clash_names', int(trials))):
            for trial in range(n):
                rng = random.Random('%s|%s|%d' % (game, kind, trial))  # nosec B311
                new = (split_names if kind == 'split_names' else clash_names)(forms, rng)
                got = mates(new)
                diff = sorted(s for s in set(base) | set(got) if base.get(s) != got.get(s))
                rows.append({'game': game, 'kind': kind, 'trial': trial, 'n_changed': len(diff),
                             'changed': diff, 'same_text': new == forms})
                print(game, kind, trial, 'changed=%d' % len(diff), flush=True)
    json.dump(rows, open(out, 'w'))
    bad = [r for r in rows if r['n_changed']]
    print('NAMES %s: %d of %d cases with differences' % (method, len(bad), len(rows)))
    print(sorted({(r['game'], r['kind']) for r in bad}))


if __name__ == '__main__':
    main(*sys.argv[1:])
