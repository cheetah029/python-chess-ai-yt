# The third blind rewording set: five blind families, one seen

Written 2026-12-19 on the branch `claude/blind-rewording-set-3`, to the
brief `docs/paper-a/blind-set-3-brief.md`. **This document is for after the
freeze.** Nobody working on V2.3 should read it, or the code and tests it
names, before the freeze.

**Seen family.** On 2026-12-19 the coordinator saw one sentence of this
document (the opening sentence of `dead_copy`'s description, below) in a
process listing: the writer had passed document text inline in a shell
command. At the coordinator's request `dead_copy` was moved out of
`BLIND3_REWRITES` into `BLIND3_SEEN_REWRITES`, kept with its twin and
tests, and replaced in the blind list by a new, unrelated family,
`static_facts`. Every later edit was made with file tools, never inline in
a command line.

## How it was written (blindness)

The writer never opened any grouping output, V2.3's code
(`lgref/identify/v2.py`, `lgref/identify/v23.py`, `lgref/bench/methods.py`),
any `docs/paper-a/lgref-v2*-declaration.md`, any results doc, diagnosis or
run file, or the second set's branch. No grouping method was run.

What the writer did read: the brief; `CLAUDE.md`; the interface parts of
`lgref/bench/rewrites.py` (`rewrite`, `verify`, `to_text`, the list and
table names, the small term helpers `_is_rule`, `_head`, `_body`, `_name`);
the GDL parser and writer (`src/ggp/infix.py`); `lgref/bench/wellformed.py`
(`walk`, `open_game`); the catalog; the dev games' GDL; and, for the test
harness only, the state-sampling and broken-twin plumbing of
`lgref/tests/test_paper_a_blind_rewrites.py`. **Disclosure:** while reading
for the interface, the writer also saw the module docstring of
`rewrites.py` (one line per original family) and the short comment block
summarising the first blind set. Both describe families that are already
development data and are listed in the brief; nothing of V2.3 or of any
result was seen.

## The families

All six read GDL keywords and rule shapes only, never a game's own names.
The five blind ones are `BLIND3_REWRITES` = (`negated_cases`,
`split_join`, `specialize_args`, `role_cases`, `static_facts`); the seen one
is `BLIND3_SEEN_REWRITES` = (`dead_copy`). All six are in
`BLIND3_FUNCTIONS` in `lgref/bench/rewrites.py`, kept out of every list that
other code iterates; `rewrite` and `verify` find them by name. Each has a
broken twin in `BLIND3_BROKEN`. `seed` is accepted and ignored: every
family is deterministic.

Provenance: an unchanged statement keeps `{own index}`; a rewritten
statement keeps its source's index; a statement built from two statements
gets both. **No family adds plumbing, so no provenance in this set is
empty.** A definition that a family removes (because nothing calls it any
more, or because it was replaced by specialised copies) has no image.

### 1. `negated_cases` — a negated call unfolded by De Morgan

A negated call `~p(A)` to a helper `p` that is defined by exactly ONE rule
`p(V1..Vn) :- L1 & ... & Lk` is replaced, when

- the head arguments are distinct variables,
- every variable of the body occurs in the head (no local variable),
- the body has no `or`, `p` is not recursive, and k is at most 6
  (`NEGATED_CASES_MAX`),

by k copies of the calling rule; copy i requires `L1 .. L(i-1)` and the
negation of `Li` (a negative literal's negation is the positive literal).
Only the first such negated call of each rule is unfolded; the defining
rules of such helpers are not themselves rewritten. The new literals are
appended at the end of the body. `p`'s definition is dropped when no
statement calls it any more.

*Exact because* with every variable of the body bound by `A`,
`not (L1 and ... and Lk)` is the disjoint union over i of
`L1 and ... and L(i-1) and not Li`. All new literals are ground when
evaluated (their variables are those of `A`, bound by the caller, which is
why the literals go at the end). Stratification is unchanged: the caller
already depended negatively on `p`, so on everything `p` reads.

Provenance: each case `{caller, definition}`.
Broken twin: the last case requires its literal to HOLD instead of to fail.

### 2. `split_join` — a join made into an explicit equality

In every rule, a variable X that occurs in two or more top-level positive
literals is renamed to a fresh variable X2 in the LAST occurrence that reads
stored facts only (a `true`, `does` or `role` literal, or a call to a fact
table: a helper defined only by ground facts), provided that occurrence is
not X's first. `~distinct(X, X2)` is inserted right after that literal.

*Exact because* X is bound before the literal and X2 by it, and
`~distinct(X, X2)` holds exactly when they are equal: the body has the same
solutions.

Two choices were forced by the evaluator, both found while writing:

- **Only stored-fact literals are renamed.** On corridor, renaming the last
  occurrence inside a helper call made the evaluator call a helper (whose
  head variable occurs only in `distinct`) with an unbound argument, and
  legal moves changed. A test pins this (`GUARDED`), and a mutation test
  shows `verify` rejecting the version that renames helper calls.
- **The equality goes right after the split literal**, not at the end of
  the body: at the end, a four-in-a-row rule enumerated every cell four
  times before filtering, and checks ran for minutes instead of a second.

Provenance: `{source}`.
Broken twin: in each rule it splits, the equality of the first split
variable is forgotten.

### 3. `dead_copy` — a copy of every rule that can never fire (SEEN)

**Seen by the coordinator on 2026-12-19; moved to `BLIND3_SEEN_REWRITES`.
It is not part of the blind check.**

Right after every rule with a body, a copy that also requires the negation
of one of its own positive literals: the first top-level positive literal
that is not `distinct` (else the first `distinct`) whose predicate does not
lead back to the rule's own head predicate (so no negative cycle is added).
A rule with no such literal (only negative literals, or only calls that
lead back) gets no copy.

*Exact because* the copy requires `L` and `~L` at once. The negated literal
is appended at the end, where its variables are bound by `L` itself.

Provenance: `{source}`.
Broken twin: the copy has the literal REPLACED by its negation (only where
every variable of the literal is bound by another positive literal, so the
twin stays safe), so it fires exactly when the source's literal fails.

### 4. `specialize_args` — a helper split by a constant argument

For a helper `p` whose every call, at any literal position (inside `~` too),
fills the same argument position k with a constant (an atom), and whose
definitions and calls all have one arity: for each constant c used at a
call, a new helper named after `p` and c (fresh against every symbol of the
game) with position k removed. Its definitions are the definitions of `p`
whose k-th head argument is c, or is a variable then replaced by c
throughout the statement; a definition whose k-th argument is another
constant or a compound is not copied for c. Every call `p(.., c, ..)`
becomes a call of the new helper; `p`'s definitions are removed (nothing
calls them). The first such position of each helper is used, and all
helpers are specialised at once (decided on the original game, so a
specialised definition's calls are renamed consistently).

*Exact because* this is partial evaluation by a constant argument: the
answers of `p(.., c, ..)` are exactly the answers of the definitions whose
head unifies with c at position k, instantiated.

Provenance: each specialised definition `{definition}`; a caller `{caller}`.
Broken twin: each new helper loses its last definition.

### 5. `role_cases` — role variables instantiated to each role

A variable that can only ever stand for a role is one that is

- the first argument of a top-level positive `does` or `role` literal, or
- the first head argument of `legal`, `goal` or `sees`, provided that
  keyword is never read in any body (so no rule can see an instance the
  original derives for a non-role).

Every rule with such variables becomes one copy per assignment of the
game's roles to them (at most 16 copies, `ROLE_CASES_MAX`; a rule that would
need more is kept).

*Exact because* `does` and `role` hold only of roles, and the game is asked
about `legal`, `goal` and `sees` only for its roles; the union of the copies
derives exactly the role instances of the original.

Provenance: `{source}`.
Broken twin: the copy for the first assignment (the first role listed) is
lost. Losing the last one was tried first and is not always a bug: in
race_dice the last role is the chance player, whose copies of player rules
never fire, and `verify` rightly accepted it.

### 6. `static_facts` — a constant helper written out as facts

Written after `dead_copy` was seen, to replace it in the blind list. It
shares nothing with `dead_copy`: it adds no rule, negates nothing, and
removes rules instead of copying them.

A helper is *static* when every one of its rules has a body, and every body
literal is

- a call to a fact table (a name defined only by ground facts), to `role`,
  or to another static helper (itself included: recursion is allowed),
- a `distinct`, or
- a negated call to a fact table or `role`.

The extensions of all static helpers are computed together as a least
fixpoint (positive literals joined left to right against the facts so far,
then `distinct` and the negations checked on the ground result). A helper is
left as written, and the rest recomputed without it, when one of its rules
leaves a variable unbound (a head variable bound only through `distinct`,
say) or its extension exceeds `STATIC_FACTS_MAX` = 200 facts. Each remaining
static helper's rules are then replaced by the ground facts they derive, in
a fixed order (sorted by their written form), standing where its first rule
stood; ground facts it already had stay where they were.

*Exact because* a static helper reads nothing that changes from position to
position (no `true`, no `does`, no helper that reads them), so its
extension is the same in every state, and the written-out facts are that
extension exactly: the least model of its rules over the stored facts. A
caller sees the same answers whether they come from rules or from facts.

Provenance: each written-out fact comes from the helper's rules that derive
it in one step from the final extension (one or several).
Broken twin: each written-out helper loses every second new fact, starting
with the first. Losing only the first fact was tried first; on othello4,
connect_four and peg_solitaire that fact is never read in the sampled play,
and `verify` rightly accepted it.

## Not a restatement of an earlier family

Each was checked against the names in the brief. The closest neighbours,
and how these differ:

- `negated_cases` unfolds a definition only **under negation**, into a
  disjoint case split over its body literals (the first `inline` excludes
  helpers called under negation; `unfold_cases` unfolds positive calls).
- `split_join` changes no statement count and adds no helper: it turns a
  shared variable into an explicit equality.
- `dead_copy` adds statements that are never satisfiable, not identical or
  renamed copies (`duplicate`).
- `specialize_args` removes an argument by naming the constant, the
  opposite direction of argument packing; it is not a fact table lookup.
- `role_cases` instantiates **variables** over the role domain from where
  they occur (heads, `does`), with no table literal to resolve.
- `static_facts` replaces whole helper DEFINITIONS by their computed
  extension (rules become facts); it does not unfold or resolve a call in
  a caller. The writer does not know what the second set's
  `constant_table` does beyond its name; if it also writes a computed
  extension out as facts, the two would be close, and whoever compares the
  sets after the freeze should check.

## Where each family applies (dev split, 18 games)

`split_join` and `dead_copy` change all 18 games. `role_cases` changes 16
(not montyhall, peg_solitaire). `specialize_args` changes 8 (tictactoe,
dropthree, homestead, connect_four, drop_shogi_mini, dobutsu_shogi,
kriegtictactoe, kriegmnk_5_5_4). `negated_cases` changes 4 (homestead,
drop_shogi_mini, dobutsu_shogi, race_dice). `static_facts` changes 11 (not
tictactoe, breakthrough5, dropthree, montyhall, breakthrough,
kriegtictactoe, kriegmnk_5_5_4). Where a family changes nothing
its twin changes nothing either; the test file pins this list
(`UNCHANGED`).

## Verification

`lgref/tests/test_paper_a_blind3_rewrites.py`:

- every family is EXACT under `rewrites.verify` on all 18 dev games: every
  reachable state for tictactoe, nim, corridor, dropthree and montyhall;
  the states of 8 random games (seed 9) for the rest;
- every broken twin is REJECTED by `verify` on every dev game where its
  family changes the game (and is the identity where it does not);
- hand-built games with known right answers pin each family's exact
  output, and are checked exhaustively, twin included;
- the provenance conventions, the separate lists, the dispatch through
  `rewrite`, and the dev split's membership;
- mutation checks for `split_join`'s guard and `static_facts`'s evaluator
  (an evaluator that skips `distinct`). For every family the broken twin
  is also a mutation: a one-line change inside the family's own code,
  switched on by a flag, that `verify` must reject.

All of this covers the seen family too.
