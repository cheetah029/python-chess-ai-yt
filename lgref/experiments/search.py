"""Alpha-beta that actually prunes: iterative deepening, a transposition
table, and STATIC move ordering.

WHY THE PREVIOUS SEARCH WAS SLOW, measured rather than guessed. In a
midgame position at branching 50:

    clone (engine + turns)    0.896 ms
    evaluate a position       0.529 ms
    board state hash          0.021 ms

`BeamPlayer` ordered its moves by cloning and evaluating EVERY candidate
at EVERY node -- 50 x 1.425 ms = 71 ms per node spent deciding what to
look at first. Alpha-beta at depth 3 needs only about 700 nodes when
ordering is good, so the arithmetic is:

    ordering by evaluation   707 x 71 ms   = 50 s      unplayable
    ordering for free          707 x 1.4 ms = 1.0 s     playable

The depth was never the problem. The ORDERING COST was, and it scaled
with branching exactly where branching is worst.

WHAT THIS DOES INSTEAD.

  STATIC ORDERING, no clones. The transposition-table move first, then
      captures ranked by the LEARNED weight of the piece they take, then
      everything else. Ranking captures by learned weights adds no new
      prior -- it reuses the numbers TD derived from terminal outcomes --
      and it needs only the destination square's occupant, which is
      readable without simulating anything.

  A TRANSPOSITION TABLE on the engine's own state hash, which costs
      0.021 ms and is the full legal-move-determining state
      (RULEBOOK.md), so it is a sound key. Positions reached by
      different move orders are then searched once.

  ITERATIVE DEEPENING, kept for the ORDERING rather than for a clock:
      every completed depth leaves behind the move ordering that makes
      the next depth cheap, so searching 1, then 2, then 3 costs barely
      more than depth 3 alone. It used to also be what made a per-move
      time budget meaningful; there is no longer a clock (see
      `Searcher.__init__`), and every iteration now runs to completion.

THE SOUNDNESS CAVEAT, and how far it is now closed. The state hash
deliberately excludes the repetition rule's own counts and the tiny
endgame's distance counts (they are game-level history, not properties
of the position), so two positions that hash equal can have different
legal turns. A table keyed on the hash alone can return a value computed
under a different history -- and it did: that is how race game 19 was
lost (#279). So the key now carries whatever history the game's rules
consult, when the game offers it (`_with_history`, `board.history_key`).
Royal Chess offers both counts, in full, while the tiny endgame is
active, which is where they were measured to change a search. Outside
it the key is the hash alone, as before, and the repetition counts stay
out: measured, no search outside the tiny endgame had a turn the
repetition rule blocked. That remaining gap is recorded here rather
than discovered later.

GENERAL OVER THE PROTOCOL. Needs `get_all_legal_turns`,
`execute_turn`, `is_game_over`, `winner`, `current_player`. The TT and
the capture ordering are used only when the game offers them -- a game
without a state hash is searched without a table, and a game whose
turns have no `is_capture` is ordered by the table move alone.
"""

from lgref.experiments.fastcopy import clone_with_turns
from lgref.experiments.undo import restore, snapshot, supports_undo

EXACT, LOWER, UPPER = 0, 1, 2


def _key(engine):
    """The engine's own state hash, or None if it does not offer one."""
    board = getattr(engine, 'board', None)
    if board is None or not hasattr(board, 'get_state_hash'):
        return None
    try:
        return _with_history(board, board.get_state_hash(
            engine.current_player))
    except Exception:
        return None


def _with_history(board, key):
    """`key`, extended by the history the game's rules consult, when the
    game offers one (`board.history_key()`) and it is not None.

    A VALUE MAY BE REUSED ONLY WHERE THE LEGAL TURNS ARE THE SAME. A game
    whose legal turns depend on counts the position does not show -- a
    repetition limit, a cap on how often something may recur -- makes
    "same position" weaker than "same legal turns", and a table keyed on
    the position alone then hands back a value computed under a different
    history. Race game 19 was lost that way: in the tiny endgame the
    searcher's table returned 0.500 for every move at ply 205, where a
    fresh searcher valued the position at 0.552 and played one of the
    three winning moves (#279).

    GENERAL OVER THE PROTOCOL. The searcher does not know what a distance
    count is. It asks the game for whatever history its rules consult,
    and a game that offers none, or offers None, is keyed exactly as
    before.
    """
    if key is None:
        return None
    extra = getattr(board, 'history_key', None)
    if extra is None:
        return key
    history = extra()
    return key if history is None else (key, history)


def _recorded(engine):
    """The hash a turn just recorded, as `(player, key)`, if the engine
    still holds it for the player to move.

    Royal Chess records the state hash at the end of every turn, and
    keeps it as `board._recorded_state` with the player it is for.
    `execute_turn` clears it first, so it can only come from the turn
    just played, and move generation clears it too, because generation
    expires flags the hash reads. While it is there it is the same
    tuple `_key` would compute, so reusing it saves hashing the board
    again (#279). None if there is none.
    """
    recorded = getattr(getattr(engine, 'board', None), '_recorded_state',
                       None)
    if recorded is None or recorded[0] != engine.current_player:
        return None
    return recorded


def generic_is_tactical(turn):
    """Whether a turn changes material, as far as the protocol can tell.

    THE DEFAULT IS `is_capture`, AND THE DEFAULT IS NOT ALWAYS RIGHT.
    Quiescence, move ordering and futility pruning all need to know
    which turns are tactical, and all three asked `is_capture` directly.
    In the case study that is WRONG for one of the game's two capture
    mechanics: a knight may capture by jumping OVER a piece, and such a
    turn carries `is_capture = False` with its victim named by
    `jump_choice`, because nothing is taken at the square it lands on.

    So a knight jump-capture was invisible to all three. Quiescence
    never resolved one, which means a position where the opponent can
    take a knight by jumping it was evaluated as quiet; ordering never
    put one early; and futility pruning was free to discard one as a
    quiet move. The reviewer's games are full of knight tactics.

    This is injected rather than fixed because which turns are tactical
    is a fact about a game, and this module may not know one. A game
    whose turns carry neither attribute gets False everywhere, which
    leaves ordering to the table move -- a weaker order, not a wrong
    one.
    """
    return bool(getattr(turn, 'is_capture', False))


def has_tactical_turns(turns):
    """Does this game HAVE the distinction futility pruning rests on?

    Futility pruning assumes a quiet move cannot change the score, so
    that a position far enough below alpha can skip its quiet moves and
    search only the forcing ones. That premise holds in a game where
    the score is material and only captures move it. IT IS FALSE IN A
    GAME WHERE PLACING A STONE IS THE ONLY THING THAT HAPPENS -- every
    move changes the count, there are no forcing moves to fall back on,
    and the guard prunes the position flat.

    Measured: on 19x19 k=5, with the opponent one move from five in a
    row, the guard pruned 305 moves INCLUDING THE BLOCK and the agent
    played elsewhere and lost. Without it, the same search at the same
    depth blocks.

    DETECTED, NOT ASSUMED, the same way `supports_undo` is. A game
    whose turns carry no tactical marker at all has no quiet/forcing
    distinction to prune on; one whose turns carry it -- even when no
    capture happens to be available right now -- does.
    """
    for turn in turns:
        if hasattr(turn, 'is_capture') or hasattr(turn, 'jump_choice'):
            return True
    return False


def generic_capture_rank(engine, turn):
    """Any capture outranks any quiet move, and nothing finer.

    THE DEFAULT, and deliberately crude. Ordering wants to know which
    moves are likely to cause a cutoff, and in a game with captures the
    captures are. Ranking them AMONG themselves needs to know what each
    one takes, which is game-specific knowledge -- so it is injected
    (`features.capture_ranker` builds one for the case study from the
    LEARNED weights) rather than assumed here.

    A game whose turns carry no `is_capture` gets zero from this, which
    leaves ordering to the transposition-table move and the cutoff
    tables. That is a weaker order, not a wrong one.

    Shares `generic_is_tactical` so the default ordering and the default
    quiescence agree about what a capture is. They did not: this asked
    `is_capture` and so skipped the case study's jump-captures.
    """
    return 1.0 if generic_is_tactical(turn) else 0.0


def order_turns(engine, turns, best, rank_capture=None, killers=(),
                history=None, depth=0):
    """Turns in the order most likely to produce a cutoff. No clones.

    FOUR TIERS, cheapest signal first and all of them free of
    simulation:

      1. the transposition-table move, because a move that was best at
         a shallower depth usually still is -- which is the whole
         reason iterative deepening pays for itself;
      2. captures, ranked by the LEARNED weight of what they take;
      3. KILLER MOVES -- moves that caused a cutoff at this depth in a
         sibling position. Cheap, and they carry most of the benefit
         for quiet moves;
      4. the HISTORY HEURISTIC -- a running count, per move
         description, of how often it has produced a cutoff anywhere
         in this search.

    Tiers 3 and 4 were missing, and their absence is why depth 3 cost
    9194 evaluations where good ordering needs about 700: captures were
    ordered and the other forty-odd quiet moves were tried in
    whatever order the generator produced them. Neither tier encodes
    any knowledge of the game -- both are learned from this search's own
    cutoffs.
    """
    from lgref.experiments.mcts import describe

    history = history or {}
    scored = []
    for index, turn in enumerate(turns):
        description = describe(turn)
        if best is not None and description == best:
            rank = float('inf')
        else:
            rank = (rank_capture or generic_capture_rank)(engine, turn)
            if rank == 0.0:
                if description in killers:
                    rank = 0.05           # below any capture, above the rest
                else:
                    rank = min(0.04, history.get(description, 0) * 1e-4)
        scored.append((-rank, index, turn))
    scored.sort(key=lambda row: (row[0], row[1]))
    return [turn for _rank, _index, turn in scored]


class _ProofBudget(Exception):
    """A tie proof spent its node budget. Caught in `_resolve_tie` and
    read as "not proven" -- never as a proof either way."""


class Searcher:
    """Iterative-deepening alpha-beta over an injected evaluation."""

    #: THE DEFAULT DEPTH IS 2, AND IT USED TO BE 5. That was safe only
    #: because a clock bounded it: `max_depth=5, budget=3.0` meant "up
    #: to five plies, whatever fits in three seconds", and five was
    #: rarely reached. With the clock gone the depth is the depth, so a
    #: default of 5 is a search that does not finish on the case study
    #: -- found exactly that way, by a test that said `max_depth=8,
    #: budget=2.0` and ran for seven minutes once the budget was
    #: removed.
    #:
    #: NO SHIPPED CALLER OMITS `max_depth`, so this changes nothing
    #: that runs; it turns a hang into a shallow answer for a careless
    #: one. `test_every_searcher_names_its_own_depth` keeps that true.
    def __init__(self, evaluate, rank_capture=None, max_depth=2,
                 quiescence=3, use_tt=True,
                 reduce_turns=None, is_tactical=None, tie_break=None):
        self.evaluate = evaluate
        #: Optional `turn -> float`, consulted ONLY between root moves
        #: the search values identically.
        #:
        #: WHY THIS IS NOT A SECOND EVALUATION. A tie means the
        #: evaluation has nothing to say, and the move taken is then
        #: whichever the generator happened to list first -- a property
        #: of the move generator and of nothing else. Measured in
        #: m,n,k: on a large board the plain line count saturates and
        #: gives the same value to 121 different opening cells, so the
        #: agent opened away from the centre for no reason anyone could
        #: name.
        #:
        #: It cannot touch a position the evaluation CAN separate, and
        #: that is the point of putting it here rather than in the
        #: evaluation. A feature changes every value everywhere; the
        #: previous attempt to fix this same opening that way
        #: (`Reach:j`) cost 2.4 points of midgame tempo across four
        #: training seeds. This is confined by construction.
        self.tie_break = tie_break
        #: RESOLVE AN EXACT ROOT TIE BY PROOF, over the tied moves only.
        #: OFF until approved -- see `_resolve_tie` and
        #: `docs/candidate-designs.md` §23-§24.
        #:
        #: A tie is otherwise settled by search ORDER: the root takes a
        #: move only if it is strictly better than the best so far, so
        #: among equals the first one searched wins, and the order is
        #: whatever the transposition table, killers and history -- all
        #: built for speed -- happen to say.
        #:
        #: The first design asked the EVALUATION one ply deeper. That
        #: rests on "deeper is better", which is a measurement and not
        #: a certificate, so it was redesigned: a tied move is now
        #: replaced only on a PROOF -- a forced win for the rival, or a
        #: forced loss for the chosen move that the rival escapes --
        #: and a proof is a fact about the game, not about the
        #: evaluation.
        self.resolve_ties = False
        #: How far past the depth reached a tie is searched for a proof.
        #: Only cost: a longer horizon finds more proofs and every proof
        #: is sound at every horizon (`_forces`).
        self.tie_proof_extra = 1
        #: AMONG EXACT TIES THAT NO PROOF SETTLES, CHOOSE NEUTRALLY
        #: (#476, `candidate-designs.md` §27). OFF here and OFF in the
        #: player until the user approves switching it on.
        #:
        #: Without it the first move SEARCHED wins a tie, and the search
        #: order starts from the generator's row-major board order. That
        #: order is not colour-symmetric: it scans from Black's back
        #: rank, so the two seats break the same tie differently -- a
        #: seat asymmetry in a player whose evaluation has none.
        #:
        #: The neutral choice is a pure function of the tied moves'
        #: descriptions, the position's own key and `tie_seed`: no
        #: preference anyone signed ("captures", "keeps options",
        #: "central"), and no dependence on the order anything was
        #: generated or searched in. It touches only moves the search
        #: values exactly equal (the probes `_resolve_tie` already
        #: makes), and a `tie_break` given by the caller still ranks
        #: first.
        self.neutral_ties = False
        self.tie_seed = 0
        self.ties_neutral = 0
        #: Nodes one proof may spend. None: `tie_proof_scale` times the
        #: nodes the search spent on this decision (#303). COST ONLY: an
        #: unfinished proof is "not proven" and never changes a move.
        #:
        #: The scale is a worst-case cap, not a trade. Measured on the
        #: reviewer's game: at 1x and 4x the cap stops the escape proof at
        #: move 34 -- the one move the rule improves -- and saves little
        #: (4x spent MORE, re-checking rivals after unfinished proofs); at
        #: 8x no proof reaches the cap and the result equals no cap at
        #: all. So 8 changes nothing measured and still bounds a runaway
        #: proof in a position wider than any seen.
        self.tie_proof_budget = None
        self.tie_proof_scale = 8
        self._proof_left = None
        self.proofs_unfinished = 0
        #: NEVER PLAY A PROVED LOSS THAT A MOVE PROVABLY ESCAPES (#306,
        #: `candidate-designs.md` §26). Off here, on for the Royal Chess
        #: player in `load_royal_chess_searcher`, like `resolve_ties`.
        self.avoid_proved_losses = False
        #: The cap on the one proof every decision pays for: "is the
        #: chosen move lost?", in multiples of the search's own nodes.
        #: Cost only, never soundness. Measured on the reviewer's game:
        #: 1x rescues one blunder (move 27) for +75% nodes, 2x four for
        #: +208%, 4x five (moves 27-30, 32) for +261%.
        self.loss_check_scale = 4
        self.losses_seen = 0
        self.losses_avoided = 0
        self.guard_nodes = 0
        #: Ties confirmed exact, and how many of them a proof actually
        #: separated -- so "it did nothing" is a count.
        self.ties_seen = 0
        self.ties_resolved = 0
        self.tie_nodes = 0
        #: `index -> value` for every root move of the LAST root sweep.
        self.root_values = {}
        #: Which turns change material -- see `generic_is_tactical` for
        #: why this cannot be `is_capture` in every game. Used by
        #: quiescence, by ordering and by the futility guard, which all
        #: used to ask the attribute directly and all missed the case
        #: study's second capture mechanic.
        self.is_tactical = is_tactical or generic_is_tactical
        #: Optional `(engine, turns) -> turns`, applied before ordering.
        #: INJECTED, like `rank_capture`, because deciding which moves
        #: are interchangeable needs to know what the evaluation reads
        #: and the search does not.
        #:
        #: LOSSY ON PURPOSE, and that has to be said plainly: two moves
        #: that leave the evaluation's features identical are not
        #: equivalent -- they lead to different futures -- so this is a
        #: heuristic, not a sound reduction. It exists because on a
        #: 19x19 board the branching factor is about 360 and the search
        #: reaches depth 2, which cannot see a double threat. It is
        #: measured by match play rather than assumed.
        self.reduce_turns = reduce_turns
        #: Only near the root, where the branching saved is worth the
        #: extraction cost and where a wrong collapse is most likely to
        #: be corrected by the deeper search below it.
        self.reduce_above_depth = 2
        self.reduced = 0
        #: How to rank one capture against another. Injected, because
        #: that is the only part of ordering that needs to know what the
        #: game contains -- see `generic_capture_rank`.
        self.rank_capture = rank_capture or generic_capture_rank
        #: Optional `engine -> turns or None`: exactly the legal turns
        #: `is_tactical` accepts, in generation order, generated WITHOUT
        #: the rest (#279). The horizon and quiescence read only those,
        #: and they are 97% of move generation, so a game that can list
        #: them on their own saves building and filtering the other fifty
        #: or so. None (the default, and the answer when the engine
        #: cannot) generates everything as before. An empty list means
        #: only "nothing tactical", so the full list is still asked for
        #: there, to tell a quiet position from one with no legal turn.
        self.tactical_turns = None
        #: STOP DEEPENING ONCE THE ANSWER HAS SETTLED. How many extra
        #: completed depths must agree, in both the move and the value,
        #: before the search gives up its remaining depth. `None`
        #: disables it, which is the default until it has been raced --
        #: an early exit changes WHICH moves are searched, and this
        #: project has a clear record of what shipping that unraced
        #: does.
        self.settle = None
        self.settled = 0
        self.max_depth = max_depth
        #: THERE IS NO CLOCK. The reviewer's instruction, 2026-10-25:
        #: "the clock was never a good idea in the first place because
        #: it only took away from the depth and unnecessarily
        #: introduced lots of bias and error-prone bugs with the
        #: evaluation and whatnot. It should be off, so you should
        #: remove it now."
        #:
        #: WHY IT HAD NO PREMISE. A per-move wall clock is the
        #: operation "stop deepening and answer with what you have",
        #: and that rests on the GAME imposing a real-time constraint.
        #: Neither game here does: both are bounded in PLIES, and the
        #: game description has no time term at all. A number of
        #: seconds was therefore hand-supplied, and a hand-supplied
        #: number that changes what the agent plays is this project's
        #: own definition of bias.
        #:
        #: AND IT COULD ONLY EVER TAKE DEPTH AWAY. Every deadline test
        #: that used to be here was a `break`, a `raise` or a
        #: `complete = False` -- never an extension of
        #: `range(1, max_depth + 1)`. So a clock could not buy a ply;
        #: it could only silently withhold one, and which ply it
        #: withheld depended on what else the machine was running.
        #:
        #: WHAT WENT WITH IT: the deadline threaded through `_root`,
        #: `_search` and `_quiesce`, the `_OutOfTime` exception, a
        #: `time.time()` test every 32 nodes, and the partial-iteration
        #: guard -- an iteration can no longer be partial, so there is
        #: nothing left to guard. See `docs/candidate-designs.md` §6.
        #:
        #: THE COST, STATED: a timed match now needs a clock putting
        #: back. That trade was weighed and taken deliberately.
        self.quiescence = quiescence
        self.use_tt = use_tt
        self.tt = {}
        #: `(engine, key)` kept by `_descend` from the turn it just played
        #: and dropped by `_ascend`; see `_node_key`.
        self._fresh = None
        #: Whether the cheap make/unmake path is available. Detected per
        #: engine: a game without a board of squares is searched by
        #: copying, which keeps this class general.
        self.can_undo = None
        #: Cutoff memory, both learned from this search rather than
        #: supplied: `killers` holds up to two moves per depth that
        #: produced a cutoff, `history` counts cutoffs per move
        #: description across the whole search.
        self.killers = {}
        self.history = {}
        #: Set by `choose_turn`; see `principal_variation`.
        self.best_description = None
        #: LMR thresholds. `lmr_depth` is remaining depth INSIDE
        #: `_search`, which is one less than the root depth -- gating it
        #: at 3 meant it never fired at all in a depth-3 search, and the
        #: node count was byte-identical with and without it. Measured,
        #: not assumed.
        self.lmr_depth = 2
        self.lmr_after = 3
        self.reductions = 0
        #: Frontier depth for futility pruning.
        self.futility_depth = 1
        #: Whether this game has the quiet/forcing distinction futility
        #: pruning rests on. None until the first position is seen,
        #: then detected from the turns themselves.
        self.has_tactics = None
        #: THE MARGIN IS DERIVED FROM THE EVALUATION, NOT SUPPLIED, and
        #: that correction matters more than it looks. It used to be
        #: 0.02, justified in a comment reading "one piece is worth
        #: 0.03-0.05 TO THIS EVALUATION" -- a constant calibrated to one
        #: game's value scale, sitting in a module whose whole claim is
        #: that it knows no game. On a game whose evaluation spans ten
        #: times less it would prune every quiet move; on one spanning
        #: ten times more it would prune none.
        #:
        #: Instead the searcher watches the leaf values it actually
        #: produces and takes a FRACTION of their observed spread. The
        #: fraction is dimensionless, which is the point: it shapes the
        #: tree without encoding any game's units. Pruning stays off
        #: until enough leaves have been seen to estimate the spread at
        #: all, so a short search simply does not prune rather than
        #: pruning on a guess.
        #:
        #: Set `futility_margin` explicitly to override the estimate.
        self.futility_fraction = 0.5
        self.futility_min_samples = 64
        self.futility_margin = None
        self._scale_count = 0
        self._scale_mean = 0.0
        self._scale_dev = 0.0
        self.futilities = 0
        # THREE ADDITIONS THAT DID NOT WORK, kept flag-gated with their
        # numbers so nobody retries them blind. I predicted all three
        # would be free wins and said so before measuring; they are not.
        # Same midgame position, same 40-position harness, trainer
        # paused so the clock is uncontended:
        #
        #     depth 4, midgame      nodes    time
        #     baseline               6206   5.12s
        #     + PVS                  6363   5.19s
        #     + aspiration           6564   5.29s
        #     + eval cache           6206   5.00s
        #     all three              6726   5.35s
        #
        #     depth 4, opening       nodes    time
        #     baseline              16503  15.50s
        #     all three             17549  15.86s
        #
        # Every configuration chose the same move, so they are sound --
        # just not faster.
        #
        #: PVS: the first move gets the full window, the rest a null
        #: one. It LOSES here because ordering is already good enough
        #: that there is little left to refute cheaply, so the
        #: re-searches cost more than the narrow windows save: 54
        #: re-searches became 118. Off.
        self.use_pvs = False
        self.pvs_epsilon = 1e-7
        self.researches = 0
        # ASPIRATION WINDOWS ARE GONE, not merely off, and the reason
        # is worth keeping: they were UNSOUND here, not just slow. The
        # narrow search writes LOWER/UPPER bounds into the SHARED
        # transposition table, and the full-window re-search then reads
        # those bounds as if they were valid at full width. Measured on
        # a synthetic evaluation, baseline and PVS both chose
        # knight (5,2)->(3,0) while aspiration chose (5,2)->(4,4), and
        # it cost nodes too (6206 -> 6564 at depth 4). Making it sound
        # needs per-window bound bookkeeping in the table, which is real
        # work for a measured loss.
        #: LEAF EVALUATION CACHE, keyed on the engine's own state hash.
        #: Changes no node, only time, and buys about 2% -- inside the
        #: noise. Left ON because it is strictly non-harmful (identical
        #: tree, bounded memory) and because the reason it buys so
        #: little is that MOVE GENERATION dominates, not evaluation: at
        #: depth 4 it serves 1576 hits of 6206 nodes and saves 0.12s.
        #: Any feature that makes the evaluation costlier shifts that
        #: balance, so the measurement here is a snapshot, not a verdict.
        #:
        #: Sound only because the weights behind `evaluate` are fixed
        #: for a searcher's lifetime: the trainer builds a fresh
        #: searcher per game and updates weights between games, never
        #: inside one.
        self.use_eval_cache = True
        self.eval_cache = {}
        self.eval_cache_limit = 200000
        self.eval_hits = 0
        self.nodes = 0
        self.depth_reached = 0

    # ---- public ---------------------------------------------------------

    def choose_turn(self, turns, engine=None):
        from lgref.experiments.mcts import describe

        if engine is None or not turns:
            return turns[0] if turns else None
        if len(turns) == 1:
            return turns[0]
        self.nodes = 0
        self.reductions = 0
        self.futilities = 0
        self.depth_reached = 0
        #: The root's chosen move, kept because `_root` stores no table
        #: entry of its own and `principal_variation` needs a first step.
        self.best_description = None

        # ONE CLONE PER MOVE, then make/unmake inside it. The caller's
        # engine is never touched, so an undo bug can only corrupt a
        # throwaway position rather than the live game -- and at even a
        # few hundred nodes this single 0.98 ms copy is noise, where a
        # copy PER NODE was 64% of the cost.
        if self.can_undo is None:
            self.can_undo = supports_undo(engine)
        if self.has_tactics is None:
            # DETECTED ONCE, from the turns this game produces. See
            # `has_tactical_turns`: without the distinction, futility
            # pruning has no premise and prunes the position flat.
            self.has_tactics = has_tactical_turns(turns)
        if self.can_undo:
            sim, sim_turns = clone_with_turns(engine, turns)
        else:
            # Without make/unmake every descent copies anyway, so the
            # caller's engine is never mutated and no up-front copy is
            # needed.
            sim, sim_turns = engine, turns
        me = sim.current_player
        best_index = 0
        best_description = None

        previous_value = None
        stable_for = 0
        for depth in range(1, self.max_depth + 1):
            # EVERY ITERATION RUNS TO COMPLETION. With no clock there
            # is no way for one to be cut off partway, so the guard
            # that used to weigh a partial answer against the completed
            # one it would replace has nothing left to weigh.
            value, index = self._root(
                sim, sim_turns, depth, me, best_description)
            if index is not None:
                found = describe(sim_turns[index])
                # HAS DEEPENING STOPPED CHANGING ANYTHING? Both the move
                # and the value have to hold still: a move that stays
                # while the value drifts is an answer still moving.
                if (found == best_description and previous_value is not
                        None and self._converged(value, previous_value)):
                    stable_for += 1
                else:
                    stable_for = 0
                best_index = index
                best_description = found
                self.best_description = best_description
                self.depth_reached = depth
                previous_value = value
                if self.settle is not None and stable_for >= self.settle:
                    # NOT A GUESS ABOUT THE POSITION. The test is that
                    # two further plies moved the answer by less than
                    # this evaluation's own leaves typically differ --
                    # a quantity `_observe` measures rather than one
                    # anybody chose.
                    self.settled += 1
                    break
        if (self.resolve_ties or self.neutral_ties) and self.depth_reached:
            chosen = self._resolve_tie(sim, sim_turns, best_index, me)
            if chosen != best_index:
                best_index = chosen
                self.best_description = describe(sim_turns[best_index])
        if self.avoid_proved_losses and self.depth_reached:
            chosen = self._avoid_proved_loss(sim, sim_turns, best_index, me)
            if chosen != best_index:
                best_index = chosen
                self.best_description = describe(sim_turns[best_index])
        # `sim_turns[i]` was cloned alongside `turns[i]`, so the index
        # carries straight back to the caller's own turn objects.
        return turns[best_index]

    def _resolve_tie(self, engine, turns, best_index, me):
        """Among root moves tied EXACTLY with the chosen one, replace the
        chosen move only on a PROOF; return the chosen index.

        THE RULE. With H = depth reached + `tie_proof_extra` plies:

        1. If a tied rival is PROVED to force a win within H and the
           chosen move is not, play the first such rival.
        2. Otherwise, if the chosen move is PROVED a forced loss within
           H, play the first tied rival PROVED to escape it -- its search
           finished and found no forced loss within H.
        3. Otherwise keep the chosen move.

        So every move this changes is a strict, PROVED improvement in
        the outcome within H: to a forced win from something less, or
        from a forced loss to a move that is not one.

        THE BUDGET (#303). Each proof may spend `tie_proof_scale` times
        the nodes the search spent on this decision. A proof that runs
        out is "not proven", and no rule acts on "not proven". An earlier
        draft of the budget let rule 2 take a rival whose loss could not
        be proved in time -- never worse, since the chosen move is
        already lost, but on the reviewer's game it swapped one forced
        loss for another: a change with no gain. A change has to be a
        proved gain, so that branch is gone.

        WHY THIS IS NEVER WORSE, in the game and not in the evaluation.
        A forced win is the best result the game has, so no move is
        better than a rival that forces one. A forced loss is the worst,
        so no move is worse than the chosen move in rule 2. Neither
        claim mentions the evaluation, the depth, or which of two
        unproven moves is "really" better -- which is what the first
        design (one more ply of evaluation) could not avoid, and why it
        was not admissible (`docs/strictly-better-method.md`).

        WHAT IS STILL PROVED AS BEFORE.

        - No exact tie at the root: nothing runs, and the move, the node
          count and every table are identical to the search without it.
        - The tables are COPIED before and RESTORED after, so the extra
          searching cannot reorder -- and so, through late-move
          reduction, change -- any later decision.

        WHY EVERY RIVAL IS PROBED, NOT READ OFF THE ROOT. The search
        is fail-soft: a rival searched after the best gets the window
        `(best, 1)`, and failing low it reports an UPPER BOUND -- often
        BELOW the best even when its true value equals it. So each rival
        is asked "are you at least the best?" with a null window, and a
        yes is confirmed with the full window the first move got.
        """
        depth = self.depth_reached
        top = self.root_values.get(best_index)
        if top is None:
            return best_index
        saved = (self.tt, self.killers, self.history, self.nodes,
                 self.reductions, self.futilities, self.root_values)
        self.tt = dict(self.tt)
        self.killers = {d: list(slot) for d, slot in self.killers.items()}
        self.history = dict(self.history)
        chosen = best_index

        def value(index, plies, alpha, beta):
            # Exactly the call `_root` makes, so "the same value" means
            # the same thing.
            child, token = self._descend(engine, turns[index])
            try:
                return 1.0 - self._search(child, plies - 1, 1.0 - beta,
                                          1.0 - alpha, me)
            finally:
                self._ascend(engine, token)

        horizon = depth + self.tie_proof_extra
        # THE ALLOWANCE IS SCALED BY THIS DECISION'S OWN SEARCH: each
        # proof may spend `tie_proof_scale` times the nodes the search
        # just spent choosing the move. It bounds only the COST, since an
        # exhausted proof is "not proven" and no rule acts on that.
        allowance = self.tie_proof_budget
        if allowance is None:
            allowance = self.tie_proof_scale * max(saved[3], 1)

        def forces(index, outcome):
            return self._proved(engine, turns[index], horizon - 1, me,
                                outcome, allowance)

        exact = []
        narrowed = [best_index]
        try:
            below = top - self.pvs_epsilon
            exact = [index for index in range(len(turns))
                     if index != best_index
                     and value(index, depth, below, top) > below
                     and value(index, depth, 0.0, 1.0) == top]
            if exact:
                self.ties_seen += 1
            if exact and self.resolve_ties:
                # Rivals in GENERATOR order, so the answer is a property
                # of the position and not of the tables.
                #
                # Rule 1 switches only on a FINISHED win proof (`is True`),
                # so an unfinished one never moves the choice.
                if forces(best_index, 'win') is not True:
                    wins = [i for i in exact if forces(i, 'win') is True]
                    if wins:
                        chosen = wins[0]
                    elif forces(best_index, 'loss') is True:
                        # Rule 2: only a rival PROVED to escape (`is False`:
                        # the search finished and found no forced loss).
                        # An unfinished proof is not taken, so every move
                        # this changes is a strict, proved improvement.
                        for index in exact:
                            if forces(index, 'loss') is False:
                                chosen = index
                                break
            if exact and self.neutral_ties and chosen == best_index:
                # NO PROOF SETTLED THE TIE. Before anything arbitrary,
                # ask the search itself (#494): among the moves tied
                # exactly at this depth, keep those valued highest at the
                # next shallower depth, then the next, down to one ply.
                # Full-window values, so each is exact. This is the
                # evidence the old first-searched rule mostly used (the
                # shallower iteration's best move is searched first), but
                # applied to EVERY tied move, so a shallower tie is not
                # quietly settled by board order either.
                narrowed = [best_index] + exact
                # FRESH TABLES for these probes: an entry from the deeper
                # search could otherwise answer a shallower query and hide
                # the shallower value, and killers and history would carry
                # this decision's search order into it. Everything is
                # restored in `finally`, as for the proofs.
                self.tt, self.killers, self.history = {}, {}, {}
                for plies in range(depth - 1, 0, -1):
                    if len(narrowed) == 1:
                        break
                    scored = [(value(index, plies, 0.0, 1.0), index)
                              for index in narrowed]
                    top_shallow = max(v for v, _i in scored)
                    narrowed = [i for v, i in scored if v == top_shallow]
        finally:
            spent = self.nodes - saved[3]
            (self.tt, self.killers, self.history, self.nodes,
             self.reductions, self.futilities, self.root_values) = saved
            self.tie_nodes += spent
        if chosen != best_index:
            self.ties_resolved += 1
        elif exact and self.neutral_ties:
            # Still tied at every depth: the evaluation and the game
            # (within the horizon) have nothing to say, so choose
            # neutrally (#476, see `neutral_ties` in __init__). This now
            # replaces ONLY the generator's board-order fallback (#494).
            chosen = self._neutral_choice(engine, turns, narrowed)
            if chosen != best_index:
                self.ties_neutral += 1
        return chosen

    def _neutral_choice(self, engine, turns, tied):
        """One of `tied` (root indices the search values exactly
        equal), chosen as a pure function of the tied moves'
        descriptions, the position's own key and `tie_seed`.

        NOT A PREFERENCE. Nothing here says which kind of move is
        better; a game that rewards captures, quiet moves, more options
        or fewer is treated the same. NOT AN ORDER. The candidates are
        sorted by description first, so neither the generator's board
        order (which is not colour-symmetric) nor the search's own
        ordering can decide. A caller's `tie_break` still ranks first:
        only moves it scores highest remain candidates.
        """
        import hashlib

        from lgref.experiments.mcts import describe

        if self.tie_break is not None:
            top = max(self.tie_break(turns[i]) for i in tied)
            tied = [i for i in tied if self.tie_break(turns[i]) == top]
        named = sorted((repr(describe(turns[i])), i) for i in tied)
        key = ''
        board = getattr(engine, 'board', None)
        state_hash = getattr(board, 'get_state_hash', None)
        if state_hash is not None:
            try:
                key = repr(state_hash(engine.current_player))
            except Exception:
                key = ''
        text = '|'.join(['tie-476', str(self.tie_seed), key]
                        + [name for name, _i in named])
        digest = int(hashlib.sha256(text.encode('utf-8')).hexdigest(), 16)
        return named[digest % len(named)][1]

    def _proved(self, engine, turn, plies, me, outcome, allowance):
        """Play `turn`, then ask `_forces` within `plies`, spending at
        most `allowance` nodes. True: proved. False: proved NOT
        forceable within the horizon (the search finished). None: the
        allowance ran out, so nothing is known."""
        self._proof_left = allowance
        child, token = self._descend(engine, turn)
        try:
            return self._forces(child, plies, me, outcome)
        except _ProofBudget:
            self.proofs_unfinished += 1
            return None
        finally:
            self._proof_left = None
            self._ascend(engine, token)

    def _avoid_proved_loss(self, engine, turns, best_index, me):
        """If the chosen move is PROVED a forced loss within H = depth
        reached + `tie_proof_extra` plies, return the best-valued move
        PROVED to escape it; otherwise the chosen index (#306).

        The tie resolution asks this only of moves tied with the chosen
        one. A forced loss the search did not see is a blunder whether
        or not anything ties with it -- move 27 of the reviewer's game is
        one, valued 0.388 by the search and lost within four plies, with
        ten other moves that provably escape.

        NEVER WORSE, EVERY CHANGE A GAIN. The chosen move is replaced only
        when it is proved lost -- the worst result the game has -- and
        only by a move proved not lost within the same horizon. No
        evaluation enters either proof; the root's values only ORDER the
        candidates, so among several proved escapes the one the search
        likes best is taken. An unfinished proof changes nothing.

        COST. Asking whether the chosen move is lost is one proof per
        decision, capped at `loss_check_scale` times the search's own
        nodes. Only a move that IS proved lost pays for the escape
        search, each candidate capped like a tie proof.

        CONFINED BY CONSTRUCTION: `_forces` reads and writes no table --
        not the transposition table, the killers or the history -- so the
        next decision is searched exactly as without it. Only the node
        count is put back, with the proof work counted in `guard_nodes`.
        """
        searched = max(self.nodes, 1)
        horizon = self.depth_reached + self.tie_proof_extra
        before = self.nodes
        chosen = best_index
        try:
            if self._proved(engine, turns[best_index], horizon - 1, me,
                            'loss', self.loss_check_scale * searched) is True:
                self.losses_seen += 1
                values = self.root_values
                # Best root value first; generator order among equals, so
                # the choice is a property of the position.
                order = sorted((i for i in range(len(turns))
                                if i != best_index),
                               key=lambda i: (-values.get(i, -1.0), i))
                allowance = self.tie_proof_scale * searched
                for index in order:
                    if self._proved(engine, turns[index], horizon - 1, me,
                                    'loss', allowance) is False:
                        chosen = index
                        break
        finally:
            self.guard_nodes += self.nodes - before
            self.nodes = before
        if chosen != best_index:
            self.losses_avoided += 1
        return chosen

    def _forces(self, engine, plies, me, outcome):
        """Can `outcome` -- 'win' or 'loss' for `me` -- be FORCED within
        `plies`? True is a proof that it can. False, from a search that
        finished, is a proof that it cannot within `plies` -- which says
        nothing about longer lines. A search that runs out of budget
        raises `_ProofBudget` instead of answering.

        SOUND BY CONSTRUCTION, and nothing else in the searcher is:

        - No evaluation. A position is decided only by the game being
          over, by the engine's own winner, or by the rule that a player
          with no legal turn loses (RULEBOOK "No Legal Moves Loss").
          A turn-cap ending is a draw and proves nothing either way.
        - No pruning. The side that wants the outcome needs ONE turn
          that forces it, so it may stop at the first; the other side
          must be forced on EVERY turn, so it stops only at the first
          escape. No futility, no late-move reduction, no turn
          reduction, no transposition table -- this game's legal turns
          depend on repetition history the table's key leaves out.
        - Order changes only the cost, never the answer: "exists" and
          "for all" do not depend on the order they are checked in.
        """
        self.nodes += 1
        if self._proof_left is not None:
            self._proof_left -= 1
            if self._proof_left < 0:
                raise _ProofBudget()
        if engine.is_game_over():
            if engine.winner is None:
                return False
            return (engine.winner == me) == (outcome == 'win')
        if plies <= 0:
            return False
        turns = engine.get_all_legal_turns()
        ours = engine.current_player == me
        if not turns:
            # The player to move has no legal turn and loses.
            return (not ours) == (outcome == 'win')
        chooser = ours if outcome == 'win' else not ours
        # Material-changing turns first: they end games, so a proof is
        # usually found -- or an escape refuted -- sooner.
        turns = sorted(turns, key=lambda turn: not self.is_tactical(turn))
        for turn in turns:
            child, token = self._descend(engine, turn)
            try:
                forced = self._forces(child, plies - 1, me, outcome)
            finally:
                self._ascend(engine, token)
            if chooser and forced:
                return True
            if not chooser and not forced:
                return False
        return not chooser

    # ---- descend / ascend ------------------------------------------------

    def _descend(self, engine, turn):
        """Apply `turn`, returning the engine to recurse on and a token.

        On an engine that supports make/unmake this mutates in place and
        returns a restore token; otherwise it copies, which is what
        keeps the searcher usable on games with a different shape.
        """
        if self.can_undo:
            token = snapshot(engine)
            engine.execute_turn(turn)
            self._fresh = (engine, _recorded(engine))
            return engine, token
        child = engine.copy()
        child.execute_turn(turn)
        self._fresh = (child, _recorded(child))
        return child, None

    def _ascend(self, engine, token):
        # The kept key describes the position just left.
        self._fresh = None
        if token is not None:
            restore(engine, token)

    def _node_key(self, engine):
        """`_key(engine)`, reusing the hash the turn that reached this
        node recorded, when that is the last thing that changed it.

        `_descend` keeps the hash the turn left and `_ascend` drops it;
        they are the only places the searcher plays or takes back a
        turn. Within the node, move generation changes what the hash
        reads, and drops the board's copy -- so the kept hash is used
        only while it is still the very object the board holds (#279).
        """
        fresh = self._fresh
        if (fresh is not None and fresh[0] is engine
                and fresh[1] is not None
                and _recorded(engine) is fresh[1]):
            return _with_history(engine.board, fresh[1][1])
        return _key(engine)

    def principal_variation(self, engine, limit=None):
        """The line the last search believed, and the position it ends in.

        Read back from the transposition table, which already stores the
        best move per node for ordering -- so this costs one clone and a
        few hash lookups rather than a second search.

        WHY ANY OF THIS IS WANTED: the value the search reports for a
        position is not its static evaluation, it is the static
        evaluation OF THIS LEAF. A learner that fits the evaluation at
        the root is fitting a quantity the search never consults. TD-leaf
        fits it where it is actually read.

        Returns `(descriptions, position)`. The position is an
        independent clone, so the caller's engine is never touched, and
        the walk stops early at a terminal state, a table miss, or a
        stored move that is no longer legal (the table is keyed on a
        hash, so a collision or a stale entry must not be trusted).
        """
        from lgref.experiments.fastcopy import clone
        from lgref.experiments.mcts import describe

        sim = clone(engine)
        if not self.use_tt:
            return [], sim
        bound = self.depth_reached if limit is None else limit
        line = []
        # The root is seeded from `best_description` rather than the
        # table: `_root` is a separate loop and stores no entry, so a
        # table-only walk starts empty and the leaf is the root itself.
        pending = self.best_description
        while len(line) < max(0, bound):
            if sim.is_game_over():
                break
            if pending is None:
                key = _key(sim)
                if key is None:
                    break
                hit = self.tt.get(key)
                if hit is None or hit[3] is None:
                    break
                pending = hit[3]
            match = None
            for turn in sim.get_all_legal_turns():
                if describe(turn) == pending:
                    match = turn
                    break
            if match is None:
                break                   # stale or colliding entry
            # THE DEEPEST NON-TERMINAL NODE is what gets returned, so
            # one position is kept back. A decided position has a known
            # value and nothing for a static evaluation to learn, and
            # falling back to the ROOT instead -- which is what this did
            # first -- quietly reinstates TD-root for exactly the plies
            # near the end of a game, where the outcome signal is
            # strongest and the leaf matters most.
            previous = clone(sim)
            sim.execute_turn(match)
            line.append(pending)
            pending = None
            if sim.is_game_over():
                return line, previous
        return line, sim

    # ---- internals ------------------------------------------------------

    def _root(self, engine, turns, depth, me, best_description):
        """Returns `(value, index)`.

        It used to return a `complete` flag as well, because a clock
        could cut the sweep off partway and the caller had to know not
        to trust the answer. Every root move is now always searched.
        """
        alpha, beta = 0.0, 1.0
        best_value, best_index = -1.0, None
        index_of = {id(turn): i for i, turn in enumerate(turns)}
        self.root_values = {}
        for turn in order_turns(engine, turns, best_description,
                                self.rank_capture,
                                self.killers.get(depth, ()), self.history,
                                depth):
            child, token = self._descend(engine, turn)
            try:
                value = 1.0 - self._search(child, depth - 1, 1.0 - beta,
                                           1.0 - alpha, me)
            finally:
                self._ascend(engine, token)
            index = index_of[id(turn)]
            self.root_values[index] = value
            if value > best_value:
                best_value, best_index = value, index
            elif (self.tie_break is not None and best_index is not None
                    and value == best_value
                    and self.tie_break(turns[index])
                    > self.tie_break(turns[best_index])):
                # A TIE IS NOT A DECISION: see `tie_break` in __init__.
                best_index = index
            alpha = max(alpha, value)
        return best_value, best_index

    def _observe(self, scored):
        """Record a leaf value, so the margin can be derived from it.

        A running mean and mean absolute deviation, which is enough to
        say "how far apart do this evaluation's leaves tend to be" --
        the quantity a futility margin needs and the quantity a
        hard-coded constant was standing in for.
        """
        self._scale_count += 1
        delta = scored - self._scale_mean
        self._scale_mean += delta / self._scale_count
        self._scale_dev += (abs(delta) - self._scale_dev) / self._scale_count
        return scored

    def _converged(self, value, previous):
        """Did one more ply move the answer less than a leaf typically
        differs from the average leaf?

        The comparison quantity is `_scale_dev`, the running mean
        absolute deviation of leaf values that `_observe` keeps for the
        futility margin. It is in the evaluation's own units and nobody
        chose it, which is the whole reason it is used here rather than
        a constant: evaluations differ per game, so a fixed threshold
        would mean something different in each one.

        False while too few leaves have been seen to estimate anything,
        which makes the early exit silently inactive rather than wrong.
        """
        if self._scale_count < self.futility_min_samples:
            return False
        return abs(value - previous) <= self._scale_dev

    def _margin(self):
        """The futility margin: supplied if set, else derived, else None.

        None means DO NOT PRUNE. Returning a guess from three samples
        would be worse than not pruning, since an over-large margin
        discards quiet moves a capture could have rescued.
        """
        if self.futility_margin is not None:
            return self.futility_margin
        if self._scale_count < self.futility_min_samples:
            return None
        return self.futility_fraction * self._scale_dev

    def _leaf(self, engine):
        """The position's value FROM THE PERSPECTIVE OF THE PLAYER TO
        MOVE, which is the negamax convention the recursion assumes.

        THIS WAS THE SIGN BUG, and it is the same class of error
        `mcts.py` records costing it 0 wins in 20 games against a random
        player. `_leaf` took a fixed `me` and evaluated from THAT
        perspective, while every recursive step does `1.0 - _search(...)`
        and so treats the returned value as belonging to the node's own
        mover. The two conventions agree at even plies from the root and
        are INVERTED at odd ones, so the search was sound at depth 2 and
        actively wrong at depth 3.

        Measured: on m,n,k, where truth is computable, the one-ply
        chooser scored 88.9% optimal and a depth-3 search over the same
        evaluation scored 30.6% against a 32.6% chance baseline -- the
        search was destroying the evaluation it was given. On Royal
        Chess the damage was hidden because the reachable depth was 2.

        `me` is gone from the value path entirely, which removes the
        possibility of mixing the two conventions again.
        """
        if engine.is_game_over():
            winner = engine.winner
            if winner is None:
                return 0.5
            return 1.0 if winner == engine.current_player else 0.0
        if not self.use_eval_cache:
            return self._observe(self.evaluate(engine,
                                               engine.current_player))
        key = self._node_key(engine)
        if key is None:
            return self._observe(self.evaluate(engine,
                                               engine.current_player))
        hit = self.eval_cache.get(key)
        if hit is not None:
            self.eval_hits += 1
            return hit
        scored = self._observe(self.evaluate(engine,
                                             engine.current_player))
        if len(self.eval_cache) < self.eval_cache_limit:
            self.eval_cache[key] = scored
        return scored

    def _search(self, engine, depth, alpha, beta, me):
        # `me` is retained only for signature stability; the value
        # path is mover-relative and must not consult it.
        self.nodes += 1
        if engine.is_game_over():
            return self._leaf(engine)

        key = self._node_key(engine) if self.use_tt else None
        if key is not None:
            hit = self.tt.get(key)
            if hit is not None and hit[0] >= depth:
                _d, stored, flag, _best = hit
                if flag == EXACT:
                    return stored
                if flag == LOWER and stored > alpha:
                    alpha = stored
                elif flag == UPPER and stored < beta:
                    beta = stored
                if alpha >= beta:
                    return stored

        tactical = (self.tactical_turns(engine)
                    if depth <= 0 and self.tactical_turns is not None
                    else None)
        if tactical:
            # THE HORIZON NEEDS ONLY THESE (#279): the turn list is
            # passed to `_quiesce`, which keeps the tactical turns of it
            # and nothing else. Non-empty, so a legal turn exists and the
            # loss below cannot apply.
            return self._quiesce(engine, self.quiescence, alpha, beta, me,
                                 candidates=tactical)
        turns = engine.get_all_legal_turns()
        if not turns:
            # No legal turn is a declared loss for the player to move.
            return 1.0 if engine.current_player != me else 0.0
        if depth <= 0:
            # TURNS ARE PASSED IN, not regenerated. Move generation is
            # 0.54 ms and the frontier holds most of the nodes, so
            # generating twice there was duplicating the single most
            # expensive thing a node does.
            return self._quiesce(engine, self.quiescence, alpha, beta, me,
                                 turns)

        from lgref.experiments.mcts import describe

        hint = self.tt.get(key)[3] if (key is not None
                                       and self.tt.get(key)) else None
        original_alpha = alpha
        best_value = -1.0
        best_description = None
        if (self.reduce_turns is not None
                and depth >= self.reduce_above_depth and len(turns) > 8):
            fewer = self.reduce_turns(engine, turns)
            if fewer:
                self.reduced += len(turns) - len(fewer)
                turns = fewer
        ordered = order_turns(engine, turns, hint,
                              self.rank_capture,
                              self.killers.get(depth, ()),
                              self.history, depth)
        # FUTILITY PRUNING AT THE FRONTIER, and it is worth more here
        # than in most games for a specific reason: this evaluation is
        # built from COUNTS, and a non-capturing move changes no count.
        # So every quiet move has a feature delta of exactly zero and
        # evaluates identically at a leaf -- searching all forty-odd of
        # them one ply from the horizon distinguishes nothing.
        #
        # One ply out, a quiet move therefore cannot raise the score, so
        # if standing-pat is already far enough below alpha that no
        # capture-free line can reach it, the quiet moves are skipped
        # and only the forcing ones are searched. Captures, actions and
        # promotions are never pruned, since those DO change counts.
        #
        # Unsound in the general case -- a quiet move can set up a
        # threat a deeper search would find -- which is why it fires
        # only at the frontier, below which quiescence resolves the
        # tactics anyway.
        frontier = (depth <= self.futility_depth and self.has_tactics)
        standing = self._leaf(engine) if frontier else None
        margin = self._margin() if frontier else None
        for position, turn in enumerate(ordered):
            if (frontier and standing is not None and margin is not None
                    and not self.is_tactical(turn)
                    and getattr(turn, 'turn_type', 'move') == 'move'
                    and standing + margin <= alpha):
                self.futilities += 1
                continue
            child, token = self._descend(engine, turn)
            # LATE MOVE REDUCTION. Ordering puts the plausible moves
            # first, so a move that appears late is probably bad --
            # search it SHALLOWER and only pay full depth if it turns
            # out to beat alpha anyway. This is what attacks the real
            # problem here: fifty quiet moves that cutoff history can
            # only partly order, where a 1.61x gain still leaves depth 3
            # nine times above the ideal node count.
            #
            # Conditions are the conventional conservative ones: never
            # reduce a capture, never near the horizon, and never the
            # first few moves -- so the principal variation is always
            # searched at full depth and the reduction cannot change the
            # chosen move without a re-search confirming it.
            reduction = 0
            # NOT WHERE THE ORDERING CARRIES NO INFORMATION. The
            # premise above -- "a move that appears late is probably
            # bad" -- is a claim about the ordering, and in a game with
            # no captures the ordering is killers and history alone.
            # Measured on 9x9 k=5 over 116 positions: the best move
            # sits at mean position 0.528 where 0.5 is no information,
            # reaches the first quarter 6.0% of the time against a 25%
            # chance baseline, and falls in the reduced region 97.4% of
            # the time. Reducing on that is cutting at random, and the
            # re-search only rescues a move the shallow look already
            # liked.
            #
            # Detected from the same capability as futility pruning,
            # because it is the same missing distinction.
            if (self.has_tactics
                    and depth >= self.lmr_depth
                    and position >= self.lmr_after
                    and not getattr(turn, 'is_capture', False)):
                reduction = 1
                self.reductions += 1
            # PRINCIPAL VARIATION SEARCH. Ordering already puts the
            # best move first, so every later move is a candidate for
            # REFUTATION rather than evaluation: a null window asks only
            # "is this better than alpha?", which cuts off sooner than a
            # window wide enough to say by how much. A move that beats
            # the null window has to be searched again properly, so the
            # trade is many cheap refutations against a few re-searches.
            narrow = (self.use_pvs and position > 0
                      and alpha + self.pvs_epsilon < beta)
            probe_beta = alpha + self.pvs_epsilon if narrow else beta
            try:
                value = 1.0 - self._search(child, depth - 1 - reduction,
                                           1.0 - probe_beta, 1.0 - alpha,
                                           me)
                if (reduction or narrow) and value > alpha:
                    # Either the reduction or the null window made the
                    # score untrustworthy: re-search at full depth and
                    # full width.
                    self.researches += 1
                    value = 1.0 - self._search(child, depth - 1,
                                               1.0 - beta, 1.0 - alpha,
                                               me)
            finally:
                self._ascend(engine, token)
            if value > best_value:
                best_value = value
                best_description = describe(turn)
            alpha = max(alpha, value)
            if alpha >= beta:
                # A CUTOFF is the only evidence either table needs, and
                # it comes from the search itself. Quiet moves are
                # remembered; captures are already ordered ahead.
                if not self.is_tactical(turn):
                    cut = describe(turn)
                    slot = self.killers.setdefault(depth, [])
                    if cut not in slot:
                        slot.insert(0, cut)
                        del slot[2:]
                    self.history[cut] = (self.history.get(cut, 0)
                                         + depth * depth)
                break

        if key is not None:
            if best_value <= original_alpha:
                flag = UPPER
            elif best_value >= beta:
                flag = LOWER
            else:
                flag = EXACT
            self.tt[key] = (depth, best_value, flag, best_description)
        return best_value

    def _quiesce(self, engine, depth, alpha, beta, me, turns=None,
                 candidates=None):
        """Resolve while the score is still moving, captures first.

        EVERY capture is searched, to the given depth -- there is no
        delta gate here. An earlier version of this docstring claimed
        the search was "gated on a FRACTION of the largest change in the
        position" and cited this game's piece values, and no such gate
        was ever in the body. The claim is removed rather than
        implemented, because adding one changes which moves are searched
        and would need measuring before it could be believed.

        What the gate WOULD have to be, if added: a fraction of the
        spread the evaluation actually shows, which `_observe` now
        estimates. Never a constant in evaluation units -- those differ
        per game, which is the mistake the futility margin was making.
        """
        standing = self._leaf(engine)
        if depth <= 0 or engine.is_game_over():
            return standing
        if (candidates is None and turns is None
                and self.tactical_turns is not None):
            # The tactical turns alone (#279); see `tactical_turns`.
            candidates = self.tactical_turns(engine) or None
        if candidates is None:
            if turns is None:
                turns = engine.get_all_legal_turns()
            if not turns:
                return 0.0
            candidates = [t for t in turns if self.is_tactical(t)]
        if not candidates:
            return standing
        value = standing                 # standing pat
        alpha = max(alpha, value)
        if alpha >= beta:
            return value
        for turn in order_turns(engine, candidates, None,
                                self.rank_capture):   # captures only
            self.nodes += 1
            child, token = self._descend(engine, turn)
            try:
                # `child`, NOT `engine`. These are the same object on
                # the make/unmake path, which hid the bug completely on
                # the case study -- and on the COPY path `child` is the
                # clone that had the capture applied while `engine` is
                # untouched, so quiescence re-searched the parent and
                # resolved nothing. Any game without make/unmake support
                # got a quiescence that either did nothing or, via the
                # line below, crashed outright.
                value = max(value, 1.0 - self._quiesce(
                    child, depth - 1, 1.0 - beta, 1.0 - alpha, me))
            finally:
                # `_ascend`, NOT `restore` directly: the copy path has
                # no token and nothing to undo, and calling `restore`
                # with a `None` token raised AttributeError on the first
                # capture of any non-board game.
                self._ascend(engine, token)
            alpha = max(alpha, value)
            if alpha >= beta:
                break
        return value

