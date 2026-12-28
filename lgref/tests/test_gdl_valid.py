"""The static conditions of the GDL specification (#663): hand-built cases, and every description of the project."""
import collections
import itertools
import random

import pytest

from ggp.infix import parse_infix
from lgref.bench import annotation, catalog, gdl_valid, knows_moves, probes, wellformed

GOOD = """
    role(red)
    init(at(1))
    next(at(Y)) :- does(red, go(Y))
    legal(red, go(Y)) :- true(at(X)) & near(X, Y) & ~wall(Y)
    near(1, 2)
    near(2, 1)
    wall(3)
    path(X, Y) :- near(X, Y)
    path(X, Z) :- near(X, Y) & path(Y, Z)
    terminal :- true(at(2)) & path(1, 2)
    goal(red, 100) :- terminal
"""


def _kinds(text):
    return collections.Counter(f.kind for f in gdl_valid.faults(parse_infix(text)))


def test_a_valid_description_has_no_fault():
    assert _kinds(GOOD) == {} and gdl_valid.require(parse_infix(GOOD))


@pytest.mark.parametrize('rule, kind', [
    ('royal(M, F) :- wall(F) & ~near(M, F)', 'unsafe'),               # the rule the user found: M only in the head and denied
    ('open(X) :- wall(Y)', 'unsafe'),
    ('open(X) :- wall(X) & ~near(X, Y)', 'unsafe'),                   # only denied
    ('open(X) :- wall(X) & distinct(X, Y)', 'unsafe'),                # only in distinct
    ('open(X) :- or(wall(X), near(1, Y)) & wall(Y)', 'unsafe'),        # one branch does not give X
    ('open(X)', 'unsafe'),
    ('open(X) :- wall(X) & near(X)', 'arity'),
    ('open(X) :- wall(X) & closed(X)', 'undefined'),
    ('open(X) :- wall(X) & ~closed(X)', 'undefined'),
    ('true(at(4)) :- wall(3)', 'keyword'),
    ('role(P) :- wall(P)', 'keyword'),
    ('init(at(X)) :- true(at(X))', 'keyword'),
    ('goal(red, 0) :- does(red, go(1))', 'keyword'),
    ('wall(X) :- near(X, Y) & ~wall(Y)', 'negation'),
    ('count(s(X)) :- count(X)\n count(0)\n open(Y) :- wall(Y) & count(Y)', 'recursion'),
    ('open(X) :- wall(X) & sees(red, X)', 'keyword'),
    ('init(at(X)) :- wall(X) & legal(red, go(X))', 'keyword'),
    ('open(X) :- wall(X) & ~or(near(X, 1), near(1, X))', 'keyword'),
    ('goal(red, 120) :- wall(1)', 'payoff'),
    ('legal(red) :- wall(1)', 'arity'),
    ('sure :- wall(X) & knows(red, sure)', 'knowledge'),               # knowing it because it is known
    ('sure :- wall(X) & knows(red, open(X))\n open(X) :- wall(X) & knows(red, sure)', 'knowledge'),
    ('legal(red, say) :- knows(red, moved)\n moved :- does(red, go(1))', 'keyword'),
    ('grow(X) :- wall(X)\n grow(X) :- wall(X) & grow(s(X))', 'recursion')])
def test_each_condition(rule, kind):
    assert set(_kinds(GOOD + rule)) == ({kind} if kind else set())


def test_knowledge_may_be_nested_and_gives_its_variables():
    assert _kinds(GOOD + 'open(X) :- wall(X) & true(at(X))\n sure :- knows(red, open(X))\n legal(red, say(X)) :- knows(red, open(X))\n'
                  'second :- knows(red, sure)\n common :- knows(sure)') == {}


@pytest.mark.parametrize('text, kinds', [                            # the review of 2026-12-28
    ('nat(s(X)) :- or(wall(X), nat(X))', {'recursion': 1}), ('nat(s(X)) :- nat(X) & or(wall(X), near(1, 2))', {'recursion': 1}),
    ('nat(X) :- or(wall(X), nat(X))', {}), ('r(X) :- or(wall(X), near(X, Y))', {}), ('r(X) :- or(wall(X), near(Y, Y))', {'unsafe': 1}),
    ('init(true(a))', {'keyword': 1}), ('next(does(red, a)) :- wall(1)', {'keyword': 1}), ('goal(red, f(x))', {'payoff': 1}),
    ('goal(red, ²)', {'payoff': 1}), ('r(1) :- knows(red, distinct(a, c))', {'keyword': 1}), ('r(1) :- knows(red, true(at(1)))', {'keyword': 1})])
def test_choices_of_branches_and_keywords_in_wrong_places(text, kinds):
    found = _kinds(GOOD + text)
    assert found == kinds


def test_an_or_that_gives_the_variable_in_every_branch_is_safe():
    assert _kinds(GOOD + 'open(X) :- or(wall(X), near(X, 1))') == {}


def test_require_names_every_fault():
    with pytest.raises(gdl_valid.InvalidGDL, match=r'(?s)unsafe, statement 11: .*\?.*undefined'):
        gdl_valid.require(parse_infix(GOOD + 'open(X) :- wall(Y) & closed(Y)'))


@pytest.mark.parametrize('game', [g for split in ('dev', 'test', 'heldout') for g in catalog.in_split(split)])
def test_every_experiment_game(game):
    with open(catalog.game_path(game)) as handle:
        gdl_valid.require(parse_infix(handle.read()), game)


def test_royal_chess():
    with open('docs/gdl/integrated.gdl') as handle:
        gdl_valid.require(parse_infix(handle.read()), 'Royal Chess')


@pytest.mark.parametrize('game', sorted(set(probes.games_with_variants()) | set(probes.games_with_full_variants())))
def test_every_reference_removal(game):
    """A removal may leave a relation empty; it may break no other condition."""
    with open(catalog.game_path(game)) as handle:
        text = handle.read()
    changes = [change for load, games in ((probes.load_variants, probes.games_with_variants()),
                                          (probes.load_full_variants, probes.games_with_full_variants()))
               if game in games for change in load(game)[1]]
    assert changes
    for change in changes:
        found = gdl_valid.faults(parse_infix(probes.variant_text(text, change)))
        assert [f for f in found if f.kind != 'undefined'] == [], (game, change.id)


# ---- the nine games repaired in #663 ------------------------------------------------------------

REPAIRED = tuple(g for g in catalog.FROZEN_COPIES['before663'] if g not in ('pig_dice', 'race_dice'))  # valid before; tests below
HELPERS = {'drop_shogi_mini': {'haschief'}, 'dobutsu_shogi': {'haslion'}, 'liarsdice_mini': {'bidmade', 'doubted'},
           'property_mini': {'selling', 'redeeming', 'bothstations', 'sees'}, 'monopoly': {'threw', 'sellinghotel', 'redeeming'}}


def _open(path):
    with open(path) as handle:
        return handle.read()


@pytest.mark.parametrize('game', REPAIRED)
def test_the_old_file_is_kept_and_only_the_repaired_statements_differ(game):
    old, new = (parse_infix(_open(p)) for p in (catalog.frozen_game_path(game, 'before663'), catalog.game_path(game)))
    assert {f.kind for f in gdl_valid.faults(old)} >= {'unsafe'}
    gone, came = [f for f in old if f not in new], [f for f in new if f not in old]
    helpers = {gdl_valid._name(gdl_valid._parts(f)[0]) for f in came} - {gdl_valid._name(gdl_valid._parts(f)[0]) for f in gone}
    assert helpers == HELPERS.get(game, set()) and len(came) == len(gone) + len(helpers)
    with catalog.as_of('before663'):
        assert annotation.check_sheet(annotation.reference(game)) == []
    assert annotation.check_sheet(annotation.reference(game)) == []


@pytest.mark.parametrize('game', REPAIRED)
def test_a_repaired_game_plays_as_before(game):
    """Every state of a few random games, to their end: moves, successors, messages, ending, payoffs."""
    new, old = (wellformed.open_game(_open(p)) for p in (catalog.game_path(game), catalog.frozen_game_path(game, 'before663')))
    assert list(new.roles) == list(old.roles) and wellformed.position(new) == wellformed.position(old)
    roles, pick = list(new.roles), random.Random(663)

    def seen(play, state):
        wellformed.at(play, state)
        end = play.is_terminal()
        return end, {r: frozenset(play.legal_moves(r)) for r in roles}, end and {
            r: frozenset(wellformed.goal_values(wellformed.at(play, state), r)) for r in roles}
    for _ in range(1 if game == 'monopoly' else 3):
        state = wellformed.position(new)
        while True:
            here = seen(new, state)
            assert here == seen(old, state), state
            if here[0]:
                break
            moves = {r: pick.choice(sorted(here[1][r], key=repr)) for r in roles}
            told = [[wellformed.at(play, state).percepts(r, moves) for r in roles] for play in (new, old)]
            if game == 'property_mini':                          # it sent no message until 2026-12-28
                every = {('did', r, m) for r, m in moves.items()}
                assert [set(x) for x in told[0]] == [set() if r == 'random' else every for r in roles]
                told = [[], []]
            assert told[0] == told[1]
            after = wellformed.successor(new, state, moves)
            assert after == wellformed.successor(old, state, moves)
            state = after


# ---- pig_dice: a hold is announced (#663, the user's decision of 2026-12-27) ----------------------

def _pig(stage=None):
    return _open(catalog.frozen_game_path('pig_dice', stage) if stage else catalog.game_path('pig_dice'))


def test_pig_dice_gained_one_message_and_nothing_else():
    old, new = parse_infix(_pig('before663')), parse_infix(_pig())
    assert [f for f in old if f not in new] == []
    assert [f for f in new if f not in old] == parse_infix('sees(P,held) :- opponent(P,Q) & does(Q,hold)')
    assert [f for f in new if f in old] == old
    sheet = annotation.reference('pig_dice')
    assert annotation.check_sheet(sheet) == []
    with catalog.as_of('before663'):
        assert annotation.check_sheet(annotation.reference('pig_dice')) == []


def test_race_dice_gained_one_message_and_nothing_else():
    old, new = (parse_infix(_open(p)) for p in (catalog.frozen_game_path('race_dice', 'before663'), catalog.game_path('race_dice')))
    line = parse_infix('sees(P,moved(Q,I,D)) :- player(P) & does(Q,move(I,D))')
    assert [f for f in new if f not in old] == line and [f for f in new if f not in line] == old
    assert annotation.check_sheet(annotation.reference('race_dice')) == []
    with catalog.as_of('before663'):
        assert annotation.check_sheet(annotation.reference('race_dice')) == []


def test_race_dice_plays_as_before():
    new, old = (wellformed.open_game(_open(p)) for p in (catalog.game_path('race_dice'), catalog.frozen_game_path('race_dice', 'before663')))
    pick, moved = random.Random(663), 0
    for _ in range(3):
        state = wellformed.position(new)
        while not wellformed.at(new, state).is_terminal():
            assert not wellformed.at(old, state).is_terminal()
            menus = [{r: sorted(wellformed.at(play, state).legal_moves(r), key=repr) for r in new.roles} for play in (new, old)]
            assert menus[0] == menus[1]
            moves = {r: pick.choice(menus[0][r]) for r in new.roles}
            told = [set(wellformed.at(play, state).percepts('red', moves)) for play in (new, old)]
            mover = [r for r in ('red', 'blue') if moves[r][0] == 'move']
            assert told[0] - told[1] == {('moved', r) + moves[r][1:] for r in mover} and told[1] <= told[0]
            assert told[0] == set(wellformed.at(new, state).percepts('blue', moves))
            moved += len(mover)
            after = wellformed.successor(new, state, moves)
            assert after == wellformed.successor(old, state, moves)
            state = after
        assert wellformed.at(old, state).is_terminal()
        assert all(wellformed.goal_values(wellformed.at(new, state), r) == wellformed.goal_values(wellformed.at(old, state), r) for r in new.roles)
    assert moved > 20


def test_every_player_of_property_mini_now_knows_their_moves():
    line = 'sees(P,did(Q,M)) :- player(P) & does(Q,M)\n'
    text = _open(catalog.game_path('property_mini'))
    assert {found[0] for found in knows_moves.check(text.replace(line, ''), games=2)} == {'red', 'blue'}
    assert knows_moves.check(text, games=3) == []


def test_which_games_send_messages_is_read_from_the_statements():
    assert not knows_moves.hidden(GOOD) and not knows_moves.hidden(GOOD + 'oversees(red, 1)')
    assert knows_moves.hidden(GOOD + 'sees (red, X) :- wall(X)') and knows_moves.hidden(GOOD + 'role(random)')


def test_a_player_of_race_dice_now_knows_what_was_hit():
    assert knows_moves.check(_open(catalog.frozen_game_path('race_dice', 'before663')), games=2)
    assert knows_moves.check(_open(catalog.game_path('race_dice')), games=2) == []


def test_pig_dice_plays_as_before_in_every_position():
    new, old = wellformed.open_game(_pig()), wellformed.open_game(_pig('before663'))
    states, mode = wellformed.walk(_pig(), exhaustive=True, limit=20000)
    assert mode == 'exhaustive' and len(states) == 910
    held = 0
    for state in states:
        ends = [wellformed.at(play, state).is_terminal() for play in (new, old)]
        assert ends[0] == ends[1]
        for role in new.roles:
            assert wellformed.goal_values(wellformed.at(new, state), role) == wellformed.goal_values(wellformed.at(old, state), role)
        if ends[0]:
            continue
        menus = [{r: sorted(wellformed.at(play, state).legal_moves(r), key=repr) for r in new.roles} for play in (new, old)]
        assert menus[0] == menus[1]
        for joint in itertools.product(*(menus[0][r] for r in new.roles)):
            moves = dict(zip(new.roles, joint))
            assert wellformed.successor(new, state, moves) == wellformed.successor(old, state, moves)
            for role, other in (('red', 'blue'), ('blue', 'red')):
                told = [set(wellformed.at(play, state).percepts(role, moves)) for play in (new, old)]
                assert told[0] - told[1] == ({'held'} if moves[other] == 'hold' else set()) and told[1] <= told[0]
                held += moves[other] == 'hold'
    assert held


def test_a_player_of_pig_dice_now_knows_whose_turn_it_is():
    assert {found[0] for found in knows_moves.check(_pig('before663'), games=10)} == {'red', 'blue'}
    assert knows_moves.check(_pig(), games=20) == []


@pytest.mark.parametrize('game', ['montyhall', 'kuhnpoker', 'liarsdice_mini', 'mastermind_mini'])
def test_players_of_other_games_with_messages_know_their_moves(game):
    assert knows_moves.check(_open(catalog.game_path(game)), games=3) == []


# ---- refused when written or loaded, not only found later -----------------------------------------------------

def test_a_game_file_with_a_fault_is_not_loaded(monkeypatch, tmp_path):
    from lgref.bench import experiments
    with open(catalog.game_path('nim')) as handle:
        text = handle.read()
    path = tmp_path / 'nim.gdl'
    path.write_text(text + '\nodd(X) :- ~positive(X)\n')
    assert experiments._nodes('nim')
    monkeypatch.setattr(catalog, 'game_path', lambda name: str(path))
    with pytest.raises(gdl_valid.InvalidGDL, match='nim is not valid GDL'):
        experiments._nodes('nim')


def test_old_files_are_still_read_as_they_were():
    from lgref.bench import experiments
    with catalog.as_of('before663'):
        assert len(experiments._nodes('othello4')) == 75


def test_a_rewording_may_not_break_a_valid_description(monkeypatch):
    from lgref.bench import rewrites
    forms = parse_infix(GOOD)
    bad = parse_infix(GOOD + 'odd(X) :- ~wall(X)')
    monkeypatch.setitem(rewrites.FUNCTIONS, 'reorder', lambda forms, seed=0: (bad, {i: {0} for i in range(len(bad))}))
    with pytest.raises(gdl_valid.InvalidGDL, match='after reorder'):
        rewrites.rewrite('reorder', forms)


def test_the_build_of_royal_chess_refuses_a_fault(monkeypatch, tmp_path):
    import importlib.util
    spec = importlib.util.spec_from_file_location('build_integrated', 'docs/gdl/build_integrated.py')
    build = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(build)
    prefix, out = tmp_path / 'p.gdl', tmp_path / 'o.gdl'
    prefix.write_text('(role red)\n(wall 1)\n(<= (royal ?m ?f) (wall ?f) (not (near ?m ?f)))\n(near 1 1)\n')
    monkeypatch.setattr(build, 'PREFIX_PATH', str(prefix))
    monkeypatch.setattr(build, 'INFIX_PATH', str(out))
    with pytest.raises(gdl_valid.InvalidGDL):
        build.main()
    assert not out.exists()
