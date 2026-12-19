"""#592: GGPGame's host-side repetition history must not grow across
games, MCTS rollouts or state jumps.

- `reset()` starts a new game on the same object;
- MCTS restores the real game's repetition (and play) history after
  searching, so rollouts leave nothing behind and never count as
  repetitions of the real game;
- `wellformed.at` (every walk and successor query) starts no trajectory.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from ggp.game import GGPGame
from ggp.mcts import MCTSPlayer

STEP1 = os.path.join(
    os.path.dirname(__file__), '..', 'docs', 'gdl',
    'step1_kings_queens.gdl')


def _play(game, plies):
    for _ in range(plies):
        if game.is_terminal():
            return
        moves = {r: game.legal_moves(r)[0] for r in game.roles}
        game.step(moves)


def test_step_records_each_position():
    g = GGPGame.from_file(STEP1)
    assert sum(g.repetition_history.values()) == 1
    _play(g, 4)
    assert sum(g.repetition_history.values()) == 5


def test_reset_starts_a_new_game_on_the_same_object():
    g = GGPGame.from_file(STEP1)
    initial = set(g.state)
    fresh = dict(g.repetition_history)
    _play(g, 6)
    assert set(g.state) != initial
    g.reset()
    assert set(g.state) == initial
    assert g.repetition_history == fresh
    assert g.history == ()


def test_many_games_on_one_object_keep_the_history_bounded():
    g = GGPGame.from_file(STEP1)
    for _ in range(5):
        g.reset()
        _play(g, 6)
    assert sum(g.repetition_history.values()) <= 7


def test_mcts_leaves_the_repetition_history_as_it_found_it():
    g = GGPGame.from_file(STEP1)
    _play(g, 2)
    before = dict(g.repetition_history)
    MCTSPlayer('white', n_rollouts=30, rollout_max_steps=20,
               seed=3).choose(g)
    assert g.repetition_history == before


def test_mcts_rollouts_do_not_count_as_repetitions_of_the_real_game():
    # Searching twice from the same position must see the same history:
    # before the fix the first search's imagined positions were counted.
    g = GGPGame.from_file(STEP1)
    p = MCTSPlayer('white', n_rollouts=20, rollout_max_steps=10, seed=5)
    p.choose(g)
    after_one = dict(g.repetition_history)
    p.choose(g)
    assert g.repetition_history == after_one


def test_a_state_jump_starts_no_trajectory():
    from lgref.bench import wellformed
    g = GGPGame.from_file(STEP1)
    start = frozenset(g.state)
    for _ in range(20):
        joint = {r: g.legal_moves(r)[0] for r in g.roles}
        wellformed.successor(g, start, joint)
    # One jump, one step: at most the jumped-to state and its successor.
    assert sum(g.repetition_history.values()) <= 2
