"""Targeted rule changes for the hidden-information games, and for
drop-three (#567), added on 2026-12-14 by the user's decision, AFTER
the V1-V2.2 freezes.

Until then no hidden-information game had targeted variants (Monty Hall
on the development set, the five card and puzzle games on the test set),
and drop-three had none either. That was a precedent, not a limit of the
machinery: Experiment 1 compares legal moves, successors, endings and
payoffs over full states, which a GDL-II or GDL-III game has like any
other. Since #565 percepts are behaviour too (the `sees` atom kind);
these changes were written before it, and none acts only through `sees`.
Percept-only targeted changes are left to a later issue.

What is pinned here, and why:

  - exactly these nine games gained two changes each, every file says it
    was ADDED AFTER THE V1-V2.2 FREEZES and written blind;
  - no edit touches a `sees` statement, so every change is visible in
    the state behaviour, and each has a `changed` probe that a
    behaviour-level check sees;
  - every probe discriminates (`check_references`);
  - every variant is a well-formed game: exhaustively where the variant
    has at most 3,000 reachable states, otherwise 40 seeded random games
    played to their natural end (no ply limit).

Written blind, from the rules alone; no method was run on them.
"""

import pytest

import lgref  # noqa: F401  (puts src/ on the path)
from lgref.bench import catalog, probes, wellformed

#: The games given targeted changes by #567, and their change ids.
ADDED = {
    'dropthree': ['no_diagonal_line', 'no_column_line'],
    'montyhall': ['host_may_open_the_car_door', 'no_switching'],
    'kriegtictactoe': ['no_diagonal_line', 'retry_allowed'],
    'kriegmnk_5_5_4': ['no_diagonal_line', 'retry_allowed'],
    'muddychildren': ['none_may_be_muddy', 'two_rounds'],
    'kuhnpoker': ['no_fold', 'no_betting'],
    'leducholdem': ['no_raise', 'no_pair_rule'],
    'russiancards': ['no_sum_announcement', 'no_hand_announcement'],
    'cherylsbirthday': ['no_albert_first_claim', 'no_bernard_statement'],
}
GAMES = sorted(ADDED)
EXHAUSTIVE_LIMIT = 3000
#: A ply bound no game here comes near; every game ends by its rules.
NO_LIMIT = 10 ** 6


def _text(game):
    with open(catalog.game_path(game)) as handle:
        return handle.read()


def test_the_games_and_their_changes():
    for game, ids in ADDED.items():
        meta, changes = probes.load_variants(game)
        assert [c.id for c in changes] == ids, game
        assert all(c.kind == 'targeted' for c in changes), game
        assert 'ADDED AFTER THE V1-V2.2 FREEZES' in meta['added']
        assert '#567' in meta['added'] and 'blind' in meta['added']
        assert '#567' in meta['author'] and 'blind' in meta['author']


def test_the_test_games_among_them_are_the_hidden_ones():
    test = {g for g in GAMES if catalog.game(g).split == 'test'}
    assert test == {'muddychildren', 'kuhnpoker', 'leducholdem',
                    'russiancards', 'cherylsbirthday'}


@pytest.mark.parametrize('game', GAMES)
def test_no_change_acts_only_through_percepts(game):
    for change in probes.load_variants(game)[1]:
        for edit in change.edits:
            touched = edit.get('remove') or edit.get('replace')
            assert 'sees(' not in touched, (change, edit)
            assert 'sees(' not in edit.get('with', '')
        assert any(p['role'] == 'changed' for p in change.probes)


@pytest.mark.parametrize('game', GAMES)
def test_probes_discriminate(game):
    assert probes.check_references(game) == []


@pytest.mark.parametrize('game', GAMES)
def test_variants_are_well_formed(game):
    base = _text(game)
    for change in probes.load_variants(game)[1]:
        text = probes.variant_text(base, change)
        start = wellformed.open_game(text)
        assert not start.is_terminal(), change
        assert all(start.legal_moves(r) for r in start.roles), change
        states, mode = wellformed.walk(text, exhaustive=True,
                                       limit=EXHAUSTIVE_LIMIT)
        if mode != 'exhaustive':
            states, mode = wellformed.walk(text, games=40, seed=3,
                                           max_plies=NO_LIMIT)
        assert wellformed.check(text, states) == [], change
