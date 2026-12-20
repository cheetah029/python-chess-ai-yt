"""Reference variants and behavioural probes for the Paper A benchmark.

WHAT THESE ARE. A REFERENCE VARIANT is a prespecified change to a game,
written as exact text edits to its description: "disable diagonal
captures in Breakthrough". A PROBE is an executable statement of what
that change must and must not do: a state, optionally a joint move
played from it, and the expected legal moves, ending, payoff or facts.

    a  with an enemy pawn on the diagonal destination, the capture is
       illegal                                        (role: changed)
    b  with that destination empty, the diagonal move is still legal
                                                      (role: unchanged)

Every probe must hold in the reference variant. A `changed` probe must
FAIL in the unmodified game -- otherwise it does not test the change --
and an `unchanged` probe must hold there too, so it guards against
collateral damage. `check_references` enforces all three, and the tests
run it, so a probe that stops discriminating fails the build.

WHO WROTE THEM. The variants and probes are written by Claude, the same
author as the identification method, from the rules each game states.
That is a circularity the user must review: an author who knows how the
method groups statements could, even without meaning to, choose changes
it handles well. They are kept here, in `lgref/bench/variants/`, outside
`lgref/identify/`, and nothing in the method reads them.

HOW A CANDIDATE IS SCORED. `run_probes(text, change)` evaluates one
change's probes against ANY description -- the reference variant, the
unmodified game, or an intervention a grouping method generated -- and
reports each probe as passed or failed with the reason. A description
that does not load fails every probe, with that reason.

EXPECTATIONS: `legal` (with `is`), `moves` / `are` (the exact set),
`terminal`, `goal` (exactly one value), `goals` / `are` (every goal
value, possibly none: a removed payoff, #505) and `holds` (with `is`).

FULL COVERAGE (#505). `load_full_variants` reads a second, separate
set, `variants_full/`: one blind reference removal per rule of every
dev and test sheet (docs/paper-a/reference-coverage.md).
"""

import os

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
VARIANT_DIR = os.path.join(HERE, 'variants')

ROLES = ('changed', 'unchanged')


class Change(object):
    __slots__ = ('game', 'id', 'summary', 'edits', 'probes', 'kind')

    def __init__(self, game, spec):
        self.game = game
        self.id = spec['id']
        self.summary = spec['summary']
        self.kind = spec.get('kind', 'targeted')
        self.edits = spec.get('edits', [])
        self.probes = spec['probes']

    def __repr__(self):
        return '<Change {}:{}>'.format(self.game, self.id)


def load_variants(game):
    """(metadata, [Change]) for one game, from its YAML file."""
    from lgref.bench.catalog import resource_path
    path = resource_path('variants', game, game + '.yaml',
                         os.path.join(VARIANT_DIR, game + '.yaml'))
    with open(path) as handle:
        data = yaml.safe_load(handle)
    if data.get('game') != game:
        raise ValueError('{} declares game {!r}'.format(path,
                                                        data.get('game')))
    return data, [Change(game, spec) for spec in data['changes']]


def games_with_variants():
    """Games with targeted variants, as `load_variants` reads them.

    Under `catalog.as_of(...)` a frozen game counts only if its frozen
    copy has a variants file: a record made before a change saw the
    game's variants as they were then, and a game that had none then
    (drop-three before #567, frozen at 'before579') is not listed, so
    `load_variants` never meets a missing frozen file."""
    from lgref.bench.catalog import FROZEN_COPIES, frozen_stage, \
        resource_path
    names = {name[:-5] for name in os.listdir(VARIANT_DIR)
             if name.endswith('.yaml')}
    names |= {game for games in FROZEN_COPIES.values() for game in games
              if frozen_stage(game)}
    return sorted(
        game for game in names
        if os.path.exists(resource_path(
            'variants', game, game + '.yaml',
            os.path.join(VARIANT_DIR, game + '.yaml'))))


def apply_edits(text, edits):
    """The description with each edit applied.

    Each edit's `replace` text (or `remove`, which replaces with nothing)
    must occur EXACTLY ONCE, so an edit can never silently miss after the
    game is edited, nor hit two places.
    """
    for edit in edits:
        if 'remove' in edit:
            old, new = edit['remove'], ''
        else:
            old, new = edit['replace'], edit['with']
        count = text.count(old)
        if count != 1:
            raise ValueError('edit expects {!r} exactly once, found {}'
                             .format(old, count))
        text = text.replace(old, new)
    return text


def variant_text(base_text, change):
    return apply_edits(base_text, change.edits)


# ---- terms -------------------------------------------------------------

def _term(text):
    """One ground term written in infix, as the game engine holds it."""
    from ggp.infix import parse_infix
    forms = parse_infix(str(text))
    if len(forms) != 1:
        raise ValueError('expected one term, got {!r}'.format(text))
    term = forms[0]
    if isinstance(term, tuple) and len(term) == 1:
        return term[0]
    return term


def _terms(text):
    """Space-separated ground terms (no term contains a space)."""
    return [_term(t) for t in str(text).split()]


def _fact(term):
    """A state fact as the engine holds it. A fact of no arguments, such
    as `dealing`, is held as the 1-tuple ('dealing',), while `_term`
    unwraps it to the bare string (right for moves such as `noop`), so a
    probe could neither put such a fact in a state nor test it (#505)."""
    return (term,) if isinstance(term, str) else term


def _state(facts):
    return set(_fact(t) for t in _terms(facts))


def _role_and(text):
    """'white move(2,2,3,3)' -> ('white', 'move(2,2,3,3)')."""
    role, _, rest = str(text).partition(' ')
    return role, rest.strip()


# ---- evaluation --------------------------------------------------------

def _open(text):
    from ggp.game import GGPGame
    return GGPGame(text)


def _goal_values(game, role):
    from lgref.bench.wellformed import goal_values
    return goal_values(game, role)


def _check(game, expectation):
    """(ok, reason) for one expectation in the game's current state."""
    if 'legal' in expectation:
        role, move = _role_and(expectation['legal'])
        want = bool(expectation.get('is', True))
        got = _term(move) in game.legal_moves(role)
        return got == want, 'legal({}, {}) is {}'.format(role, move, got)
    if 'terminal' in expectation:
        want = bool(expectation['terminal'])
        got = game.is_terminal()
        return got == want, 'terminal is {}'.format(got)
    if 'goal' in expectation:
        role, value = _role_and(expectation['goal'])
        got = _goal_values(game, role)
        return got == {int(value)}, 'goal({}) is {}'.format(role,
                                                            sorted(got))
    if 'goals' in expectation:
        # The full set of goal values, which may be empty (#505): a
        # removed payoff leaves a role with none.
        role = expectation['goals']
        want = set(int(v) for v in str(expectation.get('are') or '')
                   .split())
        got = _goal_values(game, role)
        return got == want, 'goal values of {} are {}'.format(
            role, sorted(got))
    if 'holds' in expectation:
        want = bool(expectation.get('is', True))
        got = _fact(_term(expectation['holds'])) in game.state
        return got == want, '{} holds: {}'.format(expectation['holds'], got)
    if 'moves' in expectation:
        role = expectation['moves']
        want = sorted(_terms(expectation['are']), key=repr)
        got = sorted(game.legal_moves(role), key=repr)
        return got == want, 'legal moves of {}: {}'.format(role, got)
    raise ValueError('unknown expectation {!r}'.format(expectation))


def run_probe(game, probe):
    """(passed, reason) for one probe on an opened game."""
    # `at` also resets a GDL-III game's play history (#513), so a probe
    # never inherits the history of the probe run before it.
    from lgref.bench import wellformed
    wellformed.at(game, _state(probe['state']))
    play = probe.get('play')
    if play:
        moves = dict((role, _term(move)) for role, _, move in
                     (item.partition('=') for item in str(play).split()))
        for role, move in sorted(moves.items()):
            if move not in game.legal_moves(role):
                return False, 'cannot play {}: not legal for {}'.format(
                    move, role)
        game.step(moves)
    for expectation in probe['expect']:
        ok, reason = _check(game, expectation)
        if not ok:
            return False, reason
    return True, 'ok'


def run_probes(text, change):
    """{probe id: (passed, reason)} for every probe of `change`."""
    try:
        game = _open(text)
    except Exception as exc:                       # noqa: BLE001
        reason = 'does not load: {}: {}'.format(type(exc).__name__, exc)
        return {p['id']: (False, reason) for p in change.probes}
    out = {}
    for probe in change.probes:
        try:
            out[probe['id']] = run_probe(game, probe)
        except Exception as exc:                   # noqa: BLE001
            out[probe['id']] = (False, 'error: {}: {}'.format(
                type(exc).__name__, exc))
    return out


def check_references(game_name, base_text=None):
    """Problems with one game's reference variants, as strings.

      - an edit that does not apply exactly once
      - a probe that fails in its own reference variant
      - a `changed` probe that PASSES in the unmodified game
      - an `unchanged` probe that fails in the unmodified game
      - a change with no `changed` probe, unless it is declared a
        `no_effect` change (its correct effect is none at all)
    """
    from lgref.bench.catalog import game_path

    if base_text is None:
        with open(game_path(game_name)) as handle:
            base_text = handle.read()
    _meta, changes = load_variants(game_name)
    return _check_changes(changes, base_text)


def _check_changes(changes, base_text):
    """The problems `check_references` reports, for any list of changes."""
    problems = []
    seen = set()
    for change in changes:
        if change.id in seen:
            problems.append('{}: duplicate change id'.format(change.id))
        seen.add(change.id)
        roles = [p.get('role') for p in change.probes]
        for probe, role in zip(change.probes, roles):
            if role not in ROLES:
                problems.append('{}/{}: role {!r} is not one of {}'.format(
                    change.id, probe['id'], role, ROLES))
        if change.kind == 'no_effect':
            if 'changed' in roles:
                problems.append('{}: a no_effect change cannot have a changed '
                                'probe'.format(change.id))
        elif 'changed' not in roles:
            problems.append('{}: no changed probe, so nothing tests the '
                            'change'.format(change.id))
        try:
            text = variant_text(base_text, change)
        except ValueError as exc:
            problems.append('{}: {}'.format(change.id, exc))
            continue
        on_variant = run_probes(text, change)
        on_base = run_probes(base_text, change)
        for probe in change.probes:
            pid = probe['id']
            ok, reason = on_variant[pid]
            if not ok:
                problems.append('{}/{}: fails in the reference variant: {}'
                                .format(change.id, pid, reason))
            base_ok, base_reason = on_base[pid]
            if probe.get('role') == 'changed' and base_ok:
                problems.append('{}/{}: a changed probe that also holds in '
                                'the unmodified game tests nothing'.format(
                                    change.id, pid))
            if probe.get('role') == 'unchanged' and not base_ok:
                problems.append('{}/{}: an unchanged probe that fails in '
                                'the unmodified game: {}'.format(
                                    change.id, pid, base_reason))
    return problems


# ---- full-coverage reference variants (#505) ---------------------------
#
# The variants above are TARGETED: a few chosen changes per game. The
# full-coverage set gives EVERY rule of every development and test
# game's reference sheet one reference removal ("the game without rule
# X"), so that any group a method displays can be compared with the
# removal of its closest rule. It was written BLIND, by a fresh Claude
# agent that had seen no grouping and no result (docs/paper-a/
# reference-coverage.md), and it lives in its own directory, read only
# by the functions below, so that every runner and saved result that
# reads `variants/` is unchanged.

FULL_VARIANT_DIR = os.path.join(HERE, 'variants_full')

#: `coverage`: THE reference removal of one rule. `alternative`: a
#: predeclared second reading of the same rule (its granularity, or what
#: "without X" means, is genuinely ambiguous). `no_effect`: a coverage
#: variant of a rule whose removal changes no play.
FULL_KINDS = ('coverage', 'alternative', 'no_effect')


class FullChange(Change):
    """A full-coverage variant: a `Change` that names its rule."""

    __slots__ = ('rule', 'alternative_for', 'reuses')

    def __init__(self, game, spec):
        Change.__init__(self, game, spec)
        self.rule = spec['rule']
        self.alternative_for = spec.get('alternative_for')
        self.reuses = spec.get('reuses')

    def __repr__(self):
        return '<FullChange {}:{} ({})>'.format(
            self.game, self.id, self.rule)


def load_full_variants(game):
    """(metadata, [FullChange]) for one game's full-coverage variants.

    The metadata holds `rules` (every rule of the sheet, `setup`
    excluded), `not_covered` ({rule: reason}) and `targeted` ({rule:
    id of the targeted variant that removes it}, where one exists).
    """
    from lgref.bench.catalog import resource_path
    path = resource_path('variants_full', game, game + '.yaml',
                         os.path.join(FULL_VARIANT_DIR, game + '.yaml'))
    with open(path) as handle:
        data = yaml.safe_load(handle)
    if data.get('game') != game:
        raise ValueError('{} declares game {!r}'.format(path,
                                                        data.get('game')))
    return data, [FullChange(game, spec)
                  for spec in data.get('changes') or []]


def games_with_full_variants():
    return sorted(name[:-5] for name in os.listdir(FULL_VARIANT_DIR)
                  if name.endswith('.yaml'))


def check_full_references(game_name, base_text=None):
    """`check_references` for the full-coverage set, plus its own
    bookkeeping: every change names a rule of the file's list, has a
    known kind, and an alternative names the rule it is an alternative
    for."""
    from lgref.bench.catalog import game_path

    if base_text is None:
        with open(game_path(game_name)) as handle:
            base_text = handle.read()
    meta, changes = load_full_variants(game_name)
    rules = set(meta.get('rules') or [])
    problems = []
    for change in changes:
        if change.kind not in FULL_KINDS:
            problems.append('{}: kind {!r} is not one of {}'.format(
                change.id, change.kind, FULL_KINDS))
        if change.rule not in rules:
            problems.append('{}: rule {!r} is not in the rule list'.format(
                change.id, change.rule))
        if (change.kind == 'alternative') != bool(change.alternative_for):
            problems.append('{}: an alternative, and only an alternative, '
                            'names alternative_for'.format(change.id))
        if change.alternative_for and change.alternative_for != change.rule:
            problems.append('{}: alternative_for {!r} is not its rule {!r}'
                            .format(change.id, change.alternative_for,
                                    change.rule))
    return problems + _check_changes(changes, base_text)
