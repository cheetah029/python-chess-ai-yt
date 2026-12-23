"""#654 follow-up: vary structural_labels(rounds) for the name-free sampler order.

For each rounds value and game: (a) the share of legal-move lists, along the sampled games, that
contain a structural tie (two moves with the same name-free key, so spelling breaks the tie); (b)
whether a consistently renamed game gives the identical sample (shared states / total); (c) seconds
per game.

    python tools/plan/sampler_rounds.py OUT.json
"""
import hashlib
import json
import sys
import time

sys.path[:0] = ['.', 'src']
import ggp.game as gg  # noqa: E402
from ggp.infix import parse_infix  # noqa: E402
from lgref.bench import catalog, wellformed  # noqa: E402
from lgref.bench.interventions import to_text  # noqa: E402

GAMES = ('connect_four', 'kriegtictactoe', 'breakthrough5', 'tictactoe')
ROUNDS = (1, 2, 3, 4, 6)
N_GAMES = 10


def _names(forms):
    out = set()

    def walk(t):
        if isinstance(t, str):
            if not t.startswith('?') and t not in gg._GDL_WORDS and not t.lstrip('-').isdigit():
                out.add(t)
        else:
            for x in t:
                walk(x)
    for f in forms:
        walk(f)
    return {n: 'q' + hashlib.sha256(n.encode()).hexdigest()[:8] for n in out}


def _apply(t, m):
    return m.get(t, t) if isinstance(t, str) else tuple(_apply(x, m) for x in t)


def main(out):
    orig_labels, orig_ordered = gg.structural_labels, gg.GGPGame._ordered
    stats = {'lists': 0, 'tied': 0}

    def ordered(self, terms):
        if self._labels is not None and len(terms) > 1:
            keys = [gg._structural_key(t, self._labels) for t in terms]
            stats['lists'] += 1
            stats['tied'] += len(set(map(repr, keys))) < len(keys)
        return orig_ordered(self, terms)
    gg.GGPGame._ordered = ordered
    gg.SAMPLING_ORDER = 'structural'
    res = {}
    for rounds in ROUNDS:
        gg.structural_labels = lambda forms, rounds=rounds: orig_labels(forms, rounds=rounds)
        for game in GAMES:
            forms = parse_infix(open(catalog.game_path(game)).read())
            m = _names(forms)
            inv = {v: k for k, v in m.items()}

            def sample(text, back=None):
                got = set()
                wellformed.walk(text, games=N_GAMES, seed=0, max_plies=None, keep=False,
                                on_state=lambda i, p, s: got.add(tuple(sorted(
                                    repr(_apply(f, back)) if back else repr(f) for f in s))))
                return got
            stats.update(lists=0, tied=0)
            t = time.time()
            a = sample(to_text(forms))
            secs = (time.time() - t) / N_GAMES
            tie_share = stats['tied'] / float(stats['lists'] or 1)
            b = sample(to_text([_apply(f, m) for f in forms]), inv)
            row = {'tie_share': round(tie_share, 4), 'identical': a == b, 'shared': len(a & b),
                   'total': len(a | b), 'seconds_per_game': round(secs, 3)}
            res['%d|%s' % (rounds, game)] = row
            print(rounds, game, row, flush=True)
    json.dump({'games_per_sample': N_GAMES, 'rows': res}, open(out, 'w'), indent=1)


if __name__ == '__main__':
    main(sys.argv[1])
