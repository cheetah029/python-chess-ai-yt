"""The rewordings that keep the meaning (`lgref.bench.meaning_rewrites`): what each writes, on small games; that another game is
refused; and what is scored."""
import pytest

from ggp.infix import parse_infix
from lgref.bench import catalog, experiments, rewrites, wellformed
from lgref.bench import meaning_rewrites as M
from lgref.identify.clauses import normalize


def played(text):
    return list(wellformed.walk(text, games=2, seed=0)[0])[:25]


def game(name):
    with open(catalog.game_path(name)) as handle:
        return handle.read()


def said(made):
    return [rewrites.to_text([f]).strip() for f in made[0]]


LAMP = """role(x)
role(o)
opponent(x,o)
opponent(o,x)
sq(1)
sq(2)
init(control(x))
init(cell(1,b))
init(cell(2,b))
legal(P,mark(M)) :- true(control(P)) & true(cell(M,b))
legal(P,noop) :- true(control(Q)) & opponent(P,Q)
next(control(Q)) :- true(control(P)) & opponent(P,Q)
next(cell(M,P)) :- does(P,mark(M))
next(cell(M,W)) :- true(cell(M,W)) & ~hit(M)
hit(M) :- does(P,mark(M))
open :- true(cell(M,b))
terminal :- ~open
goal(P,100) :- true(cell(1,P))
goal(P,0) :- role(P) & ~true(cell(1,P))
"""


@pytest.mark.parametrize('name, there, gone', [
    ('split_roles', ['goal(x,0) :- ~true(cell(1,x))', 'goal(o,0) :- ~true(cell(1,o))'],
     ['goal(P,0) :- role(P) & ~true(cell(1,P))']),
    ('split_keep', ['next(cell(M,b)) :- true(cell(M,b)) & ~hit(M)',
                    'next(cell(M,W)) :- true(cell(M,W)) & ~hit(M) & distinct(W,b)'],
     ['next(cell(M,W)) :- true(cell(M,W)) & ~hit(M)']),
    ('reverse_facts', ['init(cell(b,1))', 'next(cell(P,M)) :- does(P,mark(M))'], ['init(cell(1,b))']),
    ('value_facts', ['init(control_x)', 'next(cell_x(M)) :- does(x,mark(M))', 'legal(P,noop) :- true(control_x) & opponent(P,x)'],
     ['init(control(x))']),
    ('no_blanks', ['filled_0(A0) :- true(cell(A0,VALUE))', 'open :- place_0(M) & ~filled_0(M)', 'place_0(1)'],
     ['init(cell(1,b))']),
    ('add_ranges', ['next(cell(M,W)) :- true(cell(M,W)) & ~hit(M) & sq(M)'], ['next(cell(M,W)) :- true(cell(M,W)) & ~hit(M)']),
    ('table_distinct', ['next(control(Q)) :- true(control(P)) & role(P) & role(Q) & distinct(P,Q)'], ['opponent(x,o)']),
    ('named_not', ['no_hit_0(M) :- true(cell(M,W)) & ~hit(M)', 'next(cell(M,W)) :- true(cell(M,W)) & no_hit_0(M)'], []),
    ('turn_by_action', ['next(control(Q)) :- does(P,mark(ANY1)) & opponent(P,Q)'], ['next(control(Q)) :- true(control(P)) & opponent(P,Q)']),
    ('turn_said', ['next(control(Q)) :- moved_0(P) & opponent(P,Q)', 'moved_0(PLAYER) :- does(PLAYER,mark(ANY1))'],
     ['next(control(Q)) :- true(control(P)) & opponent(P,Q)']),
    ('turn_by_noop', ['next(control(PLAYER)) :- does(PLAYER,noop)'], ['next(control(Q)) :- true(control(P)) & opponent(P,Q)']),
    ('each_value', ['next(cell(1,P)) :- does(P,mark(1))', 'hit(2) :- does(P,mark(2))'], ['next(cell(M,P)) :- does(P,mark(M))']),
    ('named_does', ['next(cell(M,P)) :- did_mark_0(P,M)', 'hit(M) :- did_mark_0(P,M)', 'did_mark_0(P,A1) :- does(P,mark(A1))'],
     ['next(cell(M,P)) :- does(P,mark(M))']),
])
def test_what_a_rewording_writes(name, there, gone):
    made = M.make(name, LAMP, played(LAMP))
    assert not isinstance(made, str), made
    lines = said(made)
    assert [t for t in there if t not in lines] == [] and [t for t in gone if t in lines] == []


def test_the_users_two_examples():
    """2026-12-28: whose turn it is, as two cases or with a table; what stays, as rules for blanks or one with `~marked`."""
    text = game('tictactoe')
    turn = said(M.make('fold_table', text, played(text)))
    assert any(t.startswith('next(control(CASE') for t in turn) and 'next(control(xplayer)) :- true(control(oplayer))' not in turn
    kept = [t for t in said(M.make('touch_keep', text, played(text))) if t.startswith('next(cell(') and 'true(cell(' in t]
    assert len(kept) == 1 and '~touched_0(M,N)' in kept[0]


def test_the_two_directions_undo_each_other():
    text = LAMP.replace('opponent(x,o)\nopponent(o,x)\n', '').replace('opponent(P,Q)', 'role(P) & role(Q) & distinct(P,Q)')
    table = M.make('distinct_table', text, played(text))
    assert any(t.startswith('different_0(') for t in said(table))
    back = M.make('table_distinct', rewrites.to_text(table[0]), played(text))
    assert not any('different' in t for t in said(back))
    ranged = M.make('add_ranges', LAMP, played(LAMP))
    assert sorted(said(M.make('drop_ranges', rewrites.to_text(ranged[0]), played(LAMP)))) == sorted(
        rewrites.to_text([f]).strip() for f in parse_infix(LAMP))


def test_another_game_is_refused():
    """In kriegtictactoe a blank square stays blank for a reason of its own: one rule for all values is another game."""
    text = game('kriegtictactoe')
    assert M.make('merge_keep', text, played(text)) == 'another game: next state'


@pytest.mark.parametrize('old, new, what', [
    ('init(cell(2,b))\n', '', 'start'),
    ('next(cell(M,P)) :- does(P,mark(M))', 'next(cell(M,P)) :- does(P,mark(M)) & sq(M) & distinct(M,2)', 'next state'),
    ('terminal :- ~open', 'terminal :- ~open\nterminal :- true(cell(1,x))', 'end'),
    ('goal(P,100) :- true(cell(1,P))', 'goal(P,90) :- true(cell(1,P))', 'payoffs'),
    ('legal(P,noop) :- true(control(Q)) & opponent(P,Q)', 'legal(P,pass) :- true(control(Q)) & opponent(P,Q)', 'moves'),
])
def test_a_planted_fault_is_noticed(old, new, what):
    assert old in LAMP
    assert what in M.differences(LAMP, LAMP.replace(old, new), played(LAMP))
    assert M.differences(LAMP, LAMP, played(LAMP)) == []


@pytest.mark.parametrize('name', ['nim', 'tictactoe', 'corridor', 'montyhall', 'tricks_mini'])
def test_every_rewording_is_the_same_game_or_says_why_not(name):
    text = game(name)
    states, forms = played(text), parse_infix(text)
    for rewording in M.MEANING_REWRITES:
        made = M.make(rewording, text, states)
        if isinstance(made, str):
            assert made == 'nothing to change' or made.startswith('another game: '), (rewording, made)
            continue
        new, prov = made
        assert set(prov) == set(range(len(new))) and set().union(*prov.values()) <= set(range(len(forms)))
        assert sorted(map(repr, new)) != sorted(map(repr, forms))


def test_only_statements_that_something_stands_for_are_scored():
    text = game('tictactoe')
    nodes = normalize(parse_infix(text))
    before = experiments.grouping_for('lgref_v23', nodes, 0)
    new, prov = M.make('no_blanks', text, played(text))
    after = experiments.grouping_for('lgref_v23', normalize(new), 0)
    assert len(set().union(*prov.values())) < len(nodes)
    assert M.score(before, after, prov, len(nodes)) == 1.0


def test_rows():
    rows = M.meaning_rows('nim', ['lgref_v23'], seeds=(0, 1), names=['value_facts', 'no_blanks'])
    assert [(r['rewrite'], r.get('seed'), 'f1' in r) for r in rows] == [
        ('value_facts', 0, True), ('value_facts', 1, True), ('no_blanks', None, False)]


def test_what_stays_is_not_spread_where_the_move_does_not_name_who():
    """Review 24: `leaves(P)` says who moved, which the move itself does not; that crashed."""
    from ggp.infix import parse_infix
    from lgref.bench import meaning_rewrites
    forms = parse_infix('role(ann)\nlegal(P,walk(Y)) :- role(P) & place(Y)\nplace(a)\nnext(at(P,Y)) :- does(P,walk(Y))\n'
                        'next(at(P,X)) :- true(at(P,X)) & ~leaves(P)\nleaves(P) :- does(P,walk(Y))\n')
    assert list(meaning_rewrites.FUNCTIONS['spread_keep'](forms, {})) == []


TURN = """role(x)
role(o)
init(control(x))
init(left(3))
succ(0,1)
succ(1,2)
succ(2,3)
legal(P,take) :- true(control(P))
legal(x,noop) :- true(control(o))
legal(o,noop) :- true(control(x))
next(control(x)) :- true(control(o))
next(control(o)) :- true(control(x))
next(left(M)) :- true(left(N)) & succ(M,N)
terminal :- true(left(0))
goal(P,100) :- true(control(P))
goal(P,0) :- role(P) & ~true(control(P))
"""


def test_whose_turn_it_is_in_one_rule():
    """12-29: written so in most games by other authors, and in none of the two-player development games."""
    idle = 'legal(PLAYER,noop) :- role(PLAYER) & ~true(control(PLAYER))'
    denied = M.make('turn_denied', TURN, played(TURN))
    assert idle in said(denied) and 'next(control(PLAYER)) :- role(PLAYER) & ~true(control(PLAYER))' in said(denied)
    assert len(denied[0]) == 14 and [sorted(p) for p in denied[1].values() if len(p) > 1] == [[8, 9], [10, 11]]
    table = M.make('turn_table', TURN, played(TURN))
    assert idle in said(table) and 'next(control(PLAYER)) :- true(control(OTHER)) & other_0(OTHER,PLAYER)' in said(table)
    assert {'other_0(x,o)', 'other_0(o,x)'} <= set(said(table))
    known = TURN + 'rival(x,o)\nrival(o,x)\n'                               # the author's own table is taken
    assert 'next(control(PLAYER)) :- true(control(OTHER)) & rival(OTHER,PLAYER)' in said(M.make('turn_table', known, played(known)))


@pytest.mark.parametrize('old, new', [
    ('legal(o,noop) :- true(control(x))', 'legal(o,wait) :- true(control(x))'),         # not the same for both
    ('legal(x,noop) :- true(control(o))', 'legal(x,noop) :- true(control(o)) & true(left(3))'),
])
def test_rules_that_differ_for_the_players_are_left(old, new):
    text = TURN.replace(old, new)
    made = M.make('turn_denied', text, played(text))
    assert not any('legal(PLAYER' in line for line in said(made))


def test_other_facts_of_the_other_player_do_not_spoil_it():
    """Review 25: "x has lost if o has won" is no turn, and the author's own variable `Player` is not taken."""
    text = TURN.replace('goal(P,0) :- role(P) & ~true(control(P))\n', 'next(won(P)) :- true(left(1)) & true(control(P))\n'
                        'goal(x,0) :- true(won(o))\ngoal(o,0) :- true(won(x))\n').replace(
                            'next(left(M)) :- true(left(N)) & succ(M,N)', 'next(left(Player)) :- true(left(N)) & succ(Player,N)')
    lines = said(M.make('turn_denied', text, played(text)))
    assert 'goal(x,0) :- true(won(o))' in lines and 'legal(PLAYER1,noop) :- role(PLAYER1) & ~true(control(PLAYER1))' in lines


def test_the_positions_are_taken_from_the_whole_game():
    """Review 25: near its end nobody has the turn; the first 40 positions do not show it."""
    count = ''.join('succ(%d,%d)\n' % (k, k + 1) for k in range(60))
    text = TURN.replace('succ(0,1)\nsucc(1,2)\nsucc(2,3)\n', count).replace('left(3)', 'left(60)').replace(
        'next(control(x)) :- true(control(o))', 'next(control(x)) :- true(control(o)) & ~true(left(5))').replace(
        'next(control(o)) :- true(control(x))', 'next(control(o)) :- true(control(x)) & ~true(left(5))').replace(
        'goal(P,100) :- true(control(P))\n', 'legal(P,wait) :- role(P)\n').replace('goal(P,0) :- role(P) & ~true(control(P))', 'goal(P,50) :- role(P)')
    whole = list(wellformed.walk(text, games=1, seed=0)[0])
    assert not isinstance(M.make('turn_denied', text, whole[:40]), str)
    assert M.make('turn_denied', text, M.spread(whole, 40)).startswith('another game')
    assert M.spread([1, 2], 40) == [1, 2] and M.spread(list(range(100)), 3) == [0, 49, 99]


def test_whose_turn_it_is_is_compared_in_every_position(monkeypatch):
    """Review 26: one position out of 61 in which nobody has the turn; a sample of 40 can miss it."""
    seen = []
    monkeypatch.setattr(M, 'make', lambda name, text, states: seen.append((name, len(states))) or 'nothing to change')
    M.meaning_rows('breakthrough', [], names=['turn_denied', 'turn_table', 'fold_table'], states=5)
    assert seen[0][1] == seen[1][1] > 5 and seen[2] == ('fold_table', 5)


def test_the_command_goes_on_where_it_stopped_and_names_what_failed(tmp_path, monkeypatch, capsys):
    import json
    out, asked = str(tmp_path / 'rows.json'), []

    def rows(game, methods, seeds=(0,), **_kw):
        asked.append(game)
        if game == 'corridor' and asked.count(game) == 1:
            raise ValueError('no walk')
        return [{'game': game, 'method': m, 'seed': s} for m in methods for s in seeds]
    monkeypatch.setattr(M, 'meaning_rows', rows)
    command = ['--games', 'nim,corridor', '--methods', 'lgref_v23', '--out', out]
    assert M.main(command) == 1
    with open(out) as handle:
        first = json.load(handle)
    assert first['failed'] == {'corridor': 'ValueError: no walk'} and [r['game'] for r in first['rows']] == ['nim']
    assert M.main(command) == 0 and asked == ['nim', 'corridor', 'corridor']
    with open(out) as handle:
        assert sorted(r['game'] for r in json.load(handle)['rows']) == ['corridor', 'nim']
    with pytest.raises(SystemExit):
        M.main(command[:3] + ['lgref_v22'] + command[4:])


def test_a_held_out_game_is_refused_before_the_final_run(monkeypatch):
    from lgref.bench import catalog
    from lgref.identify import heldout_guard
    monkeypatch.delenv(heldout_guard.ENV, raising=False)
    with pytest.raises(heldout_guard.HeldOutGame):
        M.meaning_rows(catalog.in_split('heldout')[0], ['lgref_v23'], names=['fold_table', 'value_facts', 'reverse_facts', 'split_keep'], walks=1, states=3)


def test_every_value_a_move_may_have_is_written_out():
    """Also one that no game played has: LAMP with a third square that can only be marked last."""
    text = LAMP.replace('sq(2)\n', 'sq(2)\nsq(3)\n').replace('init(cell(2,b))\n', 'init(cell(2,b))\ninit(cell(3,b))\n')
    made = M.make('each_value', text, played(text)[:1])
    assert [t for t in said(made) if t.startswith('hit(')] == ['hit(%d) :- does(P,mark(%d))' % (k, k) for k in (1, 2, 3)]
    forms = parse_infix('role(p)\nlegal(p,go(X)) :- role(p) & far(Y)\nnext(at(X)) :- does(p,go(X))\n')
    assert list(M.each_value(forms, {})) == []              # nothing says what X can be
