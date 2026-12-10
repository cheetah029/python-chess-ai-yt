"""Lockstep play: the engine and the GDL play the SAME game, each
evolving its own state, compared at every ply (issue #450).

WHY. The older cross-validation (`ggp.cross_validation`) injects the
ENGINE's state into the GDL at every comparison, so the GDL's own
`next` rules -- every transition, every flag's birth and expiry, the
repetition and Tiny Endgame counts -- were never tested. Here the GDL
starts from `init` (or from one converted position, for a scenario) and
from then on advances only by its own `next`. At every ply, three
things are compared:

1. the legal-move SETS, in canonical form (`canonical_moves`);
2. the full state, the engine's mapped through the converter
   (`comparable_state`);
3. terminal, and the goal values once terminal.

The turn played is drawn by a seeded `policy` from the ENGINE's legal
turns and translated to the GDL. A ply whose sets differ stops the game
with a report. Equal sets make the translation exact.

A disagreement is a bug on one side. RULEBOOK.md decides which.
"""

from .cross_validation import (board_to_gdl_facts, turn_to_gdl_move,
                               _normalize_manipulate)


#: Fluents the comparison leaves out, each with the reason.
NOT_COMPARED = {
    # The GDL's turn counter stops at 10 (only turn 1 matters, for the
    # boulder ban); the converter writes the engine's raw turn number.
    'turn_number': 'only turn_number(1) is read by any rule',
    # The Repetition Rule's own history: the engine keeps it as a dict of
    # state hashes, the GDL as identity terms. Compared through its
    # EFFECT (the legal-move sets), not its spelling.
    'state_repetition_count': 'repetition history; compared through legality',
}


def stale_freezes(facts, mover):
    """Squares of the MOVER's opponent that carry a manipulation freeze.

    INVARIANT (user, 2026-11-28): a manipulated piece is frozen only for
    its owner's immediate next turn, never on the manipulator's turn, so
    at the start of a turn no opponent piece may be frozen. A stale
    freeze would make the bishop's teleport-safety check treat that
    enemy as harmless."""
    owner = {(f[1], f[2]): f[3] for f in facts
             if isinstance(f, tuple) and f and f[0] == 'cell'}
    return sorted((f[1], f[2]) for f in facts
                  if isinstance(f, tuple) and f
                  and f[0] == 'manipulation_freeze'
                  and owner.get((f[1], f[2])) not in (mover, None))


def canonical_moves(moves):
    """GDL move terms in the engine's granularity (a manipulation does not
    name the queen that makes it; every queen with sight of the target
    yields the same successor)."""
    return frozenset(_normalize_manipulate(m) for m in moves
                     if isinstance(m, tuple))


def comparable_state(facts):
    return frozenset(f for f in facts
                     if not (isinstance(f, tuple) and f
                             and f[0] in NOT_COMPARED))


def engine_moves(engine):
    """{canonical GDL term: engine Turn} for the engine's legal turns,
    plus the turns the translator cannot express."""
    turns = engine.get_all_legal_turns()
    out, untranslatable = {}, []
    for turn in turns:
        term = turn_to_gdl_move(turn)
        if term is None:
            untranslatable.append(turn)
        else:
            out.setdefault(term, turn)
    return out, untranslatable


def _winner_goals(engine):
    if engine.winner == 'white':
        return {'white': 100, 'black': 0}
    if engine.winner == 'black':
        return {'white': 0, 'black': 100}
    return None


class Disagreement(Exception):
    def __init__(self, ply, kind, detail):
        Exception.__init__(self, '{0} at ply {1}: {2}'.format(kind, ply,
                                                              detail))
        self.ply, self.kind, self.detail = ply, kind, detail


def play(engine, ggp, policy, max_plies=None, compare_state=True,
         on_ply=None):
    """Play one game in lockstep. Returns the number of plies played and
    the ending ('white' / 'black' winner, or None if cut by max_plies).
    Raises Disagreement at the first difference."""
    ply = 0
    while True:
        player = engine.current_player
        if compare_state:
            mine = comparable_state(board_to_gdl_facts(engine.board, player))
            theirs = comparable_state(ggp.state)
            if mine != theirs:
                raise Disagreement(ply, 'state', {
                    'engine_only': sorted(mine - theirs),
                    'gdl_only': sorted(theirs - mine)})
        for side, facts in (('engine', mine if compare_state else
                              board_to_gdl_facts(engine.board, player)),
                            ('gdl', ggp.state)):
            stale = stale_freezes(facts, player)
            if stale:
                raise Disagreement(ply, 'stale_freeze',
                                   {'side': side, 'squares': stale})
        over = engine.is_game_over()
        terminal = ggp.is_terminal()
        if over != terminal:
            raise Disagreement(ply, 'terminal',
                               {'engine': over, 'gdl': terminal,
                                'winner': engine.winner})
        if over:
            goals = {r: ggp.goal(r) for r in ggp.roles}
            if goals != _winner_goals(engine):
                raise Disagreement(ply, 'goal', {'engine': engine.winner,
                                                 'gdl': goals})
            return ply, engine.winner
        if max_plies is not None and ply >= max_plies:
            return ply, None
        by_term, untranslatable = engine_moves(engine)
        if untranslatable:
            raise Disagreement(ply, 'untranslatable',
                               [str(t) for t in untranslatable])
        gdl_moves = ggp.legal_moves(player)
        gdl_set = canonical_moves(gdl_moves)
        if gdl_set != frozenset(by_term):
            raise Disagreement(ply, 'legal', {
                'engine_only': sorted(frozenset(by_term) - gdl_set),
                'gdl_only': sorted(gdl_set - frozenset(by_term))})
        term = policy(sorted(by_term), engine, ply)
        turn = by_term[term]
        gdl_move = next(m for m in sorted(gdl_moves, key=repr)
                        if isinstance(m, tuple)
                        and _normalize_manipulate(m) == term)
        other = [r for r in ggp.roles if r != player][0]
        engine.execute_turn(turn)
        ggp.step({player: gdl_move, other: 'noop'})
        ply += 1
        if on_ply is not None:
            on_ply(ply, term)


def random_policy(rng):
    def choose(terms, engine, ply):
        return terms[rng.randrange(len(terms))]
    return choose


def _reversible(board, t):
    """A turn that captures nothing and moves no pawn forward: a
    transformation, an ordinary move, or a manipulation (the queen moves
    an enemy piece onto an empty square, a pawn only sideways)."""
    if t[0] == 'transform':
        return True
    if t[0] == 'manipulate' and len(t) in (5, 7):
        # The engine's term is (manipulate, EF, ER, TF, TR); the GDL's
        # also names the queen's square first.
        ef, er_, tf, tr_ = t[-4:]
        er, ec = 8 - int(er_), ord(ef) - ord('a')
        tr, tc = 8 - int(tr_), ord(tf) - ord('a')
        if board.squares[tr][tc].piece is not None:
            return False
        moved = board.squares[er][ec].piece
        return not (moved is not None and moved.name == 'pawn'
                    and er_ != tr_)
    if t[0] == 'move' and len(t) == 6:
        tr, tc = 8 - int(t[5]), ord(t[4]) - ord('a')
        if board.squares[tr][tc].piece is not None:
            return False
        return not (t[1] == 'pawn' and t[3] != t[5])
    return False


def shuffle_policy(rng, quiet=0.95):
    """Mostly REVERSIBLE turns, so positions recur and the third-
    occurrence rule is actually reached: with probability `quiet` a turn
    that captures nothing and moves no pawn forward."""
    def choose(terms, engine, ply):
        board = engine.board
        reversible = []
        for t in terms:
            if t[0] == 'move' and len(t) == 6:
                tr, tc = 8 - int(t[5]), ord(t[4]) - ord('a')
                if board.squares[tr][tc].piece is not None:
                    continue
                if t[1] == 'pawn' and t[3] != t[5]:
                    continue
                reversible.append(t)
            elif t[0] == 'transform':
                reversible.append(t)
        if reversible and rng.random() < quiet:
            return reversible[rng.randrange(len(reversible))]
        return terms[rng.randrange(len(terms))]
    return choose


def successor_count(engine, turn):
    """How often the state `turn` would produce has occurred already
    (engine history), via the engine's own repetition simulation."""
    from board import Board
    if turn.move_obj is None:
        return 0
    board = engine.board
    real = Board.get_state_hash
    seen = []

    def spy(self, next_player):
        state = real(self, next_player)
        seen.append(state)
        return state
    Board.get_state_hash = spy
    try:
        board.would_cause_repetition(turn.piece, turn.move_obj,
                                     engine.current_player)
    finally:
        Board.get_state_hash = real
    return board.state_history.get(seen[-1], 0) if seen else 0


def repetition_seeking_policy(rng, seek=0.8):
    """Steer INTO repetition: with probability `seek`, a turn whose
    resulting state has already occurred the most times (so the
    third-occurrence rule is reached and, when every turn is forbidden,
    a player loses by it)."""
    def choose(terms, engine, ply):
        if rng.random() >= seek:
            return terms[rng.randrange(len(terms))]
        by_term, _ = engine_moves(engine)
        quiet = [t for t in terms if _reversible(engine.board, t)] or terms
        scored = [(successor_count(engine, by_term[t]), t) for t in quiet]
        best = max(s for s, _t in scored)
        top = [t for s, t in scored if s == best]
        return top[rng.randrange(len(top))]
    return choose


def play_tracked(engine, ggp, policy, max_plies=None):
    """`play`, and a count of the rare events the game went through, so
    a test can insist they were actually reached."""
    seen = {'plies': 0, 'repetition_blocks': 0, 'tiny_activated': 0,
            'tiny_reset': 0, 'tiny_deactivated': 0, 'promotions': set(),
            'jump_captures': 0, 'manipulated_jump_captures': 0,
            'king_takes_boulder': 0, 'transforms': 0, 'manipulations': 0,
            'reactive_captures': 0, 'boulder_moves': 0}
    before = {'active': engine.board.tiny_endgame_active}

    def on_ply(ply, term):
        board = engine.board
        active = board.tiny_endgame_active
        if active and not before['active']:
            seen['tiny_activated'] += 1
        if before['active'] and not active:
            seen['tiny_deactivated'] += 1
        if before['active'] and active and before.get('capture'):
            seen['tiny_reset'] += 1
        before['active'] = active
        kind = term[0]
        if kind in ('promote', 'manipulate_promote'):
            seen['promotions'].add(term[-1])
        if kind == 'jump_capture':
            seen['jump_captures'] += 1
        if kind == 'manipulate_jump_capture':
            seen['manipulated_jump_captures'] += 1
        if kind == 'transform':
            seen['transforms'] += 1
        if kind in ('manipulate', 'manipulate_promote',
                    'manipulate_jump_capture'):
            seen['manipulations'] += 1
        if kind == 'reactive_capture':
            seen['reactive_captures'] += 1
        if kind == 'move' and term[1] == 'boulder':
            seen['boulder_moves'] += 1
        if before.pop('takes_boulder', False):
            seen['king_takes_boulder'] += 1

    def steer(terms, eng, ply):
        term = policy(terms, eng, ply)
        board = eng.board
        before['capture'] = not _reversible(board, term) \
            and term[0] != 'transform'
        if term[0] == 'move' and term[1] == 'king' and len(term) == 6:
            r, c = 8 - int(term[5]), ord(term[4]) - ord('a')
            target = board.squares[r][c].piece
            before['takes_boulder'] = (target is not None
                                       and target.color == 'none')
        return term

    plies, winner = play(engine, ggp, steer, max_plies=max_plies,
                         on_ply=on_ply)
    seen['plies'] = plies
    seen['repetition_blocks'] = getattr(engine, '_repetition_blocks', 0)
    seen['promotions'] = sorted(seen['promotions'])
    return winner, seen
