"""The memory guard (#419): hand-built cases whose answer is known."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))

import memguard  # noqa: E402

VM_STAT = """Mach Virtual Memory Statistics: (page size of 16384 bytes)
Pages free:                               65536.
Pages active:                            100000.
Pages inactive:                           65536.
Pages speculative:                            0.
"""

PS = """  101 1  2048000 01:00:00 /usr/bin/python3 -m pytest -q lgref/tests
  102 1   512000    05:00 /usr/bin/python3 -u tools/train_royal_chess.py 71
  103 1  3000000 02:00:00 /usr/bin/python3 /repo/src/main.py
  104 1    10000    00:10 /usr/bin/python3 -c print(1)
  105 1  9000000 03:00:00 /Applications/Claude.app/Contents/MacOS/Claude
  106 1   600000 1-00:00:00 /usr/bin/python3 -u race_trace.py . 36 out
  107 106 700000   20:00 /usr/bin/python3 /tmp/worker.py
  108 106 400000   20:00 /usr/bin/python3 /tmp/worker.py
"""


def test_available_memory_counts_free_inactive_and_speculative():
    # (65536 + 65536) pages x 16 KiB = 2 GiB.
    assert memguard.available_gb(VM_STAT) == 2.0


def test_swap_is_read_in_megabytes_or_gigabytes():
    assert memguard.swap_used_gb(
        'vm.swapusage: total = 3072.00M  used = 1536.00M  free = 1M') == 1.5
    assert memguard.swap_used_gb('used = 9.50G') == 9.5
    assert memguard.swap_used_gb('nothing') == 0.0


def test_elapsed_time_parses_every_ps_form():
    assert memguard._seconds('00:10') == 10
    assert memguard._seconds('05:00') == 300
    assert memguard._seconds('01:00:00') == 3600
    assert memguard._seconds('1-00:00:00') == 86400


def test_heavy_jobs_are_research_python_only_newest_first():
    jobs = memguard.heavy_jobs(memguard.processes(PS), me=-1)
    pids = [job[0] for job in jobs]
    # pytest (marker, 2000 MB), training (marker), the race (marker).
    # The game window (main.py) and Claude are protected, and the tiny
    # one-off python is not heavy.
    assert pids == [102, 101, 106]
    # The race's two workers are part of the race, not two more jobs,
    # and their memory is counted with it.
    race = [job for job in jobs if job[0] == 106][0]
    assert abs(race[1] - (600000 + 700000 + 400000) / 1024.0) < 1e-6


def test_may_start_refuses_at_the_job_limit_and_on_low_memory():
    three = [(1, 500, 1, 'x')] * 3
    assert memguard.may_start(20.0, three, max_jobs=3)[0] is False
    assert memguard.may_start(20.0, three[:2], max_jobs=3) == (True, '')
    ok, why = memguard.may_start(4.0, [], max_jobs=3, min_free_gb=6.0)
    assert not ok and '4.0 GB' in why


def test_must_stop_on_low_memory_or_growing_swap():
    assert memguard.must_stop(10.0, 0.0) == ''
    assert 'available' in memguard.must_stop(1.5, 0.0)
    assert 'swap grew' in memguard.must_stop(10.0, 1.5)
    assert memguard.must_stop(10.0, 1.0) == ''      # at the limit: fine


def test_a_high_but_steady_swap_level_is_not_pressure():
    # #580: 8.8 GB of swap left over from earlier, 13 GB free, nothing
    # growing. The old rule stopped every job here; the new one does not.
    samples = [(t, 8.8) for t in range(0, 601, 30)]
    growth = memguard.swap_growth(samples, 600, 600)
    assert growth == 0.0
    assert memguard.must_stop(13.0, growth) == ''


def test_swap_growth_is_measured_within_the_window_only():
    samples = [(0, 2.0), (300, 2.5), (700, 3.2), (900, 3.4)]
    # at t=900 the window [300, 900] holds 2.5, 3.2, 3.4 -> grew 0.9
    assert abs(memguard.swap_growth(samples, 900, 600) - 0.9) < 1e-9
    # a rise of 1.2 GB inside the window trips it
    samples.append((1000, 4.5))
    growth = memguard.swap_growth(samples, 1000, 600)
    assert abs(growth - 1.3) < 1e-9
    assert 'swap grew' in memguard.must_stop(13.0, growth)
    assert memguard.swap_growth([], 0, 600) == 0.0


def test_after_a_stop_growth_is_measured_afresh():
    # #580: a 1.7 GB spike tripped the rule; without a reset it kept
    # stopping every job started in the next ten minutes.
    samples = [(0, 8.0), (300, 9.7)]
    assert 'swap grew' in memguard.must_stop(
        13.0, memguard.swap_growth(samples, 300, 600))
    samples = memguard.after_stop(samples, 300)
    samples.append((330, 9.7))
    assert memguard.must_stop(
        13.0, memguard.swap_growth(samples, 330, 600)) == ''
    samples.append((360, 10.9))            # it keeps growing: stop again
    assert 'swap grew' in memguard.must_stop(
        13.0, memguard.swap_growth(samples, 360, 600))
