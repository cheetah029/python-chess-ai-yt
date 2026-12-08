# LGREF V2.3: declaration before building (#532)

**Status (2026-12-08).** Declared before any code. **V2.3 is V2.2 plus the changes that pass
the user's strictly-better rule** (finish plan 2026-12-08, section 1, revised). Nothing is
rebuilt. Frozen V2.2 (`lgref_v22`, `lgref-v22-freeze.md`) stays as recorded and runnable.

## Why

Step 3a (`results-invariance-baseline.md`, #526) showed that every version's grouping changes
when the same game is written differently. Frozen V2.2 averages 0.964 over Experiment 4's six
rewrites, but only 0.921 over the five representation rewrites. Its worst case is the
successor-relation form A, at 0.833.

The cause, read from the code: every feature V2.x uses comes from the literal keywords. A
statement is a transition only if its head is literally `next(...)`, legality only if it is
literally `legal(...)`, and it is about an action only through a literal `does(P, X(...))`. The
representation rewrites move exactly those keywords away from the statements they describe.

## Amendment 1: the value-flow reading (design (a), chosen by the user 2026-12-08)

Method `lgref_v23_r1`: V2.2 (round 6) run on a **semantic view** of the statements.

- Each statement keeps its identity, its text and its place in the description.
- What changes is the description its features are read from: a **view form**, in the standard
  keyword shape, derived from how values flow into the keywords.
- A statement with no view form is read exactly as V2.2 reads it.
- When no statement has a view form, V2.3 is V2.2.

The view forms come from four rules, applied to the description until nothing changes. All are
read from the GDL keywords (`next`, `legal`, `does`, `true`, `init`, `role`) and from the
call structure only. No predicate or game name is used.

### Rule 1: pass-through stubs

**The definition.** A **pass-through stub** is a rule that meets all of these:
- its head is `next(F)` or `legal(R, M)`;
- its body is exactly one positive call `p(V1, ..., Vk)` to a defined, non-keyword relation,
  plus zero or more positive `does(R, M)` literals, and nothing else;
- every argument of the call is a variable;
- every head variable occurs in the call or in a `does` literal.

**The pass-through guard.** A relation `p` is a **transition (legality) relation** only if
EVERY occurrence of `p` in the description is the call of a pass-through stub with a `next`
(`legal`) head. A relation that is also called anywhere else (under `not`, from a goal, from
another rule) keeps V2.2's reading.

**The view.** Each rule `p(t1..tk) :- B` of such a relation gets, for each stub, the view
`head_stub σ :- does_stub σ & B σ`, where σ unifies the stub's call with the rule's head
(variables renamed apart).
- A literal `legal(r, m)` in `B σ` whose arguments are exactly those of a composed `does(r, m)`
  is dropped: the `does` implies it.
- With several stubs, the features are the union over the views.

**What it covers.**
- The bridge `next(F) :- does(R, M) & after(F, R, M)` of form A.
- The `next_via_K` and `legal_via_K` helpers.
- Any hand-written relation used the same way.
- Chains: when a viewed rule is itself a pass-through stub, its view's call is composed again.

### Rule 2: move-carrying relations

A relation `q` carries a move when EVERY occurrence of `q` is a positive top-level call in a
rule body, and two of its argument positions `i`, `j` are, in every call, exactly the role and
move variables of one positive `does(R, M)` literal of that body.

Each rule `q(t1..tk) :- B` gets the view `q(t1..tk) :- does(ti, tj) & B`, dropping a literal
`legal(ti, tj)` from `B`. This covers threaded helpers, such as form A's and form B's.

### Rule 3: unused transition copies

A relation is **unreachable** when no statement with a keyword head calls it, directly or
through other relations. The keyword heads are `legal`, `next`, `terminal`, `goal`, `sees` and
`init`.

An unreachable relation `u` is a **transition copy** when one argument position holds, in
every rule's head, a fluent-shaped term: a term whose functor and arity appear inside `true`,
`next` or `init` elsewhere.
- A second position is a **role** if its terms are roles or variables. A third is a **move**
  if its terms have the functor of a `legal` action, or are variables.
- Each rule of `u` gets the view `next(f) :- does(r, m) & B`, without the role/move part when
  those positions are absent, and dropping a `legal(r, m)` literal.
- Its copies of threaded helpers are covered by rule 2.

This covers form B's candidate-turn block. It is read, never executed: the game is unchanged.

### Rule 4: the vocabulary

The vocabulary that names subjects and actions (`clauses.Vocabulary.derive`) is derived from
the view forms. When nothing has a view, it is the description's own vocabulary.

### What does not change

The following are exactly V2.2's (round 6, amendment 9), applied to the view:
- C1–C11′, C12 and C13;
- the graph weights;
- the consensus (threshold 0.9, 16 runs);
- the tie keys.

Displayed groups, interventions and the ablation pool are over the original statements.

## The acceptance rule (strictly better; no weights, no priority order)

`lgref_v23_r1` is adopted into V2.3 only if, on the 8 development games (the 7 frozen games
plus homestead), it is **at least as good as frozen V2.2 on every measure, within seed noise,
and clearly better on at least one**.

**The measures:**
1. **Consistency under each of the 11 rewrites:** Experiment 4's six, plus the five
   representation rewrites. Mean over 5 seeds, per rewrite and over the 8 games.
2. **The removal check:** D(b) against V2.1 and against V2.2, ownership and deletion, with
   "neither matches". It also gets the finish plan's two corrections, rule coverage of the
   closest group and an equal-group-count version, when they exist.
3. **No one-statement groups, no ungrouped statements, no merged rules** (I3/I4), and
   pattern B.
4. **The pool:** pool-only candidates equal V2.0's on every game (Metrics 1–10).

Tie-break only: purity and BCubed against the reference sheets. Royal Chess is reported for
inspection (original, A, B) and is never a target.

"Within seed noise" means within the range of the 5 seeds' per-game means. A candidate that is
better on some measures and worse on others is shown to the user, never adopted on the spot.

The planned target for invariance is: the new five's mean is at least the old six's mean
minus 0.01, and the old six are no worse than V2.2's (0.964 over 8 games, 0.967 over the
7 frozen games).

## Tests (before any measurement)

1. **Hand-built cases with known answers:**
   - tictactoe in form A: `after(cell(M,N,x), xplayer, mark(M,N))` reads action `mark` and
     writes `cell`;
   - a two-deep stub chain;
   - a stub that also adds a condition: it is not a pass-through, so its callee keeps V2.2's
     reading;
   - a relation called from a transition stub AND from a goal: not promoted (the guard);
   - a threaded helper (rule 2);
   - an unused transition copy (rule 3);
   - a description with none of these: the view is empty, and V2.3 = V2.2 exactly.
2. **Switch-off checks:** with each rule disabled in turn, its hand-built test fails, and the
   consistency under the matching rewrite falls back towards V2.2's.
3. **Generality:** the view of a scrambled (renamed) description is the renaming of the view.
4. **Originals:** for each dev game, report whether the view is empty, and if not, which
   statements get a view and why.
5. **The six rewrites, the full references, and V2.2's existing tests stay green.**

## Disclosure

- The five representation rewrites were written by the same author as this fix. A fix could
  learn to undo exactly those rewrites.
- So the user has asked for **blind new rewordings, written by a fresh agent that never sees
  this fix**. V2.3 is judged on them too, before any freeze. The author of this fix does not
  write, read or run them.
