"""`moved_last_turn` is part of the position exactly when it changes a legal turn (#664), and whenever the legal turns of
the same pieces differ, so do their states (#666).

RULEBOOK.md, Repetition Rule: a board state is what decides the legal turns. So for a position and the player to move,

    the state hash differs with and without the flag   <=>   the legal turns differ with and without it,

leaving the two rules aside that count earlier positions. Checked here on thousands of random positions and on those of
random games, and by one small position for each part of the rule.
"""

import collections
import copy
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


def _key(turn):
    return turn.turn_type, turn.from_sq, turn.to_sq, turn.jump_choice, turn.promo_choice, turn.transform_target


def _turns(engine):
    return collections.Counter(_key(t) for t in engine.get_all_legal_turns())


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
    moved = rng.choice([p for p in pieces.values() if p.color != 'none'
                        and not (p.color == player and isinstance(p, (King, Queen)))])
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
    engine = _engine(player, pieces, boulder=True)
    if rng.random() < .6 or any(isinstance(p, Boulder) for p in pieces.values()):
        engine.board.boulder = None                # else it stands on the intersection, where it blocks two diagonals
    return engine, moved


def test_hash_and_legal_turns_agree_on_random_positions():
    seen = collections.Counter()
    for seed in range(4000):
        engine, moved = _random_position(random.Random(seed))
        in_hash, in_turns = _both(engine, moved)
        assert in_hash == in_turns, (seed, type(moved).__name__, in_hash, in_turns)
        seen[in_hash, moved.color == engine.current_player] += 1
    # both answers, for the other player's piece and for one's own piece that was manipulated
    for answer in (True, False):
        for own in (True, False):
            assert seen[answer, own] >= 30, seen


def test_the_gdl_gives_the_same_answer():
    """Step 10 of the GDL states the rule too (`moved_in`); asked on random positions, it agrees with the engine on every one."""
    game = GGPGame.from_file(GDL)
    seen = collections.Counter()
    for seed in range(4000, 5200):
        rng = random.Random(seed)
        engine, moved = _random_position(rng)
        board, player = engine.board, engine.current_player
        for piece in {id(sq.piece): sq.piece for line in board.squares for sq in line if sq.piece is not None}.values():
            if piece.color not in (player, 'none') and isinstance(piece, Knight) and rng.random() < .3:
                piece.invulnerable = True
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
        state = board.get_state_hash(player)
        entries = [e for e in state if isinstance(e[0], int)]   # what the hash says of every piece, marked or not
        for name, mark, marked in (('armed_in', 'reactive_armed', {e[:2] for e in entries if e[10]}),
                                   ('frozen_in', 'moved_by_queen', {e[:2] for e in entries if e[6]}),
                                   ('invulnerable_in', 'invulnerable', set(state[-1][1]))):
            gdl = {(8 - int(a[3]), 'abcdefgh'.index(a[2])) for a in game._ask(model, (name, 'now', '?f', '?r', 'yes'))}
            assert gdl == marked, (seed, name)
            for entry in entries:
                if getattr(board.squares[entry[0]][entry[1]].piece, mark):
                    seen[name, entry[:2] in marked] += 1
    assert len(seen) == 8 and min(seen.values()) >= 10, seen


def _marks(board, rng, player):
    """Other marks on the same pieces, as ONE last turn can leave them: a piece of the other player moved (a knight perhaps
    invulnerable by its leap), or a piece of `player` was manipulated and is frozen, or neither. The boulder may wait and
    remember the square it left."""
    squares = [(r, c) for r in range(8) for c in range(8)]
    pieces = [board.squares[r][c].piece for r, c in squares if board.squares[r][c].piece is not None]
    for piece in pieces:
        piece.invulnerable = piece.moved_by_queen = piece.reactive_armed = piece.moved_last_turn = False
    moved = rng.choice([p for p in pieces if p.color != 'none' and not (p.color == player and isinstance(p, (King, Queen)))]
                       + [None])
    if moved is not None:
        moved.moved_last_turn = True
        moved.moved_by_queen = moved.color == player
        moved.invulnerable = moved.color != player and isinstance(moved, Knight) and rng.random() < .5
        for piece in pieces:
            if isinstance(piece, Bishop) and piece.color != moved.color:
                piece.reactive_armed = rng.random() < .5
    for r, c in squares:
        piece = board.squares[r][c].piece
        if isinstance(piece, Boulder):
            piece.cooldown = rng.choice((0, 0, 1, 2))
            piece.last_square = rng.choice([None] + [(a, b) for a, b in squares if max(abs(a - r), abs(b - c)) == 1][:2])


def _after(engine, key):
    """The state after one legal turn, played on a copy."""
    other = copy.deepcopy(engine)
    other.execute_turn(next(t for t in other.get_all_legal_turns() if _key(t) == key))
    return other.winner, other.board.get_state_hash(other.current_player)


def test_states_are_the_same_exactly_when_they_are_functionally_equivalent():
    """The user's rule (2027-01-01, #667). The same pieces with other marks: if the states are the same, the legal turns are the
    same and each leads to the same state again; if only marks that end with this turn differ and the states differ, the legal
    turns differ."""
    seen = collections.Counter()
    for seed in range(1500):
        rng = random.Random(seed)
        engine, _moved = _random_position(rng)
        player, known = engine.current_player, []
        for _ in range(6):
            _marks(engine.board, rng, player)
            boulder = next(((sq.piece.cooldown, sq.piece.last_square) for line in engine.board.squares for sq in line
                            if isinstance(sq.piece, Boulder)), None)
            turns, state = _turns(engine), engine.board.get_state_hash(player)
            for old_state, old_turns, old_boulder, old in known:
                if state == old_state:
                    seen['same state'] += 1
                    assert turns == old_turns, seed
                    if seed % 10 == 0 and seen['followed'] < 60:
                        seen['followed'] += 1
                        for key in turns:
                            assert _after(engine, key) == _after(old, key), (seed, key)
                elif boulder == old_boulder:
                    seen['another state'] += 1
                    assert turns != old_turns, seed
                else:
                    seen['the boulder differs'] += 1
            known.append((state, turns, boulder, copy.deepcopy(engine) if seed % 10 == 0 else None))
    assert min(seen['same state'], seen['another state'], seen['the boulder differs']) >= 1000 and seen['followed'] == 60, seen


def _gdl_marks(engine, name):
    """The squares where the GDL says this mark counts."""
    facts = board_to_gdl_facts(engine.board, engine.current_player, 10)
    game = GGPGame.from_file(GDL)
    return {a[2] + a[3] for a in game._ask(game._model(frozenset(facts)), (name, 'now', '?f', '?r', 'yes'))}


def test_a_freeze_counts_only_if_the_piece_could_move():
    """Pieces shut in by their own side: a knight in the corner with its five landings taken, a rook with its two
    neighbours taken, a pawn with all three squares taken. Each has a turn again when one piece goes."""
    knight = {(7, 0): Knight, (5, 0): Pawn, (5, 1): Pawn, (5, 2): Pawn, (6, 2): Pawn, (7, 2): Pawn}
    rook = {(7, 0): Rook, (6, 0): Pawn, (7, 1): Pawn}
    pawn = {(4, 4): Pawn, (3, 4): Rook, (4, 3): Rook, (4, 5): Rook}
    for shut in (knight, rook, pawn):
        at = next(iter(shut))
        for gone in [None] + list(shut)[1:]:
            states = []
            for frozen in (True, False):
                pieces = _with_kings({sq: kind('white') for sq, kind in shut.items() if sq != gone})
                pieces[at].moved_by_queen = frozen
                engine = _engine('white', pieces)
                states.append((engine.board.get_state_hash('white'), _turns(engine)))
                name = 'abcdefgh'[at[1]] + str(8 - at[0])
                assert _gdl_marks(engine, 'frozen_in') == ({name} if frozen and gone else set()), (at, gone)
            assert (states[0][0] != states[1][0]) == (states[0][1] != states[1][1]) == (gone is not None), (at, gone)


def _bishop_among_threats(rng):
    """A bishop of White, which Black has just moved by manipulation and frozen, or which has just moved itself and is seen by
    Black's queen; and so many black (or white) rooks, knights and others that often no free square is safe for it."""
    frozen = rng.random() < .5
    player = 'white' if frozen else 'black'        # the player to move
    squares = [(r, c) for r in range(8) for c in range(8)]
    rng.shuffle(squares)
    bishop = Bishop('white')
    bishop.moved_last_turn, bishop.moved_by_queen = True, frozen
    pieces = {squares.pop(): bishop, squares.pop(): King('white'), squares.pop(): King('black')}
    if not frozen:
        pieces[squares.pop()] = Queen('black')
    for _ in range(rng.randint(6, 11)):
        pieces[squares.pop()] = rng.choice((Rook, Rook, Rook, Knight, Knight, Pawn, Pawn, Queen, Bishop))('black')
    for _ in range(rng.randint(0, 25)):
        pieces[squares.pop()] = Pawn('white')
    if rng.random() < .3:
        pieces[squares.pop()] = Boulder()
    engine = _engine(player, pieces, boulder=True)
    if rng.random() < .7 or any(isinstance(p, Boulder) for p in pieces.values()):
        engine.board.boulder = None
    if rng.random() < .6:                          # White's own pawns take the safe squares, all or all but a few
        own, board = _engine('white', pieces, boulder=True), engine.board
        own.board.boulder = board.boulder
        bishop.moved_by_queen = bishop.moved_last_turn = False
        while True:
            safe = [t.to_sq for t in own.get_all_legal_turns() if t.piece is bishop and not t.is_capture]
            if len(safe) <= rng.choice((0, 0, 0, 2)):
                break
            for r, c in safe:
                own.board.squares[r][c].piece = board.squares[r][c].piece = Pawn('white')
        bishop.moved_last_turn, bishop.moved_by_queen = True, frozen
    return engine, bishop, frozen


def test_a_bishop_counts_as_movable_only_if_a_free_square_is_safe():
    """The user (2027-01-01, #669): a player may set up that every free square is unsafe. Then a freeze on the bishop changes
    nothing, nor does it that the bishop just moved."""
    game = GGPGame.from_file(GDL)
    seen = collections.Counter()
    for seed in range(600):
        engine, bishop, frozen = _bishop_among_threats(random.Random(seed))
        board, player = engine.board, engine.current_player
        answers = []
        for mark in (True, False):
            bishop.moved_last_turn = mark
            bishop.moved_by_queen = mark and frozen
            turns = _turns(engine)
            lists = {id(sq.piece): list(sq.piece.threat_squares) for line in board.squares for sq in line if sq.piece is not None}
            answers.append((board.get_state_hash(player), turns))
            assert lists == {id(sq.piece): list(sq.piece.threat_squares) for line in board.squares for sq in line
                             if sq.piece is not None}, 'asking for the state changed what other code reads'
        counts = answers[0][0] != answers[1][0]
        assert counts == (answers[0][1] != answers[1][1]), (seed, frozen)
        bishop.moved_last_turn, bishop.moved_by_queen = True, frozen
        model = game._model(frozenset(board_to_gdl_facts(board, player, 10)))
        name = 'frozen_in' if frozen else 'moved_in'
        assert bool(game._ask(model, (name, 'now', '?f', '?r', 'yes'))) == counts, (seed, name)
        seen[frozen, counts] += 1
        at = next((r, c) for r in range(8) for c in range(8) if board.squares[r][c].piece is bishop)
        seen['no safe square'] += not board._has_turn(*at)
    assert min(seen[True, True], seen[True, False], seen[False, True], seen[False, False], seen['no safe square']) >= 30, seen


def test_one_free_square_for_a_bishop():
    """The board is full of White's own pawns but for the squares named. A black pawn guards the free square from the next file only;
    a black knight guards the square it can leap over only if it has somewhere to land."""
    def frozen_counts(free, **others):
        pieces = {(r, c): Pawn('white') for r in range(8) for c in range(8)}
        pieces.update({(7, 7): King('white'), (0, 0): King('black'), (7, 0): Bishop('white')})
        pieces[7, 0].moved_last_turn = pieces[7, 0].moved_by_queen = True
        for name, at in others.items():
            pieces[at] = {'pawn': Pawn('black'), 'knight': Knight('black'), 'own_knight': Knight('white'), 'own_rook': Rook('white')}[name]
        for at in free:
            del pieces[at]
        engine = _engine('white', pieces)
        counts = engine.board.get_state_hash('white') != _engine('white', _unmarked(pieces)).board.get_state_hash('white')
        assert _gdl_marks(_engine('white', _marked(pieces)), 'frozen_in') == ({'a1'} if counts else set())
        return counts

    def _marked(pieces):
        pieces[7, 0].moved_last_turn = pieces[7, 0].moved_by_queen = True
        return pieces

    def _unmarked(pieces):
        pieces[7, 0].moved_last_turn = pieces[7, 0].moved_by_queen = False
        return pieces

    assert frozen_counts([(4, 4)])
    assert not frozen_counts([(4, 4)], pawn=(4, 5))
    assert frozen_counts([(4, 4)], pawn=(4, 6))
    assert frozen_counts([(4, 4)], knight=(4, 3))
    assert not frozen_counts([(4, 4), (4, 5)], knight=(4, 3))
    assert frozen_counts([(4, 4), (4, 5)], own_knight=(4, 3))          # White's own pieces guard nothing
    assert frozen_counts([(4, 4), (4, 5)], own_rook=(5, 4))


def test_the_boulder_on_the_intersection_shuts_the_two_diagonals():
    """From d4 to e5 nothing passes while the boulder stands between them: a king or a queen cannot take the invulnerable knight
    there anyway, and a pawn shut in on all other squares has no turn."""
    for boulder in (True, False):
        for kind in (King, Queen):
            pieces = {(4, 3): kind('white'), (3, 4): Knight('black'), (0, 7): King('black')}
            if kind is Queen:
                pieces[7, 7] = King('white')
            pieces[3, 4].invulnerable = True
            engine = _engine('white', pieces, boulder=boulder)
            counts = engine.board.get_state_hash('white')[-1][1] != ()
            assert counts == (not boulder) and _gdl_marks(engine, 'invulnerable_in') == ({'e5'} if counts else set())
        pieces = _with_kings({(4, 3): Pawn('white'), (3, 4): Rook('black'), (3, 3): Rook('white'), (4, 2): Rook('white'),
                              (4, 4): Rook('white')})
        pieces[4, 3].moved_by_queen = True
        engine = _engine('white', pieces, boulder=boulder)
        assert engine.board._has_turn(4, 3) == (not boulder)
        assert _gdl_marks(engine, 'frozen_in') == (set() if boulder else {'d4'})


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
