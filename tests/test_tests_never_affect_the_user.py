"""Automated tests never affect the user (#420): no sound, no window, no
clipboard, no system tool that reaches outside the test.

The user heard move sounds and found game saves in their clipboard while
test suites ran. These tests make each kind of interference a failure,
both by checking the test session itself and by auditing the code and the
tests for any route around it.
"""

import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, 'src')]

#: Programs that reach the user: clipboard, sound, speech, UI scripting.
REACHES_THE_USER = ('pbcopy', 'pbpaste', 'xclip', 'xsel', 'clip.exe',
                    'afplay', 'say', 'osascript', 'aplay', 'paplay')


def _recording_mixer(monkeypatch):
    """Replace pygame's (built-in, unpatchable) Sound class with one that
    records every play, so a test can see whether audio was attempted."""
    import pygame

    played = []

    class Recording(object):
        def __init__(self, *args, **kwargs):
            self.args = args

        def play(self, *args, **kwargs):
            played.append(self.args or args)

    monkeypatch.setattr(pygame.mixer, 'Sound', Recording)
    return played


def test_the_session_is_silent_headless_and_private():
    assert os.environ.get('SDL_AUDIODRIVER') == 'dummy'
    assert os.environ.get('SDL_VIDEODRIVER') == 'dummy'
    assert os.environ.get('LGREF_SILENT') == '1'
    assert os.environ.get('LGREF_PRIVATE_CLIPBOARD') == '1'
    assert os.environ.get('SDL_NO_SIGNAL_HANDLERS') == '1'


def test_both_conftests_force_the_settings_rather_than_default_them():
    """`setdefault` would let an inherited real driver through."""
    for path in ('tests/conftest.py', 'lgref/tests/conftest.py'):
        with open(os.path.join(ROOT, path)) as handle:
            text = handle.read()
        for line in ("os.environ['SDL_AUDIODRIVER'] = 'dummy'",
                     "os.environ['SDL_VIDEODRIVER'] = 'dummy'",
                     "os.environ['LGREF_SILENT'] = '1'",
                     "os.environ['LGREF_PRIVATE_CLIPBOARD'] = '1'",
                     "os.environ['SDL_NO_SIGNAL_HANDLERS'] = '1'"):
            assert line in text, (path, line)


def test_a_sound_never_reaches_the_mixer_in_a_test(monkeypatch):
    import sound

    played = _recording_mixer(monkeypatch)
    sound.Sound('move.wav').play()
    assert played == []


def test_outside_tests_a_sound_still_plays(monkeypatch):
    """The switch silences tests only: the game itself still has sound."""
    import sound

    monkeypatch.delenv('LGREF_SILENT')
    played = _recording_mixer(monkeypatch)
    sound.Sound('move.wav').play()
    assert len(played) == 1


def test_the_config_sounds_are_silent_in_a_game(monkeypatch):
    """The game's own move and capture sounds, as the game builds them."""
    import pygame

    pygame.init()
    from config import Config

    played = _recording_mixer(monkeypatch)
    config = Config()
    config.move_sound.play()
    config.capture_sound.play()
    assert played == []


def test_window_actions_start_no_program_that_reaches_the_user(monkeypatch):
    """Copy, paste and save, in both windows' clipboard chains, with
    every way of starting a program watched."""
    from lgref import clipboard
    import game

    started = []

    def watch(name):
        def record(*args, **kwargs):
            started.append((name, args))
            raise AssertionError('a test started an outside program: '
                                 '{0} {1}'.format(name, args))
        return record

    monkeypatch.setattr(subprocess, 'run', watch('run'))
    monkeypatch.setattr(subprocess, 'Popen', watch('Popen'))
    monkeypatch.setattr(subprocess, 'call', watch('call'))
    monkeypatch.setattr(subprocess, 'check_output', watch('check_output'))
    monkeypatch.setattr(os, 'system', watch('system'))
    assert clipboard.copy_text('mnk save') is True
    assert clipboard.read_text() == 'mnk save'
    # The window's own route: written on a worker thread (#466).
    pending = clipboard.copy_text_soon('mnk save, soon')
    assert pending.wait(5.0) and pending.ok is True
    assert clipboard.read_text() == 'mnk save, soon'
    assert game._default_copy_to_clipboard('royal save') is True
    assert game._default_read_clipboard() == 'royal save'
    assert started == []


def _python_files(*folders):
    for folder in folders:
        for base, dirs, names in os.walk(os.path.join(ROOT, folder)):
            dirs[:] = [d for d in dirs if not d.startswith('.')
                       and d != '__pycache__']
            for name in names:
                if name.endswith('.py'):
                    yield os.path.join(base, name)


def test_no_test_sets_a_real_audio_or_video_driver():
    """A test may only ever choose the dummy driver."""
    bad = []
    # Matches `environ['SDL_AUDIODRIVER'] = 'x'`, `setdefault('SDL_...', 'x')`
    # and `putenv('SDL_...', 'x')`.
    pattern = re.compile(r"SDL_(AUDIO|VIDEO)DRIVER['\"]\s*(?:\]\s*=|,)\s*"
                         r"['\"]([A-Za-z0-9_]+)['\"]")
    for path in _python_files('tests', 'lgref/tests'):
        if path.endswith('test_tests_never_affect_the_user.py'):
            continue
        with open(path) as handle:
            for number, line in enumerate(handle, 1):
                for match in pattern.finditer(line):
                    if match.group(2) != 'dummy':
                        bad.append('{0}:{1}'.format(path, number))
    assert bad == [], bad


def test_no_test_calls_a_program_that_reaches_the_user():
    """No test starts pbcopy, afplay, say, osascript and the like itself,
    which would bypass every switch above."""
    bad = []
    for path in _python_files('tests', 'lgref/tests'):
        if path.endswith('test_tests_never_affect_the_user.py'):
            continue
        with open(path) as handle:
            text = handle.read()
        for program in REACHES_THE_USER:
            for call in re.finditer(
                    r"(subprocess\.\w+|os\.system|Popen)\(\s*\[?\s*['\"]"
                    + re.escape(program) + r"['\"]", text):
                bad.append('{0}: {1}'.format(path, call.group(0)))
    assert bad == [], bad


def test_only_the_sound_module_plays_audio():
    """Every sound goes through `src/sound.py`, so its switch silences all
    of them. A new direct call to the mixer would bypass it."""
    offenders = []
    for path in _python_files('src', 'lgref', 'tools'):
        if path.endswith(os.path.join('src', 'sound.py')) or '/tests/' in path:
            continue
        with open(path) as handle:
            text = handle.read()
        if re.search(r"mixer\.(Sound|music)\.play|mixer\.music\.load|"
                     r"['\"]afplay['\"]", text):
            offenders.append(path)
    assert offenders == [], offenders


def test_only_the_two_clipboard_chains_reach_the_clipboard():
    """Every clipboard write goes through `lgref/clipboard.py` or
    `src/game.py`, whose layers honour LGREF_PRIVATE_CLIPBOARD."""
    offenders = []
    for path in _python_files('src', 'lgref', 'tools'):
        if (path.endswith(os.path.join('lgref', 'clipboard.py'))
                or path.endswith(os.path.join('src', 'game.py'))
                or '/tests/' in path):
            continue
        with open(path) as handle:
            text = handle.read()
        if re.search(r"['\"](pbcopy|pbpaste|xclip|xsel)['\"]|pyperclip\.|"
                     r"scrap\.put", text):
            offenders.append(path)
    assert offenders == [], offenders


def test_a_run_that_started_pygame_still_stops_on_sigterm():
    """#586: SDL would catch SIGTERM and turn it into a quit event, so the
    memory watchdog could not stop a test session or a race. With the
    session's settings a pygame process must die on SIGTERM (exit 143)."""
    import subprocess
    code = ("import os, signal, time, pygame\n"
            "pygame.init()\n"
            "os.kill(os.getpid(), signal.SIGTERM)\n"
            "time.sleep(2)\n"
            "print('survived')\n")
    run = subprocess.run([sys.executable, '-c', code], env=dict(os.environ),
                         capture_output=True, text=True, timeout=60)
    assert 'survived' not in run.stdout
    assert run.returncode in (-15, 143), (run.returncode, run.stderr)
