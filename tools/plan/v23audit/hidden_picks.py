"""Which steps of V2.3 still pick by position or name, behind the standard form? (#648, #653)

    python tools/plan/v23audit/hidden_picks.py OUT.json [--random N] [--trials T]

The standard form makes every writing of a game the same input, so a step that takes the first of
several equals always takes the same one: the reordering tests cannot see it, though the pick is still
arbitrary. Here the standard form is replaced, in memory, by the game as it was written. A game whose
groups then change with the writing reaches such a pick.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import order_free_check as ofc  # noqa: E402

KINDS = ('order', 'conjuncts', 'branches', 'distinct', 'variables', 'names')


def switch_off():
    from lgref.identify import v23_order
    v23_order.standard_form = lambda forms: (list(forms), list(range(len(forms))))


def main(argv):
    def opt(name, default):
        return int(argv[argv.index(name) + 1]) if name in argv else default
    switch_off()
    games = ofc.hand_built()
    games.update({'random_%d' % i: ofc.random_game(i) for i in range(opt('--random', 0))})
    out = {}
    for name, forms in games.items():
        rows = ofc.check(name, forms, kinds=KINDS, trials=opt('--trials', 4))
        bad = {}
        for r in rows:
            if r['changed']:
                bad.setdefault(r['kind'], []).append(r['changed'])
        out[name] = {'cases': len(rows), 'different': bad}
        print(name, len(rows), {k: len(v) for k, v in bad.items()} or 0, flush=True)
        with open(argv[0], 'w') as h:
            json.dump(out, h)


if __name__ == '__main__':
    main(sys.argv[1:])
