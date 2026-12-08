"""The human check of Paper A (the user's redesign of 2026-12-05,
superseding #496's 10-minute design) is fixed before any answer: the
committed items are exactly what the seeded generator writes, and every
flag and answer key is right against the sheets, the groupings and the
variants' own probes."""

import collections
import json
import os

import pytest

from lgref.bench import annotation, human_check, probes

DOC = os.path.join(os.path.dirname(__file__), '..', '..', 'docs',
                   'paper-a', 'human-check', 'items.json')


REPRESENTATIVES = sorted(human_check.REPRESENTATIVES)


@pytest.fixture(scope='module', params=REPRESENTATIVES)
def built(request):
    """Every validity test runs on BOTH representative paths (V2.1, the
    committed one, and V2.2); the module state is left at the default."""
    out = human_check.build(request.param)
    yield out
    human_check.configure()


def _items(built, part, key):
    return built['parts'][part]['items'][key]


def _all(built):
    for part in built['parts'].values():
        for key, rows in part['items'].items():
            for row in rows:
                yield key, row


# ---- fixed and deterministic -------------------------------------------

def test_items_are_the_generator_output(built):
    """The committed file is the V2.2-representative output (V2.2 frozen
    2026-12-07). Fails after any change to V2.2's groups: regenerate
    with the command in
    `built['command']`."""
    if built['representative'] != human_check.DEFAULT_REPRESENTATIVE:
        pytest.skip('only the default representative is committed')
    with open(DOC) as handle:
        committed = json.load(handle)
    assert committed['representative'] == 'lgref_v22'
    assert committed['fingerprint'] == built['fingerprint'], (
        'the representative changed since items.json was generated: run '
        + built['command'])
    assert committed == json.loads(json.dumps(built, sort_keys=True))


def test_seeded_and_deterministic(built):
    rep = built['representative']
    human_check._GAMES.clear()
    assert json.dumps(human_check.build(rep), sort_keys=True) == \
        json.dumps(built, sort_keys=True)


def test_the_representative_is_named(built):
    rep = built['representative']
    label = human_check.REPRESENTATIVES[rep][0]
    assert built['command'].endswith(
        '--representative {} > docs/paper-a/human-check/items.json'
        .format(rep))
    assert set(built['sources']) == set(human_check.METHODS)
    assert rep in built['sources'] and human_check.RANDOM in built['sources']
    assert '`{}`'.format(rep) in built['analysis']['representative']
    assert 'choices for {} '.format(label) in \
        built['analysis']['d_preference']


def test_the_command_line_picks_the_representative(capsys):
    try:
        human_check.main(['--representative', 'lgref_v22'])
        assert json.loads(capsys.readouterr().out)['representative'] == \
            'lgref_v22'
        with pytest.raises(SystemExit):
            human_check.main(['--representative', 'lgref_v9'])
        with pytest.raises(ValueError):
            human_check.configure('lgref_v9')
    finally:
        human_check.configure()


def test_the_rng_is_seeded_per_draw():
    a = human_check._rng('x').random()
    assert a == human_check._rng('x').random()
    assert a != human_check._rng('y').random()


# ---- counts, ids, timing -----------------------------------------------

def test_counts_per_format(built):
    counts = {k: len(r) for p in built['parts'].values()
              for k, r in p['items'].items()}
    assert counts == {'a': 8, 'b': 6, 'c': 4, 'd': 4, 'e': 3, 'f': 2,
                      'g': 3, 'h': 4, 'i': 10}


def test_item_ids_are_unique_and_name_their_part_and_format(built):
    ids = []
    for part, block in built['parts'].items():
        for key, rows in block['items'].items():
            for row in rows:
                assert row['item'].startswith(part + key)
                ids.append(row['item'])
    assert len(ids) == len(set(ids))


def test_timing_is_within_15_to_20_minutes(built):
    t = built['timing']
    assert t['seconds_total'] == sum(t['seconds_per_format'].values()) + \
        t['seconds_reading_rules'] + t['seconds_instructions']
    assert 15 * 60 <= t['seconds_total'] <= 20 * 60
    part1 = sum(t['seconds_per_format'][k] for k in 'abcdef')
    assert 9 * 60 <= part1 <= 11 * 60


# ---- hidden fields -----------------------------------------------------

SHOWN = {'item', 'game', 'statements', 'statement', 'text', 'rule', 'A',
         'B', 'description', 'position', 'question', 'options', 'kind',
         'role', 'move', 'facts'}


def test_every_field_is_shown_or_hidden(built):
    hidden = set(built['hidden_from_annotators'])
    assert not hidden & SHOWN
    for _key, row in _all(built):
        assert set(row) <= SHOWN | hidden, set(row) - SHOWN - hidden


def test_the_answer_keys_and_sources_are_hidden(built):
    for field in ('source', 'sources', 'foil', 'intruder', 'answer_key',
                  'side_order', 'sides'):
        assert field in built['hidden_from_annotators']


def test_no_shown_text_names_a_method(built):
    for key, row in _all(built):
        shown = json.dumps({k: v for k, v in row.items() if k in SHOWN})
        for word in ('lgref', 'V2.2', 'V2.1', 'V1', 'random'):
            assert word not in shown, (row['item'], word)


# ---- part 1 ------------------------------------------------------------

def _texts(game, indices):
    text = dict(annotation.statements(game))
    return [text[i] for i in indices]


def test_part1_groups_are_displayed_by_their_sources(built):
    for key in 'aef':
        for row in _items(built, '1', key):
            g = human_check.game(row['game'])
            group = tuple(s['statement'] for s in row['statements'])
            assert row['source'] in row['sources']
            assert row['sources'] == g.sources(group)
            assert group in g.eligible(row['source'])
            assert [s['text'] for s in row['statements']] == \
                _texts(row['game'], group)


def test_part1_draws_from_every_source(built):
    got = collections.Counter(r['source'] for r in _items(built, '1', 'a'))
    assert got == {m: n for m, n in human_check.COHERENCE}
    assert {r['source'] for r in _items(built, '1', 'b')} == \
        {human_check.REP, human_check.OTHER, human_check.V1}


def test_no_group_is_used_by_two_formats(built):
    seen = []
    for key in 'abcef':
        for row in _items(built, '1', key):
            if 'host_statements' in row:
                group = tuple(sorted(row['host_statements']))
            else:
                group = tuple(s['statement'] for s in row['statements'])
            seen.append((row['game'], group))
    assert len(seen) == len(set(seen))


def test_membership_foils_and_true_members(built):
    rows = _items(built, '1', 'b')
    assert sum(r['foil'] for r in rows) == 2      # just under a third
    for row in rows:
        g = human_check.game(row['game'])
        host = tuple(row['host_statements'])
        shown = [s['statement'] for s in row['statements']]
        assert host in g.groups[row['source']]
        if row['foil']:
            assert row['answer_key'] == 'no'
            assert row['statement'] not in host and shown == list(host)
            # From ANOTHER group of the same method, and of a rule no
            # statement of the host has on the sheet.
            assert any(row['statement'] in other
                       for other in g.groups[row['source']] if other != host)
            assert not g.rules(row['statement']) & set(g.group_rules(host))
        else:
            assert row['answer_key'] == 'yes'
            assert row['statement'] in host
            assert shown == [i for i in host if i != row['statement']]
            assert not row['text'].startswith(('init(', 'role('))
    assert len({(r['game'], r['statement']) for r in rows}) == len(rows)


def test_odd_one_out_intruders(built):
    rows = _items(built, '1', 'c')
    assert sum(r['intruder'] for r in rows) == 3
    assert sum(not r['intruder'] for r in rows) == 1
    for row in rows:
        g = human_check.game(row['game'])
        host = tuple(row['host_statements'])
        shown = [s['statement'] for s in row['statements']]
        letters = [s['letter'] for s in row['statements']]
        assert letters == list('ABCDEFG'[:len(shown)])
        assert host in g.groups[row['source']]
        if row['intruder']:
            assert sorted(shown) == sorted(host + (row['intruder_statement'],))
            assert row['answer_key'] == \
                letters[shown.index(row['intruder_statement'])]
            assert g.pure(host)
            assert not g.rules(row['intruder_statement']) & \
                set(g.group_rules(host))
        else:
            assert row['answer_key'] == 'none'
            assert sorted(shown) == list(host)
            assert row['source'] == human_check.REP


def test_preference_sides_are_balanced(built):
    rows = _items(built, '1', 'd')
    rep = human_check.REP
    assert collections.Counter(r['side_order'] for r in rows) == \
        {'representative_first': 2, 'representative_second': 2}
    for other in (human_check.V1, human_check.OTHER):
        mine = [r for r in rows if other in r['sides'].values()]
        assert sorted(r['side_order'] for r in mine) == \
            ['representative_first', 'representative_second']
    for row in rows:
        side = 'A' if row['side_order'] == 'representative_first' \
            else 'B'
        assert row['sides'][side] == rep
        g = human_check.game(row['game'])
        for letter in 'AB':
            want = human_check._side(g, row['sides'][letter], row['rule'])
            assert [[s['statement'] for s in grp] for grp in row[letter]] \
                == [list(grp) for grp in want]
        assert row['A'] != row['B']


def _co(side):
    out = {}
    for group in side:
        for s in group:
            out[s] = out.get(s, set()) | (set(group) - {s})
    return out


def test_every_preference_pair_differs_enough(built):
    """By partition: of the statements shown, at least max(3, 20% of the
    smaller grouping) have co-members that differ (the coordinator's
    rule for #508), recomputed here independently of the generator."""
    for row in _items(built, '1', 'd'):
        sides = [[[s['statement'] for s in grp] for grp in row[k]]
                 for k in 'AB']
        a, b = _co(sides[0]), _co(sides[1])
        got = sum(1 for s in set(a) | set(b) if a.get(s) != b.get(s))
        assert got >= 3, row['item']
        assert got >= 0.2 * min(len(a), len(b)), row['item']
        assert (got, max(3, 0.2 * min(len(a), len(b)))) == \
            human_check.preference_difference(*sides)


def test_the_difference_rule_by_hand():
    pd, ok = human_check.preference_difference, human_check.differs_enough
    # A pure re-grouping of the same statements now counts: Nim's
    # taking, V2.2 [2,6] [3,7] against V2.1 [2,3,6,7].
    assert pd([(2, 6), (3, 7)], [(2, 3, 6, 7)]) == (4, 3)
    assert ok([(2, 6), (3, 7)], [(2, 3, 6, 7)])
    # Near-identical: one statement split off a pair changes only two
    # co-member sets.
    assert pd([(1, 2), (3, 4), (5, 6)], [(1, 2), (3,), (4,), (5, 6)]) \
        == (2, 3)
    assert not ok([(1, 2), (3, 4), (5, 6)], [(1, 2), (3,), (4,), (5, 6)])
    # Identical groupings, in any order, differ in nothing.
    assert pd([(1, 2), (3, 4)], [(3, 4), (1, 2)])[0] == 0
    # A statement on one side only counts, and so do its group-mates.
    assert pd([(1, 2)], [(1, 2, 3)]) == (3, 3)
    # The 20% bound: 16 vs 17 shared statements in one group each;
    # 17 differ (16 lose a co-member, 1 is new) against 3.2 needed.
    assert pd([tuple(range(16))], [tuple(range(17))]) == (17, 3.2)
    # Twenty statements, two groups each of ten, swapping one statement
    # each way: 20 differ.
    left = [tuple(range(10)), tuple(range(10, 20))]
    right = [tuple(range(9)) + (10,), (9,) + tuple(range(11, 20))]
    assert pd(left, right) == (20, 4.0)
    # Overlapping groups (V1): co-members are the union over groups.
    assert pd([(1, 2), (1, 3)], [(1, 2, 3)]) == (2, 3)


def test_the_random_control_is_the_representatives_null(built):
    assert human_check.RANDOM == {
        'lgref_v21_ra': 'random_matched_v21_ra',
        'lgref_v22': 'random_matched_v22'}[built['representative']]
    assert human_check.OTHER == {
        'lgref_v21_ra': 'lgref_v2',
        'lgref_v22': 'lgref_v21_ra'}[built['representative']]
    rows = [r for r in _items(built, '1', 'a')
            if r['source'] == human_check.RANDOM]
    assert len(rows) == 2


def test_split_key_is_the_sheet(built):
    for row in _items(built, '1', 'e'):
        assert len(row['statements']) >= human_check.SPLIT_MIN
        assert row['sheet_says_split'] == (len(row['sheet_rules']) > 1)


def test_part1_skips_setup_and_language_groups(built):
    for key in 'aef':
        for row in _items(built, '1', key):
            g = human_check.game(row['game'])
            group = tuple(s['statement'] for s in row['statements'])
            assert group != g.setup[row['source']]
            assert row['sheet_rules']


# ---- part 2 ------------------------------------------------------------

def _change(game, change_id):
    _meta, changes = probes.load_full_variants(game)
    return [c for c in changes if c.id == change_id][0]


def test_description_items_and_their_foil(built):
    rows = _items(built, '2', 'g')
    assert sum(r['foil'] for r in rows) == 1
    for row in rows:
        about = _change(row['game'], row['change'])
        shown = _change(row['game'], row['shown_change'])
        assert about.kind == shown.kind == 'coverage'
        assert about.rule == row['rule']
        assert row['description'] == ' '.join(shown.summary.split())
        if row['foil']:
            assert shown.rule != about.rule and row['answer_key'] == 'no'
        else:
            assert shown.id == about.id and row['answer_key'] == 'yes'


def test_probe_items_mix_the_kinds(built):
    rows = _items(built, '2', 'h')
    assert sorted(r['kind'] for r in rows) == \
        ['ending', 'legality', 'legality', 'payoff']
    assert sorted(r['answer_key'] for r in rows
                  if r['kind'] == 'legality') == ['Illegal', 'Legal']
    for row in rows:
        assert row['answer_key'] in row['options']
        assert row['options'][-1] == 'Not sure'
        assert len({r['change'] for r in rows}) == len(rows)


def test_every_probe_answer_matches_its_variant(built):
    """The engine, in the variant, gives the key; and the probe the item
    came from holds in its own variant."""
    from lgref.bench.catalog import game_path
    for row in _items(built, '2', 'h'):
        change = _change(row['game'], row['change'])
        with open(game_path(row['game'])) as handle:
            text = probes.variant_text(handle.read(), change)
        assert probes.run_probes(text, change)[row['probe']][0]
        probe = [p for p in change.probes if p['id'] == row['probe']][0]
        assert not probe.get('play')
        game = probes._open(text)
        game.state = probes._state(probe['state'])
        if row['kind'] == 'ending':
            assert row['answer_key'] == (
                'Game ends' if game.is_terminal() else 'Game continues')
            assert any('terminal' in e for e in probe['expect'])
        elif row['kind'] == 'legality':
            legal = probes._term(row['move']) in game.legal_moves(row['role'])
            assert row['answer_key'] == ('Legal' if legal else 'Illegal')
        else:
            assert game.is_terminal()
            assert row['answer_key'] == human_check._winner(game)
            goals = [e['goal'] for e in probe['expect'] if 'goal' in e]
            role, value = goals[0].split()
            if int(value) == 100:
                assert row['answer_key'] == '{} wins'.format(
                    human_check.ROLE_WORDS[role])


def test_hand_built_positions():
    """Known answers, by hand: tic-tac-toe without marking, x can only
    pass; Nim without the ending, an empty pile goes on; Chomp's board
    puts row 1 at the bottom."""
    q = {'game': 'tictactoe', 'rule': 'marking', 'kind': 'legality',
         'role': 'xplayer', 'move': 'mark(1,2)',
         'facts': ['control(xplayer)', 'cell(1,2,b)']}
    shown = human_check._render(q)
    assert 'x marks the cell in row 1, column 2.' in shown['question']
    assert shown['position'].endswith('x to move.')
    tictactoe = _change('tictactoe', 'full_no_marking')
    from lgref.bench.catalog import game_path
    with open(game_path('tictactoe')) as handle:
        game = probes._open(probes.variant_text(handle.read(), tictactoe))
    game.state = probes._state(
        'control(xplayer) cell(1,1,b) cell(1,2,b) cell(1,3,b) cell(2,1,b) '
        'cell(2,2,b) cell(2,3,b) cell(3,1,b) cell(3,2,b) cell(3,3,b)')
    assert human_check._legal(game, 'xplayer', 'noop') == 'Legal'
    assert human_check._legal(game, 'xplayer',
                              probes._term('mark(1,1)')) == 'Illegal'
    nim = _change('nim', 'full_no_ending')
    with open(game_path('nim')) as handle:
        game = probes._open(probes.variant_text(handle.read(), nim))
    game.state = probes._state('pile(0) control(second)')
    assert not game.is_terminal()
    board = human_check._board_chomp(['square(1,1)', 'square(3,1)'])
    assert board.splitlines()[2] == 'row 1    P . #'
    assert board.splitlines()[0] == 'row 3    . . .'


def test_winner_hand_built():
    class Fake(object):
        roles = ['first', 'second']

        def __init__(self, values):
            self.values = values

    import lgref.bench.wellformed as wf
    real = wf.goal_values
    try:
        wf.goal_values = lambda game, role: set(game.values[role])
        assert human_check._winner(Fake({'first': [100], 'second': [0]})) \
            == 'first wins'
        assert human_check._winner(Fake({'first': [50], 'second': [50]})) \
            == 'Draw'
        assert human_check._winner(Fake({'first': [], 'second': [100]})) \
            == 'second wins'
        assert human_check._winner(Fake({'first': [], 'second': []})) \
            is None
        assert human_check._winner(Fake({'first': [0, 100],
                                         'second': [0]})) is None
    finally:
        wf.goal_values = real


# ---- part 3 ------------------------------------------------------------

def test_sheet_items_seven_true_and_three_foils(built):
    rows = _items(built, '3', 'i')
    assert sum(not r['foil'] for r in rows) == 7
    assert sum(r['foil'] for r in rows) == 3
    for row in rows:
        member = annotation.reference(row['game']).membership()
        assert (row['rule'] in member[row['statement']]) == (not row['foil'])
        assert row['answer_key'] == ('no' if row['foil'] else 'yes')
        assert row['rule'] not in human_check.EXCLUDED
        assert not row['text'].startswith('init(')
        assert member[row['statement']] - human_check.EXCLUDED
    assert len({(r['game'], r['statement']) for r in rows}) == len(rows)


# ---- the declared analysis ---------------------------------------------

def test_the_analysis_is_declared_for_every_format(built):
    analysis = built['analysis']
    for key in ('a_coherence', 'b_membership', 'c_odd_one_out',
                'd_preference', 'e_split', 'f_naming', 'g_description',
                'h_probe', 'i_sheet', 'attention', 'agreement', 'comments',
                'can_claim', 'cannot_claim'):
        assert analysis[key]
    assert any('whole reference sheets' in c
               for c in analysis['cannot_claim'])


def test_the_departure_supersedes_the_ten_minute_entry():
    path = os.path.join(os.path.dirname(DOC), '..', 'protocol.md')
    with open(path) as handle:
        text = handle.read()
    assert 'supersedes' in text and '#507' in text


def test_foils_are_just_under_a_third_of_the_total(built):
    """The user's rule: deliberately wrong answers are slightly less than
    a third of the TOTAL of the membership and description sets (6 of 19);
    each set has some, and none has more than a third."""
    foils = total = 0
    for part, key in (('1', 'b'), ('3', 'i'), ('2', 'g')):
        rows = _items(built, part, key)
        got = sum(r['foil'] for r in rows)
        assert 0 < got and got / float(len(rows)) <= 1 / 3.0 + 1e-9, key
        foils += got
        total += len(rows)
    assert foils / float(total) < 1 / 3.0, (foils, total)
    assert '{} of {}'.format(foils, total) in built['analysis']['attention']


def test_harder_pairs_are_noted(built):
    """A preference pair whose sides show nearly the same statements is
    named in the declared analysis as an expected harder item."""
    note = built['analysis']['d_preference']
    rows = _items(built, '1', 'd')
    harder = human_check.harder_pairs(rows)
    for item, _diff in harder:
        assert '({} in this draw) is an expected harder item'.format(
            item['item']) in note
    assert note.count('expected harder item') == len(harder)
    if built['representative'] == 'lgref_v21_ra':
        # the committed draw: tic-tac-toe ending (14, 15) and hex placing
        assert sorted((i['game'], d) for i, d in harder) == [
            ('hex_3x3', [17, 18]), ('tictactoe', [14, 15])]


def test_harder_pairs_by_hand():
    def item(a, b):
        return {'item': '1d09', 'game': 'g', 'rule': 'r',
                'A': [[{'statement': s} for s in grp] for grp in a],
                'B': [[{'statement': s} for s in grp] for grp in b]}
    # Two statements on one side only: harder.
    near = item([(1, 2, 3)], [(1, 2, 3, 4, 5)])
    assert human_check.harder_pairs([near]) == [(near, [4, 5])]
    # A pure re-grouping, or three statements on one side only: not.
    assert human_check.harder_pairs([item([(1,), (2,), (3,)],
                                          [(1, 2, 3)])]) == []
    assert human_check.harder_pairs([item([(1,)], [(1, 2, 3, 4)])]) == []
