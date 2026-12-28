"""V2.3 gives the same groups however a game is written (#648, #653).

The development games never reach some order-dependent steps, so these small games aim at them:
lgref/tests/order_free_games/*.gdl (each file says which step), and random small games
(tools/plan/v23audit/order_free_check.py). Each is regrouped after shuffling statements, the
conditions of a rule, or-branches and the arguments of distinct, and after renaming variables and
names. The full run is the tool; this is its fast part. The method is `methods.lgref_v23`.
"""
import os
import random
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, 'tools', 'plan', 'v23audit'))
import invariance_property as ip  # noqa: E402
import order_free_check as ofc  # noqa: E402

HAND = ofc.hand_built()
NAMES = ('same_shape_conditions', 'alias_chain', 'two_bridges_one_relation', 'one_bridge_two_relations',
         'or_branches', 'distinct_arguments', 'mirror_roles', 'stub_chain_by_name', 'shared_names',
         'helper_two_subjects', 'helper_three_subjects', 'helper_four_subjects',
         'frame_cases_one_action')


def test_the_hand_built_games_are_all_there():
    assert set(HAND) == set(NAMES)
    assert all(len(f) >= 10 for f in HAND.values())


@pytest.mark.parametrize('kind', ofc.KINDS)
@pytest.mark.parametrize('game', NAMES)
def test_hand_built_game_is_grouped_the_same_however_written(game, kind):
    rows = ofc.check(game, HAND[game], kinds=(kind,), trials=4, method='lgref_v23')
    assert [(r['trial'], r['changed']) for r in rows if r['changed']] == []


@pytest.mark.parametrize('seed', range(12))
def test_random_game_is_grouped_the_same_however_written(seed):
    rows = ofc.check('random_%d' % seed, ofc.random_game(seed), kinds=('conjuncts', 'names', 'everything'),
                     trials=2, method='lgref_v23')
    assert [(r['kind'], r['trial'], r['changed']) for r in rows if r['changed']] == []


@pytest.mark.parametrize('game', ('stub_chain_by_name', 'two_bridges_one_relation', 'alias_chain'))
def test_no_pick_hides_behind_the_standard_form(game, monkeypatch):
    """The standard form gives every writing the same first caller, base or rule, so a step that takes
    the first of several equals passes the tests above and is still arbitrary. With the game read as
    written instead, such a step shows (tools/plan/v23audit/hidden_picks.py)."""
    from lgref.identify import v23_order
    monkeypatch.setattr(v23_order, 'standard_form', lambda forms: (list(forms), list(range(len(forms)))))
    rows = ofc.check(game, HAND[game], kinds=('order', 'conjuncts'), trials=4, method='lgref_v23')
    assert [(r['kind'], r['trial'], r['changed']) for r in rows if r['changed']] == []


def test_cases_of_one_action_are_not_a_family():
    """Found by blind review on Royal Chess, not by any development check: with the action blanked, the frame
    cases of jump_capture became equal up to variable names and were split off as families (8cf9d2d)."""
    import family_check
    forms = HAND['frame_cases_one_action']
    at = {k: [i for i, f in enumerate(forms) if f[0] == '<=' and f[1][0] == 'next' and f[1][1][0] == k]
          for k in ('cell', 'count')}
    found, _twins, _sizes, _n = family_check.read(forms, final=True)
    assert [m for m, _a in found] == [at['count']] and len(found[0][1]) == 2
    jump = [i for i in at['cell'] if forms[i][2][2][0] == 'jump']
    groups = ip.partition(forms, list(range(len(forms))), 'lgref_v23')
    assert len(jump) == 6 and any(set(jump) <= g for g in groups)


def test_v23_calls_no_rule_outside_its_scope():
    """Every order-free rule is switched by the scope, so a step called outside it silently takes 12k's rule
    (the standard form's labels did, up to 5e2a425)."""
    import scope_check
    for name in ('alias_chain', 'stub_chain_by_name'):
        assert scope_check.outside(HAND[name]) - scope_check.EXPECTED == set()


def _reading(action, reads):
    """A stand-in for one reading of a statement: just what _union_features merges."""
    import types
    sets = {k: set() for k in ('body_predicates', 'fluents_read', 'fluents_written', 'actions_read', 'knowledge_read',
                               'piece_types', 'action_subjects', 'negated_goals')}
    return types.SimpleNamespace(**dict(sets, fluents_read={reads}, action_type=action, generic_effect=reads == 'z',
                                        terminal_dependency=False))


@pytest.mark.parametrize('scope_on', (False, True))
def test_readings_of_one_statement_keep_all_their_features(scope_on):
    """Every reading's features are merged, inside and outside the amendment. No development original has a
    statement with two readings, so only this test sees a merge that drops one (67022c9 did)."""
    import contextlib
    from lgref.identify import v23, v23_order
    for actions in (('go', 'go', None), ('go', 'sit', 'go'), (None, 'go', 'go')):
        node, *others = [_reading(a, r) for a, r in zip(actions, 'xyz')]
        with v23_order.scope() if scope_on else contextlib.nullcontext():
            v23._union_features(node, others)
        assert node.fluents_read == {'x', 'y', 'z'} and node.generic_effect, actions
        several = len(set(actions) - {None}) > 1
        assert node.action_type == (None if scope_on and several else 'go'), actions


# ---- the games and transforms do what they claim ----------------------------------------------

def test_alias_chain_really_depends_on_order_without_a_standard_form():
    """The 12k search takes the first base it meets, so two statement orders give two alias maps."""
    from lgref.identify import clauses
    rules = [f for f in HAND['alias_chain'] if f[0] == '<=' and f[1][0] in ('b0', 'w', 'a', 'c', 'v')]
    maps = {tuple(sorted(clauses.detect_predicate_aliases(p).items())) for p in (rules, rules[::-1])}
    assert len(maps) == 2


def test_every_game_here_is_valid_gdl():
    """Until 2026-12-27 two hand-built games and 129 of the first 200 random ones were not (#663)."""
    from lgref.bench import gdl_valid
    games = dict(HAND, **{'random_%d' % s: ofc.random_game(s) for s in range(200)})
    assert {name: gdl_valid.faults(forms) for name, forms in games.items() if gdl_valid.faults(forms)} == {}


def test_random_games_repeat_and_differ():
    assert ofc.random_game(3) == ofc.random_game(3)
    assert len({repr(ofc.random_game(s)) for s in range(20)}) == 20


def test_names_transform_draws_a_new_order_each_trial():
    forms = HAND['stub_chain_by_name']
    alpha = next(i for i, f in enumerate(forms) if f[0] == '<=' and f[1][0] == 'alpha')
    new = [ip.t_names(forms, random.Random(s))[0] for s in range(12)]
    assert len({repr(f) for f in new}) == 12
    # `alpha(..) :- beta(..)`: the caller sorts first in some trials and last in others
    assert {f[alpha][1][0] < f[alpha][2][0] for f in new} == {True, False}
    assert all(f[alpha][0] == '<=' and len(f[alpha]) == 3 for f in new)


def test_branch_and_distinct_transforms_change_only_what_they_name():
    f = [('<=', ('p', '?x'), ('or', ('q', '?x'), ('and', ('r', '?x'), ('s', '?x'))), ('distinct', '?x', 'a'))]
    seen = {repr(ip.t_branches(f, random.Random(s))[0]) for s in range(30)}
    assert len(seen) == 4                                          # 2 orders of or x 2 of and
    both = {repr(ip.t_distinct(f, random.Random(s))[0]) for s in range(30)}
    assert len(both) == 2 and all("('or', ('q', '?x')" in x for x in both)


def test_check_reports_a_method_that_reads_the_order():
    """12k reads the writing order: the check must see it on the game of same-shape conditions."""
    rows = ofc.check('same_shape_conditions', HAND['same_shape_conditions'], kinds=('conjuncts',), trials=4,
                     method='lgref_v23_c3f12k')
    assert any(r['changed'] for r in rows)
