"""Consequences armed against a move (#460), `lgref.experiments.armed`.

Declared before the code in `docs/armed-relaxations-declaration.md`.
These are its section 8: hand-built Royal Chess positions whose pin
counts are known, a second game written for the purpose, two modified
Royal Chess rules, the games where the relaxation must change nothing,
and on-demand evaluation against forward evaluation.

A GDL state here is a set of fluent tuples, exactly as
`gdl_engine.engine_facts` produces them; only the fluents a case needs
are given.
"""

import os
import random
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [ROOT, os.path.join(ROOT, 'src')]

from lgref.experiments import armed, gdl  # noqa: E402

INTEGRATED = os.path.join(ROOT, 'docs', 'gdl', 'integrated.gdl')
WATCHERS = os.path.join(HERE, 'gdl', 'watchers.gdl')
ROLES = ('black', 'white')
PIN = 'armed:reactive_armed|move.'


def _kb(path):
    from ggp.game import GGPGame

    return GGPGame.from_file(path)._rules_kb


_COMPILED = {}


def _armed(path=INTEGRATED):
    if path not in _COMPILED:
        _COMPILED[path] = armed.Armed(_kb(path), ROLES)
    return _COMPILED[path]


def _state(*pieces, extra=()):
    """`pieces` as (square, colour, kind), e.g. ('c1', 'white',
    'bishop'); `extra` any further fluents."""
    facts = {('control', 'white')}
    for square, colour, kind in pieces:
        facts.add(('cell', square[0], square[1], colour, kind))
    facts.update(extra)
    return frozenset(facts)


def _pins(counts, role):
    return {name[len(PIN):]: value for (owner, name), value
            in counts.items() if owner == role and name.startswith(PIN)
            and value}


# ---- hand-built Royal Chess positions ------------------------------------

def test_a_piece_on_a_clear_enemy_bishop_diagonal_is_pinned_once():
    counts = _armed().counts(_state(('c1', 'white', 'bishop'),
                                    ('e3', 'black', 'king'),
                                    ('a8', 'white', 'king')))
    assert _pins(counts, 'black') == {'king': 1}
    assert _pins(counts, 'white') == {}


def test_the_owner_is_the_side_whose_move_would_be_punished():
    counts = _armed().counts(_state(('c8', 'black', 'bishop'),
                                    ('e6', 'white', 'rook'),
                                    ('h1', 'black', 'king')))
    assert _pins(counts, 'white') == {'rook': 1}
    assert _pins(counts, 'black') == {}


def test_a_blocked_diagonal_pins_nothing_beyond_the_blocker():
    # c1-d2-e3-f4-g5: the king on e3 is pinned, the pawn on g5 behind
    # it is not (the king blocks the line of sight).
    counts = _armed().counts(_state(('c1', 'white', 'bishop'),
                                    ('e3', 'black', 'king'),
                                    ('g5', 'black', 'pawn')))
    assert _pins(counts, 'black') == {'king': 1}
    # A friendly piece in between blocks it too.
    counts = _armed().counts(_state(('c1', 'white', 'bishop'),
                                    ('d2', 'white', 'pawn'),
                                    ('e3', 'black', 'king')))
    assert _pins(counts, 'black') == {}


def test_the_boulder_on_the_intersection_blocks_a_diagonal_through_it():
    # b2-c3-d4-e5-f6 crosses the centre between d4 and e5.
    pieces = (('b2', 'white', 'bishop'), ('f6', 'black', 'rook'))
    assert _pins(_armed().counts(_state(*pieces)), 'black') == {'rook': 1}
    blocked = _state(*pieces, extra={('boulder_at', 'intersection')})
    assert _pins(_armed().counts(blocked), 'black') == {}


def test_a_queen_in_bishop_form_pins_like_a_bishop():
    counts = _armed().counts(_state(
        ('c1', 'white', 'queen'), ('e3', 'black', 'knight'),
        extra={('queen_form', 'c', '1', 'bishop')}))
    assert _pins(counts, 'black') == {'knight': 1}
    counts = _armed().counts(_state(
        ('c1', 'white', 'queen'), ('e3', 'black', 'knight'),
        extra={('queen_form', 'c', '1', 'base')}))
    assert _pins(counts, 'black') == {}


def test_two_pinners_count_twice():
    counts = _armed().counts(_state(('c1', 'white', 'bishop'),
                                    ('g1', 'white', 'bishop'),
                                    ('e3', 'black', 'king')))
    assert _pins(counts, 'black') == {'king': 2}


def test_a_frozen_piece_cannot_move_so_is_not_pinned():
    """The guard keeps the legal rule's "not frozen" condition, which
    names only the origin."""
    counts = _armed().counts(_state(
        ('c1', 'white', 'bishop'), ('e3', 'black', 'rook'),
        extra={('manipulation_freeze', 'e', '3')}))
    assert _pins(counts, 'black') == {}


def test_invulnerability_does_not_unpin_a_knight():
    """Invulnerability protects a knight on the opponent's NEXT turn
    only if it holds then; the arming rule itself does not read it, so
    the relaxation counts the knight either way."""
    pieces = (('c1', 'white', 'bishop'), ('e3', 'black', 'knight'))
    plain = _armed().counts(_state(*pieces))
    shielded = _armed().counts(_state(
        *pieces, extra={('invulnerable', 'e', '3')}))
    assert _pins(plain, 'black') == _pins(shielded, 'black') == {
        'knight': 1}


def test_every_name_has_a_zero_for_every_role():
    counts = _armed().counts(_state(('a1', 'white', 'king'),
                                    ('h8', 'black', 'king')))
    names = set(name for _owner, name in counts)
    assert names == set(_armed().names)
    assert set(counts) == set((role, name) for role in ROLES
                              for name in names)
    assert not any(counts.values())


def test_the_relaxed_rules_are_read_from_the_description():
    names = set(_armed().names)
    for piece in ('king', 'queen', 'rook', 'knight', 'bishop', 'pawn'):
        assert PIN + piece in names
    # The moving piece's own fluents carried along with it are not a
    # consequence ABOUT anything else.
    assert not any(name.startswith('armed:queen_royal|move')
                   for name in names)
    assert not any(name.startswith('armed:cell|move')
                   for name in names)
    # Nor is the queen's own form read again at its own square (the same
    # fluent instance as the guard's `queen_form(FF,FR,base)`).
    assert not any(name.startswith('armed:queen_form|move')
                   for name in names)


# ---- the engine path -------------------------------------------------------

def _engines(count=3, plies=60, every=6, seed=2):
    from experiments.variants import make_engine
    from lgref.experiments.fastcopy import clone
    from lgref.experiments.random_play import build

    out = []
    for game in range(count):
        engine = make_engine('full', max_turns=10 ** 9)
        mover = build('random', random.Random(seed + game), 0)
        for ply in range(plies):
            turns = engine.get_all_legal_turns()
            if not turns or engine.is_game_over():
                break
            engine.execute_turn(mover.choose_turn(turns, engine))
            if ply % every == 0 and not engine.is_game_over():
                out.append(clone(engine))
    return out


def test_on_demand_equals_forward():
    """The on-demand program is a speed-up only: the same counts as
    evaluating every relation forward, on random-play positions."""
    from lgref.experiments import gdl_engine

    compiled = _armed()
    checked = 0
    for engine in _engines():
        facts = gdl_engine.engine_facts(engine)
        assert (compiled.counts(facts)
                == compiled.counts(facts, program=compiled.forward))
        checked += 1
    assert checked >= 20


def test_every_join_order_gives_the_same_groundings():
    """The calibrated join order is a speed-up only: each relaxed rule
    compiled in every order derives the same answers on every state."""
    from ggp import fast

    from lgref.experiments import gdl_engine

    compiled = armed.Armed(_kb(INTEGRATED), ROLES)
    for engine in _engines(count=2):
        state = frozenset(gdl_engine.engine_facts(engine))
        for variants in compiled._rules:
            answers = []
            for rule in variants:
                model = compiled.program.state_model(state)
                out = set()
                rule(model.rel, fast._Bound(model, compiled.program),
                     fast._EMPTY, out, None)
                answers.append(out)
            assert all(a == answers[0] for a in answers)


def test_calibration_happens_and_changes_no_count():
    from lgref.experiments import gdl_engine

    compiled = armed.Armed(_kb(INTEGRATED), ROLES)
    states = [gdl_engine.engine_facts(e) for e in _engines()]
    assert len(states) > compiled.CALIBRATE
    before = [compiled.counts(s) for s in states]
    assert compiled._choice is not None
    assert any(compiled._choice)            # some rule runs reordered
    assert [compiled.counts(s) for s in states] == before


def test_the_engine_extractor_adds_the_armed_counts():
    from lgref.experiments import gdl_engine
    from lgref.experiments.features import royal_chess_extractor

    engine = _engines(count=1)[-1]
    plain = gdl_engine.features(engine)
    both = gdl_engine.features_armed(engine)
    assert set(both) - set(plain) == set(
        (role, name) for role in ROLES for name in _armed().names)
    assert all(both[key] == value for key, value in plain.items())
    extractor = royal_chess_extractor({'extractor': 'gdl_engine+armed'})
    assert extractor(engine) == both


def test_a_pin_on_a_real_engine_position():
    """Through the engine-to-GDL converter: clear the board to a bishop
    and a king on its diagonal, and the count is one."""
    from experiments.variants import make_engine

    from lgref.experiments import gdl_engine

    engine = make_engine('full', max_turns=10 ** 9)
    board = engine.board
    keep = {}
    for row in range(8):
        for col in range(8):
            piece = board.squares[row][col].piece
            if piece is None or getattr(piece, 'color', None) not in (
                    'white', 'black'):
                continue
            keep.setdefault((piece.color, type(piece).__name__), (
                row, col, piece))
            board.squares[row][col].piece = None
    white_bishop = keep[('white', 'Bishop')][2]
    black_king = keep[('black', 'King')][2]
    white_king = keep[('white', 'King')][2]
    # Row 7 is White's back rank; c1 is (7, 2), e3 is (5, 4).
    board.squares[7][2].piece = white_bishop
    board.squares[5][4].piece = black_king
    board.squares[7][7].piece = white_king
    counts = gdl_engine.features_armed(engine)
    assert counts[('black', PIN + 'king')] == 1
    assert counts[('white', PIN + 'king')] == 0


# ---- a second game ---------------------------------------------------------

def test_a_second_game_watchers_pins_along_rows():
    game = gdl.load(WATCHERS)
    assert armed.describe(game.ggp._rules_kb)[0].startswith(
        'armed:alarm|go')
    assert len(armed.relax(game.ggp._rules_kb)) == 1
    counts = gdl.armed_counts(game, game.roles)
    # red runner (1,1) on blue watcher (4,1)'s row; blue runner (2,3)
    # on red watcher (1,3)'s row; the red watcher on row 4 watches
    # nobody.
    assert counts == {('red', 'armed:alarm|go'): 1,
                      ('blue', 'armed:alarm|go'): 1}
    with_armed = gdl.features(game, armed=True)
    without = gdl.features(game)
    assert {k: v for k, v in with_armed.items()
            if not k[1].startswith('armed:')} == without
    assert with_armed[('red', 'armed:alarm|go')] == 1


def test_watchers_a_runner_that_leaves_the_row_is_free():
    game = gdl.load(WATCHERS)
    compiled = armed.Armed(game.ggp._rules_kb, game.roles)
    state = set(game.state)
    state.discard(('at', '4', '1', 'blue', 'watcher'))
    state.add(('at', '4', '2', 'blue', 'watcher'))
    counts = compiled.counts(state)
    assert counts[('red', 'armed:alarm|go')] == 0
    assert counts[('blue', 'armed:alarm|go')] == 1


# ---- games the relaxation must leave untouched -----------------------------

def _all_game_paths():
    from lgref.bench import catalog

    paths = {catalog.game_path(name) for name in
             catalog.in_split('dev') + catalog.in_split('test')}
    testgames = os.path.join(ROOT, 'lgref', 'identify', 'testgames')
    paths.update(os.path.join(testgames, name)
                 for name in os.listdir(testgames)
                 if name.endswith('.gdl'))
    return sorted(paths)


@pytest.mark.parametrize('path', _all_game_paths(),
                         ids=lambda p: os.path.basename(p))
def test_games_without_the_shape_get_no_relaxed_rule(path):
    """CONFINED to descriptions with the shape: on every catalog game
    and every identify test game, no relaxed rule exists, so
    `armed=True` adds no feature."""
    assert armed.relax(_kb(path)) == []


@pytest.mark.parametrize('name', ['tictactoe', 'nim', 'corridor',
                                  'breakthrough5', 'othello4'])
def test_armed_leaves_a_shapeless_games_features_identical(name):
    from lgref.bench import catalog

    game = gdl.load(catalog.game_path(name))
    assert gdl.features(game, armed=True) == gdl.features(game)


# ---- modified rules ---------------------------------------------------------

def _modified(tmp_path, change):
    text = open(INTEGRATED).read()
    changed = change(text)
    assert changed != text
    path = tmp_path / 'modified.gdl'
    path.write_text(changed)
    return str(path)


def test_modified_rule_orthogonal_line_of_sight(tmp_path):
    """Arm along ranks and files instead of diagonals: the pins follow,
    with no change to the code."""
    line = ('bishop_diag_los(BF,BR,TF,TR) :- '
            'queen_los_diag(BF,BR,TF,TR)')
    path = _modified(tmp_path, lambda text: text.replace(
        line, line.replace('queen_los_diag', 'queen_los_orth')))
    compiled = armed.Armed(_kb(path), ROLES)
    diagonal = compiled.counts(_state(('c1', 'white', 'bishop'),
                                      ('e3', 'black', 'king')))
    assert _pins(diagonal, 'black') == {}
    straight = compiled.counts(_state(('c1', 'white', 'bishop'),
                                      ('c5', 'black', 'king')))
    assert _pins(straight, 'black') == {'king': 1}


def test_modified_rule_no_arming_no_pin_features(tmp_path):
    path = _modified(tmp_path, lambda text: '\n'.join(
        line for line in text.splitlines()
        if not line.startswith('next(reactive_armed(')))
    names = set(armed.Armed(_kb(path), ROLES).names)
    assert names
    assert not any(name.startswith("armed:reactive_armed")
                   for name in names)


# ---- the relaxation's parts -----------------------------------------------

def test_relaxed_pin_rule_reads_as_declared():
    """The relaxed king-pin rule, term by term: guarded by where the
    king stands, linked to the bishop through the line of sight."""
    rules = [r for r in armed.relax(_kb(INTEGRATED))
             if r.name == PIN + 'king'
             and any(lit[0] == 'true' and lit[1][-1] == 'bishop'
                     for lit in r.body if isinstance(lit, tuple)
                     and lit[0] == 'true')]
    assert len(rules) == 1
    preds = [lit[0] if lit[0] != 'true' else 'true:' + lit[1][0]
             for lit in rules[0].body]
    assert preds.count('true:cell') == 2
    assert 'bishop_diag_los' in preds
    assert 'does' not in preds
    assert not any('turn_captures_at' in repr(lit)
                   for lit in rules[0].body)


# ---- remembering across states (`armed._Remembering`) ----------------------
#
# The speed-up keeps answers from one state to the next and forgets
# those that read a fact that changed. It must change no count: every
# count below is compared with a state evaluated on its own, with every
# relation computed forward (`program=compiled.forward`), which shares
# nothing with the memory.

def _siblings(positions=2, children=4, grandchildren=8, seed=11):
    """States in the order a search evaluates them: the grandchildren of
    a position, one subtree after another, so that each differs from the
    last by a move or two."""
    from experiments.variants import make_engine
    from lgref.experiments import gdl_engine
    from lgref.experiments.fastcopy import clone
    from lgref.experiments.random_play import build

    out = []
    for game in range(positions):
        engine = make_engine('full', max_turns=10 ** 9)
        mover = build('random', random.Random(seed + game), 0)
        for _ in range(8 + 12 * game):
            engine.execute_turn(mover.choose_turn(
                engine.get_all_legal_turns(), engine))
        for first in engine.get_all_legal_turns()[:children]:
            child = clone(engine)
            child.execute_turn(first)
            if child.is_game_over():
                continue
            for second in child.get_all_legal_turns()[:grandchildren]:
                leaf = clone(child)
                leaf.execute_turn(second)
                out.append(gdl_engine.engine_facts(leaf))
    return out


def _forward(compiled, state):
    return compiled.counts(state, program=compiled.forward)


def test_remembered_counts_equal_each_state_on_its_own():
    compiled = armed.Armed(_kb(INTEGRATED), ROLES)
    states = _siblings()
    assert len(states) >= 50
    for state in states:
        assert compiled.counts(state) == _forward(compiled, state)
    # And it did remember: most answers were kept, not recomputed.
    assert compiled._memory.answers
    assert sum(1 for out in compiled._memory.rules if out is not None) > 0


def test_remembered_counts_equal_after_the_order_is_calibrated():
    compiled = armed.Armed(_kb(INTEGRATED), ROLES)
    states = _siblings(positions=1, children=6, grandchildren=6, seed=5)
    for state in states:
        compiled.counts(state)
    assert compiled._choice is not None
    for state in reversed(states):          # every step a new diff
        assert compiled.counts(state) == _forward(compiled, state)


def test_a_pin_comes_and_goes_as_a_blocker_moves():
    """Hand-built: a black pawn steps on and off the c1-h6 diagonal
    between the bishop and the king. Each count from the remembering
    evaluator equals a fresh one, so a kept answer was forgotten exactly
    when the square it read changed."""
    compiled = armed.Armed(_kb(INTEGRATED), ROLES)
    open_line = _state(('c1', 'white', 'bishop'), ('e3', 'black', 'king'),
                       ('d1', 'black', 'pawn'))
    blocked = _state(('c1', 'white', 'bishop'), ('e3', 'black', 'king'),
                     ('d2', 'black', 'pawn'))
    sequence = [open_line, blocked, open_line, open_line, blocked,
                blocked, open_line]
    expected = {id(open_line): {'king': 1},
                id(blocked): {'pawn': 1}}
    for state in sequence:
        counts = compiled.counts(state)
        assert counts == _forward(compiled, state)
        assert _pins(counts, 'black') == expected[id(state)]


def test_a_forgotten_memory_starts_afresh_with_the_same_counts():
    compiled = armed.Armed(_kb(INTEGRATED), ROLES)
    states = _siblings(positions=1, children=3, grandchildren=5)
    first = [compiled.counts(s) for s in states]
    compiled._memory.forget()
    compiled._memory.last = {}
    assert [compiled.counts(s) for s in states] == first
    old = armed.Armed.LIMIT
    try:
        armed.Armed.LIMIT = 0               # forget before every state
        assert [compiled.counts(s) for s in states] == first
    finally:
        armed.Armed.LIMIT = old


def test_watchers_remembered_over_every_reachable_state():
    """The second game, every state reachable in its four turns, in
    depth-first order, against each state evaluated on its own."""
    game = gdl.load(WATCHERS)
    compiled = armed.Armed(game.ggp._rules_kb, game.roles)
    seen = []

    def walk(node, depth):
        seen.append(frozenset(node.state))
        if depth == 0 or node.is_game_over():
            return
        for turn in node.get_all_legal_turns():
            child = node.copy()
            child.execute_turn(turn)
            walk(child, depth - 1)

    walk(game, 4)
    assert len(seen) > 10
    # Runners never leave their row, so the play alone never changes a
    # count: after each state, the same with the blue watcher moved off
    # row 1 (the red runner's), which must free it.
    moved = ('at', '4', '1', 'blue', 'watcher')
    sequence = []
    for state in seen:
        sequence.append(state)
        if moved in state:
            sequence.append((state - {moved})
                            | {('at', '4', '2', 'blue', 'watcher')})
    pins = set()
    for state in sequence:
        counts = compiled.counts(state)
        assert counts == _forward(compiled, state)
        pins.add(counts[('red', 'armed:alarm|go')])
    assert len(pins) > 1                     # the count does change


def test_the_chained_rules_give_the_same_groundings():
    """`Armed._chain` cuts each order into on-demand relations; every
    chained rule derives what the uncut rule does, on every state."""
    from ggp import fast

    from lgref.experiments import gdl_engine

    compiled = armed.Armed(_kb(INTEGRATED), ROLES)
    assert any(name.startswith('lgref_aux_') for name, _ in compiled._aux)
    for engine in _engines(count=2):
        state = frozenset(gdl_engine.engine_facts(engine))
        for plain, chained in zip(compiled._rules, compiled._split):
            for one, two in zip(plain, chained):
                model = compiled.program.state_model(state)
                a = set()
                one(model.rel, fast._Bound(model, compiled.program),
                    fast._EMPTY, a, None)
                model = compiled.program.state_model(state)
                b = set()
                two(model.rel, armed._Remembering(
                    model, compiled.program, armed._Memory(1),
                    compiled._aux), fast._EMPTY, b, None)
                assert a == b


def test_mutation_a_memory_that_never_forgets_is_caught(monkeypatch):
    """The tests above must catch a memory that keeps a stale answer:
    with forgetting switched off, some count differs from the state on
    its own."""
    original = armed._Memory.changed

    def keep_everything(self, rel, fixed):
        rules, answers = list(self.rules), dict(self.answers)
        original(self, rel, fixed)
        self.rules[:] = rules
        self.answers.update(answers)

    monkeypatch.setattr(armed._Memory, 'changed', keep_everything)
    compiled = armed.Armed(_kb(INTEGRATED), ROLES)
    differ = 0
    for state in _siblings(positions=1, children=3, grandchildren=6):
        differ += compiled.counts(state) != _forward(compiled, state)
    assert differ


def test_mutation_unfiled_membership_reads_are_caught(monkeypatch):
    """A read the memory does not file is a stale answer waiting to
    happen: with membership tests unfiled, the frozen-piece position
    (a `~true(manipulation_freeze(...))` test) keeps an old count."""
    def unfiled(self, fact):
        return fact in self.items

    monkeypatch.setattr(armed._LoggedSet, '__contains__', unfiled)
    compiled = armed.Armed(_kb(INTEGRATED), ROLES)
    free = _state(('c1', 'white', 'bishop'), ('e3', 'black', 'king'))
    frozen = _state(('c1', 'white', 'bishop'), ('e3', 'black', 'king'),
                    extra={('manipulation_freeze', 'e', '3')})
    results = [compiled.counts(s) == _forward(compiled, s)
               for s in (free, frozen, free)]
    assert not all(results)


def test_compile_keeps_a_given_order_only_when_asked():
    from ggp import fast

    head = ('h', '?a', '?b')
    # Unsafe as given: the negation reads ?b before `q` binds it.
    body = [('not', ('r', '?b')), ('q', '?b')]
    kept = fast._compile(head, body, set(), call_pos=(0,), ordered=True)
    default = fast._compile(head, body, set(), call_pos=(0,))
    assert kept != default
    assert default == fast._compile(head, list(reversed(body)), set(),
                                    call_pos=(0,), ordered=True)
