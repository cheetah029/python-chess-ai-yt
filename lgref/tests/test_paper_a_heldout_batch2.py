"""Paper A's SECOND batch of held-out games (#560, 2026-12-14): each
agrees with its plain-Python simulator, the comparison fails on
mutants, and hand-built positions give the answers the rules in plain
words give. The blindness guard, the fingerprints, the plain words and
the blank packets of all twelve held-out games are pinned in
test_paper_a_heldout_games.py.

Every game is played to its natural end: no ply limit is used anywhere
here (each of these games ends by its own rules, Pig with probability
one).

Both implementations of each game were written by Claude, so agreement
rules out encoding slips, not a shared misreading of the rules. No
grouping method is run here, and none may be (the guard refuses).
"""

import random

import pytest

from lgref.bench import catalog, probes, wellformed
from lgref.bench.simulators import SIMULATORS
from lgref.identify.clauses import load

BATCH2 = ('mastermind_mini', 'pig_dice', 'liarsdice_mini', 'konane_mini',
          'atarigo_3x3', 'property_mini')
#: Every reachable state, visited exhaustively.
REACHABLE = {'mastermind_mini': 5923, 'pig_dice': 910,
             'liarsdice_mini': 208, 'konane_mini': 3863,
             'atarigo_3x3': 5752}
#: A bound on plies that no game here comes near; it bounds nothing.
NO_LIMIT = 10 ** 6


def _text(game):
    with open(catalog.game_path(game)) as handle:
        return handle.read()


def test_the_second_batch():
    assert catalog.HELDOUT_BATCH_2 == BATCH2
    assert all(catalog.game(g).split == 'heldout' for g in BATCH2)
    families = {catalog.game(g).family for g in BATCH2}
    assert len(families) == 6
    # Batch 3 (#584) may hold relatives of earlier held-out games (Go is
    # in Atari Go's family); the family rule keeps held-out families out
    # of development and test, which this still checks, with batch 1.
    others = {g.family for g in catalog.GAMES if g.name not in BATCH2
              and g.name not in catalog.HELDOUT_BATCH_3}
    assert not families & others
    # at least three with hidden information or chance
    hidden = [g for g in BATCH2 if 'sees(' in _text(g)
              or 'role(random)' in _text(g)]
    assert len(hidden) >= 3


def test_property_is_large():
    assert len(load(catalog.game_path('property_mini'))) >= 200


@pytest.mark.parametrize('game', BATCH2)
def test_infix_loads_and_starts_open(game):
    text = _text(game)
    assert '(<=' not in text and 'HELD-OUT' in text and '#560' in text
    assert not wellformed.open_game(text).is_terminal()


@pytest.mark.parametrize('game', sorted(REACHABLE))
def test_agrees_with_simulator_on_every_reachable_state(game):
    text = _text(game)
    states, mode = wellformed.walk(text, exhaustive=True, limit=NO_LIMIT)
    assert mode == 'exhaustive' and len(states) == REACHABLE[game]
    assert wellformed.check(text, states, SIMULATORS[game]()) == []


def test_property_agrees_with_simulator_on_random_games():
    text = _text('property_mini')
    states, _mode = wellformed.walk(text, games=60, seed=3,
                                    max_plies=NO_LIMIT)
    assert len(states) > 1500
    assert wellformed.check(text, states,
                            SIMULATORS['property_mini']()) == []


@pytest.mark.parametrize('game,old,new', [
    ('mastermind_mini', 'whites(2) :- does(breaker,guess(X,Y)) & '
     'true(code(Y,X)) & distinct(X,Y)\n', ''),
    ('mastermind_mini', 'terminal :- true(guesses(3))',
     'terminal :- true(guesses(2))'),
    ('pig_dice', 'busted :- does(random,throw(1))',
     'busted :- does(random,throw(2))'),
    ('pig_dice', ' & true(pot(T)) & distinct(T,0)', ''),
    ('liarsdice_mini', 'less(4,5)\n', ''),
    ('liarsdice_mini', 'honest :- true(last(2,F,R)) & count(F,2)',
     'honest :- true(last(2,F,R)) & count(F,N)'),
    ('konane_mini', 'opening(2,2)\n', ''),
    ('konane_mini', 'next(cell(X2,Y2,empty)) :- does(P,jump(X,Y,X3,Y3)) '
     '& line(X,Y,X2,Y2,X3,Y3)\n', ''),
    ('atarigo_3x3', 'alive(X,Y) :- true(cell(X,Y,C)) & stone(C) & '
     'touches(X,Y,X2,Y2) & true(cell(X2,Y2,C)) & alive(X2,Y2)\n', ''),
    ('atarigo_3x3', 'goal(P,100) :- captured(P)\n',
     'goal(P,100) :- suicide(P)\n'),
    ('property_mini', 'rent(pine,set,3)', 'rent(pine,set,2)'),
    ('property_mini', 'lose(P,3) :- does(P,pay_toll)',
     'lose(P,2) :- does(P,pay_toll)'),
])
def test_simulator_comparison_fails_on_a_mutant(game, old, new):
    text = _text(game)
    assert text.count(old) == 1
    mutant = text.replace(old, new)
    states, mode = wellformed.walk(mutant, exhaustive=True, limit=20000)
    if mode != 'exhaustive':
        states, _mode = wellformed.walk(mutant, games=60, seed=0,
                                        max_plies=NO_LIMIT)
    assert wellformed.check(mutant, states, SIMULATORS[game]())


# ---- hand-built positions whose answers follow from the rules -------------

def _gdl_at(game, facts):
    return wellformed.at(wellformed.open_game(_text(game)),
                         frozenset(probes._state(facts)))


def test_mastermind_answers():
    score = SIMULATORS['mastermind_mini'].score
    assert score(('red', 'green'), ('green', 'red')) == (0, 2)
    assert score(('red', 'red'), ('red', 'blue')) == (1, 0)
    assert score(('blue', 'red'), ('red', 'green')) == (0, 1)
    game = _gdl_at('mastermind_mini',
                   'phase(guessing) guesses(0) code(green,red)')
    after = wellformed.successor(game, game.state,
                                 {'breaker': ('guess', 'red', 'green'),
                                  'coder': 'noop'})
    assert ('pegs', '1', '0', '2') in after


def test_pig_a_one_busts_and_passes_the_turn():
    game = _gdl_at('pig_dice',
                   'control(red) rolling score(red,3) score(blue,0) pot(4)')
    after = wellformed.successor(game, game.state,
                                 {'random': ('throw', '1'),
                                  'red': 'noop', 'blue': 'noop'})
    assert ('pot', '0') in after and ('control', 'blue') in after
    assert ('score', 'red', '3') in after


def test_pig_reaching_eight_wins_at_once():
    game = _gdl_at('pig_dice',
                   'control(red) score(red,5) score(blue,0) pot(3)')
    assert game.is_terminal()
    assert wellformed.goal_values(game, 'red') == {100}


def test_liars_dice_a_true_bid_called_wins_for_the_bidder():
    game = _gdl_at('liarsdice_mini', 'die(left,2) die(right,2) '
                   'last(2,2,left) called(right) control(left)')
    assert game.is_terminal()
    assert wellformed.goal_values(game, 'left') == {100}
    assert wellformed.goal_values(game, 'right') == {0}


def test_konane_a_jump_removes_the_jumped_stone():
    sim = SIMULATORS['konane_mini']()
    state = sim.initial()
    state = sim.next(state, {'black': ('remove', '1', '1'),
                             'white': 'noop'})
    state = sim.next(state, {'white': ('remove', '1', '2'),
                             'black': 'noop'})
    assert sim.legal(state, 'black') == [('jump', '3', '1', '1', '1')]
    game = wellformed.at(wellformed.open_game(_text('konane_mini')), state)
    assert game.legal_moves('black') == [('jump', '3', '1', '1', '1')]
    after = sim.next(state, {'black': ('jump', '3', '1', '1', '1'),
                             'white': 'noop'})
    assert ('cell', '2', '1', 'empty') in after
    assert ('cell', '3', '1', 'empty') in after
    assert ('cell', '1', '1', 'black') in after


def test_atarigo_capture_beats_self_atari():
    # white's corner stone at (1,1) is surrounded by black at (1,2) and
    # (2,1) after black plays (2,1): black captures and wins
    game = _gdl_at('atarigo_3x3',
                   'control(white) cell(1,1,white) cell(1,2,black) '
                   'cell(1,3,empty) cell(2,1,black) cell(2,2,empty) '
                   'cell(2,3,empty) cell(3,1,empty) cell(3,2,empty) '
                   'cell(3,3,empty)')
    assert game.is_terminal()
    assert wellformed.goal_values(game, 'black') == {100}


def test_property_ends_by_bankruptcy_alone():
    """No money enters the game but by mortgages, which must be redeemed
    for more, so every game ends by bankruptcy (with probability one).
    Measured over 1,000 simulator games played to their end: plies
    median 44, 95th percentile 77, longest 147. Cash can never pass 24
    (16 coins in all, plus at most 8 mortgages), far below the number
    table's top of 30, so the table cuts nothing off."""
    sim = SIMULATORS['property_mini']()
    lengths, top = [], 0
    for i in range(300):
        rng = random.Random(7000 + i)
        state, plies = sim.initial(), 0
        while not sim.terminal(state):
            state = sim.next(state, {r: rng.choice(sim.legal(state, r))
                                     for r in sim.roles})
            plies += 1
            top = max([top] + [int(f[2]) for f in state if f[0] == 'cash'])
        assert any(f[0] == 'bankrupt' for f in state)
        lengths.append(plies)
    assert top <= 24 and max(lengths) < 1000
    text = _text('property_mini')
    assert 'succ(29,30)' in text and 'succ(30,' not in text
    code = text.split('% ===')[2]
    assert 'round(' not in code and 'salary' not in code


def test_property_set_rent_and_rentless_owners():
    base = ('phase(land) at(red,7) at(blue,0) cash(red,8) cash(blue,8) '
            'owns(blue,pine) owns(blue,cedar) control(red)')
    game = _gdl_at('property_mini', base)
    after = wellformed.successor(game, game.state,
                                 {'red': 'pay_rent', 'blue': 'noop',
                                  'random': 'noop'})
    assert ('cash', 'red', '5') in after and ('cash', 'blue', '11') in after
    for extra in (' jailed(blue)', ' mortgaged(pine)'):
        assert _gdl_at('property_mini', base + extra).legal_moves('red') \
            == ['rest']


def test_property_stations_charge_by_how_many_the_owner_has():
    base = ('phase(land) at(red,4) at(blue,0) cash(red,8) cash(blue,8) '
            'owns(blue,north) control(red)')
    for extra, paid in (('', '7'), (' owns(blue,south)', '5')):
        game = _gdl_at('property_mini', base + extra)
        after = wellformed.successor(game, game.state,
                                     {'red': 'pay_rent', 'blue': 'noop',
                                      'random': 'noop'})
        assert ('cash', 'red', paid) in after


# ---- the "not covered" claims of the full-coverage removals ---------------

def test_konane_whole_opening_removal_starts_terminal():
    """Without the opening (its phases and both removals) play starts on
    a full board, where no jump exists: black cannot move and, under the
    game's own no-move rule, the start is terminal."""
    meta, _changes = probes.load_full_variants('konane_mini')
    assert 'opening' in meta['not_covered']
    edits = [{'replace': 'init(phase(first))', 'with': 'init(phase(play))'}]
    edits += [{'remove': r + '\n'} for r in (
        'opening(1,1)', 'opening(4,4)', 'opening(2,2)', 'opening(3,3)',
        'legal(black,remove(X,Y)) :- true(phase(first)) & opening(X,Y)',
        'legal(white,remove(X,Y)) :- true(phase(second)) & '
        'true(cell(X,Y,white)) & beside(X,Y,X2,Y2) & '
        'true(cell(X2,Y2,empty))',
        'next(cell(X,Y,empty)) :- does(P,remove(X,Y))',
        'next(phase(second)) :- true(phase(first))',
        'next(phase(play)) :- true(phase(second))',
        'touched(X,Y) :- does(P,remove(X,Y))')]
    text = probes.apply_edits(_text('konane_mini'), edits)
    start = wellformed.open_game(text)
    assert start.is_terminal()
    assert wellformed.goal_values(start, 'black') == {0}


def test_liars_dice_whole_alternation_removal_is_ill_formed():
    """If the player who has the move keeps it, left may call its own
    bid, and that ending gives left two goal values."""
    meta, _changes = probes.load_full_variants('liarsdice_mini')
    assert 'alternation' in meta['not_covered']
    text = probes.apply_edits(_text('liarsdice_mini'), [
        {'replace': 'next(control(R)) :- true(control(P)) & opponent(P,R)',
         'with': 'next(control(P)) :- true(control(P))'}])
    states, mode = wellformed.walk(text, exhaustive=True, limit=NO_LIMIT)
    assert mode == 'exhaustive'
    problems = wellformed.check(text, states)
    assert problems
    assert all('left has goal values [0, 100]' in p for p in problems)
