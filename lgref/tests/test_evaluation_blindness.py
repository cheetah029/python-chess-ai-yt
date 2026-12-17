"""The evaluation must see every part of every game's state (#397).

WHY THIS EXISTS. Three times a part of Royal Chess the evaluation could
not see cost games before anyone noticed: the boulder, the tiny endgame
and the repetition rule. Measured on 2026-11-27, the shipped
hand-written evaluation was blind to 8 of the 12 parts of the state the
rules consult. A blind spot is invisible in play -- the player simply
treats two different positions as the same -- so it has to be caught by
a test, and the test has to cover games nobody has written yet.

WHAT "SEES" MEANS, precisely. A part of the state is SEEN when changing
it changes the evaluation's features. The parts are the game
description's own fluents, so the list is the GDL's, not anyone's
memory of the game:

1. COVERAGE. Every fluent relation the description declares (the head
   of a `next` rule, or an `init` fact) must turn up in states reached
   by seeded random play. A relation never reached cannot be checked,
   so it must be listed in `NOT_REACHED` with the reason.
2. SENSITIVITY. For every relation reached, removing one of its fluents
   from a state, or changing one of its non-role arguments to another
   value the relation takes, must change the features on at least one
   sampled state.

A relation that fails either check is a blind spot, and the test fails
naming it. `KNOWN_BLIND` holds the blind spots that are known and not
yet fixed, each with its reason. The test also fails if a listed one is
no longer blind, so the list can only shrink.

The games: every development and test game of Paper A's catalog, and
Royal Chess, whose positions are read through the engine-to-GDL
converter (`lgref.experiments.gdl_engine`).
"""

import collections
import os
import random
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [ROOT, os.path.join(ROOT, 'src')]

from lgref.bench import catalog  # noqa: E402
from lgref.experiments import gdl  # noqa: E402

#: (game, relation) -> why it is never reached by random play.
NOT_REACHED = {
    # Homestead (#491): once-a-game flags that the first 40 sampled
    # states of random play do not reach (a festival, a dog, a hired
    # woodcutter, a repaid loan, a voyage). Each is a plain fact the
    # GDL features read like every other `next` relation.
    ('homestead', 'celebrated'): 'a festival is not held in the sample',
    ('homestead', 'guarded'): 'no dog is bought in the sample',
    ('homestead', 'hired'): 'no woodcutter is hired in the sample',
    ('homestead', 'repaid'): 'no loan is repaid in the sample',
    ('homestead', 'sailed'): 'no voyage is sailed in the sample',
    # English draughts (#588): the repetition record; men's steps and
    # captures clear it, and the opening moves are all men's steps.
    ('checkers_8x8', 'seen'): 'the record is empty in the sample',
}

#: (game, relation) -> why the evaluation cannot see it yet.
KNOWN_BLIND = {}

#: #530: LGREF must give the same answer on logically equivalent GDL. The
#: official description's transitions are written once as
#: after(F, ROLE, MOVE) (#450, option A), which changes what this
#: component finds. Strict: the test fails loudly once it is fixed.
XFAIL_530 = pytest.mark.xfail(
    strict=True,
    reason='#530: equivalent GDL (option A transitions, #450) changes this')


def _relation(term):
    return term[0] if isinstance(term, tuple) else term


def declared(kb):
    """Fluent relations the description declares: `next` heads and
    `init` facts."""
    found = set()
    for head, _body in kb.rules_for('next'):
        found.add(_relation(head[1]))
    for fact in kb.facts_for('init'):
        found.add(_relation(fact[1]))
    return found


def _changes(state, relation, domain, roles):
    """Every single-fluent change of `relation` in `state`: remove one
    fluent, or change one non-role argument to another value seen at
    that position."""
    for term in sorted((t for t in state if _relation(t) == relation),
                       key=repr)[:3]:
        yield frozenset(state) - {term}
        if not isinstance(term, tuple):
            continue
        for index in range(1, len(term)):
            if str(term[index]) in roles:
                continue
            for other in sorted(domain[(relation, index)] - {term[index]},
                                key=repr)[:2]:
                changed = term[:index] + (other,) + term[index + 1:]
                if changed not in state:
                    yield frozenset(state) - {term} | {changed}


def audit(states, declared_relations, features, roles, instances=8):
    """`{relation: verdict}` with verdict 'seen', 'blind' or 'not
    reached'.

    `states` are `(state, context)` pairs and `features(state, context)`
    reads a state in the context it was reached in (its mover). A
    changed state keeps its original context: otherwise a change could
    look "seen" only because the mover changed with it -- which is
    exactly the error the first version of this test made, and the
    mutation check caught."""
    domain = collections.defaultdict(set)
    reached = set()
    for state, _context in states:
        for term in state:
            reached.add(_relation(term))
            if isinstance(term, tuple):
                for index, value in enumerate(term[1:], 1):
                    domain[(_relation(term), index)].add(value)
    verdicts = {}
    for relation in sorted(declared_relations | reached):
        if relation not in reached:
            verdicts[relation] = 'not reached'
            continue
        seen = False
        for state, context in states:
            if seen:
                break
            if not any(_relation(t) == relation for t in state):
                continue
            base = features(state, context)
            for changed in _changes(state, relation, domain, roles):
                if features(changed, context) != base:
                    seen = True
                    break
        verdicts[relation] = 'seen' if seen else 'blind'
    # EVERY FLUENT, NOT ONLY EVERY RELATION. A relation counts as seen
    # above when one change to it registers, which an extractor that
    # ignores SOME of its fluents -- one column of cells, one value --
    # would still pass (a mutant did). So on the first states, removing
    # any single fluent must change the features too.
    for state, context in states[:instances]:
        base = features(state, context)
        for term in sorted(state, key=repr):
            if features(frozenset(state) - {term}, context) == base:
                verdicts[_relation(term)] = 'blind'
    return verdicts


def _gdl_states(path, games=4, plies=30, seed=0):
    game0 = gdl.load(path, seed=seed)
    states = [(frozenset(game0.state), game0.current_player)]
    rng = random.Random(seed)
    for _g in range(games):
        game = gdl.load(path, seed=rng.randrange(10 ** 6))
        for _ply in range(plies):
            if game.is_game_over():
                break
            turns = game.get_all_legal_turns()
            if not turns:
                break
            game.execute_turn(rng.choice(turns))
            states.append((frozenset(game.state), game.current_player))
    return game0, states


def _hidden(name):
    from ggp.game import GGPGame

    return gdl.is_hidden_information(
        GGPGame.from_file(catalog.game_path(name)))


#: HIDDEN-INFORMATION GAMES ARE NOT AUDITED HERE. A GDL-II/III game may
#: never be built as a game a player searches (#447): only the host
#: (`hidden.py`) and a player's private samples may hold its state, and
#: `test_no_hidden_information.py` forbids this file from asking for
#: either. Auditing what a player's evaluation sees of its OWN sampled
#: states is a separate piece of work (tracked in its own issue).
#: `test_the_unaudited_games_are_exactly_the_hidden_ones` keeps this set
#: honest.
_ALL_GAMES = sorted(catalog.in_split('dev') + catalog.in_split('test'))
HIDDEN_GAMES = sorted(n for n in _ALL_GAMES if _hidden(n))
GDL_GAMES = sorted(n for n in _ALL_GAMES if n not in HIDDEN_GAMES)


def test_the_unaudited_games_are_exactly_the_hidden_ones():
    assert GDL_GAMES and HIDDEN_GAMES
    assert set(GDL_GAMES) | set(HIDDEN_GAMES) == set(_ALL_GAMES)
    assert all(_hidden(n) for n in HIDDEN_GAMES)
    assert not any(_hidden(n) for n in GDL_GAMES)


def _verdicts(name):
    game, states = _gdl_states(catalog.game_path(name))
    kb = game.ggp._rules_kb
    roles = set(game.roles)

    class At(object):
        def __init__(self, state, mover):
            self.state = state
            self.roles = game.roles
            self.current_player = mover
            self.ggp = game.ggp

    def features(state, mover):
        return gdl.features(At(state, mover), roles=game.roles)

    return audit(states[:40], declared(kb), features, roles)


def _check(name, verdicts):
    blind = set((name, r) for r, v in verdicts.items() if v == 'blind')
    unreached = set((name, r) for r, v in verdicts.items()
                    if v == 'not reached')
    known = set(k for k in KNOWN_BLIND if k[0] == name)
    listed = set(k for k in NOT_REACHED if k[0] == name)
    assert blind <= known, 'BLIND, and not listed: {0}'.format(
        sorted(blind - known))
    assert known <= blind, (
        'listed as blind but now SEEN, so remove from KNOWN_BLIND: '
        '{0}'.format(sorted(known - blind)))
    assert unreached <= listed, (
        'declared but never reached by random play, so it was not '
        'checked: {0}'.format(sorted(unreached - listed)))


@pytest.mark.parametrize('name', GDL_GAMES)
def test_the_gdl_features_see_every_fluent_of_the_game(name):
    _check(name, _verdicts(name))


def _royal_states(count=14, seed=5):
    """Engine positions along seeded random games -- EVERY position, not
    only the last, so rare fluents (a freeze, an invulnerable knight) are
    reached -- plus tiny-endgame positions with a history."""
    from experiments.variants import make_engine
    from lgref.experiments.fastcopy import clone
    from lgref.experiments.positions import apply_layout, sample_layout
    from lgref.experiments.random_play import build

    engines, rng = [], random.Random(seed)
    for _game in range(count):
        engine = make_engine('full', max_turns=10 ** 9)
        mover = build('random', random.Random(rng.randrange(10 ** 6)), 0)
        for _ply in range(rng.randint(20, 150)):
            turns = engine.get_all_legal_turns()
            if not turns or engine.is_game_over():
                break
            engine.execute_turn(mover.choose_turn(turns, engine))
            if not engine.is_game_over():
                engines.append(clone(engine))
    found = 0
    while found < 3:
        engine = make_engine('full', max_turns=10 ** 9)
        apply_layout(engine, sample_layout(rng, min_extra=1, max_extra=2,
                                           endgame=True))
        if not engine.board.tiny_endgame_active or engine.is_game_over():
            continue
        mover = build('random', random.Random(found), 0)
        for _ply in range(12):
            turns = engine.get_all_legal_turns()
            if not turns or engine.is_game_over():
                break
            engine.execute_turn(mover.choose_turn(turns, engine))
            if (not engine.is_game_over()
                    and engine.board.tiny_endgame_active):
                engines.append(clone(engine))
        found += 1
    return engines


#: Royal Chess fluents the description declares that are not a property
#: of a position. EMPTY since #421/#422: the only entry was
#: `next_state_hash`, which the removed step-10 repetition sketch used to
#: hand a successor's identity between two rules. A re-encoding of the
#: repetition rule ("option D") may bring such a relation back; it then
#: has to be listed here with its reason, and
#: `test_every_royal_not_state_entry_is_declared` keeps the list from
#: going stale again.
ROYAL_NOT_STATE = {}


def _royal_reader(name):
    """`features(state, mover)` for a GDL extractor name: exactly what
    that extractor computes for an engine position whose GDL facts are
    `state`, so the extractor audited is the one that is played."""
    from lgref.experiments import gdl_engine

    if name == 'gdl_engine+frame':
        return gdl_engine.frame_features_of
    assert name == 'gdl_engine', name
    constants = gdl_engine.description_constants()

    def features(state, mover):
        return gdl_engine.named_by_the_rules(
            gdl.features(gdl_engine.StateView(state, mover),
                         roles=gdl_engine.ROLES, relaxed=False),
            constants)
    return features


#: Every GDL extractor a player can be built with (#481). Each is
#: audited by the tests below; `features.GDL_EXTRACTORS` must match.
ROYAL_AUDITED = ('gdl_engine', 'gdl_engine+frame')


@pytest.mark.parametrize('name', ROYAL_AUDITED)
@XFAIL_530
def test_royal_chess_gdl_features_see_every_fluent(name):
    from ggp.game import GGPGame

    from lgref.experiments import gdl_engine

    path = os.path.join(ROOT, 'docs', 'gdl', 'integrated.gdl')
    kb = GGPGame.from_file(path)._rules_kb
    engines = _royal_states()
    states = [(gdl_engine.engine_facts(e), e.current_player)
              for e in engines]
    features = _royal_reader(name)

    wanted = declared(kb) - set(ROYAL_NOT_STATE)
    verdicts = audit(states, wanted, features, set(gdl_engine.ROLES))
    _check('royalchess', verdicts)
    assert set(r for r, v in verdicts.items() if v == 'seen') >= wanted


def test_every_royal_not_state_entry_is_declared():
    """An exemption for a relation the description no longer declares
    is stale: it exempts nothing and hides that the rules changed."""
    from ggp.game import GGPGame

    path = os.path.join(ROOT, 'docs', 'gdl', 'integrated.gdl')
    kb = GGPGame.from_file(path)._rules_kb
    assert set(ROYAL_NOT_STATE) <= declared(kb), (
        set(ROYAL_NOT_STATE) - declared(kb))


@pytest.mark.parametrize('name', ROYAL_AUDITED)
def test_royal_chess_features_see_the_hosts_repetition_counts(name):
    """The repetition rule is enforced by the host, not declared by the
    GDL (#421), so the audit above does not ask for it. `gdl_engine`
    adds the host's counts so the evaluation is not blind to them; this
    checks they register: dropping them changes the features."""
    from lgref.experiments import gdl_engine

    read = _royal_reader(name)
    checked = 0
    for engine in _royal_states(count=4):
        state = gdl_engine.engine_facts(engine)
        counts = [t for t in state if t[0] == 'state_repetition_count']
        if not counts:
            continue
        mover = engine.current_player
        assert read(state - set(counts), mover) != read(state, mover)
        checked += 1
    assert checked > 0


def test_the_audit_catches_a_blind_extractor():
    """BITE: an extractor that ignores one relation is reported blind,
    and one that never sees a relation's arguments is too."""
    states = [(frozenset({('cell', '1', 'x'), ('control', 'a')}), 'a'),
              (frozenset({('cell', '2', 'o'), ('control', 'b')}), 'b')]

    def ignores_control(state, _mover):
        return sorted(t for t in state if t[0] != 'control')

    verdicts = audit(states, {'cell', 'control'}, ignores_control,
                     {'a', 'b'})
    assert verdicts == {'cell': 'seen', 'control': 'blind'}

    def counts_only(state, _mover):
        return collections.Counter(t[0] for t in state)

    verdicts = audit(states, {'cell', 'control', 'score'}, counts_only,
                     {'a', 'b'})
    assert verdicts['cell'] == 'seen'
    assert verdicts['score'] == 'not reached'


#: The shipped hand-written Royal Chess evaluation, audited on the
#: engine's own state. It is RECORDED, not endorsed: these are exactly
#: the blind spots #397 replaces it to remove. If one starts being seen,
#: the test says so and the entry comes out.
HAND_WRITTEN_BLIND = {
    'boulder cooldown', 'boulder no-return memory',
    'manipulation freeze', 'invulnerable', 'moved last turn',
    'reactive armed', 'tiny endgame distance counts', 'repetition counts',
}


def test_the_hand_written_evaluation_blind_spots_are_recorded():
    import json

    from lgref.experiments.features import royal_chess_extractor

    with open(os.path.join(ROOT, 'lgref', 'weights',
                           'td_royal_chess.json')) as handle:
        extractor = royal_chess_extractor(json.load(handle))
    blind = _hand_written_blind_spots(extractor)
    assert blind == HAND_WRITTEN_BLIND, (blind ^ HAND_WRITTEN_BLIND)


def _hand_written_blind_spots(extractor):
    """The parts of the engine's state, among those listed below, that
    changing does not change `extractor`'s features."""
    from lgref.experiments.discover import differentials
    from lgref.experiments.fastcopy import clone
    from piece import Bishop, Boulder, Knight

    def feats(engine):
        return differentials(extractor(engine), engine.current_player)

    def pieces(engine, wanted):
        return [engine.board.squares[r][c].piece for r in range(8)
                for c in range(8)
                if engine.board.squares[r][c].piece is not None
                and wanted(engine.board.squares[r][c].piece)]

    def flip(attr, wanted, value=lambda old: not old):
        def change(engine):
            found = pieces(engine, wanted)
            if not found:
                return False
            setattr(found[0], attr, value(getattr(found[0], attr, False)))
        return change

    def counts(engine):
        engine.board.distance_counts[5] = 3

    def history(engine):
        board = engine.board
        board.state_history[board.get_state_hash(engine.current_player)] = 2

    parts = {
        'boulder cooldown': flip('cooldown',
                                 lambda p: isinstance(p, Boulder),
                                 lambda old: 0 if old else 2),
        'boulder no-return memory': flip(
            'last_square', lambda p: isinstance(p, Boulder),
            lambda old: None if old else (3, 3)),
        'manipulation freeze': flip('moved_by_queen',
                                    lambda p: not isinstance(p, Boulder)),
        'invulnerable': flip('invulnerable',
                             lambda p: isinstance(p, Knight)),
        'moved last turn': flip('moved_last_turn',
                                lambda p: not isinstance(p, Boulder)),
        'reactive armed': flip('reactive_armed',
                               lambda p: isinstance(p, Bishop)),
        'tiny endgame distance counts': counts,
        'repetition counts': history,
    }
    blind = set()
    for name, change in parts.items():
        seen = False
        for engine in _royal_states(count=3, seed=9)[::7]:
            copy = clone(engine)
            before = feats(copy)
            if change(copy) is False:
                continue
            if feats(copy) != before:
                seen = True
                break
        if not seen:
            blind.add(name)
    return blind


def test_a_state_identity_is_never_read_as_a_number():
    """REGRESSION: the identities in `state_repetition_count` were bare
    hex digests, and `3e851...` is a number to `float` -- it parsed to
    infinity and the first training run's weights all became NaN within
    one game. An identity must be a symbol."""
    import math

    from lgref.experiments import gdl_engine

    names = [gdl_engine._identity(index) for index in range(20000)]
    for name in names:
        try:
            float(name)
        except ValueError:
            continue
        raise AssertionError('identity {0} reads as a number'.format(name))
    engine = _royal_states(count=1, seed=2)[-1]
    for value in gdl_engine.features(engine).values():
        assert not math.isnan(value) and not math.isinf(value)


# ---- every extractor a player can be built with (#481) --------------
#
# User rule, 2026-12-05: never leave the evaluation blind to anything.
# The audits above prove the GDL features see every fluent; the tests
# below close the three ways a PLAYER could still be blind:
# 1. an extractor name nobody audited;
# 2. a decorrelation drop that throws information away;
# 3. a deliberate ablation (`drop_prefixes`).

#: Every hand-written extractor name, with the blind spots it has
#: (measured by `_hand_written_blind_spots`). RECORDED, not endorsed,
#: like `HAND_WRITTEN_BLIND`: if one starts being seen, the test says so.
HAND_WRITTEN_BLIND_BY_NAME = {
    'legacy': HAND_WRITTEN_BLIND,
    'royal_chess': {'boulder cooldown', 'boulder no-return memory',
                    'repetition counts', 'tiny endgame distance counts'},
    'with_threshold(royal_chess)': {
        'boulder cooldown', 'boulder no-return memory',
        'repetition counts', 'tiny endgame distance counts'},
    'with_presence(royal_chess)': {
        'boulder cooldown', 'boulder no-return memory',
        'repetition counts', 'tiny endgame distance counts'},
}


def test_every_player_extractor_is_audited_or_recorded():
    """A new extractor name cannot reach a player without either a full
    fluent audit or a record of what it cannot see."""
    from lgref.experiments.features import (EXTRACTOR_NAMES,
                                            GDL_EXTRACTORS,
                                            royal_chess_extractor)

    assert set(GDL_EXTRACTORS) == set(ROYAL_AUDITED)
    assert not set(ROYAL_AUDITED) & set(HAND_WRITTEN_BLIND_BY_NAME)
    assert set(EXTRACTOR_NAMES) == (set(ROYAL_AUDITED)
                                    | set(HAND_WRITTEN_BLIND_BY_NAME))
    # ...and the loader knows exactly those names.
    with pytest.raises(ValueError) as refused:
        royal_chess_extractor({'extractor': 'no-such-extractor'})
    for name in EXTRACTOR_NAMES:
        assert repr(name) in str(refused.value)
        royal_chess_extractor({'extractor': name})


@pytest.mark.parametrize('name', sorted(HAND_WRITTEN_BLIND_BY_NAME))
def test_each_hand_written_extractor_has_its_blind_spots_recorded(name):
    from lgref.experiments.features import royal_chess_extractor

    blind = _hand_written_blind_spots(
        royal_chess_extractor({'extractor': name}))
    assert blind == HAND_WRITTEN_BLIND_BY_NAME[name], (
        blind ^ HAND_WRITTEN_BLIND_BY_NAME[name])


def _held_out_vectors(base, games=16, plies=140, seed=481):
    """Differential vectors on positions decorrelation never saw:
    sampled exactly as `features.decorrelate` samples, other seed."""
    from experiments.variants import make_engine
    from lgref.experiments.discover import differentials
    from lgref.experiments.random_play import build

    vectors, rng = [], random.Random(seed)
    for index in range(games):
        engine = make_engine('full', max_turns=400)
        mover = build('random', random.Random(seed * 1000 + index), 0)
        for _ply in range(rng.randint(max(1, plies // 4), plies)):
            turns = engine.get_all_legal_turns()
            if not turns or engine.is_game_over():
                break
            engine.execute_turn(mover.choose_turn(turns, engine))
            vectors.append(differentials(base(engine),
                                         engine.current_player))
    return vectors


def _unrecoverable(dropped, vectors):
    """The dropped columns that are NOT an exact affine function of a
    kept column on `vectors` -- information the drop threw away. A
    column that never varies on `vectors` cannot be checked, so it is
    reported too: the sample must be big enough to test every drop."""
    from lgref.experiments.replicate import dependent_columns

    dropped = set(dropped)
    partners = collections.defaultdict(set)
    for first, second, _slope in dependent_columns(vectors):
        partners[first].add(second)
        partners[second].add(first)
    lost = []
    for name in sorted(dropped):
        column = [v.get(name, 0.0) for v in vectors]
        if max(column) == min(column) or not partners[name] - dropped:
            lost.append(name)
    return lost


@pytest.mark.parametrize('name', ROYAL_AUDITED)
def test_a_gdl_extractor_is_trained_on_every_column(name):
    """#490: the trainer drops NOTHING from a GDL extractor. Exactly as
    `tools/train_royal_chess.py` calls it."""
    from experiments.variants import make_engine
    from lgref.experiments import gdl_engine
    from lgref.experiments.features import training_columns

    base = (gdl_engine.frame_features if name == 'gdl_engine+frame'
            else gdl_engine.features)
    filtered, dropped = training_columns(name, base, make_engine)
    assert dropped == [] and filtered is base


def test_sample_drops_are_refuted_by_a_larger_sample():
    """WHY #490 keeps every column, kept as a measurement. Decorrelation
    drops one column of each pair that is affinely dependent ON ITS
    SAMPLE. On a larger held-out sample some of those drops are no
    longer an exact affine function of any kept column: the drop made
    the player blind to a rare position (a promoted queen breaks the
    `queen_form` dependency; a captured bishop the
    `captured_friendly@0=bishop` one). If this ever passes with nothing
    lost, sample drops may be safe again and #490 can be revisited."""
    from experiments.variants import make_engine
    from lgref.experiments import gdl_engine
    from lgref.experiments.features import decorrelate

    base = gdl_engine.features
    _filtered, dropped = decorrelate(base, make_engine)
    assert dropped
    lost = _unrecoverable(dropped, _held_out_vectors(base, games=64))
    assert 'queen_form' in lost, lost


def test_a_drop_that_loses_information_is_caught():
    """BITE: dropping a column that is NOT redundant -- the pawn count --
    is reported."""
    from experiments.variants import make_engine
    from lgref.experiments import gdl_engine
    from lgref.experiments.features import decorrelate

    base = gdl_engine.features
    _filtered, dropped = decorrelate(base, make_engine)
    vectors = _held_out_vectors(base)
    assert _unrecoverable(list(dropped) + ['cell@2=pawn'],
                          vectors) == ['cell@2=pawn']


@pytest.mark.parametrize('name', ROYAL_AUDITED)
def test_a_gdl_extractor_may_not_be_ablated(name):
    """`drop_prefixes` would blind the evaluation to a whole family of
    features, so the loader refuses it for the GDL extractors."""
    from lgref.experiments.features import royal_chess_extractor

    with pytest.raises(ValueError, match='blind'):
        royal_chess_extractor({'extractor': name,
                               'drop_prefixes': ['cell']})
    royal_chess_extractor({'extractor': name, 'drop_prefixes': []})


def test_the_trainer_refuses_to_ablate_a_gdl_extractor(tmp_path):
    """`--lean` with `--gdl` stops before any training: the loader would
    refuse the payload anyway, so hours of training would be wasted."""
    import subprocess

    out = tmp_path / 'weights.json'
    done = subprocess.run(
        [sys.executable, os.path.join(ROOT, 'tools', 'train_royal_chess.py'),
         '1', str(out), '1', '1', '--gdl', '--lean'],
        capture_output=True, text=True, timeout=120, cwd=ROOT)
    assert done.returncode != 0
    assert '#481' in done.stderr
    assert not out.exists()


# --- WHOSE IS IT (#483) ---------------------------------------------------
#
# The audit above asks whether a fluent is SEEN. It cannot ask whether it
# is seen as the right side's: a fluent that names no role is credited to
# the side to move, and `queen_form(b,1,rook)` read that way gave the same
# features whether the queen on b1 was white's or black's. The audit passed
# while no learner could price a transformation for the side that made it.


def _place_owners(state, roles):
    """`{place: role}` from the state's owned fluents: the arguments
    before a fluent's role argument, when there are any. Written here
    independently of `gdl.located_owners`, so the test is not the code
    checking itself."""
    places = {}
    for term in state:
        args = [str(a) for a in term[1:]]
        at = [i for i, a in enumerate(args) if a in roles]
        if len(at) == 1 and at[0] >= 1:
            places.setdefault(tuple(args[:at[0]]), set()).add(
                (term, at[0]))
    return places


def ownership_audit(states, features, roles, instances=8):
    """`{relation: 'sees owner' | 'BLIND TO OWNER'}` for every role-less
    fluent that names the place of a role's piece.

    THE PROPERTY: swapping the owner of the piece on the named place, and
    nothing else, must change the features DIFFERENTLY with the fluent
    present than without it. If the change is the same either way, the
    fluent's columns do not depend on whose piece it describes.
    """
    roles = set(roles)
    other = {r: sorted(roles - {r})[0] for r in roles}

    def delta(before, after):
        keys = set(before) | set(after)
        return {k: after.get(k, 0) - before.get(k, 0) for k in keys
                if after.get(k, 0) != before.get(k, 0)}

    verdicts, tried = {}, collections.Counter()
    for state, mover in states:
        state = frozenset(state)
        places = _place_owners(state, roles)
        for fluent in sorted(state, key=repr):
            args = [str(a) for a in fluent[1:]]
            if any(a in roles for a in args):
                continue
            relation = str(fluent[0])
            if tried[relation] >= instances or verdicts.get(relation) \
                    == 'sees owner':
                continue
            for size in sorted(set(len(p) for p in places)):
                for offset in range(len(args) - size + 1):
                    held = places.get(tuple(args[offset:offset + size]))
                    if not held or len(held) != 1:
                        continue
                    (piece, at), = held
                    swapped = tuple(piece[:1 + at]) + (
                        other[str(piece[1 + at])],) + tuple(piece[2 + at:])
                    moved = (state - {piece}) | {swapped}
                    with_it = delta(features(state, mover),
                                    features(moved, mover))
                    without = delta(features(state - {fluent}, mover),
                                    features(moved - {fluent}, mover))
                    tried[relation] += 1
                    verdicts[relation] = ('sees owner' if with_it != without
                                          else 'BLIND TO OWNER')
                    break
                if relation in verdicts and verdicts[relation] == \
                        'sees owner':
                    break
    return verdicts


def _royal_ownership_states(count=6, seed=11):
    from lgref.experiments import gdl_engine

    return [(gdl_engine.engine_facts(e), e.current_player)
            for e in _royal_states(count=count, seed=seed)]


#: The role-less Royal Chess fluents that name a piece's square and are
#: reached by `_royal_ownership_states`. A relation leaving this set means
#: the sample stopped reaching it, and the test would then pass without
#: looking -- so the set is checked, not just iterated.
ROYAL_LOCATED = {'queen_form', 'queen_royal', 'invulnerable',
                 'manipulation_freeze', 'reactive_armed',
                 'spatial_move_last_turn', 'boulder_last'}


@pytest.mark.parametrize('name', ROYAL_AUDITED)
def test_royal_chess_features_see_whose_piece_a_fluent_describes(name):
    """#483: `queen_form`, `queen_royal`, `invulnerable`,
    `manipulation_freeze`, `reactive_armed`, ... name a square, and the
    piece there has an owner. Every player extractor must tell the
    owners apart."""
    from lgref.experiments import gdl_engine

    verdicts = ownership_audit(_royal_ownership_states(),
                               _royal_reader(name), gdl_engine.ROLES)
    assert ROYAL_LOCATED <= set(verdicts), (
        'the sample no longer reaches {0}'.format(
            sorted(ROYAL_LOCATED - set(verdicts))))
    blind = sorted(r for r, v in verdicts.items() if v != 'sees owner')
    assert not blind, 'blind to whose piece these describe: {0}'.format(
        blind)


def test_the_ownership_audit_catches_an_owner_blind_extractor():
    """The audit must FAIL the extractor #483 fixed: the same features
    without the columns `gdl.located_owners` adds. Otherwise the test
    above could pass by not looking."""
    from lgref.experiments import gdl_engine

    plain = _royal_reader('gdl_engine')

    def owner_blind(state, mover):
        return {k: v for k, v in plain(state, mover).items()
                if not k[1].startswith(gdl.LOCATED)}

    verdicts = ownership_audit(_royal_ownership_states(), owner_blind,
                               gdl_engine.ROLES)
    assert ROYAL_LOCATED <= {r for r, v in verdicts.items()
                             if v == 'BLIND TO OWNER'}


def test_located_ownership_adds_nothing_to_games_without_such_fluents():
    """General over the description: a game with no role-less fluent
    naming an owned place gets no `Of:` column, so its features are
    exactly what they were. Checked on every perfect-information game
    the audit covers, with and without inferred ownership."""
    from lgref.experiments.gdl_engine import StateView

    for name in GDL_GAMES:
        path = catalog.game_path(name)
        game0, states = _gdl_states(path, games=2, plies=20)
        inferred = gdl.infer_ownership(lambda: gdl.load(path), games=3,
                                       plies=20)
        for ownership in ({}, inferred):
            for state, mover in states:
                found = [k for k in gdl.features(
                    StateView(state, mover), roles=game0.roles,
                    ownership=ownership) if k[1].startswith(gdl.LOCATED)]
                assert not found, (name, found[:3])


def test_located_owners_on_hand_built_states():
    """Small states whose right answer is known by hand."""
    roles = {'red', 'blue'}

    def found(state, ownership=None):
        flat = [gdl._flatten(t) for t in sorted(state, key=repr)]
        return sorted((o, n) for o, n, _a in
                      gdl.located_owners(flat, roles, ownership or {}))

    piece = [('cell', 'a', '1', 'red', 'p'), ('cell', 'c', '3', 'blue', 'p')]
    # One place named: credited to the owner of the piece there.
    assert found(piece + [('mark', 'a', '1', 'hot')]) == [
        ('red', 'Of:mark^0')]
    # Two places in one fluent: one copy per place, each its owner's.
    assert found(piece + [('link', 'a', '1', 'c', '3')]) == [
        ('blue', 'Of:link^2'), ('red', 'Of:link^0')]
    # An empty place, a shared quantity, a fluent naming a role: nothing.
    assert found(piece + [('mark', 'b', '2', 'hot'), ('pile', '5'),
                          ('score', 'red', '3')]) == []
    # A place held by both roles at once is ambiguous: nobody.
    assert found(piece + [('cell', 'a', '1', 'blue', 'q'),
                          ('mark', 'a', '1', 'hot')]) == []
    # A role in FIRST position keys no place (`control(red)`).
    assert found([('control', 'red'), ('mark', 'x')]) == []
    # A constant bound to a role (`infer_ownership`) keys a place too.
    assert found([('cell', '2', '2', 'x'), ('glow', '2', '2')],
                 {'x': 'red'}) == [('red', 'Of:glow^0')]


def test_located_columns_are_additions_beside_the_shared_ones():
    """The shared column stays exactly as it was, and the owner's copy
    is added under its own name."""
    from lgref.experiments.gdl_engine import StateView

    state = frozenset([('cell', 'a', '1', 'red', 'p'),
                       ('cell', 'c', '3', 'blue', 'p'),
                       ('mark', 'a', '1', 'hot')])
    counts = gdl.features(StateView(state, 'blue'), roles=['red', 'blue'],
                          relaxed=False)
    assert counts[('blue', 'mark')] == 1            # shared: the mover's
    assert counts[('blue', 'mark@2=hot')] == 1
    assert counts[('red', 'Of:mark^0')] == 1        # added: the owner's
    assert counts[('red', 'Of:mark^0@2=hot')] == 1
    assert counts[('red', 'Of:mark^0@0=a')] == 1
    assert not any(k[1].startswith('Of:') for k in counts
                   if k[0] == 'blue')


@pytest.mark.parametrize('name', ROYAL_AUDITED)
def test_decorrelation_keeps_every_ownership_column(name):
    """#483's columns are never dropped, and the drops among the other
    columns are exactly what they were before the columns existed: the 25
    recorded in the frame_w71 and gdl_w71 payloads.

    Without the exemption, decorrelation dropped 80-111 `Of:` columns on
    dependencies its 16-game sample showed and a 48-game sample breaks,
    and the #482 held-out check of the drops failed."""
    from experiments.variants import make_engine
    from lgref.experiments import gdl_engine
    from lgref.experiments.features import decorrelate

    base = (gdl_engine.frame_features if name == 'gdl_engine+frame'
            else gdl_engine.features)
    _filtered, dropped = decorrelate(base, make_engine)
    assert not [d for d in dropped if d.startswith(gdl.LOCATED)]
    assert dropped == [
        'boulder_at', 'boulder_at@0=intersection',
        'captured_friendly@0=bishop', 'captured_friendly@0=king',
        'captured_friendly@0=queen', 'cell@2=none', 'queen_form',
        'queen_form@0=a', 'queen_form@0=b', 'queen_form@0=c',
        'queen_form@0=d', 'queen_form@0=e', 'queen_form@0=f',
        'queen_form@0=g', 'queen_form@0=h', 'queen_form@1',
        'queen_form@1is1', 'queen_form@1is2', 'queen_form@1is3',
        'queen_form@1is4', 'queen_form@1is5', 'queen_form@1is6',
        'queen_form@1is7', 'queen_form@1is8',
        'state_repetition_count@1']
