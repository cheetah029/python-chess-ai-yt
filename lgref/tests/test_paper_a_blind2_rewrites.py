"""The SECOND blind set of behaviour-preserving rewrites (#547).

Four rewrite families written on 2026-12-16 by an agent that never saw
the grouping method, its code or any of its outputs, from GDL keywords
and rule shapes only (`rewrites.BLIND2_REWRITES`). What is pinned here:

  - they sit in their own list and table: every earlier list is
    exactly as before;
  - each is exact (`rewrites.verify`) on every development game: on
    every reachable state of the games small enough to enumerate, and on
    played states of the others;
  - provenance: every new statement has one, non-empty (no family writes
    pure plumbing), and every original statement is covered;
  - each changes the writing of the development games, except where the
    game has nothing it applies to (pinned, with the reason);
  - hand-built cases give exactly the expected text;
  - a deliberately broken twin of each is caught by `verify`.
"""

import pytest

import lgref  # noqa: F401
from lgref.bench import rewrites as R
from lgref.bench import wellformed
from lgref.bench.catalog import game_path, in_split

#: Development games whose reachable states number under 10,000.
EXHAUSTIVE = ('tictactoe', 'nim', 'corridor', 'dropthree', 'montyhall',
              'breakthrough')
#: The other development games: played states only.
PLAYED = ('breakthrough5', 'othello4', 'homestead', 'kriegtictactoe',
          'kriegmnk_5_5_4')
ALL_DEV = EXHAUSTIVE + PLAYED

#: Where a family has nothing to apply to, it leaves the game as is.
UNCHANGED = {
    # no rule has two negated literals over the same variables
    ('tictactoe', 'negation_union'), ('nim', 'negation_union'),
    ('corridor', 'negation_union'), ('breakthrough5', 'negation_union'),
    ('dropthree', 'negation_union'), ('breakthrough', 'negation_union'),
    # no helper of two or more arguments
    ('montyhall', 'pack_args'),
}


def _text(game):
    with open(game_path(game)) as handle:
        return handle.read()


def _forms(text):
    from ggp.infix import parse_infix
    return parse_infix(text)


def _lines(forms):
    return R.to_text(forms).strip().split('\n')


def test_the_development_set_is_the_one_checked():
    assert sorted(ALL_DEV) == sorted(in_split('dev'))


def test_the_second_blind_list_is_separate():
    assert R.BLIND2_REWRITES == ('chain_body', 'constant_table',
                                 'negation_union', 'pack_args')
    assert set(R.BLIND2_FUNCTIONS) == set(R.BLIND2_REWRITES)
    assert R.REWRITES == ('scramble', 'reorder', 'extract', 'inline',
                          'duplicate', 'permute')
    assert R.REPRESENTATION_REWRITES == (
        'successor_relation', 'successor_block', 'next_helper',
        'legal_helper', 'permute_does')
    assert R.BLIND_REWRITES == ('case_split', 'unfold_cases',
                                'implied_legal', 'keyword_reads',
                                'share_condition')
    earlier = set(R.FUNCTIONS) | set(R.BLIND_FUNCTIONS)
    assert not set(R.BLIND2_REWRITES) & earlier


@pytest.mark.parametrize('game', EXHAUSTIVE)
@pytest.mark.parametrize('name', R.BLIND2_REWRITES)
def test_exact_on_every_reachable_state(game, name):
    text = _text(game)
    states, mode = wellformed.walk(text, exhaustive=True, limit=10000)
    assert mode == 'exhaustive'
    assert R.verify(name, text, states) == []


@pytest.mark.parametrize('game', PLAYED)
@pytest.mark.parametrize('name', R.BLIND2_REWRITES)
def test_exact_on_played_states(game, name):
    text = _text(game)
    states, _mode = wellformed.walk(text, games=8, seed=9)
    assert R.verify(name, text, states) == []


@pytest.mark.parametrize('game', ALL_DEV)
@pytest.mark.parametrize('name', R.BLIND2_REWRITES)
def test_provenance(game, name):
    forms = _forms(_text(game))
    new, provenance = R.rewrite(name, forms)
    assert set(provenance) == set(range(len(new)))
    covered = set()
    for sources in provenance.values():
        assert len(sources) == 1           # one original rule, never none
        assert sources <= set(range(len(forms)))
        covered |= sources
    assert covered == set(range(len(forms)))


@pytest.mark.parametrize('game', ALL_DEV)
@pytest.mark.parametrize('name', R.BLIND2_REWRITES)
def test_changes_the_writing_or_says_why(game, name):
    forms = _forms(_text(game))
    new, _p = R.rewrite(name, forms)
    assert (new == forms) == ((game, name) in UNCHANGED)


@pytest.mark.parametrize('game', ALL_DEV)
@pytest.mark.parametrize('name', R.BLIND2_REWRITES)
def test_round_trips_through_infix(game, name):
    """The rewritten description is written and read back unchanged."""
    new, _p = R.rewrite(name, _forms(_text(game)))
    assert _forms(R.to_text(new)) == new


@pytest.mark.parametrize('name', R.BLIND2_REWRITES)
def test_deterministic(name):
    forms = _forms(_text('othello4'))
    assert R.rewrite(name, forms, seed=0) == R.rewrite(name, forms, seed=5)


# ---- hand-built cases with known answers --------------------------------

GAME = '\n'.join([
    'role(a)',                                                    # 0
    'init(n(0))',                                                 # 1
    'step(0,1)',                                                  # 2
    'step(1,2)',                                                  # 3
    'ok(X) :- step(X,Y) & step(Y,Z) & distinct(X,Z)',             # 4
    'far(X) :- distinct(X,0) & step(X,Y) & step(Y,Z)',            # 5
    'legal(a,inc) :- true(n(X)) & ~true(n(2)) & ~blocked & step(X,Y)',  # 6
    'next(n(Y)) :- true(n(X)) & step(X,Y) & does(a,inc)',         # 7
    'blocked :- true(n(K1)) & step(K1,3)',                        # 8
    'mixed(X) :- step(X,Y) & ~true(n(X)) & ~true(n(Y))',          # 9
    'terminal :- true(n(2))',                                     # 10
    'goal(a,100) :- true(n(2)) & ok(0) & ~far(1)',                # 11
]) + '\n'


def _states(text):
    states, mode = wellformed.walk(text, exhaustive=True)
    assert mode == 'exhaustive'
    return states


def test_chain_body_by_hand():
    new, prov = R.chain_body(_forms(GAME))
    lines = _lines(new)
    assert lines[4:7] == [
        'link4_1(X,Y) :- step(X,Y)',
        'link4_2(X,Z) :- link4_1(X,Y) & step(Y,Z)',
        'ok(X) :- link4_2(X,Z) & distinct(X,Z)']
    # a check before the literal that binds its variable: not chained
    assert lines[7] == 'far(X) :- distinct(X,0) & step(X,Y) & step(Y,Z)'
    # a head variable is passed on even when no later literal reads it;
    # a variable read by nothing later is dropped (the link-free head)
    assert 'link7_1(X) :- true(n(X))' in lines
    assert 'link7_2(Y) :- link7_1(X) & step(X,Y)' in lines
    assert 'next(n(Y)) :- link7_2(Y) & does(a,inc)' in lines
    # a zero-argument link
    assert 'link11_1 :- true(n(2))' in lines
    assert 'link11_2 :- link11_1 & ok(0)' in lines
    assert 'goal(a,100) :- link11_2 & ~far(1)' in lines
    assert {k for k, v in prov.items() if v == {4}} == {4, 5, 6}
    assert R.verify('chain_body', GAME, _states(GAME)) == []


def test_constant_table_by_hand():
    new, prov = R.constant_table(_forms(GAME))
    lines = _lines(new)
    assert 'table7(a,inc)' in lines
    assert ('next(n(Y)) :- table7(K1,K2) & true(n(X)) & step(X,Y) & '
            'does(K1,K2)') in lines
    # a variable already called K1 in the rule: the new one is K2
    assert 'table8(3)' in lines
    assert 'blocked :- table8(K2) & true(n(K1)) & step(K1,K2)' in lines
    # constants under negation, in the head, and the same constant twice
    assert 'table11(a,100,2,0,1)' in lines
    assert ('goal(K1,K2) :- table11(K1,K2,K3,K4,K5) & true(n(K3)) & '
            'ok(K4) & ~far(K5)') in lines
    assert 'table5(0)' in lines
    # facts are never rewritten
    assert lines[:4] == ['role(a)', 'init(n(0))', 'step(0,1)', 'step(1,2)']
    assert prov[lines.index('table7(a,inc)')] == {7}
    assert R.verify('constant_table', GAME, _states(GAME)) == []


def test_negation_union_by_hand():
    new, prov = R.negation_union(_forms(GAME))
    lines = _lines(new)
    assert lines[6:9] == [
        'legal(a,inc) :- true(n(X)) & ~anyof6_1 & step(X,Y)',
        'anyof6_1 :- true(n(2))',
        'anyof6_1 :- blocked']
    # different variables ({X} and {Y}): left alone
    assert 'mixed(X) :- step(X,Y) & ~true(n(X)) & ~true(n(Y))' in lines
    assert prov[7] == prov[8] == {6}
    assert R.verify('negation_union', GAME, _states(GAME)) == []


def test_negation_union_keeps_the_last_place_and_groups_apart():
    text = '\n'.join([
        'role(a)', 'init(s(1))', 'v(1)', 'v(2)',
        'p(X) :- v(X) & ~true(s(X)) & v(Y) & ~q(X) & ~q(Y) & ~true(s(Y))',
        'q(2)',
        'legal(a,go) :- p(X)', 'next(s(X)) :- p(X)',
        'terminal :- true(s(2))', 'goal(a,100) :- true(s(2))']) + '\n'
    new, _p = R.negation_union(_forms(text))
    lines = _lines(new)
    assert lines[4:9] == [
        'p(X) :- v(X) & v(Y) & ~anyof4_1(X) & ~anyof4_2(Y)',
        'anyof4_1(X) :- true(s(X))', 'anyof4_1(X) :- q(X)',
        'anyof4_2(Y) :- q(Y)', 'anyof4_2(Y) :- true(s(Y))']
    assert R.verify('negation_union', text, _states(text)) == []


def test_pack_args_by_hand():
    text = GAME + 'tup(1)\n'      # a name already taken: tup_ is used
    new, prov = R.pack_args(_forms(text))
    lines = _lines(new)
    assert lines[2:5] == ['step(tup_(0,1))', 'step(tup_(1,2))',
                          'ok(X) :- step(tup_(X,Y)) & step(tup_(Y,Z)) & '
                          'distinct(X,Z)']
    # one-argument helpers are untouched
    assert 'goal(a,100) :- true(n(2)) & ok(0) & ~far(1)' in lines
    assert prov == {i: {i} for i in range(len(new))}
    assert R.verify('pack_args', text, _states(text)) == []


def test_pack_args_skips_a_helper_named_inside_a_term():
    text = '\n'.join([
        'role(a)', 'init(n(0))', 'step(0,1)', 'pair(0,1)',
        'legal(a,step(X,Y)) :- true(n(X)) & step(X,Y) & pair(X,Y)',
        'next(n(Y)) :- does(a,step(X,Y))',
        'terminal :- true(n(1))', 'goal(a,100) :- true(n(1))']) + '\n'
    assert R.packable(_forms(text)) == {'pair': 2}
    new, _p = R.pack_args(_forms(text))
    assert ('legal(a,step(X,Y)) :- true(n(X)) & step(X,Y) & '
            'pair(tup(X,Y))') in _lines(new)
    assert R.verify('pack_args', text, _states(text)) == []


# ---- broken twins must be caught ------------------------------------------

def _chained(new, prov):
    """Positions of the statements that came from a chained rule."""
    count = {}
    for sources in prov.values():
        key = frozenset(sources)
        count[key] = count.get(key, 0) + 1
    return [i for i in range(len(new)) if count[frozenset(prov[i])] > 1]


def _broken_chain(forms):
    """The first check (`not`, `distinct`) in a chained rule is lost."""
    new, prov = R.chain_body(forms)
    for i in _chained(new, prov):
        body = R._body(new[i])
        checks = [g for g in body if R._is_check(g)]
        if checks:
            body.remove(checks[0])
            new[i] = R._rule(R._head(new[i]), body)
            return new, prov
    raise AssertionError('no chained check')


def _broken_table(forms):
    """Every table with two or more values has them rotated by one."""
    names = R._all_names(forms)
    new, prov = R.constant_table(forms)
    for i, form in enumerate(new):
        if (not R._is_rule(form) and isinstance(form, tuple)
                and form[0] not in names and len(set(form[1:])) >= 2):
            new[i] = (form[0],) + form[2:] + (form[1],)
    return new, prov


def _broken_union(forms):
    """One definition of the first union helper is lost: ~A & ~B
    becomes ~A alone."""
    names = R._all_names(forms)
    new, prov = R.negation_union(forms)
    for i, form in enumerate(new):
        if R._is_rule(form) and R._name(R._head(form)) not in names:
            keep = [j for j in range(len(new)) if j != i]
            return ([new[j] for j in keep],
                    {k: prov[j] for k, j in enumerate(keep)})
    raise AssertionError('no union helper')


def _broken_pack(forms):
    """Definitions pack the arguments in reverse order; calls do not."""
    packed = R.packable(forms)
    new, prov = R.pack_args(forms)
    out = []
    for form in new:
        head = R._head(form)
        if isinstance(head, tuple) and head and head[0] in packed:
            inner = head[1]
            head = (head[0], (inner[0],) + tuple(reversed(inner[1:])))
            form = R._rule(head, R._body(form)) if R._is_rule(form) \
                else head
        out.append(form)
    return out, prov


BROKEN = {'chain_body': ('tictactoe', _broken_chain),
          'constant_table': ('tictactoe', _broken_table),
          'negation_union': ('montyhall', _broken_union),
          'pack_args': ('tictactoe', _broken_pack)}


@pytest.mark.parametrize('name', R.BLIND2_REWRITES)
def test_verify_catches_a_broken_twin(name, monkeypatch):
    game, broken = BROKEN[name]
    text = _text(game)
    states, _ = wellformed.walk(text, games=10, seed=0)
    assert R.verify(name, text, states) == []
    monkeypatch.setitem(R.BLIND2_FUNCTIONS, name,
                        lambda forms, seed=0: broken(list(forms)))
    assert R.verify(name, text, states), name
