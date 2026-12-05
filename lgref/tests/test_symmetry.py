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
    'checkers_4x4.gdl': ['1->4', '2->3', '3->2', '4->1'],
    'chomp_3x3.gdl': [],
    'corridor.gdl': [],
    'dotsboxes_2x2.gdl': [],
    'dropthree.gdl': ['r->y', 'y->r'],
    'kalah_mini.gdl': ['n1->s1', 'n2->s2', 'n3->s3', 'nstore->sstore',
                       's1->n1', 's2->n2', 's3->n3', 'sstore->nstore'],
    'nim.gdl': [],
    'othello4.gdl': [],
    'skirmish.gdl': [],
    'synth_independent.gdl': [],
    'synth_redundant.gdl': [],
    'synth_shared.gdl': [],
    'tictactoe.gdl': ['o->x', 'x->o'],
}

#: Two-role GDL-I games with no verified symmetry, and why that is
#: right: fox and geese is asymmetric; hex's symmetry is a transpose
#: of the board, which is not a candidate, so nothing changes there.
NONE = ('foxgeese_mini.gdl', 'hex_3x3.gdl')


@pytest.mark.parametrize('path', _paths(), ids=os.path.basename)
def test_the_detector_on_every_repository_game(path):
    name = os.path.basename(path)
    game = GGPGame.from_file(path)
    found = symmetry.detect(game)
    if name in EXPECTED:
        assert found is not None, symmetry.detect.last_report
        assert found.report['moved'] == EXPECTED[name]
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


def _symmetric_games():
    out = [(os.path.basename(p), p) for p in _paths()
           if os.path.basename(p) in EXPECTED]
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


def test_royal_chess_mirror_positions_get_the_same_value():
    from lgref.experiments import gdl_engine

    found = gdl_engine.symmetry()
    for _engine, facts, mover in _royal_positions():
        a = differentials(gdl_engine.frame_features_of(facts, mover), mover)
        b = differentials(gdl_engine.frame_features_of(
            found.state(facts), found.swap[mover]), found.swap[mover])
        assert a == b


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
