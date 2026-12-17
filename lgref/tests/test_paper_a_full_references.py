"""The Paper A FULL-COVERAGE reference variants (#505).

One reference removal per rule of every development, test and
held-out game's reference sheet, written BLIND (by agents that had seen
no grouping and no result: #505 for development and test, #534 for the
six held-out games, #559 for the three relatives of dev games),
kept in `lgref/bench/variants_full/` and read only
by `probes.load_full_variants`. What is pinned here:

  - every development, test and held-out game has a file, and nothing
    else does;
  - each file's rule list is exactly its sheet's rules, `setup` excluded,
    and every rule has exactly one coverage variant or one explicit
    "not covered" entry with a reason (a not-covered rule may still
    have predeclared alternatives); at most two alternatives per rule;
  - every edit applies exactly once, every `changed` probe holds in its
    variant and fails in the unmodified game, every `unchanged` probe
    holds in both (`check_full_references`);
  - every variant is a well-formed game: the start is not terminal and
    every role can move there, and no visited state is non-terminal
    with a role that has no legal move, or terminal with two goal
    values for one role (exhaustive where the game is small, otherwise
    seeded random games; the long Homestead walk is marked slow);
  - a variant that says it reuses a targeted variant copies it exactly;
  - the "not covered" claims that a whole removal is not a well-formed
    game are checked: each such removal starts in a terminal state, or
    (Battleship's ship placement) reaches a terminal state with two goal
    values for one role;
  - the one held-out no-effect removal (the snakes-and-ladders
    overshoot) changes no reachable play;
  - the targeted variants are untouched by any of this.
"""

import pytest

import lgref  # noqa: F401  (puts src/ on the path)
from lgref.bench import annotation, catalog, probes, wellformed

GAMES = sorted(catalog.in_split('dev') + catalog.in_split('test')
               + catalog.in_split('heldout'))

#: Exhaustive walks stop here; past it a game is sampled instead.
EXHAUSTIVE_LIMIT = 3000
RANDOM_GAMES = 20
#: Games whose random walks are too slow for the default run.
SLOW = {'homestead'}


def _text(game):
    with open(catalog.game_path(game)) as handle:
        return handle.read()


def _sheet_rules(game):
    membership = annotation.reference(game).membership()
    return sorted(set().union(*membership.values()) - {'setup'})


def test_every_dev_test_and_heldout_game_has_a_file():
    assert probes.games_with_full_variants() == GAMES


@pytest.mark.parametrize('game', GAMES)
def test_rule_list_matches_the_sheet(game):
    meta, _changes = probes.load_full_variants(game)
    assert sorted(meta['rules']) == _sheet_rules(game)
    assert 'blind' in meta['author'] and 'Claude' in meta['author']


@pytest.mark.parametrize('game', GAMES)
def test_every_rule_is_covered_or_says_why_not(game):
    meta, changes = probes.load_full_variants(game)
    not_covered = meta.get('not_covered') or {}
    assert set(not_covered) <= set(meta['rules'])
    for rule, reason in not_covered.items():
        assert isinstance(reason, str) and len(reason.split()) >= 10, rule
    for rule in meta['rules']:
        main = [c for c in changes
                if c.rule == rule and c.kind in ('coverage', 'no_effect')]
        alternatives = [c for c in changes
                        if c.rule == rule and c.kind == 'alternative']
        if rule in not_covered:
            assert main == [], rule
        else:
            assert len(main) == 1, (rule, main)
        assert len(alternatives) <= 2, rule


@pytest.mark.parametrize('game', GAMES)
def test_every_change_has_probes_of_both_roles(game):
    _meta, changes = probes.load_full_variants(game)
    for change in changes:
        roles = [p['role'] for p in change.probes]
        assert 'unchanged' in roles, change
        if change.kind != 'no_effect':
            assert 'changed' in roles, change


@pytest.mark.parametrize('game', GAMES)
def test_probes_discriminate(game):
    assert probes.check_full_references(game) == []


@pytest.mark.parametrize('game', GAMES)
def test_reused_targeted_variants_are_copied_exactly(game):
    _meta, changes = probes.load_full_variants(game)
    reused = [c for c in changes if c.reuses]
    if not reused:
        return
    _tmeta, targeted = probes.load_variants(game)
    by_id = {c.id: c for c in targeted}
    for change in reused:
        original = by_id[change.reuses]
        assert change.edits == original.edits, change
        assert change.probes == original.probes, change


def _well_formed(game, games=RANDOM_GAMES):
    base = _text(game)
    _meta, changes = probes.load_full_variants(game)
    problems = []
    for change in changes:
        text = probes.variant_text(base, change)
        start = wellformed.open_game(text)
        if start.is_terminal():
            problems.append((change.id, 'the start is terminal'))
            continue
        for role in start.roles:
            if not start.legal_moves(role):
                problems.append((change.id, 'no move for {} at the start'
                                 .format(role)))
        states, mode = wellformed.walk(text, exhaustive=True,
                                       limit=EXHAUSTIVE_LIMIT)
        if mode != 'exhaustive':
            states, mode = wellformed.walk(text, games=games, seed=5,
                                           max_plies=200)
        problems += [(change.id, p) for p in wellformed.check(text, states)]
    return problems


@pytest.mark.parametrize('game', sorted(set(GAMES) - SLOW))
def test_variants_are_well_formed(game):
    assert _well_formed(game) == []


@pytest.mark.parametrize('game', sorted(SLOW))
def test_slow_games_start_well(game):
    """The quick part for the slow games: each start is playable."""
    base = _text(game)
    _meta, changes = probes.load_full_variants(game)
    for change in changes:
        start = wellformed.open_game(probes.variant_text(base, change))
        assert not start.is_terminal(), change
        assert all(start.legal_moves(r) for r in start.roles), change


@pytest.mark.slow
@pytest.mark.parametrize('game', sorted(SLOW))
def test_slow_games_are_well_formed(game):
    assert _well_formed(game, games=10) == []


#: The whole removals the "not covered" entries call ill-formed: each
#: leaves the first player with no legal move under the game's own
#: no-move ending, so the start is already terminal.
WHOLE_REMOVALS = {
    ('breakthrough5', 'ordinary_movement'): [
        "legal(P,move(X,Y,X2,Y2)) :- true(control(P)) & "
        "straight(P,X,Y,X2,Y2)\n",
        "legal(P,move(X,Y,X2,Y2)) :- true(control(P)) & "
        "diagonal(P,X,Y,X2,Y2)\n",
        "mobile(P) :- straight(P,X,Y,X2,Y2)\n",
        "mobile(P) :- diagonal(P,X,Y,X2,Y2)\n"],
    ('othello4', 'placement'): [
        "legal(P,place(X,Y)) :- true(control(P)) & placeable(P,X,Y)\n",
        "canplace(P) :- placeable(P,X,Y)\n"],
    ('checkers_4x4', 'stepping'): [
        "legal(P,step(X,Y,X2,Y2)) :- true(control(P)) & "
        "step(P,X,Y,X2,Y2) & ~canjump(P)\n",
        "mobile(P) :- step(P,X,Y,X2,Y2)\n"],
    ('checkers_4x4', 'man_movement'): [
        "heading(P,man,Y,Y2) :- forward(P,Y,Y2)\n"],
    ('foxgeese_mini', 'geese_movement'): [
        "legal(geese,glide(X,Y,X2,Y2)) :- true(control(geese)) & "
        "glide(X,Y,X2,Y2)\n",
        "mobile(geese) :- glide(X,Y,X2,Y2)\n"],
    # development since #559: 3x4 Breakthrough has no capture at the
    # start, so without the advance white cannot move
    ('breakthrough', 'ordinary_movement'): [
        "legal(P,advance(C,R,S)) :- true(control(P)) & true(cell(C,R,P)) & "
        "forward(P,R,S) & true(cell(C,S,e))\n",
        "mobile(P) :- true(cell(C,R,P)) & forward(P,R,S) & "
        "true(cell(C,S,e))\n"],
    # held-out (#534): upright moves first and cannot move at all
    ('domineering_4x4', 'upright_move'): [
        "legal(upright,cover(X,Y)) :- true(control(upright)) & "
        "true(free(X,Y)) & succ(Y,Y2) & true(free(X,Y2))\n",
        "covered(X,Y) :- does(upright,cover(X,Y))\n",
        "covered(X,Y2) :- does(upright,cover(X,Y)) & succ(Y,Y2)\n",
        "canmove(upright) :- true(free(X,Y)) & succ(Y,Y2) & "
        "true(free(X,Y2))\n"],
}


@pytest.mark.parametrize('game,rule', sorted(WHOLE_REMOVALS))
def test_not_covered_whole_removals_start_terminal(game, rule):
    meta, _changes = probes.load_full_variants(game)
    assert rule in meta['not_covered']
    text = probes.apply_edits(_text(game), [
        {'remove': r} for r in WHOLE_REMOVALS[(game, rule)]])
    assert wellformed.open_game(text).is_terminal()


def test_targeted_variants_are_untouched():
    """The full set is read only by its own loader; the targeted set
    still loads, and still checks, exactly as before."""
    for game in probes.games_with_variants():
        _meta, changes = probes.load_variants(game)
        assert all(not isinstance(c, probes.FullChange) for c in changes)
        assert probes.check_references(game) == []


def test_the_goals_expectation_reads_every_value():
    """`goals` lists all of a role's goal values, possibly none. Since
    #579 Nim gives the loser 0 at the end, so "none" is read at a state
    that has not ended."""
    text = _text('nim')
    game = wellformed.open_game(text)
    ended = {'state': 'pile(0) control(second)',
             'expect': [{'goals': 'second', 'are': '100'},
                        {'goals': 'first', 'are': '0'}]}
    assert probes.run_probe(game, ended) == (True, 'ok')
    playing = {'state': 'pile(2) control(first)',
               'expect': [{'goals': 'first', 'are': ''},
                          {'goals': 'second', 'are': ''}]}
    assert probes.run_probe(game, playing) == (True, 'ok')
    wrong = {'state': 'pile(0) control(second)',
             'expect': [{'goals': 'second', 'are': ''}]}
    assert probes.run_probe(game, wrong)[0] is False


def test_battleship_whole_ship_placement_removal_is_ill_formed():
    """Held-out (#534): with no ship placed (the players pass in the
    setup phase), both players count as sunk once play starts, and that
    terminal state gives each player two goal values."""
    meta, _changes = probes.load_full_variants('battleship_mini')
    assert 'ship_placement' in meta['not_covered']
    edits = [{'replace': "legal(P,place(X,Y,D)) :- role(P) & "
                         "true(phase(setup)) & fits(X,Y,D)",
              'with': "legal(P,noop) :- role(P) & true(phase(setup))"}]
    edits += [{'remove': r} for r in (
        "fits(1,Y,h) :- cell(1,Y)\n", "fits(2,Y,h) :- cell(2,Y)\n",
        "fits(X,1,v) :- cell(X,1)\n", "fits(X,2,v) :- cell(X,2)\n",
        "next(ship(P,X,Y)) :- does(P,place(X,Y,D))\n",
        "next(ship(P,X2,Y)) :- does(P,place(X,Y,h)) & succ(X,X2)\n",
        "next(ship(P,X,Y2)) :- does(P,place(X,Y,v)) & succ(Y,Y2)\n",
        "next(ship(P,X,Y)) :- true(ship(P,X,Y))\n")]
    text = probes.apply_edits(_text('battleship_mini'), edits)
    states, mode = wellformed.walk(text, exhaustive=True)
    assert mode == 'exhaustive'
    problems = wellformed.check(text, states)
    assert len(problems) == 2
    assert all('goal values [0, 100]' in p for p in problems)


def test_snakes_overshoot_removal_changes_no_reachable_play():
    """Held-out (#534): a roll passes square 9 only from square 8, and
    the snake moves anyone landing there to 4, so no reachable state
    has a player on 8 (nor on 3, the ladder's foot), and the overshoot
    removal agrees with the unmodified game's simulator everywhere."""
    from lgref.bench.simulators import SIMULATORS

    base = _text('snakesladders_mini')
    states, mode = wellformed.walk(base, exhaustive=True)
    assert mode == 'exhaustive'
    squares = {f[2] for s in states for f in s if f[0] == 'at'}
    assert squares == {'1', '2', '4', '5', '6', '7', '9'}
    changes = {c.id: c for c in
               probes.load_full_variants('snakesladders_mini')[1]}
    change = changes['full_no_overshoot']
    assert change.kind == 'no_effect'
    text = probes.variant_text(base, change)
    states, mode = wellformed.walk(text, exhaustive=True)
    assert mode == 'exhaustive' and len(states) == 49    # 337 with the
    # twenty-turn limit, removed on 2026-12-14 (#575)
    assert wellformed.check(
        text, states, SIMULATORS['snakesladders_mini']()) == []
