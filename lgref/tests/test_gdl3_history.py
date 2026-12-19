"""GDL-III positions carry their play history in lgref/bench (#513).

GDL-III answers `knows` against the play so far, not the state, so the
benchmark's positions must carry their history: `at`, `successor`,
`walk` (one fresh history per random game), `check`, `behaviour`, the
probes and the rewrites. The cases below have answers known by hand.
GDL-I and GDL-II positions stay plain frozensets.
"""

import pickle

import pytest

from lgref.bench import behaviour, catalog, probes, rewrites, traces
from lgref.bench import wellformed as W


def _text(game):
    with open(catalog.game_path(game)) as handle:
        return handle.read()


MUDDY = _text('muddychildren')
CHERYL = _text('cherylsbirthday')


def _play(text, *joints):
    """Positions after each joint move from the start, via successor."""
    game = W.open_game(text)
    pos = W.position(game)
    out = [pos]
    for joint in joints:
        pos = W.successor(game, pos, joint)
        out.append(pos)
    return out


def _deal(a, b):
    return {'random': ('muddy', a, b), 'ann': 'noop', 'bob': 'noop'}


def _say(x_ann, x_bob):
    return {'random': 'noop', 'ann': ('say', x_ann), 'bob': ('say', x_bob)}


def _legal(text, pos, role):
    return W.at(W.open_game(text), pos).legal_moves(role)


# ---- Muddy Children: the paper's worked answers ---------------------------

def test_one_muddy_child_knows_after_one_round():
    """Ann muddy, Bob clean: nobody can know right after the deal (the
    children first see each other's foreheads with round 1's move); after
    one round of answers Ann knows she is muddy, Bob still does not."""
    _root, dealt, round2 = _play(MUDDY, _deal('1', '0'), _say('no', 'no'))
    assert _legal(MUDDY, dealt, 'ann') == [('say', 'no')]
    assert _legal(MUDDY, dealt, 'bob') == [('say', 'no')]
    assert _legal(MUDDY, round2, 'ann') == [('say', 'yes')]
    assert _legal(MUDDY, round2, 'bob') == [('say', 'no')]


def test_two_muddy_children_know_one_round_later():
    """Both muddy: both say no in rounds 1 and 2, and both know at the
    end (the paper's answer, one round after the one-muddy case)."""
    positions = _play(MUDDY, _deal('1', '1'), _say('no', 'no'),
                      _say('no', 'no'))
    for pos in positions[1:3]:
        assert _legal(MUDDY, pos, 'ann') == [('say', 'no')]
        assert _legal(MUDDY, pos, 'bob') == [('say', 'no')]
    end = W.at(W.open_game(MUDDY), positions[3])
    assert end.is_terminal()
    assert end.knows('ann', ('isMuddy', 'ann'))
    assert end.knows('bob', ('isMuddy', 'bob'))


def test_payoff_reads_the_history():
    positions = _play(MUDDY, _deal('1', '0'), _say('no', 'no'),
                      _say('yes', 'no'))
    end = positions[-1]
    game = W.at(W.open_game(MUDDY), end)
    assert game.is_terminal()
    assert W.goal_values(game, 'ann') == {100}
    assert W.goal_values(game, 'bob') == {100}


def test_same_facts_different_history_are_different_positions():
    a = W.Position({('round', '1')}, ((('ann', 'noop'),),))
    b = W.Position({('round', '1')}, ())
    assert a != b
    assert a == W.Position({('round', '1')}, ((('ann', 'noop'),),))
    assert a != frozenset({('round', '1')})
    assert frozenset({('round', '1')}) != a
    assert len({a, b, frozenset(a)}) == 3
    assert pickle.loads(pickle.dumps(a)) == a
    assert pickle.loads(pickle.dumps(a)).history == a.history


def test_a_bare_state_means_the_empty_history():
    """`at` never keeps the history an earlier query left behind."""
    game = W.open_game(MUDDY)
    _r, dealt = _play(MUDDY, _deal('1', '1'))
    W.at(game, dealt)
    game.step({'random': 'noop', 'ann': ('say', 'no'),
               'bob': ('say', 'no')})
    assert len(game.history) == 2
    W.at(game, frozenset(dealt))
    assert game.history == ()
    W.at(game, dealt)
    assert game.history == dealt.history


# ---- the bug: walk's later games, and fresh games pointed at a state ------

def test_walk_positions_match_a_fresh_replay():
    """Every position walk returns, in every one of its games, is what a
    FRESH game reaches by playing its history: the same facts and the
    same legal moves. Before #513 the second game continued the first
    game's history."""
    for text in (MUDDY, CHERYL):
        found, _mode = W.walk(text, games=6, seed=0)
        assert found
        for pos in found:
            assert isinstance(pos, W.Position)
            fresh = W.open_game(text)
            for joint in pos.history:
                fresh.step(dict(joint))
            assert frozenset(fresh.state) == frozenset(pos)
            assert fresh.history == pos.history
            pointed = W.at(W.open_game(text), pos)
            for role in fresh.roles:
                assert pointed.legal_moves(role) == fresh.legal_moves(role)


def test_walk_later_games_start_from_the_empty_history():
    """Every game of a walk is one game long: no position's history is
    longer than the game itself (3 rounds after the deal), however many
    games ran before it, and the walk is the same whether its games run
    in one call or one at a time per seed."""
    many, _m = W.walk(MUDDY, games=12, seed=0)
    assert all(len(p.history) <= 4 for p in many)
    seen = set(many)
    for index in range(12):
        # game `index` of seed 0 uses Random(0 * 100003 + index); a
        # one-game walk with that rng is the walk of seed 0 restricted
        # to it, so its positions are all in the longer walk.
        import random
        game = W.open_game(MUDDY)
        rng = random.Random(index)
        pos = W.position(game)
        while True:
            assert pos in seen
            W.at(game, pos)
            if game.is_terminal():
                break
            joint = {r: rng.choice(game.legal_moves(r)) for r in game.roles}
            pos = W.successor(game, pos, joint)


def test_demo_from_the_issue():
    """Both muddy, round 1: ann cannot know yet, whichever way the
    position was reached (#513's demonstration)."""
    _r, dealt = _play(MUDDY, _deal('1', '1'))
    walker = W.open_game(MUDDY)
    state = W.position(walker)
    for _ in range(6):
        W.at(walker, state)
        if walker.is_terminal():
            break
        state = W.successor(walker, state, {
            r: walker.legal_moves(r)[0] for r in walker.roles})
    again = W.successor(walker, W.Position(
        frozenset(W.open_game(MUDDY).state)), _deal('1', '1'))
    assert again == dealt
    assert _legal(MUDDY, again, 'ann') == [('say', 'no')]


# ---- Cheryl's birthday: the puzzle's answer -------------------------------

def _cheryl(month, day, *says):
    joints = [{'random': ('birthday', month, day), 'albert': 'noop',
               'bernard': 'noop'}]
    rounds = (('albert', 'bernard'), ('bernard', 'albert'),
              ('albert', 'bernard'))
    for (speaker, other), word in zip(rounds, says):
        joints.append({'random': 'noop', speaker: ('say', word),
                       other: 'noop'})
    return _play(CHERYL, *joints)


def test_cheryl_july_16_every_announcement_is_true():
    positions = _cheryl('july', '16', 'yes', 'yes', 'yes')
    assert _legal(CHERYL, positions[1], 'albert') == [('say', 'yes')]
    assert _legal(CHERYL, positions[2], 'bernard') == [('say', 'yes')]
    assert _legal(CHERYL, positions[3], 'albert') == [('say', 'yes')]
    end = W.at(W.open_game(CHERYL), positions[4])
    assert end.is_terminal()
    assert W.goal_values(end, 'albert') == {100}
    assert W.goal_values(end, 'bernard') == {100}


def test_cheryl_may_19_albert_cannot_make_the_first_claim():
    """Told May, Albert cannot know Bernard doesn't know (19 is unique)."""
    positions = _cheryl('may', '19')
    assert _legal(CHERYL, positions[1], 'albert') == [('say', 'no')]


def test_cheryl_answer_needs_the_history():
    """The same facts with an EMPTY history (what a bare state meant
    before #513) are a different position, and pointing a game at the
    real one gives the real answer."""
    positions = _cheryl('july', '16', 'yes', 'yes')
    real = positions[3]
    assert _legal(CHERYL, real, 'albert') == [('say', 'yes')]
    assert frozenset(real) != real


# ---- check, behaviour, probes, rewrites, traces ---------------------------

def test_check_and_behaviour_read_each_positions_history():
    positions = _play(MUDDY, _deal('1', '0'), _say('no', 'no'))
    assert W.check(MUDDY, positions) == []
    beh = behaviour.behaviour(MUDDY, positions)
    assert beh.error is None
    assert beh.legal[(1, 'ann')] == frozenset([('say', 'no')])
    assert beh.legal[(2, 'ann')] == frozenset([('say', 'yes')])
    nxt = beh.next[(1, (('say', 'no'), ('say', 'no'), 'noop'))]
    # Successors are held as digests (#589); the digest of a GDL-III
    # position includes its history, so the bare facts give another.
    assert nxt == behaviour.successor_key(positions[2])
    assert nxt != behaviour.successor_key(frozenset(positions[2]))


def test_probes_do_not_inherit_an_earlier_probes_history():
    _meta, changes = probes.load_full_variants('muddychildren')
    text = MUDDY
    for change in changes:
        alone = {}
        for probe in change.probes:
            game = probes._open(text)
            alone[probe['id']] = probes.run_probe(game, probe)
        assert probes.run_probes(text, change) == alone, change.id


def test_rewrites_carry_the_history():
    found, _m = W.walk(MUDDY, games=3, seed=0)
    for name in ('reorder', 'scramble', 'permute'):
        assert rewrites.verify(name, MUDDY, found) == [], name


def test_traces_start_each_trace_fresh():
    """A description against itself never differs, trace after trace
    (each trace starts from the empty history)."""
    out = traces.play_out(MUDDY, MUDDY, games=5, seed=0)
    assert out['legal_differences'] == 0
    assert out['terminal_differences'] == 0
    assert out['goal_differences'] == 0
    assert traces.exact(out)


# ---- GDL-I and GDL-II are untouched ---------------------------------------

@pytest.mark.parametrize('game', ['tictactoe', 'kuhnpoker'])
def test_gdl_one_and_two_positions_stay_plain(game):
    text = _text(game)
    found, _m = W.walk(text, games=3, seed=0)
    assert all(type(s) is frozenset for s in found)
    g = W.open_game(text)
    assert not W.is_epistemic(g)
    before = g.history
    W.at(g, found[-1])
    assert g.history == before
