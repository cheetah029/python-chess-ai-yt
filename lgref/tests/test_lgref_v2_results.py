"""The declared V2-against-V1 comparison (#423) on hand-built records
whose answer is known."""

from lgref.bench import v2_results as vr


def _row(method, change_exact, procedure='ownership', group=0):
    """One valid intervention; change_exact maps change -> (exactness,
    legal, terminal, goal)."""
    by_ref = {}
    for change, (ex, legal, term, goal) in change_exact.items():
        by_ref[change] = {'ablation': {
            'exactness': ex, 'collateral': 0, 'shortfall': ex,
            'exactness_by_kind': {'legal': legal, 'terminal': term,
                                  'goal': goal, 'next': 0},
            'rules_broken': []}}
    return {'game': 'g', 'method': method, 'procedure': procedure,
            'group': group, 'draw': None, 'valid': True, 'empty': False,
            'changes': True, 'scatter': {'concentration': 1.0},
            'n_changed_atoms': 1, 'changes_by_ref': by_ref}


def _record(rows):
    return {'games': ['g'], 'rows': rows,
            'setup': {'g': {'changes': {c: {'kind': 'remove'}
                                        for c in ('r1', 'r2', 'r3')}}}}


def test_outcome_rules():
    assert vr.outcome(0, 1) == 1 and vr.outcome(2, 1) == -1
    assert vr.outcome(3, 3) == 0
    assert vr.outcome(5, None) == 1 and vr.outcome(None, 5) == -1
    assert vr.outcome(None, None) == 0


def test_claim_holds_by_hand():
    rows = [_row('lgref', {'r1': (4, 4, 0, 0), 'r2': (2, 2, 0, 0),
                           'r3': (1, 1, 0, 0)}),
            _row('lgref_v2', {'r1': (0, 0, 0, 0), 'r2': (2, 2, 0, 0),
                              'r3': (3, 1, 1, 1)})]
    holds, cells = vr.verdict(_record(rows))
    assert cells['exact'] == (1, 1, 1)
    assert not holds                      # 1 win, 1 loss: not more wins


def test_claim_fails_on_a_kind_with_more_losses():
    rows = [_row('lgref', {'r1': (4, 0, 2, 2), 'r2': (2, 0, 1, 1),
                           'r3': (5, 5, 0, 0)}),
            _row('lgref_v2', {'r1': (3, 0, 3, 0), 'r2': (1, 0, 1, 0),
                              'r3': (1, 1, 0, 0)})]
    holds, cells = vr.verdict(_record(rows))
    assert cells['exact'] == (3, 0, 0)
    assert cells['terminal'] == (0, 2, 1)
    assert cells['terminal'][2] > cells['terminal'][0]
    assert not holds


def test_claim_holds_when_all_conditions_do():
    rows = [_row('lgref', {'r1': (4, 2, 1, 1), 'r2': (2, 2, 0, 0),
                           'r3': (1, 1, 0, 0)}),
            _row('lgref_v2', {'r1': (0, 0, 0, 0), 'r2': (2, 2, 0, 0),
                              'r3': (1, 1, 0, 0)})]
    holds, cells = vr.verdict(_record(rows))
    assert holds and cells['exact'] == (1, 2, 0)


def test_missing_ablation_loses():
    rows = [_row('lgref', {'r1': (4, 4, 0, 0)}),
            _row('lgref_v2', {'r2': (0, 0, 0, 0)})]
    record = _record(rows)
    assert vr.wins_ties_losses(record, 'lgref_v2', 'ownership',
                               'exact') == (1, 1, 1)


# ---- results-v2.md is what the generator writes ------------------------

def test_results_doc_blocks_are_generated():
    import os
    import re
    path = os.path.join(os.path.dirname(__file__), '..', '..', 'docs',
                        'paper-a', 'results-v2.md')
    with open(path) as handle:
        text = handle.read()
    for name, build in vr.BLOCKS.items():
        got = re.search(r'<!-- {0}:begin -->\n(.*?)<!-- {0}:end -->'.format(
            name), text, flags=re.S).group(1)
        assert got == build() + '\n', name


def test_results_doc_numbers_in_prose():
    import os
    path = os.path.join(os.path.dirname(__file__), '..', '..', 'docs',
                        'paper-a', 'results-v2.md')
    with open(path) as handle:
        text = handle.read()
    test = vr.combined('test')
    holds, cells = vr.verdict(test)
    assert holds and cells['exact'] == (20, 0, 0)
    assert 'all 20 test rules' in text
    top = vr.verdict(test, vr.vb.LABEL)[1]
    assert top['exact'][0] == 20 and top['legal'][2] == 5
    assert 'loses 5 legal-move comparisons' in text
    from lgref.bench import catalog, v2_review
    _c, dev = v2_review.tally('v2_v1', catalog.FROZEN_DEV)
    _c, tst = v2_review.tally('v2_v1', list(catalog.TEST_BEFORE_588))
    assert (dev[2], tst[2]) == (4, 11)
    assert '4 of 7 development games and 11 of 15' in text
    v1 = vr.values(test, 'lgref', 'ownership', 'exact')
    assert sum(1 for x in v1.values() if x is not None) == 17
    assert 'V1 for 17 of 20' in text


def test_results_doc_null_prose():
    import os
    from lgref.bench import version_tables as vt
    path = os.path.join(os.path.dirname(__file__), '..', '..', 'docs',
                        'paper-a', 'results-v2.md')
    with open(path) as handle:
        text = handle.read()
    data = vt.load(split='test')
    null = vt.rule_values(data, 'random_matched_v2', 'ownership', 'exact')
    mean = sum(sum(1 for v in d.values() if v == 0) for d in null) / 30.0
    assert len(null) == 30
    assert '{:.2f} against 13'.format(mean) in text
    assert '(13.03 against 13)' in text


def test_results_doc_grouping_numbers_match_the_tables():
    import os
    import re
    root = os.path.join(os.path.dirname(__file__), '..', '..', 'docs',
                        'paper-a')
    with open(os.path.join(root, 'grouping-version-tables.md')) as h:
        tables = h.read()
    with open(os.path.join(root, 'results-v2.md')) as h:
        text = h.read()
    # V2.1 represents V2 since #456; V2.0's lines on the grouping
    # metrics (11, 12) are labelled V2.0 and keep their values
    # (since #485 in the appendix "Superseded versions", one section per
    # metric; Metrics 11 and 12 are the grouping metrics)
    found = []
    for metric in (11, 12):
        section = re.search(r'^### Metric {}:.*? · superseded$(.*?)^#'.format(
            metric), tables, re.MULTILINE | re.DOTALL).group(1)
        found += re.findall(r'^- V2.0 − V0 \(V2 shapes\), test: the same, '
                            r'against the pooled draws: (\S+)', section,
                            re.MULTILINE)
    assert found == ['+0.249', '+0.136']
    assert 'consistency +0.249, BCubed\n+0.136' in text
