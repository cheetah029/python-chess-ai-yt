"""#651 (old bug): on the resolver path the legal moves come out in a total order, the same as the
compiled path's, so a game that does not compile does not depend on the order of its statements."""
import os
import random

import pytest

from ggp.game import GGPGame
from ggp.infix import parse_infix

from lgref.bench import catalog, wellformed
from lgref.bench.interventions import to_text

RESOLVER_GAMES = ('property_mini', 'cherylsbirthday', 'muddychildren', 'russiancards')


def _reordered(game, seed=1):
    forms = parse_infix(open(catalog.game_path(game)).read())
    perm = list(range(len(forms)))
    random.Random(seed).shuffle(perm)  # nosec B311: a seeded reordering
    return to_text([forms[i] for i in perm])


def _moves_along(text, plies=6):
    g = GGPGame(text)
    out = []
    rng = random.Random(0)  # nosec B311: a seeded play
    for _ in range(plies):
        if g.is_terminal():
            break
        joint = {}
        for r in g.roles:
            moves = g.legal_moves(r)
            out.append((r, [repr(m) for m in moves]))
            if not moves:
                return out
            joint[r] = moves[rng.randrange(len(moves))]
        g.step(joint)
    return out


@pytest.mark.parametrize('game', ['property_mini', 'muddychildren'])
def test_legal_move_order_ignores_statement_order(game):
    with catalog.as_of('before663'):               # property_mini as it was: its `lines` depended on its own denial
        text = open(catalog.game_path(game)).read()
        assert GGPGame(text).reasoner == 'resolver'
        assert _moves_along(text) == _moves_along(_reordered(game))


def test_property_mini_compiles_since_it_is_valid_gdl():
    text = open(catalog.game_path('property_mini')).read()
    assert GGPGame(text).reasoner == 'fast'
    with catalog.as_of('before663'):
        assert _moves_along(text) == _moves_along(open(catalog.game_path('property_mini')).read())


def test_property_mini_sample_ignores_statement_order():
    def states(text):
        out = set()
        wellformed.walk(text, games=3, seed=0, max_plies=None, keep=False,
                        on_state=lambda _i, _p, s: out.add(tuple(sorted(map(repr, s)))))
        return out
    text = open(catalog.game_path('property_mini')).read()
    assert states(text) == states(_reordered('property_mini'))


def test_every_dev_game_compiles_so_the_fix_cannot_change_dev_numbers():
    for game in catalog.in_split('dev'):
        assert GGPGame(open(catalog.game_path(game)).read()).reasoner == 'fast', game


def _all_games():
    return sorted({g for s in ('dev', 'test', 'heldout') for g in catalog.in_split(s)})


@pytest.mark.parametrize('game', _all_games())
def test_every_catalog_game_compiles_or_sorts_its_moves(game):
    from ggp.game import _term_key
    g = GGPGame(open(catalog.game_path(game)).read())
    if g.reasoner == 'fast':
        return
    assert game in RESOLVER_GAMES, game
    for r in g.roles:
        moves = g._raw_legal_moves(r)
        assert moves == sorted(moves, key=_term_key)
        assert len(moves) == len(set(moves))
