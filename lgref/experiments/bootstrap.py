"""Temporal-difference bootstrapping: learn what matters from the only
label the rules actually provide.

WHY THE PREVIOUS ROUTE WAS WRONG, stated plainly because the error was
mine and it was a reasoning error rather than a bug.

`generic.py` built features by reading the game's declared terminal
conditions and treating PROXIMITY to each as valuable: "no legal turn is
a loss, therefore mobility matters", "losing both royals is a loss,
therefore royal count matters". That inference is invalid. A termination
condition is an INDICATOR, not a gradient:

  * "No legal turn at the start of your turn" separates 0 legal moves
    from n > 0. It says NOTHING about 1 versus 100 -- every positive
    mobility is treated identically by the rule. (And in this game the
    condition is reached mainly through the tiny-endgame rule, which
    exists precisely to terminate, so it is rare besides.)
  * "Both royals captured" separates both-gone from at-least-one-alive.
    It says NOTHING about 2 alive versus 1 alive.

So neither a mobility gradient nor a material gradient -- nor even a
preference for two royals over one -- follows from the rules. Each has
to be INFERRED from the game's dynamics. Converting a threshold into a
distance is a researcher's assumption wearing a rule's clothing, and it
is the same class of error as hand-picking piece values, just better
disguised.

WHAT THE RULES DO GIVE. Exactly one thing: the outcome at terminal
states. Everything else must be derived from it.

WHAT BOOTSTRAPPING DOES ABOUT IT. Temporal difference learning
propagates that single label backward through the states that lead to
it. The value of a position is fitted toward the value of the position
that FOLLOWS it, with terminal states anchored at the true result:

    V(s_t)  <-  1 - V(s_{t+1})          (the opponent moves next)
    V(s_T)  <-  the actual outcome      (the only ground truth)

Nothing in that assumes which features matter, in which direction, or by
how much. Weights start at EXACTLY ZERO -- a uniformly 0.5 evaluation,
no prior of any kind -- and any structure that appears was derived from
the terminal signal. If material turns out to predict winning, that is a
discovery; if mobility turns out to be worth nothing, or negative, the
weights say so.

This is also the answer to "how would it know that preserving material
leads to the win condition?". It would not, and cannot, from the rules.
It can only learn it by observing that positions with more material tend
to precede positions that precede winning -- which is precisely the
chain TD walks backward.

WHY NOT JUST REGRESS ON OUTCOMES. That is TD with lambda = 1, which is
what `discover.py` does, and it needs the causal chain to be present in
the traces: random play never converts material into royal captures, so
the relationship is absent from the data and 240 games of it measured
ordinary material at z < 1.5. Bootstrapping does not need whole games to
be informative, because each step's target comes from the next step
rather than from a distant outcome, so credit travels one ply at a time
even when no trajectory is good.

THE TWO FAILURE MODES, guarded rather than hoped about:

  COLLAPSE      an agent trained on its own greedy games stops seeing
                alternatives. Guarded by epsilon-greedy exploration and
                by anchoring every terminal at the true outcome.
  DIVERGENCE    bootstrapping from a bad estimate can amplify it. Linear
                function approximation with a bounded target keeps this
                tractable, and the weights are inspectable so a runaway
                is visible rather than silent.

VALIDATION, not assertion. On an m,n,k game the result is checkable
against exact minimax (`validate.py`), so "did TD learn to play well
from zero" is answered by a number rather than by an argument.
"""

import collections
import math
import random

Snapshot = collections.namedtuple('Snapshot', 'round games weights score')

#: NO MOVE CAPS (user rule, 2026-12-05): "Never truncate a game unless
#: the user says so. The only reason to pause or stop one without asking
#: is preventing memory overload." A training game runs to its real end;
#: Royal Chess is finite under its own rules (the repetition rule and the
#: decisive endings), and no game run so far has passed about 2,000
#: turns. `max_turns=None` is the default everywhere here and means no
#: cap. An engine that takes a cap as a number is given this one, which
#: no game reaches -- the value the races use.
UNCAPPED = 10 ** 9


def normalise(features, scales, decay=0.01, update=True):
    """Features divided by a running estimate of their own RANGE.

    THE DIVISOR IS A DECAYING MAX, NOT A MEAN, and that correction
    matters more than anything else in this module. Dividing by a
    running mean of |value| looks reasonable until a feature is SPARSE:
    `King*royal` is zero in almost every state, because both kings are
    normally alive, so its mean |value| decays toward zero -- and
    dividing by a number approaching zero makes the normalised feature,
    and therefore its gradient, explode.

    Measured: two 800-game runs that differed only in seed produced
    effective values of +506.05 and +1.21 for `RoyalQueen`, and -0.875
    against +1.15e17 for `King*royal`. That is not sample noise, it is
    numerical divergence, and I spent three rounds attributing the
    resulting instability to sample size.

    A decaying maximum cannot collapse: it is bounded below by the
    largest magnitude the feature has actually shown, so normalised
    features stay inside roughly [-1, 1] whether the feature is dense
    or sparse. It still adapts, because the max decays when large
    values stop appearing.

    NECESSARY, not cosmetic. A linear model with one learning rate gives
    the largest-magnitude feature the largest gradient, so a feature
    measured in tens swamps features measured in ones. Measured: the
    mobility differential ranges about +/-70 in Royal Chess while piece
    counts range about +/-2, and after a SINGLE game mobility had reached
    -3.44 while every other weight sat near 0.1 -- it was not that
    mobility had been found important, it was that it was simply bigger.
    The same effect is the likely cause of the sign flips seen mid-run on
    m,n,k, where mobility spans 0-16.

    The scale is estimated online from the data, so no per-feature
    constant is supplied and nothing about any game is assumed.
    """
    out = {}
    for name, amount in features.items():
        magnitude = abs(amount)
        if update:
            previous = scales.get(name)
            if previous is None:
                scales[name] = magnitude
            elif magnitude >= previous:
                scales[name] = magnitude            # a new high: take it
            else:
                # Decay slowly toward the smaller value, so the scale
                # tracks a shrinking range -- but FLOORED AT ONE in the
                # stored value, not merely at the point of use. A
                # sparse feature is zero for long stretches (a king is
                # normally alive, so `King*royal` is almost always 0),
                # and an unfloored decay drove the stored scale to
                # 6.55e-76. The model was unaffected, because it floors
                # at use time -- but a reporting script that divided by
                # the raw stored value produced an effective weight of
                # -1.77e73 and I read it as the learner diverging.
                # Storing the floored value keeps the saved state
                # meaningful and makes that misreading impossible.
                scales[name] = max(1.0, (1.0 - decay) * previous
                                   + decay * magnitude)
        scale = scales.get(name) or 0.0
        # A FLOOR OF ONE. Every feature here is a count or a count
        # difference, so one unit is the smallest meaningful step; a
        # feature that has only ever been zero must not be amplified.
        out[name] = amount / max(scale, 1.0)
    return out


def value(weights, features):
    """Logistic value in (0, 1) for the player to move.

    Zero weights give exactly 0.5 everywhere, which is the honest
    starting point: no position is preferred until something has been
    learned.
    """
    total = sum(weights.get(name, 0.0) * amount
                for name, amount in features.items())
    if total > 30:
        return 1.0
    if total < -30:
        return 0.0
    return 1.0 / (1.0 + math.exp(-total))


def _features(extractor, engine, mover, scales=None, update=False):
    from lgref.experiments.discover import differentials

    raw = differentials(extractor(engine), mover)
    if scales is None:
        return raw
    return normalise(raw, scales, update=update)


def choose(engine, turns, weights, extractor, rng, epsilon,
           scales=None):
    """One-ply greedy on the current value, with epsilon exploration.

    A one-ply lookahead is the cheapest policy improvement over a value
    function and is what TD-Gammon used. Terminal results are read, not
    estimated, because an estimate of a decided position is strictly
    worse than the decision.
    """
    if epsilon > 0 and rng.random() < epsilon:
        return rng.choice(turns)
    return _best(engine, turns, weights, extractor, scales)[0]


def _best(engine, turns, weights, extractor, scales=None):
    """`(turn, value)`: the one-ply greedy choice and the mover's value
    of it -- `choose` without exploration, plus the number it maximised.
    """
    from lgref.experiments.fastcopy import clone_with_turns

    mover = engine.current_player
    best, best_value = None, float('-inf')
    for turn in turns:
        sim, sim_turns = clone_with_turns(engine, turns)
        sim.execute_turn(sim_turns[turns.index(turn)])
        if sim.is_game_over():
            if sim.winner == mover:
                scored = 1.0
            elif sim.winner is None:
                scored = 0.5
            else:
                scored = 0.0
        else:
            # The opponent moves next, so our value is one minus theirs.
            scored = 1.0 - value(weights,
                                 _features(extractor, sim,
                                           sim.current_player, scales))
        if scored > best_value:
            best_value, best = scored, turn
    return (best if best is not None else turns[0]), best_value


def play_and_learn(make_engine, extractor, weights, rng, variant='full',
                   max_turns=None, alpha=0.05, epsilon=0.15, scales=None,
                   accumulator=None, searcher=None, support=None,
                   greedy_targets=False, stats=None, discount=1.0):
    """One self-play game, updating `weights` in place by TD(0).

    Returns the number of updates applied. The update is the logistic
    cross-entropy gradient, `(target - prediction) * feature`, which for
    a linear-logistic value is both correct and cheap.

    `searcher(weights, scales)` turns this into TD-LEAF, and it is the
    fix for a self-confirming trainer. Without it, actions are chosen
    ONE PLY and the value of a state is fitted AT THAT STATE -- while
    the agent is deployed behind a multi-ply search, which reads the
    evaluation only at leaves. Two consequences, both measured on the
    case study:

      - The data is generated by a weak policy, so a quantity the weak
        policy squanders looks worthless. `Bishop` learned -0.008 per
        unit against `Pawn` +0.050, which scores "lose a bishop, win a
        pawn" as +0.047, A GAIN -- and a human reported exactly that
        trade as the agent's signature blunder. The policy threw
        bishops away, so the games said bishops do not matter, so the
        policy threw bishops away.
      - Deeper search then amplified the error rather than correcting
        it: mean material regret over 40 positions was 0.20 at depth 2
        and 0.17 at depth 4, a 14x compute increase for nothing.

    With a searcher, actions come from the search and the features
    updated are those of the PRINCIPAL VARIATION LEAF, extracted from
    the ROOT MOVER's perspective. That last detail is what makes it
    exact rather than approximate: `differentials` is antisymmetric in
    the perspective, and for a linear-logistic value
    `1 - sigmoid(w.x) == sigmoid(w.-x)`, so reading the leaf from the
    root's perspective IS the root-relative value the search reported.
    No sign bookkeeping is needed and the backward pass below is
    untouched.

    `greedy_targets` (#484, L3): a state from which an EXPLORATORY move
    was played is fitted to the one-ply GREEDY value of that state --
    the number `choose` maximises, computed when the move is drawn --
    instead of to the value of the state the random move reached.
    Bootstrapping across a random move assumes the next state follows
    the policy being evaluated, and on an exploratory ply it does not:
    with 10-25% random moves the old target learned what a lead is
    worth to a player that throws a quarter of its moves away. TD-root
    only; the searcher path is unchanged. The draw itself is the one
    `choose` makes, so the game played is identical either way.

    `stats`, if given, counts `games`, `finished` (games that reached a
    result and were learned from) and `updates`, and lists each game's
    length in plies under `game_plies`, so a very long game is visible.

    `discount` (#510, L4) pulls every target toward even by that factor
    per ply: `target = 0.5 + discount * (raw - 0.5)`. The default 1.0 is
    the plain, tempo-blind target; below 1 a faster win is worth more.
    The same for every game: nothing about any action is named.

    `max_turns=None` (the default) is NO CAP: the game runs until the
    rules end it (`UNCAPPED`). A number is a cap only a caller can ask for.
    """
    engine = make_engine(variant, max_turns=(UNCAPPED if max_turns is None
                                             else max_turns))
    agent = searcher(weights, scales) if searcher is not None else None
    trajectory = []
    plies = 0
    while not engine.is_game_over() and (max_turns is None
                                         or plies < max_turns):
        turns = engine.get_all_legal_turns()
        if not turns:
            break
        mover = engine.current_player
        greedy = None
        if agent is None:
            feats = _features(extractor, engine, mover, scales, update=True)
            # The same draw `choose` makes, so the game is unchanged.
            if epsilon > 0 and rng.random() < epsilon:
                chosen = rng.choice(turns)
                if greedy_targets:
                    greedy = _best(engine, turns, weights, extractor,
                                   scales)[1]
            else:
                chosen = _best(engine, turns, weights, extractor,
                               scales)[0]
        elif epsilon > 0 and rng.random() < epsilon:
            # Exploration still happens at the ROOT, and the state is
            # recorded at the root too: an explored move is deliberately
            # off the principal variation, so the search's leaf is not
            # the leaf of the line actually played and fitting it would
            # teach the value of a line nobody took.
            feats = _features(extractor, engine, mover, scales, update=True)
            chosen = rng.choice(turns)
        else:
            chosen = agent.choose_turn(turns, engine)
            # `principal_variation` returns the deepest NON-TERMINAL node
            # on the line, so there is no decided position to guard
            # against here -- a decided one has a known value and
            # nothing for a static evaluation to learn.
            _line, leaf = agent.principal_variation(engine)
            # From the ROOT mover's perspective -- see the docstring.
            feats = _features(extractor, leaf, mover, scales, update=True)
        trajectory.append((feats, mover, greedy))
        engine.execute_turn(chosen)
        plies += 1

    winner = engine.winner
    # A DRAW IS AN OUTCOME; A TRUNCATION IS NOT. These were conflated:
    # the test was `winner is None`, which is true both for a game that
    # ended level and for one the ply cap cut off, and both were
    # discarded as censored (#260). Discarding a truncation is right --
    # it has no result to teach. Discarding a DRAW throws away the
    # information that the position was level, and on any game family
    # where draws are common that means no learning at all.
    #
    # Measured: on a 20x20 board needing 20 in a row, every game ends
    # level, so the learner produced a weight vector with ZERO features
    # in it. The same silence affects 4x4 k=4, which is a drawn game.
    # The case study is unaffected either way -- its rulebook has no
    # draw condition, so every termination there names a loser and
    # `winner is None` really does mean truncated.
    #
    # DISTINGUISHING THEM NEEDS THE LEGAL-MOVE SET, not `is_game_over`.
    # An engine reports itself over when it hits its OWN turn cap too,
    # so `is_game_over()` is true for a truncation as well -- a first
    # attempt used it alone and started teaching truncated games, which
    # a regression test caught immediately. A genuinely drawn position
    # has NO LEGAL TURN LEFT (an m,n,k board is full); a truncated one
    # still has moves available and was merely stopped.
    finished = engine.is_game_over() and (
        winner is not None or not engine.get_all_legal_turns())
    # Walk BACKWARD so a corrected later estimate informs the earlier
    # one within the same pass, which is what makes credit travel.
    following = None
    updates = 0
    if stats is not None:
        stats['games'] = stats.get('games', 0) + 1
        stats.setdefault('game_plies', []).append(plies)
        stats['finished'] = stats.get('finished', 0) + (
            1 if finished and trajectory else 0)
    for index in range(len(trajectory) - 1, -1, -1):
        feats, mover, greedy = trajectory[index]
        if greedy is not None and finished:
            # L3: the greedy value, not the random move's result. Only in
            # a finished game, so what is learned from stays the same set
            # of games either way.
            target = greedy
        elif following is None:
            # The last recorded state: anchor on the real outcome if the
            # game finished, and skip it entirely if it was cut off.
            if not finished:
                following = None
                continue
            target = (0.5 if winner is None
                      else 1.0 if winner == mover else 0.0)
        else:
            next_feats, next_mover, _greedy = trajectory[index + 1]
            next_value = value(weights, next_feats)
            # Perspectives alternate, so flip when the mover changed.
            target = (next_value if next_mover == mover
                      else 1.0 - next_value)
        # L4 (#510): every ply pulls the target a factor `discount`
        # toward even, so a win k plies away is worth 0.5 + discount**k/2
        # and a wasted ply costs the side that is winning. A draw (0.5)
        # is unchanged at any distance. 1.0 is the plain target.
        target = 0.5 + discount * (target - 0.5)
        prediction = value(weights, feats)
        error = target - prediction
        for name, amount in feats.items():
            gradient = error * amount
            if support is not None and amount:
                # HOW MUCH DATA IS BEHIND THIS WEIGHT. Recorded because
                # a RARE feature gets a LARGE step: Adagrad divides by
                # the root of its accumulated squared gradient, which is
                # deliberate (a sparse feature would otherwise never
                # move) and which also means a handful of observations
                # can produce a weight bigger than a piece is worth.
                #
                # Measured on the case study: `RoyalForm:Rook` reached
                # +0.1467, more than two pawns, on an event that happens
                # a few times in eight hundred games -- and the agent
                # then gave away material to stop the opponent flipping
                # it. Nothing in the saved weights said the number rested
                # on almost nothing. Now it does.
                support[name] = support.get(name, 0) + 1
            if accumulator is None:
                weights[name] = weights.get(name, 0.0) + alpha * gradient
                continue
            # PER-FEATURE ADAPTIVE STEPS (Adagrad), which is the
            # standard answer to a starved sparse feature and the reason
            # it is used here. A feature that is almost always zero
            # accumulates almost no squared gradient, so its effective
            # step stays large while dense features anneal -- without
            # anyone deciding which features are rare.
            #
            # The problem it solves, measured: `King*royal` is zero
            # whenever both kings live, which is nearly always, so under
            # one shared learning rate it saw a handful of informative
            # samples against thousands for `Rook`. Its weight was
            # unstable across seeds (+0.683 against -0.012) and the
            # shipped evaluation ended up valuing the king at +0.0165
            # against a knight's +0.0423 -- which is a king-for-knight
            # trade read as a GAIN, and exactly the blunder a human hit.
            accumulator[name] = accumulator.get(name, 0.0) + gradient ** 2
            weights[name] = (weights.get(name, 0.0)
                             + alpha * gradient
                             / (accumulator[name] ** 0.5 + 1e-8))
        updates += 1
        following = index
    if stats is not None:
        stats['updates'] = stats.get('updates', 0) + updates
    return updates


def random_starts(make_engine, share, low, high, rng, tries=20):
    """`make_engine`, except that a `share` of games starts from the state
    after K uniformly random legal plies, K uniform on [low, high] (#484,
    L1).

    COVERAGE, from the rules alone: nothing is chosen except legal moves,
    so it applies to any game. Self-play between two equal greedy players
    rarely builds a large lead, so the learner never saw what one is
    worth; random plies create leads, and the game that follows says how
    they end. The initial position keeps the rest of the starts, so every
    start state of the plain recipe keeps positive probability.

    A start that is already over, or has no legal turn, is drawn again
    (`tries` times), then the plain initial position is used. `rng` is
    the caller's own, so the learner's stream is untouched.
    """
    def make(variant='full', max_turns=UNCAPPED):
        if max_turns is None:
            max_turns = UNCAPPED
        if rng.random() >= share:
            return make_engine(variant, max_turns=max_turns)
        for _try in range(tries):
            engine = make_engine(variant, max_turns=max_turns)
            for _ply in range(rng.randint(low, high)):
                turns = engine.get_all_legal_turns()
                if not turns or engine.is_game_over():
                    break
                engine.execute_turn(rng.choice(turns))
            if not engine.is_game_over() and engine.get_all_legal_turns():
                return engine
        return make_engine(variant, max_turns=max_turns)
    return make


def run(make_engine, extractor, rounds=6, games_per_round=20,
        variant='full', max_turns=None, alpha=0.05, epsilon=0.15,
        seed=0, evaluate_round=None, progress=None, scales=None,
        adaptive=True, searcher=None, budget_seconds=None,
        support=None, starts=None, greedy_targets=False, stats=None,
        discount=1.0):
    """Rounds of TD self-play from ZERO weights.

    `evaluate_round(weights)` may return a score to record per round --
    on a solvable game that is the optimal-action rate against exact
    play, which is the only honest measure of whether learning worked.

    `searcher(weights, scales)` selects TD-leaf; see `play_and_learn`.
    It is a FACTORY rather than a searcher so that each game gets a
    fresh transposition table and cutoff tables, and so that the
    weights it reads are the ones being learned.

    `budget_seconds` stops starting new games once the wall clock is
    spent, returning whatever rounds completed. A GAME COUNT IS NOT A
    COST on a family of games: one m,n,k game is nine plies on a 3x3
    board and up to four hundred on 20x20, with branching to match, so
    a fixed count that trains in a second on one board takes four
    minutes on another. A budget is the quantity a caller actually has.
    Rounds already in progress are always finished, so the averaged
    vector is never built from a partial round.

    `starts=(share, low, high)` starts that share of games after random
    plies (`random_starts`, L1), drawn from a stream of their own seeded
    from `seed`. `greedy_targets` is L3 (`play_and_learn`). `stats`
    collects `games`, `finished` and `updates` over the run. All three
    default off, and the run is then exactly the plain one.
    """
    import time as _time

    deadline = (None if budget_seconds is None
                else _time.time() + budget_seconds)
    rng = random.Random(seed)
    if starts is not None:
        share, low, high = starts
        make_engine = random_starts(make_engine, share, low, high,
                                    random.Random(seed * 7919 + 101))
    weights = {}
    if scales is None:
        scales = {}
    #: Adagrad state. `adaptive=False` recovers one shared learning
    #: rate, kept so the difference can be measured rather than assumed.
    accumulator = {} if adaptive else None
    # AVERAGED WEIGHTS, and this is the stabiliser that matters. TD with
    # linear function approximation oscillates: measured on m,n,k the
    # validated score swung between 88.9% and 65.1% across rounds, and
    # on Royal Chess round 1 drove `King*royal` to -0.676, which cannot
    # be right since losing your king is half the loss condition.
    #
    # Averaging the iterates is the textbook answer and, crucially, it
    # needs NO validation signal -- which is the whole problem on the
    # case study, where there is nothing to early-stop on. The averaged
    # vector is what gets reported and played; the live vector keeps
    # learning.
    averaged = {}
    average_count = 0
    history = []
    for index in range(rounds):
        if deadline is not None and index and _time.time() >= deadline:
            break
        # DECAYED, because a constant step keeps overshooting once the
        # estimate is roughly right. Measured without it: the validated
        # score oscillated between 88.9% and 65.1% across rounds, which
        # is the divergence mode this module's docstring warns about,
        # not noise -- the standard error at that sample is under 3
        # points.
        step = alpha / (1.0 + 0.5 * index)
        spread = epsilon / (1.0 + 0.3 * index)
        for _game in range(games_per_round):
            if (deadline is not None and _game
                    and _time.time() >= deadline):
                break
            play_and_learn(make_engine, extractor, weights, rng,
                           variant=variant, max_turns=max_turns,
                           alpha=step, epsilon=spread, scales=scales,
                           accumulator=accumulator, searcher=searcher,
                           support=support, greedy_targets=greedy_targets,
                           stats=stats, discount=discount)
        average_count += 1
        for name, w in weights.items():
            previous = averaged.get(name, 0.0)
            averaged[name] = previous + (w - previous) / average_count
        score = (evaluate_round(dict(averaged))
                 if evaluate_round is not None else float('nan'))
        record = Snapshot(round=index, games=(index + 1) * games_per_round,
                          weights=dict(averaged), score=score)
        history.append(record)
        if progress is not None:
            progress(record)
    return history


def report(history, label=''):
    lines = [
        'TD BOOTSTRAPPING FROM ZERO WEIGHTS{}'.format(
            (' -- ' + label) if label else ''),
        '',
        'Weights start at exactly zero, so the evaluation is a flat 0.5',
        'and no feature is preferred. The only label is the outcome at',
        'terminal states; every gradient below was derived from it by',
        'fitting each position toward the one that follows it.',
        '',
        'Nothing here assumed that material matters, that mobility',
        'matters, or that two royals beat one. A termination condition',
        'separates 0 from n and says nothing about n versus n+1, so a',
        'proximity gradient cannot be read off the rules -- it has to be',
        'learned, which is what these numbers are.',
        '',
        '{:>6} {:>8} {:>10}  {}'.format('round', 'games', 'score',
                                        'strongest weights'),
    ]
    for record in history:
        top = sorted(record.weights.items(), key=lambda kv: -abs(kv[1]))[:4]
        shown = ', '.join('{}={:+.2f}'.format(name, w) for name, w in top)
        lines.append('{:>6} {:>8} {:>10}  {}'.format(
            record.round, record.games,
            ('{:.1%}'.format(record.score)
             if record.score == record.score else '--'),
            shown))
    return '\n'.join(lines)


def best(history):
    """The highest-scoring round's weights.

    EARLY STOPPING ON A VALIDATION SIGNAL, which is legitimate where one
    exists -- on a solvable game the score is the optimal-action rate
    against exact play, measured on positions the learner did not train
    on. Where no such signal exists, as on the case study, there is
    nothing to stop on and the final round is all you have; that is a
    real limitation and not something to paper over by picking the round
    whose weights look nicest.
    """
    scored = [r for r in history if r.score == r.score]
    if not scored:
        return history[-1].weights if history else {}
    return max(scored, key=lambda r: r.score).weights


class TDPlayer:
    """Plays one-ply greedy on a learned value, for human testing.

    Everything it knows was derived from terminal outcomes by TD: the
    weights started at zero and no feature, sign or magnitude was
    supplied. Terminal positions are read rather than estimated.
    """

    def __init__(self, weights, scales, extractor, epsilon=0.0, rng=None):
        self.weights = dict(weights)
        self.scales = dict(scales)
        self.extractor = extractor
        self.epsilon = epsilon
        self.rng = rng or random.Random()

    def choose_turn(self, turns, engine=None):
        if engine is None or not turns:
            return turns[0] if turns else None
        return choose(engine, turns, self.weights, self.extractor,
                      self.rng, self.epsilon, self.scales)


def load_player(path, extractor, epsilon=0.0, rng=None):
    """A `TDPlayer` from weights saved by a training run."""
    import json

    with open(path) as handle:
        payload = json.load(handle)
    return TDPlayer(payload['weights'], payload.get('scales', {}),
                    extractor, epsilon=epsilon, rng=rng)
