"""The clipboard is written on a worker, so a window never waits for it
(#466). Runs on the private test clipboard (#420); the system layer is
replaced where a test needs it slow or failing."""

import gc
import os
import sys
import threading
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from lgref import clipboard  # noqa: E402


def test_the_session_clipboard_is_private():
    assert os.environ.get('LGREF_PRIVATE_CLIPBOARD') == '1'


def test_a_copy_lands_on_the_private_clipboard():
    pending = clipboard.copy_text_soon('save one')
    assert pending.wait(5.0)
    assert pending.ok is True and pending.done()
    assert clipboard.read_text() == 'save one'


def test_copies_land_in_order_and_the_last_one_wins(monkeypatch):
    landed = []
    gate = threading.Event()

    def slow(text):
        gate.wait(5.0)
        landed.append(text)
        return True

    monkeypatch.setattr(clipboard, '_via_pyperclip_copy', slow)
    gc.collect()        # the suite's heap, not this code's cost
    started = time.perf_counter()
    pendings = [clipboard.copy_text_soon('save {0}'.format(i))
                for i in range(5)]
    # Starting five copies did not wait for any of them.
    assert time.perf_counter() - started < 0.15
    assert not any(p.done() for p in pendings)
    gate.set()
    assert clipboard.flush(timeout=10.0)
    assert landed == ['save {0}'.format(i) for i in range(5)]
    assert all(p.done() and p.ok for p in pendings)


def test_a_paste_waits_for_the_copy_before_it(monkeypatch):
    """Copy then paste must read the copy, however slow the write."""
    def slow(text):
        time.sleep(0.3)
        clipboard._PRIVATE_BUFFER[0] = text
        return True

    monkeypatch.setattr(clipboard, '_via_pyperclip_copy', slow)
    clipboard.copy_text_soon('the newest save')
    assert clipboard.read_text() == 'the newest save'


def test_a_failed_copy_says_so(monkeypatch):
    def broken(text):
        raise OSError('no clipboard tool')

    monkeypatch.setattr(clipboard, '_via_pyperclip_copy', broken)
    monkeypatch.setattr(clipboard, '_via_cli_copy', lambda text: False)
    pending = clipboard.copy_text_soon('lost')
    assert pending.wait(5.0)
    assert pending.ok is False
    # The display-thread fallback is never used for a test run.
    assert clipboard.copy_via_scrap('lost') is False


def test_flush_gives_up_after_its_timeout(monkeypatch):
    gate = threading.Event()
    monkeypatch.setattr(clipboard, '_via_pyperclip_copy',
                        lambda text: gate.wait(5.0) or True)
    clipboard.copy_text_soon('stuck for a while')
    assert clipboard.flush(timeout=0.05) is False
    gate.set()
    assert clipboard.flush(timeout=10.0) is True


def test_one_worker_serves_every_copy():
    for i in range(3):
        assert clipboard.copy_text_soon(str(i)).wait(5.0)
    workers = [t for t in threading.enumerate()
               if t.name == 'clipboard-writer']
    assert len(workers) == 1 and workers[0].daemon
