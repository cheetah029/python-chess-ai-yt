"""The Paper A HELD-OUT references (#534; the second batch's, #560):
sheets, kinds and fixed-table verdicts for the twelve held-out games.

Written BLIND, by a fresh Claude agent that had seen no grouping by any
method and no result, from the plain-words rules and the descriptions
(docs/paper-a/reference-coverage.md). Their full-coverage removals are
pinned in test_paper_a_full_references.py. What is pinned here:

  - every held-out game has a sheet that lists exactly its statements,
    says it is Claude's, blind and NOT a human annotation, and records
    its conventions and issue;
  - the conventions hold: the `language` predicates of kinds.yaml are
    unassigned, the `ambiguous` fixed tables (rule content) are
    assigned, role declarations are unassigned, every other statement
    has a rule, and starting placements sit in their rule group;
  - kinds.yaml and fixed_tables.yaml agree: a language predicate's
    verdict is language and an ambiguous one's is rule, and the
    verdicts list exactly the fixed tables pinned below;
  - the annotation packets are still blank (the sheets do not leak into
    them), and the sheets were written for the held-out set only.
"""

import os

import pytest
import yaml

import lgref  # noqa: F401  (puts src/ on the path)
from lgref.bench import annotation, catalog
from lgref.identify.clauses import load

HELDOUT = sorted(catalog.in_split('heldout'))
REFS = annotation.REFERENCE_DIR

#: The fixed tables of each held-out game: predicates free of state at
#: every depth that a legal, goal, terminal or next statement reads,
#: directly or through helpers (the cut's definition in
#: docs/paper-a/fixed-tables.md), listed by hand from the descriptions.
FIXED_TABLES = {
    'lightsout_3x3': {'beside', 'cell'},          # succ: the press limit
                                                  # (removed, #575)
    'goofspiel_3': {'greater', 'opponent', 'plus', 'prize', 'succ'},
    'pentago_lite': {'inquadrant', 'opponent', 'quadrant', 'stone', 'succ',
                     'turns'},
    'battleship_mini': {'cell', 'fits', 'opponent', 'succ'},
    'snakesladders_mini': {'die', 'jumps', 'ladder', 'moves', 'opponent',
                           'plain', 'player', 'plus', 'snake', 'square'},
    'domineering_4x4': {'opponent', 'succ'},
    # second batch (#560)
    'mastermind_mini': {'colour', 'succ'},
    'pig_dice': {'face', 'opponent', 'player', 'plus', 'reaches', 'succ'},
    'liarsdice_mini': {'below', 'face', 'less', 'opponent', 'order',
                       'player', 'quantity'},
    'konane_mini': {'beside', 'index', 'line', 'opening', 'opponent',
                    'succ'},
    'atarigo_3x3': {'index', 'opponent', 'stone', 'succ', 'touches'},
    'property_mini': {'card', 'colour', 'die', 'fare', 'opponent',
                      'partner', 'player', 'plus', 'price', 'rent', 'site',
                      'square', 'station', 'street', 'succ', 'wrap'},
    # batch 3 (#584)
    'go_5x5': {'differs', 'index', 'more', 'opponent', 'point', 'stone',
               'succ', 'touches'},
    'gardner_minichess': {'code', 'count', 'diag', 'differs', 'forward',
                          'index', 'lastrow', 'leap', 'one', 'opponent',
                          'orth', 'promo', 'slides', 'step', 'succ', 'tick',
                          'two'},
    'stratego_mini': {'arrangement', 'beats', 'code', 'home', 'index',
                      'opponent', 'piece', 'soldier', 'step', 'succ'},
    'colonel_blotto_mini': {'more', 'opponent', 'plus', 'succ', 'troops'},
    'dominoes_double3': {'dealto', 'more', 'opponent', 'order', 'player',
                         'plus', 'succ', 'tile'},
    'sealed_bid_auction': {'bidder', 'coin', 'more', 'opponent', 'plus',
                           'succ', 'value'},
    'yahtzee': {'atleast', 'atleast63', 'below', 'bit', 'box', 'dieidx',
                'digit', 'dsum', 'face', 'lowerbox', 'more', 'opponent',
                'player', 'plus', 'same', 'succ', 'tens', 'times',
                'upperbox', 'upperone', 'zero'},
    'monopoly': {'advance', 'bit', 'building_value', 'card', 'collect',
                 'deck_at', 'dice_rent', 'die', 'digit', 'dsum', 'fee',
                 'follows', 'house_price', 'house_refund', 'increment',
                 'kind', 'lot', 'more', 'mortgage_value', 'nearest',
                 'opponent', 'player', 'plus', 'price', 'purchasable',
                 'railroad_rent', 'rent', 'repair', 'repairs', 'step', 'succ',
                 'tax', 'unmortgage_price', 'utility_times'},
}

#: The rules of each sheet (`setup` excluded).
RULES = {
    'lightsout_3x3': {'pressing', 'toggling', 'solving'},
    'goofspiel_3': {'bidding', 'spending', 'scoring', 'rounds', 'payoff'},
    'pentago_lite': {'placing', 'turning', 'turn_order', 'lines', 'ending',
                     'payoff'},
    'battleship_mini': {'ship_placement', 'shooting', 'seeing',
                        'turn_order', 'sinking'},
    'snakesladders_mini': {'rolling', 'moving', 'overshoot', 'ladder',
                           'snake', 'alternation', 'seeing',
                           'winning'},
    'domineering_4x4': {'upright_move', 'across_move', 'alternation',
                        'no_move_loss'},
    # second batch (#560)
    'mastermind_mini': {'code_setting', 'guessing', 'black_pegs',
                        'white_pegs', 'guess_limit', 'breaking', 'seeing'},
    'pig_dice': {'rolling', 'busting', 'accumulating', 'holding',
                 'alternation', 'winning', 'seeing'},
    'liarsdice_mini': {'rolling', 'seeing', 'bidding', 'raising', 'calling',
                       'showdown', 'alternation'},
    'konane_mini': {'opening', 'jumping', 'alternation', 'no_move_loss'},
    'atarigo_3x3': {'placing', 'alternation', 'liberties', 'capture_win',
                    'suicide_loss'},
    'property_mini': {'rolling', 'moving', 'buying', 'rent', 'sets',
                      'stations', 'houses', 'mortgages', 'tax', 'chance',
                      'jail', 'payments', 'bankruptcy', 'turns', 'seeing'},
    # batch 3 (#584)
    'go_5x5': {'placing', 'capturing', 'no_suicide', 'ko', 'passing',
               'alternation', 'repetition', 'scoring', 'ending'},
    'gardner_minichess': {'king', 'queen', 'rook', 'bishop', 'knight',
                          'pawn', 'promotion', 'moving', 'check',
                          'checkmate', 'stalemate', 'repetition',
                          'seventy_five_moves', 'alternation'},
    'stratego_mini': {'arranging', 'moving', 'attacking', 'flag_capture',
                      'no_move_loss', 'alternation', 'seeing',
                      'repetition'},
    'colonel_blotto_mini': {'allocating', 'battlefields', 'round_winning',
                            'rounds', 'winning'},
    'dominoes_double3': {'dealing', 'seeing', 'laying', 'drawing',
                         'passing', 'alternation', 'going_out', 'blocking'},
    'sealed_bid_auction': {'valuing', 'seeing', 'bidding', 'paying',
                           'tie_break', 'items', 'scoring'},
    'yahtzee': {'rolling', 'seeing', 'rerolling', 'scorecard', 'upper_boxes',
                'kinds', 'full_house', 'straights', 'yahtzee_box',
                'chance_box', 'upper_bonus', 'yahtzee_bonus', 'joker',
                'turns', 'ending', 'winning'},
    'monopoly': {'first_player', 'moving', 'go_salary', 'doubles',
                 'speeding', 'buying', 'auction', 'rent', 'monopoly_rent',
                 'railroad_rent', 'utility_rent', 'taxes', 'cards',
                 'card_moves', 'nearest_cards', 'money_cards',
                 'repair_cards', 'jail_card', 'go_to_jail', 'jail',
                 'building', 'selling', 'mortgaging', 'debts', 'bankruptcy',
                 'money', 'turns', 'time_limit', 'seeing'},
}

#: The second batch's sheets were written for #560, on 2026-12-14.
BATCH2 = set(catalog.HELDOUT_BATCH_2)

#: The third batch's sheets were written for #584, on 2026-12-15.
BATCH3 = set(catalog.HELDOUT_BATCH_3)


def _kinds(game):
    with open(os.path.join(REFS, 'kinds.yaml')) as handle:
        return yaml.safe_load(handle)['game_kinds'][game]


def _verdicts(game):
    with open(os.path.join(REFS, 'fixed_tables.yaml')) as handle:
        return yaml.safe_load(handle)['fixed_tables'][game]


def test_the_heldout_set_is_twenty_games():
    assert len(HELDOUT) == 20 == len(RULES) == len(FIXED_TABLES)
    assert set(RULES) == set(HELDOUT)


@pytest.mark.parametrize('game', HELDOUT)
def test_sheet_matches_description_and_is_blind(game):
    sheet = annotation.reference(game)
    assert annotation.check_sheet(sheet) == []
    assert 'Claude' in sheet.author and 'NOT a human' in sheet.author
    assert 'blind' in sheet.author
    assert 'geometry and arithmetic are language' in \
        sheet.meta['conventions']
    if game in BATCH2:
        assert sheet.meta['issue'] == '#560'
        assert sheet.meta['date'] == '2026-12-14'
    elif game in BATCH3:
        assert sheet.meta['issue'] == '#584'
        assert sheet.meta['date'] == '2026-12-15'
    else:
        assert sheet.meta['issue'] == '#534'
        assert sheet.meta['date'] == '2026-12-08'


@pytest.mark.parametrize('game', HELDOUT)
def test_sheet_rules(game):
    membership = annotation.reference(game).membership()
    assert set().union(*membership.values()) - {'setup'} == RULES[game]


@pytest.mark.parametrize('game', HELDOUT)
def test_language_unassigned_and_rule_tables_assigned(game):
    table = _kinds(game)
    language = set(table['language'])
    ambiguous = set(table['ambiguous'])
    assert not language & ambiguous
    sheet = annotation.reference(game)
    nodes = load(catalog.game_path(game))
    assert len(nodes) == len(sheet.rows)
    for row, node in zip(sheet.rows, nodes):
        assert row['index'] == node.index
        if node.head_kind == 'role':
            assert row['rules'] == [], row
        elif node.head_predicate in language:
            assert row['rules'] == [], (game, row['statement'])
        elif node.head_predicate in ambiguous:
            assert row['rules'] and 'setup' not in row['rules'], row
        elif row['statement'] != 'goal(random,0)':
            # every other statement belongs to a rule (or is setup); the
            # one exception is the random role's fixed payoff
            assert row['rules'], (game, row['statement'])


def test_the_only_unassigned_non_language_statement():
    sheet = annotation.reference('snakesladders_mini')
    row = [r for r in sheet.rows if r['statement'] == 'goal(random,0)']
    assert len(row) == 1 and row[0]['rules'] == [] and row[0]['ambiguous']


@pytest.mark.parametrize('game,prefix,group', [
    ('goofspiel_3', 'init(hand(', 'bidding'),
    ('snakesladders_mini', 'init(at(', 'moving'),
])
def test_starting_placement_is_in_its_rule_group(game, prefix, group):
    rows = [r for r in annotation.reference(game).rows
            if r['statement'].startswith(prefix)]
    assert rows
    for row in rows:
        assert row['rules'] == [group], row


@pytest.mark.parametrize('game', HELDOUT)
def test_kinds_and_fixed_table_verdicts_agree(game):
    table = _kinds(game)
    verdicts = _verdicts(game)
    assert set(verdicts) == FIXED_TABLES[game]
    for name, entry in verdicts.items():
        assert entry['verdict'] in ('rule', 'language'), name
        assert entry['why'], name
    for name in table['language']:
        assert verdicts[name]['verdict'] == 'language', name
    for name in table['ambiguous']:
        assert verdicts[name]['verdict'] == 'rule', name
    assert set(table['language']) | set(table['ambiguous']) == \
        FIXED_TABLES[game]


@pytest.mark.parametrize('game', HELDOUT)
def test_fixed_tables_doc_lists_the_game(game):
    path = os.path.join(annotation.REPO, 'docs', 'paper-a',
                        'fixed-tables.md')
    with open(path) as handle:
        text = handle.read()
    section = text.split('## {}\n'.format(game))[1].split('\n## ')[0]
    for name, entry in _verdicts(game).items():
        assert '| `{}` |'.format(name) in section, name
        assert '**{}**'.format(entry['verdict']) in section


@pytest.mark.parametrize('game', HELDOUT)
def test_packets_stay_blank(game):
    path = os.path.join(annotation.PACKET_DIR, game, 'sheet.csv')
    sheet = annotation.read_sheet(path, game)
    assert all(not r['rules'] for r in sheet.rows)
    assert [r['statement'] for r in sheet.rows] == [
        r['statement'] for r in annotation.reference(game).rows]
