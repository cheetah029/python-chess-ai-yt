from const import *
from square import Square, FIXED_SQUARES
from piece import *
from move import Move
import copy
import os

_NO_REACH = frozenset()
_REACH = {}


def _threat_reach(piece, index):
    """The squares whose occupants `Board._compute_threat_squares` reads
    for `piece` standing on square `index` (row * 8 + col) (#279).

    Read off that method, branch by branch:

    - KNIGHT: whether each of its sixteen landing squares is empty and
      whether each jumped square holds a piece -- all within two squares
      in both directions, so the 5x5 box around it.
    - ROOK: whether each orthogonal neighbour is empty, then the rays
      from it at right angles until the first occupied square -- all on
      the rows just above and below it and the columns just left and
      right of it.
    - PAWN, QUEEN, KING, BOULDER: their own square and the boulder's
      intersection flag only; no other square's occupant. BISHOP and
      anything else: nothing.

    A superset is safe -- it only recomputes more -- and a missing
    square is a stale threat, which the differential test catches.
    """
    if isinstance(piece, Knight):
        kind = 'knight'
    elif isinstance(piece, Rook):
        kind = 'rook'
    else:
        return _NO_REACH
    reach = _REACH.get((kind, index))
    if reach is None:
        row, col = divmod(index, COLS)
        if kind == 'knight':
            reach = frozenset(r * COLS + c
                              for r in range(row - 2, row + 3)
                              for c in range(col - 2, col + 3)
                              if 0 <= r < ROWS and 0 <= c < COLS)
        else:
            reach = frozenset(r * COLS + c
                              for r in range(ROWS) for c in range(COLS)
                              if abs(r - row) == 1 or abs(c - col) == 1)
        _REACH[(kind, index)] = reach
    return reach


class Board:

    # Knight rule modes:
    #   'v2'     — current rules: reactive jump-capture (capture the
    #              jumped piece only if it moved on the immediately
    #              preceding turn) + post-non-capture-jump invulnerability
    #              for one opponent turn.
    #   'legacy' — pre-v2 rules: after any jump over a piece, the knight
    #              may capture any adjacent enemy to the landing square.
    #              No invulnerability. Preserved for `main_v0.py` and
    #              `main_v1.py` snapshots, which are historical reference
    #              implementations that should retain the original knight.
    KNIGHT_MODE_V2 = 'v2'
    KNIGHT_MODE_LEGACY = 'legacy'

    # CLASS-LEVEL DEFAULTS, and deliberately so. Test helpers build
    # boards with `Board.__new__(Board)` and set fields by hand, so
    # every instance attribute added to `__init__` breaks them -- these
    # three broke seventeen tests before being moved here. As class
    # attributes they are inherited by any board however it was
    # constructed, and the ablation stays opt-in: a board nobody
    # configured plays the full rules.
    enable_knight_invulnerability = True
    enable_bishop_reactive = True
    enable_repetition = True

    def __init__(self, knight_mode=KNIGHT_MODE_V2,
                 enable_knight_invulnerability=True,
                 enable_bishop_reactive=True,
                 enable_repetition=True):
        # LGREF ablation switches that isolate ONE rule each (#228).
        # The pre-existing `knight_mode` does not: it substitutes a
        # different jump-capture rule and leaves radius-2 movement and
        # invulnerability in place, so nothing measured through it can
        # be attributed to the knight redesign. Each switch below gates
        # exactly one decision point, named in a comment at that point.
        self.knight_mode = knight_mode
        self.enable_knight_invulnerability = enable_knight_invulnerability
        self.enable_bishop_reactive = enable_bishop_reactive
        self.enable_repetition = enable_repetition
        self.squares = [[0, 0, 0, 0, 0, 0, 0, 0] for col in range(COLS)]
        self.last_move = None    # last spatial move (used for manipulation restriction)
        self.last_move_turn_number = None  # turn_number at the time of last_move; used to verify "moved on the immediately preceding turn" precisely (v2 knight reactive jump-capture)
        self.last_action = None  # last non-spatial action square (used for highlight only)
        self.boulder = None  # Boulder reference when on central intersection (not on any square)
        self.turn_number = 0  # incremented each turn; white turn 1 = turn 0
        self.captured_pieces = {'white': [], 'black': []}  # piece names captured per color
        self.state_history = {}  # {state_hash: count} for repetition rule
        self.tiny_endgame_active = False
        self.distance_counts = [0] * 15  # indices 0-14 for royal distances
        self._create()
        self._add_pieces('white')
        self._add_pieces('black')
        self._add_boulder()

    # ---- first-class last-move flags (2026-07-20 redesign) ---------------
    #
    # `piece.moved_last_turn` / `piece.reactive_armed` are the single
    # source of truth for every rule that consults the immediately
    # preceding move (manipulation Restriction 2, knight jump-capture
    # eligibility, bishop reactive capture). They are maintained HERE so
    # every apply path (UI, AI controller, engine, notation replay)
    # inherits them, and mirrored by the repetition simulations.
    # Armed-ness is computed from the PRE-move position (rulebook: the
    # piece "begins its move on a square within the bishop's diagonal
    # line-of-sight") — this fixes the former hash gap where a mover
    # landing on its own trail blocked the post-move LoS check.

    def _compute_armed_bishops(self, piece, initial):
        """PRE-move: every enemy bishop (incl. queens-as-bishop) of the
        about-to-move piece with clear diagonal LoS to its starting
        square. Returns piece refs (stable across the mutation). The
        neutral boulder arms nothing."""
        if piece.color == 'none' or initial.row < 0 or initial.col < 0:
            return []
        # Runs before every spatial move, so it walks the rows directly
        # and reads each square's piece once (#279).
        armed = []
        for r, line in enumerate(self.squares):
            for c, sq in enumerate(line):
                p = sq.piece
                if (p is not None and isinstance(p, Bishop)
                        and p.color != piece.color
                        and self._has_unblocked_diagonal_los(
                            r, c, initial.row, initial.col)):
                    armed.append(p)
        return armed

    def clear_turn_flags(self):
        """Clear moved_last_turn / reactive_armed on every piece.

        Runs at every turn, so it walks the rows directly and reads each
        square's piece once (#279)."""
        for line in self.squares:
            for sq in line:
                p = sq.piece
                if p is not None:
                    p.moved_last_turn = False
                    p.reactive_armed = False

    def _record_turn_flags(self, piece, armed_bishops):
        """End of a spatial move: expire the previous turn's flags,
        mark the mover, arm the pre-computed bishops. A boulder move
        ('none' color) expires flags without setting any."""
        self.clear_turn_flags()
        if piece.color != 'none':
            piece.moved_last_turn = True
        for b in armed_bishops:
            b.reactive_armed = True

    def record_action_turn(self):
        """A non-spatial action turn (transformation) completed: the
        previous move is no longer 'the immediately preceding turn',
        so all last-move flags expire. Called by every REAL
        transformation applier (main.py, AI controller, engine,
        notation replay) — NOT by transform_queen itself, which the
        repetition filter also calls in simulation."""
        self.clear_turn_flags()

    def snapshot_turn_flags(self):
        """Small save for simulations: the (piece, moved, armed)
        triples of currently-flagged pieces (at most the mover plus a
        few bishops)."""
        flagged = []
        for r in range(ROWS):
            for c in range(COLS):
                p = self.squares[r][c].piece
                if p is not None and (p.moved_last_turn or p.reactive_armed):
                    flagged.append((p, p.moved_last_turn, p.reactive_armed))
        return flagged

    def restore_turn_flags(self, flagged):
        """Inverse of snapshot_turn_flags (call after positions are
        restored)."""
        self.clear_turn_flags()
        for p, moved, armed in flagged:
            p.moved_last_turn = moved
            p.reactive_armed = armed

    def move(self, piece, move, testing=False):
        initial = move.initial
        final = move.final

        final_square_empty = self.squares[final.row][final.col].isempty()

        # First-class flags: armed-ness is a BEGIN-time fact — compute
        # before any mutation.
        armed_bishops = self._compute_armed_bishops(piece, initial)

        # Record capture (before overwriting the square)
        # Transformed queens are recorded as 'queen' (their true identity)
        if not final_square_empty:
            captured_piece = self.squares[final.row][final.col].piece
            if captured_piece and captured_piece.color in self.captured_pieces:
                name = 'queen' if captured_piece.is_transformed else captured_piece.name
                self.captured_pieces[captured_piece.color].append(name)

        # Boulder moving from intersection: don't clear initial square (it's not on one)
        if isinstance(piece, Boulder) and piece.on_intersection:
            self.squares[final.row][final.col].piece = piece
            self.boulder = None  # no longer on intersection
        else:
            # console board move update
            self.squares[initial.row][initial.col].piece = None
            self.squares[final.row][final.col].piece = piece

        if isinstance(piece, Pawn):
            pass
            # # en passant capture
            # diff = final.col - initial.col
            # if diff != 0 and final_square_empty: # Previously en_passant_empty
            #     # console board move update
            #     self.squares[initial.row][initial.col + diff].piece = None
            #     self.squares[final.row][final.col].piece = piece
            #     if not testing:
            #         sound = Sound(
            #             os.path.join('assets/sounds/capture.wav'))
            #         sound.play()

        if isinstance(piece, Knight):
            jumped = self.get_jumped_square(initial.row, initial.col, final.row, final.col)

            if self.knight_mode == Board.KNIGHT_MODE_LEGACY:
                # Legacy (pre-v2) knight: after any jump over a piece, the
                # player may capture any adjacent enemy to the landing
                # square. No invulnerability is granted. Used by the
                # `main_v0.py` and `main_v1.py` snapshot mainloops to
                # preserve their original rules.
                if final_square_empty and jumped:
                    jumped_row, jumped_col = jumped
                    if Square.in_range(jumped_row, jumped_col) and self.squares[jumped_row][jumped_col].has_piece():
                        targets = self._get_legacy_jump_capture_targets(
                            piece, final.row, final.col
                        )
                        if len(targets) > 0:
                            piece.moved = True
                            piece.clear_moves()
                            self.last_move = move
                            self.last_move_turn_number = self.turn_number
                            self._record_turn_flags(piece, armed_bishops)
                            return targets
            else:
                # v2 knight rules:
                #
                # - Jump capture: when an enemy piece moved (on the
                #   immediately preceding turn) into a square the knight
                #   can jump over, the knight may capture that piece by
                #   jumping over it. The capture/decline decision is
                #   deferred to the caller (UI or engine).
                # - Invulnerability after jumping: when the knight makes
                #   a non-capture spatial move that jumps over a piece,
                #   it gains invulnerability to capture for the immediately
                #   following opponent turn — **provided** the landing
                #   square is adjacent (chebyshev distance 1) to at least
                #   one enemy piece, and that adjacent enemy is not the
                #   jumped piece itself. A move that captures anything
                #   (standard capture at landing OR jump-capture of the
                #   jumped piece) does NOT grant invulnerability.
                #
                #   The adjacent-enemy condition is the v2 refinement
                #   that ties invulnerability to active engagement: the
                #   knight earns protection by charging into close range
                #   with an enemy, not by stalling behind friendly
                #   pieces or jumping in empty space.
                if jumped:
                    jumped_row, jumped_col = jumped
                    if Square.in_range(jumped_row, jumped_col) and self.squares[jumped_row][jumped_col].has_piece():
                        if final_square_empty and self._can_jump_capture(piece, jumped_row, jumped_col):
                            piece.moved = True
                            piece.clear_moves()
                            self.last_move = move
                            self.last_move_turn_number = self.turn_number
                            self._record_turn_flags(piece, armed_bishops)
                            return [(jumped_row, jumped_col)]
                        elif final_square_empty and self._invuln_grant_condition(
                            piece, final.row, final.col, jumped_row, jumped_col
                        ):
                            piece.invulnerable = True
                        # else: either standard capture at the landing
                        # (no invulnerability for capture turns), or the
                        # opposite-allegiance landing adjacency failed —
                        # jumped a friendly/boulder without an enemy at
                        # the landing, or jumped an enemy without a
                        # friendly/boulder at the landing ("leap between
                        # friend and foe" remake, 2026-06-14).

        # boulder: set cooldown, update memory, clear intersection flag
        if isinstance(piece, Boulder):
            piece.cooldown = 2  # both players must take a turn
            piece.last_square = (initial.row, initial.col)
            piece.first_move = False
            piece.on_intersection = False

        # king castling
        if isinstance(piece, King):
            if self.castling(initial, final) and not testing:
                diff = final.col - initial.col
                rook = piece.left_rook if (diff < 0) else piece.right_rook
                self.move(rook, rook.moves[-1])

        # move
        piece.moved = True

        # clear manipulation restrictions after the piece moves (restriction only lasts one turn)
        piece.forbidden_square = None
        piece.forbidden_zone = None

        # clear valid moves
        piece.clear_moves()

        # set last move (spatial) and clear action highlight. The
        # literal coordinates remain ONLY for the UI highlight — every
        # rule consults the first-class flags below instead.
        self.last_move = move
        self.last_move_turn_number = self.turn_number
        self.last_action = None
        self._record_turn_flags(piece, armed_bishops)

    # Radius-2 move offsets (must match knight_moves())
    KNIGHT_DIFFS = [
        (-2, 0),  (-2, 1),  (-1, 2),  (0, 2),
        (1, 2),   (2, 1),   (2, 0),   (2, -1),
        (1, -2),  (0, -2),  (-1, -2), (-2, -1),
        (-2, 2),  (2, 2),   (2, -2),  (-2, -2),
    ]

    # Jumped square offset for each move index (1 square along primary direction)
    KNIGHT_JUMPED_OFFSETS = [
        (-1, 0),  (-1, 0),  (0, 1),   (0, 1),
        (0, 1),   (1, 0),   (1, 0),   (1, 0),
        (0, -1),  (0, -1),  (0, -1),  (-1, 0),
        (-1, 1),  (1, 1),   (1, -1),  (-1, -1),
    ]

    def get_jumped_square(self, initial_row, initial_col, final_row, final_col):
        """Return (jumped_row, jumped_col) for a knight move, or None if invalid."""
        diff = (final_row - initial_row, final_col - initial_col)
        for i, d in enumerate(self.KNIGHT_DIFFS):
            if d == diff:
                dr, dc = self.KNIGHT_JUMPED_OFFSETS[i]
                return (initial_row + dr, initial_col + dc)
        return None

    def _get_legacy_jump_capture_targets(self, knight, landing_row, landing_col):
        """Legacy (pre-v2) jump-capture targets: every capturable enemy
        adjacent to the knight's landing square. Used only when this
        Board was instantiated with knight_mode='legacy' (i.e. for the
        `main_v0.py` and `main_v1.py` snapshot mainloops)."""
        targets = []
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0:
                    continue
                r, c = landing_row + dr, landing_col + dc
                if Square.in_range(r, c) and self.squares[r][c].has_capturable_enemy_piece(knight.color):
                    targets.append((r, c))
        return targets

    def _can_jump_capture(self, knight, jumped_row, jumped_col):
        """v2 reactive jump-capture eligibility for the knight.

        Returns True iff:
        - the jumped square holds an enemy piece (not friendly, not boulder,
          and not currently invulnerable), AND
        - that piece made a spatial move on the immediately preceding turn
          (its first-class `moved_last_turn` flag — set by Board.move,
          expired by the next turn including non-spatial actions).
        """
        # Enemy + uncapturable filters all live in has_capturable_enemy_piece (boulder,
        # friendly, and invulnerable pieces are all rejected there).
        if not self.squares[jumped_row][jumped_col].has_capturable_enemy_piece(knight.color):
            return False
        jumped_piece = self.squares[jumped_row][jumped_col].piece
        return bool(jumped_piece is not None and jumped_piece.moved_last_turn)

    def get_jump_capture_targets(self, piece, landing_row, landing_col):
        """Return list of (row, col) of enemy pieces eligible for the knight's
        v2 reactive jump-capture from a leap that landed at the given square.

        The new rule allows capturing only the JUMPED piece (the one in the
        knight's transit), and only if it moved on the immediately preceding
        turn. This helper exists for callers (engine.py) that need to know
        targets without invoking Board.move(); it must agree with the logic
        embedded in Board.move()'s knight branch.

        Returns either a single-element list `[(jumped_row, jumped_col)]` or
        an empty list. Adjacent (non-jumped) enemies are never returned.
        """
        # We don't have the initial square here, but landing + knight diff is
        # unique to the move; recover the jumped square by finding the move
        # offset (caller sets up landing relative to a known initial). The
        # Board.move() codepath already computes `jumped` directly and does
        # not call this method — this helper is primarily for the engine's
        # _predict_jump_targets path, which passes a precomputed jumped square.
        # For backward compatibility with any other caller, we return [] here.
        return []

    def get_jump_capture_targets_for_move(self, piece, initial_row, initial_col,
                                           final_row, final_col):
        """Convenience method for callers (engine.py) that have a planned
        knight move and want to know its jump-capture targets without
        executing the move. Returns the same shape as Board.move() would
        return for the knight branch: `[(jumped_row, jumped_col)]` or [].
        """
        if not self.squares[final_row][final_col].isempty():
            return []
        jumped = self.get_jumped_square(initial_row, initial_col, final_row, final_col)
        if jumped is None:
            return []
        jr, jc = jumped
        if not Square.in_range(jr, jc) or not self.squares[jr][jc].has_piece():
            return []
        if self._can_jump_capture(piece, jr, jc):
            return [(jr, jc)]
        return []

    def _has_adjacent_enemy_other_than_jumped(self, knight, landing_row, landing_col,
                                               jumped_row, jumped_col):
        """v2 adjacent-enemy condition for knight invulnerability.

        Returns True iff at least one enemy piece (relative to the knight)
        occupies a square that is chebyshev-distance-1 ("adjacent") from
        the knight's landing square AND is not the same square as the
        piece the knight jumped over.

        - "Enemy" follows Square.has_enemy_piece semantics (the broad
          form): opposing color, not the boulder. Whether the enemy is
          currently invulnerable is NOT relevant here — the condition
          checks for engagement / presence, not for capturability.
          An invulnerable enemy knight is still an enemy occupying an
          adjacent square, and the moving knight charging past one
          obstacle to land beside it still counts as a cavalry-charge
          engagement.
        - Friendly pieces and the boulder do not satisfy the condition.
        - The exclusion of the jumped square prevents a degenerate trigger
          where the only adjacent enemy is the one that was just jumped
          over (which is always adjacent to the landing by geometry of
          the radius-2 jump).

        This condition gates v2 knight invulnerability so that the
        knight only gains protection when actively engaging at close
        range with an enemy distinct from its launching obstacle —
        formalizing the "cavalry charge into enemy lines" thematic and
        preventing perpetual invulnerability cycles via friendly-piece
        bouncing in empty space.
        """
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                r, c = landing_row + dr, landing_col + dc
                if not Square.in_range(r, c):
                    continue
                if (r, c) == (jumped_row, jumped_col):
                    continue
                if self.squares[r][c].has_enemy_piece(knight.color):
                    return True
        return False

    def _jumped_is_friendly_side(self, knight, jumped_row, jumped_col):
        """Classify the jumped piece's allegiance for the knight-
        invulnerability rule. Returns True iff the piece at
        (jumped_row, jumped_col) is the BOULDER or the knight's own
        color ("friendly-side"); False for an enemy. Returns None if
        the square is empty or out of range (no jump happened).

        Under the 2026-06-14 "leap between friend and foe" remake the
        jumped piece's allegiance selects WHICH landing-adjacency is
        required (see _invuln_grant_condition) — it no longer gates
        invulnerability by itself.
        """
        if not Square.in_range(jumped_row, jumped_col):
            return None
        jumped_piece = self.squares[jumped_row][jumped_col].piece
        if jumped_piece is None:
            return None
        if isinstance(jumped_piece, Boulder):
            return True
        return jumped_piece.color == knight.color

    def _has_adjacent_friendly_or_boulder_other_than_jumped(
            self, knight, landing_row, landing_col,
            jumped_row, jumped_col):
        """Mirror of _has_adjacent_enemy_other_than_jumped for the
        enemy-vault case of the remade invulnerability rule: True iff
        at least one piece of the knight's OWN color, or the BOULDER,
        occupies a chebyshev-1 neighbor of the landing square other
        than the jumped square. (The knight itself is on the landing
        square, not adjacent to it, so it never self-satisfies.)
        """
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                r, c = landing_row + dr, landing_col + dc
                if not Square.in_range(r, c):
                    continue
                if (r, c) == (jumped_row, jumped_col):
                    continue
                p = self.squares[r][c].piece
                if p is None:
                    continue
                if isinstance(p, Boulder) or p.color == knight.color:
                    return True
        return False

    def _invuln_grant_condition(self, knight, landing_row, landing_col,
                                jumped_row, jumped_col):
        """The 2026-06-14 "leap between friend and foe" invulnerability
        condition (RULEBOOK.md, Knight → Invulnerability):

        A non-capturing knight leap grants invulnerability iff the
        knight lands adjacent to a piece of the OPPOSITE allegiance to
        the piece it jumped:

          - jumped friendly/boulder -> an enemy adjacent to the landing
            (identical to the previous rule), or
          - jumped ENEMY -> a friendly piece or the boulder adjacent to
            the landing (the remake's new case).

        Because the two roles have opposite allegiances they can never
        be the same piece; the jumped square is still excluded from the
        adjacency scans for robustness. Callers are responsible for the
        non-capture requirement.
        """
        # ABLATION POINT: `no_knight_invulnerability` turns the grant off
        # HERE, which is the single decision point every grant routes
        # through -- the move handler, the declined-jump hook and the
        # repetition simulation all call this. The knight keeps its
        # radius-2 movement and its jump-capture and loses only the
        # protection, which is what `no_knight_redesign` was documented
        # as doing and does not do (#228).
        #
        # Placed by anchoring on this exact text. The first attempt
        # counted quote marks to find the end of the docstring and
        # landed in a DIFFERENT function, where it was dead code that
        # gated nothing -- caught by a behaviour test asserting the
        # variant grants no invulnerability, which it still did.
        if not self.enable_knight_invulnerability:
            return False
        jumped_friendly_side = self._jumped_is_friendly_side(
            knight, jumped_row, jumped_col)
        if jumped_friendly_side is None:
            return False   # nothing was jumped
        if jumped_friendly_side:
            return self._has_adjacent_enemy_other_than_jumped(
                knight, landing_row, landing_col, jumped_row, jumped_col)
        return self._has_adjacent_friendly_or_boulder_other_than_jumped(
            knight, landing_row, landing_col, jumped_row, jumped_col)

    def set_invulnerable_after_jump_decline(self, knight, landing_row, landing_col,
                                             jumped_row, jumped_col):
        """
Caller hook: when a player declines an offered jump-capture (the
        knight leapt over an eligible enemy but the player chose not to
        capture), the jumped piece survives and the move stands as a
        NON-CAPTURING leap over an enemy.

        Under the pre-remake rule this path never granted invulnerability
        (jump-capture offers are only ever for ENEMY jumped pieces, and
        enemy jumps didn't qualify). Under the 2026-06-14 "leap between
        friend and foe" remake it is LIVE: a declined jump-capture is a
        non-capturing enemy-vault, so it grants invulnerability iff a
        friendly piece or the boulder is adjacent to the landing square
        (the opposite-allegiance condition).

        Returns True if invulnerability was granted, False otherwise.
        """
        if self._invuln_grant_condition(
            knight, landing_row, landing_col, jumped_row, jumped_col
        ):
            knight.invulnerable = True
            return True
        return False

    def valid_move(self, piece, move):
        return move in piece.moves

    def check_promotion(self, piece, final):
        """Check if a pawn reached the last rank. Returns True if promotion is needed."""
        if isinstance(piece, Pawn) and (final.row == 0 or final.row == 7):
            return True
        return False

    def check_winner(self):
        """Check if either player has lost both royal pieces.
        Returns 'white' if white wins, 'black' if black wins, None otherwise."""
        white_royals = 0
        black_royals = 0
        for row in range(ROWS):
            for col in range(COLS):
                piece = self.squares[row][col].piece
                if piece and piece.is_royal:
                    if piece.color == 'white':
                        white_royals += 1
                    elif piece.color == 'black':
                        black_royals += 1
        if black_royals == 0:
            return 'white'
        if white_royals == 0:
            return 'black'
        return None

    def has_legal_moves(self, color):
        """Check if a player has any legal moves or actions available.
        Considers: own piece moves, boulder moves, enemy piece manipulation,
        and queen transformation options. All filtered by repetition and
        tiny endgame rules. Returns True if at least one legal action exists.

        The cheap pieces are checked first: a bishop's teleport list is the
        costliest thing the full scan builds, and in board order it often
        comes before a king or a pawn that already answers. Every check in
        the first pass is one the full scan makes, so the answer is the
        same (proven in lgref/tests/test_method.py, #279)."""
        return (self._cheap_piece_has_move(color)
                or self._has_legal_moves_full(color))

    def _cheap_piece_has_move(self, color):
        """True if one of `color`'s own pieces other than a bishop, or the
        boulder on its square, has a legal move -- each checked exactly as
        `_has_legal_moves_full` checks it. False means only that none of
        these does; the full scan must still decide."""
        for row in range(ROWS):
            for col in range(COLS):
                piece = self.squares[row][col].piece
                if piece is None:
                    continue
                if isinstance(piece, Boulder):
                    if color == 'white' and self.turn_number == 0:
                        continue
                    generate = self.boulder_moves
                elif (piece.color != color or piece.moved_by_queen
                        or isinstance(piece, Bishop)):
                    continue
                elif isinstance(piece, King):
                    generate = self.king_moves
                elif isinstance(piece, Queen):
                    generate = self.queen_moves
                elif isinstance(piece, Rook):
                    generate = self.rook_moves
                elif isinstance(piece, Knight):
                    generate = self.knight_moves
                elif isinstance(piece, Pawn):
                    generate = self.pawn_moves
                else:
                    continue
                piece.clear_moves()
                generate(piece, row, col)
                self.filter_repetition_moves(piece, color)
                self.filter_endgame_moves(piece, color)
                found = bool(piece.moves)
                piece.clear_moves()
                if found:
                    return True
        return False

    def _has_legal_moves_full(self, color):
        """The full scan behind `has_legal_moves`: every piece in board
        order, with transformations, manipulation and the boulder on an
        intersection."""
        opponent = 'black' if color == 'white' else 'white'

        # Check own pieces for moves
        for row in range(ROWS):
            for col in range(COLS):
                piece = self.squares[row][col].piece
                if not piece:
                    continue

                # Boulder — either player can move it (skip turn 1 for white)
                if isinstance(piece, Boulder):
                    if color == 'white' and self.turn_number == 0:
                        continue
                    piece.clear_moves()
                    self.boulder_moves(piece, row, col)
                    self.filter_repetition_moves(piece, color)
                    self.filter_endgame_moves(piece, color)
                    if piece.moves:
                        piece.clear_moves()
                        return True
                    piece.clear_moves()
                    continue

                if piece.color == color:
                    # Frozen / moved-by-queen pieces can't make spatial moves but CAN perform actions
                    if not piece.moved_by_queen:
                        piece.clear_moves()
                        if isinstance(piece, King):
                            self.king_moves(piece, row, col)
                        elif isinstance(piece, Queen):
                            self.queen_moves(piece, row, col)
                        elif isinstance(piece, Rook):
                            self.rook_moves(piece, row, col)
                        elif isinstance(piece, Bishop):
                            self.bishop_moves(piece, row, col)
                        elif isinstance(piece, Knight):
                            self.knight_moves(piece, row, col)
                        elif isinstance(piece, Pawn):
                            self.pawn_moves(piece, row, col)

                        self.filter_repetition_moves(piece, color)
                        self.filter_endgame_moves(piece, color)
                        if piece.moves:
                            piece.clear_moves()
                            return True
                        piece.clear_moves()

                    # Check transformation options for queens/transformed pieces
                    # (actions are allowed even when frozen)
                    is_queen_or_transformed = isinstance(piece, Queen) or piece.is_transformed
                    if is_queen_or_transformed:
                        options = self.get_transformation_options(piece)
                        options = self.filter_transformation_options(
                            piece, row, col, options, color)
                        if options:
                            return True

                elif piece.color == opponent:
                    # Check queen manipulation of enemy pieces
                    piece.clear_moves()
                    self.queen_moves_enemy(piece, row, col)
                    self.filter_repetition_moves(piece, color)
                    self.filter_endgame_moves(piece, color)
                    if piece.moves:
                        piece.clear_moves()
                        return True
                    piece.clear_moves()

        # Check boulder on intersection
        if self.boulder and self.boulder.on_intersection:
            if not (color == 'white' and self.turn_number == 0):
                self.boulder.clear_moves()
                self.boulder_moves(self.boulder)
                self.filter_repetition_moves(self.boulder, color)
                self.filter_endgame_moves(self.boulder, color)
                if self.boulder.moves:
                    self.boulder.clear_moves()
                    return True
                self.boulder.clear_moves()

        return False

    def _get_piece_type_for_comparison(self, piece):
        """Get the piece type name for tiny endgame comparison.
        Royal queens count as 'queen' even while transformed.
        Promoted queens also count as 'queen'."""
        if piece.is_royal and piece.name != 'king':
            return 'queen'  # royal queen, even if transformed
        if isinstance(piece, Queen):
            return 'queen'  # promoted queen in base form
        if piece.is_transformed:
            return 'queen'  # promoted queen transformed
        return piece.name

    def is_tiny_endgame(self):
        """Check if the tiny endgame rule is active.

        Rule (2026-05-26 valuation tightening; supersedes 2026-05-18 rule):
        activates iff ALL of:
          - no pawns remain,
          - at most 6 NON-KING non-neutral pieces remain (boulder excluded),
          - the position balances under the cancel-queens + 1-to-2
            valuation (RULEBOOK.md "Tiny Endgame Rule").

        Cancel-queens: let q = min(Q_W, Q_B). Reduce both queen counts
        by q. One side M has r = |Q_W - Q_B| remaining queens; the other
        L has 0 queens. Each remaining queen takes a free value in
        {1, 2}; each non-king non-queen piece counts as 1. The
        position balances iff ∃ assignment with Σ v_i + N_M = N_L.
        Equivalent numerical: r ≤ N_L - N_M ≤ 2r (when r ≥ 1), or
        N_M = N_L (when r = 0).

        Rationale (2026-05-26): the previous 1-to-3 cap was loosened
        from the empirical claim that a queen is sometimes worth ~3
        non-queen pieces. Closer analysis shows that K+Q vs K+(any
        3 non-queen pieces) is forceable for the +material side under
        optimal play (see project_tiny_endgame_status.md for the
        full structural argument), so r=1 surplus=3 positions are
        already won by material and don't need rule activation. 1-to-2
        avoids over-coverage while preserving the rule's termination
        guarantee for positions that genuinely need it.

        Royal queens count as queens regardless of transformation form.
        Promoted queens count as queens regardless of form.
        """
        q_white = 0
        q_black = 0
        n_white = 0
        n_black = 0
        for row in range(ROWS):
            for col in range(COLS):
                piece = self.squares[row][col].piece
                if not piece or piece.color == 'none':  # skip boulder/empty
                    continue
                if isinstance(piece, Pawn):
                    return False  # pawns present
                if isinstance(piece, King):
                    continue  # kings ignored from count
                # Queen counting: royal queen (any form) and promoted queen
                # (any form) both count as queens.
                if self._get_piece_type_for_comparison(piece) == 'queen':
                    if piece.color == 'white':
                        q_white += 1
                    else:
                        q_black += 1
                else:
                    if piece.color == 'white':
                        n_white += 1
                    else:
                        n_black += 1

        non_king_count = q_white + q_black + n_white + n_black
        if non_king_count > 6:
            return False

        # Cancel-queens: r = |Q_W - Q_B|. M = side with more queens,
        # L = the other side.
        if q_white >= q_black:
            r = q_white - q_black
            n_M = n_white
            n_L = n_black
        else:
            r = q_black - q_white
            n_M = n_black
            n_L = n_white

        # Balance check
        if r == 0:
            return n_M == n_L
        # r ≥ 1: need r ≤ n_L - n_M ≤ 2r (1-to-2 valuation)
        diff = n_L - n_M
        return r <= diff <= 2 * r

    def get_royal_distance(self):
        """Get the Manhattan distance between the closest pair of opposing royal pieces.

        Runs at every turn, for the turn record, so it walks the rows
        directly and reads each square's piece once (#279)."""
        white_royals = []
        black_royals = []
        for row, line in enumerate(self.squares):
            for col, sq in enumerate(line):
                piece = sq.piece
                if piece and piece.is_royal:
                    if piece.color == 'white':
                        white_royals.append((row, col))
                    elif piece.color == 'black':
                        black_royals.append((row, col))

        min_dist = float('inf')
        for wr, wc in white_royals:
            for br, bc in black_royals:
                dist = abs(wr - br) + abs(wc - bc)
                if dist < min_dist:
                    min_dist = dist

        return min_dist if min_dist != float('inf') else 0

    def init_tiny_endgame(self):
        """Initialize distance counts when tiny endgame rule first activates."""
        self.distance_counts = [0] * 15  # indices 0-14, index 0 unused
        self.tiny_endgame_active = True
        dist = self.get_royal_distance()
        if 1 <= dist <= 14:
            self.distance_counts[dist] = 1

    def update_distance_count(self, captured=False):
        """Update distance counts after a turn.
        Non-capture: increment count for resulting distance.
        Capture: reset all counts, re-init if rule still applies."""
        if not self.tiny_endgame_active:
            return

        if captured:
            # Reset all counts
            self.distance_counts = [0] * 15
            # Re-initialize if rule still applies
            if self.is_tiny_endgame():
                dist = self.get_royal_distance()
                if 1 <= dist <= 14:
                    self.distance_counts[dist] = 1
            else:
                self.tiny_endgame_active = False
        else:
            dist = self.get_royal_distance()
            if 1 <= dist <= 14:
                self.distance_counts[dist] += 1

    def would_exceed_distance_limit(self, piece, move, next_player):
        """Check if a non-capture move would push the distance count above 3.
        Capture moves always return False (they're always allowed)."""
        if not self.tiny_endgame_active:
            return False

        final = move.final
        # If the move is a capture, it's always allowed. A KING landing on
        # a friendly piece captures it too (RULEBOOK: the king "may
        # capture enemy pieces, friendly pieces, and the boulder"), and
        # `_execute_spatial_turn` executes it as a capture; this test used
        # to read it as a non-capture and forbid it (#391).
        target = self.squares[final.row][final.col].piece
        if target is not None and (target.color != piece.color
                                   or isinstance(piece, King)):
            return False

        # Simulate the move to find resulting royal distance
        initial = move.initial
        initial_piece = None
        if initial.row >= 0 and initial.col >= 0:
            initial_piece = self.squares[initial.row][initial.col].piece
        captured_piece = self.squares[final.row][final.col].piece

        if initial.row >= 0 and initial.col >= 0:
            self.squares[initial.row][initial.col].piece = None
        self.squares[final.row][final.col].piece = piece

        dist = self.get_royal_distance()

        # Undo
        self.squares[final.row][final.col].piece = captured_piece
        if initial.row >= 0 and initial.col >= 0:
            self.squares[initial.row][initial.col].piece = initial_piece

        if 1 <= dist <= 14:
            return self.distance_counts[dist] >= 3
        return False

    def filter_endgame_moves(self, piece, next_player):
        """Remove non-capture moves that would exceed the distance count limit.

        A v2 knight move onto an empty square that offers a jump-capture
        is TWO turns: accepting captures the jumped piece, declining does
        not. Only the decline is a non-capture, so when the limit forbids
        it the move is KEPT with `move.decline_forbidden = True`, and
        the turn builders offer only the accepting turn (#391). Removing
        the move, as before, forbade the capture too. Every kept move
        carries the flag, False unless the decline is forbidden."""
        if not self.tiny_endgame_active:
            return
        kept = []
        for m in piece.moves:
            m.decline_forbidden = False
            if self.would_exceed_distance_limit(piece, m, next_player):
                if not self._offers_jump_capture(piece, m):
                    continue
                m.decline_forbidden = True
            kept.append(m)
        piece.moves = kept

    def _offers_jump_capture(self, piece, move):
        """True iff `move` is a v2 knight move that offers a jump-capture
        (the same test the turn builders use)."""
        if not isinstance(piece, Knight) \
                or getattr(self, 'knight_mode',
                           Board.KNIGHT_MODE_V2) != Board.KNIGHT_MODE_V2:
            return False
        initial, final = move.initial, move.final
        if initial.row < 0 or initial.col < 0:
            return False
        return bool(self.get_jump_capture_targets_for_move(
            piece, initial.row, initial.col, final.row, final.col))

    def history_key(self):
        """The history the rules consult that `get_state_hash` leaves out,
        or None while no such history can change a legal turn.

        THE STATE HASH IS THE REPETITION RULE'S KEY, NOT A SEARCH KEY.
        RULEBOOK.md defines a board state as everything that determines
        the legal-move set EXCEPT the repetition rule's own counts and the
        tiny endgame's distance counts, and that is right for the rule:
        it asks whether a position recurs. A search that caches values by
        position needs more, because both counts DO change which turns are
        legal -- a distance at count 3 forbids every non-capture turn that
        lands on it, and a state seen twice forbids every turn that would
        make it a third time. Two nodes with one state hash and different
        counts can have different legal turns and different values.

        WHEN IT IS NOT NONE: while the tiny endgame rule is active. Its
        distance counts exist only then, and that is where the repetition
        rule was measured to bite inside a search (24 blocked turns in one
        depth-4 search of race game 19, against none at all in searches
        before activation, #279). Both counts are returned, in full, so a
        value is reused only under exactly the history it was computed
        under.

        Outside the tiny endgame this returns None and a search key is the
        state hash alone, exactly as before. That leaves the repetition
        counts out there, a known and measured gap (no blocked turn in any
        search measured outside the tiny endgame), stated in
        `lgref/experiments/search.py`.
        """
        if not self.tiny_endgame_active:
            return None
        return (tuple(self.distance_counts),
                frozenset(self.state_history.items()))

    def get_state_hash(self, next_player):
        """Compute a hashable representation of the current board state.

        Principle: the hash captures the legal-move set at this position.
        Two positions with the same hash have the same legal moves; two
        positions with different hashes have (in principle) different
        legal moves. Information not affecting the legal-move set is
        EXCLUDED — including the literal coordinates of `last_move.final`
        and `last_move.initial`, which we capture via derived per-piece
        and per-bishop flags instead.

        Hashed per piece (every piece on the board contributes an entry):
          - position (row, col)
          - piece type (name) + color + royal flag + transformed flag
          - `moved_by_queen` (Restriction 1 freeze): the piece cannot
            make a spatial move this turn; only if it would have one
          - `forbidden_square` and `forbidden_zone`: per-piece flags from
            ALTERNATE manipulation-mode variants (not the active rule;
            always None under freeze mode but kept here so variant runs
            under `--manipulation-mode original` / `exclusion_zone` also
            have correct repetition detection)
          - `moved_last_turn` (from the FIRST-CLASS per-piece flag,
            2026-07-20 redesign; hashed CONDITIONALLY): True iff the
            piece carries the flag AND the flag changes a legal turn
            of the player to move (#664, `_moved_flag_matters`): their
            base-form queen could manipulate the piece but for
            Restriction 2, OR a knight can jump-capture it, OR an
            armed bishop can capture it (the flagged piece is that
            bishop's TARGET, so this also pins which piece it is).
            States whose preceding move changes no legal turn hash
            identically to no-move states. Until 2027-01-01 a queen
            seeing ANY moved piece (also a king or a base-form queen,
            which she may never manipulate), ANY enemy knight next to
            it and ANY armed bishop were enough, which told apart
            positions with the same legal turns.
          - `reactive_armed` (from the FIRST-CLASS per-bishop flag;
            hashed only if that bishop can capture the piece that just
            moved in this turn, #666): set by Board.move at BEGIN-time —
            the bishop had clear diagonal LoS to the move's initial square when the move
            began. Hashing the stored flag (rather than re-deriving
            from the post-move position) closes the former gap where a
            mover landing on its own trail blocked the post-move LoS
            check while generation still offered the capture.

        Hashed at game-state level:
          - boulder state, always: cooldown + last_square (both decide
            later turns too) + intersection flag, and whether this is White's first turn, when White may not
            move it, #666)
          - whose turn it is (`next_player`)
          - the invulnerable pieces, if that takes a capture from the
            player to move

        TWO STATES ARE THE SAME WHEN THEY ARE FUNCTIONALLY EQUIVALENT
        (the user, 2027-01-01, #667): the same pieces, the same player to
        move, the same legal turns, and each of them leads to equivalent
        states. The marks of the last turn (frozen, invulnerable, moved,
        armed) end within this turn, so they count only if they change a
        legal turn now. The alternate manipulation modes, whose marks last
        longer, are not covered by that argument.

        NOT hashed:
          - the literal coordinates of `last_move.final` or
            `last_move.initial` — they exist only for the UI
            highlight; all rule consequences live in the flags.
          - the prior history of states (the repetition rule's own
            counting machinery)
          - the tiny endgame distance counts (the tiny endgame rule's
            own counting machinery)
          The last two are game-state restrictions accumulating across
          turns, not properties of the current position.
        """
        # One walk over the squares builds every entry, with the moved
        # flag provisionally False, and notes what the flag's three
        # tests need: the bishops holding a begin-time arming, the
        # base-form queens of each colour, and the piece carrying the
        # flag. Row-major order is sorted order for (row, col), so the
        # invulnerable list needs no sort (#279).
        state = []
        invulnerable = []
        queens = {'white': [], 'black': []}
        flagged = []
        armed_bishops = []
        for row in range(ROWS):
            rank = self.squares[row]
            for col in range(COLS):
                piece = rank[col].piece
                if piece is None:
                    continue
                reactive_armed = piece.reactive_armed
                if reactive_armed:
                    armed_bishops.append((len(state), row, col))
                if piece.invulnerable:
                    invulnerable.append((row, col))
                if (isinstance(piece, Queen) and not piece.is_transformed
                        and piece.color in queens):
                    queens[piece.color].append((row, col))
                if piece.moved_last_turn:
                    flagged.append((len(state), row, col))
                entry = (row, col, piece.name, piece.color,
                         piece.is_royal, piece.is_transformed,
                         piece.moved_by_queen and self._has_turn(row, col),
                         piece.forbidden_square,
                         (tuple(piece.forbidden_zone)
                          if piece.forbidden_zone else None),
                         False,
                         False)
                # The boulder's waiting time and the square it may not
                # return to last over several turns, so they always count:
                # also while it waits, or while that square is occupied,
                # they decide a later turn (#667).
                if isinstance(piece, Boulder):
                    entry = entry + (piece.cooldown, self._no_return_square(
                        piece, row, col))
                state.append(entry)

        # The two flags of the last move are hashed only where they change
        # a legal turn of `next_player` (#664, #666). At most one piece
        # carries the moved flag.
        for index, row, col in flagged:
            if self._moved_flag_matters(
                    next_player, row, col, queens,
                    [(r, c) for _index, r, c in armed_bishops]):
                entry = state[index]
                state[index] = entry[:9] + (True,) + entry[10:]
        if flagged and flagged[0][1:] not in invulnerable:
            target = flagged[0][1:]
            for index, row, col in armed_bishops:
                if self._armed_bishop_reaches(next_player, row, col,
                                               target, queens):
                    entry = state[index]
                    state[index] = entry[:10] + (True,) + entry[11:]
        # Boulder on intersection (not on any square). When on_intersection
        # is True the boulder has never moved, so cooldown is 0 and last_square
        # is None.
        if self.boulder and self.boulder.on_intersection:
            # White may not move it on the very first turn, and may when the
            # same pieces stand there again (#666).
            state.append(('boulder_intersection',
                          self.boulder.cooldown, self.boulder.last_square,
                          next_player == 'white' and self.turn_number == 0))
        # Whose turn
        state.append(('turn', next_player))
        # Currently-invulnerable pieces, in sorted (row-major) order.
        state.append(('invulnerable', tuple(
            (row, col) for row, col in invulnerable
            if self._invulnerability_matters(
                next_player, row, col, queens,
                [(r, c) for _index, r, c in armed_bishops]))))
        return tuple(state)

    def _moved_flag_matters(self, player, row, col, queens, armed_bishops):
        """True iff `moved_last_turn` on the piece at (row, col) changes a
        legal turn of `player`, who is to move (#664). One of:

        - `player`'s base-form queen could manipulate the piece if it had
          not just moved (Restriction 2);
        - a knight (or queen as knight) can capture it by a leap over it;
        - an armed bishop (or queen as bishop) can capture it.

        The capturing knight or bishop is `player`'s and not frozen, or one
        that `player`'s queen can manipulate (the double manipulation).

        `queens`: {colour: squares of its base-form queens};
        `armed_bishops`: squares of the bishops with a begin-time arming.
        """
        return (self._manipulable_by(player, row, col, queens)
                or (not self.squares[row][col].piece.invulnerable
                    and self._last_move_capture(player, row, col, queens,
                                                armed_bishops)))

    def _last_move_capture(self, player, row, col, queens, armed_bishops):
        """In this turn of `player` a knight's leap or an armed bishop could
        capture the piece that just moved to (row, col), if it is not
        invulnerable."""
        if any(self._armed_bishop_reaches(player, r, c, (row, col), queens)
               for r, c in armed_bishops):
            return True
        if self.knight_mode == self.KNIGHT_MODE_LEGACY:
            return False            # that knight never asks what just moved
        color = self.squares[row][col].piece.color
        for r in range(max(0, row - 1), min(ROWS, row + 2)):
            for c in range(max(0, col - 1), min(COLS, col + 2)):
                knight = self.squares[r][c].piece
                if (isinstance(knight, Knight) and knight.color != color
                        and self._has_landing_over(r, c, row, col)
                        and self._usable_by(player, r, c, queens)):
                    return True
        return False

    def _seen_by(self, player, row, col, queens):
        """`player`'s base-form queen sees what stands at (row, col), and it
        is a piece she may manipulate. Restriction 2 is left aside."""
        target = self.squares[row][col].piece
        return (target.color not in (player, 'none')
                and not isinstance(target, (King, Queen))
                and any(self._has_unblocked_queen_los(r, c, row, col)
                        for r, c in queens.get(player, ())))

    def _manipulable_by(self, player, row, col, queens):
        """... and it has somewhere to go."""
        return (self._seen_by(player, row, col, queens)
                and self._has_turn(row, col))

    def _usable_by(self, player, row, col, queens):
        """`player` may capture with the piece at (row, col) this turn:
        their own and not frozen, or one their queen can manipulate."""
        piece = self.squares[row][col].piece
        return (not piece.moved_by_queen if piece.color == player
                else self._seen_by(player, row, col, queens))

    def _armed_bishop_reaches(self, player, row, col, target, queens):
        """The armed bishop at (row, col) can capture the piece that just
        moved to `target` in this turn of `player` (#666), if that piece is
        not invulnerable."""
        moved = self.squares[target[0]][target[1]].piece
        return (self.enable_bishop_reactive
                and moved.color != self.squares[row][col].piece.color
                and self._usable_by(player, row, col, queens))

    def _has_turn(self, row, col):
        """The piece at (row, col) has a spatial move, leaving a freeze
        aside. Asked only of pieces a queen can manipulate, and never of a
        bishop that is armed: one that is frozen, or that just moved, is
        not."""
        piece = self.squares[row][col].piece
        if isinstance(piece, Bishop):
            return self._bishop_has_a_safe_square(piece, row, col)

        def open_to(r, c):
            return Square.in_range(r, c) and (
                self.squares[r][c].piece is None
                or self.squares[r][c].has_capturable_enemy_piece(piece.color))

        if isinstance(piece, Pawn):
            ahead = row + piece.dir
            return (open_to(ahead, col)
                    or any(Square.in_range(row, c)
                           and self.squares[row][c].piece is None
                           for c in (col - 1, col + 1))
                    or any(Square.in_range(ahead, c)
                           and self.squares[ahead][c]
                           .has_capturable_enemy_piece(piece.color)
                           and not self.centre_crossing_blocked(
                               row, col, ahead, c)
                           for c in (col - 1, col + 1)))
        if isinstance(piece, Rook):
            return any(open_to(row + dr, col + dc)
                       for dr, dc in ((-1, 0), (0, 1), (1, 0), (0, -1)))
        return any(open_to(row + dr, col + dc)
                   for dr, dc in self.KNIGHT_DIFFS)

    def _invulnerability_matters(self, player, row, col, queens,
                                 armed_bishops):
        """The invulnerability of the piece at (row, col) takes a legal turn
        from `player` (#667). Some piece could capture it by moving onto it;
        or it just moved, which already counts because of a queen, and a
        leap or an armed bishop could capture it. (If its move does not count
        already, those captures are missing either way.)"""
        return (self._capturable_by(player, row, col, queens)
                or (self.squares[row][col].piece.moved_last_turn
                    and self._manipulable_by(player, row, col, queens)
                    and self._last_move_capture(player, row, col, queens,
                                                armed_bishops)))

    def _bishop_has_a_safe_square(self, bishop, row, col):
        """Some empty square is safe for this bishop, by the rule of
        `bishop_moves` (#669). The threats are worked out with the bishop
        lifted off, and every list is put back: this is asked while moves
        are being filtered, when other code still reads the lists."""
        square = self.squares[row][col]
        square.piece = None
        try:
            unsafe = set()
            for r, line in enumerate(self.squares):
                for c, sq in enumerate(line):
                    enemy = sq.piece
                    if (not sq.has_enemy_piece(bishop.color)
                            or isinstance(enemy, Bishop)):
                        continue
                    before = enemy.threat_squares
                    self._compute_threat_squares(enemy, r, c)
                    unsafe.update((t.row, t.col) for t in enemy.threat_squares)
                    enemy.threat_squares = before
            return any(sq.piece is None and (r, c) != (row, col)
                       and (r, c) not in unsafe
                       for r, line in enumerate(self.squares)
                       for c, sq in enumerate(line))
        finally:
            square.piece = bishop

    def _capturable_by(self, player, row, col, queens):
        """In this turn of `player` some piece could capture what stands at
        (row, col) by moving onto it, if it were not invulnerable."""
        color = self.squares[row][col].piece.color

        def takes(r, c):
            piece = self.squares[r][c].piece
            dr, dc = row - r, col - c
            if isinstance(piece, (King, Queen)):
                return (max(abs(dr), abs(dc)) == 1
                        and not self.centre_crossing_blocked(r, c, row, col))
            if isinstance(piece, Pawn):
                return (dr == piece.dir and abs(dc) <= 1
                        and not self.centre_crossing_blocked(r, c, row, col))
            if isinstance(piece, Knight):
                return (dr, dc) in self.KNIGHT_DIFFS
            if isinstance(piece, Rook):
                return self._rook_reaches(r, c, row, col)
            return False

        return any(
            self.squares[r][c].piece is not None
            and self.squares[r][c].piece.color not in (color, 'none')
            and takes(r, c) and self._usable_by(player, r, c, queens)
            for r in range(ROWS) for c in range(COLS))

    def _rook_reaches(self, r, c, to_r, to_c):
        """A rook at (r, c) reaches the occupied square (to_r, to_c): one
        step, then a turn and any number of free squares."""
        for dr, dc in ((-1, 0), (0, 1), (1, 0), (0, -1)):
            step_r, step_c = r + dr, c + dc
            if (step_r, step_c) == (to_r, to_c):
                return True
            if (not Square.in_range(step_r, step_c)
                    or self.squares[step_r][step_c].piece is not None):
                continue
            along, across = ((to_c - step_c, to_r - step_r) if dr
                             else (to_r - step_r, to_c - step_c))
            if across or not along:
                continue
            sign = 1 if along > 0 else -1
            if all(self.squares[step_r + (0 if dr else k)]
                   [step_c + (k if dr else 0)].piece is None
                   for k in range(sign, along, sign)):
                return True
        return False

    def _has_landing_over(self, r, c, over_r, over_c):
        """True iff a knight at (r, c) has an EMPTY landing square whose
        jumped square is the adjacent (over_r, over_c)."""
        for to_r in range(max(0, r - 2), min(ROWS, r + 3)):
            for to_c in range(max(0, c - 2), min(COLS, c + 3)):
                if (max(abs(to_r - r), abs(to_c - c)) == 2
                        and self.squares[to_r][to_c].piece is None
                        and self.get_jumped_square(r, c, to_r, to_c)
                        == (over_r, over_c)):
                    return True
        return False

    def _no_return_square(self, boulder, row, col):
        """The square the boulder may not return to, or None. It always
        counts while it is remembered (#667). After the boulder's first move
        there is none: it came from the intersection, which is no square
        next to it."""
        last = boulder.last_square
        if last is None or max(abs(last[0] - row), abs(last[1] - col)) != 1:
            return None
        return last

    def _has_unblocked_diagonal_los(self, from_r, from_c, to_r, to_c):
        """True iff (from) and (to) are on the same diagonal AND nothing
        blocks the path between them. Used to check whether a specific
        bishop is "armed" for reactive capture, given the moved piece's
        initial square.

        THE BOULDER ON THE INTERSECTION BLOCKS THIS, and for a long time
        it did not. A boulder sitting on the central intersection is on
        no square at all (`on_intersection`), so a scan that only asks
        `squares[r][c].has_piece()` walks straight through it. The
        rulebook is explicit on both halves of this: the boulder "blocks
        diagonal lines only -- not files or ranks" when on the
        intersection, and a bishop is reactive-armed only with
        *unblocked* diagonal line-of-sight to the move's initial square.

        Observed consequence: with the boulder on the intersection, a
        bishop on a8 was armed by a pawn moving from f3, because the
        a8-f3 diagonal passes d5 -> e4 across the centre, and the bishop
        was then allowed to capture at f4. `straightline_squares` and
        `straightline_of_sight_squares` had always guarded this; these
        two LoS helpers never did, which is why bishop MOVEMENT was
        blocked correctly while bishop ARMING was not.
        """
        if from_r == to_r and from_c == to_c:
            return False
        dr = to_r - from_r
        dc = to_c - from_c
        if abs(dr) != abs(dc) or dr == 0:
            return False
        step_r = 1 if dr > 0 else -1
        step_c = 1 if dc > 0 else -1
        return self._path_is_clear(from_r, from_c, to_r, to_c,
                                   step_r, step_c)

    def _path_is_clear(self, from_r, from_c, to_r, to_c, step_r, step_c):
        """Walk from (from) to (to), rejecting a blocked path.

        Checks the centre crossing on EVERY step including the last,
        because a path can cross the intersection on its final step --
        d5 to e4 with the target on e4 is still a crossing. Pieces are
        checked only on squares strictly between, since the endpoint is
        the target itself.

        `_diagonal_crosses_center` matches only the two diagonal pairs
        that span the centre point, so a rank or file step through the
        middle is never rejected here. That is the rulebook's "diagonal
        lines only -- not files or ranks", enforced by construction
        rather than by a separate branch.
        """
        prev_r, prev_c = from_r, from_c
        r, c = from_r + step_r, from_c + step_c
        while True:
            if self.centre_crossing_blocked(prev_r, prev_c, r, c):
                return False
            if (r, c) == (to_r, to_c):
                return True
            if self.squares[r][c].has_piece():
                return False
            prev_r, prev_c = r, c
            r += step_r
            c += step_c

    def _has_unblocked_queen_los(self, from_r, from_c, to_r, to_c):
        """True iff (from) and (to) are on the same rank/file/diagonal
        AND nothing blocks the path between them.

        Had the SAME defect as `_has_unblocked_diagonal_los`: a boulder
        on the central intersection occupies no square, so a diagonal
        manipulation line-of-sight walked through it. Ranks and files
        are deliberately unaffected -- see `_path_is_clear`.
        """
        if from_r == to_r and from_c == to_c:
            return False
        dr = to_r - from_r
        dc = to_c - from_c
        if not (dr == 0 or dc == 0 or abs(dr) == abs(dc)):
            return False
        step_r = 0 if dr == 0 else (1 if dr > 0 else -1)
        step_c = 0 if dc == 0 else (1 if dc > 0 else -1)
        return self._path_is_clear(from_r, from_c, to_r, to_c,
                                   step_r, step_c)

    def record_state(self, next_player):
        """Record the current board state in history. Returns the count.

        The hash is also kept, with the player it was taken for, as
        `_recorded_state`. `GameEngine.execute_turn` clears it before a
        turn and reuses it after, instead of hashing the same board a
        second time, and the searcher reuses it as the key of the node
        the turn reached (#279). Nothing else may read it: it is only
        known to describe the board right after the turn that set it.
        """
        state = self.get_state_hash(next_player)
        self._recorded_state = (next_player, state)
        self.state_history[state] = self.state_history.get(state, 0) + 1
        return self.state_history[state]

    def would_cause_repetition(self, piece, move, next_player):
        """Check if executing this move would cause a third repetition.
        Temporarily applies the move and all side effects (boulder cooldown,
        memory, intersection, invulnerability transitions), hashes the
        state, then undoes everything.

        Invulnerability handling: the state hash includes which pieces are
        currently invulnerable. To match the actual recorded state from
        previous turns, the simulation must mirror end_turn's two
        invulnerability transitions:

          (a) the move's own grant: a knight non-capture spatial move
              that jumps over any piece AND lands adjacent to a
              non-jumped enemy gains invulnerability;
          (b) end_turn's `clear_invulnerable_for_color(opponent)` call:
              cleared at the start of the opponent's turn, before the
              opponent's state is recorded.

        Without simulating both, a knight that gains invulnerability on
        each jump (in a cycle of two squares) would not trigger the
        repetition rule even after the state was visited many times,
        because the simulated state hash never matches the recorded one.
        """
        # ABLATION POINT: `no_repetition_rule` stops the rule
        # forbidding anything. Reported separately from the tiny
        # endgame, which is the other rule that can end a game by
        # leaving a player with no legal turn.
        if not self.enable_repetition:
            return False

        initial = move.initial
        final = move.final

        # Save piece state
        initial_piece = None
        if initial.row >= 0 and initial.col >= 0:
            initial_piece = self.squares[initial.row][initial.col].piece
        captured_piece = self.squares[final.row][final.col].piece

        # Save boulder state (cooldown/memory may change)
        boulder_states = []
        for row in range(ROWS):
            for col in range(COLS):
                p = self.squares[row][col].piece
                if p and isinstance(p, Boulder):
                    boulder_states.append((row, col, p.cooldown, p.last_square, p.first_move, p.on_intersection))
        saved_board_boulder = self.boulder
        saved_boulder_intersection = None
        if self.boulder and self.boulder.on_intersection:
            saved_boulder_intersection = (self.boulder.cooldown, self.boulder.last_square,
                                           self.boulder.first_move, self.boulder.on_intersection)

        # Save invulnerability state of all pieces on the board so we can
        # restore it after hashing. Indexed by (row, col).
        saved_invulnerable = {}
        for row in range(ROWS):
            for col in range(COLS):
                p = self.squares[row][col].piece
                if p:
                    saved_invulnerable[(row, col)] = p.invulnerable

        # First-class flags (2026-07-20): mirror what Board.move does —
        # compute BEGIN-time armed bishops before mutating, then after
        # the mutation expire the previous flags and set the new ones.
        # Snapshot the current flags for restoration (small: at most
        # the mover plus a few bishops).
        saved_turn_flags = self.snapshot_turn_flags()
        sim_armed_bishops = self._compute_armed_bishops(piece, initial)

        # Apply move
        if isinstance(piece, Boulder) and piece.on_intersection:
            self.squares[final.row][final.col].piece = piece
            self.boulder = None
        else:
            if initial.row >= 0 and initial.col >= 0:
                self.squares[initial.row][initial.col].piece = None
            self.squares[final.row][final.col].piece = piece

        # 2026-05-31 fix: if this is a QUEEN MANIPULATION (the moved
        # piece belongs to the opponent of next_player — the mover),
        # mirror the moved_by_queen=True flag that AI controller / UI /
        # engine.execute_turn set on the manipulated piece AFTER the
        # move applies. Without this mirror the simulated state hash
        # has moved_by_queen=False while the actual recorded state has
        # it True — so manipulation cycles' simulated hashes never
        # matched recorded ones, and the repetition rule silently
        # skipped manipulation moves. User-reported "AI repeated this
        # position 3 times in CvC" was caused by this mismatch.
        saved_moved_by_queen = piece.moved_by_queen
        if piece.color != 'none' and piece.color != next_player:
            piece.moved_by_queen = True

        # Mirror Board.move's first-class flag update: expire previous
        # flags, mark the simulated mover, arm the begin-time bishops.
        # The hash reads these flags directly, so the simulated hash
        # matches what record_state would record after a real move.
        self._record_turn_flags(piece, sim_armed_bishops)

        # Simulate boulder side effects (same as board.move does)
        if isinstance(piece, Boulder):
            piece.cooldown = 2
            piece.last_square = (initial.row, initial.col) if initial.row >= 0 else None
            piece.first_move = False
            piece.on_intersection = False

        # Simulate boulder cooldown decrement (same as main.py does after move)
        for row in range(ROWS):
            for col in range(COLS):
                p = self.squares[row][col].piece
                if p and isinstance(p, Boulder) and p is not piece:
                    if p.cooldown > 0:
                        p.cooldown -= 1

        # Simulate the move's invulnerability grant (v2 knight only). This
        # mirrors the corresponding branch in `Board.move()`: the
        # "leap between friend and foe" condition (2026-06-14 remake) —
        # a non-capturing leap over a piece, landing adjacent to a piece
        # of the OPPOSITE allegiance to the jumped one, grants
        # invulnerability. The shared _invuln_grant_condition helper
        # keeps the simulation and the real move in lockstep.
        if (isinstance(piece, Knight)
                and self.knight_mode == Board.KNIGHT_MODE_V2
                and captured_piece is None):  # non-capture move
            jumped = self.get_jumped_square(initial.row, initial.col,
                                              final.row, final.col)
            if jumped:
                jumped_row, jumped_col = jumped
                if (Square.in_range(jumped_row, jumped_col)
                        and self.squares[jumped_row][jumped_col].has_piece()):
                    # Not a jump-capture (we already checked captured_piece is None
                    # at landing; jump-capture would have a target check in
                    # board.move(), but for repetition simulation we treat it
                    # as a non-capture jump if landing is empty and the jumped
                    # square has a piece).
                    if self._invuln_grant_condition(
                            piece, final.row, final.col,
                            jumped_row, jumped_col):
                        piece.invulnerable = True

        # Simulate end_turn's `clear_invulnerable_for_color(opponent)`: at
        # the start of the opponent's turn, the opponent's pieces' invuln
        # flags are cleared before record_state is called.
        opponent = 'black' if next_player == 'white' else 'white'
        for row in range(ROWS):
            for col in range(COLS):
                p = self.squares[row][col].piece
                if p and p.color == opponent:
                    p.invulnerable = False

        # The MOVER's own freezes end with this turn: a piece frozen by
        # Restriction 1 is frozen only for its owner's immediate next turn,
        # which is this one. The recorded state of the opponent's turn
        # (Game.next_turn, GameEngine._next_turn) carries no such freeze,
        # so the simulated one may not either (#428). The manipulated
        # piece, set just above, belongs to the opponent and keeps its.
        released = []
        for row in range(ROWS):
            for col in range(COLS):
                p = self.squares[row][col].piece
                if (p is not None and p.color == next_player
                        and p.moved_by_queen):
                    released.append(p)
                    p.moved_by_queen = False

        # Hash the resulting state (it will be the opponent's turn)
        state = self.get_state_hash(opponent)
        count = self.state_history.get(state, 0)

        # Undo move
        if isinstance(piece, Boulder) and saved_board_boulder is not None:
            self.boulder = saved_board_boulder
            self.squares[final.row][final.col].piece = captured_piece
        else:
            self.squares[final.row][final.col].piece = captured_piece
            if initial.row >= 0 and initial.col >= 0:
                self.squares[initial.row][initial.col].piece = initial_piece

        # Restore boulder state
        for row, col, cd, ls, fm, oi in boulder_states:
            p = self.squares[row][col].piece
            if p and isinstance(p, Boulder):
                p.cooldown = cd
                p.last_square = ls
                p.first_move = fm
                p.on_intersection = oi
        if saved_boulder_intersection is not None and self.boulder:
            self.boulder.cooldown = saved_boulder_intersection[0]
            self.boulder.last_square = saved_boulder_intersection[1]
            self.boulder.first_move = saved_boulder_intersection[2]
            self.boulder.on_intersection = saved_boulder_intersection[3]

        # Restore invulnerability state on all currently-occupied squares.
        # (We use the saved positions; any piece that has been put back into
        # place after undo will be at its original (row, col).)
        for (row, col), invuln in saved_invulnerable.items():
            p = self.squares[row][col].piece
            if p:
                p.invulnerable = invuln
        # Restore the mover's released freezes and the
        # manipulation-simulation's moved_by_queen change.
        for p in released:
            p.moved_by_queen = True
        piece.moved_by_queen = saved_moved_by_queen
        # Restore the first-class last-move flags.
        self.restore_turn_flags(saved_turn_flags)

        return count >= 2

    def _any_state_seen_twice(self):
        """True if some board state has already occurred twice.

        `would_cause_repetition` returns True only when the simulated
        successor state has `state_history[state] >= 2` — i.e. a move is
        blocked only if it would be a state's THIRD occurrence. So if no
        state has yet occurred twice, no move can possibly be blocked and
        the whole per-move simulation is provably a no-op.

        Scans counts rather than caching a flag, because `state_history`
        is replaced wholesale during undo/replay reconstruction
        (game.py:1284) and a cached counter would silently go stale
        there. The scan is int comparisons over distinct states with an
        early exit, which is orders of magnitude cheaper than the
        full-board hash it guards.
        """
        for count in self.state_history.values():
            if count >= 2:
                return True
        return False

    def filter_repetition_moves(self, piece, next_player):
        """Remove moves from a piece's move list that would cause a third repetition.

        Profiling the LGREF workload (issue #171) found this filter was
        73% of all move-generation time: `would_cause_repetition` was
        called once per candidate move (~68 per position at the measured
        branching factor), and each call make/unmakes the move and hashes
        all 64 squares plus per-piece line-of-sight checks.

        The early exit below is behaviour-preserving by construction, not
        by approximation: when no state has occurred twice, every
        `would_cause_repetition` call would have returned False anyway.
        """
        if not self._any_state_seen_twice():
            return
        piece.moves = [m for m in piece.moves if not self.would_cause_repetition(piece, m, next_player)]

    def promote(self, piece, row, col, target_type):
        """Promote a pawn to a non-royal queen in the chosen form.
        'queen' = base form Queen, others = transformed piece instance."""
        color = piece.color

        PIECE_CLASSES = {
            'rook': Rook,
            'bishop': Bishop,
            'knight': Knight,
        }

        if target_type == 'queen':
            new_piece = Queen(color, is_royal=False)
            new_piece.is_transformed = False
        else:
            cls = PIECE_CLASSES.get(target_type)
            if not cls:
                return
            new_piece = cls(color)
            new_piece.is_transformed = True
            new_piece.is_royal = False

        new_piece.moved = True
        # First-class flags: the promoted piece REPLACES the pawn that
        # just moved, so it inherits the moved-last-turn status (a
        # bishop armed against the promoting pawn's move captures the
        # promoted piece; a knight's jump-capture window likewise
        # follows the new piece). It is never reactive_armed itself —
        # it was not a bishop when the move began.
        new_piece.moved_last_turn = piece.moved_last_turn
        self.squares[row][col].piece = new_piece

    def get_promotion_options(self, color):
        """Return the list of legal promotion targets for a pawn of
        the given colour.

        Per RULEBOOK.md (Pawn → Promotion): "A pawn promotes into
        a non-royal queen" — but the queen may be in any FORM (base
        or transformed). The promoting player picks the form at the
        moment of promotion. The piece's identity is always a queen
        (it can manipulate/transform on later turns); the choice at
        promotion is only which form the queen begins in.

        Form-specific constraints follow the standard queen-
        transformation rule: a transformed form (rook / bishop /
        knight) is only available if a friendly piece of that type
        has been captured earlier — same constraint as the queen
        transformation action. The base-form queen is always
        available.
        """
        options = ['queen']
        captured = self.captured_pieces.get(color, [])
        captured_types = set(captured)
        for t in ('rook', 'bishop', 'knight'):
            if t in captured_types:
                options.append(t)
        return options

    def castling(self, initial, final):
        return abs(initial.col - final.col) == 2

    def set_true_en_passant(self, piece):
        
        if not isinstance(piece, Pawn):
            return

        for row in range(ROWS):
            for col in range(COLS):
                if isinstance(self.squares[row][col].piece, Pawn):
                    self.squares[row][col].piece.en_passant = False
        
        piece.en_passant = True

    def in_check(self, piece, move):
        temp_piece = copy.deepcopy(piece)
        temp_board = copy.deepcopy(self)
        temp_board.move(temp_piece, move, testing=True)
        
        for row in range(ROWS):
            for col in range(COLS):
                if temp_board.squares[row][col].has_capturable_enemy_piece(piece.color):
                    p = temp_board.squares[row][col].piece
                    temp_board.calc_moves(p, row, col, bool=False)
                    for m in p.moves:
                        if isinstance(m.final.piece, King):
                            return True
        
        return False

    def execute_jump_capture(self, row, col):
        """Execute a jump capture at the given square. Removes the piece there."""
        if Square.in_range(row, col) and self.squares[row][col].has_piece():
            captured = self.squares[row][col].piece
            if captured.color in self.captured_pieces:
                name = 'queen' if captured.is_transformed else captured.name
                self.captured_pieces[captured.color].append(name)
            self.squares[row][col].piece = None

    def clear_forbidden_squares(self):
        """Clear all forbidden_square and forbidden_zone restrictions.

        Runs on every turn, so it walks the rows directly and reads each
        square's piece once (#279)."""
        for line in self.squares:
            for sq in line:
                piece = sq.piece
                if piece is not None:
                    piece.forbidden_square = None
                    piece.forbidden_zone = None

    def clear_moved_by_queen_for_opponent(self, color):
        """Clear the moved_by_queen flag on the named color's opponent's pieces.

        Used by the v2 game (freeze-without-no-repeat manipulation rule) and
        by the non-invulnerable manipulation engine variants ('freeze',
        'freeze_no_repeat'). Called at the start of each turn: when it
        becomes `color`'s turn, clear the moved_by_queen flag on the
        opponent's pieces, since the freeze only lasts for the owner's
        immediate next turn after manipulation.

        Trace: turn N (color=X manipulates Y's piece P, sets
        P.moved_by_queen=True); turn N+1 (color=Y, P cannot move
        spatially); turn N+2 (color=X again — at start, clear
        P.moved_by_queen since opponent Y's freeze turn has ended).
        """
        opponent = 'black' if color == 'white' else 'white'
        for row in range(ROWS):
            for col in range(COLS):
                piece = self.squares[row][col].piece
                if piece and piece.color == opponent:
                    piece.moved_by_queen = False

    def transition_moved_by_queen_to_invulnerable(self, color):
        """Transition opponent's moved_by_queen pieces to invulnerable.

        Used by the invulnerable manipulation engine variants
        ('freeze_invulnerable', 'freeze_invulnerable_no_repeat',
        'freeze_invulnerable_cooldown'). Called at start of the
        manipulator's turn N+2: the moved_by_queen flag is cleared and the
        invulnerable flag is set (the piece was held in place on its
        owner's turn N+1, now becomes invulnerable on the manipulator's
        next turn).
        """
        opponent = 'black' if color == 'white' else 'white'
        for row in range(ROWS):
            for col in range(COLS):
                piece = self.squares[row][col].piece
                if piece and piece.color == opponent and piece.moved_by_queen:
                    piece.moved_by_queen = False
                    piece.invulnerable = True

    def clear_invulnerable_for_color(self, color):
        """Clear the invulnerable flag on all pieces of the named color.

        Called at the start of each player's turn so that one-turn
        invulnerability (knight post-jump survival, or invulnerable-
        manipulation variant) expires after exactly one opponent turn.
        """
        for line in self.squares:
            for sq in line:
                piece = sq.piece
                if piece and piece.color == color:
                    piece.invulnerable = False

    def decrement_boulder_cooldown(self, moved_piece=None):
        """Decrement the boulder's cooldown by 1 (called each turn).
        Skip if the boulder itself was the piece that just moved (same turn).

        Runs on every turn, so it walks the rows directly and reads each
        square's piece once (#279)."""
        for line in self.squares:
            for sq in line:
                boulder = sq.piece
                if boulder is not None and isinstance(boulder, Boulder):
                    if boulder is moved_piece:
                        continue  # don't decrement on the same turn boulder was moved
                    if boulder.cooldown > 0:
                        boulder.cooldown -= 1

    def would_transformation_cause_repetition(self, piece, row, col, target_type, next_player):
        """Check if transforming a piece would cause a third repetition.
        Temporarily applies the transformation and boulder cooldown decrement,
        hashes the state, then undoes everything."""
        # Save current piece
        saved_piece = self.squares[row][col].piece

        # Save boulder state
        boulder_states = []
        for r in range(ROWS):
            for c in range(COLS):
                p = self.squares[r][c].piece
                if p and isinstance(p, Boulder):
                    boulder_states.append((r, c, p.cooldown, p.last_square, p.first_move, p.on_intersection))
        saved_board_boulder = self.boulder
        saved_boulder_intersection = None
        if self.boulder and self.boulder.on_intersection:
            saved_boulder_intersection = (self.boulder.cooldown, self.boulder.last_square,
                                           self.boulder.first_move, self.boulder.on_intersection)

        # SAVE THE LAST-MOVE FLAGS BEFORE THE QUEEN LEAVES THE BOARD
        # (#330). The snapshot reads them off the squares, and it used to
        # be taken after `transform_queen` had put the new form on this
        # square -- so the queen's OWN flags were never saved, and the
        # restore below cleared them. Listing the legal turns then wiped
        # the reactive capture of an armed queen-as-bishop.
        saved_turn_flags = self.snapshot_turn_flags()

        # Apply transformation
        self.transform_queen(piece, row, col, target_type)

        # Mirror record_action_turn (first-class flags, 2026-07-20): a
        # real transformation expires all last-move flags — the
        # preceding move is no longer "the immediately preceding turn"
        # after an action. The old code skipped this, so the simulated
        # hash could disagree with the recorded one whenever the
        # preceding move's flags were armed (stale-is_preceding bug,
        # fixed by the redesign).
        self.clear_turn_flags()

        # Simulate boulder cooldown decrement (same as main.py does after transformation)
        for r in range(ROWS):
            for c in range(COLS):
                p = self.squares[r][c].piece
                if p and isinstance(p, Boulder):
                    if p.cooldown > 0:
                        p.cooldown -= 1

        # Hash the resulting state (it will be the opponent's turn)
        opponent = 'black' if next_player == 'white' else 'white'
        state = self.get_state_hash(opponent)
        count = self.state_history.get(state, 0)

        # Undo transformation — restore original piece
        self.squares[row][col].piece = saved_piece

        # Restore boulder state
        for r, c, cd, ls, fm, oi in boulder_states:
            p = self.squares[r][c].piece
            if p and isinstance(p, Boulder):
                p.cooldown = cd
                p.last_square = ls
                p.first_move = fm
                p.on_intersection = oi
        if saved_boulder_intersection is not None and self.boulder:
            self.boulder.cooldown = saved_boulder_intersection[0]
            self.boulder.last_square = saved_boulder_intersection[1]
            self.boulder.first_move = saved_boulder_intersection[2]
            self.boulder.on_intersection = saved_boulder_intersection[3]

        # Restore the first-class last-move flags (positions are back).
        self.restore_turn_flags(saved_turn_flags)

        return count >= 2

    def would_transformation_exceed_distance_limit(self):
        """Check if any transformation (a non-capture, non-movement action)
        would push the distance count above 3. Since transformations don't
        change piece positions, the royal distance stays the same."""
        if not self.tiny_endgame_active:
            return False
        dist = self.get_royal_distance()
        if 1 <= dist <= 14:
            return self.distance_counts[dist] >= 3
        return False

    def filter_transformation_options(self, piece, row, col, options, next_player):
        """Remove transformation options that would cause a third repetition
        or would exceed the tiny endgame distance limit."""
        # If distance limit is exceeded, block all transformations
        # (non-capture, non-movement actions can't change the distance)
        if self.would_transformation_exceed_distance_limit():
            return []
        return [opt for opt in options
                if not self.would_transformation_cause_repetition(piece, row, col, opt, next_player)]

    def get_transformation_options(self, piece):
        """Return list of piece type names the piece can transform into.
        Excludes the current form. Includes 'queen' (revert) if transformed."""
        color = piece.color
        captured = self.captured_pieces.get(color, [])
        # SORTED, not `list(set(...))`. `captured` holds piece-name
        # STRINGS, and CPython randomises string hashing per process, so
        # `list(set(captured))` came out in a different order in every
        # run. That order reaches the legal-turn list, and an agent that
        # picks `turns[rng.randrange(len(turns))]` then chose a
        # different turn from the SAME seed: seed 0 played out to 689,
        # 304 and 236 plies in three consecutive processes (#255).
        #
        # Nothing in the rules ranks the transformation options -- the
        # menu offers a set -- so any fixed order is correct and only
        # the instability was wrong.
        captured_types = sorted(set(captured))
        options = []

        if isinstance(piece, Queen):
            # In base form: can transform into any captured type
            for t in captured_types:
                if t in ('rook', 'bishop', 'knight'):
                    options.append(t)
        else:
            # Transformed form: can revert to queen or transform into other captured types
            options.append('queen')
            current_type = piece.name
            for t in captured_types:
                if t in ('rook', 'bishop', 'knight') and t != current_type:
                    options.append(t)

        return options

    def transform_queen(self, piece, row, col, target_type,
                        record_highlight=False):
        """Transform a queen (or transformed queen) into the target piece type.
        Preserves color, is_royal, and position. Sets is_transformed accordingly.

        `record_highlight`: when True, records the queen's square as
        `last_action` so the UI highlight moves there (corrected user
        spec 2026-07-20: the highlight changes only AFTER a
        transformation completes). The default False is the
        simulation-safe signature — the repetition filter, trainer,
        and engine playouts all call with the default, so an attempt
        (right-click menu open) never touches the highlight. Only the
        two real-execution sites pass True: the transform-menu
        confirmation click in main.py and
        AIController._apply_transformation."""
        is_royal = piece.is_royal

        PIECE_CLASSES = {
            'rook': Rook,
            'bishop': Bishop,
            'knight': Knight,
            'queen': Queen,
        }

        cls = PIECE_CLASSES.get(target_type)
        if not cls:
            return

        if target_type == 'queen':
            # Revert to base form
            new_piece = Queen(piece.color, is_royal=is_royal)
            new_piece.is_transformed = False
        else:
            # Transform into target piece
            new_piece = cls(piece.color)
            new_piece.is_transformed = True
            new_piece.is_royal = is_royal

        new_piece.moved = True
        self.squares[row][col].piece = new_piece

        if record_highlight:
            self.last_action = Square(row, col)

    def centre_crossing_blocked(self, from_row, from_col, to_row, to_col):
        """The boulder rule as ONE predicate: is this step blocked?

        RULEBOOK.md, Boulder: "when on the central intersection, the
        boulder blocks diagonal lines only -- not files or ranks."

        A boulder on the intersection stands on NO square, so nothing
        that inspects `squares[r][c]` can see it. Every piece of code
        that steps or reaches diagonally therefore has to ask this, and
        the rule had been spelled out inline at five sites and MISSING
        at five others. It lives here now so the count can only be one.

        Named without a leading underscore because it is the rule, not
        an implementation detail, and because the GDL spells it the same
        way (`center_crossing_blocked`).
        """
        return (self.boulder is not None
                and self.boulder.on_intersection
                and self._diagonal_crosses_center(from_row, from_col,
                                                  to_row, to_col))

    def _diagonal_crosses_center(self, from_row, from_col, to_row, to_col):
        """Check if a diagonal step from (from_row, from_col) to (to_row, to_col)
        crosses the central intersection point (3.5, 3.5).
        This happens when moving diagonally between {d4, e5} and {e4, d5}:
          (4,3) <-> (3,4) or (3,3) <-> (4,4)."""
        pair = {(from_row, from_col), (to_row, to_col)}
        return pair == {(3, 3), (4, 4)} or pair == {(3, 4), (4, 3)}

    def straightline_squares(self, piece, row, col, incrs):
        squares = []

        for incr in incrs:
            row_incr, col_incr = incr
            possible_square_row = row + row_incr
            possible_square_col = col + col_incr

            prev_row, prev_col = row, col
            while True:
                if Square.in_range(possible_square_row, possible_square_col):
                    # Boulder on intersection blocks diagonals crossing the center
                    if self.centre_crossing_blocked(
                            prev_row, prev_col, possible_square_row,
                            possible_square_col):
                        break

                    # has team piece = break (boulder treated as friendly by both)
                    if self.squares[possible_square_row][possible_square_col].has_team_piece(piece.color):
                        break

                    # append possible squares
                    final_piece = self.squares[possible_square_row][possible_square_col].piece
                    squares.append(Square(possible_square_row, possible_square_col, final_piece))

                    # has enemy piece = break, empty = continue looping
                    if self.squares[possible_square_row][possible_square_col].has_capturable_enemy_piece(piece.color):
                        break

                # not in range
                else: break

                # incrementing incrs
                prev_row, prev_col = possible_square_row, possible_square_col
                possible_square_row += row_incr
                possible_square_col += col_incr

        # after looping through all incrs, return the list of squares
        return squares

    def straightline_of_sight_squares(self, row, col, incrs):
        squares = []

        for incr in incrs:
            row_incr, col_incr = incr
            possible_square_row = row + row_incr
            possible_square_col = col + col_incr
            prev_row, prev_col = row, col

            while True:
                if Square.in_range(possible_square_row, possible_square_col):
                    # Boulder on intersection blocks diagonal LOS crossing the center
                    if self.centre_crossing_blocked(
                            prev_row, prev_col, possible_square_row,
                            possible_square_col):
                        break

                    # append possible squares
                    final_piece = self.squares[possible_square_row][possible_square_col].piece
                    squares.append(Square(possible_square_row, possible_square_col, final_piece))

                    # has piece = break (boulder also blocks LOS)
                    if self.squares[possible_square_row][possible_square_col].has_piece():
                        break

                # not in range
                else: break

                # incrementing incrs
                prev_row, prev_col = possible_square_row, possible_square_col
                possible_square_row += row_incr
                possible_square_col += col_incr

        # after looping through all incrs, return the list of squares
        return squares

    def update_assassin_squares(self, color):
        for r in self.squares:
            for sq in r:
                if sq.has_team_piece(color):
                    piece = sq.piece

                    if isinstance(piece, Bishop):
                        piece.assassin_squares = []

                        squares = self.straightline_of_sight_squares(sq.row, sq.col, incrs=[
                            (-1, 1), # up-right
                            (1, 1), # down-right
                            (1, -1), # down-left
                            (-1, -1), # up-left
                        ])

                        # Register squares with ANY enemy piece in the
                        # bishop's diagonal LOS, including invulnerable
                        # ones. The actual capture check (in bishop_moves)
                        # uses has_capturable_enemy_piece on the
                        # destination, so invulnerable pieces are still
                        # protected at the moment of capture — but their
                        # starting squares must be registered now, because
                        # by the time the bishop tries to capture them
                        # next turn, their temporary invulnerability has
                        # expired and they ARE capturable. Filtering
                        # invulnerable pieces out here was silently
                        # dropping legitimate assassin opportunities.
                        for square in squares:
                            if square.has_enemy_piece(piece.color):
                                piece.assassin_squares.append(square)

    def update_lines_of_sight(self):
        """Per-piece line of sight, for base-form queens only.

        ONLY A BASE-FORM QUEEN'S LoS IS EVER READ. The single consumer
        is `queen_moves_enemy`, which looks for a manipulating queen and
        guards on `isinstance(sq.piece, Queen)` -- and a TRANSFORMED
        queen is an instance of its form's class, so it is not a Queen
        and cannot manipulate anyway (Restriction 4: manipulation is
        base-form only). Computing LoS for pawns, knights, kings, rooks
        and bishops was therefore pure waste on every legal-move
        generation, measured at 7.2% of movegen.

        Skipping them is verified by comparing full legal-turn lists
        across thousands of positions, not by reading this comment.
        """
        for r in self.squares:
            for sq in r:
                if sq.has_piece():
                    piece = sq.piece
                    if not isinstance(piece, Queen):
                        # Nothing reads it; leave whatever is there.
                        continue
                    piece.line_of_sight = []
                    row = sq.row
                    col = sq.col

                    if isinstance(piece, Pawn):
                        line_of_sight = [
                            (row-1, col+0), # up
                            (row-1, col+1), # up-right
                            (row+0, col+1),  # right
                            (row+0, col-1), # left
                            (row-1, col-1) # up-left
                        ] if piece.dir == -1 else [
                            (row+1, col+0), # down
                            (row+1, col-1), # down-left
                            (row+0, col-1),  # left
                            (row+0, col+1), # right
                            (row+1, col+1) # down-right
                        ]

                        for square in line_of_sight:
                            square_row, square_col = square
                            if Square.in_range(square_row, square_col):
                                piece.line_of_sight.append(Square(square_row, square_col))

                    elif isinstance(piece, Knight):
                        # Radius-2 move destinations + adjacent squares (for jump capture)
                        line_of_sight = [
                            (row-2, col+0), # 2 up
                            (row-2, col+1), # 2 up, 1 right (L-shape)
                            (row-1, col+2), # 1 up, 2 right (L-shape)
                            (row+0, col+2), # 2 right
                            (row+1, col+2), # 1 down, 2 right (L-shape)
                            (row+2, col+1), # 2 down, 1 right (L-shape)
                            (row+2, col+0), # 2 down
                            (row+2, col-1), # 2 down, 1 left (L-shape)
                            (row+1, col-2), # 1 down, 2 left (L-shape)
                            (row+0, col-2), # 2 left
                            (row-1, col-2), # 1 up, 2 left (L-shape)
                            (row-2, col-1), # 2 up, 1 left (L-shape)
                            (row-2, col+2), # diagonal up-right
                            (row+2, col+2), # diagonal down-right
                            (row+2, col-2), # diagonal down-left
                            (row-2, col-2), # diagonal up-left
                            # Adjacent squares (for jump capture range)
                            (row-1, col+0), # 1 up
                            (row-1, col+1), # 1 up-right
                            (row+0, col+1), # 1 right
                            (row+1, col+1), # 1 down-right
                            (row+1, col+0), # 1 down
                            (row+1, col-1), # 1 down-left
                            (row+0, col-1), # 1 left
                            (row-1, col-1), # 1 up-left
                        ]

                        for square in line_of_sight:
                            square_row, square_col = square
                            if Square.in_range(square_row, square_col):
                                piece.line_of_sight.append(Square(square_row, square_col))

                    elif isinstance(piece, Bishop):
                        incrs = [
                            (-1, 1), # up-right
                            (1, 1),  # down-right
                            (1, -1), # down-left
                            (-1, -1) # up-left
                        ]

                        piece.line_of_sight = self.straightline_of_sight_squares(row, col, incrs)

                    elif isinstance(piece, Rook):
                        initial_squares = [
                            (row-1, col+0), # up
                            (row+0, col+1), # right
                            (row+1, col+0), # down
                            (row+0, col-1)  # left
                        ]

                        incr_pairs = [
                            [(0, 1), (0, -1)], # up: right, left
                            [(1, 0), (-1, 0)], # right: down, up
                            [(0, -1), (0, 1)], # down: left, right
                            [(-1, 0), (1, 0)]  # left: up, down
                        ]

                        indices_to_remove = []

                        for i in range(len(initial_squares)):
                            initial_row, initial_col = initial_squares[i]
                            if Square.in_range(initial_row, initial_col) and self.squares[initial_row][initial_col].isempty():
                                piece.line_of_sight.append(Square(initial_row, initial_col))
                            else:
                                indices_to_remove.append(i)

                        indices_to_remove.sort(reverse=True)

                        for i in range(len(indices_to_remove)):
                            index_to_remove = indices_to_remove[i]
                            initial_squares.remove(initial_squares[index_to_remove])
                            incr_pairs.remove(incr_pairs[index_to_remove])

                        for i in range(len(initial_squares)):
                            initial_row, initial_col = initial_squares[i]
                            incr_pair = incr_pairs[i]
                            squares = self.straightline_of_sight_squares(initial_row, initial_col, incr_pair)
                            piece.line_of_sight[len(piece.line_of_sight):] = squares[:]

                    elif isinstance(piece, Queen):
                        incrs = [
                            (-1, 0), # up
                            (-1, 1), # up-right
                            (0, 1),  # right
                            (1, 1),  # down-right
                            (1, 0),  # down
                            (1, -1), # down-left
                            (0, -1), # left
                            (-1, -1) # up-left
                        ]

                        piece.line_of_sight = self.straightline_of_sight_squares(row, col, incrs)

                    elif isinstance(piece, King):
                        line_of_sight = [
                            (row-1, col+0), # up
                            (row-1, col+1), # up-right
                            (row+0, col+1),  # right
                            (row+1, col+1),  # down-right
                            (row+1, col+0),  # down
                            (row+1, col-1), # down-left
                            (row+0, col-1), # left
                            (row-1, col-1) # up-left
                        ]

                        for square in line_of_sight:
                            square_row, square_col = square
                            if Square.in_range(square_row, square_col):
                                piece.line_of_sight.append(Square(square_row, square_col))

    def update_threat_squares(self):
        """Update threat_squares for each piece on the board.

        CACHED ON THE POSITION, and soundly so. The body below reads
        exactly two things: which piece object stands on each square,
        and `knight_mode`, which is fixed for the life of the board. It
        reads no mutable per-piece flag — not invulnerability, not the
        manipulation freeze, not the reactive-armed marker — which was
        checked rather than assumed before this cache was added.

        CORRECTED 2026-10-26: it also reads `self.boulder.on_intersection`,
        through `centre_crossing_blocked`, and a boulder on the
        intersection stands on no square. So the key is the 64 occupants
        PLUS that flag. Any move, capture, promotion or transformation
        changes the occupants, because a transformed queen is a
        different object; the flag covers the one board feature that is
        not on a square.

        The key holds the piece OBJECTS rather than their ids, which
        keeps them alive and rules out an id being reused by a later
        allocation after a capture.

        WHY IT IS WORTH THE CARE. This ran three times per legal-move
        generation — once from the engine and once inside each bishop's
        move generation — and was 43% of the cost. Move generation is
        what a Monte-Carlo rollout pays for, several hundred times per
        simulation, and the cost of a simulation is what decides whether
        a search whose objective is the win condition is affordable at
        all (#231).

        Unlike update_lines_of_sight(), this only tracks squares where
        pieces can actually move or capture — not extended line of sight.

        Per the updated rulebook:
          - Bishops are ignored entirely (they don't threaten squares
            for the purpose of enemy bishop teleportation).
          - The queen's threat range is only adjacent squares (king's
            distance), not her full line of sight.
          - All other pieces use their normal move/capture ranges.
        """
        # THE BOULDER'S INTERSECTION FLAG IS PART OF THE KEY. The
        # docstring above calls the 64 occupants a complete key, and
        # they are not: `centre_crossing_blocked` below reads
        # `self.boulder.on_intersection`, and a boulder on the central
        # intersection stands on NO square, so the occupants cannot see
        # it. Boulder-on-intersection and boulder-gone then share a key
        # while differing in which diagonals are blocked.
        #
        # Practically unreachable -- the two states need identical
        # occupants on either side of the boulder leaving the centre and
        # being taken by a king -- but a cache's key is either complete
        # or it is not, and this one is now.
        #
        # A MULTI-ENTRY VERSION OF THIS CACHE WAS BUILT AND REMOVED.
        # The hope was that `bishop_moves` lifting each bishop off the
        # board made a single entry thrash. Counted over seven searches:
        # 83,942 calls, 79,715 full recomputations with one entry and
        # 79,693 with eight -- a 5.0% and a 5.1% hit rate. The calls are
        # almost all genuinely DIFFERENT positions, so there is nothing
        # to remember, and the change was taken out rather than kept for
        # 22 recomputations in 80,000.
        boulder = getattr(self, 'boulder', None)
        occupants = tuple(sq.piece for row_ in self.squares for sq in row_)
        on_intersection = bool(boulder is not None
                               and getattr(boulder, 'on_intersection',
                                           False))
        key = (occupants, on_intersection)
        previous = getattr(self, '_threat_key', None)
        if key == previous:
            return
        # INCREMENTAL (#279): a piece is recomputed only when something
        # its threats READ has changed since the last computation. The
        # previous key says exactly what that was. A piece still standing
        # on the same square -- the same OBJECT, so not promoted, not
        # transformed, not replaced -- keeps its list unless a square in
        # its reach (`_threat_reach`) changed occupant. The boulder flag
        # is read by pawns, queens, kings and the boulder, and changes
        # rarely, so a change there recomputes everything; so does a
        # missing previous key (a fresh board, or `undo.restore`).
        #
        # SOUND BECAUSE `threat_squares` IS WRITTEN ONLY HERE, and no two
        # boards share a piece object (a clone copies the pieces), so a
        # piece's list is the one this board computed for it at the
        # previous key. `test_incremental_threat_squares_are_identical`
        # checks every call of a search against a full recomputation.
        before = changed = None
        if previous is not None and previous[1] == on_intersection:
            before = previous[0]
            changed = {index for index in range(64)
                       if before[index] is not occupants[index]}
        for index, piece in enumerate(occupants):
            if piece is None:
                continue
            if (changed is not None and before[index] is piece
                    and changed.isdisjoint(_threat_reach(piece, index))):
                continue
            self._compute_threat_squares(piece, index // 8, index % 8)
        self._threat_key = key

    def _compute_threat_squares(self, piece, row, col):
        """Set `piece.threat_squares` for `piece` standing on (row, col):
        the body `update_threat_squares` used to run for every piece,
        unchanged."""
        piece.threat_squares = []

        if isinstance(piece, Pawn):
            # Pawns threaten: forward, diag-forward-left, diag-forward-right
            # Plus sideways movement squares (left, right)
            threats = [
                (row + piece.dir, col),      # forward
                (row + piece.dir, col - 1),  # diag forward-left
                (row + piece.dir, col + 1),  # diag forward-right
                (row, col - 1),              # left
                (row, col + 1),              # right
            ]

            for square_row, square_col in threats:
                if not Square.in_range(square_row, square_col):
                    continue
                # A THREAT IS A REACH, so the boulder rule
                # applies. Without this a pawn on d5 was
                # recorded as threatening e4 through the
                # boulder, which wrongly BLOCKED an enemy
                # bishop from teleporting to e4 -- the
                # mirror image of the arming bug, and just
                # as wrong.
                if self.centre_crossing_blocked(
                        row, col, square_row, square_col):
                    continue
                piece.threat_squares.append(
                    FIXED_SQUARES[square_row][square_col])

        elif isinstance(piece, Knight):
            knight_offsets = [
                (-2, 0), (0, 2), (2, 0), (0, -2),      # orthogonal 2
                (-2, 2), (2, 2), (2, -2), (-2, -2),    # diagonal 2
                (-2, 1), (-2, -1), (2, 1), (2, -1),    # L-shape
                (-1, 2), (1, 2), (-1, -2), (1, -2),    # L-shape
            ]
            legacy = (self.knight_mode == Board.KNIGHT_MODE_LEGACY)

            # Both modes: all 16 radius-2 landing squares are
            # direct threats (standard knight capture).
            for dr, dc in knight_offsets:
                landing_r, landing_c = row + dr, col + dc
                if not Square.in_range(landing_r, landing_c):
                    continue
                piece.threat_squares.append(
                    FIXED_SQUARES[landing_r][landing_c])

                if not self.squares[landing_r][landing_c].isempty():
                    continue  # need empty landing for any jump-capture

                jumped = self.get_jumped_square(row, col, landing_r, landing_c)
                if jumped is None:
                    continue
                jr, jc = jumped
                if not Square.in_range(jr, jc):
                    continue

                if legacy:
                    # Legacy: if a piece is on the jumped square,
                    # the knight may capture any adjacent enemy
                    # to its landing square via jump-capture.
                    # So every adjacent-to-landing square is
                    # threatened whenever a jumped piece exists.
                    if self.squares[jr][jc].has_piece():
                        for adr in [-1, 0, 1]:
                            for adc in [-1, 0, 1]:
                                if adr == 0 and adc == 0:
                                    continue
                                ar, ac = landing_r + adr, landing_c + adc
                                if Square.in_range(ar, ac):
                                    piece.threat_squares.append(
                                        FIXED_SQUARES[ar][ac])
                else:
                    # v2: only the jumped square itself is
                    # threatened. The bishop teleporting in
                    # would become 'a piece that just moved'
                    # and be jump-captureable on the next
                    # opponent turn. Adjacent-to-landing
                    # squares are NOT threatened.
                    piece.threat_squares.append(FIXED_SQUARES[jr][jc])

        elif isinstance(piece, Bishop):
            # Bishops are IGNORED for threat calculation per rulebook
            pass

        elif isinstance(piece, Rook):
            # Rook threatens: step-1 orthogonal + step-2 perpendicular
            inits = [(-1, 0), (0, 1), (1, 0), (0, -1)]

            for i in range(len(inits)):
                row_init, col_init = inits[i]
                init_row = row + row_init
                init_col = col + col_init

                if Square.in_range(init_row, init_col) and self.squares[init_row][init_col].isempty():
                    piece.threat_squares.append(
                        FIXED_SQUARES[init_row][init_col])

                    # Perpendicular directions (90° turn)
                    perp = [inits[(i + 1) % 4], inits[(i + 3) % 4]]
                    for incr_r, incr_c in perp:
                        tr, tc = init_row + incr_r, init_col + incr_c
                        while Square.in_range(tr, tc):
                            piece.threat_squares.append(FIXED_SQUARES[tr][tc])
                            if not self.squares[tr][tc].isempty():
                                break
                            tr += incr_r
                            tc += incr_c

        elif isinstance(piece, Queen):
            # Queen only threatens adjacent squares (king's distance)
            adjs = [
                (row-1, col), (row-1, col+1), (row, col+1), (row+1, col+1),
                (row+1, col), (row+1, col-1), (row, col-1), (row-1, col-1),
            ]
            for square_row, square_col in adjs:
                if not Square.in_range(square_row, square_col):
                    continue
                if self.centre_crossing_blocked(
                        row, col, square_row, square_col):
                    continue
                piece.threat_squares.append(
                    FIXED_SQUARES[square_row][square_col])

        elif isinstance(piece, King):
            adjs = [
                (row-1, col), (row-1, col+1), (row, col+1), (row+1, col+1),
                (row+1, col), (row+1, col-1), (row, col-1), (row-1, col-1),
            ]
            for square_row, square_col in adjs:
                if not Square.in_range(square_row, square_col):
                    continue
                if self.centre_crossing_blocked(
                        row, col, square_row, square_col):
                    continue
                piece.threat_squares.append(
                    FIXED_SQUARES[square_row][square_col])

        elif isinstance(piece, Boulder):
            # THE BOULDER THREATENS PAWNS OF EITHER COLOUR,
            # and leaving it out of this cache made it
            # invisible to everything that reads threats --
            # an evaluation could not see a boulder bearing
            # down on its pawns, because no feature ever
            # mentioned it.
            #
            # SAFE FOR LEGAL-MOVE GENERATION. The only rule
            # that consumes this cache is the bishop's
            # teleport-safety check, and it selects squares
            # with `has_enemy_piece`, which excludes the
            # boulder by definition -- which is also what
            # the rulebook requires ("enemy bishops,
            # queens-as-bishop, and the boulder are excluded
            # from this safety check").
            #
            # DELIBERATELY AN OVER-APPROXIMATION: the eight
            # adjacent squares, ignoring cooldown and the
            # no-return memory. Those are turn state, and
            # this cache is keyed on OCCUPANCY ALONE -- the
            # docstring above says so and the soundness of
            # the key depends on it. A threat that may be a
            # turn early is the right side to err on.
            adjs = [
                (row-1, col), (row-1, col+1), (row, col+1),
                (row+1, col+1), (row+1, col), (row+1, col-1),
                (row, col-1), (row-1, col-1),
            ]
            for square_row, square_col in adjs:
                if not Square.in_range(square_row, square_col):
                    continue
                if self.centre_crossing_blocked(
                        row, col, square_row, square_col):
                    continue
                piece.threat_squares.append(
                    FIXED_SQUARES[square_row][square_col])

    def calc_moves_v0(self, piece, row, col, bool=True):

        '''
            Calculate all the possible (valid) moves of an specific piece on a specific position
        '''
        
        def pawn_moves():
            # steps
            steps = 1 if piece.moved else 2

            # vertical moves
            start = row + piece.dir
            end = row + (piece.dir * (1 + steps))
            for possible_move_row in range(start, end, piece.dir):
                if Square.in_range(possible_move_row):
                    if self.squares[possible_move_row][col].isempty():
                        # create initial and final move squares
                        initial = Square(row, col)
                        final = Square(possible_move_row, col)
                        # create a new move
                        move = Move(initial, final)

                        # check potencial checks
                        if bool:
                            if not self.in_check(piece, move):
                                # append new move
                                piece.add_move(move)
                        else:
                            # append new move
                            piece.add_move(move)
                    # blocked
                    else: break
                # not in range
                else: break

            # diagonal moves
            possible_move_row = row + piece.dir
            possible_move_cols = [col-1, col+1]
            for possible_move_col in possible_move_cols:
                if Square.in_range(possible_move_row, possible_move_col):
                    if self.squares[possible_move_row][possible_move_col].has_capturable_enemy_piece(piece.color):
                        # create initial and final move squares
                        initial = Square(row, col)
                        final_piece = self.squares[possible_move_row][possible_move_col].piece
                        final = Square(possible_move_row, possible_move_col, final_piece)
                        # create a new move
                        move = Move(initial, final)
                        
                        # check potencial checks
                        if bool:
                            if not self.in_check(piece, move):
                                # append new move
                                piece.add_move(move)
                        else:
                            # append new move
                            piece.add_move(move)

            # en passant moves
            r = 3 if piece.color == 'white' else 4
            fr = 2 if piece.color == 'white' else 5
            # left en pessant
            if Square.in_range(col-1) and row == r:
                if self.squares[row][col-1].has_capturable_enemy_piece(piece.color):
                    p = self.squares[row][col-1].piece
                    if isinstance(p, Pawn):
                        if p.en_passant:
                            # create initial and final move squares
                            initial = Square(row, col)
                            final = Square(fr, col-1, p)
                            # create a new move
                            move = Move(initial, final)
                            
                            # check potencial checks
                            if bool:
                                if not self.in_check(piece, move):
                                    # append new move
                                    piece.add_move(move)
                            else:
                                # append new move
                                piece.add_move(move)
            
            # right en pessant
            if Square.in_range(col+1) and row == r:
                if self.squares[row][col+1].has_capturable_enemy_piece(piece.color):
                    p = self.squares[row][col+1].piece
                    if isinstance(p, Pawn):
                        if p.en_passant:
                            # create initial and final move squares
                            initial = Square(row, col)
                            final = Square(fr, col+1, p)
                            # create a new move
                            move = Move(initial, final)
                            
                            # check potencial checks
                            if bool:
                                if not self.in_check(piece, move):
                                    # append new move
                                    piece.add_move(move)
                            else:
                                # append new move
                                piece.add_move(move)


        def knight_moves():
            # 8 possible moves
            possible_moves = [
                (row-2, col+1),
                (row-1, col+2),
                (row+1, col+2),
                (row+2, col+1),
                (row+2, col-1),
                (row+1, col-2),
                (row-1, col-2),
                (row-2, col-1),
            ]

            for possible_move in possible_moves:
                possible_move_row, possible_move_col = possible_move

                if Square.in_range(possible_move_row, possible_move_col):
                    if self.squares[possible_move_row][possible_move_col].isempty_or_enemy(piece.color):
                        # create squares of the new move
                        initial = Square(row, col)
                        final_piece = self.squares[possible_move_row][possible_move_col].piece
                        final = Square(possible_move_row, possible_move_col, final_piece)
                        # create new move
                        move = Move(initial, final)
                        
                        # check potencial checks
                        if bool:
                            if not self.in_check(piece, move):
                                # append new move
                                piece.add_move(move)
                            else: break
                        else:
                            # append new move
                            piece.add_move(move)

        def straightline_moves(incrs):
            for incr in incrs:
                row_incr, col_incr = incr
                possible_move_row = row + row_incr
                possible_move_col = col + col_incr

                while True:
                    if Square.in_range(possible_move_row, possible_move_col):
                        # create squares of the possible new move
                        initial = Square(row, col)
                        final_piece = self.squares[possible_move_row][possible_move_col].piece
                        final = Square(possible_move_row, possible_move_col, final_piece)
                        # create a possible new move
                        move = Move(initial, final)

                        # empty = continue looping
                        if self.squares[possible_move_row][possible_move_col].isempty():
                            # check potencial checks
                            if bool:
                                if not self.in_check(piece, move):
                                    # append new move
                                    piece.add_move(move)
                            else:
                                # append new move
                                piece.add_move(move)

                        # has enemy piece = add move + break
                        elif self.squares[possible_move_row][possible_move_col].has_capturable_enemy_piece(piece.color):
                            # check potencial checks
                            if bool:
                                if not self.in_check(piece, move):
                                    # append new move
                                    piece.add_move(move)
                            else:
                                # append new move
                                piece.add_move(move)
                            break

                        # has team piece = break
                        elif self.squares[possible_move_row][possible_move_col].has_team_piece(piece.color):
                            break
                    
                    # not in range
                    else: break

                    # incrementing incrs
                    possible_move_row = possible_move_row + row_incr
                    possible_move_col = possible_move_col + col_incr

        def king_moves():
            adjs = [
                (row-1, col+0), # up
                (row-1, col+1), # up-right
                (row+0, col+1), # right
                (row+1, col+1), # down-right
                (row+1, col+0), # down
                (row+1, col-1), # down-left
                (row+0, col-1), # left
                (row-1, col-1), # up-left
            ]

            # normal moves
            for possible_move in adjs:
                possible_move_row, possible_move_col = possible_move

                if Square.in_range(possible_move_row, possible_move_col):
                    if self.squares[possible_move_row][possible_move_col].isempty_or_enemy(piece.color):
                        # create squares of the new move
                        initial = Square(row, col)
                        final = Square(possible_move_row, possible_move_col) # piece=piece
                        # create new move
                        move = Move(initial, final)
                        # check potencial checks
                        if bool:
                            if not self.in_check(piece, move):
                                # append new move
                                piece.add_move(move)
                            else: break
                        else:
                            # append new move
                            piece.add_move(move)

            # castling moves
            if not piece.moved:
                # queen castling
                left_rook = self.squares[row][0].piece
                if isinstance(left_rook, Rook):
                    if not left_rook.moved:
                        for c in range(1, 4):
                            # castling is not possible because there are pieces in between ?
                            if self.squares[row][c].has_piece():
                                break

                            if c == 3:
                                # adds left rook to king
                                piece.left_rook = left_rook

                                # rook move
                                initial = Square(row, 0)
                                final = Square(row, 3)
                                moveR = Move(initial, final)

                                # king move
                                initial = Square(row, col)
                                final = Square(row, 2)
                                moveK = Move(initial, final)

                                # check potencial checks
                                if bool:
                                    if not self.in_check(piece, moveK) and not self.in_check(left_rook, moveR):
                                        # append new move to rook
                                        left_rook.add_move(moveR)
                                        # append new move to king
                                        piece.add_move(moveK)
                                else:
                                    # append new move to rook
                                    left_rook.add_move(moveR)
                                    # append new move king
                                    piece.add_move(moveK)

                # king castling
                right_rook = self.squares[row][7].piece
                if isinstance(right_rook, Rook):
                    if not right_rook.moved:
                        for c in range(5, 7):
                            # castling is not possible because there are pieces in between ?
                            if self.squares[row][c].has_piece():
                                break

                            if c == 6:
                                # adds right rook to king
                                piece.right_rook = right_rook

                                # rook move
                                initial = Square(row, 7)
                                final = Square(row, 5)
                                moveR = Move(initial, final)

                                # king move
                                initial = Square(row, col)
                                final = Square(row, 6)
                                moveK = Move(initial, final)

                                # check potencial checks
                                if bool:
                                    if not self.in_check(piece, moveK) and not self.in_check(right_rook, moveR):
                                        # append new move to rook
                                        right_rook.add_move(moveR)
                                        # append new move to king
                                        piece.add_move(moveK)
                                else:
                                    # append new move to rook
                                    right_rook.add_move(moveR)
                                    # append new move king
                                    piece.add_move(moveK)

        if isinstance(piece, Pawn): 
            pawn_moves()

        elif isinstance(piece, Knight): 
            knight_moves()

        elif isinstance(piece, Bishop): 
            straightline_moves([
                (-1, 1), # up-right
                (-1, -1), # up-left
                (1, 1), # down-right
                (1, -1), # down-left
            ])

        elif isinstance(piece, Rook): 
            straightline_moves([
                (-1, 0), # up
                (0, 1), # right
                (1, 0), # down
                (0, -1), # left
            ])

        elif isinstance(piece, Queen): 
            straightline_moves([
                (-1, 1), # up-right
                (-1, -1), # up-left
                (1, 1), # down-right
                (1, -1), # down-left
                (-1, 0), # up
                (0, 1), # right
                (1, 0), # down
                (0, -1) # left
            ])

        elif isinstance(piece, King): 
            king_moves()

    # Status:
    # King: Need to implement sword
    # Pawn (Swordsman): Fully Functional
    # Rook (Chariot): Fully Functional
    # Knight (Hippogriff): Fully Functional
    # Bishop (Assassin): Fully Functional
    # Queen: Spells done, need to implement transformation

    # def calc_moves(self, piece, row, col, bool=True):
    def boulder_moves(self, piece, row=None, col=None, captures_only=False):
        """Generate moves for the boulder.
        First move (from intersection): only to central squares d4, e4, d5, e5.
        Later moves: like a king (1 square any direction).
        Can only capture pawns. Cannot move if cooldown > 0."""

        # Cannot move if cooling down
        if piece.cooldown > 0:
            return

        if piece.on_intersection:
            # First move from intersection: only central squares
            central = [(3, 3), (3, 4), (4, 3), (4, 4)]  # d5, e5, d4, e4
            for r, c in central:
                target = self.squares[r][c]
                # Can move to empty square or capture a pawn.
                # `captures_only` (#279), as in `pawn_moves`.
                if ((target.isempty() and not captures_only)
                        or (target.has_piece()
                            and isinstance(target.piece, Pawn))):
                    initial = Square(-1, -1)  # sentinel: boulder is on intersection, not a square
                    final = Square(r, c)
                    move = Move(initial, final)
                    piece.add_move(move)
        else:
            # Later moves: like a king
            adjs = [
                (row-1, col+0), (row-1, col+1), (row+0, col+1), (row+1, col+1),
                (row+1, col+0), (row+1, col-1), (row+0, col-1), (row-1, col-1),
            ]
            for r, c in adjs:
                if Square.in_range(r, c):
                    target = self.squares[r][c]
                    # Boulder captures pawns only.
                    is_pawn_capture = target.has_piece() and isinstance(target.piece, Pawn)
                    # Memory: cannot return to the immediate last square —
                    # EXCEPT when the move is a capture. The no-return rule
                    # prevents pointless oscillation; a capture is irreversible
                    # progress, so it's permitted back onto the last square.
                    # (RULEBOOK.md Boulder Memory "Exception — captures".)
                    if (piece.last_square and (r, c) == piece.last_square
                            and not is_pawn_capture):
                        continue
                    # Can move to empty or capture pawns only
                    if ((target.isempty() and not captures_only)
                            or is_pawn_capture):
                        initial = Square(row, col)
                        final = Square(r, c)
                        move = Move(initial, final)
                        piece.add_move(move)

    def king_moves(self, piece, row, col, captures_only=False):
        # not todo: Implement saving the queen after she is captured
        # Implement the king's sword
        adjs = [
            (row-1, col+0), # up
            (row-1, col+1), # up-right
            (row+0, col+1), # right
            (row+1, col+1), # down-right
            (row+1, col+0), # down
            (row+1, col-1), # down-left
            (row+0, col-1), # left
            (row-1, col-1), # up-left
        ]

        # normal moves
        for possible_move in adjs:
            possible_move_row, possible_move_col = possible_move

            if Square.in_range(possible_move_row, possible_move_col):
                # Boulder on intersection blocks diagonal king moves across center
                if self.centre_crossing_blocked(
                        row, col, possible_move_row,
                        possible_move_col):
                    continue

                # v2: invulnerability is universal protection — no piece can
                # capture an invulnerable piece, including the king. The
                # king's special powers (capturing friendlies and the
                # boulder) do NOT override this protection. Skip any
                # adjacent square that holds an invulnerable piece.
                target_sq = self.squares[possible_move_row][possible_move_col]
                if target_sq.has_piece() and target_sq.piece.invulnerable:
                    continue
                # `captures_only` (#279), as in `pawn_moves`.
                if captures_only and not target_sq.has_piece():
                    continue

                # create squares of the new move
                initial = Square(row, col)
                final = Square(possible_move_row, possible_move_col) # piece=piece
                # create new move
                move = Move(initial, final)
                # append new move
                piece.add_move(move)

    def queen_moves(self, piece, row, col, captures_only=False):
        # not todo: Implement jail after queen is captured, if in jail cannot move or be captured
        # Implement transformation
        adjs = [
            (row-1, col+0), # up
            (row-1, col+1), # up-right
            (row+0, col+1), # right
            (row+1, col+1), # down-right
            (row+1, col+0), # down
            (row+1, col-1), # down-left
            (row+0, col-1), # left
            (row-1, col-1), # up-left
        ]

        # normal moves
        for possible_move in adjs:
            possible_move_row, possible_move_col = possible_move

            if Square.in_range(possible_move_row, possible_move_col):
                # Boulder on intersection blocks diagonal queen moves across center
                if self.centre_crossing_blocked(
                        row, col, possible_move_row,
                        possible_move_col):
                    continue

                target_sq = self.squares[possible_move_row][possible_move_col]
                # `captures_only` (#279), as in `pawn_moves`.
                if captures_only and target_sq.isempty():
                    continue
                if target_sq.isempty_or_enemy(piece.color):
                    # create squares of the new move
                    initial = Square(row, col)
                    final = Square(possible_move_row, possible_move_col) # piece=piece
                    # create new move
                    move = Move(initial, final)
                    # append new move
                    piece.add_move(move)

    def queen_moves_enemy(self, enemy_piece, row, col, captures_only=False):
        # `captures_only` (#279): a manipulated BISHOP lists only its
        # reactive capture, for `GameEngine.get_tactical_turns`. Every
        # other piece's moves are listed in full either way, and the
        # gating below is the same.
        # Find any friendly queen (base form) that has the target in
        # line of sight.
        #
        # Use `has_enemy_piece` (broad — opposing-colour presence)
        # rather than `has_capturable_enemy_piece` (narrow — also
        # requires capturable / not currently invulnerable). The
        # question being asked here is "is there a manipulator-colour
        # queen on this square that can act?", not "can I capture
        # this queen?". An invulnerable queen (today a rare edge case
        # but achievable in some manipulation variants) can still
        # perform its manipulation action; the capturability filter
        # would silently drop it and the manipulator would lose
        # access to manipulation.
        #
        # THE CHEAP TEST FIRST (#279). This scan runs over all 64 squares
        # for every enemy piece in every move generation, and it used to
        # call the Python method `has_enemy_piece` on each square before
        # the built-in `isinstance` -- 54 million calls in two depth-3
        # decisions, nearly every one on a square that holds no queen.
        # Both tests are pure, so testing `isinstance` first gives the
        # same answer on every square and skips the method call on all
        # but the queens. `test_queen_scan_order_is_identical` holds it.
        queen = None
        target_square = self.squares[row][col]
        color = enemy_piece.color

        for r in self.squares:
            for sq in r:
                if isinstance(sq.piece, Queen) and sq.has_enemy_piece(color):
                    if target_square in sq.piece.line_of_sight:
                        queen = sq.piece
                        break
            if queen:
                break

        if not queen:
            return

        # Cannot manipulate the enemy king
        if isinstance(enemy_piece, King):
            return

        # Cannot manipulate the boulder
        if isinstance(enemy_piece, Boulder):
            return

        # Cannot manipulate any queen in base form (royal or promoted)
        if isinstance(enemy_piece, Queen) and not enemy_piece.is_transformed:
            return

        # Cannot manipulate a piece that moved on the immediately
        # preceding turn (Restriction 2). The first-class
        # `moved_last_turn` flag captures exactly this: Board.move sets
        # it on the mover and the NEXT turn expires it — including
        # non-spatial action turns (record_action_turn), so a
        # transformation in between correctly lifts the restriction.
        if enemy_piece.moved_last_turn:
            return

        args = [enemy_piece, row, col]

        if (isinstance(enemy_piece, Rook)):
            self.rook_moves(*args)
        elif (isinstance(enemy_piece, Bishop)):
            if captures_only:
                self.bishop_reactive_moves(*args)
            else:
                self.bishop_moves(*args)
        elif (isinstance(enemy_piece, Knight)):
            self.knight_moves(*args)
        elif (isinstance(enemy_piece, Pawn)):
            self.pawn_moves(*args)
        elif (isinstance(enemy_piece, Queen)):
            # Effectively unreachable: a transformed queen is represented as a
            # Rook/Bishop/Knight instance (handled by the branches above), and a
            # base-form queen (royal or promoted) is blocked from manipulation by
            # Restriction 3 and has already returned above. Kept as a defensive
            # fallback; a base-form queen would move 1 square king-like.
            self.queen_moves(*args)

    def rook_moves(self, piece, row, col, captures_only=False):
        # `captures_only` (#279), as in `pawn_moves`: the sweeps still
        # run, since a capture can lie beyond empty squares, but a move
        # onto an empty square is not listed.
        inits = [
            (-1, 0), # up
            (0, 1), # right
            (1, 0), # down
            (0, -1), # left
        ]

        for i in range(len(inits)):
            init = inits[i]
            row_init, col_init = init
            possible_init_row = row + row_init
            possible_init_col = col + col_init

            if Square.in_range(possible_init_row, possible_init_col):
                step1_sq = self.squares[possible_init_row][possible_init_col]
                if step1_sq.has_team_piece(piece.color):
                    continue

                if step1_sq.has_capturable_enemy_piece(piece.color):
                    # create squares of the possible new move
                    initial = Square(row, col)
                    final_piece = step1_sq.piece
                    final = Square(possible_init_row, possible_init_col, final_piece)
                    # create a possible new move
                    move = Move(initial, final)
                    # append a new move
                    piece.add_move(move)
                    continue

                # Any remaining occupied square is an uncapturable piece
                # (currently this means an invulnerable enemy piece —
                # team pieces and boulder were caught by has_team_piece
                # above, and capturable enemies by the branch above).
                # The rook cannot move onto it and cannot pass through
                # it for step-2, so this direction is dead.
                if step1_sq.has_piece():
                    continue

                if not captures_only:
                    # create squares of the possible new move
                    initial = Square(row, col)
                    final = Square(possible_init_row, possible_init_col)
                    # create a possible new move
                    init_move = Move(initial, final)
                    # append a new move
                    piece.add_move(init_move)

                incrs = [inits[(i + 1) % 4], inits[(i + 3) % 4]]
                # incrs = [x if condition else y, a if condition else b]

                for incr in incrs:
                    row_incr, col_incr = incr
                    possible_move_row = possible_init_row + row_incr
                    possible_move_col = possible_init_col + col_incr

                    while True:
                        if not(Square.in_range(possible_move_row, possible_move_col)):
                            # not in range
                            break

                        # captures only: an empty square is passed
                        # over without listing a move onto it
                        if (captures_only and self.squares[possible_move_row]
                                [possible_move_col].isempty()):
                            possible_move_row = possible_move_row + row_incr
                            possible_move_col = possible_move_col + col_incr
                            continue

                        # create squares of the possible new move
                        initial = Square(row, col)
                        final_piece = self.squares[possible_move_row][possible_move_col].piece
                        final = Square(possible_move_row, possible_move_col, final_piece)
                        # create a possible new move
                        move = Move(initial, final)

                        # empty = continue looping
                        if self.squares[possible_move_row][possible_move_col].isempty():
                            # # check potencial checks
                            # if bool:
                            #     if not self.in_check(piece, move):
                            #         # append new move
                            #         piece.add_move(move)
                            # else:
                            #     # append new move
                            piece.add_move(move)

                        # has enemy piece = add move + break
                        elif self.squares[possible_move_row][possible_move_col].has_capturable_enemy_piece(piece.color):
                            # # check potencial checks
                            # if bool:
                            #     if not self.in_check(piece, move):
                            #         # append new move
                            #         piece.add_move(move)
                            # else:
                            #     # append new move
                            piece.add_move(move)
                            break

                        # has team piece = break
                        elif self.squares[possible_move_row][possible_move_col].has_team_piece(piece.color):
                            break

                        # Any remaining occupied square is an
                        # uncapturable piece (currently this means an
                        # invulnerable enemy piece). The rook can
                        # neither capture it nor pass through it, so
                        # treat it as a hard blocker and stop the sweep
                        # without adding a move.
                        else:
                            break

                        # incrementing incrs
                        possible_move_row = possible_move_row + row_incr
                        possible_move_col = possible_move_col + col_incr

    def bishop_moves(self, piece, row, col):
        # Remove bishop from board for the entire calculation so it doesn't
        # block enemy lines of sight or affect threat calculations
        self.squares[row][col].piece = None

        self.update_threat_squares()

        # Collect all squares threatened by enemy pieces.
        #
        # Use `has_enemy_piece` (broad) rather than
        # `has_capturable_enemy_piece`: invulnerable enemies (e.g. a v2
        # knight that just gained invulnerability after a non-capture
        # jump) still THREATEN squares even though they can't be
        # captured right now — they'll capture us next turn once
        # invulnerability expires.
        #
        # Per rulebook: enemy bishops are ignored entirely, and the
        # enemy queen only threatens adjacent squares (king's distance);
        # those quirks are handled when `threat_squares` is built, so
        # here we just exclude bishops explicitly.
        # A SET OF COORDINATES, not a list of Squares. The membership
        # test below runs for every empty square on the board, and
        # against a list it was a linear scan comparing Square objects:
        # 3,600 `Square.__eq__` calls per legal-move generation, which
        # is what a Monte-Carlo rollout pays a few hundred times per
        # simulation. `Square.__eq__` compares row and col and nothing
        # else, so a coordinate pair is the same test (#231).
        enemy_threatened = set()

        for r in self.squares:
            for sq in r:
                if not sq.has_enemy_piece(piece.color):
                    continue
                enemy_piece = sq.piece
                if isinstance(enemy_piece, Bishop):
                    continue
                enemy_threatened.update(
                    (t.row, t.col) for t in enemy_piece.threat_squares)

        for r in self.squares:
            for sq in r:
                if sq.isempty() and not (sq.row == row and sq.col == col):
                    if (sq.row, sq.col) not in enemy_threatened:
                        # create initial and final move squares
                        initial = Square(row, col)
                        final = Square(sq.row, sq.col)
                        # create a new move
                        move = Move(initial, final)
                        piece.add_move(move)

        self._bishop_reactive_capture(piece, row, col)

        # Put bishop back on the board
        self.squares[row][col].piece = piece

    def _bishop_reactive_capture(self, piece, row, col):
        """Add the bishop's reactive capture to `piece.moves`, if it has
        one. Called with the bishop LIFTED off (row, col), from
        `bishop_moves` and from `bishop_reactive_moves` (#279)."""
        # Assassin capture (independent of teleportation safety).
        #
        # First-class flags (2026-07-20 redesign): this bishop's
        # `reactive_armed` flag was set by Board.move at BEGIN-time —
        # the moved piece started its move on this bishop's clear
        # diagonal LoS (rulebook semantics; fixes the old post-move
        # LoS gap where a mover landing on its own trail escaped the
        # hash while remaining capturable via the assassin cache).
        # The capture destination is the piece carrying
        # `moved_last_turn` (exactly one board-wide). This uniformly
        # covers the double-manipulation case too — arming happens at
        # the manipulation move itself, no cache staleness involved.
        # ABLATION POINT: `no_bishop_reactive` removes the reactive
        # capture and leaves the teleport, which is the only way to tell
        # the designer's two statements about the bishop apart.
        if piece.reactive_armed and self.enable_bishop_reactive:
            target = next(
                ((tr, tc) for tr in range(ROWS) for tc in range(COLS)
                 if self.squares[tr][tc].piece is not None
                 and self.squares[tr][tc].piece.moved_last_turn),
                None)
            # Only assassin-capture enemy pieces (boulder is friendly
            # to both; invulnerable pieces rejected).
            if (target is not None
                    and self.squares[target[0]][target[1]]
                    .has_capturable_enemy_piece(piece.color)):
                tr, tc = target
                initial = Square(row, col)
                final = Square(tr, tc, self.squares[tr][tc].piece)
                piece.add_move(Move(initial, final))

    def bishop_reactive_moves(self, piece, row, col):
        """Only the bishop's reactive capture, without its teleports (#279).

        `bishop_moves` lists every safe teleport, which is the costliest
        thing in move generation, and a teleport never captures. The
        tactical generation needs only the capture, so it runs the same
        code `bishop_moves` runs for it, under the same lift.
        """
        self.squares[row][col].piece = None
        try:
            self._bishop_reactive_capture(piece, row, col)
        finally:
            self.squares[row][col].piece = piece

    def knight_moves(self, piece, row, col):
        # Radius-2 pattern: 16 destinations
        moves = [
            (row-2, col+0), # 2 up
            (row-2, col+1), # 2 up, 1 right (L-shape)
            (row-1, col+2), # 1 up, 2 right (L-shape)
            (row+0, col+2), # 2 right
            (row+1, col+2), # 1 down, 2 right (L-shape)
            (row+2, col+1), # 2 down, 1 right (L-shape)
            (row+2, col+0), # 2 down
            (row+2, col-1), # 2 down, 1 left (L-shape)
            (row+1, col-2), # 1 down, 2 left (L-shape)
            (row+0, col-2), # 2 left
            (row-1, col-2), # 1 up, 2 left (L-shape)
            (row-2, col-1), # 2 up, 1 left (L-shape)
            (row-2, col+2), # 2 up, 2 right (diagonal)
            (row+2, col+2), # 2 down, 2 right (diagonal)
            (row+2, col-2), # 2 down, 2 left (diagonal)
            (row-2, col-2), # 2 up, 2 left (diagonal)
        ]

        # normal moves
        for i in range(len(moves)):
            possible_move_row, possible_move_col = moves[i]

            if Square.in_range(possible_move_row, possible_move_col):
                if self.squares[possible_move_row][possible_move_col].isempty_or_enemy(piece.color):
                    # create squares of the new move
                    initial = Square(row, col)
                    final = Square(possible_move_row, possible_move_col)
                    # create new move
                    move = Move(initial, final)
                    # append new move
                    piece.add_move(move)

    def pawn_moves(self, piece, row, col, captures_only=False):
        # `captures_only` (#279): no move onto an empty square is listed,
        # for `GameEngine.get_tactical_turns`, which keeps only moves
        # onto an occupied square. Each skip below is on a branch whose
        # destination is empty, so the moves listed are the full list's
        # moves onto occupied squares, in the same order.
        # steps
        steps = 1

        # vertical moves
        start = row + piece.dir
        end = row + (piece.dir * (1 + steps))
        for possible_move_row in range(start, end, piece.dir):
            if Square.in_range(possible_move_row):
                if self.squares[possible_move_row][col].isempty_or_enemy(piece.color):
                    # create initial and final move squares
                    initial = Square(row, col)

                    if self.squares[possible_move_row][col].isempty():
                        if captures_only:
                            continue
                        final = Square(possible_move_row, col)
                    else:
                        final_piece = self.squares[possible_move_row][col].piece
                        final = Square(possible_move_row, col, final_piece)
                    # create a new move
                    move = Move(initial, final)

                    # # check potencial checks
                    # if bool:
                    #     if not self.in_check(piece, move):
                    #         # append new move
                    #         piece.add_move(move)
                    # else:
                    #     # append new move
                    piece.add_move(move)
                # blocked
                else: break
            # not in range
            else: break

        # horizontal moves, only ever onto an empty square
        possible_move_cols = [] if captures_only else [col-1, col+1]
        for possible_move_col in possible_move_cols:
            if Square.in_range(row, possible_move_col):
                if self.squares[row][possible_move_col].isempty():
                    # create initial and final move squares
                    initial = Square(row, col)
                    final = Square(row, possible_move_col)
                    # create a new move
                    move = Move(initial, final)

                    # # check potencial checks
                    # if bool:
                    #     if not self.in_check(piece, move):
                    #         # append new move
                    #         piece.add_move(move)
                    # else:
                    #     # append new move
                    piece.add_move(move)

        # diagonal moves
        possible_move_row = row + piece.dir
        possible_move_cols = [col-1, col+1]
        for possible_move_col in possible_move_cols:
            if Square.in_range(possible_move_row, possible_move_col):
                # Boulder on intersection blocks diagonal captures across center
                if self.centre_crossing_blocked(
                        row, col, possible_move_row,
                        possible_move_col):
                    continue
                if self.squares[possible_move_row][possible_move_col].has_capturable_enemy_piece(piece.color):
                    # create initial and final move squares
                    initial = Square(row, col)
                    final_piece = self.squares[possible_move_row][possible_move_col].piece
                    final = Square(possible_move_row, possible_move_col, final_piece)
                    # create a new move
                    move = Move(initial, final)

                    # # check potencial checks
                    # if bool:
                    #     if not self.in_check(piece, move):
                    #         # append new move
                    #         piece.add_move(move)
                    # else:
                    #     # append new move
                    piece.add_move(move)

    # possible_move_rows = [0, 1, 2, 3, 4, 5, 6, 7]
    # possible_move_cols = [0, 1, 2, 3, 4, 5, 6, 7]
    # for possible_move_row in possible_move_rows:
    #     for possible_move_col in possible_move_cols:
    #         if Square.in_range(possible_move_row, possible_move_col):
    #             if row != possible_move_row or col != possible_move_col:
    #                 if not(self.squares[possible_move_row][possible_move_col].has_team_piece(piece.color)):
    #                     # create initial and final move squares
    #                     initial = Square(row, col)

    #                     final_piece = None

    #                     if self.squares[possible_move_row][possible_move_col].has_capturable_enemy_piece(piece.color):
    #                         final_piece = self.squares[possible_move_row][possible_move_col].piece

    #                     if final_piece:
    #                         final = Square(possible_move_row, possible_move_col, final_piece)
    #                     else:
    #                         final = Square(possible_move_row, possible_move_col)

    #                     # create a new move
    #                     move = Move(initial, final)
    #                     piece.add_move(move)

    def _create(self):
        for row in range(ROWS):
            for col in range(COLS):
                self.squares[row][col] = Square(row, col)

    def _add_pieces(self, color):
        row_pawn, row_other = (6, 7) if color == 'white' else (1, 0)

        # pawns
        for col in range(COLS):
            self.squares[row_pawn][col] = Square(row_pawn, col, Pawn(color))

        # knights
        self.squares[row_other][3] = Square(row_other, 3, Knight(color))
        self.squares[row_other][4] = Square(row_other, 4, Knight(color))

        # bishops
        self.squares[row_other][0] = Square(row_other, 0, Bishop(color))
        self.squares[row_other][7] = Square(row_other, 7, Bishop(color))

        # rooks
        self.squares[row_other][2] = Square(row_other, 2, Rook(color))
        self.squares[row_other][5] = Square(row_other, 5, Rook(color))

        # white queen/black king
        self.squares[row_other][1] = Square(row_other, 1, Queen(color)) if color == 'white' else Square(row_other, 1, King(color))

        # white king/black queen
        self.squares[row_other][6] = Square(row_other, 6, King(color)) if color == 'white' else Square(row_other, 6, Queen(color))

    def _add_boulder(self):
        """Create the boulder on the central intersection (not on any square)."""
        boulder = Boulder()
        boulder.on_intersection = True
        self.boulder = boulder