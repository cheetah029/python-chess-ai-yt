"""No player version can ever see hidden information (#447).

The user's rule: in a GDL-II or GDL-III game, no player version may be
able to see what is hidden from its role. Otherwise every measurement on
a hidden-information row is broken. This file makes that a checked
property, in five independent layers. A leak has to get past all of
them.

1. DETECTION. Both detectors, the interpreter's (`ggp.dialect`) and the
   worker's text check (which runs old commits' interpreters), agree on
   every test game. The case study is GDL-I.

2. CONSTRUCTION. A hidden-information `GdlGame` has to say whose game it
   is: the HOST's (the referee, which holds the truth) or a player's
   PRIVATE simulation of a state it sampled from its belief. Anything
   else is refused. The host's game cannot be copied, deep-copied or
   pickled, so a search handed it fails before its first node. The flag
   cannot be cleared.

3. THE RUNNERS. The perfect-information version runner (`versions.py`)
   and its worker (`version_worker.py`, which hands a player the whole
   game and every move) refuse every hidden-information game, for every
   version, before any worker starts. Every searching version's builder
   fails on a host game.

4. BEHAVIOUR. Every version registered to play hidden rows
   (`hidden.PLAYERS`) plays every two-player hidden test game with the
   host's state SEALED (reading it raises), is handed only plain data,
   and gives the same move to two different truths that look the same.

5. AUDITS. `host=True` / `private=True` appear only in the allowlisted
   files, nothing writes the host flag, and in
   `docs/experiments/version-win-rates.md` every measured cell on a
   hidden-information row is in a column whose version plays from its
   view.
"""

import copy
import os
import pickle
import re
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'src'))

from ggp.game import GGPGame  # noqa: E402

from lgref.experiments import hidden, version_worker, versions  # noqa: E402
from lgref.experiments.gdl import (  # noqa: E402
    HIDDEN_ACCESS_ALLOWED, GdlGame, HiddenInformationError, View,
    is_hidden_information, load)

GAMES = os.path.join(REPO, 'lgref', 'identify', 'testgames')
CASE_STUDY = os.path.join(REPO, 'docs', 'gdl', 'integrated.gdl')


def _all_games():
    return sorted(os.path.join(GAMES, name) for name in os.listdir(GAMES)
                  if name.endswith('.gdl'))


def _hidden_games():
    return [path for path in _all_games()
            if is_hidden_information(GGPGame.from_file(path))]


#: The two-player hidden test games the version tables measure, with the
#: game cap used for the behaviour checks (short: they test what a
#: player reads, not how well it plays).
TWO_PLAYER = ('kriegtictactoe.gdl', 'kriegmnk_5_5_4.gdl', 'kuhnpoker.gdl',
              'leducholdem.gdl')
KRIEG = os.path.join(GAMES, 'kriegtictactoe.gdl')
NIM = os.path.join(GAMES, 'nim.gdl')


# ---- 1. detection -------------------------------------------------------

def test_the_hidden_test_games_are_the_ones_we_think():
    names = set(os.path.basename(path) for path in _hidden_games())
    assert set(TWO_PLAYER) <= names
    assert 'montyhall.gdl' in names
    assert 'nim.gdl' not in names and 'tictactoe.gdl' not in names


@pytest.mark.parametrize('path', _all_games() + [CASE_STUDY],
                         ids=os.path.basename)
def test_the_worker_text_check_agrees_with_the_interpreter(path):
    with open(path) as handle:
        text = handle.read()
    assert (version_worker.hidden_information_text(text)
            == is_hidden_information(GGPGame.from_file(path)))


def test_the_case_study_is_perfect_information():
    assert not is_hidden_information(GGPGame.from_file(CASE_STUDY))


def test_the_text_check_reads_rules_not_comments():
    check = version_worker.hidden_information_text
    assert check('sees(xplayer, ok) :- true(cell(1, 1, x))')
    assert check('(<= (sees ?r ok) (true (control ?r)))')
    assert check('role(random)')
    assert check('(role random)')
    assert check('legal(R, ask) :- knows(R, p)')
    assert not check('% nobody sees(anything) here\nrole(white)')
    assert not check('; (role random) is commented out\n(role white)')


# ---- 2. construction ----------------------------------------------------

@pytest.mark.parametrize('path', _hidden_games(), ids=os.path.basename)
def test_a_hidden_game_cannot_be_built_without_saying_whose(path):
    with pytest.raises(HiddenInformationError):
        load(path)
    with pytest.raises(HiddenInformationError):
        GdlGame(GGPGame.from_file(path))
    with pytest.raises(HiddenInformationError):
        GdlGame(GGPGame.from_file(path), host=True, private=True)
    assert load(path, host=True).host
    assert not GdlGame(GGPGame.from_file(path), private=True).host


@pytest.mark.parametrize('path', _hidden_games(), ids=os.path.basename)
def test_the_host_game_can_never_be_cloned_for_a_search(path):
    game = load(path, host=True, seed=3)
    for _ in range(2):
        if game.is_game_over():
            break
        mover = game.current_player
        game.execute_turn(game.nature_turn() if mover == game.nature
                          else game.get_all_legal_turns()[0])
        with pytest.raises(HiddenInformationError):
            game.copy()
        with pytest.raises(HiddenInformationError):
            copy.deepcopy(game)
        with pytest.raises(HiddenInformationError):
            pickle.dumps(game)


def test_the_host_flag_cannot_be_cleared():
    game = load(KRIEG, host=True)
    with pytest.raises(AttributeError):
        game.host = False
    assert game.host


def test_a_private_simulation_copies_and_is_never_a_host():
    game = GdlGame(GGPGame.from_file(KRIEG), private=True)
    clone = game.copy()
    assert not clone.host and not copy.deepcopy(game).host


def test_a_perfect_information_game_is_unchanged():
    game = load(NIM)
    assert not game.host
    clone = game.copy()
    assert clone.state == game.state
    copy.deepcopy(game)
    pickle.dumps(game)
    # The flags mean nothing for GDL-I and are ignored.
    assert not load(NIM, host=True).host


# ---- 3. the runners -----------------------------------------------------

@pytest.mark.parametrize('path', _hidden_games(), ids=os.path.basename)
@pytest.mark.parametrize('version', sorted(version_worker.BUILDERS))
def test_no_version_runner_adapter_ever_loads_a_hidden_game(path, version):
    """The worker hands a player the whole game (`adapter.native()`) and
    replays every move, the other side's included. Every version's
    worker refuses a hidden game before its player is built."""
    built = []
    original = version_worker.BUILDERS[version]
    try:
        version_worker.BUILDERS[version] = (
            lambda *a, **k: built.append(a) or original(*a, **k))
        with pytest.raises(version_worker.HiddenInformationError):
            adapter = version_worker.GAMES['gdl']({'path': path})
            version_worker.BUILDERS[version](adapter, {}, 0)
    finally:
        version_worker.BUILDERS[version] = original
    assert not built


@pytest.mark.parametrize('path', _hidden_games(), ids=os.path.basename)
def test_the_m_n_k_through_gdl_adapter_refuses_too(path):
    with pytest.raises(version_worker.HiddenInformationError):
        version_worker.GAMES['mnk-gdl']({'gdl': path, 'n': 3})


@pytest.mark.parametrize('game', ['krieg', 'kuhn', 'leduc', 'montyhall',
                                  'gdl:' + KRIEG, 'kriegmnk:5,5,4', ''])
def test_the_version_runner_refuses_before_any_worker_starts(
        game, monkeypatch, tmp_path):
    started = []
    monkeypatch.setattr(versions, 'Worker',
                        lambda *a: started.append(a))
    with pytest.raises(version_worker.HiddenInformationError):
        versions.play(game, 'v1@x', 'v2@y', 2, 0,
                      str(tmp_path / 'log.jsonl'))
    assert not started


def test_the_version_runner_refuses_a_hidden_file_behind_a_known_name(
        monkeypatch):
    """If the nim row's file ever became a hidden-information game, the
    runner would still refuse it: the check reads the file, not only
    the name."""
    real = versions.player_args

    def swapped(version, game):
        args = real(version, game)
        if 'path' in args:
            args['path'] = KRIEG
        return args
    monkeypatch.setattr(versions, 'player_args', swapped)
    with pytest.raises(version_worker.HiddenInformationError):
        versions.refuse_hidden_information('nim')


@pytest.mark.parametrize('game', ['royal', 'nim', 'corridor', 'mnk:3,3,3',
                                  'mnk:13,13,5'])
def test_the_version_runner_still_plays_its_perfect_information_games(
        game):
    versions.refuse_hidden_information(game)


@pytest.mark.parametrize('build', ['v1', 'v2'])
def test_a_searching_version_handed_a_host_game_fails(build):
    """Belt and braces: even if a host game reached a searching player
    directly, its first clone raises."""
    game = load(KRIEG, host=True)

    class Adapter(object):
        def native(self):
            return game

        def legal(self):
            return game.get_all_legal_turns()

    choose = version_worker.BUILDERS[build](Adapter(), {'sims': 4}, 0)
    with pytest.raises(HiddenInformationError):
        choose(Adapter())


# ---- 4. behaviour ---------------------------------------------------------

def _plain(value):
    """True if `value` is built only of strings, ints, tuples and
    frozensets: nothing with a reference back into a game."""
    if isinstance(value, (str, int)):
        return True
    if isinstance(value, (tuple, frozenset)):
        return all(_plain(item) for item in value)
    return False


class _Sealed(object):
    up = False


def _seal(game):
    """Make reading the host's state raise while `_Sealed.up`."""
    ggp = game.ggp
    held = ggp.__dict__.pop('state')

    class Sealed(type(ggp)):
        @property
        def state(self):
            if _Sealed.up:
                raise AssertionError('the hidden state was read')
            return self.__dict__['_held']

        @state.setter
        def state(self, value):
            self.__dict__['_held'] = value

    ggp.__class__ = Sealed
    ggp.state = held
    return game


class _Watched(object):
    def __init__(self, player):
        self.player = player
        self.calls = 0

    def choose(self, view):
        assert type(view) is View
        assert _plain(tuple(view)), 'the view holds a live object'
        _Sealed.up = True
        try:
            move = self.player.choose(view)
        finally:
            _Sealed.up = False
        assert move in view.legal
        self.calls += 1
        return move


def test_only_view_players_are_registered_for_hidden_rows():
    assert sorted(hidden.PLAYERS) == ['v0', 'v6']


@pytest.mark.parametrize('name', TWO_PLAYER)
@pytest.mark.parametrize('version', sorted(hidden.PLAYERS))
def test_every_hidden_row_version_plays_with_the_truth_sealed(name,
                                                              version):
    path = os.path.join(GAMES, name)
    with open(path) as handle:
        rules = handle.read()
    game = _seal(load(path, host=True, seed=5, max_turns=12))
    seats = [role for role in game.roles if role != game.nature]
    watched = _Watched(hidden.PLAYERS[version](rules, seats[0], 1))
    players = {seats[0]: watched,
               seats[1]: hidden.PLAYERS['v0'](rules, seats[1], 2)}
    try:
        hidden.play(game, players)
    finally:
        _Sealed.up = False
    assert watched.calls
    held = [value for value in vars(watched.player).values()
            if isinstance(value, GdlGame) and value.host]
    assert not held, 'a player kept a reference to the host game'


@pytest.mark.parametrize('version', sorted(hidden.PLAYERS))
def test_two_truths_that_look_the_same_get_the_same_move(version):
    """O's mark is on a different cell in the two games and x's view is
    the same; a version that read the truth could tell them apart."""
    with open(KRIEG) as handle:
        rules = handle.read()
    seen = []
    for o_cell in (('3', '3'), ('1', '3')):
        game = load(KRIEG, host=True)
        game.execute_turn(('xplayer', ('mark', '2', '2')))
        game.execute_turn(('oplayer', ('mark',) + o_cell))
        game.execute_turn(('xplayer', ('mark', '1', '1')))
        game.execute_turn(('oplayer', ('mark', '3', '1')))
        assert game.state != (seen[0][2] if seen else None)
        player = hidden.PLAYERS[version](rules, 'xplayer', 9)
        view = game.view('xplayer')
        seen.append((view, player.choose(view), frozenset(game.state)))
    assert seen[0][0] == seen[1][0]
    assert seen[0][2] != seen[1][2]
    assert seen[0][1] == seen[1][1]


def test_the_seal_is_not_vacuous_a_peeking_player_is_caught():
    game = _seal(load(KRIEG, host=True))

    class Peeker(object):
        def choose(self, view):
            return sorted(game.ggp.state, key=repr) and view.legal[0]

    try:
        with pytest.raises(AssertionError, match='hidden state was read'):
            hidden.play(game, {'xplayer': _Watched(Peeker()),
                               'oplayer': hidden.UniformPlayer('oplayer')})
    finally:
        _Sealed.up = False


# ---- 5. audits ------------------------------------------------------------

def _sources():
    for top in ('lgref', 'src', 'tools'):
        for folder, dirs, files in os.walk(os.path.join(REPO, top)):
            dirs[:] = [d for d in dirs if not d.startswith('.')
                       and d not in ('tests', '__pycache__', 'build')]
            for name in files:
                if name.endswith('.py'):
                    path = os.path.join(folder, name)
                    yield os.path.relpath(path, REPO).replace(os.sep, '/')


FLAG = re.compile(r'\b(host|private)\s*=\s*(?!False\b)[\w\'"]')
WRITE = re.compile(r'\._host\s*=(?!=)')


def test_only_the_allowlisted_files_declare_whose_hidden_game_it_is():
    offenders = []
    for rel in _sources():
        with open(os.path.join(REPO, rel)) as handle:
            text = handle.read()
        if rel in HIDDEN_ACCESS_ALLOWED:
            continue
        for number, line in enumerate(text.splitlines(), 1):
            code = line.split('#', 1)[0]
            if FLAG.search(code) and ('load(' in code or 'GdlGame(' in code
                                      or 'host=' in code
                                      or 'private=' in code):
                offenders.append('{0}:{1}: {2}'.format(rel, number,
                                                       line.strip()))
    assert not offenders, (
        'only a referee or a belief may build a hidden-information game '
        '(gdl.HIDDEN_ACCESS_ALLOWED):\n' + '\n'.join(offenders))


def test_the_audit_is_not_vacuous():
    assert FLAG.search('game = load(path, host=True)')
    assert FLAG.search("GdlGame(ggp, private=flag)")
    assert not FLAG.search('def load(path, host=False):')
    assert WRITE.search('game._host = False')
    assert not WRITE.search('if game._host == True:')


def test_nothing_but_the_game_itself_writes_the_host_flag():
    offenders = []
    for rel in _sources():
        if rel == 'lgref/experiments/gdl.py':
            continue
        with open(os.path.join(REPO, rel)) as handle:
            for number, line in enumerate(handle, 1):
                if WRITE.search(line.split('#', 1)[0]):
                    offenders.append('{0}:{1}'.format(rel, number))
    assert not offenders


def test_every_allowlisted_file_exists_and_uses_its_permission():
    for rel in HIDDEN_ACCESS_ALLOWED:
        with open(os.path.join(REPO, rel)) as handle:
            text = handle.read()
        assert re.search(r'\b(host|private)\s*=\s*(True|host)\b', text), rel


#: Rows of the version tables that are hidden-information games, and the
#: columns allowed a measured cell on them: the versions that play from
#: their view (`hidden.PLAYERS`).
HIDDEN_ROW = re.compile(r'GDL-II|Krieg|Kuhn|Leduc|Monty')
MEASURED = re.compile(r'\d+(\.\d+)?%')


def test_the_tables_measure_hidden_rows_only_with_view_players():
    path = os.path.join(REPO, 'docs', 'experiments', 'version-win-rates.md')
    with open(path) as handle:
        lines = handle.read().splitlines()
    header = None
    checked = 0
    for line in lines:
        if not line.startswith('|'):
            header = None
            continue
        cells = [cell.strip() for cell in line.strip('|').split('|')]
        if cells and cells[0] == 'Game':
            header = cells
            continue
        if header is None or set(cells[0]) <= set('-: '):
            continue
        if not HIDDEN_ROW.search(cells[0]):
            continue
        for column, cell in zip(header[1:], cells[1:]):
            if MEASURED.search(cell):
                checked += 1
                assert column.lower() in hidden.PLAYERS, (
                    '{0}: {1} has a measured cell, but {1} does not play '
                    'from its view'.format(cells[0], column))
    assert checked >= 8
