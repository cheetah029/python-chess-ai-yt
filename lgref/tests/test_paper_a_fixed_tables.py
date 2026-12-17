"""The #400 post-freeze amendment: fixed tables as rules (decision 3c).

Pins the coded half of the cut on hand-built cases, that the verdict
file covers exactly the candidates of every benchmark game, that the
amendment changes only fixed-table statements, and that the frozen
reference is untouched.
"""

import pytest

import lgref  # noqa: F401
from lgref.bench import setup
from lgref.bench.catalog import game_path, in_split
from lgref.identify.clauses import load, normalize

GAMES = list(in_split('dev')) + list(in_split('test'))


def _toy(text):
    from ggp.infix import parse_infix
    return normalize(parse_infix(text))


def test_a_table_read_only_through_a_helper_is_a_candidate():
    nodes = _toy('\n'.join([
        'role(a)', 'win(5)', 'won(P) :- true(at(P,X)) & win(X)',
        'goal(a,100) :- won(a)', 'terminal :- won(a)',
        'init(at(a,1))', 'legal(a,noop)', 'next(at(a,X)) :- true(at(a,X))']))
    got = setup.fixed_table_candidates(nodes)
    assert got == {'win': ['goal', 'terminal']}


def test_a_table_that_shapes_only_next_is_a_candidate():
    nodes = _toy('\n'.join([
        'role(a)', 'ring(1,2)', 'ring(2,1)', 'init(at(1))', 'legal(a,go)',
        'next(at(Y)) :- true(at(X)) & ring(X,Y)', 'terminal :- true(at(2))',
        'goal(a,100) :- true(at(2))']))
    assert setup.fixed_table_candidates(nodes) == {'ring': ['next']}


def test_a_state_reading_helper_is_not_a_fixed_table():
    nodes = _toy('\n'.join([
        'role(a)', 'init(at(1))', 'here(X) :- true(at(X))',
        'legal(a,go) :- here(1)', 'next(at(2)) :- does(a,go)',
        'terminal :- here(2)', 'goal(a,100) :- here(2)']))
    assert setup.fixed_table_candidates(nodes) == {}


def test_an_unused_table_is_not_a_candidate():
    nodes = _toy('\n'.join([
        'role(a)', 'spare(1)', 'init(at(1))', 'legal(a,go)',
        'next(at(2)) :- does(a,go)', 'terminal :- true(at(2))',
        'goal(a,100) :- true(at(2))']))
    assert setup.fixed_table_candidates(nodes) == {}


@pytest.mark.parametrize('game', GAMES)
def test_verdicts_cover_exactly_the_candidates(game):
    assert setup.check_fixed_tables(game, load(game_path(game))) == []


def test_the_examples_the_user_named_are_rules():
    for game, table in (('corridor', 'inside'), ('breakthrough5',
                                                 'goalrow'),
                        ('kalah_mini', 'ahead')):
        assert setup.fixed_table_verdicts(game)[table]['verdict'] == 'rule'


@pytest.mark.parametrize('game', GAMES)
def test_the_amendment_changes_only_fixed_table_statements(game):
    nodes = load(game_path(game))
    frozen = setup.reference_kinds(game, nodes)
    amended = setup.amended_reference_kinds(game, nodes)
    tables = set(setup.fixed_table_candidates(nodes))
    for node in nodes:
        if frozen[node.node_id] != amended[node.node_id]:
            assert node.head_predicate in tables


def test_the_doc_lists_every_game(tmp_path):
    path = setup.write_fixed_tables_doc(GAMES, str(tmp_path / 'f.md'))
    text = open(path).read()
    for game in GAMES:
        assert '## {}'.format(game) in text
    assert 'MISSING' not in text


# The metric-11 table was recorded at #400, before #575 changed three of
# its games. Regenerating it must reproduce the recorded rows (#596).
CHANGED_SINCE_400 = ('skirmish', 'checkers_4x4', 'foxgeese_mini')


def _recorded_rows():
    import os
    path = os.path.join(os.path.dirname(setup.FIXED_TABLES_DOC),
                        'fixed-tables.md')
    text = open(path).read().split('## Effect on metric 11', 1)[1]
    return {line.split('|')[1].strip(): line for line in text.splitlines()
            if line.startswith('| ') and not line.startswith('| game')}


def _generated_rows(rows):
    return {line.split('|')[1].strip(): line
            for line in setup.format_amended(rows).splitlines()
            if line.startswith('| ') and not line.startswith('| game')}


def test_the_recorded_metric11_rows_are_reproduced_on_the_frozen_copies():
    recorded = _recorded_rows()
    got = _generated_rows(setup.metric11_rows(list(CHANGED_SINCE_400)))
    for game in CHANGED_SINCE_400:
        assert got[game] == recorded[game], game


def test_the_current_games_would_change_the_recorded_rows():
    # Guards the test above: without the frozen copies the rows differ.
    recorded = _recorded_rows()
    got = _generated_rows(setup.report(list(CHANGED_SINCE_400)))
    assert all(got[g] != recorded[g] for g in CHANGED_SINCE_400)


def test_the_doc_says_where_the_metric11_numbers_come_from(tmp_path):
    path = setup.write_fixed_tables_doc(['nim'], str(tmp_path / 'f.md'))
    assert setup.METRIC11_NOTE in open(path).read()
    assert setup.METRIC11_NOTE in open(setup.FIXED_TABLES_DOC).read()


# #598: the doc holds sections written by hand; regenerating must not
# silently delete them.
def test_lost_lines_ignores_table_rows_and_keeps_prose_and_headings():
    old = '# t\n\nintro\n\n## a\n\n| x | 1 |\n\n## b\n\nhand note\n'
    new = '# t\n\nintro\n\n## a\n\n| x | 2 |\n'
    assert setup.lost_lines(old, new) == ['## b', 'hand note']
    assert setup.lost_lines(old, old) == []


def test_regenerating_refuses_to_drop_hand_written_sections(tmp_path):
    path = tmp_path / 'f.md'
    path.write_text('## a hand-written section\n\nkept by hand\n')
    with pytest.raises(ValueError, match='refusing to overwrite'):
        setup.write_fixed_tables_doc(['nim'], str(path))
    assert 'kept by hand' in path.read_text()
    setup.write_fixed_tables_doc(['nim'], str(path), force=True)
    assert 'kept by hand' not in path.read_text()


def test_regenerating_its_own_output_is_allowed(tmp_path):
    path = str(tmp_path / 'f.md')
    setup.write_fixed_tables_doc(['nim'], path)
    setup.write_fixed_tables_doc(['nim'], path)


def test_the_committed_doc_is_protected(tmp_path):
    # The held-out sections are written by hand, so the default
    # regeneration must refuse rather than delete them. Works on a copy,
    # so a broken guard cannot damage the committed doc.
    import shutil
    path = tmp_path / 'fixed-tables.md'
    shutil.copy(setup.FIXED_TABLES_DOC, path)
    before = path.read_text()
    with pytest.raises(ValueError, match='refusing to overwrite'):
        setup.write_fixed_tables_doc(GAMES, str(path))
    assert path.read_text() == before
