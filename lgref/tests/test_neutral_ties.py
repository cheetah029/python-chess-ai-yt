"""A tie no proof settles is broken neutrally, not by generator order (#476).

ON for the Royal Chess player since 2026-12-05 (#494, user-approved);
OFF in `Searcher` itself.

`candidate-designs.md` §27. The certificate is CONFINED: the switch can
change a move only among root moves the search values EXACTLY equal (the
same null-window and full-window probes `_resolve_tie` makes), so it can
never take a move the search values lower. These tests check that, and
check the two properties that make the choice neutral: it does not
depend on the order the moves were generated or searched in, and it
encodes no preference for any kind of move.
"""

import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..',
                                'src'))

from lgref.experiments.mcts import describe
from lgref.experiments.mnk import MNK
from lgref.experiments.search import Searcher


def flat(_engine, _perspective):
    """An evaluation with no opinion: every position is worth 0.5, so
    every root move ties exactly."""
    return 0.5


def lines(engine, perspective):
    """A real evaluation: more open lines for the mover is better."""
    from lgref.experiments.features import mnk as mnk_features
    from lgref.experiments.discover import differentials

    raw = differentials(mnk_features(engine), perspective)
    total = sum(raw.values())
    return 0.5 + max(-0.49, min(0.49, total / 100.0))


def searcher(neutral, evaluate=flat, depth=2, seed=0, tie_break=None):
    s = Searcher(evaluate, max_depth=depth, quiescence=0,
                 tie_break=tie_break)
    s.neutral_ties = neutral
    s.tie_seed = seed
    return s


def choose(s, game, turns=None):
    turns = list(game.get_all_legal_turns()) if turns is None else turns
    return describe(s.choose_turn(turns, game))


def test_off_in_the_searcher_and_on_in_the_royal_chess_player():
    """`Searcher` keeps it OFF (m,n,k, training, research runs). The
    Royal Chess player -- the window and the races build it through
    `load_royal_chess_searcher` -- has it ON since the user approved it
    (2026-12-05, #494)."""
    assert Searcher(flat).neutral_ties is False
    import inspect
    import os

    from lgref.experiments.features import load_royal_chess_searcher
    default = inspect.signature(load_royal_chess_searcher).parameters[
        'neutral_ties'].default
    assert default is True
    path = os.path.join(os.path.dirname(__file__), '..', 'weights',
                        'td_royal_chess.json')
    assert load_royal_chess_searcher(path, max_depth=1).neutral_ties is True


def test_off_the_first_move_searched_wins_the_tie():
    """The behaviour #476 removes: with every move tied, the answer is
    whatever comes first, so reversing the list changes the move."""
    game = MNK(m=3, n=3, k=3)
    turns = list(game.get_all_legal_turns())
    forward = choose(searcher(False), game, turns)
    backward = choose(searcher(False), game, list(reversed(turns)))
    assert forward != backward


def test_on_the_choice_does_not_depend_on_generator_order():
    game = MNK(m=4, n=4, k=3)
    turns = list(game.get_all_legal_turns())
    reference = choose(searcher(True), game, turns)
    rng = random.Random(476)
    for _ in range(12):
        shuffled = turns[:]
        rng.shuffle(shuffled)
        assert choose(searcher(True), game, shuffled) == reference


def test_on_the_choice_is_reproducible_and_seeded():
    game = MNK(m=4, n=4, k=3)
    picks = {choose(searcher(True, seed=seed), game) for seed in range(16)}
    # Same seed, same move...
    assert choose(searcher(True, seed=3), game) == choose(
        searcher(True, seed=3), game)
    # ...and the seed really moves it: 16 cells, 16 seeds.
    assert len(picks) > 4


def test_on_the_choice_spreads_over_the_tied_moves():
    """No preference: over many seeds every tied move gets chosen, and
    none is chosen far more than its share."""
    game = MNK(m=3, n=3, k=3)
    counts = {}
    for seed in range(450):
        move = choose(searcher(True, depth=1, seed=seed), game)
        counts[move] = counts.get(move, 0) + 1
    assert len(counts) == 9
    assert max(counts.values()) < 3 * (450 / 9)


def test_a_callers_tie_break_still_ranks_first():
    game = MNK(m=3, n=3, k=3)
    # cell 4 is the centre of a 3x3 board
    centre = describe(list(game.get_all_legal_turns())[4])

    def prefer_centre(turn):
        return 1.0 if describe(turn) == centre else 0.0

    for seed in range(20):
        s = searcher(True, seed=seed, tie_break=prefer_centre)
        assert choose(s, game) == centre


def test_confined_it_never_takes_a_move_valued_lower():
    """CONFINED, on real evaluations: wherever the switch changes the
    move, the new move's full-window value equals the old move's. Where
    there is no exact tie, the move and the node count are identical."""
    rng = random.Random(27)
    changed = same = 0
    for _ in range(25):
        m = rng.choice([4, 5])
        game = MNK(m=m, n=m, k=3 if m == 4 else 4)
        for _ply in range(rng.randint(0, 6)):
            if game.is_game_over():
                break
            game.execute_turn(rng.choice(game.get_all_legal_turns()))
        if game.is_game_over():
            continue
        turns = list(game.get_all_legal_turns())
        off, on = searcher(False, lines), searcher(True, lines)
        a = off.choose_turn(turns, game)
        b = on.choose_turn(turns, game)
        if describe(a) == describe(b):
            same += 1
            if on.ties_seen == 0:
                assert on.nodes == off.nodes
            continue
        changed += 1
        # Both moves, searched with the full window at the same depth,
        # are worth exactly the same.
        probe = searcher(False, lines)
        va = probe_value(probe, game, turns, a, off.depth_reached)
        vb = probe_value(probe, game, turns, b, off.depth_reached)
        assert va == vb
    assert same > 0 and changed > 0


def probe_value(s, game, turns, turn, depth):
    from lgref.experiments.fastcopy import clone_with_turns

    sim, sim_turns = clone_with_turns(game, turns)
    index = turns.index(turn)
    me = sim.current_player
    child, token = s._descend(sim, sim_turns[index])
    try:
        return 1.0 - s._search(child, depth - 1, 0.0, 1.0, me)
    finally:
        s._ascend(sim, token)


def _fresh_value(game, turns, turn, plies):
    """The full-window value of `turn` at `plies`, on fresh tables -- what
    the narrowing step compares."""
    s = searcher(False, lines, depth=plies)
    return probe_value(s, game, turns, turn, plies)


def _positions(count, seed):
    rng = random.Random(seed)
    out = []
    while len(out) < count:
        m = rng.choice([4, 5])
        game = MNK(m=m, n=m, k=3 if m == 4 else 4)
        for _ply in range(rng.randint(0, 6)):
            if game.is_game_over():
                break
            game.execute_turn(rng.choice(game.get_all_legal_turns()))
        if not game.is_game_over():
            out.append(game)
    return out


def test_shallower_depths_decide_before_the_neutral_pick():
    """#494. Among moves tied exactly at the search depth, the one taken
    is valued highest at the next shallower depth (then the next), on
    fresh tables. Only moves tied at every depth reach the seeded pick,
    so the search's own evidence is never thrown away -- and the answer
    does not depend on the order the moves are listed in."""
    narrowed_somewhere = 0
    for game in _positions(30, seed=494):
        turns = list(game.get_all_legal_turns())
        on = searcher(True, lines, depth=3)
        chosen = on.choose_turn(turns, game)
        if on.ties_seen == 0:
            continue
        # Every move tied with the chosen one at depth 3...
        top = _fresh_value(game, turns, chosen, 3)
        tied = [t for t in turns if _fresh_value(game, turns, t, 3) == top]
        assert chosen in tied
        # ...the chosen one is best among them one ply shallower...
        shallow = {describe(t): _fresh_value(game, turns, t, 2)
                   for t in tied}
        assert shallow[describe(chosen)] == max(shallow.values())
        if len(set(shallow.values())) > 1:
            narrowed_somewhere += 1
        # ...and listing the moves in another order changes nothing.
        backwards = list(reversed(turns))
        again = searcher(True, lines, depth=3).choose_turn(backwards, game)
        assert describe(again) == describe(chosen)
    assert narrowed_somewhere > 0
