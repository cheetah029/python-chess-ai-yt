"""Test runs must not write into the repository.

A test run wrote its own tiny weight builds -- rounds=1, games=2 --
into `lgref/weights/mnk_cache/` beside the player's real ones. A tool
that globbed the directory then picked one up, and a diagnosis was
published from an agent nobody plays. The repository is for shipped
artefacts; a scratch directory is for scratch.
"""

import os
import tempfile

import pytest


#: TESTS NEVER WRITE THE USER'S CLIPBOARD (#420). The suites press the
#: windows' Copy buttons; without this every run replaced what the user
#: had copied with a game save. Set at import, so it holds for every
#: test and every worker process the session starts.
os.environ['LGREF_PRIVATE_CLIPBOARD'] = '1'

#: TESTS NEVER MAKE A SOUND OR OPEN A WINDOW (#420). The user heard move
#: sounds from a test run. FORCED, not `setdefault`: an inherited real
#: driver must not survive into a test session. Set before any test
#: imports pygame, so every Sound, window and worker process is silent
#: and headless.
os.environ['SDL_AUDIODRIVER'] = 'dummy'
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['LGREF_SILENT'] = '1'
#: A STOPPED RUN MUST STOP (#586). SDL, which pygame starts, otherwise
#: catches SIGTERM and SIGINT and turns them into a quit event, so the
#: memory watchdog's SIGTERM left a whole test session running.
os.environ['SDL_NO_SIGNAL_HANDLERS'] = '1'


@pytest.fixture(autouse=True, scope='session')
def _cache_somewhere_else():
    scratch = tempfile.mkdtemp(prefix='mnk-cache-')
    previous = os.environ.get('MNK_CACHE_DIR')
    os.environ['MNK_CACHE_DIR'] = scratch
    try:
        import lgref.play_mnk as play
        play.Brain.CACHE_DIR = scratch
    except Exception:
        pass
    yield scratch
    if previous is None:
        os.environ.pop('MNK_CACHE_DIR', None)
    else:
        os.environ['MNK_CACHE_DIR'] = previous


@pytest.fixture(autouse=True)
def _no_test_leaks_the_switch_interval():
    """The interpreter-lock hand-off is process-wide state.

    Both windows shorten it to 1 ms while the computer thinks, so the
    drawing loop gets scheduled, and both restore it when the move
    lands or is aborted. A test that starts a think and then abandons
    the window leaks the shortened value into every test that follows
    -- which is how `test_the_switch_interval_is_restored_after_a_think`
    came to fail with `assert 0.001 < 0.001`: it was asserting against
    an ambient value another test had left behind.

    Restored per test, so one test's leak cannot become another's
    failure, and so nothing outside a search runs with a changed
    interpreter setting.
    """
    import sys as _sys

    previous = _sys.getswitchinterval()
    yield previous
    if _sys.getswitchinterval() != previous:
        _sys.setswitchinterval(previous)
