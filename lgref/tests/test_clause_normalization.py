"""Clause normalisation, tested on hand-written GDL.

Phase 1 identifies rules from clause structure, so a mis-typed clause
distorts every cluster downstream — and silently, because a cluster is
plausible-looking whatever it contains. These tests use small hand-written
GDL where the correct typing is obvious by inspection.

Two typings matter most, both established by the GDL audit:

  - a DERIVED predicate and a FLUENT are different node types, with
    different dependency semantics. Conflating them was a real defect
    (#177 B4);
  - the `_except` family is a mechanically derived encoding workaround and
    must collapse onto its base, or rules that use it appear twice their
    true size.
"""

import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'src'))

from ggp.parser import parse
from lgref.identify import clauses as C


def _nodes(text):
    return C.normalize(parse(text))


def _one(text):
    got = _nodes(text)
    assert len(got) == 1, got
    return got[0]


# ---- head typing ---------------------------------------------------------

def test_derived_predicate_is_typed_derived():
    node = _one('(<= (pawnless) (not (any_pawn)))')
    assert node.head_predicate == 'pawnless'
    assert node.head_kind == 'derived'


def test_next_rule_is_typed_as_a_fluent_write():
    """`(next (X ...))` WRITES state. Its dependency on a clause that
    later READS X is temporal, not immediate — a different edge type."""
    node = _one('(<= (next (boulder_cooldown 0)) (true (boulder_at intersection)))')
    assert node.head_kind == 'fluent_write'
    assert node.head_predicate == 'boulder_cooldown'
    assert 'boulder_cooldown' in node.fluents_written
    assert 'boulder_at' in node.fluents_read


def test_init_is_typed_separately_from_next():
    """init seeds a fluent once; next carries it turn to turn. Both write,
    but only next participates in temporal cycles."""
    node = _one('(init (boulder_at intersection))')
    assert node.head_kind == 'fluent_init'
    assert 'boulder_at' in node.fluents_written


def test_legal_rule_records_its_action_type():
    node = _one('(<= (legal ?p (move knight ?a ?b ?c ?d)) (true (control ?p)))')
    assert node.head_kind == 'legal'
    assert node.action_type == 'move'
    assert 'control' in node.fluents_read


def test_jump_capture_is_recognised_as_its_own_action():
    node = _one('(<= (legal ?p (jump_capture ?a ?b ?c ?d ?e ?f)) (true (control ?p)))')
    assert node.action_type == 'jump_capture'


def test_facts_are_typed_as_facts():
    assert _one('(role white)').head_kind == 'role'
    assert _one('(<= (file_adj a b))').head_kind == 'derived'


# ---- fluent vs derived, the distinction that matters --------------------

def test_true_goal_is_a_fluent_read_not_a_body_predicate():
    """`(true (X))` reads state; a bare `(X)` calls a derived predicate.
    Recording both the same way would erase the temporal edge."""
    node = _one('(<= (foo) (true (bar)) (baz))')
    assert node.fluents_read == {'bar'}
    assert node.body_predicates == {'baz'}


def test_does_goal_is_recorded_as_an_action_read():
    node = _one('(<= (next (cell a 1 white king)) (does ?m (move king ?a ?b a 1)))')
    assert 'move' in node.actions_read


# ---- the _except family --------------------------------------------------

def test_mechanically_derived_variants_are_detected_structurally():
    """`occupied_except` is `occupied` with a square threaded through —
    an encoding workaround, not a separate game concept.

    Detected by STRUCTURE, never by a name (#320): the variant takes
    more arguments, and dropping them turns its statements into the
    base's. A game using a different convention is handled the same way;
    a game using none is unaffected.
    """
    forms = parse(
        '(<= (occupied ?f ?r) (true (cell ?f ?r ?c ?p)))'
        '(<= (occupied_except ?f ?r ?x ?y) (true (cell ?f ?r ?c ?p))'
        ' (distinct ?f ?x))')
    aliases = C.detect_predicate_aliases(forms)
    assert aliases == {'occupied_except': 'occupied'}


def test_unrelated_name_extensions_are_not_collapsed():
    """Name extension ALONE would fold `rank_adj` into `rank`, which are
    unrelated. Body agreement is required too."""
    forms = parse('(<= (rank ?r) (true (cell ?f ?r ?c ?p)))'
                  '(<= (rank_adj ?a ?b) (succ ?a ?b))')
    assert C.detect_predicate_aliases(forms) == {}


def test_a_variant_is_found_whatever_it_is_called():
    """The name plays no part: `q7` is `occupied` with a square threaded
    through, and is found as such (#320)."""
    forms = parse(
        '(<= (occupied ?f ?r) (true (cell ?f ?r ?c ?p)))'
        '(<= (q7 ?f ?r ?x ?y) (true (cell ?f ?r ?c ?p)) (distinct ?f ?x))'
        '(<= (q7 ?f ?r ?x ?y) (true (cell ?f ?r ?c ?p)) (distinct ?r ?y))')
    assert C.detect_predicate_aliases(forms) == {'q7': 'occupied'}


def test_a_variant_found_feeds_the_next_one():
    """`empty_except` calls `occupied_except`; it is a variant of `empty`
    only once `occupied_except` is known to be one of `occupied`."""
    forms = parse(
        '(<= (occupied ?f ?r) (true (cell ?f ?r ?c ?p)))'
        '(<= (empty ?f ?r) (not (occupied ?f ?r)))'
        '(<= (zz ?f ?r ?x ?y) (true (cell ?f ?r ?c ?p)) (distinct ?f ?x))'
        '(<= (ww ?f ?r ?x ?y) (not (zz ?f ?r ?x ?y)))')
    assert C.detect_predicate_aliases(forms) == {'zz': 'occupied',
                                                 'ww': 'empty'}


def test_a_condition_reaching_into_the_body_is_not_threading():
    """`enemy_at` takes one more argument than `occupied` and, with it
    dropped, has the same body -- but its extra condition constrains the
    piece FOUND there, not the square asked about. It is another concept,
    and Royal Chess and skirmish both define it beside `occupied`."""
    forms = parse(
        '(<= (occupied ?f ?r) (true (cell ?f ?r ?c ?p)))'
        '(<= (enemy_at ?m ?f ?r) (true (cell ?f ?r ?o ?p))'
        ' (opponent ?m ?o))')
    assert C.detect_predicate_aliases(forms) == {}


def test_a_variant_must_cover_every_case_of_its_base():
    """Matching one direction only would let a predicate covering ONE of
    the base's cases pass as the base."""
    forms = parse(
        '(<= (adj ?a ?b) (succ ?a ?b))'
        '(<= (adj ?a ?b) (succ ?b ?a))'
        '(<= (fwd ?a ?b ?x) (succ ?a ?b) (distinct ?a ?x))')
    assert C.detect_predicate_aliases(forms) == {}


def test_canonical_predicate_is_identity_without_an_alias_map():
    assert C.canonical_predicate('occupied_except') == 'occupied_except'
    assert C.canonical_predicate('occupied_except',
                                 {'occupied_except': 'occupied'}) == 'occupied'


# ---- negation and terminal dependency -----------------------------------

def test_negated_goals_are_recorded():
    """Negation matters for identification: a clause that BLOCKS on a
    fluent relates to it differently from one that requires it."""
    node = _one('(<= (foo) (not (true (invulnerable ?f ?r))) (bar))')
    assert 'invulnerable' in node.negated_goals
    assert 'invulnerable' in node.fluents_read


def test_terminal_predicates_are_discovered_not_hardcoded():
    """`terminal` and `goal` are universal GDL keywords; everything that
    feeds them is game-specific. `lost` must be found because
    `(<= (terminal) (lost ?p))` calls it — not because it was named."""
    forms = parse('(<= (terminal) (lost ?p))'
                  '(<= (lost ?p) (true (control ?p)) (no_moves ?p))')
    vocab = C.Vocabulary.derive(forms)
    assert 'lost' in vocab.terminal_predicates
    assert 'terminal' in vocab.terminal_predicates
    nodes = C.normalize(forms, vocab)
    assert any(n.terminal_dependency for n in nodes)


def test_terminal_discovery_is_bounded_to_direct_feeders():
    """The UNBOUNDED closure reaches everything in a connected ruleset —
    measured at 451 of 488 Royal Chess clauses, via
    terminal -> lost -> legal_after_tiny_filter -> legal -> ... A signal
    true of 92% of clauses distinguishes nothing."""
    forms = parse('(<= (terminal) (lost ?p))'
                  '(<= (lost ?p) (deep_helper ?p))'
                  '(<= (deep_helper ?p) (deeper ?p))')
    vocab = C.Vocabulary.derive(forms)
    assert 'lost' in vocab.terminal_predicates
    assert 'deeper' not in vocab.terminal_predicates


def test_unrelated_clause_is_not_flagged_terminal():
    node = _one('(<= (file_adj a b))')
    assert node.terminal_dependency is False


# ---- piece tagging -------------------------------------------------------

def test_action_subjects_are_derived_from_the_description():
    """A CONSTANT in an action's discriminator slot names its subject.
    Royal Chess puts piece names there; another game might put unit
    classes. Nothing is hardcoded."""
    forms = parse('(<= (legal ?p (move knight ?a ?b ?c ?d)) (true (control ?p)))'
                  '(<= (legal ?p (move rook ?a ?b ?c ?d)) (true (control ?p)))')
    vocab = C.Vocabulary.derive(forms)
    assert vocab.action_subjects == {'knight', 'rook'}
    assert vocab.action_names == {'move'}


def test_a_game_with_different_vocabulary_is_handled_identically():
    """The point of derivation: a game with no chess concepts at all.

    Each action offers TWO suits. With one statement per action, as this
    fixture had before #314, nothing in the description says which
    argument is the subject -- the answer came from assuming argument 1,
    which is the assumption #314 removes."""
    forms = parse('(<= (legal ?p (play spade ?n)) (true (control ?p)))'
                  '(<= (legal ?p (play club ?n)) (true (control ?p)))'
                  '(<= (legal ?p (discard heart ?n)) (true (control ?p)))'
                  '(<= (legal ?p (discard diamond ?n)) (true (control ?p)))')
    vocab = C.Vocabulary.derive(forms)
    assert vocab.action_names == {'play', 'discard'}
    assert vocab.action_subjects == {'spade', 'club', 'heart', 'diamond'}


def test_a_single_constant_is_a_tag_not_a_subject():
    """One constant offers no choice among subjects. Royal Chess's
    `transform(?, ?, base)` is the case: `base` is a form the queen
    returns to, not something the action is about (#314)."""
    forms = parse('(<= (legal ?p (play spade ?n)) (true (control ?p)))')
    assert C.Vocabulary.derive(forms).action_subjects == frozenset()


def test_subjects_are_tagged_onto_clauses_that_mention_them():
    # Two subjects: a lone constant is a tag, not a subject (#314).
    forms = parse('(<= (legal ?p (move knight ?a ?b ?c ?d)) (true (control ?p)))'
                  '(<= (legal ?p (move rook ?a ?b ?c ?d)) (true (control ?p)))'
                  '(<= (foo) (true (cell ?a ?b ?p knight)))')
    nodes = C.normalize(forms)
    foo = [n for n in nodes if n.head_predicate == 'foo']
    assert foo and foo[0].piece_types == {'knight'}


# ---- node identity -------------------------------------------------------

def test_node_ids_are_unique_across_clauses_of_one_predicate():
    """`legal` is defined by ~44 clauses that belong to DIFFERENT rules —
    one per piece. Ids must not collapse them."""
    nodes = _nodes('(<= (legal ?p (move knight ?a ?b ?c ?d)) (true (control ?p)))'
                   '(<= (legal ?p (move rook ?a ?b ?c ?d)) (true (control ?p)))')
    assert len({n.node_id for n in nodes}) == 2


# ---- the real ruleset ----------------------------------------------------

def test_the_integrated_ruleset_normalises():
    path = os.path.join(os.path.dirname(__file__), '..', '..',
                        'docs', 'gdl', 'integrated.gdl')
    nodes = C.load(path)
    assert len(nodes) > 400
    kinds = {n.head_kind for n in nodes}
    assert {'derived', 'fluent_write', 'legal', 'terminal', 'goal'} <= kinds
    assert not any((n.head_predicate or '').endswith('_except') for n in nodes)
    # Since #663 the moves are listed by `possible` and `legal` only forbids some, so a reader that knows only `legal` finds the
    # kind of move of two statements; V2.3 reads them as the permissions they are (piece 24).
    assert sum(1 for n in nodes if n.action_type) == 2
    from lgref.identify import v23_order
    with v23_order.scope():
        read, _handed = v23_order.permissions(v23_order.category_names([n.raw for n in nodes]))
        assert sum(1 for n in C.normalize(read) if n.head_kind == 'legal' and n.action_type) > 40
