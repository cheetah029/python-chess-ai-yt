"""Main game entry point — Version 2 (queen-freeze + knight redesign).

Differences from v0 (preserved as `main_v0.py`):

- **Queen manipulation now freezes the manipulated piece in place** (rather than
  forbidding it from returning to its previous square). A piece moved by the
  queen sets its `moved_by_queen` flag to True, which prevents that piece from
  making any spatial move on its immediate next (owner's) turn. Actions such as
  the queen's transformation are still allowed while frozen.

- **No-repeat restriction removed.** The queen may manipulate the same piece on
  consecutive queen turns. Combined with the freeze, this enables a "reeling-in"
  tactic where the queen drags an enemy piece across the board and eventually
  pulls it adjacent for capture. (The existing rulebook restriction "queen may
  not move a piece that moved on the immediately preceding turn" is unaffected
  — under freeze, the manipulated piece doesn't make a spatial move on its
  owner's turn, so the queen can re-target it on her next turn.)

- **No-legal-moves loss rule.** Since manipulation now prevents a piece from
  making a spatial move on its next turn, it is possible for the manipulated
  player to have no legal moves at all (if the manipulated piece is their only
  piece capable of acting and they cannot do an action either). When this
  happens, the player with no legal moves loses. This is enforced in
  `Game.next_turn` via `Board.has_legal_moves`.

Differences from the queen-freeze-only intermediate (preserved as `main_v1.py`):

- **Knight reactive jump-capture.** The knight may capture the piece it jumped
  over only if that piece (a) is an enemy and (b) made a spatial move on the
  immediately preceding turn. The old "capture any adjacent enemy to the
  landing square after a jump" behavior is removed entirely. Implemented in
  `Board._can_jump_capture` / `Board.move()` knight branch via
  `last_move_turn_number` tracking.

- **Knight post-jump invulnerability.** When the knight makes a non-capture
  spatial move that jumps over a piece (friendly, enemy, or the boulder),
  the knight becomes invulnerable to capture for the immediately following
  opponent turn. Captures of any kind — standard capture at the landing
  square OR jump-capture of the jumped piece — do NOT grant invulnerability.
  Invulnerability expires at the start of the knight-owner's next turn.
  Implemented by setting the existing `Piece.invulnerable` flag (also used
  by the invulnerable-manipulation engine variants), with capture filtering
  in `Square.has_capturable_enemy_piece` and per-turn clearing in `Game.next_turn` via
  `Board.clear_invulnerable_for_color`. A small shield icon is rendered on
  any invulnerable piece via `game.compute_piece_overlays`, occupying the
  bottom-left corner so it doesn't collide with the bottom-right queen/pawn
  marker.

UI conveniences (independent of game rules):

- **Esc / right-click / click outside the two highlighted squares** during
  the knight's jump-capture second click cancels the in-progress turn and
  restores the knight to its origin square.
- **U** undoes the most recent completed turn (full history; can step back
  to the start of the game). **Y** redoes. Undo/redo are blocked while any
  in-progress turn UI state is active (jump-capture pending, transform
  menu, promotion menu) to avoid capturing partial state.
- **F** flips the board 180° (viewing rotation only — black at the bottom).
  This is a viewing preference and survives **R** (reset). Flipping is
  blocked during the same intermediate UI states as undo/redo.
- **Only the left and right mouse buttons click.** Scrolling (a mouse
  wheel or a two-finger trackpad scroll) and any other mouse button are
  ignored; pygame reports each scroll tick as a button press, which used
  to click the square under the cursor repeatedly (#335).

The tiny endgame rule changes from `docs/potential-rule-changes.md` Section 4
are NOT included in this version. They remain deferred until the rule design
is finalized.
"""

import os
import pygame
import sys

import compiled

if __name__ == '__main__':
    # Compiled hot paths, if built and still fresh (#279; see
    # `compiled.py`). Before the game's modules are imported, and only
    # when the window is run, so importing this module changes nothing.
    compiled.activate()

from const import *
from game import Game
from square import Square
from piece import *
from move import Move

#: The mouse buttons that click. pygame 2 reports each tick of a scroll
#: wheel or a two-finger trackpad scroll as a MOUSEWHEEL event AND as a
#: MOUSEBUTTONDOWN/MOUSEBUTTONUP pair with button 4 or 5 (6 or 7 for
#: horizontal scrolling). Read as clicks, a scroll gesture became a burst
#: of rapid clicks on the square under the cursor (#335).
CLICK_BUTTONS = (1, 3)


def is_scroll_click(event):
    """True if `event` is a mouse-button event that is not a real click
    -- a scroll tick, or an extra button -- and must be ignored."""
    return (event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP)
            and event.button not in CLICK_BUTTONS)


class Main:

    #: The shortest a computer move may take to APPEAR, in
    #: milliseconds. Not a delay on thinking -- the search starts
    #: immediately -- just a floor so a computer-vs-computer game is
    #: watchable when the answer comes back at once.
    AI_MIN_MOVE_MS = 350

    @staticmethod
    def _keep_player_version():
        """The id of the player this window runs, saving it as a
        version on a background thread. None if it cannot be computed;
        keeping a version must never stop the game from starting."""
        import threading

        import player_versions

        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        try:
            pid = player_versions.player_id(root)
        except OSError:
            return None
        threading.Thread(target=player_versions.save_quietly,
                         args=(root, 'launched in the window'),
                         daemon=True).start()
        return pid

    def __init__(self, ai_color=None, ai_agent='random', ai_simulations=None):
        pygame.init()
        self.screen = pygame.display.set_mode( (WIDTH, HEIGHT) )
        # THE VERSION BEING PLAYED IS NAMED AND KEPT. The title bar shows
        # the player's id, and the tree is saved as a version in the
        # background if it is new -- including a tree that is half-way
        # through an edit, which is the version nobody could recover
        # last time (`src/player_versions.py`).
        self.player_version = self._keep_player_version()
        pygame.display.set_caption(
            'Chess (v2)' if self.player_version is None else
            'Chess (v2) -- player {0}'.format(self.player_version))
        self.game = Game()
        # The mode (opponent type) and its AIController live on the Game and
        # are switched in-UI via the mode menu (M key). The optional --ai CLI
        # flag is a startup shortcut that pre-selects a mode by calling
        # apply_mode_selection() directly.
        if ai_simulations:
            # Read by `Game._make_ai_player` when it builds the MCTS
            # player, so the budget is a startup choice rather than a
            # constant (#265).
            self.game.mcts_simulations = ai_simulations
        if ai_color:
            # --ai BLACK means the AI plays black → the human plays white.
            self.game.apply_mode_selection(
                side='white' if ai_color == 'black' else 'black',
                opponent=ai_agent,
            )

    def _render_frame(self, game, dragger):
        """Render one full frame to self.screen.

        Extracted so the autoplay-wait loop can re-render INLINE on
        view-pref changes (theme / flip) without breaking the wait
        and delaying the AI's next move. The renderer is otherwise
        identical to the inline block at the top of mainloop().

        Does NOT call pygame.display.update() — the caller is
        expected to (so the cost of vsync etc. is paid where the
        caller cares about it).
        """
        screen = self.screen
        board = game.board
        game.show_bg(screen)
        game.show_last_move(screen)
        game.show_moves(screen)
        game.show_jump_capture_targets(screen)
        game.show_coordinates(screen)
        game.show_pieces(screen)
        game.show_hover(screen)
        game.show_transform_menu(screen)
        game.show_promotion_menu(screen)
        # Winner overlay first so paused-screen overlays paint above it.
        game.show_winner(screen)
        game.show_mode_menu(screen)
        game.show_pgn_dialog(screen)
        game.show_reset_confirm(screen)
        board.update_lines_of_sight()
        board.update_threat_squares()
        if dragger.dragging:
            dragger.update_blit(screen)

    #: FRAMES A SECOND. The loop used to redraw as fast as it could --
    #: measured at 353 fps on a static board -- and a display refreshes
    #: about sixty times a second and discards the rest. So those extra
    #: frames were never visible; they were a full core spent producing
    #: pictures nobody sees, taken from the search thread through the
    #: interpreter lock.
    #:
    #: WHAT IT COST THE COMPUTER, median of three depth-3 searches:
    #:
    #:     no UI thread at all          6.86 s
    #:     spinning, uncapped          14.92 s   353 fps
    #:     capped at 60 fps             7.45 s    51 fps
    #:
    #: Every move took 2.2x longer because the window was redrawing an
    #: unchanged board. "The keys lag while it is thinking" and "the
    #: computer is slow" were the same fault.
    FRAMES_PER_SECOND = 60

    def mainloop(self):

        screen = self.screen
        clock = pygame.time.Clock()
        game = self.game
        board = self.game.board
        dragger = self.game.dragger

        while True:
            # A FINISHED CLIPBOARD JOB LANDS HERE (#470). Copy, Copy FEN
            # and Load run on the clipboard worker so the window never
            # waits for pbcopy / pbpaste; their result is applied on the
            # first frame after it arrives. A Load may have replaced the
            # board, so the local references are refreshed.
            if self.game.land_clipboard() is not None:
                game = self.game
                board = self.game.board
                dragger = self.game.dragger

            # show methods
            #
            # Render order:
            #   1. show_bg          - background squares (light/dark colours)
            #   2. show_last_move   - highlight rectangle on the last move's squares
            #   3. show_moves       - highlight legal-destination squares while dragging
            #   4. show_jump_capture_targets - highlight knight jump-capture options
            #   5. show_coordinates - row/col labels (a-h, 1-8). Drawn after the
            #                         highlights so edge-square labels aren't erased
            #                         by the move/jump highlight rectangles. Drawn
            #                         before pieces so pieces still cover labels
            #                         when occupying an edge square.
            #   6. show_pieces      - piece textures + overlays
            #   7. show_hover       - hover-square outline
            #   8-9. menus and winner overlays
            game.show_bg(screen)
            game.show_last_move(screen)
            game.show_moves(screen)
            game.show_jump_capture_targets(screen)
            game.show_coordinates(screen)
            game.show_pieces(screen)
            game.show_hover(screen)
            game.show_transform_menu(screen)
            game.show_promotion_menu(screen)
            # Render order (bottom to top): winner overlay FIRST so the
            # paused-screen overlays paint over it — otherwise the winner
            # text covers the menu / dialog / confirm options. Reset-confirm
            # remains the absolute top (it's a tight modal decision).
            game.show_winner(screen)
            game.show_mode_menu(screen)
            game.show_pgn_dialog(screen)
            game.show_reset_confirm(screen)
            board.update_lines_of_sight()
            board.update_threat_squares()

            if dragger.dragging:
                dragger.update_blit(screen)

            # Human-vs-AI OR Computer-vs-Computer: when the side to move is
            # an AI, let that side's AIController take the turn. Works
            # uniformly across HvAI (one controller) and CvC (two
            # controllers — whichever colour is on move drives). Any
            # paused-game state (mode menu, reset-confirm, pgn dialog)
            # halts autoplay via the single `is_autoplay_paused`
            # predicate so the user can interact (undo/redo via the
            # PGN dialog, change mode, confirm reset, etc.).
            _ctrl = game.current_ai_controller()
            # THE COMPUTER THINKS ON ANOTHER THREAD so this loop keeps
            # reading events. It used to call `take_turn`, which chooses
            # AND applies, so for the whole search -- seconds, up to the
            # budget -- no event was read: flip, theme, pause, undo and
            # redo all did nothing until the move landed. A reviewer
            # reported that, and it is worst in computer-vs-computer
            # where there is nothing to do but watch.
            #
            # Now: start the search, fall through to the ordinary event
            # loop below, and apply the move on a later frame when the
            # answer is ready. Everything stays responsive because this
            # branch no longer blocks.
            if _ctrl is not None and _ctrl.is_ai_turn(game):
                if game.is_autoplay_paused():
                    # PAUSING HOLDS THE MOVE BACK; IT NO LONGER THROWS
                    # THE SEARCH AWAY. This called `abort()`, so opening
                    # any menu -- and `is_autoplay_paused` is
                    # `is_any_menu_open` -- discarded a search in
                    # progress and closing the menu started it again
                    # from nothing. On a nine-second search that is nine
                    # seconds lost to looking at the menu, which is what
                    # "the pause key is laggy" was.
                    #
                    # SAFE WITHOUT THE ABORT, because `finish_turn`
                    # already resolves the chosen move against FRESHLY
                    # enumerated turns and refuses it when it no longer
                    # matches. So an answer computed before an undo or a
                    # reset cannot be applied afterwards; it is dropped
                    # where it was previously never computed.
                    pass
                else:
                    if not _ctrl.is_thinking() and _ctrl.poll() is None:
                        if _ctrl.start_thinking(game):
                            self._ai_started_at = pygame.time.get_ticks()
                    chosen = _ctrl.poll()
                    # A FLOOR ON HOW FAST A MOVE CAN APPEAR, so a
                    # computer-vs-computer game stays watchable when the
                    # search answers instantly.
                    waited = (pygame.time.get_ticks()
                              - getattr(self, '_ai_started_at', 0))
                    if chosen is not None and waited >= self.AI_MIN_MOVE_MS:
                        _ctrl.finish_turn(game, chosen)
                        self._render_frame(game, dragger)
                        pygame.display.update()
                        continue
            elif _ctrl is not None and _ctrl.is_thinking():
                _ctrl.abort()

            # THE BOARD IS LOCKED WHILE THE COMPUTER IS THINKING.
            # Before the search moved onto a thread this was implicit:
            # the loop called the AI synchronously, so no event was read
            # at all during its turn. Now the loop runs every frame, and
            # the piece handlers gate on `piece.color == next_player` --
            # which during the computer's turn is the COMPUTER'S colour,
            # so the human could pick up its pieces and move them.
            #
            # Keys are NOT locked: pause, undo, flip and theme must stay
            # live, which is the whole point of thinking off-thread.
            # Motion is not locked either, so the hover outline keeps
            # following the cursor.
            _input_locked = game.is_board_input_locked()

            for event in pygame.event.get():

                if _input_locked and event.type in (
                        pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
                    continue

                # Scroll ticks arrive as button events too; they are not
                # clicks (#335).
                if is_scroll_click(event):
                    continue

                # click
                if event.type == pygame.MOUSEBUTTONDOWN:
                    dragger.update_mouse(event.pos)

                    # Screen-space coords from the mouse position. These
                    # are used for menu rect collision detection (menus
                    # are drawn in screen space) and for boulder-
                    # intersection click detection (the intersection is
                    # at the center of the screen, which is invariant
                    # under a 180° flip).
                    screen_clicked_row = dragger.mouseY // SQSIZE
                    screen_clicked_col = dragger.mouseX // SQSIZE
                    # Board-space coords: this is what game logic
                    # consumes (piece lookup, move construction, etc.).
                    # When the board is not flipped, these are identical
                    # to the screen coords.
                    clicked_row, clicked_col = game.screen_to_board(
                        screen_clicked_row, screen_clicked_col
                    )

                    # PGN/pause dialog button clicks. The dialog renders
                    # over the board; consume clicks on its Copy / Load
                    # buttons here so they don't leak through to piece
                    # interactions. Clicks anywhere else inside the
                    # dialog area are swallowed too (no piece dragging
                    # while paused). Allowed even when game.winner is
                    # set so the user can still copy/load a finished
                    # game.
                    if game.pgn_dialog_open and event.button == 1:
                        mx, my = event.pos
                        if (game.pgn_dialog_copy_rect is not None
                                and game.pgn_dialog_copy_rect.collidepoint(
                                    mx, my)):
                            game.copy_to_clipboard_action()
                        elif (game.pgn_dialog_copy_fen_rect is not None
                              and game.pgn_dialog_copy_fen_rect.collidepoint(
                                  mx, my)):
                            game.copy_fen_to_clipboard_action()
                        elif (game.pgn_dialog_load_rect is not None
                              and game.pgn_dialog_load_rect.collidepoint(
                                  mx, my)):
                            # Lands on a later frame (top of the loop),
                            # which refreshes the local references.
                            game.load_from_clipboard_action()
                        # Either way, consume the click — no fall-through
                        # to piece drag while the dialog is up.
                        continue

                    # Handle mode-selector menu clicks (left-click on option).
                    # Each menu_rects entry is (rect, side, player_key)
                    # where side is 'white' or 'black'. Clicking a button
                    # updates only that side and leaves the menu open
                    # (live-settings model) so the user can also configure
                    # the other side — supporting HvH / HvAI / CvC
                    # transparently. Close via M / Esc (KEYDOWN handler).
                    #
                    # Mode-menu clicks are ALLOWED even when game.winner
                    # is set — the user may want to change modes after a
                    # game ends (e.g., switch back to HvH and reset).
                    # This branch sits above the winner gate for that
                    # reason.
                    if game.mode_menu and event.button == 1:
                        mx, my = event.pos
                        for rect, side, player_key in game.mode_menu_rects:
                            if rect.collidepoint(mx, my):
                                if side == 'white':
                                    game.apply_mode_selection(
                                        white_player=player_key)
                                elif side == 'black':
                                    game.apply_mode_selection(
                                        black_player=player_key)
                                break
                        continue

                    # Block all OTHER interactions when game is over.
                    # (Mode-menu and pgn-dialog clicks above are
                    # whitelisted — they don't mutate board state.)
                    if game.winner:
                        continue

                    # Handle transform menu clicks (left-click on menu option)
                    if game.transform_menu and event.button == 1:
                        mx, my = event.pos
                        selected = None
                        for rect, option in game.transform_menu_rects:
                            if rect.collidepoint(mx, my):
                                selected = option
                                break
                        if selected:
                            menu = game.transform_menu
                            # record_highlight: this is the REAL
                            # confirmation click — the completed
                            # transformation moves the highlight to
                            # the queen's square (menu-open only
                            # SIMULATES options and never does).
                            board.transform_queen(
                                board.squares[menu['row']][menu['col']].piece,
                                menu['row'], menu['col'], selected,
                                record_highlight=True
                            )
                            game.transform_menu = None
                            game.transform_menu_rects = []
                            # First-class flags: an action turn expires
                            # all last-move flags.
                            board.record_action_turn()
                            board.update_assassin_squares(game.next_player)
                            board.decrement_boulder_cooldown()
                            # tiny endgame rule (unchanged from v0)
                            if board.tiny_endgame_active:
                                board.update_distance_count(captured=False)
                            if not board.tiny_endgame_active and board.is_tiny_endgame():
                                board.init_tiny_endgame()
                            game.next_turn()
                        else:
                            # Clicked outside menu — close it
                            game.cancel_transformation()
                        continue

                    # Handle promotion menu clicks (left-click on menu option)
                    if game.promotion_menu and event.button == 1:
                        mx, my = event.pos
                        selected = None
                        for rect, option in game.promotion_menu_rects:
                            if rect.collidepoint(mx, my):
                                selected = option
                                break
                        if selected:
                            menu = game.promotion_menu
                            board.promote(
                                menu['pawn'], menu['row'], menu['col'], selected
                            )
                            # v2: if the move that triggered promotion was a
                            # manipulation (queen-owner moved an enemy pawn
                            # to the last rank), apply the freeze to the new
                            # promoted piece. Without this, a manipulated
                            # pawn that promotes would escape the manipulation
                            # effect — the new piece would default to
                            # moved_by_queen=False and could move on its
                            # owner's immediate next turn.
                            if menu.get('was_manipulation'):
                                new_piece = board.squares[menu['row']][menu['col']].piece
                                if new_piece is not None:
                                    new_piece.moved_by_queen = True
                            game.promotion_menu = None
                            game.promotion_menu_rects = []
                            # Promotion resolved — the pre-move snapshot
                            # was only needed for cancel; drop it now
                            # (mirrors the jump-capture resolution).
                            game._pre_promotion_snapshot = None
                            board.update_assassin_squares(game.next_player)
                            board.decrement_boulder_cooldown()
                            promotion_captured = menu.get('captured', False)
                            # check win condition after promotion (if it was a capture)
                            if promotion_captured:
                                game.winner = board.check_winner()
                            # tiny endgame: can't be active before promotion (pawn existed),
                            # but may activate after if last pawn was just promoted
                            if board.is_tiny_endgame():
                                board.init_tiny_endgame()
                            game.next_turn()
                        else:
                            # Clicked outside the menu — cancel the
                            # promotion by reverting the pawn's whole
                            # move (a pawn may never sit unpromoted on
                            # the last rank, so cancel = take back the
                            # move and choose a different turn).
                            game.cancel_promotion()
                            game.play_sound(captured=False)
                        continue

                    # During the promotion menu: right-click OUTSIDE the
                    # option squares cancels (unified cancel cue); a
                    # right-click ON an option square is a NO-OP — more
                    # likely a mis-pressed left click (intended
                    # selection) than a cancel attempt. All other
                    # interactions stay blocked. After a cancel we FALL
                    # THROUGH to the right-click handler below, so a
                    # right-click on a transformable queen cancels the
                    # promotion AND opens that queen's menu in one
                    # click — against the RESTORED position (the
                    # snapshot restore replaces every piece object, so
                    # the piece lookup and option/repetition filtering
                    # below must run after the cancel, never before).
                    if game.promotion_menu:
                        if (event.button == 3
                                and not game.point_in_promotion_menu(
                                    event.pos)):
                            game.cancel_promotion()
                            game.play_sound(captured=False)
                            # fall through to the right-click handler
                        else:
                            continue

                    # During jump-capture: right-click ON a highlighted
                    # choice square (jumped piece / landing) is a NO-OP
                    # — same mis-pressed-left-click reasoning, and
                    # canceling there would revert the knight's whole
                    # move. Right-click elsewhere cancels the jump and
                    # FALLS THROUGH like the promotion cancel above, so
                    # a right-click on a transformable queen opens its
                    # menu against the restored position. (Left clicks
                    # resolve the jump on MOUSEBUTTONUP as before.)
                    if (game.jump_capture_targets is not None
                            and event.button == 3):
                        if game.is_jump_choice_square(
                                clicked_row, clicked_col):
                            continue
                        game.cancel_jump_capture()
                        game.play_sound(captured=False)
                        # fall through to the right-click handler

                    # Right-click: open transformation menu for queen/transformed piece
                    if event.button == 3:  # right-click
                        # A right-click ON an open menu's option square
                        # is a NO-OP (more likely a mis-pressed left
                        # click than a cancel attempt). Right-click
                        # OUTSIDE the options closes the menu (unified
                        # cancel cue); a right-click on another
                        # transformable piece falls through below and
                        # simply opens that piece's menu instead.
                        # Right-click on the open menu's own piece
                        # square: close WITHOUT reopening (toggle) —
                        # right-clicking a queen twice opens then
                        # closes its menu. Checked FIRST, before the
                        # option-rect no-op, so the toggle works
                        # regardless of where the menu strip is drawn
                        # (per user 2026-07-20: same-queen is the
                        # deciding fact, not menu geometry).
                        if game.is_transform_menu_piece_square(
                                clicked_row, clicked_col):
                            game.cancel_transformation()
                            continue
                        if game.point_in_transform_menu(event.pos):
                            continue
                        game.cancel_transformation()
                        if 0 <= clicked_row <= 7 and 0 <= clicked_col <= 7:
                            piece = board.squares[clicked_row][clicked_col].piece
                            if piece and piece.color == game.next_player:
                                # Check if this is a queen or transformed queen
                                is_queen_or_transformed = isinstance(piece, Queen) or piece.is_transformed
                                if is_queen_or_transformed:
                                    options = board.get_transformation_options(piece)
                                    options = board.filter_transformation_options(
                                        piece, clicked_row, clicked_col, options, game.next_player)
                                    if options:
                                        game.transform_menu = {
                                            'piece': piece,
                                            'piece_color': piece.color,
                                            'row': clicked_row,
                                            'col': clicked_col,
                                            'options': options,
                                        }
                        continue

                    # Left-click: close any open transform menu
                    game.cancel_transformation()

                    # Intersection click region for boulder: bounded by midpoints of d4/d5/e4/e5.
                    # The intersection sits at the geometric centre of the
                    # board, which is invariant under a 180° flip, so we
                    # can keep using raw pixel coords here.
                    boulder_intersection_clicked = False
                    if board.boulder and board.boulder.on_intersection:
                        mid_left = 3 * SQSIZE + SQSIZE // 2
                        mid_right = 4 * SQSIZE + SQSIZE // 2
                        mid_top = 3 * SQSIZE + SQSIZE // 2
                        mid_bottom = 4 * SQSIZE + SQSIZE // 2
                        mx, my = dragger.mouseX, dragger.mouseY
                        boulder_intersection_clicked = (mid_left <= mx <= mid_right and mid_top <= my <= mid_bottom)

                    # Block normal interaction during jump capture selection
                    if game.jump_capture_targets is not None:
                        pass  # handled on MOUSEBUTTONUP

                    # Check if clicking the boulder on the central intersection
                    elif boulder_intersection_clicked:
                        # White cannot move boulder on turn 1 (turn_number == 0)
                        if not (game.next_player == 'white' and board.turn_number == 0):
                            piece = board.boulder
                            piece.clear_moves()
                            board.boulder_moves(piece)
                            board.filter_repetition_moves(piece, game.next_player)
                            board.filter_endgame_moves(piece, game.next_player)
                            dragger.save_initial(event.pos)
                            # Boulder uses sentinel (-1, -1) on release; the
                            # initial row/col captured by save_initial are
                            # screen-space and unused for it, but we still
                            # store BOARD coords for consistency with the
                            # non-boulder branch.
                            dragger.initial_row = clicked_row
                            dragger.initial_col = clicked_col
                            dragger.drag_piece(piece)
                            game.show_bg(screen)
                            game.show_last_move(screen)
                            game.show_moves(screen)
                            game.show_coordinates(screen)
                            game.show_pieces(screen)

                    elif clicked_row >= 0 and clicked_row <= 7 and clicked_col >= 0 and clicked_col <= 7:
                        # if clicked square has a piece ?
                        if board.squares[clicked_row][clicked_col].has_piece():
                            piece = board.squares[clicked_row][clicked_col].piece
                            args = [piece, clicked_row, clicked_col]

                            # clear valid moves
                            piece.clear_moves()

                            # valid piece (color) ?
                            if isinstance(piece, Boulder):
                                # Boulder on a square (after first move) — either player can move
                                # White cannot move boulder on turn 1
                                if game.next_player == 'white' and board.turn_number == 0:
                                    pass
                                else:
                                    board.boulder_moves(*args)
                            elif piece.color == game.next_player:
                                # v2 freeze: pieces with moved_by_queen=True cannot make spatial
                                # moves on their immediate next turn. The queen's transformation
                                # action is still allowed and is initiated via right-click.
                                if piece.moved_by_queen:
                                    pass  # no spatial moves available — only actions (right-click)
                                elif (isinstance(piece, King)):
                                    board.king_moves(*args)
                                elif (isinstance(piece, Queen)):
                                    board.queen_moves(*args)
                                elif (isinstance(piece, Rook)):
                                    board.rook_moves(*args)
                                elif (isinstance(piece, Bishop)):
                                    board.bishop_moves(*args)
                                elif (isinstance(piece, Knight)):
                                    board.knight_moves(*args)
                                elif (isinstance(piece, Pawn)):
                                    board.pawn_moves(*args)
                            else:
                                # enemy piece (color) — queen manipulation
                                # Note: existing restriction "queen may not move a piece that
                                # moved on the immediately preceding turn" is enforced inside
                                # queen_moves_enemy via board.last_move tracking.
                                board.queen_moves_enemy(*args)

                            # Filter out moves that would cause third repetition or exceed distance limit
                            board.filter_repetition_moves(piece, game.next_player)
                            board.filter_endgame_moves(piece, game.next_player)

                            dragger.save_initial(event.pos)
                            # Save_initial stored screen-space row/col from
                            # the mouse pixel position. Overwrite with the
                            # board-space coords so the eventual `Move`
                            # construction at release time uses correct
                            # board coordinates regardless of flip.
                            dragger.initial_row = clicked_row
                            dragger.initial_col = clicked_col
                            dragger.drag_piece(piece)
                            # show methods
                            game.show_bg(screen)
                            game.show_last_move(screen)
                            game.show_moves(screen)
                            game.show_coordinates(screen)
                            game.show_pieces(screen)

                # mouse motion
                elif event.type == pygame.MOUSEMOTION:
                    motion_row = event.pos[1] // SQSIZE
                    motion_col = event.pos[0] // SQSIZE

                    if motion_row >= 0 and motion_row <= 7 and motion_col >= 0 and motion_col <= 7:
                        # motion_row/col are SCREEN coords; set_hover_screen
                        # translates through the flip so hovered_sqr is
                        # always the board square that's visually under
                        # the cursor.
                        game.set_hover_screen(motion_row, motion_col)

                        if dragger.dragging:
                            dragger.update_mouse(event.pos)
                            # show methods
                            game.show_bg(screen)
                            game.show_last_move(screen)
                            game.show_moves(screen)
                            game.show_coordinates(screen)
                            game.show_pieces(screen)
                            game.show_hover(screen)
                            dragger.update_blit(screen)

                # click release
                elif event.type == pygame.MOUSEBUTTONUP:

                    if game.winner:
                        continue

                    screen_released_row = event.pos[1] // SQSIZE
                    screen_released_col = event.pos[0] // SQSIZE
                    # Translate to BOARD coords for game-logic comparisons
                    # against jump_capture_targets / jump_capture_landing
                    # (which are stored in board space).
                    if 0 <= screen_released_row <= 7 and 0 <= screen_released_col <= 7:
                        released_row, released_col = game.screen_to_board(
                            screen_released_row, screen_released_col
                        )
                    else:
                        released_row, released_col = screen_released_row, screen_released_col

                    # Handle jump capture second click
                    if game.jump_capture_targets is not None:
                        # Right-click: NO-OP on a highlighted choice
                        # square (jumped piece / landing — likely a
                        # mis-pressed left click); elsewhere cancels
                        # the in-progress turn (knight returns to
                        # origin). Right-clicks are normally resolved
                        # on MOUSEBUTTONDOWN already (which also
                        # falls through to open a right-clicked
                        # queen's transform menu); this mirrors the
                        # same rule for the release event, which
                        # still sees the jump state after a
                        # choice-square no-op on the down event.
                        if event.button == 3:
                            if game.is_jump_choice_square(
                                    released_row, released_col):
                                continue
                            game.cancel_jump_capture()
                            game.play_sound(captured=False)
                            continue
                        # Click outside the board area — also cancels.
                        if not (0 <= screen_released_row <= 7 and 0 <= screen_released_col <= 7):
                            game.cancel_jump_capture()
                            game.play_sound(captured=False)
                            continue
                        clicked = (released_row, released_col)
                        if clicked in game.jump_capture_targets:
                            # Player chose to capture the jumped piece (v2:
                            # only the jumped piece is ever a target).
                            board.execute_jump_capture(released_row, released_col)
                            game.play_sound(captured=True)
                        elif (clicked == game.jump_capture_landing
                              and game.jump_decline_forbidden):
                            # The Tiny Endgame limit forbids the decline
                            # (a non-capture turn); only the capture is
                            # legal, so the landing square is no choice.
                            continue
                        elif clicked == game.jump_capture_landing:
                            # Player declined capture (clicked landing square).
                            # v2 knight: jumped piece survives → knight gains
                            # invulnerability for one opponent turn iff the
                            # adjacent-enemy condition is met at the landing
                            # square (an enemy other than the jumped piece is
                            # adjacent to the landing). The board helper does
                            # the check.
                            landing_r, landing_c = game.jump_capture_landing
                            # V2 always has exactly one jump-capture target
                            # (the jumped piece), so its coords are at index 0.
                            jumped_r, jumped_c = game.jump_capture_targets[0]
                            board.set_invulnerable_after_jump_decline(
                                game.jump_capture_piece,
                                landing_r, landing_c, jumped_r, jumped_c,
                            )
                            game.play_sound(captured=False)
                        else:
                            # Clicked outside both red highlights — cancel
                            # the in-progress turn (knight returns to origin).
                            game.cancel_jump_capture()
                            game.play_sound(captured=False)
                            continue
                        # Resolved (capture or decline). The pre-jump-capture
                        # snapshot was only needed for cancel — drop it now.
                        game._pre_jump_capture_snapshot = None
                        # Clear jump capture state and end turn
                        board.clear_forbidden_squares()
                        # v2: if the knight was manipulated (enemy piece), set its
                        # moved_by_queen flag so it cannot make a spatial move next turn
                        if game.jump_capture_piece and game.jump_capture_piece.color != game.next_player:
                            game.jump_capture_piece.moved_by_queen = True
                        jump_captured = clicked in game.jump_capture_targets
                        game.jump_capture_targets = None
                        game.jump_capture_landing = None
                        game.jump_decline_forbidden = False
                        game.jump_capture_piece = None
                        game.jump_capture_origin = None
                        board.update_assassin_squares(game.next_player)
                        board.decrement_boulder_cooldown()
                        # check win condition after jump capture
                        if jump_captured:
                            game.winner = board.check_winner()
                        # tiny endgame rule (unchanged from v0)
                        if board.tiny_endgame_active:
                            board.update_distance_count(captured=jump_captured)
                        if not board.tiny_endgame_active and board.is_tiny_endgame():
                            board.init_tiny_endgame()
                        game.next_turn()

                    elif dragger.dragging:
                        dragger.update_mouse(event.pos)

                        # Translate the mouse release position from screen
                        # space (pixel-derived) to board space (used to
                        # build the Move). Identity when not flipped.
                        screen_released_row = dragger.mouseY // SQSIZE
                        screen_released_col = dragger.mouseX // SQSIZE
                        if 0 <= screen_released_row <= 7 and 0 <= screen_released_col <= 7:
                            released_row, released_col = game.screen_to_board(
                                screen_released_row, screen_released_col
                            )
                        else:
                            released_row, released_col = screen_released_row, screen_released_col

                        if released_row >= 0 and released_row <= 7 and released_col >= 0 and released_col <= 7:
                            # create possible move
                            # Boulder from intersection uses sentinel (-1,-1) as initial
                            if isinstance(dragger.piece, Boulder) and dragger.piece.on_intersection:
                                initial = Square(-1, -1)
                            else:
                                initial = Square(dragger.initial_row, dragger.initial_col)
                            final = Square(released_row, released_col)
                            move = Move(initial, final)

                            # valid move ?
                            if board.valid_move(dragger.piece, move):
                                # normal capture
                                captured = board.squares[released_row][released_col].has_piece()
                                # Snapshot the pre-move state so the player can
                                # cancel the second click if a knight jump-capture
                                # is offered. We capture before board.move() runs
                                # because we don't yet know whether jump-capture
                                # state will be entered.
                                pre_move_snapshot = game._snapshot()
                                # The filtered move list says whether the
                                # Tiny Endgame limit forbids declining a
                                # jump-capture this move offers (#391).
                                listed = next((m for m in dragger.piece.moves
                                               if m == move), None)
                                decline_forbidden = bool(getattr(
                                    listed, 'decline_forbidden', False))
                                jump_targets = board.move(dragger.piece, move)

                                if jump_targets:
                                    # Knight jump capture — enter second click state
                                    game.jump_capture_targets = jump_targets
                                    game.jump_capture_landing = (released_row, released_col)
                                    game.jump_capture_piece = dragger.piece
                                    game.jump_capture_origin = (dragger.initial_row, dragger.initial_col)
                                    game.jump_decline_forbidden = decline_forbidden
                                    # Retain the pre-move snapshot so cancel can
                                    # restore the state if the player aborts.
                                    game._pre_jump_capture_snapshot = pre_move_snapshot
                                    game.play_sound(captured=False)
                                    # show methods (highlights will be drawn by show_jump_capture_targets)
                                    game.show_bg(screen)
                                    game.show_last_move(screen)
                                    game.show_jump_capture_targets(screen)
                                    game.show_coordinates(screen)
                                    game.show_pieces(screen)
                                    dragger.undrag_piece()
                                    continue

                                # Check for pawn promotion
                                if board.check_promotion(dragger.piece, final):
                                    # Record whether this move was a manipulation
                                    # (the moved pawn is an enemy of the current
                                    # player) so the freeze can be applied to the
                                    # promoted piece after the player picks a form.
                                    # Without this, a queen-manipulated pawn that
                                    # promotes would escape the freeze rule — the
                                    # new piece would not inherit moved_by_queen.
                                    was_manipulation = dragger.piece.color != game.next_player
                                    game.promotion_menu = {
                                        'pawn': dragger.piece,
                                        'pawn_color': dragger.piece.color,
                                        'row': released_row,
                                        'col': released_col,
                                        'captured': captured,
                                        'was_manipulation': was_manipulation,
                                    }
                                    # Retain the pre-move snapshot so the
                                    # player can cancel the promotion
                                    # (reverting the pawn's move) — same
                                    # mechanism as jump-capture cancel.
                                    game._pre_promotion_snapshot = pre_move_snapshot
                                    game.play_sound(captured)
                                    game.show_bg(screen)
                                    game.show_last_move(screen)
                                    game.show_coordinates(screen)
                                    game.show_pieces(screen)
                                    game.show_promotion_menu(screen)
                                    dragger.undrag_piece()
                                    continue

                                board.set_true_en_passant(dragger.piece)

                                board.clear_forbidden_squares()

                                # v2: if an enemy piece was moved by manipulation, set its
                                # moved_by_queen flag (the freeze applies to the owner's
                                # immediate next turn). Replaces the v0 forbidden_square logic.
                                #
                                # Use `has_enemy_piece` (broad — engagement check) rather
                                # than `has_capturable_enemy_piece` (narrow — capturability
                                # check, which filters invulnerable pieces). The question
                                # here is "is the piece at this square an enemy of the
                                # current player?", not "can I capture it right now?".
                                # A manipulated knight can gain invulnerability from the
                                # jump (e.g., a pawn-promoted queen-as-knight that jumps
                                # over a piece and lands adjacent to a different enemy);
                                # using has_capturable_enemy_piece would silently skip
                                # the freeze in that case and let the knight move on its
                                # owner's "frozen" turn, escaping the manipulation effect.
                                if board.squares[released_row][released_col].has_enemy_piece(game.next_player):
                                    board.squares[released_row][released_col].piece.moved_by_queen = True

                                # sounds
                                game.play_sound(captured)
                                # show methods
                                game.show_bg(screen)
                                game.show_last_move(screen)
                                game.show_coordinates(screen)
                                game.show_pieces(screen)
                                # update assassin squares
                                board.update_assassin_squares(game.next_player)
                                # decrement boulder cooldown (skip if boulder was the piece moved)
                                board.decrement_boulder_cooldown(moved_piece=dragger.piece)
                                # check win condition
                                if captured:
                                    game.winner = board.check_winner()
                                # tiny endgame rule (unchanged from v0)
                                if board.tiny_endgame_active:
                                    board.update_distance_count(captured=captured)
                                if not board.tiny_endgame_active and board.is_tiny_endgame():
                                    board.init_tiny_endgame()
                                # next turn (Game.next_turn clears moved_by_queen for opponent
                                # and checks the no-legal-moves loss condition)
                                game.next_turn()

                    dragger.undrag_piece()

                # key press — centralised dispatch on Game.handle_keydown.
                # See Game.handle_keydown docstring for the full table.
                # main.py only handles two side-effects:
                #   (a) re-fetch local board/dragger refs after a reset
                #   (b) play the jump-cancel sound when Esc fires that
                #       branch (Game has no audio responsibility)
                elif event.type == pygame.KEYDOWN:
                    play_jump_cancel_sound = (
                        event.key == pygame.K_ESCAPE
                        and (game.jump_capture_targets is not None
                             or game.promotion_menu is not None))
                    result = game.handle_keydown(event.key)
                    if play_jump_cancel_sound:
                        game.play_sound(captured=False)
                    if result.get('reset_happened'):
                        game = self.game
                        board = self.game.board
                        dragger = self.game.dragger

                # quit application
                elif event.type == pygame.QUIT:
                    # A copy made just before closing still reaches the
                    # clipboard: the worker is a daemon thread and would
                    # die with the window (#470).
                    self.game.finish_clipboard(timeout=2.0)
                    pygame.quit()
                    sys.exit()

            pygame.display.update()
            # SLEEP THE REST OF THE FRAME. This releases the
            # interpreter lock, so the search thread runs at full speed
            # while the window is idle -- see `FRAMES_PER_SECOND`.
            clock.tick(self.FRAMES_PER_SECOND)

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Chess variant (v2)')
    parser.add_argument(
        '--ai', choices=['white', 'black'], default=None,
        help="Let an AI play this color (human plays the other). "
             "Omit for human-vs-human.")
    parser.add_argument(
        '--ai-agent', default='random',
        choices=[opt['key'] for opt in Game.PLAYER_OPTIONS
                 if opt['key'] != 'human'],
        help="Which AI. `mcts` is the LGREF MEASUREMENT AGENT -- the one "
             "whose numbers the research reports -- and is the only way "
             "to form an impression of it by playing. `easy`/`medium`/"
             "`hard` are trained network checkpoints; `random` is a "
             "uniform mover and was the old default.")
    parser.add_argument(
        '--ai-simulations', type=int, default=None,
        help="Simulations per move for `--ai-agent mcts`. Default {}; a "
             "ply costs about 2.2s there and 43.8s at the 800 the "
             "measurement runs use.".format(Game.MCTS_UI_SIMULATIONS))
    args = parser.parse_args()
    main = Main(ai_color=args.ai, ai_agent=args.ai_agent,
                ai_simulations=args.ai_simulations)
    main.mainloop()
