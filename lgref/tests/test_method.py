"""The methodology itself, enforced.

THE REVIEWER'S OBJECTION, which is correct and goes to the root:

    "I am asking for strict improvement, not overall improvement. If
    even a single thing is worse, the change cannot be shipped. So
    using gates to 'test' for strict improvement is wrong in and of
    itself. What needs to be done from the start is to design the
    methodology of building the change so that it is certainly
    strictly better."

A gate is a DETECTOR. It reports what it can see, at the power it has,
on the phases it reaches. An empty result means "nothing detected",
never "nothing there" -- and this project has three worked examples of
the gap being real: a tempo loss inside the noise floor and down on all
four seeds; an endgame loss invisible on the board being measured; a
gain measured while the change crippled the search.

So every behavioural change that is ON in the player carries a
CERTIFICATE -- an argument made before the measurement, of a shape
whose premise can be checked mechanically. These tests re-check every
premise on every run. A change whose premise stops holding fails here,
not in a reviewer's game.
"""

import collections
import os
import random
import sys
import time
import types

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..',
                                'src'))

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')

import pygame

pygame.init()
pygame.font.init()

import pytest

from lgref.experiments import certificate

#: Filled in by each certificate test: subject -> the kind actually
#: proven. Compared against `DECLARED` below.
PROVEN = {}

#: #530: LGREF must give the same answer on logically equivalent GDL. The
#: official description's transitions are written once as
#: after(F, ROLE, MOVE) (#450, option A), which changes what this
#: component finds. Strict: the test fails loudly once it is fixed.
XFAIL_530 = pytest.mark.xfail(
    strict=True,
    reason='#530: equivalent GDL (option A transitions, #450) changes this')


def record(proof):
    PROVEN[proof.subject] = proof.kind
    return proof


def mnk_positions(count=40, seed=5):
    from lgref.experiments.mnk import MNK

    rng = random.Random(seed)
    out = []
    while len(out) < count:
        m, n, k = rng.choice([(5, 5, 4), (9, 9, 5), (13, 13, 5),
                              (4, 4, 3), (7, 7, 5)])
        game = MNK(m=m, n=n, k=k)
        for _ply in range(rng.randint(0, m * n - 1)):
            turns = game.get_all_legal_turns()
            if not turns or game.is_game_over():
                break
            game.execute_turn(rng.choice(turns))
        out.append(game)
    return out


# ---- the certificates, re-checked ----------------------------------

def test_the_extraction_rewrite_is_identical():
    """IDENTICAL. The per-line `Counter` was removed for speed, so the
    licence is that nothing else changed -- compared against the
    previous implementation loaded from git, not against a reading of
    the diff."""
    import importlib.util
    import subprocess
    import tempfile

    root = os.path.join(os.path.dirname(__file__), '..', '..')
    previous = subprocess.run(
        ['git', 'log', '--format=%H', '-n', '40', '--',
         'lgref/experiments/features.py'],
        cwd=root, stdout=subprocess.PIPE, timeout=120)
    commits = previous.stdout.decode().split()
    source = None
    for commit in commits:
        blob = subprocess.run(
            ['git', 'show', '{0}:lgref/experiments/features.py'.format(
                commit)], cwd=root, stdout=subprocess.PIPE, timeout=120)
        text = blob.stdout.decode()
        if 'held = collections.Counter(' in text:
            source = text
            break
    if source is None:
        pytest.skip('no pre-rewrite implementation in recent history')

    handle = tempfile.NamedTemporaryFile('w', suffix='.py', delete=False)
    handle.write(source)
    handle.close()
    spec = importlib.util.spec_from_file_location('features_before',
                                                  handle.name)
    before = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(before)

    from lgref.experiments.features import mnk as after

    proof = record(certificate.identical('features.mnk', before.mnk,
                                         after,
                                         mnk_positions(60)))
    assert proof.kind == 'IDENTICAL' and proof.checked == 60


def _previous_gdl_module():
    """The `gdl.py` from before #286, from git, or None."""
    import importlib.util
    import subprocess
    import tempfile

    root = os.path.join(os.path.dirname(__file__), '..', '..')
    log = subprocess.run(
        ['git', 'log', '--format=%H', '-n', '40', '--',
         'lgref/experiments/gdl.py'],
        cwd=root, stdout=subprocess.PIPE, timeout=120)
    for commit in log.stdout.decode().split():
        blob = subprocess.run(
            ['git', 'show', '{0}:lgref/experiments/gdl.py'.format(commit)],
            cwd=root, stdout=subprocess.PIPE, timeout=120)
        text = blob.stdout.decode()
        if text and 'def nature_turn' not in text:
            handle = tempfile.NamedTemporaryFile('w', suffix='.py',
                                                 delete=False)
            handle.write(text)
            handle.close()
            spec = importlib.util.spec_from_file_location('gdl_before',
                                                          handle.name)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module
    return None


def _protocol_trace(make, path, seed, plies=40):
    """Everything the protocol answers along one seeded game."""
    from ggp.game import GGPGame

    rng = random.Random(seed)
    game = make(GGPGame.from_file(path))
    trace = []
    for _ply in range(plies):
        clone = game.copy()
        turns = game.get_all_legal_turns()
        trace.append((game.current_player, turns, game.is_game_over(),
                      game.winner, sorted(game.state, key=repr),
                      clone.current_player, clone.get_all_legal_turns()))
        if not turns:
            break
        game.execute_turn(rng.choice(turns))
    return trace


def test_gdl_game_nature_and_views_are_confined():
    """CONFINED: on every description without a `random` role the
    protocol answers exactly what it did before #286."""
    from lgref.experiments import gdl

    before = _previous_gdl_module()
    if before is None:
        pytest.skip('no pre-#286 gdl.py in recent history')
    games = os.path.join(os.path.dirname(__file__), '..', 'identify',
                         'testgames')
    outside = [(name, seed)
               for name in ('nim', 'corridor', 'tictactoe',
                            'kriegtictactoe')
               for seed in range(6)]

    def effect(case):
        name, seed = case
        path = os.path.join(games, name + '.gdl')
        was = _protocol_trace(before.GdlGame, path, seed)
        # The trace copies the game at every ply, which the HOST's game
        # of a GDL-II description refuses (#447); a private simulation
        # answers the same protocol and may be copied.
        now = _protocol_trace(lambda ggp: gdl.GdlGame(ggp, private=True),
                              path, seed)
        return 0 if was == now else 1

    proof = record(certificate.confined(
        'GdlGame draws nature and records percept views', effect,
        outside))
    assert proof.kind == 'CONFINED' and proof.checked == 24


def test_futility_removal_is_an_unsound_premise():
    """UNSOUND. Futility pruning assumes a quiet move cannot change the
    score. In a game whose only act is placing a stone, every move
    changes it -- so the premise is false and removing the guard costs
    nothing that was correctly gained."""
    from lgref.experiments.search import has_tactical_turns

    def premise_holds(game):
        """Does this game have the quiet/forcing distinction?"""
        return has_tactical_turns(game.get_all_legal_turns())

    proof = record(certificate.unsound('futility pruning in m,n,k',
                                       premise_holds,
                                       mnk_positions(30)))
    assert proof.kind == 'UNSOUND'

    # And it DOES hold for the case study, so nothing is removed there.
    from experiments.variants import make_engine
    engine = make_engine('full', max_turns=40)
    assert has_tactical_turns(engine.get_all_legal_turns()) is True


def test_late_move_reduction_removal_is_an_unsound_premise():
    """UNSOUND. LMR searches late-ordered moves shallower, on the
    premise that a late move is probably bad. That is a claim about the
    ORDERING, and in a game with no captures the ordering is killers
    and history alone.

    Measured on 9x9 k=5 over 116 positions: the best move sits at mean
    position 0.528 where 0.5 is no information, reaches the first
    quarter 6.0% of the time against a 25% chance baseline, and falls
    in the reduced region 97.4% of the time. The premise is not weak
    here, it is false.

    The premise checked below is the same capability futility rests on,
    because it is the same missing distinction -- and it HOLDS for the
    case study, where captures order the list, so nothing is removed
    there.
    """
    from lgref.experiments.search import has_tactical_turns

    def premise_holds(game):
        return has_tactical_turns(game.get_all_legal_turns())

    proof = record(certificate.unsound('late move reduction in m,n,k',
                                       premise_holds,
                                       mnk_positions(30)))
    assert proof.kind == 'UNSOUND'


def test_the_case_study_still_reduces_and_prunes():
    """Both removals are m,n,k-only. A change that quietly turned off
    an optimisation in the other game would be a regression nobody
    asked for."""
    from experiments.variants import make_engine
    from lgref.experiments.search import Searcher

    engine = make_engine('full', max_turns=40)
    searcher = Searcher(lambda state, who: 0.5, max_depth=3, quiescence=0, use_tt=False)
    searcher.choose_turn(engine.get_all_legal_turns(), engine)
    assert searcher.reductions > 0, (
        'late move reduction stopped firing in the case study')


def test_reduce_turns_and_quiescence_are_not_live_in_mnk():
    """THE OTHER TWO HEURISTICS, checked and found inert rather than
    unsound -- which is a different finding and worth recording as one.

    `reduce_turns` is injected and the m,n,k window never injects it.
    Quiescence is passed 0 there, and even if it were not, a position
    with no tactical turns returns its standing value immediately. So
    neither needs removing: neither runs.
    """
    import inspect

    import lgref.play_mnk as play
    from lgref.experiments.search import Searcher

    window = inspect.getsource(play.play_window)
    maker = inspect.getsource(play.make_player)
    assert 'reduce_turns' not in window and 'reduce_turns' not in maker
    assert 'quiescence=0' in maker

    signature = inspect.signature(Searcher.__init__)
    assert signature.parameters['reduce_turns'].default is None


def test_the_move_clock_is_an_unsound_premise():
    """UNSOUND. A per-move wall clock is the operation "stop deepening
    and answer with what you have", and its premise is that the GAME
    imposes a real-time constraint.

    Neither game here does. Both are bounded in PLIES: m,n,k ends when
    the board fills, Royal Chess when both royals fall or the turn cap
    is reached. The game description carries no time term at all, and
    the engines never read a clock to decide anything. So the premise
    fails on every case, and a number of seconds is a hand-supplied
    intervention that changes what the agent plays -- bias, by this
    project's own definition.

    DISCHARGED THREE WAYS, because "the rules say nothing about time"
    is the kind of claim that is easy to assert and worth checking:
    against the official game description, against the engines'
    termination predicates, and against the shipped defaults.
    """
    import inspect
    import io as _io
    import os
    import re

    import lgref.play_mnk as play
    from game import Game
    from lgref.experiments import features
    from lgref.experiments.mnk import MNK
    from lgref.experiments.search import Searcher

    here = os.path.dirname(__file__)
    gdl = os.path.join(here, '..', '..', 'docs', 'gdl', 'integrated.gdl')

    def reads_a_clock(source):
        """Does this code consult real time to decide anything?

        A CALL, not a substring. Looking for `time.` matched the
        comment "no implicit branching at execution time", which is
        prose about the engine and not a clock read -- the second false
        positive this check produced, and the certifier refused both
        rather than waving them through.
        """
        return bool(re.search(
            r'\b(time\.(time|monotonic|perf_counter)|perf_counter\s*\('
            r'|datetime\.|timeit)', source))

    def premise_the_game_constrains_move_time(case):
        """True if this case supplies a time constraint from the rules."""
        if case == 'game description':
            # The OFFICIAL dialect is infix HRF; the prefix file is
            # outdated and is not read here.
            #
            # WORD BOUNDARIES MATTER, and the first version of this
            # check got it wrong: a bare `time(` matched
            # `would_repeat_third_time(`, which is the repetition
            # rule's COUNT and has nothing to do with wall time. A
            # premise check that fires on a substring would have
            # refused this change for the wrong reason.
            text = _io.open(gdl, encoding='utf-8').read().lower()
            return bool(re.search(
                r'(?<![a-z_])(clock|wall_?time|elapsed|deadline|timeout'
                r'|seconds?|millisecond|time)\s*\(', text))
        if case == 'mnk termination':
            return reads_a_clock(inspect.getsource(MNK.is_game_over)
                                 + inspect.getsource(MNK))
        if case == 'royal chess termination':
            from engine import GameEngine
            return reads_a_clock(
                inspect.getsource(GameEngine.is_game_over))
        raise AssertionError(case)

    proof = record(certificate.unsound(
        'the move clock in a game whose rules have none',
        premise_the_game_constrains_move_time,
        ('game description', 'mnk termination',
         'royal chess termination')))
    assert proof.kind == 'UNSOUND'

    # AND THE OPERATION IS GONE ENTIRELY, not merely defaulted off. A
    # premise that fails while the operation still runs is an essay,
    # and a switch somebody can turn back on is still the operation.
    assert not hasattr(Searcher(lambda _g, _p: 0.5), 'budget')
    for subject in (Searcher.__init__, features.load_royal_chess_searcher,
                    play.make_player):
        assert 'budget' not in inspect.signature(subject).parameters, (
            '{0} still takes a budget'.format(subject))
    assert not hasattr(Game, 'TD_BUDGET_SECONDS')
    # The plumbing with it: no deadline, no out-of-time exception, no
    # clock test in the node loop, and no partial iteration to guard.
    #
    # CHECKED AGAINST THE CODE, NOT THE PROSE. The first version of
    # this grepped the source text and matched its own explanatory
    # comments, which name every one of these on purpose. The names
    # that matter are the ones the interpreter sees.
    import ast as _ast

    tree = _ast.parse(_io.open(
        os.path.join(os.path.dirname(__file__), '..', 'experiments',
                     'search.py'), encoding='utf-8').read())
    forbidden = {'deadline', '_OutOfTime', 'abandoned', 'budget'}
    seen = set()
    for node in _ast.walk(tree):
        if isinstance(node, _ast.Name):
            seen.add(node.id)
        elif isinstance(node, _ast.Attribute):
            seen.add(node.attr)
        elif isinstance(node, _ast.arg):
            seen.add(node.arg)
        elif isinstance(node, _ast.keyword) and node.arg:
            seen.add(node.arg)
        elif isinstance(node, (_ast.ClassDef, _ast.FunctionDef)):
            seen.add(node.name)
    leftover = sorted(forbidden & seen)
    assert not leftover, (
        'the searcher still refers to {0} in code -- the clock plumbing '
        'is not fully removed'.format(leftover))
    assert 'time' not in {alias.name
                          for node in _ast.walk(tree)
                          if isinstance(node, _ast.Import)
                          for alias in node.names}, (
        'the searcher still imports `time`')

    # AND THE POSITIVE HALF OF THE SAME CLAIM: what the rules DO bound
    # the game by. Showing no clock is read is weaker than showing
    # what is read instead.
    from engine import GameEngine
    over = inspect.getsource(GameEngine.is_game_over)
    assert 'turn_number' in over and 'max_turns' in over, over
    board = MNK(m=4, n=4, k=3)
    assert len(board.get_all_legal_turns()) == 16, (
        'm,n,k is bounded by the cells on the board, which is a count '
        'of plies and not a span of seconds')


def _royal_chess_clock_cases():
    """Royal Chess positions, with everything the case study's searcher
    needs to be rebuilt on either implementation."""
    import json
    import random

    from experiments.variants import make_engine
    from lgref.experiments.bootstrap import normalise, value
    from lgref.experiments.discover import differentials
    from lgref.experiments.features import (capture_ranker, royal_chess,
                                            royal_chess_tactical)

    path = os.path.join(os.path.dirname(__file__), '..', 'weights',
                        'td_royal_chess.json')
    if not os.path.exists(path):
        return []
    payload = json.load(open(path))
    weights, scales = payload['weights'], payload.get('scales', {})

    def evaluate(engine, perspective):
        raw = differentials(royal_chess(engine), perspective)
        return value(weights, normalise(raw, dict(scales), update=False))

    spec = {'evaluate': evaluate,
            'ranker': capture_ranker(weights, scales),
            'is_tactical': royal_chess_tactical}
    rng = random.Random(11)
    out = []
    for plies in (0, 6, 12, 18, 26, 34, 44):
        engine = make_engine('full', max_turns=400)
        ok = True
        for _ply in range(plies):
            turns = engine.get_all_legal_turns()
            if not turns or engine.is_game_over():
                ok = False
                break
            engine.execute_turn(rng.choice(turns))
        if not ok or engine.is_game_over():
            continue
        out.append((engine, engine.get_all_legal_turns(),
                    ('royal', spec)))
    return out


def test_removing_the_clock_plumbing_is_identical():
    """IDENTICAL. The clock was removed outright at the reviewer's
    instruction, so the licence is that the searcher without it decides
    exactly what the searcher with it decided when no budget was set.

    Compared against the PRE-REMOVAL implementation loaded from git,
    not against a reading of the diff -- the same discipline the
    extraction rewrite got.

    The premise is unusually clean: with no finite budget, every
    deadline test in the old code was `time.time() >= float('inf')`,
    which is never true, so those branches were dead. This proves it
    rather than asserting it, and it also re-establishes the property
    the removal rested on -- that a clock could only ever take depth
    AWAY, never add it.
    """
    import importlib.util
    import random
    import subprocess
    import tempfile

    root = os.path.join(os.path.dirname(__file__), '..', '..')
    log = subprocess.run(
        ['git', 'log', '--format=%H', '-n', '40', '--',
         'lgref/experiments/search.py'],
        cwd=root, stdout=subprocess.PIPE, timeout=120)
    source = None
    for commit in log.stdout.decode().split():
        blob = subprocess.run(
            ['git', 'show', '{0}:lgref/experiments/search.py'.format(
                commit)], cwd=root, stdout=subprocess.PIPE, timeout=120)
        text = blob.stdout.decode()
        if 'class _OutOfTime' in text and 'budget=None' in text:
            source = text
            break
    if source is None:
        pytest.skip('no pre-removal searcher in recent history')

    handle = tempfile.NamedTemporaryFile('w', suffix='.py', delete=False)
    handle.write(source)
    handle.close()
    spec = importlib.util.spec_from_file_location('search_before',
                                                  handle.name)
    before = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(before)

    from lgref.experiments.mnk import MNK
    from lgref.experiments.search import Searcher

    def flat(_engine, _perspective):
        return 0.5

    rng = random.Random(5)
    cases = []
    for (m, n, k) in ((5, 5, 4), (9, 9, 5), (13, 13, 5)):
        for marks in (0, 4, 20):
            game = MNK(m=m, n=n, k=k)
            for _ply in range(marks):
                turns = game.get_all_legal_turns()
                if not turns or game.is_game_over():
                    break
                game.execute_turn(rng.choice(turns))
            turns = game.get_all_legal_turns()
            if len(turns) < 2:
                continue
            cases.append((game, turns, (m, n, marks)))
    assert len(cases) >= 8, len(cases)

    def run(module, case):
        game, turns, where = case
        cls = module.Searcher if module is not None else Searcher
        if isinstance(where, tuple) and where and where[0] == 'royal':
            kwargs = where[1]
            searcher = cls(kwargs['evaluate'], kwargs['ranker'],
                           max_depth=3, quiescence=2,
                           is_tactical=kwargs['is_tactical'])
        else:
            searcher = cls(flat, max_depth=3, quiescence=0)
        chosen = searcher.choose_turn(turns, game)
        return (repr(chosen), searcher.depth_reached, searcher.nodes)

    def old_choice(case):
        return run(before, case)

    def new_choice(case):
        return run(None, case)

    # THE CASE STUDY TOO, not only m,n,k. The reviewer asked for the
    # Royal Chess player to stay competent, and "the same player" is
    # the strongest form of that: same move, same depth, same node
    # count, on positions from the opening to 44 plies in.
    cases += _royal_chess_clock_cases()

    proof = record(certificate.identical('the move clock plumbing',
                                         old_choice, new_choice, cases))
    assert proof.kind == 'IDENTICAL'
    assert len(cases) >= 14, (
        'both games must be covered, got {0} cases'.format(len(cases)))

    # AND THE PROPERTY THE REMOVAL RESTED ON, re-established against
    # the implementation that still had a clock: it could only ever
    # take depth away.
    for game, turns, where in cases:
        if isinstance(where, tuple) and where and where[0] == 'royal':
            continue          # the reducer property is shown on m,n,k
        free = before.Searcher(flat, max_depth=3, quiescence=0)
        free.choose_turn(turns, game)
        assert free.depth_reached == 3, free.depth_reached
        for budget in (0.05, 0.5):
            clocked = before.Searcher(flat, max_depth=3, budget=budget,
                                      quiescence=0)
            clocked.choose_turn(turns, game)
            assert clocked.depth_reached <= free.depth_reached, (
                'a {0}s clock reached depth {1} where no clock reached '
                '{2} at {3} -- the clock was not only a reducer and the '
                'removal needed a different argument'.format(
                    budget, clocked.depth_reached, free.depth_reached,
                    where))


def test_thinking_off_the_ui_thread_is_identical():
    """IDENTICAL. The m,n,k window's search moved onto a worker so the
    event loop keeps running; the licence is that it plays the same
    move, with the same reported depth and the same grade.

    `advance()` is kept as the composition of begin/poll/land rather
    than as a second implementation, so there is one search path and
    the two routes cannot drift. This compares them anyway, because
    "they share code" is not the same claim as "they agree".

    AND THE ORDER OF THESE TWO CHANGES IS NOT ARBITRARY. Under a wall
    clock the routes DID disagree -- same move, "depth 2" blocking and
    "depth 1" in the background, because the drawing loop competes for
    the interpreter lock and the clock fired a ply earlier. So this
    certificate only exists because the clock went first.
    """
    import lgref.play_mnk as play

    captured = {}

    def probe(api):
        api['rebuild']()
        api['state']['screen'] = 'play'
        rows = []
        # Above `GRADE_CELL_LIMIT`, so the exponential solver stays
        # switched off -- it costs 7.7 s at 15 empty cells on 5x5.
        for _ply in range(3):
            if api['game'][0].is_game_over():
                break
            before = list(api['game'][0].cells)
            if not api['advance']():
                break
            blocking = (api['played'][-1], api['state']['note'])
            while api['game'][0].cells != before:
                if not api['undo']():
                    break
            if api['game'][0].cells != before:
                break
            api['state']['auto'] = True
            if not api['begin_think']():
                break
            spun = 0
            deadline = time.time() + 120
            while not api['thinking_done']():
                api['draw']()
                spun += 1
                assert time.time() < deadline, 'the worker never finished'
            assert api['land_think']()
            rows.append((blocking,
                         (api['played'][-1], api['state']['note'])))
        captured['rows'] = rows
        return True

    brain = play.Brain(rounds=1, games=2, seed=1, use_td_leaf=False,
                       depth=2, train_budget=1.0)
    play.play_window(5, 5, 4, brain, 2,
                     {play.FIRST: 'td', play.SECOND: 'td'}, probe=probe)
    rows = captured.get('rows') or []
    assert len(rows) >= 3, rows

    proof = record(certificate.identical(
        'm,n,k window thinking off the UI thread',
        lambda row: row[0], lambda row: row[1], rows))
    assert proof.kind == 'IDENTICAL'

    # AND THE DEFAULT REALLY IS THE BACKGROUND ROUTE, not just an
    # available one. A seam that proves a path nobody takes proves
    # nothing.
    import inspect

    loop = inspect.getsource(play.play_window)
    assert '_begin_think()' in loop and '_land_think()' in loop
    # AND THERE IS NO CLOCK LEFT TO REINTRODUCE THE DISAGREEMENT. With
    # one, the two routes reached different depths from the same
    # position and this certificate did not exist.
    assert 'move_budget' not in inspect.signature(
        play.play_window).parameters


def test_the_exact_grade_is_off_the_move_critical_path():
    """IDENTICAL. `grade` runs an exact solver and used to run after
    the move was already chosen, so the move could not APPEAR until the
    label did -- 8.98 s on a full 4x4 board, which is the board this
    window opens at.

    The licence is that the move played and the note ONCE THE VERDICT
    HAS LANDED are the same strings as before. Only the moment the
    label appears changes, and a test asserts it appears later rather
    than taking that on trust.
    """
    import lgref.play_mnk as play

    captured = {}

    def probe(api):
        api['rebuild']()
        api['state']['screen'] = 'play'
        # DOWN TO ELEVEN EMPTY CELLS FIRST, so the grader actually
        # fires (0.01 s at twelve empty against 8.98 s on a full
        # board). X on 0,4,12 and O on 1,2 is three apiece with no
        # three in a row on a 4-wide grid.
        for move in (0, 1, 4, 2, 12):
            if move in api['game'][0].get_all_legal_turns():
                api['commit'](move)
        if api['game'][0].is_game_over():
            return True
        before = list(api['game'][0].cells)
        if not api['advance']():
            return True
        blocking = (api['played'][-1], api['state']['note'])
        while api['game'][0].cells != before:
            if not api['undo']():
                break
        if api['game'][0].cells != before:
            return True
        api['state']['auto'] = True
        if not api['begin_think']():
            return True
        deadline = time.time() + 120
        while not api['thinking_done']():
            api['draw']()
            assert time.time() < deadline
        assert api['land_think']()
        captured['before_verdict'] = api['state']['note']
        while api['judging']['thread'] is not None:
            api['draw']()
            api['land_judge']()
            assert time.time() < deadline
        captured['rows'] = [(blocking,
                             (api['played'][-1], api['state']['note']))]
        return True

    brain = play.Brain(rounds=1, games=2, seed=1, use_td_leaf=False,
                       depth=2, train_budget=1.0)
    play.play_window(4, 4, 3, brain, 2,
                     {play.FIRST: 'td', play.SECOND: 'td'}, probe=probe)
    rows = captured.get('rows') or []
    assert rows, 'the graded path was never reached'

    # The grader did run, so this is not a vacuous comparison.
    assert 'optimal' in rows[0][0][1] or 'any move' in rows[0][0][1], rows
    # And it ran AFTER the move was shown.
    early = captured.get('before_verdict', '')
    assert 'optimal' not in early and 'any move' not in early, (
        'the verdict was in the note the moment the move landed, so it '
        'is still on the critical path: {0!r}'.format(early))

    proof = record(certificate.identical(
        'the exact grade on the move critical path',
        lambda row: row[0], lambda row: row[1], rows))
    assert proof.kind == 'IDENTICAL'


def test_the_default_depth_read_from_the_board_is_monotone():
    """MONOTONE, on two quantities at once, both measured against the
    player as it shipped BEFORE this session: `--depth 3` with a
    5-second clock.

      depth completed   D(board) >= the depth the clocked player
                        delivered, at every position on that board
      worst move time   <= the clock's own budget

    The first discharges from one control-flow fact plus the cap: the
    clocked player could not exceed min(3, whatever fits in 5 s),
    because every deadline test in the search is a `break` and
    `max_depth` capped it at 3. So choosing D as exactly that maximum
    makes the invariant an equality, and the cap is what keeps "deeper
    is obviously better" out of the argument -- depth 4 fits to 9x9 and
    is deliberately NOT taken.

    The second discharges from the measured table.
    """
    import lgref.play_mnk as play

    #: Worst-case seconds a move, no clock, shipped evaluation and
    #: shipped search settings. Measured 2026-10-25 on a quiet machine;
    #: an earlier table taken under four concurrent jobs was 2-3x
    #: higher and is superseded.
    COST = {
        (5, 5): {2: 0.00, 3: 0.03, 4: 0.07},
        (7, 7): {2: 0.01, 3: 0.17, 4: 0.88},
        (9, 9): {2: 0.04, 3: 0.48, 4: 2.76},
        (13, 13): {2: 0.15, 3: 4.02, 4: 17.03},
        (19, 19): {2: 1.35, 3: 46.70, 4: 218.83},
    }
    OLD_BUDGET, OLD_MAX_DEPTH = 5.0, 3

    rows = []
    for (m, n), costs in sorted(COST.items()):
        # What the clocked player actually delivered: the deepest
        # iteration that fitted, never more than its `max_depth`.
        fitted = [d for d in sorted(costs) if costs[d] <= OLD_BUDGET]
        delivered = min(OLD_MAX_DEPTH, max(fitted) if fitted else 1)
        chosen = play.affordable_depth(m, n)
        rows.append(((m, n), delivered, chosen, costs.get(chosen)))

    for board, delivered, chosen, seconds in rows:
        assert chosen >= delivered, (
            'on {0} the default is depth {1} where the clocked player '
            'delivered {2} -- that is a REDUCTION and the invariant '
            'does not hold'.format(board, chosen, delivered))
        assert chosen <= OLD_MAX_DEPTH, (
            'on {0} the default rose to {1}, which is the "deeper is '
            'better" argument this is not allowed to use'.format(
                board, chosen))
        assert seconds is not None and seconds <= OLD_BUDGET, (
            'on {0} depth {1} costs {2}s against the clock budget of '
            '{3}s'.format(board, chosen, seconds, OLD_BUDGET))

    proof = record(certificate.monotone(
        'the default depth is read from the board',
        lambda _case, depth: depth,
        lambda case: case[1],          # before: the depth DELIVERED
        lambda case: case[2],          # after:  the depth now chosen
        rows))
    assert proof.kind == 'MONOTONE'

    # NOT A VACUOUS PROOF, and this is the part that shows the baseline
    # is doing work. Against the depth that was CONFIGURED (3 on every
    # board) rather than the depth the clock DELIVERED, the same
    # certificate must FAIL -- 19x19 goes 3 -> 2. The whole argument
    # turns on which of those two is the honest baseline, so a test
    # that cannot tell them apart proves nothing.
    with pytest.raises(certificate.NotCertified):
        certificate.monotone(
            'the default depth against the CONFIGURED one',
            lambda _case, depth: depth,
            lambda _case: OLD_MAX_DEPTH,
            lambda case: case[2],
            rows)

    # AND IT IS GENERAL OVER THE BOARD, not a lookup of the sizes that
    # happen to have been measured -- the cell count is the branching
    # factor in this game, so an unmeasured board still lands in a band.
    assert play.affordable_depth(15, 15) in (2, 3)
    assert play.affordable_depth(4, 4) == 3
    assert play.affordable_depth(20, 20) == 2
    # The cap is a parameter, so a caller who has earned a deeper
    # default can ask for one rather than editing the table.
    assert play.affordable_depth(5, 5, cap=4) == 3


def test_the_texture_cache_renders_identical_pixels():
    """IDENTICAL, in the strongest form available: the rendered frame
    is compared PIXEL FOR PIXEL against the uncached renderer.

    `show_pieces` used to call `pygame.image.load(piece.texture)` for
    every piece on every frame -- a PNG decode from disk, thirty-two
    times a frame -- plus a load and a `smoothscale` for every overlay.
    That was 5.57 ms of a 5.15 ms frame, and the frame rose to 47.75 ms
    while a search was running, because the search thread and the
    drawing loop then both want a whole core. A key press waits behind
    the current frame, so the frame cost IS the input latency.

    RENDERED TWICE WITH THE CACHE AS WELL, which catches the failure a
    cache of mutable objects actually has: if anything drew on a cached
    surface, the second frame would differ from the first.
    """
    import game as game_module
    from game import Game

    pygame.display.set_mode((880, 880))
    screen = pygame.display.get_surface()

    def render(subject):
        subject.show_bg(screen)
        subject.show_last_move(screen)
        subject.show_moves(screen)
        subject.show_jump_capture_targets(screen)
        subject.show_coordinates(screen)
        subject.show_pieces(screen)
        subject.show_hover(screen)
        return pygame.image.tostring(screen, 'RGBA')

    def rearrange(subject, step):
        """A different position to render, without needing legal moves.

        The pixels are what is under test, so the board only has to
        CHANGE -- it does not have to change legally. Overlay-producing
        flags are toggled too, because the overlay path is the one that
        also caches a `smoothscale`.
        """
        squares = subject.board.squares
        source = squares[1][step % 8]
        target = squares[4][(step * 3) % 8]
        target.piece, source.piece = source.piece, target.piece
        for row in (0, 7):
            for col in range(8):
                piece = squares[row][col].piece
                if piece is None:
                    continue
                for flag in ('invulnerable', 'is_royal', 'transformed'):
                    if hasattr(piece, flag):
                        setattr(piece, flag, bool(step % 2))

    subject = Game()
    frames = []
    for _ply in range(4):
        # Cached, twice -- a mutated cache shows up as a difference
        # between two renders of the same position.
        first = render(subject)
        second = render(subject)
        assert first == second, (
            'two renders of one position differ, so something is '
            'drawing on a cached surface')
        # And against a renderer that decodes every texture afresh.
        game_module.clear_texture_cache()
        fresh = render(subject)
        assert fresh == first, (
            'the cached frame differs from a freshly decoded one')
        frames.append((first, fresh))
        rearrange(subject, _ply)

    assert len(frames) == 4, len(frames)
    # AND THE POSITIONS WERE ACTUALLY DIFFERENT, or four identical
    # frames would "pass" while testing one.
    assert len(set(first for first, _ in frames)) > 1, (
        'every frame rendered the same pixels, so the comparison only '
        'covered one position')

    proof = record(certificate.identical(
        'the per-frame texture decode',
        lambda pair: pair[1], lambda pair: pair[0], frames))
    assert proof.kind == 'IDENTICAL'

    # The cache is actually being used, or this test proves nothing
    # about the thing that was slow.
    game_module.clear_texture_cache()
    render(subject)
    assert game_module._TEXTURES, 'nothing was cached'
    import inspect
    body = inspect.getsource(Game.show_pieces)
    assert 'pygame.image.load' not in body, (
        'show_pieces still decodes a texture per frame')
    assert 'load_texture' in body


def test_the_threat_tie_break_is_structurally_inert():
    """NOT A CLASS, A FACT -- and the fact that stopped a change.

    §1a of `docs/candidate-designs.md` says the tie-break's THREAT
    level is admissible: CONFINED to ties, and MONOTONE on the
    active-move rate. Both premises do hold. It still does not ship,
    because it can never act.

    THE TWO CONDITIONS ARE DISJOINT, AND THE RULES MAKE THEM SO. A move
    is "active" only if it takes some winning configuration to k-1
    marks or removes one that is already there, which needs k-2 marks
    already standing in a single line. A tie at the root happens only
    while the line counts have not yet separated the candidates --
    which is the first few plies, before any line can hold k-2. So:

        board      marks   tied at the max   active among them
        19x19 k5       0               121                   0
        19x19 k5       2               103                   0
        19x19 k5       4               117                   0
        19x19 k5       8+              1-2                   0
        13x13 k5     0-2             24-25                   0
        13x13 k5      24+              1-2                 1-2

    Measured with the REAL root values at the played depth, full window
    -- a first attempt used a one-ply proxy, and backed-up minimax
    values are coarser, so the proxy could have understated ties.
    Zero positions of 66 across four boards had a tie containing both
    an active move and an inactive one.

    WHICH MEANS THE RECORD WAS WRONG. `tie_breaker`'s docstring credited
    the threat level with recovering a 0.8-point midgame tempo loss
    that the centrality level had caused. It cannot have: it never
    fires. That tempo movement was seed noise, and the docstring now
    says so.

    A certified change that does nothing is not an improvement -- the
    same conclusion §3 reached about the intersection boulder.
    """
    import random

    import lgref.play_mnk as play
    from lgref.experiments.mnk import MNK
    from lgref.experiments.search import Searcher
    from lgref.experiments.undo import supports_undo

    brain = play.Brain(2, 8, 17, False, 2, train_budget=1.0)
    rng = random.Random(5)
    examined = can_act = big_ties = 0
    for (m, n, k) in ((9, 9, 5), (13, 13, 5)):
        evaluate = brain.evaluation(m, n, k)
        for marks in (0, 2, 4, 14, 24):
            game = MNK(m=m, n=n, k=k)
            for _ply in range(marks):
                turns = game.get_all_legal_turns()
                if not turns or game.is_game_over():
                    break
                game.execute_turn(rng.choice(turns))
            turns = game.get_all_legal_turns()
            if len(turns) < 2 or game.is_game_over():
                continue
            examined += 1
            searcher = Searcher(evaluate, max_depth=2, quiescence=0)
            searcher.can_undo = supports_undo(game)
            searcher.has_tactics = False
            me = game.current_player
            values = {}
            for turn in turns:
                child = game.copy()
                child.execute_turn(turn)
                if child.is_game_over():
                    values[turn] = (1.0 if child.winner == me
                                    else 0.5 if child.winner is None
                                    else 0.0)
                else:
                    values[turn] = 1.0 - searcher._search(
                        child, 1, 0.0, 1.0, me)
            top = max(values.values())
            tied = [turn for turn in turns if values[turn] == top]
            rank = play.tie_breaker(game)
            actives = sum(1 for turn in tied if rank(turn)[0])
            if len(tied) > 2:
                big_ties += 1
                assert actives == 0, (
                    'a {0}-way tie at {1} marks on {2}x{3} contained {4} '
                    'active moves -- the disjointness argument is wrong '
                    'and §1a may be worth shipping after all'.format(
                        len(tied), marks, m, n, actives))
            if 0 < actives < len(tied):
                can_act += 1

    assert examined >= 8, examined
    assert big_ties >= 1, (
        'no multi-way tie was sampled, so the claim that big ties hold '
        'no active moves was not actually tested')
    assert can_act == 0, (
        'the threat tie-break could act in {0} of {1} positions, so it '
        'is NOT inert and §1a should be reconsidered'.format(
            can_act, examined))


def test_capping_the_redraw_loop_is_monotone():
    """MONOTONE on two quantities, against the loop as it was.

      frames the display can show   unchanged -- a display refreshes
                                    about 60 times a second and
                                    discards the rest, so 353 fps and
                                    60 fps are the same picture
      search wall time per move     DOWN, measured

    The 293 frames a second the cap removes are not an improvement
    being traded away; they are work whose output nobody can see, paid
    for with a core taken from the search through the interpreter lock.

    THE EVIDENCE THAT THIS WAS THE REPORTED FAULT: the m,n,k window has
    always capped its loop (`pygame.time.wait(16)`) and its frame cost
    does not degrade while the computer thinks -- 0.38 ms idle AND
    busy. Royal Chess did not cap, and its keys were reported laggy.
    The two windows differed in exactly this respect.
    """
    import os
    import statistics
    import threading
    import time as _time

    import main as mainloop
    from game import Game

    weights = os.path.join(os.path.dirname(__file__), '..', 'weights',
                           'td_royal_chess.json')
    if not os.path.exists(weights):
        pytest.skip('shipped weights not present')

    from experiments.variants import make_engine
    from lgref.experiments.features import load_royal_chess_searcher

    pygame.display.set_mode((880, 880))
    screen = pygame.display.get_surface()
    view = Game()
    board = view.board

    def frame():
        view.show_bg(screen)
        view.show_last_move(screen)
        view.show_coordinates(screen)
        view.show_pieces(screen)
        view.show_hover(screen)
        board.update_lines_of_sight()
        board.update_threat_squares()
        pygame.display.update()
        pygame.event.get()

    def search_seconds(cap):
        engine = make_engine('full', max_turns=400)
        rng = random.Random(11)
        for _ply in range(8):
            engine.execute_turn(rng.choice(engine.get_all_legal_turns()))
        turns = engine.get_all_legal_turns()
        searcher = load_royal_chess_searcher(weights, max_depth=3)
        state = {'done': False, 'secs': 0.0}

        def work():
            start = _time.time()
            searcher.choose_turn(turns, engine)
            state['secs'] = _time.time() - start
            state['done'] = True

        previous = sys.getswitchinterval()
        sys.setswitchinterval(0.001)
        worker = threading.Thread(target=work, daemon=True)
        worker.start()
        clock = pygame.time.Clock()
        frames = 0
        while not state['done']:
            frame()
            frames += 1
            if cap:
                clock.tick(cap)
        worker.join()
        sys.setswitchinterval(previous)
        return state['secs'], frames

    uncapped, uncapped_frames = search_seconds(0)
    capped, capped_frames = search_seconds(mainloop.Main.FRAMES_PER_SECOND)

    # QUANTITY ONE: frames a display can show. 60 is the floor that
    # matters; anything above it is invisible either way.
    assert capped_frames / max(capped, 0.001) >= 25, (
        'the capped loop managed only {0:.0f} fps, which a person can '
        'see as stutter'.format(capped_frames / max(capped, 0.001)))

    # QUANTITY TWO: what a move costs. Measured 14.92s uncapped against
    # 7.45s capped; the bar is set at 0.85 so a loaded machine does not
    # fail it while a regression to spinning still would.
    assert capped <= uncapped * 0.85, (
        'capping did not give the search its cpu back: {0:.2f}s capped '
        'against {1:.2f}s uncapped'.format(capped, uncapped))

    proof = record(certificate.monotone(
        'the uncapped redraw loop',
        lambda _case, cost: -cost,
        lambda _case: uncapped,
        lambda _case: capped,
        [('royal chess depth 3', uncapped, capped)]))
    assert proof.kind == 'MONOTONE'

    # AND THE OTHER WINDOW ALREADY DID THIS, which is the control.
    import inspect

    import lgref.play_mnk as play

    assert 'pygame.time.wait(16)' in inspect.getsource(play.play_window), (
        'the m,n,k loop no longer caps, so it will acquire the fault '
        'this fixes in Royal Chess')


def test_the_font_cache_renders_identical_pixels():
    """IDENTICAL, in the same form as the texture cache: the rendered
    frame is compared PIXEL FOR PIXEL against the uncached renderer,
    with the dialog OPEN -- which is the state that cost anything.

    Eleven `pygame.font.SysFont` calls lived inside draw functions, so
    each ran on every frame that drew its overlay, and SysFont does a
    font-file lookup and load every call. `show_pgn_dialog` cost
    3.075 ms a frame open against 0.000 ms closed, dropping the loop
    from 613 fps to 131 -- and that dialog is where undo and redo live,
    so it is the frame a key press waits behind while somebody steps
    through a game. Measured after: 0.238 ms.

    RENDERED TWICE WITH THE CACHE AS WELL, because a cache of mutable
    objects fails by being mutated: if anything changed a cached font,
    the second frame would differ from the first.
    """
    import game as game_module
    from game import Game

    pygame.display.set_mode((880, 880))
    screen = pygame.display.get_surface()
    subject = Game()

    def render():
        subject.show_bg(screen)
        subject.show_pieces(screen)
        subject.show_pgn_dialog(screen)
        subject.show_winner(screen)
        return pygame.image.tostring(screen, 'RGBA')

    frames = []
    for state in (False, True):
        subject.pgn_dialog_open = state
        subject.winner = 'white' if state else None
        first = render()
        second = render()
        assert first == second, (
            'two renders of the same state differ, so something is '
            'mutating a cached font (dialog open: {0})'.format(state))
        game_module.clear_font_cache()
        game_module.clear_texture_cache()
        fresh = render()
        assert fresh == first, (
            'the cached frame differs from a freshly loaded one '
            '(dialog open: {0})'.format(state))
        frames.append((first, fresh))
    subject.pgn_dialog_open = False
    subject.winner = None

    assert len(set(first for first, _ in frames)) == 2, (
        'opening the dialog changed nothing on screen, so this test '
        'does not cover the expensive path')

    proof = record(certificate.identical(
        'the per-frame font construction',
        lambda pair: pair[1], lambda pair: pair[0], frames))
    assert proof.kind == 'IDENTICAL'

    # And no draw function builds a font any more.
    import inspect
    import re

    source = inspect.getsource(game_module)
    body = '\n'.join(line for line in source.splitlines()
                      if not line.strip().startswith('#'))
    calls = re.findall(r'pygame\.font\.SysFont\(', body)
    assert len(calls) == 1, (
        '{0} direct SysFont calls remain; only `sys_font` itself may '
        'call it'.format(len(calls)))
    assert 'def sys_font(' in body


def test_the_threat_cache_key_is_complete():
    """IDENTICAL, and a correction to a docstring that claimed it was
    already true.

    `update_threat_squares` caches on the 64 square occupants, and its
    docstring called that a complete key. It is not: the computation
    calls `centre_crossing_blocked`, which reads
    `self.boulder.on_intersection`, and a boulder on the central
    intersection stands on NO square. So boulder-on-intersection and
    boulder-gone shared a key while differing in which diagonals are
    blocked.

    THIS TEST CONSTRUCTS THAT COLLISION rather than assuming it is
    unreachable, then checks the fix changes nothing anywhere else.
    """
    import random as _random

    from experiments.variants import make_engine
    from lgref.experiments.undo import restore, snapshot

    def lists(board):
        return {(sq.row, sq.col): sorted((t.row, t.col)
                                         for t in sq.piece.threat_squares)
                for row in board.squares for sq in row
                if sq.piece is not None}

    def fresh(board):
        board._threat_key = None
        board.update_threat_squares()
        return lists(board)

    # 1. THE COLLISION. Same occupants, boulder on the intersection
    #    versus boulder removed: the two maps must differ, so the key
    #    must differ, so the cache cannot serve one for the other.
    engine = make_engine('full', max_turns=400)
    board = engine.board
    assert board.boulder is not None and board.boulder.on_intersection
    board._threat_key = None
    board.update_threat_squares()
    with_boulder = lists(board)
    key_with = board._threat_key
    saved, board.boulder = board.boulder, None
    board.update_threat_squares()
    without_boulder = lists(board)
    key_without = board._threat_key
    board.boulder = saved
    assert key_with != key_without, (
        'the key cannot tell a boulder on the intersection from no '
        'boulder at all')
    # And the cache really does serve the right one now: asking for the
    # boulder-present board again must not return the other map.
    board.update_threat_squares()
    assert lists(board) == with_boulder

    # 2. IDENTICAL EVERYWHERE ELSE: after every call, through make,
    #    unmake and each bishop lifted off the board the way
    #    `bishop_moves` does, the lists on the pieces equal a fresh
    #    recomputation.
    rng = _random.Random(7)
    cases = []
    for _game in range(4):
        engine = make_engine('full', max_turns=400)
        for _ply in range(rng.randint(5, 40)):
            turns = engine.get_all_legal_turns()
            if not turns or engine.is_game_over():
                break
            board = engine.board
            board.update_threat_squares()
            cases.append((lists(board), fresh(board)))
            for row in board.squares:
                for sq in row:
                    piece = sq.piece
                    if piece is None or type(piece).__name__ != 'Bishop':
                        continue
                    sq.piece = None
                    board.update_threat_squares()
                    cases.append((lists(board), fresh(board)))
                    sq.piece = piece
            turn = rng.choice(turns)
            token = snapshot(engine)
            engine.execute_turn(turn)
            engine.board.update_threat_squares()
            cases.append((lists(engine.board), fresh(engine.board)))
            restore(engine, token)
            engine.execute_turn(turn)
    assert len(cases) > 100, len(cases)

    proof = record(certificate.identical(
        'the single-entry threat cache',
        lambda pair: pair[1], lambda pair: pair[0], cases))
    assert proof.kind == 'IDENTICAL'


def test_the_board_copy_is_identical():
    """IDENTICAL. `copy.deepcopy` became a pickle round-trip for speed;
    the licence is that the copy is the same copy."""
    from game import Game

    game = Game()
    states = []
    for _ in range(12):
        states.append(game._snapshot())

    def by_pickle(snapshot):
        board = game._deep_copy_board(snapshot['board'])
        return board.get_state_hash('white')

    def by_deepcopy(snapshot):
        import copy
        return copy.deepcopy(snapshot['board']).get_state_hash('white')

    proof = record(certificate.identical('Game._deep_copy_board',
                                         by_deepcopy,
                                         by_pickle, states))
    assert proof.checked == 12


def test_jumping_is_identical_to_stepping():
    """IDENTICAL. The jump stopped rebuilding every position it passes
    through; the licence is that it lands in the same place."""
    from game import Game

    def stepping(plies):
        game = Game()
        for _ in range(plies):
            game._history.append(game._snapshot())
        while game.can_undo():
            game.undo()
        return (game.board.get_state_hash(game.next_player),
                game.next_player, len(game._history),
                len(game._redo_stack))

    def jumping(plies):
        game = Game()
        for _ in range(plies):
            game._history.append(game._snapshot())
        game.jump_to_start()
        return (game.board.get_state_hash(game.next_player),
                game.next_player, len(game._history),
                len(game._redo_stack))

    proof = record(certificate.identical('Game.jump_to_start', stepping,
                                         jumping, [3, 7, 12, 20]))
    assert proof.checked == 4


def test_the_cheap_threat_check_is_identical_to_the_general_one():
    """IDENTICAL. The tie-break reads the lines through one position
    instead of rescanning every legal move. It is OFF in the player,
    but the licence is checked anyway, because a switch that is off
    today is a switch somebody turns on."""
    import lgref.play_mnk as play
    from lgref.experiments.mnk import MNK
    from lgref.experiments.validate import threat_count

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

    def general(turn):
        after = game.copy()
        after.execute_turn(turn)
        return (threat_count(after, me) > was_mine
                or threat_count(after, opponent) < was_theirs
                or (after.is_game_over()
                    and getattr(after, 'winner', None) == me))

    def cheap(turn):
        return bool(rank(turn)[0])

    proof = record(certificate.identical('tie_breaker threat level',
                                         general,
                                         cheap,
                                         game.get_all_legal_turns()))
    assert proof.checked > 10


# ---- the rule itself ------------------------------------------------

#: THE CLASS EACH CHANGE WAS DESIGNED TO SATISFY, written down BEFORE
#: the change was built.
#:
#: WHY DECLARED SEPARATELY FROM PROVEN. Checking a certificate after
#: the code exists still lets the argument be chosen to fit whatever
#: the code turned out to do -- "I meant CONFINED, I could only prove
#: MONOTONE, so it is MONOTONE now". That is the same error as reading
#: a quiet gate as a licence, one level up: the conclusion is being
#: fitted to the result instead of the work being fitted to the
#: conclusion.
#:
#: So the class is declared here and PROVEN below, and a mismatch is a
#: failure rather than a relabelling. A change that cannot be proven in
#: the class it was designed for goes back to the design, not to this
#: table.
DECLARED = {
    'features.mnk': 'IDENTICAL',
    'Game._deep_copy_board': 'IDENTICAL',
    'Game.jump_to_start': 'IDENTICAL',
    'tie_breaker threat level': 'IDENTICAL',
    'futility pruning in m,n,k': 'UNSOUND',
    # DECLARED BEFORE THE CODE, 2026-10-24. Late-move reduction
    # searches late-ordered moves shallower, on the premise that a late
    # move is probably bad -- a claim about the ORDERING. Measured on
    # 9x9 k=5 over 116 positions: the best move sits at mean position
    # 0.528 where 0.5 is no information, lands in the first quarter
    # 6.0% of the time where chance is 25%, and sits in the reduced
    # region 97.4% of the time. The premise is not merely weak here, it
    # is false.
    'late move reduction in m,n,k': 'UNSOUND',
    # DECLARED BEFORE THE CODE, 2026-10-25. A per-move WALL CLOCK is an
    # operation -- "stop deepening and answer with what you have" --
    # and it rests on a premise: that the game imposes a real-time
    # constraint, so a shallower completed answer is the right trade.
    #
    # NEITHER GAME HERE IMPOSES ONE. m,n,k's rules bound the game in
    # PLIES, not seconds; Royal Chess's do the same; and the game
    # description contains no time term at all -- there is no `clock`,
    # `time` or `budget` predicate in `docs/gdl/integrated.gdl`, and
    # `is_game_over`/`winner` never read a clock. A 5-second budget is
    # a HAND-SUPPLIED number that changes what the agent plays, which
    # is the project's own definition of bias.
    #
    # So this is the same shape as futility pruning: an operation whose
    # premise the game does not supply. And it is removed the same way
    # -- by DETECTING the capability rather than deleting the code,
    # because a timed match is a real context and the clock is sound
    # there.
    #
    # WHAT IT IS NOT. This is NOT the inadmissible "deeper is better"
    # argument that `docs/strictly-better-method.md` refuses. The
    # configured depth does not change. The clock could only ever
    # REDUCE the completed depth below the configured one -- every
    # deadline test in the search is a `break`, a `raise` or a
    # `complete = False`, never an extension of the loop bound -- so
    # removing it makes the player deliver the depth it was asked for
    # instead of a load-dependent fraction of it.
    'the move clock in a game whose rules have none': 'UNSOUND',
    # DECLARED BEFORE THE CODE, 2026-10-25. The m,n,k window chooses
    # and applies in one call and the UI loop calls it directly, so for
    # the whole search no event is read -- undo, redo, the mode buttons
    # and the close box all do nothing. Royal Chess had exactly this
    # defect and fixed it (`src/ai_controller.py`,
    # `tests/test_async_thinking.py`); m,n,k never got the same
    # treatment, and removing the clock made its freeze longer.
    #
    # IDENTICAL, because the only thing that changes is WHEN the loop
    # reads events: the same searcher runs on the same position and
    # returns the same move, and the same grader grades it.
    #
    # AND IT IS ONLY IDENTICAL BECAUSE THE CLOCK IS GONE. With a wall
    # budget, moving the search onto a worker would have changed its
    # timing -- the GIL hand-off alone cost measured frames in the
    # Royal Chess version -- and therefore its depth, and therefore its
    # move. The certificate would have been unavailable. That is the
    # order these two changes have to happen in, and it is not a
    # coincidence worth leaving unrecorded.
    'm,n,k window thinking off the UI thread': 'IDENTICAL',
    # DECLARED BEFORE THE CODE, 2026-10-25. `grade` runs an exact
    # solver to label the move "(optimal)" or "(NOT optimal)", and it
    # ran after the move was ALREADY CHOSEN -- so the move could not
    # appear until the label did. Measured: 8.98 s on a full 4x4 board,
    # which is the window's own default, 7.72 s at 15 empty cells on
    # 5x5 and over 20 s at 16.
    #
    # The grade is an ANNOTATION, not part of choosing a move. So it
    # comes off the move's critical path: choose, land, show, and fill
    # the verdict in when it arrives.
    #
    # IDENTICAL on what is eventually shown -- the move played and the
    # note once the verdict has landed are the same strings the
    # blocking version produced. Only the moment the label appears
    # changes.
    #
    # NOT "lower GRADE_CELL_LIMIT", which was the obvious move and is
    # a trade: it removes a verdict the window used to show. With the
    # annotation off the critical path the threshold only has to stop a
    # runaway, so it is left alone and nothing is taken away.
    'the exact grade on the move critical path': 'IDENTICAL',
    # DECLARED BEFORE THE CODE, 2026-10-25. Removing the move clock
    # left a real residual: the configured depth was 3 for every board,
    # and on 19x19 k=5 a depth-3 move costs 46.70 s worst case, where
    # the 5-second clock had been quietly delivering depth 2. So the
    # default depth becomes a function of the board.
    #
    # MONOTONE, on TWO quantities at once, both against the player as
    # it shipped before this session (depth 3, 5 s clock):
    #
    #   depth completed   D(board) >= the depth the clocked player
    #                     delivered, at every position on that board
    #   worst move time   <= the clock's own budget
    #
    # Both discharge from the measured table plus one control-flow
    # fact: the clocked player could not exceed min(3, whatever fits in
    # 5 s), because every deadline test is a `break` and `max_depth`
    # capped it at 3. Choosing D(board) as exactly that maximum makes
    # the first invariant an equality and the second a strict decrease
    # on every board measured.
    #
    # WHAT IS NOT CLAIMED: that the move is identical. Where the old
    # clock's last iteration was partial, the answers can differ, and
    # "deeper is better" is not available as an argument here -- which
    # is why D is capped at the old `max_depth` rather than raised to
    # whatever now fits.
    'the default depth is read from the board': 'MONOTONE',
    # DECLARED BEFORE THE CODE, 2026-10-25. Royal Chess key presses are
    # laggy while the computer thinks, and the cause is not the
    # threading -- it is the frame. `show_pieces` calls
    # `pygame.image.load` for EVERY PIECE on EVERY FRAME, a PNG decode
    # from disk, plus a load-and-smoothscale for every overlay.
    #
    # Measured: 5.57 ms of a 5.15 ms frame is `show_pieces`, and the
    # frame goes to 47.75 ms while a search runs, because both threads
    # then want a whole core. A key press waits behind that frame, so
    # the frame cost IS the input latency.
    #
    # MEASURED FIRST, and the obvious knobs were measured and REFUSED:
    # a 16 ms frame limiter makes it WORSE (69.0 ms against 47.7 ms),
    # and a 0.2 ms switch interval buys the median (14.7 ms) but costs
    # the search 41% of its wall time and worsens the tail. Neither is
    # the fix. Making the frame cheap is.
    #
    # IDENTICAL, and in the strongest available form: the rendered
    # frame is compared PIXEL FOR PIXEL against the uncached renderer.
    # A texture path's file does not change while the window is open
    # and a smoothscale to a fixed size is deterministic, so a cache
    # returns the same pixels by construction -- but the licence is the
    # comparison, not the reasoning.
    'the per-frame texture decode': 'IDENTICAL',
    # DECLARED BEFORE THE CODE, 2026-10-25, at the reviewer's
    # instruction: "the clock was never a good idea in the first place
    # because it only took away from the depth and unnecessarily
    # introduced lots of bias and error-prone bugs with the evaluation
    # and whatnot. It should be off, so you should remove it now."
    #
    # So the plumbing goes, not just the default. Out: the `budget`
    # parameter, the deadline threaded through `_root`, `_search` and
    # `_quiesce`, the `_OutOfTime` exception, the `nodes % 32` clock
    # test, and the partial-iteration guard with its `abandoned`
    # counter.
    #
    # IDENTICAL, and the premise is unusually clean: with no finite
    # budget anywhere, every one of those tests is
    # `time.time() >= float('inf')`, which is never true. The branches
    # are DEAD, and removing dead branches cannot change a decision.
    # Discharged by comparing chosen moves and node counts against the
    # pre-removal implementation recovered from git.
    #
    # NOTE WHAT THIS GIVES UP, since it was argued the other way
    # earlier in this session: a timed match can no longer be run
    # without putting a clock back. The reviewer weighed that and chose
    # removal, and the record says so rather than pretending the trade
    # was free.
    'the move clock plumbing': 'IDENTICAL',
    # DECLARED BEFORE THE CODE, 2026-10-25. The reviewer: "key presses
    # are lagging again in Royal Chess ... the only thing that should
    # take time is the computer thinking, and it should not interrupt
    # the response speed of anything else".
    #
    # THE CAUSE IS NOT THE FRAME, IT IS THE TUG OF WAR. The loop redraws
    # at 353 fps even when nothing on screen changed, so the drawing
    # thread and the search thread fight over one interpreter lock.
    # Measured, median of three runs of one depth-3 search:
    #
    #     no UI thread at all          6.86 s
    #     spinning, uncapped (today)  14.92 s   353 fps
    #     capped at 60 fps             7.45 s    51 fps
    #     capped at 30 fps             6.91 s    26 fps
    #
    # The spinning costs the computer 2.2x on EVERY move. Headless key
    # latency read 0.0 ms precisely BECAUSE the drawing thread was
    # winning that fight; on a real display, where a frame also pays
    # vsync and a window-server round trip, it loses.
    #
    # MONOTONE, on the quantity that is actually observable: FRAMES THE
    # DISPLAY CAN SHOW. A display refreshes about sixty times a second
    # and discards the rest, so 353 fps and 60 fps are the same picture
    # -- the 293 extra frames are not an improvement being traded away,
    # they are work whose output nobody can see. Against that quantity
    # the cap loses nothing, and the search's wall time per move halves.
    #
    # NOT A FREE LUNCH, STATED: at 60 fps a key press waits up to one
    # frame period, 16.7 ms, where before it waited up to 2.8 ms. Both
    # are far below what a person perceives in an input echo, and the
    # 2.8 ms was bought by making the computer twice as slow.
    'the uncapped redraw loop': 'MONOTONE',
    # DECLARED BEFORE THE CODE, 2026-10-25. Eleven `pygame.font.SysFont`
    # constructions live inside draw functions in `src/game.py`, so they
    # run on every frame that draws the overlay they belong to. SysFont
    # does a font-file lookup and load each call.
    #
    # Measured: `show_pgn_dialog` costs 3.075 ms a frame while OPEN
    # against 0.000 ms closed, and the loop drops from 613 fps to 131.
    # That dialog is where undo and redo live, so it is the frame a key
    # press waits behind while somebody steps through a game.
    #
    # THE SAME MISTAKE THE OTHER WINDOW AVOIDS: `play_mnk` keeps its
    # fonts in a dict keyed by (size, bold) and builds each once.
    #
    # IDENTICAL, and in the same form as the texture cache: a font is
    # a pure function of (name, size, bold), so the same arguments give
    # the same glyphs and the rendered frame is compared PIXEL FOR
    # PIXEL against the uncached renderer.
    'the per-frame font construction': 'IDENTICAL',
    # DECLARED BEFORE THE CODE, 2026-10-26. `Board.update_threat_squares`
    # is 22% of a Royal Chess search's OWN time and runs 23,383 times
    # for 6,885 nodes -- 3.4x per node -- because `bishop_moves` removes
    # its own bishop from the board before asking (correctly: a bishop
    # must not block its own safety check), which makes every bishop's
    # generation a guaranteed miss on a SINGLE-ENTRY cache. The
    # sequence per generation is full -> without-A -> without-B -> full,
    # and one entry thrashes on the last step.
    #
    # IDENTICAL, and three premises were checked BEFORE the code:
    #
    #   1. The lists are written in ONE place. Every `.append` onto
    #      `threat_squares` is inside `update_threat_squares`; every
    #      other site in src/ and lgref/ only iterates. So a cached list
    #      cannot be corrupted by a consumer.
    #   2. Only pieces ON SQUARES are written -- the loop is over
    #      `self.squares` -- so restoring exactly those on a hit is
    #      complete.
    #   3. THE EXISTING KEY WAS NOT COMPLETE, contrary to its own
    #      docstring. It is the 64 square occupants, but the computation
    #      calls `centre_crossing_blocked`, which reads
    #      `self.boulder.on_intersection` -- and a boulder on the
    #      intersection stands on NO square, so the key cannot see it.
    #      Boulder-on-intersection and boulder-gone give the same 64
    #      occupants and different diagonal blocking. Unreachable in
    #      practice; but a certified cache needs a complete key, not a
    #      probably-complete one, so the flag joins the key.
    #
    # WHAT SHIPPED IS SMALLER THAN WHAT WAS DECLARED, and the class did
    # not change. The multi-entry store was built, proven IDENTICAL on
    # 2,362 threat maps and seven searches -- and then COUNTED: 79,715
    # full recomputations with one entry against 79,693 with eight, a
    # 5.0% and a 5.1% hit rate. The calls are almost all genuinely
    # different positions, so there was nothing to remember, and a
    # certified change that does nothing is not an improvement. Only
    # premise 3, the complete key, ships.
    'the single-entry threat cache': 'IDENTICAL',
    # DECLARED BEFORE THE CODE, 2026-10-27, AND REDESIGNED 2026-10-28.
    # An exact tie at the root is settled by search ORDER today -- the
    # root replaces its best only on a STRICTLY better value, so the
    # first-searched equal wins, and the order comes from tables built
    # for speed.
    #
    # THE FIRST DESIGN was declared CONFINED: "one more ply inside an
    # exact root tie", replacing the chosen move by one a ply deeper
    # strictly prefers. Confinement was proved; the benefit inside the
    # tie rested on "deeper is better", which is a measurement. The
    # reviewer's ruling: it must be strictly better BY DESIGN or it is
    # redesigned. It was, and the old declaration is withdrawn rather
    # than kept as a certificate for code that no longer exists.
    #
    # THE CHANGE NOW: inside an exact root tie, replace the chosen move
    # only on a PROOF -- a tied rival that forces a win when the chosen
    # move does not, or a tied rival that is not a forced loss when the
    # chosen move is one. THE CLASS IS MONOTONE, and the quantity is the
    # move's proven outcome (+1 forced win, -1 forced loss, 0 neither),
    # which is a fact about the GAME. The premises:
    #   1. The prover is sound: every proof it reports holds against
    #      exhaustive minimax
    #      (`test_the_tie_prover_agrees_with_exhaustive_search`).
    #   2. The decision never lowers the proven outcome, on every case,
    #      scored by an independent checker.
    #   3. Still confined: outside a tie nothing runs, inside one the
    #      tables are restored.
    #
    # TIGHTENED 2026-11-07 (#303), same class: rule 2 takes only a rival
    # PROVED to escape, so every changed move is a proved gain, and each
    # proof has a node budget whose exhaustion means "not proven" and
    # never changes a move (premise 4, same test). ON for the Royal Chess
    # player, via `load_royal_chess_searcher`.
    'a proven outcome inside an exact root tie': 'MONOTONE',
    # DECLARED BEFORE THE CODE, 2026-11-18. Measured defect: on the
    # reviewer's game, at move 27 the move played is a FORCED LOSS within
    # four plies while ten other moves provably escape it; the search's
    # own value for it was 0.388, so the evaluation did not see it.
    #
    # THE CHANGE: after the root has chosen (ties included), if the
    # chosen move is PROVED a forced loss within depth + 1 plies, play
    # the best-valued move PROVED to escape it. Nothing else.
    #
    # THE CLASS IS MONOTONE, on the move's proven outcome (+1 / 0 / -1)
    # -- the same quantity, and the same prover, as the tie resolution.
    # The premises:
    #   1. The prover is sound (shared with the tie resolution).
    #   2. A move is changed only from -1 to a move proved not -1, so the
    #      proven outcome of the move played never falls and every
    #      change raises it, scored by the independent checker.
    #   3. Confined: when the chosen move is not proved lost nothing
    #      changes -- move, nodes, tables -- and when it is, no table
    #      was touched (the prover uses none), so no later decision can
    #      feel it.
    #   4. An unfinished proof (budget spent) never changes a move.
    'never play a proved loss that a move provably escapes': 'MONOTONE',
    # DECLARED BEFORE THE CODE, 2026-11-18 (#279). The 64-square queen
    # scan in `queen_moves_enemy` tests `isinstance` before the method
    # `has_enemy_piece`. Both are pure, so IDENTICAL: same legal turns on
    # every position, fewer calls.
    'queen scan tests isinstance first': 'IDENTICAL',
    # DECLARED BEFORE THE CODE, 2026-11-18 (#279). `update_threat_squares`
    # recomputed every piece whenever any occupant changed -- 16 s of 59
    # in the profile, at a 5% cache hit rate. It now recomputes only the
    # pieces whose threats READ a square that changed since its previous
    # call (`_threat_reach`: a knight's 5x5 box, the rows and columns
    # beside a rook, nothing for the rest) and keeps every other list.
    # IDENTICAL: each list equals what a full recomputation gives.
    'threat squares are computed incrementally': 'IDENTICAL',
    # DECLARED BEFORE THE CODE, 2026-11-20 (#330). Listing the legal turns
    # changed the position: `would_transformation_cause_repetition` saved
    # the last-move flags AFTER swapping the queen for its new form, so
    # the queen's own flags were never saved and the restore wiped them.
    # An armed queen-as-bishop lost its reactive capture after the first
    # listing, and the state hash changed under the transposition table,
    # the evaluation cache and the repetition rule.
    #
    # The fix saves the flags before the swap. CONFINED: it can act only
    # where the player to move has a queen with transformation options
    # that carries a last-move flag; everywhere else the turns and the
    # state after listing them are those of the old code, rebuilt from
    # this source with the save moved back. Inside the region the fixed
    # listing leaves the flags as they were, which is what the rulebook
    # requires (a bishop's reactive capture lasts its whole next turn).
    'transformation check keeps the queen\'s flags': 'CONFINED',
    # DECLARED BEFORE THE CODE, 2026-11-20 (#279). `_compute_threat_squares`
    # builds a fresh `Square(row, col)` for every entry it records: 8.7 of
    # the 14.6 million `Square` constructions in two depth-3 decisions of
    # the reviewer's game. Every reader of `threat_squares` takes only
    # `.row` and `.col` from an entry (`Board.bishop_moves`, `metrics`,
    # `legacy`, `features`), so each entry becomes one shared,
    # piece-less square per coordinate instead.
    #
    # IDENTICAL. The premise is that sharing cannot be observed: an entry
    # is never written to and never compared by identity. The shared
    # squares are FROZEN -- assigning any attribute raises -- so a writer
    # cannot exist silently, and a copy or pickle of one resolves back to
    # the shared square, so a cloned board keeps the property. Discharged
    # by comparing, against the old method rebuilt from this source, the
    # threat lists at every call, every legal turn, and the chosen move
    # and node count of real searches.
    'threat squares share frozen squares': 'IDENTICAL',
    # DECLARED BEFORE THE CODE, 2026-11-20 (#279). Staged move generation,
    # in the form this searcher can use. Measured over two depth-3
    # decisions: 97% of move-generation time is at nodes that read only
    # the TACTICAL turns -- the horizon of `_search` (19,354 calls, 6.7 s)
    # and `_quiesce` (9,850 calls, 3.1 s) -- where a position offers about
    # 60 turns and 4 to 7 of them are tactical. The rest are built,
    # filtered for repetition and the tiny endgame, and thrown away; the
    # bishop's teleport list alone was 4.8 s of 13.2 s of generation.
    #
    # So the engine gets `get_tactical_turns()`: exactly the turns of
    # `get_all_legal_turns()` that `royal_chess_tactical` accepts, in the
    # same order, after the same turn-start housekeeping. A bishop
    # contributes only its reactive capture; transformations, which never
    # capture, are skipped. The searcher uses it at those two kinds of
    # node only, and generates everything when it comes back empty,
    # because "no tactical turn" must still tell "quiet" from "no legal
    # turn at all".
    #
    # IDENTICAL: the same moves searched in the same order, so the same
    # move, value and node count. The premises: (1) the tactical list is
    # that filter of the full list, turn for turn; (2) the repetition and
    # tiny-endgame filters judge each move alone, so filtering a subset
    # gives the same subset; (3) the turn-start housekeeping leaves the
    # same state when it runs twice. Discharged by comparing the lists
    # and the post-generation state over positions from seeded games,
    # and the chosen move and node count of real searches against the
    # previous implementation.
    'tactical turns are generated on their own': 'IDENTICAL',
    # DECLARED BEFORE THE CODE, 2026-11-20 (#279). `Board.has_legal_moves`
    # runs after every executed turn to apply the no-legal-moves loss.
    # Measured over three depth-3 decisions: 31,131 calls, 1.97 s, every
    # one answering True -- and 1.31 s of it inside `bishop_moves`,
    # because the scan visits pieces in board order and builds a bishop's
    # whole teleport list before it reaches a king or a pawn.
    #
    # So the scan gets a cheap first pass: the player's own pieces other
    # than bishops, and the boulder on its square, each checked exactly
    # as the full scan checks it. If one has a move, the answer is True;
    # otherwise the full scan runs, unchanged, and gives the answer.
    #
    # IDENTICAL: the same boolean in every position, and the same state
    # after. The premises: (1) every check in the first pass is one the
    # full scan makes, so a True from it is a True the full scan would
    # find; (2) each check judges one piece and leaves the board as it
    # found it, so running some of them first cannot change a later one.
    # Discharged by comparing the answer and the state after it with the
    # full scan, kept as `_has_legal_moves_full`, over positions from
    # seeded games and over variants of them in which the first pass
    # finds nothing -- so that the fallback, and the answer False, are
    # both exercised -- and by comparing real searches.
    'the legality check visits cheap pieces first': 'IDENTICAL',
    # DECLARED BEFORE THE CODE, 2026-11-22 (#279). After #334 the
    # threat squares were 4.3 s of 33.2 in the profile, and counting the
    # recomputations by cause over two depth-3 decisions found 1,036,497
    # of 1,093,695 -- 95% -- in updates that had no previous key. The
    # key goes missing because `undo.restore` clears it, so the first
    # update after every undo recomputes every piece.
    #
    # But `restore` puts each piece's attributes back as they were at
    # the snapshot, `threat_squares` included. So the snapshot now saves
    # the board's threat key, and the restore puts it back instead of
    # clearing it; the incremental update then recomputes only what
    # differs from it.
    #
    # IDENTICAL: every threat list at every update, and so every search,
    # is unchanged. The premises: (1) every piece standing where the key
    # records it holds the list computed at that key, because a list is
    # written only by `update_threat_squares`, which then sets the key,
    # and a list is replaced, never edited in place; (2) `restore` puts
    # back the snapshot's lists along with its occupants. Discharged by
    # comparing every list at every update with the clearing restore,
    # over real searches and over games that undo after each turn.
    'the threat key survives an undo': 'IDENTICAL',
    # DECLARED BEFORE THE CODE, 2026-11-22 (#279). After #337,
    # `get_state_hash` was 8.4 s of 47.1 in the profile, over 329,264
    # calls. It walks all 64 squares three times: once to ask whether
    # any bishop is reactive-armed, once to build the entries, and once
    # to list the invulnerable pieces. The first walk alone was 20.6
    # million generator steps.
    #
    # The change walks the squares once, collecting the pieces, whether
    # any is reactive-armed, and the invulnerable squares, then builds
    # the entries from that list.
    #
    # IDENTICAL: every hash is the same tuple. The premises: (1) the
    # three walks only read the board, so their order does not matter;
    # (2) the pieces and the invulnerable squares are collected in the
    # same row-major order the old walks used, and row-major order IS
    # sorted order for (row, col) pairs, so dropping the sort changes
    # nothing. Discharged by comparing every hash the old function --
    # loaded from git -- and the new one return, over seeded games and
    # real searches, with a coverage check that the reactive-armed and
    # invulnerable branches were taken.
    'the state hash is built in one pass': 'IDENTICAL',
    # DECLARED BEFORE THE CODE, 2026-11-22 (#279). The evaluation,
    # `legacy.royal_chess`, was 6.4 s of 47.1 in the profile, and most
    # of its own time was two walks over every piece's threat squares:
    # one built a set of attacking colours per square for `Attacked`,
    # the other a set of squares per colour for `Covers` -- 12.9
    # million `setdefault` calls and 12.7 million `set.add` calls.
    #
    # The change walks the threat squares once, building only the set
    # of squares per colour, and reads `Attacked` from those sets: a
    # piece is attacked once by each other colour whose set holds its
    # square.
    #
    # IDENTICAL: every feature dictionary is the same, keys, values and
    # key order. The premises: (1) the set of colours attacking a square
    # is exactly the colours whose covered set holds it, so counting
    # one is counting the other; (2) a colour gets a covered set only if
    # it has a threat square, as before; (3) on a Royal Chess board the
    # walk raises no AttributeError once `update_threat_squares` has
    # run, so the two orders never stop part-way at different points.
    # Discharged by comparing every evaluation the frozen copy -- loaded
    # from git -- and the new one return, over seeded games, real
    # searches, and boards whose threat lists are edited at random.
    'the evaluation walks the threat squares once': 'IDENTICAL',
    # DECLARED 2026-11-22 (#279), as IDENTICAL, when the change was
    # designed and before anything was measured -- but written down only
    # after a first draft of the code, which this records rather than
    # hides. Even after the one-pass walk, the state hash is computed
    # about three times for every position the search reaches:
    # `_next_turn` records it, `execute_turn` computes it again for the
    # turn record's repetition count, and the search computes it again
    # as the node's key.
    #
    # The change keeps the hash `record_state` takes, with the player it
    # was taken for, as `board._recorded_state`. `execute_turn` clears it
    # before the turn and reuses it after; the searcher's `_descend`
    # keeps it as the key of the node it reached, and `_ascend` drops
    # it.
    #
    # IDENTICAL: every turn record, every key the search asks for, and
    # so every search, is unchanged. The premises: (1) nothing between
    # `record_state` in `_next_turn` and the end of `execute_turn`
    # changes what the hash reads -- the legality check plays moves on
    # trial and takes them back; (2) inside the search, between
    # `_descend` and `_ascend`, nothing changes what the hash reads but
    # further `_descend`/`_ascend` pairs, which drop the kept key, and
    # move generation, which drops the board's copy; (3) a kept hash is
    # only used for the player it was taken for.
    #
    # PREMISE (2) WAS FIRST WRONG. The first version said nothing
    # changes the engine's position, and missed that move generation
    # expires a freeze the hash reads. Its certificate passed, because
    # its depth-2 searches never reached that; the full suite caught
    # it: `test_the_evaluation_cache_never_changes_the_tree` counted
    # 4,416 nodes with the cache against 4,375 without. Generation now
    # drops the recorded hash, the searcher checks it is still there,
    # and the certificate gained a depth-3 search and a direct check.
    # Discharged by comparing every turn record and every node key with
    # the hash computed afresh, over seeded games and real searches,
    # with a coverage check that both reuses happen, and a bite check
    # that a key kept from the wrong position is caught.
    'the recorded state hash is reused': 'IDENTICAL',
    # DECLARED BEFORE THE CODE, 2026-11-22 (#279). Move generation calls
    # `queen_moves_enemy` for every enemy piece, and each call scans all
    # 64 squares for a queen of the mover's colour whose line of sight
    # holds the piece: 627,668 scans in the five benchmark decisions,
    # nearly all finding none.
    #
    # The change finds those queens once per generation, after the
    # turn-start housekeeping, as the set of squares their lines of
    # sight hold. An enemy piece on no such square is skipped: its move
    # list is cleared, as the old path left it, and nothing else is
    # done. A piece on such a square is handled exactly as before.
    #
    # IDENTICAL: every list of legal turns, tactical or full, in order,
    # and the repetition and tiny-endgame block counters. The premises:
    # (1) with no such queen, `queen_moves_enemy` lists no move, and the
    # old path then ran both filters on an empty list, which change
    # nothing but the list and add zero to the counters; (2) membership
    # in a line of sight is by row and column, through `Square.__eq__`,
    # so it is membership of (row, col) in the set built; (3) nothing in
    # the generation loop changes which queens there are, where they
    # stand, or their lines of sight -- listing a piece's moves only
    # lists them, and the repetition filter plays each move on trial and
    # takes it back. Discharged by comparing every turn list and both
    # counters with the generation loaded from git (9329471), over
    # seeded games, games where manipulation is often offered, and real
    # searches, with a coverage check that both the skip and the full
    # path run many times, and a bite check that a wrong set is caught.
    'manipulation targets are found once per generation': 'IDENTICAL',
    # DECLARED BEFORE THE CODE, 2026-11-22 (#279). Tactical generation is
    # four in five of all generations, and it keeps only the moves onto
    # an occupied square that is not the boulder, plus a knight's
    # jump-capture offers. Yet the pawn, rook, king, base queen and
    # boulder generators list every move first, building a Move and two
    # Squares for each one onto an empty square, and the engine then
    # throws those away and runs both filters on every piece, kept
    # moves or not.
    #
    # The change gives those five generators `captures_only`, which the
    # tactical generation passes: a move onto an empty square is not
    # listed. A piece left with no tactical move returns before the
    # filters. Knights and manipulated pieces are unchanged.
    #
    # IDENTICAL: every list of legal turns, tactical or full, in order,
    # and the repetition and tiny-endgame block counters. The premises:
    # (1) the engine's tactical filter drops every move onto an empty
    # square of these five pieces; (2) in each generator, every skipped
    # move is one onto an empty square, and the branch skipped does
    # nothing else that a later branch reads, so the moves still listed
    # are the same objects' equals in the same order; (3) the filters on
    # an empty list change nothing but the list and add zero to the
    # counters, as change 10 found. Discharged by comparing every turn
    # list and both counters with the generation and the generators
    # loaded from git (9329471, before change 10 too), over seeded
    # games, games that prefer captures, and real searches, with a
    # coverage check that each of the five pieces skips many moves and
    # still lists many captures, and a bite check that a skip of one
    # occupied square is caught.
    'tactical generation lists only captures': 'IDENTICAL',
    # DECLARED BEFORE THE CODE, 2026-11-22 (#279). `undo.snapshot` and
    # `undo.restore` run once for every move the search tries, 103,075
    # times in the five decisions, and most of their time is copying
    # every piece's attributes: `snapshot` walks the board a second time
    # to collect the pieces, deduplicating them by id, and copies each
    # with `dict(vars(piece))`; `restore` empties each piece's
    # dictionary and refills it.
    #
    # The change collects the pieces in the walk that saves the grid,
    # copies each dictionary with `__dict__.copy()`, keeps the boulder
    # whenever there is one, and restores a piece by giving it a copy of
    # the saved dictionary. The grid is put back with `zip`.
    #
    # IDENTICAL: after every restore, every square holds the same piece
    # object, and every piece has the same attributes with the same
    # values in the same order, as with the previous functions; so every
    # search is unchanged. The premises: (1) a piece saved twice (the
    # boulder, when it is on a square, or any object on two squares) is
    # saved twice with equal contents, taken at the same moment, so
    # restoring it twice leaves what restoring it once did, and the
    # deduplication changed nothing; (2) a fresh copy of the saved
    # dictionary holds what emptying and refilling the old one held, in
    # the same order; (3) nothing keeps a piece's attribute dictionary
    # across a restore, so replacing the object is not seen -- only
    # `features.py` reads `vars(piece)`, and only while it walks.
    # Discharged by applying and undoing turns along seeded games, and
    # in nested sequences, with the previous functions loaded from git
    # (9329471) and with the new ones, comparing every square's object
    # and every piece's attribute items after each restore, and by
    # comparing real searches; with a coverage check that the boulder is
    # saved both on and off the board, a restore is repeated, and a
    # piece gains an attribute during a turn; and a bite check that a
    # restore which shares the saved dictionary is caught.
    'undo copies each piece once': 'IDENTICAL',
    # DECLARED BEFORE THE CODE, 2026-11-26 (#279). Turn execution calls
    # `Board.update_assassin_squares` on every turn, 103,075 times in
    # the five decisions and 6% of the profiled time. It walks the board
    # and, for each of the mover's bishops, lists the enemy pieces on
    # its diagonals into `piece.assassin_squares`.
    #
    # Nothing in play reads that list any more. Since the 2026-07-20
    # redesign the reactive capture is armed by `reactive_armed`, which
    # `Board.move` sets, and it captures the piece carrying
    # `moved_last_turn`. The list is in no hash and no evaluation term.
    #
    # The change: `GameEngine` stops calling it, in its three places.
    # The method stays for its other callers (the game window,
    # `notation.py`, `ai_controller.py`) and their tests.
    #
    # IDENTICAL: every legal turn list, every turn record, every state
    # hash and every piece attribute other than `assassin_squares`
    # itself is the same at every ply as with the previous turn
    # execution, so every search is unchanged. The premises: (1) the
    # method writes nothing but `assassin_squares` on the mover's
    # bishops; (2) no code reached from `GameEngine` or the search
    # reads that list's contents -- `features.py` reads the type of
    # every attribute value, and a list is a list either way. Premise
    # (2) is discharged dynamically, by giving every bishop a list that
    # raises when anything looks inside it and running the new code
    # through the cases, and statically, by checking that the source
    # names the attribute only where it is written, defined or
    # documented. Discharged by comparing every ply of seeded games,
    # games that take whenever they can, and real searches, against the
    # turn execution loaded from git (1c769e4); with a coverage check
    # that many turns end with a bishop seeing an enemy piece, and bite
    # checks that a reader of the list is caught and that a turn which
    # skips the boulder's cooldown changes the record.
    'the engine no longer lists assassin squares': 'IDENTICAL',
    # DECLARED BEFORE THE CODE, 2026-11-26 (#279). Four whole-board
    # walks run on every turn the search tries, 103,075 times in the
    # five decisions: `Board.clear_forbidden_squares`,
    # `Board.decrement_boulder_cooldown`,
    # `Board.clear_invulnerable_for_color` and `GameEngine._count_pieces`.
    # Each reaches a square as `self.squares[row][col]` up to four times
    # over `range(ROWS)` and `range(COLS)`, and most call
    # `Square.has_piece()`.
    #
    # The change walks the rows and their squares directly, reads each
    # square's piece once into a local name, and tests `is not None`
    # where `has_piece()` was called, which is all `has_piece()` does.
    # Every test, every write and their order stay as they were.
    #
    # IDENTICAL: each walk visits the same squares in the same order
    # (`self.squares` is ROWS lists of COLS squares, which is what the
    # ranges index), tests each piece as before and makes the same
    # writes, so every board after a turn, every turn record and every
    # search is unchanged. Discharged by comparing, at every ply of
    # seeded games, games that take whenever they can and games that
    # push their pawns, the turn record, the state hash and every
    # piece's plain attributes, and by comparing real searches, against
    # the four functions loaded from git (1c769e4); and by applying the
    # old and new function of each pair to copies of boards set up so
    # that every branch runs: a forbidden square and zone left over, a
    # boulder cooling and one moved this turn, invulnerable pieces of
    # both colours, and a transformed queen to count; with a coverage
    # check that each branch writes, and bite checks that a boulder
    # cooled on the turn it moved, and a transformed queen counted by
    # its form, are caught.
    'the turn-end walks read each square once': 'IDENTICAL',
    # DECLARED BEFORE THE CODE, 2026-11-26 (#279). `get_state_hash` is
    # 9.5% of the profiled search, 147,193 calls in the five decisions,
    # about 12 us each. It walks the board once to collect the pieces
    # and walks the collected pieces again to build an entry for each.
    # For every piece carrying `moved_last_turn` (one, after a spatial
    # turn) it calls `_enemy_base_queen_has_los_to`, which walks the
    # whole board again looking for an enemy base-form queen.
    #
    # The change builds each entry in the first walk, with
    # `moved_last_turn` False, and notes there the base-form queens of
    # each colour and the pieces carrying the flag. After the walk, when
    # it knows whether any bishop is armed, it decides each noted piece
    # as before, asking `_has_unblocked_queen_los` only from the enemy
    # queens it noted, and sets that entry's flag to True where the old
    # code did.
    #
    # IDENTICAL: the same tuple for every board and player. The
    # premises: (1) the entries come in the same order, because the
    # second walk went over the pieces in the order the first collected
    # them; (2) a noted piece's flag is decided by the same three tests
    # in the same order, and the queen test asks the same question of
    # the same queens, since the old scan went over the board in the
    # same row-major order and picked the queens by the same test, and
    # nothing in the hash changes the board; (3) an entry with the flag
    # set differs from one without only in that field. Discharged by
    # comparing every hash, in order, with `get_state_hash` loaded from
    # git (61c9e0a), over seeded games, games that prefer manipulations,
    # games in which random pieces are given the moved flag, armed, made
    # invulnerable or given a forbidden square or zone before each hash,
    # and real searches; with a coverage check that each of the three
    # tests decides many flags, that queens of both colours and
    # transformed queens are on the board, and that two flags are often
    # decided at once; and bite checks that asking the mover's queens,
    # and setting the flag on the wrong entry, are caught.
    'the state hash notes the queens in its walk': 'IDENTICAL',
    # DECLARED BEFORE THE PROOF, 2026-11-26 (#279). A draft was timed
    # first, to see whether it was worth building (full generation 298
    # -> 270 us, tactical 99 -> 95 us on sampled positions), and put
    # aside while this was written. `_generate_piece_turns` runs 505,193
    # times in two of the benchmark decisions. For every move it keeps,
    # it builds a one-element list of jump choices and one of promotion
    # choices, works out whether a jump is offered, and loops over both
    # lists to build each Turn with keyword arguments; most moves offer
    # no jump-capture and no promotion. It also looks the board and the
    # piece's class up again for every move, and calls `has_piece()`.
    #
    # The change: the piece's class tests and the board are read once
    # per piece; a move that is a capture, or is not a knight's, and is
    # not a pawn's move to the last rank, is appended as one Turn built
    # directly, with positional arguments; every other move takes the
    # general path, unchanged.
    #
    # IDENTICAL: the same Turns, with the same attributes, in the same
    # order, and the same block counters. The premises: (1) for such a
    # move the general path finds no jump targets and no promotion, so
    # its lists are [None] and [None], `has_jump_offer` is False, and it
    # builds exactly one Turn, or none when a tactical move does not
    # capture; the direct path builds that one, or skips the same way;
    # (2) a piece's class does not change while its turns are built, so
    # testing it once answers as testing it per move did; (3)
    # `target is not None` is all `has_piece()` tests. Discharged by
    # comparing every turn list, full or tactical, with every Turn's
    # attributes and both counters, against `_generate_piece_turns`
    # loaded from git (61c9e0a), over seeded games, greedy games, games
    # that push pawns to promotion, and real searches; with a coverage
    # check that many turns take the direct path and many take the
    # general one for a jump offer and for a promotion; and bite checks
    # that a direct Turn marked as offering a jump, and a promotion sent
    # down the direct path, are caught.
    'turns without a sub-choice are built directly': 'IDENTICAL',
    # DECLARED BEFORE THE CODE, 2026-11-26 (#279). The search evaluates
    # 48,776 positions in the five decisions, about 12% of the profiled
    # time. Measured on sampled positions with the threat squares
    # already current: `legacy.royal_chess` 35 us, and the two wrappers
    # the loader puts around it, `without` and `drop_prefixes`, another
    # 7.5 us, re-deciding for each of its keys on every call whether to
    # keep it. `royal_chess` walks the board twice -- once for the
    # material, once for the threat squares -- and reads every
    # attribute through `getattr` with a default.
    #
    # The change, in two parts. (1) `royal_chess` brings the threat
    # squares up to date first, then walks the board once, counting the
    # material as before and noting each owned piece's square and its
    # threat list; after the walk it adds the royal indicators, the
    # zeroed threat features and then the threat counts from what it
    # noted, in the order it added them before. It reads `color`,
    # `is_royal`, `is_transformed` and `threat_squares` directly. (2)
    # `without` and `drop_prefixes` remember, for each key they have
    # judged, whether it is kept.
    #
    # IDENTICAL: the same dictionary, keys, values and key order, from
    # every extractor, so the same evaluation. The premises: (1)
    # bringing the threat squares up to date changes nothing the
    # material count reads, so doing it first changes no count, and an
    # AttributeError from it or from the threat walk still drops only
    # the threat counts; (2) every key the threat section writes was
    # already given its place by the zeroing `setdefault`, so collecting
    # in the first walk does not move a key; (3) every piece is a
    # `Piece`, whose `__init__` sets the four attributes, so reading them
    # directly reads what `getattr` read; (4) whether a key is kept
    # depends on the key and the wrapper's fixed names alone. Discharged
    # by comparing, at every evaluation of seeded games, greedy games,
    # games that transform and push pawns, and real searches, the
    # extractor's dictionary as a list of items, `royal_chess`'s own
    # dictionary, and the score, against `royal_chess`, `without` and
    # `drop_prefixes` loaded from git (591414c); with a coverage check
    # that pieces are attacked, transformed queens are counted, a side
    # is down to one royal, and keys are dropped by both wrappers; and
    # bite checks that counting threats before the material, and a
    # remembered decision shared between keys, are caught.
    'the evaluation walks the board once and remembers its keys':
        'IDENTICAL',
    # DECLARED BEFORE THE CODE, 2026-11-26 (#279). Three more
    # whole-board walks run on every turn the search tries:
    # `Board.clear_turn_flags` (128,524 calls in the five decisions: it
    # expires the last-move flags at every spatial and action turn),
    # `Board._compute_armed_bishops` (102,622: the enemy bishops with a
    # clear diagonal to a moving piece's square) and
    # `Board.get_royal_distance` (103,075: for the turn record). Each
    # reaches a square as `self.squares[r][c]` over `range(ROWS)` and
    # `range(COLS)`.
    #
    # The change, as change 14 did for four others: each walks the rows
    # and their squares directly and reads the square's piece once.
    # `_compute_armed_bishops` and `get_royal_distance` need a square's
    # row and column, and take them from `enumerate`. Every test, every
    # write, every result and their order stay as they were.
    #
    # IDENTICAL: `self.squares` is the eight rows of eight squares the
    # ranges indexed, so each walk visits the same squares in the same
    # order, and `enumerate` gives the indices the ranges gave; the
    # armed bishops come back in the same order. Discharged by
    # comparing, at every ply of seeded games, greedy games and games
    # that transform their queens, the turn record (which holds the
    # royal distance), the state hash and every piece's plain
    # attributes, and by comparing real searches, against the three
    # functions loaded from git (9037ad0); and by applying each old and
    # new function to copies of boards set up so that every branch
    # runs: flags set on many pieces, several enemy bishops with and
    # without a clear diagonal, a neutral mover, and boards with no
    # royal of one colour; with a coverage check that each branch is
    # taken, and bite checks that a walk which skips a row, and armed
    # bishops returned in reverse order, are caught.
    'three more turn walks read each square once': 'IDENTICAL',
    # DECLARED BEFORE THE CODE, 2026-11-27 (#279). The user chose
    # compiled hot paths to make depth 4 (V7) affordable, after a
    # measurement found no node reduction that keeps the moves. A pilot
    # with NO source edit, Cython 3.0.11 over board, engine, piece,
    # square, move and lgref.experiments search, legacy, features,
    # fastcopy and undo, gave the same moves and node counts on six
    # depth-4 decisions at about 1.8x less CPU (67.3 s -> 37.2 s).
    #
    # IDENTICAL. The premise: Cython compiles the unchanged source with
    # Python semantics (language level 3, `binding=True`). Numbers stay
    # Python objects and dicts keep insertion order, so evaluation sums,
    # comparisons and ordering are the same operations on the same
    # values. The loader uses a compiled module only when the SHA-256
    # recorded at build time equals that module's current source, so an
    # edited source can never run as stale compiled code; otherwise the
    # Python source is imported as before.
    #
    # Discharged by building into a temporary directory and playing, in
    # one process on pure Python and in another with every compiled
    # module loaded (each module's file checked to be the compiled one),
    # seeded games whose every ply compares the legal turns, the state
    # hash and the turn record, plus searches at depths 2 to 4 that
    # compare the move, node count and root values. The loader is
    # checked directly: a stale or missing build loads the source.
    # Bite: a run in which the compiled side silently loads the source
    # must fail the check that names the loaded files.
    'the hot modules compiled by Cython play identically': 'IDENTICAL',
    # DECLARED BEFORE THE CODE, 2026-10-27 (#286). `GdlGame` had two
    # GDL-II defects that kept every player but V0 off the
    # imperfect-information rows. When `random` was not the mover it
    # was handed its FIRST legal move, so the Monty Hall car was always
    # behind door 1. And the only thing a player could be given was the
    # game, whose `state` is the hidden truth.
    #
    # The fix draws nature uniformly from a seed and records each role's
    # view, meaning its own move and `sees` percepts. Both are gated on
    # the description: the draw on a declared `random` role, and the
    # views on a dialect other than GDL-I.
    #
    # CONFINED. Outside the descriptions that declare `random`,
    # everything the protocol returns is what the previous
    # implementation returned: the mover, the legal turns, game over,
    # the winner, the state after each turn, and the same again on a
    # copy. Discharged by playing seeded games on the previous
    # implementation, loaded from git, and on this one. The GDL-II
    # fingerprints in `test_gdl_dialects.py` pin the rest, including
    # `current_player` on Monty Hall, which still names `random` at
    # nature's step.
    #
    # NOT CLAIMED: anything about V1-V5 on a game with `random`. They
    # still read the state, so their cells stay † until they are given
    # views.
    'GdlGame draws nature and records percept views': 'CONFINED',
    # DECLARED BEFORE THE CODE, 2026-11-27 (#393, part of #279).
    # Measured defect: race game 19, the game depth 4 lost to depth 3.
    # An exact solve shows depth 4 still had 3 winning moves of 10 at
    # ply 205; its searcher valued every move 0.500 and played a losing
    # one, while a fresh searcher on the same position values it 0.552
    # and plays a winner. The difference is the transposition table: it
    # is keyed on the state hash, which by RULEBOOK.md's definition
    # leaves out the repetition counts and the tiny-endgame distance
    # counts, and both change which turns are legal. So in the tiny
    # endgame the table handed back values computed under another
    # history. (The measurement replayed game 19 with a prototype key:
    # depth 4 then wins it, in 218 plies.)
    #
    # THE CHANGE: the searcher's key is the state hash plus whatever
    # history the game says its rules consult (`board.history_key()`,
    # None when nothing). Royal Chess returns both counts, in full,
    # while the tiny endgame is active, and None otherwise. The searcher
    # learns nothing about this game: it asks.
    #
    # CONFINED. Outside the tiny endgame -- a region the rules fix --
    # `history_key` is None, so every key equals the old key and every
    # search is the old search: same move, nodes and root values.
    # Discharged on positions before activation: the key equals the
    # state hash, and the shipped searcher with the history key gives
    # exactly what it gives with `history_key` returning None. Inside
    # the region the claim is correctness, not a gain proved by class:
    # a value is reused only under the history it was computed under.
    'the search key carries the history the rules consult': 'CONFINED',
    # DECLARED BEFORE THE CODE, 2026-12-04 (#474), in
    # `docs/seat-symmetry-474.md`, committed first (20bdcca). Measured
    # defect: the GDL evaluation of Royal Chess values a position and
    # its colour-swapped, half-turned mirror 0.19 apart in win
    # probability on average (gdl_w71; 0.48 for armed_w71), always for
    # black, because coordinate features are named by absolute value.
    #
    # THE CHANGE: a role symmetry sigma is derived from the description
    # and verified (`lgref/experiments/symmetry.py`); a new extractor,
    # `gdl_engine+frame` (and `gdl.frame_features`), reads a position
    # with the non-reference role to move as sigma(position) with the
    # reference role to move, owners swapped back.
    #
    # CONFINED. Outside the region -- no verified symmetry, the
    # reference role to move, or a state in the exception region -- the
    # new extractor returns exactly the old features. Discharged on
    # sampled states of every symmetric repository game, the two
    # two-role games with no symmetry, and Royal Chess (white to move,
    # and the initial position). Inside the region the claim is
    # correctness by construction, V(s) == V(sigma(s)) for any weights
    # (`test_symmetry.py`), not a gain proved by class. Old payloads
    # name `gdl_engine`, whose code path is untouched.
    'the GDL evaluation reads the position in the mover\'s frame':
        'CONFINED',
    # DECLARED BEFORE THE CODE, 2026-12-04 (#476, `candidate-designs.md`
    # §27). An exact root tie that no proof settles goes to the first
    # move SEARCHED, and the search order starts from the generator's
    # row-major board order, which is not colour-symmetric. THE CHANGE
    # (`Searcher.neutral_ties`, OFF): choose among the exactly tied
    # moves by a hash of their descriptions, the position key and a
    # seed. CONFINED: with no exact tie the move, the node count and
    # every table are identical; inside a tie the move taken is valued
    # exactly as the one it replaces. Not a gain proved by class -- it
    # removes an order dependence, it does not claim strength -- so it
    # stays OFF until the user approves it.
    'a tie no proof settles is broken neutrally': 'CONFINED',
}

#: Switches that reach the player but are OFF. A switch that is off
#: today is a switch somebody turns on, so it is listed rather than
#: omitted -- an omission is indistinguishable from an oversight.
OFF = (
    # BOTH HALVES OF THE TIE-BREAK, and for DIFFERENT reasons, which is
    # why they are listed separately. §1a (threat level) is admissible
    # and INERT -- see `test_the_threat_tie_break_is_structurally_inert`.
    # §1b (centrality) is the only half that can act and has no
    # invariant. `candidate-designs.md` §1 has both arguments.
    'play_mnk.TIE_BREAK_ENABLED',
    'tie-break threat level (admissible, inert)',
    'tie-break centrality level (no invariant)',
    'features.mnk use_reach',
    'features.royal_chess see_intersection_boulder',
    'features EndgamePinned',
    'features BoulderPressure',
)


#: The reviewer's own game (2026-10-26), black to move after each
#: prefix. Move 1 is a four-way exact tie at depth 3; moves 4 and 8 have a
#: unique best, and move 8 is a capture. At move 34 the move chosen in an
#: exact tie is a FORCED LOSS within four plies and two tied rivals are
#: not (`candidate-designs.md` §24).
_REVIEWER_GAME = [
    '1. Bh1-h3 Ne8-f6',
    '2. O**-d5 Nf6-f4',
    '3. Bh3-g3 Nd8-d6',
    '4. Od5-e6 Nd6-e4',
    '5. Pd2-d3 Ne4-g4',
    '6. Pe2-e3 Nf4-h3',
    '7. Oe6xf7 Nh3-f3',
    '8. Ph2-h3 Nf3xg1',
    '9. Ph3xg4 Ng1xe1',
    '10. Rf1xe1 Qg8=N',
    "11. Of7xg7 N'g8-f6",
    '12. Pb2-b3 Pb7-b6',
    '13. Pg4-g5 Rf8-f7',
    '14. Pg5xf6 Rf7xf6',
    '15. Og7xh7 Pc7-b7',
    '16. Pf2-e2 Rc8-c7',
    '17. Re1xf6 Pe7xf6',
    '18. Oh7-g6 Pd7-e7',
    '19. Nd1-c3 Pf6-f5',
    '20. Og6xf5 Pb6-b5',
    '21. Nc3xb5 Bh8xb5',
    '22. Ba1xb5 Pb7-b6',
    '23. Bb5-f3 Of5-e5',
    '24. Rc1-d2 Rc7-g6',
    '25. Bg3-e4 Kb8-b7',
    '26. Oe5-e6 Pb6-b5',
    '27. Pc2-b2 Pb5-b4',
    '28. Pb3xb4 Ba8-d8',
    '29. Oe6xe7 Bd8-a8',
    '30. Pg2-g3 Oe7-e8',
    '31. Pg3-g4 Pa7-a6',
    '32. Pg4-g5 Rg6xg5',
    '33. Be4xg5 Pa6-a5',
    '34. Pb4xa5 Ba8-d8',
    '35. Oe8-f8 Bd8-a8',
    '36. Bg5xa8 Of8-g8',
    '37. Pa5-a6 Kb7xa8',
]


def _reviewer_position(move):
    """The engine at black's turn of `move` in the reviewer's game."""
    from experiments.variants import make_engine
    from game import Game

    lines = _REVIEWER_GAME[:move - 1] + [
        ' '.join(_REVIEWER_GAME[move - 1].split()[:2])]
    plies = sum(len(line.split()) - 1 for line in lines)
    text = ('=== Chess Variant Save (v3 royal notation) ===\n'
            'Mode: human_vs_td\nWhite: human   Black: td\n'
            'CurrentTurn: {0}\nTimeline: {0}\n\n'
            '___VARIANT_SAVE_V3_BEGIN___\n{1}\n'
            '___VARIANT_SAVE_V3_END___\n').format(plies, '\n'.join(lines))
    view = Game()
    assert view.load_from_text(text)
    engine = make_engine('full', max_turns=400)
    engine.board = view.board
    engine.current_player = view.next_player
    assert engine.current_player == 'black'
    return engine


def _forced(engine, plies, me, outcome):
    """An independent check of `Searcher._forces`: can `outcome` ('win'
    or 'loss' for `me`) be forced within `plies`? Written separately --
    straight on the engine, in generator order, no searcher -- so a
    defect in the searcher's version cannot certify itself."""
    from lgref.experiments.undo import restore, snapshot

    if engine.is_game_over():
        return (engine.winner is not None
                and (engine.winner == me) == (outcome == 'win'))
    if plies <= 0:
        return False
    turns = engine.get_all_legal_turns()
    ours = engine.current_player == me
    if not turns:
        return ours != (outcome == 'win')
    wanting = ours == (outcome == 'win')
    for turn in turns:
        token = snapshot(engine)
        engine.execute_turn(turn)
        try:
            forced = _forced(engine, plies - 1, me, outcome)
        finally:
            restore(engine, token)
        if forced == wanting:
            return wanting
    return not wanting


def test_the_tie_prover_agrees_with_exhaustive_search():
    """PREMISE 1 of the MONOTONE tie resolution: `Searcher._forces` is
    sound. Every "forced win" and "forced loss" it reports, and every
    one it does not, must match plain exhaustive minimax over
    {-1, 0, +1} -- no short cut, no ordering, no searcher code.

    The positions are the last plies of seeded random games biased to
    capture, because that is where forced results exist; a sample with
    no forced result in it would agree vacuously, so both kinds are
    required to appear.
    """
    from experiments.variants import make_engine
    from lgref.experiments.search import Searcher
    from lgref.experiments.features import royal_chess_tactical
    from lgref.experiments.undo import restore, snapshot

    def exhaustive(engine, plies, me):
        if engine.is_game_over():
            if engine.winner is None:
                return 0
            return 1 if engine.winner == me else -1
        if plies <= 0:
            return 0
        turns = engine.get_all_legal_turns()
        ours = engine.current_player == me
        if not turns:
            return -1 if ours else 1
        values = []
        for turn in turns:
            token = snapshot(engine)
            engine.execute_turn(turn)
            try:
                values.append(exhaustive(engine, plies - 1, me))
            finally:
                restore(engine, token)
        return max(values) if ours else min(values)

    prover = Searcher(lambda engine, side: 0.5,
                      is_tactical=royal_chess_tactical)
    prover.can_undo = True
    rng = random.Random(3)
    seen = collections.Counter()
    for _game in range(6):
        engine = make_engine('full', max_turns=400)
        history = []
        while not engine.is_game_over():
            turns = engine.get_all_legal_turns()
            if not turns:
                break
            history.append(snapshot(engine))
            captures = [t for t in turns if royal_chess_tactical(t)]
            engine.execute_turn(rng.choice(captures)
                                if captures and rng.random() < 0.7
                                else rng.choice(turns))
        for back in (1, 2, 3, 4):
            if len(history) < back:
                continue
            restore(engine, history[-back])
            me = engine.current_player
            for plies in (1, 2):
                truth = exhaustive(engine, plies, me)
                assert prover._forces(engine, plies, me, 'win') == (
                    truth == 1), (back, plies, truth)
                assert prover._forces(engine, plies, me, 'loss') == (
                    truth == -1), (back, plies, truth)
                seen[truth] += 1
    assert seen[1] and seen[-1] and seen[0], (
        'the sample needs forced wins, forced losses and neither, or the '
        'agreement is vacuous: {0}'.format(dict(seen)))


def test_a_proven_outcome_inside_a_tie_is_monotone():
    """MONOTONE, on the reviewer's own game, with the window's player.

    The quantity is the move's PROVEN outcome within the horizon: +1 a
    forced win, -1 a forced loss, 0 neither. It is a fact about the
    game, so "never lower" means never a worse move -- unlike a value
    one ply deeper, which is a fact about the evaluation. Scored by
    `_forced`, not by the searcher that chose.

    And it stays confined: outside an exact root tie nothing runs, and
    inside one the tables come out identical, so no LATER decision can
    feel it either.
    """
    weights = os.path.join(os.path.dirname(__file__), '..', 'weights',
                           'td_royal_chess.json')
    if not os.path.exists(weights):
        pytest.skip('shipped weights not present')
    from lgref.experiments.features import load_royal_chess_searcher

    def run(move, resolve):
        engine = _reviewer_position(move)
        # The loss guard (#306) is switched off: it rescues move 34 on its
        # own, and this test is about the tie resolution alone.
        searcher = load_royal_chess_searcher(weights, max_depth=3,
                                             avoid_proved_losses=False)
        searcher.resolve_ties = resolve
        turns = engine.get_all_legal_turns()
        chosen = turns.index(searcher.choose_turn(turns, engine))
        return searcher, chosen

    def tables(searcher):
        return (searcher.tt, searcher.killers, searcher.history)

    cases = (1, 4, 8, 34)
    runs = dict((move, (run(move, False), run(move, True)))
                for move in cases)

    # 1. OUTSIDE A TIE: nothing at all.
    for move in (4, 8):
        (plain, a), (tied, b) = runs[move]
        assert tied.ties_seen == 0
        assert (a, plain.nodes, tables(plain)) == (b, tied.nodes,
                                                   tables(tied))

    # 2. INSIDE ONE: the tables still do not leak.
    for move in (1, 34):
        (plain, a), (tied, b) = runs[move]
        assert tied.ties_seen == 1, 'move {0} is a known tie'.format(move)
        assert tables(plain) == tables(tied), (
            'resolving the tie at move {0} changed the tables the NEXT '
            'move is searched with'.format(move))
        assert plain.nodes == tied.nodes and tied.tie_nodes > 0

    # 3. THE PROVEN OUTCOME OF THE MOVE PLAYED NEVER FALLS.
    from lgref.experiments.undo import restore, snapshot

    def score(move, index):
        (plain, a), (tied, b) = runs[move]
        if a == b:
            return 0       # the same move scores the same; nothing to ask
        engine = _reviewer_position(move)
        turns = engine.get_all_legal_turns()
        horizon = tied.depth_reached + tied.tie_proof_extra
        token = snapshot(engine)
        engine.execute_turn(turns[index])
        try:
            if _forced(engine, horizon - 1, 'black', 'win'):
                return 1
            if _forced(engine, horizon - 1, 'black', 'loss'):
                return -1
            return 0
        finally:
            restore(engine, token)

    proof = record(certificate.monotone(
        'a proven outcome inside an exact root tie',
        lambda move, index: score(move, index),
        lambda move: runs[move][0][1], lambda move: runs[move][1][1],
        cases))
    assert proof.kind == 'MONOTONE'
    # A certified change that changes nothing is not an improvement:
    # move 34 is the reviewer's own position where it acts.
    (plain, a), (tied, b) = runs[34]
    assert a != b and score(34, b) > score(34, a), (
        'move 34 should leave a forced loss for a tied move that escapes '
        'it')

    # 4. AN UNFINISHED PROOF NEVER ACTS. With a budget too small to
    #    finish anything, move 34 keeps the move the switch-off player
    #    plays -- not merely a no-worse one.
    engine = _reviewer_position(34)
    starved = load_royal_chess_searcher(weights, max_depth=3,
                                        avoid_proved_losses=False)
    starved.resolve_ties = True
    starved.tie_proof_budget = 1
    turns = engine.get_all_legal_turns()
    assert turns.index(starved.choose_turn(turns, engine)) == a
    assert starved.proofs_unfinished > 0 and starved.ties_resolved == 0

    # 5. IT IS ON FOR THE PLAYER, and only for the player.
    from lgref.experiments.search import Searcher
    assert load_royal_chess_searcher(weights, max_depth=3).resolve_ties
    assert Searcher(lambda engine, side: 0.5).resolve_ties is False


def test_a_proved_loss_is_never_played_when_a_move_escapes_it():
    """MONOTONE, on the reviewer's game, with the window's player (#306).

    The quantity is the proven outcome of the move played, scored by the
    independent `_forced`. The guard may change a move only from a
    proved loss to a proved non-loss, and nowhere else may it change the
    move, the nodes or the tables.
    """
    weights = os.path.join(os.path.dirname(__file__), '..', 'weights',
                           'td_royal_chess.json')
    if not os.path.exists(weights):
        pytest.skip('shipped weights not present')
    from lgref.experiments.features import load_royal_chess_searcher
    from lgref.experiments.undo import restore, snapshot

    def run(move, guard, **settings):
        engine = _reviewer_position(move)
        searcher = load_royal_chess_searcher(weights, max_depth=3,
                                             avoid_proved_losses=guard)
        for name, value in settings.items():
            setattr(searcher, name, value)
        turns = engine.get_all_legal_turns()
        chosen = turns.index(searcher.choose_turn(turns, engine))
        return searcher, chosen

    def tables(searcher):
        return (searcher.tt, searcher.killers, searcher.history)

    # 4, 8: the chosen move is not lost. 27: lost, escapable. 36: lost,
    # and every move is lost.
    cases = (4, 8, 27, 36)
    runs = dict((move, (run(move, False), run(move, True)))
                for move in cases)

    # CONFINED: identical nodes and tables everywhere, and the same move
    # wherever the guard does not act.
    for move in cases:
        (plain, a), (guarded, b) = runs[move]
        assert plain.nodes == guarded.nodes
        assert tables(plain) == tables(guarded), (
            'the guard changed the tables the NEXT move is searched with '
            '(move {0})'.format(move))
    for move in (4, 8):
        assert runs[move][1][0].losses_seen == 0
        assert runs[move][0][1] == runs[move][1][1]
    assert runs[36][1][0].losses_seen == 1
    assert runs[36][0][1] == runs[36][1][1], (
        'every move at 36 is lost, so there is nothing to escape to')

    def score(move, index):
        (plain, a), (guarded, b) = runs[move]
        if a == b:
            return 0
        engine = _reviewer_position(move)
        turns = engine.get_all_legal_turns()
        horizon = guarded.depth_reached + guarded.tie_proof_extra
        token = snapshot(engine)
        engine.execute_turn(turns[index])
        try:
            if _forced(engine, horizon - 1, 'black', 'win'):
                return 1
            if _forced(engine, horizon - 1, 'black', 'loss'):
                return -1
            return 0
        finally:
            restore(engine, token)

    proof = record(certificate.monotone(
        'never play a proved loss that a move provably escapes',
        score, lambda move: runs[move][0][1],
        lambda move: runs[move][1][1], cases))
    assert proof.kind == 'MONOTONE'
    (plain, a), (guarded, b) = runs[27]
    assert a != b and score(27, a) == -1 and score(27, b) >= 0, (
        'move 27 should leave a forced loss for a move that escapes it')

    # AN UNFINISHED PROOF NEVER ACTS.
    starved, chosen = run(27, True, loss_check_scale=0)
    assert chosen == a and starved.losses_avoided == 0
    assert starved.proofs_unfinished > 0

    # ON FOR THE PLAYER, OFF IN THE SEARCHER.
    from lgref.experiments.search import Searcher
    assert load_royal_chess_searcher(weights).avoid_proved_losses
    assert Searcher(lambda engine, side: 0.5).avoid_proved_losses is False


def test_queen_scan_order_is_identical():
    """IDENTICAL (#279): `queen_moves_enemy` tests `isinstance(..., Queen)`
    before `has_enemy_piece` in its 64-square scan. Both are pure, so the
    order cannot change an answer. The OLD method is rebuilt from the new
    one's own source with that one condition put back, and every legal
    turn -- manipulations included -- is compared over positions from
    seeded random games, some of which must offer manipulations or the
    comparison proves nothing.
    """
    import copy as _copy
    import inspect
    import random as _random
    import textwrap

    import board as board_module
    from board import Board
    from experiments.variants import make_engine

    new_scan = Board.queen_moves_enemy
    source = textwrap.dedent(inspect.getsource(new_scan))
    changed = ('isinstance(sq.piece, Queen) and sq.has_enemy_piece(color)')
    assert changed in source, 'the condition under test is not in the code'
    namespace = dict(vars(board_module))
    exec(source.replace(changed,  # nosec B102 - the repo's own source
                        'sq.has_enemy_piece(color) and '
                        'isinstance(sq.piece, Queen)'), namespace)
    old_scan = namespace['queen_moves_enemy']

    states = []
    rng = _random.Random(279)
    for _game in range(12):
        engine = make_engine('full', max_turns=400)
        for ply in range(rng.randint(10, 120)):
            legal = engine.get_all_legal_turns()
            if not legal or engine.is_game_over():
                break
            engine.execute_turn(rng.choice(legal))
            if ply % 7 == 0:
                states.append(_copy.deepcopy(engine))

    def turns(engine):
        return sorted(repr((t.turn_type, t.from_sq, t.to_sq, t.jump_choice,
                            t.promo_choice, t.transform_target))
                      for t in engine.get_all_legal_turns())

    def with_scan(scan):
        def run(engine):
            original = Board.queen_moves_enemy
            Board.queen_moves_enemy = scan
            try:
                return turns(_copy.deepcopy(engine))
            finally:
                Board.queen_moves_enemy = original
        return run

    proof = record(certificate.identical(
        'queen scan tests isinstance first', with_scan(old_scan),
        with_scan(new_scan), states))
    assert proof.kind == 'IDENTICAL'
    offered = sum(any(t.startswith("('manipulation'") for t in turns(e))
                  for e in states)
    assert offered >= 5, (
        'only {0} sampled positions offer a manipulation, so the scan was '
        'barely exercised'.format(offered))


def test_incremental_threat_squares_are_identical():
    """IDENTICAL (#279): `update_threat_squares` recomputes only the
    pieces whose reach changed since its previous call, and keeps the
    rest.

    THE OLD METHOD is the new one's own source with the incremental
    branch switched off, which is the single-entry cache it replaced:
    a hit when nothing changed, every piece recomputed otherwise. The
    per-piece body moved into `_compute_threat_squares` by dedenting
    alone.

    THE CASES ARE SEQUENCES, not positions, because what is incremental
    is the relation between one call and the next. Each case replays a
    workload -- legal-move generation along a seeded random game, or a
    real search -- and records every piece's threat list at EVERY call,
    in order. Both methods must produce the same record.

    AND THE TEST MUST BE ABLE TO FAIL: with the reach emptied, so no
    piece is ever recomputed for a neighbour's move, the record has to
    differ. Without that a comparison that never exercised a stale list
    would pass for the wrong reason.
    """
    import inspect
    import random as _random
    import textwrap

    import board as board_module
    from board import Board
    from experiments.variants import make_engine
    from lgref.experiments.features import load_royal_chess_searcher

    new_update = Board.update_threat_squares
    source = textwrap.dedent(inspect.getsource(new_update))
    switch = 'if previous is not None and previous[1] == on_intersection:'
    assert switch in source, 'the incremental branch is not in the code'
    namespace = dict(vars(board_module))
    exec(source.replace(switch, 'if False:'),  # nosec B102 - own source
         namespace)
    old_update = namespace['update_threat_squares']

    reused = [0]

    def recording(update, log):
        def run(self):
            lists = {id(sq.piece): sq.piece.threat_squares
                     for row in self.squares for sq in row
                     if sq.piece is not None}
            key = getattr(self, '_threat_key', None)
            update(self)
            moved = self._threat_key is not key
            entry = []
            for row in self.squares:
                for sq in row:
                    piece = sq.piece
                    if piece is None:
                        continue
                    # A list kept across a CHANGED key is the
                    # incremental path; the old method rebuilds them all.
                    if moved and piece.threat_squares is lists.get(
                            id(piece)):
                        reused[0] += 1
                    entry.append((sq.row, sq.col, tuple(
                        (t.row, t.col) for t in piece.threat_squares)))
            log.append(tuple(entry))
        return run

    def game(seed):
        rng = _random.Random(seed)
        engine = make_engine('full', max_turns=400)
        for _ply in range(rng.randint(30, 120)):
            legal = engine.get_all_legal_turns()
            if not legal or engine.is_game_over():
                break
            engine.execute_turn(rng.choice(legal))

    weights = os.path.join(os.path.dirname(__file__), '..', 'weights',
                           'td_royal_chess.json')

    def search(move):
        engine = _reviewer_position(move)
        searcher = load_royal_chess_searcher(
            weights, max_depth=2, resolve_ties=False,
            avoid_proved_losses=False)
        turns = engine.get_all_legal_turns()
        return turns.index(searcher.choose_turn(turns, engine))

    def replay(update):
        def run(case):
            kind, arg = case
            log = []
            Board.update_threat_squares = recording(update, log)
            try:
                result = game(arg) if kind == 'game' else search(arg)
            finally:
                Board.update_threat_squares = new_update
            return result, log
        return run

    cases = [('game', seed) for seed in range(279, 285)] + [
        ('search', 8), ('search', 27)]
    proof = record(certificate.identical(
        'threat squares are computed incrementally', replay(old_update),
        replay(new_update), cases))
    assert proof.kind == 'IDENTICAL'
    assert reused[0] > 1000, (
        'only {0} threat lists were kept between calls, so the '
        'incremental path was barely exercised'.format(reused[0]))

    # THE TEST BITES: a reach that misses the neighbours goes stale.
    real_reach = board_module._threat_reach
    board_module._threat_reach = lambda piece, index: frozenset()
    try:
        stale = replay(new_update)(('game', 279))
    finally:
        board_module._threat_reach = real_reach
    assert stale != replay(old_update)(('game', 279)), (
        'emptying the reach changed nothing, so the comparison above '
        'cannot detect a stale threat list')


def test_threat_squares_share_frozen_squares_identically():
    """IDENTICAL (#279): `_compute_threat_squares` records the shared,
    frozen `FIXED_SQUARES[row][col]` instead of a fresh `Square(row, col)`.

    THE OLD METHOD is the new one's own source with every
    `FIXED_SQUARES[a][b]` put back to `Square(a, b)`.

    THE PREMISE is that sharing cannot be observed -- no entry is
    written to, none is compared by identity -- so three things are
    compared, each under the old method and the new:

    1. every piece's threat list at EVERY call of `update_threat_squares`
       along seeded random games and two real depth-2 searches, as
       coordinates;
    2. every legal turn, manipulations included, at positions from those
       games (the bishop's teleport reads the threat lists);
    3. the move chosen and the node count of real searches, whose
       evaluation reads the threat lists through the features.

    A writer would raise rather than pass silently, and that is checked
    too, along with copy, deepcopy and pickle handing back the shared
    square, which is what keeps a cloned board under the premise.
    """
    import copy as _copy
    import inspect
    import pickle  # nosec B403 - round-trips the repo's own objects
    import random as _random
    import re
    import textwrap

    import board as board_module
    from board import Board
    from experiments.variants import make_engine
    from lgref.experiments.features import load_royal_chess_searcher
    from square import FIXED_SQUARES, FixedSquare, Square

    new_compute = Board._compute_threat_squares
    source = textwrap.dedent(inspect.getsource(new_compute))
    fixed = re.compile(r'FIXED_SQUARES\[(\w+)\]\[(\w+)\]')
    assert len(fixed.findall(source)) == 9, (
        'the threat computation no longer has the nine sites under test')
    namespace = dict(vars(board_module))
    exec(fixed.sub(r'Square(\1, \2)', source),  # nosec B102 - own source
         namespace)
    old_compute = namespace['_compute_threat_squares']

    shared = [0]

    def install(compute):
        Board._compute_threat_squares = compute

    def recording(log):
        real_update = Board.update_threat_squares

        def run(self):
            real_update(self)
            entry = []
            for row in self.squares:
                for sq in row:
                    piece = sq.piece
                    if piece is None:
                        continue
                    for t in piece.threat_squares:
                        if isinstance(t, FixedSquare):
                            shared[0] += 1
                    entry.append((sq.row, sq.col, tuple(
                        (t.row, t.col, t.piece) for t in
                        piece.threat_squares)))
            log.append(tuple(entry))
        return run, real_update

    def turns(engine):
        return sorted(repr((t.turn_type, t.from_sq, t.to_sq, t.jump_choice,
                            t.promo_choice, t.transform_target))
                      for t in engine.get_all_legal_turns())

    def game(seed):
        rng = _random.Random(seed)
        engine = make_engine('full', max_turns=400)
        seen = []
        for ply in range(rng.randint(30, 120)):
            legal = engine.get_all_legal_turns()
            if not legal or engine.is_game_over():
                break
            if ply % 5 == 0:
                seen.append(turns(_copy.deepcopy(engine)))
            engine.execute_turn(rng.choice(legal))
        return seen

    weights = os.path.join(os.path.dirname(__file__), '..', 'weights',
                           'td_royal_chess.json')

    def search(move):
        engine = _reviewer_position(move)
        searcher = load_royal_chess_searcher(
            weights, max_depth=2, resolve_ties=False,
            avoid_proved_losses=False)
        legal = engine.get_all_legal_turns()
        chosen = legal.index(searcher.choose_turn(legal, engine))
        return chosen, searcher.nodes

    def replay(compute):
        def run(case):
            kind, arg = case
            log = []
            install(compute)
            run_update, real_update = recording(log)
            Board.update_threat_squares = run_update
            try:
                result = game(arg) if kind == 'game' else search(arg)
            finally:
                Board.update_threat_squares = real_update
                install(new_compute)
            return result, log
        return run

    cases = [('game', seed) for seed in range(279, 285)] + [
        ('search', 8), ('search', 27)]
    proof = record(certificate.identical(
        'threat squares share frozen squares', replay(old_compute),
        replay(new_compute), cases))
    assert proof.kind == 'IDENTICAL'
    assert shared[0] > 100000, (
        'only {0} shared squares were recorded, so the new path was '
        'barely exercised'.format(shared[0]))

    # THE COMPARISON CAN SEE A WRONG THREAT LIST in the legal turns and
    # in the search, not only in the record: with every list empty, the
    # bishop's teleport and the evaluation must both change.
    def blind(self, piece, row, col):
        piece.threat_squares = []

    blind_game, _log = replay(blind)(('game', 279))
    assert blind_game != replay(old_compute)(('game', 279))[0], (
        'empty threat lists left the legal turns unchanged')
    blind_search, _log = replay(blind)(('search', 8))
    assert blind_search != replay(old_compute)(('search', 8))[0], (
        'empty threat lists left the search unchanged')

    # A WRITER CANNOT EXIST SILENTLY: writing to a shared square raises.
    square = FIXED_SQUARES[3][4]
    for name, value in (('piece', object()), ('row', 0), ('col', 0)):
        with pytest.raises(AttributeError):
            setattr(square, name, value)
    with pytest.raises(AttributeError):
        del square.piece
    assert (square.row, square.col, square.piece) == (3, 4, None)

    # A CLONED BOARD KEEPS THE PREMISE: copies resolve to the shared
    # square, so a clone's lists are just as unwritable.
    assert _copy.copy(square) is square
    assert _copy.deepcopy([square])[0] is square
    assert pickle.loads(pickle.dumps(square)) is square  # nosec B301
    assert square == Square(3, 4) and hash(square) == hash(Square(3, 4))


def test_transformation_check_keeps_the_queens_flags_confined():
    """CONFINED (#330): saving the last-move flags before the queen is
    swapped changes nothing outside the region it fixes.

    THE REGION: the player to move has a queen (base form or
    transformed) with at least one transformation option, carrying
    `moved_last_turn` or `reactive_armed`. Outside it, the full list of
    legal turns and the state after listing them must equal the old
    code's -- `would_transformation_cause_repetition` rebuilt from this
    source with the save put back after the swap. Inside it, the fixed
    listing must leave every flag as it found it, and the sample has to
    reach the region, or the fix was never exercised.
    """
    import copy as _copy
    import inspect
    import random as _random
    import textwrap

    import board as board_module
    from board import Board
    from experiments.variants import make_engine
    from lgref.experiments.features import royal_chess_tactical
    from piece import Queen

    new_check = Board.would_transformation_cause_repetition
    source = textwrap.dedent(inspect.getsource(new_check))
    save = '    saved_turn_flags = self.snapshot_turn_flags()\n'
    swap = '    self.transform_queen(piece, row, col, target_type)\n'
    assert source.count(save) == 1 and source.count(swap) == 1
    assert source.index(save) < source.index(swap), 'the fix is not in'
    old_source = source.replace(save, '').replace(swap, swap + save)
    namespace = dict(vars(board_module))
    exec(old_source, namespace)  # nosec B102 - the repo's own source
    old_check = namespace['would_transformation_cause_repetition']

    def flags(engine):
        return tuple((sq.row, sq.col, sq.piece.moved_last_turn,
                      sq.piece.reactive_armed)
                     for row in engine.board.squares for sq in row
                     if sq.piece is not None)

    def listing(check):
        def run(engine):
            copy = _copy.deepcopy(engine)
            Board.would_transformation_cause_repetition = check
            try:
                turns = sorted(repr((t.turn_type, t.from_sq, t.to_sq,
                                     t.jump_choice, t.promo_choice,
                                     t.transform_target))
                               for t in copy.get_all_legal_turns())
            finally:
                Board.would_transformation_cause_repetition = new_check
            return turns, flags(copy), copy.board.get_state_hash(
                copy.current_player)
        return run

    def inside(engine):
        board = engine.board
        for row in board.squares:
            for sq in row:
                piece = sq.piece
                if (piece is not None
                        and piece.color == engine.current_player
                        and (isinstance(piece, Queen) or piece.is_transformed)
                        and (piece.moved_last_turn or piece.reactive_armed)
                        and board.get_transformation_options(piece)):
                    return True
        return False

    outside, region = [], []
    for seed in range(330, 346):
        rng = _random.Random(seed)
        engine = make_engine('full', max_turns=400)
        for _ply in range(400):
            if engine.is_game_over():
                break
            (region if inside(engine) else outside).append(
                _copy.deepcopy(engine))
            legal = engine.get_all_legal_turns()
            captures = [t for t in legal if royal_chess_tactical(t)]
            engine.execute_turn(rng.choice(
                captures if captures and rng.random() < 0.5 else legal))

    old, new = listing(old_check), listing(new_check)
    proof = record(certificate.confined(
        "transformation check keeps the queen's flags",
        lambda engine: 0 if old(engine) == new(engine) else 1,
        outside[::3]))
    assert proof.kind == 'CONFINED'

    assert region, 'no sampled position was inside the region'
    for engine in region:
        assert new(engine)[1] == flags(engine), (
            'the fixed listing changed a last-move flag')
    assert any(old(engine)[1] != flags(engine) for engine in region), (
        'the old code changed no flag in the region, so the fix was not '
        'exercised')


def test_tactical_turns_are_generated_identically():
    """IDENTICAL (#279): `GameEngine.get_tactical_turns` lists exactly the
    turns of `get_all_legal_turns` that `royal_chess_tactical` accepts,
    and the searcher, reading those at its horizon and in quiescence,
    searches the same moves in the same order.

    THREE PREMISES, each checked directly:

    1. THE LISTS. At every sampled position, the tactical list equals the
       tactical filter of the full list, turn for turn, every field
       compared. The positions come from seeded games of three kinds:
       capture-happy random play, pawn pushes so that captures promote,
       and kings stepping back and forth so that positions repeat. Every
       kind of capture in the rules must appear, and so must positions
       where the repetition filter and the tiny-endgame filter are live,
       or the filters' premise was never exercised.
    2. THE STATE. Generation changes the engine (turn-start flags, the
       queens' lines of sight), so after each generator the position's
       state hash and every piece's flags must agree -- including after
       the tactical list and then the full one, which is what the
       searcher's fallback does.
    3. THE SEARCH. Real searches with and without the tactical list must
       choose the same move, with the same node count and the same value
       for every root move. Without
       it, every changed line of the searcher is switched off, which is
       the previous implementation.

    AND IT CAN FAIL: a tactical list that loses its last turn changes
    the search.
    """
    import copy as _copy
    import random as _random

    from experiments.variants import make_engine
    from lgref.experiments.features import (load_royal_chess_searcher,
                                            royal_chess_tactical,
                                            royal_chess_tactical_turns)
    from piece import Bishop, Boulder, King, Pawn

    def signature(turn):
        piece = turn.piece
        return (turn.turn_type, turn.from_sq, turn.to_sq, turn.jump_choice,
                turn.promo_choice, turn.transform_target, turn.is_capture,
                turn.has_jump_offer, type(piece).__name__,
                getattr(piece, 'color', None))

    def state(engine):
        board = engine.board
        flags = tuple(
            (sq.row, sq.col, sq.piece.invulnerable, sq.piece.moved_by_queen,
             tuple((t.row, t.col) for t in
                   getattr(sq.piece, 'line_of_sight', ()) or ()))
            for row in board.squares for sq in row if sq.piece is not None)
        return (board.get_state_hash(engine.current_player), flags)

    seen = collections.Counter()

    def kind(engine, turn):
        piece = turn.piece
        if turn.turn_type == 'manipulation':
            return 'manipulation capture'
        if isinstance(piece, Bishop):
            return 'bishop reactive capture'
        if turn.jump_choice is not None:
            return 'knight jump-capture'
        if isinstance(piece, Boulder):
            return 'boulder takes a pawn'
        target = engine.board.squares[turn.to_sq[0]][turn.to_sq[1]].piece
        if isinstance(piece, King) and target.color == engine.current_player:
            return 'king takes its own piece'
        if turn.promo_choice is not None:
            return 'capture that promotes'
        return 'landing capture'

    def check(engine):
        full_engine = _copy.deepcopy(engine)
        full = [signature(t) for t in full_engine.get_all_legal_turns()
                if royal_chess_tactical(t)]
        tactical_engine = _copy.deepcopy(engine)
        tactical = tactical_engine.get_tactical_turns()
        assert [signature(t) for t in tactical] == full
        assert state(tactical_engine) == state(full_engine)
        both = _copy.deepcopy(engine)
        both.get_tactical_turns()
        assert ([signature(t) for t in both.get_all_legal_turns()]
                == [signature(t) for t in
                    _copy.deepcopy(engine).get_all_legal_turns()])
        assert state(both) == state(full_engine)
        for turn in tactical:
            seen[kind(tactical_engine, turn)] += 1
        if engine.board.tiny_endgame_active:
            seen['tiny endgame live'] += 1
        if engine.board._any_state_seen_twice():
            seen['repetition filter live'] += 1

    # THREE POLICIES: capture-happy random play; pawn pushes, so that
    # captures promote; and, after a random opening, both kings stepping
    # back and forth, so that positions repeat and the repetition filter
    # is live.
    # Seeds 289, 312 and 315 are random games that reach the tiny
    # endgame; most random games end before it activates.
    games = ([(seed, 'random') for seed in (279, 280, 281, 282, 283, 289,
                                            312, 315)]
             + [(seed, 'push') for seed in range(290, 294)]
             + [(seed, 'shuffle') for seed in range(294, 296)])
    for seed, policy in games:
        rng = _random.Random(seed)
        engine = make_engine('full', max_turns=400)
        home = {}
        for ply in range(90 if policy == 'shuffle' else 400):
            if engine.is_game_over():
                break
            if ply % 2 == 0 or policy == 'shuffle':
                check(engine)
            legal = engine.get_all_legal_turns()
            captures = [t for t in legal if royal_chess_tactical(t)]
            promotions = [t for t in legal if t.promo_choice is not None]
            pushes = [t for t in legal if isinstance(t.piece, Pawn)
                      and t.turn_type == 'move'
                      and t.to_sq[0] != t.from_sq[0]]
            kings = [t for t in legal if isinstance(t.piece, King)
                     and t.turn_type == 'move' and not t.is_capture]
            mover = engine.current_player
            if policy == 'shuffle' and ply >= 30 and kings:
                back = [t for t in kings if t.to_sq == home.get(mover)]
                choice = back[0] if back else rng.choice(kings)
                home[mover] = choice.from_sq
                engine.execute_turn(choice)
                continue
            if policy == 'push' and (promotions or pushes):
                pool = promotions or pushes
            elif captures and rng.random() < 0.5:
                pool = captures
            else:
                pool = legal
            engine.execute_turn(rng.choice(pool))

    for needed in ('manipulation capture', 'bishop reactive capture',
                   'knight jump-capture', 'boulder takes a pawn',
                   'king takes its own piece', 'capture that promotes',
                   'landing capture', 'tiny endgame live',
                   'repetition filter live'):
        assert seen[needed] > 0, (
            'no sampled position had a {0}, so that case was never '
            'compared: {1}'.format(needed, dict(seen)))

    weights = os.path.join(os.path.dirname(__file__), '..', 'weights',
                           'td_royal_chess.json')

    def searching(tactical_turns):
        def run(move):
            engine = _reviewer_position(move)
            searcher = load_royal_chess_searcher(
                weights, max_depth=2, resolve_ties=False,
                avoid_proved_losses=False)
            searcher.tactical_turns = tactical_turns
            legal = engine.get_all_legal_turns()
            chosen = legal.index(searcher.choose_turn(legal, engine))
            return chosen, searcher.nodes, sorted(searcher.root_values.items())
        return run

    proof = record(certificate.identical(
        'tactical turns are generated on their own', searching(None),
        searching(royal_chess_tactical_turns), [8, 15, 27]))
    assert proof.kind == 'IDENTICAL'

    def short(engine):
        return royal_chess_tactical_turns(engine)[:-1] or None

    assert searching(short)(15) != searching(None)(15), (
        'a tactical list missing a turn left the search unchanged, so the '
        'comparison above cannot see a wrong list')


def test_cheap_first_legality_check_is_identical():
    """IDENTICAL (#279): `Board.has_legal_moves` gives the same answer as
    the full scan it replaced, now kept as `_has_legal_moves_full`, and
    leaves the board in the same state.

    THE NEW CHECK IS A CHEAP FIRST PASS AND THEN THE FULL SCAN. Two
    premises, each checked directly:

    1. THE ANSWER. At every sampled position, for both players, the new
       check and the full scan answer the same. Real positions almost
       always answer at the first pass, so each position is also checked
       in variants that defeat it: the player's cheap pieces frozen and
       the boulder removed, so the fallback must answer; everything
       frozen, with and without the boulder, and with the player's queens
       removed so that the boulder acts alone -- including on White's
       first turn, when it may not move; only the king able to act, under
       a repetition rule that forbids every king move; and, in the tiny
       endgame,
       every royal distance at its limit, so the filters remove the cheap
       pieces' quiet moves. All four outcomes must appear: answered by
       the first pass, answered by the fallback, no legal move at all,
       and a position the full scan calls lost in which a first pass
       without the filters would have found a move.
    2. THE STATE. After either check, the state hash, every piece's
       flags and pending moves, the repetition history and the distance
       counts must agree.

    And real searches with the previous check and the new one choose the
    same move with the same node count and root values.

    AND IT CAN FAIL: the last of those four outcomes is the bite. A first
    pass that forgot the filters would answer True there, and the
    comparison would see it.
    """
    import copy as _copy
    import random as _random

    from board import Board
    from experiments.variants import make_engine
    from lgref.experiments.features import (load_royal_chess_searcher,
                                            royal_chess_tactical)
    from piece import Bishop, Boulder, King, Queen

    def state(board, color):
        pieces = tuple(
            (sq.row, sq.col, type(sq.piece).__name__, sq.piece.color,
             sq.piece.invulnerable, sq.piece.moved_by_queen,
             sq.piece.is_transformed, len(sq.piece.moves),
             tuple((t.row, t.col) for t in
                   getattr(sq.piece, 'line_of_sight', ()) or ()))
            for row in board.squares for sq in row if sq.piece is not None)
        boulder = board.boulder
        return (board.get_state_hash(color), pieces,
                sorted(board.state_history.items()),
                list(board.distance_counts),
                None if boulder is None else len(boulder.moves))

    def without_boulder(board):
        for row in board.squares:
            for sq in row:
                if isinstance(sq.piece, Boulder):
                    sq.piece = None
        board.boulder = None

    def freeze(board, color, bishops):
        frozen = _copy.deepcopy(board)
        for row in frozen.squares:
            for sq in row:
                if (sq.piece is not None and sq.piece.color == color
                        and (bishops or not isinstance(sq.piece, Bishop))):
                    sq.piece.moved_by_queen = True
        return frozen

    def variants(board, color):
        yield 'as played', board
        everything = freeze(board, color, bishops=True)
        yield 'everything but the boulder frozen', everything
        everything = _copy.deepcopy(everything)
        without_boulder(everything)
        yield 'everything frozen', everything
        cheap = freeze(board, color, bishops=False)
        without_boulder(cheap)
        yield 'cheap pieces frozen', cheap
        # No queen, so no transformation and no manipulation: the boulder
        # alone can act -- and on White's first turn it may not.
        alone = _copy.deepcopy(everything)
        for row in alone.squares:
            for sq in row:
                if (sq.piece is not None and sq.piece.color == color
                        and (isinstance(sq.piece, Queen)
                             or sq.piece.is_transformed)):
                    sq.piece = None
        boulder = freeze(board, color, bishops=True)
        for row in boulder.squares:
            for sq in row:
                if (sq.piece is not None and sq.piece.color == color
                        and (isinstance(sq.piece, Queen)
                             or sq.piece.is_transformed)):
                    sq.piece = None
        yield 'only the boulder can act', boulder
        if color == 'white' and any(isinstance(sq.piece, Boulder)
                                    for row in boulder.squares for sq in row):
            # The game starts with the boulder on an intersection, so play
            # never reaches White's first turn with it on a square; the
            # rule that it may not move then must still be compared.
            first = _copy.deepcopy(boulder)
            first.turn_number = 0
            yield "the boulder on White's first turn", first
        # Only the king can act, under a repetition rule that forbids every
        # king move: both checks judge by the same rule, so only a first
        # pass that skipped the filter could answer differently.
        for row in alone.squares:
            for sq in row:
                if isinstance(sq.piece, King) and sq.piece.color == color:
                    sq.piece.moved_by_queen = False
        alone._any_state_seen_twice = lambda: True
        alone.would_cause_repetition = (
            lambda piece, move, next_player: isinstance(piece, King))
        yield 'every king move repeats', alone
        if board.tiny_endgame_active:
            limited = _copy.deepcopy(board)
            without_boulder(limited)
            limited.distance_counts = [3] * len(limited.distance_counts)
            yield 'distances at their limit', limited

    def careless(board, color):
        """The first pass with the filters switched off."""
        saved = Board.filter_repetition_moves, Board.filter_endgame_moves
        Board.filter_repetition_moves = lambda *args: None
        Board.filter_endgame_moves = lambda *args: None
        try:
            return board._cheap_piece_has_move(color)
        finally:
            (Board.filter_repetition_moves,
             Board.filter_endgame_moves) = saved

    seen = collections.Counter()

    def compare(board, color, label):
        new_board = _copy.deepcopy(board)
        full_board = _copy.deepcopy(board)
        first = _copy.deepcopy(board)._cheap_piece_has_move(color)
        new = new_board.has_legal_moves(color)
        full = full_board._has_legal_moves_full(color)
        assert new == full, (label, color)
        assert state(new_board, color) == state(full_board, color), label
        if first:
            seen['answered by the first pass'] += 1
        elif full:
            seen['answered by the fallback'] += 1
        else:
            seen['no legal move'] += 1
        seen[(label, full)] += 1
        if not full and careless(_copy.deepcopy(board), color):
            seen['a careless first pass answers wrongly'] += 1
        return full

    games = ([(seed, 'random') for seed in (279, 289, 312, 315)]
             + [(seed, 'shuffle') for seed in (294, 295)])
    for seed, policy in games:
        rng = _random.Random(seed)
        engine = make_engine('full', max_turns=400)
        home = {}
        for ply in range(90 if policy == 'shuffle' else 400):
            if engine.is_game_over():
                break
            board = engine.board
            if board.tiny_endgame_active:
                seen['tiny endgame live'] += 1
            if board._any_state_seen_twice():
                seen['repetition filter live'] += 1
            if ply % 3 == 0 or board.tiny_endgame_active:
                for color in ('white', 'black'):
                    for label, variant in variants(board, color):
                        compare(variant, color, label)
            legal = engine.get_all_legal_turns()
            captures = [t for t in legal if royal_chess_tactical(t)]
            kings = [t for t in legal if isinstance(t.piece, King)
                     and t.turn_type == 'move' and not t.is_capture]
            mover = engine.current_player
            if policy == 'shuffle' and ply >= 30 and kings:
                back = [t for t in kings if t.to_sq == home.get(mover)]
                choice = back[0] if back else rng.choice(kings)
                home[mover] = choice.from_sq
                engine.execute_turn(choice)
                continue
            pool = captures if captures and rng.random() < 0.5 else legal
            engine.execute_turn(rng.choice(pool))

    for needed in ('answered by the first pass', 'answered by the fallback',
                   'no legal move', 'a careless first pass answers wrongly',
                   'tiny endgame live', 'repetition filter live'):
        assert seen[needed] > 0, (
            'no sampled position was {0}, so that case was never '
            'compared: {1}'.format(needed, dict(seen)))

    weights = os.path.join(os.path.dirname(__file__), '..', 'weights',
                           'td_royal_chess.json')

    def searching(check):
        def run(move):
            saved = Board.has_legal_moves
            Board.has_legal_moves = check
            try:
                engine = _reviewer_position(move)
                searcher = load_royal_chess_searcher(
                    weights, max_depth=2, resolve_ties=False,
                    avoid_proved_losses=False)
                legal = engine.get_all_legal_turns()
                chosen = legal.index(searcher.choose_turn(legal, engine))
                return (chosen, searcher.nodes,
                        sorted(searcher.root_values.items()))
            finally:
                Board.has_legal_moves = saved
        return run

    proof = record(certificate.identical(
        'the legality check visits cheap pieces first',
        searching(Board._has_legal_moves_full),
        searching(Board.has_legal_moves), [8, 15, 27]))
    assert proof.kind == 'IDENTICAL'


def test_the_threat_key_survives_an_undo():
    """IDENTICAL (#279): `undo.restore` puts the snapshot's threat key
    back instead of clearing it, so the next `update_threat_squares`
    recomputes only what differs from it rather than every piece.

    THE OLD METHOD is the new restore followed by clearing the key, which
    is exactly what `restore` did before.

    THE CASES ARE SEQUENCES, as for the incremental threat squares:
    every piece's threat list at EVERY call of `update_threat_squares`,
    in order, must be the same under both. Two workloads: real depth-2
    searches, which undo after every move they try, and seeded random
    games that, at every ply, snapshot, play a random turn, list the
    turns there, undo, and list the turns again. The choice of move,
    the node count and the root values of the searches are compared
    too.

    THE PREMISE MUST BE EXERCISED: many updates right after a restore
    must find the key kept and recompute fewer pieces than stand on the
    board, or the comparison never saw a kept key.

    AND IT CAN FAIL: a restore that keeps the key but leaves each piece
    holding the threat list from the position it undid -- the failure
    the premise rules out -- must change the record.
    """
    import random as _random

    from board import Board
    from experiments.variants import make_engine
    from lgref.experiments import search as search_module
    from lgref.experiments import undo
    from lgref.experiments.features import load_royal_chess_searcher

    new_restore = undo.restore

    def clearing_restore(engine, token):
        new_restore(engine, token)
        engine.board._threat_key = None

    def stale_restore(engine, token):
        held = {id(sq.piece): sq.piece.threat_squares
                for row in engine.board.squares for sq in row
                if sq.piece is not None}
        new_restore(engine, token)
        for row in engine.board.squares:
            for sq in row:
                if sq.piece is not None and id(sq.piece) in held:
                    sq.piece.threat_squares = held[id(sq.piece)]

    real_update = Board.update_threat_squares
    real_compute = Board._compute_threat_squares
    after_restore = [False]
    kept = collections.Counter()

    def recording(log):
        def update(self):
            fresh = after_restore[0]
            after_restore[0] = False
            computed = [0]

            def compute(board, piece, row, col):
                computed[0] += 1
                return real_compute(board, piece, row, col)

            Board._compute_threat_squares = compute
            try:
                real_update(self)
            finally:
                Board._compute_threat_squares = real_compute
            entry = tuple(
                (sq.row, sq.col, tuple(
                    (t.row, t.col) for t in sq.piece.threat_squares))
                for row in self.squares for sq in row
                if sq.piece is not None)
            if fresh:
                kept['updates after a restore'] += 1
                if computed[0] < len(entry):
                    kept['updates after a restore that kept lists'] += 1
            log.append(entry)
        return update

    def watched(restore):
        def run(engine, token):
            restore(engine, token)
            after_restore[0] = True
        return run

    def game(seed):
        rng = _random.Random(seed)
        engine = make_engine('full', max_turns=400)
        for _ply in range(rng.randint(30, 90)):
            legal = engine.get_all_legal_turns()
            if not legal or engine.is_game_over():
                break
            token = undo.snapshot(engine)
            engine.execute_turn(rng.choice(legal))
            if not engine.is_game_over():
                engine.get_all_legal_turns()
            undo.restore(engine, token)
            engine.get_all_legal_turns()
            engine.execute_turn(rng.choice(legal))
        return engine.turn_number

    weights = os.path.join(os.path.dirname(__file__), '..', 'weights',
                           'td_royal_chess.json')

    def search(move):
        engine = _reviewer_position(move)
        searcher = load_royal_chess_searcher(
            weights, max_depth=2, resolve_ties=False,
            avoid_proved_losses=False)
        turns = engine.get_all_legal_turns()
        chosen = turns.index(searcher.choose_turn(turns, engine))
        return chosen, searcher.nodes, sorted(searcher.root_values.items())

    def replay(restore):
        def run(case):
            kind, arg = case
            log = []
            Board.update_threat_squares = recording(log)
            # The searcher imports `restore` by name, so both are swapped.
            undo.restore = search_module.restore = watched(restore)
            try:
                result = game(arg) if kind == 'game' else search(arg)
            finally:
                Board.update_threat_squares = real_update
                undo.restore = search_module.restore = new_restore
            return result, log
        return run

    cases = [('game', seed) for seed in range(279, 283)] + [
        ('search', 8), ('search', 27)]
    proof = record(certificate.identical(
        'the threat key survives an undo', replay(clearing_restore),
        replay(new_restore), cases))
    assert proof.kind == 'IDENTICAL'
    assert kept['updates after a restore that kept lists'] > 1000, (
        'only {0} updates after a restore kept any threat list, so the '
        'kept key was barely exercised: {1}'.format(
            kept['updates after a restore that kept lists'], dict(kept)))

    # THE TEST BITES: a kept key over the undone position's lists.
    assert (replay(stale_restore)(('game', 279))
            != replay(clearing_restore)(('game', 279))), (
        'stale threat lists after an undo changed nothing, so the '
        'comparison above cannot detect them')


def _with_the_rule_of_664(text):
    """An old `board.py` whose `get_state_hash` decides the two flags of
    the last move by the rules of #664 and #666, knows White's first turn,
    and counts the other marks as #667 says. The two tests below are about HOW the board is walked, so the
    old walk is given the new rules, asked from fresh scans of the board."""
    import re
    squares = "for r in range(ROWS) for c in range(COLS) "
    queens = ("{colour: [(r, c) " + squares
              + "if isinstance(self.squares[r][c].piece, Queen) "
              "and self.squares[r][c].piece.color == colour "
              "and not self.squares[r][c].piece.is_transformed] "
              "for colour in ('white', 'black')}")
    with_flag = ("[(r, c) " + squares
                 + "if self.squares[r][c].piece is not None "
                 "and self.squares[r][c].piece.%s]")
    text, count = re.subn(
        r"\(any_reactive_armed\s+or self\._enemy_base_queen_has_los_to\("
        r"\s*enemy_of_moved, row, col\)\s+or "
        r"self\._enemy_knight_at_chebyshev_1\(\s*enemy_of_moved, row, col\)\)",
        lambda _m: "self._moved_flag_matters(next_player, row, col, "
        + queens + ", " + with_flag % 'reactive_armed' + ")", text)
    assert count == 1
    for old, new in (
            ("reactive_armed = piece.reactive_armed\n",
             "reactive_armed = bool(piece.reactive_armed and "
             + with_flag % 'moved_last_turn'
             + " and not (lambda t: self.squares[t[0]][t[1]].piece"
             ".invulnerable)(" + with_flag % 'moved_last_turn' + "[0])"
             " and self._armed_bishop_reaches(next_player, row, col, "
             + with_flag % 'moved_last_turn' + "[0], " + queens + "))\n"),
            ("piece.moved_by_queen,",
             "piece.moved_by_queen and self._has_turn(row, col),"),
            ("self._effective_boulder_last_square(", "self._no_return_square("),
            ("state.append(('invulnerable', tuple(",
             "state.append(('invulnerable', (lambda found: tuple(q for q in found "
             "if self._invulnerability_matters(next_player, *q, " + queens
             + ", " + with_flag % 'reactive_armed' + ")))("),
            ("self.boulder.cooldown, self.boulder.last_square))",
             "self.boulder.cooldown, self.boulder.last_square, "
             "next_player == 'white' and self.turn_number == 0))")):
        where = text.index('def get_state_hash')
        assert text.count(old, where) == 1, old
        text = text[:where] + text[where:].replace(old, new)
    return text


def _state_hash_before_one_pass():
    """`Board.get_state_hash` as it was before it walked the board once
    (#279), loaded from git and bound to today's module, so that it sees
    today's piece classes and calls today's helper methods."""
    import subprocess

    import board as board_module

    root = os.path.join(os.path.dirname(__file__), '..', '..')
    blob = subprocess.run(
        ['git', 'show', 'c0a9a5a:src/board.py'], cwd=root,
        stdout=subprocess.PIPE, timeout=120, check=True)
    namespace = {'__name__': 'board_before_one_pass'}
    text = _with_the_rule_of_664(blob.stdout.decode())
    exec(compile(text, 'board.py@c0a9a5a', 'exec'), namespace)
    # the scans are written as comprehensions, which see the module only
    code = namespace['Board'].get_state_hash.__code__
    return types.FunctionType(code, board_module.__dict__,
                              'get_state_hash')


def test_the_state_hash_is_built_in_one_pass():
    """IDENTICAL (#279): `get_state_hash` walks the squares once instead
    of three times.

    THE OLD METHOD is the previous function, loaded from git (c0a9a5a).

    THE CASES ARE SEQUENCES: every hash returned, in order, by seeded
    random games, by seeded games in which random handfuls of pieces are
    marked invulnerable before each hash, and by two real depth-2
    searches. The searches' move, node count and root values are
    compared too.

    THE PREMISE MUST BE EXERCISED: many hashes must be taken with a
    bishop reactive-armed while another piece carries the moved flag,
    and with two or more pieces invulnerable, or the walk's two
    shortcuts were never put to the test.

    AND IT CAN FAIL: a walk that forgets the arming, and one that lists
    the invulnerable squares column by column, must each change the
    record.
    """
    import random as _random

    from board import Board
    from experiments.variants import make_engine
    from lgref.experiments.features import load_royal_chess_searcher

    old_hash = _state_hash_before_one_pass()
    new_hash = Board.get_state_hash
    seen = collections.Counter()

    def mutant(name, old, new):
        """Today's function with one line of its text changed."""
        import inspect
        import textwrap

        import board as board_module

        source = textwrap.dedent(inspect.getsource(new_hash))
        assert source.count(old) == 1, old
        namespace = {}
        exec(compile(source.replace(old, new), name, 'exec'),
             board_module.__dict__, namespace)
        return namespace['get_state_hash']

    def recording(log, hash_function):
        def get_state_hash(self, next_player):
            state = hash_function(self, next_player)
            pieces = [sq.piece for row in self.squares for sq in row
                      if sq.piece is not None]
            if (any(p.reactive_armed for p in pieces)
                    and any(p.moved_last_turn and not p.reactive_armed
                            for p in pieces)):
                seen['armed bishop and a moved piece'] += 1
            if sum(1 for p in pieces if p.invulnerable) >= 2:
                seen['two or more invulnerable'] += 1
            log.append(state)
            return state
        return get_state_hash

    def game(seed):
        rng = _random.Random(seed)
        engine = make_engine('full', max_turns=400)
        while not engine.is_game_over():
            legal = engine.get_all_legal_turns()
            if not legal:
                break
            engine.execute_turn(rng.choice(legal))
        return engine.turn_number, engine.winner

    def scattered(seed):
        """A seeded game in which, before every turn, a random handful
        of pieces is marked invulnerable and the board hashed. Play never
        leaves more than one piece invulnerable at a recorded position --
        each knight's status is cleared before the opponent's position
        is recorded -- so only boards like these test the premise that
        row-major order is sorted order."""
        rng = _random.Random(seed)
        engine = make_engine('full', max_turns=400)
        board = engine.board
        while not engine.is_game_over():
            pieces = [sq.piece for row in board.squares for sq in row
                      if sq.piece is not None]
            chosen = rng.sample(pieces, min(len(pieces), rng.randint(2, 6)))
            before = [p.invulnerable for p in chosen]
            for piece in chosen:
                piece.invulnerable = True
            board.get_state_hash(engine.current_player)
            for piece, flag in zip(chosen, before):
                piece.invulnerable = flag
            legal = engine.get_all_legal_turns()
            if not legal:
                break
            engine.execute_turn(rng.choice(legal))
        return engine.turn_number, engine.winner

    weights = os.path.join(os.path.dirname(__file__), '..', 'weights',
                           'td_royal_chess.json')

    def search(move):
        engine = _reviewer_position(move)
        searcher = load_royal_chess_searcher(
            weights, max_depth=2, resolve_ties=False,
            avoid_proved_losses=False)
        turns = engine.get_all_legal_turns()
        chosen = turns.index(searcher.choose_turn(turns, engine))
        return chosen, searcher.nodes, sorted(searcher.root_values.items())

    play = {'game': game, 'scattered': scattered, 'search': search}

    def replay(hash_function):
        def run(case):
            kind, arg = case
            log = []
            Board.get_state_hash = recording(log, hash_function)
            try:
                result = play[kind](arg)
            finally:
                Board.get_state_hash = new_hash
            return result, log
        return run

    cases = ([('game', seed) for seed in range(279, 291)]
             + [('scattered', seed) for seed in range(279, 283)]
             + [('search', 8), ('search', 27)])
    proof = record(certificate.identical(
        'the state hash is built in one pass', replay(old_hash),
        replay(new_hash), cases))
    assert proof.kind == 'IDENTICAL'
    for what in ('armed bishop and a moved piece',
                 'two or more invulnerable'):
        assert seen[what] > 100, (
            'only {0} hashes were taken with {1}, so that branch of the '
            'walk was barely exercised: {2}'.format(
                seen[what], what, dict(seen)))

    # THE TEST BITES: each shortcut, done wrong, changes the record.
    # Forgets the arming, so a moved piece is pinned only by the queen
    # and knight checks.
    unarmed = mutant(
        'unarmed', 'armed_bishops.append((len(state), row, col))', 'pass')
    # Lists the invulnerable squares column by column.
    by_column = mutant(
        'by_column', "for row, col in invulnerable\n",
        "for row, col in sorted(invulnerable, key=lambda rc: rc[::-1])\n")
    reference = [replay(old_hash)(case) for case in cases]
    for name, wrong in (('unarmed', unarmed), ('by_column', by_column)):
        assert [replay(wrong)(case) for case in cases] != reference, (
            '{0} changed no hash, so the comparison above cannot detect '
            'it'.format(name))


def _legacy_module_text(commit):
    """`lgref/experiments/legacy.py` as it stood at `commit`."""
    import subprocess

    root = os.path.join(os.path.dirname(__file__), '..', '..')
    blob = subprocess.run(
        ['git', 'show', '{0}:lgref/experiments/legacy.py'.format(commit)],
        cwd=root, stdout=subprocess.PIPE, timeout=120, check=True)
    return blob.stdout.decode()


def _legacy_from_text(text, name):
    """The `royal_chess` defined by a text of `legacy.py`."""
    namespace = {'__name__': name}
    exec(compile(text, name, 'exec'), namespace)
    return namespace['royal_chess']


def test_the_evaluation_walks_the_threat_squares_once():
    """IDENTICAL (#279): `legacy.royal_chess`, the shipped player's
    evaluation, reads the threat squares once instead of twice.

    THE OLD METHOD is the frozen copy as it stood at c0a9a5a, loaded from
    git.

    THE CASES ARE SEQUENCES: every feature dictionary the evaluation
    returns, compared as a list of items so that the key ORDER must
    match as well as the keys and values. Three workloads: the position
    after every turn of seeded random games; every evaluation inside two
    real depth-2 searches, whose move, node count and root values are
    compared too; and seeded games in which every threat list is
    replaced by a random one before it is read, so that a piece can
    reach nothing, a colour can reach its own pieces, and both colours
    can reach the same square -- layouts play reaches rarely or never.
    In some of those, a few pieces are given a THIRD colour for the
    evaluation alone. Royal Chess has two sides, but the premises do
    not depend on that, and with two sides two of the ways to get them
    wrong change nothing: a colour that reaches nothing still has its
    `Covers` preset to 0, and a piece has only one enemy colour.

    THE PREMISE MUST BE EXERCISED: many evaluations must find a piece
    reached both by its own colour (which must not count) and by the
    enemy (which must); some must find a piece reached by two other
    colours, which counts twice; and some must find a third colour
    that reaches nothing, which gets no `Covers` entry.

    AND IT CAN FAIL: counting a piece's own colour as an attacker,
    charging an attack to the attacker instead of the piece's owner,
    giving a colour that reaches nothing a `Covers` entry, and counting
    a piece once however many colours reach it, must each change the
    record.
    """
    import inspect
    import random as _random

    from board import Board
    from experiments.variants import make_engine
    from lgref.experiments import legacy as legacy_module
    from lgref.experiments.features import load_royal_chess_searcher
    from square import Square

    old_eval = _legacy_from_text(_legacy_module_text('c0a9a5a'),
                                 'legacy_at_c0a9a5a')
    new_eval = legacy_module.royal_chess
    seen = collections.Counter()
    sides = ('white', 'black', 'green')

    def note(board):
        reach = {}
        for row in board.squares:
            for sq in row:
                piece = sq.piece
                if piece is None or piece.color not in sides:
                    continue
                for t in piece.threat_squares or ():
                    reach.setdefault((t.row, t.col), set()).add(piece.color)
        for row in board.squares:
            for sq in row:
                piece = sq.piece
                if piece is None or piece.color not in sides:
                    continue
                colours = reach.get((sq.row, sq.col), set())
                if piece.color in colours and colours - {piece.color}:
                    seen['own and enemy reach'] += 1
                    break
            else:
                continue
            break
        if any(len(reach.get((sq.row, sq.col), set())
                   - {sq.piece.color}) >= 2
               for row in board.squares for sq in row
               if sq.piece is not None):
            seen['two other colours reach a piece'] += 1
        present = {sq.piece.color for row in board.squares for sq in row
                   if sq.piece is not None}
        if 'green' in present and not any('green' in c
                                          for c in reach.values()):
            seen['a third colour reaching nothing'] += 1

    def recording(log, evaluate):
        def royal_chess(engine):
            features = evaluate(engine)
            note(engine.board)
            log.append(list(features.items()))
            return features
        return royal_chess

    real_update = Board.update_threat_squares

    def scrambled(rng):
        """`update_threat_squares` replaced by random lists -- the same
        ones under both evaluations, because the generator is seeded."""
        def update(self):
            pieces = [sq.piece for row in self.squares for sq in row
                      if sq.piece is not None]
            for piece in pieces:
                piece.threat_squares = [
                    Square(rng.randrange(8), rng.randrange(8))
                    for _ in range(rng.choice((0, 0, 1, 3, 8)))]
            if rng.random() < 0.2:
                colour = rng.choice(sides)
                for piece in pieces:
                    if piece.color == colour:
                        piece.threat_squares = []
        return update

    def game(seed, scramble=False):
        rng = _random.Random(seed)
        engine = make_engine('full', max_turns=400)
        while not engine.is_game_over():
            recoloured = []
            if scramble:
                Board.update_threat_squares = scrambled(
                    _random.Random(rng.random()))
                if rng.random() < 0.5:
                    pieces = [sq.piece for row in engine.board.squares
                              for sq in row if sq.piece is not None
                              and sq.piece.color in sides]
                    for piece in rng.sample(pieces, min(3, len(pieces))):
                        recoloured.append((piece, piece.color))
                        piece.color = 'green'
            try:
                legacy_module.royal_chess(engine)
            finally:
                Board.update_threat_squares = real_update
                for piece, colour in recoloured:
                    piece.color = colour
            if scramble:
                # The lists are nonsense now; the next update must
                # recompute every piece.
                engine.board._threat_key = None
            legal = engine.get_all_legal_turns()
            if not legal:
                break
            engine.execute_turn(rng.choice(legal))
        return engine.turn_number, engine.winner

    weights = os.path.join(os.path.dirname(__file__), '..', 'weights',
                           'td_royal_chess.json')

    def search(move):
        engine = _reviewer_position(move)
        searcher = load_royal_chess_searcher(
            weights, max_depth=2, resolve_ties=False,
            avoid_proved_losses=False)
        turns = engine.get_all_legal_turns()
        chosen = turns.index(searcher.choose_turn(turns, engine))
        return chosen, searcher.nodes, sorted(searcher.root_values.items())

    play = {'game': game, 'search': search,
            'scrambled': lambda seed: game(seed, scramble=True)}

    def replay(evaluate):
        def run(case):
            kind, arg = case
            log = []
            # The loader imports `royal_chess` from the module when it
            # builds the searcher, so patching the module is enough.
            legacy_module.royal_chess = recording(log, evaluate)
            try:
                result = play[kind](arg)
            finally:
                legacy_module.royal_chess = new_eval
            return result, log
        return run

    cases = ([('game', seed) for seed in range(279, 285)]
             + [('scrambled', seed) for seed in range(279, 285)]
             + [('search', 8), ('search', 27)])
    proof = record(certificate.identical(
        'the evaluation walks the threat squares once', replay(old_eval),
        replay(new_eval), cases))
    assert proof.kind == 'IDENTICAL'
    for what, least in (('own and enemy reach', 1000),
                        ('two other colours reach a piece', 100),
                        ('a third colour reaching nothing', 20)):
        assert seen[what] > least, (
            'only {0} evaluations had {1}, so that part of the walk was '
            'barely exercised: {2}'.format(seen[what], what, dict(seen)))

    # THE TEST BITES: each way of miscounting `Attacked` changes the
    # record. Built after the proof, so that a change to the
    # evaluation's text fails the comparison rather than this step.
    text = inspect.getsource(legacy_module)
    test = 'if attacker != owner and square in reached:'
    charge = "counts[(owner, 'Attacked')] += 1"
    gate = '                if reach:\n'
    for line in (test, charge, gate):
        assert text.count(line) == 1, line
    mutants = (
        ('own_too', text.replace(test, 'if square in reached:')),
        ('charged_to_attacker',
         text.replace(charge, "counts[(attacker, 'Attacked')] += 1")),
        ('a_set_for_every_colour',
         text.replace(gate, '                if True:\n')),
        ('once_per_piece',
         text.replace(charge, charge + '\n                    break')))
    reference = [replay(old_eval)(case) for case in cases]
    for name, mutant in mutants:
        wrong = _legacy_from_text(mutant, name)
        assert [replay(wrong)(case) for case in cases] != reference, (
            '{0} changed no evaluation, so the comparison above cannot '
            'detect it'.format(name))


def test_the_recorded_state_hash_is_reused():
    """IDENTICAL (#279): the hash `record_state` takes at the end of a
    turn is reused by `execute_turn` for the turn record and by the
    searcher as the key of the node the turn reached, instead of hashing
    the same board again.

    THE OLD METHOD is the new code with both reuses switched off: a
    `record_state` that keeps nothing, so `execute_turn` hashes afresh,
    and a `_node_key` that always calls `_key`.

    THE CASES ARE SEQUENCES: every turn record `execute_turn` returns
    and every key the search asks for, in order. Seeded random games,
    and real searches -- two at depth 2 with the tie-breaking and the
    proved-loss guard off, one with them on, since those walk the tree
    through `_descend` too, and one at depth 3, where the horizon
    generates moves before it evaluates. The searches' move, node count and
    root values are compared as well.

    THE PREMISE MUST BE EXERCISED: thousands of turn records and
    thousands of node keys must come from a kept hash.

    AND IT CAN FAIL: a `_descend` that keeps the key of the position it
    LEFT must change the record.

    THE GUARDS ARE CHECKED DIRECTLY, because today's games never need
    most of them: a hash left from before a turn, or taken for the other
    player, is never reused, and after an undo the node key is the
    parent's. The fourth was needed until #428, when move generation still
    expired a freeze the
    hash reads, so a hash kept from before it is never used after it.
    """
    import random as _random

    from board import Board
    from engine import GameEngine
    from experiments.variants import make_engine
    from lgref.experiments import search as search_module
    from lgref.experiments.features import load_royal_chess_searcher

    real_record_state = Board.record_state
    real_execute = GameEngine.execute_turn
    real_node_key = search_module.Searcher._node_key
    real_descend = search_module.Searcher._descend
    reused = collections.Counter()

    def forgetful_record_state(self, next_player):
        count = real_record_state(self, next_player)
        self._recorded_state = None
        return count

    def fresh_node_key(self, engine):
        return search_module._key(engine)

    def stale_descend(self, engine, turn):
        left = search_module._key(engine)
        child, token = real_descend(self, engine, turn)
        stale = (child.current_player, left)
        child.board._recorded_state = stale
        self._fresh = (child, stale)
        return child, token

    def instrumented(log, keep, node_key, descend):
        def execute_turn(self, turn):
            record = real_execute(self, turn)
            kept = self.board._recorded_state
            if kept is not None and kept[0] == self.current_player:
                reused['turn records'] += 1
            log.append(('turn', record.to_dict()))
            return record

        def logged_node_key(self, engine):
            fresh = self._fresh
            if (fresh is not None and fresh[0] is engine
                    and fresh[1] is not None
                    and search_module._recorded(engine) is fresh[1]):
                reused['node keys'] += 1
            key = node_key(self, engine)
            log.append(('key', key))
            return key

        Board.record_state = keep
        GameEngine.execute_turn = execute_turn
        search_module.Searcher._node_key = logged_node_key
        search_module.Searcher._descend = descend

    def put_back():
        Board.record_state = real_record_state
        GameEngine.execute_turn = real_execute
        search_module.Searcher._node_key = real_node_key
        search_module.Searcher._descend = real_descend

    def game(seed):
        rng = _random.Random(seed)
        engine = make_engine('full', max_turns=400)
        while not engine.is_game_over():
            legal = engine.get_all_legal_turns()
            if not legal:
                break
            engine.execute_turn(rng.choice(legal))
        return engine.turn_number, engine.winner

    weights = os.path.join(os.path.dirname(__file__), '..', 'weights',
                           'td_royal_chess.json')

    def search(case):
        move, guarded, depth = case
        engine = _reviewer_position(move)
        searcher = load_royal_chess_searcher(
            weights, max_depth=depth, resolve_ties=guarded,
            avoid_proved_losses=guarded)
        turns = engine.get_all_legal_turns()
        chosen = turns.index(searcher.choose_turn(turns, engine))
        return chosen, searcher.nodes, sorted(searcher.root_values.items())

    def replay(keep, node_key, descend=real_descend):
        def run(case):
            kind, arg = case
            log = []
            instrumented(log, keep, node_key, descend)
            try:
                result = game(arg) if kind == 'game' else search(arg)
            finally:
                put_back()
            return result, log
        return run

    cases = ([('game', seed) for seed in range(279, 285)]
             + [('search', (8, False, 2)), ('search', (27, False, 2)),
                ('search', (15, True, 2)), ('search', (8, False, 3))])
    proof = record(certificate.identical(
        'the recorded state hash is reused',
        replay(forgetful_record_state, fresh_node_key),
        replay(real_record_state, real_node_key), cases))
    assert proof.kind == 'IDENTICAL'
    for what in ('turn records', 'node keys'):
        assert reused[what] > 2000, (
            'only {0} {1} came from a kept hash, so the reuse was barely '
            'exercised: {2}'.format(reused[what], what, dict(reused)))

    # THE TEST BITES: a key kept from the position the turn left.
    assert (replay(real_record_state, real_node_key, stale_descend)(
                ('search', (8, False, 2)))
            != replay(forgetful_record_state, fresh_node_key)(
                ('search', (8, False, 2)))), (
        'a key from the wrong position changed nothing, so the '
        'comparison above cannot detect one')

    # THE GUARDS, CHECKED DIRECTLY. Three parts of the design change
    # nothing in today's games -- every turn records a hash for the
    # player about to move, and nothing asks for a key between an undo
    # and the next move -- so the comparison above cannot see them.
    # Each guards against a path that does not exist yet, and each is
    # tested by building that path.
    def first_turn():
        engine = make_engine('full', max_turns=400)
        return engine, engine.get_all_legal_turns()[0]

    def garbage(engine):
        return ('not', 'this', 'position')

    # (a) A hash left by an earlier turn is never reused: here the turn
    # records its state without touching the kept hash -- as the board
    # did before this change -- so the one planted before the turn must
    # be ignored.
    def untouched(self, next_player):
        state = self.get_state_hash(next_player)
        self.state_history[state] = self.state_history.get(state, 0) + 1
        return self.state_history[state]

    engine, turn = first_turn()
    mover_after = 'black'
    engine.board._recorded_state = (mover_after, garbage(engine))
    Board.record_state = untouched
    try:
        turn_record = engine.execute_turn(turn)
    finally:
        Board.record_state = real_record_state
    assert turn_record.repetition_count >= 1, (
        'execute_turn reused a hash left from before the turn')
    assert search_module._recorded(engine) is None

    # (b) A hash recorded for the other player is never reused.
    def wrong_player(self, next_player):
        count = real_record_state(self, next_player)
        other = 'white' if next_player == 'black' else 'black'
        self._recorded_state = (other, garbage(None))
        return count

    engine, turn = first_turn()
    Board.record_state = wrong_player
    try:
        turn_record = engine.execute_turn(turn)
    finally:
        Board.record_state = real_record_state
    assert turn_record.repetition_count >= 1, (
        'execute_turn reused a hash taken for the other player')
    assert search_module._recorded(engine) is None

    # (c) After an undo the node key is the parent's, not the child's.
    # Undoing one turn usually changes the player to move, and the
    # player check alone would then refuse the child's hash; so this is
    # also run with the engine's extra-move control, under which the
    # same player moves twice and only the drop in `_ascend` refuses it.
    for extra_move_every in (0, 1):
        engine, turn = first_turn()
        engine.extra_move_every = extra_move_every
        searcher = load_royal_chess_searcher(weights, max_depth=1)
        # Set as `choose_turn` sets it: this engine is searched in place.
        searcher.can_undo = search_module.supports_undo(engine)
        assert searcher.can_undo
        parent = search_module._key(engine)
        mover = engine.current_player
        child, token = searcher._descend(engine, turn)
        assert (child.current_player == mover) == bool(extra_move_every)
        assert (searcher._node_key(child) == search_module._key(child)
                != parent)
        searcher._ascend(child, token)
        assert searcher._node_key(engine) == parent, (
            'the key of the position an undo left was reused after it')

    # (d) Move generation expires one-turn flags the hash reads, so after
    # it a kept hash must not be used. Since #428 the freeze of the player
    # who just moved expires BEFORE the state is recorded, so in the
    # rulebook's freeze mode generation no longer changes the hash; the
    # guard stays for the invulnerable variant modes, which turn the
    # freeze into invulnerability at generation. The first version of this change missed
    # exactly this: depth-2 searches never reached it, and
    # `test_the_evaluation_cache_never_changes_the_tree` did. Played
    # forward through `_descend`, generating at every position.
    changed = 0
    for seed in range(279, 291):
        rng = _random.Random(seed)
        engine = make_engine('full', max_turns=400)
        searcher = load_royal_chess_searcher(weights, max_depth=1)
        searcher.can_undo = True
        while not engine.is_game_over():
            legal = engine.get_all_legal_turns()
            if not legal:
                break
            engine, _token = searcher._descend(engine, rng.choice(legal))
            kept = searcher._node_key(engine)
            engine.get_all_legal_turns()
            fresh = search_module._key(engine)
            changed += kept != fresh
            assert searcher._node_key(engine) == fresh, (
                'a hash kept from before move generation was used after '
                'it')
    assert changed == 0, (
        'generation changed a recorded hash {0} times: a one-turn flag '
        'outlived its turn into the recorded state (#428)'.format(changed))


def _function_before(commit, path, module, cls, name, edit=None):
    """`cls.name` as it was in `path` at `commit`, loaded from git and
    bound to today's `module`, so that it sees today's classes and calls
    today's helper methods (#279). `edit` changes the old text first."""
    import subprocess

    root = os.path.join(os.path.dirname(__file__), '..', '..')
    blob = subprocess.run(
        ['git', 'show', '{0}:{1}'.format(commit, path)], cwd=root,
        stdout=subprocess.PIPE, timeout=120, check=True)
    namespace = {'__name__': '{0}_at_{1}'.format(module.__name__, commit)}
    text = blob.stdout.decode()
    exec(compile(edit(text) if edit else text,  # nosec B102 - the repo's own source
                 '{0}@{1}'.format(path, commit), 'exec'), namespace)
    then = getattr(namespace[cls], name)
    function = types.FunctionType(then.__code__, module.__dict__, name,
                                  then.__defaults__)
    function.__kwdefaults__ = then.__kwdefaults__
    return function


def test_manipulation_targets_are_found_once():
    """IDENTICAL (#279): move generation finds the queens able to
    manipulate once, as the set of squares their lines of sight hold,
    and skips every enemy piece outside it, instead of scanning the
    board for such a queen once per enemy piece.

    THE OLD METHOD is `_generate_turns` loaded from git (9329471).

    THE CASES ARE SEQUENCES: every turn list a generation returns, full
    or tactical, in order, with the repetition and tiny-endgame block
    counters after it. They come from seeded random games, from seeded
    games that play a manipulation whenever one is offered, and from
    real depth-2 searches, whose move, node count and root values are
    compared too.

    BOTH PATHS MUST RUN: many enemy pieces must be skipped, and many
    must stand where a queen sees them and offer a manipulation.

    AND IT CAN FAIL: an empty set, and the set of the wrong colour's
    queens, must each change the record.
    """
    import random as _random

    import engine as engine_module
    from engine import GameEngine
    from experiments.variants import make_engine
    from lgref.experiments.features import load_royal_chess_searcher

    old_generate = _function_before('9329471', 'src/engine.py',
                                    engine_module, 'GameEngine',
                                    '_generate_turns')
    new_generate = GameEngine._generate_turns
    real_reach = GameEngine._manipulation_reach
    seen = collections.Counter()

    def recording(log, generate):
        def _generate_turns(self, tactical):
            turns = generate(self, tactical)
            log.append((tactical, self._repetition_blocks,
                        self._endgame_blocks,
                        [(t.turn_type, t.from_sq, t.to_sq, t.is_capture,
                          t.jump_choice, t.promo_choice,
                          t.transform_target, t.has_jump_offer)
                         for t in turns]))
            reach = real_reach(self, 'black' if self.current_player
                               == 'white' else 'white')
            for row in self.board.squares:
                for sq in row:
                    piece = sq.piece
                    if (piece is None or piece.color == 'none'
                            or piece.color == self.current_player):
                        continue
                    if (sq.row, sq.col) in reach:
                        seen['enemy pieces a queen sees'] += 1
                    else:
                        seen['enemy pieces skipped'] += 1
            seen['manipulations listed'] += sum(
                t.turn_type == 'manipulation' for t in turns)
            return turns
        return _generate_turns

    def game(seed, manipulate=False):
        rng = _random.Random(seed)
        engine = make_engine('full', max_turns=400)
        while not engine.is_game_over():
            legal = engine.get_all_legal_turns()
            if not legal:
                break
            if rng.random() < 0.5:
                engine.get_tactical_turns()
            preferred = [t for t in legal if t.turn_type == 'manipulation']
            engine.execute_turn(rng.choice(
                preferred if manipulate and preferred else legal))
        return engine.turn_number, engine.winner

    weights = os.path.join(os.path.dirname(__file__), '..', 'weights',
                           'td_royal_chess.json')

    def search(move):
        engine = _reviewer_position(move)
        searcher = load_royal_chess_searcher(
            weights, max_depth=2, resolve_ties=False,
            avoid_proved_losses=False)
        turns = engine.get_all_legal_turns()
        chosen = turns.index(searcher.choose_turn(turns, engine))
        return chosen, searcher.nodes, sorted(searcher.root_values.items())

    play = {'game': game,
            'manipulating': lambda seed: game(seed, manipulate=True),
            'search': search}

    def replay(generate, reach=real_reach):
        def run(case):
            kind, arg = case
            log = []
            GameEngine._generate_turns = recording(log, generate)
            GameEngine._manipulation_reach = reach
            try:
                result = play[kind](arg)
            finally:
                GameEngine._generate_turns = new_generate
                GameEngine._manipulation_reach = real_reach
            return result, log
        return run

    cases = ([('game', seed) for seed in range(279, 287)]
             + [('manipulating', seed) for seed in range(279, 285)]
             + [('search', 8), ('search', 22)])
    proof = record(certificate.identical(
        'manipulation targets are found once per generation',
        replay(old_generate), replay(new_generate), cases))
    assert proof.kind == 'IDENTICAL'
    for what, least in (('enemy pieces skipped', 50000),
                        ('enemy pieces a queen sees', 1000),
                        ('manipulations listed', 2000)):
        assert seen[what] > least, (
            'only {0} {1}, so that path was barely exercised: '
            '{2}'.format(seen[what], what, dict(seen)))

    # THE TEST BITES: a set that misses the queens' targets, and one
    # built from the wrong colour's queens, each change the record.
    def empty(self, enemy_color):
        return set()

    def wrong_colour(self, enemy_color):
        return real_reach(self, self.current_player)

    reference = [replay(old_generate)(case) for case in cases]
    for name, wrong in (('empty', empty), ('wrong colour', wrong_colour)):
        assert [replay(new_generate, wrong)(case)
                for case in cases] != reference, (
            'the {0} set changed no turn list, so the comparison above '
            'cannot detect it'.format(name))

    # THE CLEAR, CHECKED DIRECTLY. The old path left every enemy piece
    # with an empty move list. A skipped piece is cleared to match, but
    # nothing today reaches the loop with moves already listed, so the
    # comparison cannot see the clear; this builds that path.
    for seed in range(279, 283):
        rng = _random.Random(seed)
        engine = make_engine('full', max_turns=400)
        for _ply in range(rng.randint(10, 60)):
            legal = engine.get_all_legal_turns()
            if not legal or engine.is_game_over():
                break
            engine.execute_turn(rng.choice(legal))
        for row in engine.board.squares:
            for sq in row:
                if sq.piece is not None:
                    sq.piece.moves = ['left over']
        engine.get_tactical_turns()
        assert all(sq.piece.moves == [] for row in engine.board.squares
                   for sq in row if sq.piece is not None
                   and sq.piece.color not in ('none',
                                              engine.current_player)), (
            'a skipped enemy piece kept the moves it came in with')


def test_tactical_generation_lists_only_captures():
    """IDENTICAL (#279): for the tactical generation, the pawn, rook,
    king, base-queen and boulder generators list no move onto an empty
    square, and a piece left with no tactical move skips the filters.

    THE OLD METHODS are `_generate_turns`, `_generate_piece_turns` and
    the five generators, loaded from git (9329471), so the reference is
    the generation before change 10 as well.

    THE CASES ARE SEQUENCES: every turn list a generation returns, full
    or tactical, in order, with the repetition and tiny-endgame block
    counters after it. They come from seeded random games, from seeded
    games that play a capture whenever one is offered, from seeded games
    that leave the boulder on the central intersection for eighty plies,
    and from real depth-2 searches, whose move, node count and root
    values are compared too.

    EVERY SKIP MUST RUN: each of the five pieces must, in the tactical
    generation, pass over many moves onto empty squares and still list
    many moves onto occupied ones, and the boulder must often be able to
    take a pawn with its first move, off the intersection.

    AND IT CAN FAIL: a king that skips the friendly pieces it may
    capture must change the record.
    """
    import inspect
    import random as _random
    import textwrap

    import board as board_module
    import engine as engine_module
    from board import Board
    from engine import GameEngine
    from experiments.variants import make_engine
    from lgref.experiments.features import load_royal_chess_searcher

    generators = ('pawn_moves', 'rook_moves', 'king_moves', 'queen_moves',
                  'boulder_moves')
    old = {('GameEngine', name): _function_before(
               '9329471', 'src/engine.py', engine_module, 'GameEngine',
               name)
           for name in ('_generate_turns', '_generate_piece_turns')}
    old.update({('Board', name): _function_before(
                    '9329471', 'src/board.py', board_module, 'Board', name)
                for name in generators})
    owners = {'GameEngine': GameEngine, 'Board': Board}
    new = {key: getattr(owners[key[0]], key[1]) for key in old}
    seen = collections.Counter()

    def counting(name, generator):
        """`generator`, counting what a captures-only call passes over:
        the same piece's full list is built first, on the side, and put
        back."""
        def run(self, piece, *args, captures_only=False):
            if captures_only:
                listed = piece.moves
                piece.moves = []
                new[('Board', name)](self, piece, *args)
                full = piece.moves
                piece.moves = listed
                occupied = sum(
                    self.squares[m.final.row][m.final.col].has_piece()
                    for m in full)
                seen[name, 'passed over'] += len(full) - occupied
                seen[name, 'listed'] += occupied
                if not args:
                    seen['boulder captures from the intersection'] += (
                        occupied)
                return generator(self, piece, *args, captures_only=True)
            return generator(self, piece, *args)
        return run

    def recording(log, generate):
        def _generate_turns(self, tactical):
            turns = generate(self, tactical)
            log.append((tactical, self._repetition_blocks,
                        self._endgame_blocks,
                        [(t.turn_type, t.from_sq, t.to_sq, t.is_capture,
                          t.jump_choice, t.promo_choice,
                          t.transform_target, t.has_jump_offer)
                         for t in turns]))
            return turns
        return _generate_turns

    def game(seed, greedy=False, still=0):
        """A seeded game; `greedy` plays a capture whenever there is
        one, and `still` leaves the boulder on the central intersection
        for that many plies, so pawns can reach a central square while
        it can still take them with its first move."""
        rng = _random.Random(seed)
        engine = make_engine('full', max_turns=400)
        while not engine.is_game_over():
            legal = engine.get_all_legal_turns()
            if not legal:
                break
            captures = engine.get_tactical_turns()
            choices = captures if greedy and captures else legal
            if engine.turn_number < still:
                choices = ([t for t in choices if t.turn_type != 'boulder']
                           or choices)
            engine.execute_turn(rng.choice(choices))
        return engine.turn_number, engine.winner

    weights = os.path.join(os.path.dirname(__file__), '..', 'weights',
                           'td_royal_chess.json')

    def search(move):
        engine = _reviewer_position(move)
        searcher = load_royal_chess_searcher(
            weights, max_depth=2, resolve_ties=False,
            avoid_proved_losses=False)
        turns = engine.get_all_legal_turns()
        chosen = turns.index(searcher.choose_turn(turns, engine))
        return chosen, searcher.nodes, sorted(searcher.root_values.items())

    play = {'game': game,
            'greedy': lambda seed: game(seed, greedy=True),
            'still': lambda seed: game(seed, still=80),
            'search': search}

    def replay(functions):
        def run(case):
            kind, arg = case
            log = []
            for (owner, name), function in functions.items():
                if name == '_generate_turns':
                    function = recording(log, function)
                setattr(owners[owner], name, function)
            try:
                result = play[kind](arg)
            finally:
                for (owner, name), function in new.items():
                    setattr(owners[owner], name, function)
            return result, log
        return run

    today = dict(new)
    today.update({('Board', name): counting(name, new[('Board', name)])
                  for name in generators})
    cases = ([('game', seed) for seed in range(279, 287)]
             + [('greedy', seed) for seed in range(279, 285)]
             + [('still', seed) for seed in range(279, 285)]
             + [('search', 8), ('search', 22)])
    proof = record(certificate.identical(
        'tactical generation lists only captures', replay(old),
        replay(today), cases))
    assert proof.kind == 'IDENTICAL'
    for name in generators:
        for what, least in (('passed over', 2000), ('listed', 100)):
            assert seen[name, what] > least, (
                'the tactical {0} {1} only {2} moves, so that path was '
                'barely exercised: {3}'.format(
                    name, what, seen[name, what], dict(seen)))
    assert seen['boulder captures from the intersection'] > 20, (
        'the boulder took a pawn with its first move only {0} times, so '
        'that branch was barely exercised'.format(
            seen['boulder captures from the intersection']))

    # THE TEST BITES: a king that passes over the friendly pieces it
    # may capture, as well as the empty squares.
    source = textwrap.dedent(inspect.getsource(new[('Board',
                                                    'king_moves')]))
    skip = 'if captures_only and not target_sq.has_piece():'
    assert source.count(skip) == 1, skip
    namespace = {}
    exec(compile(  # nosec B102 - the repo's own source
        source.replace(skip, 'if captures_only and not '
                       'target_sq.has_enemy_piece(piece.color):'),
        'king_moves_mutant', 'exec'), board_module.__dict__, namespace)
    wrong = dict(new)
    wrong[('Board', 'king_moves')] = namespace['king_moves']
    reference = [replay(old)(case) for case in cases]
    assert [replay(wrong)(case) for case in cases] != reference, (
        'a king skipping its own pieces changed no turn list, so the '
        'comparison above cannot detect it')


def test_undo_copies_each_piece_once():
    """IDENTICAL (#279): `undo.snapshot` saves the grid and the pieces'
    attributes in one walk, without deduplicating, and `undo.restore`
    gives each piece a fresh copy of its saved attributes instead of
    emptying and refilling its dictionary.

    THE OLD FUNCTIONS are `snapshot` and `restore` from `undo.py`,
    loaded from git (9329471).

    THE CASES ARE SEQUENCES. Along seeded games, at every ply, a
    snapshot is taken and several legal turns are each applied and
    undone, some two deep, and one token is restored a second time after
    a further turn. Every square's piece and every piece's attribute
    items, in order, are described after each restore, with objects
    named by when they were first seen. Some games point
    `board.boulder` at the boulder after it has left the intersection,
    so it is saved twice, and some give a piece a new attribute during
    the turn. Real depth-2 searches compare move, node count and root
    values.

    EACH PREMISE MUST BE EXERCISED: the boulder saved off the board and
    saved twice, a token restored twice, and an attribute added during a
    turn removed again.

    AND IT CAN FAIL: a restore that shares the saved dictionary instead
    of copying it must change the record.
    """
    import random as _random
    import subprocess

    from experiments.variants import make_engine
    from lgref.experiments import search as search_module
    from lgref.experiments import undo
    from lgref.experiments.features import load_royal_chess_searcher
    from move import Move
    from piece import Piece
    from square import Square

    root = os.path.join(os.path.dirname(__file__), '..', '..')
    blob = subprocess.run(
        ['git', 'show', '9329471:lgref/experiments/undo.py'], cwd=root,
        stdout=subprocess.PIPE, timeout=120, check=True)
    namespace = {'__name__': 'undo_at_9329471'}
    exec(compile(blob.stdout.decode(),  # nosec B102 - the repo's own source
                 'undo.py@9329471', 'exec'), namespace)
    old = (namespace['snapshot'], namespace['restore'])
    new = (undo.snapshot, undo.restore)
    seen = collections.Counter()

    def describer():
        names = {}

        def name(thing):
            return names.setdefault(id(thing), (len(names), thing))[0]

        def describe(value):
            if isinstance(value, Piece):
                return ('piece', name(value))
            if isinstance(value, Square):
                return ('square', value.row, value.col,
                        describe(value.piece))
            if isinstance(value, Move):
                return ('move', describe(value.initial),
                        describe(value.final))
            if isinstance(value, (list, tuple)):
                return (type(value).__name__,
                        tuple(describe(v) for v in value))
            if isinstance(value, dict):
                return ('dict', tuple((k, describe(v))
                                      for k, v in value.items()))
            if isinstance(value, (set, frozenset)):
                return ('set', tuple(sorted(repr(describe(v))
                                            for v in value)))
            if hasattr(value, '__dict__'):
                return (type(value).__name__, describe(vars(value)))
            return value

        def board(engine):
            pieces = [sq.piece for row in engine.board.squares
                      for sq in row if sq.piece is not None]
            if engine.board.boulder is not None:
                pieces.append(engine.board.boulder)
            return (tuple(describe(sq.piece)
                          for row in engine.board.squares for sq in row),
                    describe(engine.board.boulder),
                    tuple((name(p), describe(vars(p))) for p in pieces),
                    engine.board.get_state_hash(engine.current_player),
                    engine.current_player, engine.turn_number,
                    engine.winner, engine.loss_reason,
                    tuple(repr(item) for item
                          in engine.board.state_history.items()),
                    tuple(engine.board.distance_counts),
                    describe(engine.board.captured_pieces),
                    describe(getattr(engine.board, '_threat_key', None)))
        return board

    def game(seed, functions, doubled=False, grow=False):
        snapshot, restore = functions
        rng = _random.Random(seed)
        engine = make_engine('full', max_turns=400)
        describe = describer()
        log = []
        while not engine.is_game_over() and engine.turn_number < 120:
            board = engine.board
            if doubled and board.boulder is None:
                boulder = next((sq.piece for row in board.squares
                                for sq in row
                                if type(sq.piece).__name__ == 'Boulder'),
                               None)
                if boulder is not None:
                    board.boulder = boulder
            if board.boulder is not None:
                seen['boulder saved off the board'
                     if board.boulder.on_intersection
                     else 'boulder saved twice'] += 1
            legal = engine.get_all_legal_turns()
            if not legal:
                break
            token = snapshot(engine)
            for turn in rng.sample(legal, min(len(legal), 4)):
                engine.execute_turn(turn)
                if grow:
                    mover = next(sq.piece for row in board.squares
                                 for sq in row if sq.piece is not None)
                    mover.added_by_the_test = engine.turn_number
                    seen['attribute added'] += 1
                if rng.random() < 0.3 and not engine.is_game_over():
                    deeper = engine.get_all_legal_turns()
                    if deeper:
                        inner = snapshot(engine)
                        engine.execute_turn(rng.choice(deeper))
                        restore(engine, inner)
                        log.append(describe(engine))
                restore(engine, token)
                log.append(describe(engine))
            if rng.random() < 0.2:
                engine.execute_turn(rng.choice(legal))
                restore(engine, token)
                seen['token restored twice'] += 1
                log.append(describe(engine))
            engine.execute_turn(rng.choice(engine.get_all_legal_turns()))
        return log

    weights = os.path.join(os.path.dirname(__file__), '..', 'weights',
                           'td_royal_chess.json')

    def search(move, functions):
        engine = _reviewer_position(move)
        searcher = load_royal_chess_searcher(
            weights, max_depth=2, resolve_ties=False,
            avoid_proved_losses=False)
        saved = (search_module.snapshot, search_module.restore)
        search_module.snapshot, search_module.restore = functions
        try:
            turns = engine.get_all_legal_turns()
            chosen = turns.index(searcher.choose_turn(turns, engine))
        finally:
            search_module.snapshot, search_module.restore = saved
        return chosen, searcher.nodes, sorted(searcher.root_values.items())

    play = {'game': game,
            'doubled': lambda seed, f: game(seed, f, doubled=True),
            'grow': lambda seed, f: game(seed, f, grow=True),
            'search': search}

    def replay(functions):
        def run(case):
            kind, arg = case
            return play[kind](arg, functions)
        return run

    cases = ([('game', seed) for seed in range(279, 283)]
             + [('doubled', seed) for seed in range(279, 281)]
             + [('grow', seed) for seed in range(279, 281)]
             + [('search', 8), ('search', 22)])
    proof = record(certificate.identical(
        'undo copies each piece once', replay(old), replay(new), cases))
    assert proof.kind == 'IDENTICAL'
    for what in ('boulder saved off the board', 'boulder saved twice',
                 'token restored twice', 'attribute added'):
        assert seen[what] > 20, (
            'only {0} times: {1}, so that premise was barely exercised: '
            '{2}'.format(seen[what], what, dict(seen)))

    # THE TEST BITES: a restore that hands the piece the saved
    # dictionary itself, so the next turn writes into the token.
    def sharing(engine, token):
        undo.restore(engine, token)
        for piece, saved in token.flags:
            piece.__dict__ = saved

    cases = [('game', 279), ('grow', 279)]
    assert ([replay((undo.snapshot, sharing))(case) for case in cases]
            != [replay(old)(case) for case in cases]), (
        'a restore sharing the saved dictionary changed nothing, so the '
        'comparison above cannot detect it')


class _Unread(list):
    """An empty list that raises when anything looks inside it, for
    `test_the_engine_no_longer_lists_assassin_squares`. Copying it reads
    nothing, so a copy is another such list: the game window deep-copies
    its board while it loads a game, and `fastcopy` pickles. It lives at
    module level so that pickle can find it."""

    def _refuse(self, *args, **kwargs):
        raise AssertionError('something read assassin_squares')

    __iter__ = __len__ = __getitem__ = __contains__ = _refuse
    __eq__ = __ne__ = __bool__ = __reversed__ = _refuse
    append = extend = index = count = copy = _refuse

    def __copy__(self):
        return _Unread()

    def __deepcopy__(self, memo):
        return _Unread()

    def __reduce_ex__(self, protocol):
        return (_Unread, ())


def test_the_engine_no_longer_lists_assassin_squares():
    """IDENTICAL (#279): `GameEngine` no longer calls
    `Board.update_assassin_squares` at the end of a turn, because
    nothing in play reads the list it keeps.

    THE OLD METHODS are `_execute_spatial_turn` and
    `_execute_transformation`, loaded from git (1c769e4).

    THE CASES ARE SEQUENCES: at every ply, the turn record, the state
    hash and every piece's plain attributes other than
    `assassin_squares`, with the legal turn list before the turn. They
    come from seeded random games, from seeded games that take whenever
    they can, and from seeded games that push their pawns to promotion;
    and from real depth-2 searches, whose every turn
    record, move, node count and root values are compared.

    NOTHING LOOKS INSIDE THE LIST: with the new code every bishop holds
    a list that raises when it is read, so a reader fails the case.
    And the source names the attribute only where it is written,
    defined or documented.

    EVERY PATH MUST RUN: many turns must end with one of the mover's
    bishops seeing an enemy piece, and transformations and promotions
    must both happen, some promotions while the boulder cools.

    AND IT CAN FAIL: a reactive capture that reads the list must raise,
    and a turn that skips the boulder's cooldown must change the record.
    """
    import inspect
    import random as _random
    import re
    import textwrap

    import engine as engine_module
    import piece as piece_module
    from board import Board
    from engine import GameEngine
    from experiments.variants import make_engine
    from lgref.experiments.features import load_royal_chess_searcher
    from piece import Bishop

    names = ('_execute_spatial_turn', '_execute_transformation')
    old = {name: _function_before('1c769e4', 'src/engine.py',
                                  engine_module, 'GameEngine', name)
           for name in names}
    new = {name: getattr(GameEngine, name) for name in names}
    real_init = Bishop.__init__
    real_execute = GameEngine.execute_turn
    seen = collections.Counter()

    def arm(engine):
        for row in engine.board.squares:
            for sq in row:
                if isinstance(sq.piece, Bishop):
                    sq.piece.assassin_squares = _Unread()

    def unread_init(self, color):
        real_init(self, color)
        self.assassin_squares = _Unread()

    def plain(value):
        return (value is None
                or isinstance(value, (bool, int, float, str, tuple)))

    def describe(engine):
        return [(sq.row, sq.col, type(sq.piece).__name__,
                 sorted((key, value)
                        for key, value in vars(sq.piece).items()
                        if key != 'assassin_squares' and plain(value)))
                for row in engine.board.squares for sq in row
                if sq.piece is not None]

    def cooling(engine):
        return any(getattr(piece, 'cooldown', 0) > 0
                   for piece in [engine.board.boulder]
                   + [sq.piece for row in engine.board.squares
                      for sq in row])

    def watching(log, full, armed):
        def execute_turn(self, turn):
            if full and not armed and turn.promo_choice and cooling(self):
                seen['promotions while the boulder cools'] += 1
            if full:
                log.append([(t.turn_type, t.from_sq, t.to_sq, t.is_capture,
                             t.jump_choice, t.promo_choice,
                             t.transform_target)
                            for t in self.get_all_legal_turns()])
            result = real_execute(self, turn)
            log.append(result.to_dict())
            if not full:
                return result
            log.append(self.board.get_state_hash(self.current_player))
            log.append(describe(self))
            if armed:
                return result
            seen[result.turn_type] += 1
            if result.promotion_choice:
                seen['promotions'] += 1
            if any(isinstance(sq.piece, Bishop)
                   and sq.piece.color == result.player
                   and sq.piece.assassin_squares
                   for row in self.board.squares for sq in row):
                seen['a bishop sees an enemy piece'] += 1
            return result
        return execute_turn

    def game(seed, armed, greedy=False, pushing=False):
        """A seeded game; `greedy` takes whenever it can, and `pushing`
        promotes whenever it can and otherwise often moves the boulder,
        so that a promotion can come while it cools, and mostly moves a
        pawn."""
        rng = _random.Random(seed)
        engine = make_engine('full', max_turns=400)
        if armed:
            arm(engine)
        while not engine.is_game_over():
            legal = engine.get_all_legal_turns()
            if not legal:
                break
            choices = legal
            if greedy:
                choices = [t for t in legal if t.is_capture] or legal
            if pushing:
                pawns = [t for t in legal if t.piece.name == 'pawn'
                         and t.turn_type == 'move']
                boulder = [t for t in legal if t.turn_type == 'boulder']
                choices = ([t for t in pawns if t.promo_choice]
                           or (boulder if rng.random() < 0.4 else [])
                           or (pawns if rng.random() < 0.7 else [])
                           or legal)
            engine.execute_turn(rng.choice(choices))
        return engine.turn_number, engine.winner

    weights = os.path.join(os.path.dirname(__file__), '..', 'weights',
                           'td_royal_chess.json')

    def search(move, armed):
        engine = _reviewer_position(move)
        if armed:
            arm(engine)
        searcher = load_royal_chess_searcher(
            weights, max_depth=2, resolve_ties=False,
            avoid_proved_losses=False)
        turns = engine.get_all_legal_turns()
        chosen = turns.index(searcher.choose_turn(turns, engine))
        return chosen, searcher.nodes, sorted(searcher.root_values.items())

    play = {'game': game,
            'greedy': lambda seed, armed: game(seed, armed, greedy=True),
            'pushing': lambda seed, armed: game(seed, armed, pushing=True),
            'search': search}

    def replay(functions, armed):
        def run(case):
            kind, arg = case
            log = []
            for name, function in functions.items():
                setattr(GameEngine, name, function)
            GameEngine.execute_turn = watching(log, kind != 'search',
                                               armed)
            if armed:
                piece_module.Bishop.__init__ = unread_init
            try:
                result = play[kind](arg, armed)
            finally:
                for name, function in new.items():
                    setattr(GameEngine, name, function)
                GameEngine.execute_turn = real_execute
                piece_module.Bishop.__init__ = real_init
            return result, log
        return run

    cases = ([('game', seed) for seed in range(279, 287)]
             + [('greedy', seed) for seed in range(279, 285)]
             + [('pushing', seed) for seed in range(279, 291)]
             + [('search', 8), ('search', 22)])
    proof = record(certificate.identical(
        'the engine no longer lists assassin squares',
        replay(old, False), replay(new, True), cases))
    assert proof.kind == 'IDENTICAL'
    for what, least in (('a bishop sees an enemy piece', 1000),
                        ('transformation', 20), ('promotions', 20),
                        ('promotions while the boulder cools', 5)):
        assert seen[what] > least, (
            'only {0}: {1}, so that path was barely exercised: '
            '{2}'.format(seen[what], what, dict(seen)))

    # THE SOURCE NAMES THE ATTRIBUTE only where it is written, defined
    # or documented. A new reader must bring the refresh back first.
    root = os.path.join(os.path.dirname(__file__), '..', '..')
    named = set()
    for folder in ('src', os.path.join('lgref', 'experiments')):
        for name in sorted(os.listdir(os.path.join(root, folder))):
            if not name.endswith('.py'):
                continue
            with open(os.path.join(root, folder, name)) as handle:
                for line in handle:
                    if re.search(r'(?<!\w)assassin_squares', line):
                        named.add((name, line.strip()))
    assert named == {
        ('board.py', 'piece.assassin_squares = []'),
        ('board.py', 'piece.assassin_squares.append(square)'),
        ('piece.py', 'self.assassin_squares = []'),
        ('features.py', '`assassin_squares` slot is one the engine '
                        'itself treats as a'),
        ('features.py', "return hasattr(piece, 'assassin_squares')"),
        ('undo.py', '#: names -- `moved_by_queen`, `assassin_squares`, '
                    '`on_intersection` --'),
    }, named

    # THE TEST BITES. A reactive capture that reads the list raises.
    real_capture = Board._bishop_reactive_capture

    def reading(self, piece, row, col):
        len(piece.assassin_squares)
        return real_capture(self, piece, row, col)

    Board._bishop_reactive_capture = reading
    try:
        with pytest.raises(AssertionError,
                           match='something read assassin_squares'):
            replay(new, True)(('game', 279))
    finally:
        Board._bishop_reactive_capture = real_capture

    # And a turn that skips the boulder's cooldown changes the record.
    source = textwrap.dedent(inspect.getsource(new['_execute_spatial_turn']))
    skip = 'self.board.decrement_boulder_cooldown(moved_piece=turn.piece)'
    assert source.count(skip) == 1, skip
    namespace = {}
    exec(compile(  # nosec B102 - the repo's own source
        source.replace(skip, 'pass'), 'spatial_mutant', 'exec'),
        engine_module.__dict__, namespace)
    wrong = dict(new, _execute_spatial_turn=namespace[
        '_execute_spatial_turn'])
    cases = [('game', 279), ('greedy', 279)]
    assert ([replay(wrong, True)(case) for case in cases]
            != [replay(old, False)(case) for case in cases]), (
        'a turn skipping the boulder cooldown changed nothing, so the '
        'comparison above cannot detect it')


def test_the_turn_end_walks_read_each_square_once():
    """IDENTICAL (#279): `clear_forbidden_squares`,
    `decrement_boulder_cooldown`, `clear_invulnerable_for_color` and
    `_count_pieces` walk the rows directly and read each square's piece
    once.

    THE OLD METHODS are the four functions, loaded from git (1c769e4).

    THE CASES ARE SEQUENCES: at every ply, the turn record (which holds
    the piece counts), the state hash and every piece's plain
    attributes, with the legal turn list before the turn. They come from
    seeded random games, from seeded games that take whenever they can,
    and from seeded games that push their pawns and move the boulder;
    and from real depth-2 searches, whose every turn record, move, node
    count and root values are compared.

    EVERY BRANCH, DIRECTLY: play does not leave forbidden squares or
    zones behind, so each pair of functions is also applied to two
    copies of boards set up with forbidden squares and zones, a boulder
    cooling, moved or not, invulnerable pieces of both colours and
    transformed queens, and the copies must end equal. Each branch must
    write many times.

    AND IT CAN FAIL: a boulder cooled on the turn it moved, and a
    transformed queen counted by its form, must each be caught.
    """
    import copy
    import inspect
    import random as _random
    import textwrap

    import board as board_module
    import engine as engine_module
    from board import Board
    from engine import GameEngine
    from experiments.variants import make_engine
    from lgref.experiments.features import load_royal_chess_searcher
    from piece import Boulder

    board_names = ('clear_forbidden_squares', 'decrement_boulder_cooldown',
                   'clear_invulnerable_for_color')
    owners = {'Board': Board, 'GameEngine': GameEngine}
    old = {('Board', name): _function_before(
               '1c769e4', 'src/board.py', board_module, 'Board', name)
           for name in board_names}
    old[('GameEngine', '_count_pieces')] = _function_before(
        '1c769e4', 'src/engine.py', engine_module, 'GameEngine',
        '_count_pieces')
    new = {key: getattr(owners[key[0]], key[1]) for key in old}
    real_execute = GameEngine.execute_turn
    seen = collections.Counter()

    def plain(value):
        return (value is None
                or isinstance(value, (bool, int, float, str, tuple)))

    def describe(board):
        return [(sq.row, sq.col, type(sq.piece).__name__,
                 sorted((key, tuple(value) if key == 'forbidden_zone'
                         and value is not None else value)
                        for key, value in vars(sq.piece).items()
                        if plain(value) or key == 'forbidden_zone'))
                for row in board.squares for sq in row
                if sq.piece is not None]

    def watching(log, full):
        def execute_turn(self, turn):
            if full:
                log.append([(t.turn_type, t.from_sq, t.to_sq, t.is_capture,
                             t.jump_choice, t.promo_choice,
                             t.transform_target)
                            for t in self.get_all_legal_turns()])
            result = real_execute(self, turn)
            log.append(result.to_dict())
            if full:
                log.append(self.board.get_state_hash(self.current_player))
                log.append(describe(self.board))
            return result
        return execute_turn

    def game(seed, greedy=False, pushing=False):
        rng = _random.Random(seed)
        engine = make_engine('full', max_turns=400)
        while not engine.is_game_over():
            legal = engine.get_all_legal_turns()
            if not legal:
                break
            choices = legal
            if greedy:
                choices = [t for t in legal if t.is_capture] or legal
            if pushing:
                pawns = [t for t in legal if t.piece.name == 'pawn'
                         and t.turn_type == 'move']
                boulder = [t for t in legal if t.turn_type == 'boulder']
                choices = ([t for t in pawns if t.promo_choice]
                           or (boulder if rng.random() < 0.4 else [])
                           or (pawns if rng.random() < 0.7 else [])
                           or legal)
            engine.execute_turn(rng.choice(choices))
        return engine.turn_number, engine.winner

    weights = os.path.join(os.path.dirname(__file__), '..', 'weights',
                           'td_royal_chess.json')

    def search(move):
        engine = _reviewer_position(move)
        searcher = load_royal_chess_searcher(
            weights, max_depth=2, resolve_ties=False,
            avoid_proved_losses=False)
        turns = engine.get_all_legal_turns()
        chosen = turns.index(searcher.choose_turn(turns, engine))
        return chosen, searcher.nodes, sorted(searcher.root_values.items())

    play = {'game': game,
            'greedy': lambda seed: game(seed, greedy=True),
            'pushing': lambda seed: game(seed, pushing=True),
            'search': search}

    def replay(functions):
        def run(case):
            kind, arg = case
            log = []
            for (owner, name), function in functions.items():
                setattr(owners[owner], name, function)
            GameEngine.execute_turn = watching(log, kind != 'search')
            try:
                result = play[kind](arg)
            finally:
                for (owner, name), function in new.items():
                    setattr(owners[owner], name, function)
                GameEngine.execute_turn = real_execute
            return result, log
        return run

    cases = ([('game', seed) for seed in range(279, 287)]
             + [('greedy', seed) for seed in range(279, 285)]
             + [('pushing', seed) for seed in range(279, 285)]
             + [('search', 8), ('search', 22)])
    proof = record(certificate.identical(
        'the turn-end walks read each square once', replay(old),
        replay(new), cases))
    assert proof.kind == 'IDENTICAL'

    # EVERY BRANCH, DIRECTLY, on boards set up so that each one writes.
    def boards():
        for seed in range(279, 299):
            rng = _random.Random(seed)
            engine = make_engine('full', max_turns=400)
            for _ply in range(rng.randint(5, 80)):
                legal = engine.get_all_legal_turns()
                if not legal or engine.is_game_over():
                    break
                engine.execute_turn(rng.choice(legal))
            for row in engine.board.squares:
                for sq in row:
                    piece = sq.piece
                    if piece is None:
                        continue
                    if rng.random() < 0.3:
                        piece.forbidden_square = (rng.randrange(8),
                                                  rng.randrange(8))
                    if rng.random() < 0.3:
                        piece.forbidden_zone = [(rng.randrange(8),
                                                 rng.randrange(8))]
                    if rng.random() < 0.3:
                        piece.invulnerable = True
                    if rng.random() < 0.2:
                        piece.is_transformed = True
                    if isinstance(piece, Boulder):
                        piece.cooldown = rng.randint(0, 2)
            yield engine

    def compare(functions):
        """Apply each pair to two copies of each board; True if every
        pair left the copies equal and returned equal results."""
        same = True
        for engine in boards():
            boulders = [sq.piece for row in engine.board.squares
                        for sq in row if isinstance(sq.piece, Boulder)]
            for call in ('forbid', 'cool', 'cool moved', 'white',
                         'black', 'count'):
                results = []
                for chosen in (old, functions):
                    twin = copy.deepcopy(engine)
                    board = twin.board
                    if call == 'forbid':
                        out = chosen[('Board', 'clear_forbidden_squares')](
                            board)
                    elif call.startswith('cool'):
                        moved = None
                        if call == 'cool moved':
                            moved = next(
                                (sq.piece for row in board.squares
                                 for sq in row
                                 if isinstance(sq.piece, Boulder)), None)
                        out = chosen[('Board',
                                      'decrement_boulder_cooldown')](
                            board, moved_piece=moved)
                    elif call in ('white', 'black'):
                        out = chosen[('Board',
                                      'clear_invulnerable_for_color')](
                            board, call)
                    else:
                        out = chosen[('GameEngine', '_count_pieces')](twin)
                    results.append((out, describe(board)))
                same = same and results[0] == results[1]
                before = describe(engine.board)
                after = results[0][1]
                if functions is new and before != after:
                    seen[call] += 1
            if functions is new:
                seen['transformed queens counted'] += sum(
                    sq.piece.is_transformed and sq.piece.color != 'none'
                    for row in engine.board.squares for sq in row
                    if sq.piece is not None)
                seen['boulders'] += len(boulders)
        return same

    assert compare(new), 'a walk changed what it writes or returns'
    for what in ('forbid', 'cool', 'white', 'black'):
        assert seen[what] > 10, (
            'only {0} boards changed under {1}, so that branch was '
            'barely exercised: {2}'.format(seen[what], what, dict(seen)))
    assert seen['transformed queens counted'] > 50, dict(seen)

    # THE TEST BITES: a boulder cooled on the turn it moved, and a
    # transformed queen counted by its form.
    def mutant(key, find, replace):
        source = textwrap.dedent(inspect.getsource(new[key]))
        assert source.count(find) == 1, find
        namespace = {}
        module = board_module if key[0] == 'Board' else engine_module
        exec(compile(  # nosec B102 - the repo's own source
            source.replace(find, replace), key[1] + '_mutant', 'exec'),
            module.__dict__, namespace)
        wrong = dict(new)
        wrong[key] = namespace[key[1]]
        return wrong

    moved = mutant(('Board', 'decrement_boulder_cooldown'),
                   'if boulder is moved_piece:', 'if False:')
    by_form = mutant(('GameEngine', '_count_pieces'),
                     "name = 'queen' if piece.is_transformed else "
                     "piece.name", 'name = piece.name')
    for name, wrong in (('moved', moved), ('by form', by_form)):
        assert not compare(wrong), (
            'the {0} mutant changed nothing, so the comparison above '
            'cannot detect it'.format(name))
    reference = [replay(old)(case) for case in cases[:4]]
    for name, wrong in (('moved', moved), ('by form', by_form)):
        assert [replay(wrong)(case) for case in cases[:4]] != reference, (
            'the {0} mutant changed no game, so the comparison above '
            'cannot detect it'.format(name))


def test_the_state_hash_notes_the_queens_in_its_walk():
    """IDENTICAL (#279): `get_state_hash` builds every entry in its one
    walk and decides the moved flag afterwards, asking only the base-form
    queens the walk noted, instead of walking the collected
    pieces again and scanning the board for queens.

    THE OLD METHOD is the previous function, loaded from git (61c9e0a).

    THE CASES ARE SEQUENCES: every hash returned, in order, by seeded
    random games, by seeded games that manipulate whenever they can, by
    seeded games in which, before each turn, random pieces are given
    the moved flag, armed, made invulnerable or given a forbidden square
    or zone and the board hashed, and by two real depth-2 searches,
    whose move, node count and root values are compared too.

    EVERY TEST MUST DECIDE: many flags must count because of an armed
    bishop, many because of a queen, many because of a knight, and many
    not at all (the rule of #664, which the old walk is given too); queens of both colours and transformed
    queens must be on the board, and two flags often decided in one
    hash.

    AND IT CAN FAIL: asking the mover's own queens, and setting the flag
    in the wrong field, must each change the record.
    """
    import inspect
    import random as _random
    import textwrap

    import board as board_module
    from board import Board
    from experiments.variants import make_engine
    from lgref.experiments.features import load_royal_chess_searcher
    from piece import Queen

    old_hash = _function_before('61c9e0a', 'src/board.py', board_module,
                                'Board', 'get_state_hash',
                                edit=_with_the_rule_of_664)
    new_hash = Board.get_state_hash
    seen = collections.Counter()

    def mutant(name, find, replace):
        source = textwrap.dedent(inspect.getsource(new_hash))
        assert source.count(find) == 1, find
        namespace = {}
        exec(compile(  # nosec B102 - the repo's own source
            source.replace(find, replace), name, 'exec'),
            board_module.__dict__, namespace)
        return namespace['get_state_hash']

    def tally(board, player):
        pieces = [(sq.row, sq.col, sq.piece) for row in board.squares
                  for sq in row if sq.piece is not None]
        armed = [(r, c) for r, c, p in pieces if p.reactive_armed]
        flagged = [(r, c, p) for r, c, p in pieces if p.moved_last_turn]
        if len(flagged) >= 2:
            seen['two flags in one hash'] += 1
        queens = {'white': [], 'black': []}
        for r, c, p in pieces:
            if isinstance(p, Queen) and not p.is_transformed:
                queens[p.color].append((r, c))
        for colour in ('white', 'black'):
            if queens[colour]:
                seen['base queens: ' + colour] += 1
        if any(p.is_transformed for _r, _c, p in pieces):
            seen['transformed queens'] += 1
        for r, c, p in flagged:
            if not board._moved_flag_matters(player, r, c, queens, armed):
                seen['does not count'] += 1
            elif not board._moved_flag_matters(player, r, c, {}, armed):
                seen['counts by a queen'] += 1
            elif not board._moved_flag_matters(player, r, c, {}, []):
                seen['counts by an armed bishop'] += 1
            else:
                seen['counts by a knight'] += 1

    def recording(log, hash_function, count):
        def get_state_hash(self, next_player):
            state = hash_function(self, next_player)
            if count:
                tally(self, next_player)
            log.append(state)
            return state
        return get_state_hash

    def game(seed, manipulate=False):
        rng = _random.Random(seed)
        engine = make_engine('full', max_turns=400)
        while not engine.is_game_over():
            legal = engine.get_all_legal_turns()
            if not legal:
                break
            preferred = [t for t in legal if t.turn_type == 'manipulation']
            engine.execute_turn(rng.choice(
                preferred if manipulate and preferred else legal))
        return engine.turn_number, engine.winner

    def scattered(seed):
        """A seeded game in which, before every turn, random pieces are
        given the moved flag, armed, made invulnerable or given a
        forbidden square or zone, and the board hashed, then put back.
        Play leaves at most one moved flag, and never a forbidden square
        under the default rule."""
        rng = _random.Random(seed)
        engine = make_engine('full', max_turns=400)
        board = engine.board
        names = ('moved_last_turn', 'reactive_armed', 'invulnerable',
                 'forbidden_square', 'forbidden_zone')
        while not engine.is_game_over():
            pieces = [sq.piece for row in board.squares for sq in row
                      if sq.piece is not None]
            saved = [(p, {n: getattr(p, n) for n in names})
                     for p in pieces]
            for piece in pieces:
                if rng.random() < 0.3:
                    piece.moved_last_turn = True
                if rng.random() < 0.005:
                    piece.reactive_armed = True
                if rng.random() < 0.1:
                    piece.invulnerable = True
                if rng.random() < 0.05:
                    piece.forbidden_square = (rng.randrange(8),
                                              rng.randrange(8))
                if rng.random() < 0.05:
                    piece.forbidden_zone = [(rng.randrange(8),
                                             rng.randrange(8))]
            board.get_state_hash(engine.current_player)
            for piece, flags in saved:
                for name, value in flags.items():
                    setattr(piece, name, value)
            legal = engine.get_all_legal_turns()
            if not legal:
                break
            engine.execute_turn(rng.choice(legal))
        return engine.turn_number, engine.winner

    weights = os.path.join(os.path.dirname(__file__), '..', 'weights',
                           'td_royal_chess.json')

    def search(move):
        engine = _reviewer_position(move)
        searcher = load_royal_chess_searcher(
            weights, max_depth=2, resolve_ties=False,
            avoid_proved_losses=False)
        turns = engine.get_all_legal_turns()
        chosen = turns.index(searcher.choose_turn(turns, engine))
        return chosen, searcher.nodes, sorted(searcher.root_values.items())

    play = {'game': game,
            'manipulating': lambda seed: game(seed, manipulate=True),
            'scattered': scattered, 'search': search}

    def replay(hash_function, count=False):
        def run(case):
            kind, arg = case
            log = []
            Board.get_state_hash = recording(log, hash_function, count)
            try:
                result = play[kind](arg)
            finally:
                Board.get_state_hash = new_hash
            return result, log
        return run

    cases = ([('game', seed) for seed in range(279, 287)]
             + [('manipulating', seed) for seed in range(279, 285)]
             + [('scattered', seed) for seed in range(279, 289)]
             + [('search', 8), ('search', 22)])
    proof = record(certificate.identical(
        'the state hash notes the queens in its walk', replay(old_hash),
        replay(new_hash, count=True), cases))
    assert proof.kind == 'IDENTICAL'
    for what, least in (('counts by an armed bishop', 100),
                        ('counts by a queen', 500),
                        ('counts by a knight', 500),
                        ('does not count', 1000),
                        ('two flags in one hash', 1000),
                        ('base queens: white', 1000),
                        ('base queens: black', 1000),
                        ('transformed queens', 1000)):
        assert seen[what] > least, (
            'only {0} times: {1}, so that path was barely exercised: '
            '{2}'.format(seen[what], what, dict(seen)))

    # THE TEST BITES: the mover's own queens asked, and the flag set in
    # the field before it.
    own = mutant('own_queens', 'self._moved_flag_matters(\n'
                 '                next_player,',
                 "self._moved_flag_matters({'white': 'black', 'black': "
                 "'white'}[next_player],")
    field = mutant('wrong_field',
                   'state[index] = entry[:9] + (True,) + entry[10:]',
                   'state[index] = entry[:8] + (True,) + entry[9:]')
    reference = [replay(old_hash)(case) for case in cases]
    for name, wrong in (('own queens', own), ('wrong field', field)):
        assert [replay(wrong)(case) for case in cases] != reference, (
            '{0} changed no hash, so the comparison above cannot detect '
            'it'.format(name))


def test_turns_without_a_sub_choice_are_built_directly():
    """IDENTICAL (#279): `_generate_piece_turns` reads the piece's class
    and the board once, and appends a move that can offer no jump-capture
    and is due no promotion as one Turn built directly.

    THE OLD METHOD is `_generate_piece_turns`, loaded from git (61c9e0a).

    THE CASES ARE SEQUENCES: every turn list a generation returns, full
    or tactical, in order, with every Turn's attributes and the
    repetition and tiny-endgame block counters after it. They come from
    seeded random games, seeded games that take whenever they can,
    seeded games that push their pawns to promotion, and two real
    depth-2 searches, whose move, node count and root values are
    compared too.

    BOTH PATHS MUST RUN: many turns must be built directly, and many by
    the general path, both for a knight's jump offer and for a
    promotion, in full and in tactical generations.

    AND IT CAN FAIL: a direct Turn marked as offering a jump, and a
    promotion sent down the direct path, must each change the record.
    """
    import inspect
    import random as _random
    import textwrap

    import engine as engine_module
    from engine import GameEngine
    from experiments.variants import make_engine
    from lgref.experiments.features import load_royal_chess_searcher

    old = _function_before('61c9e0a', 'src/engine.py', engine_module,
                           'GameEngine', '_generate_piece_turns')
    new = GameEngine._generate_piece_turns
    real_generate = GameEngine._generate_turns
    seen = collections.Counter()

    def describe(turn):
        items = []
        for key, value in sorted(vars(turn).items()):
            if key == 'piece':
                value = (type(value).__name__, value.color)
            elif key == 'move_obj' and value is not None:
                value = (value.initial.row, value.initial.col,
                         value.final.row, value.final.col)
            items.append((key, value))
        return items

    def recording(log):
        def _generate_turns(self, tactical):
            turns = real_generate(self, tactical)
            log.append((tactical, self._repetition_blocks,
                        self._endgame_blocks,
                        [describe(t) for t in turns]))
            for t in turns:
                if t.turn_type == 'transformation':
                    continue
                if t.has_jump_offer:
                    seen['general: jump offer', tactical] += 1
                elif t.promo_choice is not None:
                    seen['general: promotion', tactical] += 1
                else:
                    seen['direct', tactical] += 1
            return turns
        return _generate_turns

    def game(seed, greedy=False, pushing=False):
        rng = _random.Random(seed)
        engine = make_engine('full', max_turns=400)
        while not engine.is_game_over():
            legal = engine.get_all_legal_turns()
            if not legal:
                break
            captures = engine.get_tactical_turns()
            choices = captures if greedy and captures else legal
            if pushing:
                pawns = [t for t in legal if t.piece.name == 'pawn'
                         and t.turn_type == 'move']
                choices = ([t for t in pawns if t.promo_choice]
                           or (pawns if rng.random() < 0.7 else [])
                           or legal)
            engine.execute_turn(rng.choice(choices))
        return engine.turn_number, engine.winner

    weights = os.path.join(os.path.dirname(__file__), '..', 'weights',
                           'td_royal_chess.json')

    def search(move):
        engine = _reviewer_position(move)
        searcher = load_royal_chess_searcher(
            weights, max_depth=2, resolve_ties=False,
            avoid_proved_losses=False)
        turns = engine.get_all_legal_turns()
        chosen = turns.index(searcher.choose_turn(turns, engine))
        return chosen, searcher.nodes, sorted(searcher.root_values.items())

    play = {'game': game,
            'greedy': lambda seed: game(seed, greedy=True),
            'pushing': lambda seed: game(seed, pushing=True),
            'search': search}

    def replay(function):
        def run(case):
            kind, arg = case
            log = []
            GameEngine._generate_piece_turns = function
            GameEngine._generate_turns = recording(log)
            try:
                result = play[kind](arg)
            finally:
                GameEngine._generate_piece_turns = new
                GameEngine._generate_turns = real_generate
            return result, log
        return run

    cases = ([('game', seed) for seed in range(279, 287)]
             + [('greedy', seed) for seed in range(279, 285)]
             + [('pushing', seed) for seed in range(279, 285)]
             + [('search', 8), ('search', 22)])
    proof = record(certificate.identical(
        'turns without a sub-choice are built directly', replay(old),
        replay(new), cases))
    assert proof.kind == 'IDENTICAL'
    for what, least in ((('direct', False), 100000),
                        (('direct', True), 10000),
                        (('general: jump offer', False), 100),
                        (('general: jump offer', True), 100),
                        (('general: promotion', False), 100),
                        (('general: promotion', True), 20)):
        assert seen[what] > least, (
            'only {0} turns: {1}, so that path was barely exercised: '
            '{2}'.format(seen[what], what, dict(seen)))

    # THE TEST BITES: a direct Turn marked as offering a jump, and a
    # promotion sent down the direct path.
    def mutant(find, replace):
        source = textwrap.dedent(inspect.getsource(new))
        assert source.count(find) == 1, find
        namespace = {}
        exec(compile(  # nosec B102 - the repo's own source
            source.replace(find, replace), 'piece_turns_mutant', 'exec'),
            engine_module.__dict__, namespace)
        return namespace['_generate_piece_turns']

    offered = mutant('None, False, is_cap))', 'None, True, is_cap))')
    promoted = mutant(
        'and not (is_pawn and (final_row == 0 or final_row == 7))):',
        '):')
    reference = [replay(old)(case) for case in cases]
    for name, wrong in (('offered', offered), ('promoted', promoted)):
        assert [replay(wrong)(case) for case in cases] != reference, (
            'the {0} mutant changed no turn list, so the comparison '
            'above cannot detect it'.format(name))


def _module_function_before(commit, path, module, name):
    """The module-level function `name` as it was in `path` at `commit`,
    loaded from git and bound to today's `module` (#279)."""
    import subprocess

    root = os.path.join(os.path.dirname(__file__), '..', '..')
    blob = subprocess.run(
        ['git', 'show', '{0}:{1}'.format(commit, path)], cwd=root,
        stdout=subprocess.PIPE, timeout=120, check=True)
    namespace = {'__name__': '{0}_at_{1}'.format(module.__name__, commit)}
    exec(compile(blob.stdout.decode(),  # nosec B102 - the repo's own source
                 '{0}@{1}'.format(path, commit), 'exec'), namespace)
    then = namespace[name]
    function = types.FunctionType(then.__code__, module.__dict__, name,
                                  then.__defaults__, then.__closure__)
    function.__kwdefaults__ = then.__kwdefaults__
    return function


def test_evaluation_walks_once_and_remembers_keys():
    """IDENTICAL (#279): `legacy.royal_chess` brings the threat squares
    up to date first and reads the material and the threat lists in one
    walk, and `without` and `drop_prefixes` remember which keys they
    keep.

    THE OLD METHODS are the three functions, loaded from git (591414c).

    THE CASES ARE SEQUENCES: every dictionary `royal_chess` returns, and
    every one each wrapper returns, as lists of items -- keys, values
    and key order -- with every score, at each ply of seeded random
    games, games that take whenever they can, games that transform
    their queens whenever they can, and games that push their pawns,
    evaluated by the shipped extractor and by one that drops keys; and
    through two real depth-2 searches, whose move, node count and
    root values are compared too.

    EVERY PART MUST RUN: pieces must be attacked, transformed queens
    counted, a side down to one royal, and keys dropped by both
    wrappers, many times each.

    AND IT CAN FAIL: a threat key given its place before the material,
    and a remembered decision shared between keys, must each change the
    record.
    """
    import inspect
    import json
    import random as _random
    import textwrap

    from experiments.variants import make_engine
    from lgref.experiments import features, legacy

    old = {'royal_chess': _module_function_before(
               '591414c', 'lgref/experiments/legacy.py', legacy,
               'royal_chess')}
    for name in ('without', 'drop_prefixes'):
        old[name] = _module_function_before(
            '591414c', 'lgref/experiments/features.py', features, name)
    owners = {'royal_chess': legacy, 'without': features,
              'drop_prefixes': features}
    new = {name: getattr(owners[name], name) for name in old}
    seen = collections.Counter()
    weights_path = os.path.join(os.path.dirname(__file__), '..',
                                'weights', 'td_royal_chess.json')
    with open(weights_path) as handle:
        payload = json.load(handle)

    def tally(out):
        if any(key[1] == 'Attacked' and amount for key, amount
               in out.items()):
            seen['pieces attacked'] += 1
        if any('Form:' in key[1] and amount for key, amount
               in out.items()):
            seen['transformed queens counted'] += 1
        if any(key[1] == 'DownToOneRoyal' and amount for key, amount
               in out.items()):
            seen['down to one royal'] += 1

    def watched(log, functions, count):
        """The three functions, each logging what it returns."""
        chosen = {}

        def royal_chess(engine):
            out = functions['royal_chess'](engine)
            log.append(('royal_chess', list(out.items())))
            if count:
                tally(out)
            return out
        chosen['royal_chess'] = royal_chess
        for name in ('without', 'drop_prefixes'):
            def factory(extractor, names, _name=name):
                inner = functions[_name](extractor, names)

                def extract(engine):
                    before = len(log)
                    out = inner(engine)
                    # What this layer was given is what the layer inside
                    # it logged last.
                    given = log[-1][1] if len(log) > before else None
                    log.append((_name, list(out.items())))
                    if count and given is not None and len(given) > len(
                            out):
                        seen['keys dropped by ' + _name] += 1
                    return out
                return extract
            chosen[name] = factory
        return chosen

    # The shipped weights drop nothing, so the games also evaluate with
    # an extractor that drops two prefix families and one column.
    dropping_payload = dict(payload, drop_prefixes=['FormAvailable',
                                                    'Covers'],
                            dropped=['Attacked'])

    def game(seed, searcher, kind):
        rng = _random.Random(seed)
        engine = make_engine('full', max_turns=300)
        dropping = features.royal_chess_extractor(dropping_payload)
        scores = []
        while not engine.is_game_over():
            legal = engine.get_all_legal_turns()
            if not legal:
                break
            scores.append(searcher.evaluate(engine, engine.current_player))
            scores.append(list(dropping(engine).items()))
            choices = legal
            if kind == 'greedy':
                choices = [t for t in legal if t.is_capture] or legal
            elif kind == 'transforming':
                choices = ([t for t in legal
                            if t.turn_type == 'transformation']
                           or legal)
            elif kind == 'pushing':
                pawns = [t for t in legal if t.piece.name == 'pawn'
                         and t.turn_type == 'move']
                choices = ([t for t in pawns if t.promo_choice]
                           or (pawns if rng.random() < 0.7 else [])
                           or legal)
            engine.execute_turn(rng.choice(choices))
        return engine.turn_number, engine.winner, scores

    def search(move, searcher):
        engine = _reviewer_position(move)
        turns = engine.get_all_legal_turns()
        chosen = turns.index(searcher.choose_turn(turns, engine))
        return chosen, searcher.nodes, sorted(searcher.root_values.items())

    def replay(functions, count=False):
        def run(case):
            kind, arg = case
            log = []
            for name, function in watched(log, functions, count).items():
                setattr(owners[name], name, function)
            try:
                searcher = features.load_royal_chess_searcher(
                    weights_path, max_depth=2, resolve_ties=False,
                    avoid_proved_losses=False)
                if kind == 'search':
                    result = search(arg, searcher)
                else:
                    result = game(arg, searcher, kind)
            finally:
                for name, function in new.items():
                    setattr(owners[name], name, function)
            return result, log
        return run

    cases = ([(kind, seed) for kind in ('random', 'greedy', 'transforming',
                                        'pushing')
              for seed in range(279, 283)]
             + [('search', 8), ('search', 22)])
    proof = record(certificate.identical(
        'the evaluation walks the board once and remembers its keys',
        replay(old), replay(new, count=True), cases))
    assert proof.kind == 'IDENTICAL'
    for what in ('pieces attacked', 'transformed queens counted',
                 'down to one royal', 'keys dropped by without',
                 'keys dropped by drop_prefixes'):
        assert seen[what] > 1000, (
            'only {0} times: {1}, so that part was barely exercised: '
            '{2}'.format(seen[what], what, dict(seen)))

    # THE TEST BITES: a threat key given its place before the material,
    # and the first remembered decision applied to every key.
    def mutant(name, find, replace):
        source = textwrap.dedent(inspect.getsource(new[name]))
        assert source.count(find) == 1, find
        namespace = {}
        exec(compile(  # nosec B102 - the repo's own source
            source.replace(find, replace), name + '_mutant', 'exec'),
            owners[name].__dict__, namespace)
        return dict(new, **{name: namespace[name]})

    early = mutant('royal_chess', '    standing = []\n',
                   "    standing = []\n"
                   "    counts[('white', 'Attacked')] = 0\n")
    shared = mutant('without', '        answer = kept.get(key)\n',
                    '        answer = next(iter(kept.values()), None)\n')
    cases = [('random', 279), ('search', 8)]
    reference = [replay(old)(case) for case in cases]
    for name, wrong in (('early', early), ('shared', shared)):
        assert [replay(wrong)(case) for case in cases] != reference, (
            'the {0} mutant changed nothing, so the comparison above '
            'cannot detect it'.format(name))


def test_three_more_turn_walks_read_each_square_once():
    """IDENTICAL (#279): `clear_turn_flags`, `_compute_armed_bishops`
    and `get_royal_distance` walk the rows directly and read each
    square's piece once.

    THE OLD METHODS are the three functions, loaded from git (9037ad0).

    THE CASES ARE SEQUENCES: at every ply, the turn record (which holds
    the royal distance), the state hash and every piece's plain
    attributes, with the legal turn list before the turn. They come from
    seeded random games, games that take whenever they can and games
    that transform their queens whenever they can; and from real
    depth-2 searches, whose every turn record, move, node count and
    root values are compared.

    EVERY BRANCH, DIRECTLY: each pair is also applied to two copies of
    boards set up with last-move flags on many pieces, movers of every
    colour (the neutral boulder included), enemy bishops put next to a
    mover so that several see it, and boards without a royal of one
    colour; the copies must end equal and the results must match, the
    armed bishops named by their squares, in order.

    AND IT CAN FAIL: a walk that skips the last row, and armed bishops
    returned in reverse order, must each be caught.
    """
    import copy
    import inspect
    import random as _random
    import textwrap

    import board as board_module
    from board import Board
    from engine import GameEngine
    from experiments.variants import make_engine
    from lgref.experiments.features import load_royal_chess_searcher
    from piece import Bishop
    from square import Square

    names = ('clear_turn_flags', '_compute_armed_bishops',
             'get_royal_distance')
    old = {name: _function_before('9037ad0', 'src/board.py', board_module,
                                  'Board', name)
           for name in names}
    new = {name: getattr(Board, name) for name in names}
    real_execute = GameEngine.execute_turn
    seen = collections.Counter()

    def plain(value):
        return (value is None
                or isinstance(value, (bool, int, float, str, tuple)))

    def describe(board):
        return [(sq.row, sq.col, type(sq.piece).__name__,
                 sorted((key, value) for key, value
                        in vars(sq.piece).items() if plain(value)))
                for row in board.squares for sq in row
                if sq.piece is not None]

    def watching(log, full):
        def execute_turn(self, turn):
            if full:
                log.append([(t.turn_type, t.from_sq, t.to_sq, t.is_capture,
                             t.jump_choice, t.promo_choice,
                             t.transform_target)
                            for t in self.get_all_legal_turns()])
            result = real_execute(self, turn)
            log.append(result.to_dict())
            if full:
                log.append(self.board.get_state_hash(self.current_player))
                log.append(describe(self.board))
            return result
        return execute_turn

    def game(seed, kind):
        rng = _random.Random(seed)
        engine = make_engine('full', max_turns=400)
        while not engine.is_game_over():
            legal = engine.get_all_legal_turns()
            if not legal:
                break
            choices = legal
            if kind == 'greedy':
                choices = [t for t in legal if t.is_capture] or legal
            elif kind == 'transforming':
                choices = ([t for t in legal
                            if t.turn_type == 'transformation'] or legal)
            engine.execute_turn(rng.choice(choices))
        return engine.turn_number, engine.winner

    weights = os.path.join(os.path.dirname(__file__), '..', 'weights',
                           'td_royal_chess.json')

    def search(move, _kind):
        engine = _reviewer_position(move)
        searcher = load_royal_chess_searcher(
            weights, max_depth=2, resolve_ties=False,
            avoid_proved_losses=False)
        turns = engine.get_all_legal_turns()
        chosen = turns.index(searcher.choose_turn(turns, engine))
        return chosen, searcher.nodes, sorted(searcher.root_values.items())

    def replay(functions):
        def run(case):
            kind, arg = case
            log = []
            for name, function in functions.items():
                setattr(Board, name, function)
            GameEngine.execute_turn = watching(log, kind != 'search')
            try:
                result = (search if kind == 'search' else game)(arg, kind)
            finally:
                for name, function in new.items():
                    setattr(Board, name, function)
                GameEngine.execute_turn = real_execute
            return result, log
        return run

    cases = ([(kind, seed) for kind in ('random', 'greedy', 'transforming')
              for seed in range(279, 285)]
             + [('search', 8), ('search', 22)])
    proof = record(certificate.identical(
        'three more turn walks read each square once', replay(old),
        replay(new), cases))
    assert proof.kind == 'IDENTICAL'

    # EVERY BRANCH, DIRECTLY, on boards set up so that each one runs.
    def boards():
        for seed in range(279, 309):
            rng = _random.Random(seed)
            engine = make_engine('full', max_turns=400)
            for _ply in range(rng.randint(5, 120)):
                legal = engine.get_all_legal_turns()
                if not legal or engine.is_game_over():
                    break
                engine.execute_turn(rng.choice(legal))
            pieces = [sq.piece for row in engine.board.squares
                      for sq in row if sq.piece is not None]
            for piece in pieces:
                if rng.random() < 0.3:
                    piece.moved_last_turn = True
                if rng.random() < 0.3:
                    piece.reactive_armed = True
            if rng.random() < 0.3:
                colour = rng.choice(('white', 'black'))
                for piece in pieces:
                    if piece.color == colour:
                        piece.is_royal = False
            # Two or more enemy bishops seeing one mover are rare in
            # play, so on half the boards they are put there: enemy
            # bishops on the empty squares diagonally next to a piece.
            target = None
            if rng.random() < 0.5:
                owned = [sq for row in engine.board.squares for sq in row
                         if sq.piece is not None
                         and sq.piece.color in ('white', 'black')]
                target = rng.choice(owned)
                enemy = ('black' if target.piece.color == 'white'
                         else 'white')
                for dr, dc in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
                    r, c = target.row + dr, target.col + dc
                    if (0 <= r < 8 and 0 <= c < 8
                            and engine.board.squares[r][c].piece is None):
                        engine.board.squares[r][c].piece = Bishop(enemy)
            yield rng, engine.board, target

    def where(board, found):
        return [(sq.row, sq.col) for item in found for row in board.squares
                for sq in row if sq.piece is item]

    def compare(functions):
        same = True
        for rng, board, target in boards():
            movers = [sq for row in board.squares for sq in row
                      if sq.piece is not None]
            calls = [('clear', None), ('distance', None)] + [
                ('armed', (sq.row, sq.col))
                for sq in rng.sample(movers, min(len(movers), 6))]
            if target is not None:
                calls.append(('armed', (target.row, target.col)))
            for call, square in calls:
                results = []
                for chosen in (old, functions):
                    twin = copy.deepcopy(board)
                    if call == 'clear':
                        out = chosen['clear_turn_flags'](twin)
                    elif call == 'distance':
                        out = chosen['get_royal_distance'](twin)
                    else:
                        piece = twin.squares[square[0]][square[1]].piece
                        out = where(twin, chosen['_compute_armed_bishops'](
                            twin, piece, Square(*square)))
                    results.append((out, describe(twin)))
                same = same and results[0] == results[1]
                if functions is new:
                    out = results[0][0]
                    if call == 'clear' and results[0][1] != describe(board):
                        seen['flags cleared'] += 1
                    elif call == 'distance':
                        seen['distance ' + ('none' if out == 0
                                            else 'found')] += 1
                    elif call == 'armed':
                        mover = board.squares[square[0]][square[1]].piece
                        if mover.color == 'none':
                            seen['neutral mover'] += 1
                        elif len(out) >= 2:
                            seen['two or more armed'] += 1
                        elif not out and any(
                                isinstance(sq.piece, Bishop)
                                and sq.piece.color != mover.color
                                for row in board.squares for sq in row):
                            seen['enemy bishops, none armed'] += 1
        return same

    assert compare(new), 'a walk changed what it writes or returns'
    for what, least in (('flags cleared', 20), ('distance none', 3),
                        ('distance found', 10), ('neutral mover', 3),
                        ('two or more armed', 3),
                        ('enemy bishops, none armed', 20)):
        assert seen[what] > least, (
            'only {0}: {1}, so that branch was barely exercised: '
            '{2}'.format(seen[what], what, dict(seen)))

    # THE TEST BITES: a walk that skips the last row, and armed bishops
    # in reverse order.
    def mutant(name, find, replace):
        source = textwrap.dedent(inspect.getsource(new[name]))
        assert source.count(find) == 1, find
        namespace = {}
        exec(compile(  # nosec B102 - the repo's own source
            source.replace(find, replace), name + '_mutant', 'exec'),
            board_module.__dict__, namespace)
        return dict(new, **{name: namespace[name]})

    short = mutant('clear_turn_flags', 'for line in self.squares:',
                   'for line in self.squares[:-1]:')
    reverse = mutant('_compute_armed_bishops', '    return armed\n',
                     '    return armed[::-1]\n')
    for name, wrong in (('short', short), ('reverse', reverse)):
        assert not compare(wrong), (
            'the {0} mutant changed nothing, so the comparison above '
            'cannot detect it'.format(name))


_COMPILED_DRIVER = r"""
import json, os, random, sys
root, mode, out_dir = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path[:0] = [root, os.path.join(root, 'src'), os.path.join(root, 'tools')]
os.chdir(root)
import compiled
if mode == 'compiled':
    active = compiled.activate(out_dir)
else:
    os.environ['LGREF_COMPILED'] = '0'
    active = compiled.activate(out_dir)
from experiments.variants import make_engine
from lgref.experiments.mcts import describe
from lgref.experiments import features
from race_agents import window_searcher
import lgref.experiments.legacy, lgref.experiments.fastcopy
import lgref.experiments.undo, lgref.experiments.search
import square, move, piece, board, engine as engine_module
cases = {}
# Seeded games: every ply's legal turns, state hash, mover and winner.
for seed in range(6):
    rng = random.Random(279000 + seed)
    game = make_engine('full', max_turns=400)
    plies = []
    for _ply in range(rng.randint(40, 140)):
        if game.is_game_over():
            break
        turns = game.get_all_legal_turns()
        if not turns:
            break
        plies.append(repr((game.current_player,
                           [describe(t) for t in turns],
                           game.board.get_state_hash(game.current_player))))
        game.execute_turn(rng.choice(turns))
    plies.append(repr((game.winner, game.turn_number)))
    cases['game %d' % seed] = plies
# Searches at the played depths: move, nodes and every root value.
weights = 'lgref/weights/td_royal_chess.json'
for seed, depth in ((1, 2), (2, 2), (3, 2), (4, 3), (5, 3), (6, 4)):
    rng = random.Random(279100 + seed)
    game = make_engine('full', max_turns=400)
    for _ply in range(rng.randint(4, 30)):
        turns = game.get_all_legal_turns()
        if not turns or game.is_game_over():
            break
        game.execute_turn(rng.choice(turns))
    agent = window_searcher(weights, depth)
    moves = []
    for _ply in range(2):
        turns = game.get_all_legal_turns()
        if not turns or game.is_game_over():
            break
        chosen = agent.choose_turn(turns, game)
        moves.append(repr((describe(chosen), agent.nodes,
                           sorted(agent.root_values.items()))))
        game.execute_turn(chosen)
    cases['search %d depth %d' % (seed, depth)] = moves
# The m,n,k extractor, which lives in the compiled features module.
from lgref.experiments.mnk import MNK
rng = random.Random(279200)
values = []
for _game in range(30):
    m, n, k = rng.choice([(5, 5, 4), (9, 9, 5), (13, 13, 5), (4, 4, 3)])
    game = MNK(m=m, n=n, k=k)
    for _ply in range(rng.randint(0, m * n - 1)):
        turns = game.get_all_legal_turns()
        if not turns or game.is_game_over():
            break
        game.execute_turn(rng.choice(turns))
    values.append(repr(sorted(features.mnk(game).items())))
cases['mnk features'] = values
print(json.dumps({'active': active, 'files': compiled.loaded_from(),
                  'cases': cases}))
"""

_COMPILED_BUILD = {}


def _compiled_build():
    """One build per test process, in a temporary directory; a build of
    the checked-out source, never the developer's own `build/`."""
    if 'dir' not in _COMPILED_BUILD:
        import tempfile

        try:
            import Cython  # noqa: F401
        except ImportError:
            pytest.fail('the compiled-module certificate needs Cython '
                        '(requirements.txt pins it)')
        root = os.path.join(os.path.dirname(__file__), '..', '..')
        sys.path.insert(0, os.path.join(root, 'src'))
        try:
            import compiled
        finally:
            sys.path.pop(0)
        import atexit
        import shutil

        out = tempfile.mkdtemp(prefix='compiled-279-')
        atexit.register(shutil.rmtree, out, True)
        compiled.build(out, os.path.abspath(root))
        _COMPILED_BUILD.update(dir=out, module=compiled)
    return _COMPILED_BUILD['dir'], _COMPILED_BUILD['module']


def _run_compiled_driver(mode, out_dir):
    import json
    import subprocess
    import tempfile

    root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..',
                                        '..'))
    with tempfile.NamedTemporaryFile('w', suffix='.py',
                                     delete=False) as handle:
        handle.write(_COMPILED_DRIVER)
    env = dict(os.environ)
    env.pop('LGREF_COMPILED', None)
    env.setdefault('SDL_VIDEODRIVER', 'dummy')
    env.setdefault('SDL_AUDIODRIVER', 'dummy')
    try:
        done = subprocess.run(
            [sys.executable, handle.name, root, mode, out_dir],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env,
            check=True, timeout=3600)
    finally:
        os.unlink(handle.name)
    last = done.stdout.decode().strip().splitlines()[-1]
    return json.loads(last)


def test_the_hot_modules_compiled_by_cython_play_identically():
    """IDENTICAL, declared before the code (#279): the modules in
    `compiled.MODULES`, compiled by Cython from their unchanged source,
    give the same legal turns, state hashes, results, searched moves,
    node counts, root values and m,n,k features as the Python source."""
    out_dir, compiled = _compiled_build()
    pure = _run_compiled_driver('python', out_dir)
    built = _run_compiled_driver('compiled', out_dir)

    # WHAT RAN, checked by file and not assumed: every module compiled
    # on one side and Python on the other. Without this, a loader that
    # silently fell back would compare Python with Python and "prove"
    # nothing.
    names = sorted(compiled.MODULES)
    assert pure['active'] == [] and built['active'] == names
    for name in names:
        assert pure['files'][name].endswith('.py'), name
        assert built['files'][name].startswith(out_dir), name
        assert not built['files'][name].endswith('.py'), name

    cases = sorted(pure['cases'])
    assert cases == sorted(built['cases'])
    proof = record(certificate.identical(
        'the hot modules compiled by Cython play identically',
        lambda case: pure['cases'][case],
        lambda case: built['cases'][case], cases))
    assert proof.kind == 'IDENTICAL'

    # COVERAGE: the games run long, the searches reach every depth,
    # and the m,n,k positions are many.
    plies = sum(len(pure['cases']['game %d' % s]) for s in range(6))
    assert plies > 300
    assert all(len(pure['cases'][c]) == 2 for c in cases
               if c.startswith('search'))
    assert len(pure['cases']['mnk features']) == 30

    # THE LOADER, directly: a missing build, a stale source and another
    # interpreter each give Python; a fresh build gives every module.
    import json
    import shutil
    import tempfile

    root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..',
                                        '..'))
    assert sorted(compiled.fresh_modules(out_dir, root)) == names
    assert compiled.fresh_modules(out_dir + '-missing', root) == {}
    copy = tempfile.mkdtemp(prefix='compiled-stale-')
    try:
        stale = os.path.join(copy, 'build')
        shutil.copytree(out_dir, stale)
        tree = os.path.join(copy, 'tree')
        for name, path in compiled.MODULES.items():
            os.makedirs(os.path.dirname(os.path.join(tree, path)),
                        exist_ok=True)
            shutil.copy(os.path.join(root, path), os.path.join(tree, path))
        with open(os.path.join(tree, 'src', 'board.py'), 'a') as handle:
            handle.write('\n# edited after the build\n')
        fresh = compiled.fresh_modules(stale, tree)
        assert 'board' not in fresh and len(fresh) == len(names) - 1
        manifest = os.path.join(stale, compiled.MANIFEST)
        with open(manifest) as handle:
            data = json.load(handle)
        data['interpreter'] = 'another-interpreter'
        with open(manifest, 'w') as handle:
            json.dump(data, handle)
        assert compiled.fresh_modules(stale, tree) == {}
    finally:
        shutil.rmtree(copy)

    # BITE: the comparison sees a single changed output.
    bitten = dict(built['cases'])
    bitten['mnk features'] = list(bitten['mnk features'])
    bitten['mnk features'][0] += ' '
    with pytest.raises(certificate.NotCertified):
        certificate.identical('bite', lambda c: pure['cases'][c],
                              lambda c: bitten[c], cases)


def _before_the_tiny_endgame(count=8, seed=11):
    """Positions from seeded random play, none in the tiny endgame."""
    import random

    from experiments.variants import make_engine
    from lgref.experiments.random_play import build

    found, rng = [], random.Random(seed)
    while len(found) < count:
        engine = make_engine('full', max_turns=10 ** 9)
        mover = build('random', random.Random(rng.randrange(10 ** 6)), 0)
        for _ply in range(rng.randint(2, 80)):
            turns = engine.get_all_legal_turns()
            if not turns or engine.is_game_over():
                break
            engine.execute_turn(mover.choose_turn(turns, engine))
        if (not engine.is_game_over()
                and not engine.board.tiny_endgame_active
                and len(engine.get_all_legal_turns()) > 1):
            found.append(engine)
    return found


def _in_the_tiny_endgame(seed=3):
    """A position with the tiny endgame active, built from a layout."""
    import random

    from experiments.variants import make_engine
    from lgref.experiments.positions import apply_layout, sample_layout

    rng = random.Random(seed)
    while True:
        engine = make_engine('full', max_turns=10 ** 9)
        apply_layout(engine, sample_layout(rng, min_extra=1, max_extra=2,
                                           endgame=True))
        if (engine.board.tiny_endgame_active and not engine.is_game_over()
                and len(engine.get_all_legal_turns()) > 3):
            return engine


def test_the_search_key_carrying_history_is_confined():
    """CONFINED, declared before the code (#393): outside the tiny
    endgame the search key is the state hash and every search is the
    search it was; inside it the key changes with either count."""
    import os

    from board import Board
    from lgref.experiments import search
    from lgref.experiments.features import load_royal_chess_searcher

    weights = os.path.join(os.path.dirname(__file__), '..', 'weights',
                           'td_royal_chess.json')

    def play(engine, keyed):
        saved = Board.history_key
        if not keyed:
            Board.history_key = lambda self: None
        try:
            searcher = load_royal_chess_searcher(weights, max_depth=2,
                                                 quiescence=2)
            chosen = searcher.choose_turn(engine.get_all_legal_turns(),
                                          engine)
            return (repr(chosen), searcher.nodes,
                    sorted(searcher.root_values.items()))
        finally:
            Board.history_key = saved

    outside = _before_the_tiny_endgame()

    def effect(engine):
        board = engine.board
        if board.history_key() is not None:
            return 'history key outside the region'
        if search._key(engine) != board.get_state_hash(
                engine.current_player):
            return 'key differs from the state hash'
        return 0 if play(engine, True) == play(engine, False) else (
            'the search changed')

    proof = record(certificate.confined(
        'the search key carries the history the rules consult', effect,
        outside))
    assert proof.kind == 'CONFINED' and proof.checked == len(outside)

    # INSIDE THE REGION the key follows both counts, and only them.
    engine = _in_the_tiny_endgame()
    board = engine.board
    plain = board.get_state_hash(engine.current_player)
    first = search._key(engine)
    assert first != plain and first[0] == plain
    distance = board.get_royal_distance()
    board.distance_counts[distance] += 1
    assert search._key(engine) != first
    assert board.get_state_hash(engine.current_player) == plain
    board.distance_counts[distance] -= 1
    assert search._key(engine) == first
    board.state_history[plain] = board.state_history.get(plain, 0) + 1
    assert search._key(engine) != first
    board.state_history[plain] -= 1
    if not board.state_history[plain]:
        del board.state_history[plain]
    assert search._key(engine) == first

    # THE FAST PATH TOO: the hash a turn just recorded is reused as the
    # key (#279), and it must carry the history like any other key.
    searcher = load_royal_chess_searcher(weights, max_depth=2,
                                         quiescence=2)
    searcher.can_undo = True
    for turn in engine.get_all_legal_turns()[:6]:
        child, token = searcher._descend(engine, turn)
        try:
            if not child.is_game_over() and child.board.tiny_endgame_active:
                assert searcher._node_key(child) == search._key(child)
                assert searcher._node_key(child)[1] == \
                    child.board.history_key()
        finally:
            searcher._ascend(engine, token)

    # BITE: a history key that leaked outside the region is caught.
    saved = Board.history_key
    Board.history_key = lambda self: ('leak',)
    try:
        with pytest.raises(certificate.NotCertified):
            certificate.confined('bite', effect, outside[:1])
    finally:
        Board.history_key = saved


def test_one_state_hash_can_have_two_sets_of_legal_turns():
    """THE PREMISE THE OLD KEY RESTED ON IS FALSE in the tiny endgame:
    "same state hash, same legal turns". Saturating the distance a
    non-capture turn lands on removes that turn, and the hash does not
    move -- so a value stored under one history is not a value for the
    other (#393)."""
    from lgref.experiments.mcts import describe

    engine = _in_the_tiny_endgame()
    board = engine.board
    plain = board.get_state_hash(engine.current_player)
    before = set(repr(describe(t)) for t in engine.get_all_legal_turns())
    for distance in range(1, 15):
        board.distance_counts[distance] = 3
    after = set(repr(describe(t)) for t in engine.get_all_legal_turns())
    assert board.get_state_hash(engine.current_player) == plain
    assert after < before, (len(after), len(before))


@XFAIL_530
def test_the_mover_frame_is_confined():
    """CONFINED, declared before the code (#474): outside the region
    the frame acts on, the canonicalised features are the old ones."""
    from lgref.tests.test_symmetry import confined_cases

    record(certificate.confined(
        'the GDL evaluation reads the position in the mover\'s frame',
        lambda pair: 0 if pair[0] == pair[1] else 1, confined_cases()))


@XFAIL_530
def test_every_proven_certificate_matches_the_class_it_was_designed_for():
    """THE CHECK AGAINST FITTING THE ARGUMENT TO THE CODE.

    Every certificate proven in this file reports its kind. That kind
    must equal the one declared before the change was built. A change
    that proves a weaker argument than it was designed for has not
    earned a relabelling -- it has failed, and belongs back at the
    design step.
    """
    # RUN THEM HERE rather than trusting file order: a check that
    # depends on another test having run first is a check that passes
    # for the wrong reason the day somebody runs one test alone.
    for certify in (test_the_extraction_rewrite_is_identical,
                    test_late_move_reduction_removal_is_an_unsound_premise,
                    test_the_board_copy_is_identical,
                    test_jumping_is_identical_to_stepping,
                    test_the_cheap_threat_check_is_identical_to_the_general_one,
                    test_the_move_clock_is_an_unsound_premise,
                    test_removing_the_clock_plumbing_is_identical,
                    test_thinking_off_the_ui_thread_is_identical,
                    test_the_exact_grade_is_off_the_move_critical_path,
                    test_the_default_depth_read_from_the_board_is_monotone,
                    test_the_texture_cache_renders_identical_pixels,
                    test_capping_the_redraw_loop_is_monotone,
                    test_the_font_cache_renders_identical_pixels,
                    test_the_threat_cache_key_is_complete,
                    test_queen_scan_order_is_identical,
                    test_a_proven_outcome_inside_a_tie_is_monotone,
                    test_a_proved_loss_is_never_played_when_a_move_escapes_it,
                    test_incremental_threat_squares_are_identical,
                    test_transformation_check_keeps_the_queens_flags_confined,
                    test_threat_squares_share_frozen_squares_identically,
                    test_tactical_turns_are_generated_identically,
                    test_cheap_first_legality_check_is_identical,
                    test_the_threat_key_survives_an_undo,
                    test_the_state_hash_is_built_in_one_pass,
                    test_the_evaluation_walks_the_threat_squares_once,
                    test_the_recorded_state_hash_is_reused,
                    test_manipulation_targets_are_found_once,
                    test_tactical_generation_lists_only_captures,
                    test_undo_copies_each_piece_once,
                    test_the_engine_no_longer_lists_assassin_squares,
                    test_the_turn_end_walks_read_each_square_once,
                    test_the_state_hash_notes_the_queens_in_its_walk,
                    test_turns_without_a_sub_choice_are_built_directly,
                    test_evaluation_walks_once_and_remembers_keys,
                    test_three_more_turn_walks_read_each_square_once,
                    test_the_hot_modules_compiled_by_cython_play_identically,
                    test_gdl_game_nature_and_views_are_confined,
                    test_the_search_key_carrying_history_is_confined,
                    test_futility_removal_is_an_unsound_premise,
                    test_the_mover_frame_is_confined,
                    test_a_tie_no_proof_settles_is_broken_neutrally_confined):
        try:
            certify()
        except Exception as trouble:         # pragma: no cover
            if 'skip' in type(trouble).__name__.lower():
                continue
            raise

    proven = dict(PROVEN)
    missing = sorted(set(DECLARED) - set(proven))
    assert not missing, (
        'declared but never proven in this file: {0}'.format(missing))
    for subject, kind in sorted(DECLARED.items()):
        assert proven[subject] == kind, (
            '{0} was designed as {1} and only proves {2}; redesign it '
            'rather than relabel it'.format(subject, kind,
                                            proven[subject]))


def test_every_switch_is_either_proven_or_recorded_off():
    """ON requires an argument; OFF requires an entry. Neither may be
    silence."""
    for name in OFF:
        assert name not in DECLARED, (
            '{0} is listed as off and also claims a certificate'.format(
                name))
    assert set(DECLARED) & set(OFF) == set()
    assert len(DECLARED) + len(OFF) >= 9


def test_the_switches_that_say_off_really_are_off():
    import inspect

    import lgref.play_mnk as play
    from lgref.experiments.features import mnk, royal_chess

    assert play.TIE_BREAK_ENABLED is False
    # #476: declared CONFINED, built, and OFF until the user approves.
    from lgref.experiments.features import load_royal_chess_searcher
    from lgref.experiments.search import Searcher
    assert Searcher(lambda _e, _p: 0.5).neutral_ties is False
    assert inspect.signature(load_royal_chess_searcher).parameters[
        'neutral_ties'].default is False
    assert inspect.signature(mnk).parameters['use_reach'].default is False
    assert inspect.signature(royal_chess).parameters[
        'see_intersection_boulder'].default is False


def test_a_gate_may_refuse_but_never_licence():
    """THE INVERSION THIS FILE EXISTS FOR. `strictly_better` returning
    nothing means nothing was DETECTED, at the power that run had, on
    the phases it reached. It is not a licence, and the one place that
    says so must keep saying it."""
    from lgref.experiments.validate import strictly_better

    quiet = certificate.gate_may_only_refuse(
        strictly_better({'x': (0.5, 0.0, 400)}, {'x': (0.5, 0.0, 400)}))
    assert quiet == []

    def flattened(text):
        return ' '.join(text.lower().split())

    text = flattened(certificate.gate_may_only_refuse.__doc__)
    assert 'not a licence' in text
    assert 'nothing was detected' in text

    module = flattened(certificate.__doc__)
    assert 'may never licence' in module or 'may never license' in module


def test_a_tie_no_proof_settles_is_broken_neutrally_confined():
    """CONFINED (#476, §27). Outside the region -- positions with no
    exact root tie -- `neutral_ties` changes nothing: same move, same
    node count. Inside it, `test_neutral_ties.py` shows the move taken
    is valued exactly as the one replaced, and that the choice depends
    on neither generator nor search order."""
    from lgref.experiments.mcts import describe
    from lgref.tests.test_neutral_ties import lines, searcher

    outside, inside = [], 0
    for game in mnk_positions(count=40, seed=476):
        if game.is_game_over():
            continue
        turns = list(game.get_all_legal_turns())
        if len(turns) < 2:
            continue
        probe = searcher(True, lines)
        probe.choose_turn(turns, game)
        if probe.ties_seen:
            inside += 1
        else:
            outside.append((game, turns))

    def effect(case):
        game, turns = case
        off, on = searcher(False, lines), searcher(True, lines)
        a = describe(off.choose_turn(turns, game))
        b = describe(on.choose_turn(turns, game))
        return 0 if (a == b and off.nodes == on.nodes) else 1

    proof = record(certificate.confined(
        'a tie no proof settles is broken neutrally', effect, outside))
    assert proof.kind == 'CONFINED'
    assert inside, 'no sampled position had an exact tie'
