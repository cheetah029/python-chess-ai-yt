"""V2.3's final amendment (#653): order-free grouping, `lgref_v23_c3f12l` (lgref.identify.v23_order).

- hand-built cases for every piece, each with a mutation check (the piece switched off makes the
  case fail);
- the method's groupings pinned on the 18 development originals (equal to the screen's
  combo_local2_both monkeypatch, docs/paper-a/runs/sweep_3c/extra/);
- the older methods' groupings pinned, so the amendment changes no other version;
- a fast invariance property subset: reordering statements, reordering conjuncts, renaming
  variables and renaming relations and constants never changes a statement's group-mates.
"""
import collections
import hashlib
import itertools
import json
import os
import random


import pytest

from lgref.identify import clauses, v2, v23_order

HERE = os.path.dirname(__file__)
PINS = json.load(open(os.path.join(HERE, 'pins', 'v23_order_pins.json')))
DEV = sorted(PINS['lgref_v23_c3f12l'])


def _nodes(forms):
    return clauses.normalize(forms)


# ---- the scope ----------------------------------------------------------------------------------

def test_scope_is_off_by_default_and_restored():
    assert not v23_order.active()
    with v23_order.scope():
        assert v23_order.active()
        with v23_order.scope():
            assert v23_order.active()
        assert v23_order.active()
    assert not v23_order.active()


def test_scope_closes_on_error():
    with pytest.raises(RuntimeError):
        with v23_order.scope():
            raise RuntimeError('x')
    assert not v23_order.active()


# ---- piece 1: content labels ---------------------------------------------------------------------

SUCC = [('succ', '1', '2'), ('succ', '2', '3'), ('succ', '3', '4'),
        ('<=', ('two', '?a', '?b'), ('succ', '?a', '?m'), ('succ', '?m', '?b'))]


def _label_multiset(forms):
    return sorted(v23_order.slot_labels(_nodes(forms)).values())


def test_labels_ignore_statement_order():
    assert _label_multiset(SUCC) == _label_multiset(list(reversed(SUCC)))


def test_labels_ignore_conjunct_order():
    swapped = SUCC[:3] + [('<=', ('two', '?a', '?b'), ('succ', '?m', '?b'), ('succ', '?a', '?m'))]
    assert _label_multiset(SUCC) == _label_multiset(swapped)


def test_labels_ignore_names():
    renamed = [('nx', 'q', 'r'), ('nx', 'r', 's'), ('nx', 's', 't'),
               ('<=', ('pair', '?u', '?v'), ('nx', '?u', '?w'), ('nx', '?w', '?v'))]
    assert _label_multiset(SUCC) == _label_multiset(renamed)


def test_labels_ignore_a_consistent_argument_permutation():
    perm = [('succ', '2', '1'), ('succ', '3', '2'), ('succ', '4', '3'),
            ('<=', ('two', '?a', '?b'), ('succ', '?m', '?a'), ('succ', '?b', '?m'))]
    assert _label_multiset(SUCC) == _label_multiset(perm)


def test_labels_separate_statements_that_differ_in_what_they_share():
    """p(a) and p(b) differ because a also occurs in r(a); a chain's two ends do NOT differ (a
    reversed chain with its arguments swapped is the same description), so they stay tied."""
    lab = v23_order.slot_labels(_nodes([('p', 'a'), ('p', 'b'), ('r', 'a')]))
    assert lab[0] != lab[1]
    chain = v23_order.slot_labels(_nodes(SUCC))
    assert chain[0] == chain[2] and chain[0] != chain[1]


def test_labels_with_conjunct_position_would_fail():
    """Mutation: a label that reads a body literal's position changes when conjuncts swap."""
    def walk_pos(t):
        return repr(t)                     # position-reading stand-in: the literal text in order
    a = walk_pos(SUCC[3])
    b = walk_pos(('<=', ('two', '?a', '?b'), ('succ', '?m', '?b'), ('succ', '?a', '?m')))
    assert a != b                          # so the slot rule (no conjunct position) is needed


# ---- piece 2: content ids ------------------------------------------------------------------------

def test_rank_ids_are_unique_padded_and_keep_the_index():
    ids = v23_order.rank_ids(_nodes(SUCC))
    assert len(set(ids.values())) == len(SUCC)
    for i, nid in ids.items():
        rank, index = nid[1:].split('#')
        assert len(rank) == len(str(len(SUCC) - 1)) and int(index) == i


def test_rank_padding_follows_the_size():
    forms = [('f', str(i)) for i in range(12)]
    ids = v23_order.rank_ids(_nodes(forms))
    assert all(len(v.split('#')[0]) == 3 for v in ids.values())   # 'n' + 2 digits
    assert sorted(ids.values()) == sorted(ids.values(), key=lambda v: int(v[1:].split('#')[0]))


def test_ranked_nodes_carry_their_ids():
    ranked = v23_order.ranked_nodes(SUCC)
    assert [n.index for n in ranked] == list(range(len(SUCC)))
    assert all(n.node_id.startswith('n') for n in ranked)


# ---- piece 3: start order ------------------------------------------------------------------------

def test_start_order_does_not_depend_on_input_order():
    nodes = v23_order.ranked_nodes(SUCC)
    a = [n.raw for n in v23_order.start_order(nodes, 7)]
    b = [n.raw for n in v23_order.start_order(list(reversed(nodes)), 7)]
    assert a == b


def test_start_order_differs_between_runs():
    nodes = v23_order.ranked_nodes([('f', str(i)) for i in range(3)] + SUCC)
    orders = {tuple(n.index for n in v23_order.start_order(nodes, s)) for s in range(8)}
    assert len(orders) > 1


# ---- piece 4: symmetrized co-assignment ----------------------------------------------------------

def test_symmetrize_equalizes_interchangeable_statements():
    forms = [('opp', 'a', 'b'), ('opp', 'b', 'a'), ('<=', ('x', '?p'), ('opp', '?p', '?q'))]
    nodes = v23_order.ranked_nodes(forms)
    ids = [n.node_id for n in nodes]
    lab = v23_order.slot_labels(nodes)
    assert lab[0] == lab[1]                                # the two opp facts are symmetric
    together = {frozenset((ids[0], ids[2])): 16, frozenset((ids[1], ids[2])): 0}
    out = v23_order.symmetrize(together, nodes)
    assert out[frozenset((ids[0], ids[2]))] == out[frozenset((ids[1], ids[2]))] == 8


def test_symmetrize_leaves_distinct_statements_alone():
    nodes = v23_order.ranked_nodes([('p', 'a'), ('p', 'b'), ('r', 'a')])
    ids = [n.node_id for n in nodes]
    assert len(set(v23_order.slot_labels(nodes).values())) == 3
    together = {frozenset((ids[0], ids[2])): 5}
    assert v23_order.symmetrize(together, nodes) == together


def test_symmetrize_averages_a_chains_mirror_ends():
    """succ(1,2) and succ(3,4) are mirror images (reverse the chain, swap the arguments), so a
    count with one of them is shared with the other."""
    nodes = v23_order.ranked_nodes(SUCC)
    ids = [n.node_id for n in nodes]
    out = v23_order.symmetrize({frozenset((ids[0], ids[3])): 5}, nodes)
    assert out[frozenset((ids[0], ids[3]))] == out[frozenset((ids[2], ids[3]))] == 2.5


# ---- piece 5: the tie rules (each checked in and out of the scope) -------------------------------

def test_alias_with_two_bases_gets_none_in_scope():
    """v(x, y) :- t(x) & s(x) is a variant of both a(x) and b(x), which say the same without y. 12k takes the
    first base in file order; the amendment gives no base."""
    both = ('t', '?x'), ('s', '?x')
    forms = [('<=', ('v', '?x', '?y')) + both, ('<=', ('a', '?x')) + both, ('<=', ('b', '?x')) + both]
    assert clauses.detect_predicate_aliases(forms) == {'v': 'a'}
    with v23_order.scope():
        assert clauses.detect_predicate_aliases(forms) == {}


def test_alias_with_one_base_is_kept_in_scope():
    both = ('t', '?x'), ('s', '?x')
    forms = [('<=', ('v', '?x', '?y')) + both, ('<=', ('a', '?x')) + both]
    assert clauses.detect_predicate_aliases(forms) == {'v': 'a'}
    with v23_order.scope():
        assert clauses.detect_predicate_aliases(forms) == {'v': 'a'}


def test_a_second_name_is_no_base_in_scope_only():
    """a(x) :- t(x) only names t(x): the amendment varies no name; 12k did."""
    forms = [('<=', ('v', '?x', '?y'), ('t', '?x')), ('<=', ('a', '?x'), ('t', '?x'))]
    assert clauses.detect_predicate_aliases(forms) == {'v': 'a'}
    with v23_order.scope():
        assert clauses.detect_predicate_aliases(forms) == {}


def test_c11p_tie_joins_every_tied_group_in_scope():
    import networkx as nx
    g = nx.Graph()
    for n in 'abcdf':
        g.add_node(n)
    g.add_edge('f', 'a', weight=1.0)
    g.add_edge('f', 'c', weight=1.0)
    g.add_edge('a', 'b', weight=1.0)
    g.add_edge('c', 'd', weight=1.0)
    level = [{'a', 'b'}, {'c', 'd'}, {'f'}]
    texts = {'a': 'x', 'b': 'x', 'c': 'x', 'd': 'x', 'f': 'y'}
    out, _shared, _orph = v2.attach(level, frozenset(), list('abcdf'), g, texts=texts, strict=True,
                                    secondary=True)
    assert sum('f' in grp for grp in out) <= 1            # 12k: one group or alone
    with v23_order.scope():
        out2, _s, _o = v2.attach(level, frozenset(), list('abcdf'), g, texts=texts, strict=True,
                                 secondary=True)
    assert sum('f' in grp for grp in out2) == 2           # amendment: both tied groups


def test_c11p_mutation_reverts_to_one_group(monkeypatch):
    """Mutation: with the scope's switch forced off inside attach, the tie is not joined to both."""
    import networkx as nx
    g = nx.Graph()
    for a, b in (('f', 'a'), ('f', 'c'), ('a', 'b'), ('c', 'd')):
        g.add_edge(a, b, weight=1.0)
    level = [{'a', 'b'}, {'c', 'd'}, {'f'}]
    texts = {k: 'x' for k in 'abcd'}
    texts['f'] = 'y'
    monkeypatch.setattr(v23_order, 'active', lambda: False)
    with v23_order.scope():
        out, _s, _o = v2.attach(level, frozenset(), list('abcdf'), g, texts=texts, strict=True,
                                secondary=True)
    assert sum('f' in grp for grp in out) != 2


def test_family_body_sort_in_scope():
    a = clauses.ClauseNode(0, ('<=', ('next', ('c', '?x')), ('does', '?r', ('m', '?x')), ('true', ('k', '?x'))))
    b = clauses.ClauseNode(1, ('<=', ('next', ('c', '?y')), ('true', ('k', '?y')), ('does', '?r', ('n', '?y'))))
    out = v2.action_families([a, b])
    with v23_order.scope():
        out2 = v2.action_families([a, b])
    assert len(set(out2.values())) == 1 and len(out2) == 2     # one family once the body is sorted
    assert out != out2                                          # 12k compares bodies in order


# ---- the whole method --------------------------------------------------------------------------

def _hash(groups):
    return hashlib.sha256(json.dumps(groups).encode()).hexdigest()[:16]


def _positions(method, game):
    from lgref.bench import experiments as ex
    nodes = ex._nodes(game)
    pos = {n.node_id: n.index for n in nodes}
    g = ex.grouping_for(method, nodes, 0)
    return sorted(sorted(pos[s] for s in grp) for grp in g.groups)


@pytest.mark.parametrize('game', DEV)
def test_c3f12l_pinned(game):
    """The groups the checks and the blind reviewers saw (2026-12-25: seven games changed when a statement's own
    move came first, and race_dice when a permission lost its link to `sees`; 2026-12-26: othello4's `opponent` table
    left the scoring rules, which use it less than the placing rules do; 2026-12-27: homestead's autumn bonus went to the
    harvest and its season helper to the season table; the two shogis and race_dice have one statement more since #663). Before that: equal to the screen's r32h variant on every dev original (seed 0; 32 runs, 0.95 share, similar-
    conclusion ties; tools/sweep3c/variants.py): order-free start, symmetrized counts, tie rules,
    old bugs #11 and #76 corrected, and fluent writers in their own namespace. 2026-12-29 (docs/paper-a/runs/equivalent): endings
    joined with one definition apart, a turn is one group, and an effect goes with its cause (promotion, heating with wood);
    race_dice's "the game ends" stands with who wins; othello4's "nothing to do" with the turn, and its pass with "nobody can place". Since 12-31 corridor's "wait"
    stands with the turn, and chance's "nothing to do" in tricks_mini with the deal (review 38)."""
    assert _hash(_positions('lgref_v23_c3f12l', game)) == PINS['lgref_v23_c3f12l'][game]


@pytest.mark.parametrize('method', ['lgref', 'lgref_v2', 'lgref_v21_ra', 'lgref_v22', 'lgref_v23_c3f',
                                    'lgref_v23_c3f12k'])
def test_older_methods_unchanged(method):
    """On the texts they were recorded on, and on the five changed in #663."""
    from lgref.bench import catalog
    with catalog.as_of('before663'):
        for game in DEV:
            assert _hash(_positions(method, game)) == PINS[method][game], (method, game)
    for game, want in PINS['repaired_663'][method].items():
        assert _hash(_positions(method, game)) == want, (method, game)
    assert not v23_order.active()


def test_c3f12l_leaves_the_scope_closed():
    _positions('lgref_v23_c3f12l', 'nim')
    assert not v23_order.active()


# ---- fast invariance property subset -------------------------------------------------------------

def _mates(groups):
    out = {}
    for grp in groups:
        for s in grp:
            out.setdefault(s, set()).update(grp)
    return out


def _grouping_by_position(forms, back):
    from lgref.bench.experiments import grouping_for
    nodes = clauses.normalize(forms)
    g = grouping_for('lgref_v23_c3f12l', nodes, 0)
    pos = {n.node_id: back[n.index] for n in nodes}
    return [{pos[s] for s in grp} for grp in g.groups]


def _transform(forms, rng):
    """Shuffle the statements and every rule's conjuncts."""
    perm = list(range(len(forms)))
    rng.shuffle(perm)
    out = []
    for j in perm:
        f = forms[j]
        if isinstance(f, tuple) and len(f) > 3 and f[0] == '<=':
            body = list(f[2:])
            rng.shuffle(body)
            f = ('<=', f[1]) + tuple(body)
        out.append(f)
    return out, perm


@pytest.mark.parametrize('game,trial', [('drop_shogi_mini', t) for t in range(3)] +
                         [('tictactoe', t) for t in range(2)] + [('corridor', 0)])
def test_order_free_property(game, trial):
    from ggp.infix import parse_infix
    from lgref.bench import catalog
    forms = parse_infix(open(catalog.game_path(game)).read())
    base = _mates(_grouping_by_position(forms, list(range(len(forms)))))
    new, back = _transform(forms, random.Random('%s|%d' % (game, trial)))  # nosec B311
    got = _mates(_grouping_by_position(new, back))
    assert base == got


# ---- the plumbing attacher and generic_group (hand-built) ----------------------------------------

def _attacher_case():
    from lgref.identify import v23
    forms = [('<=', ('r', '?x'), ('p', '?x')), ('<=', ('r', '?x'), ('q', '?x')),
             ('<=', ('p', '?x'), ('b', '?x')), ('<=', ('q', '?x'), ('b', '?x')),
             ('<=', ('next', ('s', '?x')), ('r', '?x'))]
    view = clauses.normalize(forms)
    ids = [n.node_id for n in view]
    groups = [{ids[0], ids[2]}, {ids[1], ids[3]}]
    return v23, view, ids, groups


def test_attacher_tie_leaves_the_stub_apart_in_scope():
    """The stub calls r, whose two rules sit in two groups with equal link weight: 12k takes the
    group of the lower-positioned rule; the amendment leaves the stub apart."""
    v23, view, ids, groups = _attacher_case()
    out = v23.attacher(view, {4: 'r'})([set(g) for g in groups])
    assert ids[4] in out[0]
    with v23_order.scope():
        out2 = v23.attacher(view, {4: 'r'})([set(g) for g in groups])
    assert {ids[4]} in out2 and all(ids[4] not in g for g in out2[:2])


def test_attacher_mutation_switch_off(monkeypatch):
    v23, view, ids, groups = _attacher_case()
    monkeypatch.setattr(v23_order, 'active', lambda: False)
    with v23_order.scope():
        out = v23.attacher(view, {4: 'r'})([set(g) for g in groups])
    assert {ids[4]} not in out


def _generic_case():
    forms = [('<=', ('legal', '?r', ('m',)), ('t', 'a')), ('<=', ('next', ('f',)), ('does', '?r', ('m',))),
             ('<=', ('legal', '?r', ('m',)), ('t', 'b')), ('<=', ('next', ('g',)), ('does', '?r', ('m',))),
             ('<=', ('h', '?x'), ('u', '?x'))]
    nodes = clauses.normalize(forms)
    ids = [n.node_id for n in nodes]
    keys = {i: ('m', None) for i in ids[:4]}
    return nodes, ids, keys


def test_strongest_generic_tie_gives_none():
    """Two groups hold the action's keyed statements and the lone statement is linked to neither:
    12k takes the first group in list order; the amendment takes none."""
    nodes, ids, keys = _generic_case()
    groups = [{ids[0], ids[1]}, {ids[2], ids[3]}, {ids[4]}]
    assert v2.generic_group(groups, keys, 'm') == 0
    assert v2._strongest_generic(groups, keys, 'm', ids[4], nodes) is None
    assert v2._strongest_generic([{ids[0], ids[1]}, {ids[4]}], keys, 'm', ids[4], nodes) == 0


def test_place_alone_uses_the_strongest_generic_only_in_scope(monkeypatch):
    nodes, ids, keys = _generic_case()
    calls = []
    monkeypatch.setattr(v2, '_strongest_generic', lambda *a: calls.append(a) or None)
    monkeypatch.setattr(v2, 'majority_action', lambda s, callers, keys: 'm')
    groups = [{ids[0], ids[1]}, {ids[2], ids[3]}, {ids[4]}]
    v2.place_alone([set(g) for g in groups], set(), keys, nodes)
    assert not calls
    with v23_order.scope():
        v2.STRICT_ALONE.clear()
        v2.STRICT_ALONE.add(ids[4])          # in scope only strict-tie leftovers are placed (#76)
        v2.place_alone([set(g) for g in groups], set(), keys, nodes)
        v2.STRICT_ALONE.clear()
    assert calls


# ---- the fluent-flow bridge (hand-built) ---------------------------------------------------------

BRIDGE = [('<=', ('next', '?f'), ('does', '?r', ('go',)), ('a', '?f'), ('b', '?f')),
          ('<=', ('a', ('cell', '?x')), ('true', ('cell', '?x'))),
          ('<=', ('a', ('mark', '?x')), ('true', ('mark', '?x'))),
          ('<=', ('b', ('cell', '?x')), ('true', ('cell', '?x')))]


def _bridge_plumbing(scope_on):
    from lgref.identify import v23
    work, views, plumbing = list(BRIDGE), {}, {}
    if scope_on:
        with v23_order.scope():
            v23._rule_fluent_flow(work, views, plumbing)
    else:
        v23._rule_fluent_flow(work, views, plumbing)
    return plumbing


def test_bridge_to_the_relation_with_most_rules_in_scope():
    """The bridge passes F into a (2 rules) and b (1 rule): both rules give a."""
    assert _bridge_plumbing(False).get(0) == 'a'
    assert _bridge_plumbing(True).get(0) == 'a'


def test_bridge_rule_count_beats_the_alphabet():
    from lgref.identify import v23
    swapped = [('<=', ('next', '?f'), ('does', '?r', ('go',)), ('z', '?f'), ('b', '?f')),
               ('<=', ('z', ('cell', '?x')), ('true', ('cell', '?x'))),
               ('<=', ('z', ('mark', '?x')), ('true', ('mark', '?x'))),
               ('<=', ('b', ('cell', '?x')), ('true', ('cell', '?x')))]
    p12k, pnew = {}, {}
    v23._rule_fluent_flow(list(swapped), {}, p12k)
    with v23_order.scope():
        v23._rule_fluent_flow(list(swapped), {}, pnew)
    assert p12k.get(0) == 'b'           # 12k: alphabetical
    assert pnew.get(0) == 'z'           # amendment: z has the most rules


def test_bridge_tie_stays_in_the_grouping():
    from lgref.identify import v23
    tie = [('<=', ('next', '?f'), ('does', '?r', ('go',)), ('z', '?f'), ('b', '?f')),
           ('<=', ('z', ('cell', '?x')), ('true', ('cell', '?x'))),
           ('<=', ('b', ('cell', '?x')), ('true', ('cell', '?x')))]
    p12k, pnew = {}, {}
    v23._rule_fluent_flow(list(tie), {}, p12k)
    with v23_order.scope():
        v23._rule_fluent_flow(list(tie), {}, pnew)
    assert p12k.get(0) == 'b' and 0 not in pnew


# ---- worker processes ----------------------------------------------------------------------------

def _group_in_worker(game):
    from lgref.bench import experiments as ex
    from lgref.identify import v23_order as vo
    nodes = ex._nodes(game)
    pos = {n.node_id: n.index for n in nodes}
    g = ex.grouping_for('lgref_v23_c3f12l', nodes, 0)
    return sorted(sorted(pos[s] for s in grp) for grp in g.groups), vo.active()


def test_c3f12l_in_a_spawned_worker_equals_in_process():
    """The scope is per process: the method opens it itself wherever it runs, so a worker started
    by multiprocessing (spawn, as macOS uses) gives the same grouping and leaves the scope closed."""
    import multiprocessing
    ctx = multiprocessing.get_context('spawn')
    with ctx.Pool(1) as pool:
        groups, still_open = pool.apply(_group_in_worker, ('nim',))
    assert groups == _positions('lgref_v23_c3f12l', 'nim')
    assert not still_open


# ---- old bugs corrected in the amendment ---------------------------------------------------------

def test_bug11_fluent_names_stay_out_of_body_predicates_in_scope():
    out = set()
    clauses._collect_body_predicates([('true', ('cell', '?x')), ('p', '?x')], out)
    assert out == {'cell', 'p'}                       # 12k: the fluent name joins the predicates
    out2 = set()
    with v23_order.scope():
        clauses._collect_body_predicates([('true', ('cell', '?x')), ('p', '?x')], out2)
    assert out2 == {'p'}


def test_bug11_mutation(monkeypatch):
    monkeypatch.setattr(clauses, '_order_free', lambda: False)
    out = set()
    with v23_order.scope():
        clauses._collect_body_predicates([('true', ('cell', '?x'))], out)
    assert out == {'cell'}


def test_bug76_place_alone_only_on_strict_tie_leftovers(monkeypatch):
    nodes, ids, keys = _generic_case()
    groups = [{ids[0], ids[1]}, {ids[4]}]
    monkeypatch.setattr(v2, 'majority_action', lambda s, callers, keys: 'm')
    v2.STRICT_ALONE.clear()
    moved = v2.place_alone([set(g) for g in groups], set(), keys, nodes)
    assert any(ids[4] in g and len(g) == 3 for g in moved)          # 12k: every lone statement
    with v23_order.scope():
        v2.STRICT_ALONE.clear()
        kept = v2.place_alone([set(g) for g in groups], set(), keys, nodes)
        assert {ids[4]} in kept                                      # not a strict-tie leftover
        v2.STRICT_ALONE.add(ids[4])
        moved2 = v2.place_alone([set(g) for g in groups], set(), keys, nodes)
        assert any(ids[4] in g and len(g) == 3 for g in moved2)
    v2.STRICT_ALONE.clear()


def _rename_fluent(forms, old, new):
    """Rename a fluent where it occurs as one (inside true, next, init), leaving a relation of the
    same name alone."""
    def walk(t, under=False):
        if isinstance(t, str):
            return t
        if under and t and t[0] == old:
            return (new,) + tuple(walk(c) for c in t[1:])
        if t and t[0] in ('true', 'next', 'init') and len(t) == 2:
            return (t[0], walk(t[1], under=True))
        return tuple(walk(c) for c in t)
    return [walk(f) for f in forms]


def test_bug11_fixed_grouping_ignores_a_fluent_sharing_a_relations_name():
    """homestead has a fluent and a relation both called 'price'. With old bug #11 fixed, renaming
    the fluent so the two names differ changes no statement's group-mates."""
    from ggp.infix import parse_infix
    from lgref.bench import catalog
    forms = parse_infix(open(catalog.game_path('homestead')).read())
    renamed = _rename_fluent(forms, 'price', 'price_fluent')
    assert renamed != forms
    ident = list(range(len(forms)))
    assert _mates(_grouping_by_position(forms, ident)) == _mates(_grouping_by_position(renamed, ident))


# ---- names across GDL categories -----------------------------------------------------------------

def test_category_names_keep_the_three_categories_apart():
    forms = [('<=', ('price', '?p'), ('true', ('price', '?b')), ('does', '?r', ('take', '2'))),
             ('role', 'white'), ('price', 'white')]
    out = v23_order.category_names(forms)
    assert out[0] == ('<=', ('r:price', '?p'), ('true', ('f:price', '?b')), ('does', '?r', ('f:take', '2')))
    assert out[1] == ('role', 'o:white') and out[2] == ('r:price', 'o:white')


def _clash(forms, target, fun, obj):
    def term(t):
        if isinstance(t, str):
            return target if t == obj else t
        return ((target if t[0] == fun else t[0]),) + tuple(term(c) for c in t[1:])

    def lit(t):
        if isinstance(t, str):
            return t
        if t[0] in ('not', 'or', 'and'):
            return (t[0],) + tuple(lit(c) for c in t[1:])
        return (t[0],) + tuple(term(c) for c in t[1:])
    return [('<=', lit(f[1])) + tuple(lit(g) for g in f[2:]) if isinstance(f, tuple) and f[0] == '<='
            else lit(f) for f in forms]


def test_a_name_clash_across_categories_changes_nothing():
    """nim: renaming the action 'take' and the constant '4' to the relation 'empty_pile' made
    12k-style name matching split 'terminal :- empty_pile' away; with category names it does not."""
    from ggp.infix import parse_infix
    from lgref.bench import catalog
    forms = parse_infix(open(catalog.game_path('nim')).read())
    clashed = _clash(forms, 'empty_pile', 'take', '4')
    ident = list(range(len(forms)))
    assert _mates(_grouping_by_position(forms, ident)) == _mates(_grouping_by_position(clashed, ident))


def test_category_names_mutation(monkeypatch):
    """With category names switched off, the nim clash changes the grouping."""
    from ggp.infix import parse_infix
    from lgref.bench import catalog
    monkeypatch.setattr(v23_order, 'category_names', lambda forms: list(forms))
    for step in ('place_endings', 'endings_meet'):                                      # they would repair the split
        monkeypatch.setattr(v23_order, step, lambda nodes, groups, *view: groups)
    forms = parse_infix(open(catalog.game_path('nim')).read())
    clashed = _clash(forms, 'empty_pile', 'take', '4')
    ident = list(range(len(forms)))
    assert _mates(_grouping_by_position(forms, ident)) != _mates(_grouping_by_position(clashed, ident))


# ---- the consensus setting and the similar-conclusion tie rule (2026-12-23) -----------------------

def test_runs_and_share_only_in_scope(monkeypatch):
    seen = []
    monkeypatch.setattr(v2, 'run_seeds', lambda seed, runs=None: seen.append(runs) or [])
    v2.co_assignment([], 0)
    with v23_order.scope():
        v2.co_assignment([], 0)
        v2.co_assignment([], 0, runs=5)                    # an explicit count always wins
    assert seen == [16, 32, 5]
    assert (v2.CONSENSUS_RUNS, v2.CONSENSUS_THRESHOLD) == (16, 0.9)
    assert (v23_order.RUNS, v23_order.AGREE) == (32, 0.85)


def test_share_boundary():
    """Together in 27 of 32 runs (0.844) is below the share of 0.85, 28 of 32 (0.875) is above it."""
    nodes = clauses.normalize([('p', 'a'), ('q', 'b')])
    a, b = (n.node_id for n in nodes)
    with v23_order.scope():
        assert v2.consensus_partition(nodes, {frozenset((a, b)): 27}) == []
        assert v2.consensus_partition(nodes, {frozenset((a, b)): 28}) == [[a, b]]
    assert v2.consensus_partition(nodes, {frozenset((a, b)): 15}) == [[a, b]]     # 15 of 16


def _cell_rules():
    forms = [('<=', ('next', ('cell', '?c', '?s', '?p')), ('does', '?p', ('go', '?c', '?s'))),
             ('<=', ('next', ('cell', '?d', '?s', '?p')), ('does', '?p', ('take', '?d', '?s'))),
             ('<=', ('next', ('cell', '?c', '?r', 'e')), ('does', '?p', ('go', '?c', '?r'))),
             ('<=', ('next', ('cell', '?c', '?r', 'e')), ('does', '?p', ('take', '?c', '?r'))),
             ('<=', ('next', ('cell', '?x', '?y', '?z')), ('true', ('cell', '?x', '?y', '?z')))]
    nodes = clauses.normalize(forms)
    i = [n.node_id for n in nodes]
    return nodes, i, [{i[0], i[1]}, {i[2], i[3]}]


def test_closest_heads_picks_the_similar_conclusion():
    nodes, i, groups = _cell_rules()
    assert v23_order.closest_heads(i[4], [0, 1], groups, nodes) == [0]
    assert v23_order.closest_heads(i[4], [1, 0], groups, nodes) == [0]
    assert v23_order.closest_heads(i[4], [0, 1], groups[::-1], nodes) == [1]


def test_closest_heads_keeps_an_exact_tie():
    nodes, i, groups = _cell_rules()
    same = [{i[2]}, {i[3]}]
    assert v23_order.closest_heads(i[4], [0, 1], same, nodes) == [0, 1]


@pytest.mark.parametrize('a,b,want', [
    ('?x', '?y', (1, 1)), ('?x', 'e', (0, 1)), ('e', 'e', (1, 1)), ('e', 'f', (0, 1)),
    (('c', '?x', 'e'), ('c', '?y', '?z'), (2, 3)), (('c', '?x'), ('c', '?x', '?y'), (0, 1)),
    (('c', ('d', '?x')), ('c', ('d', '?y')), (3, 3)), ('c', ('c', '?x'), (0, 1))])
def test_agreement(a, b, want):
    assert v23_order._agreement(a, b) == want
    assert v23_order._agreement(b, a) == want


def test_breakthrough_keeps_unchanged_cells_with_the_moving_rules():
    groups = _positions('lgref_v23_c3f12l', 'breakthrough')
    assert [g for g in groups if 24 in g] == [[10, 11, 12, 13, 14, 24], [19, 20, 21, 22, 23, 24]]     # both moves


def test_a_definition_tied_between_groups_becomes_its_own_group_in_scope():
    """helper(a) and helper(b), one in each of two equal groups: 12k picks a group by a hash of the text,
    V2.3 leaves the definition whole and apart. Outside a full tie both do the same."""
    import networkx as nx
    nodes = clauses.normalize([('helper', 'a'), ('helper', 'b'), ('p', 'a'), ('q', 'b')])
    h1, h2, p, q = (n.node_id for n in nodes)
    texts = {n.node_id: repr(n.raw) for n in nodes}
    g = nx.Graph()
    g.add_nodes_from(texts)

    def run(groups):
        return {frozenset(x) for x in v2.definitions_whole(groups, nodes, set(), g, texts)}
    tie = [{h1, p}, {h2, q}]
    assert frozenset((h1, h2)) not in run(tie)
    with v23_order.scope():
        assert run(tie) == {frozenset((h1, h2)), frozenset((p,)), frozenset((q,))}
    r = clauses.normalize([('helper', 'a'), ('helper', 'b'), ('p', 'a'), ('q', 'b'), ('q', 'c')])[4].node_id
    texts[r] = "('q', 'c')"
    g.add_node(r)
    bigger = [{h1, p}, {h2, q, r}]
    with v23_order.scope():
        inside = run(bigger)
    assert inside == run(bigger) == {frozenset((p,)), frozenset((h1, h2, q, r))}


@pytest.mark.parametrize('n,outside,inside', [(1, 0, 0), (2, 2, 0), (3, 3, 0), (4, 4, 4), (5, 5, 5)])
def test_an_argument_names_a_subject_from_four_constants_in_scope(n, outside, inside):
    actions = [('take', str(i)) for i in range(n)]
    assert len(clauses.discover_subject_slots(actions)[1]) == outside
    with v23_order.scope():
        assert len(clauses.discover_subject_slots(actions)[1]) == inside


def test_nim_has_one_taking_rule():
    groups = _positions('lgref_v23_c3f12l', 'nim')
    assert [2, 3, 6, 7, 13, 14] in groups and [8, 9, 10, 11, 12] in groups


def test_the_standard_form_is_made_in_scope(monkeypatch):
    """Its labels must not read the game through the older, order-dependent steps."""
    seen = []
    real = v23_order._stable
    monkeypatch.setattr(v23_order, '_stable', lambda nodes: seen.append(v23_order.active()) or real(nodes))
    v23_order.standard_form(v23_order.category_names([('p', 'a'), ('p', 'b')]))
    _positions('lgref_v23_c3f12l', 'nim')
    assert seen and all(seen)
    assert not v23_order.active()


@pytest.mark.parametrize('named,outside,inside', [(1, 0, 0), (2, 2, 0), (3, 3, 3), (4, 4, 4)])
def test_a_helper_is_split_from_three_subjects_in_scope(named, outside, inside):
    pieces = ['rook', 'king', 'pawn', 'lion']
    nodes = clauses.normalize([('<=', ('legal', '?p', ('move', x, '?a')), ('true', ('at', x, '?a')), ('role', '?p'))
                               for x in pieces] + [('step', x, '1') for x in pieces[:named]])
    assert len(v2.subject_parts(nodes)) == outside
    with v23_order.scope():
        assert len(v2.subject_parts(nodes)) == inside


def test_a_split_helper_goes_to_most_of_itself_in_scope():
    """helper has two rules in one group and one in another whose rules, its users, name an action."""
    import networkx as nx
    nodes = clauses.normalize([('<=', ('helper', '?x'), ('p', '?x')), ('<=', ('helper', '?x'), ('q', '?x')),
                               ('<=', ('helper', '?x'), ('s', '?x')), ('p', 'a'),
                               ('<=', ('legal', '?r', ('go', '?x')), ('role', '?r'), ('helper', '?x')),
                               ('<=', ('next', ('at', '?x')), ('does', '?r', ('go', '?x')), ('helper', '?x'))])
    h1, h2, h3, p, legal, nxt = (n.node_id for n in nodes)
    texts = {n.node_id: repr(n.raw) for n in nodes}
    g = nx.Graph()
    g.add_nodes_from(texts)

    def home():
        out = v2.definitions_whole([{h1, h2, p}, {h3, legal, nxt}], nodes, set(), g, texts, round6=True)
        return next(frozenset(x) for x in out if h1 in x)
    assert legal in home()                      # before: with the rules that use it
    with v23_order.scope():
        assert home() == {h1, h2, h3, p}        # with most of itself


def _unchanged(action, *pairs):
    """`a square keeps its piece` under an action with three squares, as cases of one condition each."""
    return ('<=', ('next', ('cell', '?f', '?r', '?p')),
            ('does', '?m', (action, '?f1', '?r1', '?f2', '?r2', '?f3', '?r3')),
            ('true', ('cell', '?f', '?r', '?p'))) + tuple(('distinct', '?' + a, '?' + b) for a, b in pairs)


def test_cases_of_one_action_are_not_a_shared_rule():
    """Royal Chess's jump capture: with the action blanked, three of its eight frame cases read alike."""
    one = [_unchanged('jump', ('f', 'f1'), ('f', 'f2'), ('r', 'r3')), _unchanged('jump', ('f', 'f1'), ('r', 'r2'), ('f', 'f3')),
           _unchanged('jump', ('r', 'r1'), ('f', 'f2'), ('f', 'f3'))]
    with v23_order.scope():
        assert v2.action_families(clauses.normalize(one)) == {}


def test_one_rule_of_two_actions_is_a_shared_rule():
    two = [_unchanged('jump', ('f', 'f1'), ('f', 'f2'), ('r', 'r3')), _unchanged('swap', ('r', 'r3'), ('f', 'f2'), ('f', 'f1'))]
    with v23_order.scope():
        got = v2.action_families(clauses.normalize(two))
    assert len(got) == 2 and len(set(got.values())) == 1


@pytest.mark.parametrize('extra,family', [
    ((), True),                                                       # vacated(from), vacated(to)
    ((('true', ('at', '?a')),), False),                               # the condition names a square of the move
    ((('not', ('true', ('at', '?b'))),), False),
    ((('or', ('true', ('at', '?a')), ('open',)),), False),
    ((('true', ('fame', '?p', '?n')), ('succ', '?n', '?m')), True)])  # nothing of the move is used
def test_when_cases_of_one_action_are_a_family(extra, family):
    pair = [('<=', ('vacated', x, '?m'), ('does', '?p', ('move', '?a', '?b'))) + extra for x in ('?a', '?b')]
    if family and extra:      # homestead's fame for building: the move holds only constants
        pair = [('<=', ('next', ('fame', '?p', '?m')), ('does', '?p', ('build', x))) + extra for x in ('farm', 'well')]
    with v23_order.scope():
        assert len(v2.action_families(clauses.normalize(pair))) == (2 if family else 0)


# ---- co-assignment is averaged over pairs that are alike, not over single statements (2026-12-25) -----

COPIED = '''role(a)
index(1)
index(2)
index(3)
index_copy(1)
index_copy(2)
index_copy(3)
near(X,Y) :- index(X) & index_copy(Y)
far(X,Y) :- index_copy(X) & index(Y)
'''


def _pairs(text):
    from ggp.infix import parse_infix
    from lgref.identify import v23_order
    from lgref.identify.clauses import normalize
    with v23_order.scope():
        nodes = v23_order.ranked_nodes(parse_infix(text))
        return nodes, {n.index: n.node_id for n in nodes}, v23_order.pair_classes(nodes)


def test_a_pair_inside_one_relation_is_not_a_pair_across_its_copy():
    _nodes, at, cls = _pairs(COPIED)

    def c(i, j):
        return cls[frozenset((at[i], at[j]))]
    inside = {c(i, j) for i in (1, 2, 3) for j in (1, 2, 3) if i < j}
    copies = {c(i, j) for i in (4, 5, 6) for j in (4, 5, 6) if i < j}
    across = {c(i, j) for i in (1, 2, 3) for j in (4, 5, 6) if i + 3 != j}
    same_value = {c(1, 4), c(2, 5), c(3, 6)}
    assert inside == copies and len(inside) == len(across) == len(same_value) == 1
    assert len(inside | across | same_value) == 3


def test_averaging_keeps_what_every_run_agrees_on():
    from lgref.identify import v23_order
    nodes, at, _cls = _pairs(COPIED)
    always = {frozenset((at[i], at[j])): 32 for k in (1, 4) for i in range(k, k + 3) for j in range(i + 1, k + 3)}
    with v23_order.scope():
        out = v23_order.symmetrize(collections.Counter(always), nodes)
    assert dict(out) == always


def test_averaging_still_treats_like_pairs_alike():
    from lgref.identify import v23_order
    nodes, at, cls = _pairs(COPIED)
    with v23_order.scope():
        out = v23_order.symmetrize(collections.Counter({frozenset((at[1], at[2])): 12}), nodes)
    alike = [p for p in cls if cls[p] == cls[frozenset((at[1], at[2]))]]
    assert len(alike) == 6 and set(out) == set(alike) and set(out.values()) == {2.0}


def test_mirror_groups_become_one_and_others_stay_apart():
    from lgref.identify import v23_order
    nodes, at, _cls = _pairs(COPIED)

    def ids(*places):
        return [at[i] for i in places]
    with v23_order.scope():
        joined = v23_order.join_mirrors([ids(1, 2, 3), ids(0, 7), ids(4, 5, 6)], nodes)
        apart = v23_order.join_mirrors([ids(1, 2, 3), ids(4, 5), ids(7, 8)], nodes)
    assert {frozenset(g) for g in joined} == {frozenset(ids(1, 2, 3, 4, 5, 6)), frozenset(ids(0, 7))}
    assert {frozenset(g) for g in apart} == {frozenset(ids(1, 2, 3)), frozenset(ids(4, 5)), frozenset(ids(7, 8))}


def test_mirror_groups_are_joined_only_in_scope():
    import itertools
    from lgref.identify import v2, v23_order
    nodes, at, _cls = _pairs(COPIED)
    together = {frozenset((at[i], at[j])): 1 for k in (1, 4) for i, j in itertools.combinations(range(k, k + 3), 2)}
    assert len(v2.consensus_partition(nodes, together, runs=1, threshold=1.0)) == 2
    with v23_order.scope():
        assert len(v2.consensus_partition(nodes, together, runs=1, threshold=1.0)) == 1


def test_rows_and_columns_written_out_are_one_group():
    from ggp.infix import parse_infix
    from lgref.bench import catalog, rewrites
    from lgref.bench.experiments import grouping_for
    from lgref.identify.clauses import normalize
    forms, _ = rewrites.rewrite('unfold_cases', parse_infix(open(catalog.game_path('tictactoe')).read()), seed=0)
    nodes = normalize(forms)
    at = {n.node_id: n.index for n in nodes}
    groups = [{at[s] for s in g} for g in grouping_for('lgref_v23_c3f12l', nodes, 0).groups]
    row, column = ({i for i, f in enumerate(forms) if f[0] == '<=' and any(
        isinstance(g, tuple) and g[0] == name for g in f[2:]) and f[1][0] == 'goal'} for name in ('row', 'column'))
    assert len(row) == len(column) == 4 and any(row | column <= g for g in groups)


def test_a_copied_helper_keeps_the_fact_groups_of_light_cycles():
    from ggp.infix import parse_infix
    from lgref.bench import catalog, rewrites
    from lgref.bench.experiments import grouping_for
    from lgref.identify.clauses import normalize
    forms, _ = rewrites.rewrite('duplicate', parse_infix(open(catalog.game_path('light_cycles_3p')).read()), seed=0)
    nodes = normalize(forms)
    at = {n.node_id: n.index for n in nodes}
    groups = {frozenset(at[s] for s in g) for g in grouping_for('lgref_v23_c3f12l', nodes, 0).groups}
    # A table written twice is one table: each copy is with its original, and the two tables stay apart.
    assert {frozenset((*range(3, 8), *range(45, 50))), frozenset((*range(8, 12), *range(50, 54)))} <= groups


TWO_MOVES = """
    role(p)
    init(at(1))
    legal(p, walk(X, Y)) :- true(at(X)) & succ(X, Y)
    legal(p, leap(X, Y)) :- true(at(X)) & succ(X, Z) & succ(Z, Y)
    left(X) :- does(p, walk(X, Y))
    left(X) :- does(p, leap(X, Y))
    next(at(Y)) :- does(p, walk(X, Y))
    next(at(Y)) :- does(p, leap(X, Y))
    succ(1, 2)
    succ(2, 3)
    succ(3, 4)
    next(moved) :- does(p, walk(X, Y))
    terminal :- true(at(4))
    goal(p, 100) :- true(at(4))
"""


def _indexed(text, method):
    from ggp.infix import parse_infix
    from lgref.bench.experiments import grouping_for
    from lgref.identify.clauses import normalize
    nodes = normalize(parse_infix(text))
    at = {n.node_id: n.index for n in nodes}
    return [{at[s] for s in g} for g in grouping_for(method, nodes, 0).groups]


def test_rules_that_read_alike_stay_with_their_own_move():
    from ggp.infix import parse_infix
    from lgref.identify import v2
    from lgref.identify.clauses import normalize
    nodes = normalize(parse_infix(TWO_MOVES))
    at = {n.node_id: n.index for n in nodes}
    assert {at[s] for s in v2.action_families(nodes)} == {4, 5, 6, 7}     # they do read alike
    groups = _indexed(TWO_MOVES, 'lgref_v23_c3f12l')
    assert any({2, 4, 6} <= g for g in groups) and any({3, 5, 7} <= g for g in groups)
    assert not any({4, 5} <= g or {6, 7} <= g for g in groups)


def test_older_versions_still_group_rules_that_read_alike():
    groups = _indexed(TWO_MOVES, 'lgref_v22')
    assert any({4, 5} <= g for g in groups) or any({6, 7} <= g for g in groups)


def test_advance_and_capture_are_whole_in_breakthrough():
    from lgref.bench import catalog
    groups = _indexed(open(catalog.game_path('breakthrough')).read(), 'lgref_v23_c3f12l')
    assert any({10, 11, 12, 13, 14} <= g for g in groups) and any({19, 20, 21, 22, 23} <= g for g in groups)
    assert not any({10, 19} <= g for g in groups)


def _shared_game(moves, extra='', mark=None, head='next(last(Y))'):
    """A game with `moves` moves; the first `mark` of them (all by default) leave the same mark."""
    lines = ['role(p)', 'init(at(1))', 'succ(1, 2)', 'succ(2, 3)', 'terminal :- true(at(3))',
             'goal(p, 100) :- true(at(3))']
    for i in range(moves):
        lines += ['legal(p, go%d(X, Y)) :- true(at(X)) & succ(X, Y)' % i,
                  'next(at(Y)) :- does(p, go%d(X, Y)) & distinct(Y, %d)' % (i, i)]
    lines += ['%s :- does(p, go%d(X, Y))' % (head, i) for i in range(moves if mark is None else mark)]
    return '\n'.join(lines + ([extra] if extra else []))


def _shared(text):
    from ggp.infix import parse_infix
    from lgref.identify import v2, v23_order
    from lgref.identify.clauses import normalize
    nodes = normalize(parse_infix(text))
    at = {n.node_id: n.index for n in nodes}
    with v23_order.scope():
        return {at[s] for s in v23_order.shared_rules(v2.action_families(nodes), nodes)}


def test_a_rule_that_most_moves_share_is_a_rule_of_the_game():
    assert _shared(_shared_game(3)) == {12, 13, 14}
    groups = _indexed(_shared_game(3), 'lgref_v23_c3f12l')
    assert any({12, 13, 14} <= g for g in groups)
    assert not any(7 in g and {12, 13, 14} & g for g in groups)


@pytest.mark.parametrize('why, text', [
    ('two moves only', _shared_game(2)),
    ('three of six moves are not more than half', _shared_game(6, mark=3)),
    ('a helper, not the state', _shared_game(3, head='touched(Y)')),
    ('go0 does something else to the same fluent',
     _shared_game(3, 'next(last(X)) :- does(p, go0(X, Y)) & true(last(Y))')),
])
def test_other_rules_that_read_alike_stay_with_their_moves(why, text):
    assert _shared(text) == set(), why


def test_four_of_six_moves_are_enough_and_order_does_not_matter():
    text = _shared_game(6, mark=4)
    assert _shared(text) == {18, 19, 20, 21}
    lines = text.split('\n')
    back = _shared('\n'.join(reversed(lines)))
    assert {len(lines) - 1 - i for i in back} == {18, 19, 20, 21}


def test_no_development_game_has_a_rule_that_most_moves_share():
    from lgref.bench import catalog
    for game in ('breakthrough', 'corridor', 'homestead', 'dobutsu_shogi', 'race_dice', 'peg_solitaire'):
        assert _shared(open(catalog.game_path(game)).read()) == set(), game


def _nodes_of(text):
    from ggp.infix import parse_infix
    from lgref.identify.clauses import normalize
    nodes = normalize(parse_infix(text))
    return nodes, {n.node_id: n.index for n in nodes}


def test_the_move_itself_names_its_subject():
    from lgref.identify import v2, v23_order
    nodes, at = _nodes_of("""
        legal(p, move(queen, X)) :- true(cell(X, queen)) & true(form(X, rook))
        legal(p, move(rook, X)) :- true(cell(X, rook))
        legal(p, move(K, X)) :- true(cell(X, K)) & true(cell(X, rook))
    """)
    old = {at[s]: k for s, k in v2.rule_keys(nodes, exclusions=True).items()}
    with v23_order.scope():
        new = {at[s]: k for s, k in v2.rule_keys(nodes, exclusions=True).items()}
    assert old[0] == ('move', None)                 # it mentions two pieces
    assert new == {0: ('move', 'queen'), 1: ('move', 'rook'), 2: old[2]}


def test_a_table_with_one_line_per_piece_stays_whole():
    from lgref.identify import v2, v23_order
    pieces = ('queen', 'rook', 'king', 'pawn')         # SUBJECT_FLOOR is 4
    legal = '\n'.join('legal(p, move(%s, X)) :- true(cell(X, %s)) & true(way%d(X))' % (k, k, i)      # not alike
                      for i, k in enumerate(pieces))
    table = legal + '\n' + '\n'.join('worth(%s, %d)' % (k, i) for i, k in enumerate(pieces))

    def split(extra):
        nodes, _ = _nodes_of(table + '\n' + extra)
        return {n.index for n in nodes if n.node_id in v2.subject_parts(nodes)}
    with v23_order.scope():
        assert split('next(sum(N)) :- true(cell(X, K)) & worth(K, N)') == set()
        assert split('worth(king, 9)') == {4, 5, 6, 7, 8}                                   # two lines for the king
        assert split('next(sum(N)) :- does(p, move(K, X)) & worth(K, N)') == {4, 5, 6, 7}   # the move uses it
        through = 'pays(K, N) :- worth(K, N)\nnext(sum(N)) :- does(p, move(K, X)) & pays(K, N)'
        assert split(through) == {4, 5, 6, 7}                                               # through a helper
        assert split('') == {4, 5, 6, 7}                                                    # nothing uses it
    assert split('') == {4, 5, 6, 7}                                                        # older versions split it


def test_a_permission_is_linked_to_what_carries_the_move_out():
    from lgref.identify import v23_order
    from lgref.identify.graph import ClauseGraph
    nodes, at = _nodes_of("""
        legal(p, take(X)) :- true(lies(X))
        gone(X) :- does(p, take(X))
        moved(X) :- gone(X)
        next(lies(X)) :- true(lies(X)) & ~moved(X)
        sees(p, X) :- does(p, take(X))
    """)

    def links():
        return {tuple(sorted(at[x] for x in e)) for e in ClauseGraph(nodes).edges['legality']}
    assert links() == {(0, 1), (0, 4)}
    with v23_order.scope():
        assert links() == {(0, 1)}


WAITING = """
    legal(P, noop) :- role(P) & ~true(control(P))
    legal(P, walk(X, Y)) :- true(control(P)) & step(X, Y)
    next(at(Y)) :- does(P, walk(X, Y))
    next(control(Q)) :- true(control(P)) & other(P, Q)
    turn(P) :- true(control(P))
"""


@pytest.mark.parametrize('extra, moved', [
    ('', True),
    ('next(rested(P)) :- does(P, noop)', False),                     # noop has an effect of its own
    ('next(control(P)) :- true(control(P)) & true(paused)', False),  # two groups change `control`
])
def test_a_waiting_move_goes_with_what_it_reads(extra, moved):
    from lgref.identify import v23_order
    nodes, at = _nodes_of(WAITING + extra)
    ids = {i: s for s, i in at.items()}
    groups = [frozenset(ids[i] for i in g) for g in ([0, 1, 2], [3, 4], [5]) if set(g) <= set(ids)]
    with v23_order.scope():
        got = {frozenset(at[s] for s in g) for g in v23_order.place_waiting(nodes, nodes, groups)}
    assert ({0, 3, 4} in got) == moved and ({0, 1, 2} in got) == (not moved)


def test_a_shared_rule_takes_in_how_its_fluent_stays():
    from lgref.identify import v23_order
    text = _shared_game(3, 'next(last(Y)) :- true(last(Y)) & ~true(at(2))')
    nodes, at = _nodes_of(text)
    ids = {i: s for s, i in at.items()}
    groups = [{ids[12], ids[13], ids[14]}, {ids[15]}, {ids[i] for i in range(12)}]
    with v23_order.scope():
        joined = v23_order.join_frames(groups, nodes, set())
    assert sorted(sorted(at[s] for s in g) for g in joined) == [list(range(12)), [12, 13, 14, 15]]


def test_only_large_groups_about_no_move_are_divided(monkeypatch):
    from lgref.identify import v23_order
    # of different sizes: two tables that mirror each other would be one group (`join_mirrors`)
    tables = ['%s(%d, %d)' % (t, i, i + 1) for t, size in (('left', 5), ('right', 7)) for i in range(size)]
    nodes, at = _nodes_of('\n'.join(tables))
    whole = [frozenset(n.node_id for n in nodes)]
    with v23_order.scope():
        assert v23_order.divide(whole, nodes, 0) == whole                          # 12 statements: left alone
        monkeypatch.setattr(v23_order, 'LARGE', 12)
        monkeypatch.setattr(v23_order, 'JOINED', 12)
        got = v23_order.divide(whole, nodes, 0)
    assert len(got) > 1 and min(map(len, got)) > 1 and frozenset().union(*got) == whole[0]
    assert not any({at[s] < 5 for s in g} == {True, False} for g in got)


def test_a_statement_that_passes_on_a_helper_needs_most_of_its_rules():
    from lgref.identify import v23, v23_order
    nodes, at = _nodes_of("""
        next(F) :- after(F)
        after(x) :- true(p)
        after(y) :- true(q)
        after(z) :- true(r)
        after(w) :- true(s)
    """)
    ids = {i: s for s, i in at.items()}
    with v23_order.scope():
        attach = v23.attacher(nodes, {0: 'after'})
        half = attach([{ids[1], ids[2]}, {ids[3]}, {ids[4]}])
        most = attach([{ids[1], ids[2], ids[3]}, {ids[4]}])
    assert {ids[0]} in half and {ids[i] for i in range(4)} in most


def test_dividing_a_group_loses_no_statement(monkeypatch):
    """The consensus returns only pieces of two or more: the statements it leaves out must be placed."""
    from lgref.identify import v2, v23_order
    tables = ['%s(%d, %d)' % (t, i, i + 1) for t, size in (('left', 5), ('right', 7)) for i in range(size)]
    nodes, at = _nodes_of('\n'.join(tables))
    ids = {i: s for s, i in at.items()}
    monkeypatch.setattr(v23_order, 'LARGE', 12)
    monkeypatch.setattr(v23_order, 'JOINED', 12)
    monkeypatch.setattr(v2, 'consensus_partition', lambda part, together: [
        [ids[i] for i in range(4)], [ids[i] for i in range(5, 11)]])           # 4 and 11 are left out
    with v23_order.scope():
        got = {frozenset(at[s] for s in g) for g in v23_order.divide([frozenset(at)], nodes, 0)}
    assert got == {frozenset(range(5)), frozenset(range(5, 12))}


@pytest.mark.parametrize('game', ['connect_four', 'peg_solitaire', 'othello4', 'drop_shogi_mini', 'race_dice'])
def test_every_statement_is_in_a_group(game):
    from lgref.bench import catalog
    text = open(catalog.game_path(game)).read()
    nodes, _ = _nodes_of(text)
    assert set().union(*_indexed(text, 'lgref_v23_c3f12l')) == set(range(len(nodes)))


def test_dividing_a_group_keeps_each_definition_whole(monkeypatch):
    """kriegmnk_5_5_4's `line` has 28 cases; a rewording that gives each a helper of its own had cut it into pairs."""
    from lgref.identify import v2, v23_order
    text = '\n'.join('line(W) :- true(cell(%d, W)) & aux%d(W)\naux%d(W) :- true(cell(%d, W))' % (i, i, i, i + 9)
                     for i in range(4)) + '\nleft(1)\nleft(2)\nleft(3)'
    nodes, at = _nodes_of(text)
    ids = {i: s for s, i in at.items()}
    monkeypatch.setattr(v23_order, 'LARGE', 11)
    monkeypatch.setattr(v23_order, 'JOINED', 11)
    monkeypatch.setattr(v2, 'consensus_partition', lambda part, together: [
        [ids[2 * i], ids[2 * i + 1]] for i in range(4)] + [[ids[8], ids[9], ids[10]]])
    with v23_order.scope():
        got = {frozenset(at[s] for s in g) for g in v23_order.divide([frozenset(at)], nodes, 0)}
    assert got == {frozenset(range(8)), frozenset({8, 9, 10})}


def test_a_move_without_a_subject_gives_its_rules_none():
    from lgref.identify import v2, v23_order
    nodes, at = _nodes_of("""
        legal(p, move(queen, X)) :- true(cell(X, queen))
        legal(p, move(bishop, X)) :- true(cell(X, bishop))
        next(armed(Y)) :- does(p, move(K, X)) & true(cell(Y, bishop))
        next(moved(K)) :- does(p, move(K, X))
    """)
    old = {at[s]: k for s, k in v2.rule_keys(nodes, exclusions=True).items()}
    with v23_order.scope():
        new = {at[s]: k for s, k in v2.rule_keys(nodes, exclusions=True).items()}
    assert old[2] == ('move', 'bishop') and old[3] == ('move', None)
    assert new == {0: ('move', 'queen'), 1: ('move', 'bishop'), 2: ('move', None), 3: ('move', None)}


GATHER = """
    state(X) :- mark(X) & frozen(X)
    state(X) :- step(X, X)
    mark(X) :- true(at(X))
    mark(X) :- true(on(X))
    frozen(X) :- true(ice(X))
    frozen(X) :- step(X, X)
    step(1, 2)
    step(2, 3)
    far(X) :- step(X, X)
    first(1)
"""


def test_pieces_one_piece_uses_join_it_but_tables_stay_apart():
    from lgref.identify import v23_order
    nodes, at = _nodes_of(GATHER)
    ids = {i: s for s, i in at.items()}
    users = v23_order.users_in(nodes)
    assert {at[s] for s in users[ids[6]]} == {1, 5, 8} and users[ids[9]] == set()

    def gathered(*pieces):
        got = v23_order.gather([{ids[i] for i in p} for p in pieces], nodes, users)
        return {frozenset(at[s] for s in p) for p in got}
    state, mark, frozen, step = {0, 1}, {2, 3}, {4, 5}, {6, 7}
    assert gathered(state, mark, frozen, step) == {frozenset(range(6)), frozenset(step)}        # a table
    assert gathered(step, frozen, mark, state) == {frozenset(range(6)), frozenset(step)}        # in any order
    assert gathered(state, mark, frozen, step, {8}) == {frozenset(range(6)), frozenset(step), frozenset({8})}


def test_a_lone_piece_goes_to_the_group_that_uses_it(monkeypatch):
    from lgref.identify import v2, v23_order
    nodes, at = _nodes_of("""
        a(1)
        a(2)
        a(3)
        b(1)
        b(2)
        b(3)
        first(1)
        start(X) :- first(X)
        begin :- first(1)
    """)
    ids = {i: s for s, i in at.items()}
    monkeypatch.setattr(v23_order, 'LARGE', 7)
    monkeypatch.setattr(v23_order, 'JOINED', 7)
    monkeypatch.setattr(v2, 'consensus_partition', lambda part, together: [
        [ids[0], ids[1], ids[2]], [ids[3], ids[4], ids[5]]])
    monkeypatch.setattr(v2, 'attach', lambda level, *a, **k: ([set(x) for x in level], [], 0))
    large, user = frozenset(ids[i] for i in range(7)), frozenset({ids[7], ids[8]})

    def divided(groups):
        with v23_order.scope():
            return {frozenset(at[s] for s in g) for g in v23_order.divide(groups, nodes, 0)}
    assert divided([large, user]) == {frozenset({0, 1, 2}), frozenset({3, 4, 5}), frozenset({6, 7, 8})}
    monkeypatch.setattr(v23_order, 'LARGE', 2)                                      # its users' group is divided too
    monkeypatch.setattr(v23_order, 'JOINED', 2)
    monkeypatch.setattr(v2, 'consensus_partition', lambda part, together: [
        [n.node_id for n in part if at[n.node_id] in p] for p in ({0, 1, 2}, {3, 4, 5}, {7, 8})
        if any(at[n.node_id] in p for n in part)])
    assert divided([large, user]) == {frozenset({0, 1, 2}), frozenset({3, 4, 5}), frozenset({6, 7, 8})}
    monkeypatch.setattr(v23_order, 'LARGE', 7)
    monkeypatch.setattr(v23_order, 'JOINED', 7)
    split = [large, frozenset({ids[7]}), frozenset({ids[8]})]                       # two groups use it: left whole
    assert divided(split) == {frozenset(range(7)), frozenset({7}), frozenset({8})}


# ---- the independent review of 2026-12-25 (#653): one test per finding that was repaired

def test_knows_reads_the_relation_it_contains():
    from lgref.identify import v23_order
    from lgref.identify.clauses import normalize
    forms = [n.raw for n in _nodes_of("""
        muddy(X) :- true(dirt(X))
        legal(R, yes) :- role(R) & knows(R, muddy(R))
        legal(R, no) :- role(R) & ~knows(R, muddy(R))
        next(told(X)) :- knows(muddy(X))
    """)[0]]
    plain, named = normalize(forms), None
    with v23_order.scope():
        named = v23_order.category_names(forms)
        nodes = normalize(named)
    assert named[1][3] == ('knows', '?r', ('r:muddy', '?r')) and named[3][2] == ('knows', ('r:muddy', '?x'))
    for old, new in zip(plain, nodes):
        assert {'r:' + b for b in old.body_predicates if b not in ('role',)} == {
            b for b in new.body_predicates if b != 'role'}, old.raw
        assert len(old.knowledge_read) == len(new.knowledge_read)


def test_next_of_a_variable_sets_no_one_fluent():
    from lgref.identify import v23_order
    nodes, _ = _nodes_of('next(F) :- does(p, go(X)) & keep(F)\nnext(at(X)) :- does(p, go(X))\nnext(on) :- true(on)')
    assert [v23_order.fluent(n) for n in nodes] == [None, 'at', 'on']
    lines = ['role(p)', 'next(F) :- stay(F) & keep(F)']
    for i in range(4):
        lines += ['legal(p, go%d(X)) :- true(at(X))' % i, 'next(F) :- does(p, go%d(X)) & keep(F)' % i]
    assert _shared('\n'.join(lines)) == set()


def test_a_helper_two_next_rules_pass_on_still_carries_the_move():
    from lgref.identify import v23, v23_order
    nodes, at = _nodes_of("""
        legal(r, a(X)) :- c(X)
        c(1)
        upd(X) :- does(r, a(X)) & c(X)
        next(p(X)) :- upd(X)
        next(q(X)) :- upd(X)
        sees(r, X) :- does(r, a(X))
    """)
    with v23_order.scope():
        view, _views, aside = v23.analyse(nodes, v23.RULES_C3F12L, with_twins=True)
        keep = [n for n in view if n.index not in aside]
        assert 2 in {at[s] for s in v23_order.carriers(keep)} and 5 not in {at[s] for s in v23_order.carriers(keep)}


def test_a_definition_with_a_statement_in_two_groups_does_not_depend_on_their_order():
    from lgref.identify import cluster, v2, v23_order
    from lgref.identify.graph import ClauseGraph
    nodes, at = _nodes_of("""
        h(X) :- a(X)
        h(X) :- b(X)
        h(X) :- c(X)
        a(X) :- true(k(X))
        a(X) :- true(l(X))
        b(X) :- true(m(X))
        b(X) :- true(n(X))
    """)
    ids = {i: s for s, i in at.items()}
    one, two = {ids[i] for i in (0, 1, 3, 4)}, {ids[i] for i in (0, 2, 5, 6)}

    def whole(groups):
        g = cluster.weighted_graph(ClauseGraph(nodes), v2.WEIGHTS)
        out = v2.definitions_whole([set(x) for x in groups], nodes, set(), g, v2.structural_keys(nodes),
                                   pure_only=True, round6=True)
        return {frozenset(at[s] for s in x) for x in out}
    with v23_order.scope():
        assert whole([one, two]) == whole([two, one])
        assert any({0, 1, 2} <= x for x in whole([one, two]))


def test_the_display_notes_name_the_final_groups():
    from lgref.bench import catalog
    from lgref.bench.experiments import grouping_for
    from lgref.identify import v2
    nodes, _ = _nodes_of(open(catalog.game_path('breakthrough')).read())
    g = grouping_for('lgref_v23_c3f12l', nodes, 0)
    assert g.info['also_used_by'] == v2.also_used_by(nodes, g.groups)
    assert g.info['fact_headings'] == v2.fact_headings(nodes, g.groups)
    assert not any(name.startswith(('f:', 'r:')) for name in g.info['fact_headings'])
    for s, others in g.info['also_used_by'].items():
        assert all(k < len(g.groups) for k in others)


ENDINGS = """
    terminal :- true(pile(0))
    goal(p, 100) :- true(pile(0)) & true(control(p))
    goal(p, 0) :- true(pile(0)) & ~true(control(p))
    legal(p, take) :- true(control(p))
    next(pile(M)) :- does(p, take) & true(pile(N)) & succ(M, N)
"""


@pytest.mark.parametrize('text, groups, want', [
    (ENDINGS, [[0], [1, 2], [3, 4]], [[0, 1, 2], [3, 4]]),
    (ENDINGS.replace('terminal :- true(pile(0))', 'terminal :- true(step(4))'), [[0], [1, 2], [3, 4]],
     [[0], [1, 2], [3, 4]]),                                        # the clock ends the game: another rule
    (ENDINGS, [[0], [1], [2], [3, 4]], [[0], [1], [2], [3, 4]]),     # no group of ending statements
])
def test_a_lone_ending_joins_the_others_if_they_read_the_same(text, groups, want):
    from lgref.identify import v23_order
    nodes, at = _nodes_of(text)
    ids = {i: s for s, i in at.items()}
    with v23_order.scope():
        got = v23_order.place_endings(nodes, [{ids[i] for i in g} for g in groups])
    assert sorted(sorted(at[s] for s in g) for g in got) == want


SEEN = """
    next(seen(S)) :- position(S)
    next(seen(S)) :- true(seen(S))
    position(S) :- true(board(S))
    repeated :- position(S) & true(seen(S))
    lost(P) :- stuck(P)
    stuck(P) :- true(control(P))
    terminal :- repeated
    terminal :- lost(P)
"""


@pytest.mark.parametrize('extra, moved', [
    ('', {3}),
    ('again :- position(S) & true(seen(S))', {3, 8}),                       # a copy: both are the readers
    ('goal(P, 0) :- lost(P) & true(seen(P))', None),                         # an ending reads it too
    ('found(S) :- true(seen(S)) & position(S)', None),                       # a reader about a thing, not the game
    ('late :- true(seen(S)) & true(board(S))', None),                        # a reader that reads something else
])
def test_the_only_readers_of_a_record_join_the_rules_that_keep_it(extra, moved):
    from lgref.identify import v23_order
    nodes, at = _nodes_of(SEEN + extra)
    ids = {i: s for s, i in at.items()}
    keep, end = {0, 1, 2}, {i for i in ids if i > 2}
    with v23_order.scope():
        got = {frozenset(at[s] for s in g) for g in v23_order.place_state_helpers(
            nodes, [{ids[i] for i in keep}, {ids[i] for i in end}])}
    assert got == ({frozenset(keep | moved), frozenset(end - moved)} if moved else {frozenset(keep), frozenset(end)})


def test_a_moves_state_does_not_take_its_readers_in():
    """nim: what reads the pile stays with the ending; only the take move changes the pile."""
    from lgref.identify import v23_order
    nodes, at = _nodes_of("""
        legal(p, take) :- true(pile(N))
        next(pile(M)) :- does(p, take) & true(pile(N)) & succ(M, N)
        empty :- true(pile(0))
        terminal :- empty
        goal(p, 100) :- empty
    """)
    ids = {i: s for s, i in at.items()}
    groups = [frozenset({ids[0], ids[1]}), frozenset({ids[2], ids[3], ids[4]})]
    with v23_order.scope():
        assert set(v23_order.place_state_helpers(nodes, groups)) == set(groups)


PIECES = ''.join('legal(P, move(%s, X)) :- true(at(P, %s, X))\n' % (s, s) for s in ('rook', 'queen', 'king', 'pawn'))


@pytest.mark.parametrize('rule, subject', [
    ('next(tired(P)) :- does(P, move(queen, X))', 'queen'),
    ('next(at(P, queen, X)) :- true(at(P, queen, X)) & ~does(P, move(queen, X))', 'queen'),   # stays unless she moves
    ('next(tired(P)) :- true(tired(P)) & ~does(P, move(queen, X))', None),                    # "unless" alone names nothing
    (('queen', 'queen'), 'queen'),                          # (or (does P (move queen 1)) (does P (move queen 2)))
    (('queen', 'king'), None),
    ('next(at(P, queen, X)) :- true(at(P, queen, X)) & does(P, move(K, Y))', None),
])
def test_a_move_inside_not_or_or_names_its_subject(rule, subject):
    from ggp.infix import parse_infix
    from lgref.identify import v2, v23_order
    from lgref.identify.clauses import normalize
    forms = parse_infix(PIECES + (rule if isinstance(rule, str) else ''))
    if not isinstance(rule, str):
        either = tuple(('does', '?p', ('move', piece, str(i))) for i, piece in enumerate(rule, 1))
        forms = list(forms) + [('<=', ('next', ('tired', '?p')), ('or',) + either)]
    nodes = normalize(forms)
    with v23_order.scope():
        assert v2.rule_keys(nodes, exclusions=True, parts=True)[nodes[-1].node_id] == ('move', subject)


def test_a_variable_under_knows_stays_a_variable():
    from ggp.infix import parse_infix
    from lgref.identify import v23_order
    assert v23_order.category_names(parse_infix('a :- knows(P, X)')) == [('<=', ('r:a',), ('knows', '?p', '?x'))]
    one, two = ('ka(X) :- knows(ann, X)\nkb(%s) :- knows(bob, %s)' % (v, v) for v in 'XY')
    a, b = (v23_order.category_names(parse_infix(t)) for t in (one, two))
    assert repr(a).replace('?x', '?v') == repr(b).replace('?x', '?v').replace('?y', '?v')


def test_a_condition_without_arguments_is_read_alike_in_both_spellings():
    from lgref.identify import v23_order
    from lgref.identify.clauses import normalize
    plain = [('<=', 'full', ('true', ('n', '0'))), ('<=', ('terminal',), 'full'), ('<=', ('goal', 'p', '1'), ('not', 'full'))]
    dressed = [('<=', ('full',), ('true', ('n', '0'))), ('<=', ('terminal',), ('full',)),
               ('<=', ('goal', 'p', '1'), ('not', ('full',)))]
    assert v23_order.category_names(plain) == v23_order.category_names(dressed)
    with v23_order.scope():
        assert all(n.body_predicates == {'r:full'} for n in normalize(v23_order.category_names(plain))[1:])


def test_any_fluent_reads_conclusions_and_conditions_written_as_bare_names():
    from lgref.identify import v23_order
    from lgref.identify.clauses import normalize
    forms = [('<=', 'full', ('true', ('n', '0'))), ('<=', 'full', ('true', '?f')), ('<=', ('q', '?f'), 'full'), ('role', 'p')]
    got = [v23_order.any_fluent(n) for n in normalize(forms)]
    assert got == [(False, False), (False, True), (False, False), (False, False)]


def test_two_facts_that_leave_together_do_not_strand_the_ending():
    from lgref.identify import v23_order
    nodes, at = _nodes_of("""
        next(a(X)) :- true(a(X))
        next(a(1)) :- true(step(2))
        next(b(X)) :- true(b(X))
        next(b(1)) :- true(step(2))
        ra :- true(a(3))
        rb :- true(b(3))
        terminal :- ra & rb & true(step(9))
    """)
    ids = {i: s for s, i in at.items()}
    groups = [frozenset(ids[i] for i in g) for g in ((0, 1), (2, 3), (4, 5, 6))]
    with v23_order.scope():
        assert set(v23_order.place_state_helpers(nodes, groups)) == set(groups)


def test_a_reader_of_any_fluent_keeps_the_fact_where_it_is():
    from lgref.identify import v23_order
    text = """
        next(a(X)) :- true(a(X))
        next(a(1)) :- true(a(2))
        ra :- true(a(3))
        terminal :- ra
        goal(p, 1) :- ra
    """
    for extra, moves in (('', True), ('sees(p, F) :- true(F)', False), ('next(F) :- true(F) & ra', False),
                         ('next(F) :- does(p, M) & after(F, p, M)\nafter(b(1), p, go) :- role(p)', True),   # passes it on
                         ('holds(F) :- true(F)', True), ('odd(F) :- true(F) & true(b(1))', False)):
        nodes, at = _nodes_of(text + extra)
        ids = {i: s for s, i in at.items()}
        groups = [frozenset(ids[i] for i in g) for g in ((0, 1), range(2, len(nodes)))]
        with v23_order.scope():
            got = {frozenset(at[s] for s in g) for g in v23_order.place_state_helpers(nodes, groups)}
        assert (frozenset({0, 1, 2}) in got) == moves, extra


def test_dividing_never_strands_a_statement_tied_between_two_large_groups(monkeypatch):
    """z is a lone piece of the first group whose user is in the second; the second is left whole because of w."""
    from lgref.identify import v2, v23_order
    nodes, at = _nodes_of("""
        a1 :- true(f(1))
        a2 :- a1
        a3 :- a2
        a4 :- a3
        z :- true(f(2))
        b1 :- true(g(1))
        b2 :- b1 & z
        b3 :- b2
        b4 :- b3
        w :- true(g(9))
        c1 :- a1
    """)
    ids = {i: s for s, i in at.items()}
    cut = {(0, 1, 2, 3, 4): [(0, 1), (2, 3), (4,)], (4, 5, 6, 7, 8, 9): [(5, 6), (7, 8, 4), (9,)]}
    monkeypatch.setattr(v23_order, 'LARGE', 4)
    monkeypatch.setattr(v23_order, 'JOINED', 4)
    monkeypatch.setattr(v23_order, 'gather', lambda pieces, part, users: pieces)
    monkeypatch.setattr(v2, 'co_assignment', lambda part, seed=0: None)
    monkeypatch.setattr(v2, 'consensus_partition', lambda part, _: [
        {ids[i] for i in p} for p in cut[tuple(sorted(at[n.node_id] for n in part))]])
    groups = [frozenset(ids[i] for i in g) for g in ((0, 1, 2, 3, 4), (4, 5, 6, 7, 8, 9), (10,))]
    with v23_order.scope():
        assert set(v23_order.divide(groups, nodes, 0)) == set(groups)


FLOCK = """
    legal(P, buy(G)) :- true(coin(P))
    next(coin(P)) :- does(P, buy(G)) & true(rich(P))
    next(flock(P, S)) :- true(flock(P, S)) & ~does(P, buy(sheep)) & ~wolves(P)
    wolves(P) :- true(winter(P))
    next(flock(P, M)) :- wolves(P) & true(flock(P, S)) & less(M, S)
    next(wool(P)) :- true(flock(P, S))
"""


@pytest.mark.parametrize('extra, groups, want', [
    ('', [(0, 1, 2, 3), (4, 5)], [(0, 1), (2, 3, 4, 5)]),                     # the flock and its wolves leave
    ('', [(0, 1, 3), (2, 4, 5)], [(0, 1), (2, 3, 4, 5)]),                     # only the wolves were left behind
    ('goal(P, 1) :- wolves(P)', [(0, 1, 2, 3, 6), (4, 5)], [(0, 1, 3, 6), (2, 4, 5)]),   # something else uses them
    ('', [(0, 1, 2, 3), (4,), (5,)], [(0, 1), (2, 3, 4), (5,)]),
    ('next(flock(P, z)) :- true(spring(P))', [(0, 1, 2, 3), (4, 5), (6,)], None),       # two groups set the flock
    ('', [(0, 2, 3), (1,), (4, 5)], None),                                    # one statement would be left
])
def test_what_stays_unless_a_move_or_something_else_happens(extra, groups, want):
    from lgref.identify import v23_order
    nodes, at = _nodes_of(FLOCK + extra)
    ids = {i: s for s, i in at.items()}
    with v23_order.scope():
        got = v23_order.place_stays(nodes, [frozenset(ids[i] for i in g) for g in groups])
    assert sorted(tuple(sorted(at[s] for s in g)) for g in got) == sorted(want or groups)


def test_what_stays_unless_a_move_happens_stays_with_the_move():
    """"The farms stay unless one is built" is the other half of building: nothing else is denied."""
    from lgref.identify import v23_order
    nodes, at = _nodes_of("""
        legal(P, build(B)) :- true(coin(P))
        next(coin(P)) :- does(P, build(B)) & true(rich(P))
        next(farms(P, N)) :- true(farms(P, N)) & ~does(P, build(farm))
        next(farms(P, M)) :- storm(P) & true(farms(P, N)) & less(M, N)
        storm(P) :- true(winter(P))
    """)
    ids = {i: s for s, i in at.items()}
    groups = [frozenset(ids[i] for i in g) for g in ((0, 1, 2), (3, 4))]
    with v23_order.scope():
        assert set(v23_order.place_stays(nodes, groups)) == set(groups)


LINES = """
    line(W) :- true(cell(1, W)) & true(cell(2, W))
    line(W) :- true(cell(2, W)) & true(cell(3, W))
    goal(red, 100) :- line(r)
    goal(blue, 100) :- line(b)
    open :- true(cell(X, e))
    terminal :- line(r)
    terminal :- line(b)
    terminal :- ~open
"""


@pytest.mark.parametrize('extra, groups, want', [
    # "a line wins" joins "a line ends the game"; what a line is stays apart
    ('', [(0, 1, 2, 3), (4, 5, 6, 7)], [(0, 1), (2, 3, 4, 5, 6, 7)]),
    # one definition would be left alone: nothing moves
    ('', [(0, 2), (1,), (3, 4, 5, 6, 7)], None),
    ('', [(0, 2, 3), (1,), (4, 5, 6, 7)], [(0, 2, 3, 4, 5, 6, 7), (1,)]),      # mostly endings: joined whole
    ('', [(0, 1), (2, 3), (4, 5, 6, 7)], [(0, 1), (2, 3, 4, 5, 6, 7)]),
    # half endings, half facts that only endings use: an ending with two endings, not with one (light_cycles_3p)
    # and what these facts rest on counts (2026-12-27): `won` is a line, so the payoffs by `won` join the ending by a line
    ('won :- line(r)\n lost :- line(b)\n goal(red, 7) :- won\n goal(blue, 7) :- lost\n terminal :- won',
     [(0, 1), (2, 3), (4, 5, 6, 7), (8, 9, 10, 11), (12,)], [(0, 1), (2, 3, 4, 5, 6, 7, 8, 9, 10, 11), (12,)]),
    ('won :- line(r)\n goal(red, 7) :- won\n goal(blue, 7) :- won\n terminal :- won',
     [(0, 1, 2, 3, 4, 5, 6, 7), (8, 9), (10, 11)], [(0, 1), (2, 3, 4, 5, 6, 7), (8, 9), (10, 11)]),
    # two groups of mostly endings that share `line` are one ending
    ('goal(red, 5) :- true(cell(9, z))', [(0, 1), (2, 3, 8), (4, 5, 6, 7)], [(0, 1), (2, 3, 4, 5, 6, 7, 8)]),
    # all endings of the group go together, also one that uses nothing in common
    ('goal(red, 5) :- true(cell(9, z))\n low(X) :- true(cell(X, a))\n low(X) :- true(cell(X, c))',
     [(0, 1, 2, 8, 9, 10), (3, 4, 5, 6, 7)], [(0, 1, 9, 10), (2, 3, 4, 5, 6, 7, 8)]),
    # "the board is not full" is used by endings only, and goes with them; `line` has an argument and stays
    ('', [(0, 1, 4, 5, 6, 7), (2, 3)], [(0, 1), (2, 3, 4, 5, 6, 7)]),          # `open` counts as part of the ending
    # the definition stays apart from most endings as from a few (kriegtictactoe `inline`), also when a few come in
    ('', [(0, 1, 2, 3, 6), (4, 5, 7)], [(0, 1), (2, 3, 4, 5, 6, 7)]),
    ('low(X) :- true(cell(X, a))\n low(X) :- true(cell(X, c))',
     [(0, 1, 2, 3, 6), (4, 5, 7, 8, 9)], [(0, 1), (2, 3, 4, 5, 6, 7, 8, 9)]),   # no ending uses `low`: not set apart
    # a definition spread over the groups that are joined is not cut
    ('line(W) :- true(cell(3, W)) & true(cell(4, W))\n terminal :- line(c)',
     [(0, 1, 2, 3, 6), (4, 5, 7, 8, 9)], [(0, 1, 8), (2, 3, 4, 5, 6, 7, 9)]),
    ('goal(red, 0) :- line(b)\n terminal :- line(c)', [(0, 2, 3, 8), (1, 4, 5, 6, 7, 9)],
     [(0, 1), (2, 3, 4, 5, 6, 7, 8, 9)]),
    # "the board is not full" goes with the endings, also from a group with other endings (found by review)
    ('goal(red, 0) :- line(b)', [(0, 1, 2, 4), (3, 5, 6, 7, 8)], [(0, 1), (2, 3, 4, 5, 6, 7, 8)]),
    # but not if the ending that uses it is not joined
    ('goal(red, 0) :- line(b)\n goal(blue, 0) :- line(r)', [(0, 1, 2, 4), (3, 5, 6, 8, 9), (7,)],
     [(0, 1, 4), (2, 3, 5, 6, 8, 9), (7,)]),
    # one statement that has nothing to do with the endings does not keep the definition with them (found by review)
    ('next(over) :- line(r)\n goal(red, 0) :- line(b)\n goal(blue, 0) :- line(r)', [(0, 1, 2, 3, 8, 9, 10), (4, 5, 6, 7)],
     [(0, 1), (2, 3, 4, 5, 6, 7, 8, 9, 10)]),
    # a definition of rules and facts is not cut
    ('line(z)\n next(over) :- line(r)\n goal(red, 0) :- line(b)\n goal(blue, 0) :- line(r)\n goal(blue, 1) :- line(r)',
     [(0, 1, 2, 3, 8, 9, 10, 11, 12), (4, 5, 6, 7)], [(0, 1, 8), (2, 3, 4, 5, 6, 7, 9, 10, 11, 12)]),
    # whose turn it is stood with the endings: it is no definition they rest on (dobutsu_shogi `unfold_cases`)
    ('legal(P, noop) :- other(P, Q) & true(turn(Q))\n next(turn(Q)) :- other(P, Q) & true(turn(P))\n'
     'other(red, blue)\n other(blue, red)\n goal(P, 0) :- other(P, Q) & line(Q)\n goal(P, 1) :- line(P)\n'
     'goal(P, 2) :- line(P)', [(0, 1), (2, 3, 8, 9, 10, 11, 12, 13, 14), (4, 5, 6, 7)],
     [(0, 1), (2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14)]),
    ('', [(0, 1, 2, 3, 4, 5, 6, 7)], [(0, 1), (2, 3, 4, 5, 6, 7)]),            # also where nothing is joined (2026-12-29)
    ('other :- open', [(0, 1, 4, 5, 6, 7), (2, 3), (8,)], [(0, 1, 4), (2, 3, 5, 6, 7), (8,)]),
    # the players stood with the definition (dropthree without blanks): they do not go along
    ('role(red)\n role(blue)\n goal(P, 50) :- role(P) & line(e)', [(0, 1, 2, 3, 8, 9, 10), (4, 5, 6, 7)],
     [(0, 1), (2, 3, 4, 5, 6, 7, 8, 9, 10)]),
    # no helper in common
    ('low(X) :- true(cell(X, a))\n low(X) :- true(cell(X, c))\n goal(red, 5) :- low(1)',
     [(0, 1), (2, 3, 4, 5, 6, 7), (8, 9, 10)], None),
])
def test_endings_among_definitions_join_the_other_endings(extra, groups, want):
    from lgref.identify import v23_order
    nodes, at = _nodes_of(LINES + extra)
    ids = {i: s for s, i in at.items()}
    with v23_order.scope():
        got = v23_order.join_endings(nodes, [frozenset(ids[i] for i in g) for g in groups])
    assert sorted(tuple(sorted(at[s] for s in g)) for g in got) == sorted(want or groups)


BOARD = """
    index(1)
    index(2)
    occupied(X) :- true(cell(X, C))
    empty(X) :- index(X) & ~occupied(X)
    legal(p, go(X)) :- empty(X)
    next(cell(X, p)) :- does(p, go(X))
    count(N) :- true(cell(N, p))
    goal(p, 100) :- count(2)
"""


@pytest.mark.parametrize('extra, groups, want', [
    # "empty" is a calculation beside the table it uses; "occupied" follows it, in the second round or with it
    ('', [(0, 1, 3), (2, 6, 7), (4, 5)], [(0, 1), (2, 3, 4, 5), (6, 7)]),
    ('', [(0, 1, 2, 3), (4, 5), (6, 7)], [(0, 1), (2, 3, 4, 5), (6, 7)]),
    # something else in the group uses it: it has company
    ('goal(p, 50) :- empty(1)', [(0, 1), (2, 3, 6, 7, 8), (4, 5)], None),
    # users in two groups: no single place
    ('goal(p, 50) :- empty(1)', [(0, 1, 2, 3), (4, 5), (6, 7, 8)], None),
    # a definition that is a whole group is a rule of its own
    ('', [(0, 1), (2, 3), (4, 5), (6, 7)], None),
    # a copy that nothing uses goes along
    ('void(X) :- index(X) & ~occupied(X)', [(0, 1, 2, 3, 8), (4, 5), (6, 7)], [(0, 1), (2, 3, 4, 5, 8), (6, 7)]),
    # a copy with a user of its own goes to that user, not with the original
    ('void(X) :- index(X) & ~occupied(X)\n goal(p, 7) :- void(1)', [(0, 1, 3, 8), (2, 4, 5), (6, 7, 9)],
     [(0, 1), (2, 3, 4, 5), (6, 7, 8, 9)]),
    # no single statement is left behind
    ('', [(0,), (1, 2, 3), (4, 5), (6, 7)], None),
    # an alias nothing uses is neither company nor a user: the definition is still a whole group, and still stays
    ('void(X) :- empty(X)', [(0, 1), (2, 3, 8), (4, 5), (6, 7)], None),
    ('void(X) :- empty(X)', [(0, 1, 2, 3), (4, 5), (6, 7, 8)], [(0, 1), (2, 3, 4, 5), (6, 7, 8)]),
])
def test_helpers_go_where_they_are_used(extra, groups, want):
    from lgref.identify import v23_order
    nodes, at = _nodes_of(BOARD + extra)
    ids = {i: s for s, i in at.items()}
    groups = [frozenset(ids[i] for i in g) for g in groups]
    with v23_order.scope():
        got = v23_order.with_their_users(nodes, groups)
        again = v23_order.with_their_users(nodes, list(reversed(groups)))
    show = [tuple(sorted(at[s] for s in g)) for g in got]
    assert sorted(show) == sorted(want or [tuple(sorted(at[s] for s in g)) for g in groups])
    assert set(map(frozenset, again)) == set(map(frozenset, got))


def test_what_the_endings_rest_on_is_followed_by_name_not_through_near_copies():
    """Found by random programs: `far` is a near-copy of `one`, and only `far` uses the table."""
    text = """
        one(X) :- line(a, X)
        far(X, Y) :- true(cell(5, X, Y)) & line(a, Y) & tab(X, Y)
        line(X, Y) :- true(cell(1, X, Y))
        tab(a, b)
        tab(b, a)
        terminal :- line(a, b)
        terminal :- one(b)
        goal(a, 100) :- one(Y)
        goal(b, 50) :- line(a, b)
        goal(b, 0) :- line(b, b)
        terminal :- ~line(b, a)
        terminal :- line(X, X)
        goal(a, 0) :- line(X, b)
    """
    assert _step('join_endings', text, [(1, 6), (0, 3, 5, 7, 10, 12), (2, 4, 8, 9, 11)]) == \
        [(0, 2), (1, 6), (3, 4, 5, 7, 8, 9, 10, 11, 12)]


def test_copies_are_found_through_copies():
    from lgref.identify import v23_order
    nodes, _at = _nodes_of("""
        one(1)
        uno(1)
        two(X) :- one(X)
        dos(X) :- uno(X)
        six(X) :- one(X) & one(X)
    """)
    defs = {}
    for i, n in enumerate(nodes):
        defs.setdefault(n.head_predicate, set()).add(i)
    rep = v23_order.copies(defs, [n.raw for n in nodes])
    assert rep['one'] == rep['uno'] and rep['two'] == rep['dos'] != rep['six']


def _step(step, text, groups):
    """`step` on the statements of `text` and on `groups` in both orders, as sorted tuples of positions."""
    from lgref.identify import v23_order
    nodes, at = _nodes_of(text)
    ids = {i: s for s, i in at.items()}
    groups = [frozenset(ids[i] for i in g) for g in groups]
    with v23_order.scope():
        got = [getattr(v23_order, step)(nodes, list(gs)) for gs in (groups, groups[::-1])]
    a, b = (sorted(tuple(sorted(at[s] for s in g)) for g in x) for x in got)
    assert a == b
    return a


def test_moves_are_made_at_once_not_one_after_another():
    """Found by review: two helpers leave one group for different groups; whichever went first used to win."""
    text = """
        next(z(X)) :- true(z(X))
        h1(X) :- true(a1(X))
        h2(X) :- true(a2(X))
        next(b1(X)) :- h1(X)
        next(b1(X)) :- true(b1(X))
        next(b2(X)) :- h2(X)
        next(b2(X)) :- true(b2(X))
    """
    assert _step('with_their_users', text, [(0, 1, 2), (3, 4), (5, 6)]) == [(0, 1, 2), (3, 4), (5, 6)]
    more = text + 'next(z(1)) :- true(z(2))'                        # now two statements stay, so both may go
    assert _step('with_their_users', more, [(0, 1, 2, 7), (3, 4), (5, 6)]) == [(0, 7), (1, 3, 4), (2, 5, 6)]


@pytest.mark.parametrize('moves, want', [
    ([({1}, 1), ({1, 2}, 2)], [(0, 3), (4, 5), (1, 2, 6, 7)]),              # the larger set wins
    ([({1, 2}, 1), ({2, 3}, 2)], [(0, 1, 2, 3), (4, 5), (6, 7)]),           # neither holds the other: both stay
    ([({1, 2}, 1), ({2, 3}, 1)], [(0, 1, 2, 3), (4, 5), (6, 7)]),           # together they would leave one behind
    ([({1, 2}, 1), ({3}, 2)], [(0, 3), (1, 2, 4, 5), (6, 7)]),              # ... and the larger one may go
    ([({1}, 1), ({2}, 2)], [(0, 3), (1, 4, 5), (2, 6, 7)]),
    ([({0, 1, 2, 3}, 1)], [(0, 1, 2, 3, 4, 5), (6, 7)]),                    # a whole group may go
    ([({1}, 1), ({1, 2, 3}, 2)], [(0, 2, 3), (1, 4, 5), (6, 7)]),           # a move that stays blocks no other
    ([({1}, 1), ({1}, 1)], [(0, 2, 3), (1, 4, 5), (6, 7)]),                 # the same move twice
])
def test_moved(moves, want):
    from lgref.identify import v23_order
    groups = [frozenset(g) for g in ((0, 1, 2, 3), (4, 5), (6, 7))]
    for ms in (moves, moves[::-1]):
        assert sorted(tuple(sorted(g)) for g in v23_order.moved(groups, ms)) == sorted(want)


STAYS = """
    legal(P, buy(G)) :- true(coin(P))
    next(coin(P)) :- does(P, buy(G)) & true(rich(P))
    wolves(P) :- true(winter(P))
    next(flock(P, S)) :- true(flock(P, S)) & ~does(P, buy(sheep)) & ~wolves(P)
    next(flock(P, S)) :- true(lamb(P, S))
    next(fence(P, S)) :- true(fence(P, S)) & ~does(P, buy(fence)) & ~wolves(P)
    next(fence(P, S)) :- true(tree(P, S))
    next(winter(P)) :- true(cold(P))
"""


def test_a_helper_two_rules_deny_is_not_put_in_two_groups():
    assert _step('place_stays', STAYS, [(0, 1, 2), (3, 4), (5, 6, 7)]) == [(0, 1, 2), (3, 4), (5, 6, 7)]


def test_two_rules_that_leave_for_different_groups_do_not_strand_a_third():
    groups = [(1, 3, 5), (4,), (6,), (0,), (2, 7)]
    assert _step('place_stays', STAYS, groups) == sorted(groups)


def test_a_beaten_move_does_not_beat_another():
    """Found by review: {0} loses to {0, 1} only while {0, 1} is made; {1, 2, 3} beats that one."""
    from lgref.identify import v23_order
    groups = [frozenset(g) for g in ((0, 1, 2, 3, 8, 9), (4, 5), (6, 7), (10, 11))]
    moves = [({0}, 1), ({0, 1}, 2), ({1, 2, 3}, 3)]
    for ms in itertools.permutations(moves):
        got = sorted(tuple(sorted(g)) for g in v23_order.moved(groups, list(ms)))
        assert got == [(0, 4, 5), (1, 2, 3, 10, 11), (6, 7), (8, 9)]


def test_a_move_held_back_does_not_hold_back_its_rival():
    text = """
        a(X) :- true(p(X))
        b(X) :- a(X) & true(p2(X))
        next(z(X)) :- true(z(X))
        a(X) :- true(q(X))
        next(y(X)) :- true(y(X))
        next(w(X)) :- true(w(X))
        next(u(X)) :- b(X)
        next(u(X)) :- true(u(X))
    """
    assert _step('with_their_users', text, [(0, 1, 2), (3, 4, 5), (6, 7)]) == [(0, 1, 2, 3), (4, 5), (6, 7)]


def test_a_helper_follows_a_user_that_moves_in_the_same_round():
    text = """
        d(X) :- true(p(X))
        u(X) :- d(X) & true(q(X))
        next(v(X)) :- u(X)
        next(v(X)) :- true(v(X))
        next(w(X)) :- true(w(X))
    """
    # u cannot leave (w would be alone), so its helper d comes to it
    assert _step('with_their_users', text, [(0, 2, 3), (1, 4)]) == [(0, 1, 4), (2, 3)]
    # with two statements to stay behind, both end with the statement that uses u
    more = text + 'next(w(1)) :- true(w(2))'
    assert _step('with_their_users', more, [(0, 2, 3), (1, 4, 5)]) == [(0, 1, 2, 3), (4, 5)]


TWICE = """
    role(p)
    line(X) :- true(cell(1, X)) & true(cell(2, X))
    zeile(X) :- true(cell(2, X)) & true(cell(1, X))
    size(3)
    groesse(3)
    terminal :- line(x) & size(N)
    goal(p, 100) :- zeile(x) & groesse(N)
    ok(X) :- true(turn(X))
    gut(X) :- true(turn(X))
    legal(p, go(X)) :- ok(X)
    legal(p, stay(X)) :- gut(X)
"""


def _without(text):
    from lgref.identify import v23_order
    nodes, _at = _nodes_of(text)
    return v23_order.without_copies(v23_order.category_names([n.raw for n in nodes]))


def test_a_helper_written_twice_is_read_once():
    new, twin = _without(TWICE)
    assert twin == {2: 1, 4: 3}                 # not 8: each of the two moves states its own condition through a name
    assert new[1] == new[2] or sorted(new[1][2:]) == sorted(new[2][2:])
    assert new[5][2][0] == new[6][2][0] and new[9][2][0] != new[10][2][0]


def test_a_condition_stated_through_a_name_is_shared_once_anything_else_uses_it():
    _new, twin = _without(TWICE + 'goal(p, 50) :- gut(x) & true(done)')
    assert twin == {2: 1, 4: 3, 8: 7}


def test_copies_that_call_the_original_or_each_other_are_found():
    base = """
        less(X, Y) :- succ(X, Y)
        less(X, Y) :- succ(X, Z) & less(Z, Y)
        succ(1, 2)
        even(X) :- half(X, Y) & odd(Y)
        odd(X) :- half(X, Y) & even(Y)
        terminal :- less(1, 2) & even(1) & true(on)
        goal(p, 100) :- weniger(1, 2) & gerade(1) & true(off)
    """
    for call in ('less(Z, Y)', 'weniger(Z, Y)'):
        _new, twin = _without(base + """
            weniger(X, Y) :- succ(X, Y)
            weniger(X, Y) :- succ(X, Z) & {}
            gerade(X) :- half(X, Y) & ungerade(Y)
            ungerade(X) :- half(X, Y) & gerade(Y)
        """.format(call))
        assert twin[7] == 0 and twin[8] == 1 and {9, 10, 4} <= set(twin)


def test_a_copied_chain_of_names_is_one_chain():
    """Found by review: `free` and `free2` had one caller each, so they stayed two and `option` got two rules."""
    _new, twin = _without("""
        free(X) :- true(open(X)) & true(lit(X))
        free2(X) :- true(open(X)) & true(lit(X))
        option(X) :- free(X)
        option2(X) :- free2(X)
        legal(p, go(X)) :- option(X) & true(control(p))
        terminal :- option2(x) & true(done)
    """)
    assert twin == {1: 0, 3: 2}
    # two chains, each stated for one rule alone, stay two chains
    _new, twin = _without("""
        free(X) :- true(open(X)) & true(lit(X))
        free2(X) :- true(open(X)) & true(lit(X))
        option(X) :- free(X)
        option2(X) :- free2(X)
        legal(p, go(X)) :- option(X)
        legal(p, stay(X)) :- option2(X)
    """)
    assert twin == {}


def test_one_rule_written_twice_is_one_caller():
    """Found by review: `free` had two callers then, so two unrelated names became one."""
    base = """
        free(X) :- true(open(X)) & true(lit(X))
        free2(X) :- true(open(X)) & true(lit(X))
        legal(p, go(X)) :- {}(X)
        legal(p, stay(X)) :- free2(X)
    """
    assert _without(base.format('free'))[1] == {}
    assert _without(base.format('free') + 'legal(p, go(Y)) :- free(Y)')[1] == {4: 2}
    chain = base.format('opt') + """
        legal(p, run(X)) :- {}(X)
        opt(X) :- free(X)
    """
    assert _without(chain.format('opt'))[1] == {}
    # `opt` and `opt3` now each state one rule's own condition, so they stay two, and `free` and `free2` too
    assert _without(chain.format('opt3') + 'opt3(X) :- free(X)')[1] == {}


def test_repeated_statements_are_read_once():
    _new, twin = _without("""
        a(X) :- true(on(X)) & true(up(X))
        a(X) :- true(up(X)) & true(on(X))
        b(X) :- true(on(X)) & true(up(X))
        init(on(1))
        init(on(1))
        terminal :- a(1) & true(done)
        goal(p, 100) :- b(1) & true(won)
    """)
    assert twin == {1: 0, 2: 0, 4: 3}


def test_an_experiment_deletes_a_rule_with_its_copies():
    """Found by review: the copies were in the groups but in no candidate, so a deleted rule lived on in its copy."""
    from lgref.bench import catalog, methods, rewrites
    from lgref.identify.clauses import normalize
    from ggp.infix import parse_infix
    with open(catalog.game_path('tictactoe')) as handle:
        forms = parse_infix(handle.read())
    plain = methods.lgref_v23_c3f12l(normalize(forms))
    new, _origin = rewrites.duplicate(forms)
    new.append(next(f for f in new if f[0] == 'init'))
    got = methods.lgref_v23_c3f12l(normalize(new))
    groups, setup = set(got.groups), frozenset(got.info['setup'])
    shown = {c.core for c in got.candidates if c.level == 'display'}
    assert setup in groups and len(setup) == len(plain.info['setup']) + 1
    assert shown == groups - {setup}
    assert set().union(*(c.core for c in got.candidates)) | setup == set(got.node_ids)
    assert len(got.candidates) == len(plain.candidates) and len(got.contexts) == len(plain.contexts)
    assert {g for g, _shared in got.contexts[-1]} == groups


@pytest.mark.parametrize('game', ['tictactoe', 'corridor', 'kriegtictactoe', 'light_cycles_3p'])
def test_experiments_on_a_game_with_copies_are_those_on_the_game(game):
    """Found by review: one copy could be deleted while the other lived on (tictactoe had 52 experiments, not 51).
    Also with the whole file written twice. All 18 games: tools/plan/v23audit/copies_check.py."""
    from lgref.bench import catalog, interventions, methods, rewrites
    from lgref.identify.clauses import normalize
    from ggp.infix import parse_infix
    with open(catalog.game_path(game)) as handle:
        forms = parse_infix(handle.read())
    new, origin = rewrites.duplicate(forms)

    def made(forms, source):
        nodes = normalize(forms)
        at = {n.node_id: source(i) for i, n in enumerate(nodes)}
        got = interventions.build(nodes, methods.lgref_v23_c3f12l(nodes))
        return sorted((sorted({at[s] for s in x.removed}), sorted({at[s] for s in x.relaxed})) for x in got)
    want = made(forms, lambda i: i)
    assert made(new, lambda i: min(origin[i])) == want
    assert made(forms + forms, lambda i: i % len(forms)) == want


def test_notes_of_a_game_with_copies():
    from lgref.bench import catalog, methods, rewrites
    from lgref.identify.clauses import normalize
    from ggp.infix import parse_infix
    with open(catalog.game_path('tictactoe')) as handle:
        forms = parse_infix(handle.read())
    plain = methods.lgref_v23_c3f12l(normalize(forms))
    new, origin = rewrites.duplicate(forms)
    nodes = normalize(new)
    got = methods.lgref_v23_c3f12l(nodes)
    assert not plain.info.get('copies')
    names = {n for n in got.info['copies'] if n.endswith('_dup')}
    assert names and all(got.info['copies'][n] == got.info['copies'].get(n[:-4], n[:-4]) for n in names)
    old = {n.node_id: i for i, n in enumerate(normalize(forms))}
    source = {n.node_id: min(origin[i]) for i, n in enumerate(nodes)}
    want = {old[s] for s in plain.info['shared_apart']}
    assert {source[s] for s in got.info['shared_apart']} == want
    assert set(got.info['shared_apart']) == {s for s, i in source.items() if i in want}


def test_a_move_that_only_follows_a_circle_is_made():
    groups = [frozenset(g) for g in ('axyz', 'bpqr', 'cde')]
    moves = [({'a'}, 1, {'b'}), ({'b'}, 0, {'a'}), ({'c'}, 0, {'a'})]
    for ms in itertools.permutations(moves):
        assert v23_order._following(groups, list(ms)) == [(frozenset('c'), 0)]


def test_helpers_that_follow_each_other_stay():
    """A move more or less elsewhere decides nothing (found by review: the number of moves did)."""
    groups = [frozenset(g) for g in ('ax', 'by', 'cde', 'fgh')]
    circle = [({'a'}, 1, {'b'}), ({'b'}, 0, {'a'})]
    for more in ([], [({'c'}, 3, {'f'})]):
        for ms in (circle + more, more + circle[::-1]):
            got = {m[0] for m in v23_order._following(groups, ms)}
            assert got == {frozenset(d) for d, _h, _use in more}


def test_nothing_is_renamed_without_copies():
    from lgref.identify import v23_order
    nodes, _at = _nodes_of('role(p)\n line(X) :- true(cell(1, X))\n terminal :- line(x)')
    forms = v23_order.category_names([n.raw for n in nodes])
    assert v23_order.without_copies(forms) == (forms, {})


@pytest.mark.parametrize('game', ['tictactoe', 'nim', 'corridor'])
def test_writing_a_helper_twice_changes_no_group(game):
    """Each copy is with its original, and everything else is where it was."""
    from lgref.bench import catalog, methods, rewrites
    from lgref.identify.clauses import normalize
    from ggp.infix import parse_infix
    with open(catalog.game_path(game)) as handle:
        forms = parse_infix(handle.read())
    a = normalize(forms)
    new, origin = rewrites.duplicate(forms)
    b = normalize(new)
    assert len(b) > len(a)
    where = {n.node_id: i for i, n in enumerate(a)}
    source = {n.node_id: min(origin[i]) for i, n in enumerate(b)}
    want = {frozenset(where[s] for s in g) for g in methods.lgref_v23_c3f12l(a).groups}
    got = methods.lgref_v23_c3f12l(b)
    assert {frozenset(source[s] for s in g) for g in got.groups} == want
    assert sorted(s for g in got.groups for s in g) == sorted(got.node_ids) == sorted(n.node_id for n in b)


def test_copies_do_not_depend_on_how_names_sort():
    from lgref.identify import v23_order
    for a, e, b in (('p', 'e', 'q'), ('a', 'm', 'z'), ('z', 'm', 'a'), ('b', 'a', 'c')):
        nodes, _at = _nodes_of("""
            {0}(X, Y) :- {1}(X, Y)
            {0}(X, Y) :- {1}(X, Z) & {0}(Z, Y)
            {2}(X, Y) :- {1}(X, Y)
            {2}(X, Y) :- {1}(X, Z) & {2}(Z, Y)
            {1}(1, 2)
        """.format(a, e, b))
        defs = {}
        for i, n in enumerate(nodes):
            defs.setdefault(n.head_predicate, set()).add(i)
        rep = v23_order.copies(defs, [n.raw for n in nodes])
        assert rep[a] == rep[b] != rep[e]


def test_an_explicit_and_is_no_different():
    from lgref.identify import v23_order
    a, b, c = ('true', ('x', '1')), ('p', '?x'), ('not', ('q', '?x'))
    plain = [('<=', ('r', '?x'), a, b, c)]
    for body in ([('and', a, b, c)], [a, ('and', b, c)], [('and', a, ('and', b, c))]):
        assert v23_order.category_names([('<=', ('r', '?x')) + tuple(body)]) == v23_order.category_names(plain)


def test_nested_connectives_are_no_different():
    from lgref.identify import v23_order
    a, b, c = ('true', ('x', '1')), ('p', '?x'), ('q', '?x')

    def read(*body):
        return v23_order.category_names([('<=', ('r', '?x')) + body])
    assert read(('or', ('and', a, ('and', b, c)), a)) == read(('or', ('and', a, b, c), a))
    assert read(('or', a, ('or', b, c))) == read(('or', a, b, c))
    assert read(('or', ('and', b), c)) == read(('or', b, c))
    assert read(('or', a), b) == read(a, b)
    assert read(('not', ('or', b)), a) == read(('not', b), a)
    assert read(('or', a, b)) != read(a, b)


def test_a_mere_name_is_no_base_and_no_variant():
    """`empty` is no version of `line`, which only names the table `index` (found in othello4, share_condition)."""
    from lgref.identify import clauses as c, v23_order
    text = """
        line(X) :- index(X)
        empty(X, Y) :- ~full(X, Y) & index(X) & index(Y)
        full(X, Y) :- true(cell(X, Y, C))
        full_but(X, Y, Z) :- true(cell(X, Y, C)) & distinct(X, Z)
        index(1)
    """
    nodes, _at = _nodes_of(text)
    forms = v23_order.category_names([n.raw for n in nodes])
    with v23_order.scope():
        assert c.detect_predicate_aliases(forms) == {'r:full_but': 'r:full'}


@pytest.mark.parametrize('args, body, want', [
    (('?x', '?y'), ('p', '?y', '?x'), True),
    (('?x',), ('true', ('f', '?x')), True),
    (('?p', '?x'), ('does', '?p', ('go', '?x')), True),
    (('?p', '?x'), ('legal', '?p', ('go', '?x')), True),
    ((), ('true', ('f',)), True),
    (('?x',), ('p', '?x', '1'), False),                 # a case of p
    (('?x',), ('p', '?x', '?x'), False),                # another case of p
    (('?x',), ('p', '?x', '?y'), False),                # some p
    (('?x', '?x'), ('p', '?x'), False),
    (('?x',), ('not', ('p', '?x')), False),
])
def test_only_a_name(args, body, want):
    from lgref.identify import clauses as c
    assert c._only_a_name([(args, (body,))]) is want
    assert not c._only_a_name([(args, (body,)), (args, (body,))])
    assert not c._only_a_name([(args, (body, ('q', '?x')))])


def test_joined_pieces_stay_smaller_than_what_was_divided(monkeypatch):
    """The Royal Chess endgame rule (seed 0) came back whole from ten pieces: a group of 43."""
    nodes, at = _nodes_of("""
        next(a(X)) :- true(a(X)) & few(X)
        next(b(X)) :- true(b(X)) & few(X)
        next(c(X)) :- true(c(X)) & few(X)
        few(X) :- sum(X) & true(a(X))
        few(X) :- true(b(X)) & sum(X)
        sum(X) :- plus(X) & true(c(X))
        plus(X) :- true(a(X)) & true(c(X))
    """)
    ids = {i: s for s, i in at.items()}
    pieces = [frozenset(ids[i] for i in p) for p in ((0, 1, 2), (3, 4), (5,), (6,))]
    users = v23_order.users_in(nodes)

    def joined(large, order=1):
        monkeypatch.setattr(v23_order, 'LARGE', large)
        monkeypatch.setattr(v23_order, 'JOINED', large)
        return sorted(tuple(sorted(at[s] for s in p)) for p in v23_order.gather(pieces[::order], nodes, users))
    assert joined(30) == [(0, 1, 2, 3, 4, 5, 6)]
    for order in (1, -1):               # the join of the largest piece, `few` with the rules, is left out
        assert joined(7, order) == [(0, 1, 2), (3, 4, 5, 6)]
        assert joined(2, order) == [(0, 1, 2), (3, 4), (5,), (6,)]


def test_only_joins_into_the_large_part_are_left_out(monkeypatch):
    """Found by review: x joins y and y a large table of rules; x and y stayed apart though they fit together."""
    monkeypatch.setattr(v23_order, 'LARGE', 6)
    monkeypatch.setattr(v23_order, 'JOINED', 6)
    nodes, at = _nodes_of("""
        x(X) :- true(a(X)) & true(b(X))
        y(X) :- x(X) & true(c(X))
        next(a(X)) :- y(X) & true(a(X))
        next(b(X)) :- y(X) & true(b(X))
        next(c(X)) :- true(c(X)) & true(a(X))
        next(d(X)) :- true(d(X)) & true(a(X))
    """)
    ids, users = {i: s for s, i in at.items()}, v23_order.users_in(nodes)
    pieces = [frozenset(ids[i] for i in p) for p in ((0,), (1,), (2, 3, 4, 5))]
    for order in itertools.permutations(pieces):
        got = sorted(tuple(sorted(at[s] for s in p)) for p in v23_order.gather(list(order), nodes, users))
        assert got == [(0, 1), (2, 3, 4, 5)]


@pytest.mark.parametrize('sizes, used_by, want', [
    # found by review: x (1) is used by a (1), and a and b (5) use only each other; x and a fit together
    ([1, 1, 5], {0: 1, 1: 2, 2: 1}, [(0, 1), (2,)]),
    # the large piece at the start of a chain keeps nothing else apart
    ([5, 1, 1], {0: 1, 1: 2}, [(0,), (1, 2)]),
    # what is left out is tried again with the pieces joined so far
    ([1] * 12, {i: i + 1 for i in range(11)}, [(0, 1, 2, 3, 4), (5, 6, 7, 8, 9), (10, 11)]),
    # two equal pieces of which only one would fit: a tie, and no arbitrary pick
    ([2, 2, 2], {0: 2, 1: 2}, [(0,), (1,), (2,)]),
    ([3], {}, [(0,)]),
    ([], {}, []),
])
def test_a_join_that_can_never_fit_keeps_no_other_join_out(monkeypatch, sizes, used_by, want):
    monkeypatch.setattr(v23_order, 'LARGE', 6)
    monkeypatch.setattr(v23_order, 'JOINED', 6)
    Node = collections.namedtuple('Node', 'node_id head_kind')
    pieces = [frozenset('%d_%d' % (k, i) for i in range(n)) for k, n in enumerate(sizes)]
    users = {s: set() for p in pieces for s in p}
    for a, b in used_by.items():
        users['%d_0' % a].add('%d_0' % b)
    nodes = [Node(s, 'derived') for p in pieces for s in p]
    for order in (pieces, pieces[::-1]):
        got = v23_order.gather(order, nodes, users)
        assert sorted(tuple(sorted({int(s.split('_')[0]) for s in p})) for p in got) == want


def test_an_unused_copy_decides_nothing():
    """Found by review: a third copy that nothing uses made two names one."""
    text = """
        won(X) :- true(a(X)) & true(b(X))
        won2(X) :- true(a(X)) & true(b(X))
        terminal :- won(x)
        goal(p, 50) :- won2(x)
    """
    assert _without(text)[1] == {}
    assert _without(text + 'won3(X) :- true(a(X)) & true(b(X))')[1] == {}


def test_merged_groups_keep_the_notes_on_copies():
    """Found by review: at an equal group count, one copy could be deleted without the other."""
    from lgref.bench import catalog, equal_count, interventions, methods, rewrites
    from lgref.identify.clauses import normalize
    from ggp.infix import parse_infix
    with open(catalog.game_path('light_cycles_3p')) as handle:
        forms = parse_infix(handle.read())
    new, origin = rewrites.duplicate(forms)

    def made(forms, source):
        nodes = normalize(forms)
        at = {n.node_id: source(i) for i, n in enumerate(nodes)}
        g = methods.lgref_v23_c3f12l(nodes)
        got = equal_count.merged_grouping(g, nodes, len(equal_count.displayed(g)))
        return sorted((sorted({at[s] for s in x.removed}), sorted({at[s] for s in x.relaxed}))
                      for x in interventions.build(nodes, got))
    assert made(new, lambda i: min(origin[i])) == made(forms, lambda i: i)


def test_two_tests_that_only_bind_each_other_are_not_both_lifted():
    """Old bug, found by review: `r(X) :- a(X) & b(X)` became the fact `r(X)`."""
    from lgref.identify import cluster
    from lgref.identify.graph import ClauseGraph
    text = """
        a(X) :- true(p(X)) & true(on)
        b(X) :- true(q(X)) & true(on)
        next(p(X)) :- true(p(X))
        r(X) :- {}
        legal(w, go(X)) :- r(X)
        s(1)
    """
    for body, guards in (('a(X) & b(X)', ()), ('a(X) & b(X) & s(X)', ('a', 'b')), ('s(X) & a(X)', ('a',)),
                         ('a(X) & ~b(X)', ('b',)), ('s(X) & ~b(X)', ('b',))):
        nodes, at = _nodes_of(text.format(body))
        ids = {i: s for s, i in at.items()}
        core, rest = frozenset(ids[i] for i in (0, 1, 2)), frozenset(ids[i] for i in (3, 4, 5))
        rule = v2.OwnershipIndex(nodes).split(core, frozenset(), [(core, frozenset()), (rest, frozenset())])
        old = cluster.assign_ownership([cluster.CandidateRule('R1', core, frozenset(), ClauseGraph(nodes))],
                                       ClauseGraph(nodes))[0]
        assert rule.guard_predicates == old.guard_predicates == guards, body


def test_pieces_that_use_only_each_other_join_beside_a_large_one(monkeypatch):
    """Found by review: a large piece that joins one of the two kept them apart."""
    monkeypatch.setattr(v23_order, 'LARGE', 6)
    monkeypatch.setattr(v23_order, 'JOINED', 6)
    nodes, at = _nodes_of("""
        x(X) :- y(X) & true(b(X))
        y(X) :- x(X) & true(c(X))
        z(X) :- true(a(X)) & true(b(X))
        z(X) :- true(c(X)) & true(b(X))
        z(X) :- true(a(X)) & true(c(X))
        z(X) :- true(d(X)) & true(c(X))
        x(X) :- z(X) & true(e(X))
    """)
    ids, users = {i: s for s, i in at.items()}, v23_order.users_in(nodes)
    pieces = [frozenset(ids[i] for i in p) for p in ((0, 6), (1,), (2, 3, 4, 5))]
    for order in itertools.permutations(pieces):
        got = sorted(tuple(sorted(at[s] for s in p)) for p in v23_order.gather(list(order), nodes, users))
        assert got == [(0, 1, 6), (2, 3, 4, 5)]


def test_a_copy_of_a_refused_guard_refuses_no_other():
    """Found by review: with b written once `e` is lifted, with a copy of `a` it was not."""
    text = """
        a(X) :- true(p(X)) & true(on)
        b(X) :- true(q(X)) & true(on)
        e(X) :- true(r(X)) & true(on)
        s(X) :- a(X) & b(X)
        next(z) :- {}(X) & e(X) & ~b(X) & true(z)
    """
    for call, more, copies in (('a', '', {}), ('a2', 'a2(X) :- true(p(X)) & true(on)', {'a2': 'a'})):
        nodes, at = _nodes_of(text.format(call) + more)
        ids = {i: s for s, i in at.items()}
        core = frozenset(ids[i] for i in (0, 1, 2, 5) if i in ids)
        rest = frozenset(ids[i] for i in (3, 4))
        rule = v2.OwnershipIndex(nodes, {'copies': copies}).split(core, frozenset(),
                                                                  [(core, frozenset()), (rest, frozenset())])
        assert rule.guard_predicates == ('e',), call
