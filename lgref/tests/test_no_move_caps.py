"""NO MOVE CAPS on the training path (user rule, 2026-12-05; #484).

> Never truncate a game unless the user says so. The only reason to pause
> or stop one without asking is preventing memory overload.

A capped game is not learned from at all, and under the old cap of 250
frame_w71 threw away 206 of its 360 training games -- games that end on
their own under the rules (the repetition rule and the decisive endings).
These tests build long games and show that the Royal Chess training path
ends them only by the rules.
"""

import importlib.util
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [ROOT, os.path.join(ROOT, 'src')]

from lgref.experiments import bootstrap  # noqa: E402

#: Longer than every cap the trainer has used (250, 400, 1000, 1500) and
#: than any Royal Chess game run so far (about 2,000 turns).
LONG = 5000


class _Long(object):
    """A game whose RULES end it at ply `LONG` with a win for `a`; it has
    no cap of its own, so only a caller's cap could end it sooner."""

    def __init__(self, variant='full', max_turns=None):
        self.current_player, self.winner, self.plies = 'a', None, 0
        self.max_turns = max_turns

    def get_all_legal_turns(self):
        return [] if self.is_game_over() else ['step']

    def execute_turn(self, turn):
        self.plies += 1
        if self.plies >= LONG:
            self.winner = 'a'
        self.current_player = 'b' if self.current_player == 'a' else 'a'

    def is_game_over(self):
        return self.winner is not None


def _clock(engine):
    return {(engine.current_player, 'tick'): engine.plies % 2}


def test_a_training_game_runs_to_the_end_its_rules_give():
    stats = {}
    updates = bootstrap.play_and_learn(_Long, _clock, {},
                                       __import__('random').Random(0),
                                       epsilon=0.0, stats=stats)
    assert stats['game_plies'] == [LONG] and stats['finished'] == 1
    assert updates == LONG


def test_run_and_random_starts_pass_no_cap():
    seen = []

    def make(variant='full', max_turns=None):
        seen.append(max_turns)
        return _Long()

    bootstrap.run(make, _clock, rounds=1, games_per_round=1, epsilon=0.0,
                  starts=(1.0, 2, 3))
    assert seen and all(m is None or m >= bootstrap.UNCAPPED for m in seen)


def _trainer_setup(monkeypatch, tmp_path, extra=()):
    """What `tools/train_royal_chess.py` hands the learner: its engine
    factory and `run`'s keyword arguments, captured without training."""
    captured = {}

    def fake_run(make_engine, extractor, **kwargs):
        captured['make_engine'], captured['kwargs'] = make_engine, kwargs
        return [bootstrap.Snapshot(round=0, games=0, weights={},
                                   score=math.nan)]

    monkeypatch.setattr(bootstrap, 'run', fake_run)
    monkeypatch.chdir(ROOT)
    spec = importlib.util.spec_from_file_location(
        'train_royal_chess', os.path.join(ROOT, 'tools',
                                          'train_royal_chess.py'))
    trainer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(trainer)
    monkeypatch.setattr(sys, 'argv', ['train_royal_chess.py', '7',
                                      str(tmp_path / 'w.json'), '1', '1',
                                      '--gdl', '--frame'] + list(extra))
    trainer.main()
    return captured


def test_the_royal_chess_trainer_cuts_no_game_short(monkeypatch, tmp_path):
    """The trainer asks for no cap, and the engine it builds -- through
    the thin-position wrapper too -- is not over at ply 5000 with no
    winner: only the rules end it."""
    monkeypatch.setenv('ENDGAMES', '0.5')
    captured = _trainer_setup(monkeypatch, tmp_path,
                              ['--random-starts', '0.5', '--greedy-targets'])
    assert captured['kwargs']['max_turns'] is None
    for _ in range(4):      # the wrapper picks thin or plain at random
        engine = captured['make_engine'](
            'full', max_turns=bootstrap.UNCAPPED)
        engine.turn_number = LONG
        assert engine.winner is None
        assert not engine.is_game_over()
        assert engine.get_all_legal_turns()
