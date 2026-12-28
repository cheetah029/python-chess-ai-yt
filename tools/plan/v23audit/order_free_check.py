"""Does V2.3 give the same groups however a game is written? Hand-built and random small games (#648).

    python tools/plan/v23audit/order_free_check.py OUT.json [--random N] [--first K] [--trials T]
        [--method M] [--dev a,b] [--case game|rewrite,...] [--variant NAME]

The dev games never reach some order-dependent steps, so the property test on them can pass while
the method still depends on the writing order. Here:
- the hand-built games of lgref/tests/order_free_games/*.gdl each aim at one such step;
- `random_game(seed)` writes a small random game (the same for the same seed) rich in what caused
  trouble: conditions of the same shape, aliases with extra arguments, pass-through and
  move-carrying relations, or-branches, distinct in both writings, repeated rule shapes.
Every game is grouped as written and under each transform of invariance_property.py; a difference is
a statement whose group-mates change. The games need only be readable by the grouping method (it is
static): random games are not claimed to be playable.
"""
import glob
import json
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path[:0] = [REPO, os.path.join(REPO, 'src'), HERE]
import invariance_property as ip  # noqa: E402
from lgref.bench import gdl_valid  # noqa: E402

GAMES = os.path.join(REPO, 'lgref', 'tests', 'order_free_games')
KINDS = ('order', 'conjuncts', 'branches', 'distinct', 'variables', 'names', 'everything')


def hand_built():
    """{name: forms} of the hand-built games."""
    from ggp.infix import parse_infix
    return {os.path.basename(p)[:-4]: parse_infix(open(p).read())
            for p in sorted(glob.glob(os.path.join(GAMES, '*.gdl')))}


def random_game(seed):
    """A small random game as forms."""
    rng = random.Random('order-free|%s' % seed)  # nosec B311: a seeded test game
    names = ['r%s' % c for c in 'abcdefghijk']
    rng.shuffle(names)
    fluents = ['f1', 'f2', 'f3'][:rng.randint(2, 3)]
    actions = [('m1', 1), ('m2', rng.randint(1, 2)), ('m3', 1)][:rng.randint(2, 3)]
    roles = ['p', 'q'][:rng.randint(1, 2)]
    static2, static1 = names[0], names[1]
    forms = [('role', r) for r in roles]
    forms += [('init', (f, str(rng.randint(1, 3)))) for f in fluents]
    forms += [(static2, str(i), str(i + 1)) for i in range(1, rng.randint(2, 3) + 1)]
    forms += [(static1, str(i)) for i in range(1, 3)]
    callable2, callable1 = [static2], [static1]

    def cond(vs):
        a, b = rng.choice(vs), rng.choice(vs)
        k = rng.randrange(7)
        if k == 0:
            return ('true', (rng.choice(fluents), a))
        if k == 1:
            return (rng.choice(callable1), a)
        if k == 2 and a != b:
            return ('distinct', a, b)
        if k == 3:
            return ('not', ('true', (rng.choice(fluents), a)))
        if k == 4:
            return ('or', (rng.choice(callable2), a, b), (rng.choice(callable2), b, a))
        return (rng.choice(callable2), a, b)

    def body(vs, lo=1, hi=3):
        out = []
        for _ in range(rng.randint(lo, hi)):
            c = cond(vs)
            if c not in out:
                out.append(c)
        return out
    for name in names[2:2 + rng.randint(2, 4)]:            # helpers: plain, or an alias with an extra argument
        if rng.random() < 0.5:
            base = rng.choice(callable2)
            if rng.random() < 0.5:
                forms.append(('<=', (name, '?x'), (base, '?x', '?y')))
                callable1.append(name)
            else:
                forms.append(('<=', (name, '?x', '?y'), (base, '?x', '?y')))
                callable2.append(name)
        else:
            for _ in range(rng.randint(1, 2)):
                forms.append(('<=', (name, '?x', '?y'), (static2, '?x', '?y'), *body(['?x', '?y', '?z'], 1, 2)))
            callable2.append(name)

    def move(act):
        a, n = act
        return (a,) + ('?x', '?w')[:n]
    for act in actions:
        extra = [(static1, '?w')] if act[1] == 2 else []
        forms.append(('<=', ('legal', '?r', move(act)), ('role', '?r'),
                      ('true', (rng.choice(fluents), '?x')), *extra, *body(['?x'], 0, 1)))
    shape = body(['?x', '?y', '?z'], 1, 3)
    for act in actions:                                     # effect rules, often of one shared shape
        f = rng.choice(fluents)
        use = list(shape) if rng.random() < 0.6 else body(['?x', '?y', '?z'], 1, 3)
        rng.shuffle(use)
        forms.append(('<=', ('next', (f, '?y')), ('does', '?r', move(act)), (static2, '?x', '?y'), *use))
    if rng.random() < 0.7:                                  # transition relations behind bridges
        ups = names[7:7 + rng.randint(1, 2)]
        for act in rng.sample(actions, rng.randint(1, len(actions))):
            calls = [(u, '?f', '?x') for u in ups if rng.random() < 0.8] or [(ups[0], '?f', '?x')]
            forms.append(('<=', ('next', '?f'), ('does', '?r', move(act)), *calls))
        for u in ups:
            for f in rng.sample(fluents, rng.randint(1, 2)):
                forms.append(('<=', (u, (f, '?y'), '?x'), (static2, '?x', '?y'), *body(['?x', '?y'], 0, 1)))
    if rng.random() < 0.5:                                  # a relation that carries the role and the move
        n = names[9]
        forms.append(('<=', ('next', (fluents[0], '?x')), ('does', '?r', '?m'), (n, '?r', '?m', '?x')))
        for act in actions[:2]:
            forms.append(('<=', (n, '?r', move(act), '?x'), ('true', (rng.choice(fluents), '?x'))))
    forms.append(('<=', 'terminal', ('true', (fluents[0], '3'))))
    forms.append(('<=', ('goal', '?r', '100'), ('role', '?r'), ('true', (fluents[-1], '3'))))
    out = []
    for f in forms:                                         # valid GDL (#663): each variable has a range; no statement twice
        free = sorted(gdl_valid.unbound(f))
        if free:
            f = (*f, *(('role', v) if v == '?r' else (static1, v) for v in free))
        if f not in out:
            out.append(f)
    rng.shuffle(out)
    return out


def check(name, forms, kinds=KINDS, trials=3, method=None):
    """Rows {game, kind, trial, changed} for one game."""
    base = ip.partition(forms, list(range(len(forms))), method)
    rows = []
    for kind in kinds:
        for trial in range(trials):
            rng = random.Random('%s|%s|%d' % (name, kind, trial))  # nosec B311: a seeded trial
            new, back = ip.TRANSFORMS[kind](forms, rng)
            if new == forms:
                continue                                    # nothing to change in this game
            rows.append({'game': name, 'kind': kind, 'trial': trial,
                         'changed': ip.differences(base, ip.partition(new, back, method))})
    return rows


def main(argv):
    def opt(name, default):
        return type(default)(argv[argv.index(name) + 1]) if name in argv else default
    n, first, trials, method = opt('--random', 0), opt('--first', 0), opt('--trials', 3), opt('--method', ip.METHOD)
    games = {} if '--no-hand' in argv else hand_built()
    for i in range(first, first + n):
        games['random_%d' % i] = random_game(i)
    if '--dev' in argv:
        from ggp.infix import parse_infix
        from lgref.bench import catalog
        for g in argv[argv.index('--dev') + 1].split(','):
            games[g] = parse_infix(open(catalog.game_path(g), encoding='utf-8').read())
    if '--case' in argv:
        import slot_floor
        for c in argv[argv.index('--case') + 1].split(','):
            games[c] = slot_floor.forms_of(*c.split('|'))
    if '--variant' in argv:
        import new_choices
        new_choices.patch(argv[argv.index('--variant') + 1])
    rows = []
    for name, forms in games.items():
        t = time.time()
        got = check(name, forms, trials=trials, method=method)
        rows += got
        bad = {}
        for r in got:
            if r['changed']:
                bad[r['kind']] = bad.get(r['kind'], 0) + 1
        print('%s statements=%d cases=%d different=%s %.1fs' % (
            name, len(forms), len(got), bad or 0, time.time() - t), flush=True)
        with open(argv[0], 'w') as h:
            json.dump({'method': method, 'trials': trials, 'rows': rows}, h)
    different = [r for r in rows if r['changed']]
    print('TOTAL cases %d, different %d, games different %d of %d'
          % (len(rows), len(different), len({r['game'] for r in different}), len(games)))


if __name__ == '__main__':
    main(sys.argv[1:])
