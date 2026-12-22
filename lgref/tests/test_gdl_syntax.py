"""#637: GDL in several syntaxes (lgref.gdl_syntax). Hand-built cases per syntax element, detection and
refusals, and every dev game in every mechanical variant against the official file."""

import os
import sys

import pytest

from ggp.infix import parse_infix
from lgref import gdl_syntax as gs
from lgref.bench import catalog
from lgref.identify.clauses import load

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'tools', 'gdl_syntax')
sys.path.insert(0, TOOLS)
import write_dialects  # noqa: E402

CANON = 'legal(P,mark(X)) :- true(control(P)) & ~true(cell(X)) & distinct(X,P)\n'


def forms(text):
    return parse_infix(gs.to_canonical(text))


@pytest.mark.parametrize('text', [
    CANON,                                                                       # infix
    'legal(P, mark(X)) :- true(control(P)) & ~true(cell(X)) & distinct(X, P).',  # infix, period
    'legal(P,mark(X)) <= true(control(P)) & ~true(cell(X)) & distinct(X,P)',     # infix, <=
    'legal(P,mark(X)) :-\n    true(control(P)) &\n\t~true(cell(X))\n    & distinct(X,P)',  # several lines
    '(<= (legal ?p (mark ?x)) (true (control ?p)) (not (true (cell ?x))) (distinct ?x ?p))',  # KIF
    '(<= (LEGAL ?P (MARK ?X)) (TRUE (CONTROL ?P)) (NOT (TRUE (CELL ?X))) (DISTINCT ?X ?P))',  # KIF capitals
    '(<= (legal ?p (mark ?x)) (and (true (control ?p)) (not (true (cell ?x)))) (distinct ?x ?p))',
    'legal(P, mark(X)) :- true(control(P)), \\+ true(cell(X)), distinct(X, P).',  # Prolog
    'legal(P, mark(X)) :- true(control(P)), not(true(cell(X))), X \\= P.',       # Prolog not(), \=
    'legal(P,mark(X)) :- true(control(P)), \\+true(cell(X)), distinct(X,P).\r\n',  # CRLF, \+ unspaced
])
def test_every_way_of_writing_one_rule(text):
    assert forms(text) == parse_infix(CANON)


def test_facts_and_zero_arity_names():
    want = parse_infix('role(a)\nterminal :- open\nopen :- true(gate)\n')
    for text in ('role(a)\nterminal :- open\nopen :- true(gate)\n',
                 'role(a).\nterminal :- open.\nopen :- true(gate).\n',
                 '(role a)\n(<= terminal open)\n(<= open (true gate))\n',
                 '(role a)\n(<= (terminal) (open))\n(<= (open) (true (gate)))\n'):
        assert forms(text) == want


def test_a_fact_with_a_variable_is_a_rule_in_every_syntax():
    want = parse_infix('same(X,X)\n')
    assert want == [('<=', ('same', '?x', '?x'))]
    for text in ('same(X,X).', '(<= (same ?x ?x))', '(same ?x ?x)', 'same(X, X).'):
        assert forms(text) == want


@pytest.mark.parametrize('text', [
    'p(X) :- a(X) | b(X)',
    'p(X) :- a(X) ; b(X).',
    'p(X) :- ( a(X) ; b(X) ).',
    '(<= (p ?x) (or (a ?x) (b ?x)))',
])
def test_or_becomes_one_rule_per_branch_in_order(text):
    assert forms(text) == parse_infix('p(X) :- a(X)\np(X) :- b(X)\n')


def test_two_ors_expand_first_outermost_as_build_integrated_does():
    from ggp.infix import forms_to_infix_lines
    from ggp.parser import parse
    kif = '(<= (p ?x) (or (a ?x) (b ?x)) (c ?x) (or (d ?x) (e ?x)))'
    official = forms_to_infix_lines(parse(kif))            # build_integrated.py's converter
    assert gs.to_canonical(kif).splitlines() == official
    assert gs.to_canonical('p(X) :- (a(X) ; b(X)), c(X), (d(X) ; e(X)).').splitlines() == official
    assert official == ['p(X) :- a(X) & c(X) & d(X)', 'p(X) :- a(X) & c(X) & e(X)',
                        'p(X) :- b(X) & c(X) & d(X)', 'p(X) :- b(X) & c(X) & e(X)']


def test_or_of_conjunctions():
    want = parse_infix('p :- a & b\np :- c\n')
    for text in ('p :- (a & b) | c', 'p :- a, b ; c.', '(<= p (or (and a b) c))'):
        assert forms(text) == want


def test_equality_is_resolved_as_in_build_integrated():
    want = parse_infix('p(c) :- q(c)\n')
    for text in ('(<= (p ?x) (q ?x) (= ?x c))', 'p(X) :- q(X), X = c.'):
        assert forms(text) == want


def test_comments_in_every_syntax():
    want = parse_infix('role(a)\n')
    for text in ('% c\nrole(a) % c\n', '; c\n(role a) ; c\n', '/* c\n c */ role(a). % c\n'):
        assert forms(text) == want


def test_underscore_and_anonymous_variables_get_safe_names():
    got = forms('p(X) :- q(X, _), r(_Y, _), s(_Y).')
    (_, head, q, r, s) = got[0]
    assert head == ('p', '?x')
    assert q[2] != r[2] and q[2].startswith('?anon') and r[2].startswith('?anon')
    assert r[1] == s[1] and r[1] != '?x'


def test_gdl_ii_and_iii_keywords_pass_through():
    want = parse_infix('role(random)\nsees(R,seen(X)) :- does(R,look(X))\n'
                       'knows(R,p) :- true(q)\n')
    for text in ('role(random).\nsees(R, seen(X)) :- does(R, look(X)).\nknows(R, p) :- true(q).',
                 '(ROLE RANDOM)\n(<= (SEES ?r (SEEN ?x)) (DOES ?r (LOOK ?x)))\n(<= (KNOWS ?r p) (TRUE q))'):
        assert forms(text) == want


@pytest.mark.parametrize('text,dialect', [
    (CANON, gs.INFIX),
    ('role(a)\nrole(b)\n', gs.INFIX),                    # shared features only: read as infix
    ('p :- q.\n', gs.INFIX),
    ('p :- q, r.\n', gs.PROLOG),
    ('p :- \\+ q.\n', gs.PROLOG),
    ('role(a).\np :- q, r.\n', gs.PROLOG),
    ('(role a)\np :- q & r\n', gs.MIXED),
    ('(role a)', gs.PREFIX),
    ('; header\n(role a)', gs.PREFIX),
])
def test_detection(text, dialect):
    assert gs.detect(text) == dialect


def test_shared_features_read_the_same_in_infix_and_prolog():
    assert forms('p :- q\nr(a)\n') == forms('p :- q.\nr(a).\n')


@pytest.mark.parametrize('text,want', [
    ('p :- a & b, c', 'p :- a & b & c'),
    ('p :- ~a, b.', 'p :- ~a & b'),
    ('p :- not a & \\+ b, ~c', 'p :- ~a & ~b & ~c'),
    ('p <= a, b & c.', 'p :- a & b & c'),
    ('p :- a | b ; c or d', 'p :- a\np :- b\np :- c\np :- d'),
    ('p :- or(a, b), c', 'p :- a & c\np :- b & c'),
])
def test_operators_may_be_mixed_within_a_statement(text, want):
    assert forms(text) == parse_infix(want + '\n')


def test_statements_may_each_use_their_own_syntax():
    mixed = """(role a)
q(X) :- r(X), \\+ s(X).
(<= (t ?x) (r ?x) (not (s ?x)))
u(X) <= r(X) & ~s(X)
v(X) :- r(X) | s(X)
"""
    want = parse_infix('role(a)\nq(X) :- r(X) & ~s(X)\nt(X) :- r(X) & ~s(X)\nu(X) :- r(X) & ~s(X)\n'
                       'v(X) :- r(X)\nv(X) :- s(X)\n')
    assert forms(mixed) == want
    assert gs.detect(mixed) == gs.MIXED


@pytest.mark.parametrize('text,where', [
    ('; header\n(role a) ; after a prefix statement\nrole(b).\n; after a "."\n', 'comment'),
    ('p :- a ; b.', 'or'),
    ('p :- (a\n; b).', 'or inside brackets'),
    ('p :- a ;\n b.', 'or at a line end'),
    ('role(a)\n\n; a comment after a blank line\n', 'comment'),
])
def test_semicolon_by_place(text, where):
    got = forms(text)
    if where == 'comment':
        assert all(f[0] == 'role' for f in got)
    else:
        assert got == parse_infix('p :- a\np :- b\n')


@pytest.mark.parametrize('text,words', [
    ('role(a)\n; comment or or?\n', ('could be a comment', 'line 2')),
    ('role(a) ; comment', ('means "or"',)),
    ('role(wHite).\n(role white)', ("'wHite'", "'white'", 'spelled')),
    ('(ROLE a)\n(role b)', ("'ROLE'", "'role'")),
    ('p(Pile) :- q(PILE)', ("'PILE'", "'Pile'", 'differ only by case')),
    ('p :- (a b & c)', ('either way',)),
    ('(<= (p ?x) q(X))', ("'X'", 'variable', 'constant')),
    ('p :- (TRUE (control P)) & true(x)', ("'TRUE'", "'true'", 'spelled')),
    ('p :- (a ~ b)', ('expected',)),
    ("role('White').", ('quoted',)),
    ('p :- a(X,).', ('expected',)),
    ('p :- (a.', ('bracket',)),
    ('p :- a.b', ('unexpected',)),
    ('p :- ~(a & b)', ('"not" over',)),
    ('p :- X(a)', ('variable',)),
    ('(role a', ('unbalanced',)),
])
def test_refusals_name_the_problem(text, words):
    with pytest.raises(gs.SyntaxProblem) as e:
        gs.to_canonical(text)
    for w in words:
        assert w in str(e.value), str(e.value)


def test_question_mark_variables_in_infix():
    assert forms('p(?x) :- q(?x) & ~r(?x)') == forms('p(X) :- q(X) & ~r(X)')


def test_load_takes_a_path_or_text(tmp_path):
    f = tmp_path / 'g.gdl'
    f.write_text('(role a)\n(<= terminal (true (done)))\n')
    a, b = gs.load(str(f)), gs.load(f.read_text())
    assert [(n.node_id, n.raw) for n in a] == [(n.node_id, n.raw) for n in b]


def test_lgref_identify_load_is_unchanged_and_still_refuses_prefix(tmp_path):
    f = tmp_path / 'g.gdl'
    f.write_text('(<= terminal (true (done)))\n')
    with pytest.raises(ValueError):
        load(str(f))


@pytest.mark.parametrize('game', catalog.in_split('dev'))
@pytest.mark.parametrize('variant', write_dialects.VARIANTS)
def test_every_dev_game_in_every_variant_loads_identically(game, variant):
    path = catalog.game_path(game)
    official = load(path)
    text = write_dialects.write(parse_infix(open(path).read()), variant)
    got = gs.load(text)
    assert [(n.index, n.node_id, n.raw) for n in got] == [(n.index, n.node_id, n.raw) for n in official]


@pytest.mark.parametrize('name', sorted(os.listdir(os.path.join(TOOLS, 'hand'))))
def test_hand_written_descriptions_load_identically(name):
    game = name.split('.')[0]
    official = load(catalog.game_path(game))
    got = gs.load(open(os.path.join(TOOLS, 'hand', name), newline='').read())
    assert [(n.index, n.node_id, n.raw) for n in got] == [(n.index, n.node_id, n.raw) for n in official]


@pytest.mark.parametrize('game', catalog.in_split('dev'))
@pytest.mark.parametrize('seed', write_dialects.MIXED_SEEDS)
def test_every_dev_game_mixed_per_statement_loads_identically(game, seed):
    path = catalog.game_path(game)
    official = load(path)
    text = write_dialects.write_mixed(parse_infix(open(path).read()), seed)
    got = gs.load(text)
    assert [(n.index, n.node_id, n.raw) for n in got] == [(n.index, n.node_id, n.raw) for n in official]


def test_two_variable_styles_in_one_statement_are_two_variables():
    got = forms('p(X) :- q(X, ?x)')
    (_lt, head, q) = got[0]
    assert head == ('p', '?x') and q[1] == '?x' and q[2] not in ('?x',) and q[2].startswith('?')
    assert forms('p(?x) :- q(?x, Y)') == forms('p(X) :- q(X, Y)')


@pytest.mark.parametrize('text,want', [
    ('legal(P, mark(X)) :- (true (control P)) & ~(true (cell X b))',
     'legal(P,mark(X)) :- true(control(P)) & ~true(cell(X,b))'),
    ('next(cell(M, x)) :- (does ?p (mark M))', 'next(cell(M,x)) :- does(P,mark(M))'),
    ('p(X) :- (not (q X)), (r X)', 'p(X) :- ~q(X) & r(X)'),
    ('p(X) :- (or (q X) (r X))', 'p(X) :- q(X)\np(X) :- r(X)'),
    ('p(X) :- (does ?r mark(X)) & s(X)', 'p(X) :- does(R,mark(X)) & s(X)'),
    ('p :- (a)', 'p :- a'),
    ('p :- (a & b) | (c)', 'p :- a & b\np :- c'),
    ('(<= (legal ?p noop) true(control(?p)))', 'legal(P,noop) :- true(control(P))'),
    ('(<= (p ?x) (q ?x) r(?x, s(t)))', 'p(X) :- q(X) & r(X,s(t))'),
    ('(legal ?p noop) :- true(control(?p))', 'legal(P,noop) :- true(control(P))'),
    ('legal(P, (mark (f X) b)) :- true(control(P))', 'legal(P,mark(f(X),b)) :- true(control(P))'),
])
def test_prefix_and_infix_pieces_within_one_statement(text, want):
    assert forms(text) == parse_infix(want + '\n')


@pytest.mark.parametrize('game', catalog.in_split('dev'))
@pytest.mark.parametrize('seed', write_dialects.MIXED_SEEDS)
def test_every_dev_game_mixed_within_statements_loads_identically(game, seed):
    path = catalog.game_path(game)
    official = load(path)
    text = write_dialects.write_mixed_within(parse_infix(open(path).read()), seed)
    got = gs.load(text)
    assert [(n.index, n.node_id, n.raw) for n in got] == [(n.index, n.node_id, n.raw) for n in official]
