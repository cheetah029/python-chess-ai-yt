"""The three relatives of development games, moved from `excluded` into
development on 2026-12-14 (#559), at the user's instruction.

They had been excluded because each is in the family of a dev game
(3x4 Breakthrough: breakthrough5; the two Kriegspiel games: tic-tac-toe).
That rule keeps a family out of TEST; it never kept a relative out of
development, which keeps each family in one set.

What is pinned here, and why:

  - the set change itself: the three are dev games, nothing is excluded
    any more, and the test and held-out sets are untouched;
  - each description is infix, loads and starts open, and agrees with an
    independent plain-Python implementation (`lgref.bench.simulators`) in
    every visited state: every reachable state of 3x4 Breakthrough (987),
    and seeded random games of the Kriegspiel games, each played to its
    natural end (no ply limit: every game ends, since each turn either
    marks a blank cell or records a tried one). The comparison FAILS on
    mutated descriptions;
  - hand-built positions whose answers follow from the rules in plain
    words;
  - the reference sheets (written blind, by hand, mirroring the family's
    other dev game) list exactly the statements, leave language
    unassigned and give every other statement a rule; their rule lists;
    kinds.yaml and fixed_tables.yaml agree with the fixed tables listed
    by hand from the cut's definition.

Both implementations of each game were written by Claude, so agreement
rules out encoding slips, not a misreading of the rules both share.
No grouping method is run here.
"""

import pytest
import yaml

import lgref  # noqa: F401  (puts src/ on the path)
from lgref.bench import annotation, catalog, probes, wellformed
from lgref.bench.simulators import SIMULATORS
from lgref.identify.clauses import load

RELATIVES = ('breakthrough', 'kriegtictactoe', 'kriegmnk_5_5_4')
#: A ply bound that no game here comes near: every game ends by its own
#: rules long before it, so this bounds nothing.
NO_LIMIT = 10 ** 6

RULES = {
    'breakthrough': {'ordinary_movement', 'capture', 'alternation',
                     'far_row_win', 'no_move_loss'},
    'kriegtictactoe': {'marking', 'alternation', 'seeing', 'no_retry',
                       'lines', 'ending'},
    'kriegmnk_5_5_4': {'marking', 'alternation', 'seeing', 'no_retry',
                       'lines', 'ending'},
}

#: Fixed tables (state-free at every depth, read by a legal, goal,
#: terminal or next statement), listed by hand from the descriptions.
FIXED_TABLES = {
    'breakthrough': {'beside': 'language', 'forward': 'language',
                     'goalrow': 'rule', 'opponent': 'language'},
    'kriegtictactoe': {'symbol': 'language'},
    'kriegmnk_5_5_4': {'symbol': 'language'},
}


def _text(game):
    with open(catalog.game_path(game)) as handle:
        return handle.read()


# ---- the set ------------------------------------------------------------

def test_the_relatives_are_development_games():
    assert catalog.RELATIVES_DEV == RELATIVES
    for game in RELATIVES:
        assert catalog.game(game).split == 'dev'
    assert catalog.in_split('excluded') == []
    # batch 3 joined development afterwards (#578)
    assert set(catalog.in_split('dev')) == (set(catalog.DEV_BEFORE_559)
                                            | set(RELATIVES)
                                            | set(catalog.BATCH3_DEV))
    assert len(catalog.TEST_BEFORE_588) == 15
    # each family stays in one set
    families = {catalog.game(g).family for g in RELATIVES}
    assert families == {'breakthrough', 'tictactoe'}
    for game in catalog.GAMES:
        if game.family in families:
            assert game.split == 'dev', game


# ---- the descriptions against the simulators ------------------------------

@pytest.mark.parametrize('game', RELATIVES)
def test_infix_loads_and_starts_open(game):
    text = _text(game)
    assert '(<=' not in text
    start = wellformed.open_game(text)
    assert not start.is_terminal()


def test_breakthrough_agrees_on_every_reachable_state():
    text = _text('breakthrough')
    states, mode = wellformed.walk(text, exhaustive=True, limit=NO_LIMIT)
    assert mode == 'exhaustive' and len(states) == 987
    assert wellformed.check(text, states, SIMULATORS['breakthrough']()) \
        == []


@pytest.mark.parametrize('game', ['kriegtictactoe', 'kriegmnk_5_5_4'])
def test_krieg_agrees_on_random_games(game):
    text = _text(game)
    states, _mode = wellformed.walk(text, games=150, seed=3,
                                    max_plies=NO_LIMIT)
    assert len(states) > 500
    assert wellformed.check(text, states, SIMULATORS[game]()) == []


@pytest.mark.parametrize('game,old,new', [
    ('breakthrough', 'beside(2,3)\n', ''),
    ('breakthrough', 'goalrow(white,4)\n', 'goalrow(white,3)\n'),
    ('kriegtictactoe', ' & ~true(tried(P,M,N))', ''),
    ('kriegtictactoe', 'next(tried(P,M,N)) :- true(tried(P,M,N))\n', ''),
    ('kriegmnk_5_5_4', ' & ~true(tried(P,M,N))', ''),
    ('kriegmnk_5_5_4', 'next(cell(M,N,b)) :- true(cell(M,N,b)) & '
     '~attempted(M,N)\n', 'next(cell(M,N,b)) :- true(cell(M,N,b))\n'),
])
def test_simulator_comparison_fails_on_a_mutant(game, old, new):
    text = _text(game)
    assert text.count(old) == 1
    mutant = text.replace(old, new)
    states, _mode = wellformed.walk(mutant, games=60, seed=0,
                                    max_plies=NO_LIMIT)
    assert wellformed.check(mutant, states, SIMULATORS[game]())


# ---- hand-built positions whose answers follow from the rules ------------

def _bt(control, white, black):
    cells = []
    for c in (1, 2, 3):
        for r in (1, 2, 3, 4):
            v = ('white' if (c, r) in white
                 else 'black' if (c, r) in black else 'e')
            cells.append(('cell', str(c), str(r), v))
    return frozenset(cells + [('control', control)])


def test_breakthrough_never_moves_diagonally_onto_an_empty_square():
    sim = SIMULATORS['breakthrough']()
    state = _bt('white', {(2, 2)}, {(1, 4)})
    assert sim.legal(state, 'white') == [('advance', '2', '2', '3')]
    game = wellformed.at(wellformed.open_game(_text('breakthrough')), state)
    assert game.legal_moves('white') == [('advance', '2', '2', '3')]


def test_breakthrough_the_loser_has_goal_value_0():
    """As written (#315), the description stated only the winner's 100,
    and #559 recorded that without changing it. #603 (the #579 fix) adds
    the loser's 0, and the simulator follows."""
    state = _bt('black', {(2, 2)}, {(2, 3)})          # black is stuck
    game = wellformed.at(wellformed.open_game(_text('breakthrough')), state)
    assert game.is_terminal()
    assert wellformed.goal_values(game, 'white') == {100}
    assert wellformed.goal_values(game, 'black') == {0}
    sim = SIMULATORS['breakthrough']()
    assert sim.goals(frozenset(state)) == {'white': {100}, 'black': {0}}


def test_krieg_a_failed_attempt_uses_the_turn_and_is_remembered():
    sim = SIMULATORS['kriegtictactoe']()
    state = sim.next(sim.initial(), {'xplayer': ('mark', '2', '2'),
                                     'oplayer': 'noop'})
    after = sim.next(state, {'oplayer': ('mark', '2', '2'),
                             'xplayer': 'noop'})
    assert ('cell', '2', '2', 'x') in after
    assert ('tried', 'oplayer', '2', '2') in after
    assert ('control', 'xplayer') in after
    game = wellformed.at(wellformed.open_game(_text('kriegtictactoe')),
                         after)
    assert game.legal_moves('xplayer') != []
    # o may not name (2,2) again
    later = sim.next(after, {'xplayer': ('mark', '1', '1'),
                             'oplayer': 'noop'})
    assert ('mark', '2', '2') not in sim.legal(later, 'oplayer')


def test_kriegmnk_four_in_a_line_wins():
    sim = SIMULATORS['kriegmnk_5_5_4']()
    grid = {(m, c): 'b' for m in range(1, 6) for c in range(1, 6)}
    for c in (2, 3, 4, 5):
        grid[(3, c)] = 'o'
    state = frozenset({('cell', str(m), str(c), w)
                       for (m, c), w in grid.items()}
                      | {('control', 'xplayer')})
    assert sim.terminal(state)
    assert sim.goals(state) == {'xplayer': {0}, 'oplayer': {100}}


# ---- the reference sheets, kinds and fixed tables ------------------------

@pytest.mark.parametrize('game', RELATIVES)
def test_sheet_matches_description_and_is_blind(game):
    sheet = annotation.reference(game)
    assert annotation.check_sheet(sheet) == []
    assert 'Claude' in sheet.author and 'NOT a human' in sheet.author
    assert 'blind' in sheet.author
    assert sheet.meta['issue'] == '#559'
    assert sheet.meta['date'] == '2026-12-14'


@pytest.mark.parametrize('game', RELATIVES)
def test_sheet_rules(game):
    membership = annotation.reference(game).membership()
    assert set().union(*membership.values()) - {'setup'} == RULES[game]


def _kinds(game):
    with open(annotation.os.path.join(annotation.REFERENCE_DIR,
                                      'kinds.yaml')) as handle:
        return yaml.safe_load(handle)['game_kinds'][game]


def _verdicts(game):
    with open(annotation.os.path.join(annotation.REFERENCE_DIR,
                                      'fixed_tables.yaml')) as handle:
        return yaml.safe_load(handle)['fixed_tables'][game]


@pytest.mark.parametrize('game', RELATIVES)
def test_language_unassigned_and_every_rule_statement_assigned(game):
    table = _kinds(game)
    language, ambiguous = set(table['language']), set(table['ambiguous'])
    sheet = annotation.reference(game)
    for row, node in zip(sheet.rows, load(catalog.game_path(game))):
        if node.head_kind == 'role' or node.head_predicate in language:
            assert row['rules'] == [], row
        else:
            assert row['rules'], row
            if node.head_predicate in ambiguous:
                assert 'setup' not in row['rules'], row


@pytest.mark.parametrize('game', RELATIVES)
def test_kinds_and_fixed_table_verdicts_agree(game):
    table = _kinds(game)
    verdicts = _verdicts(game)
    assert {k: v['verdict'] for k, v in verdicts.items()} == \
        FIXED_TABLES[game]
    assert set(table['language']) == {
        k for k, v in FIXED_TABLES[game].items() if v == 'language'}
    assert set(table['ambiguous']) == {
        k for k, v in FIXED_TABLES[game].items() if v == 'rule'}


@pytest.mark.parametrize('game', ['kriegtictactoe', 'kriegmnk_5_5_4'])
def test_krieg_sheets_mirror_tictactoe(game):
    """The tic-tac-toe rules keep tic-tac-toe's names and splits; the
    hidden marks add `seeing` (percepts) and `no_retry` (the memory of
    cells found taken)."""
    ttt = set().union(*annotation.reference('tictactoe')
                      .membership().values())
    assert RULES[game] - ttt == {'seeing', 'no_retry'}
    rows = annotation.reference(game).rows
    assert all(r['rules'] == ['seeing'] for r in rows
               if r['statement'].startswith('sees('))
    assert all(r['rules'] == ['no_retry'] for r in rows
               if r['statement'].startswith('next(tried('))


def test_breakthrough_targeted_variants_mirror_breakthrough5():
    ids = [c.id for c in probes.load_variants('breakthrough')[1]]
    assert ids == ['no_capture', 'no_far_row_win']
    assert set(ids) <= {c.id for c in
                        probes.load_variants('breakthrough5')[1]}
