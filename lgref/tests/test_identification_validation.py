"""The Phase 1 gate: identification must beat cheaper alternatives.

Rule identification is validated on games whose boundaries a human can
state with certainty, BEFORE it is trusted on Royal Chess — where nobody
knows the right answer and a plausible-looking cluster list is
indistinguishable from a correct one.

The baselines are the point. A method that cannot beat grouping by shared
name tokens has not earned its complexity, and this suite exists to say
so out loud rather than let the method pass on plausibility.
"""

import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'src'))

from lgref.identify.clauses import load
from lgref.identify.validate import (evaluate, lgref_assignment,
                                     baseline_name_similarity,
                                     baseline_trace_only,
                                     pairwise_scores)
from lgref.identify.testgames.ground_truth import (
    GAMES, SPLITS, expected_partition)

HERE = os.path.dirname(os.path.abspath(__file__))
GAME_DIR = os.path.join(HERE, '..', 'identify', 'testgames')

#: #530: LGREF must give the same answer on logically equivalent GDL. The
#: official description's transitions are written once as
#: after(F, ROLE, MOVE) (#450, option A), which changes what this
#: component finds. Strict: the test fails loudly once it is fixed.
XFAIL_530 = pytest.mark.xfail(
    strict=True,
    reason='#530: equivalent GDL (option A transitions, #450) changes this')


def _load(game):
    return load(os.path.join(GAME_DIR, game + '.gdl'))


def _production(nodes):
    """The resolution the CLI uses on a description (#315). The gate
    used to score every game at the raw default of 1.0 while Royal Chess
    was analysed at the calibrated resolution, so the number validated
    was not the procedure that ran."""
    from lgref.identify.graph import ClauseGraph
    from lgref.identify.protocol import DEFAULT, resolution_for
    return resolution_for(DEFAULT, ClauseGraph(nodes))


#: Results the method does not reach, recorded as STRICT expected
#: failures rather than hidden by a lowered floor or a narrowed scope:
#: if a later change fixes one, the test fails until this entry goes.
#: Measured at the production resolution (#315; docs/lgref-validation.md).
KNOWN_FAILURES = {
    ('baseline', 'dropthree'): 'ARI 0.707 against the name-token 0.747',
    ('baseline', 'montyhall'): 'ARI 0.285 against the name-token 0.314',
    ('floor', 'montyhall'): 'ARI 0.285, below the 0.60 floor',
}


def _known(kind, games):
    return [pytest.param(g, marks=pytest.mark.xfail(
        strict=True, reason=KNOWN_FAILURES[(kind, g)]))
        if (kind, g) in KNOWN_FAILURES else g for g in games]


def _score(game, method=lgref_assignment, **kw):
    nodes = _load(game)
    if method is lgref_assignment and 'resolution' not in kw:
        kw['resolution'] = _production(nodes)
    predicted = method(nodes, **kw)
    return pairwise_scores(predicted, expected_partition(game, nodes),
                           [n.node_id for n in nodes])


# ---- the gate ------------------------------------------------------------

@pytest.mark.parametrize('game', _known('baseline', sorted(GAMES)))
def test_identification_beats_the_name_similarity_baseline(game):
    """The cheapest plausible method groups clauses by shared head-name
    tokens. Structure must beat it or the graph is not earning its keep.

    It did NOT, at first: tic-tac-toe scored ARI 0.439 against the
    baseline's 0.659, because hub fluents wired every rule together
    through temporal edges, and because clauses defining one predicate
    had no edge between them at all. Both were real defects this test
    surfaced.
    """
    nodes = _load(game)
    expected = expected_partition(game, nodes)
    ids = [n.node_id for n in nodes]

    ours = pairwise_scores(
        lgref_assignment(nodes, resolution=_production(nodes)), expected,
        ids)
    theirs = pairwise_scores(baseline_name_similarity(nodes), expected, ids)

    assert ours['ari'] > theirs['ari'], (
        f'{game}: identification ARI {ours["ari"]:.3f} does not beat the '
        f'name-similarity baseline {theirs["ari"]:.3f}')


#: Games the method was developed against. The floor below applies to
#: these ONLY. A held-out game that must clear a floor is a tuning
#: target, which is the one thing a held-out game must not be -- so its
#: score is RECORDED by the test after this one and gates nothing.
DEVELOPED_ON = tuple(sorted(SPLITS['dev'] + SPLITS['validation']))


@pytest.mark.parametrize('game', _known('floor', DEVELOPED_ON))
def test_identification_reaches_a_usable_agreement_level(game):
    """A ratchet on absolute quality, not just relative.

    Beating a weak baseline is not enough: the partition has to be
    usable. Measured at the time of writing: tic-tac-toe ARI 0.687,
    nim 0.753. The floor sits below both so it cannot flake, and should
    be raised as identification improves — never lowered to pass.

    SCOPED TO THE DEVELOPMENT GAMES. It used to run over every game, so
    adding the held-out `corridor` made the suite fail at ARI 0.378 --
    and the two ways to "fix" that were to lower the floor (hiding the
    result) or to develop against the held-out game (destroying it).
    Neither is acceptable, so the floor now covers what it was always
    about: the games the method was built on.
    """
    scores = _score(game)
    assert scores['ari'] >= 0.60, (
        f'{game}: ARI {scores["ari"]:.3f} below the 0.60 floor')
    assert scores['f1'] >= 0.70


@pytest.mark.parametrize('game', sorted(SPLITS['test']))
def test_the_held_out_game_is_measured_and_not_gated(game):
    """The held-out result, recorded rather than required.

    THE FIRST MEASUREMENT OF THE HARD CASE, and it is much worse than
    the separable games:

        tic-tac-toe  ARI 0.687   separable rules, no sharing
        nim          ARI 0.753   separable rules, no sharing
        corridor     ARI 0.378   8 statements in two rules, one
                                 redundant rule, one interacting pair

    That is the benchmark working. `corridor` was built to carry exactly
    the properties the other two lack, and identification degrades by
    roughly half on it. It still beats the name-similarity baseline --
    the test above this one checks that for every game -- so the method
    has signal on overlapping rules and not nearly enough.

    This asserts only that the score is a real number in range and that
    the game is genuinely held out. Raising it to a floor would convert
    the one honest test set into another development set.
    """
    assert game not in DEVELOPED_ON, (
        f'{game} is in the test split and also in {DEVELOPED_ON}'
    )
    scores = _score(game)
    assert 0.0 <= scores['ari'] <= 1.0
    assert 0.0 <= scores['f1'] <= 1.0


@pytest.mark.parametrize('game', sorted(GAMES))
def test_group_count_is_in_the_right_neighbourhood(game):
    """Neither one blob nor all singletons.

    ARI is chance-corrected and punishes both, but a direct check says
    WHICH failure happened when it happens.
    """
    nodes = _load(game)
    predicted = lgref_assignment(nodes)
    n_groups = len({g for gs in predicted.values() for g in gs})
    n_expected = len(GAMES[game])
    assert 1 < n_groups <= n_expected * 3, (
        f'{game}: {n_groups} groups against {n_expected} expected')


# ---- scoring itself ------------------------------------------------------

def test_perfect_agreement_scores_one():
    """Guard the scorer: if it cannot recognise a perfect match, every
    number it produces is suspect."""
    nodes = _load('nim')
    expected = expected_partition('nim', nodes)
    ids = [n.node_id for n in nodes]
    scores = pairwise_scores(expected, expected, ids)
    assert scores['ari'] == pytest.approx(1.0)
    assert scores['f1'] == pytest.approx(1.0)


def test_one_giant_cluster_is_penalised_by_ari():
    """Merging everything gives perfect RECALL, which is why F1 alone is
    not enough and ARI is the headline number."""
    nodes = _load('nim')
    expected = expected_partition('nim', nodes)
    ids = [n.node_id for n in nodes]
    blob = {i: {'ALL'} for i in ids}
    scores = pairwise_scores(blob, expected, ids)
    assert scores['recall'] == pytest.approx(1.0)
    assert scores['ari'] < 0.5


def test_all_singletons_scores_zero_recall():
    nodes = _load('nim')
    expected = expected_partition('nim', nodes)
    ids = [n.node_id for n in nodes]
    singletons = {i: {i} for i in ids}
    scores = pairwise_scores(singletons, expected, ids)
    assert scores['recall'] == pytest.approx(0.0)


def test_trace_only_reports_not_measured_without_traces():
    """A 0.000 would read as 'tried and failed' rather than 'not yet
    run' — a materially different and more flattering claim."""
    nodes = _load('nim')
    rows = evaluate('nim', nodes, expected_partition('nim', nodes))
    trace_row = [r for r in rows if r['method'] == 'trace_only'][0]
    assert trace_row.get('not_measured') is True


def _traces(game, n_games=3):
    from lgref.identify.coactivation import collect_traces
    path = os.path.join(GAME_DIR, '{}.gdl'.format(game))
    return collect_traces(path, _load(game), n_games=n_games,
                          max_plies=12, seed=0)


@pytest.mark.parametrize('game', sorted(GAMES))
def test_trace_only_returns_groups_when_given_traces(game):
    """Co-activation is weighted 0.0 by default, and clustering drops
    zero-weight edges, so this baseline used to see an empty graph and
    return no groups for ANY traces (#307) -- a 0.000 that would have
    read as a measured failure."""
    nodes = _load(game)
    traces = _traces(game)
    assert traces, 'the tracer recorded no states'
    predicted = baseline_trace_only(nodes, traces=traces)
    assert predicted, 'trace_only grouped nothing'


def test_evaluate_routes_traces_to_trace_only_alone():
    """`traces` reached every method, and the static ones forward their
    keyword arguments to `cluster`, which rejects it (#307)."""
    nodes = _load('nim')
    expected = expected_partition('nim', nodes)
    plain = evaluate('nim', nodes, expected)
    traced = evaluate('nim', nodes, expected, traces=_traces('nim'))
    by_method = {r['method']: r for r in traced}
    assert not by_method['trace_only'].get('not_measured')
    assert by_method['trace_only']['n_groups'] > 0
    # The methods that ignore traces must score exactly as before.
    for row in plain:
        if row['method'] != 'trace_only':
            assert by_method[row['method']] == row


# ---- the games themselves ------------------------------------------------

@pytest.mark.parametrize('game', sorted(GAMES))
def test_validation_games_are_structurally_unlike_royal_chess(game):
    """These exist to test that identification is not chess-shaped, so
    they must not share Royal Chess's vocabulary."""
    nodes = _load(game)
    heads = {n.head_predicate for n in nodes}
    chess = {'boulder_cooldown', 'queen_form', 'manipulation_freeze',
             'reactive_armed', 'tiny_endgame_active'}
    assert not (heads & chess)


@pytest.mark.parametrize('game', sorted(GAMES))
def test_ground_truth_covers_almost_every_clause(game):
    """Uncovered clauses are silently excluded from scoring, so a thin
    reference partition would flatter any method."""
    nodes = _load(game)
    expected = expected_partition(game, nodes)
    labelled = sum(1 for v in expected.values() if v)
    assert labelled / len(nodes) > 0.85


# ---- co-activation: a measured null result ------------------------------

def test_co_activation_is_disabled_by_default():
    """The brief asks for dynamic co-activation, so it was built and
    tested — and it made identification WORSE on every game where the
    answer is known:

        game        static only   + co-activation
        tictactoe         0.687             0.663
        nim               0.753             0.613

    Raw co-occurrence was worse still (0.301, 0.251): each state's
    firing clauses form a clique, and in a well-formed game most clauses
    are satisfiable in most states, so co-firing reports "the position is
    normal" rather than rule membership.

    The weight is therefore 0.0. This test exists so that raising it
    again is a deliberate act supported by evidence, not a silent
    default change.
    """
    from lgref.identify.cluster import DEFAULT_WEIGHTS
    assert DEFAULT_WEIGHTS['co_activation'] == 0.0


def test_co_activation_requires_consistent_association():
    """Raw co-occurrence must not create an edge: two clauses firing in
    one shared state out of many are not related."""
    from lgref.identify.graph import ClauseGraph
    nodes = _load('nim')
    ids = [n.node_id for n in nodes][:3]
    graph = ClauseGraph(nodes)
    # a and b fire together once; a fires alone four more times.
    traces = [{ids[0], ids[1]}] + [{ids[0]}] * 4
    graph.add_co_activation(traces, min_association=0.8)
    assert graph.edge_count('co_activation') == 0

    graph2 = ClauseGraph(nodes)
    graph2.add_co_activation([{ids[0], ids[1]}] * 5, min_association=0.8)
    assert graph2.edge_count('co_activation') == 1


def test_co_activation_ignores_pairs_seen_too_rarely():
    """A ratio over one or two observations is noise, not association."""
    from lgref.identify.graph import ClauseGraph
    nodes = _load('nim')
    ids = [n.node_id for n in nodes][:2]
    graph = ClauseGraph(nodes)
    graph.add_co_activation([{ids[0], ids[1]}], min_association=1.0,
                            min_states=3)
    assert graph.edge_count('co_activation') == 0


# ------------------------------------------------- size-invariant resolution ----

def test_calibration_reproduces_the_validated_resolution():
    """The safety property: it must not move the games it was tuned on.

    Louvain `resolution` is a scale parameter measured against total
    graph weight, so a constant tuned on a 22-34 clause game is
    systematically too coarse on a 522-clause one -- at 1.0 Royal Chess
    clustered at 20.3 clauses per rule against the validated 5.2-6.0.
    A calibration that fixed that while moving tic-tac-toe or nim would
    have traded a known-good answer for an unknown one.
    """
    from lgref.identify.clauses import load
    from lgref.identify.cluster import calibrate_resolution
    from lgref.identify.graph import ClauseGraph

    from lgref.identify.testgames.ground_truth import expected_partition
    from lgref.identify.validate import evaluate

    for game in ('tictactoe', 'nim'):
        nodes = load(os.path.join(GAME_DIR, '{}.gdl'.format(game)))
        chosen = calibrate_resolution(ClauseGraph(nodes))
        scored = {row['method']: row for row
                  in evaluate(game, nodes, expected_partition(game, nodes),
                              resolution=chosen)}
        # Assert the PROPERTY, not the resolution that happens to
        # produce it. An earlier version of this test pinned the value
        # to 0.8-1.3 and broke on a change that left the scores intact
        # to three decimals -- it was guarding a proxy.
        assert scored['lgref']['ari'] > 0.65, (game, scored['lgref']['ari'])
        assert scored['lgref']['ari'] > scored['name_similarity']['ari'], (
            game, 'calibration dropped below the name-token baseline')


def test_calibration_keeps_the_description_together():
    """Granularity must not be bought by shredding the partition.

    The first version of this calibration targeted mean clauses per
    rule, which falls partly by ejecting clauses into singletons -- so
    it rewarded the shredding it should have penalised, and drove Royal
    Chess to resolution 33 with 56.7% coverage. On the ground-truth
    games ARI collapses exactly when coverage does (tic-tac-toe
    0.711 -> 0.273, nim 0.734 -> 0.357), so coverage is the constraint.
    """
    from lgref.identify.cluster import calibrate_resolution, cluster
    from lgref.identify.graph import ClauseGraph

    repo = os.path.join(os.path.dirname(__file__), '..', '..')
    for path in (os.path.join(GAME_DIR, 'tictactoe.gdl'),
                 os.path.join(GAME_DIR, 'nim.gdl'),
                 os.path.join(repo, 'docs', 'gdl', 'integrated.gdl')):
        nodes = load(path)
        graph = ClauseGraph(nodes)
        coarse, _ = cluster(graph, resolution=0.5)
        chosen, _ = cluster(graph, resolution=calibrate_resolution(graph))
        best = sum(len(r.clause_ids) for r in coarse) / len(nodes)
        got = sum(len(r.clause_ids) for r in chosen) / len(nodes)
        assert got >= best - 0.05, (path, best, got)


@XFAIL_530
def test_calibration_dissolves_the_oversized_cluster():
    """The defect this fixes, stated as a number.

    At the transferred resolution the largest Royal Chess cluster held
    80 clauses -- the movement rules of every piece at once, marked
    `load_bearing` because removing it left no game. Phase 3 could have
    learned nothing about any piece's movement from it.
    """
    from lgref.identify.clauses import load
    from lgref.identify.cluster import calibrate_resolution, cluster
    from lgref.identify.graph import ClauseGraph

    repo = os.path.join(os.path.dirname(__file__), '..', '..')
    graph = ClauseGraph(load(os.path.join(repo, 'docs', 'gdl',
                                          'integrated.gdl')))
    at_one, _ = cluster(graph, resolution=1.0)
    calibrated, _ = cluster(graph,
                            resolution=calibrate_resolution(graph))
    assert max(len(r.clause_ids) for r in at_one) > 50
    assert max(len(r.clause_ids) for r in calibrated) < 40
