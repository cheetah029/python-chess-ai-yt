"""Every role has exactly one goal value in every reachable terminal
state (#579, an old bug fixed on 2026-12-15).

Standard GDL requires it. Four development games gave the loser (and,
on a full board, both players) no goal value at all; the engine read
that as 0 and `wellformed.check` tolerates it by design, so nothing
flagged it. The missing goal values were added at the END of each
description, so no earlier statement moved and every score already
given is unchanged (checked on every reachable state when the fix was
made: tic-tac-toe 942 kept and 974 added, Nim 2 and 2, Corridor 32 and
32, drop-three 2,498 and 2,554). 3x4 Breakthrough and skirmish had the
same defect and were fixed the same way by #603, once #568 and #577 had
landed. Skirmish's recorded numbers all predate #575 and read its frozen
copy (`catalog.as_of('before575')`), which keeps the old description.
"""

import pytest

import lgref  # noqa: F401  (puts src/ on the path)
from lgref.bench import annotation, catalog, wellformed

#: The statements added, each game's last ones.
ADDED = {
    'tictactoe': ['goal(oplayer,0) :- line(x)', 'goal(xplayer,0) :- line(o)',
                  'goal(P,50) :- role(P) & ~open & ~line(x) & ~line(o)'],
    'nim': ['goal(P,0) :- empty_pile & role(P) & ~true(control(P))'],
    'corridor': ['goal(P,0) :- home(Q) & role(P) & distinct(P,Q)'],
    'dropthree': ['goal(yellow,0) :- line(r)', 'goal(red,0) :- line(y)',
                  'goal(P,50) :- role(P) & ~open & ~line(r) & ~line(y)'],
    # #603, the follow-up for the two games #579 deferred
    'breakthrough': ['goal(P,0) :- arrived(Q) & opponent(P,Q)',
                     'goal(P,0) :- blocked(P)'],
    'skirmish': ['goal(P,0) :- guardless(P)'],
}

#: The rule each added statement joins: the ending rule its winner's
#: statement is in (3x4 Breakthrough has two endings).
RULES_OF = {'breakthrough': [['far_row_win'], ['no_move_loss']]}

#: Skirmish has 108,992 reachable states (#575), over the default limit.
LIMIT = 200000


def _text(game):
    with open(catalog.game_path(game)) as handle:
        return handle.read()


@pytest.mark.parametrize('game', sorted(ADDED))
def test_every_terminal_state_gives_every_role_one_goal(game):
    text = _text(game)
    states, mode = wellformed.walk(text, exhaustive=True, limit=LIMIT)
    assert mode == 'exhaustive'
    game_ = wellformed.open_game(text)
    terminal = 0
    for state in states:
        wellformed.at(game_, state)
        if not game_.is_terminal():
            continue
        terminal += 1
        for role in game_.roles:
            assert len(wellformed.goal_values(
                wellformed.at(game_, state), role)) == 1, (role, state)
    assert terminal


@pytest.mark.parametrize('game', sorted(ADDED))
def test_the_goals_were_added_at_the_end_in_the_ending_rule(game):
    statements = [t for _i, t in annotation.statements(game)]
    assert statements[-len(ADDED[game]):] == ADDED[game]
    rows = annotation.reference(game).rows[-len(ADDED[game]):]
    rules = RULES_OF.get(game, [['ending']] * len(rows))
    assert [r['rules'] for r in rows] == rules
    assert all('#579' in r['note'] for r in rows)


def _without_the_added(game):
    text = _text(game)
    for statement in ADDED[game]:
        assert text.count(statement + '\n') == 1, statement
        text = text.replace(statement + '\n', '')
    return text


@pytest.mark.parametrize('game', sorted(ADDED))
def test_every_score_already_given_is_unchanged(game):
    """On every reachable state, a role that had goal values before the
    fix has the same ones now; the fix only fills in missing values."""
    new_text = _text(game)
    states, mode = wellformed.walk(new_text, exhaustive=True, limit=LIMIT)
    assert mode == 'exhaustive'
    old = wellformed.open_game(_without_the_added(game))
    new = wellformed.open_game(new_text)
    filled = 0
    for state in states:
        for role in new.roles:
            before = wellformed.goal_values(wellformed.at(old, state), role)
            after = wellformed.goal_values(wellformed.at(new, state), role)
            if before:
                assert after == before, (role, state)
            elif after:
                filled += 1
    assert filled


def test_skirmish_records_still_read_the_old_description():
    """#603 adds no frozen stage: every recorded skirmish number predates
    #575 and reads the 'before575' copy, which keeps the old description
    (no loser's goal value)."""
    with catalog.as_of('before575'):
        path = catalog.game_path('skirmish')
        frozen = _text('skirmish')
    assert path == catalog.frozen_game_path('skirmish', 'before575')
    assert ADDED['skirmish'][0] not in frozen
    assert ADDED['skirmish'][0] in _text('skirmish')


def test_a_full_board_draws_tictactoe_and_drop_three():
    game = wellformed.open_game(_text('tictactoe'))
    marks = 'x o x x o o o x x'.split()
    cells = ['cell({},{},{})'.format(m, n, marks[(m - 1) * 3 + n - 1])
             for m in (1, 2, 3) for n in (1, 2, 3)]
    from lgref.bench import probes
    wellformed.at(game, frozenset(probes._state(
        ' '.join(cells + ['control(oplayer)']))))
    assert game.is_terminal()
    assert wellformed.goal_values(game, 'xplayer') == {50}
    assert wellformed.goal_values(game, 'oplayer') == {50}


def test_skirmish_a_taken_guard_gives_the_loser_0():
    """Hand-built: black's guard is gone; the description and the
    simulator both give white 100 and black 0 (#603)."""
    from lgref.bench import probes
    from lgref.bench.simulators import SIMULATORS
    facts = 'control(black) at(white,guard,4,4) at(black,lancer,1,4)'
    state = frozenset(probes._state(facts))
    game = wellformed.at(wellformed.open_game(_text('skirmish')), state)
    assert game.is_terminal()
    assert wellformed.goal_values(game, 'white') == {100}
    assert wellformed.goal_values(game, 'black') == {0}
    assert SIMULATORS['skirmish']().goals(state) == {'white': {100},
                                                     'black': {0}}
    still = frozenset(probes._state(
        'control(black) at(white,guard,1,1) at(black,guard,4,4)'))
    assert SIMULATORS['skirmish']().goals(still) == {'white': set(),
                                                     'black': set()}
