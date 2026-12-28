"""Hand-built cases for tools/plan/v23run/sheet_robustness.py."""
import importlib.util
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('sheet_robustness', os.path.join(
    HERE, '..', '..', 'tools', 'plan', 'v23run', 'sheet_robustness.py'))
sr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sr)
A, B = frozenset('a'), frozenset('b')


def test_noise_moves_the_declared_number_of_statements_to_a_different_rule():
    labels = {i: (A if i < 10 else B) for i in range(20)}
    for share, moved in ((0.05, 1), (0.10, 2), (0.20, 4)):
        out = sr.noisy(labels, share, random.Random(1))
        assert set(out) == set(labels)
        assert sum(out[i] != labels[i] for i in labels) == moved
    assert labels[0] == A


def test_noise_moves_at_least_one_statement_and_leaves_a_one_rule_sheet():
    assert sum(v != {0: A, 1: B}[k] for k, v in sr.noisy({0: A, 1: B}, 0.05, random.Random(0)).items()) == 1
    assert sr.noisy({0: A, 1: A}, 0.2, random.Random(0)) == {0: A, 1: A}


def test_pair_margin_counts_right_minus_wrong_of_the_differing_pairs():
    labels = {0: A, 1: A, 2: B, 3: B}
    ours, theirs = sr.pair_sets([[0, 1], [2, 3, 9]], labels), sr.pair_sets([[0, 1, 2]], labels)
    assert ours == {(0, 1), (2, 3)} and theirs == {(0, 1), (0, 2), (1, 2)}
    assert sr.pair_margin(ours - theirs, theirs - ours, labels) == 1 - (-2)


def test_outcomes_depend_on_the_sheet():
    row = lambda touched: {'touched': touched, 'valid': True, 'empty': False, 'changes': True}
    ours = {'r': [(row([1]), {'exactness': 2}, {}, 'c')]}
    theirs = {'r': [(row([2]), {'exactness': 5}, {}, 'c')]}
    assert sr.outcomes(ours, theirs, {'r': {1, 2}}, {'c': 9}, ['r']) == {'r': 1}
    assert sr.outcomes(ours, theirs, {'r': {2}}, {'c': 9}, ['r']) == {'r': -1}
    assert sr.outcomes(ours, theirs, {}, {'c': 9}, ['r']) == {'r': 0}


def test_leave_out_and_summary():
    got = sr.leave_out({'g': [1, -1, 1], 'h': [1]})
    assert got == {'rule_out': [1, 3], 'game_out': [1, 1]}
    s = sr.summary(3, [-1, 0, 2, 4])
    assert (s['margin'], s['low'], s['high'], s['keeps_sign']) == (3, -1, 4, 0.5)
    assert sr.summary(0, [0, 0, 1, -1])['keeps_sign'] == 0.5


def test_a_rule_left_out_takes_its_statements_along():
    both = A | B
    assert sr.without_rule({0: A, 1: B, 2: both}, 'a') == {1: B, 2: B}


def test_the_declared_reading():
    part = {'margin': 4, 'noise 0.1': {'keeps_sign': 0.95}, 'rule_out': [1, 5], 'game_out': [2, 6]}
    assert sr.holds(part) is True
    assert sr.holds(dict(part, **{'noise 0.1': {'keeps_sign': 0.94}})) is False
    assert sr.holds(dict(part, rule_out=[0, 5])) is False and sr.holds(dict(part, game_out=[-1, 6])) is False
    less = {'margin': -4, 'noise 0.1': {'keeps_sign': 1.0}, 'rule_out': [-5, -1], 'game_out': None}
    assert sr.holds(less) is True
    assert sr.holds(dict(part, margin=0)) is None
