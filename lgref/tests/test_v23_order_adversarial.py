"""V2.3 on games built to expose a dependence on how the file is written (#653, 2026-12-23).

The development games never met these cases; the audit's hand-built ones did. Every game is rewritten
with its statements, conditions, or-branches, `distinct` sides, variables and names in another order or
spelling, and must keep the same groups."""
import itertools
import random

import pytest

from lgref.identify import clauses, v23_order


def groups(forms, back=None):
    from lgref.bench.methods import lgref_v23
    nodes = clauses.normalize(forms)
    back = back or list(range(len(forms)))
    pos = {n.node_id: back[n.index] for n in nodes}
    return {frozenset(pos[s] for s in g) for g in lgref_v23(nodes).groups}


KEEP = {'<=', 'role', 'init', 'next', 'true', 'does', 'legal', 'goal', 'terminal', 'not', 'or', 'and', 'distinct'}


def rewritten(forms, rng):
    """(another writing of the same game, back): back[j] is the original position of statement j."""
    names, used = {}, iter(rng.sample(range(10 ** 6), 400))

    def atom(t):
        if t in KEEP or t.isdigit():
            return t
        return names.setdefault(t, 'z%d' % next(used))

    def term(t, vs):
        if isinstance(t, str):
            return vs.setdefault(t, '?z%d' % next(used)) if t.startswith('?') else atom(t)
        parts = [term(c, vs) for c in t[1:]]
        if t[0] in ('or', 'and', 'distinct'):
            rng.shuffle(parts)
        elif t[0] == '<=':
            body = parts[1:]
            rng.shuffle(body)
            parts = parts[:1] + body
        return (term(t[0], vs),) + tuple(parts)
    back = list(range(len(forms)))
    rng.shuffle(back)
    return [term(forms[i], {}) for i in back], back


def same_condition_shapes(swap):
    pair = [('adj', '?x', '?y'), ('adj', '?y', '?z')]
    return [('role', 'a'), ('init', ('at', '1')), ('init', ('door', '2')),
            ('<=', ('legal', '?r', ('walk', '?x')), ('role', '?r'), ('true', ('at', '?x'))),
            ('<=', ('legal', '?r', ('open', '?x', '?w')), ('role', '?r'), ('true', ('door', '?x')), ('num', '?w')),
            ('<=', ('next', ('seen', '?z')), ('does', '?r', ('walk', '?x')), ('true', ('at', '?x'))) + tuple(pair),
            ('<=', ('next', ('seen', '?z')), ('does', '?r', ('open', '?x', '?w')), ('true', ('at', '?x')))
            + tuple(pair[::-1] if swap else pair),
            ('<=', ('next', ('at', '?y')), ('does', '?r', ('walk', '?x')), ('succ', '?x', '?y')),
            ('<=', ('next', ('door', '?y')), ('does', '?r', ('open', '?x', '?w')), ('succ', '?x', '?y')),
            ('num', '1'), ('num', '2'), ('succ', '1', '2'), ('succ', '2', '3'), ('adj', '1', '2'), ('adj', '2', '3'),
            ('<=', 'terminal', ('true', ('seen', '3'))), ('<=', ('goal', 'a', '100'), ('true', ('seen', '3')))]


ALIASES = [('<=', ('b0', '?x'), ('t', '?x')), ('<=', ('w', '?x', '?y'), ('t', '?x')),
           ('<=', ('a', '?x', '?y'), ('w', '?x', '?y')), ('<=', ('c', '?x'), ('b0', '?x')),
           ('<=', ('v', '?x', '?y', '?z'), ('w', '?x', '?y'))]
ALIAS_GAME = [('role', 'p'), ('init', ('s', '1')), ('t', '1'), ('t', '2'), ('t', '3')] + ALIASES + [
    ('<=', ('legal', '?r', ('m', '?x')), ('role', '?r'), ('true', ('s', '?x')), ('v', '?x', '?x', '?x')),
    ('<=', ('legal', '?r', ('n', '?x')), ('role', '?r'), ('a', '?x', '?x')),
    ('<=', ('legal', '?r', ('k', '?x')), ('role', '?r'), ('c', '?x')),
    ('<=', ('next', ('s', '?x')), ('does', '?r', ('m', '?x')), ('v', '?x', '?x', '?x')),
    ('<=', ('next', ('u', '?x')), ('does', '?r', ('n', '?x')), ('a', '?x', '?x')),
    ('<=', ('next', ('z', '?x')), ('does', '?r', ('k', '?x')), ('c', '?x')),
    ('<=', 'terminal', ('true', ('u', '3'))), ('<=', ('goal', 'p', '100'), ('true', ('z', '3')))]
TWO_BRIDGES = [('role', 'a'), ('init', ('s', '1')), ('init', ('q', '1')),
               ('<=', ('legal', '?r', ('m1', '?x')), ('true', ('s', '?x')), ('role', '?r')),
               ('<=', ('legal', '?r', ('m2', '?x')), ('true', ('q', '?x')), ('role', '?r')),
               ('<=', ('next', '?f'), ('does', '?r', ('m1', '?x')), ('upd', '?f', '?x')),
               ('<=', ('next', '?f'), ('does', '?r', ('m2', '?x')), ('upd', '?f', '?x')),
               ('<=', ('upd', ('s', '?y'), '?x'), ('succ', '?x', '?y')),
               ('<=', ('upd', ('q', '?y'), '?x'), ('succ', '?x', '?y'), ('true', ('s', '?x'))),
               ('succ', '1', '2'), ('succ', '2', '3'),
               ('<=', 'terminal', ('true', ('s', '3'))), ('<=', ('goal', 'a', '100'), ('true', ('q', '3')))]


def random_game(seed):
    """A small random game rich in same-shape conditions, or-branches, aliases, bridges and twins."""
    rng = random.Random('game|%d' % seed)
    v = ['?a', '?b', '?c', '?d']
    rels = ['r%d' % i for i in range(rng.randint(2, 4))]
    fluents = ['f%d' % i for i in range(rng.randint(2, 4))]
    acts = ['act%d' % i for i in range(rng.randint(2, 4))]
    roles = ['p%d' % i for i in range(rng.randint(1, 2))]
    pick = rng.choice

    def lit():
        k = rng.random()
        if k < .45:
            return (pick(rels), pick(v), pick(v))
        if k < .7:
            return ('true', (pick(fluents), pick(v)))
        if k < .8:
            return ('distinct', pick(v), pick(v))
        if k < .9:
            return ('or', (pick(rels), pick(v), pick(v)), ('true', (pick(fluents), pick(v))))
        return ('not', ('true', (pick(fluents), pick(v))))

    def body(n):
        return tuple(lit() for _ in range(rng.randint(1, n)))
    out = [('role', p) for p in roles] + [('init', (f, '1')) for f in fluents]
    out += [(r, str(i), str(i + 1)) for r in rels[:2] for i in range(1, 4)]
    for r in rels[2:]:
        out += [('<=', (r, '?a', '?b')) + body(3) for _ in range(rng.randint(1, 2))]
    for a in acts:
        out.append(('<=', ('legal', '?r', (a, '?a')), ('role', '?r')) + body(2))
        for f in rng.sample(fluents, rng.randint(1, 2)):
            shared = body(3)
            out.append(('<=', ('next', (f, '?b')), ('does', '?r', (a, '?a'))) + shared)
            if rng.random() < .5:
                other = list(shared)
                rng.shuffle(other)
                out.append(('<=', ('next', (f, '?b')), ('does', '?r', (pick(acts), '?a'))) + tuple(other))
    if rng.random() < .6:
        for a in rng.sample(acts, 2):
            out.append(('<=', ('next', '?f'), ('does', '?r', (a, '?a')), ('upd', '?f', '?a')))
        out += [('<=', ('upd', (f, '?b'), '?a')) + body(2) for f in fluents[:2]]
    if rng.random() < .6:
        out += [('<=', ('w', '?a', '?b'), (rels[0], '?a', '?b')), ('<=', ('x', '?a', '?b', '?c'), ('w', '?a', '?b')),
                ('<=', ('y', '?a', '?b', '?c'), (rels[0], '?a', '?b'))]
    out += [('<=', ('next', (f, '?a')), ('true', (f, '?a'))) + body(1) for f in fluents[:2]]
    out += [('<=', 'terminal', ('true', (pick(fluents), '3')))]
    out += [('<=', ('goal', p, '100'), ('true', (pick(fluents), '3'))) for p in roles]
    return list(dict.fromkeys(out))


@pytest.mark.parametrize('game', [same_condition_shapes(False), same_condition_shapes(True), ALIAS_GAME, TWO_BRIDGES],
                         ids=['shapes', 'shapes_swapped', 'aliases', 'two_bridges'])
def test_the_audits_games(game):
    base = groups(game)
    for t in range(15):
        assert groups(*rewritten(game, random.Random(t))) == base, t


def test_swapping_one_rules_conditions_changes_nothing():
    assert groups(same_condition_shapes(False)) == groups(same_condition_shapes(True))


def test_alias_search_ignores_the_order_of_relations():
    maps = set()
    for p in itertools.permutations(ALIASES):
        with v23_order.scope():
            maps.add(tuple(sorted(clauses.detect_predicate_aliases(list(p)).items())))
    assert len(maps) == 1


@pytest.mark.parametrize('seed', range(30))
def test_random_games(seed):
    game = random_game(seed)
    base = groups(game)
    for t in range(4):
        assert groups(*rewritten(game, random.Random('%d|%d' % (seed, t)))) == base, t


def test_canonical_body_is_exact():
    """Equal exactly for the same rule up to the order of its conditions and its variables' names."""
    head = ('h', '?a')
    body = [('adj', '?a', '?b'), ('adj', '?b', '?c'), ('adj', '?c', '?d')]
    want = v23_order.canonical_body(head, tuple(body))
    ren = {'?a': '?q', '?b': '?a', '?c': '?z', '?d': '?b'}
    for p in itertools.permutations(body):
        assert v23_order.canonical_body(head, p) == want
        q = tuple(tuple(ren.get(x, x) for x in g) for g in p)
        assert v23_order.canonical_body(('h', '?q'), q) == want
    for other in ([('adj', '?a', '?b'), ('adj', '?b', '?c'), ('adj', '?b', '?d')],
                  [('adj', '?b', '?a'), ('adj', '?b', '?c'), ('adj', '?c', '?d')], body[:2]):
        assert v23_order.canonical_body(head, tuple(other)) != want


def test_canonical_body_needs_to_try_equal_readings():
    """p(x) and p(y) read the same until q(x) is placed: every order must give one form."""
    body = [('p', '?x'), ('p', '?y'), ('q', '?x', '?z'), ('r', '?y', '?z')]
    assert len({v23_order.canonical_body('h', p) for p in itertools.permutations(body)}) == 1


def test_many_interchangeable_conditions_are_fast():
    body = tuple(('p', '?x%d' % i) for i in range(40))
    assert len(v23_order.canonical_body('h', body)[1]) == 40


def test_standard_form_is_one_form():
    for game in (same_condition_shapes(False), ALIAS_GAME, TWO_BRIDGES):
        want, order = v23_order.standard_form(v23_order.category_names(game))
        assert sorted(order) == list(range(len(game)))
        for t in range(10):
            new, back = rewritten(game, random.Random(t))
            got, o2 = v23_order.standard_form(v23_order.category_names(new))
            assert got == want
            assert [back[i] for i in o2] == order


# ---- large but ordinary shapes stay fast (the first exact search was exponential on them) ---------------

@pytest.fixture
def few_refinements(monkeypatch):
    """Counts the refinements instead of the seconds, so the test does not depend on the machine."""
    calls = []
    real = v23_order._refine
    monkeypatch.setattr(v23_order, '_refine', lambda c, n: calls.append(1) or real(c, n))
    return calls


V20 = ['?x%d' % i for i in range(20)]


@pytest.mark.parametrize('body', [
    [('distinct', a, b) for a, b in itertools.combinations(V20, 2)],
    [('adj', a, b) for a, b in zip(V20, V20[1:])],
    [('adj', a, b) for a, b in zip(V20, V20[1:] + V20[:1])],
    [('or',) + tuple(('p', a) for a in V20)],
    [('p', a) for a in V20]], ids=['all_different', 'chain', 'ring', 'or', 'free'])
def test_large_bodies_need_few_refinements(body, few_refinements):
    want = v23_order.canonical_body('h', body)
    assert len(few_refinements) <= 60
    rng = random.Random(1)
    names = V20[:]
    rng.shuffle(names)
    other = [tuple(dict(zip(V20, names)).get(x, x) if isinstance(x, str) else
                   tuple(dict(zip(V20, names)).get(y, y) for y in x) for x in g) for g in body]
    rng.shuffle(other)
    assert v23_order.canonical_body('h', other) == want


def test_a_full_deck_needs_few_refinements(few_refinements):
    deck = ['c%d' % i for i in range(52)]
    game = [('role', 'p')] + [('card', c) for c in deck] + [('init', ('deck', c)) for c in deck] + [
        ('<=', ('legal', '?p', ('take', '?c')), ('true', ('deck', '?c')), ('role', '?p')),
        ('<=', ('next', ('hand', '?c')), ('does', '?p', ('take', '?c')))]
    want = v23_order.standard_form(v23_order.category_names(game))[0]
    assert len(few_refinements) <= 20
    new, _back = rewritten(game, random.Random(3))
    assert v23_order.standard_form(v23_order.category_names(new))[0] == want


def test_look_alikes_that_are_not_interchangeable():
    """Two rings of three against one of six: refinement alone cannot tell the names apart."""
    def rings(*sizes):
        out, k = [], 0
        for n in sizes:
            out += [('adj', 's%d' % (k + i), 's%d' % (k + (i + 1) % n)) for i in range(n)]
            k += n
        return out
    forms = {}
    for key, game in (('33', rings(3, 3)), ('6', rings(6)), ('345', rings(3, 4, 5)), ('12', rings(12))):
        forms[key] = {repr(v23_order.standard_form(v23_order.category_names(
            rewritten(game, random.Random(t))[0]))[0]) for t in range(8)}
        assert len(forms[key]) == 1, key
    assert forms['33'] != forms['6'] and forms['345'] != forms['12']


def test_an_alias_that_fits_one_base_in_two_ways_keeps_that_base():
    """`v` fits only `b`, by dropping either argument: which base it varies is not in doubt. `u`, built on
    `v`, is tried with both fits, so the order of `v`'s arguments changes nothing."""
    x, y = (('t', '?x'), ('s', '?x')), (('t', '?y'), ('s', '?y'))
    rules = [('<=', ('b', '?x')) + x, ('<=', ('v', '?x', '?y')) + x + y,
             ('<=', ('c', '?x'), ('b', '?x'), ('s', '?x')), ('<=', ('u', '?x', '?z'), ('v', '?x', '1'), ('s', '?x'))]
    swapped = [('<=', ('v', '?y', '?x')) + x + y if r[1][0] == 'v' else r for r in rules]
    swapped[3] = ('<=', ('u', '?x', '?z'), ('v', '1', '?x'), ('s', '?x'))
    with v23_order.scope():
        got = clauses.detect_predicate_aliases(rules)
        assert got == clauses.detect_predicate_aliases(swapped) == clauses.detect_predicate_aliases(rules[::-1])
    assert got['v'] == 'b' and got['u'] == 'c'


def test_an_alias_that_fits_two_bases_gets_none():
    both = ('t', '?x'), ('s', '?x')                 # real rules: a mere name of `t` would be no base anyway
    rules = [('<=', ('a', '?x')) + both, ('<=', ('b', '?x')) + both,
             ('<=', ('v', '?x', '?y')) + both + (('distinct', '?x', '?y'),)]
    with v23_order.scope():
        assert clauses.detect_predicate_aliases(rules) == {} == clauses.detect_predicate_aliases(rules[::-1])


def test_a_statement_read_differently_by_its_callers_stays_as_written():
    """No caller's reading comes first: the text and the vocabulary do not depend on the callers' order,
    and the features of every reading are kept."""
    from lgref.identify import v23
    forms = v23_order.category_names(TWO_BRIDGES)
    seen = {}
    for order in (range(len(forms)), reversed(range(len(forms)))):
        order = list(order)
        nodes = v23_order.ranked_nodes([forms[i] for i in order])
        with v23_order.scope():
            view, _views, _aside = v23.analyse(nodes, v23.RULES_C3F12L, with_twins=True)
        for n in view:
            seen.setdefault(order[n.index], set()).add((repr(n.raw), tuple(sorted(n.actions_read))))
    assert all(len(v) == 1 for v in seen.values()), seen
    text, actions = next(iter(seen[7]))
    assert text == repr(forms[7]) and len(actions) == 2


def test_twins_with_conditions_in_another_order_are_found():
    from lgref.identify import v23
    a = ('<=', ('a', '?x', '?z'), ('adj', '?x', '?y'), ('adj', '?y', '?z'))
    b = ('<=', ('b', '?p', '?r'), ('adj', '?q', '?r'), ('adj', '?p', '?q'))
    with v23_order.scope():
        assert v23.same_up_to_name([a, b])['a'] == frozenset('ab')
    assert v23.same_up_to_name([a, b])['a'] == frozenset('a')


def test_readings_with_two_action_types_have_none():
    from types import SimpleNamespace as NS
    from lgref.identify import v23

    def node(t):
        sets = {a: set() for a in ('body_predicates', 'fluents_read', 'fluents_written', 'actions_read',
                                   'knowledge_read', 'piece_types', 'action_subjects', 'negated_goals')}
        return NS(action_type=t, generic_effect=False, terminal_dependency=False, **sets)
    for types, want in ((('x', 'y'), None), (('y', 'x'), None), ((None, 'x', 'y'), None), ((None, 'x'), 'x'), (('x', 'x'), 'x')):
        nodes = [node(t) for t in types]
        with v23_order.scope():
            v23._union_features(nodes[0], nodes[1:])
        assert nodes[0].action_type == want, types
