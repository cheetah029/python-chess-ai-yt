"""V2.3's readings of rules that say the same in another way (2026-12-29): each on small hand-made games whose right answer is
known, and `agreeing` against its plain definition."""
import itertools
import random

import pytest

from ggp.infix import parse_infix
from lgref.bench import catalog, experiments, methods, rewrites
from lgref.identify import v23_order as order
from lgref.identify.clauses import normalize


def read(function, text):
    """(the statements as `function` reads them, as text; what else it returns)."""
    with order.scope():
        out = function(order.category_names(parse_infix(text)))
    forms, more = out if isinstance(out, tuple) else (out, None)
    return [rewrites.to_text([f]).strip().replace('r:', '').replace('f:', '').replace('o:', '') for f in forms], more


# --- a rule for one value and for all others ---------------------------------

def test_a_rule_split_by_a_value_is_one_rule():
    said, part = read(order.fold_values, 'h(X) :- p(X) & distinct(X,b)\nh(b) :- p(b)\n')
    assert said[0] == 'h(X) :- p(X)' and part == {1: 0}


def test_a_rule_split_twice_is_one_rule():
    said, part = read(order.fold_values, 'h(X,Y) :- p(X,Y) & distinct(X,b) & distinct(Y,1)\nh(b,Y) :- p(b,Y) & distinct(Y,1)\n'
                                         'h(Z,1) :- p(Z,1) & distinct(b,Z)\nh(b,1) :- p(b,1)\n')
    assert said[0] == 'h(X,Y) :- p(X,Y)' and part == {1: 0, 2: 0, 3: 0}


@pytest.mark.parametrize('text', [
    'h(X) :- p(X) & distinct(X,a)\nh(a) :- q(a)\n',                         # another condition
    'h(X) :- p(X,Y) & distinct(X,Y)\nh(a) :- p(a,a)\n',                     # not a value but a variable
    'h(X,Y) :- p(X,Y) & distinct(X,b) & distinct(Y,1)\nh(b,Y) :- p(b,Y) & distinct(Y,1)\n'
    'h(Z,1) :- p(Z,1) & distinct(b,Z)\n',                                   # one of four parts missing: two ways to join
])
def test_other_rules_are_not_joined(text):
    assert read(order.fold_values, text)[1] == {}


# --- names for a denial -------------------------------------------------------

def test_a_helper_that_repeats_a_condition_is_only_its_denial():
    said, users = read(order.named_denials, 'free(X) :- at(X,Y) & ~hit(X)\nkeep(X) :- at(X,Z) & free(X) & t(X)\n')
    assert said[1] == 'keep(X) :- at(X,Z) & ~hit(X) & t(X)' and users == {0: {1}}


@pytest.mark.parametrize('text', [
    'free(X) :- at(X) & ~hit(X)\nkeep(X) :- free(X) & t(X)\n',              # the rule does not say the rest
    'free(X) :- at(X) & ~hit(X)\nkeep(X) :- at(X) & ~free(X)\n',            # the helper is denied
    'free(X) :- at(X) & ~hit(X)\nkeep(X) :- at(X) & free(X)\nz(X) :- free(X)\n',     # one of two rules does not say it
    'free(X) :- at(X) & ~hit(X)\nfree(X) :- new(X)\nkeep(X) :- at(X) & free(X)\n',   # another way to be free
])
def test_other_helpers_stay(text):
    assert read(order.named_denials, text)[1] == {}


# --- what a variable can be ---------------------------------------------------

LIST = 'index(1)\nindex(2)\n'


def test_a_range_that_the_facts_prove_is_not_read():
    said, _ = read(order.without_sure_ranges, LIST + 'init(c(1))\nnext(c(X)) :- true(c(X)) & index(X)\nt(X) :- true(c(X)) & index(X)\n')
    assert said[-2:] == ['next(c(X)) :- true(c(X))', 't(X) :- true(c(X))']


@pytest.mark.parametrize('text', [
    'init(c(3))\nt(X) :- true(c(X)) & index(X)\n',                          # a fact outside the list
    'init(c(1))\nt(X) :- index(X) & ~true(c(X))\n',                         # only the list says what X is
    'succ(1,2)\nsucc(2,3)\ninit(c(1))\nnext(c(Y)) :- true(c(X)) & succ(X,Y)\nt(X) :- true(c(X)) & index(X)\n',
    'init(c(1))\nnext(F) :- does(R,M) & after(F,R,M)\nafter(c(3),R,M) :- legal(R,M)\nt(X) :- true(c(X)) & index(X)\n',
])
def test_a_range_that_is_needed_stays(text):
    said, _ = read(order.without_sure_ranges, LIST + text)
    assert said == read(lambda forms: forms, LIST + text)[0]


def test_one_range_among_many_rules_is_not_read_either():
    """Royal Chess: 8 of its 380 conditioned rules repeat a range. While so few were kept, the endgame's groups depended on them."""
    many = ''.join('p%d(X) :- q%d(X) & r%d(X)\n' % (i, i, i) for i in range(200))
    said, _ = read(order.without_sure_ranges, LIST + many + 'init(c(1))\nnext(c(X)) :- true(c(X))\nt(X) :- true(c(X)) & index(X)\n')
    assert said[-1] == 't(X) :- true(c(X))'


# --- a fact for each player ---------------------------------------------------

TURNS = ('role(x)\nrole(o)\ninit(control_x)\nlegal(x,go) :- true(control_x)\nlegal(o,go) :- true(control_o)\n'
         'next(won_x(N)) :- true(won_x(N)) & ~win(x)\nnext(won_o(N)) :- true(won_o(N)) & ~win(o)\n')


def test_a_fact_for_each_player_is_one_fact():
    said, _ = read(order.players_facts, TURNS)
    assert said[2].endswith('control_o control_x(x))') and 'won_o won_x(o,N)' in said[-1]


def test_facts_used_differently_stay_two():
    text = 'role(x)\nrole(o)\nlegal(x,go) :- true(ready_x)\nlegal(o,stop) :- true(tired_o) & true(late)\nnext(ready_x) :- true(late)\n'
    assert read(order.players_facts, text)[0] == read(lambda forms: forms, text)[0]


# --- the two players exchanged --------------------------------------------------

def test_exchanged_players():
    def rules(text):
        with order.scope():
            return order.category_names(parse_infix(text))
    players = ['o:o', 'o:x']
    assert order.exchanged(*rules('legal(x,noop) :- true(control(o))\nlegal(o,noop) :- true(control(x))\n'), players)
    assert not order.exchanged(*rules('legal(x,noop) :- true(control(o))\nlegal(o,noop) :- true(control(o))\n'), players)


# --- the consensus ----------------------------------------------------------------

def plain(ids, together, runs, share):
    """`agreeing` as its docstring says it, over all pairs of groups every time."""
    groups = [frozenset([i]) for i in ids]
    while True:
        mean = {(a, b): round(sum(together.get(frozenset((x, y)), 0) / runs for x in a for y in b) / (len(a) * len(b)), 9)
                for a, b in itertools.combinations(groups, 2)}
        best = max(mean.values(), default=0)
        if best < share or best <= 0:
            return set(groups)
        joins = [set(pair) for pair, value in mean.items() if value == best]
        again = True
        while again:
            again = False
            for a, b in itertools.combinations(joins, 2):
                if a & b:
                    a |= b
                    joins.remove(b)
                    again = True
                    break
        groups = [g for g in groups if not any(g in j for j in joins)] + [frozenset().union(*j) for j in joins]


def test_agreeing_is_what_it_says_in_any_order():
    for k in range(150):
        rng = random.Random(k)
        ids = ['s%d' % i for i in range(rng.randint(2, 8))]
        together = {frozenset(p): rng.choice([8, 16, 20, 24, 32]) for p in itertools.combinations(ids, 2) if rng.random() < .6}
        share = rng.choice([.4, .7])
        want = plain(ids, together, 32, share)
        mixed, items = ids[:], list(together.items())
        rng.shuffle(mixed)
        rng.shuffle(items)
        for a, b in ((ids, together), (mixed, dict(items))):
            assert {frozenset(g) for g in order.agreeing(a, b, 32, share)} == want


def test_two_runs_that_differ_cut_no_group():
    pair = frozenset
    together = {pair('ab'): 32, pair('cd'): 32, pair('ac'): 30, pair('ad'): 30, pair('bc'): 30, pair('bd'): 30}
    assert order.agreeing('abcd', together, 32, order.AGREE) == [['a', 'b', 'c', 'd']]


# --- moves that would undo a division -----------------------------------------------

def test_helpers_make_no_group_that_would_be_divided_again():
    big, small, more = frozenset(range(20)), frozenset(range(100, 104)), frozenset(range(200, 215))
    groups = [big, small | more]
    assert order.fitting(groups, [(more, 0), (small, 0)]) == [(small, 0)]
    large = frozenset(range(order.LARGE))
    assert order.fitting([large, more], [(more, 0)]) == [(more, 0)]         # it is that large already


# --- what is remembered -------------------------------------------------------------------

KEPT = ('next(owes(P)) :- does(P,borrow)\nnext(has(P,3)) :- does(P,borrow)\nnext(owes(P)) :- true(owes(P))\nnext(paid(P)) :- true(paid(P))\n'
        'next(paid(P)) :- does(P,repay)\nlegal(P,repay) :- true(owes(P))\n')


@pytest.mark.parametrize('groups, want', [
    ([(0, 1), (2, 3), (4, 5)], [(0, 1, 2), (3, 4, 5)]),                     # each with what makes it true
    ([(0, 1, 2), (3, 4, 5)], None),                                         # it is there already
    ([(0, 2), (1, 5), (3, 4)], None),
])
def test_what_simply_stays_goes_with_what_makes_it_true(groups, want):
    nodes = normalize(parse_infix(KEPT))
    ids = [n.node_id for n in sorted(nodes, key=lambda n: n.index)]
    with order.scope():
        got = order.place_kept(nodes, [frozenset(ids[i] for i in g) for g in groups])
    assert sorted(tuple(sorted(ids.index(s) for s in g)) for g in got) == sorted(want or groups)


HIRED = ('legal(P,hire) :- true(rich(P))\nnext(hired(P)) :- does(P,hire)\nnext(hired(P)) :- true(hired(P)) & ~quits(P)\n'
         'quits(P) :- true(hired(P)) & true(broke(P))\nbonus(P,1) :- true(hired(P))\nbonus(P,0) :- role(P) & ~true(hired(P))\n')


@pytest.mark.parametrize('extra, groups, want', [
    ('', [(0, 1), (2, 3, 4, 5)], [(0, 1, 2, 3), (4, 5)]),                   # with what ends it
    ('sad(P) :- quits(P)\n', [(0, 1), (2, 3, 4, 5, 6)], [(0, 1, 2), (3, 4, 5, 6)]),       # something else needs that
    ('next(hired(P)) :- true(gift(P))\n', [(0, 1), (2, 3, 4, 5), (6,)], None),          # two groups make it true
])
def test_what_stays_unless_something_happens_goes_with_what_makes_it_true(extra, groups, want):
    nodes = normalize(parse_infix(HIRED + extra))
    ids = [n.node_id for n in sorted(nodes, key=lambda n: n.index)]
    with order.scope():
        nodes = order.named_nodes(order.category_names(parse_infix(HIRED + extra)), ids)
        got = order.place_kept(nodes, [frozenset(ids[i] for i in g) for g in groups])
    assert sorted(tuple(sorted(ids.index(s) for s in g)) for g in got) == sorted(want or groups)


def test_a_helper_that_only_strangers_use_is_a_stranger():
    text = ('says(X) :- true(X)\nsays(X) :- soon(X)\nflag(yes) :- says(on)\nflag(no) :- ~says(on)\nfilled(F) :- says(at(F))\n'
            'kept(F) :- says(mark(F)) & filled(F)\nname(Y,Z) :- flag(Y) & zone(Z) & old(Y)\nold(Y) :- true(was(Y))\n'
            'row(F) :- filled(F) & kept(F) & long(F) & says(F)\nlong(F) :- true(size(F))\nall(F) :- filled(F) & long(F)\n')
    forms = order.category_names(parse_infix(text))
    ids = ['s%d' % i for i in range(len(forms))]
    with order.scope():
        got = order.strangers_home(order.named_nodes(forms, ids), [frozenset(ids[:6]), frozenset(ids[6:8]), frozenset(ids[8:])])
    assert set(got) == {frozenset(ids[:2]), frozenset(ids[2:4] + ids[6:8]), frozenset(ids[4:6] + ids[8:])}


def test_what_simply_stays_moves_also_under_a_name():
    """tricks_mini `next_helper`: the rule that only hands it on goes along, and is no second rule that makes it true."""
    from lgref.identify import v23
    text = ('next(played(P)) :- does(P,play)\nlegal(P,play) :- true(ready(P))\nnext(played(P)) :- via(P)\n'
            'via(P) :- true(played(P)) & ~done\nbeaten(P) :- true(played(P))\nwinner(P) :- true(played(P)) & ~beaten(P)\n')
    forms = order.category_names(parse_infix(text))
    ids = ['s%d' % i for i in range(len(forms))]
    with order.scope():
        view = v23.analyse(order.named_nodes(forms, ids), v23.RULES_C3F12L, with_twins=True)[0]
        got = order.place_kept(view, [frozenset(ids[:2]), frozenset(ids[2:])])
    assert {frozenset(ids[:4]), frozenset(ids[4:])} == set(got)


def test_two_strangers_do_not_keep_each_other():
    """Royal Chess: `flag` and `filled` both use `says`, and nothing in their group uses either."""
    text = ('says(X) :- true(X)\nsays(X) :- soon(X)\nflag(yes) :- says(on)\nflag(no) :- ~says(on)\nfilled(F) :- says(at(F))\n'
            'filled(F) :- says(wall(F))\nname(Y,Z) :- flag(Y) & zone(Z) & old(Y)\nold(Y) :- true(was(Y))\nrow(F) :- filled(F) & long(F) & says(F)\n'
            'long(F) :- true(size(F))\n')
    forms = order.category_names(parse_infix(text))
    ids = ['s%d' % i for i in range(len(forms))]
    with order.scope():
        got = order.strangers_home(order.named_nodes(forms, ids), [frozenset(ids[:6]), frozenset(ids[6:8]), frozenset(ids[8:])])
    assert set(got) == {frozenset(ids[:2]), frozenset(ids[2:4] + ids[6:8]), frozenset(ids[4:6] + ids[8:])}


# --- records of the last turn ---------------------------------------------------------------

MOVES = ''.join('legal(P,%s(X)) :- true(free(X))\n' % m for m in ('step', 'jump', 'slide', 'pass'))


def records(text):
    forms = order.category_names(parse_infix(MOVES + text))
    with order.scope():
        nodes = order.named_nodes(forms, ['s%d' % i for i in range(len(forms))])
        return {int(s[1:]) - 4 for s in order.turn_records(nodes)}


def test_what_the_last_turn_leaves_behind_is_one_rule():
    assert records('next(armed(X)) :- does(P,step(X)) & foe(P)\nnext(armed(X)) :- does(P,jump(Y)) & near(X,Y)\n'
                   'next(armed(Y)) :- does(P,slide(Y)) & true(lit(Y))\nnext(armed(X)) :- does(P,slide(X)) & ~foe(P)\n') == {0, 1, 2, 3}


@pytest.mark.parametrize('text', [
    'next(at(X)) :- does(P,step(X))\nnext(at(X)) :- does(P,jump(X))\nnext(at(X)) :- does(P,slide(X))\nnext(at(X)) :- true(at(X)) & ~gone(X)\n',
    'next(sum(N)) :- does(P,step(X)) & true(sum(M)) & up(M,N)\nnext(sum(N)) :- does(P,jump(X)) & true(sum(M)) & twice(M,N)\n'
    'next(sum(0)) :- does(P,slide(X))\n',                                     # a score that the moves change
    'next(red(X)) :- does(P,step(X))\nnext(red(X)) :- does(P,jump(X))\n',       # two moves of four
    'next(on) :- does(P,step(X))\nnext(on) :- does(P,jump(X))\nnext(on) :- does(P,slide(X))\nnext(on) :- true(night)\n',  # not only moves
    'next(hand(P,X)) :- does(P,step(X))\nnext(hand(P,X)) :- does(P,jump(X))\nnext(hand(P,X)) :- does(P,slide(X))\n'
    'next(hand(P,X)) :- true(hand(P,X)) & ~does(P,pass(X))\n',                  # cards drawn stay
])
def test_what_stays_or_changes_is_no_record_of_the_last_turn(text):
    assert records(text) == set()


# --- whole games ------------------------------------------------------------------

def shape(game, name=None):
    with open(catalog.game_path(game)) as handle:
        forms = parse_infix(handle.read())
    if name:
        forms = rewrites.rewrite(name, forms)[0]
    grouping = experiments.grouping_for('lgref_v23', normalize(forms), 0)
    return grouping, forms


def test_the_turn_is_one_group_however_it_is_written():
    grouping, forms = shape('nim')
    at = {n.node_id: n.index for n in normalize(forms)}
    turn = {i for i, f in enumerate(forms) if f[0] == '<=' and ('noop' in repr(f[1]) or f[1][0] == 'next' and 'control' in repr(f[1]))}
    assert turn in [{at[s] for s in g} for g in grouping.groups]


def test_the_definition_of_a_line_stays_apart_from_the_endings():
    for name in (None, 'case_split'):
        grouping, forms = shape('dropthree', name)
        at = {n.node_id: n.index for n in normalize(forms)}
        heads = [{str(forms[at[s]][1][0] if forms[at[s]][0] == '<=' and not isinstance(forms[at[s]][1], str)
                      else forms[at[s]][1]) for s in g} for g in grouping.groups]
        assert not any('line' in h and ('goal' in h or 'terminal' in h) for h in heads)


@pytest.mark.parametrize('game', ['nim', 'dropthree', 'corridor'])
def test_what_is_deleted_are_the_groups_shown(game):
    grouping, _forms = shape(game)
    setup = frozenset(grouping.info.get('setup') or ())
    shown = {frozenset(g) for g in grouping.groups} - {setup}
    assert {frozenset(c.core) for c in grouping.candidates if c.level == 'display'} == shown
    assert {frozenset(g) for g, _shared in grouping.contexts[-1]} == {frozenset(g) for g in grouping.groups}
    assert len(grouping.node_ids) == len(set(grouping.node_ids))


# --- found by review 22 (2026-12-29) -----------------------------------------------------------

HOT = """role(x)
init(at(1))
init(at(2))
free(X) :- true(at(X)) & ~true(hot(X))
open(X) :- true(at(X)) & ~true(hot(X))
legal(x,heat(X)) :- true(at(X)) & free(X)
legal(x,cool(X)) :- %s
next(hot(X)) :- does(x,heat(X))
next(at(X)) :- true(at(X))
terminal :- true(hot(1))
goal(x,100) :- true(hot(1))
goal(x,0) :- ~true(hot(1))
"""


@pytest.mark.parametrize('cool', ['open(X)', 'true(at(X)) & open(X)'])
def test_a_helper_written_twice_is_in_a_group(cool):
    seen = []
    for lines in (list(range(12)), [0, 1, 2, 4, 3] + list(range(5, 12))):
        forms = parse_infix(HOT % cool)
        forms = [forms[i] for i in lines]
        nodes = normalize(forms)
        at = {n.node_id: lines[n.index] for n in nodes}
        groups = experiments.grouping_for('lgref_v23', nodes, 0).groups
        assert set().union(*({at[s] for s in g} for g in groups)) == set(range(12))
        seen.append({frozenset(at[s] for s in g) for g in groups})
    assert seen[0] == seen[1]


@pytest.mark.parametrize('text', [
    # opposite effects are what each move does
    'next(door(open)) :- does(P,step(X))\nnext(door(shut)) :- does(P,jump(X))\nnext(door(shut)) :- does(P,slide(X))\nnext(door(bolt)) :- does(P,pass(X))\n',
    'next(coming(P,up)) :- does(P,step(X))\nnext(coming(P,down)) :- does(P,jump(X))\nnext(coming(P,none)) :- does(P,slide(X))\n',
])
def test_opposite_effects_are_no_record_of_the_last_turn(text):
    assert records(text) == set()


def test_a_fact_without_arguments_that_a_helper_keeps_is_no_record():
    from lgref.identify import v23
    forms = order.category_names(parse_infix(MOVES + 'next(F) :- persists(F)\npersists(lit) :- true(lit)\npersists(ash(X)) :- true(ash(X))\n'
                                             'next(lit) :- does(P,step(X))\nnext(lit) :- does(P,jump(X))\nnext(lit) :- does(P,slide(X))\n'))
    with order.scope():
        view = v23.analyse(order.named_nodes(forms, ['s%d' % i for i in range(len(forms))]), v23.RULES_C3F12L, with_twins=True)[0]
        assert order.turn_records([n for n in view if n.index != 4]) == {}


def test_facts_that_also_stand_in_a_relation_stay():
    text = ('role(x)\nrole(o)\ninit(score_x(0))\ninit(score_o(0))\nnext(F) :- does(R,M) & after(F,R,M)\n'
            'after(score_x(N),x,hit) :- true(score_x(K)) & succ(K,N)\nafter(score_o(N),o,hit) :- true(score_o(K)) & succ(K,N)\n'
            'goal(x,N) :- true(score_x(N))\ngoal(o,N) :- true(score_o(N))\n')
    assert read(order.players_facts, text)[0] == read(lambda forms: forms, text)[0]


def test_a_list_name_with_two_arguments_is_another_relation():
    text = 'index(1)\nindex(2)\nindex(1,5)\nz(5)\ninit(c(1))\nnext(c(X)) :- true(c(X))\nlegal(x,go(X)) :- true(c(X)) & index(X,Y) & z(Y)\n'
    assert read(order.without_sure_ranges, text)[0] == read(lambda forms: forms, text)[0]


def test_how_a_piece_dies_does_not_go_to_the_move_that_revives_it():
    text = ('aim(Q,L) :- foe(P,Q) & does(P,shoot(L))\nshot(P) :- aim(P,L) & true(in(P,L))\nnext(alive(P)) :- true(alive(P)) & ~shot(P)\n'
            'legal(P,shoot(L)) :- true(in(P,L))\nnext(alive(P)) :- does(P,pray)\nlegal(P,pray) :- role(P)\n')
    forms = order.category_names(parse_infix(text))
    ids = ['s%d' % i for i in range(6)]
    groups = [frozenset(ids[:4]), frozenset(ids[4:])]
    with order.scope():
        assert set(order.place_kept(order.named_nodes(forms, ids), groups)) == set(groups)


def test_a_condition_said_twice_in_two_ways_is_one():
    said, part = read(order.fold_values, 'h(X) :- p(X) & distinct(X,b) & distinct(b,X)\nh(b) :- p(b)\n')
    assert said[0] == 'h(X) :- p(X)' and part == {1: 0}


# --- found by review 23 (2026-12-29) -----------------------------------------------------------

HEAT = """role(x)
role(o)
opponent(x,o)
opponent(o,x)
sq(1)
sq(2)
sq(3)
init(control(x))
init(round(1))
succ(1,2)
succ(2,3)
succ(3,4)
succ(4,5)
next(round(N)) :- true(round(M)) & succ(M,N)
next(control(Q)) :- true(control(P)) & opponent(P,Q)
legal(P,noop) :- true(control(Q)) & opponent(P,Q)
legal(P,heat(X)) :- true(control(P)) & sq(X)
next(hot(P,X)) :- does(P,heat(X)) & sq(X)
next(hot(P,X)) :- true(hot(P,X)) & ~cooled(P,X)
legal(P,cool(X)) :- true(control(P)) & opponent(P,Q) & true(hot(Q,X))
cooled(P,X) :- does(Q,cool(X)) & opponent(P,Q)
%s
terminal :- line(P)
terminal :- true(round(5))
goal(P,100) :- line(P)
goal(P,0) :- role(P) & ~line(P)
"""


@pytest.mark.parametrize('line', [
    'line(P) :- opponent(P,Q) & true(hot(P,1)) & ~true(hot(Q,1))',
    'line(P) :- role(P) & role(Q) & distinct(P,Q) & true(hot(P,1)) & ~true(hot(Q,1))',
    'line(x) :- true(hot(x,1)) & ~true(hot(o,1))\nline(o) :- true(hot(o,1)) & ~true(hot(x,1))',
])
def test_what_winning_is_stays_with_the_endings(line):
    forms = parse_infix(HEAT % line)
    nodes = normalize(forms)
    text = {n.node_id: rewrites.to_text([forms[n.index]]) for n in nodes}
    for g in experiments.grouping_for('lgref_v23', nodes, 0).groups:
        said = [text[s] for s in g]
        if any(t.startswith('line(') for t in said):
            assert any(t.startswith('goal(') for t in said) and not any('heat' in t for t in said)


def test_a_place_is_no_record_of_the_last_turn():
    text = ('legal(P,walk(X,Y)) :- true(pos(P,X)) & succ(X,Y)\nnext(pos(P,Y)) :- does(P,walk(X,Y))\n'
            'legal(P,run(X,Y)) :- stands(P,X) & two(X,Y) & true(fuel(P))\nnext(pos(P,Y)) :- does(P,run(X,Y)) & open(Y)\n'
            'next(pos(P,X)) :- does(P,run(X,Y)) & ~open(Y)\nstands(P,X) :- true(pos(P,X))\n'
            'legal(P,warp(Q,Y)) :- true(pos(Q,Y)) & distinct(P,Q)\nnext(pos(P,Y)) :- does(P,warp(Q,Y))\n')
    forms = order.category_names(parse_infix(text))
    with order.scope():
        assert order.turn_records(order.named_nodes(forms, ['s%d' % i for i in range(len(forms))])) == {}


def kept(text, groups):
    forms = order.category_names(parse_infix(text))
    ids = ['s%d' % i for i in range(len(forms))]
    with order.scope():
        got = order.place_kept(order.named_nodes(forms, ids), [frozenset(ids[i] for i in g) for g in groups])
    return sorted(tuple(sorted(ids.index(s) for s in g)) for g in got)


def test_what_stays_takes_all_that_only_it_uses_along():
    text = ('next(p(X)) :- does(P,put(X))\nlegal(P,put(X)) :- sq(X)\nnext(p(X)) :- true(p(X)) & ~hit(X)\nhit(X) :- true(q(X)) & near(X)\n'
            'hit(X) :- hit(X) & true(q(X))\nnear(X) :- true(z(X))\nsq(1)\nsq(2)\n')
    assert kept(text, [(0, 1), (2, 3, 4, 5, 6, 7)]) == [(0, 1, 2, 3, 4, 5), (6, 7)]


def test_one_name_with_two_numbers_of_arguments_is_two_facts():
    text = ('next(p(X)) :- does(P,put(X))\nlegal(P,put(X)) :- sq(X)\nnext(p(X,Y)) :- true(p(X,Y))\nedge(X) :- true(p(X,Y))\nend(X) :- edge(X)\n')
    assert kept(text, [(0, 1), (2, 3, 4)]) == [(0, 1), (2, 3, 4)]


def test_a_part_that_only_the_strangers_use_keeps_them():
    text = ('part(X) :- true(at(X))\npart(X) :- true(on(X))\none(X) :- part(X) & true(a(X))\ntwo(X) :- part(X) & true(b(X))\nr(X) :- true(c(X))\n'
            'r(X) :- true(d(X))\nu(X) :- one(X) & true(e(X))\nu(X) :- true(f(X))\nv(X) :- two(X) & true(g(X))\nv(X) :- true(h(X))\n')
    forms = order.category_names(parse_infix(text))
    ids = ['s%d' % i for i in range(len(forms))]
    groups = [frozenset(ids[:6]), frozenset(ids[6:8]), frozenset(ids[8:])]
    with order.scope():
        assert set(order.strangers_home(order.named_nodes(forms, ids), groups)) == set(groups)


def test_two_rules_change_no_reading_of_a_large_game():
    rules = ['r%d(X) :- true(at(X,%d))' % (i, i) for i in range(100)]
    with order.scope():
        forms = order.category_names(parse_infix('\n'.join(rules)))
        assert order.few(forms[:2], forms) and not order.few(forms[:3], forms)


# --- an effect goes to its cause -----------------------------------------------------------------

def effects(text, groups):
    from lgref.identify import v23
    forms = order.category_names(parse_infix(text))
    ids = ['s%d' % i for i in range(len(forms))]
    with order.scope():
        view = v23.analyse(order.named_nodes(forms, ids), v23.RULES_C3F12L, with_twins=True)[0]
        got = order.place_effects(view, [frozenset(ids[i] for i in g) for g in groups])
    return sorted(tuple(sorted(ids.index(s) for s in g)) for g in got)


HOUSE = ('heats(P) :- true(winter) & true(wood(P))\nwarm(P) :- heats(P)\nripe(P) :- true(tree(P)) & ~true(winter)\n'
         'next(fruit(P)) :- ripe(P) & true(basket(P))\nnext(wood(P)) :- %s\n')


def test_an_effect_that_no_move_makes_goes_to_its_cause():
    assert effects(HOUSE % 'heats(P) & true(stock(P))', [(0, 1), (2, 3, 4)]) == [(0, 1, 4), (2, 3)]


def test_an_effect_that_only_its_own_group_reads_stays():
    """light_cycles_3p: who has crashed is recorded for the payoffs."""
    text = ('crash(P) :- true(at(P,X)) & true(wall(X))\nout(P) :- crash(P)\ngoal(P,50) :- true(fell(P))\n'
            'goal(P,0) :- role(P) & ~true(fell(P))\nnext(fell(P)) :- crash(P)\n')
    assert effects(text, [(0, 1), (2, 3, 4)]) == [(0, 1), (2, 3, 4)]
    assert effects(text + 'legal(P,rest) :- true(fell(P))\n', [(0, 1), (2, 3, 4), (5,)]) == [(0, 1, 4), (2, 3), (5,)]


def test_two_effects_of_one_cause_go_together():
    text = HOUSE % 'heats(P) & true(stock(P))' + 'next(ash(P)) :- heats(P) & true(hearth(P))\n'
    assert effects(text, [(0, 1), (2, 3, 4, 5)]) == [(0, 1, 4, 5), (2, 3)]


def test_the_rule_that_hands_an_effect_on_goes_along():
    text = HOUSE % 'via(P)' + 'via(P) :- heats(P) & true(stock(P))\n'
    assert effects(text, [(0, 1), (2, 3, 4, 5)]) == [(0, 1, 4, 5), (2, 3)]


@pytest.mark.parametrize('rule, more', [
    ('does(P,chop) & heats(P)', ''),                                        # a move makes it
    ('heats(P) & ripe(P)', ''),                                             # its own group has a cause too
    ('heats(P) & true(stock(P))', 'cold(P) :- role(P) & ~heats(P)\nsad(P) :- cold(P)\n'),       # the cause is used elsewhere
])
def test_other_effects_stay(rule, more):
    groups = [(0, 1), (2, 3, 4)] + ([(5, 6)] if more else [])
    assert effects(HOUSE % rule + more, groups) == groups


def test_a_rule_read_from_its_cases_says_nothing_twice():
    """light_cycles_3p `value_facts`: a rule for each of three players, read as one, needs no `role(P)`."""
    text = (''.join('role(%s)\n' % p for p in 'abc') + 'legal(P,go(X)) :- true(on(P,X))\nnext(on(P,Y)) :- does(P,go(X)) & up(X,Y)\n'
            + ''.join('hit(%s) :- true(on(%s,X)) & wall(X)\n' % (p, p) for p in 'abc') + ''.join('init(on(%s,1))\n' % p for p in 'abc'))
    with order.scope():
        forms = order.category_names(parse_infix(text))
        whole, cases = order.fold_cases(forms)
        sure = order.without_sure_ranges(whole)
    folded = [i for i, (a, b) in enumerate(zip(forms, whole)) if a != b]
    assert len(cases) == 2 and len(folded) == 1
    assert ('role', '?#case0') in whole[folded[0]] and not any(g[0] == 'role' for g in sure[folded[0]][2:])


SAFE = ('legal(P,hop(X)) :- true(control(P)) & near(X) & ~true(safe(X))\nlegal(P,fly(X)) :- true(control(P)) & far(X)\n'
        'next(at(X)) :- does(P,hop(X))\nnext(at(X)) :- does(P,fly(X))\n'
        'next(safe(X)) :- does(P,hop(X)) & jumped(P,X) & beside(P,X)\nnext(safe(X)) :- does(P,fly(X)) & jumped(P,X) & beside(P,X)\n'
        'jumped(P,X) :- true(over(P,Y)) & touches(Y,X)\nbeside(P,X) :- true(ally(P,Y)) & touches(X,Y)\n')
APART = [(0, 2, 4), (1, 3, 5), (6,), (7,)]


def one_state(text, groups):
    from lgref.identify import v23
    forms = order.category_names(parse_infix(text))
    ids = ['s%d' % i for i in range(len(forms))]
    with order.scope():
        nodes = order.named_nodes(forms, ids)
        view = v23.analyse(nodes, v23.RULES_C3F12L, with_twins=True)[0]
        got = order.one_state(nodes, view, [frozenset(ids[i] for i in g) for g in groups])
    return sorted(tuple(sorted(ids.index(s) for s in g)) for g in got)


def test_what_decides_one_fact_for_the_next_turn_is_one_rule():
    """Royal Chess: when a leap makes a piece invulnerable, for the knight and for the queen that moves like one."""
    assert one_state(SAFE, APART) == [(0, 2), (1, 3), (4, 5, 6, 7)]
    assert one_state(SAFE, [(0, 2, 4, 6), (1, 3, 5, 7)]) == [(0, 2), (1, 3), (4, 5, 6, 7)]      # wherever the helpers stood


@pytest.mark.parametrize('old, new', [
    ('next(safe(X)) :- does(P,hop(X)) &', 'next(safe(X)) :- true(safe(X)) & does(P,hop(X)) &'),     # it can stay, as money does
    ('does(P,fly(X)) & jumped(P,X) & beside(P,X)', 'does(P,fly(X)) & jumped(P,X)'),                 # `beside` serves one move
    ('next(safe(X)) :- does(P,hop(X))', 'next(safe(b)) :- does(P,hop(X))'),                         # each move leaves another thing
    ('true(control(P)) & near(X)', 'true(control(P)) & beside(P,X) & jumped(P,X)'),                 # they decide a move too
    ('true(control(P)) & far(X)', 'true(control(P)) & true(safe(X))'),                              # a card in the hand is there to be used
    ('true(over(P,Y)) & touches(Y,X)', 'true(over(P,Y)) & ~true(safe(Y)) & touches(Y,X)'),          # a helper reads it: it can stay
])
def test_other_facts_stay_with_their_moves(old, new):
    assert SAFE.count(old) == 1
    assert one_state(SAFE.replace(old, new), APART) == APART


def test_a_move_is_not_left_with_one_rule():
    text = SAFE.replace('next(at(X)) :- does(P,hop(X))\n', '')
    groups = [(0, 3), (1, 2, 4), (5,), (6,)]
    assert one_state(text, groups) == groups


FARM = ('role(ann)\nsucc(0,1)\nsucc(1,2)\nsucc(2,3)\nsucc(3,4)\nnumber(0)\nnumber(Y) :- succ(X,Y)\nplus(X,0,X) :- number(X)\n'
        'plus(X,Y,Z) :- succ(W,Y) & plus(X,W,V) & succ(V,Z)\ninit(money(ann,2))\ninit(field(ann,grass))\n'
        'less(P,C,N) :- true(money(P,M)) & plus(N,C,M)\nmore(P,C,N) :- true(money(P,M)) & plus(M,C,N)\n'
        'legal(P,plough) :- true(field(P,grass))\nlegal(P,sow) :- true(field(P,soil))\nlegal(P,reap) :- true(field(P,corn))\n'
        'legal(P,fish) :- role(P)\n'
        'next(field(P,soil)) :- does(P,plough)\nnext(field(P,corn)) :- does(P,sow)\nnext(field(P,grass)) :- does(P,reap)\n'
        'next(field(P,X)) :- does(P,fish) & true(field(P,X))\n'
        'next(money(P,N)) :- does(P,plough) & less(P,1,N)\nnext(money(P,N)) :- does(P,sow) & less(P,2,N)\n'
        'next(money(P,N)) :- does(P,reap) & more(P,3,N)\nnext(money(P,N)) :- does(P,fish) & more(P,1,N)\n'
        'terminal :- true(money(ann,4))\ngoal(P,100) :- true(money(P,4))\ngoal(P,0) :- role(P) & ~true(money(P,4))\n')


@pytest.mark.parametrize('step', ['one_state', 'turn_records'])
def test_paying_and_earning_stay_with_the_moves(step, monkeypatch):
    """Review 24: `less` and `more` read what one has, so the rules that use them do not make it anew: nothing changes with the step."""
    from lgref.bench import methods
    nodes = normalize(parse_infix(FARM))
    groups = lambda: {frozenset(g) for g in methods.lgref_v23(nodes, seed=0).groups}
    now = groups()
    monkeypatch.setattr(order, step, (lambda nodes, view, groups: groups) if step == 'one_state' else lambda nodes: {})
    assert groups() == now


# --- whose turn it is (piece 32) ----------------------------------------------

TAKING = ('role(x)\nrole(o)\nother(x,o)\nother(o,x)\ninit(control(x))\ninit(left(3))\nlegal(P,take) :- true(control(P))\n'
         'legal(P,noop) :- role(P) & ~true(control(P))\nnext(control(Q)) :- true(control(P)) & other(P,Q)\n'
         'next(left(M)) :- true(left(N)) & succ(M,N)\nterminal :- true(left(0))\ngoal(P,100) :- true(control(P))\n'
         'goal(P,0) :- role(P) & ~true(control(P))\nsucc(0,1)\nsucc(1,2)\nsucc(2,3)\n')
START = [(0, 1, 7), (8,), (2, 3), (4, 5), (6, 9), (10, 11, 12), (13, 14, 15)]


def placed(step, text, groups):
    with order.scope():
        forms = order.category_names(parse_infix(text))
        ids = ['s%d' % i for i in range(len(forms))]
        got = getattr(order, step)(order.named_nodes(forms, ids), [frozenset(ids[i] for i in g) for g in groups])
    assert sorted(s for g in got for s in g) == sorted(ids[i] for g in groups for i in g)
    return sorted(tuple(sorted(ids.index(s) for s in g)) for g in got)


def test_nothing_to_do_joins_the_turn_change():
    assert placed('join_turns', TAKING, START) == sorted([(0, 1, 7, 8), *START[2:]])
    beside = [(0, 1, 7), (2, 3, 8), *START[3:]]                             # tables and a move that only needs the turn are no company
    assert placed('join_turns', TAKING, beside) == sorted([(0, 1, 2, 3, 7, 8), *START[3:]])
    move = [(0, 1, 7), (6, 8), (2, 3), (4, 5), (9, 10, 11, 12), (13, 14, 15)]
    assert placed('join_turns', TAKING, move) == sorted([(0, 1, 6, 7, 8), *move[2:]])


def test_a_lone_turn_change_gets_company_where_there_is_enough():
    text = TAKING + 'legal(P,rest) :- true(left(1)) & role(P)\nnext(left(1)) :- does(P,rest)\n'
    other = [(0, 1, 8), (2, 3), (4, 5), (6, 9), (7, 16, 17), (10, 11, 12), (13, 14, 15)]
    assert placed('join_turns', text, other) == sorted([(0, 1, 7, 8), (2, 3), (4, 5), (6, 9), (16, 17), (10, 11, 12), (13, 14, 15)])
    one = [(0, 1, 8), (2, 3), (4, 5), (6, 9, 17), (7, 16), (10, 11, 12), (13, 14, 15)]          # the rule left alone goes to what it reads
    assert placed('join_turns', text, one) == sorted([(0, 1, 7, 8), (2, 3), (4, 5), (6, 9, 16, 17), (10, 11, 12), (13, 14, 15)])
    two = [(0, 1, 8), (2, 3), (4, 5), (6, 9), (7, 16), (17,), (10, 11, 12), (13, 14, 15)]        # two groups change what it reads: alone
    assert placed('join_turns', text, two) == sorted([(0, 1, 7, 8), (2, 3), (4, 5), (6, 9), (16,), (17,), (10, 11, 12), (13, 14, 15)])


def test_a_rule_left_alone_goes_to_the_definition_it_asks_first():
    text = TAKING + 'legal(P,pass) :- true(control(P)) & ~able(P)\nable(P) :- true(left(N)) & true(hand(P,N))\nterminal :- ~able(x) & ~able(o)\n'
    groups = [(0, 1, 8), (2, 3), (4, 5), (6, 9), (7, 16), (17, 18), (10, 11, 12), (13, 14, 15)]
    want = sorted([(0, 1, 7, 8), (2, 3), (4, 5), (6, 9), (16, 17, 18), (10, 11, 12), (13, 14, 15)])
    assert placed('join_turns', text, groups) == want
    named = text.replace('~able(P)\n', 'stuck(P)\n') + 'stuck(P) :- role(P) & ~able(P)\n'     # a condition with a name of its own
    got = placed('join_turns', named, [g if g != (7, 16) else (7, 16, 19) for g in groups])
    assert got == sorted([(0, 1, 7, 8), (2, 3), (4, 5), (6, 9), (16, 17, 18, 19), (10, 11, 12), (13, 14, 15)])


def test_two_groups_give_up_nothing_to_do_in_any_order():
    text = TAKING + 'next(left(1)) :- does(P,rest)\nlegal(P,rest) :- true(left(1)) & role(P)\nlegal(P,nap) :- role(P) & true(left(2))\n'
    groups = [(0, 1, 8), (2, 3), (4, 5), (6,), (7, 9, 16), (7, 17), (7, 18), (10, 11, 12), (13, 14, 15)]
    got = set()
    for order_of in itertools.permutations(range(4, 7)):
        with order.scope():
            forms = order.category_names(parse_infix(text))
            ids = ['s%02d' % i for i in range(len(forms))]
            found = order.join_turns(order.named_nodes(forms, ids), [frozenset(ids[i] for i in groups[k]) for k in (0, 1, 2, 3, *order_of, 7, 8)])
        got.add(frozenset(found))
    assert got == {frozenset(frozenset('s%02d' % i for i in g) for g in [(0, 1, 7, 8), (2, 3), (4, 5), (6,), (9, 16, 17, 18), (10, 11, 12), (13, 14, 15)])}


@pytest.mark.parametrize('move', ['legal(P,wave) :- role(P)', 'legal(P,sleep) :- role(P) & true(night) & true(bed(P))', 'legal(P,chant) :- role(P) & true(wizard(P))'])
def test_nothing_to_do_never_stays_with_another_move(move):
    """Review 28: it did, where the other move reads nothing that changes, or what two groups change."""
    text = ('role(a)\nrole(b)\ninit(turn(a))\ninit(step(1))\nsucc(1,2)\nsucc(2,3)\n%s\nlegal(P,noop) :- role(P) & ~true(turn(P))\nnext(turn(b)) :- true(turn(a))\n'
            'next(turn(a)) :- true(turn(b))\nnext(step(N)) :- true(step(M)) & succ(M,N)\nterminal :- true(step(3))\ngoal(P,50) :- role(P)\ninit(day)\n'
            'next(night) :- true(day)\nnext(day) :- true(night)\ninit(bed(a))\ninit(wizard(a))\nlegal(P,sell) :- true(turn(P)) & true(bed(P))\n'
            'next(bed(P)) :- true(bed(P)) & ~does(P,sell)\n' % move)
    nodes = normalize(parse_infix(text))
    place = {n.node_id: n.index for n in nodes}
    groups = [frozenset(place[s] for s in g) for g in experiments.grouping_for('lgref_v23', nodes, 0).groups]
    assert frozenset({7, 8, 9}) in groups


def test_the_turn_may_also_be_the_bank_s():
    text = PAIR + 'next(control(o)) :- true(control(x))\nnext(control(bank)) :- true(control(o))\nnext(control(x)) :- true(control(bank))\nlegal(P,noop) :- role(P) & ~true(control(P))\n'
    assert turn_rules(text)['control'][:2] == ([5, 6, 7], [8])
    assert 'phase' not in turn_rules('role(x)\nrole(o)\nnext(phase(play)) :- true(phase(bid))\nnext(phase(bid)) :- true(phase(play))\n')


DRAW = TAKING.replace('goal(P,100) :- true(control(P))\ngoal(P,0) :- role(P) & ~true(control(P))\n',
                      'goal(P,50) :- role(P)\ngoal(P,0) :- role(P) & ~true(left(0))\n')


def test_whose_turn_it_is_is_no_ending():
    mixed = [(0, 1), (2, 3), (4, 5), (6, 9), (7, 8, 10, 11, 12), (13, 14, 15)]
    assert placed('join_turns', DRAW, mixed) == sorted([(0, 1), (2, 3), (4, 5), (6, 9), (7, 8), (10, 11, 12), (13, 14, 15)])


@pytest.mark.parametrize('text, groups', [
    (TAKING, [(0, 1), (2, 3), (4, 5), (6, 9), (7, 8, 10, 11, 12), (13, 14, 15)]),                       # who wins is asked of the turn
    (DRAW, [(2, 3), (4, 5), (6, 9), (0, 1, 7, 8, 10), (11, 12), (13, 14, 15)]),                         # one ending would be left
    (DRAW.replace('terminal :- true(left(0))', 'terminal :- ~able') + 'able :- legal(P,take)\n',
     [(0, 1), (2, 3), (4, 5), (6, 9), (7, 8, 10, 11, 12, 16), (13, 14, 15)]),                           # it is asked what is allowed
])
def test_what_an_ending_rests_on_stays(text, groups):
    assert placed('join_turns', text, groups) == sorted(groups)


def turn_rules(text):
    with order.scope():
        nodes = normalize(parse_infix(text))
        place = {n.node_id: n.index for n in nodes}
        return {name.split(':')[-1]: tuple(sorted(place[s] for s in part) for part in parts)
                for name, parts in order.turn_rules(nodes).items()}


@pytest.mark.parametrize('passes', [
    ['next(control(Q)) :- true(control(P)) & other(P,Q)'],
    ['next(control(P)) :- role(P) & ~true(control(P))'],
    ['next(control(x)) :- true(control(o))', 'next(control(o)) :- true(control(x))']])
@pytest.mark.parametrize('idle', [
    ['legal(P,noop) :- role(P) & ~true(control(P))'], ['legal(P,noop) :- true(control(Q)) & other(P,Q)'],
    ['legal(P,noop) :- role(P) & true(control(Q)) & distinct(P,Q)'],
    ['legal(x,noop) :- true(control(o))', 'legal(o,noop) :- true(control(x))']])
def test_what_says_whose_turn_it_is(passes, idle):
    text = '\n'.join(['role(x)', 'role(o)', 'other(x,o)', 'other(o,x)', 'legal(P,take) :- true(control(P))', *passes, *idle]) + '\n'
    n = 5 + len(passes)
    assert turn_rules(text) == {'control': (list(range(5, n)), list(range(n, n + len(idle))), [4])}


@pytest.mark.parametrize('asked', ['next(gold(P)) :- does(P,noop)', 'dug :- role(P) & ~does(P,noop)',
                                   'next(hp(P)) :- true(hp(P)) & rests(P)\nrests(P) :- does(P,noop)'])
def test_a_move_that_does_something_is_not_nothing(asked):
    """Review 26: digging for gold is allowed when it is not your turn, but it is no "nothing to do"."""
    text = TAKING + asked + '\n'
    assert turn_rules(TAKING)['control'][1] == [7] and turn_rules(text)['control'][1] == []
    assert placed('join_turns', text, [(0, 1, 7), (8,), *START[2:-1], (13, 14, 15, *range(16, 16 + asked.count(':-')))]) == sorted(
        [(0, 1, 7), (8,), *START[2:-1], (13, 14, 15, *range(16, 16 + asked.count(':-')))])


def test_company_comes_to_a_rule_for_each_player_too():
    """Review 26: a rule for each player got no company where one rule with a table did."""
    text = TAKING.replace('next(control(Q)) :- true(control(P)) & other(P,Q)\n', 'next(control(x)) :- true(control(o))\nnext(control(o)) :- true(control(x))\n')
    text += 'legal(P,rest) :- true(left(1)) & role(P)\nnext(left(1)) :- does(P,rest)\n'
    groups = [(0, 1), (8, 9), (2, 3), (4, 5), (6, 10), (7, 17, 18), (11, 12, 13), (14, 15, 16)]
    assert placed('join_turns', text, groups) == sorted([(0, 1), (7, 8, 9), (2, 3), (4, 5), (6, 10), (17, 18), (11, 12, 13), (14, 15, 16)])


@pytest.mark.parametrize('rule', [
    'next(fire) :- true(rain)', 'next(fire) :- ~true(fire)', 'next(phase(play)) :- true(phase(bid))', 'next(step(N)) :- true(step(M)) & other(M,N)',
    'next(control(Q)) :- true(control(P)) & other(P,Q) & does(P,take)', 'next(control(Q)) :- true(control(P)) & other(P,Q) & done(P)',
    'next(control(Q)) :- true(control(P)) & other(P,Q) & true(left(1))', 'next(at(P,X)) :- true(at(P,X))', 'next(F) :- true(F)',
])
def test_what_is_no_turn(rule):
    """Review 25: a fire that breaks out, a phase, a turn that something else decides. `other` is a table of the players but in `step`."""
    text = 'role(x)\nrole(o)\nother(x,o)\nother(o,x)\ndone(P) :- does(P,take)\nlegal(P,sell) :- role(P) & true(fire)\n%s\n' % rule
    if 'step' in rule:
        text = text.replace('other(o,x)', 'other(1,2)')
    assert turn_rules(text) == {}


RACE = """step(1)
step(2)
plus(0,1,1)
plus(0,2,2)
plus(1,1,2)
plus(1,2,3)
plus(2,1,3)
plus(2,2,3)
legal(P,go(S)) :- true(turn(P)) & step(S)
next(at(P,Y)) :- does(P,go(S)) & true(at(P,X)) & plus(X,S,Y)
next(at(P,X)) :- true(at(P,X)) & ~true(turn(P))
won(P) :- true(at(P,3))
over :- won(P)
terminal :- over
goal(P,100) :- won(P)
goal(P,0) :- role(P) & over & ~won(P)
goal(P,50) :- role(P) & ~over"""


@pytest.mark.parametrize('number', [2, 3, 4])
def test_any_number_of_players_in_any_wording(number):
    """The turn goes round in a circle: what says so and "nothing to do" are one group, and the rest is grouped alike."""
    players = 'abcd'[:number]
    after = [(p, players[(k + 1) % number]) for k, p in enumerate(players)]
    passes = [['next(turn(Q)) :- true(turn(P)) & after(P,Q)'], ['next(turn(%s)) :- true(turn(%s))' % (q, p) for p, q in after]]
    idle = [['legal(P,noop) :- role(P) & ~true(turn(P))'], ['legal(P,noop) :- true(turn(Q)) & role(P) & distinct(P,Q)'],
            ['legal(%s,noop) :- true(turn(%s))' % (p, q) for p in players for q in players if p != q]]
    start = ['role(%s)' % p for p in players] + ['init(turn(a))'] + ['init(at(%s,0))' % p for p in players] + RACE.split('\n')
    rest = set()
    for a, b in itertools.product(passes, idle):
        table = ['after(%s,%s)' % x for x in after] if len(a) == 1 else []
        nodes = normalize(parse_infix('\n'.join(start + table + a + b) + '\n'))
        place = {n.node_id: n.index for n in nodes}
        groups = [frozenset(place[s] for s in g) for g in experiments.grouping_for('lgref_v23', nodes, 0).groups]
        assert frozenset(range(len(start), len(nodes))) in groups
        rest.add(frozenset(g for g in groups if min(g) < len(start)))
    assert len(rest) == 1


# --- endings (piece 33) --------------------------------------------------------

ENDINGS = ('role(x)\nrole(o)\nterminal :- true(left(0))\ngoal(P,100) :- true(last(P))\ngoal(P,0) :- role(P) & ~true(last(P))\n'
           'terminal :- role(P) & ~holds(P)\ngoal(P,50) :- holds(P)\nholds(P) :- true(hand(P,C))\nlegal(P,play(C)) :- true(hand(P,C))\n')


def test_a_lone_ending_joins_who_wins():
    assert placed('whole_endings', ENDINGS, [(0, 1), (2,), (3, 4), (5, 6, 7, 8)]) == [(0, 1), (2, 3, 4), (5, 6, 7, 8)]


def test_endings_with_a_common_helper_are_one():
    assert placed('whole_endings', ENDINGS, [(0, 1, 2, 8), (3, 4), (5, 7), (6,)]) == [(0, 1, 2, 8), (3, 4, 5, 6, 7)]      # and two that are left are one
    more = ENDINGS + 'goal(P,25) :- true(early(P))\ngoal(P,30) :- true(late(P))\n'
    assert placed('whole_endings', more, [(0, 1, 2, 8), (3, 4), (5, 7), (6,), (9, 10)]) == [(0, 1, 2, 8), (3, 4), (5, 6, 7), (9, 10)]      # of three no two are told


def test_what_counts_as_a_lone_ending():
    """Review 26: a condition under a name of its own and the list of the players are no company; helpers of helpers count."""
    named = ('role(x)\nrole(o)\nover :- true(left(0)) & true(coin(3))\nterminal :- over\ngoal(P,100) :- true(last(P))\n'
             'goal(P,0) :- role(P) & ~true(last(P))\n')
    assert placed('whole_endings', named, [(0, 1), (2, 3), (4, 5)]) == [(0, 1), (2, 3, 4, 5)]
    assert placed('whole_endings', named, [(2, 3), (0, 1, 4, 5)]) == [(0, 1, 2, 3, 4, 5)]
    race = 'won(P) :- true(at(P,3))\nover :- won(P)\nterminal :- over\ngoal(P,100) :- won(P)\ngoal(P,0) :- over & role(P) & ~won(P)\n'
    assert placed('whole_endings', race, [(0, 3, 4), (1, 2)]) == [(0, 1, 2, 3, 4)]
    three = race + 'goal(P,50) :- role(P) & true(at(P,1))\n'               # joined by a helper first, then the lone one
    assert placed('whole_endings', three, [(0, 3, 4), (1, 2), (5,)]) == [(0, 1, 2, 3, 4, 5)]


@pytest.mark.parametrize('text, groups', [
    (ENDINGS.replace('goal(P,50) :- holds(P)', 'holds(P) :- true(table(P))'), [(0, 1, 8), (2, 3, 4), (5, 6, 7)]),      # how to hold is a rule of its own
    (ENDINGS, [(0, 1, 8), (2,), (3, 4), (5, 6, 7)]),                        # two groups could take it
    (ENDINGS.replace('play(C)) :-', 'play(C)) :- holds(P) &'), [(0, 1), (2, 3, 4, 8), (5, 7), (6,)]),       # a move asks it too
])
def test_other_endings_stay(text, groups):
    assert placed('whole_endings', text, groups) == sorted(groups)


@pytest.mark.parametrize('game', ['nim', 'tictactoe', 'breakthrough5', 'connect_four'])
@pytest.mark.parametrize('name', ['turn_denied', 'turn_table'])
def test_whose_turn_it_is_can_be_written_in_any_way(game, name):
    from lgref.bench import meaning_rewrites
    (row,) = meaning_rewrites.meaning_rows(game, ['lgref_v23'], names=[name])
    assert row['f1'] == 1.0


@pytest.mark.parametrize('game', ['shrineraid', 'heralds_and_lancers', 'springdash', 'wellbeds', 'kilnyard'])
def test_the_new_games_have_no_rule_alone(game):
    import glob
    import os
    here = os.path.join(os.path.dirname(experiments.__file__), '..', '..', 'docs', 'paper-a', 'runs', 'sweep_3c', 'new_games')
    (path,) = glob.glob(os.path.join(here, '*', game + '.gdl'))
    with open(path) as handle:
        nodes = normalize(parse_infix(handle.read()))
    assert min(map(len, experiments.grouping_for('lgref_v23', nodes, 0).groups)) > 1


# --- whose turn it is, said in another way (piece 34) ------------------------------

PAIR = 'role(x)\nrole(o)\ninit(control(x))\nlegal(P,put) :- true(control(P))\nnext(coin(P)) :- does(P,put)\n'
TABLE = 'other(x,o)\nother(o,x)\n'
PASSES = 'next(control(Q)) :- true(control(P)) & other(P,Q)\n'


def has_turn(text):
    with order.scope():
        forms = order.category_names(parse_infix(text))
        view, aside = order.understood(forms, [str(i) for i in range(len(forms))])
        return {x[2:] for x in order.one_has_the_turn(forms, [n.raw for n in view], {int(i) for i in aside})}


@pytest.mark.parametrize('passes', [
    PASSES, 'next(control(x)) :- true(control(o))\nnext(control(o)) :- true(control(x))\n', 'next(control(P)) :- role(P) & ~true(control(P))\n',
    'next(control(P)) :- role(P) & true(control(Q)) & distinct(P,Q)\n', 'next(control(P)) :- true(control(P))\n',
    'next(control(Q)) :- does(R,M) & true(control(P)) & other(P,Q)\n',
])
def test_exactly_one_has_the_turn(passes):
    assert has_turn(PAIR + TABLE + passes) == {'control'}


@pytest.mark.parametrize('text', [
    PAIR + TABLE + PASSES + 'next(control(P)) :- true(control(P))\n',                       # then both have it
    PAIR + TABLE + PASSES + 'init(control(o))\n',                                           # both have it at the start
    PAIR.replace('init(control(x))\n', '') + TABLE + PASSES,                                # nobody has
    PAIR.replace('init(control(x))', 'init(control(P)) :- role(P)') + TABLE + PASSES,
    PAIR + TABLE + 'next(control(o)) :- true(control(x))\n',                                # it is lost after one turn
    PAIR + TABLE + 'next(control(P)) :- role(P)\n',
    PAIR + TABLE + PASSES.replace('\n', ' & true(coin(P))\n'),                              # another fact decides
    PAIR + TABLE + 'next(control(Q)) :- does(P,put) & other(P,Q)\n',                        # the move decides
    PAIR + TABLE + PASSES.replace('\n', ' & done(P)\n') + 'done(P) :- true(coin(P))\n',
    PAIR + TABLE + PASSES + 'next(F) :- true(F)\n',                                         # it may set any fact
    PAIR + TABLE + PASSES + 'role(z)\n',                                                    # three players
    PAIR + 'next(control(o)) :- true(control(x))\nnext(control(bank)) :- true(control(o))\nnext(control(x)) :- true(control(bank))\n',        # the bank's turn
    PAIR + 'next(control(nobody)) :- true(control(P))\n',
    PAIR + TABLE + PASSES + 'begin(control(o))\ninit(F) :- begin(F)\n',                      # review 27
    PAIR + TABLE + PASSES.replace('\n', ' & ~again\n') + 'again :- does(P,put)\nagain :- true(coin(P)) & true(rain)\nnext(control(P)) :- true(control(P)) & again\n',
])
def test_no_proof_that_one_has_the_turn(text):
    assert has_turn(text) == set()


@pytest.mark.parametrize('idle', ['legal(P,noop) :- role(P) & ~true(control(P))', 'legal(P,noop) :- role(P) & true(control(Q)) & distinct(P,Q)',
                                  'legal(P,noop) :- role(P) & role(Q) & distinct(Q,P) & true(control(Q))'])
def test_not_my_turn_is_the_turn_of_the_other(idle):
    said, _ = read(order.turn_by_table, PAIR + TABLE + PASSES + idle + '\n')
    assert 'other(' in said[-1] and 'role' not in said[-1] and '~' not in said[-1] and 'distinct' not in said[-1]
    assert said[:-1] == read(order.turn_by_table, PAIR + TABLE + PASSES)[0]


@pytest.mark.parametrize('rule', [
    'legal(P,put) :- ~true(control(P)) & true(coin(P)) & role(P)',          # says more than whose turn it is
    'legal(P,noop) :- role(P) & ~true(coin(P))',                            # not the turn
    'legal(P,noop) :- role(P) & ~true(control(P)) & ~true(control(Q)) & role(Q)',
    'legal(P,noop) :- role(P) & true(control(Q)) & distinct(P,x)',
    'legal(P,noop) :- role(P) & true(control(P))',
    'legal(P,noop) :- role(P) & role(Q) & ~true(control(Q))',               # P may be anyone
    'legal(P,draw) :- role(P) & ~true(control(P)) & true(offered)',
    'legal(x,draw) :- ~true(control(x)) & true(offered)',
])
def test_other_rules_are_read_as_they_are(rule):
    text = PAIR + TABLE + PASSES + rule + '\n'
    assert read(order.turn_by_table, text)[0] == read(lambda f: f, text)[0]


def test_a_fact_of_the_same_name_with_two_arguments_is_another():
    text = PAIR + TABLE + PASSES + 'legal(P,rest) :- role(P) & ~true(control(P,1))\n'
    assert read(order.turn_by_table, text)[0][-1] == 'legal(P,rest) :- role(P) & ~true(control(P,1))'


BOATS = '''role(a)
role(b)
init(turn(a))
init(boat(a))
init(boat(b))
init(left(4))
less(4,3)
less(3,2)
less(2,1)
less(1,0)
legal(P,row) :- true(turn(P)) & true(boat(P))
next(left(M)) :- does(P,row) & true(left(N)) & less(N,M)
next(last(P)) :- does(P,row)
next(left(N)) :- true(left(N)) & ~rowed
rowed :- does(P,row)
legal(P,sink) :- true(boat(P))
next(boat(P)) :- true(boat(P)) & ~does(P,sink)
legal(P,swim) :- role(P) & ~true(boat(P))
legal(P,noop) :- role(P) & ~true(turn(P))
next(turn(P)) :- role(P) & ~true(turn(P))
terminal :- true(left(0))
goal(P,100) :- true(last(P))
goal(P,0) :- role(P) & ~true(last(P))'''


@pytest.mark.parametrize('named', [False, True])
def test_nothing_to_do_is_with_the_turn_and_another_move_with_what_it_reads(named):
    """Review 27: "nothing to do" had come to a player whose boat has sunk and may swim, and could not leave. A condition with a name of
    its own must not matter."""
    text = BOATS
    if named:
        text = text.replace('legal(P,swim) :- role(P) & ~true(boat(P))', 'legal(P,swim) :- wet(P)') + '\nwet(P) :- role(P) & ~true(boat(P))'
    nodes = normalize(parse_infix(text + '\n'))
    place = {n.node_id: n.index for n in nodes}
    groups = [frozenset(place[s] for s in g) for g in experiments.grouping_for('lgref_v23', nodes, 0).groups]
    assert frozenset({18, 19}) in groups and frozenset({15, 16, 17} | ({23} if named else set())) in groups


def test_not_the_turn_of_one_player_named():
    for role in ('', 'role(x) & '):
        said, _ = read(order.turn_by_table, PAIR + PASSES.replace('& other(P,Q)', '& role(Q) & distinct(P,Q)') + 'legal(x,noop) :- %s~true(control(x))\n' % role)
        assert said[-1] == 'legal(x,noop) :- true(control(o))'


def test_what_was_moved_may_stand_in_the_turn_change():
    said, _ = read(order.turn_by_table, PAIR + TABLE + 'next(control(P)) :- does(R,M) & role(P) & ~true(control(P))\n')
    assert said[-1].count('other(') == 1 and '~' not in said[-1] and 'does(R,M)' in said[-1]


def cases(forms):
    forms = order.turn_by_table(forms)
    view = [n.raw for n in order.understood(forms, [str(i) for i in range(len(forms))])[0]]
    return order.player_cases(forms, view)[:2]


def test_without_a_table_only_the_cases_can_be_said(monkeypatch):
    text = PAIR + 'next(control(P)) :- role(P) & ~true(control(P))\nlegal(P,noop) :- role(P) & ~true(control(P))\nnext(day) :- true(day)\n'
    assert all(order.OTHER[2:] in rule for rule in read(order.turn_by_table, text)[0][-3:-1])
    for share in (0.025, 1.1):                              # in a small game and in a large one
        monkeypatch.setattr(order, 'FEW', share)
        said, source = read(cases, text)
        assert source == [0, 1, 2, 3, 4, 5, 5, 6, 6, 7]
        assert sorted(said[5:9]) == sorted(['next(control(o)) :- true(control(x))', 'next(control(x)) :- true(control(o))',
                                            'legal(o,noop) :- true(control(x))', 'legal(x,noop) :- true(control(o))'])


def test_two_tables_of_the_players_leave_the_choice_open(monkeypatch):
    text = PAIR + TABLE + 'enemy(x,o)\nenemy(o,x)\n' + PASSES + 'legal(P,noop) :- role(P) & ~true(control(P))\n'
    assert read(order.turn_by_table, text)[0] == read(lambda f: f, text)[0]
    monkeypatch.setattr(order, 'FEW', 1.1)
    each = PAIR + TABLE + 'enemy(x,o)\nenemy(o,x)\nlegal(x,noop) :- true(control(o))\nlegal(o,noop) :- true(control(x))\n'
    assert read(order.one_for_both, each)[1] == {}


def test_a_rule_for_each_player_is_one_rule_where_they_are_few(monkeypatch):
    each = PAIR + TABLE + 'legal(x,noop) :- true(control(o))\nlegal(o,noop) :- true(control(x))\n'
    assert read(order.one_for_both, each)[1] == {}                          # a small game: both ways are read as the two cases
    monkeypatch.setattr(order, 'FEW', 1.1)
    said, cases = read(order.one_for_both, each)
    assert cases in ({7: 8}, {8: 7}) and said[min(cases.values())].count('other(') == 1
    assert read(order.one_for_both, each.replace(TABLE, ''))[1] == {}       # no table to say it with
    for rules in ('goal(x,100) :- won(x) & lost(o)\ngoal(o,100) :- won(o) & lost(x)\nwon(P) :- true(coin(P))\nwon(P) :- true(gem(P)) & true(cup(P))\n'
                  'lost(P) :- true(debt(P))\nlost(P) :- true(ill(P)) & true(cold(P))\n',                 # says more
                  'legal(x,noop) :- true(control(o))\nlegal(o,pass) :- true(control(x))\n'):        # two rules
        assert read(order.one_for_both, PAIR + TABLE + rules)[1] == {}


def test_few_counts_the_rules_in_both_ways_of_writing(monkeypatch):
    text = PAIR + TABLE + PASSES + 'legal(x,noop) :- true(control(o))\nlegal(o,noop) :- true(control(x))\n'
    monkeypatch.setattr(order, 'FEW', 0.3)                                  # of five rules: one is few, two are not
    assert read(order.one_for_both, text)[1] == {}
    assert read(order.one_for_both, text.replace(PASSES, ''))[1] != {}
    assert read(cases, text)[1] == [0, 1, 2, 3, 4, 7, 7, 8, 9]              # so the rule with the table is read as its cases too


@pytest.mark.parametrize('share', [None, 0.2, 1.1])
def test_fifteen_wordings_of_one_game_are_grouped_alike(share, monkeypatch):
    """`share` 1.1: read as a large game is, where no such rule is taken apart; .2: one such rule is few and two are not. The table of the players is left out: it goes with
    the rules that use it, and these are not the same in every wording."""
    if share:
        monkeypatch.setattr(order, 'FEW', share)
    passes = [[PASSES.strip()], ['next(control(x)) :- true(control(o))', 'next(control(o)) :- true(control(x))'], ['next(control(P)) :- role(P) & ~true(control(P))']]
    idle = [['legal(P,noop) :- role(P) & ~true(control(P))'], ['legal(P,noop) :- role(P) & true(control(Q)) & distinct(P,Q)'],
            ['legal(x,noop) :- true(control(o))', 'legal(o,noop) :- true(control(x))'], ['legal(P,noop) :- true(control(Q)) & other(Q,P)'],
            ['legal(x,noop) :- ~true(control(x))', 'legal(o,noop) :- ~true(control(o))']]
    start = (PAIR + TABLE + 'init(left(3))\nnext(left(M)) :- true(left(N)) & succ(M,N)\nterminal :- true(left(0))\ngoal(P,100) :- true(coin(P))\n'
             'goal(P,0) :- other(P,Q) & true(coin(Q))\nsucc(0,1)\nsucc(1,2)\nsucc(2,3)').split('\n')
    seen = set()
    for a, b in itertools.product(passes, idle):
        nodes = normalize(parse_infix('\n'.join(start + a + b) + '\n'))
        name = {n.node_id: n.index if n.index < len(start) else 'passes' if n.index < len(start) + len(a) else 'idle' for n in nodes}
        found = experiments.grouping_for('lgref_v23', nodes, 0).groups
        assert set().union(*found) == set(name)                             # also the second of two rules read as one
        groups = [frozenset(name[s] for s in g) - {5, 6} for g in found]
        seen.add(frozenset(g for g in groups if g))
    assert len(seen) == 1 and all(any({'passes', 'idle'} <= g for g in groups) for groups in seen)


NIGHT = """role(a)
role(b)
init(turn(a))
init(day)
next(night) :- true(day)
next(day) :- true(night)
legal(P,sleep) :- role(P) & %s
legal(P,noop) :- role(P) & ~true(turn(P))
next(turn(b)) :- true(turn(a))
next(turn(a)) :- true(turn(b))
goal(P,75) :- role(P) & %s
goal(P,50) :- role(P) & ~%s
init(step(1))
succ(1,2)
succ(2,3)
next(step(N)) :- true(step(M)) & succ(M,N)
terminal :- true(step(3))
"""


def grouped(text):
    nodes = normalize(parse_infix(text))
    place = {n.node_id: n.index for n in nodes}
    return {tuple(sorted(place[s] for s in g)) for g in experiments.grouping_for('lgref_v23', nodes, 0).groups}


def test_a_named_condition_takes_no_move_to_the_payoffs():
    """Review 29: sleeping when it is `dark` had joined the payoffs that ask `dark`; written `true(night)` it stood with day and night."""
    plain, named = grouped(NIGHT % (('true(night)',) * 3)), grouped(NIGHT % (('dark',) * 3) + 'dark :- true(night)\n')
    assert (4, 5, 6) in plain and (4, 5, 6) in named and (7, 8, 9) in plain & named


LIGHT = """role(a)
role(b)
init(turn(a))
init(day)
init(light(red))
next(night) :- true(day)
next(day) :- true(night)
legal(P,sleep) :- role(P) & true(night)
next(light(green)) :- true(light(red))
next(light(yellow)) :- true(light(green))
next(light(red)) :- true(light(yellow))
legal(P,wait) :- role(P) & ~true(light(green))
next(turn(b)) :- true(turn(a))
next(turn(a)) :- true(turn(b))
legal(P,noop) :- role(P) & ~true(turn(P))
init(step(1))
succ(1,2)
succ(2,3)
succ(3,4)
next(step(N)) :- true(step(M)) & succ(M,N)
terminal :- true(step(4))
goal(P,50) :- role(P)
"""


@pytest.mark.parametrize('names', ['ab', ('red', 'blue')])
def test_two_moves_that_only_nothing_to_do_held_together_part(names):
    """Review 29. The light is no turn, also if a player has the name of a colour."""
    text = LIGHT
    for old, new in zip('ab', names):
        text = text.replace('(%s)' % old, '(%s)' % new)
    groups = grouped(text)
    assert {(5, 6, 7), (8, 9, 10, 11), (12, 13, 14)} <= groups
    assert set(turn_rules(text)) == {'turn'}


@pytest.mark.parametrize('helper, whole', [
    ('calm(P) :- role(P) & true(night) & ~true(light(green))', False),                      # could stand in both rules
    ('calm(P) :- role(P) & true(at(P,X))', True),                                            # has a variable of its own
    ('calm(P) :- role(P) & true(night)\ncalm(P) :- role(P) & ~true(light(green))', True),    # two rules
])
def test_moves_with_a_common_helper(helper, whole):
    text = LIGHT.replace('role(P) & true(night)', 'calm(P)').replace('role(P) & ~true(light(green))', 'calm(P)') + helper + '\n'
    with order.scope():
        nodes = order.named_nodes(order.category_names(parse_infix(text)), ['s%d' % i for i in range(22 + 1 + helper.count('\n'))])
        by = {n.node_id: n for n in nodes}
        calm = frozenset('s%d' % i for i in range(22, len(nodes)))
        rest = frozenset({'s7', 's11'}) | calm
        assert order._moves_apart(rest, by, frozenset(), frozenset() if whole else calm) == ([rest] if whole else [calm | {'s7'}, calm | {'s11'}])
        done = order.named_nodes(order.category_names(parse_infix(text + 'next(rested) :- does(P,sleep)\n')), ['s%d' % i for i in range(len(nodes) + 1)])
        assert order._moves_apart(rest - calm, {n.node_id: n for n in done}, frozenset(), frozenset()) == [rest - calm]      # sleeping has an effect


def test_naming_a_word_that_two_moves_share_moves_none():
    """Review 30: `who(P) :- role(P)` had held sleeping and waiting together."""
    text = LIGHT.replace('sleep) :- role(P)', 'sleep) :- who(P)').replace('wait) :- role(P)', 'wait) :- who(P)') + 'who(P) :- role(P)\n'
    assert {tuple(i for i in g if i < 22) for g in grouped(text)} - {()} == grouped(LIGHT)


def test_rock_paper_and_scissors_are_one_choice():
    text = """role(a)
role(b)
init(turn(a))
next(turn(b)) :- true(turn(a))
next(turn(a)) :- true(turn(b))
legal(P,noop) :- role(P) & ~true(turn(P))
beats(rock,scissors)
beats(scissors,paper)
beats(paper,rock)
init(in(a))
init(in(b))
legal(P,rock) :- true(turn(P)) & true(in(P))
legal(P,paper) :- true(turn(P)) & true(in(P))
legal(P,scissors) :- true(turn(P)) & true(in(P))
next(chose(P,M)) :- does(P,M)
next(chose(P,M)) :- true(chose(P,M)) & true(turn(Q)) & distinct(P,Q)
terminal :- true(chose(a,M)) & true(chose(b,N)) & distinct(M,noop) & distinct(N,noop)
goal(P,100) :- true(chose(P,M)) & true(chose(Q,N)) & beats(M,N)
goal(P,0) :- true(chose(P,M)) & true(chose(Q,N)) & beats(N,M)
"""
    assert any({11, 12, 13} <= set(g) for g in grouped(text))


@pytest.mark.parametrize('move, inline, helper', [
    ('role(P) & open', 'role(P) & true(left(N))', 'open :- true(left(N))'),              # a variable of its own, but not denied
    ('role(P) & ~late', 'role(P) & ~true(left(1))', 'late :- true(left(1))'),           # denied, but no variable of its own
])
def test_a_condition_that_could_stand_in_the_rule_is_no_reason_to_follow_it(move, inline, helper):
    text = TAKING + 'legal(P,shout) :- %s\n'
    named = text % move + helper + '\n'
    groups = [(0, 1, 8), (2, 3), (4, 5), (6, 9), (7, 16), (10, 11, 12), (13, 14, 15)]
    want = [(0, 1, 7, 8), (2, 3), (4, 5), (6, 9, 16), (13, 14, 15)]
    assert placed('join_turns', text % inline, groups) == sorted(want + [(10, 11, 12)])
    assert placed('join_turns', named, [g if g[0] != 10 else (10, 11, 12, 17) for g in groups]) == sorted(want + [(10, 11, 12, 17)])


def test_a_rule_with_its_own_helper_stays_a_group():
    """`mobile` and "pass if nothing can move" of a game of 2026-12-24; what `mobile` asks is a rule of its own."""
    import glob
    import os
    here = os.path.join(os.path.dirname(experiments.__file__), '..', '..', 'docs', 'paper-a', 'runs', 'sweep_3c', 'new_games')
    (path,) = glob.glob(os.path.join(here, '*', 'shrineraid.gdl'))
    with open(path) as handle:
        assert (36, 38) in grouped(handle.read())


@pytest.mark.parametrize('record', ['next(last(P,N)) :- does(P,N)', 'next(acted(P)) :- does(P,N) & distinct(N,noop)', 'sees(P,N) :- role(P) & does(Q,N)'])
def test_a_rule_that_records_every_move_binds_no_moves_that_ask_different_facts(record):
    """Review 31."""
    groups = [set(g) for g in grouped(LIGHT + record + '\n')]
    assert any({5, 6, 7} <= g and 11 not in g for g in groups) and any({8, 9, 10, 11} <= g and 7 not in g for g in groups)


SHARED = LIGHT.replace('sleep) :- role(P) & true(night)', 'sleep) :- role(P) & dark & true(bed(P))').replace(
    'wait) :- role(P) &', 'wait) :- role(P) & dark &') + """dark :- true(night)
init(bed(a))
init(bed(b))
next(bed(P)) :- true(bed(P)) & ~does(P,sell)
legal(P,sell) :- true(turn(P)) & true(bed(P))
"""


def test_deleting_a_group_keeps_a_helper_that_another_group_shows_too():
    """Review 31: deleting `sleep` with `dark` had also let players wait by day."""
    nodes = normalize(parse_infix(SHARED))
    place = {n.node_id: n.index for n in nodes}
    found = experiments.grouping_for('lgref_v23', nodes, 0)
    with_dark = [g for g in found.groups if any(place[s] == 22 for s in g)]
    assert len(with_dark) == 2
    shown = {frozenset(place[s] for s in c.statements): c for c in found.candidates if c.level == 'display'}
    for g in with_dark:
        candidate = shown[frozenset(place[s] for s in g)]
        assert {place[s] for s in candidate.shared} == {22} and 22 not in {place[s] for s in candidate.core}


STUCK = """role(a)
role(b)
init(turn(a))
next(turn(b)) :- true(turn(a))
next(turn(a)) :- true(turn(b))
legal(P,noop) :- role(P) & ~true(turn(P))
init(blank(1))
init(blank(2))
init(blank(3))
fits(a,1)
fits(a,2)
fits(b,2)
fits(b,3)
legal(P,mark(X)) :- true(turn(P)) & true(blank(X)) & fits(P,X)
next(own(P,X)) :- does(P,mark(X))
next(own(P,X)) :- true(own(P,X))
next(blank(X)) :- true(blank(X)) & ~taken(X)
taken(X) :- does(P,mark(X))
goal(P,50) :- role(P)
canplace(P) :- true(blank(X)) & fits(P,X)
legal(P,pass) :- role(P) & %s
terminal :- %s & %s
"""


@pytest.mark.parametrize('said, more', [
    ('~canplace(%s)', ''), ('stuck(%s)', 'stuck(P) :- role(P) & ~canplace(P)\n'), ('~able(%s)', 'able(P) :- role(P) & canplace(P)\n')])
def test_a_name_for_being_stuck_moves_no_pass(said, more):
    groups = grouped(STUCK % tuple(said % x for x in 'Pab') + more)
    assert any({19, 20, 21} <= set(g) for g in groups)


@pytest.mark.parametrize('note', ['next(last(N)) :- does(P,N) & true(turn(P))', 'next(mover(P)) :- true(turn(P))'])
def test_a_note_of_who_moved_is_no_company_for_the_turn(note):
    """Review 32: such a rule stood with the turn change, and "nothing to do" then stayed away."""
    groups = [set(g) for g in grouped(LIGHT + note + '\n')]
    assert any({12, 13, 14} <= g and not {7, 11} & g for g in groups) and any({5, 6, 7} <= g and 11 not in g for g in groups)


@pytest.mark.parametrize('game', ['montyhall', 'corridor'])
def test_a_helper_in_two_groups_is_deleted_with_none(game):
    """Review 32: also where it was put in both groups after the sorting, as with a condition that many rules share."""
    with open(catalog.game_path(game)) as handle:
        forms, _from = rewrites.rewrite('share_condition', parse_infix(handle.read()))
    nodes = normalize(forms)
    found = experiments.grouping_for('lgref_v23', nodes, 0)
    helpers = {n.node_id for n in nodes if n.head_kind == 'derived'}
    twice = {s for s in helpers if sum(s in g for g in found.groups) > 1}
    display = [c for c in found.candidates if c.level == 'display']
    assert twice and all(not c.core & twice or c.core <= twice for c in display)
    assert {frozenset(c.statements) for c in display} <= {frozenset(g) for g in found.groups}


def test_a_rule_that_repeats_a_case_of_a_name_says_nothing_new():
    """2026-12-30: `holds(day)` beside `holds(F)` had kept the turn from being seen under `holds`."""
    def cases(text):
        with order.scope():
            return order.special_cases(order.category_names(parse_infix(text)))
    assert cases('holds(F) :- true(F)\nholds(day) :- true(day)\nholds(at(X)) :- true(at(X))\n') == {1: 0, 2: 0}
    for other in ('holds(day) :- true(night)', 'holds(day) :- true(day) & true(sun)', 'holds(F) :- does(P,F)', 'seen(day) :- true(day)', 'holds(day) :- ~true(day)', 'holds(day)'):
        assert cases('holds(F) :- true(F)\n%s\n' % other) == {}
    assert cases('p(X,X) :- q(X,X)\np(a,a) :- q(a,a)\n') == {}                          # the first is no name


def test_a_fact_asked_by_another_word_for_true_is_the_fact():
    text = 'holds(F) :- true(F)\nnext(day) :- ~holds(day) & seen(day)\nseen(X) :- true(at(X))\n'
    with order.scope():
        forms = order.facts_by_name(order.category_names(parse_infix(text)))
        assert forms[1][2:] == (('not', ('r:holds', ('f:day',))), ('r:seen', 'o:day'))
        assert forms[::2] == order.category_names(parse_infix(text))[::2]


@pytest.mark.parametrize('name', ['keyword_reads', 'next_helper', 'legal_helper', 'successor_relation', 'guarded_successor'])
def test_a_turn_told_through_helpers_is_seen(name):
    """2026-12-30: othello4's turn rules were one group in the original and not in these rewordings."""
    from lgref.bench import meaning_rewrites
    forms = parse_infix(LIGHT)
    said, source = rewrites.rewrite(name, forms)
    a, b = normalize(forms), normalize(said)
    first, second = (experiments.grouping_for('lgref_v23', nodes, 0) for nodes in (a, b))
    assert set().union(*second.groups) == {n.node_id for n in b}
    place = {n.node_id: n.index for n in b}
    groups = [{i for x in g for i in source.get(place[x], ())} for g in second.groups]
    assert any({12, 13, 14} <= g and not g & {5, 6, 7, 8, 11} for g in groups) and any({5, 6, 7} <= g and 12 not in g for g in groups)
    assert name == 'keyword_reads' or meaning_rewrites.score(first, second, source, len(a)) == 1.0      # there `wait` stands with the payoff


@pytest.mark.parametrize('names', ['mover(P) :- true(turn(P))\n', 'mover(P) :- holds(turn(P))\nholds(F) :- true(F)\n', 'mover(P) :- on(P)\non(P) :- holds(turn(P))\nholds(F) :- true(F)\n'])
def test_a_name_for_the_player_to_move_through_a_word_for_true(names):
    """Review 33."""
    text = LIGHT.replace('next(turn(b)) :- true(turn(a))', 'next(turn(b)) :- mover(a)').replace('next(turn(a)) :- true(turn(b))', 'next(turn(a)) :- mover(b)').replace(
        '~true(turn(P))', '~mover(P)') + names
    if 'holds' in names:
        text = text.replace(':- true(light', ':- holds(light').replace(':- true(day', ':- holds(day').replace(':- true(night', ':- holds(night')
    assert any({12, 13, 14} <= set(g) and not {7, 11} & set(g) for g in grouped(text))


def test_many_special_cases_of_one_rule_are_folded_at_once():
    """Review 34: every subset of the values had been made; twelve took half a minute, twenty would have taken half a day."""
    import time
    text = 'next(at(P,X)) :- does(P,go(X)) & %s\n' % ' & '.join('distinct(X,c%d)' % i for i in range(40))
    text += '\n'.join('next(at(P,c%d)) :- does(P,go(c%d))' % (i, i) for i in range(40))
    begun = time.time()
    said, part = read(order.fold_values, text + '\n')
    assert part == {i: 0 for i in range(1, 41)} and said[0] == 'next(at(P,X)) :- does(P,go(X))' and time.time() - begun < 5
    said, part = read(order.fold_values, text.replace('next(at(P,c7)) :- does(P,go(c7))', 'next(at(P,c7)) :- does(P,go(c7)) & true(sun)') + '\n')
    assert said[0] == 'next(at(P,X)) :- does(P,go(X)) & distinct(X,c7)' and len(part) == 39


def test_a_rule_in_two_groups_is_deleted_with_none():
    """Review 34: breakthrough's "what is not touched stays" stands with advancing and with capturing."""
    found = experiments.grouping_for('lgref_v23', experiments._nodes('breakthrough'), 0)
    twice = {s for g in found.groups for s in g if sum(s in h for h in found.groups) > 1}
    assert len(twice) == 1 and all(not c.core & twice for c in found.candidates if c.level == 'display')
    assert sum(bool(set(c.shared) & twice) for c in found.candidates if c.level == 'display') == 2


def test_several_endings_may_go_to_one_place():
    """Review 34: `reach` has four rules, and `terminal` and three payoffs, sorted into three groups, ask it."""
    import os
    with open(os.path.join(os.path.dirname(__file__), 'games_v23', 'reach.gdl')) as handle:
        groups = grouped(handle.read())
    nodes = normalize(parse_infix(open(os.path.join(os.path.dirname(__file__), 'games_v23', 'reach.gdl')).read()))
    ends = {n.index for n in nodes if n.head_kind in ('terminal', 'goal')}
    assert sum(bool(ends & set(g)) for g in groups) == 1


# --- a table of a rule's own (2026-12-30) -----------------------------------------------------------------------------------

def test_a_rule_with_a_table_of_its_own_is_its_cases():
    game = [('role', 'x'), ('role', 'o'), ('r:pays', 'x', '100', 'x'), ('r:pays', 'x', '0', 'o'), ('r:pays', 'o', '100', 'o'), ('r:pays', 'o', '0', 'x'),
            ('r:up', '1', '2'), ('r:up', '2', '3'),
            ('<=', ('goal', '?p', '?v'), ('r:line', '?w'), ('r:pays', '?p', '?v', '?w')),
            ('<=', ('r:line', '?w'), ('true', ('f:cell', '?m', '?w')), ('true', ('f:cell', '?n', '?w')), ('r:up', '?m', '?n')),
            ('<=', ('next', ('f:cell', '?m', '?w')), ('true', ('f:cell', '?m', '?w')), ('r:up', '?m', '?n'))]
    out, source, gone = order.table_cases(game)
    assert source == [0, 1, 6, 7, 8, 8, 8, 8, 9, 10] and gone == {2: {8}, 3: {8}, 4: {8}, 5: {8}}
    assert out[4:8] == [('<=', ('goal', p, v), ('r:line', w)) for p, v, w in (('x', '100', 'x'), ('x', '0', 'o'), ('o', '100', 'o'), ('o', '0', 'x'))]
    # `up` serves two rules and stays; so does `pays` if it is denied, longer, or if such rules are few
    assert order.table_cases(game[:8] + [('<=', ('goal', '?p', '?v'), ('r:line', '?w'), ('not', ('r:pays', '?p', '?v', '?w')))] + game[9:])[2] == {}
    assert order.table_cases([('r:pays', 'x', '50', 'b'), *game])[2] == {}
    many = [('<=', ('r:h%d' % k, '?x'), ('true', ('f:p', '?x')), ('true', ('f:q', str(k)))) for k in range(6)]
    assert order.table_cases([*game, *many])[2] == {}


def test_a_table_row_that_does_not_fit_gives_no_case():
    game = [('r:same', '1', '1'), ('r:same', '1', '2'), ('<=', ('r:h', '?x'), ('true', ('f:p', '?x')), ('r:same', '?x', '?x'))]
    assert order.table_cases(game)[0] == [('<=', ('r:h', '1'), ('true', ('f:p', '1')))]


@pytest.mark.parametrize('name', ['tictactoe', 'kriegtictactoe'])
def test_cases_folded_into_tables_give_the_same_groups(name):
    from lgref.bench import meaning_rewrites, wellformed
    with open(catalog.game_path(name)) as handle:
        text = handle.read()
    states = meaning_rewrites.spread(list(wellformed.walk(text, games=2, seed=0)[0]), 20)
    new, prov = meaning_rewrites.make('fold_table', text, states)
    before, after = (methods.run('lgref_v23', normalize(f), seed=0) for f in (parse_infix(text), new))
    assert meaning_rewrites.score(before, after, prov, len(before.node_ids)) == 1
