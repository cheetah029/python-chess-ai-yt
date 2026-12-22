"""Behaviour of a description over a fixed state set, and agreement of a
candidate intervention with a reference variant.

THE STATE SET S (docs/paper-a/protocol.md, fixed before any candidate is
scored): the probe states; every reachable state where that is under
`EXHAUSTIVE_LIMIT`; otherwise the states of `BASE_GAMES` seeded random
games of the unmodified game plus `VARIANT_GAMES` of each reference
variant, so states only a variant reaches are in S too.

BEHAVIOUR is a set of ATOMS evaluated at every state of S:

  legal(s, role, move)   is `move` legal for `role` in s
  next(s, joint)         the successor of a joint move (for joint moves
                         legal in every description compared), held as
                         a 128-bit digest of the state (#589)
  terminal(s)            does s end the game
  goal(s, role)          the goal values (at states terminal in every
                         description compared)
  sees(s, joint, role)   what `role` is told when `joint` is played at s
                         (GDL-II percepts; evaluated and compared exactly
                         where `next` is). Games without `sees` have none
                         (#565: a change to what a player is told is a
                         rule change, and was invisible before).

AGREEMENT. An atom is CHANGED by a description if its value differs
from the unmodified game's. A candidate's change is CORRECT if its value
equals the reference variant's. precision = correct / changed by the
candidate, recall = correct / changed by the reference. A `None` is "not
measurable" (nothing changed on that side), never a zero.

VALIDITY. A description is a valid game on S when it loads, every role
has a legal move in the initial state, and no state of S or of
`VALIDITY_GAMES` seeded random games of the description itself is
non-terminal with a role that has no legal move, or terminal with two
goal values for one role -- where the unmodified game is not already
ill-formed in the same way at that state (see `validity`).
"""

import hashlib
import itertools
import re

from lgref.bench import probes as _probes
from lgref.bench import wellformed

EXHAUSTIVE_LIMIT = 10000
BASE_GAMES = 200
VARIANT_GAMES = 50
VALIDITY_GAMES = 40

#: The stop of a random game of a rule-removed variant, which may never
#: end (the state sets of #627 and #630), as a multiple of L, the
#: longest of the base description's `BASE_GAMES` random games (seed 0)
#: played to their natural end
#: (#627, #630). It is a variant stop, not a cap: the base games, the
#: real game, are never cut.
VARIANT_STOP = 2

#: The stop of `validity`'s own-play games of a candidate, as a multiple
#: of the base description's L (#630): 4, the smallest multiplier at
#: which every measured validity verdict settled on the development
#: games (2, 4, 8 and 32 x L and max(200, 2 x L) compared;
#: docs/paper-a/issue-630-own-play-stop.md). At 2 x L, three of
#: homestead's removals met no late defect and one rule's outcome moved.
OWN_PLAY_STOP = 4

#: Records made before #630 read the old limit (every random game of
#: `state_set` and of `validity`'s own play stopped at 200 plies) under
#: `catalog.as_of('before630')`; 'before627' implies it (#627 came first).
OLD_STAGES = ('before627', 'before630')


def old_sampler():
    """Is a stage in force under which random games stop at 200 plies?"""
    from lgref.bench import catalog
    return any(catalog.stage_in_force(stage) for stage in OLD_STAGES)


#: {(description id, BASE_GAMES): L}, so L is measured once per
#: description (`longest_base_game`, `state_set`).
_LONGEST = {}


def longest_base_game(base_text):
    """L: the longest of `BASE_GAMES` random games (seed 0) of the base
    description, each played to its natural end."""
    key = (wellformed.description_id(base_text), BASE_GAMES)
    if key not in _LONGEST:
        lengths = []
        wellformed.walk(base_text, games=BASE_GAMES, seed=0,
                        max_plies=None, keep=False,
                        on_game=lambda _i, _e, moves: lengths.append(moves))
        _LONGEST[key] = max(lengths)
    return _LONGEST[key]


def own_play_stop(base_text):
    """The stop, in moves, of `validity`'s own-play games of a candidate
    built on `base_text`: `OWN_PLAY_STOP` x L (#630); None under an old
    stage (they then stop at 200 plies, as before)."""
    if old_sampler():
        return None
    return OWN_PLAY_STOP * longest_base_game(base_text)


def state_set(game, base_text=None):
    """(sorted list of states, description of how S was built)."""
    from lgref.bench.catalog import game_path

    if base_text is None:
        with open(game_path(game)) as handle:
            base_text = handle.read()
    states = set()
    _meta, changes = _probes.load_variants(game)
    for change in changes:
        for probe in change.probes:
            states.add(frozenset(_probes._state(probe['state'])))
    found, mode = wellformed.walk(base_text, exhaustive=True,
                                  limit=EXHAUSTIVE_LIMIT)
    if mode == 'exhaustive':
        states.update(found)
        how = 'probes + all {} reachable states'.format(len(found))
    elif not old_sampler():
        texts = [_probes.variant_text(base_text, c) for c in changes]
        base_states, variant_states = set(), set()

        def visit_base(_i, _ply, state):
            base_states.add(state)

        lengths = []
        wellformed.walk(base_text, games=BASE_GAMES, seed=0,
                        max_plies=None, keep=False, on_state=visit_base,
                        on_game=lambda _i, _e, moves: lengths.append(moves))
        longest = max(lengths)
        _LONGEST[(wellformed.description_id(base_text), BASE_GAMES)] = \
            longest
        stop = VARIANT_STOP * longest
        ended = [0, 0]

        def count(_i, end, _moves):
            ended[0] += end != 'max_plies'
            ended[1] += 1

        for text in texts:
            wellformed.walk(text, games=VARIANT_GAMES, seed=1,
                            max_plies=stop + 1, keep=False,
                            on_state=lambda _i, _p, st: variant_states.add(
                                st), on_game=count)
        states |= base_states | variant_states
        how = ('probes + {} base random games to their natural end ({} '
               'states, longest {} moves) + {} per variant, stopped after '
               '{} x {} = {} moves ({} states; {} of {} ended)'.format(
                   BASE_GAMES, len(base_states), longest, VARIANT_GAMES,
                   VARIANT_STOP, longest, stop, len(variant_states),
                   ended[0], ended[1]))
    else:
        found, _m = wellformed.walk(base_text, games=BASE_GAMES, seed=0)
        states.update(found)
        n_base = len(found)
        n_variant = 0
        for change in changes:
            text = _probes.variant_text(base_text, change)
            more, _m = wellformed.walk(text, games=VARIANT_GAMES, seed=1)
            n_variant += len(more)
            states.update(more)
        how = ('probes + {} base random games ({} states) + {} per variant '
               '({} states)'.format(BASE_GAMES, n_base, VARIANT_GAMES,
                                    n_variant))
    # A GDL-III position also carries its history (#513): two positions
    # may share their facts, so the history breaks the tie. For GDL-I
    # and GDL-II every history is empty and the order is unchanged.
    ordered = sorted(states, key=lambda s: (
        sorted(map(repr, s)), repr(getattr(s, 'history', ()))))
    return ordered, how


def successor_key(state):
    """A 128-bit digest standing for a successor state (#589).

    Successor states are only ever compared for equality (here and in
    `ablation_metrics.atoms`), so a digest of the state's canonical form
    gives the same answers as the state itself, barring a collision
    (probability about n**2 / 2**129 for n distinct states). Storing
    the full state cost about 11.5 KB per state and made the removal
    check of large games need tens of GB. A GDL-III `Position` includes
    its play history. A value that is already a digest passes through,
    so behaviours made before this change compare correctly."""
    if isinstance(state, bytes):
        return state
    facts = sorted(repr(fact) for fact in state)
    history = getattr(state, 'history', None)
    text = repr((facts, history)) if history is not None else repr(facts)
    return hashlib.blake2b(text.encode('utf-8'), digest_size=16).digest()


class Behaviour(object):
    """Atoms of one description over S. `loads` False means none."""

    __slots__ = ('loads', 'error', 'legal', 'terminal', 'goal', 'next',
                 'sees', 'roles', 'own_stop')

    def __init__(self):
        self.loads = False
        self.error = None
        self.legal = {}      # (s, role) -> frozenset of moves
        self.terminal = {}   # s -> bool
        self.goal = {}       # (s, role) -> frozenset of values
        self.next = {}       # (s, joint) -> successor_key(state)
        self.sees = {}       # (s, joint, role) -> frozenset of percepts
        self.roles = ()
        # set on a base description's behaviour: `own_play_stop` (#630)
        self.own_stop = None


_SEES = re.compile(r'(?<![A-Za-z0-9_])sees\s*\(')


def has_percepts(text):
    """Does the description define `sees` (GDL-II percepts)? Comments
    (`%` infix, `;` prefix) are ignored; `(sees` is the prefix form."""
    body = '\n'.join(re.split(r'[%;]', line, maxsplit=1)[0]
                     for line in text.splitlines())
    return bool(_SEES.search(body)) or '(sees ' in body


def behaviour(text, states, successor_view=None):
    """The atoms of `text` at each state of `states` (by index).

    Successor states are kept only as digests (#589), so anything that
    must compare them in another vocabulary (a scrambled description's
    states renamed back, `experiments._evaluate_rewritten`) passes that
    mapping as `successor_view`; it is applied before the digest."""
    game, out = open_for_behaviour(text)
    if game is not None:
        behaviour_at(game, text, states, out, successor_view=successor_view)
    return out


def open_for_behaviour(text):
    """(game, empty Behaviour): the game is None, and the Behaviour says
    why, when the description does not load. With `behaviour_at`, a
    description's behaviour is built chunk by chunk over one opened game
    (#627); `behaviour` is the same two calls over all of S at once."""
    out = Behaviour()
    try:
        game = wellformed.open_game(text)
    except Exception as exc:                       # noqa: BLE001
        out.error = '{}: {}'.format(type(exc).__name__, exc)
        return None, out
    out.loads = True
    out.roles = tuple(game.roles)
    return game, out


def behaviour_at(game, text, states, out, start=0, successor_view=None):
    """Add the atoms at `states` to `out`, the state at position i of
    `states` being state `start + i` of S. Every atom is keyed by its
    state's index, so the atoms of S are the union of the atoms of its
    chunks, and `out.error` is the last error met, as over S at once."""
    percepts = has_percepts(text)
    for offset, state in enumerate(states):
        index = start + offset
        try:
            wellformed.at(game, state)
            terminal = game.is_terminal()
            out.terminal[index] = terminal
            legal = {}
            for role in game.roles:
                legal[role] = frozenset(game.legal_moves(role))
                out.legal[(index, role)] = legal[role]
            if terminal:
                for role in game.roles:
                    out.goal[(index, role)] = frozenset(
                        wellformed.goal_values(wellformed.at(game, state),
                                               role))
                continue
            for joint in itertools.product(
                    *[sorted(legal[r], key=repr) for r in game.roles]):
                moves = dict(zip(game.roles, joint))
                if percepts:
                    wellformed.at(game, state)
                    for role in game.roles:
                        out.sees[(index, joint, role)] = frozenset(
                            game.percepts(role, moves))
                successor = wellformed.successor(game, state, moves)
                if successor_view is not None:
                    successor = successor_view(successor)
                out.next[(index, joint)] = successor_key(successor)
        except Exception as exc:                   # noqa: BLE001
            out.error = 'state {}: {}: {}'.format(index, type(exc).__name__,
                                                  exc)
    return out


def _atoms(base, ref, cand):
    """Every atom compared, with its value in each description."""
    rows = []
    for key in sorted(set(base.terminal) & set(ref.terminal)
                      & set(cand.terminal)):
        rows.append((('terminal', key), base.terminal[key],
                     ref.terminal[key], cand.terminal[key]))
    for key in sorted(set(base.legal) | set(ref.legal) | set(cand.legal),
                      key=repr):
        moves = (base.legal.get(key, frozenset())
                 | ref.legal.get(key, frozenset())
                 | cand.legal.get(key, frozenset()))
        for move in sorted(moves, key=repr):
            rows.append((('legal', key, move),
                         move in base.legal.get(key, ()),
                         move in ref.legal.get(key, ()),
                         move in cand.legal.get(key, ())))
    for key in sorted(set(base.next) & set(ref.next) & set(cand.next),
                      key=repr):
        rows.append((('next', key), successor_key(base.next[key]),
                     successor_key(ref.next[key]),
                     successor_key(cand.next[key])))
    for key in sorted(set(base.goal) & set(ref.goal) & set(cand.goal),
                      key=repr):
        rows.append((('goal', key), base.goal[key], ref.goal[key],
                     cand.goal[key]))
    # Percepts are compared where successors are (joint moves legal in
    # every description). A description with no percept for a key tells
    # nothing there: the empty set, so removing a `sees` rule is visible.
    joints = set(base.next) & set(ref.next) & set(cand.next)
    none = frozenset()
    for key in sorted({k for d in (base, ref, cand) for k in _sees(d)
                       if k[:2] in joints}, key=repr):
        rows.append((('sees', key), _sees(base).get(key, none),
                     _sees(ref).get(key, none), _sees(cand).get(key, none)))
    return rows


def _sees(beh):
    """Percept atoms; a Behaviour pickled before #565 has none."""
    return getattr(beh, 'sees', None) or {}


def agreement(base, ref, cand):
    """Precision, recall and F1 of the candidate's behavioural change
    against the reference variant's, over the atoms of S. How EXACT a
    candidate is, and its collateral damage, are counted by
    `lgref.bench.ablation_metrics` -- one definition, used everywhere
    (#363)."""
    if not cand.loads:
        changed_ref = sum(1 for _a, b, r, _c in _atoms(base, ref, ref)
                          if r != b)
        return {'precision': None,
                'recall': 0.0 if changed_ref else None, 'f1': None,
                'changed_ref': changed_ref, 'changed_cand': None,
                'correct': 0, 'unintended': None, 'missed': changed_ref}
    changed_ref = changed_cand = correct = unintended = 0
    for _atom, b, r, c in _atoms(base, ref, cand):
        if r != b:
            changed_ref += 1
        if c != b:
            changed_cand += 1
            if c == r:
                correct += 1
            else:
                unintended += 1
    precision = correct / float(changed_cand) if changed_cand else None
    recall = correct / float(changed_ref) if changed_ref else None
    if precision is None or recall is None:
        f1 = None
    elif precision + recall:
        f1 = 2 * precision * recall / (precision + recall)
    else:
        f1 = 0.0
    return {'precision': precision, 'recall': recall, 'f1': f1,
            'changed_ref': changed_ref, 'changed_cand': changed_cand,
            'correct': correct, 'unintended': unintended,
            'missed': changed_ref - correct}


def changes_anything(base, cand):
    """Does the candidate differ from the unmodified game anywhere on S?"""
    if not cand.loads:
        return True
    return any(b != c for _a, b, _r, c in _atoms(base, base, cand))


def _defects(beh):
    """{(state index, kind, role)} where a description is ill-formed."""
    out = set()
    for (index, role), moves in beh.legal.items():
        if not moves and not beh.terminal[index]:
            out.add((index, 'no legal move', role))
    for (index, role), values in beh.goal.items():
        if len(values) > 1:
            out.add((index, 'two goal values', role))
    return out


def validity(text, states, cand=None, base=None, own_stop=None):
    """(valid, reason). `cand` reuses an already computed Behaviour.

    S holds probe states that the unmodified game never reaches, and the
    unmodified game can be ill-formed there (a far-row pawn with its own
    side to move, say). A defect the candidate shares with `base` at the
    same state is inherited, not caused, so only defects `base` does not
    have count against the candidate.

    `own_stop` is the stop of the candidate's own-play games
    (`own_play_stop` of the base description, #630), by default `base`'s
    own; it must be known unless an old stage is in force (they then
    stop at 200 plies).
    """
    cand = cand or behaviour(text, states)
    if own_stop is None and base is not None:
        own_stop = getattr(base, 'own_stop', None)
    inherited = _defects(base) if base is not None else set()
    return validity_from(text, cand.loads, cand.error,
                         first_caused(_defects(cand) - inherited),
                         base.roles if base is not None else None,
                         own_stop=own_stop)


def first_caused(caused):
    """The first of a set of caused defects, as `validity` reports it,
    or None. The first over S is the first of the chunks' firsts."""
    return min(caused, key=lambda d: (d[0], d[1], repr(d[2])),
               default=None)


def validity_from(text, loads, error, caused, base_roles=None,
                  own_stop=None):
    """`validity` from what it reads of the candidate's behaviour:
    whether it loads, its last error, and its first caused defect
    (`first_caused`), so a behaviour built chunk by chunk (#627) gives
    the same verdict as one built whole."""
    if not loads:
        return False, 'does not load: ' + (error or '')
    if error:
        return False, error
    game = wellformed.open_game(text)
    if base_roles is not None and tuple(game.roles) != tuple(base_roles):
        return False, 'roles changed: {} -> {}'.format(
            list(base_roles), list(game.roles))
    if not game.roles:
        return False, 'no roles'
    if game.is_terminal():
        return False, 'the start state is already terminal'
    for role in game.roles:
        if not game.legal_moves(role):
            return False, 'no legal move for {} at the start'.format(role)
    if caused is not None:
        index, kind, role = caused
        return False, 'state {}: {} has {}'.format(
            index, role, 'no legal move' if kind == 'no legal move'
            else 'two goal values')
    if own_stop is None and not old_sampler():
        raise ValueError('validity needs own_stop (own_play_stop of the '
                         'base description, #630)')
    plies = 200 if own_stop is None else own_stop + 1
    try:
        own, _mode = wellformed.walk(text, games=VALIDITY_GAMES, seed=7,
                                     max_plies=plies)
        problems = wellformed.check(text, own)
    except Exception as exc:                       # noqa: BLE001
        return False, 'own play fails: {}: {}'.format(
            type(exc).__name__, exc)
    if problems:
        return False, 'own play: ' + problems[0]
    return True, 'ok'
