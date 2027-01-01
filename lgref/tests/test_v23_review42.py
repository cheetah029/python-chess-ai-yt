"""Round V85 and review 42 (2026-12-31): the steps of review 41 read the rules as they are understood, not as they are written."""
import functools
import json
import os

import pytest

from ggp.infix import forms_to_infix_lines, parse_infix
from lgref.bench import catalog, experiments, gdl_valid, meaning_rewrites, rewrites, wellformed
from lgref.identify.clauses import normalize


def _groups(forms):
    """The groups as sets of statement numbers."""
    nodes = normalize(forms)
    number = {n.node_id: n.index for n in nodes}
    return [{number[s] for s in g} for g in experiments.grouping_for('lgref_v23', nodes, 0).groups], nodes


def _original(game):
    with open(catalog.game_path(game)) as handle:
        return parse_infix(handle.read())


def _by_meaning(wording, game):
    with open(catalog.game_path(game)) as handle:
        text = handle.read()
    return meaning_rewrites.make(wording, text, meaning_rewrites.spread(list(wellformed.walk(text, games=3, seed=0)[0]), 40))


def _of(nodes, wanted):
    return {n.index for n in nodes if wanted(n.raw)}


@pytest.mark.parametrize('wording', ['next_helper', 'keyword_reads', 'guarded_successor', 'successor_relation'])
def test_a_clock_keeps_its_ending_however_it_goes_on(wording):
    """Monty Hall ends after four steps: one rule, also if the step goes on through a helper, `holds` or `after`."""
    forms, _prov = rewrites.rewrite(wording, _original('montyhall'))
    groups, nodes = _groups(forms)
    terminal = _of(nodes, lambda raw: raw[0] == '<=' and raw[1] == ('terminal',))
    goals = _of(nodes, lambda raw: raw[0] == '<=' and raw[1][0] == 'goal')
    clock = _of(nodes, lambda raw: raw[0] == '<=' and "('step', '4')" in str(raw[1]))
    assert terminal and goals and clock
    home = next(g for g in groups if terminal & g)
    assert clock <= home and not goals & home


@pytest.mark.parametrize('wording', ['guarded_successor', 'successor_relation'])
def test_a_rule_written_through_after_is_no_definition(wording):
    """Light Cycles: "who crashed has fallen" is a rule, and the endings stand as they do in the original."""
    forms, _prov = rewrites.rewrite(wording, _original('light_cycles_3p'))
    groups, nodes = _groups(forms)
    terminal = _of(nodes, lambda raw: raw[0] == '<=' and raw[1] == ('terminal',))
    assert not next(g for g in groups if terminal & g) & _of(nodes, lambda raw: raw[0] == '<=' and raw[1][0] == 'goal')


def test_what_stays_during_two_named_moves_is_not_taken_from_them():
    """Corridor with a table of the moves in which a player stays put: rule and table stay together."""
    forms, _prov = _by_meaning('fold_table', 'corridor')
    groups, nodes = _groups(forms)
    table = _of(nodes, lambda raw: len(raw) == 2 and raw[1] in ('hold', 'wait'))
    stays = _of(nodes, lambda raw: raw[0] == '<=' and raw[1][0] == 'next' and any(isinstance(t, tuple) and t[0] == 'does' and str(t[2]).startswith('?') for t in raw[2:]))
    assert len(table) == 2 and len(stays) == 1
    assert any(table | stays <= g for g in groups)


def test_a_name_for_others_is_no_rule_that_is_left():
    """Light Cycles with "is not alive" as a definition: the endings stand as they do without it."""
    reworded, _prov = _by_meaning('named_not', 'light_cycles_3p')

    def shape(forms):
        groups, nodes = _groups(forms)
        crowded = next(g for g in groups if _of(nodes, lambda raw: raw[0] == '<=' and raw[1] == ('crowded',)) & g)
        return sorted(str(nodes[i].raw) for i in crowded)
    assert shape(reworded) == shape(_original('light_cycles_3p'))


with open(os.path.join(os.path.dirname(__file__), 'games', 'review42.json')) as _handle:
    GAMES = json.load(_handle)          # the reviewer's own games: hand-written, and x<seed> from the reviewer's generator


@functools.lru_cache(maxsize=None)
def texts(game):
    forms = parse_infix(GAMES[game])
    assert not gdl_valid.faults(forms)
    found, nodes = _groups(forms)
    text = {n.index: forms_to_infix_lines([n.raw])[0].replace(' ', '') for n in nodes}
    assert set().union(*found) == set(text)
    return [frozenset(text[i] for i in g) for g in found]


def where(game, *starts):
    return [g for g in texts(game) if any(t.startswith(starts) for t in g)]


TURNS = sorted(g for g in GAMES if 'control(' in GAMES[g] and g != 'stun')


@pytest.mark.parametrize('game', TURNS)
def test_nothing_to_do_stands_with_the_turn_change(game):
    """Also after a phase that lasts until all are ready, with the one who threw most first, and beside "pass, if you cannot play"."""
    turn = where(game, 'next(control(')
    idle = [g for g in texts(game) if any(t.startswith('legal(') and ',noop)' in t and not t.startswith('legal(random') for t in g)]
    assert len(turn) == 1 and turn == idle


@pytest.mark.parametrize('game', sorted(set(GAMES) - {'wolf'}))
def test_no_statement_is_left_alone(game):
    assert min(map(len, texts(game))) > 1


@pytest.mark.parametrize('game', sorted(GAMES))
def test_the_endings_are_one_group(game):
    """Also with a clock that stood with them all (review 43)."""
    ticks = ('next(round(', 'next(time(')
    ends = where(game, 'terminal', 'goal(')
    clock = [g for g in ends if any(t.startswith(ticks) for t in g)]
    assert len(ends) == 1 or len(ends) == 2 and len(clock) == 1 and [t for t in clock[0] if t.startswith(('terminal', 'goal('))] in (
        ['terminal:-true(round(6))'], ['terminal:-true(time(8))'])         # "the board is full" left the clock


def test_a_table_no_ending_asks_is_not_with_the_endings():
    ends, = where('heap', 'terminal')
    assert not any(t.startswith('minus(') for t in ends)


@pytest.mark.parametrize('game', ['x15', 'x24'])
def test_a_move_whose_length_the_die_gives_stands_with_that_move(game):
    effect = [g for g in texts(game) if any(t.startswith('next(spot(') and 'throw(' in t for t in g)]
    assert effect == where(game, 'legal(P,run)') and not any(t.startswith('legal(random') for t in effect[0])


def test_the_opening_lasts_until_all_have_chosen():
    home, = where('x95', 'next(opening)')
    assert any(t.startswith('openyet') for t in home) and any(t.startswith('has(') for t in home) and not any(t.startswith(('goal(', 'terminal')) for t in home)


def test_being_stunned_is_no_turn():
    assert where('stun', 'next(stunned(') == where('stun', 'legal(P,zap)')
