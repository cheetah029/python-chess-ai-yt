"""Empirical invariance property test of V2.3 (#648): group each dev game with 12k (seed 0) under
randomized behaviour-preserving transformations and report every one that changes the grouping.

    python tools/plan/v23audit/invariance_property.py OUT.json [--trials N] [--games a,b] [--kinds k,...]

Transformations (each seeded, mapped back to the original statements before comparing):
- order:     the statements in a random order;
- conjuncts: the body literals of every rule in a random order;
- variables: every rule's variables renamed consistently to fresh random names;
- names:     every predicate, fluent, action and constant renamed consistently (the bench's
             `scramble` rewrite, which keeps GDL keywords and numbers);
- all:       the four together.
A grouping is compared as a partition of the original statement positions. A difference is a
statement whose group-mates differ; every difference must trace to a registry decision marked
order- or name-dependent, otherwise it is a missed decision.
"""
import json
import os
import random
import sys
import time

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path[:0] = [REPO, os.path.join(REPO, 'src')]
METHOD = 'lgref_v23_c3f12k'
DEV = ('tictactoe', 'nim', 'corridor', 'breakthrough5', 'othello4', 'dropthree', 'montyhall',
       'homestead', 'breakthrough', 'kriegtictactoe', 'kriegmnk_5_5_4', 'connect_four',
       'dobutsu_shogi', 'drop_shogi_mini', 'light_cycles_3p', 'peg_solitaire', 'race_dice',
       'tricks_mini')
KINDS = ('order', 'conjuncts', 'variables', 'names', 'all')


def _is_rule(f):
    return isinstance(f, tuple) and f and f[0] == '<='


def t_order(forms, rng):
    perm = list(range(len(forms)))
    rng.shuffle(perm)
    return [forms[i] for i in perm], perm          # new position j holds original perm[j]


def t_conjuncts(forms, rng):
    out = []
    for f in forms:
        if _is_rule(f) and len(f) > 3:
            body = list(f[2:])
            rng.shuffle(body)
            f = (f[0], f[1]) + tuple(body)
        out.append(f)
    return out, list(range(len(forms)))


def _rename_vars(term, mapping):
    if isinstance(term, str):
        return mapping.get(term, term)
    return tuple(_rename_vars(t, mapping) for t in term)


def _vars(term, out):
    if isinstance(term, str):
        if term.startswith('?'):
            out.append(term)
    else:
        for t in term:
            _vars(t, out)
    return out


def t_variables(forms, rng):
    out = []
    for f in forms:
        names = sorted(set(_vars(f, [])))
        fresh = ['?w%d' % rng.randrange(10 ** 6) for _ in names]
        while len(set(fresh)) < len(fresh):
            fresh = ['?w%d' % rng.randrange(10 ** 6) for _ in names]
        out.append(_rename_vars(f, dict(zip(names, fresh))))
    return out, list(range(len(forms)))


def t_names(forms, rng):
    from lgref.bench import rewrites
    new, prov = rewrites.rewrite('scramble', forms, seed=rng.randrange(10 ** 6))
    return list(new), list(range(len(forms)))


def t_all(forms, rng):
    f, p1 = t_names(forms, rng)
    f, p2 = t_variables(f, rng)
    f, p3 = t_conjuncts(f, rng)
    f, p4 = t_order(f, rng)
    return f, p4


TRANSFORMS = {'order': t_order, 'conjuncts': t_conjuncts, 'variables': t_variables, 'names': t_names,
              'all': t_all}


def partition(forms, back):
    """The 12k grouping of `forms` as a set of frozensets of ORIGINAL positions (back[j] = the
    original position of statement j)."""
    from lgref.bench.experiments import grouping_for
    from lgref.identify.clauses import normalize
    nodes = normalize(forms)
    g = grouping_for(METHOD, nodes, 0)
    pos = {n.node_id: back[n.index] for n in nodes}
    return frozenset(frozenset(pos[s] for s in grp) for grp in g.groups if grp)


def differences(base, other):
    """Original positions whose set of group-mates differs."""
    def mates(part):
        out = {}
        for grp in part:
            for s in grp:
                out.setdefault(s, set()).update(grp)
        return out
    a, b = mates(base), mates(other)
    return sorted(s for s in set(a) | set(b) if a.get(s) != b.get(s))


def run(games=DEV, kinds=KINDS, trials=10, log=print):
    from ggp.infix import parse_infix
    from lgref.bench import catalog
    rows = []
    for game in games:
        forms = parse_infix(open(catalog.game_path(game)).read())
        base = partition(forms, list(range(len(forms))))
        for kind in kinds:
            for trial in range(trials):
                t = time.time()
                rng = random.Random('%s|%s|%d' % (game, kind, trial))  # nosec B311: a seeded trial
                new, back = TRANSFORMS[kind](forms, rng)
                got = partition(new, back)
                diff = differences(base, got)
                rows.append({'game': game, 'kind': kind, 'trial': trial, 'n_changed': len(diff),
                             'changed': diff})
                log('%s %s %d changed=%d %.1fs' % (game, kind, trial, len(diff), time.time() - t))
    return rows


def main(argv):
    out = argv[0]
    trials = int(argv[argv.index('--trials') + 1]) if '--trials' in argv else 10
    games = argv[argv.index('--games') + 1].split(',') if '--games' in argv else DEV
    kinds = argv[argv.index('--kinds') + 1].split(',') if '--kinds' in argv else KINDS
    rows = run(games, kinds, trials, log=lambda s: print(s, flush=True))
    with open(out, 'w') as h:
        json.dump({'method': METHOD, 'trials': trials, 'rows': rows}, h, indent=0)


if __name__ == '__main__':
    main(sys.argv[1:])
