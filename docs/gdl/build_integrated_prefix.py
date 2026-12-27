"""Build integrated_prefix.gdl — the LEGACY prefix-KIF artifact.

Prefix KIF is an OUTDATED dialect, kept only because the step
fragments are still written in it and some older tooling reads it.
It is hard for a human to read and nobody should have to. The
OFFICIAL description is the infix file docs/gdl/integrated.gdl,
produced from this one by docs/gdl/build_integrated.py.

Concatenates the 11 step fragments and de-duplicates top-level
clauses. Each step file is independent (re-declares helpers from
prior steps for self-containedness); the integrated file collapses
duplicates so a reasoner loads ONE canonical version.

Usage — ALWAYS run both, in this order, so the two files stay
consistent:

    python3 docs/gdl/build_integrated_prefix.py > docs/gdl/integrated_prefix.gdl
    python3 docs/gdl/build_integrated.py
"""

import os
import sys

# Promote the test parser into the build path.
sys.path.insert(0, os.path.join(
    os.path.dirname(__file__), '..', '..', 'tests'))
from test_gdl_step1 import _tokenize, _parse_all, _strip_comments

STEP_FILES = [
    'step1_kings_queens.gdl',
    'step2_kings_queens_pawns.gdl',
    'step3_add_rook.gdl',
    'step4_add_knight.gdl',
    'step5_add_bishop.gdl',
    'step6_add_boulder.gdl',
    'step7_add_queen_actions.gdl',
    'step8_add_knight_jump_capture_invuln.gdl',
    'step9_add_bishop_reactive_capture.gdl',
    'step10_add_repetition_rule.gdl',
    'step11_add_tiny_endgame_rule.gdl',
]


def _normalise(form):
    """Convert a parsed form back to a normalised string for
    deduplication."""
    if isinstance(form, str):
        return form
    return '(' + ' '.join(_normalise(c) for c in form) + ')'


#: The two parameters every turn-dependent relation gains: the role in
#: control and the turn it makes.
TURN_ROLE, TURN_MOVE = '?turn_role', '?turn_move'

#: Fluents whose `next` rules stay `next` rules: the Repetition Rule's
#: counts. They read the identity of the current state, and an identity
#: is computed from `after`; turning them into `after` rules would make
#: `after` depend on itself through negation (not stratified).
KEEP_AS_NEXT = ('state_repetition_count',)


def _pred(term):
    if isinstance(term, tuple) and term:
        return term[0]
    return term


def _literals(body):
    """Every literal of a body, looking inside not / or / and."""
    for lit in body:
        if isinstance(lit, tuple) and lit and lit[0] in ('not', 'or', 'and'):
            for inner in _literals(lit[1:]):
                yield inner
        else:
            yield lit


def turn_dependent(forms):
    """The predicates whose truth depends on `does`, directly or through
    another such predicate. `next` is handled separately."""
    rules = [f for f in forms if isinstance(f, tuple) and f and f[0] == '<='
             and len(f) > 2]
    dependent = set()
    changed = True
    while changed:
        changed = False
        for rule in rules:
            head = _pred(rule[1])
            if head in dependent or head == 'next':
                continue
            if any(_pred(lit) == 'does' or _pred(lit) in dependent
                   for lit in _literals(rule[2:])):
                dependent.add(head)
                changed = True
    return dependent


def _substitute(term, binding):
    if isinstance(term, str):
        return binding.get(term, term)
    return tuple(_substitute(t, binding) for t in term)


def _unify_var(term, binding):
    return binding.get(term, term) if isinstance(term, str) else term


def _thread(lit, dependent, role, move):
    """Append (role, move) to every call of a turn-dependent predicate."""
    if isinstance(lit, tuple) and lit and lit[0] in ('not', 'or', 'and'):
        return (lit[0],) + tuple(_thread(x, dependent, role, move)
                                 for x in lit[1:])
    if _pred(lit) in dependent:
        call = lit if isinstance(lit, tuple) else (lit,)
        return call + (role, move)
    return lit


def _reads_state(forms):
    """Predicates that read a STATE through `holds` (step 10), directly or
    through others: the relations whose truth depends on a candidate
    turn's resulting position."""
    rules = [f for f in forms if isinstance(f, tuple) and f and f[0] == '<='
             and len(f) > 2]
    found = {'holds'}
    changed = True
    while changed:
        changed = False
        for rule in rules:
            head = _pred(rule[1])
            if head in found or head == 'next':
                continue
            if any(_pred(lit) in found for lit in _literals(rule[2:])):
                found.add(head)
                changed = True
    return found


def move_parameterise(forms):
    """Rewrite the transition rules as a relation over a CANDIDATE turn.

    WHY (issue #450). The Repetition Rule forbids a turn whose RESULTING
    state has occurred twice, and the Tiny Endgame judges a turn by its
    resulting position. Both need the successor of a turn that has not
    been made. GDL's `next` only describes the successor of the turn
    actually made (`does`). So every `next` rule becomes

        (after F ?turn_role ?turn_move)

    "F holds after ?turn_role makes ?turn_move", with each `does`
    literal replaced by those two parameters, and every predicate that
    reads `does` (square_touched, turn_made, ...) gains the same two
    parameters. One bridge restores `next`:

        next(F) :- true(control(R)) & does(R, M) & after(F, R, M)

    This is mechanical and exact: `next` is computed from exactly the
    rules the step files state. The step files keep ordinary `next` /
    `does` rules; only the integrated description is rewritten, and
    tests/test_gdl_dialect_consistency.py and the engine cross-
    validations check the result.
    """
    dependent = turn_dependent(forms)
    reads_after = _reads_state(forms)
    zero_ary = set()
    own = {}            # fluent -> arity, for fluents given their own relation
    # A fluent goes to its own relation when ANY of its next rules reads
    # the after-turn position; then ALL its rules go there, so each
    # fluent's transitions stay in one relation.
    own_fluents = set()
    for form in forms:
        if (isinstance(form, tuple) and form and form[0] == '<='
                and _pred(form[1]) == 'next'
                and isinstance(form[1][1], tuple) and len(form[1][1]) > 1
                and any(_pred(lit) in reads_after or _pred(lit) == 'holds'
                        for lit in _literals(form[2:]))):
            own_fluents.add(form[1][1][0])
    out = []
    for form in forms:
        if not (isinstance(form, tuple) and form and form[0] == '<='):
            out.append(form)
            continue
        head, body = form[1], list(form[2:])
        head_pred = _pred(head)
        if head_pred != 'next' and head_pred not in dependent:
            out.append(form)
            continue
        if head_pred == 'next' and _pred(head[1]) in KEEP_AS_NEXT:
            out.append(form)
            continue
        does = [lit for lit in body if _pred(lit) == 'does']
        rest = [lit for lit in body if _pred(lit) != 'does']
        binding = {}
        if does:
            role, move = does[0][1], does[0][2]
            for other in does[1:]:
                if other != does[0]:
                    raise ValueError('two different does in ' + str(form))
        else:
            role, move = TURN_ROLE, TURN_MOVE
        rest = [_thread(_substitute(lit, binding), dependent, role, move)
                for lit in rest]
        zero = None
        if head_pred == 'next':
            fluent = head[1]
            if isinstance(fluent, str):
                zero = fluent
            elif isinstance(fluent, tuple) and len(fluent) == 1:
                zero = fluent[0]
        if (head_pred == 'next' and zero is None
                and _pred(head[1]) in own_fluents):
            # STRATIFICATION (#539): a fluent whose update reads the
            # position AFTER the turn (through holds / after_turn) cannot
            # be an `after` rule, or `after` would depend negatively on
            # itself. It gets its own candidate-turn relation and bridge,
            # like a fluent with no arguments.
            fluent = head[1]
            new_head = (fluent[0] + '_after',) + tuple(fluent[1:]) + (
                role, move)
            own[fluent[0]] = len(fluent) - 1
        elif head_pred == 'next' and zero is not None:
            # A fluent with no arguments (`boulder_first_move`,
            # `tiny_endgame_active`) gets its own candidate-turn relation
            # and bridge below, so no reader needs to treat `after`'s
            # first argument specially: a bare name there would be read
            # as a constant, not as the fluent `next` produces.
            new_head = (zero + '_after', role, move)
            zero_ary.add(zero)
        elif head_pred == 'next':
            new_head = ('after', head[1], role, move)
        else:
            call = head if isinstance(head, tuple) else (head,)
            new_head = call + (role, move)
        out.append(('<=', new_head) + tuple(rest))
    out.append(('<=', ('next', '?f'),
                ('true', ('control', TURN_ROLE)),
                ('does', TURN_ROLE, TURN_MOVE),
                ('after', '?f', TURN_ROLE, TURN_MOVE)))
    for name in sorted(own):
        args = tuple('?a%d' % i for i in range(own[name]))
        out.append(('<=', ('next', (name,) + args),
                    ('true', ('control', TURN_ROLE)),
                    ('does', TURN_ROLE, TURN_MOVE),
                    ((name + '_after',) + args + (TURN_ROLE, TURN_MOVE))))
    for name in sorted(zero_ary):
        out.append(('<=', ('next', (name,)),
                    ('true', ('control', TURN_ROLE)),
                    ('does', TURN_ROLE, TURN_MOVE),
                    (name + '_after', TURN_ROLE, TURN_MOVE)))
    return out


#: What only the two rules about a turn's RESULT forbid. `legal` asks them of the turns in `possible`.
FORBIDS = ('tiny_endgame_forbids', 'repetition_forbids')
#: The names a turn goes by where it is one variable.
TURN_NAMES = (TURN_MOVE, '?move')


def _variables(term):
    if isinstance(term, str):
        return {term} if term.startswith('?') else set()
    return set().union(*map(_variables, term)) if term else set()


def _given(body):
    """The variables that the conditions of a body give a value: those of its positive relations, in every branch of an
    `or` (docs/paper-a/issue-663-plan.md; the check itself is lgref/bench/gdl_valid.py)."""
    out = set()
    for lit in body:
        if _pred(lit) == 'and':
            out |= _given(lit[1:])
        elif _pred(lit) == 'or':
            out |= set.intersection(*(_given((x,)) for x in lit[1:]))
        elif _pred(lit) not in ('not', 'distinct'):
            out |= _variables(lit)
    return out


def name_the_turns(forms):
    """Give every rule about a turn the turns it is about.

    WHY (issue #663). `move_parameterise` states what holds after a turn that is only being considered. Written so, the
    turn is a variable that no condition gives a value: not valid GDL. So the turns to consider are stated once:

        (possible ROLE TURN)    the pieces allow this turn (every condition of the step files' `legal` rules but the two
                                that ask about the turn's result)
        (legal ROLE TURN)       possible, and neither the Repetition Rule nor the Tiny Endgame Rule forbids it

    and each rule that needs it starts from `possible`. It cannot start from `legal`: that would make `legal` depend on
    its own denial. The two questions are now asked of every turn alike. Before, a promotion and a capture that is its
    own kind of turn did not ask the Tiny Endgame Rule; it answers no for both, since it needs a board without pawns and
    exempts captures.
    """
    turns = {_pred(f[1][2]) for f in forms if isinstance(f, tuple) and _pred(f) == '<=' and _pred(f[1]) == 'legal'
             and isinstance(f[1][2], tuple)}
    out, seen = [], set()
    for form in forms:
        if not (isinstance(form, tuple) and form and form[0] == '<='):
            out.append(form)
            continue
        head, body = form[1], form[2:]
        if _pred(head) == 'legal' and isinstance(head[2], tuple):
            rest = tuple(lit for lit in body if not (_pred(lit) == 'not' and _pred(lit[1]) in FORBIDS))
            form = ('<=', ('possible',) + tuple(head[1:])) + rest
        elif isinstance(head, tuple) and not (_variables(head) | _variables(body)) <= _given(body):
            def is_turn(x):
                return x in TURN_NAMES or isinstance(x, tuple) and _pred(x) in turns
            if len(head) > 2 and is_turn(head[-1]):                    # (relation ... ROLE TURN)
                form = ('<=', head, ('possible', head[-2], head[-1])) + body
            elif is_turn(head[1]):                                     # (relation TURN ...): whoever makes it
                form = ('<=', head, ('possible', '?by', head[1])) + body
        key = _normalise(form)
        if key not in seen:
            seen.add(key)
            out.append(form)
    out.append(('<=', ('legal', TURN_ROLE, TURN_MOVE), ('possible', TURN_ROLE, TURN_MOVE),
                ('not', ('tiny_endgame_forbids', TURN_MOVE)), ('not', ('repetition_forbids', TURN_ROLE, TURN_MOVE))))
    return out


def main():
    here = os.path.dirname(__file__)
    seen = set()
    out_clauses = []
    parsed = []

    for filename in STEP_FILES:
        path = os.path.join(here, filename)
        if not os.path.exists(path):
            print(f"; MISSING {filename}", file=sys.stderr)
            continue
        with open(path) as f:
            text = f.read()
        forms = _parse_all(_tokenize(_strip_comments(text)))
        section_added = 0
        for form in forms:
            key = _normalise(form)
            if key in seen:
                continue
            seen.add(key)
            parsed.append((filename, form))
            section_added += 1
        print(f"; {filename}: {section_added} unique clauses",
              file=sys.stderr)

    # Option A (issue #450, user decision 2026-12-08): every transition
    # stated ONCE, for a candidate turn (`after`), with `next` bridged to
    # the turn actually made. No rule is stated twice.
    rewritten = move_parameterise([form for _src, form in parsed])
    out_clauses = [('', _normalise(form)) for form in name_the_turns(rewritten)]

    # Emit.
    print('; ============================================================')
    print('; INTEGRATED GDL — LEGACY prefix-KIF dialect. DO NOT READ THIS.')
    print(';')
    print('; Prefix KIF is an OUTDATED dialect and is hard to read. The')
    print('; OFFICIAL description of this game is the infix file')
    print(';     docs/gdl/integrated.gdl')
    print('; which is generated from this one and says exactly the same')
    print('; thing in a readable dialect. Read that instead. This file')
    print('; exists only to feed the infix build and older tooling.')
    print(';')
    print('; All 11 fragments deduplicated, grouped by clause family')
    print('; (issue #166). Generated by build_integrated_prefix.py.')
    print('; Source of truth = the individual step files. After changing')
    print('; a step file re-run BOTH build scripts (issue #190):')
    print(';   python3 docs/gdl/build_integrated_prefix.py > docs/gdl/integrated_prefix.gdl')
    print(';   python3 docs/gdl/build_integrated.py')
    print('; ============================================================')
    print()

    # Group clauses by FAMILY (head predicate; init facts by their
    # inner predicate) so that a family declared across several steps
    # with partial overlap is emitted in ONE place. Without this,
    # first-seen dedup scattered families — e.g. steps 6+ declare the
    # turn-number chain (succ 1..10) while step 10 alone adds
    # (succ 0 1) for repetition counts, which stranded that single
    # fact in step 10's section (issue #166). Groups appear at their
    # first-seen position and clauses keep first-seen order within a
    # group (GDL semantics are order-independent; preserving
    # within-family order keeps recursive definitions base-case
    # first). Provenance lives in the step files, which are the
    # source of truth.
    def family(clause):
        toks = clause.replace('(', ' ( ').replace(')', ' ) ').split()
        # toks like: ( <= ( head ... | ( init ( pred ... | ( role white
        try:
            if toks[1] == '<=':
                head = toks[3] if toks[2] == '(' else toks[2]
                if head in ('init', 'next', 'after'):
                    return (head, toks[5] if toks[4] == '(' else toks[4])
                if head in ('legal', 'possible'):
                    # group by the action functor: (legal ?p (act ...))
                    i = toks.index(head)
                    rest = toks[i + 1:]
                    for j, t in enumerate(rest):
                        if t == '(':
                            return (head, rest[j + 1])
                    return (head, rest[0])
                return (head,)
            if toks[1] == 'init':
                return ('init', toks[3] if toks[2] == '(' else toks[2])
            return (toks[1],)
        except (IndexError, ValueError):
            return (clause,)

    groups = []          # list of family keys, first-seen order
    grouped = {}         # family -> [clauses]
    for _src, clause in out_clauses:
        key = family(clause)
        if key not in grouped:
            grouped[key] = []
            groups.append(key)
        grouped[key].append(clause)

    def natural_key(clause):
        import re as _re
        return [int(t) if t.isdigit() else t
                for t in _re.split(r'(\d+)', clause)]

    for key in groups:
        print()
        print(f'; ---- {" ".join(str(k) for k in key)} ----')
        # Ground facts (no variables) sort naturally within their
        # family — e.g. (succ 0 1) leads the chain; rules keep
        # first-seen order (base cases stay before recursive cases).
        facts = sorted((c for c in grouped[key] if '?' not in c),
                       key=natural_key)
        rules = [c for c in grouped[key] if '?' in c]
        for clause in facts + rules:
            print(clause)


if __name__ == '__main__':
    main()
