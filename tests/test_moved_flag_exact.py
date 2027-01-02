"""`moved_last_turn` is part of the position exactly when it changes a legal turn (#664), and whenever the legal turns of
the same pieces differ, so do their states (#666).

RULEBOOK.md, Repetition Rule: a board state is what decides the legal turns. So for a position and the player to move,

    the state hash differs with and without the flag   <=>   the legal turns differ with and without it,

leaving the two rules aside that count earlier positions. Checked here on thousands of random positions and on those of
random games, and by one small position for each part of the rule.
"""

import collections
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')

import pygame  # noqa: E402

pygame.init()

from board import Board  # noqa: E402
from engine import GameEngine  # noqa: E402
from ggp.cross_validation import board_to_gdl_facts  # noqa: E402
from ggp.game import GGPGame  # noqa: E402
from piece import Bishop, Boulder, King, Knight, Pawn, Queen, Rook  # noqa: E402

GDL = os.path.join(os.path.dirname(__file__), '..', 'docs', 'gdl', 'integrated.gdl')
OTHER = {'white': 'black', 'black': 'white'}


def _engine(player, pieces, boulder=False):
    """An engine in which `player` is to move; `pieces`: {(row, col): piece}."""
    engine = GameEngine(enable_repetition=False, enable_tiny_endgame=False)
    board = engine.board
    for row in range(8):
        for col in range(8):
            board.squares[row][col].piece = pieces.get((row, col))
    if not boulder:
        board.boulder = None
    board.turn_number = engine.turn_number = 10
    engine.current_player = player
    return engine


def _turns(engine):
    return collections.Counter(
        (t.turn_type, t.from_sq, t.to_sq, t.jump_choice, t.promo_choice, t.transform_target)
        for t in engine.get_all_legal_turns())


def _both(engine, moved):
    """(the hash sees the flag on `moved`, the legal turns do)."""
    out = []
    for flag in (False, True):
        moved.moved_last_turn = flag
        turns = _turns(engine)
        out.append((engine.board.get_state_hash(engine.current_player), turns))
    return out[0][0] != out[1][0], out[0][1] != out[1][1]


def _random_position(rng):
    """A few pieces near each other, one of which has just moved; freezes, leaps and armed bishops as the rules allow them."""
    player = rng.choice(('white', 'black'))
    squares = [(r, c) for r in range(8) for c in range(8)]
    near = [(r, c) for r in range(2, 7) for c in range(1, 6)]
    pieces = {}

    def put(piece, where=None):
        free = [s for s in (where or squares) if s not in pieces]
        pieces[rng.choice(free)] = piece
        return piece

    for color in ('white', 'black'):
        put(King(color))
        for kind in (Queen, Queen, Knight, Knight, Bishop, Rook, Pawn):
            if rng.random() < .55:
                piece = put(kind(color), near)
                if kind in (Knight, Bishop, Rook) and rng.random() < .2:
                    piece.is_transformed = True
    # crowd the centre, so that landings are often taken
    for _ in range(rng.choice((0, 0, 4, 9))):
        put(Pawn(rng.choice(('white', 'black'))), near)
    if rng.random() < .3:
        put(Boulder()).on_intersection = False
    moved = rng.choice([p for p in pieces.values() if p.color != 'none'])
    for piece in pieces.values():
        if piece is moved:
            piece.invulnerable = isinstance(piece, Knight) and rng.random() < .3
            continue
        if isinstance(piece, Bishop) and piece.color != moved.color and rng.random() < .5:
            piece.reactive_armed = True
        if piece.color == player and not isinstance(piece, (King, Queen)) and rng.random() < .2:
            piece.moved_by_queen = True
    # the piece that moved belongs to the other player, or was moved by the other player's queen and is frozen
    if moved.color == player:
        moved.moved_by_queen = True
    return _engine(player, pieces), moved


def _consulted_alone_by_an_immobile_piece(engine, moved):
    """The one difference that is allowed: the queen sees a piece that could be manipulated, but it has nowhere to go."""
    board = engine.board
    moved.moved_last_turn = False
    return (moved.color == OTHER[engine.current_player] and not isinstance(moved, (King, Queen))
            and not any(t[0] == 'manipulation' and board.squares[t[1][0]][t[1][1]].piece is moved for t in _turns(engine)))


def test_hash_and_legal_turns_agree_on_random_positions():
    seen = collections.Counter()
    for seed in range(4000):
        engine, moved = _random_position(random.Random(seed))
        in_hash, in_turns = _both(engine, moved)
        if in_hash and not in_turns and _consulted_alone_by_an_immobile_piece(engine, moved):
            seen['immobile'] += 1
            continue
        assert in_hash == in_turns, (seed, type(moved).__name__, in_hash, in_turns)
        seen[in_hash, moved.color == engine.current_player] += 1
    # both answers, for the other player's piece and for one's own piece that was manipulated
    for answer in (True, False):
        for own in (True, False):
            assert seen[answer, own] >= 30, seen
    assert 0 < seen['immobile'] < 200, seen


def test_the_gdl_gives_the_same_answer():
    """Step 10 of the GDL states the rule too (`moved_in`); asked on random positions, it agrees with the engine on every one."""
    game = GGPGame.from_file(GDL)
    seen = collections.Counter()
    for seed in range(4000, 5200):
        engine, moved = _random_position(random.Random(seed))
        board, player = engine.board, engine.current_player
        moved.moved_last_turn = False
        without = board.get_state_hash(player)
        moved.moved_last_turn = True
        counts = board.get_state_hash(player) != without
        facts = board_to_gdl_facts(board, player, 10)
        (_name, file, rank), = [f for f in facts if f[0] == 'spatial_move_last_turn']
        model = game._model(frozenset(facts))
        answer = game._ask(model, ('moved_in', 'now', file, rank, 'yes'))
        assert bool(answer) == counts, seed
        seen[counts] += 1
        # each armed bishop: the last field of its square's entry in the hash
        for entry in board.get_state_hash(player):
            if isinstance(entry[0], int) and board.squares[entry[0]][entry[1]].piece.reactive_armed:
                where = ('abcdefgh'[entry[1]], str(8 - entry[0]))
                assert bool(game._ask(model, ('armed_in', 'now', *where, 'yes'))) == entry[10], seed
                seen['armed', entry[10]] += 1
    assert min(seen[True], seen[False], seen['armed', True], seen['armed', False]) >= 100, seen


def _marks(board, rng, player):
    """Other marks on the same pieces, as the rules allow them."""
    pieces = [sq.piece for line in board.squares for sq in line if sq.piece is not None]
    for piece in pieces:
        piece.invulnerable = piece.moved_by_queen = piece.reactive_armed = piece.moved_last_turn = False
    moved = rng.choice([p for p in pieces if p.color != 'none'] + [None])
    if moved is not None:
        moved.moved_last_turn = True
        moved.invulnerable = isinstance(moved, Knight) and rng.random() < .4
        moved.moved_by_queen = moved.color == player
    for piece in pieces:
        if piece is moved or piece.color == 'none':
            continue
        if moved is not None and isinstance(piece, Bishop) and piece.color != moved.color:
            piece.reactive_armed = rng.random() < .5
        if piece.color == player and not isinstance(piece, (King, Queen)):
            piece.moved_by_queen = rng.random() < .3


def test_two_states_with_other_legal_turns_are_never_the_same():
    """The user's rule (2027-01-01): any difference in the legal turns is another state."""
    seen = collections.Counter()
    for seed in range(1200):
        rng = random.Random(seed)
        engine, _moved = _random_position(rng)
        turns_of = {}
        for _ in range(8):
            _marks(engine.board, rng, engine.current_player)
            turns = _turns(engine)
            state = engine.board.get_state_hash(engine.current_player)
            if state in turns_of:
                seen['same state again'] += 1
                assert turns_of[state] == turns, seed
            elif turns in turns_of.values():
                seen['another state, the same turns'] += 1          # allowed: a mark that changes nothing now
            else:
                seen['another state, other turns'] += 1
            turns_of.setdefault(state, turns)
    assert len(seen) == 3 and min(seen.values()) >= 50, seen


def _out_and_back(engine):
    """Both sides move a knight out and back: the starting position again, White to move."""
    for start, end in (((7, 3), (5, 3)), ((0, 4), (2, 4)), ((5, 3), (7, 3)), ((2, 4), (0, 4))):
        engine.execute_turn(next(t for t in engine.get_all_legal_turns()
                                 if t.turn_type == 'move' and t.from_sq == start and t.to_sq == end))


def test_the_first_turn_is_a_state_of_its_own():
    """White may not move the boulder on the first turn, and may when the same pieces stand there again."""
    engine = GameEngine(max_turns=10 ** 9)
    first, turns = engine.board.get_state_hash('white'), _turns(engine)
    _out_and_back(engine)
    second = engine.board.get_state_hash('white')
    assert any(t[0] == 'boulder' for t in _turns(engine)) and not any(t[0] == 'boulder' for t in turns)
    assert first != second
    assert engine.board.state_history[second] == 1
    _out_and_back(engine)
    assert engine.board.get_state_hash('white') == second and engine.board.state_history[second] == 2


def test_an_armed_bishop_that_cannot_capture_is_not_marked():
    def position(armed, **change):
        pieces = _with_kings({(4, 4): Pawn('white'), (2, 0): Bishop('black')})
        pieces[2, 0].reactive_armed = armed
        pieces[2, 0].moved_by_queen = change.get('frozen', False)
        pieces[4, 4].moved_last_turn = True
        pieces[4, 4].invulnerable = change.get('invulnerable', False)
        if change.get('queen'):
            pieces[6, 0] = Queen('white')
        return pieces

    def differ(player, **change):
        a, b = (_engine(player, position(armed, **change)).board.get_state_hash(player) for armed in (True, False))
        return a != b

    assert differ('black')
    assert not differ('black', frozen=True) and not differ('black', invulnerable=True)
    assert not differ('white') and differ('white', queen=True)          # White's own pawn, taken with Black's bishop


def test_hash_and_legal_turns_agree_in_random_games():
    seen = collections.Counter()
    for seed in range(12):
        rng = random.Random(seed)
        engine = GameEngine(max_turns=10 ** 9, enable_repetition=False, enable_tiny_endgame=False)
        for _ in range(120):                       # the first turns of a game, not a limit on a game
            turns = engine.get_all_legal_turns()
            if not turns or engine.is_game_over():
                break
            special = [t for t in turns if t.turn_type == 'manipulation' or isinstance(t.piece, (Knight, Bishop))]
            engine.execute_turn(rng.choice(special if special and rng.random() < .5 else turns))
            if engine.is_game_over():
                break
            moved = next((sq.piece for line in engine.board.squares for sq in line
                          if sq.piece is not None and sq.piece.moved_last_turn), None)
            if moved is None:
                continue
            in_hash, in_turns = _both(engine, moved)
            moved.moved_last_turn = True
            if not (in_hash and not in_turns and _consulted_alone_by_an_immobile_piece(engine, moved)):
                assert in_hash == in_turns, (seed, engine.turn_number)
            moved.moved_last_turn = True
            seen[in_hash] += 1
    assert min(seen[True], seen[False]) >= 50, seen


def _seen(player, pieces, at):
    engine = _engine(player, pieces)
    in_hash, in_turns = _both(engine, pieces[at])
    assert in_hash == in_turns
    return in_hash


KINGS = {(7, 7): 'white', (0, 7): 'black'}


def _with_kings(pieces):
    return {**{sq: King(color) for sq, color in KINGS.items()}, **pieces}


def test_a_queen_that_sees_a_king_or_a_base_queen_changes_nothing():
    """Neither may ever be manipulated, so that it just moved is no news."""
    assert not _seen('black', _with_kings({(4, 0): Queen('black'), (4, 4): Queen('white')}), (4, 4))
    assert not _seen('black', {(4, 0): Queen('black'), (4, 4): King('white'), (0, 7): King('black')}, (4, 4))
    assert _seen('black', _with_kings({(4, 0): Queen('black'), (4, 4): Rook('white')}), (4, 4))


def test_a_queen_of_the_player_who_waits_changes_nothing():
    """Black's queen sees the white rook that Black has just moved by manipulation, but it is White's turn."""
    assert not _seen('white', _with_kings({(4, 0): Queen('black'), (4, 4): Rook('white')}), (4, 4))


def test_a_knight_counts_only_if_it_can_leap_and_land():
    def position(**change):
        pieces = _with_kings({(4, 4): Pawn('white'), (4, 3): Knight('black')})
        knight, pawn = pieces[4, 3], pieces[4, 4]
        if change.get('blocked'):                  # the three landings over (4, 4) from (4, 3)
            for square in ((4, 5), (3, 5), (5, 5)):
                pieces[square] = Pawn('black')
        knight.moved_by_queen = change.get('frozen', False)
        pawn.invulnerable = change.get('invulnerable', False)
        return pieces

    assert _seen('black', position(), (4, 4))
    assert not _seen('black', position(blocked=True), (4, 4))
    assert not _seen('black', position(frozen=True), (4, 4))
    assert not _seen('black', position(invulnerable=True), (4, 4))
    assert not _seen('white', position(), (4, 4))   # White moves next: the knight has no turn


def test_the_double_manipulation_counts():
    """White may move Black's knight or armed bishop by manipulation, and take White's own piece that Black has just moved."""
    knight = _with_kings({(4, 4): Pawn('white'), (4, 3): Knight('black')})
    assert not _seen('white', knight, (4, 4))
    assert _seen('white', {**knight, (4, 0): Queen('white')}, (4, 4))
    bishop = _with_kings({(4, 4): Pawn('white'), (2, 0): Bishop('black')})
    bishop[2, 0].reactive_armed = True
    assert not _seen('white', bishop, (4, 4))
    assert _seen('white', {**bishop, (6, 0): Queen('white')}, (4, 4))


def test_an_armed_bishop_counts_only_if_it_can_capture():
    def position(**change):
        pieces = _with_kings({(4, 4): Pawn('white'), (2, 0): Bishop('black')})
        pieces[2, 0].reactive_armed = True
        pieces[2, 0].moved_by_queen = change.get('frozen', False)
        pieces[4, 4].invulnerable = change.get('invulnerable', False)
        return pieces

    assert _seen('black', position(), (4, 4))
    assert not _seen('black', position(frozen=True), (4, 4))
    assert not _seen('black', position(invulnerable=True), (4, 4))


def test_the_old_knight_never_asks_what_just_moved():
    """The frozen snapshot games use the older knight, which captures any neighbour of its landing."""
    board = Board(knight_mode=Board.KNIGHT_MODE_LEGACY)
    for line in board.squares:
        for square in line:
            square.piece = None
    board.boulder = None
    pawn = board.squares[4][4].piece = Pawn('white')
    board.squares[4][3].piece = Knight('black')
    before = board.get_state_hash('black')
    pawn.moved_last_turn = True
    assert board.get_state_hash('black') == before
