"""GDL-III is read, and GDL-I and GDL-II are read exactly as before.

Issue #280. Two claims, and the second is the one that matters more.

1. GDL-III's `knows` means what Thielscher's semantics say it means. The
   test game is the paper's own worked example, Muddy Children with two
   children (IJCAI 2017, Example 1), and the knowledge states are the
   ones printed in the paper.

2. NOTHING ELSE CHANGED. The proof was declared before the code was
   written. Everything the reader produces for the GDL-I and GDL-II
   games was fingerprinted on the UNCHANGED code: parsed forms, clause
   nodes, clause-graph edges, the cluster partition and its language
   verdicts, and seeded playouts recording legal moves, terminal, goals,
   the mover and `gdl.features`. Those fingerprints are pinned below and
   must still match. A fingerprint is a hash of the full output, so any
   difference at all fails it, not just a difference somebody thought
   to check.

   Regenerate a fingerprint only for a change that is MEANT to alter
   that game's reading, and say so in the commit.
"""

import hashlib
import os
import pickle
import random
import sys

import pytest

HERE = os.path.dirname(__file__)
REPO = os.path.join(HERE, '..', '..')
sys.path.insert(0, os.path.join(REPO, 'src'))

from ggp import dialect  # noqa: E402
from ggp.epistemic import CircularKnowledge  # noqa: E402
from ggp.game import GGPGame  # noqa: E402
from ggp.resolver import Resolver  # noqa: E402

from lgref.experiments.gdl import GdlGame, features  # noqa: E402
from lgref.identify.clauses import load  # noqa: E402
from lgref.identify.cluster import calibrate_resolution, cluster  # noqa
from lgref.identify.graph import ClauseGraph  # noqa: E402
from lgref.identify.language import (  # noqa: E402
    RULE, UNDETERMINED, classify_all, undefined_predicates)

GAMES = os.path.join(HERE, '..', 'identify', 'testgames')
PATHS = {
    'royal': os.path.join(REPO, 'docs', 'gdl', 'integrated.gdl'),
    'nim': os.path.join(GAMES, 'nim.gdl'),
    'corridor': os.path.join(GAMES, 'corridor.gdl'),
    'tictactoe': os.path.join(GAMES, 'tictactoe.gdl'),
    'montyhall': os.path.join(GAMES, 'montyhall.gdl'),
    'muddychildren': os.path.join(GAMES, 'muddychildren.gdl'),
}

#: Captured on commit 0a68ca0, BEFORE any #280 code existed, and checked
#: stable across PYTHONHASHSEED values.
# The `rules` hashes of nim, corridor and montyhall were re-recorded by
# #314, which orders clustering by statement position instead of by an
# id carrying the predicate's name. Forms, nodes, edges and play traces
# are unchanged; the partitions differ only in tie-breaks (nim's
# symmetric `succ` facts swap clusters, one corridor `at` moves from
# shared to owned, two montyhall `legal` statements trade places), and
# every validation ARI is unchanged.
#
# The `royal` record was re-recorded by #389, which CHANGED the Royal
# Chess description (the Tiny Endgame limit now filters `legal` by each
# turn's resulting royal distance), so its forms, nodes and edges are
# new by design. Its play trace was checked state by state against the
# old description: the states, legal moves and terminal flags of all six
# recorded plies are identical; only `features`, whose rule
# relaxations read the description's clauses, differ (the old
# tiny-endgame `lost` clause is gone and the new `royal_at` clauses
# appear). #421 re-recorded forms, nodes and edges again when it removed
# the inert repetition sketch; the trace hash, features included, is
# unchanged. #425 (boulder-move transitions) re-recorded them once more;
# the trace, which makes no boulder move, is unchanged. So did #427
# (captured_friendly), with the trace unchanged again.
# #429 re-recorded forms, nodes and edges (trace unchanged).
# #431 re-recorded forms, nodes and edges (trace unchanged).
# #430 re-recorded forms, nodes and edges (trace unchanged).
# #432 re-recorded forms, nodes and edges (trace unchanged).
# #450 re-recorded all four: the description now states the Repetition
# Rule, every transition stated once as after(F, ROLE, MOVE) (option A),
# so its forms, nodes and edges change, and every state in the trace
# carries its state_repetition_count facts.
# #539 re-recorded forms, nodes and edges (trace unchanged): the
# description states the Tiny Endgame activation (772 statements).
# #570 re-recorded forms, nodes and edges (trace unchanged): promotions
# join turn_squares and capture_turn (776 statements).
# #664 re-recorded forms, nodes and edges (trace unchanged): "just
# moved" counts in the repetition state only when it changes a legal
# turn (780 statements).
# #666 re-recorded all four (782 statements): an armed bishop counts only
# if it can capture, and White's first turn is a state of its own. The
# trace changes only in the name of that first state (`first` for `yes`):
# in the repetition counts, and in the feature columns that count this
# name. Moves, endings and goals are the same.
# #667 re-recorded forms, nodes and edges (trace unchanged): two states
# are the same when they are functionally equivalent (803 statements).
# #669 the same: a bishop has a move only if a free square is safe (812).
# #579 re-recorded nim, corridor and tictactoe: their descriptions gained
# the missing goal values (every role has one at every end), so forms,
# nodes, edges and rules change by design. The old descriptions
# reproduce the old records exactly. Each trace was compared component
# by component (states, legal moves, terminal flags, goals, mover,
# feature columns) between the old and new descriptions: Nim's and
# Corridor's are identical (the engine read a missing goal as 0, which
# is now stated), and tic-tac-toe's differ only in the goals of its two
# full-board draws, 0/0 before and 50/50 now: the fix itself.
# #663 re-recorded forms, nodes and edges of royal, and forms, nodes, edges
# and rules of corridor: both descriptions became valid GDL. Both traces
# are unchanged: the same play and the same features.
BEFORE = {
    'royal': {'forms': '9866b65c97415c2f', 'nodes': 'cba88d86de7b2155',
              'edges': '5154e21eac33b5ca', 'trace': 'affadda22bb612fc',
              'trace_len': 6},
    'nim': {'forms': '4651b915bfd8e50f', 'nodes': '33032fe924128474',
            'edges': 'c41602a2a0716765', 'rules': '98aa64dd1eb230ed',
            'trace': 'bfb4c4dd00023f87', 'trace_len': 27},
    'corridor': {'forms': 'd7f1407b2861a26e', 'nodes': 'ad4e4881a1ea6651',
                 'edges': 'b0aab7e7bb8d83e9', 'rules': 'eb9d965f3c36e3b5',
                 'trace': '17284403f102be02', 'trace_len': 76},
    'tictactoe': {'forms': '7dd5abef8ecb8dd3', 'nodes': '741fc1e61b90c69b',
                  'edges': '913930f724da0f27', 'rules': '674f7ddf20047ae7',
                  'trace': 'a1c14622e19afb97', 'trace_len': 55},
    'montyhall': {'forms': '931f8c596c26ea12', 'nodes': 'b7f2155a546f789c',
                  'edges': 'fb60b1037f902417', 'rules': 'c49b8914f1f08495',
                  'trace': 'c92052342be22b66', 'trace_len': 24},
}


def _hash(obj):
    return hashlib.sha256(repr(obj).encode()).hexdigest()[:16]


def _node_signature(n):
    """Every attribute that existed before #280, in a stable order."""
    return (n.node_id, n.kind, n.head_kind, n.arity,
            sorted(n.body_predicates), sorted(n.fluents_read),
            sorted(n.fluents_written), sorted(n.actions_read),
            n.action_type, sorted(n.piece_types), sorted(n.negated_goals),
            n.terminal_dependency, n.generic_effect,
            sorted(n.action_subjects))


_LATER_EDGE_TYPES = ('co_use',)


def _earlier_columns(counts):
    """The feature columns that existed when these records were taken.

    Columns added later are left out, so the records still prove that
    every column the old reader produced is produced exactly as before:
    #483 added the `Of:` columns (a role-less fluent credited to the
    owner of the place it names), BESIDE the shared ones."""
    from lgref.experiments.gdl import LOCATED

    return {k: v for k, v in counts.items()
            if not str(k[1]).startswith(LOCATED)}


def fingerprint(name):
    path = PATHS[name]
    record = {}
    with open(path) as handle:
        record['forms'] = _hash(GGPGame._parse_any_dialect(handle.read()))
    nodes = load(path)
    record['nodes'] = _hash([_node_signature(n) for n in nodes])
    graph = ClauseGraph(nodes)
    # An edge type added after these records were taken is left out
    # while it is EMPTY, so the records still prove that every edge the
    # old reader built is built exactly as before (#321 added `co_use`,
    # which only a play trace fills).
    record['edges'] = _hash({k: sorted(v) for k, v in graph.edges.items()
                             if v or k not in _LATER_EDGE_TYPES})
    if name != 'royal':
        resolution = calibrate_resolution(graph, seed=0)
        rules, _dropped = cluster(graph, resolution=resolution, seed=0)
        kinds = classify_all(nodes, rules)
        record['rules'] = _hash(sorted(
            (sorted(r.clause_ids), sorted(r.shared_clause_ids),
             kinds[r.rule_id]) for r in rules))
    trace = []
    for seed in range(2 if name == 'royal' else 6):
        rng = random.Random(seed)
        ggp = GGPGame.from_file(path)
        game = GdlGame(ggp, host=True)     # the referee's trace (#447)
        for _ply in range(3 if name == 'royal' else 30):
            legal = {r: sorted(ggp.legal_moves(r), key=repr)
                     for r in ggp.roles}
            terminal = ggp.is_terminal()
            goals = {r: ggp.goal(r) for r in ggp.roles}
            trace.append((sorted(ggp.state, key=repr), legal, terminal,
                          goals, game.current_player,
                          sorted(_earlier_columns(features(game)).items(),
                                 key=repr)))
            if terminal or any(not v for v in legal.values()):
                break
            ggp.step({r: rng.choice(v) for r, v in legal.items()})
    record['trace'] = _hash(trace)
    record['trace_len'] = len(trace)
    return record


# ---- 2. nothing else changed --------------------------------------------

@pytest.mark.parametrize('name', sorted(BEFORE))
def test_gdl_i_and_ii_are_read_exactly_as_before(name):
    assert fingerprint(name) == BEFORE[name]


@pytest.mark.parametrize('name', ['royal', 'nim', 'tictactoe', 'montyhall'])
def test_gdl_i_and_ii_never_touch_the_epistemic_path(name):
    """The guarantee is structural, not only measured: no history is
    recorded and the plain resolver is used, so search speed on these
    games cannot have changed either."""
    game = GGPGame.from_file(PATHS[name])
    assert game._knowledge is None
    assert type(game._resolver(game._state_kb())) is Resolver
    moves = {r: game.legal_moves(r)[0] for r in game.roles}
    game.step(moves)
    assert game.history == ()


# ---- dialect detection --------------------------------------------------

@pytest.mark.parametrize('name, expected', [
    ('royal', dialect.GDL_I), ('nim', dialect.GDL_I),
    ('corridor', dialect.GDL_I), ('tictactoe', dialect.GDL_I),
    ('montyhall', dialect.GDL_II), ('muddychildren', dialect.GDL_III)])
def test_the_dialect_is_read_from_the_description(name, expected):
    assert GGPGame.from_file(PATHS[name]).dialect == expected


def test_random_alone_or_sees_alone_makes_gdl_ii():
    assert dialect.detect([('role', 'random')]) == dialect.GDL_II
    assert dialect.detect([('<=', ('sees', '?r', 'x'), ('role', '?r'))]) \
        == dialect.GDL_II
    assert dialect.detect([('role', 'white')]) == dialect.GDL_I
    negated = ('<=', 'terminal', ('not', ('knows', 'p')))
    assert dialect.detect([negated]) == dialect.GDL_III


# ---- GDL-II: percepts ---------------------------------------------------

def test_monty_hall_tells_the_candidate_only_the_opened_door():
    game = GGPGame.from_file(PATHS['montyhall'])
    first = {'random': ('hide_car', '1'), 'candidate': ('choose', '2')}
    assert game.percepts('candidate', first) == frozenset()
    game.step(first)
    opened = {'random': ('open_door', '3'), 'candidate': 'noop'}
    assert game.legal_moves('random') == [('open_door', '3')]
    assert game.percepts('candidate', opened) == {('opened', '3')}
    assert game.percepts('random', opened) == frozenset()


def test_monty_hall_switching_wins_two_thirds():
    """The known answer, computed by exhausting the game: a check on the
    GDL-II file, not on any player."""
    wins = {'stay': 0, 'switch': 0}
    total = 0
    for car in '123':
        for choice in '123':
            for final in ('noop', 'switch'):
                game = GGPGame.from_file(PATHS['montyhall'])
                game.step({'random': ('hide_car', car),
                           'candidate': ('choose', choice)})
                door = game.legal_moves('random')[0]
                game.step({'random': door, 'candidate': 'noop'})
                game.step({'random': 'noop', 'candidate': final})
                assert game.is_terminal()
                key = 'switch' if final == 'switch' else 'stay'
                wins[key] += game.goal('candidate') == 100
            total += 1
    assert (wins['stay'], wins['switch'], total) == (3, 6, 9)


# ---- 1. GDL-III: the paper's worked example -----------------------------

CHILDREN = ('ann', 'bob')


def _known(game):
    return {(c, d) for c in CHILDREN for d in CHILDREN
            if game.knows(c, ('isMuddy', d))}


def _announce(game):
    moves = {c: game.legal_moves(c) for c in CHILDREN}
    assert all(len(m) == 1 for m in moves.values()), moves
    said = {c: m[0][1] for c, m in moves.items()}
    game.step(dict({c: m[0] for c, m in moves.items()}, random='noop'))
    return said


def _muddy(a, b):
    game = GGPGame.from_file(PATHS['muddychildren'])
    game.step({'random': ('muddy', a, b), 'ann': 'noop', 'bob': 'noop'})
    return game


@pytest.mark.parametrize('a, b, after_one, after_two', [
    # Thielscher 2017, Example 1: K_01.NN, K_11.NN, K_10.NN, K_11.NN.NN
    ('0', '1', {('ann', 'bob'), ('bob', 'bob')},
     {('ann', 'bob'), ('bob', 'bob')}),
    ('1', '1', {('ann', 'bob'), ('bob', 'ann')},
     {('ann', 'ann'), ('ann', 'bob'), ('bob', 'ann'), ('bob', 'bob')}),
    ('1', '0', {('ann', 'ann'), ('bob', 'ann')},
     {('ann', 'ann'), ('bob', 'ann')}),
])
def test_muddy_children_knowledge_matches_the_paper(a, b, after_one,
                                                    after_two):
    game = _muddy(a, b)
    # "Nothing is observed as a direct consequence of this choice."
    assert _known(game) == set()
    assert _announce(game) == {'ann': 'no', 'bob': 'no'}
    assert _known(game) == after_one
    _announce(game)
    assert _known(game) == after_two
    assert game.is_terminal()


def test_knowledge_decides_legality():
    """`legal(C, say(yes)) :- knows(C, isMuddy(C))` -- before #280 the
    reader treated `knows` as an undefined predicate, so nobody could
    ever say yes."""
    game = _muddy('0', '1')
    _announce(game)
    assert game.legal_moves('bob') == [('say', 'yes')]
    assert game.legal_moves('ann') == [('say', 'no')]


def test_the_one_muddy_child_wins_and_the_other_learns_by_elimination():
    game = _muddy('0', '1')
    _announce(game)
    said = _announce(game)
    assert said == {'ann': 'no', 'bob': 'yes'}
    # ann is clean and, hearing bob say yes, knows it.
    assert game.knows('ann', ('isClean', 'ann'))
    assert {r: game.goal(r) for r in game.roles} == {
        'ann': 100, 'bob': 100, 'random': 0}


def test_nested_knowledge_through_an_auxiliary_predicate():
    """`knows(ann, knowsOwn(bob))`: ann knows that bob knows his state."""
    game = _muddy('1', '1')
    _announce(game)
    assert not game.knows('ann', ('knowsOwn', 'bob'))
    _announce(game)
    assert game.knows('ann', ('knowsOwn', 'bob'))


def test_common_knowledge_is_the_closure_over_every_role():
    game = GGPGame.from_file(PATHS['muddychildren'])
    assert not game.knows(None, 'someMuddy')
    game = _muddy('0', '1')
    # Every random move muddies someone, and the rules are common
    # knowledge, so this is known to all before anything is seen.
    assert game.knows(None, 'someMuddy')
    _announce(game)
    # Both children know bob is muddy, yet it is NOT common knowledge:
    # 01.NN ~ann 11.NN ~bob 10.NN, and bob is clean in 10.
    assert {('ann', 'bob'), ('bob', 'bob')} <= _known(game)
    assert not game.knows(None, ('isMuddy', 'bob'))


def test_knows_with_variables_finds_every_known_instance():
    game = _muddy('1', '0')
    _announce(game)
    resolver = game._resolver(game._state_kb())
    found = sorted(b['?c'] for b in resolver.query(
        ('knows', '?c', ('isMuddy', 'ann'))))
    assert found == ['ann', 'bob', 'random']


def test_circular_knowledge_is_refused_not_looped():
    text = '\n'.join([
        'role(a)',
        'init(s)',
        'legal(a,go) :- true(s)',
        'p :- ~knows(a,p)',
        'terminal :- p',
        'goal(a,0)',
    ])
    game = GGPGame(text)
    with pytest.raises(CircularKnowledge):
        game.is_terminal()


def test_a_gdl_iii_game_survives_both_ways_of_copying():
    """`GdlGame.copy` deep-copies and the search's fast copy pickles;
    both must keep the history, and deepcopy shares the model."""
    import copy

    game = _muddy('1', '1')
    clone = copy.deepcopy(game)
    assert clone._knowledge is game._knowledge
    assert clone.history == game.history
    pickled = pickle.loads(pickle.dumps(game))  # nosec B301: what this test pickled itself
    assert pickled.history == game.history
    assert _known(pickled) == _known(game) == set()


# ---- the LGREF clause reader --------------------------------------------

def test_knows_is_a_keyword_not_an_undefined_predicate():
    nodes = load(PATHS['muddychildren'])
    assert 'knows' not in undefined_predicates(nodes)
    assert all('knows' not in n.body_predicates for n in nodes)
    yes = [n for n in nodes if n.head_kind == 'legal'
           and n.raw[1][2] == ('say', 'yes')]
    assert yes and all('isMuddy' in n.body_predicates for n in yes)


def test_knowledge_is_state_dependent_for_rule_identification():
    nodes = load(PATHS['muddychildren'])
    graph = ClauseGraph(nodes)
    rules, _dropped = cluster(
        graph, resolution=calibrate_resolution(graph, seed=0), seed=0)
    kinds = classify_all(nodes, rules)
    by_clause = {c: kinds[r.rule_id] for r in rules for c in r.clause_ids}
    knowing = [n.node_id for n in nodes if n.knowledge_read]
    assert knowing
    for clause in knowing:
        if clause in by_clause:
            assert by_clause[clause] == RULE
    assert UNDETERMINED not in set(kinds.values())
