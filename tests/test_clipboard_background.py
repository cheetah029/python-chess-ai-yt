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


# ---- reads on the worker, and the case study's chain (#470) -------------

def test_a_read_queued_after_copies_reads_the_last_copy(monkeypatch):
    gate = threading.Event()

    def slow(text):
        gate.wait(5.0)
        clipboard._PRIVATE_BUFFER[0] = text
        return True

    monkeypatch.setattr(clipboard, '_via_pyperclip_copy', slow)
    for i in range(3):
        clipboard.copy_text_soon('save {0}'.format(i))
    reading = clipboard.read_text_soon()
    assert not reading.done()
    gate.set()
    assert reading.wait(10.0)
    assert reading.result == 'save 2' and reading.ok is True


def test_a_read_of_an_empty_clipboard_is_none():
    clipboard._PRIVATE_BUFFER[0] = None
    reading = clipboard.read_text_soon()
    assert reading.wait(5.0)
    assert reading.result is None and reading.ok is False


def test_flush_on_the_worker_does_not_wait_for_itself():
    """A job on the worker that reads the clipboard calls `flush` (the
    case study's read chain does): it must not wait for its own job."""
    started = time.perf_counter()
    pending = clipboard.copy_text_soon(
        'x', write=lambda text: clipboard.flush(timeout=3.0))
    assert pending.wait(5.0)
    assert pending.ok is True
    assert time.perf_counter() - started < 2.0


def test_the_case_study_chain_leaves_scrap_to_the_display_thread(
        monkeypatch):
    """pygame.scrap belongs to the display's thread: the case study's
    chain skips it on the worker, and the window tries it when the
    result lands."""
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
    import game as game_module
    from game import Game

    scrapped = []
    monkeypatch.setattr(game_module, '_copy_via_pyperclip',
                        lambda text: False)
    monkeypatch.setattr(game_module, '_copy_via_cli_tool',
                        lambda text: False)
    monkeypatch.setattr(
        game_module, '_copy_via_pygame_scrap',
        lambda text: scrapped.append(threading.current_thread().name)
        or True)
    game = Game()
    pending = game.copy_to_clipboard_action()
    assert pending.wait(5.0) and pending.ok is False
    assert scrapped == []
    assert game.land_clipboard() == ('save', True)
    assert scrapped == [threading.main_thread().name]
