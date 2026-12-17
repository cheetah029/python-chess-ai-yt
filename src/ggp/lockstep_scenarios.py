"""Scenario games for the lockstep check (issue #450).

Random games from the opening reach most rules, but rare paths need a
start position and a steering policy. A scenario returns
(engine, ggp, policy) for one seed. The GDL starts from the converted
position and from then on evolves ONLY by its own `next`. Each scenario
names the audit rows it exists to exercise.
"""

import copy
import random

from .cross_validation import board_to_gdl_facts
from . import lockstep

#: Whether the ENGINE plays with the Tiny Endgame rule. On since the GDL
#: states its activation (#539); every scenario is checked with it.
ENGINE_TINY = True


def _sq(name):
    return 8 - int(name[1]), ord(name[0]) - ord('a')


def from_position(gdl_path, pieces, mover='white', turn=10,
                  captured=None, prepare=None, tiny=None):
    """An engine on exactly `pieces` ({'e1': King('white'), ...}) and the
    GDL on the converted position. The repetition histories agree: the
    engine has counted the current state once, and the GDL's `seen` holds
    the states BEFORE the current one (none)."""
    from engine import GameEngine
    from square import Square
    from ggp.game import GGPGame

    if tiny is None:
        tiny = ENGINE_TINY
    engine = GameEngine(max_turns=10 ** 6, enable_tiny_endgame=tiny)
    board = engine.board
    for r in range(8):
        for c in range(8):
            board.squares[r][c] = Square(r, c)
    board.boulder = None
    board.turn_number = turn
    engine.turn_number = turn
    board.captured_pieces = copy.deepcopy(captured or
                                          {'white': [], 'black': []})
    for name, piece in pieces.items():
        r, c = _sq(name)
        board.squares[r][c] = Square(r, c, copy.deepcopy(piece))
    engine.current_player = mover
    if prepare is not None:
        prepare(board)
    board.tiny_endgame_active = False
    board.distance_counts = [0] * 15
    if tiny and board.is_tiny_endgame():
        board.init_tiny_endgame()
    board.state_history = {board.get_state_hash(mover): 1}
    ggp = GGPGame.from_file(gdl_path)
    ggp.state = set(board_to_gdl_facts(board, mover))
    return engine, ggp


#: A pawn on each side, out of the way. A repetition scenario carries
#: them so the position never qualifies for the Tiny Endgame (a pawn
#: remains), whose limit would otherwise forbid turns before any third
#: occurrence (#539).
QUIET_PAWNS = (('h2', 'white'), ('a7', 'black'))


def with_quiet_pawns(pieces):
    from piece import Pawn
    out = dict(pieces)
    for square, colour in QUIET_PAWNS:
        out.setdefault(square, Pawn(colour))
    return out


def opened(engine, ggp, term):
    """Play `term` (an engine term) on both sides, then start the game's
    history there: the engine counts the current state once and the GDL
    has no earlier states. Both sides compute the resulting state's flags
    themselves (freeze, invulnerability, arming, moved flags, boulder
    memory), so a scenario can START in the state it wants to repeat."""
    by_term, _ = lockstep.engine_moves(engine)
    player = engine.current_player
    gdl_move = next(m for m in sorted(ggp.legal_moves(player), key=repr)
                    if isinstance(m, tuple)
                    and lockstep._normalize_manipulate(m) == term)
    other = [r for r in ggp.roles if r != player][0]
    engine.execute_turn(by_term[term])
    ggp.step({player: gdl_move, other: 'noop'})
    board = engine.board
    board.state_history = {board.get_state_hash(engine.current_player): 1}
    ggp.state = {f for f in ggp.state
                 if not (isinstance(f, tuple) and f
                         and f[0] == 'state_repetition_count')}
    return engine, ggp


def cycle_policy(rng, white, black):
    """Each side plays its own fixed cycle of turns (engine terms), so a
    chosen position recurs until its third occurrence is FORBIDDEN for
    exactly the cycle's next turn; then a random legal turn is played and
    the cycle resumes. Used to make the Repetition Rule bite on states
    that carry a particular identity field (#450, mutation testing)."""
    index = {'white': 0, 'black': 0}
    cycles = {'white': list(white), 'black': list(black)}

    def choose(terms, engine, ply):
        side = engine.current_player
        cycle = cycles[side]
        want = cycle[index[side] % len(cycle)]
        index[side] += 1
        if want in terms:
            return want
        return terms[rng.randrange(len(terms))]
    return choose


def capture_policy(rng, bias=0.6):
    """Captures and promotions first, with probability `bias`."""
    def choose(terms, engine, ply):
        board = engine.board
        taking = [t for t in terms if not lockstep._reversible(board, t)]
        if taking and rng.random() < bias:
            return taking[rng.randrange(len(taking))]
        return terms[rng.randrange(len(terms))]
    return choose


def rare_capture_policy(rng, words=('jump', 'reactive'), bias=0.9,
                        plain=0.5):
    """Turns whose kind names one of `words` first (jump captures,
    reactive captures, manipulated jump captures), with probability
    `bias`; then other captures, with probability `plain`; then any
    turn (#539: the Tiny Endgame's count reset after these rare
    captures)."""
    def choose(terms, engine, ply):
        rare = [t for t in terms
                if any(w in str(t[0]) for w in words)]
        if rare and rng.random() < bias:
            return rare[rng.randrange(len(rare))]
        taking = [t for t in terms
                  if not lockstep._reversible(engine.board, t)]
        if taking and rng.random() < plain:
            return taking[rng.randrange(len(taking))]
        if plain == 0:
            quiet = [t for t in terms
                     if lockstep._reversible(engine.board, t)]
            if quiet:
                return quiet[rng.randrange(len(quiet))]
        return terms[rng.randrange(len(terms))]
    return choose


def scripted_then(first, rest):
    """Play the engine terms `first` in order, then follow `rest`."""
    def choose(terms, engine, ply):
        if ply < len(first):
            if first[ply] not in terms:
                raise ValueError('scripted turn {} is not legal: {}'
                                 .format(first[ply], terms))
            return first[ply]
        return rest(terms, engine, ply)
    return choose


def royal_capturing_promotions():
    """Promotions that capture a royal piece AND switch the Tiny Endgame
    on (#570): {scenario: [(pieces, mover, term, distance, ghost)]}.

    `distance` is the royal distance of the resulting position, known by
    hand (RULEBOOK: Manhattan distance between the closest pair of
    opposing royal pieces, measured in the resulting position); `ghost`
    is the distance with the captured royal still counted, the value the
    GDL recorded before #570. Each layout is pawnless after the turn and
    balanced (cancel-queens + 1-to-2)."""
    from piece import King, Pawn, Queen, Rook
    promoted = Queen('black', is_royal=False)
    return {
        'tiny_promotion_takes_royal': [
            # g7xh8 diagonally takes the black KING; black keeps its
            # royal queen a1. Q vs Q, 0 vs 0: balanced. f6-a1 = 5 + 5.
            ({'f6': King('white'), 'g7': Pawn('white'),
              'h8': King('black'), 'a1': Queen('black')},
             'white', ('promote', 'g', '7', 'h', '8', 'queen'), 10, 4),
            # g7xg8 straight ahead takes the black ROYAL QUEEN; black
            # keeps its king a1 and a rook. Q vs R: r = 1, difference 1,
            # balanced. f6-a1 = 10; the ghost f6-g8 = 1 + 2.
            ({'f6': King('white'), 'g7': Pawn('white'),
              'g8': Queen('black'), 'a1': King('black'),
              'a8': Rook('black')},
             'white', ('promote', 'g', '7', 'g', '8', 'queen'), 10, 3),
        ],
        'tiny_manipulated_promotion_takes_royal': [
            # Black's royal queen g1 pushes the white pawn g7 onto
            # black's own KING h8. Q vs Q: balanced. f6-g1 = 1 + 5.
            ({'f6': King('white'), 'g7': Pawn('white'),
              'h8': King('black'), 'g1': Queen('black')},
             'black', ('manipulate_promote', 'g', '7', 'h', '8', 'queen'),
             6, 4),
            # Black's promoted queen g1 pushes the pawn straight onto
            # black's own ROYAL QUEEN g8; black keeps its king a1.
            # Q vs Q: balanced. f6-a1 = 10; the ghost f6-g8 = 3.
            ({'f6': King('white'), 'g7': Pawn('white'),
              'g8': Queen('black'), 'a1': King('black'), 'g1': promoted},
             'black', ('manipulate_promote', 'g', '7', 'g', '8', 'queen'),
             10, 3),
        ],
    }


def scenarios():
    """{name: (builder(gdl_path, seed) -> (engine, ggp, policy), rows)}"""
    from piece import Bishop, Boulder, King, Knight, Pawn, Queen, Rook

    def boulder_at(name):
        def prepare(board):
            b = Boulder()
            b.first_move = False
            b.on_intersection = False
            r, c = _sq(name)
            board.squares[r][c].piece = b
        return prepare

    out = {}

    def opening(path, seed):
        from engine import GameEngine
        from ggp.game import GGPGame
        return (GameEngine(max_turns=10 ** 6,
                           enable_tiny_endgame=ENGINE_TINY),
                GGPGame.from_file(path),
                lockstep.random_policy(random.Random(seed)))
    out['opening'] = (opening, 'every row reached by play from the start')

    def repetition_kings(path, seed):
        e, g = from_position(path, {'a1': King('white'), 'h8': King('black'),
                                    'h2': Pawn('white'), 'a7': Pawn('black')})
        return e, g, lockstep.repetition_seeking_policy(random.Random(seed),
                                                        seek=0.97)
    out['repetition_kings'] = (repetition_kings,
                               'Repetition Rule: third occurrence forbidden')

    def repetition_rooks(path, seed):
        e, g = from_position(path, {'e1': King('white'), 'e8': King('black'),
                                    'a1': Rook('white'), 'h1': Rook('white'),
                                    'h8': Rook('black'), 'a7': Pawn('black')})
        return e, g, lockstep.repetition_seeking_policy(random.Random(seed),
                                                        seek=0.97)
    out['repetition_rooks'] = (repetition_rooks,
                               'Repetition Rule with sliding pieces')

    def repetition_queens(path, seed):
        """Base-form queens: manipulation, freeze and the consulted
        moved-last-turn flag enter the identities that repeat."""
        e, g = from_position(path, {'a1': King('white'), 'h8': King('black'),
                                    'c3': Queen('white'), 'f6': Queen('black'),
                                    'b2': Rook('white'), 'g7': Knight('black'),
                                    'h2': Pawn('white')})
        return e, g, lockstep.repetition_seeking_policy(random.Random(seed),
                                                        seek=0.9)
    out['repetition_queens'] = (repetition_queens,
                                'Repetition: identity fields (freeze, '
                                'moved flag, queen markers)')

    # Repetition for every reversible kind of turn (#450, added after
    # mutation testing showed the guard on most legal rules was never
    # exercised): each scenario is reached only if the third occurrence
    # is actually forbidden for that kind of turn.
    def _seek(seed):
        return lockstep.repetition_seeking_policy(random.Random(seed),
                                                  seek=0.97)

    def repetition_queen_moves(path, seed):
        """Base-form queens that can only step: the enemy king and queen
        cannot be manipulated, and no other piece stands in a queen's
        line of sight, so the queens' one-square moves are what repeats."""
        e, g = from_position(path, with_quiet_pawns(
            {'a1': King('white'), 'h8': King('black'),
             'b3': Queen('white'), 'g6': Queen('black')}))
        rng = random.Random(seed)
        seek = lockstep.repetition_seeking_policy(rng, seek=0.97)

        def choose(terms, engine, ply):
            queen = [t for t in terms if t[0] == 'move' and t[1] == 'queen'
                     and lockstep._reversible(engine.board, t)]
            if queen and rng.random() < 0.7:
                return seek(queen, engine, ply)
            return seek(terms, engine, ply)
        return e, g, choose
    out['repetition_queen_moves'] = (repetition_queen_moves,
                                     'Repetition: base-form queen steps')

    def repetition_knights(path, seed):
        e, g = from_position(path, {'a1': King('white'), 'h8': King('black'),
                                    'c3': Knight('white'),
                                    'f6': Knight('black'),
                                    'h2': Pawn('white'), 'a7': Pawn('black')})
        return e, g, _seek(seed)
    out['repetition_knights'] = (repetition_knights,
                                 'Repetition: knight moves')

    def repetition_bishops(path, seed):
        e, g = from_position(path, {'a1': King('white'), 'h8': King('black'),
                                    'c1': Bishop('white'),
                                    'f8': Bishop('black'),
                                    'h2': Pawn('white'), 'a7': Pawn('black')})
        return e, g, _seek(seed)
    out['repetition_bishops'] = (repetition_bishops,
                                 'Repetition: bishop teleports')

    def repetition_boulder(path, seed):
        e, g = from_position(path, {'a1': King('white'), 'h8': King('black'),
                                    'h2': Pawn('white'), 'a7': Pawn('black')},
                             prepare=boulder_at('d4'))
        return e, g, _seek(seed)
    out['repetition_boulder'] = (repetition_boulder,
                                 'Repetition: boulder moves (cooldown, '
                                 'no-return memory)')

    def repetition_pawns_sideways(path, seed):
        e, g = from_position(path, {'a1': King('white'), 'h8': King('black'),
                                    'd3': Pawn('white'), 'e6': Pawn('black')})
        return e, g, _seek(seed)
    out['repetition_pawns_sideways'] = (repetition_pawns_sideways,
                                        'Repetition: sideways pawn moves')

    def repetition_transform(path, seed):
        e, g = from_position(path, {'a1': King('white'), 'h8': King('black'),
                                    'c3': Queen('white'), 'f6': Queen('black'),
                                    'h2': Pawn('white'), 'a7': Pawn('black')},
                             captured={'white': ['rook', 'knight', 'bishop'],
                                       'black': ['rook', 'knight', 'bishop']})
        return e, g, _seek(seed)
    out['repetition_transform'] = (repetition_transform,
                                   'Repetition: transformations (actions)')

    def repetition_manipulate(path, seed):
        e, g = from_position(path, {'a1': King('white'), 'h8': King('black'),
                                    'd1': Queen('white'), 'e8': Queen('black'),
                                    'd5': Rook('black'), 'e4': Rook('white'),
                                    'h2': Pawn('white'), 'a7': Pawn('black')})
        rng = random.Random(seed)
        seek = lockstep.repetition_seeking_policy(rng, seek=0.97)

        def choose(terms, engine, ply):
            # Prefer a reversible manipulation: the seeking policy scores
            # turns by the engine's spatial-move simulation, which never
            # ranks a manipulation first, so on its own it never steers
            # manipulations into repetition.
            manip = [t for t in terms if t[0] == 'manipulate'
                     and lockstep._reversible(engine.board, t)]
            if manip and rng.random() < 0.6:
                return manip[rng.randrange(len(manip))]
            return seek(terms, engine, ply)
        return e, g, choose
    out['repetition_manipulate'] = (repetition_manipulate,
                                    'Repetition: manipulations (actions)')

    # Repetition on states that carry each identity field (#450): a
    # field nobody repeats is a field whose encoding nobody checks.
    def _cycle(path, seed, pieces, white, black, **kw):
        """START in the state white's first cycle turn produces (black to
        move) and cycle back to it, so it is the first state to recur and
        its third occurrence is forbidden for WHITE's turn -- the turn
        that creates the identity field under test -- not a king
        shuffle."""
        e, g = from_position(path, with_quiet_pawns(pieces), **kw)
        opened(e, g, white[0])
        return e, g, cycle_policy(random.Random(seed),
                                  list(white[1:]) + [white[0]], black)

    def _k(a, b):
        return ('move', 'king', a[0], a[1], b[0], b[1])

    black_king = [_k('h8', 'g8'), _k('g8', 'h8')]

    def identity_frozen(path, seed):
        """A manipulated rook is frozen in the state that recurs."""
        return _cycle(path, seed, {'a1': King('white'), 'h8': King('black'),
                                   'd1': Queen('white'), 'd5': Rook('black')},
                      [('manipulate', 'd', '5', 'd', '6'),
                       ('manipulate', 'd', '6', 'd', '5')], black_king)
    out['identity_frozen'] = (identity_frozen,
                              'Repetition: states with a frozen piece')

    def identity_invulnerable(path, seed):
        """A knight vaults its own pawn and lands beside an enemy pawn:
        invulnerable in the state that recurs."""
        return _cycle(path, seed, {'a1': King('white'), 'h8': King('black'),
                                   'c3': Knight('white'), 'c4': Pawn('white'),
                                   'd6': Pawn('black'), 'd2': Pawn('black')},
                      [('move', 'knight', 'c', '3', 'c', '5'),
                       ('move', 'knight', 'c', '5', 'c', '3')], black_king)
    out['identity_invulnerable'] = (identity_invulnerable,
                                    'Repetition: states with an '
                                    'invulnerable knight')

    def identity_armed(path, seed):
        """A rook leaves a bishop's diagonal: the bishop is armed, and the
        rook's moved flag is consulted, in the state that recurs."""
        return _cycle(path, seed, {'h1': King('white'), 'h8': King('black'),
                                   'd5': Rook('white'), 'a8': Bishop('black')},
                      [('move', 'rook', 'd', '5', 'd', '4'),
                       ('move', 'rook', 'd', '4', 'd', '5')],
                      [_k('h8', 'g8'), _k('g8', 'h8')])
    out['identity_armed'] = (identity_armed,
                             'Repetition: states with an armed bishop')

    def identity_moved_queen(path, seed):
        """A rook moves into an enemy base-form queen's line of sight: its
        moved flag is consulted (manipulation Restriction 2)."""
        return _cycle(path, seed, {'a1': King('white'), 'h8': King('black'),
                                   'd4': Rook('white'), 'h5': Queen('black')},
                      [('move', 'rook', 'd', '4', 'd', '5'),
                       ('move', 'rook', 'd', '5', 'd', '4')], black_king)
    out['identity_moved_queen'] = (identity_moved_queen,
                                   'Repetition: moved flag consulted by '
                                   'a queen')

    def identity_moved_knight(path, seed):
        """A rook moves beside an enemy knight: its moved flag is
        consulted (jump-capture eligibility)."""
        return _cycle(path, seed, {'a1': King('white'), 'h8': King('black'),
                                   'd4': Rook('white'), 'f6': Knight('black')},
                      [('move', 'rook', 'd', '4', 'e', '4'),
                       ('move', 'rook', 'e', '4', 'd', '4')], black_king)
    out['identity_moved_knight'] = (identity_moved_knight,
                                    'Repetition: moved flag consulted by '
                                    'a knight')

    def identity_boulder_memory(path, seed):
        """The boulder goes round three squares, so its no-return memory
        is part of the states that recur."""
        return _cycle(path, seed, {'a1': King('white'), 'h8': King('black')},
                      [('move', 'boulder', 'd', '4', 'd', '5'),
                       _k('a1', 'a2'),
                       ('move', 'boulder', 'd', '5', 'e', '5'),
                       _k('a2', 'a1'),
                       ('move', 'boulder', 'e', '5', 'd', '4'),
                       _k('a1', 'a2'),
                       ('move', 'boulder', 'd', '4', 'd', '5'),
                       _k('a2', 'a1'),
                       ('move', 'boulder', 'd', '5', 'e', '5'),
                       _k('a1', 'a2'),
                       ('move', 'boulder', 'e', '5', 'd', '4'),
                       _k('a2', 'a1')], black_king,
                      prepare=boulder_at('d4'))
    out['identity_boulder_memory'] = (identity_boulder_memory,
                                      'Repetition: boulder no-return memory')

    def identity_intersection(path, seed):
        """Kings shuffle while the boulder still stands on the central
        intersection."""
        def on_intersection(board):
            b = Boulder()
            b.on_intersection = True
            board.boulder = b
        return _cycle(path, seed, {'a1': King('white'), 'h8': King('black')},
                      [_k('a1', 'a2'), _k('a2', 'a1')], black_king,
                      prepare=on_intersection)
    out['identity_intersection'] = (identity_intersection,
                                    'Repetition: boulder on the intersection')

    # The same board reached two ways, once straight after a piece moved
    # (its moved flag consulted) and once after an unrelated king move
    # (not consulted): the engine counts them as different states, so an
    # identity rule that merges or splits them wrongly is caught (#450).
    def _two_ways(path, seed, pieces, mover_out, mover_in, **kw):
        e, g = from_position(path, with_quiet_pawns(pieces), **kw)
        white = [mover_in, _k('a1', 'b1'), _k('b1', 'a1'), mover_out]
        return e, g, cycle_policy(random.Random(seed), white, black_king)

    def identity_two_ways_knight_queen(path, seed):
        """A queen in knight form beside the rook's square consults the
        rook's moved flag."""
        queen = Knight('black')
        queen.is_transformed = True
        return _two_ways(path, seed, {'a1': King('white'),
                                      'h8': King('black'),
                                      'd4': Rook('white'), 'e6': queen},
                         ('move', 'rook', 'd', '5', 'd', '4'),
                         ('move', 'rook', 'd', '4', 'd', '5'),
                         captured={'white': [],
                                   'black': ['knight']})
    out['identity_two_ways_knight_queen'] = (
        identity_two_ways_knight_queen,
        'Repetition: moved flag consulted by a queen in knight form')

    def identity_two_ways_crossing(path, seed):
        """A base-form queen's diagonal crosses the boulder on the
        intersection, so it does NOT see the rook's square and the flag is
        not consulted -- both ways give the same state."""
        def on_intersection(board):
            b = Boulder()
            b.on_intersection = True
            board.boulder = b
        return _two_ways(path, seed, {'a1': King('white'),
                                      'h8': King('black'),
                                      'f5': Rook('white'),
                                      'b2': Queen('black')},
                         ('move', 'rook', 'f', '6', 'f', '5'),
                         ('move', 'rook', 'f', '5', 'f', '6'),
                         prepare=on_intersection)
    out['identity_two_ways_crossing'] = (
        identity_two_ways_crossing,
        'Repetition: a queen line blocked at the intersection')

    def tiny_balance(path, seed):
        """K+Q vs K+R+R: r = 1, N_L - N_M = 2, balanced (active). Taking
        a rook keeps it balanced (reset and re-init); further captures
        unbalance it (deactivation)."""
        e, g = from_position(path, {'d1': King('white'), 'e8': King('black'),
                                    'd4': Queen('white'), 'a8': Rook('black'),
                                    'h8': Rook('black')})
        return e, g, capture_policy(random.Random(seed), bias=0.3)
    out['tiny_balance'] = (tiny_balance,
                           'Tiny Endgame: activation, reset, re-init, '
                           'deactivation, limit')

    def tiny_activate_by_capture(path, seed):
        """K+R+N vs K+R: unbalanced (N 2 vs 1); a capture of the knight
        balances it and activates the rule."""
        e, g = from_position(path, {'g1': King('white'), 'g8': King('black'),
                                    'c3': Rook('white'), 'e4': Knight('white'),
                                    'c6': Rook('black')})
        return e, g, capture_policy(random.Random(seed), bias=0.5)
    out['tiny_activate_by_capture'] = (tiny_activate_by_capture,
                                       'Tiny Endgame: activation after a '
                                       'capture')

    def tiny_boulder(path, seed):
        """Tiny Endgame with the boulder next to a king: a king taking it
        resets the counts (#407)."""
        e, g = from_position(path, {'d1': King('white'), 'e8': King('black'),
                                    'a1': Rook('white'), 'h8': Rook('black')},
                             prepare=boulder_at('e2'))
        return e, g, capture_policy(random.Random(seed), bias=0.5)
    out['tiny_boulder'] = (tiny_boulder,
                           'Tiny Endgame: king takes boulder resets counts')

    def tiny_by_promotion(path, seed):
        """The last pawn promotes: the position becomes pawnless, and with
        K+Q vs K+R it qualifies, so the rule switches on after a
        non-capture turn (the engine's promotion path)."""
        e, g = from_position(path, {'a1': King('white'), 'h8': King('black'),
                                    'c7': Pawn('white'), 'e4': Rook('black')})
        return e, g, capture_policy(random.Random(seed), bias=0.9)
    out['tiny_by_promotion'] = (tiny_by_promotion,
                                'Tiny Endgame: activation when the last '
                                'pawn promotes')

    def _takes_royal(name):
        def build(path, seed):
            """The promotion of royal_capturing_promotions()[name], then
            the game played on (#570)."""
            layouts = royal_capturing_promotions()[name]
            pieces, mover, term, _d, _ghost = layouts[seed % len(layouts)]
            e, g = from_position(path, pieces, mover=mover)
            return e, g, scripted_then(
                [term], capture_policy(random.Random(seed), bias=0.5))
        return build
    out['tiny_promotion_takes_royal'] = (
        _takes_royal('tiny_promotion_takes_royal'),
        'Tiny Endgame: a promotion takes a royal and switches the rule on')
    out['tiny_manipulated_promotion_takes_royal'] = (
        _takes_royal('tiny_manipulated_promotion_takes_royal'),
        'Tiny Endgame: a manipulated promotion takes a royal and switches '
        'the rule on')

    def tiny_limit(path, seed):
        """K+R vs K+R, active from the start, shuffling: distance counts
        climb to the limit, turns are forbidden, and a player can run out
        of legal turns."""
        e, g = from_position(path, {'a1': King('white'), 'h8': King('black'),
                                    'd4': Rook('white'), 'e5': Rook('black')})
        return e, g, lockstep.repetition_seeking_policy(random.Random(seed),
                                                        seek=0.5)
    out['tiny_limit'] = (tiny_limit, 'Tiny Endgame: the limit forbids turns')

    def tiny_rare_captures(path, seed):
        """Active from the start; the royal queen, in knight or bishop
        form, among enemy rooks: jump and reactive captures by a royal
        piece while the counts are live, the rule staying on after them
        (#539 mutation survivors)."""
        # The royal queen, transformed, makes the capture: the royal
        # distance after a jump or reactive capture depends on where it
        # lands (RULEBOOK: royal distance is between the closest pair of
        # opposing ROYAL pieces, the royal queen included). Q vs R + R is
        # r = 1, difference 2; after taking a rook, difference 1, so the
        # rule stays on and the counts restart at the new distance.
        def royal(form):
            queen = form('white')
            queen.is_transformed = True
            queen.is_royal = True
            return queen
        layouts = [
            {'a1': King('white'), 'h8': King('black'),
             'd4': royal(Knight), 'e5': Rook('black'), 'f4': Rook('black')},
            {'a1': King('white'), 'h8': King('black'),
             'd4': royal(Bishop), 'e5': Rook('black'), 'c5': Rook('black')},
            {'a1': King('white'), 'h8': King('black'),
             'd4': royal(Knight), 'd5': Rook('black'), 'c6': Rook('black')},
        ]
        e, g = from_position(path, layouts[seed % 3],
                             captured={'white': ['knight', 'bishop'],
                                       'black': []})
        # No ordinary captures: the first capture is the rare one, made
        # while the rule is on.
        return e, g, rare_capture_policy(random.Random(seed), plain=0)
    out['tiny_rare_captures'] = (tiny_rare_captures,
                                 'Tiny Endgame: jump, reactive and '
                                 'manipulated jump captures while active')

    def promotion(path, seed):
        """Pawns one step from promotion, with a rook and a knight already
        captured so every form is available to both sides."""
        e, g = from_position(path, {'a1': King('white'), 'h8': King('black'),
                                    'c7': Pawn('white'), 'f2': Pawn('black'),
                                    'd4': Queen('white'), 'e5': Queen('black'),
                                    'g7': Pawn('black'), 'b2': Pawn('white')},
                             captured={'white': ['rook', 'knight', 'bishop'],
                                       'black': ['rook', 'knight', 'bishop']})
        return e, g, capture_policy(random.Random(seed), bias=0.7)
    out['promotion'] = (promotion, 'Promotion to each form, manipulated '
                                   'promotion')

    def double_manipulation_knight(path, seed):
        """Black to move; White just manipulated Black's rook onto e5,
        next to White's knight d4; Black's base queen a7 sees d4."""
        def prepare(board):
            r, c = _sq('e5')
            board.squares[r][c].piece.moved_last_turn = True
            board.squares[r][c].piece.moved_by_queen = True
        e, g = from_position(path, {'a1': King('white'), 'h1': Queen('white'),
                                    'h8': King('black'), 'a7': Queen('black'),
                                    'd4': Knight('white'), 'e5': Rook('black'),
                                    'b2': Pawn('white'), 'g7': Pawn('black')},
                             mover='black', prepare=prepare)
        rng = random.Random(seed)
        rest = capture_policy(rng, bias=0.5)

        def choose(terms, engine, ply):
            # Seeds alternate: accept the jump-capture, or decline it.
            if ply == 0:
                want = ('manipulate_jump_capture' if seed % 2 == 0
                        else 'manipulate')
                pick = [t for t in terms if t[0] == want
                        and t[1:3] == ('d', '4')]
                if pick:
                    return pick[rng.randrange(len(pick))]
            return rest(terms, engine, ply)
        return e, g, choose
    out['double_manipulation_knight'] = (
        double_manipulation_knight,
        'Knight jump-capture through a double manipulation')

    def bishops(path, seed):
        """Bishops and queens-as-bishop: teleport safety, reactive
        arming and capture, the boulder on the intersection blocking a
        centre diagonal."""
        from engine import GameEngine  # noqa: F401
        e, g = from_position(path, {'a1': King('white'), 'h8': King('black'),
                                    'c1': Bishop('white'), 'f8': Bishop('black'),
                                    'd2': Pawn('white'), 'e7': Pawn('black'),
                                    'b3': Knight('white'), 'g6': Knight('black'),
                                    'c3': Queen('white'), 'f6': Queen('black')},
                             captured={'white': ['bishop'],
                                       'black': ['bishop']})
        return e, g, capture_policy(random.Random(seed), bias=0.4)
    out['bishops'] = (bishops, 'Bishop teleport safety, reactive capture, '
                               'queen-as-bishop')
    return out
