"""The m,n,k window, driven the way a person drives it.

WHY THIS FILE EXISTS. A reviewer sent a screenshot with four separate
faults on one screen, and the module already had 22 tests:

  1. the seconds-per-move stepper was drawn THROUGH the "X player"
     heading, because one sat at `y + 144` and the other at `y + 152`
     and nothing in the code related the two numbers;
  2. the window called `set_mode` on every click of `+`, so it jumped
     around under the cursor while the board was still being chosen;
  3. moving a setting twenty steps meant twenty clicks;
  4. there was no undo, and no way to save or load a game, both of
     which the case study's window has had for months.

None of them were reachable from a test, because everything lived
inside one closure whose only entry point ran an event loop forever. So
`play_window` now takes a `probe` callback -- a documented test seam --
and these tests use it to click, scroll, undo and paste.

Headless: SDL dummy drivers, no window, no sound.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..',
                                'src'))

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')

import pygame

import pytest

import lgref.play_mnk as play
from lgref.experiments.mnk import MNK


def drive(check, sides=None, m=4, n=4, k=3):
    """Open the window, run `check(api)` once, close it.

    Training is kept to a second: these tests are about the screen, and
    the learner has its own file.
    """
    brain = play.Brain(rounds=1, games=2, seed=1, use_td_leaf=False,
                       depth=2, train_budget=1.0)
    captured = {}

    def probe(api):
        captured['value'] = check(api)
        return True

    play.play_window(m, n, k, brain, 2,
                     sides or {play.FIRST: 'human', play.SECOND: 'td'},
                     probe=probe)
    return captured.get('value')


# ---- 1. overlapping text -------------------------------------------

def test_nothing_on_the_setup_screen_overlaps_anything_else():
    """THE SCREENSHOT, asked of every board size and both styles.

    `draw_setup` records every rectangle it draws -- controls and text
    alike -- so this can be an assertion rather than an eyeball. The
    rows are laid out from a cursor that each row advances by its own
    height, which is why no row can choose a y that collides with
    another's.
    """
    def check(api):
        state = api['state']
        clashes = []
        for style in play.STYLES:
            state['style'] = style
            for size in (2, 5, 9, 13, 20):
                state['m'] = state['n'] = size
                state['k'] = play.clamp_setting('k', state['k'], size,
                                                size)
                api['draw']()
                clashes += [(style, size) + pair
                            for pair in play.overlaps(state['layout'])]
        return clashes

    assert drive(check) == []


def test_the_layout_check_can_actually_fail():
    """A check that cannot fail is not a check. Two rectangles that
    genuinely overlap must be reported, by name."""
    first = pygame.Rect(0, 0, 50, 50)
    second = pygame.Rect(25, 25, 50, 50)
    apart = pygame.Rect(400, 400, 10, 10)
    found = play.overlaps({'a': first, 'b': second, 'c': apart})
    assert found == [('a', 'b')], found


# ---- 2. the window resizing on every click -------------------------

def test_changing_the_board_never_resizes_the_setup_window():
    """The window used to be opened at the BOARD's size, so every
    click on `+` called `set_mode`. Choosing a 20x20 board meant the
    window growing under the cursor sixteen times."""
    def check(api):
        before = pygame.display.get_surface().get_size()
        sizes = {before}
        for _step in range(16):
            api['bump']('m', 1)
            api['bump']('n', 1)
            api['draw']()
            sizes.add(pygame.display.get_surface().get_size())
        return api['state']['m'], sorted(sizes)

    rows, sizes = drive(check)
    assert rows == 20, rows
    assert sizes == [play.SETUP_SIZE], (
        'the window changed size while the board was being chosen: '
        '{0}'.format(sizes))


def test_the_window_takes_the_boards_shape_only_when_play_starts():
    """The resize is not removed, it is MOVED -- a 20x20 board still
    needs a window shaped for it, just not before Start."""
    def check(api):
        api['state']['m'] = api['state']['n'] = 9
        _cell, _surface, width, height = api['resize']()
        return width, height

    width, height = drive(check)
    assert (width, height) != play.SETUP_SIZE


# ---- 3. clicking + twenty times ------------------------------------

def test_a_setting_can_be_moved_without_one_click_per_step():
    """Hold-to-repeat and scroll both go through `bump`, which is the
    one place a setting changes -- so a test that drives `bump` covers
    the repeat timer and the wheel together."""
    def check(api):
        api['state']['m'] = 2
        for _step in range(30):            # further than the bound
            api['bump']('m', 1)
        return api['state']['m']

    assert drive(check) == play.SETTING_BOUNDS['m'][1]


def test_shrinking_the_board_pulls_the_win_condition_down_with_it():
    """`k` in a row is impossible on a board smaller than `k`, so Start
    would build a game nobody can win."""
    def check(api):
        state = api['state']
        state['m'] = state['n'] = 12
        for _step in range(9):
            api['bump']('k', 1)
        before = state['k']
        for _step in range(10):
            api['bump']('m', -1)
            api['bump']('n', -1)
        return before, state['m'], state['n'], state['k']

    before, rows, cols, condition = drive(check)
    assert before > 3
    assert condition <= max(rows, cols), (before, rows, cols, condition)


def test_the_repeat_delay_is_longer_than_the_repeat_interval():
    """Otherwise a single click registers twice, which is worse than
    the problem the repeat was added to solve."""
    assert play.REPEAT_DELAY_MS > play.REPEAT_EVERY_MS
    assert play.REPEAT_EVERY_MS > 0


# ---- 4. undo / redo and save / load --------------------------------

def test_undo_hands_the_turn_back_to_the_human():
    """ONE PLY IS NOT ENOUGH when an agent is playing: give the turn
    back to the agent and it instantly replays, so the board looks
    unchanged and undo appears broken."""
    def check(api):
        api['rebuild'](log_status=False)
        game = api['game']
        # A human move, then an agent move.
        api['commit'](game[0].get_all_legal_turns()[0])
        api['commit'](game[0].get_all_legal_turns()[0])
        before = len(api['played'])
        api['undo']()
        human_to_move = api['players'][0].get(
            game[0].current_player) is None
        return before, len(api['played']), human_to_move

    before, after, human_to_move = drive(check)
    assert before == 2
    assert after < before, 'undo removed nothing'
    assert human_to_move, (
        'undo left an agent to move, so it will replay immediately')


def test_redo_puts_back_exactly_what_undo_took():
    def check(api):
        api['rebuild'](log_status=False)
        game = api['game']
        for _ply in range(2):
            api['commit'](game[0].get_all_legal_turns()[0])
        snapshot = list(api['played'])
        api['undo']()
        while api['redo']():
            pass
        return snapshot, list(api['played'])

    snapshot, restored = drive(check)
    assert restored == snapshot, (snapshot, restored)


def test_a_new_move_discards_the_redo_branch():
    """What every editor does, and what a player expects."""
    def check(api):
        api['rebuild'](log_status=False)
        game = api['game']
        api['commit'](game[0].get_all_legal_turns()[0])
        api['undo']()
        had = len(api['future'])
        api['commit'](game[0].get_all_legal_turns()[-1])
        return had, len(api['future'])

    had, left = drive(check)
    assert had > 0 and left == 0


def test_restart_clears_the_history_rather_than_leaving_it_dangling():
    def check(api):
        api['rebuild'](log_status=False)
        game = api['game']
        api['commit'](game[0].get_all_legal_turns()[0])
        api['restart']()
        return len(api['history']), len(api['future']), len(api['played'])

    assert drive(check) == (0, 0, 0)


def test_a_saved_game_round_trips_through_its_own_text():
    """The move list is authoritative and the position is for the
    reader -- so a round trip has to reproduce the moves, and the
    position is checked against a replay of them rather than parsed."""
    game, played = play.replay_moves(4, 4, 3, [0, 5, 1, 6, 2])
    text = play.save_text(game, 4, 4, 3, 'go', played)
    loaded = play.load_text(text)
    assert loaded['m'] == 4 and loaded['n'] == 4 and loaded['k'] == 3
    assert loaded['style'] == 'go'
    assert loaded['moves'] == played
    again, replayed = play.replay_moves(loaded['m'], loaded['n'],
                                        loaded['k'], loaded['moves'])
    assert replayed == played
    assert again.cells == game.cells


def test_a_pasted_game_that_does_not_fit_stops_rather_than_raising():
    """Someone edits a line by hand, or pastes half a game. Replaying
    stops at the first illegal move and reports how far it got."""
    _game, played = play.replay_moves(3, 3, 3, [0, 1, 2, 0, 4])
    assert played == [0, 1, 2], played      # 0 is occupied by then

    _game, played = play.replay_moves(3, 3, 3, [99])
    assert played == []


def test_text_that_is_not_a_save_is_refused_quietly():
    for junk in ('', 'hello', None, '=== something else ==='):
        assert play.load_text(junk) is None


def test_a_save_missing_its_board_line_is_refused():
    text = '\n'.join([play.SAVE_HEADER, 'Style: go', 'Moves: 1 2'])
    assert play.load_text(text) is None


def test_the_save_no_longer_draws_the_position():
    """SUPERSEDED ON PURPOSE. v1 wrote the board as dots and marks and
    this test checked it. The drawn board is gone: it cannot be
    replayed, it duplicates the move list, and two sources of truth for
    one thing is how a loader comes to disagree with itself. What
    replaces it is the coordinate move list, checked above."""
    game, played = play.replay_moves(3, 3, 3, [0, 4, 1])
    text = play.save_text(game, 3, 3, 3, 'squares', played)
    assert 'Position:' not in text
    assert '1. 3,1 2,2' in text, text


# ---- the panel ------------------------------------------------------

def test_the_panel_is_tall_enough_for_its_own_buttons_and_legend():
    """The button row grew from two to six and the key legend moved
    below it; a panel sized for the old row clips the new one."""
    def check(api):
        api['rebuild'](log_status=False)
        api['state']['screen'] = 'play'
        api['resize']()
        hits = api['draw']()
        names = [name for name, _rect in hits]
        bottom = max(rect.bottom for _name, rect in hits)
        height = pygame.display.get_surface().get_height()
        return names, bottom, height

    names, bottom, height = drive(check)
    for expected in ('setup', 'restart', 'undo', 'redo', 'copy', 'paste'):
        assert expected in names, (expected, names)
    assert bottom < height, (
        'the button row is drawn past the bottom of the window')


def test_every_panel_button_has_a_key_and_every_key_a_button():
    """A reviewer should not have to guess which of the two works."""
    import inspect

    source = inspect.getsource(play.play_window)
    assert 'R restart' in source, 'the key legend is gone'
    for word in ('S setup', 'R restart', 'step', 'jump', 'C copy',
                 'V paste', 'Q quit'):
        assert word in source, word
    # Every button in the panel row must also have a key, and the
    # letters stay bound even though the legend now shows the arrows.
    for binding in ('pygame.K_r', 'pygame.K_u', 'pygame.K_y',
                    'pygame.K_c', 'pygame.K_v', 'pygame.K_s'):
        assert binding in source, binding


@pytest.mark.parametrize('name', ['copy_text', 'read_text'])
def test_the_clipboard_helper_is_not_the_case_studys(name):
    """Reusing the one in `src/game.py` would make the general m,n,k
    player import the case study's engine module permanently."""
    import inspect

    from lgref import clipboard

    assert hasattr(clipboard, name)
    source = inspect.getsource(clipboard)
    for banned in ('game', 'board', 'piece', 'chess'):
        assert 'import ' + banned not in source, banned


def test_the_clipboard_falls_through_to_the_next_route():
    """Each layer fails in a different environment, so a failure in one
    must not stop the chain -- the case study's first version had no CLI
    layer and reported "clipboard unavailable" on a Mac that ships
    pbcopy."""
    from lgref import clipboard

    calls = []

    def boom(_text):
        calls.append('pyperclip')
        raise RuntimeError('not installed')

    def ok(_text, platform=None):
        calls.append('cli')
        return True

    original = (clipboard._via_pyperclip_copy, clipboard._via_cli_copy)
    clipboard._via_pyperclip_copy, clipboard._via_cli_copy = boom, ok
    try:
        assert clipboard.copy_text('hello') is True
    finally:
        (clipboard._via_pyperclip_copy,
         clipboard._via_cli_copy) = original
    assert calls == ['pyperclip', 'cli'], calls


def test_the_arrow_keys_step_and_the_jump_keys_reach_the_ends():
    """ARROWS ALONGSIDE THE LETTERS, and Home/End (or Up/Down) to the
    ends. A reviewer asked for the arrows; the jump keys are the
    recommendation that came with them -- Home and End are what every
    editor and media player uses, and Up/Down are the alias for a laptop
    where Home is an fn-chord."""
    import inspect

    source = inspect.getsource(play.play_window)
    for binding in ('pygame.K_LEFT', 'pygame.K_RIGHT', 'pygame.K_HOME',
                    'pygame.K_END', 'pygame.K_UP', 'pygame.K_DOWN'):
        assert binding in source, binding

    def check(api):
        api['rebuild'](log_status=False)
        game = api['game']
        for _ply in range(4):
            turns = game[0].get_all_legal_turns()
            if not turns:
                break
            api['commit'](turns[0])
        played = len(api['played'])
        # Jump to the start: every move comes off.
        for _ in range(100):
            if not api['undo']():
                break
        at_start = len(api['played'])
        # Jump to the end: every move goes back.
        for _ in range(100):
            if not api['redo']():
                break
        return played, at_start, len(api['played'])

    played, at_start, at_end = drive(check)
    assert played > 0
    assert at_start == 0, (
        'jumping to the start left {0} moves played'.format(at_start))
    assert at_end == played, (at_end, played)


def test_jumping_stops_rather_than_spinning():
    """A step that stops making progress must end the jump. Trusting it
    to report exhaustion is how a window hangs."""
    import inspect

    source = inspect.getsource(play.play_window)
    assert 'def jump(' in source
    body = source[source.index('def jump('):]
    assert 'limit' in body[:400], 'the jump is unbounded'


def test_the_board_grows_with_the_window():
    """A 19x19 board at a fixed 620-pixel box gives 32-pixel cells,
    which is hard to see and harder to click. The cell size is derived
    from the room available, so dragging the window bigger -- or going
    full screen -- makes the board bigger."""
    def check(api):
        state = api['state']
        state['m'] = state['n'] = 19
        state['screen'] = 'play'
        small = api['resize']()[0]
        state['box'] = 1400
        large = api['resize']()[0]
        return small, large

    small, large = drive(check)
    assert large > small, (
        'the cell size did not grow with the room available: '
        '{0} -> {1}'.format(small, large))


def test_the_window_is_resizable_and_full_screen_is_bound():
    import inspect

    source = inspect.getsource(play.play_window)
    assert 'pygame.RESIZABLE' in source, (
        'the window cannot be dragged bigger')
    assert 'pygame.VIDEORESIZE' in source, (
        'a resize is not handled, so the board would not grow')
    assert 'pygame.K_F11' in source, 'full screen is not bound'
    assert 'FULLSCREEN' in source


def test_a_tiny_window_still_leaves_a_usable_cell():
    """Shrinking must not produce a zero-pixel cell, which would divide
    by zero in the click mapping."""
    def check(api):
        state = api['state']
        state['m'] = state['n'] = 20
        state['screen'] = 'play'
        state['box'] = 10
        return api['resize']()[0]

    assert drive(check) >= 12


def test_the_save_uses_coordinates_and_names_who_was_playing():
    """A DRAWN BOARD IS PLEASANT AND USELESS. The first format wrote the
    position as a block of dots and marks: it cannot be replayed, it
    duplicates what the moves already say, and two sources of truth for
    one thing is how a loader comes to disagree with itself. The case
    study's save made the other choice and this one now matches it."""
    game, played = play.replay_moves(19, 19, 5, [180, 160, 181])
    text = play.save_text(game, 19, 19, 5, 'go', played,
                          {play.FIRST: 'human', play.SECOND: 'td'})
    assert play.SAVE_HEADER_V5 in text
    # NUMERIC, ROW first, 1-based, row counted from the bottom -- which
    # puts the centre of 19x19 at `10,10`. The letter-number form it
    # replaces called the same cell `j10`.
    assert '1. 10,10 11,9' in text, text
    assert 'Mode: human_vs_td' in text
    assert 'Board: 19x19 k=5' in text
    # THE CONVENTION IS STATED IN THE FILE. `10,10` is ambiguous on a
    # non-square board unless the save says which number is which.
    assert 'Coordinates:' in text
    for word in ('column', 'row', 'bottom'):
        assert word in text.split('Coordinates:')[1].splitlines()[0]
    # No drawn board.
    assert 'Position:' not in text
    assert '...' not in text


def test_the_save_records_the_settings_that_produced_the_game():
    """A SAVE THAT NAMES THE BOARD BUT NOT THE DEPTH DESCRIBES A
    POSITION, NOT A GAME. The same moves at depth 2 and at depth 6 are
    two different agents playing, and a reviewer reporting "it
    blundered here" needs the file to say which one blundered."""
    game, played = play.replay_moves(5, 5, 4, [12, 6, 18])
    text = play.save_text(
        game, 5, 5, 4, 'squares', played,
        {play.FIRST: 'human', play.SECOND: 'td'},
        {'depth': 4,
         'training': 'rounds=6 games=60 seed=17 td_leaf=no budget=20s'})
    assert 'Depth: 4' in text
    assert 'seed=17' in text
    # NO `SecondsPerMove` ANY MORE. The per-move clock is gone from the
    # searcher, so writing it would record a setting that nothing reads.
    assert 'SecondsPerMove' not in text
    back = play.load_text(text)
    assert back['depth'] == 4
    assert 'seed=17' in back['training']

    # BUT AN OLDER FILE MUST STILL LOAD. Saves written before the clock
    # was removed carry the line, and a reviewer's saved game from last
    # week is not allowed to stop opening.
    older = text.replace('Depth: 4', 'Depth: 4\nSecondsPerMove: 5')
    recovered = play.load_text(older)
    assert recovered is not None, 'an older save no longer loads'
    assert recovered['depth'] == 4
    assert recovered['moves'] == back['moves']
    assert recovered.get('budget') == 5, (
        'the field is still parsed, so an old file round-trips; it is '
        'simply no longer applied')

    # AND A SAVE WITHOUT THE SETTINGS LEAVES THEM ABSENT rather than
    # inventing defaults.
    plain = play.load_text(play.save_text(game, 5, 5, 4, 'squares', played))
    assert 'depth' not in plain and 'budget' not in plain


def test_a_version_two_save_still_loads_with_its_letters():
    """A reviewer pasted a v2 game into this session. The letters have
    to keep working, and have to mean the same cells."""
    v2 = '\n'.join([
        play.SAVE_HEADER_V2, 'Board: 5x5 k=4', 'Style: squares',
        'Mode: human_vs_td', 'CurrentTurn: 3', '',
        play.SAVE_BEGIN, '1. c3 b4', '2. d2', play.SAVE_END])
    loaded = play.load_text(v2)
    assert loaded is not None
    assert loaded['moves'] == [12, 6, 18]
    assert loaded['m'] == 5 and loaded['n'] == 5 and loaded['k'] == 4


def test_coordinates_round_trip_through_their_own_names():
    for m, n in ((19, 19), (7, 11), (3, 3)):
        for cell in range(m * n):
            name = play.cell_name(cell, m, n)
            assert play.cell_from_name(name, m, n) == cell, (name, cell)
    assert play.cell_from_name('z1', 3, 3) is None
    assert play.cell_from_name('a99', 3, 3) is None
    assert play.cell_from_name('', 3, 3) is None
    # OFF THE BOARD IN EITHER NUMBER, and nonsense in either position.
    assert play.cell_from_name('4,1', 3, 3) is None
    assert play.cell_from_name('1,4', 3, 3) is None
    assert play.cell_from_name('0,1', 3, 3) is None
    assert play.cell_from_name('x,1', 3, 3) is None
    assert play.cell_from_name('1,x', 3, 3) is None
    # The letter form still names the same cells it did.
    for m, n in ((19, 19), (7, 11)):
        for cell in range(m * n):
            row, col = divmod(cell, n)
            if col < 26:
                legacy = '{0}{1}'.format(chr(ord('a') + col), m - row)
                assert play.cell_from_name(legacy, m, n) == cell


def test_a_version_one_save_still_loads():
    """A reviewer has v1 saves. Breaking them to tidy the format would
    be a worse trade than reading two."""
    old = '\n'.join([play.SAVE_HEADER, 'Board: 5x5 k=4', 'Style: go',
                     'Moves: 12 6 13', 'Position:', '.....'])
    loaded = play.load_text(old)
    assert loaded is not None
    assert loaded['moves'] == [12, 6, 13]
    assert loaded['m'] == 5 and loaded['k'] == 4


def test_a_version_two_save_round_trips():
    game, played = play.replay_moves(9, 9, 5, [40, 30, 41, 31])
    text = play.save_text(game, 9, 9, 5, 'squares', played,
                          {play.FIRST: 'td', play.SECOND: 'human'})
    loaded = play.load_text(text)
    assert loaded['moves'] == played
    assert loaded['m'] == 9 and loaded['n'] == 9 and loaded['k'] == 5
    assert loaded['style'] == 'squares'
    assert loaded['sides'][play.FIRST] == 'td'


def test_undo_works_on_a_loaded_game():
    """LOADING USED TO JUMP TO THE FINAL POSITION WITH AN EMPTY
    HISTORY, so undo did nothing on a loaded game -- which is exactly
    when a reviewer wants to step back through it. The moves are
    replayed one at a time so the history exists."""
    from lgref import clipboard

    game, played = play.replay_moves(5, 5, 4, [12, 6, 13, 7])
    text = play.save_text(game, 5, 5, 4, 'squares', played,
                          {play.FIRST: 'human', play.SECOND: 'td'})

    def check(api):
        # The window reads on the clipboard worker (#470), through
        # `read_system`.
        original = clipboard.read_system
        clipboard.read_system = lambda: text
        try:
            api['rebuild'](log_status=False)
            assert api['paste_now']() is True
            loaded = len(api['played'])
            depth = len(api['history'])
            steps = 0
            while api['undo']():
                steps += 1
            return loaded, depth, steps, len(api['played'])
        finally:
            clipboard.read_system = original

    loaded, depth, steps, left = drive(check, m=5, n=5, k=4)
    assert loaded == 4, loaded
    assert depth == 4, (
        'the history is empty after loading, so undo does nothing')
    assert steps > 0 and left == 0, (steps, left)


def test_a_game_can_be_loaded_from_the_setup_screen():
    """A saved game names its own board, so loading had to wait until a
    board was chosen and Start pressed -- which meant choosing the board
    twice."""
    import inspect

    def check(api):
        return 'load' in api['hits'], 'load' in api

    has_button, has_action = drive(check)
    assert has_button, 'no Load control on the setup card'
    assert has_action
    source = inspect.getsource(play.play_window)
    assert 'def load_into' in source
    assert 'pygame.K_v' in source


# ---- the reviewer's second list -------------------------------------

def test_restart_and_setup_ask_before_discarding_a_game():
    """BOTH THROW THE GAME AWAY and both sat one click from Undo on a
    row of six identical buttons. Undo cannot recover from them: the
    move list is gone, not stepped back.

    The first click arms, the second acts. Arming is also VISIBLE on
    the button -- a confirmation that lives only in the message line
    is one a reviewer answers by clicking the same place twice without
    reading it.
    """
    def check(api):
        api['rebuild'](log_status=False)
        api['state']['screen'] = 'play'
        api['resize']()
        api['commit'](0)
        api['commit'](1)
        before = list(api['played'])

        first = api['guard']('restart', api['restart'])
        armed = api['state']['confirm']
        still_there = list(api['played'])
        labels_while_armed = [
            name for name, _rect in api['draw']()]
        second = api['guard']('restart', api['restart'])
        after = list(api['played'])
        return (first, armed, still_there, before, after,
                api['state']['confirm'], labels_while_armed)

    (first, armed, still_there, before, after, cleared,
     labels) = drive(check)
    assert first is None, 'the first click acted instead of asking'
    assert armed == 'restart'
    assert still_there == before, 'the game was discarded by the ask'
    assert after == [], 'the second click did not restart'
    assert cleared is None, 'the confirmation stayed armed afterwards'
    assert 'restart' in labels


def test_the_ask_is_skipped_when_there_is_nothing_to_lose():
    """An empty board is nothing to protect, and a confirmation that
    fires when nothing is at stake teaches the reviewer to click
    through it."""
    def check(api):
        api['rebuild'](log_status=False)
        api['state']['screen'] = 'play'
        api['resize']()
        empty = api['needs_confirm']()
        straight_through = api['guard']('restart', lambda: 'acted')
        api['commit'](0)
        mid_game = api['needs_confirm']()
        return empty, straight_through, mid_game

    empty, straight_through, mid_game = drive(check)
    assert empty is False
    assert straight_through == 'acted', 'it asked about an empty board'
    assert mid_game is True


def test_arming_one_button_disarms_the_other():
    """A mis-click on the neighbour cancels rather than confirming --
    the two sit next to each other and both discard the game."""
    def check(api):
        api['rebuild'](log_status=False)
        api['state']['screen'] = 'play'
        api['resize']()
        api['commit'](0)
        api['guard']('restart', api['restart'])
        api['guard']('setup', lambda: 'went to setup')
        return api['state']['confirm'], list(api['played'])

    confirm, played = drive(check)
    assert confirm == 'setup', 'the second button did not take the ask'
    assert played == [0], 'the game was discarded without confirmation'


def test_a_move_answers_a_pending_ask_with_no():
    def check(api):
        api['rebuild'](log_status=False)
        api['state']['screen'] = 'play'
        api['resize']()
        api['commit'](0)
        api['guard']('restart', api['restart'])
        api['state']['confirm'] = None  # what a board click does
        return api['guard']('restart', api['restart'])

    assert drive(check) is None, (
        'a move left the restart armed, so the next click would wipe '
        'the game')


def test_the_transient_message_does_not_sit_on_the_move_text():
    """COPYING A GAME REPLACED "O played 10,10 (optimal)" with "copied
    the game to the clipboard" -- the one line a reviewer was reading,
    overwritten by an acknowledgement they already had.

    Two slots, and the acknowledgement is BELOW the button row.
    """
    def check(api):
        api['rebuild'](log_status=False)
        api['state']['screen'] = 'play'
        api['resize']()
        api['state']['note'] = 'O played 10,10  (optimal)'
        api['copy_game']()
        hits = api['draw']()
        buttons = max(rect.bottom for _name, rect in hits)
        return (api['state']['note'], api['state'].get('flash'), buttons,
                pygame.display.get_surface().get_height())

    note, flash, buttons, height = drive(check)
    assert note == 'O played 10,10  (optimal)', (
        'the acknowledgement overwrote the move text')
    assert flash, 'nothing acknowledged the copy'
    assert buttons < height


def test_the_message_line_and_the_legend_fit_under_the_buttons():
    """The panel grew by a line; a panel sized for the old one clips
    whichever of the two is last."""
    import inspect

    source = inspect.getsource(play.play_window)
    panel = int(source.split('PANEL = ')[1].split('\n')[0])
    # The two lines are drawn at top+120 and top+142; the legend's own
    # glyphs are 12px, so the panel must clear 142 + 12.
    assert "top + 120" in source, 'the message line moved'
    assert "top + 142" in source, 'the legend moved'
    assert panel >= 142 + 14 + 4, (
        'the panel is {0}px and the legend is drawn at 142'.format(panel))


def test_the_board_is_labelled_with_the_coordinates_the_save_uses():
    """A coordinate in the save is only useful if the board shows the
    same numbers. Drawn INSIDE the playing area, because a margin would
    move every cell -- and every cell's position is also its hit-test.
    """
    def check(api):
        api['rebuild'](log_status=False)
        api['state']['screen'] = 'play'
        cell, _surface, _w, _h = api['resize']()
        api['draw']()
        # The top-left cell is index 0 and must still be AT the origin.
        return cell

    cell = drive(check, m=5, n=5, k=4)
    assert cell >= 20, 'the test board is too small to label'

    import inspect
    source = inspect.getsource(play.play_window)
    assert 'draw_coordinates' in source
    # Column numbers are 1-based and rows count from the bottom, which
    # is what `cell_name` says; the labels must not invent their own.
    assert 'str(rows - row)' in source, 'the row labels do not count from the bottom'
    assert 'str(col + 1)' in source, 'the column labels are not 1-based'


def test_full_screen_sets_the_mode_once_and_ignores_the_resize_it_causes():
    """THE FLICKER. `set_mode` makes the driver report a resize; the
    resize recomputed the board and called `set_mode` again. That cycle
    ran until it happened to settle on entering full screen, and ran
    again every time the window was MOVED -- a move reports a resize
    too, even though nothing resized.
    """
    def check(api):
        api['rebuild'](log_status=False)
        api['state']['screen'] = 'play'
        api['resize']()
        calls = []
        real = pygame.display.set_mode

        def counted(size, flags=0, *rest):
            calls.append((size, flags))
            return real(size, flags, *rest)

        pygame.display.set_mode = counted
        try:
            api['state']['fullscreen'] = True
            api['resize']()
            entered = len(calls)
            # The driver now reports the resize its own mode change
            # caused, twice, as a window manager does.
            api['fit_to']((1280, 800))
            api['fit_to']((1280, 800))
            after_resizes = len(calls)
            # And a WINDOWED move: same size, reported again.
            api['state']['fullscreen'] = False
            api['state']['mode'] = None
            api['resize']()
            back = len(calls)
            api['fit_to'](pygame.display.get_surface().get_size())
            api['fit_to'](pygame.display.get_surface().get_size())
            moved = len(calls)
        finally:
            pygame.display.set_mode = real
        return entered, after_resizes, back, moved

    entered, after_resizes, back, moved = drive(check)
    assert entered == 1, 'entering full screen set the mode {0} times'.format(
        entered)
    assert after_resizes == entered, (
        'the resize that full screen caused set the mode again -- that '
        'is the flicker')
    assert back == entered + 1, 'leaving full screen did not restore the window'
    assert moved == back, (
        'a resize event reporting the SAME size set the mode again, which '
        'is the flicker on a window move')


def test_loading_a_game_restores_the_settings_it_was_played_with():
    """The depth comes back with the moves. The TRAINING parameters do
    not: applying them would let a pasted file start a three-minute
    retrain with nothing asking first.

    There is no per-move clock to restore any more -- it used to be
    restored alongside the depth, because the same moves at depth 2 and
    depth 6 are two different agents, and under a clock the depth was
    whatever fitted.
    """
    game, played = play.replay_moves(4, 4, 3, [5, 6])
    text = play.save_text(
        game, 4, 4, 3, 'squares', played,
        {play.FIRST: 'human', play.SECOND: 'td'},
        {'depth': 5,
         'training': 'rounds=99 games=999 seed=4242 td_leaf=yes budget=9s'})

    def check(api):
        api['rebuild'](log_status=False)
        api['state']['screen'] = 'play'
        api['resize']()
        api['state']['depth'] = 2
        play.clipboard.copy_text(text)
        if not api['paste_now']():
            return None
        return (api['state']['depth'], 'budget' in api['state'],
                api['state'].get('flash', ''), list(api['played']))

    got = drive(check)
    if got is None:
        pytest.skip('no clipboard in this environment')
    depth, has_clock, flash, moves = got
    assert depth == 5, 'the depth was not restored'
    assert has_clock is False, (
        'the window still carries a per-move clock in its state')
    assert moves == [5, 6]
    assert '4242' in flash, (
        'the save was trained with different parameters and the window '
        'did not say so: {0!r}'.format(flash))


def test_the_window_has_no_per_move_clock_at_all():
    """This used to assert that a budget of ZERO removed the clock,
    because zero seconds passed through as a number would have stopped
    the search before its first iteration.

    The clock is now gone from the searcher outright, so there is no
    setting, no state, and no sentinel value to get wrong. The panel
    says one depth because there is one depth.
    """
    import inspect

    source = inspect.getsource(play.play_window)
    assert "state['budget']" not in source, (
        'the window still carries a per-move clock')
    assert 'budget' not in play.SETTING_BOUNDS
    assert "'no time limit'" not in source, (
        'the panel still talks about a clock that does not exist')
    assert 'depth {3}' in source or 'depth {0}' in source, (
        'the panel no longer reports the depth it is playing at')


def test_the_key_legend_uses_characters_the_font_can_draw():
    """The legend named the step keys with the arrow characters, and
    they came out as empty boxes: the system font this falls back to
    has no glyph for them. A legend that names a key with a character
    the reader cannot see is worse than no legend, and nothing in a
    layout test could catch it -- the box has the same metrics as a
    letter.

    Checked as a rule rather than an instance: the panel's text is
    ASCII.
    """
    import inspect

    source = inspect.getsource(play.play_window)
    legend = source.split("'S setup", 1)[1].split('PALETTE', 1)[0]
    for char in legend:
        assert ord(char) < 128, (
            'the key legend uses {0!r}, which the fallback font may '
            'have no glyph for'.format(char))


def test_redo_steps_back_over_exactly_what_undo_stepped_over():
    """UNDO AND REDO MUST BE INVERSES. Undo steps back past the agent's
    reply so the turn returns to the person -- two plies. Redo stepped
    forward exactly one, so undo-then-redo did not return the board to
    where it started: it sat one ply along, with the agent to move, in
    a position the person had never been handed.
    """
    def check(api):
        api['state']['sides'] = {play.FIRST: 'human', play.SECOND: 'td'}
        api['rebuild'](log_status=False)
        api['state']['screen'] = 'play'
        api['resize']()
        for move in (0, 1, 2, 3):
            api['commit'](move)
        before = (list(api['played']), api['game'][0].current_player)

        api['undo']()
        after_undo = (list(api['played']), api['game'][0].current_player)
        api['redo']()
        after_redo = (list(api['played']), api['game'][0].current_player)
        return before, after_undo, after_redo

    before, after_undo, after_redo = drive(
        check, sides={play.FIRST: 'human', play.SECOND: 'td'})
    assert len(after_undo[0]) == len(before[0]) - 2, (
        'undo no longer steps back two plies: {0}'.format(after_undo[0]))
    assert after_redo == before, (
        'redo did not undo the undo.\n  started:    {0}\n  after undo: '
        '{1}\n  after redo: {2}'.format(before, after_undo, after_redo))


def test_undo_and_redo_land_on_a_human_turn_both_ways():
    """The reason undo steps two: handing the turn back to the agent
    means it instantly replays and the board looks unchanged. Redo has
    to respect the same rule or it hands the person a position where it
    is not their move."""
    def check(api):
        api['state']['sides'] = {play.FIRST: 'human', play.SECOND: 'td'}
        api['rebuild'](log_status=False)
        api['state']['screen'] = 'play'
        api['resize']()
        for move in (0, 1, 2, 3, 4, 5):
            api['commit'](move)
        seen = []
        for _ in range(2):
            api['undo']()
            seen.append(('undo', api['game'][0].current_player))
        for _ in range(2):
            api['redo']()
            seen.append(('redo', api['game'][0].current_player))
        return seen, api['players'][0]

    seen, players = drive(check,
                          sides={play.FIRST: 'human', play.SECOND: 'td'})
    for what, mover in seen:
        assert players.get(mover) is None, (
            '{0} left the agent to move ({1})'.format(what, mover))


def test_with_no_human_each_step_is_one_ply_both_ways():
    """In computer-vs-computer there is nobody to hand the turn to, so
    undo takes one ply off and the clock stops. Redo must match: one
    ply forward, not two."""
    def check(api):
        api['state']['sides'] = {play.FIRST: 'td', play.SECOND: 'td'}
        api['rebuild'](log_status=False)
        api['state']['screen'] = 'play'
        api['resize']()
        for move in (0, 1, 2, 3):
            api['commit'](move)
        depth = len(api['played'])
        api['undo']()
        after_undo = len(api['played'])
        api['redo']()
        after_redo = len(api['played'])
        return depth, after_undo, after_redo

    depth, after_undo, after_redo = drive(
        check, sides={play.FIRST: 'td', play.SECOND: 'td'})
    assert after_undo == depth - 1, 'undo took more than one ply'
    assert after_redo == depth, 'redo did not match undo'


def test_redo_still_stops_at_the_end_of_the_future():
    def check(api):
        api['state']['sides'] = {play.FIRST: 'human', play.SECOND: 'td'}
        api['rebuild'](log_status=False)
        api['state']['screen'] = 'play'
        api['resize']()
        for move in (0, 1, 2, 3):
            api['commit'](move)
        api['undo']()
        api['redo']()
        return api['redo'](), list(api['played'])

    again, played_now = drive(check,
                              sides={play.FIRST: 'human', play.SECOND: 'td'})
    assert again is False, 'redo claimed progress with nothing ahead'
    assert played_now == [0, 1, 2, 3]


def test_the_coordinate_order_comes_from_the_version_not_the_numbers():
    """v3 wrote the pair column-first; v4 writes it row-first, to agree
    with the board line in the same file.

    ON A SQUARE BOARD THE TWO READINGS ARE INDISTINGUISHABLE, which is
    why this is checked on a 19x13: there, 234 of the 247 cells are
    named differently by the two orders, so a save that did not record
    which it meant would replay silently wrong.
    """
    m, n = 19, 13
    for cell in range(0, m * n, 7):
        row_first = play.cell_name(cell, m, n)
        row, col = row_first.split(',')
        column_first = '{0},{1}'.format(col, row)
        assert play.cell_from_name(row_first, m, n) == cell
        assert play.cell_from_name(column_first, m, n,
                                   column_first=True) == cell

    disagree = sum(
        1 for cell in range(m * n)
        if play.cell_from_name(play.cell_name(cell, m, n), m, n,
                               column_first=True) != cell)
    assert disagree > 200, (
        'the two orders barely differ on this board, so it proves '
        'nothing: {0} of {1}'.format(disagree, m * n))


def test_a_version_three_save_still_replays_to_the_same_cells():
    """A reviewer may have saved games in the hours v3 existed. Those
    files say `(v3)` and must keep meaning what they meant."""
    cells = [180, 160, 42]
    m, n = 19, 13
    spelled = []
    for cell in cells:
        row, col = play.cell_name(cell, m, n).split(',')
        spelled.append('{0},{1}'.format(col, row))      # v3 order
    v3 = '\n'.join([
        play.SAVE_HEADER_V3, 'Board: 19x13 k=5', 'Style: go',
        'Mode: human_vs_td', 'CurrentTurn: 3', '', play.SAVE_BEGIN,
        '1. {0} {1}'.format(spelled[0], spelled[1]),
        '2. {0}'.format(spelled[2]), play.SAVE_END])
    assert play.load_text(v3)['moves'] == cells

    # And the same game written today, in the other order, is the same
    # game.
    v4 = v3.replace('(v3)', '(v4)')
    for old, new in zip(spelled, (play.cell_name(c, m, n) for c in cells)):
        v4 = v4.replace(old, new)
    assert play.load_text(v4)['moves'] == cells


def test_the_save_states_the_order_it_used():
    """A coordinate without its convention is a guess, and the guess is
    only wrong on boards where it matters."""
    game, played_moves = play.replay_moves(19, 13, 5, [180, 160])
    text = play.save_text(game, 19, 13, 5, 'go', played_moves)
    line = text.split('Coordinates:')[1].splitlines()[0]
    assert 'row,column' in line, line
    assert 'rows x columns' in line, (
        'the note does not tie the order to the board line, which is '
        'the reason for it')


def test_the_save_carries_the_whole_timeline_not_just_the_part_applied():
    """THE CASE STUDY'S SAVE HAS ALWAYS DONE THIS -- its header carries
    `Timeline` beside `CurrentTurn`, and loading replays the lot and
    stops where the cursor was. This one wrote the applied moves alone,
    so a game saved after pressing undo lost everything ahead of the
    cursor: you could not step forward through a game you had just
    stepped back through, and nothing said so.
    """
    game, _played = play.replay_moves(5, 5, 4, [12, 6, 18])
    text = play.save_text(game, 5, 5, 4, 'squares', [12, 6, 18],
                          future=[24, 0])
    assert 'CurrentTurn: 3' in text
    assert 'Timeline: 5' in text
    loaded = play.load_text(text)
    # The redo stack is kept with the NEXT move on top, so the written
    # order is it reversed.
    assert loaded['moves'] == [12, 6, 18, 0, 24]
    assert loaded['current'] == 3


def test_the_save_records_the_outcome_including_a_draw():
    """A draw is a real result here -- a full board with no line -- and
    the case study has no way to say it, so a finished game would have
    looked unfinished."""
    won, moves = play.replay_moves(3, 3, 3, [0, 3, 1, 4, 2])
    assert won.is_game_over() and won.winner
    text = play.save_text(won, 3, 3, 3, 'squares', moves)
    assert 'Winner: {0}'.format(won.winner) in text
    assert play.load_text(text)['winner'] == won.winner

    drawn, moves = play.replay_moves(3, 3, 3,
                                     [0, 1, 2, 4, 3, 5, 7, 6, 8])
    assert drawn.is_game_over() and drawn.winner is None
    text = play.save_text(drawn, 3, 3, 3, 'squares', moves)
    assert 'Winner: draw' in text
    assert play.load_text(text)['winner'] == 'draw'

    # An unfinished game says nothing rather than guessing.
    playing, moves = play.replay_moves(5, 5, 4, [12, 6])
    assert 'Winner:' not in play.save_text(playing, 5, 5, 4, 'squares',
                                           moves)


def test_loading_puts_the_cursor_back_and_leaves_the_rest_redoable():
    """The point of carrying the timeline: step back, save, load, and
    step forward again through the same game."""
    game, _p = play.replay_moves(4, 4, 3, [0, 1, 2])
    text = play.save_text(game, 4, 4, 3, 'squares', [0, 1, 2],
                          {play.FIRST: 'human', play.SECOND: 'human'},
                          future=[5, 4])

    def check(api):
        api['state']['sides'] = {play.FIRST: 'human',
                                 play.SECOND: 'human'}
        api['rebuild'](log_status=False)
        api['state']['screen'] = 'play'
        api['resize']()
        play.clipboard.copy_text(text)
        if not api['paste_now']():
            return None
        before = list(api['played'])
        # Read the message BEFORE stepping: redo replaces it.
        flash = api['state'].get('flash', '')
        stepped = []
        while api['redo']():
            stepped.append(list(api['played']))
        return before, stepped, flash

    got = drive(check, sides={play.FIRST: 'human', play.SECOND: 'human'})
    if got is None:
        pytest.skip('no clipboard in this environment')
    before, stepped, flash = got
    assert before == [0, 1, 2], before
    assert stepped and stepped[-1] == [0, 1, 2, 4, 5], stepped
    assert 'ahead' in flash, flash


def test_a_version_four_save_still_loads_at_its_end():
    """v4 wrote only the applied moves and set `CurrentTurn` to all of
    them, so reading it with the v5 rule lands in the same place."""
    v4 = '\n'.join([
        play.SAVE_HEADER_V4, 'Board: 5x5 k=4', 'Style: squares',
        'Mode: human_vs_td', 'CurrentTurn: 3', '', play.SAVE_BEGIN,
        '1. 3,3 2,2', '2. 4,4', play.SAVE_END])
    loaded = play.load_text(v4)
    assert loaded is not None
    assert loaded['current'] == len(loaded['moves']) == 3


def test_the_steppers_jump_to_either_end_in_one_click():
    """HOLDING `+` FROM 2 TO 20 is eighteen repeats and about two
    seconds of waiting, and a reviewer who wanted a 19x19 board had to
    do it three times."""
    def check(api):
        state = api['state']
        hits = api['draw']()
        results = {}
        for name in ('m', 'n', 'k', 'depth'):
            _minus, _plus, _box, lowest, highest = hits[name]
            pygame.event.post(pygame.event.Event(
                pygame.MOUSEBUTTONDOWN, {'pos': highest.center,
                                         'button': 1}))
            results[name] = (lowest, highest)
        return results, state

    # Driven through the action rather than the event queue, because
    # the queue is the window's and this is about the mapping.
    def act(api):
        state = api['state']
        hits = api['draw']()
        before = dict((name, state[name])
                      for name in ('m', 'n', 'k', 'depth'))
        seen = {}
        for name in ('m', 'n', 'k', 'depth'):
            low, high = play.SETTING_BOUNDS[name]
            api['jump'](name, to_max=True)
            at_top = state[name]
            api['jump'](name, to_max=False)
            at_bottom = state[name]
            seen[name] = (at_bottom, at_top, low, high)
        return before, seen, hits

    before, seen, hits = drive(act)
    for name, (at_bottom, at_top, low, high) in seen.items():
        assert at_bottom == low, (name, at_bottom, low)
        if name != 'k':
            assert at_top == high, (name, at_top, high)
    # Every stepper has both buttons, and they are hit-testable.
    for name in ('m', 'n', 'k', 'depth'):
        parts = hits[name]
        assert len(parts) == 5, (name, len(parts))
        assert parts[3].width > 0 and parts[4].width > 0


def test_jumping_k_to_the_top_still_respects_the_board():
    """A 20-in-a-row condition on a 3x3 is a game nobody can win, so
    the same clamp `bump` applies has to apply here."""
    def check(api):
        api['state']['m'] = 3
        api['state']['n'] = 3
        api['jump']('k', to_max=True)
        return api['state']['k']

    assert drive(check) == 3


def test_the_jump_buttons_do_not_also_count_as_a_step():
    """They sit beside `+` and `-`; a click that both jumped and
    stepped would land one short of the limit."""
    def check(api):
        api['jump']('m', to_max=True)
        return api['state']['m']

    assert drive(check) == play.SETTING_BOUNDS['m'][1]


def test_the_setup_card_still_has_room_for_everything():
    """The row grew by two buttons, so the style column moved right.
    The overlap check is the standing guard, but this pins the thing
    that made it necessary."""
    def check(api):
        api['draw']()
        return dict(api['state']['layout'])

    layout = drive(check)
    assert play.overlaps(layout) == [], play.overlaps(layout)
    # NO 'sec/move' ROW. The per-move clock is gone from the searcher,
    # so a stepper for it would set a number nothing reads.
    for caption in ('rows', 'columns', 'in a row', 'depth'):
        assert 'min:' + caption in layout, caption
        assert 'max:' + caption in layout, caption


def test_the_agent_breaks_ties_toward_the_centre_on_an_empty_board():
    """THE REVIEWER'S COMPLAINT, as a test: "starts off away from the
    center". Measured on 13x13 k=5 across four training seeds, the
    plain agent's opening placement was 15.5% against a random
    player's 50% -- markedly WORSE than random, because the line count
    saturates and the move taken was whichever the generator listed
    first.
    """
    from lgref.experiments.mnk import MNK

    prior = play.opening_prior(9, 9, 5, trials=250, seed=5)
    game = MNK(m=9, n=9, k=5)
    rank = play.tie_breaker(game, prior)
    middle = rank(4 * 9 + 4)        # the centre cell
    corner = rank(0)
    assert middle > corner, (middle, corner)


def test_the_tie_break_prefers_an_active_move_over_a_better_square():
    """THE ORDER OF THE TWO LEVELS. Ranking by the square alone cost
    0.8 points of midgame tempo, down on all four training seeds.
    Preferring a move that makes or removes a threat removes the way
    that loss happens."""
    from lgref.experiments.mnk import MNK

    game = MNK(m=9, n=9, k=5)
    # X three in a row on the top edge: completing it wins, and the
    # top edge is a poor square by the prior.
    for cell in (0, 20, 1, 21, 2, 22):
        game.execute_turn(cell)
    assert game.current_player == 'x'
    prior = play.opening_prior(9, 9, 5, trials=250, seed=5)
    rank = play.tie_breaker(game, prior)
    winning_edge = rank(3)          # completes the line, bad square
    quiet_centre = rank(4 * 9 + 4)  # the best square, does nothing
    assert winning_edge > quiet_centre, (winning_edge, quiet_centre)
    assert winning_edge[0] == 1 and quiet_centre[0] == 0


def test_the_prior_is_cached_per_board():
    """400 random games per board, and a reviewer who changes the board
    and comes back should not pay for them twice."""
    import time

    play._PRIORS.clear()
    started = time.time()
    play.opening_prior(5, 5, 4, trials=150, seed=5)
    first = time.time() - started
    started = time.time()
    play.opening_prior(5, 5, 4, trials=150, seed=5)
    again = time.time() - started
    assert again < first / 5, (first, again)


def test_the_player_is_wired_to_the_tie_break_switch():
    """A tie-break that only the measuring tool has is not an
    improvement to the player -- so the WIRING has to reach the player
    even while the switch is off, or turning it on would change only
    the instrument.

    THIS USED TO ASSERT THAT THE WINDOW BUILDS THE PRIOR, because the
    tie-break was expected to ship. Neither half does, for different
    reasons (`docs/candidate-designs.md` §1): the threat level is
    admissible and structurally inert, and the centrality level is the
    only one that can act and has no invariant. So the assertion is now
    that the switch reaches the player and that it is off.
    """
    import inspect

    source = inspect.getsource(play.play_window)
    assert 'TIE_BREAK_ENABLED' in source, (
        'the window does not consult the switch, so turning it on would '
        'change the measuring tool and not the agent')
    assert 'tie_break=' in source
    parameters = inspect.signature(play.make_player).parameters
    assert 'prior' in parameters and 'tie_break' in parameters, (
        'the two levels must be separate arguments, because they are '
        'separate claims')
    assert play.TIE_BREAK_ENABLED is False


def test_the_prior_does_not_reach_past_the_opening():
    """THE PRIOR IS AN OPENING INSTRUMENT. It is learned from whole
    random games, so it says which squares are good IN GENERAL, and an
    endgame answer is not general but concrete.

    Measured on 5x5 k=4 across four training seeds: consulting it
    everywhere gained 15 points of opening placement AND cost 0.9
    points of optimal-action rate against exact play in the endgame,
    down on all four seeds. A gain and a loss is not strictly better.

    The boundary is the WIN CONDITION, not a threshold anyone chose:
    below `k` marks no line can be completed by anybody, so there is no
    calculation for a general statistic to contradict.
    """
    from lgref.experiments.mnk import MNK

    prior = play.opening_prior(5, 5, 4, trials=200, seed=5)

    early = MNK(m=5, n=5, k=4)
    early.execute_turn(0)                       # 1 mark, below k=4
    ranked = play.tie_breaker(early, prior)
    middle = ranked(2 * 5 + 2)
    corner = ranked(4 * 5 + 4)
    assert middle[1] > corner[1], (
        'the prior is silent in the opening, where it is wanted')

    late = MNK(m=5, n=5, k=4)
    for cell in (0, 1, 2, 3, 5, 6):             # 6 marks, at or above k
        late.execute_turn(cell)
    ranked = play.tie_breaker(late, prior)
    squares = [ranked(turn)[1] for turn in late.get_all_legal_turns()]
    assert set(squares) == {0.0}, (
        'the prior still speaks past the opening, where exact play '
        'decides and it is measured to mislead')


def test_the_threat_level_still_works_past_the_opening():
    """Only the PRIOR is confined. Preferring a move that makes or
    removes a threat is measured to cost nothing and is what keeps
    tempo identical, so it applies throughout."""
    from lgref.experiments.mnk import MNK

    prior = play.opening_prior(5, 5, 4, trials=200, seed=5)
    game = MNK(m=5, n=5, k=4)
    for cell in (0, 10, 1, 11, 2):              # X one from a line
        game.execute_turn(cell)
    assert game.current_player == 'o'
    ranked = play.tie_breaker(game, prior)
    blocking = ranked(3)                        # takes X's threat away
    idle = ranked(24)
    assert blocking[0] == 1 and idle[0] == 0, (blocking, idle)


# ---- the CLICK path, which nothing was exercising ------------------
#
# The confirmation tests above call `api['guard'](...)` directly. That
# verifies the guard and NOT the dispatch around it, so a button whose
# click never reached `guard` would have left every one of them green.
# A guard can be perfect and still never run.

def test_clicking_setup_and_restart_asks_before_discarding():
    """THE PATH A PERSON TAKES. `press` is the same function the mouse
    handler calls, so this exercises the dispatch and the guard
    together rather than the guard alone."""
    def check(api):
        api['rebuild'](log_status=False)
        api['state']['screen'] = 'play'
        api['resize']()
        api['commit'](0)
        api['commit'](1)
        out = {}
        for name in ('restart', 'setup'):
            api['state']['confirm'] = None
            moves = list(api['played'])
            api['press'](name)
            out[name] = (api['state']['confirm'], list(api['played']),
                         api['state'].get('flash', ''))
            assert list(api['played']) == moves, (
                '{0} discarded the game on the FIRST click'.format(name))
            # And the button says so on its face.
            labels = api['draw']()
            out[name + ':drawn'] = [n for n, _r in labels]
        # The second click on Restart really restarts.
        api['state']['confirm'] = None
        api['press']('restart')
        api['press']('restart')
        out['after'] = list(api['played'])
        return out

    out = drive(check)
    for name in ('restart', 'setup'):
        assert out[name][0] == name, (
            'clicking {0} did not arm the confirmation'.format(name))
        assert out[name][1] == [0, 1]
        assert 'confirm' in out[name][2].lower(), (
            'nothing told the person what the click did: {0!r}'.format(
                out[name][2]))
        assert name in out[name + ':drawn']
    assert out['after'] == [], 'the second click did not restart'


def test_clicking_a_neighbour_cancels_the_ask_through_the_dispatch():
    """Undo, Redo, Copy and Paste all sit on the same row and all
    answer a pending ask with no. Checked through `press`, because the
    disarming used to live in the event loop where no test could see
    it."""
    def check(api):
        api['rebuild'](log_status=False)
        api['state']['screen'] = 'play'
        api['resize']()
        out = {}
        for name in ('undo', 'redo', 'copy', 'paste'):
            # RE-ESTABLISHED EACH TIME, because Undo consumes the moves
            # and an empty board is nothing to protect -- so the next
            # `press('restart')` would act straight through rather than
            # arm, and the test would be asserting on the wrong thing.
            api['press']('restart')
            api['press']('restart')          # back to an empty board
            api['commit'](0)
            api['commit'](1)
            api['press']('restart')
            assert api['state']['confirm'] == 'restart', (
                'could not arm the ask before testing {0}'.format(name))
            api['press'](name)
            out[name] = api['state']['confirm']
        return out

    out = drive(check)
    for name, left in out.items():
        assert left is None, (
            'clicking {0} left the restart ask armed, so the next click '
            'on it would discard the game'.format(name))


def test_the_ask_is_not_skipped_while_the_computer_is_thinking():
    """The search runs on a worker now, so the loop keeps dispatching
    clicks during the computer's turn. A click on Restart mid-think
    must still ask."""
    def check(api):
        api['rebuild'](log_status=False)
        api['state']['screen'] = 'play'
        api['resize']()
        api['commit'](0)
        api['commit'](1)
        api['state']['auto'] = True
        started = api['begin_think']()
        armed = None
        if started:
            api['press']('restart')
            armed = api['state']['confirm']
            api['abort_think']()
        return started, armed, list(api['played'])

    started, armed, moves = drive(check,
                                  sides={play.FIRST: 'td',
                                         play.SECOND: 'td'})
    if not started:
        pytest.skip('no agent to think in this configuration')
    assert armed == 'restart', (
        'a click during the computer\'s turn did not arm the ask')
    assert moves == [0, 1], 'the game was discarded mid-think'


def test_a_screen_change_mid_batch_does_not_crash_the_dispatch():
    """THE SETUP HIT MAP IS A DICT AND THE PLAY ONE IS A LIST.

    Four handlers changed `state['screen']` without rebuilding it --
    Escape both ways, the Start button and the `S` key -- so the next
    event in the same batch was dispatched against the wrong shape and
    raised. A single click delivers DOWN and UP together and a key
    press can land in the same batch as a click, so this was reachable.

    The loop now rebuilds the map whenever the screen has moved since
    it was built. Asserted on the source, because reproducing it needs
    two events in one batch and the probe runs before the loop.
    """
    import inspect

    source = inspect.getsource(play.play_window)
    assert 'hits_screen' in source, (
        'nothing keeps the hit map and the screen in step')
    body = source[source.index('while running:'):]
    guard_point = body.index('for event in events:')
    following = body[guard_point:guard_point + 400]
    assert 'hits_screen != state[' in following, (
        'the hit map is not re-checked before an event is dispatched, '
        'so a screen change mid-batch still dispatches against the '
        'wrong structure')


def test_restart_drops_a_move_in_flight():
    """The search runs on a worker, so a move chosen for the position
    being thrown away must not land on the fresh board.

    `rebuild`, `undo`, `redo`, a human move and the setup screen all
    aborted a pending search. Restart did not -- a stone could appear
    from nowhere one frame after the board was cleared.
    """
    def check(api):
        api['rebuild'](log_status=False)
        api['state']['screen'] = 'play'
        api['resize']()
        api['state']['auto'] = True
        if not api['begin_think']():
            return None
        api['press']('restart')          # empty board: no ask needed
        thinking = api['state']['thinking']
        # Give the orphaned worker time to finish and try to publish.
        import time as _time
        deadline = _time.time() + 5
        landed = False
        while _time.time() < deadline:
            api['draw']()
            if api['land_think']():
                landed = True
                break
            _time.sleep(0.005)
        return thinking, landed, list(api['played'])

    got = drive(check, sides={play.FIRST: 'td', play.SECOND: 'td'})
    if got is None:
        pytest.skip('no agent to think in this configuration')
    thinking, landed, moves = got
    assert thinking is False, 'Restart left the window marked thinking'
    assert landed is False, (
        'a move chosen before the restart landed on the new board')
    assert moves == [], moves


def test_a_loaded_depth_is_not_overwritten_by_a_board_nudge():
    """The depth follows the board size until somebody sets it. A depth
    that came from a SAVE is set -- otherwise loading a 19x19 game
    recorded at depth 5 and then nudging the board drops it back to the
    board's default, which replaces the agent the save describes."""
    game, played = play.replay_moves(4, 4, 3, [5, 6])
    text = play.save_text(
        game, 4, 4, 3, 'squares', played,
        {play.FIRST: 'human', play.SECOND: 'td'},
        {'depth': 5, 'training': 'rounds=1 games=2 seed=1 td_leaf=no'})

    def check(api):
        api['rebuild'](log_status=False)
        api['state']['screen'] = 'play'
        api['resize']()
        play.clipboard.copy_text(text)
        if not api['paste_now']():
            return None
        loaded = api['state']['depth']
        api['bump']('m', 1)
        api['bump']('n', 1)
        return loaded, api['state']['depth']

    got = drive(check)
    if got is None:
        pytest.skip('no clipboard in this environment')
    loaded, after = got
    assert loaded == 5, 'the save depth was not applied'
    assert after == 5, (
        'nudging the board overwrote the depth the save recorded, '
        'giving {0}'.format(after))


# ---- the invariant that catches this whole class of bug ------------
#
# Loading came up blank because `load_into` pasted the position and
# then called `rebuild()`, which replaced the board with an empty one
# while `history` and `played` survived. Pressing undo popped back to
# the loaded game, which is how the reviewer described it.
#
# THE BUG IS NOT "LOAD IS BROKEN", it is "the board and the move list
# disagreed". That can happen on any path that resets one without the
# other, so the guard is the INVARIANT rather than a test of load:
#
#     the board on screen == replaying `played` from an empty board
#
# Any future path that clears one and not the other fails this, whether
# or not anybody thought to write a test for that path.

def _replay_matches(api):
    """Does the live board equal a replay of the recorded moves?"""
    from lgref.experiments.mnk import MNK

    state = api['state']
    fresh = MNK(m=state['m'], n=state['n'], k=state['k'])
    for move in api['played']:
        if move not in fresh.get_all_legal_turns():
            return False, 'move {0!r} is not legal in the replay'.format(
                move)
        fresh.execute_turn(move)
    live = list(api['game'][0].cells)
    if live != list(fresh.cells):
        return False, ('the board holds {0} marks and the move list '
                       'replays to {1}'.format(
                           sum(1 for c in live if c),
                           sum(1 for c in fresh.cells if c)))
    return True, ''


def test_the_board_always_agrees_with_the_move_list():
    """THE INVARIANT, checked after every path into play.

    `start`, `restart`, `load`, `paste`, a move, `undo` and `redo` all
    rewrite the board, the move list, or both. The one that broke
    rewrote the board and not the list.
    """
    game, played = play.replay_moves(5, 5, 4, [12, 6, 18, 7])
    text = play.save_text(
        game, 5, 5, 4, 'squares', played,
        {play.FIRST: 'human', play.SECOND: 'td'},
        {'depth': 2, 'training': 'rounds=1 games=2 seed=1 td_leaf=no'})

    def check(api):
        results = []

        def record(label):
            ok, why = _replay_matches(api)
            results.append((label, ok, why))

        api['rebuild'](log_status=False)
        api['state']['screen'] = 'play'
        api['resize']()
        record('after start')
        api['commit'](0)
        record('after a move')
        api['press']('restart')
        record('after restart')
        api['commit'](1)
        api['commit'](2)
        record('after two more moves')
        api['undo']()
        record('after undo')
        api['redo']()
        record('after redo')
        play.clipboard.copy_text(text)
        if api['paste_now']():
            record('after paste')
        if api['load_now']():
            record('after load, same board size')
        # AND A LOAD THAT CHANGES THE BOARD SIZE, which is the only
        # version that triggers the retrain -- and the retrain was what
        # threw the position away. The first version of this test
        # loaded a same-size save, so it passed with the bug present.
        bigger, bigger_played = play.replay_moves(6, 6, 4, [0, 7, 1, 8])
        play.clipboard.copy_text(play.save_text(
            bigger, 6, 6, 4, 'squares', bigger_played,
            {play.FIRST: 'human', play.SECOND: 'td'},
            {'depth': 2,
             'training': 'rounds=1 games=2 seed=1 td_leaf=no'}))
        if api['load_now']():
            record('after load, board size changed')
        return results

    results = drive(check)
    assert results, 'nothing was checked'
    broken = [(label, why) for label, ok, why in results if not ok]
    assert not broken, (
        'the board and the move list disagree after: {0}'.format(broken))
    labels = [label for label, _ok, _why in results]
    assert 'after load, board size changed' in labels, (
        'the size-changing load was not reached, and that is the only '
        'load that retrains -- so the bug this guards is not covered')


def test_loading_a_bigger_board_shows_the_position_not_an_empty_board():
    """THE REPORTED BUG, directly. Loading a save whose board differs
    from the current one triggered the retrain, and the retrain wiped
    the position -- so the window came up blank and only undo revealed
    the game."""
    game, played = play.replay_moves(6, 6, 4, [0, 7, 1, 8, 2])
    text = play.save_text(
        game, 6, 6, 4, 'squares', played,
        {play.FIRST: 'human', play.SECOND: 'td'},
        {'depth': 2, 'training': 'rounds=1 games=2 seed=1 td_leaf=no'})

    def check(api):
        # Start on a DIFFERENT board, so loading has to retrain.
        api['state']['m'], api['state']['n'] = 4, 4
        api['state']['k'] = 3
        api['rebuild'](log_status=False)
        api['state']['screen'] = 'play'
        api['resize']()
        play.clipboard.copy_text(text)
        if not api['load_now']():
            return None
        marks = sum(1 for cell in api['game'][0].cells if cell)
        ok, why = _replay_matches(api)
        return (marks, list(api['played']), api['state']['m'], ok, why)

    got = drive(check)
    if got is None:
        pytest.skip('no clipboard in this environment')
    marks, moves, rows, ok, why = got
    assert rows == 6, 'the board size did not come from the save'
    assert moves == [0, 7, 1, 8, 2], moves
    assert marks == 5, (
        'the board shows {0} marks for a 5-move game -- the position '
        'was thrown away by the retrain'.format(marks))
    assert ok, why
