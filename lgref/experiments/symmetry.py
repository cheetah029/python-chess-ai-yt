"""Role symmetries of a game, derived from its description (#474).

THE DEFECT THIS SERVES. The general GDL extractor names coordinates by
absolute value: `cell@1` is the rank as a number, `cell@1is8` is rank 8,
`cell@0=a` is the a-file. `differentials` then pools white's and black's
counts under one name, so a single weight meant "advance" for one colour
and "stay home" for the other. On Royal Chess, a game whose rules are
symmetric under rotating the board and swapping the colours, the
trained GDL evaluation valued mirrored positions 0.19 apart in win
probability on average, always in black's favour.

THE FIX IS A FRAME, AND THE FRAME COMES FROM THE RULES. If a map sigma
on states (a swap of the two roles plus a permutation of constants)
commutes with the rules, then a position and its image are the same
position seen from the other seat, and their values are equal. So the
features of a position are read in ONE frame: the reference role's.
When the other role is to move, the features are read from sigma(state)
with the reference role to move, and each owner is mapped back. Then
V(s) == V(sigma(s)) for any weights, by construction.

NOTHING IS LISTED PER GAME. `detect` finds sigma from the description:

  TYPES        Two argument positions have the same type when one
               variable occupies both in some rule (`distinct` joins
               its two sides). So a rank inside `cell` and a rank
               inside `rank_adj` are one type, while the 1 of
               `turn_number(1)` is a different type even though it is
               spelled the same. A permutation acts per type.
  CANDIDATES   The two roles swap. Each type keeps its constants
               (identity) or, where a static binary relation orders the
               type as a chain (`rank_adj`, `file_adj`), is reversed.
               Every other constant's image is FORCED by the rules:
               `symbol(xplayer,x)` can only map to `symbol(oplayer,o)`,
               and a direction `n` inside `rook_step` can only map to
               `s` once the ranks are reversed. Constants nothing
               forces stay fixed.
  PROOF        A candidate is accepted only if
               - every static relation's full extension maps onto
                 itself (`rank_adj` is stated one way and closed by a
                 rule, so this is checked on what the rules derive,
                 not on how they are written);
               - every other rule maps onto a rule of the description,
                 up to variable renaming, except a set D of rules that
                 each need some `true(...)` fact to fire. D is the
                 EXCEPTION REGION: where no rule of D can fire, the
                 program and its image derive the same atoms, so sigma
                 is a symmetry there;
               - on sampled reachable states outside that region,
                 every role's legal moves, terminal, the goals and the
                 successor under the played joint move all map exactly;
               - it is an involution.
               `init` is NOT part of the check. The value of a position
               does not depend on where the game started: corridor's
               dynamics are symmetric while its start is not, and the
               second player's 77% is a fact about the start.

Royal Chess has one rule in D: `and_white_and_turn_1(white) :-
true(turn_number(1))` (white may not move the boulder on the first
turn). The exception region is the initial position, where the
reference role is to move anyway.

A game with no verified symmetry gets None, and nothing changes. So
does a game with other than two roles, and a GDL-II/III description.
"""

import collections
import hashlib
import itertools
import random


def _is_var(term):
    return isinstance(term, str) and term.startswith('?')


#: Wrappers whose argument is a fluent or an atom rather than a value.
_FLUENT_WRAPPERS = ('true', 'next', 'init', 'base')
_FLUENT = ('fluent',)
_ATOM = ('atom',)


#: Relations the game's outcome is read from, checked whatever reads them.
_KEYWORDS = ('role', 'legal', 'next', 'goal', 'terminal', 'sees')


def _slot(functor, arity, index):
    return ('slot', functor, arity, index)


#: Where a legal move sits, for typing the constants of a bare move.
MOVE_SLOT = _slot('legal', 2, 1)


class _Types(object):
    """Union-find over argument positions and per-clause variables."""

    def __init__(self):
        self.parent = {}

    def find(self, node):
        parent = self.parent
        if node not in parent:
            return node
        root = node
        while parent[root] != root:
            root = parent[root]
        while parent[node] != root:
            parent[node], node = root, parent[node]
        return root

    def union(self, a, b):
        for node in (a, b):
            self.parent.setdefault(node, node)
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[max(ra, rb)] = min(ra, rb)


def _walk(term, node, clause, on_const, on_var=None):
    """Rebuild `term` with each constant replaced by `on_const(c, node)`.

    `node` is the typed position the term sits in. A compound term's
    arguments sit in `(functor, arity, index)`. `distinct` gives each
    side the other side's type. `clause` names the clause, so that a
    variable's node is local to it.
    """
    if _is_var(term):
        if on_var is not None:
            on_var(('var', clause, term), node)
        return term
    if not isinstance(term, tuple):
        return on_const(term, node)
    if not term:
        return term
    functor, args = term[0], term[1:]
    if functor in _FLUENT_WRAPPERS and len(args) == 1:
        return (functor, _walk(args[0], _FLUENT, clause, on_const, on_var))
    if functor == 'not' and len(args) == 1:
        return (functor, _walk(args[0], _ATOM, clause, on_const, on_var))
    if functor == 'distinct' and len(args) == 2:
        a, b = args
        if _is_var(a) and _is_var(b):
            if on_var is not None:
                on_var(('var', clause, a), ('var', clause, b))
            return term
        if _is_var(a) or _is_var(b):
            var = a if _is_var(a) else b
            node = ('var', clause, var)
            return (functor,) + tuple(
                x if _is_var(x) else _walk(x, node, clause, on_const, on_var)
                for x in args)
        return term
    arity = len(args)
    return (functor,) + tuple(
        _walk(arg, _slot(functor, arity, index), clause, on_const, on_var)
        for index, arg in enumerate(args))


def _renamed(head, body):
    """A clause with its variables renamed by first appearance."""
    names = {}

    def rename(term):
        if _is_var(term):
            if term not in names:
                names[term] = '?v{0}'.format(len(names))
            return names[term]
        if isinstance(term, tuple):
            return tuple(rename(x) for x in term)
        return term

    return (rename(head), tuple(rename(b) for b in body))


def _abstract(term):
    if _is_var(term):
        return '?'
    if isinstance(term, tuple):
        return tuple(_abstract(x) for x in term)
    return term


def _canonical(head, body):
    """A clause up to variable renaming AND body order: the body is
    sorted on its literals with variables blanked, then renamed. A
    mirrored rule is often written with its body in mirrored order
    (`~line(x) & ~line(o)`), and the check must not depend on that."""
    ordered = sorted(body, key=lambda b: repr(_abstract(b)))
    return _renamed(head, ordered)


def _ambiguous(body):
    """Two body literals of the same shape: the order they are written
    in cannot be trusted to pair them with another rule's."""
    shapes = [repr(_skeleton(b)) for b in body]
    return len(shapes) != len(set(shapes))


def _clauses(kb):
    """Every clause of a `KnowledgeBase` as `(head, body)`, sorted."""
    out = []
    for pred in sorted(kb.all_predicates()):
        for fact in kb.facts_for(pred):
            out.append((fact, ()))
        for head, body in kb.rules_for(pred):
            out.append((head, tuple(body)))
    return sorted(set(out), key=repr)


def _pred(term):
    return term[0] if isinstance(term, tuple) and term else term


def _matches(pattern, fact):
    """Does `fact` fit `pattern`, variables matching anything?"""
    if _is_var(pattern):
        return True
    if isinstance(pattern, tuple):
        return (isinstance(fact, tuple) and len(fact) == len(pattern)
                and all(_matches(p, f) for p, f in zip(pattern, fact)))
    return pattern == fact


class Hole(object):
    """An undetermined image, while propagating."""

    __slots__ = ('key',)

    def __init__(self, key):
        self.key = key


def _skeleton(term):
    if isinstance(term, Hole):
        return '#'
    if _is_var(term):
        return term
    if isinstance(term, tuple):
        return tuple(_skeleton(x) for x in term)
    return '#'


class RoleSymmetry(object):
    """A verified role swap sigma, and how to apply it to states.

    `swap`         {role: role}, the two roles exchanged.
    `perm`         {(type, constant): image}, for the constants it moves.
    `reference`    the role whose frame features are read in: the one to
                   move in the initial state.
    `guards`       per exception rule, the `true(...)` patterns that must
                   all be present for it to fire.
    `report`       what the detector found, for people.
    """

    def __init__(self, roles, swap, perm, roots, guards, reference,
                 report):
        self.roles = tuple(roles)
        self.swap = dict(swap)
        self.perm = dict(perm)
        self._roots = roots
        self.guards = tuple(tuple(g) for g in guards)
        self.reference = reference
        self.report = report
        self._memo = {}

    def constant(self, value, node):
        if value in self.swap:
            return self.swap[value]
        if not self.perm:
            return value
        return self.perm.get((self._roots.get(node, node), value), value)

    def fact(self, fact):
        """sigma of one ground fluent (memoised)."""
        out = self._memo.get(fact)
        if out is None:
            if len(self._memo) > 200000:
                self._memo.clear()
            out = self._memo[fact] = _walk(fact, _FLUENT, None,
                                           self.constant)
        return out

    def state(self, facts):
        return frozenset(self.fact(f) for f in facts)

    def move(self, move):
        return _walk(move, MOVE_SLOT, None, self.constant)

    def exceptional(self, facts):
        """True where a rule outside the symmetry could fire."""
        for guard in self.guards:
            if all(any(_matches(p, f) for f in facts) for p in guard):
                return True
        return False

    def __repr__(self):
        return 'RoleSymmetry({0})'.format(self.report.get('summary', ''))


_CACHE = {}


def description_key(ggp):
    kb = ggp._rules_kb
    text = repr(_clauses(kb))
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def of_game(game, **options):
    """The verified role symmetry of a game's description, or None.
    `game` is a `GdlGame`, a `GGPGame`, or anything with `.ggp`. Cached
    per description."""
    ggp = getattr(game, 'ggp', game)
    key = getattr(ggp, '_program_key', None)
    if key is None:
        key = description_key(ggp)
    if key not in _CACHE:
        _CACHE[key] = detect(ggp, **options)
    return _CACHE[key]


def detect(ggp, games=4, plies=40, every=2, seed=0, max_candidates=256):
    """The role symmetry of a `GGPGame`'s description, verified, or None.

    The returned object's `report` says why, and `detect.last_report`
    keeps the report of a refusal too.
    """
    report = {'roles': list(ggp.roles)}
    detect.last_report = report
    roles = [str(r) for r in ggp.roles]
    if getattr(ggp, 'dialect', 'GDL-I') != 'GDL-I':
        report['summary'] = 'not GDL-I: no symmetry is used'
        return None
    if len(roles) != 2:
        report['summary'] = '{0} roles: only two-role swaps are used'.format(
            len(roles))
        return None
    swap = {roles[0]: roles[1], roles[1]: roles[0]}
    clauses = _clauses(ggp._rules_kb)

    # ---- types --------------------------------------------------------
    types = _Types()
    occurrences = []

    def note(value, node):
        occurrences.append((node, value))
        return value

    for index, (head, body) in enumerate(clauses):
        for term in (head,) + body:
            _walk(term, _ATOM, index, note, types.union)

    # ---- static relations: their full extensions ----------------------
    fixed, extension = set(), {}
    program = getattr(ggp, '_program', None)
    if program is not None:
        try:
            model = program.static()
            fixed = set(program._fixed) - {'init'}
            extension = dict((p, set(model.rel.get(p, ()))) for p in fixed)
        except Exception:
            fixed, extension = set(), {}
    for rows in extension.values():
        for row in rows:
            _walk(row, _ATOM, None, note)

    roots = {}
    domain = collections.defaultdict(set)
    for node, value in occurrences:
        root = types.find(node)
        roots[node] = root
        if value not in swap:
            domain[root].add(value)
    for node in list(types.parent):
        roots[node] = types.find(node)

    dynamic = [c for c in clauses
               if _pred(c[0]) not in fixed and _pred(c[0]) != 'init']
    # ONLY THE STATIC RELATIONS THE GAME CONSULTS must map onto
    # themselves: those a dynamic rule reads, and the keywords. Royal
    # Chess orders its ranks with `rank_upward`, which a rank reversal
    # turns into its inverse -- and that is fine, because only
    # `rank_gap` and `diag_step` read it, and THEIR extensions map.
    consulted = set(_KEYWORDS)
    for _head, body in dynamic:
        for literal in body:
            consulted.add(_pred(literal[1] if _pred(literal) == 'not'
                                else literal))
    every_static = extension
    extension = dict((p, rows) for p, rows in extension.items()
                     if p in consulted)
    canonical = set(_canonical(h, b) for h, b in dynamic)
    by_skeleton = collections.defaultdict(list)
    for clause in set(_renamed(h, b) for h, b in dynamic):
        by_skeleton[_skeleton(clause)].append(clause)
    for rows in extension.values():
        for row in rows:
            by_skeleton[_skeleton((row, ()))].append((row, ()))

    # ---- candidate reversals: chains in static binary relations -------
    reversals = collections.defaultdict(list)
    for pred in sorted(fixed):
        rows = every_static[pred]
        if not rows or any(len(r) != 3 for r in rows):
            continue
        a_node, b_node = _slot(pred, 2, 0), _slot(pred, 2, 1)
        root = types.find(a_node)
        if root != types.find(b_node):
            continue
        chain = _chain(set(frozenset(r[1:]) for r in rows if r[1] != r[2]))
        if chain is None or len(chain) < 2 or set(chain) & set(swap):
            continue
        flip = dict(zip(chain, reversed(chain)))
        if flip not in reversals[root]:
            reversals[root].append(flip)
    chain_types = sorted(reversals, key=repr)
    choices = [[None] + reversals[t] for t in chain_types]
    report['chain_types'] = [sorted(reversals[t][0]) for t in chain_types]

    # Fewest reversals first, so the simplest symmetry wins.
    combos = sorted(itertools.product(*choices),
                    key=lambda c: sum(1 for x in c if x is not None))
    tried = 0
    refusals = []
    for combo in combos[:max_candidates]:
        tried += 1
        perm = {}
        for root, flip in zip(chain_types, combo):
            if flip:
                for a, b in flip.items():
                    perm[(root, a)] = b
        perm = _propagate(perm, swap, roots, dynamic, extension,
                          by_skeleton)
        if perm is None:
            refusals.append('propagation conflict')
            continue
        verdict = _verify(perm, swap, roots, domain, dynamic, canonical,
                          extension)
        if isinstance(verdict, str):
            refusals.append(verdict)
            continue
        guards = verdict
        reference = _reference(ggp)
        symmetry = RoleSymmetry(roles, swap, perm, roots, guards,
                                reference, report)
        sampled = _sample_check(ggp, symmetry, games, plies, every, seed)
        if isinstance(sampled, str):
            refusals.append(sampled)
            continue
        moved = sorted(set('{0}->{1}'.format(c, i)
                           for (_r, c), i in perm.items() if c != i))
        report.update({
            'summary': 'role swap {0}<->{1}; {2} constants move; '
                       '{3} exception rule(s)'.format(
                           roles[0], roles[1], len(moved), len(guards)),
            'moved': moved,
            'exception_guards': [[repr(p) for p in g] for g in guards],
            'reference': reference,
            'init_invariant': _init_invariant(ggp, symmetry),
            'sampled_states': sampled,
            'candidates_tried': tried,
        })
        return symmetry
    report['summary'] = 'no verified role symmetry ({0} candidates)'.format(
        tried)
    report['refusals'] = refusals[:8]
    return None


detect.last_report = None


def _chain(edges):
    """The constants of an undirected simple path, end to end, or None."""
    adjacent = collections.defaultdict(set)
    for edge in edges:
        if len(edge) != 2:
            return None
        a, b = sorted(edge)
        adjacent[a].add(b)
        adjacent[b].add(a)
    if not adjacent or len(edges) != len(adjacent) - 1:
        return None
    ends = sorted(n for n, near in adjacent.items() if len(near) == 1)
    if len(ends) != 2 or any(len(n) > 2 for n in adjacent.values()):
        return None
    chain, previous = [ends[0]], None
    while len(chain) < len(adjacent):
        step = [n for n in adjacent[chain[-1]] if n != previous]
        if len(step) != 1:
            return None
        previous = chain[-1]
        chain.append(step[0])
    return chain


def _image(term, clause, perm, swap, roots, holes):
    def on_const(value, node):
        if value in swap:
            return swap[value]
        key = (roots.get(node, node), value)
        if key in perm:
            return perm[key]
        if holes:
            return Hole(key)
        return value
    return _walk(term, _ATOM, clause, on_const)


def _bind(pattern, target, binding):
    if isinstance(pattern, Hole):
        if _is_var(target) or isinstance(target, tuple):
            return False
        if binding.get(pattern.key, target) != target:
            return False
        binding[pattern.key] = target
        return True
    if isinstance(pattern, tuple):
        return (isinstance(target, tuple) and len(target) == len(pattern)
                and all(_bind(p, t, binding)
                        for p, t in zip(pattern, target)))
    return pattern == target


def _leaves(term, out):
    """Constants and holes of a term, in order (variables skipped)."""
    if isinstance(term, tuple):
        for item in term:
            _leaves(item, out)
    elif not _is_var(term):
        out.append(term)
    return out


def _propagate(perm, swap, roots, dynamic, extension, by_skeleton):
    """Extend `perm` with every image the rules force. None on a
    conflict.

    A rule's image with an undetermined constant (a Hole) is matched
    against the rules of the same shape that agree on every determined
    constant. If exactly one fits, the holes take its values.
    """
    perm = dict(perm)
    sources = [(h, b, i) for i, (h, b) in enumerate(dynamic)
               if not _ambiguous(b)]
    for rows in extension.values():
        sources.extend((row, (), None) for row in rows)
    index = {}

    def candidates(skeleton, mask, known):
        key = (skeleton, mask)
        table = index.get(key)
        if table is None:
            table = index[key] = collections.defaultdict(list)
            for clause in by_skeleton.get(skeleton, ()):
                leaves = _leaves(clause, [])
                if len(leaves) != len(mask):
                    continue
                table[tuple(x for x, m in zip(leaves, mask) if not m)
                      ].append(clause)
        return table.get(known, ())

    pending = list(sources)
    while pending:
        progress = False
        remaining = []
        for head, body, number in pending:
            image = tuple(_image(t, number, perm, swap, roots, True)
                          for t in (head,) + body)
            pattern = _renamed(image[0], image[1:])
            leaves = _leaves(pattern, [])
            mask = tuple(isinstance(x, Hole) for x in leaves)
            if not any(mask):
                continue
            known = tuple(x for x, m in zip(leaves, mask) if not m)
            found = []
            for candidate in candidates(_skeleton(pattern), mask, known):
                binding = {}
                if _bind(pattern, candidate, binding):
                    if binding not in found:
                        found.append(binding)
                    if len(found) > 1:
                        break
            if len(found) != 1:
                remaining.append((head, body, number))
                continue
            for key, value in found[0].items():
                if perm.get(key, value) != value:
                    return None
                perm[key] = value
            progress = True
        if not progress:
            break
        pending = remaining
    return perm


def _has_hole(term):
    if isinstance(term, Hole):
        return True
    if isinstance(term, tuple):
        return any(_has_hole(x) for x in term)
    return False


def _verify(perm, swap, roots, domain, dynamic, canonical, extension):
    """The exception guards if `perm` passes the rule check, else a
    reason."""
    # A permutation of each type, and an involution.
    by_root = collections.defaultdict(dict)
    for (root, value), image in perm.items():
        by_root[root][value] = image
    for root, mapping in by_root.items():
        if sorted(mapping.values()) != sorted(mapping):
            return 'not a permutation of one type'
        for value, image in mapping.items():
            if mapping.get(image, image) != value:
                return 'not an involution'
    for pred, rows in extension.items():
        mapped = set(_image(r, None, perm, swap, roots, False)
                     for r in rows)
        if mapped != rows:
            return 'static relation {0} does not map onto itself'.format(
                pred)
    autos = {}
    images = set()
    unresolved = []
    for index, (head, body) in enumerate(dynamic):
        mapped = tuple(_image(t, index, perm, swap, roots, False)
                       for t in (head,) + body)
        key = _canonical(mapped[0], mapped[1:])
        if key not in canonical:
            key = _resolve(mapped, canonical, extension, autos)
        if key is None:
            unresolved.append(((head,) + body, mapped))
        else:
            images.add(key)
    guards = []
    differing = [m for pair in unresolved for m in pair]
    differing.extend((h,) + b for h, b in canonical - images)
    for clause in sorted(set(differing), key=repr):
        head, body = clause[0], clause[1:]
        guard = [b[1] for b in body
                 if isinstance(b, tuple) and b and b[0] == 'true']
        if not guard:
            return 'a differing rule needs no state to fire: {0!r}'.format(
                head)
        if guard not in guards:
            guards.append(guard)
    return guards


def _automorphisms(rows):
    """Permutations of a static relation's arguments that map its
    extension onto itself: `manhattan(F1,R1,F2,R2,D)` is the same with
    the two squares exchanged."""
    if not rows:
        return []
    arity = len(next(iter(rows))) - 1
    if arity < 2 or arity > 6 or any(len(r) != arity + 1 for r in rows):
        return []
    out = []
    for order in itertools.permutations(range(arity)):
        if list(order) == list(range(arity)):
            continue
        if all((r[0],) + tuple(r[1 + i] for i in order) in rows
               for r in rows):
            out.append(order)
    return out


def _resolve(mapped, canonical, extension, autos, limit=256):
    """`mapped` up to argument symmetries of the static relations it
    reads, if some arrangement is a rule of the description.

    `royal_pair_after(M,D) :- royal_after(M,white,WF,WR) &
    royal_after(M,black,BF,BR) & manhattan(WF,WR,BF,BR,D)` maps to the
    same rule with the two squares exchanged inside `manhattan`, which
    is the same rule because `manhattan` is symmetric in its squares --
    a fact about its extension, read from the extension."""
    head, body = mapped[0], list(mapped[1:])
    slots = []
    for position, literal in enumerate(body):
        negated = _pred(literal) == 'not'
        atom = literal[1] if negated else literal
        pred = _pred(atom)
        if pred in extension and isinstance(atom, tuple):
            if pred not in autos:
                autos[pred] = _automorphisms(extension[pred])
            if autos[pred]:
                slots.append((position, negated, atom, autos[pred]))
    if not slots:
        return None
    options = [[None] + orders for _p, _n, _a, orders in slots]
    for count, combo in enumerate(itertools.product(*options)):
        if count >= limit:
            break
        if all(order is None for order in combo):
            continue
        trial = list(body)
        for (position, negated, atom, _orders), order in zip(slots, combo):
            if order is None:
                continue
            moved = (atom[0],) + tuple(atom[1 + i] for i in order)
            trial[position] = ('not', moved) if negated else moved
        key = _canonical(head, trial)
        if key in canonical:
            return key
    return None


def _reference(ggp):
    """The role to move in the initial state."""
    from lgref.experiments.gdl import GdlGame
    import copy

    clone = copy.deepcopy(ggp)
    clone.state = clone._initial_state()
    return GdlGame(clone).current_player


def _init_invariant(ggp, symmetry):
    initial = frozenset(ggp._initial_state())
    return symmetry.state(initial) == initial


def _goals(ggp, roles):
    out = {}
    for role in roles:
        try:
            out[role] = ggp.goal(role)
        except Exception:
            out[role] = None
    return out


def _sample_check(ggp, symmetry, games, plies, every, seed):
    """Number of sampled states that map exactly, or a reason."""
    from lgref.experiments.gdl import GdlGame
    import copy

    rng = random.Random(seed)
    probe = copy.deepcopy(ggp)
    roles = symmetry.roles
    swap = symmetry.swap
    checked = 0
    for _game in range(games):
        game = GdlGame(copy.deepcopy(ggp))
        game.ggp.state = game.ggp._initial_state()
        for ply in range(plies + 1):
            state = frozenset(game.ggp.state)
            over = game.is_game_over()
            turns = [] if over else game.get_all_legal_turns()
            if ply % every == 0 and not symmetry.exceptional(state):
                image = symmetry.state(state)
                if symmetry.exceptional(image):
                    return 'the exception region is not closed under sigma'
                probe.state = set(state)
                terminal = bool(probe.is_terminal())
                legal = dict((r, set(probe.legal_moves(r))) for r in roles)
                goals = _goals(probe, roles) if terminal else None
                probe.state = set(image)
                if bool(probe.is_terminal()) != terminal:
                    return 'terminal differs at a sampled state'
                for role in roles:
                    mine = set(symmetry.move(m) for m in legal[role])
                    if mine != set(probe.legal_moves(swap[role])):
                        return 'legal moves differ at a sampled state'
                if terminal:
                    theirs = _goals(probe, roles)
                    if any(goals[r] != theirs[swap[r]] for r in roles):
                        return 'goals differ at a sampled state'
                if turns:
                    joint = _joint(probe, state, roles, turns, rng)
                    probe.state = set(state)
                    probe.step(joint)
                    after = frozenset(probe.state)
                    probe.state = set(image)
                    probe.step(dict((swap[r], symmetry.move(m))
                                    for r, m in joint.items()))
                    if frozenset(probe.state) != symmetry.state(after):
                        return 'successor differs at a sampled state'
                checked += 1
            if not turns:
                break
            game.execute_turn(rng.choice(turns))
    if not checked:
        return 'no state was sampled'
    return checked


def _joint(probe, state, roles, turns, rng):
    from lgref.experiments.gdl import GdlGame

    mover, move = rng.choice(turns)
    probe.state = set(state)
    joint = {}
    for role in roles:
        if role == mover:
            joint[role] = move
            continue
        options = sorted(probe.legal_moves(role), key=repr)
        idle = [o for o in options
                if (o[0] if isinstance(o, tuple) else o) in GdlGame.IDLE]
        joint[role] = (idle or options or [None])[0]
    return joint


# ---- the frame ---------------------------------------------------------

def in_frame(symmetry, state, mover):
    """`(state, mover, swap)` to read features from.

    `swap` is None when the position is read as it is: no symmetry, the
    reference role to move, or a state in the exception region.
    Otherwise the state is sigma(state), the mover is the reference
    role, and features' owners must be mapped back through `swap`.
    """
    if (not ENABLED or symmetry is None or mover == symmetry.reference
            or mover not in symmetry.swap
            or symmetry.exceptional(state)):
        return state, mover, None
    return symmetry.state(state), symmetry.swap[mover], symmetry.swap


def relabel(counts, swap):
    """`{(owner, name): value}` with each role owner swapped back."""
    if swap is None:
        return counts
    return dict(((swap.get(owner, owner), name), value)
                for (owner, name), value in counts.items())


#: Set to False ONLY by the mutation test, to prove the symmetry test
#: can fail: features are then read in the absolute frame.
ENABLED = True
