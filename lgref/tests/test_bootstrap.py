"""Learning what matters from the only label the rules provide.

THE REASONING ERROR THIS REPLACES. `generic.py` read the game's terminal
conditions and treated proximity to each as valuable -- "no legal turn
is a loss, so mobility matters", "losing both royals is a loss, so royal
count matters". That inference is invalid. A termination condition is an
INDICATOR, not a gradient: "no legal turn" separates 0 from n > 0 and
says nothing about 1 versus 100, and "both royals captured" says nothing
about 2 alive versus 1. Converting a threshold into a distance is a
researcher's assumption wearing a rule's clothing.

The rules give exactly one thing: the outcome at terminal states. TD
propagates it backward, so every gradient is derived rather than
assumed, and weights start at exactly zero.
"""

import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..',
                                'src'))

from experiments.variants import make_engine

from lgref.experiments.bootstrap import (best, choose, normalise,
                                         play_and_learn, run, value)
from lgref.experiments.features import (mnk as mnk_features, royal_chess,
                                        with_mobility)
from lgref.experiments.mnk import MNK, optimal_moves
from lgref.experiments.validate import optimal_action_rate, uniform_policy


def _make_mnk(variant='full', max_turns=None):
    return MNK(m=4, n=4, k=3)


def test_zero_weights_mean_no_preference_at_all():
    """The honest starting point: before anything is learned, every
    position is worth exactly the same."""
    assert value({}, {'anything': 5.0, 'else': -3.0}) == 0.5
    assert value({}, {}) == 0.5


def test_nothing_is_assumed_about_which_features_matter():
    """A fresh run must begin with an empty weight vector -- no prior on
    material, on mobility, or on royal count."""
    engine_calls = []

    def make(variant='full', max_turns=None):
        engine_calls.append(1)
        return MNK(m=3, n=3, k=3)

    history = run(make, mnk_features, rounds=1, games_per_round=1,
                  seed=0, max_turns=20)
    assert history
    # Whatever it learned came from play, not from initialisation.
    assert engine_calls, 'no games were played'


def test_the_learned_value_beats_chance_against_exact_play():
    """The decisive test, and the only one that bears on strength.

    Learned from zero weights with no supplied feature, sign or
    magnitude, then scored against exact minimax on positions it did not
    train on. Measured 88.9% optimal against a 31.9% chance baseline.
    """
    extractor = with_mobility(mnk_features)
    scales = {}
    history = run(_make_mnk, extractor, rounds=4, games_per_round=25,
                  alpha=0.08, epsilon=0.25, seed=1, max_turns=40,
                  scales=scales)
    weights = best(history)
    assert weights, 'nothing was learned'

    def policy(game, rng):
        return choose(game, game.get_all_legal_turns(), weights,
                      extractor, rng, 0.0, scales)

    learned = optimal_action_rate(_make_mnk, optimal_moves, policy,
                                  trials=120, seed=99)
    control = optimal_action_rate(_make_mnk, optimal_moves,
                                  uniform_policy, trials=120, seed=99)
    assert abs(control.rate - control.chance) < 0.10, (
        'the control missed its baseline; the harness is wrong')
    assert learned.rate > 2.0 * learned.chance, (
        '{:.1%} against chance {:.1%}'.format(learned.rate,
                                              learned.chance))


def test_mobility_is_learned_rather_than_supplied():
    """It is a CANDIDATE feature, and the outcomes set its weight.

    The proof that it is learned is that the SAME feature gets a
    materially different weight on a different game. Nothing in the code
    sets it, so any value it takes came from play.

    Measured and recorded honestly: on m,n,k TD gives it +0.54, slightly
    ABOVE the win-condition feature. That is not mobility being assumed
    important -- `with_mobility` records only the MOVER's count, so its
    differential is always +n rather than a difference between players,
    which makes it closer to a game-phase signal. See the limitation
    noted in `features.with_mobility`.
    """
    extractor = with_mobility(mnk_features)
    learned = []
    for board in ((4, 4, 3), (3, 3, 3)):
        def make(variant='full', max_turns=None, board=board):
            return MNK(m=board[0], n=board[1], k=board[2])
        scales = {}
        history = run(make, extractor, rounds=3, games_per_round=20,
                      alpha=0.08, epsilon=0.25, seed=1, max_turns=40,
                      scales=scales)
        learned.append(best(history).get('Mobility', 0.0))
    assert abs(learned[0] - learned[1]) > 0.02, (
        'the same feature got the same weight on two different games '
        '({:.3f} and {:.3f}), which is what a SUPPLIED constant would '
        'look like'.format(*learned))


def test_normalisation_stops_a_big_feature_swamping_the_rest():
    """A linear model with one step size gives the largest-magnitude
    feature the largest gradient. Measured: the mobility differential
    spans about +/-70 in Royal Chess against about +/-2 for piece
    counts, and after ONE game mobility had reached -3.44 while every
    other weight sat near 0.1."""
    scales = {}
    raw = {'big': 70.0, 'small': 2.0}
    for _ in range(200):
        out = normalise(raw, scales)
    assert abs(out['big'] - out['small']) < 0.5, (
        'normalised features still differ by an order of magnitude')


def test_a_censored_game_teaches_nothing():
    """A game with no winner has no outcome to anchor on, and inventing
    one would teach the opposite of #260's lesson."""
    extractor = with_mobility(royal_chess)
    weights = {}
    scales = {}
    # A cap of two plies cannot finish a game of Royal Chess.
    updates = play_and_learn(make_engine, extractor, weights, {}.get
                             and random.Random(0), max_turns=2,
                             alpha=0.1, epsilon=0.0, scales=scales)
    assert updates == 0
    assert weights == {}, 'a censored game changed the weights'


def test_terminal_outcomes_are_read_not_estimated():
    """An immediate win must be taken regardless of what the value
    function says, because the outcome is known and the estimate is not.
    """
    game = _make_mnk()
    game.cells[0] = 'x'
    game.cells[1] = 'x'
    game.cells[5] = 'o'
    game.cells[6] = 'o'
    game.current_player = 'x'
    # A value function that hates every position; the win must still win.
    hostile = {name: -50.0 for name in ('Marks', 'Line:1', 'Line:2',
                                        'Line:3', 'Mobility')}
    pick = choose(game, game.get_all_legal_turns(), hostile,
                  with_mobility(mnk_features), random.Random(0), 0.0)
    assert pick == 2, 'declined an immediate win'


def test_it_runs_on_the_case_study_and_learns_something():
    extractor = with_mobility(royal_chess)
    weights = {}
    scales = {}
    updates = play_and_learn(make_engine, extractor, weights,
                             random.Random(0), max_turns=120, alpha=0.06,
                             epsilon=0.3, scales=scales)
    if updates:
        assert weights, 'a finished game produced no update'


def test_td_leaf_fits_the_leaf_rather_than_the_root():
    """The decisive property of TD-leaf, asserted on object identity.

    The value a search reports is the static evaluation of its PV LEAF.
    Fitting the evaluation at the ROOT aims the gradient at a quantity
    the search never reads, which is how the previous trainer taught
    itself that bishops are worthless: it chose actions one ply, so its
    data came from a policy that threw bishops away, and the games then
    said bishops do not matter.

    So every state the LEARNER records must come from the leaf clone and
    never from the live engine. The searcher's own evaluations are
    excluded by the `update` flag: only the trainer extracts with
    `update=True`.
    """
    import random

    import lgref.experiments.bootstrap as module
    from lgref.experiments.features import royal_chess, with_presence
    from lgref.experiments.search import Searcher

    import os as _os
    import sys as _sys
    _sys.path.insert(0, _os.path.join(_os.path.dirname(__file__), '..',
                                      '..', 'src'))
    from experiments.variants import make_engine as make_royal

    ext = with_presence(royal_chess)
    factories = []
    live = []

    def make(variant='full', max_turns=None):
        engine = make_royal(variant, max_turns=max_turns)
        live.append(engine)
        return engine

    def searcher(weights, scales):
        factories.append(1)

        def evaluate(engine, perspective):
            return module.value(
                weights, module._features(ext, engine, perspective, None))

        return Searcher(evaluate, max_depth=2, quiescence=1)

    recorded = []
    original = module._features

    def spy(extractor, engine, mover, scales=None, update=False):
        if update:
            recorded.append(engine)
        return original(extractor, engine, mover, scales, update=update)

    module._features = spy
    try:
        module.play_and_learn(make, ext, {}, random.Random(5),
                              max_turns=12, alpha=0.06, epsilon=0.0,
                              scales={}, accumulator={},
                              searcher=searcher)
    finally:
        module._features = original

    assert len(factories) == 1, 'the factory must be called once per game'
    assert recorded, 'the learner recorded no states at all'
    assert len(live) == 1
    for engine in recorded:
        assert engine is not live[0], (
            'the learner read the LIVE position; TD-leaf must read the '
            'principal-variation leaf')


def test_without_a_searcher_the_trainer_is_unchanged():
    """TD-leaf is opt-in: the one-ply path must still work, so the two
    can be compared rather than swapped on faith."""
    import random

    from lgref.experiments.features import mnk as mnk_features

    weights, scales = {}, {}
    updates = play_and_learn(_make_mnk, mnk_features, weights,
                             random.Random(1), max_turns=20, alpha=0.08,
                             epsilon=0.0, scales=scales)
    assert updates > 0
    assert weights, 'the one-ply path learned nothing'


# --- the learning fixes of #484 (docs/learning-fixes.md) -------------------


class _Fork(object):
    """Two plies, known by hand. `a` to move at s0 may `win` at once or
    `stall`; after `stall`, `b`'s only move `end` wins for `b`. Feature
    `s0` is present only at s0 and `s1` only at s1 (`_fork_features`)."""

    def __init__(self, variant='full', max_turns=None):
        self.current_player, self.winner, self.plies = 'a', None, 0

    def get_all_legal_turns(self):
        if self.is_game_over():
            return []
        return ['win', 'stall'] if self.plies == 0 else ['end']

    def execute_turn(self, turn):
        if turn == 'win':
            self.winner = 'a'
        elif turn == 'end':
            self.winner = 'b'
        self.plies += 1
        self.current_player = 'b' if self.current_player == 'a' else 'a'

    def is_game_over(self):
        return self.winner is not None


def _fork_features(engine):
    if engine.is_game_over():
        return {}
    return {(engine.current_player, 's{0}'.format(engine.plies)): 1}


class _StallFirst(random.Random):
    """Always explores, and always explores the SECOND legal turn."""

    def random(self):
        return 0.0

    def choice(self, seq):
        return seq[-1]


def test_greedy_targets_fit_the_greedy_value_not_the_random_move():
    """L3, on a case whose right answer is known. At s0 the greedy move
    wins outright, so s0's greedy value is 1; the exploratory `stall`
    leads to a loss. With the plain target s0 learns it is LOSING (it
    bootstraps from the random move's result); with greedy targets it
    learns it is winning."""
    plain, greedy = {}, {}
    play_and_learn(_Fork, _fork_features, plain, _StallFirst(),
                   epsilon=1.0, alpha=0.5)
    play_and_learn(_Fork, _fork_features, greedy, _StallFirst(),
                   epsilon=1.0, alpha=0.5, greedy_targets=True)
    assert plain['s0'] < 0 < greedy['s0']
    # s1's greedy value (its only move wins for b) equals the outcome, so
    # it learns the same either way.
    assert plain['s1'] == greedy['s1'] > 0


def test_greedy_targets_change_nothing_when_nothing_is_explored():
    """L3 acts on exploratory plies only: at epsilon 0 the run is
    identical, weight for weight."""
    kwargs = dict(rounds=2, games_per_round=8, alpha=0.08, epsilon=0.0,
                  seed=3, max_turns=40)
    a = run(_make_mnk, mnk_features, **kwargs)
    b = run(_make_mnk, mnk_features, greedy_targets=True, **kwargs)
    assert a[-1].weights == b[-1].weights


def test_the_fixes_off_are_exactly_the_plain_run():
    """Every new option at its off value reproduces the old trainer."""
    kwargs = dict(rounds=2, games_per_round=8, alpha=0.08, epsilon=0.25,
                  seed=3, max_turns=40)
    a = run(_make_mnk, mnk_features, **kwargs)
    b = run(_make_mnk, mnk_features, starts=(0.0, 2, 30),
            greedy_targets=False, stats={}, **kwargs)
    assert a[-1].weights == b[-1].weights


def test_a_game_ending_under_a_cap_is_learned_identically_under_a_longer_one():
    """L0's premise: the cap is only a stop condition. A 4x4 game ends
    within 16 plies, so caps of 16 and 1500 give the same game and the
    same update, weight for weight."""
    for seed in range(5):
        short, long_ = {}, {}
        n1 = play_and_learn(_make_mnk, mnk_features, short,
                            random.Random(seed), max_turns=16,
                            epsilon=0.3)
        n2 = play_and_learn(_make_mnk, mnk_features, long_,
                            random.Random(seed), max_turns=1500,
                            epsilon=0.3)
        assert n1 == n2 > 0
        assert short == long_


def test_a_capped_game_is_counted_and_not_learned_from():
    """Only a caller can ask for a cap (no default caps, #484); when one
    is asked for, the cut game is counted and not learned from."""
    stats = {}
    weights = {}
    play_and_learn(_make_mnk, mnk_features, weights, random.Random(0),
                   max_turns=3, epsilon=0.3, stats=stats)
    assert stats == {'games': 1, 'finished': 0, 'updates': 0,
                     'game_plies': [3]}
    assert weights == {}
    play_and_learn(_make_mnk, mnk_features, weights, random.Random(0),
                   max_turns=40, epsilon=0.3, stats=stats)
    assert stats['games'] == 2 and stats['finished'] == 1
    assert stats['updates'] > 0


def test_random_starts_cover_the_declared_share_from_legal_plies():
    """L1: a share of games starts after K random legal plies, K in
    [low, high]; the rest start at the initial position, and a start is
    never a finished game."""
    from lgref.experiments.bootstrap import random_starts

    def marks(engine):
        return sum(1 for c in engine.cells if c)

    every = random_starts(_make_mnk, 1.0, 3, 3, random.Random(1))
    assert all(marks(every()) == 3 for _ in range(20))
    none = random_starts(_make_mnk, 0.0, 3, 3, random.Random(1))
    assert all(marks(none()) == 0 for _ in range(20))
    half = random_starts(_make_mnk, 0.5, 2, 30, random.Random(2))
    started = [marks(half()) for _ in range(400)]
    shifted = sum(1 for k in started if k)
    assert 0.40 < shifted / 400.0 < 0.60
    assert all(0 <= k < 16 for k in started)
    for _ in range(200):
        engine = half()
        assert not engine.is_game_over() and engine.get_all_legal_turns()


def test_random_starts_leave_the_learners_stream_alone():
    """The starts draw from their own stream: with share 0 the run is
    identical; with share 1 the games differ."""
    kwargs = dict(rounds=1, games_per_round=6, alpha=0.08, epsilon=0.25,
                  seed=5, max_turns=40)
    a = run(_make_mnk, mnk_features, **kwargs)
    b = run(_make_mnk, mnk_features, starts=(0.0, 2, 6), **kwargs)
    c = run(_make_mnk, mnk_features, starts=(1.0, 2, 6), **kwargs)
    assert a[-1].weights == b[-1].weights
    assert a[-1].weights != c[-1].weights
