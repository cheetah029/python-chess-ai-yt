"""Role symmetries from the description, and the seat-symmetric frame (#474).

The property this file keeps: for every game the repository has a GDL
for whose rules are symmetric under swapping the roles, the
canonicalised evaluation gives a position and its mirror image the same
value, V(s) == V(sigma(s)), for any weights. Before #474 the GDL
evaluation of Royal Chess was 0.19 apart on average between the two.
"""

import glob
import os
import random

import pytest

from ggp.game import GGPGame

from lgref.experiments import gdl, symmetry
from lgref.experiments.discover import differentials

HERE = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))

#: #530: LGREF must give the same answer on logically equivalent GDL. The
#: official description's transitions are written once as
#: after(F, ROLE, MOVE) (#450, option A), which changes what this
#: component finds. Strict: the test fails loudly once it is fixed.
XFAIL_530 = pytest.mark.xfail(
    strict=True,
    reason='#530: equivalent GDL (option A transitions, #450) changes this')


def _game(text):
    return GGPGame(text)


# ---- hand-built descriptions whose answer is known ------------------

#: Both tokens race toward square 4 along a shared track. The roles
#: are interchangeable as written: the naive role swap IS a symmetry,
#: and nothing else needs to move.
RACE = """
role(white)
role(black)
succ(0,1)
succ(1,2)
succ(2,3)
succ(3,4)
legal(P,step) :- true(control(P)) & true(at(P,A)) & succ(A,B)
legal(P,hold) :- true(control(P))
legal(white,wait) :- true(control(black))
legal(black,wait) :- true(control(white))
next(at(P,B)) :- does(P,step) & true(at(P,A)) & succ(A,B)
next(at(P,A)) :- does(P,hold) & true(at(P,A))
next(at(P,A)) :- does(P,wait) & true(at(P,A))
next(control(white)) :- true(control(black))
next(control(black)) :- true(control(white))
terminal :- true(at(P,4))
goal(P,100) :- true(at(P,4))
goal(P,0) :- true(at(Q,4)) & distinct(P,Q)
init(at(white,0))
init(at(black,1))
init(control(white))
"""

#: White walks UP the track from 1 to 5, black walks DOWN from 5 to 1.
#: The naive role swap is NOT a symmetry (it would send black upward);
#: swapping the roles AND reversing the track is.
DUEL = """
role(white)
role(black)
up(1,2)
up(2,3)
up(3,4)
up(4,5)
forward(white,A,B) :- up(A,B)
forward(black,A,B) :- up(B,A)
home(white,5)
home(black,1)
legal(P,go) :- true(control(P)) & true(at(P,A)) & forward(P,A,B)
legal(P,stay) :- true(control(P))
legal(white,noop) :- true(control(black))
legal(black,noop) :- true(control(white))
next(at(P,B)) :- does(P,go) & true(at(P,A)) & forward(P,A,B)
next(at(P,A)) :- does(P,stay) & true(at(P,A))
next(at(P,A)) :- does(P,noop) & true(at(P,A))
next(control(white)) :- true(control(black))
next(control(black)) :- true(control(white))
won(P) :- true(at(P,A)) & home(P,A)
terminal :- won(P)
goal(P,100) :- won(P)
init(at(white,1))
init(at(black,5))
init(control(white))
"""

#: Asymmetric: white steps one square, black may also step two.
UNEVEN = RACE.replace(
    "legal(P,hold) :- true(control(P))",
    "legal(P,hold) :- true(control(P))\n"
    "legal(black,leap) :- true(control(black)) & true(at(black,A)) & "
    "succ(A,B) & succ(B,C)\n"
    "next(at(black,C)) :- does(black,leap) & true(at(black,A)) & "
    "succ(A,B) & succ(B,C)")

#: RACE plus one rule only the first turn can trigger, as Royal Chess's
#: "white may not move the boulder on turn 1": a symmetry with an
#: exception region.
OPENING_RULE = RACE.replace(
    "legal(P,step) :- true(control(P)) & true(at(P,A)) & succ(A,B)",
    "legal(P,step) :- true(control(P)) & true(at(P,A)) & succ(A,B) & "
    "~barred(P)\n"
    "barred(white) :- true(first_turn)") + "init(first_turn)\n"


#: #576: a track of five cells; white walks up from 1 to 5, black down
#: from 5 to 1 (the symmetry reverses the track and swaps the roles). A
#: position that occurs a second time draws, and RECORD says how a
#: position is written. The cells' contents are written in TRACK ORDER,
#: so the swap must also reorder the arguments of the record.
TRACK = """
role(white)
role(black)
up(1,2)
up(2,3)
up(3,4)
up(4,5)
cell(1)
cell(2)
cell(3)
cell(4)
cell(5)
forward(white,A,B) :- up(A,B)
forward(black,A,B) :- up(B,A)
home(white,5)
home(black,1)
code(white,w)
code(black,b)
occupied(X) :- true(at(P,X))
content(X,C) :- true(at(P,X)) & code(P,C)
content(X,e) :- cell(X) & ~occupied(X)
legal(P,go) :- true(control(P)) & true(at(P,A)) & forward(P,A,B)
legal(P,back) :- true(control(P)) & true(at(P,A)) & forward(P,B,A)
legal(white,noop) :- true(control(black))
legal(black,noop) :- true(control(white))
next(at(P,B)) :- does(P,go) & true(at(P,A)) & forward(P,A,B)
next(at(P,B)) :- does(P,back) & true(at(P,A)) & forward(P,B,A)
next(at(P,A)) :- does(P,noop) & true(at(P,A))
next(control(white)) :- true(control(black))
next(control(black)) :- true(control(white))
won(P) :- true(at(P,A)) & home(P,A)
decided :- won(P)
terminal :- decided
terminal :- repeated
goal(P,100) :- won(P)
goal(P,0) :- won(Q) & distinct(P,Q)
goal(P,50) :- role(P) & repeated & ~decided
init(at(white,1))
init(at(black,5))
init(control(white))
RECORD
"""

#: The record as one term, `snap(A,B,C,D,E,P)`: checkers_4x4's shape.
CELLS = ("content(1,A) & content(2,B) & content(3,C) & content(4,D) & "
         "content(5,E)")

SNAP = """
snapshot(snap(A,B,C,D,E,P)) :- CELLS & true(control(P))
next(seen(S)) :- snapshot(S)
next(seen(S)) :- true(seen(S))
repeated :- snapshot(S) & true(seen(S))
"""

#: The same record as a flat fluent, `seen(A,B,C,D,E,P)`.
FLAT = """
next(seen(A,B,C,D,E,P)) :- CELLS & true(control(P))
next(seen(A,B,C,D,E,P)) :- true(seen(A,B,C,D,E,P))
repeated :- CELLS & true(control(P)) & true(seen(A,B,C,D,E,P))
"""

#: Nested, as English draughts (checkers_8x8) writes it: labelled groups
#: g(A,B), each in track order, inside the record. The swap must send
#: the label lo to hi (only the reordered match can force that), reverse
#: each group, and exchange the two groups inside snap.
NESTED = """
grp(lo,g(A,B)) :- content(1,A) & content(2,B)
grp(hi,g(A,B)) :- content(4,A) & content(5,B)
snapshot(snap(L,M,H,P)) :- grp(lo,L) & content(3,M) & grp(hi,H) & ON_MOVE
next(seen(S)) :- snapshot(S)
next(seen(S)) :- true(seen(S))
repeated :- snapshot(S) & true(seen(S))
"""

#: Cells in an order that is not the track order: the forced argument
#: permutation is not a reversal.
SHUFFLED = SNAP.replace("CELLS", CELLS.replace(
    "content(4,D) & content(5,E)", "content(5,D) & content(4,E)"))

#: Asymmetric: only white's half of the track is recorded, so whether a
#: position repeats depends on where white is, not black.
HALF = """
snapshot(snap(A,B,P)) :- content(1,A) & content(2,B) & true(control(P))
next(seen(S)) :- snapshot(S)
next(seen(S)) :- true(seen(S))
repeated :- snapshot(S) & true(seen(S))
"""


def _track(record):
    record = record.replace("CELLS", CELLS).replace("ON_MOVE",
                                                    "true(control(P))")
    return _game(TRACK.replace("RECORD", record))


TRACK_MOVED = ['1->5', '2->4', '4->2', '5->1', 'b->w', 'w->b']


@pytest.mark.parametrize('record,orders', [
    (SNAP, ['snap/6: [4, 3, 2, 1, 0, 5]']),
    (FLAT, ['seen/6: [4, 3, 2, 1, 0, 5]']),
    (NESTED, ['g/2: [1, 0]', 'snap/4: [2, 1, 0, 3]']),
    (SHUFFLED, ['snap/6: [3, 4, 2, 0, 1, 5]']),
], ids=['term', 'flat-fluent', 'nested', 'shuffled'])
def test_a_record_in_track_order_is_reordered(record, orders):
    """#576: the swap reorders the arguments of the record."""
    found = symmetry.detect(_track(record))
    assert found is not None, symmetry.detect.last_report
    assert found.report['orders'] == orders
    moved = TRACK_MOVED + (['hi->lo', 'lo->hi'] if record is NESTED else [])
    assert found.report['moved'] == sorted(moved)
    assert found.guards == ()


def test_the_reordered_record_maps_states():
    found = symmetry.detect(_track(SNAP))
    record = ('seen', ('snap', 'w', 'e', 'e', 'e', 'b', 'white'))
    # White on 1, black on 5, white to move: the mirror image is the
    # same board with black to move.
    assert found.fact(record) == \
        ('seen', ('snap', 'w', 'e', 'e', 'e', 'b', 'black'))
    after = ('seen', ('snap', 'e', 'w', 'e', 'b', 'e', 'black'))
    assert found.fact(after) == \
        ('seen', ('snap', 'e', 'w', 'e', 'b', 'e', 'white'))
    lopsided = ('seen', ('snap', 'e', 'w', 'e', 'e', 'b', 'black'))
    assert found.fact(lopsided) == \
        ('seen', ('snap', 'w', 'e', 'e', 'b', 'e', 'white'))
    assert found.fact(found.fact(lopsided)) == lopsided
    nested = symmetry.detect(_track(NESTED))
    assert nested.fact(('seen', ('snap', ('g', 'w', 'e'), 'e',
                                 ('g', 'e', 'b'), 'white'))) == \
        ('seen', ('snap', ('g', 'w', 'e'), 'e', ('g', 'e', 'b'), 'black'))
    assert nested.fact(('seen', ('snap', ('g', 'e', 'w'), 'e',
                                 ('g', 'e', 'b'), 'white'))) == \
        ('seen', ('snap', ('g', 'w', 'e'), 'e', ('g', 'b', 'e'), 'black'))


def test_a_half_record_is_not_symmetric():
    """Reordering is proved, never assumed: a record of white's half of
    the track has no image, and the game gets no symmetry."""
    assert symmetry.detect(_track(HALF)) is None


@pytest.mark.parametrize('record', [SNAP, FLAT, NESTED, SHUFFLED],
                         ids=['term', 'flat-fluent', 'nested', 'shuffled'])
def test_without_reordering_the_record_has_no_symmetry(record, monkeypatch):
    """THE MUTATION CHECK for #576: with argument reordering switched off
    the detector finds nothing on these games, as before the fix."""
    monkeypatch.setattr(symmetry._Reorder, 'forced',
                        lambda self, image, orders: None)
    assert symmetry.detect(_track(record)) is None


@pytest.mark.parametrize('order,reason', [
    ((1, 2, 0, 3, 4, 5), 'argument order not an involution'),
    ((5, 1, 2, 3, 4, 0), 'argument order mixes types'),
], ids=['not-an-involution', 'mixes-types'])
def test_a_wrong_argument_order_is_refused(order, reason, monkeypatch):
    """The proof checks every argument order, whatever proposed it: a
    3-cycle of snap's squares is not an involution, and exchanging a
    square with the side to move mixes two types."""
    original = symmetry._Reorder.forced

    def wrong(self, image, orders, limit=16):
        if 'snap' in repr(image) and ('snap', 6) not in orders:
            return {}, {('snap', 6): order}
        return original(self, image, orders, limit)

    monkeypatch.setattr(symmetry._Reorder, 'forced', wrong)
    assert symmetry.detect(_track(SNAP)) is None
    assert reason in symmetry.detect.last_report['refusals']


def test_a_naive_swap_is_found_when_it_is_the_symmetry():
    found = symmetry.detect(_game(RACE))
    assert found is not None
    assert found.swap == {'white': 'black', 'black': 'white'}
    assert found.report['moved'] == []
    assert found.guards == ()
    assert found.reference == 'white'
    # The start is not symmetric (white on 0, black on 1); the dynamics
    # are, and the start is no part of the check.
    assert found.report['init_invariant'] is False


def test_the_track_is_reversed_when_the_naive_swap_fails():
    found = symmetry.detect(_game(DUEL))
    assert found is not None
    assert found.report['moved'] == ['1->5', '2->4', '4->2', '5->1']
    assert found.fact(('at', 'white', '2')) == ('at', 'black', '4')
    assert found.fact(('control', 'black')) == ('control', 'white')
    # The pieces' start maps onto itself; `control(white)` does not,
    # because a start has a side to move.
    assert found.report['init_invariant'] is False
    assert found.state({('at', 'white', '1'), ('at', 'black', '5')}) == \
        {('at', 'white', '1'), ('at', 'black', '5')}


def test_an_asymmetric_game_has_no_symmetry():
    assert symmetry.detect(_game(UNEVEN)) is None
    assert 'no verified role symmetry' in \
        symmetry.detect.last_report['summary']


def test_a_rule_guarded_by_one_state_is_an_exception_region():
    found = symmetry.detect(_game(OPENING_RULE))
    assert found is not None
    assert found.guards == ((('first_turn',),),)
    assert found.exceptional({('first_turn',), ('control', 'white')})
    assert not found.exceptional({('control', 'black')})


def test_a_differing_rule_that_needs_no_state_refuses_the_symmetry():
    unguarded = RACE.replace("succ(3,4)", "succ(3,4)\nlucky(white)").replace(
        "legal(P,hold) :- true(control(P))",
        "legal(P,hold) :- true(control(P))\n"
        "legal(P,skip) :- true(control(P)) & lucky(P)")
    assert symmetry.detect(_game(unguarded)) is None


# ---- what the detector finds for each game the repository has ------

def _paths():
    out = sorted(glob.glob(os.path.join(HERE, 'lgref', 'identify',
                                        'testgames', '*.gdl')))
    out += sorted(glob.glob(os.path.join(HERE, 'lgref', 'bench', 'games',
                                         '*.gdl')))
    return out


def _mnk(m, n, k):
    from lgref.experiments.versions import mnk_gdl_text
    return GGPGame(mnk_gdl_text(m, n, k))


#: Constants each symmetric game's swap moves. Anything not listed has
#: no verified symmetry (or is GDL-II/III, where none is used).
EXPECTED = {
    'breakthrough.gdl': ['1->4', '2->3', '3->2', '4->1'],
    'breakthrough5.gdl': ['1->5', '2->4', '4->2', '5->1'],
    'atarigo_3x3.gdl': [],
    'checkers_4x4.gdl': ['1->4', '2->3', '3->2', '4->1', 'bk->wk', 'bm->wm',
                         'wk->bk', 'wm->bm'],
    'checkers_8x8.gdl': ['1->8', '2->7', '3->6', '4->5', '5->4', '6->3',
                         '7->2', '8->1', 'bk->wk', 'bm->wm', 'wk->bk',
                         'wm->bm'],
    'chomp_3x3.gdl': [],
    'corridor.gdl': [],
    'domineering_4x4.gdl': [],
    'dotsboxes_2x2.gdl': [],
    'dropthree.gdl': ['r->y', 'y->r'],
    'connect_four.gdl': ['r->y', 'y->r'],
    'goofspiel_3.gdl': [],
    'go_5x5.gdl': [],
    'colonel_blotto_mini.gdl': [],
    'kalah_mini.gdl': ['n1->s1', 'n2->s2', 'n3->s3', 'nstore->sstore',
                       's1->n1', 's2->n2', 's3->n3', 'sstore->nstore'],
    'nim.gdl': [],
    'othello4.gdl': [],
    'pentago_lite.gdl': ['b->w', 'w->b'],
    'skirmish.gdl': [],
    'synth_independent.gdl': [],
    'synth_redundant.gdl': [],
    'synth_shared.gdl': [],
    'tictactoe.gdl': ['o->x', 'x->o'],
}

#: Terms whose arguments a symmetric game's swap reorders (#576); every
#: other game in EXPECTED reorders none. Checkers 4x4 and English
#: draughts (#588) record past positions for the threefold-repetition
#: draw as ordered terms, pos(...) and its rows r(...), so the half-turn
#: of the board also reverses their arguments. Domineering (held-out,
#: #560) is the transpose of the board with upright <-> across: the
#: (X,Y) arguments of cover, covered and free are exchanged. The fix was
#: designed and tested on checkers and the hand-built TRACK games, not
#: on domineering; its symmetry was found afterwards, by the same
#: forced-and-proved procedure.
ORDERS = {
    'checkers_4x4.gdl': ['pos/9: [7, 6, 5, 4, 3, 2, 1, 0, 8]'],
    'checkers_8x8.gdl': ['pos/10: [7, 6, 5, 4, 3, 2, 1, 0, 8, 9]',
                         'r/4: [3, 2, 1, 0]'],
    'domineering_4x4.gdl': ['cover/2: [1, 0]', 'covered/2: [1, 0]',
                            'free/2: [1, 0]'],
}

#: Two-role GDL-I games with no verified symmetry, and why that is
#: right: fox and geese is asymmetric; hex's symmetry is a transpose of
#: the board that also reorders the arguments of STATIC relations
#: (`firstedge(red,X,1)` <-> `firstedge(blue,1,Y)`), and the detector
#: reorders only the arguments of terms the static check does not
#: cover (#576), so nothing changes there;
#: homestead's round is red, blue, then the feeding step, which follows
#: BLUE's turn only (`next(phase(feeding)) :- true(control(blue))`), so
#: swapping the roles is not a symmetry of its rules. Of the held-out
#: games, lights out has one role. Gardner's minichess (held-out batch 3,
#: #584) swaps the colours by mirroring the rows (1 <-> 5), with white
#: moving first: no renaming of constants alone expresses it. Of the
#: development games of batch 3 (#578): peg solitaire has one role and
#: light cycles three (only two-role swaps are used); the two drop shogis'
#: symmetry is a half turn of the board, which maps column 1 to 3 but row
#: 1 to 4, so no renaming of constants (with or without reordering a
#: term's arguments) expresses it. Checkers, English draughts and
#: domineering left this list with #576, which lets a swap reorder a
#: term's arguments (see ORDERS).
NONE = ('foxgeese_mini.gdl', 'hex_3x3.gdl', 'homestead.gdl',
        'lightsout_3x3.gdl', 'gardner_minichess.gdl', 'peg_solitaire.gdl',
        'light_cycles_3p.gdl', 'drop_shogi_mini.gdl', 'dobutsu_shogi.gdl')


#: Symmetric games whose swap holds only outside some states, and how
#: many guards say where. Konane (held-out, #560): the opening is not
#: symmetric (black opens from a corner or the centre, white beside the
#: gap), so the swap is guarded by the two opening phases; once play
#: starts, jumping treats the colours alike.
GUARDED = {'konane_mini.gdl': ([], 4)}


@pytest.mark.parametrize('path', _paths(), ids=os.path.basename)
def test_the_detector_on_every_repository_game(path):
    name = os.path.basename(path)
    game = GGPGame.from_file(path)
    found = symmetry.detect(game)
    if name in GUARDED:
        assert found is not None, symmetry.detect.last_report
        assert found.report['moved'] == GUARDED[name][0]
        assert len(found.guards) == GUARDED[name][1]
        assert all(('phase', 'first') in g or ('phase', 'second') in g
                   for g in found.guards)
    elif name in EXPECTED:
        assert found is not None, symmetry.detect.last_report
        assert found.report['moved'] == EXPECTED[name]
        assert found.report['orders'] == ORDERS.get(name, [])
        assert found.guards == ()
    else:
        assert found is None
        if getattr(game, 'dialect', 'GDL-I') == 'GDL-I':
            assert name in NONE


def test_corridor_is_symmetric_although_the_second_player_wins():
    """Corridor's second player wins 77% because of WHERE THE TOKENS
    START (white on 0, black on 2). Its rules treat the roles alike, so
    'white on a, black on b, white to move' is the same position as
    'black on a, white on b, black to move' -- and the frame reads them
    alike, while still seeing who is ahead."""
    found = symmetry.detect(GGPGame.from_file(os.path.join(
        HERE, 'lgref', 'identify', 'testgames', 'corridor.gdl')))
    assert found is not None and found.report['init_invariant'] is False
    assert found.reference == 'white'


@pytest.mark.parametrize('size', [(3, 3, 3), (4, 6, 3), (5, 5, 4)])
def test_mnk_swaps_the_marks(size):
    found = symmetry.detect(_mnk(*size))
    assert found is not None
    assert found.report['moved'] == ['o->x', 'x->o']
    assert found.reference == 'xplayer'


@XFAIL_530
def test_royal_chess_is_the_half_turn_with_the_colours_swapped():
    from lgref.experiments import gdl_engine

    found = gdl_engine.symmetry()
    assert found is not None
    moved = found.report['moved']
    for pair in ('1->8', '4->5', 'a->h', 'd->e', 'n->s', 'e->w',
                 'ne->sw', 'nw->se'):
        assert pair in moved
    assert found.guards == ((('turn_number', '1'),),)
    assert found.reference == 'white'
    assert found.fact(('cell', 'b', '1', 'white', 'queen')) == \
        ('cell', 'g', '8', 'black', 'queen')
    # The 1 of a turn number is not a rank: a different type.
    assert found.fact(('turn_number', '2')) == ('turn_number', '2')


# ---- the colour-swap property ---------------------------------------

def _states(make, rng, games=3, plies=24):
    """(GdlGame, state) pairs from random playouts."""
    out = []
    for _ in range(games):
        game = make()
        for _ply in range(plies):
            if game.is_game_over():
                break
            turns = game.get_all_legal_turns()
            if not turns:
                break
            out.append(frozenset(game.state))
            game.execute_turn(rng.choice(turns))
    return out


#: Symmetric games where both roles move at once: there is no single
#: mover, so the mirror checks below (which compare the mover's view of
#: s with the swapped mover's view of sigma(s)) do not apply. The
#: wrapper they use (`gdl.GdlGame`) is a single-mover model: with every
#: role holding real moves, `current_player` is always the first role,
#: and `execute_turn` plays the others' first move. Colonel Blotto
#: (held-out batch 3) joined on 2026-12-15 (#593): its rules are
#: symmetric, but the mover check read red as the mover of both s and
#: sigma(s). These games' symmetry is checked role by role instead,
#: directly on the GDL (`test_simultaneous_games_are_mirror_symmetric`).
SIMULTANEOUS = ('goofspiel_3.gdl', 'colonel_blotto_mini.gdl')


def _symmetric_games():
    out = [(os.path.basename(p), p) for p in _paths()
           if os.path.basename(p) in EXPECTED
           and os.path.basename(p) not in SIMULTANEOUS]
    out += [('mnk_{0}_{1}_{2}'.format(*s), s)
            for s in ((3, 3, 3), (4, 6, 3))]
    return out


def _load(source):
    if isinstance(source, tuple):
        from lgref.experiments.versions import mnk_gdl_text
        return gdl.GdlGame(GGPGame(mnk_gdl_text(*source)))
    return gdl.load(source)


def _at(source, state):
    game = _load(source)
    game.ggp.state = set(state)
    return game


def _value(weights, raw):
    return sum(weights.get(k, 0.0) * v for k, v in raw.items())


def _mirror_gaps(source, rng, extract):
    """Per sampled state: (differentials at s, at sigma(s)), and both
    values under random weights. Skips the exception region."""
    found = symmetry.of_game(_load(source).ggp)
    out = []
    for state in _states(lambda: _load(source), rng):
        if found.exceptional(state):
            continue
        here = _at(source, state)
        there = _at(source, found.state(state))
        mover = here.current_player
        assert there.current_player == found.swap[mover]
        a = differentials(extract(here), mover)
        b = differentials(extract(there), found.swap[mover])
        out.append((a, b))
    return out


@pytest.mark.parametrize('name,source', _symmetric_games(),
                         ids=[n for n, _ in _symmetric_games()])
def test_mirror_positions_get_the_same_value(name, source):
    rng = random.Random(474)
    pairs = _mirror_gaps(source, rng, gdl.frame_features)
    assert pairs
    weights = {}
    for a, b in pairs:
        assert a == b
        for key in a:
            weights.setdefault(key, rng.uniform(-1, 1))
    for a, b in pairs:
        assert _value(weights, a) == _value(weights, b)


def _simultaneous_path(name):
    return [p for p in _paths() if os.path.basename(p) == name][0]


@pytest.mark.parametrize('name', SIMULTANEOUS)
def test_simultaneous_games_are_simultaneous(name):
    """Every role has a real choice at the start: the mover check above
    really cannot apply to these games."""
    game = GGPGame.from_file(_simultaneous_path(name))
    assert all(len(game.legal_moves(r)) > 1 for r in game.roles)


@pytest.mark.parametrize('name', SIMULTANEOUS)
def test_simultaneous_games_are_mirror_symmetric(name):
    """The role swap the detector finds is a symmetry of the rules, role
    by role: at every reachable state s, each role's legal moves at s are its
    image's at sigma(s), a joint move and its role-swapped copy lead to
    mirrored successors, and terminal states pay mirrored goals; the
    start is its own mirror."""
    from lgref.bench import wellformed
    path = _simultaneous_path(name)
    with open(path) as handle:
        text = handle.read()
    game = GGPGame(text)
    found = symmetry.of_game(game)
    assert found is not None, symmetry.detect.last_report
    assert found.report['moved'] == []      # moves need no renaming
    start = frozenset(game.state)
    assert frozenset(found.state(start)) == start   # a symmetric start
    states, mode = wellformed.walk(text, exhaustive=True, limit=10000)
    assert mode == 'exhaustive'             # every reachable state
    assert len(states) >= 20
    checked = ended = 0
    for state in states:
        mirror = frozenset(found.state(state))
        wellformed.at(game, state)
        terminal = game.is_terminal()
        legal = {r: sorted(game.legal_moves(r), key=repr)
                 for r in game.roles}
        goals = {r: wellformed.goal_values(game, r) for r in game.roles} \
            if terminal else None
        wellformed.at(game, mirror)
        assert game.is_terminal() == terminal
        if terminal:
            for r in game.roles:
                assert wellformed.goal_values(game, found.swap[r]) == \
                    goals[r]
            ended += 1
            continue
        for r in game.roles:
            assert sorted(game.legal_moves(found.swap[r]), key=repr) == \
                legal[r]
        joint = {r: legal[r][0] for r in game.roles}
        joint[game.roles[0]] = legal[game.roles[0]][-1]
        after = wellformed.successor(game, state, joint)
        swapped = {found.swap[r]: m for r, m in joint.items()}
        assert wellformed.successor(game, mirror, swapped) == \
            frozenset(found.state(after))
        checked += 1
    assert checked and ended and checked + ended == len(states)


def _royal_positions(count=10, seed=474):
    from experiments.variants import make_engine
    from lgref.experiments.gdl_engine import engine_facts
    from lgref.experiments.random_play import build

    rng = random.Random(seed)
    out = []
    play = 0
    while len(out) < count:
        play += 1
        engine = make_engine('full', max_turns=10 ** 9)
        agent = build('random', random.Random(seed + play), 0)
        for _ in range(rng.randint(3, 40)):
            if engine.is_game_over():
                break
            engine.execute_turn(agent.choose_turn(
                engine.get_all_legal_turns(), engine))
        if not engine.is_game_over():
            out.append((engine, engine_facts(engine),
                        engine.current_player))
    return out


@XFAIL_530
def test_royal_chess_mirror_positions_get_the_same_value():
    from lgref.experiments import gdl_engine

    found = gdl_engine.symmetry()
    for _engine, facts, mover in _royal_positions():
        a = differentials(gdl_engine.frame_features_of(facts, mover), mover)
        b = differentials(gdl_engine.frame_features_of(
            found.state(facts), found.swap[mover]), found.swap[mover])
        assert a == b


@XFAIL_530
def test_disabling_the_frame_breaks_the_property(monkeypatch):
    """THE MUTATION CHECK: with the frame off, the tests above must
    fail -- on Royal Chess and on tic-tac-toe."""
    from lgref.experiments import gdl_engine

    monkeypatch.setattr(symmetry, 'ENABLED', False)
    found = gdl_engine.symmetry()
    broken = 0
    for _engine, facts, mover in _royal_positions(count=4):
        a = differentials(gdl_engine.frame_features_of(facts, mover), mover)
        b = differentials(gdl_engine.frame_features_of(
            found.state(facts), found.swap[mover]), found.swap[mover])
        broken += a != b
    assert broken == 4
    path = os.path.join(HERE, 'lgref', 'identify', 'testgames',
                        'tictactoe.gdl')
    pairs = _mirror_gaps(path, random.Random(474), gdl.frame_features)
    assert any(a != b for a, b in pairs)


# ---- outside the region nothing changes (the CONFINED premise) ------

def confined_cases():
    """(new, old) feature pairs at every sampled state OUTSIDE the
    region the frame acts on: the reference role to move, a state in
    the exception region, or a game with no symmetry."""
    from lgref.experiments import gdl_engine

    cases = []
    for name, source in _symmetric_games():
        found = symmetry.of_game(_load(source).ggp)
        for state in _states(lambda: _load(source), random.Random(7),
                             games=2, plies=12):
            game = _at(source, state)
            if (game.current_player == found.reference
                    or found.exceptional(state)):
                cases.append(game)
    for name in NONE:
        path = os.path.join(HERE, 'lgref', 'bench', 'games', name)
        cases.extend(_at(path, s) for s in _states(
            lambda: gdl.load(path), random.Random(7), games=2, plies=12))
    pairs = [(gdl.frame_features(g), gdl.features(g)) for g in cases]

    from experiments.variants import make_engine
    engine = make_engine('full', max_turns=10 ** 9)
    pairs.append((gdl_engine.frame_features(engine),
                  gdl_engine.features(engine)))       # turn 1: exception
    for engine, _facts, mover in _royal_positions(count=12, seed=5):
        if mover == gdl_engine.symmetry().reference:
            pairs.append((gdl_engine.frame_features(engine),
                          gdl_engine.features(engine)))
    return pairs


@XFAIL_530
def test_outside_the_region_the_features_are_the_old_ones():
    pairs = confined_cases()
    assert len(pairs) > 40
    for new, old in pairs:
        assert new == old


# ---- payloads --------------------------------------------------------

def test_old_payloads_keep_their_extractor_and_the_new_name_loads():
    from lgref.experiments import gdl_engine
    from lgref.experiments.features import royal_chess_extractor

    old = royal_chess_extractor({'extractor': 'gdl_engine'})
    new = royal_chess_extractor({'extractor': 'gdl_engine+frame'})
    for engine, _facts, mover in _royal_positions(count=6, seed=9):
        assert old(engine) == gdl_engine.features(engine)
        assert new(engine) == gdl_engine.frame_features(engine)


def test_the_frame_is_cached_per_description():
    path = os.path.join(HERE, 'lgref', 'identify', 'testgames', 'nim.gdl')
    a = symmetry.of_game(gdl.load(path))
    b = symmetry.of_game(gdl.load(path))
    assert a is b and a is not None


def test_derived_relations_are_refused_in_another_frame():
    path = os.path.join(HERE, 'lgref', 'identify', 'testgames', 'nim.gdl')
    game = gdl.load(path)
    game.execute_turn(game.get_all_legal_turns()[0])
    assert game.current_player == 'second'
    with pytest.raises(ValueError):
        gdl.frame_features(game, derived=True)


# ---- both sides are scored consistently (#479) ----------------------
#
# The search turns one side's value into the other's as `1 - value`,
# and TD training with a searcher reads the principal-variation leaf
# from the ROOT mover's perspective, whoever is to move there
# (`bootstrap.play_and_learn`). Both are exact only if the evaluation
# is antisymmetric in the perspective:
#
#     V(s, white) + V(s, black) == 1   for every s, either side to move.
#
# The frame keeps this because it is chosen from the POSITION (the side
# to move), never from the side being scored, so both perspectives read
# the same features. #478 proposed choosing it by the scored side; that
# breaks the property whenever the scored side is not to move (measured
# mean error 0.055, max 0.227). These tests fail if any change makes
# the features depend on the perspective.


def _payload_for(extractor_name, positions, seed=479):
    """A playable payload with random weights over every feature the
    positions show. Scales are 1, so the value is the plain sigmoid of
    the weighted differentials."""
    from lgref.experiments.features import royal_chess_extractor

    extract = royal_chess_extractor({'extractor': extractor_name})
    names = set()
    for engine, _facts, mover in positions:
        for who in ('white', 'black'):
            names |= set(differentials(extract(engine), who))
    rng = random.Random(seed)
    names = sorted(names)
    return {'extractor': extractor_name,
            'weights': dict((n, rng.uniform(-1, 1)) for n in names),
            'scales': dict((n, 1.0) for n in names),
            'dropped': ['(none: built for the #479 test)']}


def _both_movers(count=16, seed=479):
    positions = _royal_positions(count=count, seed=seed)
    movers = set(mover for _e, _f, mover in positions)
    assert movers == {'white', 'black'}, movers
    return positions


@pytest.mark.parametrize('extractor_name', ['gdl_engine', 'gdl_engine+frame'])
def test_the_player_scores_both_sides_consistently(extractor_name, tmp_path):
    """Through the REAL evaluation the window and the race use."""
    import json

    from lgref.experiments.features import load_royal_chess_searcher

    positions = _both_movers()
    path = tmp_path / 'weights.json'
    path.write_text(json.dumps(_payload_for(extractor_name, positions)))
    evaluate = load_royal_chess_searcher(str(path), max_depth=1).evaluate
    for engine, _facts, mover in positions:
        white, black = evaluate(engine, 'white'), evaluate(engine, 'black')
        assert abs(white + black - 1.0) < 1e-12, (mover, white, black)
    # The weights are not degenerate: the value really moves away from
    # 0.5 somewhere, so the check is not passing on 0.5 + 0.5.
    assert any(abs(evaluate(e, 'white') - 0.5) > 1e-3
               for e, _f, _m in positions)


@pytest.mark.parametrize('extractor_name', ['gdl_engine', 'gdl_engine+frame'])
def test_training_reads_both_sides_consistently(extractor_name):
    """Through the trainer's own feature path (`bootstrap._features`):
    the two perspectives see exactly negated differentials."""
    from lgref.experiments.bootstrap import _features
    from lgref.experiments.features import royal_chess_extractor

    extract = royal_chess_extractor({'extractor': extractor_name})
    for engine, _facts, _mover in _both_movers():
        white = _features(extract, engine, 'white')
        black = _features(extract, engine, 'black')
        assert white
        assert set(white) == set(black)
        assert all(white[k] == -black[k] for k in white)


def test_a_frame_chosen_by_the_scored_side_breaks_the_property():
    """THE MUTATION CHECK: the design #478 proposed -- read s for white,
    relabel(features(sigma(s))) for black, whoever is to move -- must
    fail the property above, on positions where the scored side is not
    to move. Otherwise the tests above could not catch it."""
    from lgref.experiments import gdl_engine

    def by_scored_side(facts, perspective):
        # `frame_features_of` turns the board when its second argument
        # is the non-reference role; handing it the SCORED side instead
        # of the side to move is exactly the #478 design.
        return gdl_engine.frame_features_of(facts, perspective)

    positions = _both_movers()
    payload = _payload_for('gdl_engine+frame', positions)
    weights = payload['weights']
    broken = 0
    for _engine, facts, mover in positions:
        white = _value(weights, differentials(by_scored_side(facts, 'white'),
                                              'white'))
        black = _value(weights, differentials(by_scored_side(facts, 'black'),
                                              'black'))
        broken += abs(white + black) > 1e-9
    assert broken > 0
