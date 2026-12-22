"""The touching removal check (#615) on hand-built records with known answers."""

from lgref.bench import removal_touching as rt
from lgref.bench import v22_display as vd

STATEMENTS = {'r1': {1, 2}, 'r2': {3, 4}, 'r3': {5, 6, 7}}
SETUP = {'g': {'changes': {'c1': {'rule': 'r1'}, 'c2': {'rule': 'r2'}, 'c3': {'rule': 'r3'}}}}


def _row(method, group, touched, by_ref, valid=True, empty=False):
    return {'game': 'g', 'method': method, 'procedure': 'ownership', 'group': group, 'valid': valid,
            'empty': empty, 'changes': True, 'touched': touched,
            'changes_by_ref': {cid: {'ablation': {'exactness': ex, 'collateral': co}, 'edit_jaccard': ej}
                               for cid, (ex, co, ej) in by_ref.items()}}


def _rec(rows):
    return {'rows': rows, 'setup': SETUP}


ALL_HARMLESS = {'c1': (12, 2, 0.0), 'c2': (22, 2, 0.0), 'c3': (32, 2, 0.0)}


def test_a_harmless_group_wins_db_but_not_touching():
    rows = [_row('A', 0, [9], ALL_HARMLESS),                             # touches no rule, small collateral
            _row('B', 0, [1], {'c1': (30, 25, 0.2), 'c2': (40, 20, 0.0), 'c3': (50, 20, 0.0)})]
    rec = _rec(rows)
    db = rt.score(rec, 'A', 'B', 'g', 'db', STATEMENTS)
    assert (db['wins'], db['ties'], db['losses']) == (3, 0, 0)
    t = rt.score(rec, 'A', 'B', 'g', 'touching', STATEMENTS)
    assert (t['wins'], t['ties'], t['losses'], t['none']) == (0, 2, 1, 2)    # B matches r1; r2, r3 no match


def test_db_equals_v22_display_d_b():
    rows = [_row('A', 0, [1], {'c1': (5, 1, 0.5), 'c2': (40, 20, 0.0)}), _row('A', 1, [9], ALL_HARMLESS),
            _row('B', 0, [3], {'c1': (8, 3, 0.0), 'c2': (1, 0, 0.9), 'c3': (31, 1, 0.0)})]
    rec = _rec(rows)
    db = rt.score(rec, 'A', 'B', 'g', 'db', STATEMENTS)
    ref = vd.d_b(rec, 'A', 'B', 'ownership')
    assert (db['wins'], db['ties'], db['losses']) == (ref['wins'], ref['ties'], ref['losses'])


def test_two_matches_compare_by_exactness_invalid_and_empty_ignored():
    rows = [_row('A', 0, [1], {'c1': (5, 1, 0.0)}), _row('A', 1, [1, 2], {'c1': (0, 0, 1.0)}, valid=False),
            _row('B', 0, [2], {'c1': (7, 2, 0.0)}), _row('B', 1, [1], {'c1': (0, 0, 0.0)}, empty=True)]
    t = rt.score(_rec(rows), 'A', 'B', 'g', 'touching', STATEMENTS)
    assert t['rules']['r1'] == 1


def test_touching_cov_prefers_coverage():
    rows = [_row('A', 0, [5], {'c3': (1, 0, 0.0)}), _row('B', 0, [5, 6, 7, 8], {'c3': (9, 5, 0.0)})]
    t = rt.score(_rec(rows), 'A', 'B', 'g', 'touching_cov', STATEMENTS)
    assert t['rules']['r3'] == -1                                       # B covers all of r3
    assert rt.score(_rec(rows), 'A', 'B', 'g', 'touching', STATEMENTS)['rules']['r3'] == 1


def test_jaccard_and_edit_jaccard():
    rows = [_row('A', 0, [5, 6], {'c3': (9, 0, 0.3)}), _row('B', 0, [5, 6, 7, 8], {'c3': (9, 0, 0.6)})]
    rec = _rec(rows)
    assert rt.score(rec, 'A', 'B', 'g', 'jaccard', STATEMENTS)['rules']['r3'] == -1    # 2/3 vs 3/4
    assert rt.score(rec, 'A', 'B', 'g', 'edit_jaccard', STATEMENTS)['rules']['r3'] == -1


def test_compare_rules():
    assert rt.compare(None, None) == 0
    assert rt.compare(None, 5) == -1 and rt.compare(5, None) == 1
    assert rt.compare(2, 3) == 1 and rt.compare(3, 3) == 0


def test_the_older_d_b_documents_end_with_the_dated_note():
    # #615: the four older result documents with D(b) margins carry the
    # same dated note, and two of them get it from their generators.
    import os
    from lgref.bench import removal_touching as rt
    root = os.path.join(os.path.dirname(__file__), '..', '..', 'docs',
                        'paper-a')
    for name in ('results-v22.md', 'results-displayed-removals.md',
                 'results-v23-amendment10.md',
                 'results-v23-alias-variants.md'):
        with open(os.path.join(root, name)) as handle:
            assert handle.read().endswith(rt.DB_NOTE), name
    assert rt.DB_NOTE.count('\n## Note') == 1


# ---- working_first (#638) ---------------------------------------------------

SIZED = {'g': {'changes': {'c1': {'rule': 'r1', 'n_atoms': 10}, 'c2': {'rule': 'r2', 'n_atoms': 10},
                           'c3': {'rule': 'r3', 'n_atoms': None}}}}


def _wf(rows, sizes=None, setup=SIZED):
    return rt.score({'rows': rows, 'setup': setup}, 'A', 'B', 'g', 'working_first', STATEMENTS, sizes=sizes)


def test_working_first_prefers_a_working_match_within_a_version():
    # A's working match (6) is used although its non-working one (2) is closer; B's working match is 5.
    rows = [_row('A', 0, [1], {'c1': (6, 1, 0.0)}), _row('A', 1, [1, 2], {'c1': (2, 0, 0.0)}, valid=False),
            _row('B', 0, [2], {'c1': (5, 1, 0.0)})]
    assert _wf(rows)['rules']['r1'] == -1


def test_working_first_falls_back_to_the_closest_non_working_match():
    # Neither side leaves a working game on r1, so their non-working matches compete by closeness.
    rows = [_row('A', 0, [1], {'c1': (3, 0, 0.0)}, valid=False), _row('A', 1, [2], {'c1': (8, 0, 0.0)}, valid=False),
            _row('B', 0, [2], {'c1': (4, 0, 0.0)}, valid=False)]
    assert _wf(rows)['rules']['r1'] == 1


def test_working_first_the_closer_match_wins_even_against_a_working_one():
    # The user's rule: matches compare by closeness only, so A's non-working 2 beats B's working 7.
    rows = [_row('A', 0, [1], {'c1': (2, 0, 0.0)}, valid=False), _row('B', 0, [1], {'c1': (7, 0, 0.0)})]
    assert _wf(rows)['rules']['r1'] == 1


def test_working_first_ignores_removals_no_better_than_removing_nothing():
    # Exactness 10 equals |reference change| 10, so it is no match; 9 is.
    rows = [_row('A', 0, [1], {'c1': (10, 0, 0.0)}), _row('B', 0, [1], {'c1': (9, 5, 0.0)}, valid=False)]
    r = _wf(rows)
    assert r['rules']['r1'] == -1
    r = _wf([_row('A', 0, [1], {'c1': (10, 0, 0.0)}), _row('A', 1, [1], {'c1': (12, 0, 0.0)}, valid=False)])
    assert r['rules']['r1'] == 0 and r['none'] == 3                     # A has no match at all on r1
    # nor do a removal that touches none of the rule, an empty one, or a rule whose reference does not load
    rows = [_row('A', 0, [9], {'c1': (1, 0, 0.0)}), _row('A', 1, [1], {'c1': (1, 0, 0.0)}, empty=True),
            _row('A', 2, [5], {'c3': (1, 0, 0.0)})]
    r = _wf(rows)
    assert (r['wins'], r['ties'], r['losses'], r['none']) == (0, 3, 0, 3)


def test_working_first_takes_sizes_for_older_records_and_refuses_missing_ones():
    old_setup = {'g': {'changes': {'c1': {'rule': 'r1'}}}}
    rows = [_row('A', 0, [1], {'c1': (4, 0, 0.0)}), _row('B', 0, [1], {'c1': (6, 0, 0.0)})]
    assert _wf(rows, sizes={'c1': 10}, setup=old_setup)['rules']['r1'] == 1
    assert _wf(rows, sizes={'c1': 5}, setup=old_setup)['rules']['r1'] == 1        # 6 is no longer a match
    import pytest
    with pytest.raises(KeyError):
        _wf(rows, setup=old_setup)
