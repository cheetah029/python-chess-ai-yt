"""Copy and paste text, without depending on either game.

WHY NOT IMPORT THE ONE IN `src/game.py`. There is a working clipboard
chain there, and reusing it would make the general m,n,k player import
the case study's engine module -- which is exactly the dependency the
generality audit exists to prevent. The chain is forty lines; the
dependency would be permanent.

THE CHAIN, in order, because each layer fails in a different
environment:

  1. `pyperclip`, when it happens to be installed;
  2. the PLATFORM'S OWN CLI TOOL -- `pbcopy`/`pbpaste` on macOS,
     `xclip` or `xsel` on X11, `clip` on Windows. This layer is the one
     that actually works most of the time and it was missing from the
     first version of the chain in `src/game.py`, which is why a
     reviewer saw "Copy failed (clipboard unavailable)" on a Mac that
     has `/usr/bin/pbcopy`;
  3. `pygame.scrap`, which is flaky on macOS and needs a real display.

Every layer is separately callable so a test can fail one and check
that the next is tried.

NEITHER WINDOW WAITS FOR THE CLIPBOARD (#466, #470). The first two
layers start a process and wait for it, which froze a window for up to
a second under load. Both windows -- the m,n,k player and the case
study's (`src/game.py`, with its own chain) -- hand every copy AND
every read to the one ordered worker below (`copy_text_soon`,
`read_text_soon`) and apply the result on a later frame. A read queued
after a copy runs after it, so a paste right after a copy reads that
copy. `pygame.scrap` stays on the display's thread.
"""

import os
import subprocess
import sys
import threading as _threading

#: platform -> ordered [(binary, argv)] for writing the clipboard.
COPY_COMMANDS = {
    'darwin': [('pbcopy', ['pbcopy'])],
    'linux': [('xclip', ['xclip', '-selection', 'clipboard']),
              ('xsel', ['xsel', '--clipboard', '--input'])],
    'linux2': [('xclip', ['xclip', '-selection', 'clipboard']),
               ('xsel', ['xsel', '--clipboard', '--input'])],
    'win32': [('clip', ['clip'])],
}

#: platform -> ordered [(binary, argv)] for reading it.
READ_COMMANDS = {
    'darwin': [('pbpaste', ['pbpaste'])],
    'linux': [('xclip', ['xclip', '-selection', 'clipboard', '-o']),
              ('xsel', ['xsel', '--clipboard', '--output'])],
    'linux2': [('xclip', ['xclip', '-selection', 'clipboard', '-o']),
               ('xsel', ['xsel', '--clipboard', '--output'])],
    'win32': [('powershell',
               ['powershell', '-NoProfile', '-Command', 'Get-Clipboard'])],
}


def _via_pyperclip_copy(text):
    import pyperclip

    pyperclip.copy(text)
    return True


def _via_pyperclip_read():
    import pyperclip

    return pyperclip.paste()


def _via_cli_copy(text, platform=None):
    for _name, argv in COPY_COMMANDS.get(platform or sys.platform, ()):
        try:
            process = subprocess.Popen(argv, stdin=subprocess.PIPE)
            process.communicate(text.encode('utf-8'))
            if process.returncode == 0:
                return True
        except (OSError, ValueError):
            continue
    return False


def _via_cli_read(platform=None):
    for _name, argv in READ_COMMANDS.get(platform or sys.platform, ()):
        try:
            process = subprocess.Popen(argv, stdout=subprocess.PIPE)
            out, _err = process.communicate()
            if process.returncode == 0:
                return out.decode('utf-8', 'replace')
        except (OSError, ValueError):
            continue
    return None


# ---- a private clipboard for test runs (#420) ---------------------------
#
# TESTS MUST NEVER WRITE THE USER'S CLIPBOARD. The suites press the
# window's Copy button, and every layer above reaches the real system
# clipboard -- so each test run replaced whatever the user had copied
# with a game save, and the user noticed saves "copying themselves".
# With LGREF_PRIVATE_CLIPBOARD=1 (set by both test conftests) every
# system-touching layer uses this process's own buffer instead. Nothing
# else changes: the chain, its order and its fall-through are the same.

def _private_clipboard():
    return os.environ.get('LGREF_PRIVATE_CLIPBOARD') == '1'


_PRIVATE_BUFFER = [None]


def _private_copy(layer):
    def copy(text, *args, **kwargs):
        if _private_clipboard():
            _PRIVATE_BUFFER[0] = text
            return True
        return layer(text, *args, **kwargs)
    copy.__name__ = getattr(layer, '__name__', 'copy')
    copy.__doc__ = getattr(layer, '__doc__', None)
    return copy


def _private_read(layer):
    def read(*args, **kwargs):
        if _private_clipboard():
            return _PRIVATE_BUFFER[0]
        return layer(*args, **kwargs)
    read.__name__ = getattr(layer, '__name__', 'read')
    read.__doc__ = getattr(layer, '__doc__', None)
    return read


_via_pyperclip_copy = _private_copy(_via_pyperclip_copy)
_via_cli_copy = _private_copy(_via_cli_copy)
_via_pyperclip_read = _private_read(_via_pyperclip_read)
_via_cli_read = _private_read(_via_cli_read)


def copy_text(text):
    """True if the text reached the clipboard by any route."""
    for attempt in (lambda: _via_pyperclip_copy(text),
                    lambda: _via_cli_copy(text)):
        try:
            if attempt():
                return True
        except Exception:
            continue
    if _private_clipboard():
        return False
    try:
        import pygame

        pygame.scrap.init()
        pygame.scrap.put(pygame.SCRAP_TEXT, text.encode('utf-8'))
        return True
    except Exception:
        return False


def read_text():
    """The clipboard's text, or None if no route worked.

    Waits for copies still being written (`copy_text_soon`) first, so a
    paste right after a copy reads what was copied."""
    flush()
    got = read_system()
    if got is not None:
        return got
    return read_via_scrap()


# ---- copying without making the window wait (#466) ---------------------
#
# THE WINDOW LAGGED ON COPY, AND ONLY THE CLIPBOARD WAS SLOW. Building an
# m,n,k save costs about 0.1 ms of CPU. The system layers start a
# PROCESS -- `pbcopy` on a Mac -- and wait for it to exit: fork and exec
# of a large Python process, the tool's own start-up, its exchange with
# the pasteboard server. Every recorded failure of the window-lag test
# (0.165 to 0.97 s against a 0.15 s budget, all on 2026-11-26/27, all
# before the test clipboard went private in #420) was that wait, grown
# by other jobs competing for the CPU and memory. Since #420 the test
# never reaches it, so the test passed while the real window could still
# stall.
#
# So the system write happens on ONE background worker, in the order
# copies were made -- and since #470 the reads too (`pbpaste` is a
# process as well), on the same queue, so a read follows the copies made
# before it, and the window is told how it went when it asks
# (`Pending.done()`). The private test clipboard goes through the same
# worker, so the tests exercise the path the window uses.

_QUEUE = []
_QUEUE_LOCK = _threading.Condition()
_WORKER = [None]


class Pending(object):
    """One clipboard job -- a copy or a read -- on the worker."""

    def __init__(self, text, job):
        #: The text being copied (None for a read).
        self.text = text
        #: What the job returned: True/False for a copy, the clipboard's
        #: text (or None) for a read.
        self.result = None
        #: Whether it worked: the copy was written, or the read found
        #: text.
        self.ok = None
        self._job = job
        self._done = _threading.Event()

    def done(self):
        """True once the job has finished, or has failed."""
        return self._done.is_set()

    def wait(self, timeout=None):
        """Wait for it; True if it finished in time."""
        return self._done.wait(timeout)


def copy_system(text):
    """The layers that may start a process -- pyperclip, then the
    platform's CLI tool -- without the pygame.scrap fallback, which
    needs the display's own thread. True if one worked."""
    for attempt in (lambda: _via_pyperclip_copy(text),
                    lambda: _via_cli_copy(text)):
        try:
            if attempt():
                return True
        except Exception:
            continue
    return False


def copy_via_scrap(text):
    """The last layer, for the thread that owns the display: no process
    is started. True if it worked. Never used for a test run."""
    if _private_clipboard():
        return False
    try:
        import pygame

        pygame.scrap.init()
        pygame.scrap.put(pygame.SCRAP_TEXT, text.encode('utf-8'))
        return True
    except Exception:
        return False


def _work():
    while True:
        with _QUEUE_LOCK:
            while not _QUEUE:
                _QUEUE_LOCK.wait()
            pending = _QUEUE[0]
        try:
            result = pending._job()
        except Exception:
            result = None
        pending.result = result
        pending.ok = bool(result)
        with _QUEUE_LOCK:
            _QUEUE.pop(0)
            pending._done.set()
            _QUEUE_LOCK.notify_all()


def _start(pending):
    with _QUEUE_LOCK:
        if _WORKER[0] is None or not _WORKER[0].is_alive():
            worker = _threading.Thread(target=_work,
                                       name='clipboard-writer')
            worker.daemon = True
            worker.start()
            _WORKER[0] = worker
        _QUEUE.append(pending)
        _QUEUE_LOCK.notify_all()
    return pending


def copy_text_soon(text, write=None):
    """Start copying `text` and return at once with a `Pending`.

    The caller polls `done()` and reads `ok`; when `ok` is False it may
    try `copy_via_scrap` on the display's thread. Copies are written in
    the order they were made, so the last one wins. `write` replaces
    `copy_system` (the Royal Chess window passes its own chain)."""
    write = write or copy_system
    return _start(Pending(text, lambda: write(text)))


def read_system():
    """The layers that may start a process -- pyperclip, then the
    platform's CLI tool -- without the pygame.scrap fallback. The text,
    or None."""
    for attempt in (_via_pyperclip_read, _via_cli_read):
        try:
            got = attempt()
            if got is not None:
                return got
        except Exception:
            continue
    return None


def read_via_scrap():
    """The last read layer, for the thread that owns the display. Never
    used for a test run."""
    if _private_clipboard():
        return None
    try:
        import pygame

        pygame.scrap.init()
        raw = pygame.scrap.get(pygame.SCRAP_TEXT)
        if raw:
            return raw.decode('utf-8', 'replace').rstrip('\x00')
    except Exception:
        pass
    return None


def read_text_soon(read=None):
    """Start reading the clipboard and return at once with a `Pending`
    whose `result` is the text, or None (#470). `pbpaste` is a process
    too, and the window must not wait for it either.

    THE READ JOINS THE SAME QUEUE AS THE COPIES, so it runs after every
    copy started before it: a paste right after a copy reads that copy,
    without anyone waiting. `read` replaces `read_system`."""
    return _start(Pending(None, read or read_system))


def on_worker():
    """True on the clipboard worker's own thread."""
    return _threading.current_thread() is _WORKER[0]


def flush(timeout=5.0):
    """Wait until every copy started so far has been written. True if
    they all were within `timeout`. For a paste, and for a window that
    is closing (the worker is a daemon and would die with it)."""
    import time

    if on_worker():
        # A job on the worker runs after every job queued before it, so
        # there is nothing to wait for -- and waiting for the queue to
        # empty would wait for this very job.
        return True
    deadline = time.time() + timeout
    with _QUEUE_LOCK:
        while _QUEUE:
            left = deadline - time.time()
            if left <= 0:
                return False
            _QUEUE_LOCK.wait(left)
    return True
