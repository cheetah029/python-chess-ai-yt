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
    assert node.raw == forms[after[0]]                          # text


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
    b = [n for n in view if n.raw[0] == '<=' and n.raw[1][0] == 'b'][0]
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
               if n.raw[0] == '<=' and n.raw[1][0] == 'a']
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
    stepped = [n for n in view if n.raw[0] == '<='
               and n.raw[1][0] == 'stepped'][0]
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
    cand = [n for n in view if n.raw[0] == '<='
            and n.raw[1][0] == 'cand'][0]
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
        writes = lambda view: sum(n.head_kind == 'fluent_write'
                                  for n in view)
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
