"""tools/gdl_mutation.py picks the right statements to mutate (#450, #539)."""
import collections
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
sys.path.insert(0, os.path.join(HERE, '..', 'src'))

import gdl_mutation as g  # noqa: E402


def test_every_kind_has_targets():
    kinds = collections.Counter(kind for _n, kind, _t in g.targets())
    assert set(kinds) == {'transition', 'step10', 'step11'}
    assert kinds['step11'] >= 100


def test_step11_targets_are_new_in_step_11():
    texts = [t for _n, kind, t in g.targets() if kind == 'step11']
    assert any(t.startswith('tiny_position_in(') for t in texts)
    assert any(t.startswith('distance_count_after(') for t in texts)
    assert not any(t.startswith('state_id(') for t in texts)     # step 10
    assert not any(t.startswith('after(') for t in texts)        # transition


def test_each_target_is_listed_once():
    numbers = [n for n, _k, _t in g.targets()]
    assert len(numbers) == len(set(numbers))


def test_the_plans_name_real_scenarios():
    os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
    os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
    from ggp.lockstep_scenarios import scenarios
    table = scenarios()
    for name, _seed, _cap in g.PLAN + g.TINY_PLAN + g.full_plan():
        assert name in table, name


def _alive(pid):
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    import subprocess
    state = subprocess.run(['ps', '-o', 'stat=', '-p', str(pid)],
                           capture_output=True, text=True).stdout.strip()
    return bool(state) and not state.startswith('Z')


def _spawn_parent(tmp_path, child_code):
    """A parent process that starts one child and prints its PID."""
    import subprocess
    parent = (
        "import subprocess, sys, time\n"
        "c = subprocess.Popen([sys.executable, '-c', %r])\n"
        "print(c.pid, flush=True)\n"
        "time.sleep(60)\n") % child_code
    proc = subprocess.Popen([sys.executable, '-c', parent],
                            stdout=subprocess.PIPE, text=True)
    child = int(proc.stdout.readline())
    return proc, child


def test_a_worker_exits_when_its_driver_is_killed(tmp_path):
    """#555: workers of a stopped driver ran for six days at 100% CPU."""
    import signal
    import time
    tools = os.path.join(HERE, '..', 'tools')
    code = ("import sys, time; sys.path.insert(0, %r); "
            "import gdl_mutation as g; g._exit_with_parent(0.1); "
            "time.sleep(60)") % tools
    proc, child = _spawn_parent(tmp_path, code)
    time.sleep(1.0)
    assert _alive(child)
    proc.send_signal(signal.SIGKILL)
    proc.wait()
    deadline = time.time() + 10
    while _alive(child) and time.time() < deadline:
        time.sleep(0.1)
    alive = _alive(child)
    if alive:
        os.kill(child, signal.SIGKILL)
    assert not alive


def test_without_the_watch_a_child_outlives_its_parent(tmp_path):
    """The control: the same setup without the watch leaves an orphan,
    so the test above fails if `_exit_with_parent` stops working."""
    import signal
    import time
    proc, child = _spawn_parent(tmp_path, "import time; time.sleep(60)")
    time.sleep(0.5)
    proc.send_signal(signal.SIGKILL)
    proc.wait()
    time.sleep(1.0)
    alive = _alive(child)
    os.kill(child, signal.SIGKILL)
    assert alive


def test_a_stopped_driver_kills_its_workers():
    """SIGTERM to the driver runs the cleanup that kills its workers."""
    import inspect
    source = inspect.getsource(g.run)
    assert 'signal.SIGTERM' in source and 'finally' in source
    assert '.kill()' in source.rsplit('finally:', 1)[1]
