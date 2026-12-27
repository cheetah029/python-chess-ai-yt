"""Quick sanity checks for steps 8-11 via the INTEGRATED GDL.

These are smoke-tests, not exhaustive validation. Each step adds
cross-turn state machinery (spatial_move_last_turn for jump-capture
and bishop reactive; state_repetition_count for repetition;
distance_count for tiny endgame). Comprehensive validation
requires constructing specific positions and verifying derived
rule behavior — deferred to a dedicated cross-validation harness
that compares GGP's legal_moves to engine.get_all_legal_turns().

What these tests verify NOW:
- integrated.gdl (official infix, issue #190) PARSES
- step-specific rules are PRESENT in the integrated file
- Legal-move enumeration runs to completion without crashing
- A few specific rule-presence assertions per step
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import pytest

from ggp.game import GGPGame


INTEGRATED = os.path.join(
    os.path.dirname(__file__), '..', 'docs', 'gdl', 'integrated.gdl')


def _gdl_text():
    with open(INTEGRATED) as f:
        return f.read()


# ---- Step 8 (knight jump-capture + invulnerability) ---------------------

def test_step8_jump_capture_rule_in_integrated():
    text = _gdl_text()
    assert 'jump_capture' in text, (
        'integrated.gdl must contain the jump_capture legal rule '
        '(step 8 mechanism)')


def test_step8_knight_jumped_square_helper_present():
    text = _gdl_text()
    assert 'knight_jumped_square' in text


def test_step8_invulnerable_concept_present():
    text = _gdl_text()
    assert 'invulnerable' in text or 'invuln' in text


def test_step8_legal_moves_does_not_crash():
    """End-to-end: enumerate legal moves on a state and don't crash
    on the jump_capture / invulnerable machinery."""
    g = GGPGame.from_file(INTEGRATED)
    moves = g.legal_moves('white')
    assert isinstance(moves, list)


# ---- Step 9 (bishop reactive capture) -----------------------------------

def test_step9_reactive_capture_rule_in_integrated():
    text = _gdl_text()
    assert 'reactive_capture' in text


def test_step9_reactive_armed_helper_present():
    text = _gdl_text()
    assert 'reactive_armed' in text


def test_step9_recorded_begin_time_arming_present():
    """2026-07-20 first-class-flags redesign (issue #154): the
    bishop's arming is RECORDED at move time via `next` rules
    (begin-time LoS to the move's origin — `next` bodies evaluate
    against the pre-move position), replacing the old
    spatial_move_origin fluent + post-move LoS derivation, which
    wrongly disarmed the bishop when the mover landed on its own
    trail. spatial_move_origin is gone entirely."""
    text = _gdl_text()
    assert 'spatial_move_origin' not in text
    # #450 (option A): transitions are stated as after(F, ROLE, MOVE).
    assert 'after(reactive_armed(' in text


# ---- Step 10 (repetition rule) ------------------------------------------

def _turns_are_listed_once_and_asked_once(text):
    """#663: the pieces' turns are in `possible`, 50 rules that ask nothing
    about the turn's result, and `legal` has two rules: the wait of the
    player who is not to move, and every possible turn that neither the
    Repetition Rule nor the Tiny Endgame Rule forbids."""
    lines = text.splitlines()
    legal = [x for x in lines if x.startswith('legal(')]
    assert legal == [
        'legal(PLAYER,noop) :- true(control(OTHER)) & opponent(OTHER,PLAYER)',
        'legal(TURN_ROLE,TURN_MOVE) :- possible(TURN_ROLE,TURN_MOVE) & '
        '~tiny_endgame_forbids(TURN_MOVE) & '
        '~repetition_forbids(TURN_ROLE,TURN_MOVE)']
    turns = [x for x in lines if x.startswith('possible(')]
    assert len(turns) == 50
    assert not any('_forbids(' in x for x in turns)


def test_step10_repetition_is_stated_in_the_gdl():
    """Option B (#450, user decision 2026-12-08): the official
    description states the Repetition Rule itself. The old inert sketch
    (#421 removed it) stays gone; the counts, the identity and the guard
    on every non-noop legal rule are present; the header says the file is
    the complete rules."""
    import re
    text = _gdl_text()
    for name in ('would_repeat_third_time', 'legal_after_repetition_filter',
                 'no_legal_after_repetition_filter',
                 'all_legal_repetition_blocked', 'next_state_hash'):
        assert not re.search(r'\b{}\('.format(name), text), name
    for name in ('state_repetition_count', 'state_id', 'repetition_forbids'):
        assert re.search(r'\b{}\('.format(name), text), name
    assert 'THE REPETITION RULE IS ENFORCED BY THE HOST' not in text
    assert 'COMPLETE RULES' in text
    _turns_are_listed_once_and_asked_once(text)


# ---- Step 11 (tiny endgame rule) ----------------------------------------

def test_step11_tiny_endgame_active_predicate():
    text = _gdl_text()
    assert 'tiny_endgame_active' in text


def test_step11_distance_count_tracking():
    text = _gdl_text()
    assert 'distance_count' in text


def test_step11_pawnless_check_present():
    text = _gdl_text()
    assert 'pawn_in(S) :-' in text and '~pawn_in(S)' in text


def test_step11_tiny_endgame_limit_filter_present():
    """The non-capture-distance-count > 3 filter is ON `legal` itself
    (issue #389), asked once of every possible turn (#663). A separate
    filtered relation would leave `legal` -- what a GGP player reads --
    unfiltered.
    """
    text = _gdl_text()
    assert 'tiny_endgame_forbids(MOVE) :-' in text
    assert 'legal_after_tiny_filter' not in text
    _turns_are_listed_once_and_asked_once(text)
