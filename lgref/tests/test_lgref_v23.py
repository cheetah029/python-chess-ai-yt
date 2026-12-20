"""LGREF V2.3 amendment 1, the value-flow reading (#532): hand-built
cases with known answers, switch-off checks, and V2.3 = V2.2 wherever
nothing has a view (lgref-v23-declaration.md)."""

import pytest

from ggp.infix import parse_infix

from lgref.bench import catalog, methods
from lgref.bench import rewrites as R
from lgref.identify import v23
from lgref.identify.clauses import load, normalize

DEV = ('tictactoe', 'nim', 'corridor', 'breakthrough5', 'othello4',
       'dropthree', 'montyhall', 'homestead')


def _nodes(text):
    return normalize(parse_infix(text))


def _game(*lines):
    return '\n'.join(lines) + '\n'


def _src(node):
    return getattr(node, 'original_raw', node.raw)


def _by_index(nodes):
    return {n.index: n for n in nodes}


TTT = open(catalog.game_path('tictactoe')).read()


def _form_a(text):
    forms = parse_infix(text)
    new, _p = R.rewrite('successor_relation', forms)
    return normalize(new), new


def test_form_a_transition_reads_its_action_and_writes_its_fluent():
    nodes, forms = _form_a(TTT)
    view, views = v23.semantic_view(nodes)
    after = [i for i, f in enumerate(forms) if f[0] == '<='
             and f[1][0] == 'after' and f[1][2] == 'xplayer'
             and isinstance(f[1][3], tuple) and f[1][3][0] == 'mark'
             and f[1][1][3] == 'x']
    assert after
    node = _by_index(view)[after[0]]
    assert node.head_kind == 'fluent_write'
    assert node.fluents_written == {'cell'}
    assert node.actions_read == {'mark'}
    assert node.node_id == _by_index(nodes)[after[0]].node_id   # identity
    assert node.original_raw == forms[after[0]]                 # text


def test_frame_rule_through_the_bridge_reads_no_action():
    """A frame axiom (no does) written through the bridge must not take
    the bridge's move variable for an action."""
    nodes, forms = _form_a(TTT)
    view, views = v23.semantic_view(nodes)
    assert views
    for node in view:
        if node.index in views:
            assert not any(a.startswith('?') for a in node.actions_read), \
                node


CHAIN = _game(
    'role(r)', 'init(g(0))', 'succ(0,1)', 'succ(1,2)',
    'legal(r,m(Y)) :- true(g(X)) & succ(X,Y)',
    'next(g(Y)) :- a(Y)',
    'a(Y) :- b(Y)',
    'b(Y) :- does(r,m(Y))',
    'terminal :- true(g(2))', 'goal(r,100)')


def test_two_deep_stub_chain():
    nodes = _nodes(CHAIN)
    view, views = v23.semantic_view(nodes)
    b = [n for n in view if _src(n)[0] == '<=' and _src(n)[1][0] == 'b'][0]
    assert b.head_kind == 'fluent_write' and b.fluents_written == {'g'}
    assert b.actions_read == {'m'}


def test_a_stub_with_its_own_condition_is_not_a_pass_through():
    text = CHAIN.replace('next(g(Y)) :- a(Y)',
                         'next(g(Y)) :- true(g(X)) & a(Y)')
    _view, views = v23.semantic_view(_nodes(text))
    assert views == {}


def test_the_guard_a_relation_also_called_elsewhere_keeps_its_reading():
    text = CHAIN.replace('goal(r,100)', 'goal(r,100) :- a(2)')
    view, views = v23.semantic_view(_nodes(text))
    a_rules = [i for i, n in enumerate(view)
               if _src(n)[0] == '<=' and _src(n)[1][0] == 'a']
    assert not set(a_rules) & set(views)


THREADED = _game(
    'role(a)', 'init(n(0))', 'succ(0,1)', 'succ(1,2)',
    'legal(a,inc) :- true(n(X)) & succ(X,Y)', 'legal(a,stay)',
    'stepped(Y,R,M) :- true(n(X)) & succ(X,Y)',
    'next(n(Y)) :- does(R,M) & stepped(Y,R,M) & true(n(Z))',
    'next(n(X)) :- true(n(X)) & does(a,stay)',
    'terminal :- true(n(2))', 'goal(a,100)')


def test_rule_two_move_carrying_relation():
    view, views = v23.semantic_view(_nodes(THREADED))
    stepped = [n for n in view if _src(n)[0] == '<='
               and _src(n)[1][0] == 'stepped'][0]
    assert stepped.index in views
    assert any(g[0] == 'does' for g in views[stepped.index][0][2:])


COPY = _game(
    'role(a)', 'init(n(0))', 'succ(0,1)', 'succ(1,2)',
    'legal(a,inc(Y)) :- true(n(X)) & succ(X,Y)',
    'next(n(Y)) :- does(a,inc(Y))',
    'cand(n(Y),a,inc(Y)) :- legal(a,inc(Y))',
    'terminal :- true(n(2))', 'goal(a,100)')


def test_rule_three_unused_transition_copy():
    view, views = v23.semantic_view(_nodes(COPY))
    cand = [n for n in view if _src(n)[0] == '<='
            and _src(n)[1][0] == 'cand'][0]
    assert cand.head_kind == 'fluent_write'
    assert cand.fluents_written == {'n'} and cand.actions_read == {'inc'}


@pytest.mark.parametrize('game', ('tictactoe', 'nim', 'corridor',
                                  'breakthrough5', 'othello4', 'dropthree',
                                  'montyhall'))
def test_no_view_means_v22_exactly(game):
    nodes = load(catalog.game_path(game))
    view, views = v23.semantic_view(nodes)
    assert views == {} and view is nodes
    a, b = methods.lgref_v22(nodes), methods.lgref_v23_r1(nodes)
    assert sorted(map(sorted, a.groups)) == sorted(map(sorted, b.groups))


def test_homestead_original_has_one_stub_and_why():
    """The one place the reading changes on an ORIGINAL dev game:
    homestead's `next(built(P, B)) :- does(P, build(B)) & once(B)` is a
    pass-through stub and `once` is called nowhere else, so its six
    facts are read as the transitions they define."""
    forms = parse_infix(open(catalog.game_path('homestead')).read())
    views = v23.view_forms(forms)
    assert {forms[i][0] if not forms[i][0] == '<=' else None
            for i in views} == {'once'}
    assert len(views) == 6


@pytest.mark.parametrize('rule,builder', [
    ('stubs', lambda: _form_a(TTT)[0]),
    ('moves', lambda: _nodes(THREADED)),
    ('copies', lambda: _nodes(COPY))])
def test_switching_a_rule_off_removes_its_views(rule, builder):
    nodes = builder()
    on, with_rule = v23.semantic_view(nodes)
    off, without = v23.semantic_view(nodes, rules=tuple(
        r for r in v23.RULES if r != rule))

    def reading(view):
        return {(n.index, n.head_kind, frozenset(n.actions_read))
                for n in view}
    assert with_rule and reading(on) != reading(off)
    if rule == 'stubs':        # the transitions are no longer read as such
        def writes(view):
            return sum(n.head_kind == 'fluent_write' for n in view)
        assert writes(off) < writes(on)


def test_scrambled_description_gets_the_same_views():
    forms = parse_infix(TTT)
    a_forms, _p = R.rewrite('successor_relation', forms)
    b_forms, _p = R.rewrite('scramble', a_forms)
    assert sorted(v23.view_forms(a_forms)) == sorted(
        v23.view_forms(b_forms))


def test_v23_is_registered_and_v22_unchanged():
    assert 'lgref_v23_r1' in methods.V2_METHODS
    assert methods.V2_METHODS['lgref_v22'] is methods.lgref_v22


# ---- amendment 2 (lgref_v23_r2) -------------------------------------------

def test_plumbing_is_left_out_and_reattached_to_its_callee():
    nodes, forms = _form_a(TTT)
    view, views, plumbing = v23.analyse(nodes)
    bridge = [i for i, f in enumerate(forms) if f[0] == '<='
              and f[1][0] == 'next']
    assert bridge and set(bridge) <= set(plumbing)
    grouping = methods.lgref_v23_r2(nodes)
    member = grouping.membership()
    assert all(len(member[n.node_id]) == 1 for n in nodes)
    by_id = {n.index: n.node_id for n in nodes}
    callee = [i for i, f in enumerate(forms) if f[0] == '<='
              and f[1][0] == plumbing[bridge[0]]]
    group = next(iter(member[by_id[bridge[0]]]))
    assert any(group in member[by_id[i]] for i in callee)


def test_plumbing_is_in_no_pool_candidate():
    nodes, forms = _form_a(TTT)
    _view, _views, plumbing = v23.analyse(nodes)
    grouping = methods.lgref_v23_r2(nodes)
    ids = {n.node_id for n in nodes if n.index in plumbing}
    pool = grouping.candidates[:grouping.info['n_pool']]
    assert not any(ids & set(c.core) for c in pool)


def test_duplicate_does_not_change_what_is_viewed_othello():
    forms = parse_infix(open(catalog.game_path('othello4')).read())
    new, _p = R.rewrite('duplicate', forms)
    assert v23.view_forms(forms, v23.RULES_R2) == {}
    assert v23.view_forms(new, v23.RULES_R2) == {}
    assert v23.view_forms(new, v23.RULES) != {}    # r1's guard: it did


def test_identical_up_to_name_including_a_recursive_copy():
    forms = parse_infix(_game(
        'reach(X,Y) :- edge(X,Y)', 'reach(X,Z) :- edge(X,Y) & reach(Y,Z)',
        'copy(X,Y) :- edge(X,Y)', 'copy(X,Z) :- edge(X,Y) & reach(Y,Z)',
        'other(X,Y) :- edge(Y,X)', 'edge(1,2)'))
    classes = v23.same_up_to_name(forms)
    assert classes['reach'] == {'reach', 'copy'}
    assert classes['other'] == {'other'}


def test_a_variable_is_not_an_action_in_v23_only():
    for game, sid in (('kuhnpoker', 'sees#28'), ('leducholdem', 'sees#70')):
        nodes = load(catalog.game_path(game))
        old = {n.node_id: n for n in nodes}[sid]
        assert any(a.startswith('?') for a in old.actions_read)   # V2.2
        view, _v, _p = v23.analyse(nodes)
        new = {n.node_id: n for n in view}[sid]
        assert not any(a.startswith('?') for a in new.actions_read)
        off, _v, _p = v23.analyse(nodes, tuple(
            r for r in v23.RULES_R2 if r != 'varmove'))
        assert off is nodes


@pytest.mark.parametrize('game', ('tictactoe', 'nim', 'corridor',
                                  'breakthrough5', 'othello4', 'dropthree',
                                  'montyhall'))
def test_r2_is_v22_where_nothing_changes(game):
    nodes = load(catalog.game_path(game))
    view, views, plumbing = v23.analyse(nodes)
    assert view is nodes and not views and not plumbing
    a, b = methods.lgref_v22(nodes), methods.lgref_v23_r2(nodes)
    assert sorted(map(sorted, a.groups)) == sorted(map(sorted, b.groups))


def test_switching_plumbing_off_keeps_the_bridge_in_the_graph():
    nodes, forms = _form_a(TTT)
    _v, _views, plumbing = v23.analyse(nodes)
    _v, _views, none = v23.analyse(nodes, tuple(
        r for r in v23.RULES_R2 if r != 'plumbing'))
    assert plumbing and not none


def test_view_form_is_what_raw_reading_parts_of_v22_see():
    """V2.2 reads some features from the form itself (subject constants,
    structural signatures). A viewed statement must show them the view:
    corridor's `legal_via_K(P) :- ...` for `legal(P, step(1))` carries
    the subject 1 (r2 measurement, 2026-12-08: without this, step(1) and
    step(2) merged under `legal_helper`)."""
    from lgref.identify import v2
    forms = parse_infix(open(catalog.game_path('corridor')).read())
    new, _p = R.rewrite('legal_helper', forms)
    view, views, _pl = v23.analyse(normalize(new))
    subjects = set()
    for node in view:
        if node.index in views:
            subjects |= v2.positive_constants(node)
    assert {'1', '2'} <= subjects


# ---- amendment 3 (lgref_v23_r3) -------------------------------------------

@pytest.mark.parametrize('game', ('tictactoe', 'nim', 'dropthree'))
def test_form_b_every_copy_finds_its_twin_and_groups_match(game):
    from lgref.bench.experiments import project, _with_singletons
    forms = parse_infix(open(catalog.game_path(game)).read())
    new, prov = R.rewrite('successor_block', forms)
    nodes = normalize(new)
    copies = set()
    v23.view_forms(new, v23.RULES_R2, {}, copies)
    _v, _views, aside = v23.analyse(nodes, v23.RULES_R3, with_twins=True)
    assert copies and copies <= set(aside)
    for copy in copies:                       # the twin is its original
        assert prov[aside[copy]] == prov[copy]
    before = methods.lgref_v23_r3(normalize(forms))
    after = methods.lgref_v23_r3(nodes)
    ref = _with_singletons({i: {('g', g) for g in m} for i, m in enumerate(
        before.membership()[n.node_id] for n in normalize(forms))})
    got = _with_singletons(project(after, prov, len(forms)))
    assert {frozenset(i for i, gs in got.items() if g in gs)
            for g in set().union(*got.values())} == \
        {frozenset(i for i, gs in ref.items() if g in gs)
         for g in set().union(*ref.values())}


def test_a_copy_with_two_equal_twins_stays_in_the_grouping():
    text = _game(
        'role(a)', 'init(n(0))', 'succ(0,1)', 'succ(1,2)',
        'legal(a,inc(Y)) :- true(n(X)) & succ(X,Y)',
        'next(n(Y)) :- does(a,inc(Y))',
        'next(n(Y)) :- does(a,inc(Y))',
        'cand(n(Y),a,inc(Y)) :- legal(a,inc(Y))',
        'terminal :- true(n(2))', 'goal(a,100)')
    nodes = _nodes(text)
    _v, views, aside = v23.analyse(nodes, v23.RULES_R3, with_twins=True)
    cand = [n.index for n in nodes if n.raw[0] == '<='
            and n.raw[1][0] == 'cand'][0]
    assert cand in views and cand not in aside


def test_twin_through_a_relation_class():
    forms = parse_infix(_game(
        'role(a)', 'init(n(0))', 'succ(0,1)', 'succ(1,2)',
        'up(X,Y) :- succ(X,Y)', 'up_copy(X,Y) :- succ(X,Y)',
        'legal(a,inc(Y)) :- true(n(X)) & up(X,Y)',
        'next(n(Y)) :- does(a,inc(Y)) & true(n(X)) & up(X,Y)',
        'cand(n(Y),a,inc(Y)) :- true(n(X)) & up_copy(X,Y)',
        'terminal :- true(n(2))', 'goal(a,100)'))
    _v, views, aside = v23.analyse(normalize(forms), v23.RULES_R3,
                                   with_twins=True)
    cand = [i for i, f in enumerate(forms) if f[0] == '<='
            and f[1][0] == 'cand'][0]
    nxt = [i for i, f in enumerate(forms) if f[0] == '<='
           and f[1][0] == 'next'][0]
    assert aside.get(cand) == nxt


def test_switching_twins_off_gives_r2():
    forms = parse_infix(open(catalog.game_path('dropthree')).read())
    new, _p = R.rewrite('successor_block', forms)
    nodes = normalize(new)
    _v, _views, on = v23.analyse(nodes, v23.RULES_R3, with_twins=True)
    _v, _views, off = v23.analyse(nodes, v23.RULES_R2, with_twins=True)
    assert any(isinstance(x, int) for x in on.values())
    assert not any(isinstance(x, int) for x in off.values())
    b = methods.lgref_v23_r2(nodes)
    assert b.info.get('plumbing', []) == sorted(off)


# ---- amendment 4 (lgref_v23_r4, lgref_v23_r4n) ------------------------------

ALIASES = _game(
    'role(a)', 'init(n(0))', 'succ(0,1)', 'succ(1,2)',
    'now(X) :- true(n(X))',                 # alias, no constant
    'done :- true(n(2))',                   # alias with a constant
    'again(X) :- now(X)',                   # chain of aliases
    'loop(X) :- loop(X)',                   # recursive: not an alias
    'pair(X,X) :- true(n(X))',              # repeated variable: not one
    'extra(X) :- succ(X,Y)',                # extra variable: not one
    'legal(a,inc) :- again(X) & succ(X,Y)',
    'next(n(Y)) :- does(a,inc) & legal(a,inc) & now(X) & succ(X,Y)',
    'terminal :- done', 'goal(a,100) :- ~now(0)')


def test_alias_definitions_full_and_narrow():
    forms = parse_infix(ALIASES)
    assert set(v23.aliases(forms)) == {'now', 'done', 'again'}
    assert set(v23.aliases(forms, narrow=True)) == {'now', 'again'}


def test_aliases_are_read_as_their_condition_everywhere():
    forms = parse_infix(ALIASES)
    pre, changed, callers = v23.preprocess(forms, v23.RULES_R4)
    text = R.to_text(pre)
    assert 'legal(a,inc) :- true(n(' in text            # chain followed
    assert '~true(n(0))' in text                         # under not
    assert 'terminal :- true(n(2))' in text              # with a constant
    next_rule = [f for f in pre if f[0] == '<=' and f[1][0] == 'next'][0]
    assert ('legal', 'a', 'inc') not in next_rule[2:]   # B: implied legal
    assert all(c for c in callers.values())


def test_a_legal_without_its_does_is_kept():
    forms = parse_infix(_game(
        'role(a)', 'init(n(0))', 'legal(a,inc)',
        'next(n(1)) :- legal(a,inc) & true(n(0))',
        'terminal :- true(n(1))', 'goal(a,100)'))
    pre, changed, _c = v23.preprocess(forms, v23.RULES_R4)
    assert not changed


def test_r4_sets_aliases_aside_and_reattaches_them():
    nodes = _nodes(ALIASES)
    g = methods.lgref_v23_r4(nodes)
    member = g.membership()
    assert all(len(member[n.node_id]) == 1 for n in nodes)
    pool = g.candidates[:g.info['n_pool']]
    aside = {n.node_id for n in nodes if n.index in g.info['set_aside']}
    assert not any(aside & set(c.core) for c in pool)


def test_switching_a_and_b_off_gives_r3_reading():
    forms = parse_infix(ALIASES)
    pre, changed, callers = v23.preprocess(forms, v23.RULES_R3)
    assert pre == forms and not changed and not callers


def test_original_aliases_on_the_dev_games():
    want = {'nim': {'empty_pile'}, 'corridor': {'home'},
            'othello4': {'discs'}}
    for game in DEV:
        forms = parse_infix(open(catalog.game_path(game)).read())
        assert set(v23.aliases(forms)) == want.get(game, set()), game
        assert v23.aliases(forms, narrow=True) == {}, game


# ---- amendment 5 (lgref_v23_r5) ---------------------------------------------

def test_r5_keeps_an_alias_whose_caller_would_be_left_alone():
    """nim: reading `empty_pile` through left `goal#19` alone (r4); r5
    keeps it, and nim's groups are V2.2's again."""
    nodes = load(catalog.game_path('nim'))
    r4, r5 = methods.lgref_v23_r4(nodes), methods.lgref_v23_r5(nodes)
    assert any(len(g) == 1 for g in r4.groups)
    assert r5.info['kept_aliases'] == ['empty_pile']
    assert not any(len(g) == 1 for g in r5.groups)
    v22 = methods.lgref_v22(nodes)
    assert sorted(map(sorted, r5.groups)) == sorted(map(sorted, v22.groups))


def test_r5_reads_an_alias_through_when_no_caller_is_left_alone():
    nodes = load(catalog.game_path('othello4'))
    r4, r5 = methods.lgref_v23_r4(nodes), methods.lgref_v23_r5(nodes)
    assert r5.info['kept_aliases'] == []
    assert sorted(map(sorted, r5.groups)) == sorted(map(sorted, r4.groups))


def test_r5_fixed_point_ends_and_off_is_r4():
    nodes = _nodes(ALIASES)
    r5 = methods.lgref_v23_r5(nodes)            # terminates
    assert set(r5.info['kept_aliases']) <= set(
        v23.aliases([n.raw for n in nodes]))
    r4 = methods.lgref_v23_r4(nodes)
    if not r5.info['kept_aliases']:
        assert sorted(map(sorted, r5.groups)) == sorted(
            map(sorted, r4.groups))


# ---- amendment 6 (lgref_v23_r6k) --------------------------------------------

def test_keyword_only_aliases():
    forms = parse_infix(ALIASES + 'counted(X) :- succ(X,Y)\n'
                        'twice(X) :- counted(X)\n')
    got = set(v23.aliases(forms, keyword_only=True))
    assert got == {'now', 'done'}                 # literals true(...)
    assert 'again' not in got and 'twice' not in got
    pre, _c, callers = v23.preprocess(forms, v23.RULES_R6K)
    assert set(forms[i][1][0] if forms[i][0] == '<=' else forms[i]
               for i in callers) == {'now', 'done'}


def test_original_keyword_only_aliases_on_the_dev_games():
    want = {'nim': {'empty_pile'}, 'corridor': {'home'}}
    for game in DEV:
        forms = parse_infix(open(catalog.game_path(game)).read())
        assert set(v23.aliases(forms, keyword_only=True)) == \
            want.get(game, set()), game


def test_r6k_without_a_is_r3_plus_b():
    forms = parse_infix(ALIASES)
    rules = tuple(r for r in v23.RULES_R6K if r != 'aliases_keyword')
    pre, changed, callers = v23.preprocess(forms, rules)
    assert not callers
    assert all(f == g or g[0] == '<=' for f, g in zip(forms, pre))


# ---- amendment 7 (fluent flow; lgref_v23_r7a..d) ---------------------------

GUARDED = _game(
    'role(a)', 'init(n(0))', 'init(flag)', 'succ(0,1)', 'succ(1,2)',
    'legal(a,inc(Y)) :- true(n(X)) & succ(X,Y)',
    'after(n(Y),a,inc(Y)) :- legal(a,inc(Y))',
    'raised(R,M) :- legal(R,M)',
    'next(F) :- true(n(Z)) & does(R,M) & after(F,R,M)',
    'next(flag) :- does(R,M) & raised(R,M)',
    'seen(T,F) :- after(F,a,T)',
    'terminal :- true(n(2))', 'goal(a,100)')


def test_fluent_flow_reads_a_guarded_bridge_with_another_caller():
    forms = parse_infix(GUARDED)
    views = v23.view_forms(forms, v23.RULES_R7A)
    after = [i for i, f in enumerate(forms) if f[0] == '<='
             and f[1][0] == 'after'][0]
    assert after in views
    assert views[after][0][1] == ('next', ('n', views[after][0][1][1][1]))
    assert after not in v23.view_forms(forms, v23.RULES_R4)   # r4: no


def test_fluent_flow_fixed_fluent_bridge():
    forms = parse_infix(GUARDED)
    views = v23.view_forms(forms, v23.RULES_R7A)
    raised = [i for i, f in enumerate(forms) if f[0] == '<='
              and f[1][0] == 'raised'][0]
    assert raised in views
    head = views[raised][0][1] if views[raised][0][0] == '<=' \
        else views[raised][0]
    assert head[0] == 'next' and head[1] in ('flag', ('flag',))
    # does(R, M) with M free says only "some role moves", and legal(R, M)
    # beside it is implied: both dropped (amendments 2 and 4 (B))


def test_a_fluent_not_passed_whole_is_not_read_this_way():
    forms = parse_infix(GUARDED.replace(
        'next(F) :- true(n(Z)) & does(R,M) & after(F,R,M)',
        'next(n(Y)) :- true(n(Z)) & does(R,M) & after(n(Y),R,M)'))
    plumbing = {}
    v23.view_forms(forms, ('fluentflow',), plumbing)
    assert not any(v == 'after' for v in plumbing.values())


@pytest.mark.parametrize('base,r7', [
    ('lgref_v23_r4', 'lgref_v23_r7a'), ('lgref_v23_r5', 'lgref_v23_r7b'),
    ('lgref_v23_r4n', 'lgref_v23_r7c'), ('lgref_v23_r6k', 'lgref_v23_r7d')])
def test_amendment_7_changes_no_original_dev_game(base, r7):
    for game in DEV:
        nodes = load(catalog.game_path(game))
        a, b = methods.run(base, nodes), methods.run(r7, nodes)
        assert sorted(map(sorted, a.groups)) == \
            sorted(map(sorted, b.groups)), (game, base, r7)


@pytest.mark.parametrize('game', ('tictactoe', 'nim', 'corridor'))
def test_guarded_successor_is_exact_and_read_back(game):
    from lgref.bench import wellformed
    text = open(catalog.game_path(game)).read()
    states, mode = wellformed.walk(text, exhaustive=True, limit=10000)
    assert R.verify('guarded_successor', text, states) == []
    forms = parse_infix(text)
    new, prov = R.rewrite('guarded_successor', forms)
    assert any(f[0] == '<=' and f[1][0] == 'next' and
               any(g[0] == 'role' for g in f[2:]) for f in new)
    assert sum(1 for i in prov if not prov[i]) >= 2       # plumbing


def test_verify_catches_a_broken_guarded_successor(monkeypatch):
    from lgref.bench import wellformed
    text = open(catalog.game_path('tictactoe')).read()
    states, _ = wellformed.walk(text, games=10, seed=0)
    original = R.FUNCTIONS['guarded_successor']

    def broken(forms, seed=0):
        new, prov = original(forms, seed)
        keep = [i for i, f in enumerate(new)
                if not (f[0] == '<=' and f[1][0] == 'next')]
        return [new[i] for i in keep], {j: prov[i]
                                        for j, i in enumerate(keep)}
    monkeypatch.setitem(R.FUNCTIONS, 'guarded_successor', broken)
    assert R.verify('guarded_successor', text, states)


# ---- amendment 8 (P1, P2; lgref_v23_c1..c3) --------------------------------

P1P2 = _game(
    'role(a)', 'init(n(0))', 'succ(0,1)', 'succ(1,2)',
    'over :- true(n(2))',                      # callers: terminal, goal
    'seen(X) :- true(n(X))',                   # callers: goal and legal
    'step2(X,Y) :- succ(X,Y)',                 # succ: facts only
    'reach(X,Y) :- link(X,Y)',                 # link: a rule, other caller
    'link(X,Y) :- succ(X,Y)',
    'far(X) :- link(X,2)',
    'legal(a,inc) :- seen(X) & step2(X,Y) & reach(X,Y) & far(X)',
    'next(n(Y)) :- does(a,inc) & true(n(X)) & succ(X,Y)',
    'terminal :- over', 'goal(a,100) :- over & seen(2)')


def test_p1_keeps_only_aliases_called_by_terminal_and_goal_alone():
    forms = parse_infix(P1P2)
    table = v23.aliases(forms)
    kept = v23.kept_by_p1_p2(forms, table, p1=True, p2=False)
    assert 'over' in kept and 'seen' not in kept


def test_p2_keeps_only_aliases_of_a_shared_derived_relation():
    forms = parse_infix(P1P2)
    table = v23.aliases(forms)
    kept = v23.kept_by_p1_p2(forms, table, p1=False, p2=True)
    assert 'reach' in kept          # link: a rule, also called by far
    assert 'step2' not in kept      # succ: facts only, not derived
    assert 'seen' not in kept       # true: a keyword


def test_p1_p2_off_is_r7a():
    forms = parse_infix(P1P2)
    pre_a, _c, ca = v23.preprocess(forms, v23.RULES_R7A)
    pre_b, _c, cb = v23.preprocess(forms, tuple(
        r for r in v23.RULES_C3 if r not in ('p1', 'p2')))
    assert pre_a == pre_b and ca == cb


@pytest.mark.parametrize('game', DEV)
def test_p1_p2_decide_alike_on_the_original_and_every_rewording(game):
    forms = parse_infix(open(catalog.game_path(game)).read())
    names = (R.REWRITES + R.REPRESENTATION_REWRITES + R.GUARDED_REWRITES
             + getattr(R, 'BLIND_REWRITES', ()))
    base_table = v23.aliases(forms)
    base = v23.kept_by_p1_p2(forms, base_table)
    for name in names:
        new, _p = R.rewrite(name, forms)
        table = v23.aliases(new)
        kept = v23.kept_by_p1_p2(new, table)
        for alias in set(base_table) & set(table):
            assert (alias in base) == (alias in kept), (game, name, alias)


@pytest.mark.parametrize('game,changed', [
    ('nim', ()), ('corridor', ()), ('othello4', ())])
def test_c3_keeps_the_small_original_games_as_v22(game, changed):
    nodes = load(catalog.game_path(game))
    a, b = methods.lgref_v22(nodes), methods.lgref_v23_c3(nodes)
    assert sorted(map(sorted, a.groups)) == sorted(map(sorted, b.groups))


# ---- amendment 9 (F1, F2; lgref_v23_c3f) ------------------------------------

def test_f1_connected_pieces_known_answer():
    from lgref.identify import v2
    adjacency = {'a': {'b'}, 'b': {'a'}, 'c': set(), 'd': {'e'},
                 'e': {'d'}}
    pieces = v2.connected_pieces({'a', 'b', 'c', 'd', 'e'}, adjacency)
    assert sorted(map(sorted, pieces)) == [['a', 'b'], ['c'], ['d', 'e']]


def test_f1_splits_an_unconnected_remainder_and_off_keeps_it():
    from lgref.identify import v2
    communities = [({'k1', 'k2', 'f1', 'f2'}, ())]
    keys = {'k1': ('act', None), 'k2': ('act', None)}
    adjacency = {'f1': {'k1'}, 'f2': {'k2'}, 'k1': {'f1'}, 'k2': {'f2'}}
    on = v2.key_level(communities, set(), keys, adjacency)
    off = v2.key_level(communities, set(), keys)          # mutated back
    assert {'f1', 'f2'} in off                             # V2.2: together
    assert {'f1'} in on and {'f2'} in on                   # F1: apart


def test_f1_on_homestead_puts_each_persistence_statement_with_its_rule():
    nodes = load(catalog.game_path('homestead'))
    c3, c3f = methods.lgref_v23_c3(nodes), methods.lgref_v23_c3f(nodes)

    def group(g, s):
        return next(set(x) for x in g.groups if s in x)
    assert group(c3, 'guarded#118') == {'guarded#118', 'gifted#194'}
    assert {'guarded#117', 'legal#110'} <= group(c3f, 'guarded#118')
    assert {'gifted#193', 'legal#188'} <= group(c3f, 'gifted#194')


STUB_ACTION = _game(
    'role(a)', 'init(n(0))', 'kind(x)', 'kind(y)',
    'legal(a,make(K)) :- kind(K)',
    'once(x)',
    'next(made(K)) :- does(a,make(K)) & once(K)',
    'next(n(1)) :- true(n(0))',
    'terminal :- true(n(1))', 'goal(a,100)')


def test_f2_a_stub_naming_an_action_is_not_plumbing():
    forms = parse_infix(STUB_ACTION)
    nodes = normalize(forms)
    stub = [i for i, f in enumerate(forms) if f[0] == '<='
            and f[1][0] == 'next' and f[1][1][0] == 'made'][0]
    _v, _views, off = v23.analyse(nodes, v23.RULES_C3, with_twins=True)
    _v, _views, on = v23.analyse(nodes, v23.RULES_C3F, with_twins=True)
    assert stub in off                     # mutated back (C3): plumbing
    assert stub not in on                  # F2: stays in the grouping


def test_f2_keeps_a_variable_move_bridge_as_plumbing():
    nodes, forms = _form_a(TTT)
    _v, _views, on = v23.analyse(nodes, v23.RULES_C3F, with_twins=True)
    bridge = [i for i, f in enumerate(forms) if f[0] == '<='
              and f[1][0] == 'next']
    assert bridge and set(bridge) <= set(on)


@pytest.mark.parametrize('game', DEV)
def test_v22_unchanged_and_c3f_equals_v22_on_the_small_games(game):
    nodes = load(catalog.game_path(game))
    v22 = sorted(map(sorted, methods.lgref_v22(nodes).groups))
    assert v22 == sorted(map(sorted, methods._lgref_v22(
        nodes, _majority='alone', _round5=True, _pure_only=True,
        _round6=True, _connected=False).groups))
    if game != 'homestead':
        assert sorted(map(sorted, methods.lgref_v23_c3f(nodes).groups)) \
            == v22


# ---- amendment 10 (K; lgref_v23_c3fk, lgref_v23_c3fk2) ---------------------

def test_k_withholds_families_that_would_strip_an_action_known_answer():
    from lgref.identify import v2
    keys = {'L_a': ('a', None), 'x_a': ('a', None), 'y_a': ('a', None),
            'L_b': ('b', None), 'm_b': ('b', None), 'x_b': ('b', None),
            'y_b': ('b', None)}
    families = {'x_a': ('F1', None), 'y_a': ('F2', None),
                'x_b': ('F1', None), 'y_b': ('F2', None)}
    k1 = v2.withhold_families(families, keys, 1)
    k2 = v2.withhold_families(families, keys, 2)
    assert 'x_a' not in k1 and 'y_a' not in k1     # a: only L_a left
    assert 'x_b' in k1 and 'y_b' in k1             # b: two left, families stay
    assert 'x_b' not in k2 and 'y_b' not in k2     # k = 2: b withheld too
    assert v2.withhold_families(families, keys, 0) == families


def test_k_separates_an_action_from_another_actions_group_on_homestead():
    nodes = load(catalog.game_path('homestead'))
    c3f, k = methods.lgref_v23_c3f(nodes), methods.lgref_v23_c3fk(nodes)

    def group(g, s):
        return next(set(x) for x in g.groups if s in x)
    assert 'legal#72' in group(c3f, 'legal#79')              # merged
    assert group(k, 'legal#79') == {'legal#79', 'alters#80', 'has#81'}
    assert 'legal#79' not in group(k, 'legal#72')


@pytest.mark.parametrize('game', ('tictactoe', 'nim', 'breakthrough5',
                                  'othello4', 'dropthree', 'montyhall'))
def test_k_leaves_these_small_games_as_c3f(game):
    nodes = load(catalog.game_path(game))
    assert sorted(map(sorted, methods.lgref_v23_c3fk(nodes).groups)) == \
        sorted(map(sorted, methods.lgref_v23_c3f(nodes).groups))


# ---- amendment 10b/10c (K3t, lgref_v23_c3ft; K4, lgref_v23_c3f4) ----------

def _toggle_game(c_body, b_effect, f_persist='next(f(P)) :- true(f(P))'):
    return _nodes(_game(
        'role(x)', 'role(y)',
        'init(control(x))',
        'legal(P,a) :- true(control(P)) & ~true(f(P))',
        'next(f(P)) :- does(P,a)',
        f_persist,
        'c(P) :- ' + c_body,
        'legal(P,b) :- true(control(P)) & c(P)',
        b_effect,
        'next(control(y)) :- true(control(x))',
        'next(control(x)) :- true(control(y))',
        'terminal :- true(g(x))',
        'goal(x,100) :- true(g(x))', 'goal(y,0) :- true(g(x))'))


def test_k3t_merges_a_hand_built_toggle_pair_known_answer():
    nodes = _toggle_game('true(f(P)) & ~true(g(P))',
                         'next(g(P)) :- does(P,b)')
    ids = {n.node_id for n in nodes}
    (pair,) = v23.toggle_pairs(nodes)
    assert pair[0] in ids and pair[1] in ids
    by = {n.node_id: n for n in nodes}
    assert by[pair[0]].raw[1] == ('legal', '?p', 'b')
    assert by[pair[1]].raw[1] == ('legal', '?p', 'a')


def test_k3t_merges_when_b_blocks_f_persistence():
    nodes = _toggle_game('true(f(P))', 'next(h(P)) :- does(P,b)',
                         'next(f(P)) :- true(f(P)) & ~does(P,b)')
    assert len(v23.toggle_pairs(nodes)) == 1


def test_k3t_no_merge_when_nothing_of_b_ends_the_condition():
    # non-toggle: c reads g negatively, but b does not set g
    nodes = _toggle_game('true(f(P)) & ~true(g(P))',
                         'next(h(P)) :- does(P,b)')
    assert v23.toggle_pairs(nodes) == []


def test_k3t_no_merge_one_sided_b_never_clears_f():
    # one-sided: a sets f, b reads it, b's effect touches nothing c reads
    nodes = _toggle_game('true(f(P))', 'next(g(P)) :- does(P,b)')
    assert v23.toggle_pairs(nodes) == []


def test_k3t_reunites_loan_on_homestead_and_nothing_else():
    nodes = load(catalog.game_path('homestead'))
    c3f, t = methods.lgref_v23_c3f(nodes), methods.lgref_v23_c3ft(nodes)
    assert t.info['toggle_pairs'] == [('legal#201', 'legal#195')]
    loan = {'legal#195', 'borrowed#198', 'borrowed#199', 'indebt#200',
            'legal#201', 'has#203', 'repaid#204', 'repaid#205'}
    assert loan in [set(g) for g in t.groups]
    old = {frozenset(g) for g in c3f.groups}
    new = {frozenset(g) for g in t.groups}
    assert new - old == {frozenset(loan)}
    assert len(old - new) == 2


@pytest.mark.parametrize('game', DEV[:-1])
def test_k3t_leaves_the_small_games_as_c3f(game):
    nodes = load(catalog.game_path(game))
    assert sorted(map(sorted, methods.lgref_v23_c3ft(nodes).groups)) == \
        sorted(map(sorted, methods.lgref_v23_c3f(nodes).groups))


def test_k4_puts_fish_legal_apart_on_homestead():
    nodes = load(catalog.game_path('homestead'))
    g = methods.lgref_v23_c3f4(nodes)
    assert {'legal#79'} in [set(x) for x in g.groups]
    assert {'legal#72', 'sailed#77', 'sailed#78'} in [set(x) for x in g.groups]


@pytest.mark.parametrize('method', ('lgref_v23_c3ft', 'lgref_v23_c3f4'))
def test_after_steps_keep_the_ablation_pool(method):
    # regression: _v23_after once returned a plain Grouping, so
    # Experiment 1 saw only the displayed groups (110 interventions on
    # homestead instead of C3F's 942)
    nodes = load(catalog.game_path('homestead'))
    base, got = methods.lgref_v23_c3f(nodes), methods.run(method, nodes)
    assert isinstance(got, methods.CandidateGrouping)
    n = base.info['n_pool']
    assert got.info['n_pool'] == n
    assert [c.core for c in got.candidates[:n]] == \
        [c.core for c in base.candidates[:n]]
    setup = frozenset(got.info['setup'])
    display = [frozenset(c.core) for c in got.candidates[n:]]
    assert sorted(map(sorted, display)) == sorted(
        sorted(g) for g in got.groups if frozenset(g) != setup)
    assert len(got.contexts) == base.info['n_pool_contexts'] + 1


# ---- amendment 11b (lgref_v23_c3f11b): K for own-state-update members ------

def test_11b_withholds_only_own_state_updates_known_answer():
    from lgref.identify import v2
    nodes = _nodes(_game(
        'next(f(P)) :- does(P,a)',
        'next(f(P)) :- does(P,b)',
        'next(c(P,M)) :- does(P,a) & true(c(P,N)) & succ(N,M)',
        'next(c(P,M)) :- does(P,b) & true(c(P,N)) & succ(N,M)',
        'legal(P,a) :- true(control(P))'))
    ids = {n.node_id: n for n in nodes}
    keys = v2.rule_keys(nodes, exclusions=True, parts=True)
    fam = v2.action_families(nodes)
    assert len(set(fam.values())) == 2                # flag and counter
    k = v2.withhold_families(fam, keys, 1)
    own = v2.withhold_families(fam, keys, 1, shape='own', nodes=nodes)
    # K withholds a's two members; 11b only a's counter update
    withheld = {n for n in fam if n not in own}
    assert {ids[n].raw[1][1][0] for n in withheld} == {'c'}
    assert len([n for n in fam if n not in k]) == 2
    # b's counter member is left alone in its family: the family dissolves
    assert all(ids[n].raw[1][1][0] == 'f' for n in own)


def test_11b_fixes_fish_hunt_buying_without_one_statement_groups():
    nodes = load(catalog.game_path('homestead'))
    g = [set(x) for x in methods.lgref_v23_c3f11b(nodes).groups]
    for group in ({'legal#79', 'has#81'}, {'legal#82', 'has#84'},
                  {'legal#107', 'has#114'}):
        assert group in g
    assert not [x for x in g if len(x) == 1]


def test_11b_corridor_keeps_tempo_and_pairs_at_with_its_action():
    nodes = load(catalog.game_path('corridor'))
    g = [set(x) for x in methods.lgref_v23_c3f11b(nodes).groups]
    assert {'at#31', 'legal#12'} in g
    assert {'fresh#26', 'fresh#27'} in g                 # tempo untouched


@pytest.mark.parametrize('game', ('tictactoe', 'nim', 'breakthrough5',
                                  'othello4', 'dropthree', 'montyhall'))
def test_11b_leaves_the_other_small_games_as_c3f(game):
    nodes = load(catalog.game_path(game))
    assert sorted(map(sorted, methods.lgref_v23_c3f11b(nodes).groups)) == \
        sorted(map(sorted, methods.lgref_v23_c3f(nodes).groups))


# ---- amendment 12 (12a checked K, 12b unkeyed fragment pooling) -----------

_K12 = _game(
    'legal(P,a) :- true(control(P))',
    'legal(P,b) :- true(control(P))',
    'next(c(P,M)) :- does(P,a) & true(c(P,N)) & succ(N,M)',
    'next(c(P,M)) :- does(P,b) & true(c(P,N)) & succ(N,M)',
    'next(f(P)) :- does(P,b)')


def _k12():
    from lgref.identify import v2
    nodes = _nodes(_K12)
    ids = {n.index: n.node_id for n in nodes}
    keys = v2.rule_keys(nodes, exclusions=True, parts=True)
    fam = v2.action_families(nodes)
    return v2, nodes, ids, keys, fam


def test_12a_k_not_needed_when_the_lone_legal_sits_with_a_reader():
    v2, nodes, ids, keys, fam = _k12()
    assert set(fam) == {ids[2], ids[3]}                 # the counter family
    # a's legal is grouped with the family, which reads a (corridor's shape)
    groups = [{ids[0], ids[2], ids[3]}, {ids[1], ids[4]}]
    assert v2.k_needed(fam, keys, 1, groups, nodes) == set()


def test_12a_k_needed_when_the_lone_legal_sits_with_no_reader():
    v2, nodes, ids, keys, fam = _k12()
    # a's legal is grouped with b's statements only (homestead's fish shape)
    groups = [{ids[0], ids[1], ids[4]}, {ids[2], ids[3]}]
    need = v2.k_needed(fam, keys, 1, groups, nodes)
    assert need == {keys[ids[0]]}
    assert keys[ids[0]][0] == 'a'
    # b keeps 2 statements outside families: never a K candidate
    assert v2.k_needed(fam, keys, 1, [{ids[1], ids[0], ids[4]}],
                       nodes) == {keys[ids[0]]}
    out = v2.withhold_families(fam, keys, 1, shape='own', nodes=nodes,
                               only=need)
    assert out == {}                     # a withheld; b's member dissolves
    # `only` leaves every other key alone
    assert v2.withhold_families(fam, keys, 1, shape='own', nodes=nodes,
                                only=set()) == fam


def _pool_graph(edges):
    import networkx as nx
    g = nx.Graph()
    for x, y, w in edges:
        g.add_edge(x, y, weight=w)
    return g


def test_12b_pools_unkeyed_fragments_tied_with_groups_known_answer():
    from lgref.identify import v2
    big = [frozenset({'g1', 'g2'})]
    g = _pool_graph([
        ('x', 'g1', 2.0), ('x', 'g2', 2.0),       # x: 2.0 to the group
        ('x', 'y', 2.0),                          # ... and to y: pooled
        ('y', 'g1', 1.0),
        ('k', 'x', 5.0),                          # k is keyed: never pooled
        ('w', 'g1', 3.0), ('w', 'g2', 3.0), ('w', 'y', 1.0),   # w: group
        ('z', 'g1', 1.0)])                        # z: no fragment weight
    frags = ['k', 'w', 'x', 'y', 'z']
    assert v2.pool_fragments(frags, big, g, keyed={'k'}) == [{'x', 'y'}]
    # strictly lower fragment weight is not pooled
    g['x']['y']['weight'] = 1.0
    g['y']['g1']['weight'] = 2.0
    assert v2.pool_fragments(frags, big, g, keyed={'k'}) == []


def test_12b_attach_keeps_every_statement_once_and_pools_apart():
    from lgref.identify import v2
    g = _pool_graph([('x', 'g1', 2.0), ('x', 'y', 2.0), ('y', 'g2', 1.0),
                     ('z', 'g1', 1.0)])
    level = [{'g1', 'g2'}, {'x'}, {'y'}, {'z'}]
    nodes = ['g1', 'g2', 'x', 'y', 'z']
    plain, _s, _o = v2.attach(level, set(), nodes, g)
    pooled, _s, _o = v2.attach(level, set(), nodes, g, pool_unkeyed=set())
    assert sorted(map(sorted, plain)) == [['g1', 'g2', 'x', 'y', 'z']]
    assert sorted(map(sorted, pooled)) == [['g1', 'g2', 'z'], ['x', 'y']]
    keyed, _s, _o = v2.attach(level, set(), nodes, g, pool_unkeyed={'x'})
    assert sorted(map(sorted, keyed)) == [['g1', 'g2', 'x', 'y', 'z']]


def _index_groups(method, game):
    nodes = load(catalog.game_path(game))
    return {frozenset(int(s.split('#')[1]) for s in grp)
            for grp in method(nodes).groups}


def test_12c_homestead_fish_hunt_buying_and_stocks():
    got = _index_groups(methods.lgref_v23_c3f12c, 'homestead')
    for grp in ({79, 81}, {82, 84}, {107, 114}, {24, 40, 220, 224},
                {39, 211}, {72, 76, 77, 78}):
        assert frozenset(grp) in got
    raid = next(grp for grp in got if 174 in grp)
    assert 179 in raid
    assert not [grp for grp in got if len(grp) == 1]


def test_12b_alone_homestead_separates_the_stock_statements():
    got = _index_groups(methods.lgref_v23_c3f12b, 'homestead')
    assert frozenset({24, 40, 220, 224}) in got
    assert frozenset({81, 84, 179}) in got        # no K: the family stays


def test_12c_corridor_equals_c3f():
    assert _index_groups(methods.lgref_v23_c3f12c, 'corridor') == \
        _index_groups(methods.lgref_v23_c3f, 'corridor')


@pytest.mark.parametrize('game', ('tictactoe', 'breakthrough5', 'othello4',
                                  'dropthree', 'montyhall'))
def test_12c_leaves_the_other_small_games_as_c3f(game):
    assert _index_groups(methods.lgref_v23_c3f12c, game) == \
        _index_groups(methods.lgref_v23_c3f, game)


def test_12c_nim_differs_from_c3f_only_by_the_succ_facts():
    a = _index_groups(methods.lgref_v23_c3f, 'nim')
    b = _index_groups(methods.lgref_v23_c3f12c, 'nim')
    assert a - b == {frozenset({2, 6, 8, 9, 10, 11, 12, 13})}
    assert b - a == {frozenset({2, 6, 13}), frozenset({8, 9, 10, 11, 12})}


# ---- amendment 12a′ (12d: a pooled group owns something; 12e: static) ------

def test_12d_owns_nothing_known_answers():
    from lgref.identify import v2
    callers = {'a': {'x'}, 'b': {'a'}, 'c': set(), 'd': {'c'}}
    assert v2.owns_nothing({'a', 'b'}, callers)           # b through a
    assert not v2.owns_nothing({'c', 'd'}, callers)       # c is uncalled
    assert not v2.owns_nothing({'b'}, {'b': {'b'}})       # self-call only
    # a member called only from an unprotected member is not protected
    assert not v2.owns_nothing({'a', 'c', 'd'}, {'a': {'x'}, 'd': {'c'}})


def test_12e_static_entries_known_answer():
    from lgref.identify import v2
    nodes = _nodes(_game(
        'succ(0,1)', 'succ(1,2)',
        'big(N) :- succ(N,2)',
        'twice(1) :- succ(0,1)',
        'ready(1) :- true(on(1))',
        'next(on(1)) :- does(P,go)'))
    ids = {n.index: n.node_id for n in nodes}
    # ground static heads only: the facts and twice(1); big(N) is not
    # ground, ready(1) reads a fluent, next(...) is not a definition
    assert v2.static_entries(nodes) == {ids[0], ids[1], ids[3]}


def _facts_as_rules(text, body):
    """Every non-keyword ground fact written as a rule with a trivially
    true body: 'own' a fresh fact per fact, 'distinct' fresh distinct
    constants, 'hub' one shared fact."""
    forms, out, extra = parse_infix(text), [], []
    for k, f in enumerate(forms):
        name = f[0] if isinstance(f, tuple) else f
        if (isinstance(f, tuple) and f[0] == '<=') or name in (
                'init', 'role', 'base', 'input'):
            out.append(f)
        elif body == 'own':
            out.append(('<=', f, 'trivially_%d' % k))
            extra.append('trivially_%d' % k)
        elif body == 'hub':
            out.append(('<=', f, 'trivially_true'))
        else:
            out.append(('<=', f, ('distinct', 'ka_%d' % k, 'kb_%d' % k)))
    return normalize(out + (['trivially_true'] if body == 'hub' else extra))


@pytest.mark.parametrize('method', ('lgref_v23_c3f12d', 'lgref_v23_c3f12e'))
@pytest.mark.parametrize('body', (None, 'own', 'distinct', 'hub'))
def test_12de_nim_is_c3f_also_with_facts_written_as_rules(method, body):
    text = open(catalog.game_path('nim')).read()
    nodes = (load(catalog.game_path('nim')) if body is None
             else _facts_as_rules(text, body))
    n0 = len(load(catalog.game_path('nim')))

    def groups(m):
        g = methods.run(m, nodes)
        return {frozenset(int(s.split('#')[1]) for s in grp
                          if int(s.split('#')[1]) < n0)
                for grp in g.groups} - {frozenset()}
    assert groups(method) == groups('lgref_v23_c3f')


@pytest.mark.parametrize('method', ('lgref_v23_c3f12d', 'lgref_v23_c3f12e'))
def test_12de_equal_12c_on_homestead(method):
    assert _index_groups(getattr(methods, method), 'homestead') == \
        _index_groups(methods.lgref_v23_c3f12c, 'homestead')


@pytest.mark.parametrize('game', ('tictactoe', 'corridor', 'breakthrough5',
                                  'othello4', 'dropthree', 'montyhall'))
def test_12d_leaves_the_small_games_as_c3f(game):
    assert _index_groups(methods.lgref_v23_c3f12d, game) == \
        _index_groups(methods.lgref_v23_c3f, game)


# ---- amendment 12a″ (12f: only state changes withheld; 12g: one pass) -----

def test_12f_persistence_under_an_action_is_not_a_state_change():
    from lgref.identify import v2
    nodes = _nodes(_game(
        'next(at(P,A)) :- does(P,hold) & true(at(P,A))',
        'next(at(P,B)) :- does(P,step) & true(at(P,A)) & succ(A,B)',
        'next(c(P)) :- does(P,a) & true(d(P))'))
    keep, move, other = nodes
    assert v2._reads_own_state(keep) and v2._reads_own_state(move)
    assert not v2._reads_own_state(keep, change=True)   # head == a read
    assert v2._reads_own_state(move, change=True)
    assert not v2._reads_own_state(other, change=True)  # not its own fluent


def test_12g_floor_counts_only_positive_readers():
    from lgref.identify import v2
    nodes = _nodes(_game(
        'next(c(P,M)) :- does(P,a) & true(c(P,N)) & succ(N,M)',
        'next(c(P,M)) :- does(P,b) & true(c(P,N)) & succ(N,M)',
        'next(f(P)) :- true(f(P)) & ~does(P,a)',
        'legal(P,b) :- true(control(P))',
        'next(g(P)) :- does(P,b)'))
    keys = v2.rule_keys(nodes, exclusions=True, parts=True)
    fam = v2.action_families(nodes)
    assert len(fam) == 2
    # a's only other statement is a blocked persistence: K counts it
    # without `positive` (and withholds), not with it
    plain = v2.withhold_families(fam, keys, 1, shape='own_change',
                                 nodes=nodes)
    pos = v2.withhold_families(fam, keys, 1, shape='own_change',
                               nodes=nodes, positive=True)
    assert plain == {} and pos == fam


@pytest.mark.parametrize('method', ('lgref_v23_c3f12f', 'lgref_v23_c3f12g'))
@pytest.mark.parametrize('game', DEV)
def test_12fg_equal_12d_on_the_dev_games(method, game):
    assert _index_groups(getattr(methods, method), game) == \
        _index_groups(methods.lgref_v23_c3f12d, game)


@pytest.mark.parametrize('method', ('lgref_v23_c3f12f', 'lgref_v23_c3f12g'))
def test_12fg_corridor_case_split_equals_c3f(method):
    # the blind rewrites (#535) live on the measurement tree's branch
    if 'case_split' not in dict(getattr(R, 'FUNCTIONS', {}),
                                **getattr(R, 'BLIND_FUNCTIONS', {})):
        pytest.skip('case_split rewrite (#535) not on this branch')
    forms = parse_infix(open(catalog.game_path('corridor')).read())
    new, _prov = R.rewrite('case_split', forms, seed=0)
    nodes = normalize(new)

    def groups(m):
        return {frozenset(g) for g in methods.run(m, nodes).groups}
    assert groups(method) == groups('lgref_v23_c3f')
    assert groups('lgref_v23_c3f12d') != groups('lgref_v23_c3f')


# ---- amendment 12a‴ (12i: a frame statement stays with what ends it) -------

_FRAME = _game(
    'next(b(X)) :- true(b(X)) & ~moved',
    'moved :- does(P,go)',
    'moved :- does(P,jump)',
    'blocked(X) :- true(b(X))',
    'next(h(P,N)) :- true(h(P,N)) & ~alters(P)',
    'alters(P) :- does(P,go)',
    'next(h(P,N)) :- does(P,go) & true(h(P,M)) & succ(M,N)')


def test_12i_frame_and_enders_known_answers():
    from lgref.identify import v2
    nodes = _nodes(_FRAME)
    ids = [n.node_id for n in nodes]
    assert [v2.is_frame(n) for n in nodes] == [
        True, False, False, False, True, False, False]
    assert v2.frame_enders(nodes[0], nodes) == {ids[1], ids[2]}
    # the h frame is ended by alters and rewritten by the h update
    assert v2.frame_enders(nodes[4], nodes) == {ids[5], ids[6]}


def test_12i_pool_keeps_a_frame_whose_enders_share_one_group_out():
    from lgref.identify import v2
    nodes = _nodes(_FRAME)
    ids = [n.node_id for n in nodes]
    frame, blocked = ids[0], ids[3]
    g = _pool_graph([(frame, blocked, 4.0), (frame, ids[1], 1.0),
                     (frame, ids[2], 1.0), (blocked, ids[1], 1.0)])
    one = [frozenset({ids[1], ids[2]}), frozenset({ids[5], ids[6]})]
    split = [frozenset({ids[1], 'x'}), frozenset({ids[2], 'y'})]
    frags = [frame, blocked]
    owns = v2.pool_fragments(frags, one, g, set(), mode='owns', nodes=nodes)
    assert owns == [{frame, blocked}]                    # 12f pools them
    assert v2.pool_fragments(frags, one, g, set(), mode='owns_frame',
                             nodes=nodes) == []          # 12i: enders together
    assert v2.pool_fragments(frags, split, g, set(), mode='owns_frame',
                             nodes=nodes) == [{frame, blocked}]   # spread


@pytest.mark.parametrize('game', DEV)
def test_12i_equals_12f_on_the_dev_games(game):
    assert _index_groups(methods.lgref_v23_c3f12i, game) == \
        _index_groups(methods.lgref_v23_c3f12f, game)


@pytest.mark.parametrize('body', ('own', 'distinct', 'hub'))
def test_12i_equals_12f_with_facts_written_as_rules(body):
    for game in ('nim', 'homestead'):
        nodes = _facts_as_rules(open(catalog.game_path(game)).read(), body)

        def groups(m):
            return {frozenset(g) for g in methods.run(m, nodes).groups}
        assert groups('lgref_v23_c3f12i') == groups('lgref_v23_c3f12f')


# ---- amendment 12a⁗ (12j, #612): a pooled component needs a tie-placed member

def _tie_graph(edges):
    import networkx as nx
    g = nx.Graph()
    for x, y, w in edges:
        g.add_edge(x, y, weight=w)
    return g


def test_12j_placement_gap_known_answers():
    from lgref.identify import v2
    big = [frozenset({'g1'}), frozenset({'g2'})]
    g = _tie_graph([('a', 'g1', 2.0), ('a', 'g2', 2.0),         # tied
                    ('b', 'g1', 1.0), ('b', 'g2', 0.6),          # gap 0.4
                    ('c', 'g1', 1.0), ('c', 'g2', 0.98)])        # gap 0.02
    assert v2.placement_gap('a', big, g) == 0.0
    assert abs(v2.placement_gap('b', big, g) - 0.4) < 1e-9
    assert abs(v2.placement_gap('c', big, g) - 0.02) < 1e-9
    assert v2.placement_gap('z', big, g) == 0.0                   # no weight at all


def test_12j_pools_a_tie_placed_pair_and_drops_an_untied_one(monkeypatch):
    from lgref.identify import v2
    monkeypatch.setattr(v2, 'is_frame', lambda node: False)
    monkeypatch.setattr(v2, 'callers_of', lambda nodes: {})
    big = [frozenset({'g1', 'g1b'}), frozenset({'g2', 'g2b'})]
    tied = _tie_graph([('x', 'y', 2.0), ('x', 'g1', 1.0), ('x', 'g2', 1.0), ('y', 'g1', 0.5)])
    untied = _tie_graph([('x', 'y', 2.0), ('x', 'g1', 1.0), ('x', 'g2', 0.5), ('y', 'g1', 0.5)])
    class N:
        def __init__(self, i):
            self.node_id = i
    nodes = [N('x'), N('y')]
    assert v2.pool_fragments(['x', 'y'], big, tied, set(), mode='owns_frame_tie', nodes=nodes) == [{'x', 'y'}]
    assert v2.pool_fragments(['x', 'y'], big, untied, set(), mode='owns_frame_tie', nodes=nodes) == []
    # 12i's mode keeps both
    assert v2.pool_fragments(['x', 'y'], big, untied, set(), mode='owns_frame', nodes=nodes) == [{'x', 'y'}]
    # eps: the untied pair's gaps are 0.5 (x) and 1.0 (y): kept from eps 0.5 on
    assert v2.pool_fragments(['x', 'y'], big, untied, set(), mode='owns_frame_tie', nodes=nodes,
                             tie_eps=0.5) == [{'x', 'y'}]
    assert v2.pool_fragments(['x', 'y'], big, untied, set(), mode='owns_frame_tie', nodes=nodes,
                             tie_eps=0.49) == []


def test_12j_light_cycles_equals_c3f_and_homestead_equals_12i():
    assert _index_groups(methods.lgref_v23_c3f12j, 'light_cycles_3p') == \
        _index_groups(methods.lgref_v23_c3f, 'light_cycles_3p')
    assert _index_groups(methods.lgref_v23_c3f12j, 'light_cycles_3p') != \
        _index_groups(methods.lgref_v23_c3f12i, 'light_cycles_3p')
    assert _index_groups(methods.lgref_v23_c3f12j, 'homestead') == \
        _index_groups(methods.lgref_v23_c3f12i, 'homestead')


@pytest.mark.parametrize('game', [g for g in catalog.in_split('dev') if g != 'light_cycles_3p'])
def test_12j_equals_12i_on_every_other_dev_game(game):
    assert _index_groups(methods.lgref_v23_c3f12j, game) == _index_groups(methods.lgref_v23_c3f12i, game)


# ---- the freeze (lgref-v23-freeze.md): V2.3's own name and its null --------

def _shape(grouping):
    """Everything a run reads from a grouping, apart from its name."""
    return (sorted(map(sorted, grouping.groups)),
            sorted(map(sorted, grouping.core)),
            [(c.core, c.shared, c.level) for c in grouping.candidates],
            grouping.contexts)


def test_the_frozen_target_is_12j():
    """The one place naming frozen V2.3's development method."""
    assert methods.V23_FROZEN == 'lgref_v23_c3f12j'


@pytest.mark.parametrize('game', catalog.in_split('dev'))
def test_frozen_v23_is_12j(game):
    """`lgref_v23` is its target (12j) under V2.3's own name, on every
    development game: the same groups, core, candidates and ownership
    contexts, with a shared co-assignment. The target is called
    directly, not through `V23_FROZEN`, so a changed target fails here."""
    from lgref.identify import v2
    nodes = load(catalog.game_path(game))
    together = v2.co_assignment(nodes, seed=0)
    a = methods.lgref_v23(nodes, together=together)
    b = methods.lgref_v23_c3f12j(nodes, together=together)
    assert _shape(a) == _shape(b), game
    assert a.method == 'lgref_v23' and b.method == 'lgref_v23_c3f12j'
    assert a.info.get('n_pool') == b.info.get('n_pool')


def test_frozen_v23_is_registered_and_runs_through_the_guard():
    assert methods.V2_METHODS['lgref_v23'] is methods.lgref_v23
    assert methods.V2_METHODS['random_matched_v23'] is \
        methods.random_matched_v23
    assert 'lgref_v23' in methods.SEEDED
    nodes = load(catalog.game_path('nim'))
    got = methods.run('lgref_v23', nodes, seed=1)
    assert _shape(got) == _shape(methods.lgref_v23_c3f12j(nodes, seed=1))


def test_null_for_v23_permutes_v23():
    """`random_matched_v23` is `random_matched_v2`'s permutation applied
    to V2.3's output, as `random_matched_v22` is for V2.2."""
    nodes = load(catalog.game_path('nim'))
    ref = methods.lgref_v23(nodes, seed=0)
    null = methods.random_matched_v23(nodes, seed=3, reference=ref)
    assert null.method == 'random_matched_v23'
    assert sorted(len(g) for g in null.groups) == sorted(
        len(g) for g in ref.groups)
    assert len(null.candidates) == len(ref.candidates)
    assert len(null.contexts) == len(ref.contexts)
    ident = methods.random_matched_v2(nodes, seed=3, reference=ref)
    assert sorted(map(sorted, ident.groups)) == sorted(
        map(sorted, null.groups))
    # the default reference is V2.3 at seed 0
    default = methods.random_matched_v23(nodes, seed=3)
    assert sorted(map(sorted, default.groups)) == sorted(
        map(sorted, null.groups))
    # a different seed draws a different permutation
    other = methods.random_matched_v23(nodes, seed=4, reference=ref)
    assert sorted(map(sorted, other.groups)) != sorted(
        map(sorted, null.groups))


def test_null_for_v23_is_matched_at_the_same_seed_by_the_runner(
        monkeypatch):
    """The experiments runner matches the null to V2.3 at the run's own
    seed (as for every other null), unless a reference is given."""
    from lgref.bench import experiments as ex
    nodes = load(catalog.game_path('nim'))
    seen = []
    real = methods.lgref_v23

    def spy(nodes, seed=0, **kw):
        seen.append(seed)
        return real(nodes, seed=seed, **kw)
    monkeypatch.setattr(methods, 'lgref_v23', spy)
    got = ex.grouping_for('random_matched_v23', nodes, 2)
    assert seen == [2]
    want = methods.random_matched_v2(nodes, seed=2,
                                     reference=real(nodes, seed=2))
    assert sorted(map(sorted, got.groups)) == sorted(map(sorted, want.groups))


def test_null_for_v23_defaults_to_v23_at_seed_zero(monkeypatch):
    nodes = load(catalog.game_path('nim'))
    seen = []
    real = methods.lgref_v23

    def spy(nodes, seed=0, **kw):
        seen.append(seed)
        return real(nodes, seed=seed, **kw)
    monkeypatch.setattr(methods, 'lgref_v23', spy)
    methods.random_matched_v23(nodes, seed=5)
    assert seen == [0]
    methods.random_matched_v23(nodes, seed=5, reference=real(nodes))
    assert seen == [0]                        # a given reference is used
