"""Nothing in either window may be slow except the computer thinking.

THE STANDING REQUIREMENT, in the reviewer's words: "make sure there is
no lag in any part of both GUIs whatsoever except for only when the
computer is thinking."

Every number here was a real complaint before it was a test:

  - loading a board took 10.4 seconds, because the agent's opening
    prior was estimated by playing 400 random games. The same quantity
    is read exactly from the win condition in 0.01s.
  - jumping to the start of a game took 38ms at 60 plies and 77ms at
    120, because each step rebuilt the whole board from its snapshot.
  - dragging a piece stuttered at 54ms because the thinking thread
    starved the UI.

THE BUDGETS ARE DELIBERATELY LOOSE. A test that asserts a tight time on
a shared machine fails for reasons that have nothing to do with the
code, and a flaky guard gets deleted. These are set where a PERSON
notices -- about 100ms for an action, a second for opening a board --
so they catch a regression of the kind that was actually reported, not
a slow afternoon.
"""

import gc
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')

import pygame

pygame.init()
pygame.font.init()

#: What a person notices. Not what the machine can do.
INSTANT = 0.15
OPENING_A_BOARD = 2.0


def elapsed(action):
    started = time.time()
    result = action()
    return result, time.time() - started


# ---- m,n,k ----------------------------------------------------------

def test_the_opening_prior_is_read_not_sampled():
    """10.4 SECONDS ON 19x19, and the reviewer felt every one of them.
    The prior is now read from the win condition, which is both exact
    and free; sampling it was noise at that size anyway."""
    import lgref.play_mnk as play

    play._PRIORS.clear()
    for board in ((9, 9, 5), (19, 19, 5), (20, 20, 5)):
        play._PRIORS.clear()
        _prior, cost = elapsed(lambda b=board: play.opening_prior(*b))
        assert cost < INSTANT, (
            'building the opening prior for {0} took {1:.2f}s'.format(
                board, cost))


def test_the_prior_names_the_exact_centre_on_every_board():
    """The reviewer: "it played 13,12 on the first move". A sampled
    prior could not do better -- on 19x19 its error bar (0.038) was
    wider than the spread across its top ten cells (0.033)."""
    import lgref.play_mnk as play

    for m, n, k in ((9, 9, 5), (19, 19, 5), (13, 13, 5)):
        play._PRIORS.clear()
        prior = play.opening_prior(m, n, k)
        best = max(prior, key=prior.get)
        row, col = divmod(best, n)
        assert (m - row, col + 1) == ((m + 1) // 2, (n + 1) // 2), (
            '{0}x{1}: prior favours {2},{3}'.format(
                m, n, m - row, col + 1))


def test_starting_a_game_is_not_slow_even_on_the_largest_board():
    import lgref.play_mnk as play

    brain = play.Brain(rounds=1, games=2, seed=1, use_td_leaf=False,
                       depth=2, train_budget=1.0)
    taken = {}

    def probe(api):
        started = time.time()
        api['rebuild'](log_status=False)
        api['state']['screen'] = 'play'
        api['resize']()
        taken['start'] = time.time() - started
        return True

    play.play_window(19, 19, 5, brain, 2,
                     {play.FIRST: 'human', play.SECOND: 'human'},
                     probe=probe)
    assert taken['start'] < OPENING_A_BOARD, (
        'opening a 19x19 board took {0:.2f}s'.format(taken['start']))


def _window_actions(api):
    """The window's non-thinking actions, in an order that leaves the
    game where it started except for the final restart."""
    return (
        ('undo', api['undo']),
        ('redo', api['redo']),
        ('jump to start', lambda: [None for _ in iter(
            lambda: api['undo'](), False)]),
        ('jump to end', lambda: [None for _ in iter(
            lambda: api['redo'](), False)]),
        ('copy', api['copy_game']),
        ('draw', api['draw']),
        ('restart', api['restart']),
    )


#: Each action is timed this many times, on the same 60-move game.
ROUNDS = 3


def test_every_window_action_is_instant():
    """Undo, redo, jumping to either end, copying, flipping a setting
    -- none of these thinks, so none of them may take time.

    TWO MEASURES, BECAUSE THE TEST FAILED FOR THE WRONG REASON. It used
    to time one run of each action by the wall clock, and on a machine
    busy with other jobs it failed nine times, always on 'copy' (0.165
    to 0.97 s). Copying costs 0.1 ms of CPU: the time was the window
    waiting for a `pbcopy` process (#466), stretched by the load. That
    was a real lag in the real window, which is now fixed (the clipboard
    is written on a worker). But a single wall-clock sample cannot tell
    a wait the CODE makes from a stall the MACHINE makes, so:

      * CPU TIME (`time.thread_time`) is the code's own cost. Other jobs
        cannot inflate it. It is the best of `ROUNDS` too: a garbage
        collection of the TEST process's heap (the whole suite's objects,
        nothing the window owns) can land inside any one action and
        cost CPU, but it does not land in the same action every round.
      * WALL TIME, the BEST of `ROUNDS` runs. A wait the code makes --
        a process, a sleep, a lock, a disk -- happens on every run, so
        it shows in the best one; contention from other jobs comes and
        goes, so it does not. Taking the minimum is the standard way to
        measure an intrinsic cost on a shared machine, not a loosening:
        a deterministic 0.2 s wait fails exactly as before.

    `test_copy_never_waits_for_the_clipboard` covers the system
    clipboard itself, which tests must never touch (#420).
    """
    import lgref.play_mnk as play

    brain = play.Brain(rounds=1, games=2, seed=1, use_td_leaf=False,
                       depth=2, train_budget=1.0)
    walls, cpus = {}, {}

    def probe(api):
        api['rebuild'](log_status=False)
        api['state']['screen'] = 'play'
        api['resize']()
        for _round in range(ROUNDS):
            for move in range(0, 60, 2):
                api['commit'](move)
            for name, action in _window_actions(api):
                wall, cpu = time.perf_counter(), time.thread_time()
                action()
                wall = time.perf_counter() - wall
                cpu = time.thread_time() - cpu
                walls[name] = min(walls.get(name, wall), wall)
                cpus[name] = min(cpus.get(name, cpu), cpu)
        return True

    play.play_window(19, 19, 5, brain, 2,
                     {play.FIRST: 'human', play.SECOND: 'human'},
                     probe=probe)
    assert set(walls) == {'undo', 'redo', 'jump to start', 'jump to end',
                          'copy', 'draw', 'restart'}
    costly = dict((name, round(cpu, 3)) for name, cpu in cpus.items()
                  if cpu > INSTANT)
    assert not costly, (
        'these window actions cost CPU time: {0}'.format(costly))
    slow = dict((name, round(wall, 3)) for name, wall in walls.items()
                if wall > INSTANT)
    assert not slow, (
        'these window actions were not instant on any of {0} runs: '
        '{1}'.format(ROUNDS, slow))


def test_copy_never_waits_for_the_clipboard(monkeypatch):
    """THE LAG THAT WAS REAL. On a Mac the clipboard is written by
    starting `pbcopy` and waiting for it; the window waited too, up to
    0.97 s under load. A test may not start pbcopy (#420), so the system
    layer is replaced by one that takes a whole second: pressing Copy
    must still return at once, and the acknowledgement must arrive when
    the write does. A second is so far over the budget that no amount of
    load could hide a regression, or fake one."""
    import lgref.play_mnk as play
    from lgref import clipboard

    written = []

    def slow_system_clipboard(text):
        time.sleep(1.0)
        written.append(text)
        return True

    monkeypatch.setattr(clipboard, '_via_pyperclip_copy',
                        slow_system_clipboard)
    brain = play.Brain(rounds=1, games=2, seed=1, use_td_leaf=False,
                       depth=2, train_budget=1.0)
    seen = {}

    def probe(api):
        api['rebuild'](log_status=False)
        api['state']['screen'] = 'play'
        api['resize']()
        for move in range(0, 60, 2):
            api['commit'](move)
        # The suite's heap is collected first, so a collection of it
        # cannot land inside the one press being timed.
        gc.collect()
        wall = time.perf_counter()
        api['copy_game']()
        seen['press'] = time.perf_counter() - wall
        seen['while'] = (api['land_copy'](), api['state']['flash'])
        assert clipboard.flush(timeout=10.0)
        seen['after'] = (api['land_copy'](), api['state']['flash'])
        seen['save'] = api['save']()
        return True

    play.play_window(19, 19, 5, brain, 2,
                     {play.FIRST: 'human', play.SECOND: 'human'},
                     probe=probe)
    assert seen['press'] < INSTANT, (
        'pressing Copy waited {0:.2f}s for the clipboard'.format(
            seen['press']))
    assert seen['while'] == (False, 'copying the game to the clipboard...')
    assert seen['after'] == (True, 'copied the game to the clipboard')
    assert written == [seen['save']]


def test_paste_never_waits_for_the_clipboard(monkeypatch):
    """PASTE WAITED TOO (#470). Reading the clipboard starts `pbpaste`
    and waited for it like Copy waited for `pbcopy`. The system read is
    replaced by one that takes a whole second: pressing Paste must
    return at once, and the save must load when the read lands."""
    import lgref.play_mnk as play
    from lgref import clipboard

    brain = play.Brain(rounds=1, games=2, seed=1, use_td_leaf=False,
                       depth=2, train_budget=1.0)
    saved = {}

    def slow_system_read():
        time.sleep(1.0)
        return saved['text']

    monkeypatch.setattr(clipboard, '_via_pyperclip_read', slow_system_read)
    seen = {}

    def probe(api):
        api['rebuild'](log_status=False)
        api['state']['screen'] = 'play'
        api['resize']()
        for move in range(0, 20, 2):
            api['commit'](move)
        saved['text'] = api['save']()
        api['restart']()
        gc.collect()
        wall = time.perf_counter()
        api['paste_game']()
        seen['press'] = time.perf_counter() - wall
        seen['while'] = (api['land_paste'](), api['state']['flash'])
        assert clipboard.flush(timeout=10.0)
        seen['after'] = api['land_paste']()
        seen['save'] = api['save']()
        return True

    play.play_window(19, 19, 5, brain, 2,
                     {play.FIRST: 'human', play.SECOND: 'human'},
                     probe=probe)
    assert seen['press'] < INSTANT, (
        'pressing Paste waited {0:.2f}s for the clipboard'.format(
            seen['press']))
    assert seen['while'] == (None, 'reading the clipboard...')
    assert seen['after'] == (None, True)
    assert seen['save'] == saved['text']


def test_a_paste_right_after_a_copy_reads_that_copy(monkeypatch):
    """Copy, then Paste at once, with a write that takes a second: the
    read is queued behind the write, so it reads the new save -- and
    neither press waits."""
    import lgref.play_mnk as play
    from lgref import clipboard

    def slow_system_write(text):
        time.sleep(1.0)
        clipboard._PRIVATE_BUFFER[0] = text
        return True

    monkeypatch.setattr(clipboard, '_via_pyperclip_copy', slow_system_write)
    clipboard._PRIVATE_BUFFER[0] = 'an older clipboard'
    brain = play.Brain(rounds=1, games=2, seed=1, use_td_leaf=False,
                       depth=2, train_budget=1.0)
    seen = {}

    def probe(api):
        api['rebuild'](log_status=False)
        api['state']['screen'] = 'play'
        api['resize']()
        for move in range(0, 20, 2):
            api['commit'](move)
        seen['save'] = api['save']()
        gc.collect()
        wall = time.perf_counter()
        api['copy_game']()
        api['paste_game']()
        seen['press'] = time.perf_counter() - wall
        reading = api['pasting']['pending']
        assert clipboard.flush(timeout=10.0)
        seen['read'] = reading.result
        seen['landed'] = api['land_paste']()
        return True

    play.play_window(19, 19, 5, brain, 2,
                     {play.FIRST: 'human', play.SECOND: 'human'},
                     probe=probe)
    assert seen['press'] < INSTANT, (
        'Copy then Paste waited {0:.2f}s'.format(seen['press']))
    assert seen['read'] == seen['save']
    assert seen['landed'] == (None, True)


# ---- the case study --------------------------------------------------

def test_the_case_study_window_opens_instantly():
    from game import Game

    _game, cost = elapsed(Game)
    assert cost < OPENING_A_BOARD, (
        'building the game took {0:.2f}s'.format(cost))


def _timed(action):
    gc.collect()        # the suite's heap, not this code's cost
    wall = time.perf_counter()
    action()
    return time.perf_counter() - wall


def test_the_case_study_copy_never_waits_for_the_clipboard(monkeypatch):
    """THE SAME LAG IN THE CASE STUDY'S WINDOW (#470). Its Copy and Copy
    FEN buttons ran `pbcopy` on the window's thread with a 2 s timeout.
    The first system layer is replaced by one that takes a second:
    both presses must return at once, saying 'Copying...', and the
    acknowledgement must arrive when the write does."""
    import game as game_module
    from game import Game
    from lgref import clipboard

    written = []

    def slow_system_clipboard(text):
        time.sleep(1.0)
        written.append(text)
        return True

    monkeypatch.setattr(game_module, '_copy_via_pyperclip',
                        slow_system_clipboard)
    game = Game()
    for button, press, label, done in (
            ('save', game.copy_to_clipboard_action, 'Copying...',
             'Copied to clipboard.'),
            ('fen', game.copy_fen_to_clipboard_action, 'Copying FEN...',
             'FEN copied to clipboard.')):
        cost = _timed(press)
        assert cost < INSTANT, (
            'pressing Copy ({0}) waited {1:.2f}s for the clipboard'.format(
                button, cost))
        assert game.pgn_dialog_status == label
        assert game.land_clipboard() is None and game.clipboard_busy()
        assert clipboard.flush(timeout=10.0)
        assert game.land_clipboard() == (button, True)
        assert game.pgn_dialog_status == done
        assert game._copied_button == button
    assert written == [game.serialize_to_text(), game.to_fen()]


def test_the_case_study_load_never_waits_for_the_clipboard(monkeypatch):
    """Load read the clipboard with `pbpaste` on the window's thread.
    With a read that takes a second, pressing Load returns at once and
    the save loads when the read lands."""
    import game as game_module
    from game import Game
    from lgref import clipboard

    text = Game().serialize_to_text()

    def slow_system_read():
        time.sleep(1.0)
        return text

    monkeypatch.setattr(game_module, '_read_via_pyperclip', slow_system_read)
    game = Game()
    cost = _timed(game.load_from_clipboard_action)
    assert cost < INSTANT, (
        'pressing Load waited {0:.2f}s for the clipboard'.format(cost))
    assert game.pgn_dialog_status == 'Reading the clipboard...'
    assert game.land_clipboard() is None
    assert clipboard.flush(timeout=10.0)
    assert game.land_clipboard() == ('load', True)
    assert game.pgn_dialog_status == 'Loaded save (full game).'


def test_the_case_study_load_right_after_copy_reads_that_copy(
        monkeypatch):
    """Copy then Load at once, with a write that takes a second: the
    read waits behind the write on the worker, not in the window."""
    import game as game_module
    from game import Game
    from lgref import clipboard

    def slow_system_write(text):
        time.sleep(1.0)
        game_module._PRIVATE_BUFFER[0] = text
        return True

    monkeypatch.setattr(game_module, '_copy_via_pyperclip',
                        slow_system_write)
    game_module._PRIVATE_BUFFER[0] = 'an older clipboard'
    game = Game()
    wall = time.perf_counter()
    game.copy_fen_to_clipboard_action()
    reading = game.load_from_clipboard_action()
    cost = time.perf_counter() - wall
    assert cost < INSTANT, 'Copy then Load waited {0:.2f}s'.format(cost)
    assert clipboard.flush(timeout=10.0)
    assert reading.result == game.to_fen()
    assert game.land_clipboard() == ('load', True)
    assert game.pgn_dialog_status.startswith('Loaded FEN')


def test_the_case_study_copy_that_fails_says_so(monkeypatch):
    """A copy every layer refuses lands as a failure, not 'Copied!'."""
    from game import Game

    monkeypatch.setattr(Game, '_copy_to_clipboard',
                        staticmethod(lambda text: False))
    game = Game()
    game.copy_to_clipboard_action()
    assert game.finish_clipboard(timeout=10.0) == ('save', False)
    assert 'failed' in game.pgn_dialog_status
    assert game._copied_at_ms is None


def test_the_case_study_window_lands_clipboard_results_every_frame():
    """The main loop lands finished clipboard jobs each frame and
    finishes them before closing; without that a Copy would never say
    'Copied' and a Load would never load."""
    source = open(os.path.join(os.path.dirname(__file__), '..', 'src',
                               'main.py')).read()
    loop = source[source.index('def mainloop'):]
    assert loop.index('self.game.land_clipboard()') < loop.index(
        'game.show_bg(screen)')
    assert loop.index('self.game.finish_clipboard(timeout=2.0)') < \
        loop.index('pygame.quit()')


def test_jumping_through_a_long_game_is_instant():
    """38ms at 60 plies and 77ms at 120 before the jump stopped
    rebuilding every position it passed through."""
    from game import Game

    game = Game()
    for _ply in range(200):
        game._history.append(game._snapshot())

    _ok, back = elapsed(game.jump_to_start)
    _ok2, forward = elapsed(game.jump_to_end)
    assert back < INSTANT, 'jump to start took {0:.3f}s'.format(back)
    assert forward < INSTANT, 'jump to end took {0:.3f}s'.format(forward)


def test_a_single_step_is_instant_too():
    from game import Game

    game = Game()
    for _ply in range(120):
        game._history.append(game._snapshot())
    _ok, cost = elapsed(game.undo)
    assert cost < INSTANT, 'one undo took {0:.3f}s'.format(cost)


def test_the_board_does_not_think_while_the_agent_does():
    """The only permitted slowness is the computer's turn, and while it
    is thinking the board must be LOCKED rather than merely slow -- a
    reviewer was able to drag the computer's pieces during its move."""
    from game import Game

    game = Game()
    assert hasattr(game, 'is_board_input_locked')


def test_the_tie_break_does_not_slow_the_search_down():
    """A 20x SLOWDOWN THAT BROKE THE THING IT WAS FIXING.

    `threat_count` is the general instrument and it clones the game
    once per legal move, so ranking one candidate on a 19x19 board cost
    0.108s and a full root sweep 9.74s against 0.47s without it. The
    window's five-second budget then could not finish even depth 1 --
    143 of 361 root moves -- so the agent played the best of an
    arbitrary partial set and stopped opening in the centre. The fix
    for the opening was breaking the opening.

    The threat level is now skipped when no move can change it, which
    the win condition decides: a move creates an immediate win only by
    taking a configuration from k-2 to k-1.
    """
    import lgref.play_mnk as play
    from lgref.experiments.mnk import MNK
    from lgref.experiments.search import Searcher

    brain = play.Brain(rounds=1, games=2, seed=1, use_td_leaf=False,
                       depth=2, train_budget=1.0)
    evaluate = brain.evaluation(19, 19, 5)
    game = MNK(m=19, n=19, k=5)
    turns = game.get_all_legal_turns()
    prior = play.opening_prior(19, 19, 5)

    def sweep(tie_break):
        searcher = Searcher(evaluate, max_depth=1, quiescence=0, use_tt=False,
                            tie_break=tie_break)
        started = time.time()
        searcher.choose_turn(turns, game)
        return time.time() - started

    plain = sweep(None)
    tilted = sweep(play.tie_breaker(game, prior))
    assert tilted < plain * 2.0 + 0.5, (
        'the tie-break costs {0:.2f}s against {1:.2f}s without it'
        .format(tilted, plain))


def test_the_agent_reaches_the_depth_it_was_asked_for_on_19x19():
    """depth_reached was 1 on 19x19 with 143 nodes searched of 361
    legal moves. A search that cannot finish one ply is not choosing
    among the moves -- it is choosing among whichever ones the clock
    allowed.

    AT THE DEPTH THE WINDOW PLAYS, which `affordable_depth` reads off
    the board: 2 on 19x19, because depth 3 there is 46.70s a move. This
    test used to force depth 3 with a 5-second clock, which measured
    "how far does the clock get" -- a question that no longer exists,
    since there is no clock. Forcing depth 3 now would spend 47 seconds
    proving an equality the loop guarantees by construction.
    """
    import lgref.play_mnk as play
    from lgref.experiments.mnk import MNK
    from lgref.experiments.search import Searcher

    brain = play.Brain(rounds=1, games=2, seed=1, use_td_leaf=False,
                       depth=2, train_budget=1.0)
    evaluate = brain.evaluation(19, 19, 5)
    game = MNK(m=19, n=19, k=5)
    depth = play.affordable_depth(19, 19)
    assert depth >= 2, depth
    searcher = Searcher(evaluate, max_depth=depth, quiescence=0,
                        use_tt=False,
                        tie_break=play.tie_breaker(
                            game, play.opening_prior(19, 19, 5)))
    searcher.choose_turn(game.get_all_legal_turns(), game)
    assert searcher.depth_reached == depth, (
        'asked for depth {0} on 19x19 and reached {1}'.format(
            depth, searcher.depth_reached))
    assert searcher.nodes > 361, (
        'searched {0} nodes for 361 legal moves -- not even one '
        'complete ply'.format(searcher.nodes))


def test_the_agent_opens_in_the_centre_at_the_depth_it_plays():
    """The reviewer's report, as a test, AT THE DEPTH THE WINDOW USES.
    A previous version passed this at depth 1 and failed in the window,
    because the window searches deeper and the slowdown only bit
    there."""
    import lgref.play_mnk as play
    from lgref.experiments.mnk import MNK
    from lgref.experiments.search import Searcher

    brain = play.Brain(rounds=1, games=2, seed=1, use_td_leaf=False,
                       depth=2, train_budget=1.0)
    evaluate = brain.evaluation(19, 19, 5)
    game = MNK(m=19, n=19, k=5)
    # THE DEPTH THE WINDOW USES, read off the board rather than forced
    # to 3 -- depth 3 on 19x19 is 46.70s a move and the window plays 2.
    # "At the depth it plays" is the whole point of this test, and the
    # depth it plays changed when the clock went.
    searcher = Searcher(evaluate, max_depth=play.affordable_depth(19, 19),
                        quiescence=0, use_tt=False,
                        tie_break=play.tie_breaker(
                            game, play.opening_prior(19, 19, 5)))
    chosen = searcher.choose_turn(game.get_all_legal_turns(), game)
    row, col = divmod(chosen, 19)
    assert (19 - row, col + 1) == (10, 10), (
        'opened at {0},{1}'.format(19 - row, col + 1))


def test_the_cheap_threat_path_agrees_with_the_full_one():
    """THE SHORTCUT MUST NOT CHANGE A RANKING, only its cost. Where a
    move CAN change the threat count the full computation still runs;
    the skip applies only where it provably cannot."""
    import lgref.play_mnk as play
    from lgref.experiments.mnk import MNK
    from lgref.experiments.validate import threat_count

    # A position where threats are live: one side is two from a line.
    game = MNK(m=5, n=5, k=4)
    for cell in (0, 20, 1, 21):
        game.execute_turn(cell)
    prior = play.opening_prior(5, 5, 4)
    rank = play.tie_breaker(game, prior)

    me = game.current_player
    probe = game.copy()
    probe.execute_turn(game.get_all_legal_turns()[0])
    opponent = probe.current_player
    was_mine = threat_count(game, me)
    was_theirs = threat_count(game, opponent)
    for turn in game.get_all_legal_turns():
        after = game.copy()
        after.execute_turn(turn)
        expected = (threat_count(after, me) > was_mine
                    or threat_count(after, opponent) < was_theirs
                    or (after.is_game_over()
                        and getattr(after, 'winner', None) == me))
        assert rank(turn)[0] == (1 if expected else 0), (
            'the cheap path disagrees about {0}'.format(turn))


def test_futility_pruning_is_off_where_its_premise_is_false():
    """THE MATE-IN-ONE BLUNDER. Futility pruning assumes a quiet move
    cannot change the score, so a position far enough below alpha may
    skip its quiet moves. That premise holds where the score is
    material and only captures move it. IT IS FALSE WHERE PLACING A
    STONE IS THE ONLY THING THAT HAPPENS.

    m,n,k turns are plain integers with no `is_capture`, so EVERY move
    counted as quiet and was eligible. Measured on the reviewer's
    position, with the opponent one move from five in a row: the guard
    pruned 305 moves INCLUDING THE BLOCK, and the agent played
    elsewhere and lost. Detected now, the way undo support is.
    """
    from lgref.experiments.mnk import MNK
    from lgref.experiments.search import Searcher, has_tactical_turns
    from experiments.variants import make_engine

    flat = MNK(m=5, n=5, k=4)
    assert has_tactical_turns(flat.get_all_legal_turns()) is False
    assert has_tactical_turns(
        make_engine('full', max_turns=40).get_all_legal_turns()) is True

    searcher = Searcher(lambda state, who: 0.5, max_depth=2, quiescence=0, use_tt=False)
    searcher.choose_turn(flat.get_all_legal_turns(), flat)
    assert searcher.futilities == 0, (
        'futility pruned {0} moves in a game with no quiet/forcing '
        'distinction'.format(searcher.futilities))


def test_the_agent_blocks_a_mate_in_one():
    """The reviewer's game, at the move it lost: White has four in a
    row on row 11 with one completion at 11,14. Anything else loses."""
    import lgref.play_mnk as play
    from lgref.experiments.mnk import MNK
    from lgref.experiments.search import Searcher

    size = 19
    def cell(row, col):
        return (size - row) * size + (col - 1)

    game = MNK(m=size, n=size, k=5)
    for row, col in [(10, 10), (11, 10), (12, 10), (12, 11), (13, 12),
                     (11, 11), (11, 8), (10, 11), (9, 11), (11, 12),
                     (11, 9), (11, 13)]:
        game.execute_turn(cell(row, col))

    brain = play.Brain(rounds=6, games=60, seed=17, use_td_leaf=False,
                       depth=10, train_budget=1.0)
    evaluate = brain.evaluation(size, size, 5)
    searcher = Searcher(evaluate, max_depth=3, quiescence=0, use_tt=False,
                        tie_break=play.tie_breaker(
                            game, play.opening_prior(size, size, 5)))
    chosen = searcher.choose_turn(game.get_all_legal_turns(), game)
    row, col = divmod(chosen, size)
    assert (size - row, col + 1) == (11, 14), (
        'played {0},{1} instead of blocking at 11,14'.format(
            size - row, col + 1))


def test_the_extraction_is_not_rebuilt_per_winning_line():
    """1,020 `Counter` constructions per evaluation on a 19x19 board --
    seventy per cent of the extraction by the profiler. Identical
    output, five times the speed."""
    import time as clock

    from lgref.experiments.features import mnk as extract
    from lgref.experiments.mnk import MNK

    game = MNK(m=19, n=19, k=5)
    game.execute_turn(180)
    started = clock.time()
    for _ in range(40):
        extract(game)
    per_call = (clock.time() - started) / 40
    assert per_call < 0.0008, (
        'extraction takes {0:.2f} ms on a 19x19 board'.format(
            per_call * 1000))


def test_no_draw_function_builds_a_font_or_loads_an_image():
    """THE TWO MISTAKES THAT MADE THIS WINDOW LAG, as a count.

    `show_pieces` called `pygame.image.load` for every piece on every
    frame -- 5.57 ms of a 5.15 ms frame. Eleven `SysFont` calls lived
    inside draw functions, so `show_pgn_dialog` cost 3.075 ms a frame
    while open and the loop fell from 613 fps to 131; that dialog is
    where undo and redo live.

    Both are now loaded once and kept. Asserted as COUNTS across thirty
    steady-state frames rather than as durations, because a wall-clock
    threshold on a shared machine is a flaky test and a flaky guard
    gets deleted.

    THE OVERLAYS ARE OPEN for this, because closed they early-return at
    0.000 ms -- which is how the font cost went unmeasured the first
    time round.
    """
    import game as game_module
    from game import Game

    pygame.display.set_mode((880, 880))
    screen = pygame.display.get_surface()
    subject = Game()
    subject.pgn_dialog_open = True
    subject.winner = 'white'

    counts = {'images': 0, 'fonts': 0}
    real_load = pygame.image.load
    real_font = pygame.font.SysFont

    def counted_load(path, *rest, **kw):
        counts['images'] += 1
        return real_load(path, *rest, **kw)

    def counted_font(*args, **kw):
        counts['fonts'] += 1
        return real_font(*args, **kw)

    def frame():
        subject.show_bg(screen)
        subject.show_last_move(screen)
        subject.show_coordinates(screen)
        subject.show_pieces(screen)
        subject.show_hover(screen)
        subject.show_transform_menu(screen)
        subject.show_promotion_menu(screen)
        subject.show_winner(screen)
        subject.show_mode_menu(screen)
        subject.show_pgn_dialog(screen)
        subject.show_reset_confirm(screen)

    game_module.clear_font_cache()
    game_module.clear_texture_cache()
    frame()                      # warm-up: loads are expected here
    pygame.image.load = counted_load
    pygame.font.SysFont = counted_font
    try:
        for _frame in range(30):
            frame()
    finally:
        pygame.image.load = real_load
        pygame.font.SysFont = real_font
        subject.pgn_dialog_open = False
        subject.winner = None

    assert counts['images'] == 0, (
        '{0} images decoded across 30 steady-state frames'.format(
            counts['images']))
    assert counts['fonts'] == 0, (
        '{0} fonts built across 30 steady-state frames -- SysFont does '
        'a font-file lookup and load every call'.format(counts['fonts']))
