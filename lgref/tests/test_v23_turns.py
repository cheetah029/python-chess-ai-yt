"""One game in many wordings (the user, 2026-12-30): Nim in which taking two gives another turn, written from the action, with an auxiliary
proposition, or with every case written out; plain alternation; an extra turn that the position decides; three players; and
whose turn it is told by other facts. Each statement carries the units of the game it says; every wording must group them alike.
Every wording is checked to be the same game by play, except where the facts themselves differ (`OTHER_FACTS`)."""
# flake8: noqa: E501
import functools

import pytest

from ggp.infix import parse_infix
from lgref.bench import gdl_valid, meaning_rewrites, methods, wellformed
from lgref.identify import v23_order
from lgref.identify.clauses import normalize

REST='''role(white) | roles
role(black) | roles
opponent(white,black) | opp
opponent(black,white) | opp
succ(0,1) | succ
succ(1,2) | succ
succ(2,3) | succ
succ(3,4) | succ
init(heap(a,3)) | init
init(heap(b,4)) | init
init(control(white)) | init
positive(N) :- succ(M,N) | left
left :- true(heap(I,N)) & positive(N) | left
terminal :- ~left | end
goal(P,100) :- true(control(Q)) & opponent(Q,P) & ~left | win
goal(P,0) :- true(control(P)) & ~left | lose
'''
MOVES={'plain':'''legal(P,remove(I,1)) :- true(control(P)) & true(heap(I,N)) & succ(M,N) | leg1
legal(P,remove(I,2)) :- true(control(P)) & true(heap(I,N)) & succ(K,N) & succ(M,K) | leg2
next(heap(I,M)) :- does(P,remove(I,1)) & true(heap(I,N)) & succ(M,N) | eff1
next(heap(I,M)) :- does(P,remove(I,2)) & true(heap(I,N)) & succ(K,N) & succ(M,K) | eff2
touched(I) :- does(P,remove(I,K)) | stay
next(heap(I,N)) :- true(heap(I,N)) & ~touched(I) | stay
''','helper':'''fewer(1,N,M) :- succ(M,N) | leg1,eff1
fewer(2,N,M) :- succ(K,N) & succ(M,K) | leg2,eff2
legal(P,remove(I,K)) :- true(control(P)) & true(heap(I,N)) & fewer(K,N,M) | leg1,leg2
next(heap(I,M)) :- does(P,remove(I,K)) & true(heap(I,N)) & fewer(K,N,M) | eff1,eff2
touched(I) :- does(P,remove(I,K)) | stay
next(heap(I,N)) :- true(heap(I,N)) & ~touched(I) | stay
'''}
NOOP={'table':'legal(P,noop) :- true(control(Q)) & opponent(Q,P) | noop\n','denied':'legal(P,noop) :- role(P) & ~true(control(P)) | noop\n',
 'each':'legal(white,noop) :- true(control(black)) | noop\nlegal(black,noop) :- true(control(white)) | noop\n'}
X='extraturn :- does(P,remove(I,2)) | extra,pass\n'
TURN={
'A action':'next(control(P)) :- does(P,remove(I,2)) | extra\nnext(control(P)) :- does(Q,remove(I,1)) & opponent(Q,P) | pass\n',
'B aux':X+'next(control(P)) :- true(control(P)) & extraturn | extra\nnext(control(P)) :- true(control(Q)) & opponent(Q,P) & ~extraturn | pass\n',
'C each':'next(control(white)) :- does(white,remove(I,2)) | extra\nnext(control(black)) :- does(black,remove(I,2)) | extra\nnext(control(white)) :- does(black,remove(I,1)) | pass\nnext(control(black)) :- does(white,remove(I,1)) | pass\n',
'A distinct':'next(control(P)) :- does(P,remove(I,2)) | extra\nnext(control(P)) :- role(P) & does(Q,remove(I,1)) & distinct(P,Q) | pass\n',
'A state':'next(control(P)) :- true(control(P)) & does(P,remove(I,2)) | extra\nnext(control(P)) :- true(control(Q)) & does(Q,remove(I,1)) & opponent(Q,P) | pass\n',
'A helper':'takes(P,K) :- does(P,remove(I,K)) | extra,pass\nnext(control(P)) :- takes(P,2) | extra\nnext(control(P)) :- takes(Q,1) & opponent(Q,P) | pass\n',
'A number':'again(2) | extra\nonce(1) | pass\nnext(control(P)) :- does(P,remove(I,K)) & again(K) | extra\nnext(control(P)) :- does(Q,remove(I,K)) & once(K) & opponent(Q,P) | pass\n',
'A heaps':''.join('next(control(P)) :- does(P,remove(%s,2)) | extra\nnext(control(P)) :- does(Q,remove(%s,1)) & opponent(Q,P) | pass\n'%(h,h) for h in 'ab'),
'B who':'extraturn(P) :- does(P,remove(I,2)) | extra,pass\nnext(control(P)) :- extraturn(P) | extra\nnext(control(P)) :- true(control(Q)) & opponent(Q,P) & ~extraturn(Q) | pass\n',
'B passes':'passes :- does(P,remove(I,1)) | extra,pass\nnext(control(P)) :- true(control(P)) & ~passes | extra\nnext(control(P)) :- true(control(Q)) & opponent(Q,P) & passes | pass\n',
'B both':X+'passes :- does(P,remove(I,1)) | extra,pass\nnext(control(P)) :- true(control(P)) & extraturn | extra\nnext(control(P)) :- true(control(Q)) & opponent(Q,P) & passes | pass\n',
'B mover':'mover(P) :- does(P,remove(I,2)) | extra\nmover(P) :- does(Q,remove(I,1)) & opponent(Q,P) | pass\nnext(control(P)) :- mover(P) | extra,pass\n',
'B each':X+''.join('next(control(%s)) :- true(control(%s)) & extraturn | extra\nnext(control(%s)) :- true(control(%s)) & ~extraturn | pass\n'%(p,p,p,q) for p,q in(('white','black'),('black','white'))),
'B distinct':X+'next(control(P)) :- true(control(P)) & extraturn | extra\nnext(control(P)) :- role(P) & ~true(control(P)) & ~extraturn | pass\n',
'C heaps':''.join('next(control(%s)) :- does(%s,remove(%s,2)) | extra\nnext(control(%s)) :- does(%s,remove(%s,1)) | pass\n'%(p,p,h,q,p,h) for p,q in(('white','black'),('black','white')) for h in 'ab'),
'A/B mix':X+'next(control(P)) :- does(P,remove(I,2)) | extra\nnext(control(P)) :- true(control(Q)) & opponent(Q,P) & ~extraturn | pass\n',
}


MV, two = MOVES['plain'], REST
F = {}
# 1 plain alternation, written from the action or not
F['plain']=(two,{'state':'next(control(P)) :- true(control(Q)) & opponent(Q,P) | pass\n',
 'action':'next(control(P)) :- does(Q,remove(I,K)) & opponent(Q,P) | pass\n',
 'noop':'next(control(P)) :- does(P,noop) | pass\n',
 'each value':'next(control(P)) :- does(Q,remove(I,1)) & opponent(Q,P) | pass\nnext(control(P)) :- does(Q,remove(I,2)) & opponent(Q,P) | pass\n',
 'each player':'next(control(white)) :- does(black,remove(I,K)) | pass\nnext(control(black)) :- does(white,remove(I,K)) | pass\n',
 'aux':'moved(P) :- does(P,remove(I,K)) | pass\nnext(control(P)) :- moved(Q) & opponent(Q,P) | pass\n',
 'aux not':'moved(P) :- does(P,remove(I,K)) | pass\nnext(control(P)) :- role(P) & ~moved(P) | pass\n'})
# 2 the extra turn depends on the position: whoever empties a heap goes on
F['position']=(two,{'aux':'emptied :- does(P,remove(I,K)) & true(heap(I,K)) | extra,pass\nnext(control(P)) :- true(control(P)) & emptied | extra\nnext(control(P)) :- true(control(Q)) & opponent(Q,P) & ~emptied | pass\n',
 'action':'next(control(P)) :- does(P,remove(I,K)) & true(heap(I,K)) | extra\nnext(control(P)) :- does(Q,remove(I,K)) & true(heap(I,N)) & distinct(N,K) & opponent(Q,P) | pass\n',
 'each':'next(control(white)) :- does(white,remove(I,K)) & true(heap(I,K)) | extra\nnext(control(black)) :- does(black,remove(I,K)) & true(heap(I,K)) | extra\nnext(control(black)) :- does(white,remove(I,K)) & true(heap(I,N)) & distinct(N,K) | pass\nnext(control(white)) :- does(black,remove(I,K)) & true(heap(I,N)) & distinct(N,K) | pass\n',
 'aux who':'emptied(P) :- does(P,remove(I,K)) & true(heap(I,K)) | extra,pass\nnext(control(P)) :- emptied(P) | extra\nnext(control(P)) :- true(control(Q)) & opponent(Q,P) & ~emptied(Q) | pass\n',
 'aux passes':'passes :- does(P,remove(I,K)) & true(heap(I,N)) & distinct(N,K) | extra,pass\nnext(control(P)) :- true(control(P)) & ~passes | extra\nnext(control(P)) :- true(control(Q)) & opponent(Q,P) & passes | pass\n'})
# 3 three players round a table, taking two gives another turn
three=two.replace('opponent(white,black) | opp\nopponent(black,white) | opp\n','role(red) | roles\nafter(white,black) | opp\nafter(black,red) | opp\nafter(red,white) | opp\n').replace(
 'goal(P,100) :- true(control(Q)) & opponent(Q,P) & ~left | win\ngoal(P,0) :- true(control(P)) & ~left | lose\n','goal(P,100) :- role(P) & ~true(control(P)) & ~left | win\ngoal(P,0) :- true(control(P)) & ~left | lose\n')
E3='next(control(%s)) :- does(%s,remove(I,2)) | extra\nnext(control(%s)) :- does(%s,remove(I,1)) | pass\n'
F['three']=(three,{'action':'next(control(P)) :- does(P,remove(I,2)) | extra\nnext(control(P)) :- does(Q,remove(I,1)) & after(Q,P) | pass\n',
 'aux':X+'next(control(P)) :- true(control(P)) & extraturn | extra\nnext(control(P)) :- true(control(Q)) & after(Q,P) & ~extraturn | pass\n',
 'each':''.join(E3%(a,a,b,a) for a,b in(('white','black'),('black','red'),('red','white')))})
# 4 a fact about the mover that is no turn, beside the turn
F['skipped']=(two,{'action':'next(control(P)) :- true(control(Q)) & opponent(Q,P) | pass\nnext(took(P)) :- does(P,remove(I,2)) | mark\ngoal(P,50) :- true(took(P)) & left | mark\n',
 'state':'next(control(P)) :- does(Q,remove(I,K)) & opponent(Q,P) | pass\nnext(took(P)) :- true(control(P)) & does(P,remove(I,2)) | mark\ngoal(P,50) :- true(took(P)) & left | mark\n'})


def per_player(extra):
    t=REST.replace('init(control(white))','init(whiteturn)')
    t=t.replace('goal(P,100) :- true(control(Q)) & opponent(Q,P) & ~left | win\ngoal(P,0) :- true(control(P)) & ~left | lose\n','goal(white,100) :- true(blackturn) & ~left | win\ngoal(black,100) :- true(whiteturn) & ~left | win\ngoal(white,0) :- true(whiteturn) & ~left | lose\ngoal(black,0) :- true(blackturn) & ~left | lose\n')
    mv='\n'.join(l for l in MOVES['plain'].strip().split('\n'))
    leg=[l for l in mv.split('\n') if l.startswith('legal')];oth=[l for l in mv.split('\n') if not l.startswith('legal')]
    t+=''.join(l.replace('legal(P,','legal(%s,'%p).replace('true(control(P))','true(%sturn)'%p)+'\n' for l in leg for p in('white','black'))+'\n'.join(oth)+'\n'
    t+='legal(white,noop) :- true(blackturn) | noop\nlegal(black,noop) :- true(whiteturn) | noop\n'
    if extra: t+=''.join('next(%sturn) :- does(%s,remove(I,2)) | extra\nnext(%sturn) :- does(%s,remove(I,1)) | pass\n'%(a,a,b,a) for a,b in(('white','black'),('black','white')))
    else: t+='next(whiteturn) :- true(blackturn) | pass\nnext(blackturn) :- true(whiteturn) | pass\n'
    return t
def waiting(extra):
    t=REST.replace('init(control(white))','init(waiting(black))').replace('true(control(Q)) & opponent(Q,P) & ~left','true(waiting(P)) & ~left').replace('goal(P,0) :- true(control(P))','goal(P,0) :- role(P) & ~true(waiting(P))')
    t+=MOVES['plain'].replace('true(control(P))','role(P) & ~true(waiting(P))')+'legal(P,noop) :- true(waiting(P)) | noop\n'
    return t+('next(waiting(P)) :- does(P,remove(I,1)) | pass\nnext(waiting(P)) :- does(Q,remove(I,2)) & opponent(Q,P) | extra\n' if extra else 'next(waiting(P)) :- does(P,remove(I,K)) | pass\n')
def helper(extra):
    t=REST+'myturn(P) :- true(control(P)) | leg1,leg2\n'+MOVES['plain'].replace('true(control(P))','myturn(P)')+'legal(P,noop) :- role(P) & ~myturn(P) | noop\n'
    return t+(TURN['A action'] if extra else 'next(control(P)) :- does(Q,remove(I,K)) & opponent(Q,P) | pass\n')
def toggle(extra):
    t=REST.replace('true(control(Q)) & opponent(Q,P) & ~left','role(P) & ~turnof(P) & ~left').replace('goal(P,0) :- true(control(P))','goal(P,0) :- turnof(P)').replace('init(control(white)) | init\n','init(even) | init\nturnof(white) :- true(even) | leg1,leg2\nturnof(black) :- role(black) & ~true(even) | leg1,leg2\n')
    t+=MOVES['plain'].replace('true(control(P))','turnof(P)')+'legal(P,noop) :- role(P) & ~turnof(P) | noop\n'
    return t+('one :- does(P,remove(I,1)) | extra,pass\nnext(even) :- true(even) & ~one | extra\nnext(even) :- ~true(even) & one | pass\n' if extra else 'next(even) :- ~true(even) | pass\n')

def read(text):
    pairs = [line.rsplit(' | ', 1) for line in text.strip().split('\n')]
    forms = parse_infix('\n'.join(a for a, _b in pairs))
    assert len(forms) == len(pairs)
    return '\n'.join(a for a, _b in pairs), forms, [frozenset(b.split(',')) for _a, b in pairs]


@functools.lru_cache(None)
def grouping(text):
    """The units that share a group: a set of sets."""
    _text, forms, says = read(text)
    nodes = normalize(forms)
    at = {n.node_id: n.index for n in nodes}
    return {frozenset().union(*(says[at[s]] for s in g)) for g in methods.run('lgref_v23', nodes, seed=0).groups}


@functools.lru_cache(None)
def positions(text):
    return meaning_rewrites.spread(list(wellformed.walk(text, games=4, seed=0)[0]), 30)


def same_game(base, other):
    a, b = read(base)[0], read(other)[0]
    return not gdl_valid.faults(parse_infix(b)) and not meaning_rewrites.differences(a, b, positions(a))


@pytest.mark.parametrize('noop', sorted(NOOP))
@pytest.mark.parametrize('turn', sorted(TURN))
def test_an_extra_turn_in_any_wording(turn, noop):
    text = REST + MOVES['plain'] + NOOP[noop] + TURN[turn]
    assert same_game(REST + MOVES['plain'] + NOOP['table'] + TURN['A action'], text)
    got = grouping(text)
    assert frozenset({'extra', 'pass', 'noop'}) in got
    assert got == grouping(REST + MOVES['plain'] + NOOP['table'] + TURN['A action'])


FAMILIES = [(fam, name) for fam, (_rest, forms) in sorted(F.items()) for name in sorted(forms)]


@pytest.mark.parametrize('fam, name', FAMILIES)
def test_other_ways_for_the_turn_to_pass(fam, name):
    rest, forms = F[fam]
    noop = NOOP['denied']
    base = rest + MV + noop + next(iter(forms.values()))
    assert same_game(base, rest + MV + noop + forms[name])
    got = grouping(rest + MV + noop + forms[name])
    assert any(g >= {'pass', 'noop'} and g <= {'pass', 'noop', 'extra', 'opp'} for g in got), got
    assert {g - {'opp'} for g in got} == {g - {'opp'} for g in grouping(base)}


@pytest.mark.parametrize('extra', [True, False])
@pytest.mark.parametrize('form', [per_player, waiting, helper, toggle])
def test_whose_turn_it_is_told_by_other_facts(form, extra):
    got = grouping(form(extra))
    assert not gdl_valid.faults(read(form(extra))[1])
    turn = {'pass', 'noop'} | ({'extra'} if extra else set())
    assert any(g - {'opp'} == turn for g in got), got


# --- the steps by themselves -----------------------------------------------------------------------------------------------

def test_a_mark_on_the_mover_is_no_turn():
    nodes = normalize(parse_infix(read(F['skipped'][0] + MV + NOOP['denied'] + F['skipped'][1]['action'])[0]))
    assert v23_order.turns_by_move(nodes) == {}             # the turn only passes on, and `took` is asked by no move


def test_values_are_proved_from_the_rules():
    text = """role(white)
init(at(a))
init(at(b))
init(count(1))
legal(P,go(X)) :- role(P) & true(at(X))
next(at(X)) :- does(P,go(X))
next(at(c)) :- true(at(a))
next(seen(X,Y)) :- true(at(X)) & far(Y)
far(Y) :- true(count(N)) & plus(N,Y)
plus(1,2)
legal(P,jump(X)) :- role(P) & true(at(X)) & near(X)
near(b)
near(d)"""
    got = v23_order.values_of(parse_infix(text))
    assert got['fact', 'at', 2, 1] == {'a', 'b', 'c'} == got['move', 'go', 2, 1]
    assert got['move', 'jump', 2, 1] == {'b'} and got['fact', 'seen', 3, 2] == {'2'}
    assert v23_order.values_of(parse_infix(text + '\nnext(F) :- role(F)')) == {}      # any fact may come


def test_only_rules_about_a_move_are_cases_without_a_list():
    move = '\n'.join('next(cell(%d,x)) :- does(P,mark(%d))' % (k, k) for k in (1, 2, 3))
    line = '\n'.join('line :- true(cell(%d,x)) & true(cell(%d,o))' % (k, k) for k in (1, 2, 3))
    game = 'role(P0)\n'.replace('P0', 'p') + '\n'.join('init(cell(%d,b))' % k for k in (1, 2, 3)) + (
        '\nlegal(P,mark(N)) :- role(P) & true(cell(N,b))\n')
    _read, cases = v23_order.fold_cases(parse_infix(game + move))
    assert len(cases) == 2
    assert v23_order.fold_cases(parse_infix(game + line))[1] == {}
    assert v23_order.fold_cases(parse_infix(game + move.replace('mark(3)', 'mark(2)')))[1] == {}      # one value is missing


def test_a_definition_the_turn_does_not_ask_is_left_as_it_is():
    """dupes (review 35): "went" means that the player moved, and is no word for whose turn it is."""
    text = """role(x)
role(o)
opp(x,o)
opp(o,x)
init(control(x))
next(control(Q)) :- true(control(P)) & opp(P,Q)
legal(P,noop) :- role(P) & ~true(control(P))
legal(P,go) :- true(control(P))
"""
    said = text + 'went(P) :- does(P,go)\nnext(gone(P)) :- went(P)\n'
    named = [tuple(_rename(x) for x in f) if f[0] == '<=' else _rename(f) for f in parse_infix(said)]
    assert v23_order.moves_as_turn(named) == (named, {})
    passed = said.replace('next(control(Q)) :- true(control(P)) & opp(P,Q)', 'next(control(Q)) :- moved(P) & opp(P,Q)\nmoved(P) :- does(P,go)')
    named = [tuple(_rename(x) for x in f) if f[0] == '<=' else _rename(f) for f in parse_infix(passed)]
    got, _folded = v23_order.moves_as_turn(named)
    assert ('true', ('control', '?p')) in got[5][2:] and got[-2] == named[-2]


def _rename(term):
    """`opp(...)`, `went(...)` and `moved(...)` as the reading names relations."""
    if not isinstance(term, tuple):
        return term
    if term[0] == 'not':
        return ('not', _rename(term[1]))
    return (('r:' + term[0]) if term[0] in ('opp', 'went', 'moved') else term[0],) + term[1:]


# --- review 36 (2026-12-30): whole games in which the first form of these steps went wrong -------------------------------------

NUM = ''.join('succ(%d,%d) | succ\n' % (k, k + 1) for k in range(3))
SMALL = """role(white) | roles
role(black) | roles
opponent(white,black) | opp
opponent(black,white) | opp
""" + NUM + """init(n(0)) | init
init(control(white)) | init
goal(P,100) :- true(control(P)) | win
goal(P,0) :- role(P) & ~true(control(P)) | lose
legal(P,noop) :- role(P) & ~true(control(P)) | noop
terminal :- true(n(3)) | end
legal(P,one) :- true(control(P)) | one
next(n(N)) :- does(P,one) & true(n(M)) & succ(M,N) | one
legal(P,two) :- true(control(P)) & true(n(M)) & succ(M,K) & succ(K,N) | two
next(n(N)) :- does(P,two) & true(n(M)) & succ(M,K) & succ(K,N) | two
"""
AGAIN = 'next(control(P)) :- does(P,two) | extra\nnext(control(P)) :- does(Q,one) & opponent(Q,P) | pass\n'
TURNS = {'extra', 'pass', 'noop', 'opp'}


def turn_of(text):
    """The units of the group with the rules for whose turn it is next, all of which must be in one."""
    there = [g for g in grouping(text) if g & {'extra', 'pass'}]
    assert len(there) == 1, there
    return there[0]


@pytest.mark.parametrize('more', [
    AGAIN,
    'next(control(P)) :- opponent(Q,P) & or(does(P,two),does(Q,one)) | extra,pass\n',
    AGAIN + 'next(F) :- true(F) & ~gone(F) | stay\ngone(n(N)) :- true(n(N)) | stay\ngone(control(P)) :- true(control(P)) | pass\n',
    'again :- true(n(1)) | extra\nnext(control(P)) :- true(control(P)) & again | extra\n'
    'next(control(P)) :- true(control(Q)) & opponent(Q,P) & ~again | pass\n'])
def test_the_turn_is_a_group_also_with_or_a_frame_rule_or_a_named_condition(more):
    assert not gdl_valid.faults(read(SMALL + more)[1])
    assert turn_of(SMALL + more) - {'win', 'lose'} <= TURNS and turn_of(SMALL + more) >= {'extra', 'pass', 'noop'}


def test_a_turn_that_only_stays_by_the_frame_rule():
    text = SMALL + ('next(F) :- true(F) & ~gone(F) | stay\ngone(n(N)) :- true(n(N)) | stay\ngone(control(P)) :- true(control(P)) & does(P,one) | pass\n'
                    'next(control(P)) :- does(Q,one) & opponent(Q,P) | pass\n')
    assert turn_of(text) >= {'pass', 'noop'} and not turn_of(text) & {'one', 'two', 'stay'}


@pytest.mark.parametrize('said', ['or(does(Q,one),does(Q,two))', 'moved(Q)'])
def test_plain_alternation_in_every_order(said):
    more = 'next(control(P)) :- %s & opponent(Q,P) | pass\n' % said
    if 'moved' in said:
        more += 'moved(P) :- does(P,one) | pass\nmoved(P) :- does(P,two) | pass\n'
    lines = (SMALL + more).strip().split('\n')
    assert grouping('\n'.join(lines)) == grouping('\n'.join(lines[::-1])) == grouping('\n'.join(lines[7:] + lines[:7])) \
        == grouping(SMALL + 'next(control(P)) :- true(control(Q)) & opponent(Q,P) | pass\n')


ALIVE = """role(white)
role(black)
opponent(white,black)
opponent(black,white)
init(alive(white))
init(alive(black))
legal(P,shoot) :- true(alive(P))
legal(P,duck) :- true(alive(P))
legal(P,noop) :- role(P) & ~true(alive(P))
next(alive(P)) :- does(P,duck)
next(alive(P)) :- true(alive(P)) & opponent(Q,P) & ~does(Q,shoot)
"""


@pytest.mark.parametrize('text, found', [
    (ALIVE, set()),                                                         # all are alive at the start: no turn
    (ALIVE.replace('init(alive(black))\n', ''), set()),                    # only white can ever be: proved
    (ALIVE.replace('init(alive(black))\n', '') + 'next(alive(Q)) :- does(P,shoot) & opponent(P,Q)\n', {'alive'}),
    (ALIVE.replace('role(black)\n', '').replace('init(alive(black))\n', ''), set())])      # a single player has no turn
def test_only_one_player_has_the_turn(text, found):
    assert set(v23_order.turns_by_move(normalize(parse_infix(text)))) == found


@pytest.mark.parametrize('late, seen', [('late(press(d)) :- true(on(a))', {'a', 'd'}), ('late(X) :- wish(X)\nwish(press(d))', None),
                                        ('late(press(d))\nlate(turn(e))', {'a', 'd'})])
def test_a_move_that_a_definition_names_is_followed_or_nothing_is_proved(late, seen):
    text = 'role(p)\ninit(on(a))\nlegal(p,press(a)) :- role(p)\nlegal(p,M) :- late(M)\nnext(on(X)) :- does(p,press(X))\n' + late
    assert v23_order.values_of(parse_infix(text)).get(('move', 'press', 2, 1)) == seen
    assert v23_order.values_of(parse_infix(text)).get(('fact', 'on', 2, 1)) == seen


def test_a_long_chain_of_definitions_takes_no_time():
    import time
    chain = ''.join('c%d :- c%d\nc%d :- c%d & true(n(1))\n' % (k, k - 1, k, k - 1) for k in range(1, 40))
    text = read(SMALL)[0] + '\nc0 :- does(P,two)\n' + chain + (
        'next(control(P)) :- true(control(P)) & c39\nnext(control(P)) :- true(control(Q)) & opponent(Q,P) & ~c39\n')
    nodes, begun = normalize(parse_infix(text)), time.time()
    assert set(v23_order.turns_by_move(nodes)) == {'control'} and time.time() - begun < 2


def test_a_player_who_only_rolls_the_dice_is_left_out():
    """race_dice: `random` never has the turn, and the player who has it waits for the roll."""
    text = read(SMALL + AGAIN)[0] + '\nrole(random)\nlegal(random,roll) :- true(n(N))\nnext(rolled) :- does(random,roll)\nlegal(P,noop) :- true(control(P)) & true(n(0))\nlegal(random,noop) :- true(n(0))\n'
    assert set(v23_order.turns_by_move(normalize(parse_infix(text)))) == {'control'}
    gets_it = text + 'next(control(random)) :- does(P,two) & true(n(2))\n'                  # here it may have the turn, and does not ask for it
    assert v23_order.turns_by_move(normalize(parse_infix(gets_it))) == {}


@pytest.mark.parametrize('turn', ['A action', 'B aux'])
def test_the_turn_where_effects_are_said_as_what_holds_after_a_move(turn):
    """race_dice `successor_relation` and `next_helper`: the same game with `after(F, R, M)`, or each effect through a definition."""
    from lgref.bench import rewrites
    text, forms, says = read(REST + MOVES['plain'] + NOOP['table'] + TURN[turn])
    for name in ('successor_relation', 'guarded_successor', 'successor_block', 'next_helper'):
        new, prov = rewrites.rewrite(name, forms, 0)
        nodes = normalize(new)
        at = {n.node_id: n.index for n in nodes}
        got = [set().union(*(prov[at[s]] for s in g)) for g in methods.run('lgref_v23', nodes, seed=0).groups]
        turns = {i for i, u in enumerate(says) if u & {'extra', 'pass', 'noop'}}
        assert turns in got, (name, got)
