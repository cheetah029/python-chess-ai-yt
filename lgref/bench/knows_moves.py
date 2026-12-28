"""Does every player always know their own legal moves?

GDL-II tells a player only their own moves and the messages that `sees`
sends. A description can be valid and still leave a player unable to
tell what they may do: pig_dice did not announce a hold, so a player
could not know whose turn it was (#663).

The check is exact along each random game: it keeps every position a
player holds possible, given their own moves and messages, and compares
the player's legal moves in all of them. A game that goes on is known
not to have ended. The games are played to their end, so the game must
have one.

A game with a random role or with `sees` is read as GDL-II: a player is
told what `sees` says and nothing else. A game with neither is GDL-I, in
which everybody is told every move; there is nothing to check.

    python -m lgref.bench.knows_moves pig_dice --games 20
"""

import argparse
import itertools
import random
import sys

from ggp.infix import parse_infix
from lgref.bench import catalog, wellformed


def hidden(text):
    """Is the description GDL-II: a random role, or messages?"""
    heads = [f[1] if f[0] == '<=' else f for f in parse_infix(text)]
    return any(h[0] == 'sees' or tuple(h) == ('role', 'random') for h in heads if isinstance(h, tuple))


def _joint(game, state, fixed):
    """Every joint move at `state` that agrees with the moves `fixed`."""
    wellformed.at(game, state)
    roles = list(game.roles)
    options = [[m for m in game.legal_moves(r) if r not in fixed or m == fixed[r]] for r in roles]
    return [dict(zip(roles, moves)) for moves in itertools.product(*options)]


def check(text, games=20, seed=0):
    """[(player, moves here, moves elsewhere, a position here, one the
    player cannot tell from it)], at most one for each player."""
    game = wellformed.open_game(text)
    root, roles = wellformed.position(game), list(game.roles)
    players = [r for r in roles if r != 'random']
    found, menus, ends, steps = {}, {}, {}, {}

    def menu(state, role):
        if (state, role) not in menus:
            wellformed.at(game, state)
            menus[state, role] = frozenset(map(repr, game.legal_moves(role)))
        return menus[state, role]

    def over(state):
        if state not in ends:
            ends[state] = wellformed.at(game, state).is_terminal()
        return ends[state]

    def after(state, role, move):
        """{message: the positions it may come with}, after `move`."""
        key = state, role, repr(move)
        if key not in steps:
            out = steps[key] = {}
            for joint in _joint(game, state, {role: move}):
                told = frozenset(map(repr, wellformed.at(game, state).percepts(role, joint)))
                out.setdefault(told, set()).add(wellformed.successor(game, state, joint))
        return steps[key]

    for index in range(games):
        pick = random.Random('{}:{}'.format(seed, index))
        state, thought = root, {r: {root} for r in players}
        while not over(state):
            for role in players:
                for other in thought[role]:
                    if role not in found and menu(other, role) != menu(state, role):
                        found[role] = (role, sorted(menu(state, role)), sorted(menu(other, role)), state, other)
            wellformed.at(game, state)
            stuck = [r for r in roles if not game.legal_moves(r)]
            if stuck:
                raise ValueError('%s has no legal move at %s' % (stuck[0], wellformed._show(state)))
            joint = {r: pick.choice(sorted(game.legal_moves(r), key=repr)) for r in roles}
            for role in players:
                told = frozenset(map(repr, wellformed.at(game, state).percepts(role, joint)))
                thought[role] = {s for t in thought[role] if repr(joint[role]) in menu(t, role)
                                 for s in after(t, role, joint[role]).get(told, ()) if not over(s)}
            state = wellformed.successor(game, state, joint)
    return [found[r] for r in players if r in found]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('names', nargs='+')
    parser.add_argument('--games', type=int, default=20)
    args = parser.parse_args(argv)
    bad = 0
    for name in args.names:
        with open(catalog.game_path(name)) as handle:
            text = handle.read()
        if not hidden(text):
            print(name, 'not checked: no chance and no messages, so everybody is told every move', flush=True)
            continue
        faults = check(text, args.games)
        bad += bool(faults)
        print(name, 'ok' if not faults else 'A PLAYER CANNOT KNOW THEIR MOVES', flush=True)
        for role, here, there, state, other in faults:
            print('  {}: {} or {}?\n    {}\n    {}'.format(role, here[:6], there[:6], wellformed._show(state), wellformed._show(other)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
