"""Two TEST games ADDED AFTER THE V1-V2.2 FREEZES (batch 3, #588,
2026-12-15), by the family rule: English draughts on 8x8
(checkers_4x4's family) and a small hold'em (Leduc's family).

Each agrees with its plain-Python simulator, the comparison fails on
mutants, hand-built positions give the answers the rules in plain words
give, every game ends by its own rules, and the references (sheets,
kinds, fixed tables) follow the families' conventions. Records made
before these games joined the test set are pinned to
`catalog.TEST_BEFORE_588`.

Lengths over 1,000 simulator games to their natural end (median / p95 /
longest plies): draughts 62 / 139 / 211 (39 repetition draws), hold'em
7 / 12 / 15 (744 folds, 256 showdowns).

Both implementations of each game were written by Claude, so agreement
rules out encoding slips, not a shared misreading of the rules. No
grouping method is run here.
"""

import os
import random

import pytest
import yaml

import lgref  # noqa: F401  (puts src/ on the path)
from lgref.bench import annotation, catalog, probes, wellformed
from lgref.bench.simulators import SIMULATORS
from lgref.identify.clauses import load

BATCH = ('checkers_8x8', 'holdem_mini')
STATEMENTS = {'checkers_8x8': 142, 'holdem_mini': 195}
GAMES = {'checkers_8x8': 40, 'holdem_mini': 150}
NO_LIMIT = 10 ** 6
RULES = {
    'checkers_8x8': {'alternation', 'forced_capture', 'jumping', 'king',
                     'man_movement', 'multiple_jumps', 'no_move_loss',
                     'repetition', 'stepping'},
    'holdem_mini': {'alternation', 'betting', 'dealing', 'folding',
                    'raising', 'revealing', 'round_end', 'seeing',
                    'showdown', 'stakes'},
}
L, R = 'language', 'rule'
FIXED_TABLES = {
    'checkers_8x8': {'code': L, 'farrow': R, 'forward': L, 'heading': R,
                     'index': L, 'near': L, 'opponent': L, 'straddle': L},
    'holdem_mini': {'atmost3': L, 'card': L, 'higher': R, 'nextround': L,
                    'opponent': L, 'payoff': R, 'player': L, 'plus': L,
                    'rank': L, 'size': R, 'succ': L, 'times': L},
}


def _text(game):
    with open(catalog.game_path(game)) as handle:
        return handle.read()


def _gdl_at(game, facts):
    return wellformed.at(wellformed.open_game(_text(game)),
                         frozenset(probes._state(facts)))


def test_the_two_are_post_freeze_test_games():
    assert catalog.TEST_BATCH3 == BATCH
    for game in BATCH:
        assert catalog.game(game).split == 'test'
        assert game not in catalog.TEST_BEFORE_588
    assert set(catalog.in_split('test')) == (set(catalog.TEST_BEFORE_588)
                                             | set(BATCH))
    assert catalog.frozen_split('test') == list(catalog.TEST_BEFORE_588)
    assert catalog.game('checkers_8x8').family == \
        catalog.game('checkers_4x4').family
    assert catalog.game('holdem_mini').family == \
        catalog.game('leducholdem').family


@pytest.mark.parametrize('game', BATCH)
def test_infix_loads_and_starts_open(game):
    text = _text(game)
    assert '(<=' not in text and '#588' in text
    assert 'ADDED TO THE TEST SET AFTER THE V1-V2.2 FREEZES' in \
        ' '.join(line.lstrip('% ') for line in text.splitlines())
    assert len(load(catalog.game_path(game))) == STATEMENTS[game]
    start = wellformed.open_game(text)
    assert not start.is_terminal()


@pytest.mark.parametrize('game', BATCH)
def test_agrees_with_simulator_on_random_games(game):
    text = _text(game)
    states, _mode = wellformed.walk(text, games=GAMES[game], seed=3,
                                    max_plies=NO_LIMIT)
    assert len(states) > 800
    assert wellformed.check(text, states, SIMULATORS[game]()) == []


@pytest.mark.parametrize('game,old,new', [
    ('checkers_8x8', 'next(chain(X,Y)) :- again(P,X,Y)\n', ''),
    ('checkers_8x8', ' & step(P,X,Y,X2,Y2) & ~canjump(P)',
     ' & step(P,X,Y,X2,Y2)'),
    ('holdem_mini', 'size(2,4)', 'size(2,2)'),
    ('holdem_mini', 'beats(P) :- opponent(P,Q) & paired(P,R) & '
     'paired(Q,S) & higher(R,S)\n', ''),
])
def test_simulator_comparison_fails_on_a_mutant(game, old, new):
    text = _text(game)
    assert text.count(old) == 1
    mutant = text.replace(old, new)
    states, _mode = wellformed.walk(mutant, games=GAMES[game], seed=0,
                                    max_plies=NO_LIMIT)
    assert wellformed.check(mutant, states, SIMULATORS[game]())


def _play(game, n):
    sim = SIMULATORS[game]()
    out = []
    for i in range(n):
        rng = random.Random(9000 + i)
        state, plies = sim.initial(), 0
        while not sim.terminal(state):
            state = sim.next(state, {r: rng.choice(sim.legal(state, r))
                                     for r in sim.roles})
            plies += 1
        out.append((plies, state))
    return out


def test_every_game_ends_and_tables_are_never_topped():
    """Draughts: finitely many positions between irreversible moves and
    the threefold rule, so every play ends. Hold'em: three rounds of at
    most four bets each; the stake stays at most 31 (the table goes to
    82, and goals at most 81)."""
    assert max(p for p, _s in _play('checkers_8x8', 100)) < 2000
    sim = SIMULATORS['holdem_mini']()
    for plies, state in _play('holdem_mini', 300):
        assert plies <= 20
        assert sim._read(state)['stake'] <= 31


def _board(pieces, control='black', extra=''):
    facts = ['at({},{},{},{})'.format(p, k, x, y)
             for (x, y), (p, k) in pieces.items()]
    return ' '.join(facts + ['control({})'.format(control)] + extra.split())


def test_draughts_multiple_jumps_and_crowning():
    pieces = {(2, 1): ('black', 'man'), (3, 2): ('white', 'man'),
              (5, 4): ('white', 'man'), (8, 8): ('white', 'man')}
    game = _gdl_at('checkers_8x8', _board(pieces))
    assert game.legal_moves('black') == [('jump', '2', '1', '4', '3')]
    after = wellformed.successor(game, game.state, {
        'black': ('jump', '2', '1', '4', '3'), 'white': 'noop'})
    assert ('chain', '4', '3') in after and ('control', 'black') in after
    wellformed.at(game, after)
    assert game.legal_moves('black') == [('jump', '4', '3', '6', '5')]
    # a man crowned by a jump stops there even if it could jump on
    pieces = {(3, 6): ('black', 'man'), (4, 7): ('white', 'man'),
              (4, 8): ('white', 'man'), (1, 1): ('white', 'man')}
    game = _gdl_at('checkers_8x8', _board(pieces))
    after = wellformed.successor(game, game.state, {
        'black': ('jump', '3', '6', '5', '8'), 'white': 'noop'})
    assert ('at', 'black', 'king', '5', '8') in after
    assert ('control', 'white') in after


def test_draughts_third_repetition_draws():
    """Two kings step back and forth: the position recurs a third time
    after eight plies, and the game is drawn."""
    pieces = {(1, 2): ('black', 'king'), (8, 7): ('white', 'king')}
    game = _gdl_at('checkers_8x8', _board(pieces))
    state = frozenset(game.state)
    cycle = [('black', ('step', '1', '2', '2', '3')),
             ('white', ('step', '8', '7', '7', '6')),
             ('black', ('step', '2', '3', '1', '2')),
             ('white', ('step', '7', '6', '8', '7'))]
    for ply in range(8):
        wellformed.at(game, state)
        assert not game.is_terminal(), ply
        mover, move = cycle[ply % 4]
        other = 'white' if mover == 'black' else 'black'
        state = wellformed.successor(game, state, {mover: move,
                                                   other: 'noop'})
    wellformed.at(game, state)
    assert game.is_terminal()
    assert wellformed.goal_values(game, 'black') == {50}


def test_holdem_raises_and_showdown():
    facing = ('round(1) control(player2) bets(3) bet_by(player1) stake(1) '
              'holds(player1,c4a) holds(player2,c3a)')
    game = _gdl_at('holdem_mini', facing)
    assert sorted(game.legal_moves('player2')) == ['call', 'fold']
    show = ('showdown(9) round(3) board(c3b) board(c1a) holds(player1,c4a) '
            'holds(player2,c3a)')
    game = _gdl_at('holdem_mini', show)
    assert game.is_terminal()
    assert wellformed.goal_values(game, 'player2') == {59}   # the pair
    assert wellformed.goal_values(game, 'player1') == {41}


# ---- the reference sheets, kinds and fixed tables ------------------------

@pytest.mark.parametrize('game', BATCH)
def test_sheet_matches_description_and_is_blind(game):
    sheet = annotation.reference(game)
    assert annotation.check_sheet(sheet) == []
    assert 'Claude' in sheet.author and 'blind' in sheet.author
    assert sheet.meta['issue'] == '#588'


@pytest.mark.parametrize('game', BATCH)
def test_sheet_rules(game):
    membership = annotation.reference(game).membership()
    assert set().union(*membership.values()) - {'setup'} == RULES[game]


def _table(name):
    with open(os.path.join(annotation.REFERENCE_DIR, name)) as handle:
        return yaml.safe_load(handle)


@pytest.mark.parametrize('game', BATCH)
def test_kinds_and_fixed_table_verdicts_agree(game):
    table = _table('kinds.yaml')['game_kinds'][game]
    verdicts = _table('fixed_tables.yaml')['fixed_tables'][game]
    assert {k: v['verdict'] for k, v in verdicts.items()} == \
        FIXED_TABLES[game]
    assert {k for k, v in FIXED_TABLES[game].items() if v == L} <= \
        set(table['language'])
    assert set(table['ambiguous']) == {
        k for k, v in FIXED_TABLES[game].items() if v == R}


@pytest.mark.parametrize('game', BATCH)
def test_language_unassigned_and_every_rule_statement_assigned(game):
    language = set(_table('kinds.yaml')['game_kinds'][game]['language'])
    for row, node in zip(annotation.reference(game).rows,
                         load(catalog.game_path(game))):
        if node.head_kind == 'role' or node.head_predicate in language:
            assert row['rules'] == [], row
        elif row['statement'] == 'goal(random,0)':
            assert row['rules'] == [], row
        else:
            assert row['rules'], row


@pytest.mark.parametrize('rule', ['stepping', 'man_movement'])
def test_draughts_not_covered_whole_removals_start_terminal(rule):
    meta, _c = probes.load_full_variants('checkers_8x8')
    assert rule in meta['not_covered']
    text = _text('checkers_8x8')
    if rule == 'stepping':
        edits = [{'remove': 'legal(P,step(X,Y,X2,Y2)) :- true(control(P)) '
                  '& ~chained & step(P,X,Y,X2,Y2) & ~canjump(P)\n'},
                 {'remove': 'mobile(P) :- ~chained & step(P,X,Y,X2,Y2)\n'}]
    else:
        edits = [{'remove': line + '\n'} for line in text.splitlines()
                 if line.startswith('init(at(')]
        edits.append({'remove': 'heading(P,man,Y,Y2) :- '
                                'forward(P,Y,Y2)\n'})
    start = wellformed.open_game(probes.apply_edits(text, edits))
    assert start.is_terminal()


@pytest.mark.parametrize('game', BATCH)
def test_plain_words_rules_and_packet(game):
    words = annotation.RULES[game]
    packet = os.path.join(annotation.PACKET_DIR, game)
    with open(os.path.join(packet, 'statements.md')) as handle:
        assert words in handle.read()
