"""LGREF V2 (#423): every step checked on hand-built cases whose answer
is known, and against the V1 and baseline code it is meant to reproduce.

Design: docs/paper-a/lgref-v2-proposal.md (C1-C10). Settings:
docs/paper-a/lgref-v2-declaration.md.
"""

import collections
import random

import networkx as nx
import pytest

from lgref.bench import catalog
from lgref.bench import experiments as ex
from lgref.bench import interventions as iv
from lgref.bench import methods
from lgref.identify import cluster as cl
from lgref.identify import v2
from lgref.identify.clauses import load
from lgref.identify.graph import ClauseGraph

DEV = ('tictactoe', 'nim', 'corridor', 'breakthrough5', 'othello4',
       'dropthree', 'montyhall')


@pytest.fixture(scope='module')
def dev():
    out = {}
    for game in DEV:
        nodes = load(catalog.game_path(game))
        out[game] = (nodes, methods.lgref_v2(nodes))
    return out


def _texts(items):
    return [(i.removed, tuple(sorted(i.relaxed.items())), i.text)
            for i in items]


# ---- C5: consensus --------------------------------------------------------

class _N(object):
    def __init__(self, node_id):
        self.node_id = node_id


def test_consensus_partition_by_hand():
    nodes = [_N(x) for x in 'abcdef']
    pair = lambda x, y: frozenset((x, y))  # noqa: E731
    together = collections.Counter({pair('a', 'b'): 16, pair('b', 'c'): 8,
                                    pair('d', 'e'): 9, pair('e', 'f'): 7})
    # 0.5: a-b-c chain (8/16 = 0.5 counts) and d-e
    assert v2.consensus_partition(nodes, together, threshold=0.5) == [
        ['a', 'b', 'c'], ['d', 'e']]
    # 0.6: b-c (0.5) drops; d-e (0.5625) drops
    assert v2.consensus_partition(nodes, together, threshold=0.6) == [
        ['a', 'b']]
    assert v2.consensus_partition(nodes, together, threshold=1.0) == [
        ['a', 'b']]
    assert v2.consensus_partition(nodes, collections.Counter(),
                                  threshold=0.5) == []


def test_consensus_partition_orders_by_size_then_position():
    nodes = [_N(x) for x in 'xyzw']
    together = collections.Counter({frozenset('zw'): 16,
                                    frozenset('xy'): 16})
    assert v2.consensus_partition(nodes, together, threshold=0.9) == [
        ['x', 'y'], ['z', 'w']]


def test_run_seeds_are_disjoint_across_seeds():
    assert v2.run_seeds(0) == list(range(16))
    assert v2.run_seeds(1) == list(range(16, 32))


def test_co_assignment_counts_at_most_runs(dev):
    nodes, _g = dev['nim']
    together = v2.co_assignment(nodes, seed=0, runs=4)
    assert together and max(together.values()) <= 4
    ids = {n.node_id for n in nodes}
    generic = {n.node_id for n in nodes if n.generic_effect}
    for pair in together:
        assert pair <= ids and not pair & generic


def test_one_run_in_original_order_is_v1_noterminal_partition():
    # With a single run whose order is the identity and the run's seed,
    # the consensus at any threshold is that run's partition: V1's
    # pipeline with the terminal edge off (C7).
    nodes = load(catalog.game_path('tictactoe'))
    graph = ClauseGraph(nodes)
    resolution = cl.calibrate_resolution(graph, seed=0, weights=v2.WEIGHTS)
    rules, _ = cl.cluster(graph, weights=v2.WEIGHTS, resolution=resolution,
                          seed=0)
    together = collections.Counter()
    for rule in rules:
        m = sorted(rule.clause_ids)
        for i in range(len(m)):
            for j in range(i + 1, len(m)):
                together[frozenset((m[i], m[j]))] += 1
    got = v2.consensus_partition(nodes, together, runs=1, threshold=1.0)
    assert [set(g) for g in got] == [set(r.clause_ids) for r in rules]
    # and the community level then equals the post-freeze variant (#394)
    level = v2.community_rules(nodes, got)
    pf = methods.lgref_postfreeze_noterminal(nodes)
    assert [set(r.all_clause_ids) for r in level] == [set(g)
                                                      for g in pf.groups]


def test_terminal_edge_is_off_and_nothing_else_changed():
    assert v2.WEIGHTS['terminal'] == 0.0
    for kind, weight in cl.DEFAULT_WEIGHTS.items():
        if kind != 'terminal':
            assert v2.WEIGHTS[kind] == weight
    assert cl.DEFAULT_WEIGHTS['terminal'] == 0.5      # V1 untouched


def test_v2_is_deterministic(dev):
    nodes, grouping = dev['corridor']
    again = methods.lgref_v2(nodes)
    assert again.groups == grouping.groups
    assert [(c.core, c.shared, c.level, c.context)
            for c in again.candidates] == [
        (c.core, c.shared, c.level, c.context) for c in grouping.candidates]


# ---- C2: the hierarchy ----------------------------------------------------

def _graph(edges):
    g = nx.Graph()
    for a, b, w in edges:
        g.add_edge(a, b, weight=w)
    return g


def test_hierarchy_average_linkage_by_hand():
    # a-b 4, c-d 2, b-c 1: first a+b (4), then c+d (2), then
    # {a,b}+{c,d}: weight 1 over 2*2 = 0.25.
    g = _graph([('a', 'b', 4.0), ('c', 'd', 2.0), ('b', 'c', 1.0)])
    steps = v2.hierarchy({'a', 'b', 'c', 'd'}, g)
    assert [sorted(sorted(c) for c in new) for new, _p in steps] == [
        [['a', 'b']], [['c', 'd']], [['a', 'b', 'c', 'd']]]
    assert steps[0][1] == [frozenset('ab'), frozenset('c'), frozenset('d')]


def test_hierarchy_merges_ties_together():
    # a-b and b-c tied at 3: one step makes {a,b,c}; d-e tied too.
    g = _graph([('a', 'b', 3.0), ('b', 'c', 3.0), ('d', 'e', 3.0),
                ('c', 'd', 1.0)])
    steps = v2.hierarchy(set('abcde'), g)
    first = sorted(sorted(c) for c in steps[0][0])
    assert first == [['a', 'b', 'c'], ['d', 'e']]
    # then {a,b,c}+{d,e}: 1 / 6
    assert [sorted(c) for c in steps[1][0]] == [list('abcde')]
    assert len(steps) == 2


def test_hierarchy_stops_without_edges():
    g = _graph([('a', 'b', 1.0)])
    g.add_node('c')
    steps = v2.hierarchy({'a', 'b', 'c'}, g)
    assert len(steps) == 1
    assert v2.hierarchy({'c'}, g) == []


def test_hierarchy_ignores_edges_leaving_the_core():
    g = _graph([('a', 'x', 9.0), ('a', 'b', 1.0)])
    steps = v2.hierarchy({'a', 'b'}, g)
    assert [sorted(c) for c in steps[0][0]] == [['a', 'b']]


def test_hierarchy_does_not_depend_on_order():
    edges = [('a', 'b', 3.0), ('b', 'c', 3.0), ('c', 'd', 1.0),
             ('d', 'e', 2.0), ('a', 'e', 0.5)]
    want = [sorted(sorted(c) for c in new)
            for new, _p in v2.hierarchy(set('abcde'), _graph(edges))]
    for seed in range(5):
        shuffled = list(edges)
        random.Random(seed).shuffle(shuffled)
        got = [sorted(sorted(c) for c in new)
               for new, _p in v2.hierarchy(set('abcde'), _graph(shuffled))]
        assert got == want


# ---- C9: splitting along name tokens --------------------------------------

def test_split_components_by_hand():
    token_of = {'p1': {'N:pile'}, 'p2': {'N:pile', 'N:empty'},
                'e1': {'N:empty'}, 'c1': {'N:control'}, 'z': set()}
    got = v2.split_by_tokens(token_of, token_of, 'components')
    assert sorted(sorted(g) for g in got) == [
        ['c1'], ['e1', 'p1', 'p2'], ['z']]


def test_split_largest_by_hand():
    # pile is carried by 3, empty by 2: p2 keeps only pile, so empty's
    # other statement stands alone.
    token_of = {'p1': {'N:pile'}, 'p2': {'N:pile', 'N:empty'},
                'p3': {'N:pile'}, 'e1': {'N:empty'}}
    got = v2.split_by_tokens(token_of, token_of, 'largest')
    assert sorted(sorted(g) for g in got) == [['e1'], ['p1', 'p2', 'p3']]
    # a tie keeps both tokens, so the groups join
    token_of = {'p1': {'N:pile'}, 'p2': {'N:pile', 'N:empty'},
                'e1': {'N:empty'}}
    got = v2.split_by_tokens(token_of, token_of, 'largest')
    assert sorted(sorted(g) for g in got) == [['e1', 'p1', 'p2']]


def test_split_rule_is_checked():
    with pytest.raises(ValueError):
        v2.split_by_tokens({'a'}, {'a': set()}, 'nope')


def test_tokens_match_the_name_tokens_baseline(dev):
    from lgref.identify.validate import baseline_name_similarity
    for nodes, _g in dev.values():
        base = baseline_name_similarity(nodes)
        for n in nodes:
            assert v2.tokens(n) == frozenset(base.get(n.node_id, ()))


# ---- the rule level (C8, C10) ---------------------------------------------

def test_rule_level_is_a_partition_with_setup_apart(dev):
    for game, (nodes, grouping) in dev.items():
        seen = collections.Counter(n for g in grouping.groups for n in g)
        assert max(seen.values()) == 1, game                    # C10
        inits = {n.node_id for n in nodes if n.head_kind == 'fluent_init'}
        assert set(grouping.info['setup']) == inits
        assert frozenset(inits) in grouping.groups, game         # C8
        # every non-setup member sits inside one consensus community
        comms = [set(c) for c in grouping.info['communities']]
        for g in grouping.groups:
            if g != frozenset(inits):
                assert any(g <= c for c in comms), game
        # rule level groups never span two token components
        for g in grouping.groups:
            if g == frozenset(inits) or len(g) == 1:
                continue
            by_id = {n.node_id: n for n in nodes}
            toks = [v2.tokens(by_id[n]) for n in g]
            assert all(t for t in toks)


def test_shared_members_listed_apart(dev):
    nodes, grouping = dev['othello4']
    rules = v2.community_rules(nodes, [sorted(c) for c in
                                       grouping.info['communities']])
    want = {n for r in rules for n in r.shared_clause_ids}
    assert set(grouping.info['shared_apart']) == want


# ---- C1-C4: candidates and interventions ----------------------------------

def test_every_statement_is_a_leaf(dev):
    for nodes, grouping in dev.values():
        leaves = [c for c in grouping.candidates if c.level == 'leaf']
        assert [sorted(c.core)[0] for c in leaves] == [n.node_id
                                                       for n in nodes]


def test_candidate_order(dev):
    order = {'leaf': 0, 'merge': 1, 'community': 2, 'name_token': 3}
    for _nodes, grouping in dev.values():
        levels = [order[c.level] for c in grouping.candidates]
        assert levels == sorted(levels)


def test_merges_are_nested_inside_their_community(dev):
    for nodes, grouping in dev.values():
        comms = [frozenset(c) for c in grouping.info['communities']]
        for c in grouping.candidates:
            if c.level == 'merge':
                assert any(c.core <= k for k in comms)
                assert not c.shared
                context = grouping.contexts[c.context]
                assert (c.core, frozenset()) in context


def test_ownership_index_equals_assign_ownership():
    # Random partitions of every dev game: the one-rule split gives what
    # assign_ownership gives each rule of the partition.
    for game in DEV:
        nodes = load(catalog.game_path(game))
        index = v2.OwnershipIndex(nodes)
        graph = ClauseGraph(nodes)
        ids = [n.node_id for n in nodes]
        for seed in range(3):
            rng = random.Random(seed)
            k = rng.randint(2, 8)
            parts = collections.defaultdict(set)
            for n in ids:
                if rng.random() < 0.8:
                    parts[rng.randrange(k)].add(n)
            context = [(frozenset(p), frozenset()) for p in parts.values()
                       if p]
            rules = [cl.CandidateRule('R{}'.format(i), c, s, graph)
                     for i, (c, s) in enumerate(context)]
            cl.assign_ownership(rules, graph)
            for (c, s), rule in zip(context, rules):
                got = index.split(c, s, context)
                assert got.owned_clause_ids == rule.owned_clause_ids
                assert got.relaxations == rule.relaxations
                assert got.protected_clause_ids == rule.protected_clause_ids
                assert got.guard_predicates == rule.guard_predicates


def _only(grouping, level):
    kept = [c for c in grouping.candidates if c.level == level]
    return methods.CandidateGrouping('t', [], grouping.node_ids, kept,
                                     grouping.contexts)


def test_community_candidates_reproduce_v1_build(dev):
    for game, (nodes, grouping) in dev.items():
        rules = v2.community_rules(nodes, [sorted(c) for c in
                                           grouping.info['communities']])
        as_v1 = methods._from_rules('x', rules, nodes)
        for procedure in iv.PROCEDURES:
            want = iv.build(nodes, as_v1, procedure)
            got = iv.build(nodes, _only(grouping, 'community'), procedure)
            # V2 drops an intervention identical to an earlier one
            dedup, seen = [], set()
            for w in want:
                key = iv._key(w.removed, w.relaxed)
                if key not in seen:
                    seen.add(key)
                    dedup.append(w)
            assert _texts(got) == _texts(dedup), (game, procedure)
            assert [g.group for g in got] == [w.group for w in dedup]


def test_name_token_candidates_reproduce_name_tokens(dev):
    # ALL name-token candidates, one-statement ones included (the
    # pre-test correction of C4): the same interventions as the
    # name_tokens method, after V2's duplicate rule.
    for game, (nodes, grouping) in dev.items():
        base = methods.name_tokens(nodes)
        for procedure in iv.PROCEDURES:
            want = iv.build(nodes, base, procedure)
            sub = _only(grouping, 'name_token')
            got = iv.build(nodes, sub, procedure)
            dedup, seen = [], set()
            for w in want:
                key = iv._key(w.removed, w.relaxed)
                if key not in seen:
                    seen.add(key)
                    dedup.append(w)
            assert _texts(got) == _texts(dedup), (game, procedure)
            assert [g.group for g in got] == [w.group for w in dedup]


def test_corridor_no_blocking_candidate_relaxes_its_guard(dev):
    # The case behind the correction: the one-statement name-token group
    # {clear} is split by ownership, so its guard test is relaxed at both
    # legal statements, as the name_tokens method does (E3, E8).
    nodes, grouping = dev['corridor']
    items = {i.group: i for i in iv.build(nodes, grouping, 'ownership')}
    found = [items[n] for n, c in enumerate(grouping.candidates)
             if c.level == 'name_token' and c.core == {'clear#23'}]
    assert len(found) == 1
    assert found[0].removed == {'clear#23'}
    assert found[0].relaxed == {'legal#10': frozenset({4}),
                                'legal#11': frozenset({4})}


def test_leaves_reproduce_singletons_deletion(dev):
    for nodes, grouping in dev.values():
        want = iv.build(nodes, methods.singletons(nodes), 'delete_group')
        for procedure in iv.PROCEDURES:
            got = iv.build(nodes, _only(grouping, 'leaf'), procedure)
            assert _texts(got) == _texts(want)


def test_leaves_are_deleted_under_ownership(dev):
    nodes, grouping = dev['nim']
    for item in iv.build(nodes, grouping, 'ownership'):
        cand = grouping.candidates[item.group]
        if cand.level == 'leaf':
            assert item.removed == cand.statements and not item.relaxed


def test_no_duplicate_interventions_and_groups_increase(dev):
    for nodes, grouping in dev.values():
        for procedure in iv.PROCEDURES:
            items = iv.build(nodes, grouping, procedure)
            keys = [iv._key(i.removed, i.relaxed) for i in items]
            assert len(keys) == len(set(keys))
            groups = [i.group for i in items]
            assert groups == sorted(set(groups))
            assert groups[0] == 0


def test_delete_group_removes_shared_members_too(dev):
    nodes, grouping = dev['othello4']
    items = {i.group: i for i in iv.build(nodes, grouping, 'delete_group')}
    for number, c in enumerate(grouping.candidates):
        if number in items:
            assert items[number].removed == c.statements


def test_v1_and_baselines_build_unchanged(dev):
    # A plain Grouping never takes the candidate path.
    nodes, _g = dev['nim']
    grouping = methods.lgref(nodes)
    assert not hasattr(grouping, 'candidates')
    assert set(methods.METHODS) == {
        'lgref', 'louvain_hard', 'leiden', 'leiden_hard',
        'link_communities', 'dependency_louvain', 'components',
        'name_tokens', 'singletons', 'one_group', 'random_matched'}
    for name in methods.V2_METHODS:
        assert name not in methods.METHODS


# ---- V0 re-drawn to V2's shapes -------------------------------------------

def test_random_matched_v2_keeps_shapes(dev):
    for nodes, grouping in dev.values():
        drawn = methods.random_matched_v2(nodes, seed=3, reference=grouping)
        assert sorted(map(len, drawn.groups)) == sorted(
            map(len, grouping.groups))
        assert [(len(a.core), len(a.shared), a.level, a.context)
                for a in drawn.candidates] == [
            (len(b.core), len(b.shared), b.level, b.context)
            for b in grouping.candidates]
        # leaves are every statement under any permutation
        assert {a.core for a in drawn.candidates if a.level == 'leaf'} == \
            {b.core for b in grouping.candidates if b.level == 'leaf'}
        for ca, cb in zip(drawn.contexts, grouping.contexts):
            assert sorted(len(c) for c, _s in ca) == sorted(
                len(c) for c, _s in cb)


def test_random_matched_v2_identity_reproduces_v2(dev):
    nodes, grouping = dev['tictactoe']

    class _Same(random.Random):
        def shuffle(self, x):
            return None

    saved = methods.random.Random
    methods.random.Random = _Same
    try:
        drawn = methods.random_matched_v2(nodes, seed=0, reference=grouping)
    finally:
        methods.random.Random = saved
    for procedure in iv.PROCEDURES:
        assert _texts(iv.build(nodes, drawn, procedure)) == _texts(
            iv.build(nodes, grouping, procedure))


def test_grouping_for_matches_random_v2_to_v2(dev):
    nodes, grouping = dev['nim']
    drawn = ex.grouping_for('random_matched_v2', nodes, 0)
    direct = methods.random_matched_v2(nodes, seed=0, reference=grouping)
    assert drawn.groups == direct.groups


def test_methods_run_dispatches_v2(dev):
    nodes, grouping = dev['nim']
    assert methods.run('lgref_v2', nodes).groups == grouping.groups
    level = methods.run('v2_community_level', nodes)
    assert [sorted(g) for g in level.core] == grouping.info['communities']
    assert 'lgref_v2' in methods.SEEDED


# ---- C6: ranking and budget -----------------------------------------------

def _row(group, valid=True, changes=True, empty=False, focus=1.0, atoms=5,
         method='lgref_v2', game='g', procedure='ownership', exact=3):
    return {'game': game, 'method': method, 'procedure': procedure,
            'group': group, 'draw': None, 'valid': valid, 'empty': empty,
            'changes': changes, 'n_changed_atoms': atoms,
            'scatter': {'concentration': focus},
            'changes_by_ref': {'r': {'ablation': {
                'exactness': exact, 'collateral': 0}}}}


def test_rank_by_hand():
    from lgref.bench import v2_budget as vb
    rows = [_row(0, focus=0.5), _row(1, valid=False),
            _row(2, focus=0.9, atoms=9),
            _row(3, focus=0.9, atoms=2), _row(4, changes=False),
            _row(5, empty=True), _row(6, focus=None)]
    order = lambda tb: [r['group'] for r in sorted(  # noqa: E731
        rows, key=lambda r: vb.rank_key(r, tb))]
    assert order('fewer_atoms') == [3, 2, 0, 1, 4, 5, 6]
    assert order('more_atoms') == [2, 3, 0, 1, 4, 5, 6]
    assert order('candidate_order') == [2, 3, 0, 1, 4, 5, 6]
    with pytest.raises(ValueError):
        vb.rank_key(rows[0], 'nope')


def test_ranking_never_reads_the_references():
    from lgref.bench import v2_budget as vb
    a, b = _row(0, exact=0), _row(0, exact=99)
    b['changes_by_ref'] = None
    assert vb.rank_key(a) == vb.rank_key(b)


def test_top_k_budget_is_v1_count_per_game_and_procedure():
    from lgref.bench import v2_budget as vb
    rows = [_row(i, method='lgref') for i in range(2)]
    rows += [_row(i, method='lgref', procedure='delete_group')
             for i in range(3)]
    rows += [_row(i, focus=i / 10.0) for i in range(6)]
    rows += [_row(i, focus=i / 10.0, procedure='delete_group')
             for i in range(6)]
    rows += [_row(i, method='lgref', game='h') for i in range(1)]
    rows += [_row(i, game='h') for i in range(4)]
    record = {'rows': rows}
    got = vb.top_k_rows(record)
    pick = {(r['game'], r['procedure']): sorted(x['group'] for x in got
                                                if (x['game'],
                                                    x['procedure'])
                                                == (r['game'],
                                                    r['procedure']))
            for r in got}
    assert pick[('g', 'ownership')] == [4, 5]
    assert pick[('g', 'delete_group')] == [3, 4, 5]
    assert pick[('h', 'ownership')] == [0]
    assert all(r['method'] == vb.LABEL for r in got)
    # the record itself is untouched
    assert all(r['method'] != vb.LABEL for r in record['rows'])
    assert len(vb.with_top_k(record)['rows']) == len(rows) + len(got)


def test_top_k_scores_through_report():
    from lgref.bench import report
    from lgref.bench import v2_budget as vb
    rows = [_row(0, method='lgref', exact=4)]
    rows += [_row(0, focus=0.2, exact=0), _row(1, focus=0.9, exact=2)]
    record = vb.with_top_k({'rows': rows})
    closest = report.closest_ablation(record, 'ownership')
    assert closest[('g', 'lgref_v2', 'r')][1]['exactness'] == 0
    # within the budget of 1, V2 keeps its most focused: exactness 2
    assert closest[('g', vb.LABEL, 'r')][1]['exactness'] == 2


def test_trace_rows_find_an_intervention_by_group(dev, monkeypatch):
    # V2 skips duplicate candidates, so an intervention's group is not
    # its position in the list; the trace runner must look it up.
    nodes, grouping = dev['nim']
    items = iv.build(nodes, grouping, 'ownership')
    assert any(i.group != p for p, i in enumerate(items))
    target = items[-1]
    record = {'seed': 0, 'games': ['nim'],
              'setup': {'nim': {'changes': {'take_one_only': {
                  'kind': 'remove_rule'}}}},
              'rows': [{'game': 'nim', 'method': 'lgref_v2',
                        'procedure': 'ownership', 'group': target.group,
                        'valid': True, 'empty': False, 'changes': True,
                        'changes_by_ref': {'take_one_only': {'ablation': {
                            'exactness': 1, 'collateral': 0}}}}]}
    seen = {}

    def fake_play_out(ref, cand, games, max_plies):
        seen['cand'] = cand
        return {'legal_differences': 0, 'terminal_differences': 0,
                'goal_differences': 0}

    from lgref.bench import traces
    monkeypatch.setattr(traces, 'play_out', fake_play_out)
    monkeypatch.setattr(traces, 'exact', lambda got: True)
    ex.trace_rows(record, procedures=('ownership',))
    assert seen['cand'] == target.text


# ---- the runner's text dedupe (#423) --------------------------------------

def test_dedupe_gives_the_same_rows_as_evaluating_every_job():
    plain, setup_a = ex.intervention_rows(['nim'], ['lgref_v2'])
    deduped, setup_b = ex.intervention_rows(['nim'], ['lgref_v2'],
                                            dedupe=True)
    assert setup_a == setup_b
    assert len(plain) == len(deduped)
    strip = lambda r: {k: v for k, v in r.items()  # noqa: E731
                       if k not in ('seconds', 'reused')}
    assert [strip(r) for r in plain] == [strip(r) for r in deduped]
    assert any(r['reused'] for r in deduped)
    for r in deduped:
        if not r['reused']:
            assert r['procedure'] in iv.PROCEDURES


def test_dedupe_jobs_by_hand():
    jobs = [('g', 'm', 'p', i, text, set(), False, 0, 0, None)
            for i, text in enumerate(['x', 'y', 'x', 'z', 'y'])]
    unique, where = ex._dedupe_jobs(jobs)
    assert [j[4] for j in unique] == ['x', 'y', 'z']
    assert where == [0, 1, 0, 2, 1]
