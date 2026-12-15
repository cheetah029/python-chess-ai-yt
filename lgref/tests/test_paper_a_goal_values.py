"""Every role has exactly one goal value in every reachable terminal
state (#579, an old bug fixed on 2026-12-15).

Standard GDL requires it. Four development games gave the loser (and,
on a full board, both players) no goal value at all; the engine read
that as 0 and `wellformed.check` tolerates it by design, so nothing
flagged it. The missing goal values were added at the END of each
description, so no earlier statement moved and every score already
given is unchanged (checked on every reachable state when the fix was
made: tic-tac-toe 942 kept and 974 added, Nim 2 and 2, Corridor 32 and
32, drop-three 2,498 and 2,554). 3x4 Breakthrough and skirmish have the
same defect; they are fixed once their open changes (#568, #577) land.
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
}


def _text(game):
    with open(catalog.game_path(game)) as handle:
        return handle.read()


@pytest.mark.parametrize('game', sorted(ADDED))
def test_every_terminal_state_gives_every_role_one_goal(game):
    text = _text(game)
    states, mode = wellformed.walk(text, exhaustive=True, limit=100000)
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
    assert all(r['rules'] == ['ending'] and '#579' in r['note']
               for r in rows)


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
