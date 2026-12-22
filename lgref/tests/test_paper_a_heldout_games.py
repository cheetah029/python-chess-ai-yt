"""Paper A's held-out games (six on 2026-12-08, six more on 2026-12-14,
#560, and seven of batch 3 on 2026-12-15, #584). The first six agree
with their plain-Python simulator, the comparison fails on mutants, and
NO grouping method can run on them until the declared final run (the
blindness guard, lgref.identify.heldout_guard).

Both implementations of each game were written by Claude, so agreement
rules out encoding slips, not a shared misreading of the rules.
"""

import glob
import json
import os

import pytest

from ggp.infix import parse_infix

from lgref.bench import catalog, rewrites, wellformed
from lgref.bench.simulators import SIMULATORS
from lgref.identify import heldout_guard as guard
from lgref.identify.clauses import load, normalize

#: The first batch (2026-12-08); their simulator checks are below.
BATCH1 = ('lightsout_3x3', 'goofspiel_3', 'pentago_lite',
          'battleship_mini', 'snakesladders_mini', 'domineering_4x4')
#: The second batch (2026-12-14, #560); their simulator checks are in
#: test_paper_a_heldout_batch2.py.
BATCH2 = ('mastermind_mini', 'pig_dice', 'liarsdice_mini', 'konane_mini',
          'atarigo_3x3', 'property_mini')
#: Batch 3 (2026-12-15, #584); their simulator checks are in
#: test_paper_a_heldout_batch3.py, Monopoly's in
#: test_paper_a_heldout_monopoly.py. The guard covers all three batches.
BATCH3 = ('go_5x5', 'gardner_minichess', 'stratego_mini',
          'colonel_blotto_mini', 'dominoes_double3', 'yahtzee',
          'sealed_bid_auction', 'monopoly')
HELDOUT = BATCH1 + BATCH2 + BATCH3

#: Games small enough to visit every reachable state, and how many.
#: (Lights Out and snakes lost their artificial limits on 2026-12-14,
#: #575; they were 769 and 337 states with them.)
REACHABLE = {'lightsout_3x3': 512, 'goofspiel_3': 53,
             'snakesladders_mini': 49, 'domineering_4x4': 2443}

REPO = os.path.join(os.path.dirname(__file__), '..', '..')


def _text(game):
    with open(catalog.game_path(game)) as handle:
        return handle.read()


def test_the_heldout_set_is_the_catalog_s():
    assert tuple(catalog.in_split('heldout')) == HELDOUT
    assert set(catalog.existing('heldout')) == set(HELDOUT)
    families = {g.family for g in catalog.GAMES if g.split != 'heldout'}
    assert not families & {catalog.game(g).family for g in HELDOUT}
    # the other sets are unchanged by the addition
    assert len(catalog.TEST_BEFORE_588) == 15
    assert 'heldout' in catalog.SPLITS


@pytest.mark.parametrize('game', BATCH1)
def test_infix_loads_and_starts_open(game):
    text = _text(game)
    assert '(<=' not in text and 'HELD-OUT' in text
    assert not wellformed.open_game(text).is_terminal()


@pytest.mark.parametrize('game', sorted(REACHABLE))
def test_agrees_with_simulator_on_every_reachable_state(game):
    text = _text(game)
    states, mode = wellformed.walk(text, exhaustive=True, limit=200000)
    assert mode == 'exhaustive' and len(states) == REACHABLE[game]
    assert wellformed.check(text, states, SIMULATORS[game]()) == []


@pytest.mark.parametrize('game', ['pentago_lite', 'battleship_mini'])
def test_agrees_with_simulator_on_random_games(game):
    text = _text(game)
    states, _mode = wellformed.walk(text, games=150, seed=3)
    assert len(states) > 150
    assert wellformed.check(text, states, SIMULATORS[game]()) == []


@pytest.mark.parametrize('game,old,new', [
    ('lightsout_3x3', 'beside(2,3)\n', ''),
    ('lightsout_3x3', 'goal(solver,100) :- ~anylit',
     'goal(solver,50) :- ~anylit'),
    ('goofspiel_3', 'prize(2,1)\n', 'prize(2,2)\n'),
    ('goofspiel_3', 'greater(3,2)\n', ''),
    # a wrong but still one-to-one turn of quadrant 2
    ('pentago_lite', 'turns(2,3,1,3,2)\nturns(2,3,2,4,2)\n',
     'turns(2,3,1,4,2)\nturns(2,3,2,3,2)\n'),
    ('pentago_lite', 'terminal :- true(phase(place)) & anyline\n', ''),
    ('battleship_mini', ' & ~true(shot(Q,X,Y))', ''),
    ('battleship_mini', 'fits(2,Y,h) :- cell(2,Y)\n', ''),
    ('snakesladders_mini', 'ladder(3,6)\n', 'ladder(3,7)\n'),
    ('snakesladders_mini', 'plus(7,2,9)\n', ''),
    ('domineering_4x4', 'covered(X2,Y) :- does(across,cover(X,Y)) & '
     'succ(X,X2)\n', ''),
    ('domineering_4x4', 'goal(P,0) :- stuck(P)\n', ''),
])
def test_simulator_comparison_fails_on_a_mutant(game, old, new):
    text = _text(game)
    assert text.count(old) == 1
    mutant = text.replace(old, new)
    states, _mode = wellformed.walk(mutant, games=60, seed=0)
    assert wellformed.check(mutant, states, SIMULATORS[game]())


# ---- hand-built positions whose answers follow from the rules -------------

def test_lights_out_press_toggles_the_cross():
    sim = SIMULATORS['lightsout_3x3']()
    after = sim.next(sim.initial(), {'solver': ('press', '2', '2')})
    lit = {(f[1], f[2]) for f in after if f[0] == 'lit'}
    # (2,2),(3,2),(2,3) were lit and go off; (1,2),(2,1) come on
    assert lit == {('1', '1'), ('1', '2'), ('2', '1')}


def test_goofspiel_equal_bids_score_nothing():
    sim = SIMULATORS['goofspiel_3']()
    after = sim.next(sim.initial(), {'east': ('bid', '2'),
                                     'west': ('bid', '2')})
    assert ('score', 'east', '0') in after and ('score', 'west', '0') in after


def test_pentago_turn_moves_the_stone_clockwise():
    sim = SIMULATORS['pentago_lite']()
    s = sim.next(sim.initial(), {'white': ('place', '1', '2'),
                                 'black': 'noop'})
    s = sim.next(s, {'white': ('turn', '1'), 'black': 'noop'})
    assert ('cell', '2', '2', 'w') in s and ('cell', '1', '2', 'e') in s


def test_snakes_ladder_and_overshoot():
    sim = SIMULATORS['snakesladders_mini']()
    s = sim.next(sim.initial(), {'amber': 'go', 'green': 'noop',
                                 'random': ('roll', '2')})
    assert ('at', 'amber', '6') in s                  # 1+2 = 3, ladder 6


def test_domineering_stuck_player_loses():
    sim = SIMULATORS['domineering_4x4']()
    full = frozenset({('free', '1', '1'), ('control', 'upright')})
    assert sim.terminal(full)
    assert sim.goals(full) == {'upright': {0}, 'across': {100}}


# ---- the blindness guard ----------------------------------------------------

def test_the_recorded_fingerprints_are_the_games():
    with open(guard.FINGERPRINTS) as handle:
        recorded = json.load(handle)
    want = {g: guard.fingerprint(load(catalog.game_path(g)))
            for g in HELDOUT}
    # the held-out games as they were before #575, kept as frozen
    # copies (catalog.FROZEN_COPIES), are refused too
    for stage, games in catalog.FROZEN_COPIES.items():
        for g in games:
            if g in HELDOUT:
                want['{}@{}'.format(g, stage)] = guard.fingerprint(load(
                    catalog.frozen_game_path(g, stage)))
    assert recorded == want


def _every_other_game():
    paths = [catalog.game_path(g) for g in catalog.existing()
             if g not in HELDOUT]
    paths += sorted(glob.glob(os.path.join(REPO, 'lgref', 'identify',
                                           'testgames', '*.gdl')))
    royal = os.path.join(REPO, 'docs', 'gdl', 'integrated.gdl')
    return paths + ([royal] if os.path.exists(royal) else [])


def test_no_other_game_shares_a_fingerprint():
    held = set(guard._heldout().values())
    for path in _every_other_game():
        assert guard.fingerprint(load(path)) not in held, path


@pytest.mark.parametrize('game', HELDOUT)
def test_every_grouping_entry_point_refuses(game, monkeypatch):
    from lgref.bench import methods
    from lgref.identify import v2
    from lgref.identify.graph import ClauseGraph
    monkeypatch.delenv(guard.ENV, raising=False)
    nodes = load(catalog.game_path(game))
    with pytest.raises(guard.HeldOutGame):
        ClauseGraph(nodes)
    with pytest.raises(guard.HeldOutGame):
        methods.run('lgref', nodes)
    with pytest.raises(guard.HeldOutGame):
        methods.run('singletons', nodes)
    with pytest.raises(guard.HeldOutGame):
        v2.identify(nodes)


@pytest.mark.parametrize('game', HELDOUT)
@pytest.mark.parametrize('rewrite', ['scramble', 'reorder', 'permute'])
def test_renamed_or_reordered_copies_are_refused(game, rewrite,
                                                 monkeypatch):
    from lgref.identify.graph import ClauseGraph
    monkeypatch.delenv(guard.ENV, raising=False)
    forms = parse_infix(_text(game))
    new_forms, _prov = rewrites.rewrite(rewrite, forms, seed=0)
    with pytest.raises(guard.HeldOutGame):
        ClauseGraph(normalize(new_forms))


def test_the_shape_ignores_names_and_orders():
    a = ('<=', ('win', '?p'), ('true', ('cell', '?p', '1')), ('mark', '?p'))
    b = ('<=', ('lose', '?q'), ('mark', '?q'), ('true', ('cell', '2', '?q')))
    c = ('<=', ('win', '?p'), ('not', ('mark', '?p')))
    assert guard.fingerprint_forms([a, c]) == guard.fingerprint_forms([b, c])
    assert guard.fingerprint_forms([a]) != guard.fingerprint_forms([c])


def test_other_games_are_untouched(monkeypatch):
    from lgref.identify.graph import ClauseGraph
    monkeypatch.delenv(guard.ENV, raising=False)
    ClauseGraph(load(catalog.game_path('chomp_3x3')))     # no error


def test_the_declared_final_run_is_permitted(tmp_path, monkeypatch):
    from lgref.identify.graph import ClauseGraph
    sha = 'a' * 40
    declaration = tmp_path / 'heldout-final-run.md'
    declaration.write_text('# final run\n\nFrozen commit: {}\n'.format(sha))
    monkeypatch.setattr(guard, 'DECLARATION', str(declaration))
    nodes = load(catalog.game_path('goofspiel_3'))
    monkeypatch.setenv(guard.ENV, 'b' * 40)          # the wrong commit
    with pytest.raises(guard.HeldOutGame):
        ClauseGraph(nodes)
    monkeypatch.setenv(guard.ENV, sha)
    ClauseGraph(nodes)                                 # permitted


def test_declaration_names_the_frozen_v23_commit():
    """heldout-final-run.md names a 40-character frozen commit that is an
    ancestor of HEAD and whose tree holds V2.3's freeze document and the
    stable name lgref_v23."""
    import re
    import subprocess
    with open(guard.DECLARATION) as handle:
        found = re.findall(r'^Frozen commit: ([0-9a-f]{40})\s*$', handle.read(), re.MULTILINE)
    assert len(found) == 1
    sha = found[0]
    repo = guard.REPO

    def git(*args):
        return subprocess.run(['git', '-C', repo] + list(args), capture_output=True, text=True)
    if git('rev-parse', '--is-inside-work-tree').returncode != 0:
        pytest.skip('not a git checkout')
    assert git('merge-base', '--is-ancestor', sha, 'HEAD').returncode == 0
    assert git('cat-file', '-e', sha + ':docs/paper-a/lgref-v23-freeze.md').returncode == 0
    methods = git('show', sha + ':lgref/bench/methods.py').stdout
    assert "'lgref_v23'" in methods


def test_declaration_alone_does_not_permit_the_run(monkeypatch):
    monkeypatch.delenv(guard.ENV, raising=False)
    assert not guard.final_run_permitted()


def test_default_listings_leave_the_heldout_games_out():
    listed = catalog.existing()
    assert not set(listed) & set(HELDOUT)
    assert set(catalog.existing('test')) <= set(listed)


@pytest.mark.parametrize('game', HELDOUT)
def test_plain_words_rules_and_blank_packet(game):
    from lgref.bench import annotation
    assert game in annotation.RULES
    path = os.path.join(annotation.PACKET_DIR, game, 'sheet.csv')
    sheet = annotation.read_sheet(path, game)
    assert [r['statement'] for r in sheet.rows] == [
        t for _i, t in annotation.statements(game)]
    assert all(not r['rules'] for r in sheet.rows)     # blank: still blind
