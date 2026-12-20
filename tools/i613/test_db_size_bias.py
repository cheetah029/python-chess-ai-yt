"""#613 (c): D(b) on hand-built records. When a version's closest valid removal for a rule touches none of the
rule's statements, its value is the rule's whole shortfall plus that removal's collateral. The shortfall is the same
for both versions, so the comparison reduces to 'which version owns the least harmful group' -- and it flips every
such rule at once."""

import sys
sys.path[:0] = ['.', 'src']

from lgref.bench import v22_display as vd


def _row(method, group, by_ref, valid=True):
    return {'game': 'g', 'method': method, 'procedure': 'ownership', 'group': group, 'valid': valid, 'empty': False,
            'changes': True, 'touched': [], 'changes_by_ref': {
                cid: {'ablation': {'exactness': ex, 'collateral': co}} for cid, (ex, co) in by_ref.items()}}


SETUP = {'g': {'changes': {'c1': {'rule': 'r1'}, 'c2': {'rule': 'r2'}, 'c3': {'rule': 'r3'}}}}
SHORT = {'c1': 10, 'c2': 20, 'c3': 30}          # each rule's own change (shortfall if untouched)


def _harmless(method, group, collateral):
    """A removal touching no rule: exactness = shortfall + collateral on every rule."""
    return _row(method, group, {c: (s + collateral, collateral) for c, s in SHORT.items()})


def test_one_small_harmless_group_wins_every_unmatched_rule():
    rows = [_harmless('A', 0, 1), _harmless('A', 1, 9),        # A owns a group that changes little
            _harmless('B', 0, 3), _harmless('B', 1, 9)]        # B's least harmful group changes more
    d = vd.d_b({'rows': rows, 'setup': SETUP}, 'A', 'B', 'ownership')
    assert (d['wins'], d['ties'], d['losses']) == (3, 0, 0)     # all three rules, at once


def test_merging_away_the_small_group_flips_all_of_them():
    # A merged: its small group is joined to another, so its least harmful removal now has collateral 5
    rows = [_harmless('A', 0, 5), _harmless('B', 0, 3), _harmless('B', 1, 9)]
    d = vd.d_b({'rows': rows, 'setup': SETUP}, 'A', 'B', 'ownership')
    assert (d['wins'], d['ties'], d['losses']) == (0, 0, 3)


def test_a_real_match_is_decided_per_rule():
    rows = [_harmless('A', 0, 5), _row('A', 1, {'c1': (0, 0), 'c2': (40, 20), 'c3': (50, 20)}),
            _harmless('B', 0, 3)]
    d = vd.d_b({'rows': rows, 'setup': SETUP}, 'A', 'B', 'ownership')
    assert (d['wins'], d['ties'], d['losses']) == (1, 0, 2)     # A matches r1 exactly; loses r2, r3 on collateral


def test_control_equal_to_the_opponent_makes_losses_impossible():
    rows = [_harmless('A', 0, 5), _harmless('random_matched', 0, 3)]
    rec = {'rows': rows, 'setup': SETUP}
    plain = vd.d_b(rec, 'A', 'random_matched', 'ownership')
    ctl = vd.d_b(rec, 'A', 'random_matched', 'ownership', control=rec)
    assert plain['losses'] == 3 and ctl['losses'] == 0 and ctl['ties'] == 3
