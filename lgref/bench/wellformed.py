"""Is a benchmark description a well-formed game, and the game it says?

Two checks, both over the states actually reached:

  well-formed   in every non-terminal state every role has at least one
                legal move; in every terminal state no role has two
                goal values. A state that fails is a defect in the
                description, never an interesting property. A role
                with NO goal value is allowed: the older benchmark
                games give the loser none, and the engine reads that
                as 0.
  agrees        where a plain-Python implementation exists
                (`lgref.bench.simulators`), the GDL and the simulator
                give the same legal moves, successors, ending and
                payoffs in every visited state.

`walk` visits states exhaustively (breadth-first, up to a limit) or by
seeded random playouts, and says which it did, so a sample is never
reported as a census.

Run as a module for the full check of a pilot:

    python -m lgref.bench.wellformed othello4 --exhaustive
    python -m lgref.bench.wellformed breakthrough5 --games 2000
"""

import argparse
import collections
import hashlib
import itertools
import random
import sys

from lgref.bench.catalog import game_path


#: Active recorders (#374). Each is a `recording`; `walk` hands every
#: random game it plays to all of them. Empty means nothing is kept.
_RECORDERS = []


def description_id(text):
    """A short, stable name for a description: its SHA-256, 16 hex."""
    return hashlib.sha256(text.encode('utf-8')).hexdigest()[:16]


class recording(object):
    """Keep every random game `walk` plays while this is active.

    The user's rule (#374): a game played for a measurement is SAVED,
    not left to be replayed from its seed. Recording reads the game and
    never the generator, so `walk` returns exactly the same states with
    it as without it (tested).

        with wellformed.recording() as rec:
            states, mode = wellformed.walk(text, games=40, seed=7)
        rec.games  # one dict per game; rec.texts {id: description}
    """

    def __init__(self):
        self.games = []
        self.texts = {}

    def __enter__(self):
        _RECORDERS.append(self)
        return self

    def __exit__(self, *exc):
        _RECORDERS.remove(self)

    def add(self, text, game):
        self.texts.setdefault(game['description'], text)
        self.games.append(game)


def _record(text, game, seed, index, plies, end, max_plies):
    """Hand one finished random game to every active recorder."""
    entry = {'description': description_id(text), 'seed': seed,
             'game': index, 'max_plies': max_plies,
             'roles': list(game.roles), 'plies': plies, 'end': end,
             'goals': None}
    if end == 'terminal':
        entry['goals'] = {r: sorted(goal_values(game, r))
                          for r in game.roles}
    for recorder in list(_RECORDERS):
        recorder.add(text, entry)


def open_game(text):
    from ggp.game import GGPGame
    return GGPGame(text)


class Position(frozenset):
    """A GDL-III position: the state's facts AND the play that led there
    (#513). GDL-III answers `knows` against the play history (the joint
    moves so far), so a bare state does not fix what a role knows, and
    two positions with the same facts but different histories are
    different positions. Equality and hashing include the history.

    GDL-I and GDL-II positions stay plain frozensets: nothing about
    them depends on history, and they are handled exactly as before.
    `history` is a tuple of joint moves, each a tuple of (role, move)
    pairs in the game's role order, as `GGPGame.history` holds them."""

    __slots__ = ('history',)

    def __new__(cls, facts, history=()):
        self = frozenset.__new__(cls, facts)
        self.history = tuple(history)
        return self

    def __eq__(self, other):
        if isinstance(other, Position):
            return (self.history == other.history
                    and frozenset.__eq__(self, other))
        return NotImplemented if not isinstance(other, frozenset) else False

    def __ne__(self, other):
        result = self.__eq__(other)
        return result if result is NotImplemented else not result

    def __hash__(self):
        return hash((frozenset(self), self.history))

    def __reduce__(self):
        return (Position, (frozenset(self), self.history))

    def __repr__(self):
        return 'Position({!r}, history={!r})'.format(
            sorted(map(repr, self)), self.history)


def is_epistemic(game):
    """True for a GDL-III game, whose positions carry their history."""
    return getattr(game, '_knowledge', None) is not None


def position(game):
    """The game's current position: a frozenset of its facts, or for a
    GDL-III game a `Position` that also carries its play history."""
    if is_epistemic(game):
        return Position(game.state, game.history)
    return frozenset(game.state)


def at(game, state):
    """Point `game` at `state` and return it. For a GDL-III game the
    history is set too: the position's own (#513), or the empty history
    for a bare state (a probe state, the start), never the history left
    behind by an earlier query on the same game object."""
    game.state = set(state)
    if is_epistemic(game):
        game.history = tuple(getattr(state, 'history', ()))
    # A jump to an arbitrary state starts no trajectory: without this,
    # every successor query of a long walk stayed in the repetition
    # history for good (#592).
    game.reset_repetition_history()
    return game


def goal_values(game, role):
    """EVERY goal value the description gives `role` in the current
    state -- `GGPGame.goal` returns one, and two would be a defect."""
    if game._program is not None:
        return {int(f[2]) for f in game._ask(game._model(),
                                             ('goal', role, '?n'))}
    kb = game._state_kb()
    return {int(b['?n']) for b in game._resolver(kb).query(
        ('goal', role, '?n'))}


def successor(game, state, moves):
    at(game, state)
    game.step(moves)
    return position(game)


def walk(text, exhaustive=False, limit=100000, games=200, seed=0,
         max_plies=200, on_game=None, on_state=None, keep=True):
    """States of the game described by `text`, and how they were found.

    Returns (states, mode). Exhaustive mode stops at `limit` states and
    says so in `mode`, so a truncated census is never read as complete.

    A random game visits the states at plies 0, 1, ... and stops at a
    terminal state, at a state where a role has no legal move ('stuck'),
    or after visiting `max_plies` states ('max_plies'): with
    `max_plies=k`, the states at plies 0 to k-1. `max_plies=None` plays
    every game to its natural end (#627); a game that never ends then
    never returns, so use it only on descriptions whose games end.
    `on_game(index, end, moves)` is called after each random game with
    how it ended and the number of moves played; `on_state(index, ply,
    state)` for every state visited, repeats included. Neither changes
    what `walk` returns. `keep=False` keeps no state (the random games
    then return none), for callers that read them through `on_state`.
    """
    game = open_game(text)
    root = position(game)
    if exhaustive:
        seen, order = {root}, [root]
        queue = collections.deque([root])
        while queue and len(seen) < limit:
            state = queue.popleft()
            at(game, state)
            if game.is_terminal():
                continue
            options = [game.legal_moves(r) or [None] for r in game.roles]
            if any(o == [None] for o in options):
                continue
            for joint in _product(options):
                child = successor(game, state, dict(zip(game.roles, joint)))
                if child not in seen:
                    seen.add(child)
                    order.append(child)
                    queue.append(child)
        mode = 'exhaustive' if not queue else 'truncated at {}'.format(limit)
        return order, mode
    seen, order = set(), []
    for index in range(games):
        rng = random.Random(seed * 100003 + index)  # nosec B311: play
        state = root
        plies, end = [], 'max_plies'
        played = 0
        for _ply in (itertools.count() if max_plies is None
                     else range(max_plies)):
            if keep and state not in seen:
                seen.add(state)
                order.append(state)
            if on_state is not None:
                on_state(index, played, state)
            at(game, state)
            if game.is_terminal():
                end = 'terminal'
                break
            joint = {}
            for role in game.roles:
                moves = game.legal_moves(role)
                if not moves:
                    break
                joint[role] = rng.choice(moves)
            if len(joint) < len(game.roles):
                end = 'stuck'
                break
            if _RECORDERS:
                plies.append([_term(joint[r]) for r in game.roles])
            state = successor(game, state, joint)
            played += 1
        if on_game is not None:
            on_game(index, end, played)
        if _RECORDERS:
            at(game, state)
            _record(text, game, seed, index, plies, end, max_plies)
    return order, '{} random games, seed {}'.format(games, seed)


def _product(options):
    import itertools
    return itertools.product(*options)


def check(text, states, simulator=None):
    """Problems found in `states`, as strings; empty means none."""
    game = open_game(text)
    problems = []
    for state in states:
        at(game, state)
        terminal = game.is_terminal()
        legal = {r: list(game.legal_moves(r)) for r in game.roles}
        if terminal:
            for role in game.roles:
                values = goal_values(at(game, state), role)
                if len(values) > 1:
                    problems.append('terminal state, {} has goal values '
                                    '{}: {}'.format(role, sorted(values),
                                                    _show(state)))
        else:
            for role, moves in legal.items():
                if not moves:
                    problems.append('non-terminal state, {} has no legal '
                                    'move: {}'.format(role, _show(state)))
        if simulator is None:
            continue
        if simulator.terminal(state) != terminal:
            problems.append('ending differs (gdl {}): {}'.format(
                terminal, _show(state)))
            continue
        if terminal:
            want = simulator.goals(state)
            for role in game.roles:
                got = goal_values(at(game, state), role)
                if got != want[role]:
                    problems.append('goal of {} differs (gdl {}, sim {}): '
                                    '{}'.format(role, sorted(got),
                                                sorted(want[role]),
                                                _show(state)))
            continue
        for role in game.roles:
            want = sorted(simulator.legal(state, role), key=repr)
            got = sorted(legal[role], key=repr)
            if got != want:
                problems.append('legal moves of {} differ: gdl {} sim {}: '
                                '{}'.format(role, got, want, _show(state)))
        for joint in _product([legal[r] for r in game.roles]):
            moves = dict(zip(game.roles, joint))
            got = successor(game, state, moves)
            want = simulator.next(state, moves)
            if got != want:
                problems.append('successor of {} differs: gdl-only {} '
                                'sim-only {}'.format(
                                    moves, sorted(got - want),
                                    sorted(want - got)))
    return problems


def _term(term):
    """A ground term in infix: ('cell', '2', ('h', '1', '1')) is
    cell(2,h(1,1)). Recursive, so nested terms format too (#372: the
    flat join raised TypeError on a fact such as drawn(h(1,1)))."""
    if isinstance(term, tuple):
        return '{}({})'.format(term[0], ','.join(_term(t) for t in term[1:]))
    return term


def _show(state):
    return ' '.join(sorted(_term(f) for f in state))


def main(argv=None):
    from lgref.bench.simulators import SIMULATORS

    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('game')
    parser.add_argument('--exhaustive', action='store_true')
    parser.add_argument('--limit', type=int, default=100000)
    parser.add_argument('--games', type=int, default=200)
    parser.add_argument('--seed', type=int, default=0)
    args = parser.parse_args(argv)
    with open(game_path(args.game)) as handle:
        text = handle.read()
    states, mode = walk(text, exhaustive=args.exhaustive, limit=args.limit,
                        games=args.games, seed=args.seed)
    print('{}: {} states ({})'.format(args.game, len(states), mode),
          flush=True)
    factory = SIMULATORS.get(args.game)
    problems = check(text, states, factory() if factory else None)
    for line in problems[:20]:
        print('  ' + line)
    print('{} problems; simulator {}'.format(
        len(problems), 'compared' if factory else 'not available'))
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
