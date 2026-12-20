"""Hand-built cases for the #613 candidate measures (tools/i613/touching.py)."""
import sys
sys.path[:0] = ['.', 'src', 'tools/i613']
import touching as t

R = {1, 2, 3}                      # the rule's statements


def c(touched, exact, coll=0, group=0, ej=None):
    row = {'touched': touched, 'group': group}
    return (row, {'exactness': exact, 'collateral': coll}, {'edit_jaccard': ej})


def test_touching_ignores_removals_that_miss_the_rule():
    cands = [c([9], 5), c([1, 9], 40)]
    assert t.v_closest(cands, R) == (5, False)        # D(b) picks the harmless one
    assert t.v_touching(cands, R) == 40               # touching-only picks the real one
    assert t.v_touching([c([9], 5)], R) is None       # no match


def test_touching_cov_prefers_coverage_then_exactness():
    cands = [c([1], 10), c([1, 2, 3], 30), c([1, 2, 3], 20)]
    assert t.v_touching_cov(cands, R) == (-1.0, 20)


def test_jaccard_and_edit_jaccard():
    cands = [c([1, 2], 9, ej=0.25), c([1, 2, 3, 4], 9, ej=0.5), c([7], 1, ej=None)]
    assert t.v_jaccard(cands, R) == -0.75             # {1,2,3,4} vs R: 3/4
    assert t.v_edit_jaccard(cands, R) == -0.5
    assert t.v_jaccard([c([7], 1)], R) is None


def test_compare_no_match_rules():
    assert t.compare(None, None) == 0
    assert t.compare(None, 3) == -1 and t.compare(3, None) == 1
    assert t.compare(2, 3) == 1 and t.compare(-0.5, -0.75) == -1
