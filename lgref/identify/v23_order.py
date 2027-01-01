"""V2.3's final amendment (#653): order-free grouping. Used ONLY by `lgref_v23_c3f12l`.

The user's decision of 2026-12-22: no decision may depend on the order of the statements, on
their names, or on any other arbitrary choice. The amendment is a set of order-free replacements,
each chosen on the development games (docs/paper-a/runs/sweep_3c/extra/). It is accepted only
if the invariance property test shows zero differences (18 games x 5 transforms x 10 trials).

Every replacement is switched on only inside `scope()`, which only `lgref_v23_c3f12l` enters.
With the scope closed, every shared function behaves exactly as before, so V0-V2.2, C3F and 12k
are unchanged.

The pieces:

1. Content labels (`slot_labels`): Weisfeiler-Lehman over five kinds of node, refined until stable.
   - statements, starting from V2.2's structural signature;
   - atoms (constants and relation names), starting as 'atom';
   - argument slots, a path of (functor, index) steps, starting as 'slot'. A body literal's
     place in its conjunction or disjunction is NOT a slot;
   - per-statement variables, starting as 'var';
   - occurrences, starting as 'occ'. Each links its statement, its slot and its atom or variable.
   The typed statement graph's edges are kept. A consistent permutation of a relation's
   arguments maps slots onto slots, and no name enters a label.
2. Content ids (`ranked_nodes`): each statement's id is its rank in the label order,
   zero-padded to the width of the description's size, then '#index'. The rank is unique and
   decides every comparison of ids. The index is kept only because measurement code reads a
   position from the id.
3. The consensus start order (`start_order`): a per-statement key, sha256(run seed | label after
   START_ROUNDS rounds), replaces the seeded shuffle of the file order. It is the run's seeded
   randomness, not an arbitrary pick. START_ROUNDS = 2 was chosen from 1, 2, 3 and 6: 1 fails
   the property test, and 2 is best on the local-edit rewrites.
4. Symmetrized co-assignment (`symmetrize`): the co-assignment counts are averaged over the PAIRS of
   statements that are alike, so nothing depends on which of them came first. Until 2026-12-25 they were
   averaged over single statements that are alike, which mixed pairs that are not: `index(1)` with
   `index(2)` counted half when the description also held a renamed copy of `index`.
   Consensus groups that are mirror images of each other then become one group (`join_mirrors`).
5. Names in their GDL category (`category_names`): the method reads the description with relation
   constants, function constants and object constants prefixed apart, which is the same game, so
   no step can match a fluent, an action or a constant with a relation of the same name.
6. The remaining tie rules switched by `active()`:
   - action families and predicate variants compare rules by `canonical_body`;
   - C11' keeps the tied groups whose rules conclude something of the most similar form
     (`closest_heads`), and joins every group still tied after that (no hash pick);
   - the plumbing attacher takes the strongest total link weight, and on an exact tie the stub
     stays apart;
   - generic_group takes the group of strongest total weight, and on a tie none;
   - a predicate variant matching several bases gets no base;
   - a fluent-flow bridge feeding several relations goes to the one with the most rules, and on a
     tie stays in the grouping.
7. One standard form (`standard_form`): before anything else, the statements, the conditions of each
   rule, the names and the variables are put in an order read from the content labels alone. Whatever
   a later step decides, it cannot depend on how the file was written. Rules are compared by an exact
   normal form (`canonical_body`), not by the order their conditions were written in.
8. `SUBJECT_FLOOR`: an action's argument names its subject (which piece, which good) only if it takes at
   least 4 different constants, instead of 2. At 2, "take 1" and "take 2" were two subjects. Chosen from
   2, 3, 4 and 5 (docs/paper-a/runs/sweep_3c/extra/): 5 loses three homestead rules in the removal check.
9. Helpers: one is split by subject only if its rules name at least `PARTS_FLOOR` = 3 subjects, instead of 2
   (one development input, +0.0017; 4 gives the same); and a helper split between groups goes to the group
   holding most of its rules, without first counting the actions its users name (two inputs, +0.0001 mean).
10. The consensus runs (`RUNS`): 32 instead of 12k's 16. How the runs are combined was changed on 2026-12-29 (`agreeing`,
   piece 28); until then two statements were together if 0.95 of the runs had them so, instead of 12k's 0.9, which
   was tuned under the file-order start. Chosen from runs 16/32/64 x share 0.85/0.9/0.95: the
   fewest runs at which the most development games keep 12k's groups (64 gives the same groups).
   They were chosen before the averaging was corrected (piece 4) and before piece 11; every other pair was
   tried again on the final method (docs/paper-a/runs/final_screen/).
11. A statement's own move comes first (2026-12-25). V2.2 took statements that read alike under different
   moves (`v2.action_families`) out of their moves' groups: "the old square empties" for a step and for a
   capture were one group, and neither move was whole. A family now forms only among statements about no
   single move, unless it is a rule of the game rather than of one move (`shared_rules`): `next` statements
   for at least FAMILY_MOVES moves and more than half of the game's moves, holding everything those moves do
   to that fluent, such as royal status following the queen in Royal Chess. No development game has such a
   family, so that exception rests on Royal Chess alone. Evidence: docs/paper-a/runs/final_screen/.
   Such a rule also takes in the group of that fluent's other `next` rules (`join_frames`), if that group
   is about no single move: how royal status follows the queen, and that it otherwise stays.
12. Reading Royal Chess's groups gave these (2026-12-25; docs/paper-a/runs/final_screen/):
   - a statement's subject is the one its own move names (`named_by_move`): `move(queen, ...)` is about the
     queen, also when its conditions mention the rook whose steps she borrows;
   - the permission of a move that nothing reads leaves a group about another move for the one group that
     changes what the permission reads (`place_waiting`): `noop` goes with whose turn it is;
   - a helper with one statement per piece stays whole if it has users and none of them, directly or through
     other helpers, is about a move those pieces belong to (`whole_table`): the forms a promotion may take are
     one table, not a line for each piece;
   - a statement that only passes on a helper joins the group with most of that helper's rules only if that
     group holds more than half of them (`v23.attacher`);
   - a finished group of LARGE or more statements about no move is divided by the same consensus, run on
     it alone (`divide`); a piece of one statement goes to the piece or group that uses it, or nothing is divided;
   - a lone ending statement joins the other ending statements if they read a fluent it reads (`place_endings`);
   - helpers that are the only outside readers of a fluent join the group that keeps it (`place_state_helpers`);
   - when the game ends and who wins are one rule if they use the same helper (`join_endings`): the user's decision,
     as in the Royal Chess rulebook; blind reviewers preferred two groups;
   - a rule by which a fluent stays unless a move or something else happens leaves that move's group for the group
     that sets the fluent (`place_stays`): homestead's flock, with its wolves and lambs, is not a purchase;
   - a statement that reads a move naming no piece is about no piece, whatever else it mentions
     (`v2.rule_keys`): what arms every bishop after any piece's move is a rule about moving;
   - a permission is linked to the `next` rules that read its move and the helpers those use, not to
     statements that only tell a player something (`carriers`, `graph._legality_edges`).
13. Helpers go where they are used (`with_their_users`, 2026-12-25): a connected set of helper definitions
   that the rest of its group neither uses nor serves goes to the one group that holds all its users. Found by
   working on the losses that were left; three blind reviewers were 16 to 1 for it, with 1 tie. Evidence:
   docs/paper-a/runs/final_screen/.

Added after the second freeze (2026-12-26) was lifted, before any test or held-out result was read (evidence:
docs/paper-a/runs/unexamined/):
14. Values that are one choice written out are no subjects (`alike_values`): "move in any direction" as four rules,
   one for each direction, is still one move.
15. The list of the players goes with the starting position (`players_with_setup`), not with the rule about how the
   game ends, so that taking that rule away leaves a game.
16. A helper nothing in its group uses, and that uses nothing there, goes where it is used (`strangers_home`).
17. A near-copy of a relation, and a helper that is only ever denied, go to the one rule they serve (`serve`).
18. Conditions pulled out of a rule under a name of their own are read inside it (`within_their_user`), if they are
   PULLED_OUT of the rules or more, or if one of them ended up away from its rule before large groups are divided. In
   the first case equal ones are not taken for copies of one helper, and conditions on tables count too.
19. Copies and near-copies of a helper are found in whatever order they list their arguments (`ArgumentOrders`).
20. A rule written out for every row of a table is read as one rule with the table as a condition (`fold_cases`).
21. Names for single conditions are read as the conditions, where there are many of them (`read_names`).
22. Rules that are one rule with a helper written out are read with the helper, if it is still there and this is done more
   than once (`fold_helpers`).
23. Statements that nothing uses and that only repeat others (a second copy of what the moves change) do not decide what
   belongs together: they are put beside what they repeat (`unused_copies`).
24. Moves that are listed first, of which some are then ruled out, are read as permissions (`permissions`).
25. What the players are told (`sees`), said by two rules or more, is one group (`messages`).
26. A rule left alone that records something joins the one group that reads it (`lone_records`).
Added on 2026-12-29, when the user had asked for rewordings that keep the meaning and not only the form (evidence: .../equiv):
27. Rules that say the same in another way are read as one: a rule written once for one value and once for all others
   (`fold_values`), a helper that only names a denial (`named_denials`), a condition that repeats what a variable can be
   (`without_sure_ranges`), a fact for each player (`players_facts`), and a rule about the players written with a table
   of them or as its two cases (`player_cases`, `lone_cases`): "nothing to do" and "the turn passes" are one group in every wording.
28. The consensus runs are combined by average agreement (`agreeing`), so that two runs that differ cut no group.
29. What the endings rest on is always apart from them (`join_endings`); a fact that simply stays goes to what makes it true
   (`place_kept`), an effect no move makes to its cause (`place_effects`); helpers make no group to be divided (`fitting`).
30. What most moves record about the last turn is one rule of the game (`turn_records`).
31. What decides a fact that only holds until the next turn is one rule with its tests, whichever moves set it (`one_state`).
32. Whose turn it is, and that the others then have nothing to do, is one rule, in the wordings tried and for any
   number of players (`turn_rules`, `join_turns`). 33. Endings left in two groups are one (`whole_endings`).
34. "It is not your turn" is "it is the other player's turn", if two play and exactly one has the turn (`turn_by_table`); where few rules
   are about the players only, one written for each of them is read as the one rule it is (`one_for_both`).
Pieces 16 and 17, and `join_endings`, see through mere names (`_uses`).

A statement may be in several groups: one that was taken out of the grouping and is needed equally by two of them is put
in both (`with_most_users`), since each rule would be incomplete without it.
"""
import collections
import contextlib
import functools
import hashlib
import heapq
import itertools
import math
from fractions import Fraction

RUNS = 32
START_ROUNDS = 2
SUBJECT_FLOOR = 4
PARTS_FLOOR = 3
FAMILY_MOVES = 3
#: Share of the rules that are plain one-use helpers (`within_their_user`, equal ones counted each) from which they are
#: read inside their rules. In 27 hand-written games it is 0.053 at most, in most of them 0.
PULLED_OUT = 0.06
LARGE = 30
#: The pieces of a divided group are joined again only below this size (`gather`). Until 2026-12-28 this was LARGE, so that a piece
#: of 29 could hold two rules and shut out what belongs to one of them.
JOINED = 25
#: Forms whose parts have no order.
UNORDERED = ('and', 'or', 'distinct')

_STATE = {'on': False}


def active():
    return _STATE['on']


@contextlib.contextmanager
def scope():
    old = _STATE['on']
    _STATE['on'] = True
    try:
        yield
    finally:
        _STATE['on'] = old


def _sha(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def _content_graph(nodes):
    """({node: its starting label}, {node: [(kind of link, node)]}) of piece 1."""
    from lgref.identify import v2
    from lgref.identify.graph import ClauseGraph
    cg = ClauseGraph(list(nodes))
    by_id = {n.node_id: n.index for n in nodes}
    nbr, label = {}, {}

    def add(a, b, e):
        nbr.setdefault(a, []).append((e, b))
        nbr.setdefault(b, []).append((e, a))
    for n in nodes:
        nbr.setdefault(('s', n.index), [])
        label[('s', n.index)] = v2.structural_signature(n)
    for kind in sorted(cg.edges):
        for a, b in cg.edges[kind]:
            add(('s', by_id[a]), ('s', by_id[b]), kind)
    count = [0]

    def leaf(t, slot, si):
        count[0] += 1
        o = ('o', count[0])
        label[o] = 'occ'
        add(o, ('s', si), 'in')
        label.setdefault(('slot', slot), 'slot')
        add(o, ('slot', slot), 'at')
        key = ('v', si, t) if _var(t) else ('a', t)
        label.setdefault(key, 'var' if _var(t) else 'atom')
        add(o, key, 'is')

    def walk(t, slot, si):
        if isinstance(t, str):
            leaf(t, slot, si)
            return
        if not t:
            return
        f = t[0] if isinstance(t[0], str) else '?'
        if isinstance(t[0], str):
            leaf(t[0], slot + ((f, 0),), si)
        for i, c in enumerate(t[1:], 1):
            step = (f, 'b') if (f == '<=' and i > 1) or f in UNORDERED else (f, i)
            walk(c, slot + (step,), si)
    for n in nodes:
        walk(n.raw, (), n.index)
    return label, nbr


def _refine(color, nbr):
    """`color` ({node: number}) refined by the colors of the linked nodes until no class splits."""
    classes = len(set(color.values()))
    while True:
        key = {k: (c, tuple(sorted((e, color[o]) for e, o in nbr.get(k, ())))) for k, c in color.items()}
        rank = {x: i for i, x in enumerate(sorted(set(key.values())))}
        color = {k: rank[x] for k, x in key.items()}
        if len(rank) == classes:
            return color
        classes = len(rank)


def _stable(nodes):
    """({node: number}, links): the content labels refined until stable. Numbers follow content only."""
    label, nbr = _content_graph(nodes)
    rank = {x: i for i, x in enumerate(sorted(set(label.values())))}
    return _refine({k: rank[x] for k, x in label.items()}, nbr), nbr


def slot_labels(nodes, rounds=None):
    """{statement index: content label} (see the module doc, piece 1), refined until stable, or for
    `rounds` rounds. Keyed by index, so it can be computed before ids are assigned."""
    if rounds is None:
        color, _nbr = _stable(nodes)
        return {n.index: '%08d' % color[('s', n.index)] for n in nodes}
    label, nbr = _content_graph(nodes)
    for _ in range(rounds):
        label = {k: _sha(label[k] + '|' + '|'.join(sorted(e + ':' + label[o] for e, o in nbr.get(k, ()))))
                 for k in label}
    return {n.index: label[('s', n.index)] for n in nodes}


def rank_ids(nodes):
    """{statement index: content id} (piece 2)."""
    lab = slot_labels(nodes)
    width = len(str(max(len(nodes) - 1, 0)))
    ordered = sorted(nodes, key=lambda n: lab[n.index])     # stable: equal labels keep file order
    return {n.index: 'n%0*d#%d' % (width, rank, n.index) for rank, n in enumerate(ordered)}


def start_order(nodes, seed):
    """The run's start order (piece 3)."""
    lab = slot_labels(nodes, rounds=START_ROUNDS)
    return sorted(nodes, key=lambda n: (_sha('%d|%s' % (seed, lab[n.index])), n.node_id))


def pair_classes(nodes):
    """{frozenset({a, b}): class}: two pairs of statements share a class only if the content labels cannot
    tell them apart as PAIRS. Labels of single statements are not enough: with `index(1)`, `index(2)` and a
    renamed copy `index2(1)`, `index2(2)`, the statements `index(1)` and `index2(1)` look alike, but
    `index(1)` with `index(2)` is a pair inside one relation and `index(1)` with `index2(2)` is not.
    So one statement is singled out, the labels are refined again, and the other's new label is read.
    `trace` records every refinement step, so numbers from two refinements compare only if they mean the same."""
    color, nbr = _stable(nodes)
    size = collections.Counter(color[('s', n.index)] for n in nodes)
    seen, view = {}, {}
    for n in nodes:
        a = ('s', n.index)
        if size[color[a]] == 1:             # already singled out: nothing would change
            view[n.node_id] = ((color[a],), color)
            continue
        steps, now = [color[a]], {k: 2 * c + (k == a) for k, c in color.items()}
        count = len(set(now.values()))
        while True:
            key = {k: (c, tuple(sorted((e, now[o]) for e, o in nbr.get(k, ())))) for k, c in now.items()}
            known = sorted(set(key.values()))
            rank = {x: i for i, x in enumerate(known)}
            steps.append(_sha(repr(known)))
            now = {k: rank[x] for k, x in key.items()}
            if len(rank) == count:
                break
            count = len(rank)
        view[n.node_id] = (tuple(steps), now)
    out = {}
    for x, y in itertools.combinations(sorted(nodes, key=lambda n: n.node_id), 2):
        key = tuple(sorted((view[a.node_id][0], view[a.node_id][1][('s', b.index)]) for a, b in ((x, y), (y, x))))
        out[frozenset((x.node_id, y.node_id))] = seen.setdefault(key, len(seen))
    return out


#: Two groups of statements become one while the consensus runs put a statement of the one with a statement of the other in
#: this share of the runs or more, on average over all such pairs (`agreeing`).
AGREE = 0.85


def agreeing(ids, together, runs, share):
    """The statements in groups of average agreement (2026-12-28): from single statements on, the two groups whose pairs
    are together in the largest mean share of the runs are joined, as long as that is `share` or more.

    Until now two statements were in one group if a chain of pairs led from one to the other, each together in 95 % of
    the runs. Two runs of 32 that saw it differently then cut a group in two, and one pair could join two large ones, so
    that a rule written in another way moved groups all over a large game. A mean over all pairs changes little. All
    joins that are equally good happen at once, so no order decides."""
    linked, size, members = collections.defaultdict(dict), {}, {}
    number = {s: k for k, s in enumerate(ids)}
    for s, k in number.items():
        size[k], members[k] = 1, [s]
    for pair, count in together.items():
        a, b = (number[s] for s in pair)
        linked[a][b] = linked[b][a] = count / float(runs)       # the sum of the shares over the pairs

    def mean(a, b):
        return round(linked[a][b] / (size[a] * size[b]), 9)
    heap = [(-mean(a, b), a, b) for a in linked for b in linked[a] if a < b and mean(a, b) >= share]
    heapq.heapify(heap)
    fresh = len(size)
    while heap:
        best, joins = heap[0][0], []
        while heap and heap[0][0] == best:
            _best, a, b = heapq.heappop(heap)
            if a in size and b in size:
                joins.append((a, b))
        into = {}
        for a, b in joins:
            one = into.get(a, {a}) | into.get(b, {b})
            into.update(dict.fromkeys(one, one))
        for one in {min(x): x for x in into.values()}.values():
            size[fresh], members[fresh] = sum(size[k] for k in one), [s for k in sorted(one) for s in members[k]]
            shares = collections.defaultdict(list)
            for k in one:
                for other, value in linked.pop(k).items():
                    if other not in one:
                        shares[other].append(value)
                        del linked[other][k]
                del size[k], members[k]
            for other, values in shares.items():
                linked[fresh][other] = linked[other][fresh] = math.fsum(values)
            for other in linked[fresh]:
                if mean(other, fresh) >= share:
                    heapq.heappush(heap, (-mean(other, fresh), other, fresh))
            fresh += 1
    return list(members.values())


def symmetrize(together, nodes):
    """Co-assignment counts averaged over the pairs that are alike (piece 4, `pair_classes`)."""
    lab = slot_labels(nodes)
    if len(set(lab.values())) == len(nodes):
        return together
    of = pair_classes(nodes)
    sums, cnts = collections.Counter(), collections.Counter()
    for pair, c in of.items():
        sums[c] += together.get(pair, 0)
        cnts[c] += 1
    return collections.Counter({pair: sums[c] / float(cnts[c]) for pair, c in of.items() if sums[c]})


def join_mirrors(parts, nodes):
    """The consensus groups, with groups that are mirror images of each other made one (piece 4).

    Two groups are mirror images when their statements have the same content labels, so nothing in the
    description tells one from the other: the rows' rules and the columns' rules of tic-tac-toe, or a
    relation's facts and those of its renamed copy. They are one rule stated twice."""
    lab = slot_labels(nodes)
    of = {n.node_id: lab[n.index] for n in nodes}
    images = collections.OrderedDict()
    for part in parts:
        images.setdefault(tuple(sorted(of[s] for s in part)), []).extend(part)
    return list(images.values())


#: Above so many parts of a term its arguments are paired by a matching algorithm instead of trying all sets of them. Both give
#: the same numbers; this one only decides the time.
PAIRED = 12


@functools.lru_cache(maxsize=None)
def _agreement(a, b):
    """(agreeing leaves, all leaves) of two terms: the same name, or a variable in both. Two terms of one name are compared
    argument by argument; in two of different names the order of the arguments is only a habit of who wrote them, so the
    arguments are paired so that most leaves agree, and among such pairings with the fewest leaves (2026-12-28)."""
    if isinstance(a, tuple) and isinstance(b, tuple) and len(a) == len(b):
        if a[0] == b[0] or len(a) == 2:
            pairs = [_agreement(x, y) for x, y in zip(a, b)]
            return sum(p for p, _ in pairs), sum(q for _, q in pairs)
        if len(a) > PAIRED:
            import networkx as nx
            ways = {(i, len(a) + k): _agreement(x, y) for i, x in enumerate(a[1:]) for k, y in enumerate(b[1:])}
            most, net = 1 + sum(q for _p, q in ways.values()), nx.Graph()
            net.add_weighted_edges_from((i, k, p * most - q) for (i, k), (p, q) in ways.items())
            pairs = [ways[min(e), max(e)] for e in nx.max_weight_matching(net, maxcardinality=True)]
            return sum(p for p, _ in pairs), 1 + sum(q for _, q in pairs)
        best = {0: (0, 0)}                      # {arguments of b already paired: the best (agreeing, -leaves)}
        for x in a[1:]:
            after = {}
            for done, (p, q) in best.items():
                for k, y in enumerate(b[1:]):
                    if not done >> k & 1:
                        more = _agreement(x, y)
                        got = p + more[0], q - more[1]
                        after[done | 1 << k] = max(got, after.get(done | 1 << k, got))
            best = after
        ((p, q),) = best.values()
        return p, 1 - q
    if isinstance(a, str) and isinstance(b, str):
        return int(a == b or (_var(a) and _var(b))), 1
    return 0, 1


def closest_heads(fragment, tied, groups, nodes):
    """The groups of `tied` (indices into `groups`) whose statements conclude something of the most
    similar form to `fragment`: the mean, over the group's statements, of the share of head leaves
    that agree. Exact fractions, so no rounding makes or breaks a tie; an exact tie stays a tie.
    For example, "an unchanged cell keeps its content" joins the rules that put a piece on a cell,
    not the rules that empty one."""
    by_id = {n.node_id: n for n in nodes}

    def head(node_id):
        raw = by_id[node_id].raw
        return raw[1] if isinstance(raw, tuple) and raw[0] == '<=' else raw
    mine = head(fragment)
    score = {j: sum(Fraction(*_agreement(mine, head(o))) for o in groups[j]) / len(groups[j]) for j in tied}
    best = max(score.values())
    return [j for j in tied if score[j] == best]


def _rename(term, names):
    if isinstance(term, str):
        return names.get(term, term)
    return tuple(_rename(t, names) for t in term)


def without_wrappers(forms):
    """`forms` without names that only wrap a value (review 48): `control(is(ann))` is `control(ann)` if every term in that place, in the whole game, is an
    `is(...)`; and a player's `p(ann)` is a name of its own, `role(p(ann))`, if no `p(...)` has a variable. Nothing in the game can then ask about the wrapper, so
    it is the same game. Other terms without a variable stay: `rook(white)` beside `rook(black)` is one rule written for two players (review 49). The second goes first: `control(p(1))` read as `control(1)` would else be another name than the player `p(1)`, where a square is 1 too (review 50). The same `forms` if there is none."""
    def whole(term, kinds):
        """The variables that stand for a whole fact or a whole move in `term`."""
        if isinstance(term, str):
            return set()
        return {term[-1]} if term[0] in kinds and _var(term[-1]) else set().union(*(whole(x, kinds) for x in term[1:]))
    one_kind = any(whole(f, ('true', 'next')) & whole(f, ('does', 'legal')) for f in forms)      # `next(M) :- does(P, M)`: a move becomes a fact (review 49)
    while True:
        places, sizes, asked, parents = (collections.defaultdict(set) for _k in range(4))
        heads, goals = set(), []                            # (kind, term): a fact, a move or a relation; kinds may share a name

        def told(term, kind, parent):
            """`kind`: of a fact, a move or a relation; None for an argument, of `parent`."""
            if isinstance(term, str):
                parents[term].add(parent)
                return
            if kind:
                heads.add(term[0])
                goals.append((kind, term))
            else:
                asked[term[0]].add(bool(_variables(term, set())))
                goals.append((None, term))
            for x in term[1:]:
                told(x, None, None if kind else term[0])

        def read(goal):
            if isinstance(goal, str) or goal[0] == 'terminal':
                return
            if goal[0] in ('<=', 'not', 'or', 'and'):
                for g in goal[1:]:
                    read(g)
            elif goal[0] in ('true', 'next', 'init'):
                told(goal[1], 'fact', None)
            elif goal[0] in ('does', 'legal', 'sees'):
                told(goal[1], None, None)
                told(goal[2], 'move' if goal[0] != 'sees' else 'seen', None)
            elif goal[0] in ('role', 'goal', 'distinct'):
                for x in goal[1:]:
                    told(x, None, None)
            else:
                told(goal, 'relation', None)
        for f in forms:
            read(f)

        def kind_of(name, kind):
            return None if one_kind or name in asked else kind          # `holds(now, cell(1, 2))`: a fact that is an argument too is one thing everywhere
        for kind, term in goals:
            at = kind_of(term[0], kind), term[0]
            sizes[at].add(len(term))
            for k, x in enumerate(term[1:], 1):
                places[(str(at[0]), at[1], len(term), k)].add((x[0], len(x)) if isinstance(x, tuple) and len(x) > 1 else None)
        # not if it would then look like another fact of that name, nor a name that a rule defines: `knows(is_secret(1))`
        strip = {at: wrap for at, of in places.items() if len(of) == 1 and (wrap := next(iter(of))) and wrap[0] not in heads
                 and at[2] + wrap[1] - 2 not in sizes[None if at[0] == 'None' else at[0], at[1]] - {at[2]}}
        players = {f[1][0] for f in forms if f[0] == 'role' and not isinstance(f[1], str)}
        atoms = {name for name in players if asked[name] == {False} and name not in heads}
        if not strip and not atoms:
            return forms
        where = None if atoms else min(strip)               # one place at a time: a wrapper may be inside another

        def argument(term):
            if isinstance(term, tuple) and term[0] in atoms:
                atom = repr(term).replace(' ', '').replace("'", '')
                while atom in parents:
                    atom += '_'
                return atom
            return plain(term, None)

        def plain(term, kind):
            if isinstance(term, str):
                return term
            term = (term[0], *map(argument, term[1:]))
            if where and (str(kind_of(term[0], kind)), term[0], len(term)) == where[:3]:
                k = where[3]
                term = term[:k] + term[k][1:] + term[k + 1:]
            return term

        def written(goal):
            if isinstance(goal, str) or goal[0] == 'terminal':
                return goal
            if goal[0] in ('<=', 'not', 'or', 'and'):
                return (goal[0], *map(written, goal[1:]))
            if goal[0] in ('true', 'next', 'init'):
                return goal[0], plain(goal[1], 'fact')
            if goal[0] in ('does', 'legal', 'sees'):
                return goal[0], argument(goal[1]), plain(goal[2], 'move' if goal[0] != 'sees' else 'seen')
            return (goal[0], *map(argument, goal[1:])) if goal[0] in ('role', 'goal', 'distinct') else plain(goal, 'relation')
        forms = [written(f) for f in forms]


def _var(term):
    """Whether a term is a variable. A term with arguments, `pos(1, 1)`, is none (review 47: a fact with such a term stopped the method)."""
    return isinstance(term, str) and term.startswith('?')


def _variables(term, out):
    if isinstance(term, str):
        if _var(term):
            out.add(term)
    else:
        for t in term:
            _variables(t, out)
    return out


def _settle(color, nbr, names, swappable, leaf):
    """`leaf(color)` once every node of `names` has its own color: the smallest (first item) over every
    choice that matters. A class of nodes that look alike is split by singling one out and refining.
    - If each of them can be swapped with the first (`swappable`), alone or together with the names that singling it
      out tells apart too (a player and the player's side), they are fully interchangeable: they are told apart all at
      once, in any order.
    - One that can be swapped with the first in this way, that stands in the same ring, or that leads to the same form, is its mirror image: one of
      them is enough. Of the others only those that leave the smallest set of colors are followed, whatever the names.
    - These are followed to the end. That is needed only for nodes that refinement cannot tell
      apart although they are not interchangeable, which takes a very regular structure."""
    def tied(color):
        classes = {}
        for k in names:
            classes.setdefault(color[k], []).append(k)
        open_ = [(len(v), c) for c, v in classes.items() if len(v) > 1]
        return classes[min(open_)[1]] if open_ else []

    def split(color, first):
        """`color` with the nodes of `first` told apart from the rest of their class, in that order."""
        at = {k: i for i, k in enumerate(first)}
        n = len(first) + 1
        return _refine({x: c * n + at.get(x, n - 1) for x, c in color.items()}, nbr)

    def alone(color, k):
        """The names that singling out `k` tells apart from all others, in the order of their new colors."""
        new = split(color, [k])
        size, was = collections.Counter(new[x] for x in names), collections.Counter(color[x] for x in names)
        return sorted((x for x in names if size[new[x]] == 1 and was[color[x]] > 1), key=new.__getitem__)

    def exchange(a, b):
        """Whether exchanging these two lists of names, one by one, changes nothing."""
        swap = dict(zip(a, b))
        swap.update(zip(b, a))
        return len(a) == len(b) and all(swap[swap[x]] == x for x in swap) and all(
            swap[x] == y for x, y in zip(a, b)) and swappable({x: y for x, y in swap.items() if x != y})

    def turned(a, b):
        """Whether putting the names of the first list, one by one, in the places of the second, which has the same names, changes
        nothing: a ring looks alike from each of its members (2026-12-30: 20 facts in five rings took 52 seconds)."""
        return set(a) == set(b) and swappable({x: y for x, y in zip(a, b) if x != y})

    def step(color):
        """(the class to split, or none; `color` after telling it apart if it is interchangeable)."""
        while True:
            group = tied(color)
            if not group:
                return group, color
            if not all(swappable({group[0]: k, k: group[0]}) for k in group[1:]):
                mine = alone(color, group[0])           # each with the names that come along with it
                for k in group[1:]:
                    its = alone(color, k)
                    if set(its) & set(mine) or not exchange(mine, its):
                        return group, color
            color = split(color, group)

    def one_way(color):
        """`leaf` after one way through the remaining choices. Two ways that end in the same form are mirror images, however the
        choices were made, so nothing need be proved on the way: it only takes interchangeable names all at once."""
        while True:
            group = tied(color)
            if not group:
                return leaf(color)
            color = split(color, group if all(swappable({group[0]: k, k: group[0]}) for k in group[1:]) else group[:1])

    def alike(a, b):
        return exchange(a, b) or turned(a, b)

    def best(color):
        group, color = step(color)
        if not group:
            return leaf(color)
        kept = []                                       # one of each kind: rings of three and of four are two kinds
        for k in group:
            its = alone(color, k)
            if not any(alike(mine, its) for _k, mine in kept):
                kept.append((k, its))
        ways = [split(color, [k]) for k, _its in kept]
        looks = [sorted(collections.Counter(w.values()).items()) for w in ways]     # the same whatever the names
        ways = [w for w, look in zip(ways, looks) if look == min(looks)]
        result, text = best(ways[0]), len(ways) > 1 and one_way(ways[0])[0]
        for other in ways[1:]:
            if one_way(other)[0] != text:
                result = min(result, best(other), key=lambda r: r[0])
        return result
    return best(color)


def _plain(term):
    """`term` with unordered parts sorted as spelled: equal spellings of one term become one."""
    if isinstance(term, str):
        return term
    parts = tuple(_plain(t) for t in term)
    return parts[:1] + tuple(sorted(parts[1:], key=repr)) if parts and parts[0] in UNORDERED else parts


def canonical_body(head, body):
    """(head, body literals) in an exact normal form: equal for two rules if and only if one is the
    other with its conditions reordered (also the parts of `and`, `or` and `distinct`) and its
    variables renamed. The variables are told apart by where they occur (`_refine`, `_settle`)."""
    variables = _variables((head,) + tuple(body), set())

    def text(names):
        return _plain(_rename(head, names)), tuple(sorted((_plain(_rename(g, names)) for g in body), key=repr))
    start, nbr, count = {}, {}, [0]

    def link(a, b, e):
        nbr.setdefault(a, []).append((e, b))
        nbr.setdefault(b, []).append(('^' + e, a))

    def build(t):
        if isinstance(t, str) and _var(t):
            start[('v', t)] = 'variable'
            return ('v', t)
        count[0] += 1
        me = ('t', count[0])
        start[me] = 'name ' + t if isinstance(t, str) else 'term'
        nbr.setdefault(me, [])
        if not isinstance(t, str):
            for i, c in enumerate(t):
                link(me, build(c), 'part' if i and t[0] in UNORDERED else str(i))
        return me
    root = ('t', 0)
    start[root] = 'rule'
    link(root, build(head), 'head')
    for g in body:
        link(root, build(g), 'body')
    rank = {x: i for i, x in enumerate(sorted(set(start.values())))}
    names = [('v', v) for v in sorted(variables)]
    same = text({})

    def leaf(color):
        out = text({k[1]: '?v%03d' % i for i, k in enumerate(sorted(names, key=color.__getitem__))})
        return repr(out), out
    return _settle(_refine({k: rank[x] for k, x in start.items()}, nbr), nbr, names,
                   lambda swap: text({a[1]: b[1] for a, b in swap.items()}) == same, leaf)[1]


def _atoms_in(term, out):
    if isinstance(term, str):
        if not _var(term):
            out.add(term)
    else:
        for t in term:
            _atoms_in(t, out)
    return out


def standard_form(forms):
    """(`forms` in one standard form, order): order[k] is the original position of statement k.

    Statements, conditions, names and variables are put in an order read from the content labels
    alone, so two files that differ only in those become the same input, and no later step can see
    how the file was written. Names whose labels are equal are told apart by `_settle`."""
    from lgref.identify import clauses
    with scope():                 # the labels, too, must read the game order-free
        vocabulary = clauses.Vocabulary.derive(forms)
        nodes = [clauses.ClauseNode(i, form, vocabulary) for i, form in enumerate(forms)]
        color, nbr = _stable(nodes)
    # names that look alike so far are told apart by the places they stand in, first or second, which the form shows too: without
    # it a ring of links looks the same in both directions, and every choice between them doubles the work
    places = {k: tuple(i for _f, i in k[1]) if k[0] == 'slot' else () for k in color}
    rank = {x: i for i, x in enumerate(sorted({(color[k], repr(places[k])) for k in color}))}
    color = _refine({k: rank[color[k], repr(places[k])] for k in color}, nbr)
    atoms = [k for k in color if k[0] == 'a' and k[1][:2] in ('r:', 'f:', 'o:')]
    width = len(str(len(atoms)))

    def written(color):
        """(text, forms, order) once every name has its own number."""
        names = {k[1]: '%s%0*d' % (k[1][:2], width, r)
                 for r, k in enumerate(sorted(atoms, key=color.__getitem__))}

        def rule(form):
            form = _rename(form, names)
            if isinstance(form, tuple) and form and form[0] == '<=':
                head, body = canonical_body(form[1], form[2:])
                return ('<=', head) + body
            return canonical_body(form, ())[0] if _variables(form, set()) else form
        new = [rule(f) for f in forms]
        order = sorted(range(len(forms)), key=lambda i: repr(new[i]))
        return repr([new[i] for i in order]), [new[i] for i in order], order

    where = {}
    for i, form in enumerate(forms):
        for t in _atoms_in(form, set()):
            where.setdefault(t, set()).add(i)

    def swappable(swap):
        """Exchanging these names ({name: name}) everywhere gives the same set of statements."""
        put, touched = {a[1]: b[1] for a, b in swap.items()}, sorted(set().union(*(where[a[1]] for a in swap)))
        return sorted(normal(_rename(forms[i], put)) for i in touched) == sorted(normal(forms[i]) for i in touched)

    memo = {}

    def normal(form):
        if form not in memo:
            memo[form] = _normal_text(form)
        return memo[form]
    _text, new, order = _settle(color, nbr, atoms, swappable, written)
    return new, order


def body_shape(term):
    """A literal's shape with variables blanked (the family body sort key)."""
    if isinstance(term, str):
        return '?' if _var(term) else term
    return '(' + ','.join(body_shape(c) for c in term) + ')'


def shape_key(form):
    """A form's shape with every variable blanked to '?' and every name to '_'."""
    if isinstance(form, str):
        return '?' if _var(form) else '_'
    return '(' + ','.join(shape_key(c) for c in form) + ')'


_KEY_REL = frozenset({'true', 'next', 'init', 'does', 'legal', 'goal', 'terminal', 'role', 'distinct',
                      'not', 'or', 'and', 'sees', 'base', 'input', '<='})


def _conditions(body, word='and'):
    """The parts of a list joined by `word` (a rule's conditions by `and`), with the same word inside it taken apart."""
    for t in body:
        if isinstance(t, tuple) and (t[0] == word or t[0] in ('and', 'or') and len(t) == 2):
            yield from _conditions(t[1:], word)
        else:
            yield t


def category_names(forms):
    """`forms` with every name put in its GDL category: relation constants get 'r:', function
    constants 'f:', object constants 'o:' (numbers and the GDL keywords stay as they are). GDL keeps
    the three categories apart, so this is the same game. It stops any step from matching names
    across categories: a fluent, an action or a constant that shares a relation's name."""
    def obj(t):
        if _var(t) or t.lstrip('-').isdigit():
            return t
        return 'o:' + t

    def term(t):
        if isinstance(t, str):
            return obj(t)
        return ('f:' + t[0],) + tuple(term(c) for c in t[1:])

    def lit(t):
        if isinstance(t, str):
            # `knows(P, X)`: X is any condition; `p` and `(p)` are the same condition, so both are read as `(p)`
            return t if t in _KEY_REL or _var(t) else ('r:' + t,)
        h = t[0]
        if h in ('and', 'or'):                      # taken apart where nested; with one part, that part
            parts = tuple(lit(c) for c in _conditions(t[1:], h))
            return parts[0] if len(parts) == 1 else (h,) + parts
        if h == 'not':
            return (h,) + tuple(lit(c) for c in t[1:])
        if h == 'knows' and len(t) in (2, 3):       # GDL-III: its last argument is a condition, not a term
            return (h,) + tuple(term(c) for c in t[1:-1]) + (lit(t[-1]),)
        if h in _KEY_REL:
            return (h,) + tuple(term(c) for c in t[1:])
        return ('r:' + h,) + tuple(term(c) for c in t[1:])
    out = []
    for f in forms:
        if isinstance(f, tuple) and f and f[0] == '<=':
            out.append(('<=', lit(f[1])) + tuple(lit(g) for g in _conditions(f[2:])))
        else:
            out.append(lit(f))
    return out


def permissions(forms):
    """Piece 24: (`forms` with the rules that say which moves the pieces allow read as `legal` rules, {position of the
    `legal` rule that hands them on: the positions of the definitions of its other conditions}) (2026-12-27, #663).

    A description may list the possible moves first and then rule some out: `legal(P, M) :- possible(P, M) &
    ~repeats(P, M)`. Each rule of `possible` for one kind of move is then a permission under the other conditions of the
    `legal` rule, and is read so: `legal(P, step(X)) :- ... & ~repeats(P, step(X))`. In a rule that speaks of the move
    M elsewhere, in its head or another condition, `possible(P, M)` only says that M is a move somebody may consider, as
    valid GDL must when the move is not made; that says nothing about the rule, and is not read. Any other use, as in
    `stuck(P) :- role(P) & ~possible(P, step(1))` or `can(P) :- possible(P, step(X))`, asks what is allowed, and is read as `legal`.

    A relation is read so only if one `legal` rule hands its player and its move, two variables, in either order, to it and to
    no other such relation, has another condition too, and every statement of the relation is a rule about one kind of move.
    Without another condition the relation is seen through already (`v23`, rule 1). That `legal` rule itself takes no
    part if a relation it asks is defined: it goes to what rules moves out, the relations under `~`, or if there are none
    to the other relations it asks (`with_handed`); never to the list of the players or to the ending."""
    def name(g):
        return g[0] if isinstance(g, tuple) and g else g

    def heads(q):
        return [i for i, f in enumerate(forms) if name(f[1] if f[0] == '<=' else f) == q]

    def listed(q, at):
        """Whether every statement of `q` is a rule about one kind of move, its argument number `at`."""
        mine = heads(q)
        return bool(mine) and not any(forms[i][0] != '<=' or isinstance(forms[i][1][at], str)
                                      and _var(forms[i][1][at]) for i in mine)

    def turned(term):
        """`term` with the player first in every relation of `back`, which have the move first."""
        if not isinstance(term, tuple):
            return term
        parts = tuple(turned(x) for x in term[1:])
        return (term[0],) + (parts[::-1] if term[0] in back else parts)
    bridges, back, used = {}, set(), collections.Counter(
        x for f in forms if f[0] == '<=' and name(f[1]) == 'legal' for g in f[2:] for x in _atoms_in((g,), set()))
    for i, f in enumerate(forms):
        if f[0] != '<=' or name(f[1]) != 'legal' or len(f) < 4:
            continue
        who, move = f[1][1:]
        if not all(isinstance(x, str) and _var(x) for x in (who, move)) or who == move:
            continue
        to = {(g[0], g[1] == move) for g in f[2:] if g[1:] in ((who, move), (move, who)) and g[0].startswith('r:')
              and used[g[0]] == 1 and listed(g[0], g.index(move, 1))}
        if len(to) == 1:
            ((bridges[i], move_first),) = to
            if move_first:
                back.add(bridges[i])
    forms = [turned(f) for f in forms] if back else forms
    lists, home = set(bridges.values()), {}

    def asks(g):
        """`g` with every listing relation in it called `legal`."""
        if not isinstance(g, tuple):
            return g
        return ('legal' if g[0] in lists else g[0],) + tuple(asks(x) for x in g[1:])

    def holds(term, part):
        return term == part or isinstance(term, tuple) and any(holds(x, part) for x in term[1:])

    def read(head, body):
        """The conditions of a rule, without those that only say that a move it speaks of may be considered."""
        rest = [g for g in body if g[0] not in lists]
        return tuple(asks(g) for g in body if g[0] not in lists
                     or not any(holds(x, g[2]) for x in (head, *rest)))
    out = [('<=', f[1]) + read(f[1], f[2:]) if f[0] == '<=' else f for f in forms]
    for bridge, q in bridges.items():
        who, move = forms[bridge][1][1:]
        more = tuple(g for g in forms[bridge][2:] if g != (q, who, move))
        for i in heads(q):
            head, own = forms[i][1], _variables(forms[i], set())
            stands = {who: head[1], move: head[2]}
            stands.update({x: '?#' + x[1:] for x in _variables(more, set()) - {who, move} if x in own})
            out[i] = ('<=', ('legal',) + head[1:]) + out[i][2:] + tuple(_put(asks(g), stands) for g in more)
        for part in ([g for g in more if g[0] == 'not'], more):
            asked = {x for x in _atoms_in(part, set()) if x.startswith('r:') and x not in lists} - {'r:role'}
            home[bridge] = {i for q in asked for i in heads(q)}
            if home[bridge]:
                break
    return out, {i: ks for i, ks in home.items() if ks}


def copies(defs, forms, apart=None):
    """{helper: the one name for it and its copies}: the coarsest classes in which helpers have the same rules once
    every helper is written as its class, so a copy may call the original, itself, or another copy. The renamed rules
    are compared in their normal form, a repeated one once. `apart` ({helper: label}) keeps helpers whose labels
    differ apart."""
    label, memo = {name: (apart or {}).get(name, '') for name in defs}, {}
    first = {}
    for name in sorted(defs):
        first.setdefault(label[name], name)
    rep = {name: first[label[name]] for name in defs}

    def text(form):
        if form not in memo:
            memo[form] = _normal_text(form)
        return memo[form]
    while True:
        says = {name: (rep[name], tuple(sorted({text(_rename(forms[i], rep)) for i in d})))
                for name, d in defs.items()}
        first = {}
        for name in sorted(defs):
            first.setdefault(says[name], name)
        now = {name: first[says[name]] for name in defs}
        if len(set(now.values())) == len(set(rep.values())):
            return now
        rep = now


def _render(term, names):
    """`term` as text, its variables called by `names` (`?` if not there), parts without an order sorted."""
    if not isinstance(term, tuple):
        return names.get(term, '?') if isinstance(term, str) and _var(term) else str(term)
    parts = [_render(x, names) for x in term]
    return '(' + ' '.join(parts[:1] + sorted(parts[1:]) if parts and term[0] in UNORDERED else parts) + ')'


class ArgumentOrders(object):
    """An order for the arguments of every defined relation (name and number of arguments): relations with the same
    rules, their arguments listed differently, get the same text once each is written in its order (`same`, `compare`).
    No name is read. All relations start alike, their arguments too, and are told apart round by round by what the rules
    say of them; a copy that calls the original where the original calls itself is still alike. Where arguments stay
    alike, the relations that call each other are ordered together: like relations of the same kind that have an order
    already, if there is a way (`_search`), otherwise in any order. The order itself therefore means nothing; only what
    is the same in it does. Three or more relations of one kind that call each other are not compared, since that takes
    too long: copies among them can be missed. So can relations that say the same in rules that are written differently.
    Arguments have no order in the calls of a relation:
    - if exchanging two of them leaves the rules as they are ("next to"), those of the relations it calls in a circle
      included, if every rule's head gives them the same value, or if nothing uses them (`free`);
    - in blocks, if only exchanging several at once does ("next to" for two squares, each a file and a rank), or in any
      other turn of its places that leaves the rules as they are ("the same way", for two steps); see `_in_blocks`."""

    #: At most so many turns of the arguments of one relation are written out; with more, only the blocks count.
    TURNS = 200
    #: At most so many trials of an order (`_search`) for each relation that is ordered; with more, two relations or
    #: arguments count as different.
    TRIALS = 1000

    def __init__(self, forms, named=lambda name: name.startswith('r:')):
        self.rules = collections.defaultdict(list)
        for f in forms:
            head, body = (f[1], f[2:]) if f[0] == '<=' else (f, ())
            if isinstance(head, tuple) and isinstance(head[0], str) and named(head[0]):
                self.rules[head[0], len(head) - 1].append((head[1:], body))
        self.rules = dict(self.rules)
        self.calls = {k: set().union(*(self._called(g) for _a, body in rs for g in body)) if rs else set()
                      for k, rs in self.rules.items()}
        self.kind = dict.fromkeys(self.rules, 'r:')
        self.parts = {k: [list(range(k[1]))] if k[1] else [] for k in self.rules}     # alike arguments, in order
        self.free = {k: set() for k in self.rules}              # the parts whose arguments are interchangeable
        self.blocks = {k: ((), ()) for k in self.rules}         # sets of interchangeable blocks of parts, and turns
        self.unused = self._unused()
        self._memo, self._settled = {}, {}      # _settled: the parts and blocks found in this round
        self._label = {}                        # in a round: relations with one label say the same, others may not
        self._refine()
        while True:
            circles = self._circles({x: {self.kind[c] for k in self.rules if self.kind[k] == x for c in self.calls[k]}
                                     for x in set(self.kind.values())})
            open_ = {self.kind[k] for k in self.rules if self._open(k)}
            kinds = next((c for c in circles if c & open_), None)
            if kinds is None:
                break
            here = {k for k in self.rules if self.kind[k] in kinds}
            order, free, blocks = {}, {}, {}
            for group in self._circles({k: self.calls[k] & here for k in here}):
                self._left = self.TRIALS * len(group)
                self._settle(sorted(group), order, free, blocks)
                self._settled.update({k: ([[order[k][i] for i in s] for s in free[k]], blocks[k]) for k in group})
            for k in order:
                at = order[k]
                self.parts[k] = [[at[i] for i in slot] for slot in free[k]]
                self.free[k] = {frozenset(p) for p in self.parts[k] if len(p) > 1}
                self.blocks[k] = blocks[k]
            self._settled, self._label = {}, {}
            self._refine()

    @staticmethod
    def _circles(calls):
        """The sets of things that call each other ({thing: what it calls}), called ones before their callers."""
        reach = {}                              # with the thing itself, so a caller always reaches more
        for k in calls:
            seen, todo = {k}, [k]
            while todo:
                for c in calls[todo.pop()]:
                    if c not in seen:
                        seen.add(c)
                        todo.append(c)
            reach[k] = seen
        out = {frozenset(c for c in reach[k] if k in reach[c]) for k in calls}
        return sorted(out, key=lambda c: (max(len(reach[k]) for k in c), sorted(c)))

    def _unused(self):
        """The (relation, place) pairs of arguments that decide nothing: every rule's head has a variable there that
        stands nowhere else but in such places."""
        out = {(k, i) for k in self.rules for i in range(k[1])}

        def uses(term, found):
            if isinstance(term, tuple):
                k = (term[0], len(term) - 1) if term else None
                for i, x in enumerate(term[1:]):
                    if (k, i) not in out or isinstance(x, tuple):
                        uses(x, found)
                if term and k not in self.rules:
                    uses(term[0], found)
            elif isinstance(term, str) and _var(term):
                found.add(term)
        while True:
            gone = set()
            for k, rules in self.rules.items():
                for args, body in rules:
                    found = set()
                    for g in body:
                        uses(g, found)
                    gone |= {(k, i) for i, a in enumerate(args) if (k, i) in out and not (
                        isinstance(a, str) and _var(a) and a not in found and a not in _variables(
                            args[:i] + args[i + 1:], set()))}
            if not gone:
                return out
            out -= gone

    def _open(self, k):
        return any(len(p) > 1 and frozenset(p) not in self.free[k] for p in self.parts[k])

    def _called(self, term):
        if not isinstance(term, tuple) or not term:
            return set()
        out = set().union(*map(self._called, term[1:])) if len(term) > 1 else set()
        return out | {(term[0], len(term) - 1)} if (term[0], len(term) - 1) in self.rules else out

    def _told(self, term, view=()):
        """`term` with each relation called by its kind, its alike arguments without an order. `view` gives the parts
        for some relations."""
        if not isinstance(term, tuple) or not term:
            return term
        k = (term[0], len(term) - 1)
        if k not in self.kind:
            return tuple(self._told(x, view) for x in term)
        args = [self._told(x, view) for x in term[1:]]
        parts, blocks = (view[k], ((), ())) if k in view else self._settled.get(k) or (self.parts[k], self.blocks[k])
        return (self._label.get(k, self.kind[k]),) + tuple(self._in_blocks(
            blocks, [('and',) + tuple(args[i] for i in p) for p in parts]))

    @staticmethod
    def _in_blocks(blocks, said):
        """`said` (one term for each part of a relation's arguments) without the order that does not matter. `blocks` is
        (sets of interchangeable blocks: each set becomes one unordered term, turns: all orders of the parts that say
        the same, written as one unordered term)."""
        said, (sets, turns) = list(said), blocks
        if turns:
            return [('and',) + tuple(('block',) + tuple(said[p] for p in turn) for turn in turns)]
        for blocks in sets:
            whole = ('and',) + tuple(('block',) + tuple(said[p] for p in block) for block in blocks)
            for block in blocks:
                for p in block:
                    said[p] = None
            said[blocks[0][0]] = whole
        return [x for x in said if x is not None]

    def _split(self, k):
        """The parts of `k` with those arguments told apart of which the rules say something else."""
        slots = self.parts[k]
        if all(len(s) == 1 for s in slots):
            return slots
        rules = [(args, [self._told(g) for g in body]) for args, body in self.rules[k]]
        while True:
            seen = {x: [] for slot in slots for x in slot}
            for args, told in rules:
                called = {}
                for n, slot in enumerate(slots):
                    for x in slot:
                        if isinstance(args[x], str) and _var(args[x]):
                            called.setdefault(args[x], '#%d' % n)
                for slot in slots:
                    for x in slot:
                        arg = args[x]
                        if isinstance(arg, str) and _var(arg):
                            names = dict(called, **{arg: '@'})
                            twice = sorted(m for m, other in enumerate(slots) for y in other
                                           if y != x and args[y] == arg)
                            places = sorted(s for s in (_render(g, names) for g in told) if '@' in s)
                            seen[x].append(repr((twice, places)))
                        else:
                            seen[x].append(repr(('term', _render(arg, called))))
            finer = []
            for slot in slots:
                by = collections.defaultdict(list)
                for x in slot:
                    by[repr(sorted(seen[x])) if len(slot) > 1 else ''].append(x)
                finer += [by[key] for key in sorted(by)]
            if len(finer) == len(slots):
                return slots
            slots = finer

    def _text(self, k, view=()):
        """The rules of `k` as text, its arguments and those of the relations in `view` in the parts given there."""
        parts = view[k] if k in view else self._settled.get(k, (self.parts[k],))[0]
        return sorted({_normal_text(('<=', ('r:',) + tuple(('and',) + tuple(args[i] for i in part) for part in parts))
                                    + tuple(self._told(g, view) for g in body)) for args, body in self.rules[k]})

    def _refine(self):
        """Tell relations and arguments apart by their rules until nothing more differs."""
        while True:
            size = len(set(self.kind.values())), sum(map(len, self.parts.values()))
            kind, parts = {}, {}
            for k in self.rules:
                key = (self.kind[k], repr((self.parts[k], self.blocks[k])), tuple(sorted(
                    (c, self.kind[c], repr((self.parts[c], self.blocks[c]))) for c in self.calls[k])))
                if self._memo.get(k, (None,))[0] != key:
                    said = repr((self.kind[k], [len(s) for s in self.parts[k]], self.blocks[k], self._text(k)))
                    self._memo[k] = key, 'r:' + hashlib.sha256(said.encode()).hexdigest(), self._split(k)
                _key, kind[k], parts[k] = self._memo[k]
            split = collections.defaultdict(set)
            for k in self.rules:
                split[self.kind[k]].add(kind[k])
            for k in self.rules:                # relations that are still alike keep their name: no new round for it
                if len(split[self.kind[k]]) == 1:
                    kind[k] = self.kind[k]
            now = len(set(kind.values())), sum(map(len, parts.values()))
            for k in self.rules:
                if len(parts[k]) != len(self.parts[k]):         # what was found for the old parts says nothing here
                    self.blocks[k] = (), ()
            self.parts = parts
            if now == size:
                return
            self.kind = kind

    def _partly(self, k, order, n):
        """The parts of `k` with the first `n` places of `order` fixed; what is left of a part has no order yet."""
        out, begin = [], 0
        for part in self.parts[k]:
            end = begin + len(part)
            out += [[order[i]] for i in range(begin, min(end, max(begin, n)))]
            out += [order[max(begin, n):end]] if max(begin, n) < end else []
            begin = end
        return out

    def _search(self, orders, steps, right):
        """`orders` ({relation: its arguments in order}), changed in as late places as it takes for `right(orders, i)`
        to hold after every step i, or None. A step is a set of (relation, place) that are fixed at once; an argument
        stays in its part."""
        slot_of = {}
        for k in orders:
            begin = 0
            for part in self.parts[k]:
                slot_of.update({(k, i): begin + len(part) for i in range(begin, begin + len(part))})
                begin += len(part)

        def go(orders, i):
            if i == len(steps):
                return orders
            ways = [orders]
            for k, n, fixed in steps[i]:
                more = []
                for way in ways:
                    for j in range(n, n + 1 if fixed else slot_of[k, n]):
                        order = list(way[k])
                        order[n], order[j] = order[j], order[n]
                        more.append({**way, k: order})
                ways = more
            for way in ways:
                self._left -= 1
                if self._left < 0:
                    return None
                if right(way, i):
                    found = go(way, i + 1)
                    if found:
                        return found
            return None
        return go(orders, 0)

    def _settle(self, group, order, free, blocks):
        """Give the relations of `group`, which call each other, an order, and say which arguments are `free` (sets of
        places, all places in order) and which places of that list come in `blocks`."""
        members = collections.defaultdict(list)
        for k in group:
            members[self.kind[k]].append(k)
        kinds, start = sorted(members), {k: [i for part in self.parts[k] for i in part] for k in group}
        known = collections.defaultdict(dict)                   # kind -> {label: a relation that has it}
        for m in sorted(order):
            known[self.kind[m]].setdefault(self._label[m], m)
        steps = [[(k, n, False) for k in members[x]] for x in kinds for n in range(len(start[members[x][0]]))]
        level = [(x, n + 1) for x in kinds for n in range(len(start[members[x][0]]))]
        upto = [{x: max([n for y, n in level[:i + 1] if y == x] or [0]) for x in kinds} for i in range(len(level))]

        def like(ref):
            """Orders under which each relation says what `ref` gives for it says: one that has its order, or one of
            this group; or None. Meanwhile it has the label of that one."""
            self._label.update({k: self._label.get(ref[k], 'new ' + repr(ref[k])) for k in group})
            labels = {self._label[k] for k in group}
            fixed = {m: at for m, at in order.items() if self._label[m] in labels}      # these get fixed alongside

            def right(orders, i):
                view = {}
                pairs = [(k, ref[k]) for k in group if ref[k] != k and (
                    self.kind[k] == level[i][0] or level[i][0] in {self.kind[c] for c in self.calls[k]})]
                for k in {m for pair in pairs for one in pair for m in self.calls[one] | {one}}:
                    if k in orders or k in fixed:
                        view[k] = self._partly(k, orders[k] if k in orders else fixed[k], upto[i][self.kind[k]])
                return all(self._text(a, view) == self._text(b, view) for a, b in pairs)
            found = self._search(start, steps, right)
            if not found:
                for k in group:
                    del self._label[k]
            return found
        if all(len(m) <= 2 for m in members.values()):          # an original and its copy may call each other
            for refs in itertools.product(*([m for _label, m in sorted(known[self.kind[k]].items())] for k in group)):
                found = like(dict(zip(group, refs)))
                if found:
                    for k, one in zip(group, refs):
                        order[k], free[k], blocks[k] = found[k], free[one], blocks[one]
                    return
        found = None
        if any(len(m) == 2 for m in members.values()) and all(len(m) <= 2 for m in members.values()):
            found = like({k: members[self.kind[k]][0] for k in group})
        if not found:
            self._label.update({k: 'new ' + repr(k) for k in group})
        order.update(found or start)
        free.update(self._exchangeable({k: order[k] for k in group}, blocks))

    def _exchangeable(self, orders, blocks):
        """The places of each relation of `orders` in sets that are interchangeable; `blocks` gets the sets of blocks of
        these that are. `orders` are those of relations that call each other."""
        callers = {m: {c for c in orders if m in self.calls[c]} for m in orders}
        one = {k: {i: i for i in range(len(at))} for k, at in orders.items()}       # place -> the set that it is in
        moves, tried = {k: {} for k in orders}, {k: set() for k in orders}

        def note(k, x, y, move):
            if move == {x: y, y: x}:
                one[k] = {i: one[k][x] if o == one[k][y] else o for i, o in one[k].items()}
            elif move:
                moves[k][x, y] = move
            return move == {x: y, y: x}

        def exchange(k, x, y, alone):
            """The orders with the arguments at places `x` and `y` of `k` exchanged, or None. Every relation whose
            arguments are exchanged must keep its rules as they are, calls of all these relations included; each then
            holds for the same things as before, whatever the rules of the others say. `alone`: only `k` changes."""
            begin, rest, todo = {**orders, k: list(orders[k])}, [], [k]
            begin[k][x], begin[k][y] = orders[k][y], orders[k][x]
            while todo:                         # called ones after a caller: its rules say how they have to change
                m = todo.pop(0)
                rest.append(m)
                todo += [c for c in sorted(self.calls[m] & set(orders)) if c not in rest + todo and not alone]
            steps = [[(m, n, m == k and n == x)] for m in rest for n in range(m[1])]
            upto, now = [], {m: m[1] if alone and m != k else 0 for m in orders}
            for (m, n, _fixed), in steps:
                now = {**now, m: n + 1}
                upto.append(now)

            def right(new, i):
                changed = [m for m in callers[steps[i][0][0]] | {steps[i][0][0]}
                           if new[m][:upto[i][m]] != orders[m][:upto[i][m]]]
                seen = {c for m in changed for c in self.calls[m] | {m}} & set(orders)
                was, now = ({m: self._partly(m, o[m], upto[i][m]) for m in seen} for o in (orders, new))
                return all(self._text(m, was) == self._text(m, now) for m in changed)
            return self._search(begin, steps, right)
        free = {}
        for k in sorted(orders):
            at, begin = orders[k], 0
            for part in self.parts[k]:
                for x, y in itertools.combinations(range(begin, begin + len(part)), 2):
                    if one[k][x] == one[k][y]:
                        continue
                    if {(k, at[x]), (k, at[y])} <= self.unused or all(
                            args[at[x]] == args[at[y]] for args, _body in self.rules[k]):
                        note(k, x, y, {x: y, y: x})
                        continue
                    alone = exchange(k, x, y, True) if len(orders) > 1 else None
                    if alone and note(k, x, y, {i: at.index(a) for i, a in enumerate(alone[k]) if a != at[i]}) or \
                            (x, y) in tried[k]:
                        continue
                    for m, new in (exchange(k, x, y, False) or {}).items():
                        move = {i: orders[m].index(a) for i, a in enumerate(new) if a != orders[m][i]}
                        tried[m] |= {(i, i2) for i, i2 in move.items() if i < i2}       # one search does for the circle
                        if move:
                            note(m, *((x, y) if m == k else (min(move), move[min(move)])), move=move)
                begin += len(part)
        for k in orders:
            free[k], blocks[k] = self._blocks_of(k, one[k], moves[k])
        return free

    def _blocks_of(self, k, one, moves):
        """(The places of `k` in the sets that `one` gives, (sets of blocks of these sets that `moves` exchange,
        turns)). The turns are given only if the blocks do not say all of what `moves` allow."""
        sets, begin = [], 0
        for part in self.parts[k]:
            slot = range(begin, begin + len(part))
            sets += [[i for i in slot if one[i] == o] for o in sorted({one[i] for i in slot})]
            begin += len(part)
        index, turns = {i: n for n, s in enumerate(sets) for i in s}, set()
        for move in moves.values():
            to = [{index[move.get(i, i)] for i in s} for s in sets]
            if sorted(map(sorted, to)) == [[n] for n in range(len(sets))]:
                turns.add(tuple(min(t) for t in to))
        same = tuple(range(len(sets)))
        turns.discard(same)
        exchanges = collections.defaultdict(list)               # first set that moves -> the exchanges that begin there
        for turn in sorted(turns):
            if all(turn[turn[n]] == n for n in same):
                exchanges[next(n for n in same if turn[n] != n)].append({n: turn[n] for n in same if turn[n] != n})
        blocks = []
        for _n, maps in sorted(exchanges.items()):
            own = [p for p in sorted(maps[0]) if p < maps[0][p]] if len(maps) == 1 else sorted(
                set(maps[0]).intersection(*maps[1:]))
            new = [tuple(own)] + [tuple(m[p] for p in own) for m in maps if set(m) == set(own) | {m[p] for p in own}]
            places = [p for b in new for p in b]
            if own and len(new) == len(maps) + 1 and len(places) == len(set(places)) and not set(places) & {
                    p for old in blocks for b in old for p in b}:
                blocks.append(new)
        every, todo = {same}, [same]                            # all turns that follow from those found
        while todo and len(every) <= self.TURNS:
            turn = todo.pop()
            for other in turns:
                new = tuple(turn[p] for p in other)
                if new not in every:
                    every.add(new)
                    todo.append(new)
        said = 1
        for new in blocks:
            said *= math.factorial(len(new))
        return sets, (blocks, () if len(every) in (1, said) or len(every) > self.TURNS else tuple(sorted(every)))

    def order(self, k):
        """The positions of the arguments of `k`, in the order found."""
        return [i for part in self.parts[k] for i in part]

    def same(self, a, b):
        """Whether relations `a` and `b` say the same, their arguments in the order found."""
        return self.kind[a] == self.kind[b] and [len(p) for p in self.parts[a]] == [len(p) for p in self.parts[b]] and \
            self.blocks[a] == self.blocks[b] and self._text(a) == self._text(b)

    def compare(self, term, skip=()):
        """`term` with the arguments of each relation in the order found, interchangeable ones without an order; calls
        of those in `skip` as they are."""
        if not isinstance(term, tuple) or not term:
            return term
        args, k = tuple(self.compare(x, skip) for x in term[1:]), (term[0], len(term) - 1)
        if k not in self.parts or term[0] in skip:
            return (self.compare(term[0], skip),) + args
        return (term[0],) + tuple(self._in_blocks(self.blocks[k], [
            ('and',) + tuple(args[i] for i in part) if len(part) > 1 else args[part[0]] for part in self.parts[k]]))

    def statement(self, form):
        """`form` with its calls as in `compare`. Its head has its arguments in the order found, interchangeable or not:
        the two rules of "next to" (one step this way, one step that way) are not one rule written twice."""
        head, body = (form[1], form[2:]) if form[0] == '<=' else (form, ())
        k = (head[0], len(head) - 1) if isinstance(head, tuple) else None
        if k in self.parts:
            head = (head[0],) + tuple(self.compare(head[1 + i]) for i in self.order(k))
        else:
            head = self.compare(head)
        return ('<=', head) + tuple(map(self.compare, body)) if form[0] == '<=' else head

    def rename(self, term, rep):
        """`term` with each relation called by `rep` ({name: name}), its arguments where that one has them."""
        if not isinstance(term, tuple) or not term:
            return term
        args, k = tuple(self.rename(x, rep) for x in term[1:]), (term[0], len(term) - 1)
        name = rep.get(term[0], term[0]) if isinstance(term[0], str) else self.rename(term[0], rep)
        if name == term[0] or k not in self.parts or (name, k[1]) not in self.parts:
            return (name,) + args
        out = [None] * len(args)
        for i, j in zip(self.order(k), self.order((name, k[1]))):
            out[j] = args[i]
        return (name,) + tuple(out)


def _normal_text(form):
    """A statement's normal form as text."""
    if form[0] == '<=':
        return repr(canonical_body(form[1], form[2:]))
    return repr(canonical_body(form, ())[0] if _variables(form, set()) else form)


def without_copies(forms, own=frozenset()):
    """(`forms` with one name for each helper and its copies, {position: position of the statement that then says the
    same}). A helper written twice under two names is one definition, so it is read once: the callers of either then
    share it, as they do where it is written once. A table (facts only) counts too, and so does any statement written
    twice. Conditions that one rule alone states through a name, and nothing else in its body, are that rule's own: such
    names stay apart for different rules, or two rules that happen to ask the same would be tied together. `forms` have
    their names in categories (`category_names`). The order in which a helper lists its arguments does not matter
    (`ArgumentOrders`): a copy that lists them differently is found, and its callers then use the first one's order.
    The helpers in `own` are conditions of one rule each, and equal ones are no copies of each other, unless one that is
    not in `own` says the same."""
    orders, written = ArgumentOrders(forms), forms
    forms = [orders.statement(f) for f in forms]
    defs, callers = collections.defaultdict(set), collections.defaultdict(set)
    for i, f in enumerate(forms):
        name = (f[1] if f[0] == '<=' else f)[0]
        if name.startswith('r:'):
            defs[name].add(i)
    for i, f in enumerate(forms):
        if f[0] == '<=':
            for name in _atoms_in(f[2:], set()) & set(defs):
                callers[name].add(i)

    def stated_for(name):
        """The one rule that states conditions through `name` alone, once copies share a name, or None."""
        rules = {_normal_text(_rename(forms[i], rep)) for i in callers[name]}
        if name in own:
            return min(rules)
        rule = forms[min(callers[name])] if len(rules) == 1 else ()
        return rules.pop() if len(rule) == 3 and rule[2][0] == name and any(
            forms[i][0] == '<=' for i in defs[name]) else None
    apart = {name: '' for name in defs}
    while True:
        rep, same = copies(defs, forms, apart), collections.defaultdict(set)
        for name, one in rep.items():
            same[one].add(name)
        split = {}
        for names in same.values():
            rules = {name: stated_for(name) for name in names if callers[name]}         # an unused name decides nothing
            if None not in rules.values() and len(set(rules.values())) > 1:
                split.update({name: rules.get(name, 'unused') for name in names})
        if not split:
            break
        apart = {name: apart[name] + repr(split.get(name, '')) for name in defs}
    new, first, twin = [_rename(f, rep) for f in forms], {}, {}
    for i, f in enumerate(new):
        if first.setdefault(_normal_text(f), i) != i:
            twin[i] = first[_normal_text(f)]
    return ([orders.rename(f, rep) for f in written] if twin else written), twin


def within_their_user(forms, only=None, tables=False):
    """(`forms` with each helper that has one rule and one use read inside the rule that uses it, {position of the
    helper's rule: position of that rule}): conditions pulled out of a rule under a name are still that rule's. The use
    is one condition beside others, not under `not` or `or`; a helper that is all its user asks for is a case of it,
    such as a row for a line, and stays. So do a helper with a condition on the move itself, also through a name for a
    move, which is about that move, and one that depends on neither the position nor the turn, which is a table ("a card
    is a rank and a suit"). The arguments of the helper's head are different variables. With `tables`, conditions on
    tables are read inside too, if shared variables link them (`_linked`)."""
    defs, uses = collections.defaultdict(list), collections.defaultdict(list)
    for i, f in enumerate(forms):
        defs[(f[1] if f[0] == '<=' else f)[0]].append(i)
    for k, f in enumerate(forms):
        for t in f[2:] if f[0] == '<=' else ():
            for name in _names_of(t):
                uses[name].append((k, t[0] == name and len(f) > 3 and len(t) == _arity(forms, defs, name)))
    changing = set()                            # helpers that depend on the position or the turn
    while True:
        more = {name for name, d in defs.items() if name not in changing and any(
            forms[i][0] == '<=' and _atoms_in(forms[i][2:], set()) & (changing | {'true', 'does'}) for i in d)}
        if not more:
            break
        changing |= more
    moving = set()                              # names of moves: every condition of every rule is about the move
    while True:
        more = {name for name, d in defs.items() if name not in moving and all(forms[i][0] == '<=' and all(
            _has_move(c) or c[0] in moving for c in forms[i][2:]) for i in d)}
        if not more:
            break
        moving |= more
    inside = {}
    for name, (i, *more) in defs.items():
        f = forms[i]
        if name.startswith('r:') and not more and f[0] == '<=' and len(uses[name]) == 1:
            (k, beside), args = uses[name][0], f[1][1:]
            if beside and len(set(args)) == len(args) and (tables and _linked(f[2:]) or name in changing) \
                    and not any(map(_has_move, f[2:])) and not moving & set(_names_of(f[2:])) \
                    and all(isinstance(t, str) and _var(t) for t in args):
                inside[i] = k

    if only is not None:
        inside = {i: k for i, k in inside.items() if i in only}

    def after(i):
        """The rules that i is inside of, one by one."""
        seen = []
        while i in inside and inside[i] not in seen:
            i = inside[i]
            seen.append(i)
        return seen
    circle = {i for i in inside if i in after(i)}           # helpers that only use each other are part of no rule
    inside = {i: k for i, k in inside.items() if i not in circle}
    rule_of = {forms[i][1][0]: forms[i] for i in inside}

    def read(body, where):
        out = []
        for n, t in enumerate(body):
            if t[0] in rule_of:
                _arrow, head, *conditions = rule_of[t[0]]
                names = {v: '%s#%s.%d' % (v, where, n) for v in _variables(tuple(conditions), set())}
                names.update(zip(head[1:], t[1:]))
                out += read([_rename(x, names) for x in conditions], '%s.%d' % (where, n))
            else:
                out.append(t)
        return out
    return ([f[:2] + tuple(read(f[2:], '')) if f[0] == '<=' else f for f in forms],
            {i: after(i)[-1] for i in inside})


def _linked(body):
    """Whether shared variables link all of `body`: "a card is a suit and a rank" is a thing made of two parts, not a
    condition."""
    if not body:
        return False
    sets = [_variables(g, set()) for g in body]
    seen, left = set(sets[0]), sets[1:]
    while any(s & seen for s in left):
        seen |= set().union(*(s for s in left if s & seen))
        left = [s for s in left if not s & seen]
    return not left


def _arity(forms, defs, name):
    """Length of the one definition's head of `name`, or None."""
    heads = [forms[i][1] if forms[i][0] == '<=' else forms[i] for i in defs.get(name, ())]
    return len(heads[0]) if len(heads) == 1 else None


def _names_of(term):
    """Every relation name in a condition, once for each time it is written."""
    if isinstance(term, str):
        return [term] if term.startswith('r:') else []
    return [name for t in term for name in _names_of(t)]


def _head_name(form):
    head = form[1] if form[0] == '<=' else form
    return head if isinstance(head, str) else head[0]


def with_twins(grouping, twin, nodes, copies=True, leaves=True):
    """`grouping` with each statement left out by `without_copies` put beside the one that says the same: in the groups,
    in the candidates an experiment deletes, and in the notes that list statements. info['copies'] = {helper: one
    name for it and its copies}, in the caller's names, and info['twins'] = {statement: the one that says the same}: an
    experiment treats them as one (`v2.OwnershipIndex`). With `copies` False, `twin` is what `within_their_user` or
    `with_most_users` gives, and each helper is put beside its user, or its users, in the same way. With `leaves`
    False, the candidate that deletes one statement alone does not take a helper that other rules need along: the helper
    has such a candidate of its own."""
    if not twin:
        return grouping
    more = collections.defaultdict(list)
    for i, k in twin.items():
        for one in k if isinstance(k, tuple) else (k,):
            more[nodes[one].node_id].append(nodes[i].node_id)

    def beside(x):
        if isinstance(x, (set, frozenset)) and all(isinstance(s, str) for s in x):
            return type(x)(x).union(*(more.get(s, ()) for s in x))
        if isinstance(x, list) and any(isinstance(s, str) and s in more for s in x):
            return sorted([*x, *{t for s in x for t in more.get(s, ())}])
        if isinstance(x, (list, tuple)):
            return type(x)(beside(y) for y in x)
        if isinstance(x, dict):
            told = sorted(((k, beside(v)) for k, v in x.items() if more.get(k)), key=lambda kv: repr(kv[1]))
            return dict({k: beside(v) for k, v in x.items()}, **{t: v for k, v in told for t in more[k]})
        return x
    from lgref.identify.v2 import Candidate
    for part in ('groups', 'core', 'contexts'):
        if hasattr(grouping, part):
            setattr(grouping, part, beside(list(getattr(grouping, part))))
    if hasattr(grouping, 'candidates'):
        grouping.candidates = [Candidate(beside(c.core), beside(c.shared), c.level, c.context)
                               if leaves or c.context is not None else c for c in grouping.candidates]
        if not leaves:
            own = [Candidate([nodes[i].node_id]) for i in sorted(twin, key=lambda i: _normal_text(nodes[i].raw))]
            grouping.candidates = own + grouping.candidates     # before the groups that are shown
            for count in ('n_pool', 'n_candidates'):
                grouping.info[count] += len(own)
    grouping.info, one = {k: beside(v) for k, v in grouping.info.items()}, {}
    grouping.node_ids = list(grouping.node_ids) + [nodes[i].node_id for i in twin]
    if not copies:
        return grouping

    def find(name):
        while one.get(name, name) != name:
            name = one[name]
        return name
    for i, k in twin.items():
        if nodes[i].head_kind in ('derived', 'fact'):
            a, b = sorted(find(_head_name(nodes[j].raw)) for j in (i, k))
            one[b] = a
    grouping.info['copies'] = {name: find(name) for name in sorted(one)}
    grouping.info['twins'] = {nodes[i].node_id: nodes[k].node_id for i, k in sorted(twin.items())}
    return grouping


def ranked_nodes(forms):
    """The statements of `forms` (see `standard_form`), normalized inside the scope, with content ids."""
    from lgref.identify import clauses
    with scope():
        vocabulary = clauses.Vocabulary.derive(forms)
        plain = [clauses.ClauseNode(i, form, vocabulary) for i, form in enumerate(forms)]
        ids = rank_ids(plain)
        out = []
        for i, form in enumerate(forms):
            n = RankedNode(i, form, vocabulary)
            n._rid = ids[i]
            out.append(n)
    return out


def named_nodes(forms, ids):
    """The statements of `forms` as nodes with the given ids: rules as they are read, under their own names."""
    from lgref.identify import clauses
    vocabulary, out = clauses.Vocabulary.derive(forms), []
    for i, form in enumerate(forms):
        n = RankedNode(i, form, vocabulary)
        n._rid = ids[i]
        out.append(n)
    return out


def _remap(x, m):
    from lgref.identify.v2 import Candidate
    if isinstance(x, str):
        return m.get(x, x)
    if isinstance(x, frozenset):
        return frozenset(_remap(y, m) for y in x)
    if isinstance(x, set):
        return {_remap(y, m) for y in x}
    if isinstance(x, list):
        return [_remap(y, m) for y in x]
    if isinstance(x, tuple):
        return tuple(_remap(y, m) for y in x)
    if isinstance(x, dict):
        return {_remap(k, m): _remap(v, m) for k, v in x.items()}
    if isinstance(x, Candidate):
        return Candidate(_remap(x.core, m), _remap(x.shared, m), x.level, x.context)
    return x


def map_back(grouping, ranked, nodes):
    """`grouping` (over content ids) with every id replaced by the caller's original id."""
    m = {r.node_id: o.node_id for r, o in zip(ranked, nodes)}
    grouping.groups = [frozenset(_remap(g, m)) for g in grouping.groups]
    grouping.core = [frozenset(_remap(g, m)) for g in grouping.core]
    grouping.node_ids = [m.get(i, i) for i in grouping.node_ids]
    grouping.info = _remap(grouping.info, m)
    by_position = {r.index: o.index for r, o in zip(ranked, nodes)}
    for name in ('views', 'set_aside'):                 # positions, not ids
        if grouping.info.get(name):
            grouping.info[name] = sorted(by_position[i] for i in grouping.info[name])
    if hasattr(grouping, 'candidates'):
        grouping.candidates = [_remap(c, m) for c in grouping.candidates]
        grouping.contexts = [_remap(c, m) for c in grouping.contexts]
    return grouping


def _ranked_class():
    from lgref.identify.clauses import ClauseNode

    class RankedNode(ClauseNode):
        """A ClauseNode whose id is its content id (piece 2)."""
        __slots__ = ('_rid',)

        @property
        def node_id(self):
            try:
                return self._rid
            except AttributeError:
                return ClauseNode.node_id.fget(self)
    return RankedNode


RankedNode = _ranked_class()


def fluent(node):
    """The fluent a `next` rule sets, else None; None too for `next(F)`, which sets any."""
    head = node.raw[1] if isinstance(node.raw, tuple) and node.raw[0] == '<=' else node.raw
    if not (isinstance(head, tuple) and head[0] == 'next'):
        return None
    name = head[1][0] if isinstance(head[1], tuple) else head[1]
    return None if _var(name) else name


def any_fluent(node):
    """(sets, reads): does a statement set, or read, any fluent whatever (`next(F)`, `true(F)`)?
    A statement that only passes something on does not count, because the reading the grouping uses already sees
    through it: `next(F) :- does(R, M) & after(F, R, M)`, whose fluents the rules for `after` name, and
    `holds(F) :- true(F)`, which is `true` by another name."""
    raw = node.raw
    head, body = (raw[1], raw[2:]) if isinstance(raw, tuple) and raw[0] == '<=' else (raw, ())

    def variable(t):
        return isinstance(t, str) and _var(t)

    def reads(t):
        return isinstance(t, tuple) and (t[0] == 'true' and variable(t[1]) or any(reads(x) for x in t[1:]))
    sets = isinstance(head, tuple) and head[0] == 'next' and variable(head[1]) and not any(
        isinstance(t, tuple) and t[0] in node.body_predicates and head[1] in t[1:] for t in body)
    alias = isinstance(head, tuple) and node.head_kind == 'derived' and head[0] != 'sees' and len(body) == 1 \
        and isinstance(body[0], tuple) and body[0][0] == 'true' and body[0][1] in head[1:]
    return sets, not alias and any(reads(t) for t in body)


def shared_rules(families, nodes):
    """Piece 11's exception: the statements whose family comes before their own move. `families` maps
    statement ids to their family (`v2.action_families`). A family is a rule of the game when
    - all its statements are `next` rules for one fluent;
    - at least FAMILY_MOVES moves, and more than half of the game's moves (`_all_moves`), share it;
    - no other `next` rule for that fluent reads one of those moves."""
    moves = _all_moves(nodes)
    members = collections.defaultdict(list)
    for n in nodes:
        if n.node_id in families:
            members[families[n.node_id]].append(n)
    out = set()
    for family in members.values():
        read = set().union(*(n.actions_read for n in family))
        about = {fluent(n) for n in family}
        if None in about or len(about) > 1 or len(read) < FAMILY_MOVES or 2 * len(read) <= len(moves):
            continue
        ids = {n.node_id for n in family}
        if all(n.node_id in ids for n in nodes if fluent(n) in about and read & set(n.actions_read)):
            out |= ids
    return out


def _states_read(term, no=False):
    """[(fluent, whether it is under `not`)] of a condition or a list of them."""
    if not isinstance(term, tuple):
        return []
    if term and term[0] == 'true' and len(term) == 2:
        return [(term[1] if isinstance(term[1], str) else term[1][0], no)]
    return [x for t in term for x in _states_read(t, no or term[0] == 'not')]


def _facts_behind(nodes):
    """A function that gives the facts a rule reads, also through helpers: what one has left "after paying" reads the money."""
    asked, calls = collections.defaultdict(set), collections.defaultdict(set)
    for n in nodes:
        if n.head_kind == 'derived' and n.raw[0] == '<=':
            asked[_head_name(n.raw)] |= {f for f, _no in _states_read(n.raw[2:])}
            calls[_head_name(n.raw)] |= {c for t in n.raw[2:] for c, _no in _calls(t)}

    def behind(node):
        if node.raw[0] != '<=':
            return set()
        found, todo, seen = {f for f, _no in _states_read(node.raw[2:])}, [c for t in node.raw[2:] for c, _no in _calls(t)], set()
        while todo:
            c = todo.pop()
            if c not in seen:
                seen.add(c)
                found |= asked[c]
                todo += calls[c]
        return found
    return behind


def turn_records(nodes):
    """{statement: family} for the rules of each fact that only records the last turn (piece 30, 2026-12-29): they are one
    rule of the game and no part of the moves, as with `shared_rules`, but need not read alike.

    Such a fact is made anew by the moves every turn and never stays: every `next` rule for it reads a move it names, and
    none reads the fact itself, also not through a helper, which would keep it or change it (a score, a place). All rules leave the same thing behind:
    a door that is `open` after one move and `shut` after another is what each move does. And fewer than half of the moves
    that make it can only be made because of it: a piece moves from where it stands. At least FAMILY_MOVES moves and
    more than half of the game's moves make it. In Royal Chess what a turn arms the bishops with is 14 rules for seven moves,
    for bishops and for queens that move like them, of the player or of the opponent."""
    moves, sets = _all_moves(nodes), collections.defaultdict(list)
    for n in nodes:
        for name in n.fluents_written if n.head_kind != 'fluent_init' else ():
            sets[name[2:]].append(n)                        # a fact without arguments can have either category's name
    if any(any_fluent(n)[0] for n in nodes):
        return {}                                           # some rule may set any fact
    needs, calls = collections.defaultdict(set), collections.defaultdict(set)   # facts a relation, or a move, asks for

    def asks(body):
        return {('true', (g[1] if isinstance(g[1], str) else g[1][0])[2:]) if g[0] == 'true' else ('', g[0])
                for g in body if isinstance(g, tuple) and g[0] not in ('not', 'or', 'distinct', 'does')}
    for n in nodes:
        if n.raw[0] == '<=' and n.head_kind in ('legal', 'derived'):
            for kind, name in asks(n.raw[2:]):
                of = ('move', n.action_type) if n.head_kind == 'legal' else ('', _head_name(n.raw))
                (needs if kind else calls)[of].add(name)

    def asked(of):
        """The facts that must hold for it, also through helpers."""
        found, todo, seen = set(), [of], set()
        while todo:
            x = todo.pop()
            if x not in seen:
                seen.add(x)
                found |= needs[x]
                todo += [('', name) for name in calls[x]]
        return found
    out, behind = {}, _facts_behind(nodes)
    for name, rules in sets.items():
        read = set().union(*(n.actions_read for n in rules))
        if 2 * sum(name in asked(('move', m)) for m in read) >= len(read):
            continue                                        # the moves start from it: a place, not what a turn left
        said = [n.raw[1][1] if n.raw[0] == '<=' else n.raw[1] for n in rules if fluent(n)]
        constants = {tuple(None if isinstance(x, str) and _var(x) else x for x in t[1:])
                     if isinstance(t, tuple) else () for t in said}
        if len(rules) > 1 and len(read) >= FAMILY_MOVES and 2 * len(read) > len(moves) and len(said) == len(rules) \
                and len(constants) == 1 and all(n.actions_read and name not in {f[2:] for f in behind(n)} for n in rules):
            out.update({n.node_id: ('last turn ' + name, None) for n in rules})
    return out


def with_one_more(families, shared, nodes):
    """{statement: the shared family it belongs to}: a `next` rule for one more move that is a rule of a family of
    `shared_rules` but for one condition that it has besides, belongs to it: "the square a piece moved to was moved to last" holds for
    every kind of turn, and for the plain move unless it is the boulder's."""
    from lgref.identify import v2

    def form(raw):
        raw = v2._any_action(raw)
        return repr(canonical_body(raw[1], raw[2:]))
    forms = {form(n.raw): (families[n.node_id], fluent(n)) for n in nodes if n.node_id in shared}
    out = {}
    for n in nodes if forms else ():
        if fluent(n) and n.actions_read and n.node_id not in shared:
            less = {forms.get(form(n.raw[:k] + n.raw[k + 1:])) for k in range(2, len(n.raw)) if n.raw[k][0] != 'does'} - {None}
            if len(less) == 1 and min(less)[1] == fluent(n):
                out[n.node_id] = min(less)[0]
    return out


def _made(node):
    """The `does` conditions that a rule needs to hold, also inside `and` and `or`: not those under `~`."""
    out, todo = [], list(node.raw[2:]) if node.raw[0] == '<=' else []
    while todo:
        term = todo.pop()
        if isinstance(term, tuple) and term[0] in ('and', 'or'):
            todo.extend(term[1:])
        elif isinstance(term, tuple) and term[0] == 'does' and not (isinstance(term[2], str) and _var(term[2])):
            out.append(term)
    return out


def _all_moves(nodes):
    """The names of the game's moves: those a `legal` rule names, and those that some rule needs to be made (a permission may be
    handed on by helpers, and then no `legal` rule names a move)."""
    return {n.action_type for n in nodes if n.head_kind == 'legal' and n.action_type} | {
        d[2] if isinstance(d[2], str) else d[2][0] for n in nodes if isinstance(n.raw, tuple) for d in _made(n)}


def join_frames(groups, nodes, setup):
    """Piece 11: each shared rule's group takes in the groups that hold no other fluent's `next` rules, at
    least one of that fluent's, and no statement about a single move."""
    from lgref.identify import v2
    by, setup = {n.node_id: n for n in nodes}, set(setup)
    families = v2.action_families(nodes)
    shared = shared_rules(families, nodes)
    shared |= set(with_one_more(families, shared, nodes))
    keys = v2.rule_keys(nodes, exclusions=True, parts=True)
    groups = [set(g) for g in groups]
    for f in sorted({fluent(by[s]) for s in shared}):
        home = [g for g in groups if any(s in shared and fluent(by[s]) == f for s in g)]
        if len(home) != 1:
            continue
        for g in groups:
            if g is not home[0] and g != setup and not any(s in keys or any_fluent(by[s])[0] for s in g) \
                    and {fluent(by[s]) for s in g} - {None} == {f}:
                home[0] |= g
                g.clear()
    return [g for g in groups if g]


def named_by_move(node, mentioned=()):
    """The constants inside the move a statement permits or reads, also inside `or` and `and`. A move under `not`
    counts only for what the statement also mentions elsewhere (`mentioned`): the queen's square stays hers
    unless she moves; but "the number of farms stays unless one is built" is about no single thing, as in
    every earlier version (counting it lost four homestead rules in the removal check)."""
    out, denied = set(), set()

    def constants(term, into):
        if isinstance(term, str):
            if not _var(term):
                into.add(term)
        else:
            for part in term[1:]:
                constants(part, into)

    def moves(term, into):
        if isinstance(term, tuple) and term[0] in ('not', 'or', 'and'):
            for part in term[1:]:
                moves(part, denied if term[0] == 'not' else into)
        elif isinstance(term, tuple) and term[0] in ('legal', 'does') and len(term) > 2:
            constants(term[2], into)
    raw = node.raw
    for term in raw[1:] if isinstance(raw, tuple) and raw[0] == '<=' else (raw,):
        moves(term, out)
    return out | denied & set(mentioned)


def carriers(nodes):
    """Ids of the statements that set the state (`next` rules, and helpers read as such) and of every helper
    one of them uses, directly or through other helpers."""
    defines = collections.defaultdict(list)
    for n in nodes:
        if n.head_kind == 'derived' and n.head_predicate:
            defines[n.head_predicate].append(n)
    todo = [n for n in nodes if n.fluents_written and n.head_kind != 'fluent_init' or n.head_kind == 'fluent_write']
    seen = {n.node_id for n in todo}
    while todo:
        for name in todo.pop().body_predicates:
            for n in defines.get(name, ()):
                if n.node_id not in seen:
                    seen.add(n.node_id)
                    todo.append(n)
    return seen


def whole_definitions(pieces, nodes):
    """The pieces, those that share a definition joined: all cases of one relation stay in one group, as
    `v2.definitions_whole` requires of the whole game."""
    from lgref.identify import v2
    name = {n.node_id: n.head_predicate for n in nodes if n.head_kind not in v2._NOT_DEFINITIONS}
    out = []
    for piece in pieces:
        names, joined = {name.get(s) for s in piece} - {None}, set(piece)
        for other in [o for o in out if names & {name.get(s) for s in o}]:
            out.remove(other)
            joined |= other
        out.append(joined)
    return [frozenset(p) for p in out]


def users_in(nodes):
    """{statement: the statements that use the relation it defines}. Unlike `v2.callers_of`, facts count."""
    from lgref.identify import v2
    by_name = collections.defaultdict(set)
    for n in nodes:
        for name in n.body_predicates:
            by_name[name].add(n.node_id)
    return {n.node_id: by_name[n.head_predicate] if n.head_kind not in v2._NOT_DEFINITIONS else set()
            for n in nodes}


def gather(pieces, nodes, users):
    """The pieces, each one all of whose users among them are in ONE other piece joined to it, until nothing
    changes: what a board state records is one rule, not a piece for each mark. A piece that is mostly facts (a
    table) stays apart, unless it is a single statement. No joined piece has JOINED statements or more, which would
    undo the division: two pieces that would make one by themselves are never joined, and of the joins that would make
    one together, those that bring the most statements (a piece with all that joins it) are left out, until it is
    smaller; pieces that use only each other come apart last. What was left out is tried again in the next round, with
    the pieces joined so far. Each round joins all such pieces at once: no order."""
    facts = {n.node_id for n in nodes if n.head_kind == 'fact'}
    pieces = [set(p) for p in pieces]
    while True:
        to = {}
        for k, piece in enumerate(pieces):
            use = set().union(*(users[s] for s in piece)) - piece
            where = [j for j, other in enumerate(pieces) if j != k and use & other]
            if len(where) == 1 and (len(piece) == 1 or 2 * len(piece & facts) <= len(piece)) \
                    and len(piece) + len(pieces[where[0]]) < JOINED:
                to[k] = where[0]
        while True:
            root = list(range(len(pieces)))

            def find(k):
                while root[k] != k:
                    k = root[k]
                return k
            for a, b in to.items():
                low, high = sorted((find(a), find(b)))
                root[high] = low
            joined = collections.defaultdict(list)
            for k in range(len(pieces)):
                joined[find(k)].append(k)
            large = [ks for ks in joined.values() if len(ks) > 1 and sum(len(pieces[k]) for k in ks) >= JOINED]
            if not large:
                break
            for ks in large:
                way = {}
                for k in ks:                            # the joins that k comes along with
                    way[k], at = [], k
                    while at in to and at not in way[k]:
                        way[k].append(at)
                        at = to[at]
                circle = {k for k in ks if k in to and k in way[to[k]]}     # pieces that use only each other
                brings = {j: sum(len(pieces[k]) for k in ks if j in way[k])
                          for j in ks if j in to and j not in circle} or {j: len(pieces[j]) for j in circle}
                for j in [j for j in brings if brings[j] == max(brings.values())]:
                    del to[j]
        if not to:
            return [frozenset(p) for p in pieces]
        pieces = [set().union(*(pieces[k] for k in ks)) for ks in joined.values()]


def divide(groups, nodes, seed, view=None):
    """Piece 12: every group of LARGE or more statements, none of them about a single move (read in `view`, the
    reading the grouping used), in the pieces the consensus finds in it alone.
    1. The consensus leaves some statements in no piece; they are placed by the step that places such statements
       in the whole game (`v2.attach`).
    2. Pieces that share a definition are joined (`whole_definitions`), then a piece used by one other piece only
       joins it (`gather`).
    3. A piece of one statement goes to the one group or piece that holds all its users.
    The group stays whole if it has fewer than two pieces of two or more statements, or if a piece of one
    statement has nowhere to go. Every statement stays in a group. All decided on the groups as given."""
    from lgref.identify import cluster, v2
    from lgref.identify.graph import ClauseGraph
    keys = v2.rule_keys(view if view is not None else nodes, exclusions=True, parts=True)
    groups = [frozenset(g) for g in groups]
    large = {g for g in groups if len(g) >= LARGE and not any(s in keys for s in g)}
    users, links, parts = users_in(nodes), None, {}
    for g in large:
        part = [n for n in nodes if n.node_id in g]
        pieces = [frozenset(p) for p in v2.consensus_partition(part, v2.co_assignment(part, seed=seed))]
        left = sorted(g.difference(*pieces)) if pieces else []
        if left:
            links = links or cluster.weighted_graph(ClauseGraph(list(nodes)), v2.WEIGHTS)
            pieces = [frozenset(p) for p in v2.attach(
                pieces + [frozenset([s]) for s in left], frozenset(), [n.node_id for n in part], links,
                texts=v2.structural_keys(nodes), strict=True, secondary=True, pool_unkeyed=set(),
                pool_nodes=nodes)[0]]
        pieces = gather(whole_definitions(pieces, part), part, users)
        if sum(len(p) > 1 for p in pieces) > 1:
            parts[g] = pieces

    def home(s, among):
        """The one group of `among` (without s) that holds all users of s, or None."""
        found = [h for h in among if s not in h and users[s] <= h] if users[s] else []
        return found[0] if len(found) == 1 else None
    while True:
        level = [p for g in groups for p in parts.get(g, [g]) if len(p) > 1 or g not in parts]
        stuck = [g for g in parts if any(len(p) == 1 and home(*p, level) is None for p in parts[g])]
        if not stuck:
            break
        for g in stuck:                                     # a lone statement with nowhere to go: left whole,
            del parts[g]                                    # which can take away another one's home
    lone, out = [s for pieces in parts.values() for p in pieces if len(p) == 1 for s in p], list(level)
    for s in lone:
        out[level.index(home(s, level))] |= {s}
    if set().union(*out) != set().union(*groups):
        raise ValueError('dividing a group lost a statement')
    return out


def place_stays(view, groups):
    """Piece 12: a `next` rule by which a fluent stays unless a move or something else happens (homestead's flock stays
    unless sheep are bought, wolves come or lambs are born) leaves a group about a move (one with a `next` rule that
    reads a move) for the one other group that sets the same fluent, with the definitions of what else it denies that
    nothing else in its group uses, unless two such rules that part want them. Those definitions also leave a group
    about a move if the rule is with its fluent already. Not if a single statement would be left. All decided on
    the groups as given."""
    from lgref.identify import v2
    keys, groups = v2.rule_keys(view, exclusions=True, parts=True), [frozenset(g) for g in groups]
    by, defs, users = {n.node_id: n for n in view}, collections.defaultdict(set), collections.defaultdict(set)
    for n in view:
        if n.head_kind == 'derived':
            defs[n.head_predicate].add(n.node_id)
        for name in n.body_predicates:
            users[name].add(n.node_id)

    def about_move(g):
        return any(s in keys and by[s].fluents_written and _reads_move_plainly(by[s]) for s in g)
    stays = {}                                  # (from, to) -> the statements that move, and what they deny
    for k, g in enumerate(groups):
        for s in sorted(g):
            other, f = _denied_helpers(by[s]), by[s].fluents_written
            if not other or not f and s not in keys:
                continue
            to = [h for h, q in enumerate(groups) if h != k and not about_move(q) and any(
                x != s and by[x].fluents_written == f and by[x].head_kind != 'fluent_init' for x in q)
                  ] if about_move(g) and len(f) == 1 and s in keys else []
            if len(to) == 1:
                left = stays.setdefault((k, to[0]), (set(), set()))
                left[0].add(s)
                left[1].update(other)
            elif not about_move(g):             # it is with its fluent already: only what it denies may be elsewhere
                for h, q in enumerate(groups):
                    if h != k and about_move(q) and any(defs[name] & q for name in other):
                        stays.setdefault((h, k), (set(), set()))[1].update(other)
    moves = []
    for (k, h), (go, other) in stays.items():
        rivals = set().union(*(o for (a, b), (_go, o) in stays.items() if a == k and b != h))
        moves.append((go.union(*(defs[name] & groups[k] for name in other - rivals
                                 if users[name] & groups[k] <= go | defs[name])), h))
    return moved(groups, [(go, h) for go, h in moves if go])


def handed_on(view, ids):
    """{statement of `ids`: the rules that only hand it on}: `next(F) :- via(X)`, where `via` is defined by statements of
    `ids` alone, each read as a `next` rule itself. Such a rule goes where they go and says nothing of its own."""
    names, hands = collections.defaultdict(set), collections.defaultdict(set)
    for n in view:
        names[_head_name(getattr(n, 'original_raw', n.raw))].add(n.node_id)
    for n in view:
        if n.raw[0] == '<=' and len(n.raw) == 3 and n.node_id not in ids and n.fluents_written:
            of = names.get(_head_name(n.raw[2]), set()) if not isinstance(n.raw[2], str) else set()
            if of and of <= ids:
                for s in of:
                    hands[s].add(n.node_id)
    return hands


def place_kept(view, groups):
    """A rule by which a fact simply stays, `next(borrowed(P)) :- true(borrowed(P))`, or stays unless something happens,
    `next(hired(P)) :- true(hired(P)) & ~quits(P)`, goes to the one group that makes the fact true, if its own group does
    not (2026-12-29): that a loan is remembered belongs with borrowing, not with everything else that is remembered. What
    it denies goes along if nothing else uses it. Not if a move is denied (`place_stays`) or a single statement would be
    left."""
    groups, sets, kept = [frozenset(g) for g in groups], collections.defaultdict(set), {}
    defs, users = collections.defaultdict(set), collections.defaultdict(set)
    for n in view:
        head, body = (n.raw[1], n.raw[2:]) if n.raw[0] == '<=' else (n.raw, ())
        if n.head_kind in ('derived', 'fact'):
            defs[_head_name(n.raw)].add(n.node_id)
        for name in _atoms_in(body, set()):
            users[name].add(n.node_id)
        stays = isinstance(head, tuple) and head[0] == 'next' and isinstance(head[1], tuple) and ('true', head[1]) in body
        rest = [g for g in body if g != ('true', head[1])] if stays else ()
        if stays and all(g[0] == 'not' and _head_name(g[1]).startswith('r:') for g in rest):
            kept[n.node_id] = (head[1][0], len(head[1])), {_head_name(g[1]) for g in rest}
        elif n.head_kind != 'fluent_init' and n.fluents_written:
            whole = fluent(n) and isinstance(head[1], tuple)
            for name in [(head[1][0], len(head[1]))] if whole else [(f, None) for f in n.fluents_written]:
                sets[name].add(n.node_id)
    moving = {name for name, d in defs.items() if any(n.actions_read for n in view if n.node_id in d)}
    while True:                                             # also through other helpers
        more = {_head_name(n.raw) for n in view if n.head_kind == 'derived' and _atoms_in(n.raw[2:], set()) & moving} - moving
        if not more:
            break
        moving |= more
    hands = handed_on(view, set(kept))
    for of in sets.values():
        of -= set().union(*hands.values()) if hands else set()
    moves = []
    for s, (name, _denied) in kept.items():
        home = [g for g in groups if s in g]
        alike = [t for t in kept if kept[t][0] == name and home and t in home[0]]      # they go together
        go, denied = {x for t in alike for x in {t} | hands[t]}, set().union(*(kept[t][1] for t in alike))
        while home:                                         # what only these rules use goes along, and what only that uses
            more = {x for h, d in defs.items() if d <= home[0] and not d <= go and users[h] and users[h] <= go | d
                    and not users[h] <= d for x in d} - go
            if not more:
                break
            go |= more
        to = [k for k, g in enumerate(groups) if g & (sets[name] | sets[name[0], None])]
        if len(to) == 1 and len(home) == 1 and s not in groups[to[0]] and not denied & moving:
            moves.append((go & home[0], to[0]))
    return moved(groups, moves)


def _left_behind(node):
    """The constants of what a `next` rule sets, by place."""
    said = node.raw[1][1] if node.raw[0] == '<=' else node.raw[1]
    return tuple(None if isinstance(x, str) and _var(x) else x for x in said[1:]) if isinstance(said, tuple) else ()


def one_state(nodes, view, groups):
    """What decides one fact that only holds until the next turn is one rule (2026-12-29): two helpers or more whose users
    all set that fact, spread over several groups with no more than half in any, form a group of their own with all rules that
    set it. When a knight's leap makes it invulnerable is a rule of its own, for the knight and for the queen that moves
    like one. The fact only ever forbids something: every rule of the game that reads it reads it under `not`. Money, hit
    points or a card in the hand are what moves are for, and stay with them. It is made anew by the moves and never stays: each
    rule that sets it reads a move, and none reads the fact, also not through a helper. All rules leave the same constants
    behind. Not if a single rule would be left.
    So is a ban that FAMILY_MOVES moves or more leave behind, one rule each, that asks for nothing, with no more than half of its
    rules in any group: a piece the enemy's queen has moved may not move next turn, whichever way she moved it."""
    groups, defs, use = [frozenset(g) for g in groups], collections.defaultdict(set), collections.defaultdict(set)
    sets, together, one_rule = {n.node_id: fluent(n) for n in view}, collections.defaultdict(list), _one_rule(nodes)
    rules, short = collections.defaultdict(list), set()
    for n in view:
        rules[sets[n.node_id]].append(n)
    behind = _facts_behind(view)
    wanted = {f for n in view if n.raw[0] == '<=' for f, no in _states_read(n.raw[2:]) if not no}     # some rule asks for them
    for name, those in rules.items():
        if name is not None and name not in wanted and all(n.actions_read and name not in behind(n) for n in those) \
                and len({_left_behind(n) for n in those}) == 1:
            short.add(name)
    for n in nodes:
        if n.head_kind == 'derived':
            defs[_head_name(n.raw)].add(n.node_id)
    for s, called in _uses(nodes).items():
        for name, _no in called:
            use[name].add(s)
    for name, d in defs.items():
        users, facts = use[name] - d, {sets.get(s) for s in use[name] - d}
        if len(facts) == 1 and facts <= short and any(d <= g for g in groups) \
                and not any(2 * len(users & g) > len(users) for g in groups):
            together[facts.pop()].append(d)
    for name, found in together.items():
        go = {n.node_id for n in rules[name]}.union(*found)
        left = [g - go for g in groups]
        if len(found) > 1 and not any(g & go and rest and one_rule(rest) for g, rest in zip(groups, left)):
            groups = [g for g in left if g] + [frozenset(go)]
    for name in sorted(short - set(together)):              # the ban that several moves leave behind, and that asks for nothing
        go = {n.node_id for n in rules[name]}
        asks = any(behind(n) for n in rules[name])
        left = [g - go for g in groups]
        if not asks and len({frozenset(n.actions_read) for n in rules[name]}) == len(go) >= FAMILY_MOVES \
                and not any(2 * len(go & g) > len(go) for g in groups) \
                and not any(g & go and rest and one_rule(rest) for g, rest in zip(groups, left)):
            groups = [g for g in left if g] + [frozenset(go)]
    return groups


def place_effects(view, groups):
    """An effect that no move makes goes to its cause (2026-12-29): a `next` rule that rests on helpers with rules of their
    own, all of them defined in one other group, which nothing else outside that group uses, goes there. That heating
    burns a piece of wood belongs with when a house is heated, not with how fruit ripens. Not if its own group defines
    a helper it uses, if nothing but its own group reads the fact ("has crashed" is kept for the payoffs), or if a single
    statement would be left."""
    groups, defs, users = [frozenset(g) for g in groups], collections.defaultdict(set), collections.defaultdict(set)
    by = {n.node_id: n for n in view}
    for n in view:
        if n.head_kind == 'derived' and n.raw[0] == '<=':
            defs[_head_name(n.raw)].add(n.node_id)
        for name in _atoms_in(n.raw[2:], set()) if n.raw[0] == '<=' else ():
            users[name].add(n.node_id)
    moves, effects = [], {n.node_id for n in view if fluent(n) and not n.actions_read and n.raw[0] == '<='}
    named = collections.defaultdict(set)                    # a rule that only hands an effect on is none itself
    for n in view:
        named[_head_name(getattr(n, 'original_raw', n.raw))].add(n.node_id)
    effects -= {s for s in effects if len(by[s].raw) == 3 and by[s].raw[2][0] != 'true'
                and named[_head_name(by[s].raw[2])] and named[_head_name(by[s].raw[2])] <= effects - {s}}
    hands, readers = handed_on(view, effects), collections.defaultdict(set)
    for n in view:
        for name in n.fluents_read:
            readers[name].add(n.node_id)
    for k, g in enumerate(groups):
        for s in g & effects:
            n = by[s]
            others = readers[fluent(n)] - {s}
            if others and others <= g:                      # it is recorded for its own group alone
                continue
            asked = {name for name in _atoms_in(n.raw[2:], set()) if defs.get(name)}
            own = {name for name in asked if users[name] - (g & effects) <= set().union(
                *(q for q in groups if defs[name] <= q))}   # other effects of the same cause beside it go along
            to = {j for name in own for j, q in enumerate(groups) if defs[name] <= q}
            if len(to) == 1 and k not in to and not any(defs[name] & g for name in asked):
                moves.append((({s} | hands[s]) & g, to.pop()))
    return moved(groups, moves)


def _body(node):
    raw = node.raw
    return raw[2:] if isinstance(raw, tuple) and raw[0] == '<=' else ()


def _has_move(term):
    return isinstance(term, tuple) and (term[0] == 'does' or any(_has_move(x) for x in term[1:]))


def _reads_move_plainly(node):
    return any(_has_move(t) and t[0] != 'not' for t in _body(node))


def _denied_helpers(node):
    """The helpers a statement denies beside a denied move; empty if it reads a move plainly or denies none."""
    no = [t[1] for t in _body(node) if isinstance(t, tuple) and t[0] == 'not']
    if _reads_move_plainly(node) or not any(_has_move(t) for t in no):
        return set()
    return {t[0] if isinstance(t, tuple) else t for t in no if not _has_move(t)} & set(node.body_predicates)


def _condition(body):
    """The conditions of a rule in a form that does not depend on their order or on the names of the variables, or None if two of them
    differ in nothing else."""
    def put(term, name):
        return tuple(put(t, name) for t in term) if isinstance(term, tuple) else name(term) if _var(term) else term
    plain = sorted(((repr(put(t, lambda v: '?')), t) for t in body), key=lambda x: x[0])
    if len({a for a, _t in plain}) < len(plain):
        return None
    seen = {}
    return tuple(put(t, lambda v: seen.setdefault(v, '?%d' % len(seen))) for _a, t in plain)


def whole_endings(nodes, groups):
    """Piece 33: when the game ends and who wins are one rule (the user's decision of 2026-12-25), also where the consensus left
    them in groups that share too little for `join_endings`. Looked at, after that, are only groups that hold nothing but endings
    and helpers of one rule each that only endings use, beside the list of the players: how a line is made, a definition of several rules, is a
    rule of the game of its own. Two of them are one if one defines a helper that the other asks; and if only two are left,
    they are one: a game that ends when the pile is empty, won by who moved last. Read in the rules as they
    stand, not in the view, where a helper that only names another is used by nothing. Repeated until nothing changes.
    A helper without arguments may have several rules: `over`, when both have bet or both have passed (review 40)."""
    by, groups = {n.node_id: n for n in nodes}, [frozenset(g) for g in groups]
    ends = {s for s, n in by.items() if n.head_kind in ('terminal', 'goal')}
    roles = {s for s, n in by.items() if n.head_kind == 'role'}
    calls = {s: {c for t in (n.raw[2:] if n.raw[0] == '<=' else ()) for c, _no in _calls(t)} for s, n in by.items()}
    defs, users = collections.defaultdict(set), collections.defaultdict(set)
    for s, n in by.items():
        if n.head_kind == 'derived':
            defs[_head_name(n.raw)].add(s)
        for c in calls[s]:
            users[c].add(s)
    own = {s for d in defs.values() if len(d) == 1 or all(len(_head(by[s])) == 1 for s in d) for s in d}
    while True:                                             # helpers that nothing but endings need
        more = {s for c, d in defs.items() for s in d if s in own and (not users[c] or not users[c] - d <= ends | own)}
        if not more:
            break
        own -= more
    while True:
        pure = [g for g in groups if g & ends and g <= ends | own | roles]
        names = {g: {_head_name(by[s].raw) for s in g & own} for g in pure}
        asked = {g: set().union(*(calls[s] for s in g)) for g in pure}
        pair = next(((a, b) for a, b in itertools.combinations(sorted(pure, key=sorted), 2)
                     if names[a] & asked[b] or names[b] & asked[a] or len(pure) == 2), None)
        if not pair:
            return groups
        groups = [g for g in groups if g not in pair] + [pair[0] | pair[1]]


def won_as_it_ends(nodes, groups):
    """If the game ends on the very condition that wins it, the two are together, also where the clock had taken the first (review 40).
    Last, when the endings that are one have met."""
    by, groups = {n.node_id: n for n in nodes}, [frozenset(g) for g in groups]
    ends = {s for s, n in by.items() if n.head_kind in ('terminal', 'goal')}
    same = collections.defaultdict(set)
    for s in ends:
        if by[s].raw[0] == '<=':
            same[_condition(by[s].raw[2:]) or s].add(s)
    moves = []
    for g in groups:
        for s in sorted(g & ends):
            if by[s].head_kind == 'terminal' and by[s].raw[0] == '<=':
                goals = {t for ss in same.values() if s in ss for t in ss if by[t].head_kind == 'goal'}
                home = [k for k, q in enumerate(groups) if goals & q]
                if goals and not goals & g and len(home) == 1:
                    moves.append((frozenset({s}), home[0]))
    groups = moved(groups, moves, _one_rule(nodes)) if moves else groups
    # the same through a name for the end, `terminal :- over` and `over :- caught`: all of it goes, with a clock that would be left alone (review 41)
    defs, users = collections.defaultdict(set), users_in(nodes)
    for s, n in by.items():
        if n.head_kind == 'derived' and n.raw[0] == '<=' and len(_head(n)) == 1:
            defs[_head_name(n.raw)].add(s)
    over = {c: d for c, d in defs.items() if users[next(iter(d))] and all(by[u].head_kind == 'terminal' and len(by[u].raw) == 3 for u in users[next(iter(d))])}
    for c in sorted(over, key=lambda c: min(over[c])):
        whole = over[c] | users[next(iter(over[c]))]
        there = [g for g in groups if whole & g]
        why = {_condition(by[s].raw[2:]) for s in over[c]} - {None}
        goals = {s for s in ends if by[s].head_kind == 'goal' and by[s].raw[0] == '<=' and _condition(by[s].raw[2:]) in why}
        home = [g for g in groups if goals & g]
        if len(there) == len(home) == 1 and there != home:
            rest = there[0] - whole
            while more := {s for s in rest if by[s].head_kind == 'derived' and users[s] and users[s] <= whole}:
                whole, rest = whole | more, rest - more
            go = there[0] if rest and _one_rule(nodes)(rest) else whole
            groups = [g for g in groups if g not in (there[0], home[0])] + [home[0] | go] + ([there[0] - go] if there[0] - go else [])
    return groups


def endings_meet(nodes, groups, view=()):
    """When the game ends and who wins are one rule of the game (the user's decision of 2026-12-25), also where one of them stood with what it
    asks: "the pile is empty" with taking, "the board is full" with the list of the squares. The endings, with the helpers that only they
    use, go to the groups that hold nothing else but tables. Not if that leaves a single rule, and not from a clock, a fact that goes on by
    itself: "four steps, then the game ends" is one rule, and parting it loses two rules at the removal (Monty Hall, peg solitaire) (review 41)."""
    by, groups = {n.node_id: n for n in nodes}, [frozenset(g) for g in groups]
    ends = {s for s, n in by.items() if n.head_kind in ('terminal', 'goal')}
    listed, users, defs = {s for s, n in by.items() if n.head_kind in ('role', 'fact')}, users_in(nodes), collections.defaultdict(set)
    for s, n in by.items():
        if n.head_kind == 'derived':
            defs[_head_name(n.raw)].add(s)
    own = {s for d in defs.values() if len(d) == 1 or all(len(_head(by[s])) == 1 for s in d) for s in d}
    while more := {s for d in defs.values() for s in d if s in own and (not users[s] or not users[s] - d <= ends | own)}:
        own -= more
    seen = {**by, **{n.node_id: n for n in view}}           # a clock is seen however it goes on: through a helper, `holds` or `after` (round V85)
    behind = _facts_behind(view or nodes)
    one_rule, pure = _one_rule(nodes), [g for g in groups if g & ends and g <= ends | own | listed]
    effects = effect_moves([n.raw for n in seen.values()])
    pure += [g for g in groups if g & ends and len(rest := g - ends - own - listed) == 1 and g not in pure and all(
        by[s].head_kind == 'legal' and isinstance(_head(by[s])[2], str) and _head(by[s])[2] not in effects for s in rest)]     # "all may always wait" does not keep the endings apart (review 42)
    acting = set()                                          # definitions that ask a move by its name
    while more := {c for c, d in defs.items() if c not in acting and any(any(not _var(a) for a in _moves_asked(by[s].raw[2:])) or any(
            x in acting for t in by[s].raw[2:] for x, _no in _calls(t)) for s in d if by[s].raw[0] == '<=')}:
        acting |= more
    go, send, ticking = {}, {}, set()
    for g in groups:
        if g & ends and g not in pure:
            rest = g - ends - own
            helps = {s for s in rest if seen[s].head_kind == 'derived' and not fluent(seen[s])}
            clock = all(users[s] and users[s] <= rest if s in helps else fluent(seen[s]) and behind(seen[s]) == {fluent(seen[s])} for s in rest - listed) \
                and not any(a and not _var(a) for s in rest for a in _moves_asked(seen[s].raw[2:])) \
                and not any(c in acting for s in rest for t in seen[s].raw[2:] for c, _no in _calls(t))          # the stock falls when one is `drawn` (review 44)
            asked, more = set(), rest - helps               # a name for others, "is not alive", that the rest does not ask, also not through a name elsewhere
            while more:
                more = {d for s in more if by[s].raw[0] == '<=' for t in by[s].raw[2:] for c, _no in _calls(t) for d in defs[c]} - asked
                asked |= more
            aside = {s for s in helps - asked if len(defs[_head_name(by[s].raw)]) == 1 and not users[s] & rest}
            if not clock and not one_rule(rest - listed) and not one_rule(rest - listed - aside):
                go[g] = g - rest
            elif not clock and rest - listed and rest - listed <= helps:
                # "someone has not chosen yet", which no ending asks, goes to the one group that asks it most (review 42)
                count = {q: len(q & set().union(*(users[s] for s in rest - listed))) for q in groups if q != g and not q & ends}
                most = [q for q in count if count[q] and count[q] == max(count.values())]
                if len(most) == 1:
                    go[g], send[rest - listed] = g - (rest - listed), most[0]
            elif clock and rest - listed:                   # the clock keeps the ending it brings, no other: "the board is full" (review 42)
                ticks = {fluent(seen[s]) for s in rest - listed} - {None}
                stay = rest | {s for s in g & ends if behind(seen[s]) & ticks}
                while more := {s for s in g & own - stay if users[s] & stay}:
                    stay |= more
                if g - stay & ends and not one_rule(stay - listed):
                    go[g] = g - stay
                    ticking.add(g)
    lasting = {s for d in defs.values() for s in d}
    while more := {s for d in defs.values() if d & lasting and not all(users[s] and users[s] - d <= ends | own | lasting for s in d) for s in d & lasting}:
        lasting -= more                                     # also through another name, "has a card left"
    alike = [g for g in go if g <= ends | own | listed | lasting]           # "has won", told by two rules that only endings ask, keeps them no more apart from those with a clock (review 44)
    if alike and not pure and go.keys() <= {*alike, *ticking}:
        pure, go = alike, {g: part for g, part in go.items() if g not in alike}
    if len(pure) + len(go) < 2 or not pure:                 # endings that all stand with the clock stay one group (review 43)
        return groups
    return join_sets([g for g in groups if g not in pure and g not in go] + [g - part for g, part in go.items() if g - part]
                     + [frozenset().union(*pure, *go.values())], send)


def rests_apart(view, nodes, groups):
    """A move that does nothing and only needs the turn, `legal(P, stay) :- true(acts(P))`, left with the endings when the turn went, goes to the one group
    with the turn (review 46). Not if a single rule would be left."""
    groups, one_rule = [frozenset(g) for g in groups], _one_rule(nodes)
    ends, legal = ({n.node_id for n in nodes if n.head_kind in kinds} for kinds in (('terminal', 'goal'), ('legal',)))
    for _name, (passes, idle, may) in sorted(turn_rules(view).items()):
        home = [g for g in groups if passes & g and idle <= g and not g & ends]
        go = {g: g & may & legal for g in groups if g & ends and g & may & legal and not one_rule(g - (may & legal))} if len(home) == 1 and idle else {}
        if go:
            groups = [g - go[g] if g in go else g.union(*go.values()) if g == home[0] else g for g in groups]
    return groups


def lone_reason(nodes, groups):
    """A definition alone in a group that only endings ask, `ready :- true(dam(3))`, themselves or through "has won", goes to the one group with endings
    that asks it (review 45)."""
    ends, users, groups = {n.node_id for n in nodes if n.head_kind in ('terminal', 'goal')}, users_in(nodes), [frozenset(g) for g in groups]
    defined = {n.node_id for n in nodes if n.head_kind == 'derived'}
    theirs = set(defined)
    while more := {s for s in theirs if not users[s] or not users[s] <= theirs | ends}:
        theirs -= more
    while True:                                             # a reason of a reason comes after it (review 46)
        into = {}
        for g in groups:
            copied = {s for s in g if len(g) > 1 and any(s in q for q in groups if q != g)}        # "is filled", shown here too, as another group needs it (review 46)
            if len(g - copied) == 1 and g <= defined and (asked := users[next(iter(g - copied))]):
                home = [q for q in groups if q != g and asked & q]
                if len(home) > 1 and g - copied <= theirs:  # also "has won", told by several rules, which has a group of its own
                    home = [q for q in home if q & ends]
                if len(home) == 1 and home[0] & ends:
                    into[g] = home[0]
        if not into:
            return groups
        groups = join_sets(groups, into)


def _asks_a_move(node, acting):
    """Whether a rule asks a move, or a name in `acting`, which does."""
    return any(_has_move(t) for t in _body(node)) or any(c in acting for t in _body(node) for c, _no in _calls(t))


def reasons_join(nodes, groups, view=()):
    """`starving :- true(food(0))`, a definition that only endings ask, themselves or through others, left with what it measures, goes to the one group
    with endings that asks it (review 47). Not if a single rule would be left, nor if the rest asks it or the fact is a clock: "four steps, then the game ends". Rules told through `after`
    are counted as understood (`view`), not as definitions (review 48)."""
    by, users, groups = {n.node_id: n for n in nodes}, users_in(nodes), [frozenset(g) for g in groups]
    ends, one_rule, behind = {s for s, n in by.items() if n.head_kind in ('terminal', 'goal')}, _one_rule(view or nodes), _facts_behind(view or nodes)
    seen = {**by, **{n.node_id: n for n in view}}
    theirs = {s for s, n in by.items() if n.head_kind == 'derived'}
    while more := {s for s in theirs if not users[s] or not users[s] <= theirs | ends}:
        theirs -= more
    acting = set()                                          # names that ask a move, themselves or through others: the distance is no clock if the rowers must pull `together`
    while more := {_head_name(n.raw) for n in nodes if n.head_kind == 'derived' and n.raw[0] == '<=' and _asks_a_move(n, acting)} - acting:
        acting |= more
    while True:                                             # a reason of a reason comes after it
        into = {}
        for g in groups:
            go = g & theirs
            rest = {s for s in g - go if by[s].head_kind not in ('role', 'fact')}
            while more := {s for s in go if {c for t in _body(by[s]) for c, _no in _calls(t)} & {_head_name(by[x].raw) for x in rest if by[x].head_kind == 'derived'}}:
                go, rest = go - more, rest | more           # "the position has come back" is told by the rule that says what a position is
            if not go or g & ends or not rest or one_rule(rest) or all(
                    fluent(seen[s]) and behind(seen[s]) == {fluent(seen[s])} and not _asks_a_move(seen[s], acting) for s in rest):
                continue
            home = [q for q in groups if q & ends and q & set().union(*(users[s] for s in go))]
            if len(home) == 1:
                into[g] = go, home[0]
        if not into:
            return groups
        groups = [g - into[g][0] if g in into else g.union(*(go for go, home in into.values() if home == g)) for g in groups]


def tables_leave(nodes, groups):
    """A table that nothing in the group of the endings asks, `minus(5, 1, 4)`, leaves it: it had come for a number they share, `heap(0)` (review 42)."""
    by, users, out = {n.node_id: n for n in nodes}, users_in(nodes), []
    for g in map(frozenset, groups):
        tables = collections.defaultdict(set)
        for s in g if any(by[s].head_kind in ('terminal', 'goal') for s in g) else ():
            if by[s].head_kind == 'fact' and users[s] and not users[s] & g:
                tables[_head_name(by[s].raw)].add(s)
        apart = [frozenset(t) for t in tables.values() if len(t) > 1]
        out += [g.difference(*apart), *apart]
    return [g for g in out if g]


def join_endings(view, groups):
    """Piece 12: groups of two or more that are mostly `terminal` and `goal` statements and share a helper are one
    group, and it takes in the endings of a group that is mostly other statements, if one of them uses a helper
    that it uses: "a line ends the game" and "a line wins" are one ending, and the definition of a line stays
    apart, whether it stood with a few endings or with most of them. In the second case only what the endings rest on is
    set apart (no move, no state fact; a table only if everything beside it is set apart too), in one piece if a
    definition was spread over groups that are joined, and not if it is a single rule or mere names; also in a group
    that nothing joins, so that it does not matter whether the consensus had the endings together (2026-12-29). A helper without arguments that only endings use (`open`: the board is not full)
    goes with them, and counts as part of the ending in a group with two or more endings. Not if a single statement
    would be left, or if two such groups that share nothing could take them. Of two groups that are both mostly other
    statements, the one with the definition that the endings of both use gets the endings of the other. All decided on the groups as given; read in
    `view`, where a helper that only repeats `true` is none."""
    ends = {n.node_id: n for n in view if n.head_kind in ('terminal', 'goal')}
    groups = [frozenset(g) for g in groups]
    helpers = {n.head_predicate for n in view if n.head_kind == 'derived'}

    by_name = {_head_name(n.raw): n.head_predicate for n in view}
    names = {by_name[a]: {by_name.get(b, b)} for a, b in _mere_names(view)[0].items()}

    read = {n.node_id: n.body_predicates for n in view}

    def uses(g):
        """The helpers that the endings in `g` use, also through the facts that only endings use."""
        out, more = set(), set().union(*(read[s] for s in g & set(ends) | facts(g))) & helpers
        while more:                             # a helper that only names another one: that one is used too
            out |= more
            more = set().union(*(names.get(h, ()) for h in more)) & helpers - out
        return out

    defs, calls = collections.defaultdict(set), {}       # by its own name: a near-copy is another definition here
    for n in view:
        if n.head_kind in ('derived', 'fact'):
            defs[_head_name(n.raw)].add(n)
        calls[n.node_id] = {c for t in (n.raw[2:] if n.raw[0] == '<=' else ()) for c, _no in _calls(t)}

    def facts(g):
        """The definitions in `g` of helpers without arguments that only endings use."""
        out = set()
        for name in set().union(*(calls[s] for s in g & set(ends))) & set(defs):
            of = {n.node_id for n in defs[name]}
            if of <= g and all(n.head_kind == 'derived' and len(_head(n)) == 1 for n in defs[name]) \
                    and {s for s, called in calls.items() if name in called} <= set(ends):
                out |= of
        return out
    def behind(g):
        """The definitions that the endings in `g` rest on, those behind other definitions among them."""
        todo, seen = list(g & set(ends)), set()
        while todo:
            new = calls[todo.pop()] & set(defs) - seen
            seen |= new
            todo += [n.node_id for p in new for n in defs[p]]
        return {n.node_id for p in seen for n in defs[p]}
    homes, rest = [], []
    for g in groups:
        own = g & set(ends)
        (homes if 2 * len(own | (facts(g) if len(own) > 1 else set())) > len(g) > 1 else rest).append(g)
    joined = []                                 # [statements, helpers its endings use]
    for g in homes:
        near = [h for h in joined if h[1] & uses(g)]
        joined = [h for h in joined if h not in near] + [
            [g.union(*(h[0] for h in near)), uses(g).union(*(h[1] for h in near))]]
    out, come = [], []                          # come: (group, what of it joins, its place in `joined`)
    for g in rest:
        go = g & set(ends)
        near = [k for k, h in enumerate(joined) if h[1] & uses(g)] if go else []
        go |= facts(g) if go else set()
        if len(near) == 1 and len(g - go) > 1:
            come.append((g, go, near[0]))
        else:
            out.append(g)
    whole = [h[0].union(*(go for _g, go, k in come if k == i)) for i, h in enumerate(joined)]
    # the list of the players is no part of what an ending rests on; `players_with_setup` finds its place
    listed = {n.node_id for n in view if n.head_kind == 'role'}
    for g, go, k in come:                       # a fact that only the joined endings use, whichever group they were in
        more = go | g & facts(g | whole[k])
        if g - more - listed <= behind(g):                  # nothing but the definition is left: the players are no part of it
            more |= g & listed
        go = more if len(g - more) > 1 else go
        joined[k].append(go)
        out.append(g - go)

    def told(g):
        """The helpers that the endings in `g` use, also through the facts that only endings use."""
        return set().union(*(calls[s] for s in g & set(ends) | facts(g))) & set(defs)
    moves = []                                  # an ending goes to the group that has what its own endings rest on too
    for g in out:
        there = [h for h in out if h != g and h & set(ends) and any({n.node_id for n in defs[p]} <= h for p in told(g) & told(h))]
        if g & set(ends) and len(there) == 1 and len(g - (go := g & set(ends) | facts(g))) > 1:
            moves.append((g, go, there[0]))
    if len({there for _g, _go, there in moves}) == 1 and moves[0][2] not in [g for g, _go, _there in moves]:
        there = moves[0][2]                     # several may go to one place; to different places, there is no telling which comes first
        out = [x for x in out if x != there and x not in [g for g, _go, _t in moves]] + [g - go for g, go, _t in moves] + [
            there.union(*(go for _g, go, _t in moves))]
    one_rule, mere, name = _one_rule(view), _mere_names(view)[1], {n.node_id: _head_name(n.raw) for n in view}
    tables = {n.node_id for of in defs.values() if all(n.head_kind == 'fact' for n in of) for n in of}
    raw = {n.node_id: n.raw for n in view}
    players = sorted({f[1] for f in raw.values() if f[0] == 'role' and len(f) == 2 and isinstance(f[1], str)})

    def two_cases(d):
        """Whether `d` is one rule about the players, read or written as its two cases (review 23)."""
        rules = [raw[s] for s in d - tables]
        return len(players) == 2 and len(rules) == 2 and all(r[0] == '<=' for r in rules) and exchanged(*rules, players)

    for h in joined:
        ending, parts = h[0].union(*h[2:]), [g for g in homes if g <= h[0]]
        apart, keep = [], set(ends) | facts(ending) | listed
        for left in (g - keep for g in parts):
            same = [d for d in apart if {name[s] for s in d} & {name[s] for s in left}]
            apart = [d for d in apart if d not in same] + [left.union(*same)]     # a definition is not cut
        rests = behind(ending)
        apart = [d if d <= rests else d & rests - tables for d in apart]
        apart = [d for d in apart if len(d) > 1 and not d <= mere and not one_rule(d) and not two_cases(d)]
        out += [*apart, ending.difference(*apart)]
    return out


def made(groups, moves, alone=lambda left: len(left) == 1):
    """The ones of `moves`, a list of (statements, index of the group they go to), that are made, all at once, so
    that no order decides. Where moves cannot all be made, the larger set goes and equal ones stay: when two want a
    statement in different groups, and when together they would leave a group with a single statement (then the
    smallest of them stay, until it is left with none or with more than one). A move that stays blocks no other.
    `alone` says what counts as a single statement (`_one_rule`: a rule written in several statements)."""
    moves = list({(frozenset(d), h) for d, h in moves})
    while True:
        now = []
        for size in sorted({len(d) for d, _h in moves}, reverse=True):
            free = [(d, h) for d, h in moves if len(d) == size and not any(d & e and k != h for e, k in now)]
            now += [(d, h) for d, h in free if not any(d & e and k != h for e, k in free)]
        stay = []
        for g, new in zip(groups, _after(groups, now)):
            if new and len(new) < len(g) and alone(new):
                leave = [(d, h) for d, h in now if d & g and not d & new]
                stay += [m for m in leave if len(m[0]) == min(len(d) for d, _h in leave)]
        if not stay:
            return now
        moves = [m for m in moves if m not in stay]


def _after(groups, moves):
    """`groups`, each at its place, once `moves` are made."""
    return [(set(g).difference(*(d for d, h in moves if h != k))).union(*(d for d, h in moves if h == k))
            for k, g in enumerate(groups)]


def fitting(groups, moves):
    """The `moves` that make no group of LARGE statements or more, which would undo its division (`divide`): of the moves
    to a group that together would, those that bring the most statements are left out, until the rest fits. A group
    that is already as large takes what comes."""
    out = []
    for to in sorted({to for _d, to in moves}):
        come = [(d, to) for d, k in moves if k == to]
        while come and len(groups[to]) < LARGE <= len(groups[to].union(*(d for d, _to in come))):
            most = max(len(d - groups[to]) for d, _to in come)
            come = [(d, k) for d, k in come if len(d - groups[to]) < most]
        out += come
    return out


def moved(groups, moves, alone=lambda left: len(left) == 1):
    """`groups` after those of `moves` that can be made together (`made`)."""
    return [frozenset(g) for g in _after(groups, made(groups, moves, alone)) if g]


def _to_their_users(view, groups):
    """One round of `with_their_users`, decided on the groups as given."""
    from lgref.identify import v2
    keys, groups = v2.rule_keys(view, exclusions=True, parts=True), [frozenset(g) for g in groups]
    by, defs = {n.node_id: n for n in view}, collections.defaultdict(set)
    for n in view:
        if n.head_kind in ('derived', 'fact') and n.head_predicate and n.head_predicate != 'sees':
            defs[n.head_predicate].add(n.node_id)
    users = collections.defaultdict(set)
    for n in view:
        for name in n.body_predicates:
            users[name].add(n.node_id)
    name_of = {s: name for name, d in defs.items() for s in d}
    helper = {s for s in name_of if by[s].head_kind == 'derived'}
    idle = set()                                # helpers used by nothing, such as aliases the reading sees through
    while True:
        more = {s for s in helper if not users[name_of[s]] - defs[name_of[s]] - idle}
        if more == idle:
            break
        idle = more
    moves = []
    for k, g in enumerate(groups):           # the parts of g that calls and state facts connect, tables aside
        live = [s for s in sorted(g) if s in by and by[s].head_kind != 'fact']
        up = {s: s for s in live}

        def find(s):
            while up[s] != s:
                s = up[s]
            return s
        sets, free = collections.defaultdict(set), {s: any_fluent(by[s]) for s in live}
        for s in live:
            for f in by[s].fluents_written:
                sets[f].add(s)
        sets_any = {s for s in live if free[s][0]}
        for s in live:
            near = set().union(*(defs[c] for c in by[s].body_predicates if c in defs)) & set(live)
            near = near.union(*(sets[f] for f in by[s].fluents_read))
            if by[s].fluents_read or free[s][1]:
                near = near.union(sets_any, *(sets.values() if free[s][1] else ()))
            if s in name_of:
                near |= defs[name_of[s]] & set(live)
            for t in near:
                a, b = sorted((find(s), find(t)))
                up[b] = a
        parts = collections.defaultdict(set)
        for s in live:
            parts[find(s)].add(s)
        for part in parts.values():
            whole = g - idle <= part
            if not part <= helper or any(s in keys for s in part):
                continue
            defined = set().union(*(defs[name_of[s]] for s in part))        # wherever they are
            use = set().union(*(users[name_of[s]] for s in part)) - defined - idle
            if whole and not (len(use) == 1 and all(s in helper and len(by[s].raw) == 3
                                                    and by[s].raw[2][0] not in ('not', 'or', 'and') for s in use)):
                continue
            to = [h for h, q in enumerate(groups) if use and use <= q]
            if len(to) == 1 and to[0] != k and not any(s in keys for s in defined) \
                    and not any(q - idle and q - idle <= defined and not (whole and q == g) for q in groups):
                moves.append((defined, to[0], use))
    return moved(groups, _following(groups, moves))


def _following(groups, moves):
    """`moves`, a list of (helpers, index of the group of their users, those users), as (helpers, group): helpers whose
    users all move in the same round go where these go. Given up are a move that cannot be made once others follow it,
    and moves that follow each other in a circle (not the ones that only follow a move of the circle)."""
    while True:
        first = made(groups, [(d, h) for d, h, _use in moves])
        ends, seen = {(frozenset(d), h): h for d, h, _use in moves}, []
        while ends not in seen:
            seen.append(ends)
            goes = collections.defaultdict(set)
            for m in first:
                for s in m[0]:
                    goes[s].add(ends[m])
            at = collections.defaultdict(set)
            for d, h, use in moves:
                at[(frozenset(d), h)].update(*(goes.get(s, {h}) for s in use))
            ends = {m: min(to) if len(to) == 1 else m[1] for m, to in at.items()}
        circle = seen[seen.index(ends):]
        lost = [m for m in ends if len({e[m] for e in circle}) > 1]
        if lost:
            after = {(frozenset(d), h): {m for m in first if m[0] & use} for d, h, use in moves}

            def reached(m):
                out, stack = set(), [m]
                while stack:
                    for x in after[stack.pop()] - out:
                        out.add(x)
                        stack.append(x)
                return out
            lost = [m for m in lost if m in reached(m)] or lost
        if not lost:
            last = made(groups, [(d, h) for (d, _h), h in ends.items()])
            lost = [m for m in first if (m[0], ends[m]) not in last]
            if not lost:
                return last
        moves = [(d, h, use) for d, h, use in moves if (frozenset(d), h) not in lost]


def with_their_users(view, groups):
    """Piece 13: helpers go where they are used. A connected set of helper definitions (they call each other, or
    one sets a state fact another reads) that the rest of its group neither uses nor serves goes to the one group
    that holds all its users: what "one step in a direction" means belongs with the moves, not with the score it
    was grouped with. The facts of a table are no company, nor is a helper that nothing uses, such as an alias the
    reading sees through: a calculation beside the numbers it uses goes to its users, the numbers stay. A
    definition that is a whole group stays, and so does a set with a statement about a single move, unless all that uses
    it is one helper's rule that has no other condition: a count belongs with the one line that reads its last value
    off (2026-12-27). No single statement is left. Each round is decided on the groups as given, and rounds follow until nothing changes, or
    until a grouping comes back."""
    seen = []
    while set(groups) not in seen:
        seen.append(set(groups))
        groups = _to_their_users(view, groups)
    return groups


def place_endings(nodes, groups):
    """Piece 12: a lone `terminal` or `goal` statement joins the one group of two or more that holds such
    statements, if one of them reads a fluent it reads: the pile is empty, so the game is over and the player who
    emptied it wins. Otherwise it is left to `v23_lone.place_lone`. All decided on the groups as given."""
    from lgref.identify import v23_lone
    ends = {n.node_id for n in nodes if n.head_kind in ('terminal', 'goal')}
    groups, reads = [frozenset(g) for g in groups], v23_lone.Flow(nodes).reads
    homes = [g for g in groups if len(g) > 1 and g & ends]
    if len(homes) != 1:
        return groups
    lone = {s for g in groups if len(g) == 1 for s in g & ends
            if any(reads.get(s, set()) & reads.get(e, set()) for e in homes[0] & ends)}
    return [g | lone if g == homes[0] else g for g in groups if not (len(g) == 1 and g <= lone)]


def _head(node):
    """A statement's conclusion as a tuple: its name, then its arguments."""
    head = node.raw[1] if isinstance(node.raw, tuple) and node.raw[0] == '<=' else node.raw
    return head if isinstance(head, tuple) else (head,)


def place_state_helpers(view, groups):
    """Piece 12: a fluent all of whose `next` rules are in one group about no move, and whose readers outside it
    are all helpers without arguments whose own conditions read no other fluent, takes those
    helper definitions in: `repeated` is one fact about the record of seen positions, so it belongs with the
    rules that keep the record, not with the ending that uses it. A helper with an argument says something about
    a player or a thing (`ahead(P)` compares scores, and belongs to winning) and stays. So does one whose group
    would keep a single statement, or that is in several groups. Copies move together. Decided on the groups as
    given; read in `view`."""
    from lgref.identify import v2
    keys, groups = v2.rule_keys(view, exclusions=True, parts=True), [set(g) for g in groups]
    where, defs = collections.defaultdict(set), collections.defaultdict(set)
    reads, writes = collections.defaultdict(set), collections.defaultdict(set)
    for k, g in enumerate(groups):
        for s in g:
            where[s].add(k)
    named = {f for n in view for f in n.fluents_written}
    free = {n.node_id: any_fluent(n) for n in view}
    for n in view:
        for f in named if free[n.node_id][1] else n.fluents_read:
            reads[f].add(n.node_id)
        sets = n.fluents_written if n.head_kind != 'fluent_init' else ()
        for f in named if free[n.node_id][0] else sets:
            writes[f].add(n.node_id)
        if n.head_kind == 'derived' and n.head_predicate:
            defs[n.head_predicate].add(n.node_id)
    by, moves = {n.node_id: n for n in view}, []
    of = {s: name for name, d in defs.items() for s in d}
    for f in sorted(writes):
        at = set().union(*(where[s] for s in writes[f]))
        outside = {s for s in reads[f] if where[s] != at}
        if len(at) != 1 or not outside or not outside <= set(of):
            continue
        (home,) = at
        members = set().union(*(defs[of[s]] for s in outside))
        if any(s in keys for s in groups[home] | members) or any(
                len(_head(by[s])) > 1 or by[s].fluents_written or free[s][1] or not by[s].fluents_read <= {f}
                or len(where[s]) != 1 for s in members):
            continue
        moves.append((members, home))
    while True:
        after = [set(g) for g in groups]
        for members, _home in moves:
            for g in after:
                g -= members
        for members, home in moves:
            after[home] |= members
        alone = {k for k, g in enumerate(after) if len(g) == 1 and len(groups[k]) > 1}
        kept = [m for m in moves if not any(k in alone for s in m[0] for k in where[s])]
        if len(kept) == len(moves):
            break
        moves = kept                            # all that together would leave one statement behind stay
    groups = after
    return [frozenset(g) for g in groups if g]


def place_waiting(nodes, view, groups):
    """Piece 12: a `legal` rule whose move no statement reads, in a group about one other move that some
    statement reads, goes to the one group that changes a fluent it reads; it stays if there are none or
    several. The moves are read in `view` (the reading the grouping used), the fluents in `nodes`. All
    decided on the groups as given."""
    from lgref.identify import v2, v23_lone
    keys, flow = v2.rule_keys(view, exclusions=True, parts=True), v23_lone.Flow(nodes)
    effects = set().union(*(n.actions_read for n in view))
    groups, moves = [set(g) for g in groups], []
    for n in view:
        s = n.node_id
        if n.head_kind != 'legal' or not n.action_type or n.action_type in effects:
            continue
        home = [k for k, g in enumerate(groups) if s in g]
        if len(home) != 1:
            continue
        others = {keys[x][0] for x in groups[home[0]] if x != s and x in keys}
        writers = [k for k, g in enumerate(groups) if k != home[0]
                   and any(flow.writes.get(x, set()) & flow.reads.get(s, set()) for x in g)]
        if len(others) == 1 and others & effects and len(writers) == 1:
            moves.append((s, home[0], writers[0]))
    for s, old, new in moves:
        groups[old].discard(s)
        groups[new].add(s)
    return [frozenset(g) for g in groups if g]


def whole_table(name, subjects, owner, nodes):
    """Piece 12: helper `name` has one statement for each of `subjects`; some statement uses it; and no
    statement that uses it, directly or through other helpers, permits or reads a move those subjects belong
    to (`owner`: subject -> its moves). A table nothing uses gives no sign of whose it is: split as before."""
    if len(set(subjects)) < len(subjects):
        return False
    moves = set().union(*(owner[p] for p in subjects))
    reach, used = {name}, False
    while True:
        users = [n for n in nodes if n.body_predicates & reach and n.head_predicate != name]
        used = used or bool(users)
        if any(moves & (set(n.actions_read) | ({n.action_type} if n.head_kind == 'legal' else set())) for n in users):
            return False
        more = {n.head_predicate for n in users if n.head_kind == 'derived' and n.head_predicate} - reach
        if not more:
            return used
        reach |= more


def serve(nodes, groups):
    """Piece 17: helpers that exist only for one rule go to it.
    (a) A near-copy, which is another relation with an argument more, whose original has users of its own goes to
    the one group its chain of users ends in ("occupied, but for one square" belongs with the only check that takes a
    piece off the board, not with "occupied"). An original that nothing uses goes to its near-copy.
    (b) A whole helper that one other relation uses (all `next` rules count as one, and all `legal` rules), and only
    under `not`, with no more rules than deny it, whose users all lie in one other group, joins them: the
    description needs a name to say `not` of several cases.
    Each round is decided on the groups as given; rounds follow until nothing changes or a grouping comes back."""
    from lgref.identify import clauses
    head, (defs, use, denied) = {}, (collections.defaultdict(set) for _ in range(3))
    size = collections.Counter()                # rules of a helper, its facts left out
    for n in nodes:
        rule = n.raw[0] == '<='
        name, s = _head_name(n.raw), n.node_id
        head[s] = name
        defs[name].add(s)
        size[name] += rule
    for s, called in _uses(nodes).items():
        for c, no in called:
            (denied if no else use)[c].add(s)
    alias = clauses.detect_predicate_aliases([n.raw for n in nodes])
    helper = {_head_name(n.raw) for n in nodes if n.head_kind == 'derived' and n.head_predicate != 'sees'}
    copies = {s for a in alias for s in defs[a]}
    every = lambda name: (use[name] | denied[name]) - defs[name]
    ends = {}                                   # near-copy: the users its chain of users ends in
    for v, base in alias.items():
        if every(base) - copies:
            seen, todo, ends[v] = {v}, [v], set()
            while todo:
                for s in every(todo.pop()):
                    if head[s] not in alias:
                        ends[v].add(s)
                    elif head[s] not in seen:
                        seen.add(head[s])
                        todo.append(head[s])
        elif base in helper and not every(base) and every(v) - defs[base]:
            ends.setdefault(base, set()).update(defs[v])     # nothing uses the original any more: it goes to the copy
            # that is used, or, if several are, to the group that has them all
    cases = {h: denied[h] - defs[h] for h in helper - set(alias) if size[h] and denied[h] and not use[h] - defs[h]
             and len({head[s] for s in denied[h] - defs[h]}) == 1 and size[h] <= len(denied[h] - defs[h])}
    groups, seen, one_rule = [frozenset(g) for g in groups], [], _one_rule(nodes)
    while set(groups) not in seen:
        seen.append(set(groups))
        moves = []
        for name, users in [*ends.items(), *cases.items()]:
            to = [k for k, g in enumerate(groups) if users & g]
            whole = name in ends or any(defs[name] <= g for g in groups)
            if len(to) == 1 and users <= groups[to[0]] and whole and not defs[name] <= groups[to[0]]:
                moves.append((defs[name], to[0]))
        groups = moved(groups, moves, one_rule)
    return groups


def _defines(node):
    """What a statement is a case of: one state fact's `next` or `init` rules, one kind of move, or one relation. Rules
    about any fact, or any move, whatever (`next(F) :- ...`) are cases of one definition: a variable's name says
    nothing."""
    name, last = _head_name(node.raw), _head(node)[-1]
    if name not in ('next', 'init', 'legal') or len(_head(node)) == 1:
        return name, None
    last = last[0] if isinstance(last, tuple) else last
    return name, '?' if _var(last) else last


def _single_tables(forms):
    """The tables of single things in `forms`: relations given by facts with one argument only (`file(a)`, `file(b)`)."""
    single = collections.defaultdict(set)
    for f in forms:
        head, body = (f[1], f[2:]) if f[0] == '<=' else (f, ())
        if isinstance(head, tuple):
            single[head[0]].add(not body and len(head) == 2 and not _variables(head, set()))
    return {name for name, kinds in single.items() if kinds == {True}} - {'init'}


def _names_range(goal, tables):
    """Whether a condition is a table of single things about a variable: `file(F)`, not `file(a)` or `file(sq(X))`."""
    return isinstance(goal, tuple) and goal[0] in tables and isinstance(goal[1], str) and _var(goal[1])


def _gives(goal):
    """The variables a condition gives a value: every branch of an `or` must, and `~` and `distinct` give none."""
    if goal[0] == 'or':
        return set.intersection(*map(_gives, goal[1:])) if len(goal) > 1 else set()
    if goal[0] == 'and':
        return set().union(*map(_gives, goal[1:]))
    return set() if goal[0] in ('not', 'distinct') else _variables(goal, set())


def conditioned(forms):
    """For each statement, whether it is a rule with a condition, for the shares of WRITTEN_OUT and NAMED. A condition
    that only says what a variable can be is none: `rook_step(F, 1, F, 2, n) :- file(F)` is a fact for every file, written
    so because valid GDL gives each variable a range (2026-12-27, #663)."""
    tables = _single_tables(forms)
    return [f[0] == '<=' and any(not _names_range(g, tables) for g in f[2:])
            for f in forms]


def range_tables(nodes):
    """{statement: the tables it uses only to name the range of a variable}: a table of single things (`file(a)`, `file(b)`,
    ...) about a variable that no other positive condition has. `empty(F, R) :- file(F) & rank(R) & ~occupied(F, R)`
    says nothing about files: valid GDL must say what F can be (#663)."""
    forms = {n.node_id: n.raw for n in nodes}
    tables = _single_tables(forms.values()) - {'role', 'r:role'}
    out = {}
    for s, f in forms.items():
        body = f[2:] if f[0] == '<=' else ()
        only = [g for g in body if _names_range(g, tables) and not any(g[1] in _gives(x) for x in body if x is not g)]
        if only and len(only) < len(body):
            named = {g[0] for g in only} - _atoms_in([x for x in body if not any(x is g for g in only)], set())
            if named:
                out[s] = named
    return out


def _until(node, defs):
    """What ends the fact this `next` rule sets, if the rule only keeps it: the helpers, facts and moves it denies. None for any other rule. A
    condition may stand in a helper with one rule, if the fact names no variable."""
    said, goals = node.raw[1][1], list(node.raw[2:])
    if ('true', said) not in goals and not any(_var(x) for x in ([said] if isinstance(said, str) else said[1:])
                                               if isinstance(x, str)):
        for g in node.raw[2:]:
            of = defs.get(_head_name(('<=', g)), ()) if g[0] != 'not' else ()
            if len(of) == 1 and ('true', said) in of[0].raw[2:]:
                goals = [x for x in goals if x != g] + list(of[0].raw[2:])
    if ('true', said) not in goals:
        return None

    def what(t):
        """`stone_moved`; for `does(P, push(X))` and `true(flood)` also which move or fact, and a player the rule names."""
        inner = t[-1] if t[0] in ('true', 'does') and isinstance(t, tuple) else None
        if inner is None:
            return _head_name(('<=', t))
        who = t[1] if t[0] == 'does' and len(t) == 3 and not _var(str(t[1])) else ''
        return t[0], who, inner if isinstance(inner, str) else inner[0]
    return frozenset(what(g[1]) for g in goals if g[0] == 'not')


def carried(view):
    """{effect: the statements of the one helper that says when it happens}: `next(F) :- why(X)`, where nothing else uses `why`, is one
    rule in two statements (2026-12-30)."""
    written = {n.node_id: getattr(n, 'original_raw', n.raw) for n in view}    # `why` may be read as a `next` rule itself
    defs, users, out = collections.defaultdict(set), collections.defaultdict(set), {}
    for s, raw in written.items():
        if raw[0] == '<=':
            defs[_head_name(raw)].add(s)
            for t in raw[2:]:
                for c, _no in _calls(t):
                    users[c].add(s)
    for s, raw in written.items():
        if raw[0] == '<=' and len(raw) == 3 and _head_name(raw) == 'next' and raw[2][0] not in ('not', 'true', 'does'):
            name = raw[2] if isinstance(raw[2], str) else raw[2][0]
            if defs.get(name) and users[name] == {s}:
                out[s] = defs[name]
    return out


def with_carriers(view, before, after):
    """`after`, where each effect and the helper that says when it happens (`carried`) are together if they were in `before`: a step
    that moves the effect takes the helper along."""
    after = [set(g) for g in after]
    for s, why in carried(view).items():
        now = [g for g in after if s in g]
        if len(now) == 1 and any({s} | why <= set(g) for g in before) and not why <= now[0]:
            for g in after:
                g -= why
            now[0] |= why
    return [frozenset(g) for g in after if g]


def one_per_memory(view, groups):
    """What the game remembers is one rule for each fact (the user, 2026-12-30): a group that does nothing but keep several facts is
    one group for each of them, with the helpers it uses. That the boulder rests after it moved, where it stood before, and
    that it has not moved yet can each be changed alone, as whether a queen is royal and what she moves like. Facts stay together
    if a rule for one asks for the other, also through a helper, and so do facts that nothing sets and that the same things
    end: that the boulder has not moved, and that it stands between the squares. A fact left with one rule brings the rules that set it,
    if they stand in one other group and leave no single rule there. Not a group about a move, one with a rule that keeps no
    fact, or one that would leave a single rule alone."""
    by, groups = {n.node_id: n for n in view}, [frozenset(g) for g in groups]
    behind, one_rule, users = _facts_behind(view), _one_rule(view), users_in(view)
    sets, defs = {n.node_id: fluent(n) for n in view if n.raw[0] == '<='}, collections.defaultdict(set)
    rules, said = collections.defaultdict(set), collections.defaultdict(list)
    for n in view:
        if n.head_kind == 'derived':
            defs[n.head_predicate].add(n.node_id)
        said[_head_name(getattr(n, 'original_raw', n.raw))].append(n)     # also a helper read as a `next` rule
        if sets.get(n.node_id):
            rules[sets[n.node_id]].add(n.node_id)
    # `next(F) :- why(X)` and `why`, itself read as a `next` rule, are one rule: the first says nothing of its own
    carries = carried(view)
    handed = set().union(*handed_on(view, {n.node_id for n in view if sets.get(n.node_id) and any(
        c[0] in ('true', 'does') for c in n.raw[2:])}).values())
    for g in list(groups):
        if not all(s in by for s in g):
            continue
        kept = {s for s in g if sets.get(s)}
        names, helpers = {sets[s] for s in kept}, g - kept
        ends = {f: {_until(by[s], said) for s in rules[f] - handed} for f in names}
        whys = {s: carries[s] & g for s in kept if carries.get(s)}      # read inside their rule already, so nothing asks for them
        if len(names) < 2 or any(by[s].head_kind != 'derived' or not users[s] & g for s in helpers.difference(*whys.values())) \
                or any(by[s].actions_read and _reads_move_plainly(by[s]) for s in kept) \
                or not any(_until(by[s], said) is not None for s in kept):
            continue
        part = {f: {f} for f in names}

        def join(a, b):
            both = part[a] | part[b]
            for f in both:
                part[f] = both
        for s in kept:
            for f in behind(by[s]) & names:
                join(sets[s], f)
        for a, b in itertools.combinations(sorted(names), 2):
            if ends[a] == ends[b] and len(ends[a]) == 1 and None not in ends[a] and ends[a] != {frozenset()}:
                join(a, b)
        parts = {frozenset(p): None for p in part.values()}
        if len(parts) < 2:
            continue
        pieces = []
        for of in sorted(parts, key=sorted):
            piece, todo = set(), [s for s in kept if sets[s] in of]
            while todo:
                s = todo.pop()
                if s not in piece:
                    piece.add(s)
                    todo += [d for name in by[s].body_predicates for d in defs.get(name, ()) if d in g] + list(whys.get(s, ()))
            pieces.append((of, piece))
        rest = [q for q in groups if q != g]
        for of, piece in pieces:
            there = [k for k, q in enumerate(rest) if any(sets.get(s) in of for s in q)]
            if len(piece & kept - handed) == 1 and len(there) == 1:
                go = {s for s in rest[there[0]] if sets.get(s) in of}
                while more := {s for s in rest[there[0]] - go if by[s].head_kind == 'derived' and users[s] and users[s] <= piece | go}:
                    go |= more                              # a definition that only they use
                left = rest[there[0]] - go
                if left and not one_rule(left):
                    piece |= go
                    rest[there[0]] = left
        if any(len(piece) == 1 for _of, piece in pieces):
            continue
        groups = rest + [frozenset(piece) for _of, piece in pieces]
    return groups


def records_home(view, groups):
    """A fact that is recorded alike in one place is one rule (the user, 2026-12-30): a rule that sets it elsewhere, in the group of one move,
    goes to the group that has more than half of the fact's rules, if it asks for the same facts as a rule there, itself or
    through helpers. Which pieces were captured is noted by every move that captures, also by the boulder's. A queen that is
    promoted and gets a new form is another matter: the form comes from the move, not from what she was. Not from the group that keeps the fact to a group about a move."""
    groups, rules = [frozenset(g) for g in groups], collections.defaultdict(list)
    for n in view:
        if n.raw[0] == '<=' and fluent(n):
            rules[fluent(n)].append(n)
    moves = []
    allowed, behind = {n.node_id for n in view if n.head_kind == 'legal'}, _facts_behind(view)
    for f, those in rules.items():
        ids = {n.node_id for n in those}
        home = [k for k, g in enumerate(groups) if 2 * len(ids & g) > len(ids)]
        if len(home) != 1 or ids <= groups[home[0]] or groups[home[0]] & allowed:
            continue
        asks = {n.node_id: frozenset(behind(n)) - {f} for n in those}
        alike = {asks[s] for s in ids & groups[home[0]]} - {frozenset()}
        for g in groups:
            go = {s for s in ids & g if asks[s] in alike}
            if go and g is not groups[home[0]]:
                moves.append((go, home[0]))
    return moved(groups, moves, _one_rule(view))


def bans_apart(view, groups):
    """What was moved, noted only in some case and only to forbid it later, is a rule of its own (2026-12-30): a square that turned out
    to be taken may not be tried again. All rules that set or keep such a fact form a group: every other rule that asks for it
    denies it, also through helpers; each rule that sets it takes a term of the fact out of the move, itself or through a helper, as
    `tried(P, X)` does from `mark(X)`; and one of them asks for another fact than whose turn it is. What every such move
    leaves behind is what the move does: a stone that is taken is gone, a square that is marked is filled (review 35). A fact that
    only notes that a move was made, `celebrated(P)`, belongs to the move too: once in a game is how often it may be made. Two
    rules or more, and not if a single rule would be left. A group that holds nothing but the fact and helpers stays as it is."""
    groups, one_rule = [frozenset(g) for g in groups], _one_rule(view)
    rules, asked = collections.defaultdict(list), collections.defaultdict(set)
    helpers, called = collections.defaultdict(set), collections.defaultdict(set)
    for n in view:
        if n.raw[0] == '<=' and fluent(n):
            rules[fluent(n)].append(n)
        name = _head_name(n.raw) if n.head_kind == 'derived' else None
        for f, no in _states_read(n.raw[2:]) if n.raw[0] == '<=' else ():
            if fluent(n) != f:
                (helpers[f].add((name, no)) if name else asked[f].add(no))
        for c, no in (x for t in n.raw[2:] for x in _calls(t)) if n.raw[0] == '<=' else ():
            if c != name:
                called[c].add((name, no))

    def only_denied(f):
        """Whether every rule that asks for the fact, but its own, denies it in the end."""
        found, todo, seen = set(asked[f]), list(helpers[f]), set()
        while todo:
            name, no = todo.pop()
            if (name, no) not in seen:
                seen.add((name, no))
                for user, denied in called[name]:
                    if user:
                        todo.append((user, no or denied))
                    else:
                        found.add(no or denied)
        return found == {True}

    behind, turns = _facts_behind(view), set(turn_rules(view))
    from_move, rules_of = {}, collections.defaultdict(list)     # {helper: the places it always takes out of the move}
    for n in view:
        if n.head_kind == 'derived':
            rules_of[_head_name(n.raw)].append(n.raw)
    for name, those in rules_of.items():
        places = None
        for raw in those:
            head = raw[1] if raw[0] == '<=' else raw
            got = set().union(*(_variables(g[2][1:], set()) for g in raw[2:] if g[0] == 'does' and isinstance(g[2], tuple))) \
                if raw[0] == '<=' else set()
            here = {k for k, x in enumerate(head[1:]) if x in got} if isinstance(head, tuple) else set()
            places = here if places is None else places & here
        if places:
            from_move[name] = places

    def of_the_move(n):
        """Whether the fact takes a term out of the move, or the rule only keeps it (None)."""
        said = n.raw[1][1]
        if ('true', said) in n.raw[2:]:
            return None
        inside = set()
        for g in n.raw[2:]:
            if g[0] == 'does' and isinstance(g[2], tuple):
                inside |= _variables(g[2][1:], set())
            for k, x in enumerate(g[1:] if isinstance(g, tuple) and g[0] in from_move else ()):
                if k in from_move[g[0]] and isinstance(x, str) and _var(x):
                    inside.add(x)
        return bool(inside & _variables(said, set()))
    for f in sorted(rules):
        go = frozenset(n.node_id for n in rules[f])
        plain = {n.node_id for n in rules[f] if any(g[0] in ('does', 'true') for g in n.raw[2:])}
        handed = set().union(*handed_on(view, plain).values())      # `next(tried(P, X)) :- new_try(P, X)` says nothing of its own
        kinds = {of_the_move(n) for n in rules[f] if n.node_id not in handed}
        home = [g for g in groups if g & go]
        if len(go) < 2 or True not in kinds or False in kinds or not only_denied(f):
            continue
        if not any(behind(n) - {f} - turns for n in rules[f]):
            continue                                        # what every such move leaves is what the move does: the stone is gone
        if len(home) == 1 and all(n.head_kind == 'derived' or n.node_id in go for n in view if n.node_id in home[0]):
            continue
        if not any(g - go and one_rule(g - go) for g in home):
            groups = [g - go for g in groups if g - go] + [go]
    return groups


def definition_home(view, groups):
    """A definition split between groups comes together where everything that uses it is (2026-12-30): the cards on the table and the
    card being played are both `inplay`, which only "who wins the trick" asks; the second stood with playing a card. With the rules go
    the helpers that only they use. Not a helper that is only denied by what stays as it was, also through other helpers (`changed`,
    the bookkeeping of each move), nor one that only `next` rules ask, which says what each move leaves behind, nor one
    with a rule shown in two groups; and not if a single rule would be left. Refused: to the group with more than
    half of the rules, wherever it is used (`crash` of light_cycles_3p; two rewordings of it fell by .045 and .015)."""
    groups, one_rule = [frozenset(g) for g in groups], _one_rule(view)
    defs, users, asked, within = collections.defaultdict(set), collections.defaultdict(set), set(), collections.defaultdict(set)

    def keeps(n):
        """`next(F) :- true(F) & ~changed(F)`: what nothing changed stays."""
        return n.raw[1][0] == 'next' and ('true', n.raw[1][1]) in n.raw[2:]
    for n in view:
        name = _head_name(n.raw) if n.head_kind == 'derived' else None
        if name:
            defs[name].add(n.node_id)
        for c, no in (x for t in n.raw[2:] for x in _calls(t)) if n.raw[0] == '<=' else ():
            if c != name:
                users[c].add(n.node_id)
                if not (no and keeps(n)):
                    if name:
                        within[name].add(c)
                    else:
                        asked.add(c)
    while more := set().union(*(within[c] for c in asked)) - asked:     # a helper asks only if it is asked itself: `stirs :- left`
        asked |= more
    facts = {_head_name(n.raw) for n in view if n.raw[0] != '<='}
    effects = {n.node_id for n in view if n.raw[0] == '<=' and _head_name(n.raw) == 'next'}
    moves = []
    for name in sorted(set(defs) & asked - facts):
        parts = [(k, g & defs[name]) for k, g in enumerate(groups) if g & defs[name]]
        if len(parts) < 2 or sum(len(part) for _k, part in parts) != len(defs[name]) or users[name] <= effects:
            continue
        to = [k for k, _part in parts if users[name] <= groups[k]]
        if len(to) != 1:
            continue
        for k, part in parts:
            if k != to[0]:
                go, more = set(part), True
                while more:
                    more = set().union(*(d for c, d in defs.items() if d <= groups[k] and not d <= go
                                         and c not in facts and users[c] and users[c] <= go))
                    go |= more
                moves.append((frozenset(go), to[0]))
    return moved(groups, moves, one_rule)


def shared_by_two(view, groups):
    """A helper that nothing in its group uses, and that two other groups use equally often, does not stay where it happens to stand
    (2026-12-30): with two statements or more, its own parts counted but no mere name, it is a group of its own, as a table two
    rules need is (`strangers_home`); a single one goes to the smaller of the two, helpers not counted, of which it is the larger
    part. What a pawn may become stood with the record of captured pieces; promoting and promoting by manipulation both ask for it.
    What only it uses goes along. If the two are equally large it stays, as it does if a single statement would be left, if it uses
    a helper there that others need too, if it has no arguments and reads what its group records, or if a statement asks it together
    with another definition of its group (a capture asks `occupied` and `moved`) and the smaller of the two has a rule of its own."""
    groups, by = [frozenset(g) for g in groups], {n.node_id: n for n in view}
    helpers, mere = set().union(*carried(view).values()), _mere_names(view)[1]
    defs, users, asks = collections.defaultdict(set), collections.defaultdict(set), collections.defaultdict(set)
    for n in view:
        if n.head_kind in ('derived', 'fact'):
            defs[_head_name(n.raw)].add(n.node_id)
        for c, _no in (x for t in n.raw[2:] for x in _calls(t)) if n.raw[0] == '<=' else ():
            users[c].add(n.node_id)
            asks[n.node_id].add(c)
    moves, alone = [], []
    for name in sorted(defs):
        d, home = defs[name], [k for k, g in enumerate(groups) if g & defs[name]]
        asking = users[name] - d
        if len(home) != 1 or any(by[s].raw[0] != '<=' for s in d) or asking & groups[home[0]]:
            continue
        there = [k for k, g in enumerate(groups) if g & asking]
        if len(there) != 2 or len({len(groups[k] & asking) for k in there}) != 1 or groups[there[0]] & groups[there[1]] & asking:
            continue
        if all(len(_head(by[s])) == 1 for s in d) and set().union(*(by[s].fluents_read for s in d)) & set().union(
                *(by[s].fluents_written for s in groups[home[0]] if s in by)):
            continue
        go = set(d)
        while more := set().union(*(defs[c] for s in go for c in asks[s] if defs[c] <= groups[home[0]] and users[c] <= go | defs[c])) - go:
            go |= more
        d = go
        if d == groups[home[0]] or any(
                defs[c] & groups[home[0]] - d and any(by[x].raw[0] == '<=' for x in defs[c]) for s in d for c in asks[s]):
            continue
        if len(d - mere) > 1:
            alone.append(frozenset(d))
        else:
            # a condition written as a helper of its own must not make a group larger
            size = {k: sum(_head_name(getattr(by[s], 'original_raw', by[s].raw)) in ('next', 'legal', 'goal', 'terminal', 'init', 'sees')
                           for s in groups[k] if s in by) for k in there}
            to, beside = min(there, key=size.get), {c for c in defs if defs[c] & groups[home[0]] - d}
            # what asks it asks its neighbour too: no stranger there, and only a group without a rule of its own takes it
            if size[there[0]] != size[there[1]] and not (size[to] and any(asks[u] & beside for u in asking)):
                moves.append((frozenset(d), to))
    for d in alone:                                          # an empty place for each, so that all go at once
        groups.append(frozenset())
        moves.append((d, len(groups) - 1))
    return moved(groups, moves, lambda left: len(left) == 1 or len(left - helpers) == 1)


def endings_again(view, groups):
    """The last part of `join_endings` once more, after the helpers have found their places (2026-12-30): the endings of a group go
    to the one other group with endings that holds the definition both rest on. "The game ends when someone has lost" stood with
    the repetition rule, and `lost` came to "who has lost gets nothing" only later. With them go the helpers without arguments that only
    endings use (`decided`). Not if a single rule would be left: "has fallen", noted for the payoffs alone, also where a helper says when."""
    groups, ends = [frozenset(g) for g in groups], {n.node_id for n in view if n.head_kind in ('terminal', 'goal')}
    one_rule, helpers = _one_rule(view), set().union(*carried(view).values())
    defs, calls = collections.defaultdict(set), {}
    for n in view:
        if n.head_kind == 'derived':
            defs[_head_name(n.raw)].add(n.node_id)
        calls[n.node_id] = {c for t in (n.raw[2:] if n.raw[0] == '<=' else ()) for c, _no in _calls(t)}
    bare = {_head_name(n.raw) for n in view if n.head_kind == 'derived' and len(_head(n)) == 1}

    def with_facts(g):
        go = g & ends
        for name in set().union(*(calls[s] for s in go)) & bare:
            if defs[name] <= g and {s for s, called in calls.items() if name in called} <= ends:
                go |= defs[name]
        return go

    def told(go):
        return set().union(*(calls[s] for s in go)) & set(defs)
    those = [k for k, g in enumerate(groups) if g & ends]
    if len(those) != 2:
        return groups
    a, b = those
    asked = {k: told(with_facts(groups[k])) for k in those}
    both = asked[a] & asked[b]
    holds = {k: {n for n in both if defs[n] <= groups[k]} for k in those}
    if bool(holds[a]) == bool(holds[b]):                    # no common definition, or one in each: there is no telling which way
        return groups
    to, frm = (a, b) if holds[a] else (b, a)
    defined = set().union(*defs.values()) - ends             # a definition that happens to stand there is no second rule
    return moved(groups, [(with_facts(groups[frm]), to)],
                 lambda left: one_rule(left) or one_rule(left - helpers) or len(left - defined) == 1)


def lone_records(nodes, groups):
    """Piece 26: a `next` rule alone in its group, whose fluent only one group reads, joins that group: "remember the last
    move" belongs with "no move may be repeated", also if that is a single statement so far. The other way round, a lone
    statement goes to the group that changes what it reads, is `v23_lone.place_lone`. A rule that reads any fact
    whatever, such as `next(F) :- true(F) & ~gone(F)`, says nothing about this one and does not count as a reader.
    Decided on the groups as given: where several join, all that hang together are one group."""
    by, groups = {n.node_id: n for n in nodes}, [frozenset(g) for g in groups]
    join = {}
    for k, g in enumerate(groups):
        (s, *more) = g
        if not more and s in by and by[s].head_kind == 'fluent_write':
            to = [h for h, x in enumerate(groups) if h != k and any(
                by[r].fluents_read & by[s].fluents_written for r in x if r in by)]
            if len(to) == 1:
                join[k] = to[0]
    whole = {k: {k} for k in range(len(groups))}
    for a, b in join.items():
        both = whole[a] | whole[b]
        for k in both:
            whole[k] = both
    return [frozenset().union(*(groups[k] for k in part)) for part in {frozenset(p): None for p in whole.values()}]


def messages(nodes, groups):
    """Piece 25: what the players are told, if two rules or more say it, is a group of its own: "both players see the dice
    and each move" is a rule about who knows what, and the game goes on without it. A message stays where it is if its
    going would leave one statement alone; so does the only message of a game. A helper that only messages use stays."""
    told = frozenset(n.node_id for n in nodes if n.head_predicate == 'sees')
    go = frozenset().union(*(g & told for g in groups if len(g - told) != 1))
    if len(go) < 2:
        return groups
    return [g - go for g in groups if g - go] + [go]


def strangers_home(nodes, groups):
    """Piece 16: a whole helper that nothing in its group uses and that uses nothing defined there only happens to read
    a state fact its group writes. It goes to the group with more than half of its users ("which pieces a queen may
    manipulate" belongs with manipulating, not with the marks of what moved); with its users spread over the groups, to
    a table it uses itself that is a group of its own, if there is one such table. A helper it uses there keeps it only if it
    is a part of it alone or something else there needs it (`held`). First, a table of two facts or more that a
    rule in its group uses, but that has more than half of its users in one other group, becomes a group of its own if
    two statements or more stay behind: two rules need it, and taking one of them away must not take it from the other. Here each definition that uses the table
    (`_defines`) counts once, however many cases it is written in, and is shared out among the groups its cases are in. A table with a
    rule that only turns it round, "next to each other", is one too, and leaves also if the two groups need it equally: which ranks are
    neighbours is no more the king's step than the diagonal one (2026-12-30, Royal Chess).
    A helper about a move goes too: what a capture takes belongs with what is gained by it. Not so a helper without
    arguments that reads only facts its group writes: "this position came before" stays with the record of positions
    (`place_state_helpers`). What only this helper uses there goes along with it. A helper that names the range of a
    variable (`range_tables`), and so is like others that do, leaves also if no group has more than half of its users:
    with two statements or more, its own parts counted but no mere name, it is a group of its own, and one that only says that something is not so goes to the
    definition of that. Decided on the groups as given, in rounds, until nothing
    changes or a grouping comes back. After that a table that has users, but none in its group, leaves it in the same way. Last, a group of nothing but tables, each of two facts or more, is one group for each:
    who plays whom and which way each direction goes are two things, even if the same rules use both."""
    defs, use, call = collections.defaultdict(set), collections.defaultdict(set), collections.defaultdict(set)
    facts, by = {n.node_id for n in nodes if n.head_kind == 'fact'}, {n.node_id: n for n in nodes}
    for n in nodes:
        if n.head_kind in ('derived', 'fact') and n.head_predicate != 'sees':
            defs[_head_name(n.raw)].add(n.node_id)
    ranges = range_tables(nodes)
    says = {n.node_id: _atoms_in(n.raw[2:] if n.raw[0] == '<=' else (), set()) for n in nodes}     # names not seen through
    for s, called in _uses(nodes).items():
        for name, _no in called:
            if name not in ranges.get(s, ()):
                use[name].add(s)
                call[s].add(name)
    defined = {n.node_id: _defines(n) for n in nodes}
    groups, seen, one_rule = [frozenset(g) for g in groups], [], _one_rule(nodes)
    leave = collections.defaultdict(set)        # tables two rules need, one more: groups of their own, those that
    for name, d in defs.items():                # leave one group for the same reason together
        users, home = use[name] - d, [g for g in groups if d <= g]
        listed = d <= facts
        if len(d) > 1 and len(home) == 1 and users & home[0] and (listed or d & facts and all(
                s in facts or {c for g in by[s].raw[2:] for c, _no in _calls(g)} == {name} for s in d)):
            cases = collections.Counter(defined[s] for s in users)
            for g in groups:
                there = 2 * sum(Fraction(1, cases[defined[s]]) for s in users & g)
                if g != home[0] and (there > len(cases) or there == len(cases) and not listed):
                    leave[home[0], g] |= d
    gone = {home: set().union(*(d for (h, _to), d in leave.items() if h == home)) for home, _to in leave}
    leave = [frozenset(d) for (home, _to), d in leave.items() if len(home - gone[home]) > 1]
    groups = [g - set().union(*(d for d in leave if d <= g)) if g in gone else g for g in groups] + leave
    mere = _mere_names(nodes)[1]                # no company: a definition with only such beside it is a whole group

    of_def = {s: name for name, d in defs.items() for s in d}

    def leaves(s, home):
        """Whether the helper that `s` defines has a group with more than half of its users to go to."""
        users = use[of_def[s]] - defs[of_def[s]] if s in of_def else set()
        return any(2 * len(users & g) > len(users) for g in groups if g != home)

    def held(c, d, home):
        """Whether the helper `c`, which the definition `d` uses, keeps `d` in their group: it is a part of `d` alone, or
        something else there needs it too, or all that use it are there and would leave it behind. "What season it is" is
        needed all over the game, so it keeps nothing; nor does a table that others use as well, such as who plays against whom."""
        others = use[c] - defs[c] - d
        return not others or not defs[c] <= facts and (
            bool(others & home - loose[home]) or others <= home and all(leaves(s, home) for s in others))
    def strangers(home):
        """The helpers in `home` that nothing there uses but such helpers themselves: they keep no other there, or two of
        them would hold each other (2026-12-29)."""
        out = set()
        while True:
            more = {s for name, d in defs.items() if d <= home and not d <= facts and use[name] - home
                    and use[name] & home <= d | out for s in d} - out
            if not more:
                return out
            out |= more
    while set(groups) not in seen:
        seen.append(set(groups))
        moves, alone = [], []
        loose = {g: strangers(g) for g in groups}
        for name, d in defs.items():
            users, called = use[name] - d, set().union(*(call[s] for s in d)) & set(defs)
            itself = set(called)                # not what only a part that goes along uses
            home = [g for g in groups if d <= g]
            while users and len(home) == 1 and not d <= facts:              # what only it uses goes along
                parts = [defs[c] for s in d for c in says[s] if defs.get(c) and defs[c] <= home[0] - facts - d
                         and not any(c in says[x] for x in says if x not in d and x not in defs[c])]
                if not parts:
                    break
                d = d.union(*parts)
                called = {c for c in set().union(*(call[s] for s in d)) & set(defs) if not defs[c] <= d}
            if not users or d <= facts or len(home) != 1 or home[0] - mere <= d or users & home[0] \
                    or any(defs[c] & home[0] - d and held(c, d, home[0]) for c in called):
                continue
            read = set().union(*(by[s].fluents_read for s in d))
            if read and all(len(_head(by[s])) == 1 for s in d) \
                    and read <= set().union(*(by[s].fluents_written for s in home[0] if s in by)):
                continue
            to = [k for k, g in enumerate(groups) if 2 * len(users & g) > len(users)] \
                or [k for k, g in enumerate(groups) if any(defs[c] == g and g <= facts for c in called & itself)]
            if not to and any(s in ranges for s in d):
                if len(d) > 1:
                    alone.append(frozenset(d))
                    continue
                (s,) = d
                said = [x for x in by[s].raw[2:] if x[0] not in ranges[s]]
                if len(said) == 1 and said[0][0] == 'not' and defs.get(said[0][1][0]):
                    to = [k for k, g in enumerate(groups) if defs[said[0][1][0]] <= g and g != home[0]]
            if len(to) == 1:
                moves.append((d, to[0]))
        groups = moved(groups, fitting(groups, moves), one_rule)
        for g in list(groups):                                      # all that leave a group for this reason, or none
            go = [d for d in alone if d < g]
            left = g.difference(*go)
            if go and left and not one_rule(left):
                groups = [x for x in groups if x != g] + [left, *go]
    # nor has a table any business where nothing uses it: "which rank lies between" is no part of the knight's step. Only now: a
    # helper that stood with nothing but such a table would look like a whole group and not go where it is used
    for g in list(groups):
        go = [d for name, d in defs.items() if len(d) > 1 and d <= facts and d < g and use[name] - d and not use[name] & g - d]
        left = g.difference(*go)
        if go and len(left) > 1 and not left <= facts:
            groups = [x for x in groups if x != g] + [left, *go]
    out = []
    for g in groups:
        tables = [d & g for d in defs.values() if d & g]
        out += [frozenset(d) for d in tables] if g <= facts and len(tables) > 1 and all(len(d) > 1 for d in tables) \
            and g == frozenset().union(*tables) else [g]
    return list(dict.fromkeys(map(frozenset, out)))         # a table that two groups gave up is one group


def _mere_names(nodes):
    """({helper that is a mere name: the relation it names}, the statements that say so). A mere name has one rule with
    one condition over the same variables (`clauses._only_a_name`), such as `cond(P, M) :- does(P, M)`."""
    from lgref.identify.clauses import _only_a_name
    rules, names = collections.defaultdict(list), {}
    for n in nodes:
        rules[_head_name(n.raw)].append(n)
    for name, (n, *more) in rules.items():
        if n.head_kind == 'derived' and not more and n.raw[0] == '<=' \
                and _only_a_name([(n.raw[1][1:] if isinstance(n.raw[1], tuple) else (), n.raw[2:])]):
            names[name] = n.raw[2][0]
    return names, {rules[name][0].node_id for name in names}


def _uses(nodes):
    """{statement: {(relation it calls, whether under `not`)}}, read through mere names (`_mere_names`), which are
    themselves no users."""
    calls = {n.node_id: {c for t in (n.raw[2:] if n.raw[0] == '<=' else ()) for c in _calls(t)} for n in nodes}
    names, mere = _mere_names(nodes)

    def real(name):
        seen = set()
        while name in names and name not in seen:
            seen.add(name)
            name = names[name]
        return name
    return {s: set() if s in mere else {(real(c), no) for c, no in called} for s, called in calls.items()}


def _calls(term, no=False):
    """[(relation name, whether it is under `not`)] of a condition."""
    if isinstance(term, str):
        return [(term, no)]
    if term[0] in ('not', 'or', 'and'):
        return [c for t in term[1:] for c in _calls(t, no or term[0] == 'not')]
    if term[0] == 'knows' and len(term) in (2, 3):
        return [(term[0], no)] + _calls(term[-1], False)
    return [(term[0], no)]


def alike_values(forms, slots):
    """Piece 14: the action names of `slots` whose subject values are one choice written out: every rule that names the
    action with a value is, with that value and the others blanked, a rule about another one too. A table (facts, or
    rules that depend on neither the position nor the turn) says nothing about it."""
    every = [f for f in forms if isinstance(f, tuple) and f and f[0] == '<=']
    every += [('<=', f) for f in forms if isinstance(f, tuple) and f and f[0] == 'legal']     # legal without conditions
    top = lambda x: x if isinstance(x, str) else x[0]
    live, more = set(), True

    reads = [(top(f[1]), {name for c in f[2:] for name, _no in _calls(c)}) for f in every]
    while more:
        more = {h for h, r in reads if h not in live and (r & (live | {'true', 'does'}))}
        live |= more
    rules = [f for f in every if top(f[1]) in live | {'legal', 'next', 'terminal', 'goal', 'sees'}]
    out = set()
    for name, by_arity in slots.items():
        values = set()
        for f in rules:
            act = f[1][2] if isinstance(f[1], tuple) and f[1][0] == 'legal' and len(f[1]) > 2 else None
            if isinstance(act, tuple) and act[0] == name:
                values |= {act[p] for p in by_arity.get(len(act) - 1, ())
                           if isinstance(act[p], str) and not _var(act[p])}
        kinds = {}
        for v in values:
            blank = lambda t: (tuple(map(blank, t)) if isinstance(t, tuple) else
                               '_this' if t == v else '_other' if t in values else t)
            kinds[v] = collections.Counter(repr(canonical_body(g[1], g[2:])) for g in map(blank, rules)
                                           if '_this' in repr(g) and "'%s'" % name in repr(g))
        shared = collections.Counter(r for k in kinds.values() for r in k)
        if len(values) > 1 and min(shared.values(), default=0) > 1:
            out.add(name)
    return out


def _one_rule(nodes):
    """A function that says whether a set of statements is a single rule: one statement, with or without helpers that
    only this rule uses and helpers that nothing uses. Mere names (`_mere_names`) alone are no rule."""
    users, mere = users_in(nodes), _mere_names(nodes)[1]
    helper = {n.node_id for n in nodes if n.head_kind == 'derived'}

    def one_rule(rest):
        if rest <= mere:
            return False
        own = set()
        while True:
            more = {s for s in rest - own if s in helper and users[s] <= rest}
            if not more:
                return len(rest) == 1 or len(rest - own) == 1
            own |= more
    return one_rule


def _moves_asked(term):
    """The names of the moves that `does` is asked of in a condition or a list of them."""
    if not isinstance(term, tuple):
        return set()
    if term and term[0] == 'does' and len(term) == 3:
        return {term[2] if isinstance(term[2], str) else term[2][0]}
    return set().union(*map(_moves_asked, term))


def _who(rule):
    """The players a rule is about: the first argument of `legal` or `goal` in its head, of `does` and `role` in its conditions."""
    return {t[1] for t in rule[1:] if isinstance(t, tuple) and len(t) > 1 and t[0] in ('legal', 'goal', 'does', 'role')}


def shared_helpers(grouping, nodes):
    """`grouping` in which a statement that stands in two groups or more is only shown, not deleted, with each of them: the other still
    needs it. Without a helper the rules there would lose a condition, and without "what is not touched stays" the other move would
    clear the board. A group of nothing else keeps it."""
    from lgref.identify.v2 import Candidate
    count = collections.Counter(s for g in grouping.groups for s in g)
    both = {n.node_id for n in nodes if count[n.node_id] > 1}
    if both and hasattr(grouping, 'candidates'):
        grouping.candidates = [Candidate(c.core - both, c.shared | c.core & both, c.level, c.context)
                               if c.level == 'display' and c.core - both else c for c in grouping.candidates]
    return grouping


def only_keeps(rule):
    """`next(F) :- true(F) & ...`: what holds stays, for instance while a player does nothing. Such a rule is no effect of a move (2026-12-31)."""
    return rule[0] == '<=' and rule[1][0] == 'next' and ('true', rule[1][1]) in rule[2:]


def effect_moves(rules):
    """The names of the moves that some rule asks for, but not only to say what stays, itself or through a definition that only such rules ask."""
    rules = [r for r in rules if r[0] == '<=']
    users = collections.defaultdict(list)
    for i, r in enumerate(rules):
        for t in r[2:]:
            for c, no in _calls(t):
                users[c].append((i, no))
    keeps = {i for i, r in enumerate(rules) if only_keeps(r)}
    while True:
        more = {i for i, r in enumerate(rules) if i not in keeps and r[1][0] not in ('next', 'legal', 'goal', 'terminal', 'sees', 'init') and users[_head_name(r[1])]
                and all(k in keeps and not no for k, no in users[_head_name(r[1])])}
        if not more:
            break
        keeps |= more
    return {m for i, r in enumerate(rules) if i not in keeps for m in _moves_asked(r[2:])}


def never_kept(forms):
    """{fact: positions of the rules that say it is gone} for the facts that no rule about any fact whatever can set, or None if
    there is no such rule. `next(F) :- true(F) & ~gone(F)` keeps everything but what is gone, and with `gone(control(P)) :-
    true(control(P))` the turn is always gone: only its own rules hand it on. Any other rule for any fact may set them all."""
    general = [f for f in forms if f[0] == '<=' and f[1][0] == 'next' and isinstance(f[1][1], str) and _var(f[1][1])]
    if not general:
        return None
    out = None
    for f in general:
        fact, here = f[1][1], collections.defaultdict(set)
        dropped = {g[1][0] for g in f[2:] if g[0] == 'not' and isinstance(g[1], tuple) and g[1][1:] == (fact,)}
        for i, d in enumerate(forms) if ('true', fact) in f[2:] else ():
            if d[0] == '<=' and isinstance(d[1], tuple) and d[1][0] in dropped and len(d[1]) == 2 and isinstance(d[1][1], tuple):
                said = d[1][1]
                if all(_var(x) if isinstance(x, str) else False for x in said[1:]) and len(set(said)) == len(said) \
                        and all(g == ('true', said) or g[0] == 'role' for g in d[2:]):
                    here[said[0]].add(i)
        out = dict(here) if out is None else {name: out[name] | of for name, of in here.items() if name in out}
    return out


def _sides(nodes, players):
    """{table: the place of the player in it} for `side(P, T)`: each player is on one side, with others; not one who has moves of his own and is
    never on a side, such as chance (review 44)."""
    rows, ruled = collections.defaultdict(list), {_head_name(n.raw) for n in nodes if n.raw[0] == '<='}
    for n in nodes:
        if n.head_kind == 'fact' and isinstance(n.raw, tuple):
            rows[_head_name(n.raw)].append(n.raw[1:])
    apart = {_head(n)[1] for n in nodes if n.head_kind == 'legal'} & players
    return {name: k for name, of in rows.items() for k in (0, 1) if name not in ruled and all(len(row) == 2 for row in of)
            and len({row[k] for row in of}) == len(of) > 1 and players - apart <= {row[k] for row in of} <= players
            and not {row[1 - k] for row in of} & players and len({row[1 - k] for row in of}) > 1}


def _of_the_player(nodes, sides):
    """(the statements with `side(P, T) & true(control(T))` read as `side(P, T) & true(control(P))`, the sides) (review 44): where the move decides who
    is next, the turn of a side is asked of the player it is about. Of two players on the same side, the one the statement is about."""
    on = {n.raw[2 - sides[_head_name(n.raw)]] for n in nodes if n.head_kind == 'fact' and _head_name(n.raw) in sides}
    turns = {_head(n)[1][0] for n in nodes if n.raw[0] == 'init' and isinstance(n.raw[1], tuple) and len(n.raw[1]) == 2 and n.raw[1][1] in on}

    def read(n):
        of = collections.defaultdict(set)
        for g in n.raw[2:] if n.raw[0] == '<=' else ():
            if g[0] in sides:
                of[g[2 - sides[g[0]]]].add(g[1 + sides[g[0]]])
        head = _head(n)[1:] if isinstance(_head(n), tuple) else ()
        one = {side: min(who & set(head) if len(who) > 1 else who) for side, who in of.items() if len(who) == 1 or len(who & set(head)) == 1}

        def said(t):
            if isinstance(t, tuple) and t[0] == 'true' and isinstance(t[1], tuple) and len(t[1]) == 2 and t[1][0] in turns and t[1][1] in one:
                return t[0], (t[1][0], one[t[1][1]])
            return tuple(map(said, t)) if isinstance(t, tuple) else t
        return _Said(n, (*n.raw[:2], *map(said, n.raw[2:]))) if one else n
    return ([read(n) for n in nodes] if turns else nodes), on if turns else set()


def _turns_alone(nodes, players):
    """(the statements with `control(P, K)`, whose turn it is and the how many-th move, read as `control(P)`, the names of such facts) (review 43): the
    fact has two arguments, one of them a player, and holds once at the start."""
    start, where = collections.defaultdict(list), {}
    for n in nodes:
        if _head_name(n.raw) == 'init':
            fact = _head(n)[1]
            start[_head_name(fact)].append(fact if n.raw[0] == 'init' else None)
    for name, of in sorted(start.items()):
        if len(of) == 1 and isinstance(of[0], tuple) and len(of[0]) == 3 and sum(x in players for x in of[0][1:]) == 1:
            where[name] = 1 if of[0][1] in players else 2

    def said(term):
        if isinstance(term, str):
            return term
        if term[0] in ('true', 'next', 'init') and len(term) == 2 and isinstance(term[1], tuple) and term[1][0] in where and len(term[1]) == 3:
            return term[0], (term[1][0], term[1][where[term[1][0]]])
        return tuple(map(said, term))
    return ([_Said(n, said(n.raw)) for n in nodes] if where else nodes), set(where)


class _Said:
    """A statement read with another text."""

    def __init__(self, node, raw):
        self.node_id, self.raw, self.head_kind = node.node_id, raw, node.head_kind


def turn_rules(nodes):
    """{fact: (ids of the rules that pass it on, ids of the rules that let a player do nothing without it, ids of the rules that
    let a player who has it make a move and say no more, or that note who has it or what he does, and are no company either)} for each fact that says
    only whose turn it is. Such a fact names a player, and every `next` rule for it reads nothing but the fact itself, who
    plays, and tables of the players: `next(control(Q)) :- true(control(P)) & opponent(P, Q)`, or a rule for each player. A turn that
    a move or anything else decides is not one of them, nor is a phase, a counter or a fire that spreads. Nothing to do is a
    `legal` rule for a move without arguments that no rule asks for, which reads the same and does not ask that the player has the
    turn. A turn that is told through helpers is seen only in the rules as they are understood."""
    players = {n.raw[1] for n in nodes if n.head_kind == 'role' and len(n.raw) == 2 and isinstance(n.raw[1], str)}
    nodes, wide = _turns_alone(nodes, players | {n.raw[2 - k] for name, k in _sides(nodes, players).items() for n in nodes if _head_name(n.raw) == name})
    rows, ruled = collections.defaultdict(list), {_head_name(n.raw) for n in nodes if n.raw[0] == '<='}
    for n in nodes:
        if n.head_kind == 'fact' and isinstance(n.raw, tuple):
            rows[_head_name(n.raw)].append(n.raw[1:])
    # `side(P, T)`: each player is on one side, with others; "it is the turn of the side of P" is "it is the turn of P" (review 43)
    sides = _sides(nodes, players)
    on = {row[1 - sides[name]] for name in sides for row in rows[name]}
    tables = {name for name, of in rows.items() if name not in ruled and (all(x in players for row in of for x in row) or on and all(x in on for row in of for x in row))}
    defined = collections.defaultdict(list)
    for n in nodes:
        if n.head_kind == 'derived':
            defined[_head_name(n.raw)].append(n.raw)

    def about(body, name, inside=()):
        """The terms whose turn the conditions ask, [(term, denied)], or None if they ask anything else."""
        asked, of = [], collections.defaultdict(set)
        for goal in body:
            if goal[0] in sides:
                of[goal[2 - sides[goal[0]]]].add(goal[1 + sides[goal[0]]])
        for goal in body:
            no = goal[0] == 'not'
            g = goal[1] if no else goal
            if g[0] == 'true' and isinstance(g[1], tuple) and g[1][0] == name and len(g[1]) == 2:
                asked += [(x, no) for x in sorted(of.get(g[1][1], {g[1][1]}))]           # of both, if two are on one side (review 44)
            elif (sides or name in wide) and g[0] not in inside and len(g) == 2 and len(defined[g[0]]) == 1 and defined[g[0]][0][0] == '<=' \
                    and about(defined[g[0]][0][2:], name, (*inside, g[0])) == [(defined[g[0]][0][1][1], False)]:
                asked.append((g[1], no))                    # `active(P) :- true(control(T)) & side(P, T)`
            elif g[0] not in ('role', 'distinct') and g[0] not in tables and g[0] not in sides and g[0] not in order[name] and not (name in wide and rows[g[0]] and g[0] not in ruled):
                return None
        return asked
    effects = effect_moves([n.raw for n in nodes])
    own = {_head_name(g[1]) for n in nodes if n.raw[0] == '<=' for t in n.raw[2:] for g in [t[1] if t[0] == 'not' else t]
           if g[0] == 'true' and isinstance(g[1], tuple) and len(g[1]) == 2 and g[1][1] in _who(n.raw)}                      # facts that some rule asks of the player it is about
    changes, behind, gone = collections.defaultdict(list), _facts_behind(nodes), never_kept([n.raw for n in nodes])
    for n in nodes:
        if n.raw[0] == '<=' and n.raw[1][0] == 'next':
            changes[n.raw[1][1][0] if isinstance(n.raw[1][1], tuple) else n.raw[1][1]].append(n)
    asks, order = collections.defaultdict(set), collections.defaultdict(set)
    for n in nodes:
        for g in n.raw[2:] if n.raw[0] == '<=' else ():
            for c, _no in _calls(g):
                asks[c].add(n.node_id)
    for n in nodes:                                         # the order of the stages as a table, `after(ann, deal)`, `after(bob, ann)`, that only these rules ask (review 45)
        table = _head_name(n.raw)
        if n.head_kind == 'fact' and table not in ruled and table not in tables and len({x for row in rows[table] for x in row} & players) > 1:
            order.update({name: order[name] | {table} for name, rules in changes.items() if name in own and asks[table] and asks[table] <= {r.node_id for r in rules}})
    out = {}
    for name, rules in changes.items():
        if _var(name) or gone is not None and name not in gone:
            continue                                        # some rule may set any fact, or this one
        said = [(n.raw[1][1], about(n.raw[2:], name)) for n in rules]
        if not all(isinstance(f, tuple) and len(f) == 2 and asked for f, asked in said):
            continue
        named = {x for n in rules for g in n.raw[2:] for t in [g[1] if g[0] == 'not' else g] if t[0] == 'role' or t[0] in tables or t[0] in order[name] or name in wide and rows[t[0]] and t[0] not in ruled
                 for x in t[1:]} | players | on
        if name in own:                                     # the bank too, if its turn passes on; not the colours of a light
            named |= {x for _f, asked in said for x, no in asked if not (no or _var(x))}
            first = {_head(n)[1][1] for n in nodes if n.raw[0] == 'init' and isinstance(n.raw[1], tuple) and len(n.raw[1]) == 2 and n.raw[1][0] == name}
            if len(({f[1] for f, _a in said} | first) & players) > 1:             # "ann, then bob, then the showdown" (review 44); ann may have it at the start
                named |= {f[1] for f, asked in said if not any(_var(x) for x, _no in asked)}
        if not all(f[1] in named or (f[1], False) in asked for f, asked in said) \
                or not any(f[1] in players | on or _var(f[1]) and f[1] in named for f, _a in said):
            continue
        idle, may = set(), set()
        for n in nodes:                                     # a move that some rule asks for does something: digging, a rest that heals
            if n.head_kind == 'legal' and n.raw[0] == '<=' and len(n.raw[1]) == 3 and isinstance(n.raw[1][2], str) \
                    and not _var(n.raw[1][2]):
                asked = about(n.raw[2:], name)
                if asked is None and (phase := _phase(n.raw[2:], name, False, tables)):       # once the turns have begun: `true(phase(seek))` (review 40)
                    asked = about([g for g in n.raw[2:] if (g[1] if g[0] == 'not' else g)[1] not in phase[0] | phase[1]], name)
                    asked = asked if asked and (n.raw[1][1], True) in asked else None
                if asked and n.raw[1][2] not in effects:
                    (may if (n.raw[1][1], False) in asked else idle).add(n.node_id)
        passes = {n.node_id for n in rules} | {nodes[i].node_id for i in (gone or {}).get(name, ())}
        may |= {n.node_id for n in nodes if n.raw[0] == '<=' and n.raw[1][0] == 'next' and n.node_id not in passes and behind(n) == {name}
                and all(_var(m) for m in _moves_asked(n.raw[2:]))}
        out[name] = passes, idle, may
    return out


class _AsWritten:
    """A statement with its text as it stands where the reading took it for an effect: `mover(P) :- does(P, ...)` for `next(control(P))`.
    Not one that names the fact, `after(control(P), R, M) :- ...`: that is an effect in every sense."""

    def __init__(self, node):
        text = getattr(node, 'original_raw', node.raw)
        fact = _head(node)[1] if isinstance(_head(node), tuple) and len(_head(node)) > 1 else None
        named = text[1] if text[0] == '<=' else text
        helper = _head_name(text) != _head_name(node.raw) and not (isinstance(fact, tuple) and isinstance(named, tuple) and any(
            isinstance(x, tuple) and x[0] == fact[0] for x in named[1:]))
        self.node_id, self.raw = node.node_id, text if helper else node.raw
        self.head_kind = ('derived' if text[0] == '<=' else 'fact') if helper else node.head_kind


def _phase(body, turn, some=False, tables=()):
    """(what must hold, what must not) of the facts with one constant, `phase(seek)`, that a rule asks beside whose `turn` it is, or None
    if it asks more of the position; with `some`, whatever else it asks. `tables`: names of tables, `other(P, Q)`, which ask nothing of it."""
    out = set(), set()
    for g in body:
        no = g[0] == 'not'
        g = g[1] if no else g
        if g[0] == 'true' and isinstance(g[1], tuple) and len(g[1]) == 2 and isinstance(g[1][1], str) and not _var(g[1][1]):
            out[no].add(g[1])
        elif g[0] == 'true' and isinstance(g[1], tuple) and len(g[1]) == 1:                 # `true(hiding)` is a phase too (review 41)
            out[no].add(g[1])
        elif not some and g[0] not in ('role', 'distinct') and g[0] not in tables and not (g[0] == 'true' and isinstance(g[1], tuple) and g[1][0] == turn):
            return None
    return out


def _said_of(term, fact):
    """Whether a term with variables can stand for this fact."""
    return term == fact or isinstance(term, str) and _var(term) or isinstance(term, tuple) and isinstance(fact, tuple) \
        and len(term) == len(fact) and all(map(_said_of, term, fact))


def _never_both(a, b, first=frozenset(), later=frozenset()):
    """Whether two rules can never apply together, by what `_phase` says of them: one phase or another, or one denies what the other asks.
    `first`: facts that hold only at the start, as no rule sets them; `later`: names of facts that do not hold at the start."""
    if a[0] & b[1] or a[1] & b[0]:
        return True
    one, two = {x[0] for x in a[0] if len(x) == 2}, {y[0] for y in b[0] if len(y) == 2}
    if one & two and not a[0] & b[0]:
        return True                                         # `true(phase(hide))` and `true(phase(seek))`
    return any(x[0] & first and {f[0] for f in y[0]} & later for x, y in ((a, b), (b, a)))


def turns_by_move(view, nodes=(), handing=()):
    """{fact: ids of its rules, of the rules that let the others do nothing, and of the definitions only they use} for each fact that
    says whose turn it is where the move, or the position, decides who is next (the user, 2026-12-30):
    `next(control(P)) :- does(P, remove(I, 2))` and `next(control(P)) :- does(Q, remove(I, 1)) & opponent(Q, P)`, or the same
    through `extraturn`, or written for each player and move.

    One of two players or more has such a fact at the start, or all but one if it names who must wait: "alive" and "still
    bidding" are no turn. Every `legal` rule asks it of the mover (or denies it), but those that only do nothing. Its rules
    read nothing but the position, what is moved, who plays, and tables, themselves or through definitions. A turn that only
    passes on (`turn_rules`) needs no such step. `nodes`: the statements before definitions were read inside their rules, so
    that one used only there goes along. `handing`: statements that only hand something on, `next(F) :- does(R, M) & after(F, R, M)`."""
    defs, uses = collections.defaultdict(list), collections.defaultdict(set)
    view = [_AsWritten(n) for n in view]                    # a definition read as an effect (`mover`, `again(2)`) is a definition here
    view = _turns_alone(view, {n.raw[1] for n in view if n.head_kind == 'role' and len(n.raw) == 2 and isinstance(n.raw[1], str)})[0]     # `control(P, K)` (review 44)
    seats = {n.raw[1] for n in view if n.head_kind == 'role' and len(n.raw) == 2 and isinstance(n.raw[1], str)}
    seats = _sides(view, seats)
    view, on = _of_the_player(view, seats)                  # `side(P, T) & true(control(T))` (review 44)
    seated = {n.raw[1 + seats[_head_name(n.raw)]] for n in view if n.head_kind == 'fact' and _head_name(n.raw) in seats}
    for n in view:
        if n.raw[0] == '<=' or n.head_kind == 'fact':
            defs[_head_name(n.raw)].append(n)
    for n in (*view, *nodes):
        for t in n.raw[2:] if n.raw[0] == '<=' else ():
            for c, _no in _calls(t):
                uses[c].add(n.node_id)
    legal = [n for n in view if n.head_kind == 'legal']
    players, out = {n.raw[1] for n in view if n.head_kind == 'role' and len(n.raw) == 2}, {}

    def ways(n):
        """[(who may move, conditions)]: a `legal` rule with what definitions say in their place, `waits(P)`, one for each player if they are
        written so (review 41)."""
        out, todo, k = [], [(_head(n)[1], [(g, ()) for g in (n.raw[2:] if n.raw[0] == '<=' else ())], ())], 0
        while todo:
            who, left, done = todo.pop()
            if not left:
                out.append((who, done))
                continue
            (g, inside), left = left[0], left[1:]
            of = defs[g[0]] if g[0] not in ('not', 'or', 'and', 'true', 'does', 'role', 'distinct', *inside) else ()
            heads = [_head(d) for d in of if d.raw[0] == '<=']
            if not heads or len(heads) < len(of) or any(len(h) != len(g) or not all(isinstance(x, str) for x in h[1:]) for h in heads) \
                    or len(heads) > 1 and len({frozenset(players & set(h[1:])) for h in heads} - {frozenset()}) < len(heads):
                todo.append((who, left, (*done, g)))
                continue
            for d, h in zip(of, heads):
                k, put, at = k + 1, {}, {}
                for x, y in zip(h[1:], g[1:]):
                    y = at.get(y, y)
                    if _var(x) and x not in put:
                        put[x] = y
                    elif isinstance(y, str) and _var(y):
                        at[y] = put.get(x, x)
                    elif put.get(x, x) != y:
                        break
                else:
                    put = {**{v: '%s#%d' % (v, k) for v in _variables(d.raw[2:], set())}, **put}      # its own variables stay its own
                    body = [(_put(x, put), (*inside, g[0])) for x in d.raw[2:]]
                    todo.append((at.get(who, who), [(_put(x, at), up) for x, up in body + left], tuple(_put(x, at) for x in done)))
        return out
    proved = values_of([n.raw for n in view if not (n.node_id in handing and _head_name(n.raw) == 'next' and fluent(n) is None)])

    def parts(body):
        """The conditions, without `not`, and each branch of an `or`."""
        for g in body:
            if g[0] in ('not', 'or', 'and'):
                yield from parts(g[1:])
            else:
                yield g

    def is_turn(g, name):
        return g[0] == 'true' and isinstance(g[1], tuple) and g[1][0] == name and len(g[1]) == 2

    def reads(body, name):
        """{'move', 'turn', 'position'}: which of these the conditions read, also through definitions, or None if they read
        what is allowed or who wins."""
        found, seen, todo = set(), set(), list(parts(body))
        while todo:
            g = todo.pop()
            if g[0] in ('does', 'true'):
                found.add('move' if g[0] == 'does' else 'turn' if is_turn(g, name) else 'position')
            elif g[0] not in ('role', 'distinct') and g[0] not in seen:
                if not defs[g[0]] or g[0] in ('legal', 'next', 'goal', 'terminal'):
                    return None
                seen.add(g[0])
                todo += [x for d in defs[g[0]] if d.raw[0] == '<=' for x in parts(d.raw[2:])]
        return found

    def that_need(name):
        """{(relation, place)}: definitions that hold only if the player at this place has the turn."""
        found = set()
        while True:
            more = {(c, k) for c, ds in defs.items() if ds for k in range(1, len(_head(ds[0])) if isinstance(_head(ds[0]), tuple) else 0)
                    if (c, k) not in found and c != 'legal' and all(d.raw[0] == '<=' and len(_head(d)) > k and needs(d.raw[2:], name, _head(d)[k], found) for d in ds)}
            if not more:
                return found
            found |= more

    def needs(body, name, who, known):
        """Whether the conditions hold only if `who` has the turn."""
        return any(is_turn(g, name) and g[1][1] == who or g[0] == 'or' and all(needs((x,), name, who, known) for x in g[1:])
                   or any((g[0], k) in known and x == who for k, x in enumerate(g[1:], 1)) for g in body)

    def must_not_wait(rule, name):
        return all(any(g[0] == 'not' and is_turn(g[1], name) and g[1][1][1] == who for g in body) for who, body in ways(rule))

    def others_turn(rule, name):
        """Whether it asks that another player has the turn: `legal(P, noop) :- true(control(Q)) & other(P, Q)` (review 41)."""
        return all(any(is_turn(g, name) and g[1][1] != who for g in body) for who, body in ways(rule))

    def kept_by(rule, name):
        """The rules that end this fact where `next(F) :- true(F) & ~gone(F)` keeps every other: `gone(control(P)) :- ...`."""
        fact = rule.raw[1][1]
        if ('true', fact) not in rule.raw[2:]:
            return []
        return [d for g in rule.raw[2:] if g[0] == 'not' and g[1][1:] == (fact,) for d in defs[g[1][0]]
                if d.raw[0] == '<=' and isinstance(_head(d)[1], tuple) and _head(d)[1][0] == name]
    rules, start = collections.defaultdict(list), collections.defaultdict(list)
    general = [n for n in view if n.raw[0] == '<=' and n.raw[1][0] == 'next' and isinstance(n.raw[1][1], str) and _var(n.raw[1][1])
               and n.node_id not in handing]
    for n in view:
        if n.raw[0] == '<=' and n.raw[1][0] == 'next' and fluent(n):
            rules[fluent(n)].append(n)
        elif _head_name(n.raw) == 'init':
            start[_head_name(_head(n)[1])].append(n.raw[1] if n.raw[0] == 'init' else None)
    tables = {c for c, ds in defs.items() if all(d.head_kind == 'fact' for d in ds)}
    later = set(rules) - set(start)
    first = set() if general else {f for of in start.values() for f in of if isinstance(f, tuple) and not any(
        _said_of(_head(n)[1], f) and not only_keeps(n.raw) for n in rules[f[0]])}
    for name, of in rules.items():
        kept = [kept_by(f, name) for f in general]
        if not all(kept):
            continue                                        # something keeps the fact, or sets it, whatever is moved
        of = [*of, *(d for ds in kept for d in ds)]
        said = [reads(n.raw[2:], name) if isinstance(_head(n)[1], tuple) and len(_head(n)[1]) == 2 else None for n in of]
        if None in said or not any(x - {'turn'} for x in said):
            continue
        have = {f[1] if isinstance(f, tuple) and len(f) == 2 else None for f in start[name]}
        theirs = players & proved.get(('fact', name, 2, 1), players)                # not the one who only rolls the dice
        if len(have) == 1 and not have & (players | on) and sum(isinstance(x, str) and (x in players or _var(x)) for x in {_head(n)[1][1] for n in of}) > 1:
            have = set()                                    # a stage in which nobody has the turn comes first: `phase(roll)`, then ann, then bob (review 46)
        dealt = not have                                    # the first turn may come after the cards are dealt (review 38)
        if dealt:
            have = set()
        tossed = {}                                         # what chance does, for each player who then starts
        for n, x in zip(of, said) if dealt else ():         # a rule that asks no move of a player who can have the turn is the start
            if 'turn' in x or 'move' in x and not any(g[0] == 'does' and g[1] in players - theirs for g in n.raw[2:]):
                continue
            who = _head(n)[1][1]
            for g in n.raw[2:] if who not in players else ():       # `starts(P)`: a table says who
                if who in g[1:] and defs[g[0]] and all(d.head_kind == 'fact' for d in defs[g[0]]):
                    named = {_head(d)[g.index(who)] for d in defs[g[0]]} & players
                    have |= named if len(named) == 1 else set()
            have |= {who} & players
            tossed.setdefault(who, set()).update(g[1:] for g in n.raw[2:] if g[0] == 'does' and g[1] in players - theirs and not _variables(g, set()))
        if len(have) > 1 and have == tossed.keys() and all(tossed.values()) and len({m[0] for ms in tossed.values() for m in ms}) == 1 \
                and sum(map(len, tossed.values())) == len(set().union(*tossed.values())):
            have = {min(have)}                              # heads or tails, so only one of them starts (review 46)
        if dealt and all(any(g[0] == 'does' and g[1] in players - theirs for g in n.raw[2:]) for n in of):
            have = set(sorted(theirs)[:1])                  # the dice say each time who moves (review 41)
        unsaid = dealt and not have and not any(only_keeps(n.raw) and (_var(str(_head(n)[1][1])) or _head(n)[1][1] in players | on)
                                                for n in of)          # "the placing lasts until both have placed" keeps no player's turn (review 47)
        if unsaid:
            have = set(sorted(theirs)[:1])                  # the turns begin once all are ready, or with who threw most (review 42)
        who = theirs
        if have and have <= on:                             # it names a side, and is asked of the players on it
            theirs, who = seated, on
        if len(who) < 2 or not have <= who or len(have) not in (1, len(who) - 1):
            continue
        go = {n.node_id for n in of}

        def own():
            """`go` with the definitions and tables that only it uses, such as who sits after whom."""
            found = set(go)
            while more := {d.node_id for c, ds in defs.items() if uses[c] and uses[c] <= found | {d.node_id for d in ds}
                           for d in ds if d.head_kind in ('derived', 'fact')} - found:
                found |= more
            return found
        mine, idle, real, known = own(), set(), False, that_need(name)
        asked = effect_moves([n.raw for n in view if n.node_id not in mine])
        acts = [n for n in legal if _head(n)[1] not in players - theirs and not isinstance(_head(n)[2], str) or _head(n)[2] in asked]
        waits = bool(acts) and all(must_not_wait(n, name) for n in acts)            # the fact names who must wait
        if len(have) != (len(who) - 1 if waits else 1) or unsaid and waits:      # "is stunned" is no turn
            continue
        resting = {}                                        # nothing to do once the turns have begun: `true(phase(seek)) & ~true(control(P))`
        for n in legal:
            if isinstance(_head(n)[2], str) and not _var(_head(n)[2]) and _head(n)[2] not in asked:
                other = name in later and others_turn(n, name)
                if other or must_not_wait(n, name) and reads(n.raw[2:], name) == {'turn', 'position'}:
                    asks = [_phase(body, name, False, tables) for _who, body in ways(n)]
                    if asks and None not in asks and (other or all(x[0] | x[1] for x in asks)):
                        resting[n.node_id] = [(x[0] | {(name,)}, x[1]) if other else x for x in asks]
        for n in legal:
            body, head = n.raw[2:] if n.raw[0] == '<=' else (), _head(n)
            if head[1] in players - theirs:
                continue
            if n.node_id in resting:
                idle.add(n.node_id)
                continue
            if resting and all(_never_both(_phase(said, name, True), x, first, later) for _who, said in ways(n) for of in resting.values() for x in of):
                continue                                    # a phase before, in which all act at once (review 40)
            if all(any(is_turn(g, name) and isinstance(g[1][1], str) and not _var(g[1][1]) and g[1][1] not in players | on for g in said)
                   or name in later and _phase(said, name, True)[0] & {f for f in first if not rules.get(f[0])} for _who, said in ways(n)):
                continue                                    # both hide their ships in a stage that is nobody's turn: `true(phase(place))`, or `true(opening)`, which nothing sets or keeps (review 47)
            if must_not_wait(n, name) if waits else needs(body, name, head[1], known) or all(needs(said, name, who, known) for who, said in ways(n)):      # also through a name for the whole condition (review 46)
                real = True
            elif isinstance(head[2], str) and not _var(head[2]) and head[2] not in asked and reads(body, name) == {'turn'}:
                idle.add(n.node_id)
            elif not isinstance(head[2], str) or _var(head[2]) or head[2] in asked:
                break                                       # waiting for the dice does nothing either, but is no matter of whose turn it is
        else:
            if real and (idle or not waits and not dealt):
                go |= idle
                out[name] = own()
    return out


def idle_chance(view, groups, only=False, nodes=(), handing=()):
    """What a player who never has a turn may do without any effect, such as tails, or waiting once the dice are rolled, goes to the one
    group with more than half of that player's other options (review 38): it had stood with the list of the players or with passing.
    Not if a single rule would be left, with or without definitions, whoever else uses them. `only`: just the statements that would go.
    `nodes`, `handing`: as in `turns_by_move`."""
    rules = [n.raw for n in view if not (n.node_id in handing and _head_name(n.raw) == 'next' and fluent(n) is None)]
    players, legal = {n.raw[1] for n in view if n.head_kind == 'role' and len(n.raw) == 2}, [n for n in view if n.head_kind == 'legal']
    asked, proved = effect_moves(rules), values_of(rules)
    turns = [proved.get(('fact', name, 2, 1)) for name in {f for n in legal for f in n.fluents_read}]
    turns += [proved.get(('fact', name, 3, k)) for name in {f for n in legal for f in n.fluents_read} for k in (1, 2)]      # a turn with a second value (review 44)
    turns = [set().union(*(t for t in turns if t and len(t) > 1 and t < players))]      # also `folded(P)`: none of them is ever about the dealer
    if not turns[0] or not turns[0] < players:
        return set() if only else groups
    moves = []
    for who in sorted(players - turns[0]):
        those = [n for n in legal if _head(n)[1] == who]
        idle = {n.node_id for n in those if isinstance(_head(n)[2], str) and not _var(_head(n)[2]) and _head(n)[2] not in asked}
        real = {n.node_id for n in those} - idle
        home = [k for k, g in enumerate(groups) if 2 * len(g & real) > len(real)]
        if len(home) == 1:
            moves += [(frozenset(idle & g), home[0]) for k, g in enumerate(groups) if k != home[0] and idle & g]
    defined, one_rule = {n.node_id for n in nodes or view if n.head_kind == 'derived'}, _one_rule(nodes or view)
    users = users_in(nodes or view)
    for j, (d, home) in enumerate(moves):                   # a name that only they use goes along (review 44)
        here = next(g for g in groups if d <= g)
        while more := frozenset(s for s in here & defined - d if users[s] and users[s] <= d):
            d |= more
        moves[j] = d, home
    for k, g in enumerate(groups):                          # "hit" stood with an option of chance: it goes to what hitting does (review 44)
        rest = g - set().union(*(d for d, _h in moves))
        if rest != g and rest and (one_rule(rest) or len(rest - defined) == 1) and not only and any(      # not "nothing to do", which has its place beside the turn
                (_head(n)[2] if isinstance(_head(n)[2], str) else _head(n)[2][0]) in asked for n in legal if n.node_id in rest):
            left = [q if q != g else frozenset() for q in groups]
            if isinstance(home := _home_of_a_move(rest, view, left, set(), None), int):
                moves.append((frozenset(rest), home))
    return set().union(*(d for d, _h in moves)) if only else moved(groups, moves, lambda left: one_rule(left) or len(set(left) - defined) == 1)


def _may_meet(x, y):
    """Whether two moves, `(player, move)`, can be the same: a variable can be anything."""
    if isinstance(x, str) and isinstance(y, str):
        return x == y or _var(x) or _var(y)
    if isinstance(x, str) or isinstance(y, str):
        return _var(x if isinstance(x, str) else y)
    return len(x) == len(y) and all(map(_may_meet, x, y))


def lone_keeps(view, groups):
    """`next(food(P, N)) :- true(food(P, N)) & does(P, noop)`, alone after "nothing to do" went to the turn, goes to the one group with more than
    half of the rules that change its fact (review 38)."""
    rules, moves = {n.node_id: fluent(n) for n in view if n.raw[0] == '<=' and fluent(n)}, []
    keeps, groups = {n.node_id for n in view if n.node_id in rules and only_keeps(n.raw)}, [frozenset(g) for g in groups]
    done = {n.node_id: {t[1:] for t in n.raw[2:] if t[0] == 'does'} for n in view if n.node_id in keeps}
    for g in list(groups):                                  # the depth stays while the submarine waits, the charges while the ship does: no rule in common (review 46)
        if g <= keeps and len({rules[s] for s in g}) > 1 and all(done[s] for s in g):
            facts = {f: {s for s in g if rules[s] == f} for f in {rules[s] for s in g}}
            if any(_may_meet(x, y) for f, a in facts.items() for h, b in facts.items() if f < h for s in a for t in b for x in done[s] for y in done[t]):
                continue                                    # "while a player waits, all stays" is one rule, as in corridor
            sets = [{s for s, k in rules.items() if k == f} - keeps for f in facts]
            if sum(not any(2 * len(q & x) > len(x) for q in groups) for x in sets) < 2:       # at most one is left alone
                groups = [q for q in groups if q != g] + [frozenset(x) for _f, x in sorted(facts.items())]
    for g in groups:
        if g and g <= keeps and len({rules[s] for s in g}) == 1:        # also in several rules, one for each side (review 46)
            others = {s for s, f in rules.items() if f == rules[next(iter(g))]} - keeps
            home = [k for k, q in enumerate(groups) if 2 * len(q & others) > len(others)]
            moves += [(g, home[0])] if len(home) == 1 else []
    return moved(groups, moves, lambda left: False)


def _home_of_a_move(rest, view, left, go, turn):
    """Where the rule that allows a move goes if it would be left alone when the turn leaves (review 41): 'turn' if the move does nothing and
    only needs the turn, the place of the one group with more than half of the move's effects, or None."""
    rules = [n for n in view if n.node_id in rest]
    allow = [n for n in rules if n.head_kind == 'legal']
    if len(allow) != 1 or any(n.head_kind not in ('legal', 'derived', 'fact') for n in rules):
        return None
    move = _head(allow[0])[2]
    move = move if isinstance(move, str) else move[0]
    if _var(move):
        return None
    others = [n for n in view if n.node_id not in rest | go and n.raw[0] == '<=']
    if move not in effect_moves([n.raw for n in others]):
        if move in effect_moves([n.raw for n in view if n.node_id in go]):
            return 'turn'                                   # heads: ann moves next
        tables = {_head_name(n.raw) for n in view if n.head_kind == 'fact'}
        if all(g[0] == 'role' for g in allow[0].raw[2:] if allow[0].raw[0] == '<='):               # "unlucky", which asks nothing, stands with "lucky"; else it is "nothing to do" (review 46)
            acts = effect_moves([n.raw for n in others])
            real = {n.node_id for n in view if n.head_kind == 'legal' and n.node_id not in rest and _head(n)[1] == _head(allow[0])[1]
                    and (_head(n)[2] if isinstance(_head(n)[2], str) else _head(n)[2][0]) in acts}
            home = [k for k, q in enumerate(left) if 2 * len(q & real) > len(real)]
            return home[0] if len(home) == 1 else 'turn'
        if _facts_behind(view)(allow[0]) == {turn} or turn in _facts_behind(view)(allow[0]) and _phase(allow[0].raw[2:], turn, False, tables) or any(n.node_id in go and n.head_kind == 'legal' and _head(n)[2] == move for n in view):
            return 'turn'                                   # also the same "nothing to do" while the cards are dealt
        asked = {c for t in allow[0].raw[2:] for c, _no in _calls(t)}               # "cannot move": where that is said, as in `join_turns`
        home = [k for k, q in enumerate(left) if any(n.node_id in q and n.head_kind == 'derived' and _head_name(n.raw) in asked for n in others)]
        return home[0] if len(home) == 1 else None
    for of in ({n.node_id for n in others if n.raw[1][0] == 'next' and move in _moves_asked(n.raw[2:])},
               {n.node_id for n in others if move in _moves_asked(n.raw[2:])}):
        home = [k for k, q in enumerate(left) if 2 * len(q & of) > len(of)]
        if len(home) == 1:
            return home[0]
    asked = _facts_behind(view)(allow[0]) - {turn}           # as many here as there: where the move changes what its own rule asks, the coins one may grab (review 42)
    of = {n.node_id for n in others if n.raw[1][0] == 'next' and fluent(n) in asked}
    home = [k for k, q in enumerate(left) if q & of and any(move in _moves_asked(n.raw[2:]) for n in others if n.node_id in q)]
    if len(home) == 1:
        return home[0]
    return None


def _home_of_what_lasts(rest, view, groups):
    """"The opening lasts until all have chosen", the only rule about its fact, with its definitions: the place of the one group that defines what it
    asks ("has chosen"), else of the one that changes a fact it reads, or None (review 42)."""
    rules, behind = [n for n in view if n.node_id in rest], _facts_behind(view)
    asked = {c for n in rules if n.raw[0] == '<=' for t in n.raw[2:] for c, _no in _calls(t)}
    facts = set().union(*(behind(n) for n in rules)) - {fluent(n) for n in rules}
    for of in ({n.node_id for n in view if n.node_id not in rest and n.head_kind == 'derived' and _head_name(n.raw) in asked},
               {n.node_id for n in view if n.node_id not in rest and n.raw[0] == '<=' and n.raw[1][0] == 'next' and fluent(n) in facts}):
        home = [k for k, q in enumerate(groups) if q & of]
        if len(home) == 1:
            return home[0]
    return None


def _endings_apart(view, g, one_rule):
    """`g`, from which the turn has left, as [endings, the rest] if the turn was all they had in common: they share no fact and no definition, and
    neither is a single rule (review 41). A table goes with the endings if they ask it."""
    by = {n.node_id: n for n in view if n.node_id in g}
    ends, tables = {s for s, n in by.items() if n.head_kind in ('terminal', 'goal')}, {s for s, n in by.items() if n.head_kind in ('fact', 'role')}
    asked, behind = {s: {c for t in n.raw[2:] for c, _no in _calls(t)} if n.raw[0] == '<=' else set() for s, n in by.items()}, _facts_behind(view)
    while more := {s for s, n in by.items() if n.head_kind in ('derived', 'fact') and s not in ends and any(_head_name(n.raw) in asked[e] for e in ends)}:
        ends |= more
    rest = g - ends
    if not ends or set(g) != set(by) or not rest - tables or one_rule(ends - tables) or one_rule(rest - tables):
        return [g]
    facts = [set().union(*(behind(by[s]) | set(filter(None, [fluent(by[s])])) for s in part)) for part in (ends, rest)]
    names = {_head_name(by[s].raw) for s in ends - tables if by[s].head_kind == 'derived'}
    if facts[0] & facts[1] or names & set().union(*(asked[s] for s in rest)):
        return [g]
    return [frozenset(ends), frozenset(rest)]


def endings_leave(nodes, groups):
    """A group with when the game ends AND who wins, that also holds a rule asking what was moved, is [endings, the rest] (review 50): the goose game,
    where whose turn it is, the well and the score all ask who the other player is. With the endings go the definitions that only they use, and the tables
    they ask. Not if either would be a single rule."""
    by, users, one_rule, out = {n.node_id: n for n in nodes}, users_in(nodes), _one_rule(nodes), []
    for g in groups:
        ends = {s for s in g if by[s].head_kind in ('terminal', 'goal')}
        if len({by[s].head_kind for s in ends}) == 2 and any(_moves_asked(by[s].raw[2:]) for s in g - ends if by[s].raw[0] == '<='):
            while more := {s for s in g - ends if by[s].head_kind == 'derived' and users[s] and users[s] <= ends}:
                ends |= more
            lists = {s for s in g if by[s].head_kind in ('fact', 'role')}
            ends |= {s for s in lists if users[s] & ends}
            rest = g - ends
            if not one_rule(ends - lists) and rest - lists and not one_rule(rest - lists):
                out += [frozenset(ends), frozenset(rest)]
                continue
        out.append(frozenset(g))
    return out


def permissions_home(view, nodes, groups, turn, handing=()):
    """"Chance may make a patient worse", left with a move that has nothing to do with it, goes to the one group with more than half of the rules that
    ask it, if that group only says what moves bring and allows none (review 48). That player's options without effect go along; what stays of the same
    fact too, if it would be left alone. Not if a single rule would be left, nor from a group of nothing but permissions, nor the waiting (`turn`).
    `handing`: rules that only hand a condition on, `next(F) :- why(F)`; the condition is read as the rule itself, so these are not counted (review 49)."""
    by, one_rule, groups = {n.node_id: n for n in view}, _one_rule(nodes), [frozenset(g) for g in groups]
    listed = {n.node_id for n in view if n.head_kind in ('role', 'fact')}
    allow, asks = collections.defaultdict(set), collections.defaultdict(set)
    for s, n in by.items():
        if n.head_kind == 'legal':
            allow[_head(n)[2] if isinstance(_head(n)[2], str) else _head(n)[2][0]].add(s)
        elif n.raw[0] == '<=':
            for move in _moves_asked(n.raw[2:]):
                asks[move].add(s)
    keeps = {s for s, n in by.items() if n.raw[0] == '<=' and fluent(n) and only_keeps(n.raw)}
    effects, allowed, go = effect_moves([n.raw for n in view]), set().union(*allow.values()), {}
    users, changes = users_in(view), {s for s, n in by.items() if n.head_kind != 'derived'} - keeps
    while more := {s for s in by if s not in changes and s not in keeps and users[s] & changes}:
        changes |= more                                     # "the player is idle", which only keeps facts, is no effect
    idle = {s for move, of in allow.items() if not _var(move) and move not in effects and not asks.get(move) for s in of if by[s].raw[0] != '<='}       # "the sun shines"

    def player(s):
        """Who may do it; `legal(P, ...)` and `legal(Q, ...)` alike."""
        who = _head(by[s])[1]
        return '?' if _var(who) else who

    for k, g in enumerate(groups):
        if g - listed <= allowed:
            continue                                        # a group of nothing but permissions stays as it is
        to, here = {}, {player(s) for move, of in allow.items() if asks.get(move, set()) & g for s in of & g}
        for move, of in allow.items():
            does = asks.get(move, set()) & changes
            if not _var(move) and move in effects and does and not asks[move] & g:
                home = [j for j, q in enumerate(groups) if 2 * len(q & does) > len(does) and not q & allowed]
                to |= {s: home[0] for s in of & g - turn if len(home) == 1 and player(s) not in here}       # "the die fails" stays beside "the die shows two"
        for s in idle & g - turn:
            who = {to.get(t) for t in g & allowed - idle if player(t) == player(s)}
            if len(who) == 1 and None not in who:
                to[s] = next(iter(who))
        rest = g - listed - set(to)
        if to and one_rule(rest):
            told = rest & set(by) - set(handing)
            facts, homes = {fluent(by[s]) for s in told}, set(to.values())
            of = {s for s, n in by.items() if n.raw[0] == '<=' and fluent(n) in facts} - keeps - set(handing)
            if len(homes) != 1 or not told <= keeps or len(facts) != 1 or 2 * len(groups[min(homes)] & of) <= len(of):
                continue
            to |= {s: min(homes) for s in rest}
        go |= {(k, s): j for s, j in to.items()}
    groups = [(g - {s for i, s in go if i == k}) | {s for (_i, s), j in go.items() if j == k} for k, g in enumerate(groups)]
    go = {}                                                 # left with a move that has nothing to do with it: to the one group with most of that player's other options
    for s in idle - turn:
        at = [k for k, g in enumerate(groups) if s in g]
        others = {t for t in allowed - idle if player(t) == player(s)}
        home = [k for k, g in enumerate(groups) if 2 * len(g & others) > len(others)]
        if at and len(home) == 1 and not any(groups[k] & others for k in at) and all(groups[k] - listed - allowed for k in at):
            for k in at:                                    # also out of two groups (review 49)
                go.setdefault(k, {})[s] = home[0]
    go = {k: to for k, to in go.items() if not one_rule(groups[k] - listed - set(to))}       # all that would go from one group, or none
    groups = [(g - set(go.get(k, ()))) | {s for to in go.values() for s, j in to.items() if j == k} for k, g in enumerate(groups)]
    return [g for g in groups if g]


def turns_apart(view, groups, nodes=(), aside=None):
    """Whose turn it is, where the move or the position decides who is next (`turns_by_move`), is one rule of the game and a group of
    its own, however it is written (2026-12-30): written with the move it had stood with that move, written with a definition it
    stood alone. Nothing changes if a single rule would be left somewhere, not counting `next(F) :- true(F) & ~gone(F)`, which is about
    every fact. If "nothing to do" had stood with some of the endings, these are now one with the others (`whole_endings`)."""
    groups, one_rule = [frozenset(g) for g in groups], _one_rule(view)
    every = {n.node_id for n in view if n.raw[0] == '<=' and n.raw[1][0] == 'next' and isinstance(n.raw[1][1], str) and _var(n.raw[1][1])}
    defined, users = {n.node_id for n in view if n.head_kind == 'derived'}, users_in(view)
    handing, ends = set(followed(view, aside)), {n.node_id for n in view if n.head_kind in ('terminal', 'goal')}
    named, asking = {n.node_id for n in nodes if n.head_kind == 'derived'} - defined, users_in(nodes)

    def alone(rest):
        """`rest` without a name for its only rule's condition, which is read as that rule: `legal(dealer, wait) :- rolled`, `rolled :- ~true(stage(deal))` (review 46)."""
        less = {s for s in rest if s not in named or not asking[s] or not asking[s] <= rest}
        return frozenset(less) if one_rule(less) else rest
    by_move = turns_by_move(view, nodes, handing)
    for name, go in sorted(by_move.items()):
        go = frozenset(go)
        if go in groups:
            continue
        chance = idle_chance(view, groups, True, nodes, handing)      # the dealer's "nothing to do" finds its place afterwards
        left = [g - go for g in groups]
        to = {}
        for i, (g, rest) in enumerate(zip(groups, left)):
            # who has a bonus turn may be needed for more than the turn: alone, that definition goes to its other users (review 38)
            if rest != g and rest and rest <= defined and one_rule(rest):
                need = set().union(*(users[s] for s in rest)) - rest - go
                home = [k for k, q in enumerate(left) if k != i and 2 * len(q & need) > len(need)]
                to |= {i: home[0]} if len(home) == 1 else {}
        for i in to:                                        # decided on the groups as given; its users may leave for theirs (review 40)
            k, seen = to[i], {i}
            while k in to and k not in seen:
                seen.add(k)
                k = to[k]
            if k not in seen:
                left[k] |= groups[i] - go
                left[i] = frozenset()
        changed, said = {n.node_id: fluent(n) for n in view if n.raw[0] == '<=' and fluent(n)}, {n.node_id: n for n in view}

        def home_of(rest):
            """Also of a lone `next(late) :- true(late)`: the one group with all other rules about its fact (review 42)."""
            if rest & ends and rest <= ends | defined:      # the last stage ends the game: to the other endings (review 46)
                home = [k for k, q in enumerate(left) if q & ends and not q & rest]
                return home[0] if len(home) == 1 else None
            facts = {changed[s] for s in rest if s in changed}
            if len(facts) != 1 or not rest <= set(changed) | defined:
                return _home_of_a_move(rest, view, left, go, name)
            others = {s for s, f in changed.items() if f in facts} - rest
            if not others and all(only_keeps(said[s].raw) for s in rest if s in changed):
                return _home_of_what_lasts(rest, view, left)
            home = [k for k, q in enumerate(left) if others and others <= q]
            if not home and all(only_keeps(said[s].raw) for s in rest if s in changed):        # what stays: where most of what changes it is, as in `lone_keeps` (review 46)
                most = [k for k, q in enumerate(left) if 2 * len(q & others) > len(others)]
                home = most if len(most) == 1 else []
            return home[0] if home else None
        homes = [home_of(alone(rest)) if g & go and rest and not rest & every and not rest <= chance and one_rule(alone(rest)) else None
                 for g, rest in zip(groups, left)]
        for rest, home in zip(list(left), homes):           # decided on the groups as given
            if home == 'turn':
                go |= rest
                left[left.index(rest)] = frozenset()
            elif isinstance(home, int) and not isinstance(home, bool) and homes[home] is None:
                left[home] |= rest
                left[left.index(rest)] = frozenset()
        listed = {n.node_id for n in view if n.head_kind in ('role', 'fact')}
        for k, (g, rest) in enumerate(zip(groups, list(left))):         # "pass", left behind with nothing but a table, such as who is on which side (review 45)
            if g & go and rest & listed and len(rest - listed) == 1 and _home_of_a_move(rest - listed, view, left, go, name) == 'turn':
                go |= rest - listed
                left[k] = rest & listed
        for k, (g, rest) in enumerate(zip(groups, list(left))):         # "rest", which does nothing, left behind with the endings
            idle = {s for s in rest if _home_of_a_move({s}, view, left, go, name) == 'turn'} if g & go and rest & ends else set()
            if idle and not one_rule(rest - idle):
                go |= idle
                left[k] = rest - idle
        if not any(g & go and rest and not rest & every and not rest <= chance and one_rule(alone(rest)) for g, rest in zip(groups, left)):
            groups = [part for g, was in zip(left, groups) if g for part in (_endings_apart(view, g, one_rule) if g != was else [g])] + [go]
    waits = set().union(*by_move.values(), *(idle for _passes, idle, _may in turn_rules(view).values()))
    groups = whole_endings(nodes or view, lone_keeps(view, permissions_home(view, nodes or view, idle_chance(view, groups, False, nodes, handing), waits, handing)))
    groups = endings_meet(nodes or view, won_as_it_ends(nodes or view, nobody_alone(view, keeps_home(view, nodes or view, groups), nodes or view)), view)
    groups = reasons_join(nodes or view, lone_reason(nodes or view, rests_apart([n for n in view if n.node_id not in handing], nodes or view, groups)), view)
    return two_moves(view, nodes or view, tables_leave(nodes or view, endings_leave(nodes or view, groups)))


def two_moves(view, nodes, groups):
    """A rule that asks two moves, "go as many squares as the die shows", belongs to the move with which everything else about its fact
    stands, not to the other, the throw (review 42). Not if that leaves a single rule."""
    by, one_rule, groups = {n.node_id: n for n in view}, _one_rule(nodes), [frozenset(g) for g in groups]
    allow, rules = collections.defaultdict(set), collections.defaultdict(set)
    for s, n in by.items():
        if n.head_kind == 'legal':
            allow[_head(n)[2] if isinstance(_head(n)[2], str) else _head(n)[2][0]].add(s)
        elif n.raw[0] == '<=' and fluent(n):
            rules[fluent(n)].add(s)
    go = {}
    for f, of in sorted(rules.items()):
        for s in sorted(of):
            asked = {m for m in _moves_asked(tuple(t for t in by[s].raw[2:] if t[0] != 'not')) if allow[m]}
            here = next((g for g in groups if s in g), frozenset())
            home = [g for g in groups if g & of - {s}]
            if len(asked) == 2 and not here & of - {s} and len(home) == 1 and of - {s} <= home[0] \
                    and sum(bool(allow[m] & here) for m in asked) == 1 and any(allow[m] <= home[0] for m in asked):
                go[s] = home[0]
    go = {s: h for s, h in go.items() if not h & set(go)}    # two rules of a fact, each with the other's move, would only change places (review 43)
    for g in {g for g in groups if g & set(go)}:
        if one_rule(g - set(go)):
            go = {s: h for s, h in go.items() if s not in g}
    return join_sets([part for g in groups for part in (g - set(go), *(frozenset({s}) for s in sorted(g & set(go)))) if part],
                     {frozenset({s}): h - set(go) for s, h in go.items()}) if go else groups


def nobody_alone(view, groups, nodes):
    """A statement alone in a group (review 41): two that each set what the other reads, night and day, are one rule; a definition goes to the one group
    that keeps the facts it reads, if that group asks it."""
    by, behind = {n.node_id: n for n in view}, _facts_behind(view)
    alone = {next(iter(g)) for g in groups if len(g) == 1 and g <= set(by)}
    said, asking = {n.node_id: n for n in nodes}, users_in(nodes)               # a mere name, `covered(X) :- true(tile(X))`, is asked only there
    into, facts = {}, {n.node_id: _head_name(n.raw[1][1]) for n in nodes if n.raw[0] == '<=' and n.raw[1][0] == 'next' and isinstance(n.raw[1][1], tuple)}
    for s in sorted(alone):
        n = by[s]
        if fluent(n) and n.raw[0] == '<=':
            pair = [t for t in alone if t != s and fluent(by[t]) and {fluent(by[t])} == behind(n) and {fluent(n)} == behind(by[t])]
            if len(pair) == 1:
                into[frozenset({s})] = frozenset({pair[0]})
        elif said[s].head_kind == 'derived':
            reads = {f for f, _no in _states_read(said[s].raw[2:])}
            home = [g for g in groups if g & asking[s] and any(facts.get(t) in reads for t in g)]
            if len(home) == 1:
                into[frozenset({s})] = home[0]
        elif n.head_kind == 'legal' and isinstance(home := _home_of_a_move({s}, view, groups, set(), None), int):
            into[frozenset({s})] = groups[home]             # the rule that allows a move goes to what the move does
    return join_sets(groups, into) if into else groups


def keeps_home(view, nodes, groups):
    """`next(F) :- true(F) & ...`, the only rule about its fact in a group with something else, goes to the one group with all other rules
    about that fact, if what is left is no rule alone, or an ending that then joins the others (review 41)."""
    rules = {n.node_id: fluent(n) for n in view if n.raw[0] == '<=' and fluent(n)}
    keeps, one_rule = {n.node_id for n in view if n.node_id in rules and only_keeps(n.raw) and not any(
        (t[1] if t[0] == 'not' else t)[0] == 'does' for t in n.raw[2:])}, _one_rule(nodes)      # "while a player holds" is of that move
    asks, by = {n.node_id: {c for t in n.raw[2:] for c, _no in _calls(t)} if n.raw[0] == '<=' else set() for n in view}, {n.node_id: n for n in view}
    users, said_ends = users_in(view), {n.node_id for n in view if n.head_kind in ('terminal', 'goal')}
    for g in list(groups):                                  # "what is buried stays", "what is dug stays": with nothing else, each goes to what sets its fact (review 43)
        if len({rules[s] for s in g & keeps}) > 1 and g <= keeps:
            sets = {s: {t for t, f in rules.items() if f == rules[s]} - g for s in g}
            home = {s: [q for q in groups if q != g and q & sets[s]] for s in g}
            bare = frozenset(s for s in g if not sets[s])           # "the secret word stays", which nothing sets, is a rule of its own (review 44)
            bare |= {s for s in g if not (len(home[s]) == 1 and sets[s] <= home[s][0])}       # also "the dice lie", set by two options that stand apart (review 46)
            if len({rules[s] for s in bare}) < 2:
                groups = [q | {s for s in g - bare if home[s][0] == q} for q in groups if q != g] + ([bare] if bare else [])
    for g in sorted(groups, key=sorted):
        for s in sorted(g & keeps):
            g = next((q for q in groups if s in q), g)      # two such rules in a group: the second leaves what the first left (review 43)
            ending = g & said_ends
            others, along = {t for t, f in rules.items() if f == rules[s]} - {s}, set()
            if ending and not others:                       # "the opening lasts until all have chosen" goes to who has chosen (review 42)
                said = set(asks[s])
                while more := {t for t in g - along if t in by and by[t].head_kind == 'derived' and _head_name(by[t].raw) in said}:
                    along |= more
                    said |= set().union(*(asks[t] for t in more))
                to = _home_of_what_lasts({s} | along, view, groups)
                others = {t for t in groups[to] if t in by} if to is not None else set()
                if any(users[t] & (g - along - {s}) for t in along):
                    continue                                # the endings ask it too
            home = [q for q in groups if others & q]
            if g not in groups or not others or len(home) != 1 or home[0] == g or not others <= home[0]:
                continue
            go = {s} | along
            own = set(go)                                   # with what ends it, if only it asks that: `travels(P)`
            while more := {t for t in g - own if t in by and by[t].head_kind == 'derived' and users[t] and users[t] <= own}:
                own |= more
            if ending or all(t in by and by[t].head_kind == 'derived' and users[t] and users[t] <= said_ends | g - own for t in g - own):
                go = own                                    # among the endings (review 42), or if only names for the endings are left (review 44)
            rest = g - go
            if any(t in by and by[t].head_kind == 'derived' and _head_name(by[t].raw) in asks[s] for t in rest):
                continue                                    # what ends it is said here
            now = whole_endings(nodes, [x for x in groups if x not in (g, home[0])] + [home[0] | go] + ([rest] if rest else []))
            if rest in now and one_rule(rest) and all(t in by and by[t].head_kind == 'derived' for t in rest):
                where = [q for q in now if q != rest and q & (asked := set().union(*(users[t] for t in rest)) - rest)]
                where = [q for q in where if len(q & asked) == max(len(x & asked) for x in where)]      # with most that ask it (review 44)
                if len(where) == 1 and asked:               # a definition of the endings, `found(P)`
                    now = [q for q in now if q not in (rest, where[0])] + [where[0] | rest]
            meets = rest and rest <= ending and any(q & said_ends and all(t in by and (by[t].head_kind in ('terminal', 'goal', 'fact') or by[t].head_kind
                == 'derived' and users[t] and users[t] <= q) for t in q) for q in now if q != rest)       # `endings_meet` joins a lone ending to those (review 42)
            if rest not in now or not one_rule(rest) or meets:
                groups = now
    return groups


def join_sets(groups, into):
    """`groups` with each key of `into` joined to its group; what is linked is one group, in whatever order it is given."""
    out = [set(g) for g in groups]
    for a, b in into.items():
        linked = [g for g in out if a <= g or b <= g]
        out = [g for g in out if g not in linked] + [set().union(*linked)]
    return [frozenset(g) for g in out]


def _moves_apart(rest, by, beside, inline):
    """`rest` as a list of groups: rules for several moves that no rule asks for are taken apart, each move with the helpers it
    uses. "Nothing to do" was all that such moves, sleeping and waiting for the light, had in common. A helper that could stand in the rules themselves
    (`inline`) binds nothing and goes along with each. Where a rule records or shows every move, `next(chose(P, M)) :- does(P, M)`, moves that
    ask the same facts stay together: rock, paper and scissors are one choice. Anything else is left whole."""
    effects = {m for n in by.values() if n.raw[0] == '<=' for m in _moves_asked(n.raw[2:])}
    every = {m for m in effects if _var(m)}
    moves, helpers = collections.defaultdict(set), {}
    for s in rest - beside:
        n = by[s]
        if n.head_kind == 'legal' and n.raw[0] == '<=' and len(n.raw[1]) == 3:
            name = n.raw[1][2] if isinstance(n.raw[1][2], str) else n.raw[1][2][0]
            if name in effects - every or _var(name):
                return [rest]
            moves[name].add(s)
        elif n.head_kind == 'derived':
            helpers[s] = _head_name(n.raw)
        else:
            return [rest]
    if len(moves) < 2:
        return [rest]
    parts, seen = [], collections.Counter()
    for name in sorted(moves):
        part, size = set(moves[name]), 0
        while len(part) != size:
            size = len(part)
            asked = {c for s in part if by[s].raw[0] == '<=' for t in by[s].raw[2:] for c, _no in _calls(t)}
            part |= {s for s, h in helpers.items() if h in asked}
        seen.update(part)
        parts.append(frozenset(part))
    if set(seen) != rest - beside or any(k > 1 and s not in inline for s, k in seen.items()):
        return [rest]                                       # a definition that two of them use, or one that none does
    if every:
        behind, alike = _facts_behind(list(by.values())), collections.defaultdict(set)
        for part in parts:
            alike[frozenset(f for s in part if by[s].head_kind == 'legal' for f in behind(by[s]))] |= part
        parts = [frozenset(alike[k]) for k in sorted(alike, key=sorted)]
    return parts + ([rest & beside] if rest & beside else []) if len(parts) > 1 else [rest]


def followed(view, aside):
    """{statement that only hands something on: the statements it goes with}: the rules of what it hands on, the rules that use a mere name, or
    its twin, as `v23.attacher` has it (`aside` as `v23.analyse` gives it)."""
    ids, defined = {n.index: n.node_id for n in view}, collections.defaultdict(set)
    for n in view:
        head = getattr(n, 'original_raw', n.raw)
        defined[_head_name(head)].add(n.index)
    out = {}
    for i, what in (aside or {}).items():
        with_it = {what} if isinstance(what, int) else set(what[1]) if isinstance(what, tuple) else defined[what]
        out[ids[i]] = {ids[k] for k in with_it if k != i and k in ids}
    return out


def join_turns(nodes, groups, view=None, aside=None):
    """Piece 32: that the turn passes, and that the others have nothing to do meanwhile, is one rule of the game, for any number of
    players and however it is written (2026-12-29): `legal(P, noop) :- role(P) & ~true(control(P))` had counted as company for the list
    of the players, and the rule that passes the turn was left alone. Decided by what the rules say (`turn_rules`), not by
    where they stand:
    - a group of nothing but the one joins the group of nothing but the other; the list of the players, tables, and a
      move that only needs the turn do not count.
    - if only the rules that pass the turn have a group of their own, what lets the others do nothing comes to it. A single
      rule left where it was goes to the one group with a definition it cannot do without, or that changes a fact it reads, or stands alone.
    - with endings, all these rules leave together, unless an ending asks what is allowed, or a single rule would be left; also if an ending
      asks whose turn it is (review 41: until then they stayed, in some wordings). Both are said of any player, `role(P)`, and so "whose turn it is" had come to "a draw".
    The rules are taken as they are understood (`view`), so a turn that is told through a name, or through `after`, is seen (2026-12-30);
    a statement that only hands something on then goes where those went that it goes with (`followed`)."""
    users, before, asking = followed(view, aside) if view is not None else {}, [frozenset(g) for g in groups], users_in(nodes)
    if view is not None:
        said = {n.node_id: n for n in view if n.node_id not in users}
        nodes = [said.get(n.node_id, n) for n in nodes]
    names, read = set(users), [n for n in nodes if n.node_id not in users]
    by, groups, one_rule = {n.node_id: n for n in nodes}, [frozenset(g) for g in groups], _one_rule(nodes)
    beside = {s for s, n in by.items() if n.head_kind in ('role', 'fact')}
    ends, behind = {s for s, n in by.items() if n.head_kind in ('terminal', 'goal')}, _facts_behind(nodes)
    legal = _reads_legal(nodes)
    # "there is no square where P can place" cannot be said without a definition; any other condition could also stand in the rule itself
    needed = {_head_name(n.raw) for n in nodes if n.head_kind == 'derived' and n.raw[0] == '<='
              and set().union(*(_variables(g, set()) for g in n.raw[2:])) - _variables(n.raw[1], set())}
    rules = collections.Counter(_head_name(n.raw) for n in nodes if n.head_kind == 'derived')
    inline = {n.node_id for n in nodes if n.head_kind == 'derived' and rules[_head_name(n.raw)] == 1 and _head_name(n.raw) not in needed}
    says = {_head_name(by[s].raw): by[s].raw[2:] for s in inline if by[s].raw[0] == '<='}

    def denied(part):
        """The definitions that a rule of `part` denies, also under names that could be written out: `stuck(P) :- ~canplace(P)`."""
        out, seen, todo = set(), set(), [(t, False) for s in part if by[s].raw[0] == '<=' and by[s].head_kind != 'derived' for t in by[s].raw[2:]]
        while todo:
            term, under = todo.pop()
            for c, no in _calls(term):
                no = no != under
                if no:
                    out.add(c)
                if c in says and (c, no) not in seen:
                    seen.add((c, no))
                    todo += [(t, no) for t in says[c]]
        return out
    for name, (passes, idle, may) in sorted(turn_rules(read).items()):
        both = passes | idle
        for g in list(groups):
            go = g & both
            if g & ends and passes <= g and idle and not any(s in legal for s in g & ends) \
                    and len(g - go - beside) > 1 and not one_rule(g - go - beside):
                groups = [x for x in groups if x != g] + [g - go, go]
        with_ends = [g for g in groups if g & ends and passes <= g]
        if with_ends and idle - with_ends[0]:               # the turn stays with the endings after all: "nothing to do" comes to it (review 41)
            left = [g - idle for g in groups if g != with_ends[0]]
            resting = frozenset()                           # "check", which does nothing but needs the turn, left alone, goes with the turn
            for k, g in enumerate([g for g in groups if g != with_ends[0]]):    # "bet", left alone, goes to the one group that changes what else it reads (review 44)
                if g & idle and left[k] and one_rule(left[k]):
                    if left[k] <= may:
                        resting, left[k] = resting | left[k], frozenset()
                        continue
                    reads = set().union(*(behind(by[s]) for s in left[k])) - {name}
                    home = [j for j, q in enumerate(left) if j != k and any(by[s].raw[0] == '<=' and fluent(by[s]) in reads for s in q if s in by)]
                    if len(home) == 1 and reads:
                        left[home[0]] |= left[k]
                        left[k] = frozenset()
                    elif (home := _home_of_a_move(left[k], nodes, [q if j != k else frozenset() for j, q in enumerate(left)], both, name)) == 'turn':
                        resting, left[k] = resting | left[k], frozenset()
                    elif isinstance(home, int):
                        left[home] |= left[k]               # "stake", which reads nothing else, to what staking does (review 45)
                        left[k] = frozenset()
                    elif len(home := [j for j, q in enumerate(left) if j != k and q and q <= beside and all(asking[s] and asking[s] <= left[k] for s in q)]) == 1:
                        left[home[0]] |= left[k]            # "what one may do is on this list" to the list that only it asks (review 45)
                        left[k] = frozenset()
            if not any(one_rule(rest) for g, rest in zip([g for g in groups if g != with_ends[0]], left) if rest and g & idle):
                groups = [g for g in left if g] + [with_ends[0] | idle | resting]
        alone = [g for g in groups if g & both and g - beside - may - names <= both]
        if any(g & passes for g in alone) and len(alone) > 1:
            groups = [g for g in groups if g not in alone] + [frozenset().union(*alone)]
        elif not any(g & passes for g in alone) and idle and sum(bool(g & passes) for g in groups) == 1 and not any(g >= both for g in groups):
            here = next(g for g in groups if g & passes)    # the turn stands with "knock, if no tile fits", "nothing to do" with the players (review 42)
            wait = set(idle)                                # with the name for who waits, if only they use it
            while more := {s for s in by if by[s].head_kind == 'derived' and asking[s] and asking[s] <= wait} - wait:
                wait |= more
            left = [g - wait for g in groups if g != here]
            if not any(one_rule(rest - beside - names) or one_rule(rest) for g, rest in zip([g for g in groups if g != here], left) if rest - beside - names and g & wait):
                rest = here - both - beside - may - names
                home = _home_of_a_move(rest, nodes, left, both, name) if one_rule(rest) else None
                if isinstance(home, int):
                    left[home] |= rest
                    here -= rest
                groups = [g for g in left if g] + [here | wait]
        elif len(alone) == 1 and passes <= alone[0] and not alone[0] & idle:
            there = [g for g in groups if g & idle]         # several, if it was needed equally in each
            left = [part for g in there for part in _moves_apart(g - idle - names, by, beside, inline) if part]
            now = [g for g in groups if g not in (alone[0], *there)] + [alone[0] | idle] + left
            into = {}
            for rest in left:                               # what is left there, if it is a single rule: where does it belong?
                if not one_rule(rest - beside - inline or rest - beside):
                    continue
                others = [x for x in now if x != rest]
                asked = denied(rest) & needed
                told = [x for x in others if any(by[s].head_kind == 'derived' and _head_name(by[s].raw) in asked for s in x if s in by)]
                reads = set().union(*(behind(by[s]) for s in rest)) - {name}
                made = [x for x in others if any(s in by and by[s].raw[0] == '<=' and by[s].raw[1][0] == 'next'
                                                 and _head_name(by[s].raw[1][1]) in reads for s in x)]
                home = told if len(told) == 1 else made
                if len(home) == 1:                          # with several there is no telling which: a rule may stand alone
                    into[rest] = home[0]
            groups = join_sets(now, into) if there else groups
        for g in list(groups):                              # with another rule of more than one statement, such as hitting, it is two rules (review 44)
            rest = g - both - beside - may - names
            if idle and both <= g and not g & ends and any(by[s].raw[0] == '<=' and _head_name(by[s].raw) == 'next' for s in rest) \
                    and not one_rule(rest) and not one_rule(g - both):
                groups = [x for x in groups if x != g] + [g - both, both]
        here, lone = [g for g in groups if both <= g], [g for g in groups if g & may and g <= may | beside and one_rule(g & may) and all(by[s].head_kind == 'legal' for s in g & may)]
        if len(here) == 1 and lone:                         # "skip", with nothing but a table, such as who is on which side: the table would leave it alone (review 45)
            groups = [g for g in groups if g not in (*here, *lone)] + [here[0].union(*(g & may for g in lone))] + [g - may for g in lone if g - may]
    loose = {s for g in before if g not in groups for s in g & names if users[s]}
    todo = set(loose)
    groups = [g - loose for g in groups if g - loose]
    while todo:                                             # they go with the others; first those that wait for none of their kind
        ready = {s for s in todo if not users[s] & todo} or todo
        most = {s: max(len(users[s] & g) for g in groups) for s in ready}
        groups = [g | {s for s in ready if most[s] and len(users[s] & g) == most[s]} for g in groups] + [frozenset({s}) for s in sorted(ready) if not most[s]]
        todo -= ready
    return groups


def _reads_legal(nodes):
    """The statements that ask what is allowed, `legal(P, M)`, also through helpers."""
    calls = {n.node_id: _atoms_in(n.raw[2:], set()) if n.raw[0] == '<=' else set() for n in nodes}
    found, names = set(), {'legal'}
    while True:
        more = {n.node_id for n in nodes if calls[n.node_id] & names} - found
        if not more:
            return found
        found |= more
        names |= {_head_name(n.raw) for n in nodes if n.node_id in more and n.head_kind == 'derived'}


def players_with_setup(nodes, groups, setup):
    """Piece 15: the list of the players (`role` facts) says who plays, as the starting position says where the pieces
    stand: it goes with it, not with a rule that happens to name every player, so that taking such a rule away does
    not take the players away. A helper that only names `role` goes along. Not without a starting position, nor if it
    would leave a single rule, with or without the helpers that only this rule uses (a mere name may be left alone:
    it is no rule). All the players go or none."""
    roles = {n.node_id for n in nodes if n.head_kind == 'role' or n.head_kind == 'derived' and len(n.raw) == 3
             and n.raw[0] == '<=' and not isinstance(n.raw[2], str) and n.raw[2][0] == 'role'
             and sum(m.head_predicate == n.head_predicate for m in nodes) == 1}
    if not setup or not roles:
        return groups, setup
    one_rule = _one_rule(nodes)
    defined = {n.node_id for n in nodes if n.head_kind == 'derived'}
    users, given, groups = users_in(nodes), groups, [set(g) for g in groups]
    players = {n.raw[1] for n in nodes if n.head_kind == 'role' and isinstance(n.raw[1], str)}
    effects, behind = effect_moves([n.raw for n in nodes]), _facts_behind(nodes)
    for g in list(groups):                                  # "has won" stood with the only player: it goes to the one group with most that ask it (review 43)
        rest = g - roles
        if g & roles and rest and rest <= defined and one_rule(rest):
            asking = set().union(*(users[s] for s in rest)) - rest
            count = {k: len(q & asking) for k, q in enumerate(groups) if q is not g and q & asking}
            home = [k for k in count if count[k] == max(count.values())]
            if len(home) == 1:
                groups[home[0]] |= rest
                g -= rest
        only = [n for n in nodes if n.node_id in rest and n.head_kind != 'fact'] if g & roles else []
        only = [n for n in only if n.head_kind == 'legal'] + [n for n in only if n.head_kind != 'legal']
        if not only or only[0].head_kind != 'legal' or not one_rule(rest):
            continue
        move = _head(only[0])[2] if isinstance(_head(only[0])[2], str) else _head(only[0])[2][0]
        if any(move not in _moves_asked(n.raw[2:]) for n in only[1:]):          # what it brings may come along: who sees it
            continue
        if move in effects:                                 # "a player may turn a lamp" goes to the one group with most of what turning does (review 43)
            does = {n.node_id for n in nodes if n.raw[0] == '<=' and move in _moves_asked(n.raw[2:])} - rest
            home = [q for q in groups if q is not g and 2 * len(q & does) > len(does)]
            stage = True
        else:                                               # "nothing to do" outside one's stage: with the one group that changes the stage (review 43)
            asked = behind(only[0])
            home = [q for q in groups if q is not g and any(fluent(n) in asked for n in nodes if n.node_id in q and n.raw[0] == '<=')]
            start = [_head(n)[1] for n in nodes if _head_name(n.raw) == 'init' and _head_name(_head(n)[1]) in asked]
            stage = len(asked) == len(start) == 1 and not _atoms_in(start[0], set()) & players     # one for the whole game; not where each player stands
        if stage and len(home) == 1:
            home[0].update(rest)
            g -= rest
    left = [g - roles for g in groups if g & roles]         # a definition with its helper is no rule left alone (review 38)
    go = set() if any(one_rule(rest) and not (len(rest) > 1 and rest <= defined) for rest in left) else roles
    groups = groups if go else given                        # the definition goes only if the players do
    return [frozenset(set(g) - go) for g in groups if set(g) - go], type(setup)(set(setup) | go)


def understood(forms, ids):
    """(the rules of `forms` as the method reads them, ids of statements that only hand something on). A turn change written
    through `after`, a condition under a name of its own or a renamed keyword is so the same rule as without."""
    from lgref.identify import v23
    with scope():
        nodes = named_nodes(forms, ids)
        view, _views, aside = v23.analyse(nodes, v23.RULES_C3F12L, with_twins=True)
    return view, {ids[i] for i in aside}


def exchanged(a, b, players):
    """Whether the rule `b` is `a` with the two players exchanged, and with them the facts that are about one player each:
    `legal(x, noop) :- true(control(o))`, or with `control_o` and `control_x` for the two facts."""
    turned, said = _put(a, dict(zip(players, players[::-1]))), _normal_text(b)
    if _normal_text(turned) == said:
        return True
    mine, other = (sorted(x for x in _atoms_in(f, set()) if x.startswith('f:')) for f in (a, b))
    if turned == a or not mine or len(mine) != len(other) or len(mine) > 3 or set(mine) & set(other):
        return False                                        # it names no player, or no fact of one player
    return any(_normal_text(_rename(turned, dict(zip(mine, order)))) == said for order in itertools.permutations(other))


def lone_cases(grouping, split, view, aside):
    """`grouping` after a rule read as its two cases (`player_cases`) is one statement again: the two were a group, so
    nothing looked for a home for it. A rule left alone so joins the one group that changes what it reads, also if that
    is a single statement: "nothing to do when it is not your turn" and "the turn passes"; a definition joins the one group
    that uses it, and endings stay. Two rules that are each
    other with the players exchanged are one rule too. `split`: ids of the rules read as cases; `view`, `aside`: the
    rules as they are read (`understood`)."""
    from lgref.identify.v23_lone import Flow
    flow, setup = Flow([n for n in view if n.node_id not in aside]), frozenset(grouping.info.get('setup') or ())
    groups = [frozenset(g) for g in grouping.groups]
    join, by = {}, {n.node_id: n.raw for n in view if n.node_id not in aside}
    players = sorted({f[1] for f in by.values() if f[0] == 'role' and len(f) == 2 and isinstance(f[1], str)})

    def one_rule(g):
        """Whether `g` is one rule read as its two cases, or written out as them."""
        if len(g) == 1:
            return g <= split
        if len(g) != 2 or len(players) != 2 or not g <= set(by):
            return False
        a, b = (by[s] for s in g)
        return a[0] == b[0] == '<=' and exchanged(a, b, players)
    kind = {n.node_id: n.head_kind for n in view}
    for k, g in enumerate(groups):
        if one_rule(g - aside) and not any(kind.get(s) in ('goal', 'terminal') for s in g):
            names = {_head_name(by[s]) for s in g & set(by) if kind[s] == 'derived'}
            if names:                                       # a definition goes to the one group that uses it, or stays
                to = {j for j, x in enumerate(groups) if j != k and any(
                    _atoms_in(by[y][2:], set()) & names for y in x & set(by) if by[y][0] == '<=')}
                if len(to) == 1:
                    join[k] = to
                continue
            reads = set().union(*(flow.reads.get(s, set()) for s in g))
            to = {j for j, x in enumerate(groups) if j != k and x != setup
                  and any(flow.writes.get(y, set()) & reads for y in x)}
            if reads and (len(to) == 1 or all(len(groups[j] - aside) == 1 for j in to)):
                join[k] = to                                # with a fact for each player, its two halves stand alone
    whole = {k: {k} for k in range(len(groups))}
    for a, b in ((a, b) for a, to in join.items() for b in to):
        both = whole[a] | whole[b]
        for k in both:
            whole[k] = both
    grouping.groups = [frozenset().union(*(groups[k] for k in part))
                       for part in dict.fromkeys(frozenset(p) for p in whole.values())]
    grouping.core = list(grouping.groups)
    if join and hasattr(grouping, 'candidates'):    # what an experiment deletes are the groups shown now
        from lgref.identify.v2 import Candidate
        pool, contexts = grouping.info['n_pool'], grouping.info['n_pool_contexts']
        shown = [Candidate(g, (), 'display', contexts) for g in grouping.groups if g != setup]
        grouping.candidates = grouping.candidates[:pool] + shown
        grouping.contexts = grouping.contexts[:contexts] + [[(g, frozenset()) for g in grouping.groups]]
        grouping.info['n_candidates'] = pool + len(shown)
    return grouping


def player_cases(forms, view):
    """([rule for each reading], [position it comes from], {position of a table's fact: positions of its users}, {positions
    of the rules about the players only}): each rule
    with a condition that is a table of the two players only, `opponent(P, Q)` or `side(P)`, is read as its two cases,
    if it says nothing but which player it is about: no other variables, and no helper, which would already say where
    the rule belongs. Both are asked of the rule as it is read (`view`, see `understood`).

    `next(control(Q)) :- true(control(P)) & opponent(P, Q)` and the two rules for x and o allow the same games. Read as
    cases, a small game keeps as many rules as it has when they are written out. Nothing is read so if there are `few`."""
    players = sorted({f[1] for f in forms if f[0] == 'role' and len(f) == 2 and isinstance(f[1], str)})
    facts, ruled = collections.defaultdict(dict), set()
    for i, f in enumerate(forms):
        h = f[1] if f[0] == '<=' else f
        if f[0] == '<=':
            ruled.add(h[0] if isinstance(h, tuple) else h)
        elif f[0].startswith('r:') and len(f) in (2, 3) and all(isinstance(x, str) for x in f):
            facts[f[0], len(f) - 1][i] = f[1:]
    if len(players) == 2 and any(g[0] == OTHER for f in forms if f[0] == '<=' for g in f[2:]):
        facts[OTHER, 2] = {-1: tuple(players), -2: tuple(players[::-1])}
    tables = {}
    for (name, size), rows in facts.items():
        if name in ruled or len(players) != 2 or len(rows) != 2 or sum(n == name for n, _s in facts) > 1:
            continue
        a, b = players
        if set(rows.values()) == ({(a, b), (b, a)} if size == 2 else {(a,), (b,)}):
            tables[name] = rows

    def about_players(f):
        """Whether the rule `f` says only which player it is about."""
        said = {x for g in f[2:] if isinstance(g, tuple) and g[0] in tables for x in g[1:]}
        return bool(said) and not _variables(f, set()) - said and not any(
            g[0] not in tables and _head_name(g if g[0] != 'not' else g[1]).startswith('r:') for g in f[2:])
    out, source, users = [], [], collections.defaultdict(set)
    about = {i for i, (f, read) in enumerate(zip(forms, view)) if f[0] == read[0] == '<=' and about_players(read)
             and any(g[0] in tables for g in f[2:])}
    split = about
    if few(about | set(written_out(forms, view)), forms):   # however each of them is written
        split = {i for i in about if any(g[0] == OTHER for g in forms[i][2:])}      # there is no table: only the cases can be said
    for i, f in enumerate(forms):
        if i not in split:
            out.append(f)
            source.append(i)
            continue
        goals = [g for g in f[2:] if g[0] in tables]
        for g in goals:
            users[g[0]].add(i)
        rest, made = ('<=', f[1]) + tuple(g for g in f[2:] if g not in goals), []
        names = sorted({x for g in goals for x in g[1:] if _var(x)})
        for values in itertools.product(players, repeat=len(names)):
            put = dict(zip(names, values))
            if all(tuple(put.get(x, x) for x in g[1:]) in set(tables[g[0]].values()) for g in goals):
                made.append(_put(rest, put))
        for rule in made or [f]:
            out.append(rule)
            source.append(i)
    denied = {name for f in out if f[0] == '<=' for name in tables if name in _atoms_in(f, set())}
    gone = {i: set(users[name]) for name, rows in tables.items() if users[name] and name not in denied for i in rows if i >= 0}
    return [f for f, i in zip(out, source) if i not in gone], [i for i in source if i not in gone], gone, about


#: The table of the two players of a game that has none, only while the rules are read.
OTHER = 'r:#other'


def opponents(forms):
    """(the two players, names of the tables that say of each who the other is), or ((), []) if there are not two."""
    players = tuple(sorted({f[1] for f in forms if f[0] == 'role' and len(f) == 2 and isinstance(f[1], str)}))
    if len(players) != 2:
        return (), []
    rows, ruled = collections.defaultdict(set), {_head_name(f[1]) for f in forms if f[0] == '<='}
    for f in forms:
        if f[0] != '<=' and f[0].startswith('r:'):
            rows[f[0]].add(f[1:])
    return players, sorted(name for name, of in rows.items() if name not in ruled and of == {players, players[::-1]})


def one_has_the_turn(forms, view, aside=()):
    """The facts that exactly one of two players has at any time: one has it at the start, and the `next` rules for it, as they
    are read (`view`), hand it from the one who has it to one player, whoever has it. Such a rule may ask what was moved, but
    nothing else about the game, and nothing about who has the turn except in the fact itself, `role`, `distinct` and tables of the two."""
    players, tables = opponents(forms)
    start, rules = collections.defaultdict(list), collections.defaultdict(list)
    for i, f in enumerate(forms):
        h = f[1] if f[0] == '<=' else f
        if h[0] == 'init':
            if isinstance(h[1], str) and _var(h[1]):
                return set()                                # any fact may hold at the start
            start[_head_name(h[1])].append(f)
    for i, f in enumerate(view):
        if f[0] == '<=' and f[1][0] == 'next' and i not in aside:
            if isinstance(f[1][1], str) and _var(f[1][1]):
                continue                                    # it may set any fact but these
            rules[_head_name(f[1][1])].append(f)

    def hands_on(name, rule):
        """{(who has it, who gets it)} by this rule, or None if it asks for anything else."""
        head, mine, free = rule[1][1], [], []
        for g in rule[2:]:
            t = g[1] if g[0] == 'not' else g
            if t[0] in ('role', 'distinct') or t[0] in tables or t[0] == 'true' and _head_name(t[1]) == name:
                mine.append(g)
            elif t[0] == 'true':
                return None
            else:
                free.append(g)
        if not isinstance(head, tuple) or len(head) != 2 or not all(isinstance(x, str) for x in head):
            return None
        about = sorted(_variables(head, set()).union(*(_variables(g, set()) for g in mine)))
        if set(about) & set().union(*(_variables(g, set()) for g in free)) or len(about) > 4 \
                or any(isinstance(g, tuple) and g[0] not in ('does',) and not g[0].startswith('r:') for g in free):
            return None
        out = set()
        for has in players:
            for values in itertools.product(players, repeat=len(about)):
                put = dict(zip(about, values))

                def holds(g):
                    if g[0] == 'not':
                        return not holds(g[1])
                    if g[0] == 'true':
                        return len(g[1]) == 2 and put.get(g[1][1], g[1][1]) == has
                    said = [put.get(x, x) for x in g[1:]]
                    return said[0] in players if g[0] == 'role' else len(said) == 2 and said[0] != said[1]
                if all(holds(g) for g in mine):
                    if put.get(head[1], head[1]) not in players:
                        return None                         # the bank's turn, or nobody's
                    out.add((has, put.get(head[1], head[1])))
        return out
    found, gone = set(), never_kept([f for i, f in enumerate(view) if i not in aside])
    for name, of in rules.items():
        if gone is not None and name not in gone:
            continue
        if len(start[name]) != 1 or start[name][0][0] != 'init' or len(start[name][0][1]) != 2 or start[name][0][1][1] not in players:
            continue
        gets = [hands_on(name, f) for f in of]
        if all(x is not None for x in gets) and sorted(a for a, _b in set().union(*gets)) == list(players):
            found.add(name)
    return found


def moves_as_turn(forms):
    """(`forms` with "who made a move had the turn" read as "it was their turn" in the rules that pass it on, {position of a rule: position of
    the rule that then says the same}) (the user, 2026-12-30).

    With two players of whom exactly one has the turn, that one makes a move and the other does nothing. So one rule with
    `does(Q, mark(M, N))` for each kind of move, `does(P, noop)`, and a definition `moved(Q)` with a rule for each kind of
    move ask no more than `true(control(Q))` or its denial. Only if every rule for the fact can be read so: where taking two
    gives another turn, the move matters (`turns_by_move`)."""
    players, tables = opponents(forms)
    legal = [f for f in forms if (f[1] if f[0] == '<=' else f)[0] == 'legal']
    if not players or not legal or any(f[0] != '<=' or len(f[1]) != 3 for f in legal) or not any(
            g[0] == 'does' for f in forms if f[0] == '<=' for g in f[2:]):
        return forms, {}

    def kind(move):
        return (move[0], len(move)) if isinstance(move, tuple) else (move, 0)

    def turn_of(goal, name):
        return goal[1][1] if goal[0] == 'true' and isinstance(goal[1], tuple) and goal[1][0] == name and len(goal[1]) == 2 else None

    def not_mine(body, name, who):
        """Whether the conditions say that `who` has not the turn."""
        for g in body:
            if g[0] == 'not' and turn_of(g[1], name) == who:
                return True
            other = turn_of(g, name)
            if other and other != who and ({other, who} == set(players) or any(
                    (x[0] in tables or x[0] == 'distinct') and set(x[1:]) == {other, who} for x in body)):
                return True
        return False
    for name in sorted({g[1][0] for f in legal for g in f[2:] if turn_of(g, _head_name(g[1]) if g[0] == 'true' else '') == f[1][1]}):
        real = {kind(f[1][2]) for f in legal if any(turn_of(g, name) == f[1][1] for g in f[2:])}
        idle = {kind(f[1][2]) for f in legal if not any(turn_of(g, name) == f[1][1] for g in f[2:])}
        if real & idle or any(_var(k[0]) for k in real | idle) or not all(
                kind(f[1][2]) in real or not_mine(f[2:], name, f[1][1]) for f in legal):
            continue

        def as_turn(f):
            """(the kinds of move asked, None for doing nothing; the rule with the turn for it), or None if it cannot be read so."""
            for k, g in enumerate(f[2:], 2):
                if g[0] == 'or' and len({x[1] for x in g[1:] if x[0] == 'does'}) == 1 and all(x[0] == 'does' for x in g[1:]):
                    each = [as_turn(f[:k] + (x,) + f[k + 1:]) for x in g[1:]]
                    if all(x and x[0] for x in each) and len({x[1] for x in each}) == 1:
                        return frozenset().union(*(x[0] for x in each)), each[0][1]
                if g[0] != 'does':
                    continue
                rest, move = f[1:k] + f[k + 1:], g[2]
                asked, free = ('true', (name, g[1])), move[1:] if isinstance(move, tuple) else ()
                if kind(move) in real and all(isinstance(x, str) and _var(x) for x in free) and len(set(free)) == len(free) \
                        and not set(free) & set().union({g[1]}, *(_variables(x, set()) for x in rest)):
                    return frozenset({kind(move)}), ('<=', f[1]) + tuple(x for x in f[2:k] if x != asked) + (asked,) + tuple(x for x in f[k + 1:] if x != asked)
                if {kind(move)} == idle and not free:
                    return None, ('<=', f[1]) + f[2:k] + (('role', g[1]), ('not', asked)) + f[k + 1:]
            return None
        out, folded, said = list(forms), {}, set()

        def fold(at):
            """Reads the rules at these positions so, if they are one for every kind of move or ask who did nothing; those left."""
            sets, left = collections.defaultdict(dict), []
            for i in at:
                got = as_turn(out[i])
                if not got:
                    left.append(i)
                elif got[0] is None:
                    out[i] = got[1]
                else:
                    sets[_normal_text(got[1])][i] = got
            for _text, got in sorted(sets.items()):
                those = sorted((_normal_text(out[i]), i, rule) for i, (_kinds, rule) in got.items())
                if frozenset().union(*(kinds for kinds, _rule in got.values())) != real:
                    left += [i for _t, i, _r in those]
                    continue
                first = those[0][1]
                out[first] = those[0][2]
                folded.update({i: first for _t, i, _r in those[1:]})
            return left
        defined = collections.defaultdict(list)
        for i, f in enumerate(forms):
            if (f[1] if f[0] == '<=' else f)[0].startswith('r:'):
                defined[(f[1] if f[0] == '<=' else f)[0]].append(i)
        passing = [i for i, f in enumerate(forms) if f[0] == '<=' and f[1][0] == 'next' and _head_name(f[1][1]) == name]
        for helper, at in sorted(defined.items()):          # moved(P) :- does(P, mark(M, N)), asked only by the rules that pass the turn on
            users = {i for i, f in enumerate(forms) if f[0] == '<=' and helper in {c for g in f[2:] for c, _no in _calls(g)}}
            if users and users <= set(passing) and all(forms[i][0] == '<=' and len(forms[i]) == 3 and forms[i][2][0] == 'does' and forms[i][1][1:] == (forms[i][2][1],)
                   and _var(forms[i][2][1]) and kind(forms[i][2][2]) in real for i in at) and not fold(at):
                said.add(helper)
        for i in passing:
            out[i] = out[i][:2] + tuple(('true', (name, g[1])) if g[0] in said else ('not', ('true', (name, g[1][1])))
                                        if g[0] == 'not' and g[1][0] in said else g for g in out[i][2:])
        fold([i for i in passing if any(g[0] == 'does' for g in out[i][2:])])
        if out == list(forms) or any('does' in {c for g in out[i][2:] for c, _no in _calls(g)} for i in passing if i not in folded):
            continue
        kept = [i for i in range(len(out)) if i not in folded]
        now = [out[i] for i in kept]
        nodes, aside = understood(now, [str(i) for i in range(len(kept))])
        if name in one_has_the_turn(now, [n.raw for n in nodes], {int(i) for i in aside}):
            return out, folded
    return forms, {}


def turn_by_table(forms):
    """`forms` with "it is not P's turn" said as "it is the other player's turn" in rules about the players only.

    With two players of whom exactly one has the turn (`one_has_the_turn`), `role(P) & ~true(control(P))`, `role(P) &
    distinct(P, Q) & true(control(Q))` and `opponent(Q, P) & true(control(Q))` say the same. The last is taken; `player_cases` or
    `one_for_both` read on from there. A game without such a table gets OTHER, and `player_cases` always takes that apart. The player who has the turn stands first."""
    players, tables = opponents(forms)
    if not players or len(tables) > 1 or not any(
            f[0] == '<=' and any(g[0] == 'distinct' or g[0] == 'not' and g[1][0] == 'true' for g in f[2:]) for f in forms):
        return forms
    table, (nodes, aside) = (tables or [OTHER])[0], understood(forms, [str(i) for i in range(len(forms))])
    turns, out = one_has_the_turn(forms, [n.raw for n in nodes], {int(i) for i in aside}), list(forms)

    def asks_turn(g):
        return g[0] == 'true' and _head_name(g[1]) in turns and isinstance(g[1], tuple) and len(g[1]) == 2
    for i, f in enumerate(forms):
        if f[0] != '<=' or not turns:
            continue
        goals, said = list(f[2:]), [g for g in f[2:] if asks_turn(g)]
        denied = [g for g in goals if g[0] == 'not' and asks_turn(g[1])]
        roles = {g[1] for g in goals if g[0] == 'role'}
        apart = [g for g in goals if g[0] == 'distinct']
        if len(denied) == 1 and denied[0][1][1][1] in players and all(g in denied or g == ('role', denied[0][1][1][1]) for g in goals):
            fact, who = denied[0][1][1]                     # written for each player: no table is needed
            out[i] = f[:2] + (('true', (fact, players[players[0] == who])),)
            continue
        if len(denied) == 1 and not said and not apart and roles == {denied[0][1][1][1]}:
            who, has = denied[0][1][1][1], _cases(1)[0]
            goals = [g for g in goals if g != denied[0]] + [('true', (denied[0][1][1][0], has))]
        elif len(said) == 1 and not denied and len(apart) == 1 and said[0][1][1] in apart[0][1:] and len(set(apart[0][1:])) == 2:
            has, who = said[0][1][1], next(x for x in apart[0][1:] if x != said[0][1][1])
            if not roles <= {who, has} or who not in roles:
                continue
            goals = [g for g in goals if g != apart[0]]
        else:
            continue
        if not all(_var(x) for x in (who, has)):
            continue
        goals = [g for g in goals if g[0] != 'role']
        others = [g for g in goals if not asks_turn(g)]
        if not others or tables and f[1][0] != 'legal' and not {who, has} & set().union(*(_variables(g, set()) for g in others)):
            out[i] = f[:2] + tuple(goals) + ((table, has, who),)
    return out


def written_out(forms, view):
    """{position of a rule about the players only: position of the same rule with the two exchanged}, each pair once. `view`:
    the rules as they are read."""
    players, tables = opponents(forms)
    if not players:
        return {}
    turn, at, pairs = dict(zip(players, players[::-1])), {}, {}
    for i, f in enumerate(forms):
        at.setdefault(_normal_text(f), i)

    def only_players(f):
        return f[0] == '<=' and not _variables(f, set()) and not any(
            _head_name(g if g[0] != 'not' else g[1]).startswith('r:') for g in f[2:])
    for i, f in enumerate(forms):
        if f[0] == '<=' and set(players) <= _constants(('',) + f[1:], set()) and only_players(view[i]):
            k = at.get(_normal_text(_put(f, turn)))
            if k is not None and k != i and k not in pairs and only_players(view[k]):
                pairs[i] = k
    return pairs


def one_for_both(forms):
    """(`forms` with a rule about the players that is written out for each of the two read as one, {position of the second:
    position of the first}): `legal(x, noop) :- true(control(o))` and the same with x and o exchanged are
    `legal(P, noop) :- true(control(Q)) & opponent(Q, P)`, if the game has such a table of the two players.

    The other half of `player_cases`: where there are `few` such rules, however they are written, none is read as its cases, and
    those written so are read as one. Two rules more had changed 17 of the 71 groups of a game of 793 statements. Only
    a rule that says nothing but which player it is about, as there. The player of the conditions stands first in the table."""
    players, tables = opponents(forms)
    if len(tables) != 1:                                    # none, or no telling which one the author would have used
        return forms, {}
    if not any(f[0] == '<=' and set(players) <= _constants(('',) + f[1:], set()) for f in forms):
        return forms, {}
    view, _aside = understood(forms, [str(i) for i in range(len(forms))])
    view = [n.raw for n in view]
    pairs, about = written_out(forms, view), player_cases(forms, view)[3]
    if not pairs or not few(set(pairs) | about, forms):
        return forms, {}
    out, cases = list(forms), {}
    for i, k in pairs.items():
        first, last = sorted((i, k), key=lambda n: _normal_text(forms[n]))
        rule = _put(forms[first], dict(zip(players, _cases(2))))
        inside = [x for x in _cases(2) if x not in _variables(rule[1], set())] or [_cases(2)[0]]
        out[first] = rule + ((tables[0], inside[0], next(x for x in _cases(2) if x != inside[0])),)
        cases[last] = first
    return out, cases


#: Written-out cases are read as one rule if they are this share or more of the rules that have a condition.
WRITTEN_OUT = 0.03


def _masked(term):
    """`term` as text with every variable as `?` and every constant as `#`, parts without an order sorted."""
    if not isinstance(term, tuple):
        return '?' if _var(term) else '#'
    parts = [_masked(x) for x in term[1:]]
    return '(%s %s)' % (term[0] if isinstance(term[0], str) else _masked(term[0]),
                        ' '.join(sorted(parts) if term[0] in UNORDERED else parts))


def _constants(term, out):
    for x in term[1:]:
        if isinstance(x, tuple):
            _constants(x, out)
        elif not _var(x):
            out.add(x)
    return out


def _put(term, put):
    """`term` with the constants or variables in `put` replaced, names in front of arguments left alone."""
    if not isinstance(term, tuple):
        return put.get(term, term)
    return (term[0] if isinstance(term[0], str) else _put(term[0], put),) + tuple(_put(x, put) for x in term[1:])


def _cases(size):
    """Variables for the columns of a table. No variable of a game has a `#`."""
    return tuple('?#case%d' % n for n in range(size))


def _in_own_order(rule, size):
    """(`rule` with its case variables numbered as the rule itself tells them apart, all ways to give the columns of the
    table these numbers that leave this rule), or None if there are more than TRIALS ways to try. Names decide only
    between orders that are the same without them."""
    cases = _cases(size)

    def nameless(term):
        if not isinstance(term, tuple):
            return term if term.startswith(('?', 'case ')) else '#'
        name = nameless(term[0]) if isinstance(term[0], tuple) else term[0][:2] if term[0][1:2] == ':' else term[0]
        return (name,) + tuple(map(nameless, term[1:]))

    def told(turn):
        fixed = _put(rule, dict(zip(cases, ('case %d' % n for n in turn))))
        return _normal_text(nameless(fixed)), _normal_text(fixed)
    alike = collections.defaultdict(list)                   # what the rule says of one column -> the columns
    for n, x in enumerate(cases):
        alike[_normal_text(nameless(_put(rule, {x: 'case x'})))].append(n)
    if math.prod(math.factorial(len(columns)) for columns in alike.values()) > ArgumentOrders.TRIALS:
        return None                                         # too many columns that the rule treats alike
    turns = []
    for order in itertools.product(*(itertools.permutations(alike[key]) for key in sorted(alike))):
        order = [n for part in order for n in part]         # the columns by their numbers
        turns.append(tuple(map(order.index, range(size))))
    ways = sorted((told(turn), turn) for turn in turns)
    return _put(rule, dict(zip(cases, (cases[n] for n in ways[0][1])))), [
        turn for said, turn in ways if said == ways[0][0]]


def _slots(goal):
    """[(slot, term)] for the arguments of a condition or a head: a slot is an argument of a kind of fact, of move, or of a relation."""
    if goal[0] in ('true', 'next', 'init') and len(goal) == 2:
        what = goal[1]
        return [(('fact', what[0], len(what), k), x) for k, x in enumerate(what[1:], 1)] if isinstance(what, tuple) else []
    if goal[0] in ('does', 'legal') and len(goal) == 3:
        what = goal[2]
        kind = what[0] if isinstance(what, tuple) else what
        return [(('mover', kind), goal[1])] * (not _var(kind)) + ([(('move', what[0], len(what), k), x) for k, x in enumerate(what[1:], 1)] if isinstance(what, tuple) else [])
    if goal[0] == 'role':
        return [(('player',), goal[1])]
    return [((goal[0], len(goal), k), x) for k, x in enumerate(goal[1:], 1)] if goal[0] not in ('distinct', 'not', 'or', 'and', 'goal') else []


def _atoms(goal):
    """The conditions of a condition: itself, or those under its `not`, `or` and `and`."""
    if not isinstance(goal, tuple):
        return []
    return [x for g in goal[1:] for x in _atoms(g)] if goal[0] in ('not', 'or', 'and') else [goal]


def values_of(forms):
    """{slot: every constant that can ever stand there}, proved from the rules (2026-12-30), without the slots for which nothing is
    proved. A constant gets into a slot through a fact, or a rule whose variable can be it in every condition that it stands in."""
    heads, of, open_to_all = [], collections.defaultdict(set), set()
    forms, at = list(forms), 0
    while at < len(forms):
        f, at = forms[at], at + 1
        head, body = (f[1], f[2:]) if f[0] == '<=' else (f, ())
        if not isinstance(head, tuple):
            continue
        if head[0] == 'legal' and len(head) == 3 and isinstance(head[2], str) and _var(head[2]):       # any move there is
            named = [[(h[k], (x[2:] if x[0] == '<=' else (), g)) for x in forms for h in [x[1] if x[0] == '<=' else x] if isinstance(h, tuple) and h[0] == g[0] and len(h) == len(g)]
                     for g in body if isinstance(g, tuple) and head[2] in g[1:] and g[0] not in ('true', 'does', 'not', 'or', 'and', 'legal', 'distinct')
                     for k in [g.index(head[2])]]
            found = next((of for of in named if of and not any(isinstance(m, str) and _var(m) for m, _body in of)), None)
            if found is None:
                open_to_all |= {slot for x in forms for g in (x[1:] if x[0] == '<=' else (x,)) for t in _atoms(g) for slot, _x in _slots(t) if slot[0] in ('move', 'mover')}
            for m, (b, by) in found or ():                  # each move that it names, with what else the rule asks: who has the turn (review 45's pig)
                own = {v: v + '#' for v in _variables(tuple(b), set())}
                forms.append(('<=', ('legal', head[1], m)) + tuple(_put(g, {head[2]: m}) for g in body if g != by) + tuple(_put(g, own) for g in b))
        if head[0] in ('next', 'init') and isinstance(head[1], str) and _var(head[1]) and ('true', head[1]) not in body:
            return {}                                       # some rule may set any fact
        asked = collections.defaultdict(list)
        for g in body:
            for slot, x in _slots(g) if isinstance(g, tuple) else ():
                asked[x].append(slot)
        for slot, x in _slots(head):
            heads.append((slot, x, asked[x] if isinstance(x, str) and _var(x) else None))
    while True:
        before = sum(map(len, of.values())), len(open_to_all)
        for slot, x, asked in heads:
            if asked is None:
                if isinstance(x, str):
                    of[slot].add(x)
                else:
                    open_to_all.add(slot)                   # a term inside a term
                continue
            sure = [of[a] for a in asked if a not in open_to_all]
            if sure:
                of[slot] |= set.intersection(*map(set, sure))
            else:
                open_to_all.add(slot)
        if before == (sum(map(len, of.values())), len(open_to_all)):
            return {slot: frozenset(v) for slot, v in of.items() if v and slot not in open_to_all}


def fold_cases(forms):
    """(`forms` with every set of rules that are the cases of one rule read as that rule, {position of a case: position
    of the rule}), or `forms` as they are if there are few such cases (WRITTEN_OUT).

    "In column 1 ...", "in column 2 ...", and so on for every row of the table of columns, is the rule "in a column C
    ..." with the table as a condition: both descriptions allow the same games. A case is made general by putting
    variables for the constants of one row of a table; then every row of the table must give one of the rules there are,
    and another one each time. Tables have three rows or more: two rules for two players are also how one writes them at
    first. Where the game has no such table, the values that an argument of a move can have are proved from the rules
    (`values_of`), and a rule about a move for each of them is the rule for any (2026-12-30). Not so for definitions: the 28 lines
    of kriegmnk, written out, would come to the endings. A fact of a relation that is no keyword can be a case too. A set of cases that fits in two ways, or shares a
    rule with a set that is as large, stays as it is. Every table that fits is a condition, a symmetric one in both
    directions, so that nothing has to be picked."""
    heads = [(f[1] if f[0] == '<=' else f)[0] if isinstance(f[1] if f[0] == '<=' else f, tuple) else '' for f in forms]
    ruled = {name for name, f in zip(heads, forms) if f[0] == '<='}
    tables = collections.defaultdict(set)
    for name, f in zip(heads, forms):
        if name not in ruled and (name.startswith('r:') or name == 'role') and all(isinstance(x, str) for x in f):
            tables[name, len(f) - 1].add(f[1:])
    tables = {k: rows for k, rows in tables.items() if len(rows) > 2}
    proved, listed = values_of(forms), {frozenset(rows) for rows in tables.values()}
    for rows in {frozenset((x,) for x in v) for slot, v in proved.items() if slot[0] == 'move' and len(v) > 2} - listed:
        tables[' '.join(sorted(x for x, in rows)), 1] = set(rows)        # no list in the game: what the argument can be, proved
    unlisted = {name for name, _size in tables if name not in ruled and not name.startswith('r:') and name != 'role'}
    whole = [f if f[0] == '<=' else ('<=', f) for f in forms]
    text = [_normal_text(f) for f in whole]
    same_rows = collections.defaultdict(list)               # rows -> the tables that have them, as listed or turned
    for k, rows in sorted(tables.items()):
        same_rows[frozenset(rows)].append(k)
    at, alike, found, tried = {}, collections.defaultdict(list), collections.defaultdict(dict), {}
    for i, f in enumerate(whole):
        if heads[i] in ruled or heads[i].startswith('r:'):
            at[text[i]] = i
            alike[_masked(f[1]) + ' '.join(sorted(map(_masked, f[2:])))].append(i)

    def instances(rule, rows):
        """The rules that `rule` gives for the rows, or None if one is missing or stands for two rows."""
        made = set()
        for row in rows:
            made.add(at.get(_normal_text(_put(rule, dict(zip(_cases(len(row)), row))))))
            if None in made:
                return None
        return frozenset(made) if len(made) == len(rows) else None
    for members in alike.values():
        for i in members if len(members) > 2 else ():
            has = _constants(('',) + whole[i][1:], set())
            for rows, names in same_rows.items():
                size = names[0][1]
                names = [name for name, _size in names if name != heads[i]]
                for row in rows if names and len(rows) <= len(members) else ():
                    if len(set(row)) < size or not has.issuperset(row):
                        continue
                    rule = _put(whole[i], dict(zip(row, _cases(size))))
                    if len(rule) == 2 and set(rule[1][1:]) == set(_cases(size)):
                        continue                            # a table with the same rows is no case of it
                    key = rows, _normal_text(_put(rule, {x: x[1:] for x in _cases(size)}))
                    if key not in tried:
                        made = instances(rule, rows)
                        own = made and _in_own_order(rule, size)
                        tried[key] = own and (made,) + own
                    if tried[key]:
                        made, rule, turns = tried[key]
                        _rule, ways = found[made].setdefault(_normal_text(rule), (rule, {}))
                        for turn in turns:                  # the rows, each by the numbers in the rule
                            by_number = frozenset(tuple(x[turn.index(n)] for n in range(size)) for x in rows)
                            for name in names:
                                ways.setdefault(by_number, {}).setdefault(name, set()).add(turn)
    new, case = list(forms), {}
    for made, ways in found.items():
        if len(ways) > 1 or any(made & other and len(other) >= len(made) for other in found if other != made):
            continue
        ((rule, ways),) = ways.values()
        every = {name for listed in ways.values() for name in listed}
        whole_ways = [sorted((name, turn) for name, turns in listed.items() for turn in turns)
                      for listed in ways.values() if set(listed) == every]
        if not whole_ways:
            continue                                        # the tables fit only with their rows matched differently
        if every & unlisted:                                # only where the rule itself says so much of the variable
            kinds = [proved.get(slot) for g in rule[2:] if isinstance(g, tuple) for slot, x in _slots(g) if slot[0] == 'move' and x == _cases(1)[0]]
            if not any(v is not None and {(x,) for x in v} <= {(x,) for name in every & unlisted for x, in tables[name, 1]} for v in kinds):
                continue
            whole_ways = [[x for x in way if x[0] not in unlisted] for way in whole_ways]
        first = min(made, key=text.__getitem__)
        new[first] = rule + tuple((name,) + tuple(_cases(len(turn))[n] for n in turn) for name, turn in min(whole_ways))
        case.update({i: first for i in made if i != first})
    condition = conditioned(forms)
    if not case or sum(condition[i] for i in case) < WRITTEN_OUT * sum(condition):
        return forms, {}
    return new, case


#: Rules about the players only (`player_cases`) are read in another way if they are this share or more of the rules that
#: have a condition. Varied 2026-12-29 on the development games: 0.05 gains and loses; 0.01, 0.02 and 0.025 lose nothing against 0.03. Royal Chess has 0.5 %.
FEW = 0.025


def few(rules, forms):
    """Whether these rules are too few to read the description in another way for them (FEW): in a game of 800 statements
    two rules more can tip groups that have nothing to do with them."""
    return len(rules) < FEW * sum(conditioned(forms))


def without_sure_ranges(forms):
    """`forms` without conditions that only repeat what a variable can be: `index(X)` in a rule that reads
    `true(cell(X, Y, P))`, if every fact `cell` that can ever hold has a listed `index` there.

    That is proved from the rules, not looked up in play: an argument of a fact, a move or a relation is in a list if
    every statement that makes it has there a constant of the list, or a variable that a condition on such an argument, or
    on the list, keeps in it. A condition goes only if the rule's other conditions, lists aside, keep the variable in the
    list. It says nothing, and must not tie the rule to the list. Always read so (2026-12-30): while a game kept them where
    they were `few`, leaving them out regrouped the endgame of Royal Chess."""
    lists, ruled = collections.defaultdict(set), {_head_name(f[1]) for f in forms if f[0] == '<='}
    for f in forms:
        if f[0] != '<=' and len(f) == 2 and (f[0] == 'role' or f[0].startswith('r:')) and f[0] not in ruled \
                and isinstance(f[1], str) and not _var(f[1]):
            lists[f[0]].add(f[1])
    if not lists:
        return forms

    def places(term):
        """((kind, name, number of arguments, place), argument) of a condition or head, facts and moves by their names."""
        if not isinstance(term, tuple) or term[0] in ('not', 'or', 'and', 'distinct', 'knows'):
            return
        kind = {'next': 'true', 'init': 'true', 'legal': 'does'}.get(term[0], term[0])
        if kind == 'true' or kind == 'does':
            inner = term[-1]
            if kind == 'does' and len(term) == 3:
                yield ('does', '', 0, 0), term[1]
            if isinstance(inner, tuple):
                for k, x in enumerate(inner[1:]):
                    yield (kind, inner[0], len(inner), k), x
            elif _var(inner):
                yield (kind, '?', 0, 0), inner
        elif kind not in lists:
            for k, x in enumerate(term[1:]):
                yield (kind, '', len(term), k), x
    heads, made = [], collections.defaultdict(lambda: frozenset(lists))
    open_kinds = set()                                      # `next(F)`: any fact, so nothing is sure
    for f in forms:
        head, body = (f[1], f[2:]) if f[0] == '<=' else (f, ())
        if head[0] in lists and f[0] != '<=':
            continue
        for place, x in places(head):
            if place[1] == '?':
                open_kinds.add(place[0])
            heads.append((place, x, body))
        if head[0] in ('next', 'legal') and isinstance(head[-1], str) and _var(head[-1]):
            open_kinds.add('true' if head[0] == 'next' else 'does')

    def kept(x, body, told=True):
        """The lists that the conditions keep the variable `x` in."""
        out = set()
        for g in body:
            if g[0] in lists:
                if told and g[1:] == (x,):
                    out.add(g[0])
                continue
            for place, y in places(g):
                if y == x and place[0] not in open_kinds and place in known:
                    out |= made[place]
        return out
    known = {place for place, _x, _body in heads}
    if ('does', '', 0, 0) in known and 'role' in lists:
        made['does', '', 0, 0] = frozenset(lists)
    while True:
        new = {place: set(lists) for place in known}
        for place, x, body in heads:
            if isinstance(x, tuple):
                new[place] = set()
            elif _var(x):
                new[place] &= kept(x, body)
            else:
                new[place] &= {name for name, all_ in lists.items() if x in all_}
        if all(made[place] == new[place] for place in known):
            break
        made.update({place: frozenset(v) for place, v in new.items()})
    out = []
    for f in forms:
        if f[0] == '<=':
            rest = tuple(g for g in f[2:] if not (g[0] in lists and len(g) == 2 and isinstance(g[1], str) and _var(g[1])
                                                  and g[0] in kept(g[1], f[2:], told=False)))
            f = f[:2] + rest
        out.append(f)
    return out


def players_facts(forms):
    """`forms` with a fact for each player read as one fact about a player: `won_north(N)`, `won_east(N)` and `won_west(N)`
    as `won(north, N)` and so on, which is the same game whatever the facts are.

    Facts are taken for such if there is one for each of two players or more, they have as many arguments, each stands in
    more statements with its own player than with any other, and any two of them are used alike: more than half of the
    rules that use the one (the starting position left out) are rules that use the other, but for the players and the
    names of the facts. If a fact is like two sets of facts, all stay. Facts that follow each other round, each set by one rule from
    the one before, are whose turn it is, and are one fact also if the players have different moves (review 46). A fact for each side, `serve_home` and `serve_away` beside
    `plays(ann, home)`, is read the same way (review 45)."""
    players = {f[1] for f in forms if f[0] == 'role' and len(f) == 2 and isinstance(f[1], str)}
    forms = _facts_of_each(forms, players)
    said = [_Form(k, f) for k, f in enumerate(forms)]
    sides = _sides(said, players)
    return _facts_of_each(forms, {n.raw[2 - sides[_head_name(n.raw)]] for n in said if n.head_kind == 'fact' and _head_name(n.raw) in sides})


class _Form:
    """A form with what it is: `_sides` reads statements."""

    def __init__(self, k, form):
        head = _head_name(form)
        self.node_id, self.raw = k, form
        self.head_kind = head if head in ('role', 'init', 'next', 'legal', 'goal', 'terminal') else 'derived' if form[0] == '<=' else 'fact'


def _facts_of_each(forms, players):
    """`players_facts` for the facts of each of `players`, or of each side."""
    size, spoiled = {}, set()

    def facts(term, found):
        """The names of the facts in `term`; names that also stand elsewhere, or with another number of arguments, are spoiled."""
        if isinstance(term, tuple):
            if term[0] in ('true', 'next', 'init') and len(term) == 2:
                inner = term[1]
                name = inner if isinstance(inner, str) else inner[0]
                name = 'f:' + name[2:] if isinstance(inner, str) and name.startswith('o:') else name
                if name.startswith('f:'):
                    if size.setdefault(name, len(inner) if isinstance(inner, tuple) else 1) != (
                            len(inner) if isinstance(inner, tuple) else 1):
                        spoiled.add(name)
                    found.add(name)
                for t in inner[1:] if isinstance(inner, tuple) else ():
                    spoiled.update(x for x in _atoms_in(t, set()) if x.startswith('f:'))
            else:
                if term[0] not in ('<=', 'not', 'and', 'or'):       # a relation or a move that has the fact's name in it
                    spoiled.update('f:' + x[2:] for x in _atoms_in(term[1:], set()) if x[:2] in ('f:', 'o:'))
                for t in term[1:]:
                    facts(t, found)
        return found

    def swapped(term, names):
        """`term` with the names of facts replaced, also of facts without arguments."""
        if isinstance(term, str):
            return term
        if term[0] in ('true', 'next', 'init') and len(term) == 2:
            inner = (term[1],) if isinstance(term[1], str) else term[1]
            name = 'f:' + inner[0][2:] if isinstance(term[1], str) and inner[0].startswith('o:') else inner[0]
            return (term[0], names[name] + inner[1:]) if name in names else term
        return (term[0],) + tuple(swapped(t, names) for t in term[1:])
    if len(players) < 2:
        return forms
    has = [facts(f, set()) for f in forms]
    beside, used, made = (collections.defaultdict(collections.Counter) for _k in range(3))
    every = set().union(*has) - spoiled
    for f, names in zip(forms, has):
        said = _atoms_in(f, set()) & players
        for name in names & every:
            for p in said:
                beside[name][p] += 1
            if f[0] == '<=':
                masked = swapped(f, {x: ('f:*' if x == name else 'f:#',) for x in names})
                text = _normal_text(_put(masked, dict.fromkeys(players, 'o:#')))
                used[name][text] += 1
                if f[1][0] == 'next' and facts(f[1], set()) == {name}:
                    made[name].update(_moves_asked(tuple(t for t in f[2:] if t[0] != 'not')))
    own = {}
    for name, c in beside.items():
        best = [p for p in c if c[p] == max(c.values())]
        if len(best) == 1:
            own[name] = best[0]

    after = collections.defaultdict(list)                   # what sets each fact: [the facts it asks], or None if a move does
    for f in forms:
        if f[0] == '<=' and f[1][0] == 'next' and len(names := facts(f[1], set())) == 1:
            asked = set().union(*(facts(g, set()) for g in f[2:]))
            if asked or not _moves_asked(f[2:]):            # not "heads: ann begins"
                after[min(names)].append(None if _moves_asked(f[2:]) else asked)

    acts, movers = effect_moves(forms), collections.defaultdict(set)
    for f in forms:                                         # who makes a move with an effect while the fact holds: "white waits while it is black's turn" names both (review 46)
        if f[0] == '<=' and f[1][0] == 'legal' and f[1][1] in players and (f[1][2] if isinstance(f[1][2], str) else f[1][2][0]) in acts:
            for name in set().union(*(facts(g, set()) for g in f[2:] if g[0] != 'not')):
                movers[name].add(f[1][1])
    whose = {**own, **{name: min(ps) for name, ps in movers.items() if len(ps) == 1}}

    def circle(a):
        """The facts that follow each other round to `a`, each set by one rule from the one before: whose turn it is, also if the players
        have different moves (review 46)."""
        ring, x = [a], a
        while len(after[x]) == 1 and after[x][0] and len(after[x][0]) == 1 and (x := min(after[x][0])) not in ring:
            ring.append(x)
        return frozenset(ring) if x == a and len(ring) > 1 and len({whose[y] for y in ring if y in whose}) == len(ring) else None

    def alike(a, b):
        if size[a] == size[b] and circle(a) and b in circle(a):
            return True
        both = sum((used[a] & used[b]).values())
        # what chance hides and what a player guesses both stay once set, and are read together; but different moves set them (review 43)
        return size[a] == size[b] and own[a] != own[b] and 2 * both > max(sum(used[a].values()), sum(used[b].values())) \
            and not (made[a] and made[b] and not made[a] & made[b])
    own.update({name: whose[name] for name in set(after) & set(whose) & every if circle(name)})
    near = {a: {b for b in own if b != a and alike(a, b)} for a in own}
    names = {}
    for a, others in near.items():
        family = others | {a}
        if others and all(near[b] | {b} == family for b in others):
            names[a] = ('f:#' + ' '.join(sorted(family)), own[a])
    return [swapped(f, names) for f in forms] if names else forms


def named_denials(forms):
    """(`forms` with each helper that is only a name for `~p` read as that, {position of the helper: positions of the rules
    that use it}).

    `free(X) :- true(cell(X, b)) & ~taken(X)`, used only by rules that say `true(cell(X, b))` themselves, tells them
    `~taken(X)` and nothing else: valid GDL makes the helper say what X can be. So the helper has one rule with one
    denial, about its arguments, which are different variables, and every rule that uses it, as a condition of its own, says
    the rest too."""
    defs, uses = collections.defaultdict(list), collections.defaultdict(list)
    for i, f in enumerate(forms):
        defs[_head_name(f[1] if f[0] == '<=' else f)].append(i)
        for name in _names_of(f[2:]) if f[0] == '<=' else ():
            uses[name].append(i)
    means, users = {}, {}

    def found(rest, body, put):
        """Whether `body` has all conditions `rest`, with some value for each variable that `put` does not have."""
        return not rest or any(found(rest[1:], body, more) for g in body for more in _matched(rest[0], g, put))
    for name, (i, *more) in defs.items():
        f = forms[i]
        if more or not name.startswith('r:') or f[0] != '<=' or not uses[name]:
            continue
        args, no = f[1][1:], [g for g in f[2:] if g[0] == 'not']
        rest = [g for g in f[2:] if g[0] != 'not']
        if len(no) != 1 or not rest or len(set(args)) < len(args) or _variables(no[0], set()) - set(args) \
                or not all(isinstance(x, str) and _var(x) for x in args):
            continue

        def said(k):
            """Whether rule k says the rest itself wherever it uses the helper."""
            calls = [g for g in forms[k][2:] if g[0] == name]
            return k != i and len(calls) == uses[name].count(k) and all(
                found(rest, forms[k][2:], dict(zip(args, c[1:]))) for c in calls)
        if all(said(k) for k in uses[name]):
            means[name], users[i] = (args, no[0]), set(uses[name])
    out = []
    for i, f in enumerate(forms):
        while f[0] == '<=' and any(g[0] in means for g in f[2:]):   # a denied helper may be such a name too, but only one denied
            f = f[:2] + tuple(dict.fromkeys(_put(means[g[0]][1], dict(zip(means[g[0]][0], g[1:]))) if g[0] in means else g
                                            for g in f[2:]))
        out.append(f)
    return out, users


def facts_by_name(forms):
    """`forms` with `day` in `holds(day)` read as the fact it is where `holds(F) :- true(F)` makes `holds` another word for `true`."""
    names = {f[1][0] for f in forms if f[0] == '<=' and len(f) == 3 and isinstance(f[1], tuple) and len(f[1]) == 2 and f[1][0].startswith('r:')
             and isinstance(f[1][1], str) and _var(f[1][1]) and f[2] == ('true', f[1][1])}

    def said(term):
        if isinstance(term, str):
            return term
        if term and term[0] in names and len(term) == 2 and isinstance(term[1], str) and term[1].startswith('o:'):
            return term[0], ('f:' + term[1][2:],)
        return tuple(map(said, term))
    return [said(f) for f in forms] if names else forms


def special_cases(forms):
    """{position of a rule that only repeats a case of a rule that gives a name: position of that rule}: `holds(day) :- true(day)` beside
    `holds(F) :- true(F)` says nothing new, and must not keep `holds` from being a mere name."""
    def word(term):                                         # `day` is one word in GDL, as a fact and as an object
        if isinstance(term, tuple) and len(term) == 1:
            term = term[0]
        return term.split(':', 1)[-1] if isinstance(term, str) else tuple(map(word, term))
    general = {}
    for i, f in enumerate(forms):
        if f[0] == '<=' and len(f) == 3 and isinstance(f[1], tuple) and f[1][0].startswith('r:') and f[2][0] != 'not' \
                and all(isinstance(x, str) and _var(x) for x in f[1][1:]) and len(set(f[1][1:])) == len(f[1]) - 1 >= 1 \
                and _variables(f[2], set()) == set(f[1][1:]):
            general.setdefault((f[1][0], len(f[1])), []).append(i)
    out = {}
    for i, f in enumerate(forms):
        if f[0] == '<=' and len(f) == 3 and isinstance(f[1], tuple) and f[1][0].startswith('r:'):
            for k in general.get((f[1][0], len(f[1])), ()):
                if k != i and i not in general[f[1][0], len(f[1])] and word(_put(forms[k], dict(zip(forms[k][1][1:], f[1][1:])))[2]) == word(f[2]):
                    out[i] = k
    return out


def fold_values(forms):
    """(`forms` with each rule written once for one value and once for all others read as the one rule, {position of a
    part: position of that rule}).

    `h(X) :- p(X) & distinct(X, b)` and `h(b) :- p(b)` together say `h(X) :- p(X)`, whatever the game: X is b or it is
    not. The rule may be split again by another value or variable, so every rule that two others make is looked for, and
    those that nothing makes more general stay. If the parts fit together in two ways that need different rules in the
    place of one part, these rules stay as they are, so that nothing has to be picked."""
    def plain(rule):
        """`rule` without conditions that two different constants are different, and each condition once."""
        out = {}
        for g in rule[2:]:
            if g[0] != 'distinct' or g[1] == g[2] or any(_variables(x, set()) for x in g[1:]):
                out.setdefault(frozenset(g[1:]) if g[0] == 'distinct' else g, g)
        return rule[:2] + tuple(out.values())
    rules, place, parents = {}, {}, collections.defaultdict(set)
    for i, f in enumerate(forms):
        if f[0] == '<=':
            text = _normal_text(plain(f))
            rules.setdefault(text, plain(f))
            place.setdefault(text, i)
    fresh = sorted(rules)
    while fresh:
        made = []
        for text in sorted(rules):                          # every rule again: a partner may have been made just now
            rule, found = rules[text], collections.defaultdict(dict)
            for g in rule[2:]:
                if g[0] != 'distinct':
                    continue
                for x, c in (g[1:], g[:0:-1]):
                    if not (isinstance(x, str) and _var(x)) or _variables(c, set()):
                        continue
                    part = _normal_text(plain(_put(rule[:2] + tuple(k for k in rule[2:] if k != g), {x: c})))
                    if part in rules and part != text:
                        found[x][g] = part
            for x, there in found.items():                  # all values of one variable at once: one by one would make every subset of them
                whole = rule[:2] + tuple(k for k in rule[2:] if k not in there)
                name = _normal_text(whole)
                if name not in rules:
                    rules[name] = whole
                    made.append(name)
                parents[name] |= {text, *there.values()}
        fresh = made
    used = set().union(*parents.values()) if parents else set()

    def parts(text):
        """The statements that the rule `text` is made of."""
        found, todo, seen = set(), [text], set()
        while todo:
            t = todo.pop()
            if t not in seen:
                seen.add(t)
                found |= {place[t]} if t in place else set()
                todo += parents.get(t, ())
        return found
    tops = {t: parts(t) for t in rules if t not in used and t in parents}
    new, part = list(forms), {}
    for text, mine in tops.items():
        if text in place or any(mine & other for t, other in tops.items() if t != text):
            continue
        first = max(mine, key=lambda i: (sum(g[0] == 'distinct' for g in forms[i][2:]), _normal_text(forms[i])))
        new[first] = rules[text]
        part.update({i: first for i in mine if i != first})
    return new, part


#: Names of single conditions are read as the conditions if they are this share or more of the rules with a condition.
NAMED = 0.2


def read_names(forms):
    """(`forms` with every helper that only names one condition read as that condition, {its position: the positions of
    the rules that then have the condition}), or `forms` as they are if there are few such names (NAMED).

    "The cell is empty" said by name in several rules is the same as said in full there. Such a helper has one rule with
    one condition, its arguments are different variables, and two rules or more use it as a condition of their own. It
    stays if it names something about the state or the action and only endings use it: "a player is home" is then what
    the ending is about. It also stays if it is denied somewhere, for itself or through another helper that only names
    it, and its condition says more than its arguments, or is itself a denial or a choice."""
    defs, use = collections.defaultdict(list), collections.defaultdict(set)
    inside, denied = set(), set()                           # names used inside other conditions; names denied
    for i, f in enumerate(forms):
        head = f[1] if f[0] == '<=' else f
        if head[0].startswith('r:'):
            defs[head[0]].append(i)
        for g in f[2:] if f[0] == '<=' else ():
            goal = g[1] if g[0] == 'not' and isinstance(g[1], tuple) else g
            for name in _atoms_in(goal, set()):
                use[name].add(i)
            inside |= _atoms_in(goal[1:], set())
            if goal is not g:
                denied.add(goal[0])
    while True:                                             # what a denied name stands for is denied too
        more = {forms[defs[name][0]][2][0] for name in denied if len(defs.get(name, ())) == 1 and len(
            forms[defs[name][0]]) == 3 and forms[defs[name][0]][0] == '<='} & set(defs) - denied
        if not more:
            break
        denied |= more
    names = {}
    for name, (i, *more) in defs.items():
        f = forms[i]
        if more or f[0] != '<=' or len(f) != 3 or name in inside or i in use[name] or len(use[name]) < 2:
            continue
        args, goal = f[1][1:], f[2]
        plain = all(isinstance(a, str) and _var(a) for a in args) and len(set(args)) == len(args)
        if plain and not (name in denied and (goal[0] in ('not', 'or', 'distinct')
                                              or _variables(goal, set()) - set(args))):
            names[name] = i
    if len(names) < NAMED * sum(conditioned(forms)) or not names:
        return forms, {}

    def ends(i, seen=()):
        """Whether rule `i` is about the ending, or gives a name that only such rules use."""
        name = (forms[i][1] if forms[i][0] == '<=' else forms[i])[0]
        return name in ('goal', 'terminal') or name in names and i not in seen and all(
            ends(k, seen + (i,)) for k in use[name])
    names = {name: i for name, i in names.items() if forms[i][2][0] not in ('true', 'does') or not ends(i)}

    def circular(name):
        seen = set()
        while name in names and name not in seen:
            seen.add(name)
            name = forms[names[name]][2][0]
        return name in seen
    names = {name: i for name, i in names.items() if not circular(name)}
    fresh = itertools.count()

    def read(g):
        goal = g[1] if g[0] == 'not' and isinstance(g[1], tuple) else g
        if goal[0] not in names:
            return g
        _if, head, said = forms[names[goal[0]]]
        n, put = next(fresh), dict(zip(head[1:], goal[1:]))
        put.update({x: '?#name%d %s' % (n, x[1:]) for x in _variables(said, set()) - set(put)})
        said = read(_put(said, put))
        return said if goal is g else ('not', said)
    users = {i: use[name] for name, i in names.items()}
    for _ in names:                                         # a name used in a name: its users instead
        users = {i: {u for k in ks for u in (users[k] if k in users else (k,))} for i, ks in users.items()}
    return [f[:2] + tuple(dict.fromkeys(map(read, f[2:]))) if f[0] == '<=' else f for f in forms], users


#: Helpers written out are read back if this many sets of rules are one rule with a helper written out ...
WRITTEN_SETS = 2


def fold_helpers(forms):
    """(`forms` with every set of rules that is one rule with a helper written out read as that rule, {position of a
    case: position of the rule}), or `forms` as they are if there are fewer than WRITTEN_SETS such sets, or if they are
    less than WRITTEN_OUT of the rules with a condition.

    "A player may enter if they move by one square", "... if they jump" says the same as "... if they can reach it" if
    that is how `reach` is defined. The helper must still be there, with two definitions or more, and not use itself;
    writing it out in the rule must give rules that are all there and no two of which are the same, and a variable that
    the helper hides must not be used by the rest of the rule. Sets that can be read in two ways, or that share a rule
    with a set as large, stay as they are."""
    whole = [f if f[0] == '<=' else ('<=', f) for f in forms]
    defs, text = collections.defaultdict(list), [_normal_text(f) for f in whole]
    at = {t: i for i, t in enumerate(text)}
    for i, f in enumerate(whole):
        if isinstance(f[1], tuple) and f[1][0].startswith('r:'):
            defs[f[1][0]].append(i)

    def fits(goals, body, put):
        """Every way to find `goals` among the conditions `body`: (what the variables stand for, conditions left)."""
        if not goals:
            yield put, body
            return
        for k, g in enumerate(body):
            for more in _matched(goals[0], g, put):
                yield from fits(goals[1:], body[:k] + body[k + 1:], more)

    found = collections.defaultdict(dict)
    for name, d in defs.items():
        said = [whole[i] for i in d]
        if len(d) < 2 or any(name in _atoms_in(f[2:], set()) for f in said):
            continue
        plain = [f for f in said if len(f) > 2 and all(isinstance(a, str) and _var(a) for a in f[1][1:])
                 and len(set(f[1][1:])) == len(f[1]) - 1 and set(f[1][1:]) <= _variables(f[2:], set())]
        for one in plain:                                   # each finds the rule by its own case: all are checked below
            for r, f in enumerate(whole):
                if r in d or len(f) <= len(one) or _ways(one[2:], f[2:]) > ArgumentOrders.TRIALS:
                    continue
                for put, rest in fits(one[2:], f[2:], {}):
                    args = tuple(put[a] for a in one[1][1:])
                    hidden = [v for x, v in put.items() if x not in one[1][1:]]
                    if len(set(hidden)) < len(hidden) or not all(isinstance(v, str) and _var(v) for v in hidden) \
                            or set(hidden) & _variables((f[1], *rest, *args), set()):
                        continue
                    rule = ('<=', f[1], *rest, (name, *args))
                    out = [w for w in (_written_out(rule, g) for g in said) if w is not None]
                    made = {at.get(_normal_text(w)) for w in out}
                    if None not in made and len(made) == len(out) > 1:
                        found[frozenset(made)].setdefault(_normal_text(rule), rule)
    new, case = list(forms), {}
    for made, ways in found.items():
        if len(ways) > 1 or any(made & other and len(other) >= len(made) for other in found if other != made):
            continue
        first = min(made, key=text.__getitem__)
        (new[first],) = ways.values()
        case.update({i: first for i in made if i != first})
    condition = conditioned(forms)
    if len(set(case.values())) < WRITTEN_SETS \
            or sum(condition[i] for i in {*case, *case.values()}) < WRITTEN_OUT * sum(condition):
        return forms, {}
    return new, case


def _ways(goals, body):
    """How many ways there are at most to find `goals` among the terms `body`: terms of one kind can be taken for each
    other, and a variable for any term."""
    if any(isinstance(g, str) and _var(g) for g in goals):
        return math.perm(len(body), len(goals))
    kinds = [collections.Counter((g[0], g[1][0] if len(g) > 1 and isinstance(g[1], tuple) else '') for g in x) for x in (goals, body)]
    return math.prod(math.perm(kinds[1][kind], n) for kind, n in kinds[0].items())


def _matched(said, term, put):
    """Every way to extend `put` (what variables stand for) that makes `said` the term. The parts of `and`, `or` and
    `distinct` have no order: each part is looked for among those not yet taken, or, if there are more than
    `ArgumentOrders.TRIALS` ways, the two do not match, in whatever order they are written."""
    if isinstance(said, str):
        if said == term or _var(said) and put.get(said, term) == term:
            yield {**put, said: term} if _var(said) else put
        return
    if not isinstance(term, tuple) or len(said) != len(term) or said[0] != term[0]:
        return
    found = [(put, term[1:])]
    if said[0] not in UNORDERED:
        for x, y in zip(said[1:], term[1:]):
            found = [(more, ()) for one, _left in found for more in _matched(x, y, one)]
    elif _ways(said[1:], term[1:]) > ArgumentOrders.TRIALS:
        return
    else:
        for x in said[1:]:
            found = [(more, left[:k] + left[k + 1:]) for one, left in found for k, y in enumerate(left)
                     for more in _matched(x, y, one)]
    done = []
    for one, _left in found:
        if one not in done:
            done.append(one)
            yield one


def _written_out(rule, definition):
    """`rule` with its last condition replaced by what `definition` of it says, or None if it does not fit."""
    own = _put(definition, {x: '?=' + x[1:] for x in _variables(definition, set())})
    stands, todo = {}, list(zip(rule[-1][1:], own[1][1:]))

    def said(t):
        while isinstance(t, str) and t in stands:
            t = stands[t]
        return t if isinstance(t, str) else tuple(map(said, t))
    while todo:
        a, b = map(said, todo.pop())
        if a == b:
            continue
        if isinstance(a, str) != isinstance(b, str) and _variables(a, set()) & _variables(b, set()):
            return None                                     # a variable cannot be a part of itself
        if isinstance(b, str) and _var(b):
            stands[b] = a
        elif isinstance(a, str) and _var(a):
            stands[a] = b
        elif isinstance(a, tuple) and isinstance(b, tuple) and len(a) == len(b):
            todo += zip(a, b)
        else:
            return None
    return ('<=', said(rule[1])) + tuple(map(said, rule[2:-1] + own[2:]))


def unused_copies(forms):
    """{position of a statement: the positions of those it repeats}, for statements that nothing in the game uses and
    that only repeat others. What nothing uses changes no game, so it does not decide what belongs together: it goes to
    the group with most of what it repeats (`with_most_users`).

    Three kinds: a second copy of what the moves change (a relation about state facts, with the player and the move as
    arguments) is put rule by rule beside the `next` rules it repeats, and the helpers copied for it beside those they
    repeat; a helper copied for such a copy but used by nothing; and another name for one relation."""
    whole = [f if f[0] == '<=' else ('<=', f) for f in forms]
    name = [_head_name(f) for f in whole]
    calls = [_atoms_in(f[2:], set()) for f in whole]

    def reached(start):
        found, new = set(), set(start)
        while new:
            found |= new
            new = {c for n, called in zip(name, calls) if n in found for c in called if c.startswith('r:')} - found
        return found
    used = reached(n for n in name if not n.startswith('r:'))
    unused = sorted(set(name) - used)
    if not unused:
        return {}

    def of(names, rules=True):
        return [i for i, n in enumerate(name) if n in names and (len(whole[i]) > 2 or not rules)]

    def conditions(i):
        """The conditions of a rule but for the action and that it is legal."""
        return tuple(g for g in whole[i][2:] if g[0] not in ('does', 'legal'))

    acts = {n for n in set(name) if any('does' in calls[i] for i in of(reached({n})))}

    def fixed(i):
        """The conditions that a second copy has word for word: the helpers about the action are copied too."""
        return tuple(g for g in conditions(i) if not _atoms_in(g, set()) & (acts | set(unused)))

    kept = {_head_name(whole[i][1][1]) for i in of({'next', 'init'}, rules=False)
            if _head_name(whole[i][1][1]).startswith('f:')}            # what the state holds, no moves

    def facts(i):
        """The state facts a rule's head is about."""
        return [t for t in whole[i][1][1:] if name[i] == 'next' or _head_name(t) in kept]

    def as_next(i):
        """The rule as a `next` rule under one action, whichever of the two forms it has; `distinct` only stands for
        "in any order" here: a relation may list the player and the move either way."""
        fact, act = facts(i)[0], [g[1:] for g in whole[i][2:] if g[0] == 'does']
        if name[i] != 'next':
            act = [tuple(t for t in whole[i][1][1:] if t != fact)]
        return _normal_text(('<=', ('next', fact), ('distinct', *(act[0] if act else ('?#who', '?#what')))) + fixed(i))

    def words(i):
        """What a rule says, condition by condition: with the constants, and without them."""
        parts = [_put(g, {x: '?' for x in _variables(g, set())}) for g in whole[i][1][1:] + conditions(i)]
        return collections.Counter([*map(repr, parts), *map(_masked, conditions(i))])

    def closest(i, among):
        """The rules of `among` that say most of what rule `i` says, and little else."""
        here = words(i)
        alike = {k: Fraction(2 * sum((here & words(k)).values()), sum(here.values()) + sum(words(k).values())) for k in among}
        return {k for k in among if alike[k] == max(alike.values())}
    out, changes = {}, of({'next'}, rules=False)
    for n in unused:
        rules, helpers = of({n}, rules=False), of((reached({n}) - {n}) & set(unused))
        if not all(map(facts, rules)):
            continue
        said = _normal_text
        put = {i: closest(i, [k for k in changes if as_next(i) == as_next(k)]) for i in rules}
        put.update({i: closest(i, [k for k in of(used & acts) if name[k].startswith('r:') and said(
            ('<=', ('r:',)) + fixed(i)) == said(('<=', ('r:',)) + fixed(k))]) for i in helpers})
        if all(put.values()):                               # every rule of the copy repeats one of the game
            out.update(put)
    for n in unused:
        rules = of({n}, rules=False)
        if set(rules) & set(out):
            continue
        same = {i: [k for k in of(used) if name[k].startswith('r:') and 'does' in calls[k] and conditions(i) and _normal_text(
            ('<=', ('r:',)) + conditions(k)) == _normal_text(('<=', ('r:',)) + conditions(i))] for i in rules}
        if all(len(k) == 1 for k in same.values()):
            out.update({i: set(ks) for i, ks in same.items()})
        elif len(rules) == 1 and len(whole[rules[0]]) == 3:
            told = {k for k, m in enumerate(name) if m in used and m == whole[rules[0]][2][0]}
            out.update({rules[0]: told} if told else {})
    return out


def equal_rules(forms):
    """{position of a statement: position of the first that says the same}."""
    first = {}
    return {i: k for i, k in ((i, first.setdefault(_normal_text(f), i)) for i, f in enumerate(forms)) if k != i}


#: A definition and its copies get a group each if it serves this many groups and rules or more (`settled`). Below that they stay one group, so
#: that writing a definition twice leaves the number of groups alone. Varied 2026-12-30 on 12 development games: with 2 groups, or 3 groups and
#: any number of rules, the declared rewording `duplicate` changes its score (.991, .9993); with 4 Royal Chess's line of sight stays with the rook's sweep.
WIDELY, ASKING = 3, 6


def settle(grouping, nodes, twin, handed):
    """`grouping` with the groups that `settled` gives, in the candidates and notes too."""
    from lgref.identify.v2 import Candidate
    now, info = settled(grouping.groups, nodes, twin, handed), grouping.info
    if not now:
        return grouping
    grouping.groups, grouping.core = [set(g) for g in now], [set(g) for g in now]
    if hasattr(grouping, 'candidates'):
        setup = frozenset(info['setup'])
        pool, contexts = grouping.candidates[:info['n_pool']], list(grouping.contexts[:info['n_pool_contexts']])
        display = [Candidate(g, (), 'display', len(contexts)) for g in now if g != setup]
        grouping.candidates, grouping.contexts = pool + display, contexts + [[(g, frozenset()) for g in now]]
        info['n_candidates'] = len(pool) + len(display)
    return grouping


def settled(shown, nodes, twin, handed):
    """The groups after a last look at them as they are shown, with the copies back in them, or None if nothing changes (2026-12-30, Royal Chess):
    - a widely used definition (WIDELY groups and ASKING rules or more) that stands with nothing but word-for-word copies of itself is a group
      for each name: "a friend stands there" and "the piece jumped over is a friend". The copies joined the one group that asks them until
      2026-12-31; then writing a definition twice changed the groups of other rules (light_cycles_3p and homestead .986, now 1.0 in all 18 games).
    - a rule that allows any move that is listed and not forbidden, `legal(P, M) :- possible(P, M) & ~b1(M) & ~b2(M)`, and that is needed equally
      in two groups or more, is no part of either ban: it is a rule of its own, as `next(F)` for every fact is.
    - a table that stands with nothing but one rule, or with one definition of a single statement and its copies, leaves it if two other groups need it
      too: how to count is no part of "the turns are numbered" where a repetition and a distance are counted as well, nor is who plays whom part of
      "an enemy stands there"."""
    ids, groups = [n.node_id for n in nodes], [frozenset(g) for g in shown]
    defs, users = collections.defaultdict(set), collections.defaultdict(set)
    for n in nodes:
        head = n.raw[1] if n.raw[0] == '<=' else n.raw
        if n.head_kind in ('derived', 'fact') and _head_name(head) != 'sees':           # what a player is told is a rule, as in `strangers_home`
            defs[_head_name(head)].add(n.node_id)
        for t in n.raw[2:] if n.raw[0] == '<=' else ():
            for c, _no in _calls(t):
                users[c].add(n.node_id)
    copied, by = {ids[i]: ids[k] for i, k in twin.items()}, {n.node_id: n for n in nodes}
    name_of, first = {s: c for c, d in defs.items() for s in d}, collections.defaultdict(set)
    for i, k in copied.items():
        if i in name_of and k in name_of and name_of[i] != name_of[k]:
            first[name_of[k]].add(name_of[i])
    out = list(groups)
    shared = {ids[i] for i in handed if sum(ids[i] in g for g in out) > 1}      # all at once, so that their order does not matter
    alone = {s for s in shared if all(len(g - shared) > 1 for g in out if s in g)}
    out = [g - alone for g in out] + [frozenset({s}) for s in sorted(alone)]
    alike = {c: (one, *others) for one, others in first.items() for c in (one, *others)}

    def table(name, d):
        """Facts, also with a rule that turns them round: `near(X, Y) :- near(Y, X)`."""
        return any(by[s].head_kind == 'fact' for s in d) and all(
            by[s].head_kind == 'fact' or {c for t in by[s].raw[2:] for c, _no in _calls(t)} == {name} for s in d)

    def asking(name, home, names=()):
        return sum(bool(g & set().union(*(users[c] for c in (name, *names)))) for g in out if g != home)
    for name, d in sorted(defs.items()):
        same = [c for c in alike.get(name, ()) if table(c, defs[c])]           # a table written twice is one table (review 40)
        if same and name != min(same):
            continue
        d = set(d).union(*(defs[c] for c in same))
        home = [g for g in out if d < g]
        if len(d) < 2 or len(home) != 1 or not table(name, defs[name]) or not any(users[c] & home[0] for c in (name, *same)):
            continue
        rest = home[0] - d
        names = {name_of.get(s) for s in rest}
        one = len(rest) == 1 or None not in names and all(len(defs[c]) == 1 for c in names) and names <= set(alike.get(min(names), ()))
        if one and asking(name, home[0], same) > 1:
            out = [g for g in out if g != home[0]] + [frozenset(d), rest]
            to = _home_of_a_move(rest, nodes, [g if g != rest else frozenset() for g in out], set(), None)
            if isinstance(to, int):                         # the rule that allows a move goes to what the move does (review 41)
                out = [g for k, g in enumerate(out) if k != to and g != rest] + [out[to] | rest]
    given = list(out)                                       # who asks is counted before any of these leaves, so that names do not matter
    for one, others in sorted(first.items()):
        for g in list(out):
            here = {name_of.get(s) for s in g}
            if len(here) > 1 and here <= {one, *others} and all(defs[c] <= g for c in here) and any(by[s].raw[0] == '<=' for s in g) and any(
                    len(users[c] - defs[c]) >= ASKING and sum(bool(x & users[c]) for x in given if x != g) >= WIDELY for c in here):
                out = [x for x in out if x != g] + [frozenset(defs[c]) for c in sorted(here)]
    return out if set(out) != set(groups) else None


def with_handed(grouping, users, nodes):
    """`with_most_users` for the `legal` rules that `permissions` takes out, unless a definition they ask is alone in
    its group for want of them: then they go there."""
    out = with_most_users(grouping, users, nodes)
    single = {s for g in grouping.groups if len(g) == 1 for s in g}
    return {i: tuple(sorted(k for k in users[i] if nodes[k].node_id in single)) or ks for i, ks in out.items()}


def with_most_users(grouping, users, nodes):
    """{name: its users in the group that has most of them; if several have, in all these}, for `with_twins`, which puts
    it in every group of these users."""
    ids, out = [n.node_id for n in nodes], {}
    for i, ks in users.items():
        there = [{k for k in ks if ids[k] in g} for g in grouping.groups]
        most = max(map(len, there))
        out[i] = tuple(sorted(set().union(*(t for t in there if len(t) == most))))
    return out
