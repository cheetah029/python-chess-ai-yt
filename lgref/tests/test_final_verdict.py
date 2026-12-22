"""Hand-built cases with known answers for the official verdict scorer (lgref.bench.final_verdict)."""

from lgref.bench import final_verdict as sf


def test_classify_cell_needs_separated_seed_ranges():
    assert sf.classify_cell([0.9, 0.95], [0.8, 0.85]) == 'better'
    assert sf.classify_cell([0.7, 0.75], [0.8, 0.85]) == 'worse'
    assert sf.classify_cell([0.8, 0.9], [0.85, 0.95]) == 'noise'
    assert sf.classify_cell([0.8], [0.8]) == 'noise'            # equal is noise, not a loss


def test_pair_check_known_answer():
    labels = {1: {'a'}, 2: {'a'}, 3: {'b'}, 4: {'b'}, 5: {'a', 'b'}}
    ours = {1: 0, 2: 0, 3: 1, 4: 1, 5: 1}        # pairs 12 r, 34 r, 35 r, 45 r
    theirs = {1: 0, 2: 1, 3: 0, 4: 1, 5: 1}      # pairs 13 w, 24 w, 25 r, 45 r
    r = sf.pair_check(ours, theirs, labels)
    assert (r['right'], r['wrong']) == (4, 0)
    assert (r['their_right'], r['their_wrong']) == (2, 2)
    assert r['new_wrong'] == 0 and r['lost_right'] == 1        # 25 lost
    assert r['gained_right'] == 3 and r['removed_wrong'] == 2


def test_pair_check_ignores_unlabelled_statements():
    labels = {1: {'a'}, 2: {'b'}}
    r = sf.pair_check({1: 0, 2: 0, 9: 0}, {1: 0, 2: 1, 9: 1}, labels)
    assert (r['right'], r['wrong'], r['new_wrong']) == (0, 1, 1)


def test_pair_check_counts_every_pair_of_overlapping_groups():
    # #632: V0 and V1 groups overlap. Statement 3 is in both groups of theirs, so theirs co-groups 13, 23 and
    # 34, 35, 45. The map form keeps 3 only in its last group and loses 13 and 23.
    labels = {1: {'a'}, 2: {'a'}, 3: {'a', 'b'}, 4: {'b'}, 5: {'b'}}
    ours = [[1, 2, 3], [4, 5]]                  # 12 r, 13 r, 23 r, 45 r
    theirs = [[1, 2, 3], [3, 4, 5]]             # 12 r, 13 r, 23 r, 34 r, 35 r, 45 r
    r = sf.pair_check(ours, theirs, labels)
    assert (r['right'], r['wrong']) == (4, 0)
    assert (r['their_right'], r['their_wrong']) == (6, 0)
    assert r['lost_right'] == 2 and r['new_wrong'] == 0     # 34 and 35 lost
    assert r['gained_right'] == 0 and r['removed_wrong'] == 0
    last = sf.pair_check({1: 0, 2: 0, 3: 0, 4: 1, 5: 1}, {1: 0, 2: 0, 3: 1, 4: 1, 5: 1}, labels)
    assert (last['their_right'], last['their_wrong']) == (4, 0)     # the old count: 12, 34, 35, 45


def test_pair_check_counts_a_pair_in_two_groups_once():
    labels = {1: {'a'}, 2: {'b'}}
    r = sf.pair_check([[1, 2], [1, 2]], [[1], [2]], labels)
    assert (r['right'], r['wrong'], r['new_wrong'], r['their_wrong']) == (0, 1, 1, 0)


def test_pair_check_groups_and_map_agree_on_a_partition():
    labels = {1: {'a'}, 2: {'a'}, 3: {'b'}, 4: {'b'}, 5: {'a', 'b'}}
    ours_map, theirs_map = {1: 0, 2: 0, 3: 1, 4: 1, 5: 1}, {1: 0, 2: 1, 3: 0, 4: 1, 5: 1}
    as_groups = lambda m: [[i for i in m if m[i] == k] for k in sorted(set(m.values()))]
    assert sf.pair_check(as_groups(ours_map), as_groups(theirs_map), labels) == \
        sf.pair_check(ours_map, theirs_map, labels)
    # unlabelled statements are ignored in both forms
    assert sf.pair_check([[1, 2, 9]], [[1], [2, 9]], {1: {'a'}, 2: {'b'}})['wrong'] == 1


def test_score_game_uses_the_groups_and_keeps_the_old_count():
    import inspect
    src = inspect.getsource(sf.score_game)
    assert "pair_check(groups[A], groups[m], labels)" in src
    assert "res['pairs_last_group']" in src


def test_singletons_excludes_the_setup_group():
    setup = frozenset({'init#1'})
    assert sf.singletons([{'init#1'}, {'a#2'}, {'b#3', 'c#4'}], setup) == 1
    assert sf.singletons([{'init#1'}, {'a#2'}]) == 2


def _row(group, cid, exact, coll, valid=True, empty=False, changes=True):
    return {'group': group, 'valid': valid, 'empty': empty, 'changes': changes,
            'changes_by_ref': {cid: {'ablation': {'exactness': exact, 'collateral': coll}}}}


def test_closest_scopes_and_validity():
    rows = [_row(0, 'r', 10, 5), _row(3, 'r', 2, 1), _row(1, 'r', 1, 0, valid=False),
            _row(2, 'r', 0, 0, empty=True), _row(0, 's', 7, 7), _row(1, 's', 7, 3)]
    assert sf.closest(rows, 3, 'pool') == {'r': (10, 5), 's': (7, 3)}
    assert sf.closest(rows, 3, 'pool+groups') == {'r': (2, 1), 's': (7, 3)}


def test_compare_closest_missing_is_worse():
    ours = {'a': (0, 0), 'b': (5, 1), 'c': (3, 0)}
    theirs = {'a': (1, 0), 'b': (5, 9), 'd': (0, 0)}
    # a win, b tie (exactness only), c win (they have none), d loss (we have none)
    assert sf.compare_closest(ours, theirs) == (2, 1, 1)


def test_verdict_rules():
    assert sf.verdict({'x': (0, 0), 'y': (2, 0)})[0] == 'strictly better'
    assert sf.verdict({'x': (0, 0)})[0] == 'equal'
    v, losses, wins = sf.verdict({'x': (3, 0), 'y': (0, 1)})
    assert v == 'loses' and losses == {'y': 1} and wins == {'x': 3}


def test_tables_render_a_minimal_score():
    names = ['V2.2', 'C3F']
    part = {'verdict': 'equal', 'losses': {}, 'wins': {}}
    rem = {m: (0, 1, 0, 0) for m in ('working_first', 'touching', 'touching_cov', 'jaccard', 'edit_jaccard', 'db')}
    egc = {k: (0, 1, 0, 0) for k in ('K1 working_first', 'K1 touching', 'K2 touching', 'K1 touching_cov', 'K1 db')}
    s = {'g': {
        'verdict': {n: dict(part) for n in names}, 'removal': {n: dict(rem) for n in names},
        'egc': {'scores': {n: dict(egc) for n in names}},
        'invariance': {n: {'better': 0, 'noise': 17, 'worse': 0, 'worse_cells': {}} for n in names},
        'pairs': {n: {'right': 3, 'wrong': 1, 'new_wrong': 0, 'lost_right': 0, 'their_right': 3,
                      'their_wrong': 1} for n in names},
        'singletons': {n: 0 for n in ['V2.3'] + names}, 'validity': {n: (1, 2) for n in ['V2.3'] + names}}}
    text = sf.tables(s, names)
    assert '| g | equal | equal |' in text
    assert '| **total** | 0/1/0 (0) | 0/1/0 (0) |' in text
    assert '| g | 3/1 | 0/0 (3/1) | 0/0 (3/1) |' in text


def test_pair_net_known_answers():
    base = {'right': 5, 'wrong': 3}
    assert sf.pair_net(dict(base, their_right=4, their_wrong=3)) == (1, 0)
    assert sf.pair_net(dict(base, their_right=6, their_wrong=3)) == (0, 1)
    assert sf.pair_net(dict(base, their_right=4, their_wrong=2)) == (0, 0)        # mixed: neither
    assert sf.pair_net(dict(base, their_right=5, their_wrong=3)) == (0, 0)        # identical


def test_the_verdict_has_three_parts_and_reports_the_rest_beside_it():
    # #638: removal (working_first), invariance and one-statement groups decide; pairs and Experiment 1 do
    # not. The verdict before #638 is kept as verdict_615.
    import inspect
    src = inspect.getsource(sf.score_game)
    tail = src[src.index("res['verdict'] = {}"):]
    decided = tail[:tail.index('v, losses, wins = verdict(parts)')]
    assert "parts['removal (working_first)']" in decided
    assert "parts['invariance']" in decided and "parts['singletons']" in decided
    assert "parts['pairs']" not in decided and 'Experiment 1' not in decided
    assert sf.NET_PAIR_VERSIONS == ('V0', 'V1', 'V2.0')
    assert "'verdict_615'" in tail
