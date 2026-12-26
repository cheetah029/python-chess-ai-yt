"""Empirical invariance property test of V2.3 (#648): group each dev game with 12l (seed 0) under
randomized behaviour-preserving transformations and report every one that changes the grouping.

    python tools/plan/v23audit/invariance_property.py OUT.json [--trials N] [--games a,b] [--kinds k,...]
        [--cache DIR]

Transformations (each seeded, mapped back to the original statements before comparing):
- order:     the statements in a random order;
- conjuncts: the body literals of every rule in a random order;
- variables: every rule's variables renamed consistently to fresh random names;
- names:     every predicate, fluent, action and constant renamed consistently to random names
             (GDL keywords and numbers kept);
- all:       the four together;
- branches, distinct, everything (not in the default list): the branches of or/and shuffled, the
             arguments of distinct swapped, and these two together with `all`.
A grouping is compared as a partition of the original statement positions. A difference is a
statement whose group-mates differ; every difference must trace to a registry decision marked
order- or name-dependent, otherwise it is a missed decision.
"""
import hashlib
import json
import os
import random
import sys
import time

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path[:0] = [REPO, os.path.join(REPO, 'src'), os.path.dirname(os.path.abspath(__file__))]
METHOD = 'lgref_v23_c3f12l'
DEV = ('tictactoe', 'nim', 'corridor', 'breakthrough5', 'othello4', 'dropthree', 'montyhall',
       'homestead', 'breakthrough', 'kriegtictactoe', 'kriegmnk_5_5_4', 'connect_four',
       'dobutsu_shogi', 'drop_shogi_mini', 'light_cycles_3p', 'peg_solitaire', 'race_dice',
       'tricks_mini')
#: the 17 declared rewrites of the invariance test (bench.rewrites.REWRITES and REPRESENTATION_REWRITES hold 11)
REWRITES_17 = ('scramble', 'reorder', 'extract', 'inline', 'duplicate', 'permute', 'successor_relation',
               'successor_block', 'next_helper', 'legal_helper', 'permute_does', 'case_split', 'unfold_cases',
               'implied_legal', 'keyword_reads', 'share_condition', 'guarded_successor')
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
    """Every non-keyword, non-numeric symbol renamed to a fresh name drawn from `rng`, so each trial
    also draws a new ALPHABETICAL order. (Until 2026-12-23 this called the bench's `scramble`, which
    ignores its seed: all trials of a game were one and the same renaming.)"""
    from lgref.identify.clauses import is_variable
    from lgref.identify.robustness import KEYWORDS, _is_number
    salt = rng.randrange(10 ** 12)

    def walk(t):
        if isinstance(t, tuple):
            return tuple(walk(c) for c in t)
        if is_variable(t) or t in KEYWORDS or _is_number(t):
            return t
        return 'x' + hashlib.sha256(('%d|%s' % (salt, t)).encode('utf-8')).hexdigest()[:10]
    return [walk(f) for f in forms], list(range(len(forms)))


def _map_inside(term, fn):
    """`fn` applied to every compound term of `term`, innermost first."""
    if isinstance(term, str):
        return term
    return fn(tuple(_map_inside(t, fn) for t in term))


def t_branches(forms, rng):
    """The branches of every or(...) and the parts of every and(...), at any depth, in a random order."""
    def fn(t):
        if t and t[0] in ('or', 'and') and len(t) > 2:
            kids = list(t[1:])
            rng.shuffle(kids)
            return (t[0],) + tuple(kids)
        return t
    return [_map_inside(f, fn) for f in forms], list(range(len(forms)))


def t_distinct(forms, rng):
    """The two arguments of every distinct(X, Y) swapped at random (it is symmetric)."""
    def fn(t):
        if t and t[0] == 'distinct' and len(t) == 3 and rng.random() < 0.5:
            return (t[0], t[2], t[1])
        return t
    return [_map_inside(f, fn) for f in forms], list(range(len(forms)))


def t_all(forms, rng):
    f, p1 = t_names(forms, rng)
    f, p2 = t_variables(f, rng)
    f, p3 = t_conjuncts(f, rng)
    f, p4 = t_order(f, rng)
    return f, p4


def t_everything(forms, rng):
    """`all`, plus the branches of or/and and the arguments of distinct."""
    f, _ = t_branches(forms, rng)
    f, _ = t_distinct(f, rng)
    return t_all(f, rng)


TRANSFORMS = {'order': t_order, 'conjuncts': t_conjuncts, 'variables': t_variables, 'names': t_names,
              'all': t_all, 'branches': t_branches, 'distinct': t_distinct, 'everything': t_everything}


def partition(forms, back, method=None):
    """The V2.3 (12l) grouping of `forms` as a set of frozensets of ORIGINAL positions (back[j] = the
    original position of statement j)."""
    from lgref.bench.experiments import grouping_for
    from lgref.identify.clauses import normalize
    nodes = normalize(forms)
    g = grouping_for(method or METHOD, nodes, 0)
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
    import reach
    count = reach.install()
    rows = []
    for game in games:
        forms = parse_infix(open(catalog.game_path(game)).read())
        base = partition(forms, list(range(len(forms))))
        for kind in kinds:
            for trial in range(trials):
                t = time.time()
                count['full_ties'] = 0
                rng = random.Random('%s|%s|%d' % (game, kind, trial))  # nosec B311: a seeded trial
                new, back = TRANSFORMS[kind](forms, rng)
                got = partition(new, back)
                diff = differences(base, got)
                rows.append({'game': game, 'kind': kind, 'trial': trial, 'n_changed': len(diff),
                             'changed': diff, 'full_ties': count['full_ties']})
                log('%s %s %d changed=%d %.1fs' % (game, kind, trial, len(diff), time.time() - t))
    return rows


def main(argv):
    out = argv[0]
    trials = int(argv[argv.index('--trials') + 1]) if '--trials' in argv else 10
    games = argv[argv.index('--games') + 1].split(',') if '--games' in argv else DEV
    kinds = argv[argv.index('--kinds') + 1].split(',') if '--kinds' in argv else KINDS
    if '--cache' in argv:       # consensus counts reused for an identical input only (older_methods.cached)
        import older_methods
        from lgref.identify import v2
        os.makedirs(argv[argv.index('--cache') + 1], exist_ok=True)
        v2.co_assignment = older_methods.cached(v2.co_assignment, argv[argv.index('--cache') + 1],
                                                {'hit': 0, 'miss': 0})
    rows = run(games, kinds, trials, log=lambda s: print(s, flush=True))
    with open(out, 'w') as h:
        json.dump({'method': METHOD, 'trials': trials, 'rows': rows}, h, indent=0)


if __name__ == '__main__':
    main(sys.argv[1:])
