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
