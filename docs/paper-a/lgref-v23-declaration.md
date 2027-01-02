# LGREF V2.3: declaration before building (#532)

This file grew with the work; later amendments replace earlier ones. Scripts and notes named without a path (such as `h_check.py`, `royal_12i.py`,
`plan-3b-round4.md`) are working files in `.agents/` on the author's machine, not in this repository.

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

---

## Amendment 2 (2026-12-08): plumbing out of the grouping, a duplicate-proof guard, and the variable-move reading

Declared after amendment 1's development measurement (`lgref_v23_r1`, e03fb3b) and before any
code of this amendment. These are the user's decisions of 2026-12-08, relayed by the
coordinator. Method: **`lgref_v23_r2`** = `lgref_v23_r1` plus (a), (b) and (c) below.
`lgref_v23_r1` stays runnable.

**Why.** `lgref_v23_r1` raised consistency on the five representation rewrites from 0.921 to
0.965, with the six old rewrites unchanged at 0.964. But three cells got clearly worse:
- corridor, `legal` through a helper: 0.940 → 0.906;
- homestead, form B: 0.855 → 0.822;
- homestead, duplicate: 0.882 → 0.875.

Two causes were seen:
- The pass-through statements, which carry no meaning of their own, still sit in the grouping
  graph and move communities.
- The guard counts call sites, and `duplicate` changes how many there are: othello4's `flips`
  qualifies once its call under `not` is renamed.

**(a) Plumbing out of the grouping, then re-attached.**
- A **plumbing statement** is a pass-through stub (rule 1's definition) whose callee relation
  gets rule 1's view.
- The grouping (communities, C5–C13, the ablation pool) is computed on the description with
  its plumbing statements left out.
- Each plumbing statement then joins the displayed group that holds the most rules of its
  callee relation. Ties go to the group holding the lowest-positioned such rule. So every
  statement is still in exactly one group.
- A plumbing statement is in no pool candidate. It is in its displayed group's candidate, so a
  displayed-group removal removes it with its callee.

**(b) Relations identical up to their name count as one for the guard.**
- Two relations `p` and `q` are **identical up to name** when they have the same arity and the
  same rules once every occurrence of `p` and of `q` is replaced by one placeholder and
  variables are renamed canonically. The rules are compared as multisets.
- Rule 1's guard and rule 2's "every occurrence" are checked over all occurrences of every
  relation in the class.
- So copying a helper and renaming some of its calls cannot change whether it is viewed.

**(c) A variable move is not an action name.**
- V2.2 reads `does(P, M)` with a variable `M` as reading an action named by the variable
  (`?m`), and likewise a `legal(P, M)` head with a variable `M`.
- In V2.3 only, a variable is never an action name. Such a literal reads no action, and such a
  head has no action type.
- **V2.2 is unchanged and stays as recorded.** The defect is recorded as known in
  `lgref-v22-freeze.md`.
- On the development and test games, it occurs in two statements, both test games:
  kuhnpoker `sees#28` and leducholdem `sees#70`. No development game has it.

**The pool.**
- With (a) and the views, V2.3's ablation pool is no longer V2.0's on every game. Under the
  strictly-better rule that is allowed: it means V2.3's pool Metrics 1–10 must be recomputed,
  not reused from V2.0.
- The recomputation is Experiment 1 with `lgref_v23_r2` on the games whose pool differs. Its
  measured cost is reported before it runs.

**Acceptance and tests.**
- Acceptance is the declared strictly-better rule, against frozen V2.2 and against
  `lgref_v23_r1`.
- Added tests:
  - plumbing is left out and re-attached to its callee's group, and every statement is in
    exactly one group;
  - the duplicate rewrite of a stub-called helper does not change which statements are viewed
    (the othello4 case);
  - the identical-up-to-name relation is tested hand-built, including a recursive copy that
    calls the original;
  - kuhnpoker's and Leduc's `sees` statements read no action in V2.3 and still read `?m` in
    V2.2;
  - switching off each of (a), (b) and (c) makes its test fail.

---

## Amendment 3 (2026-12-08): unused transition copies grouped with their twins

Declared after amendment 2's measurement (`lgref_v23_r2`, 3ac4203 with 77bca04), and before
any code of this amendment. This is the user's decision of 2026-12-08. Method:
**`lgref_v23_r3`** = `lgref_v23_r2` plus the rule below. `lgref_v23_r1` and `lgref_v23_r2`
stay runnable.

**Why.** `lgref_v23_r2` reached 1.000 on form A, `next` through a helper and `legal` through a
helper on all 8 dev games. But form B (the duplicated successor block) got clearly worse on two
games:
- dropthree: 0.954 → 0.909;
- homestead: 0.855 → 0.820.

Rule 3 now reads each copy correctly, so the copy gets its original's action key. The copy and
its live twin then pair off and split the original's group. On dropthree, the 8-statement drop
group broke into four pairs.

**The rule.**
- A statement viewed by rule 3 (an unused transition copy) has a **twin** when exactly one
  live statement has the same form once both are canonicalised. Canonicalised means:
  - variables are renamed in order of first appearance;
  - every relation name is replaced by its class under amendment 2 (b), identical up to name;
  - for the copy, its view form is used; for the live statement, its own form, or its view
    form if it has one.
- A live statement is any statement not viewed by rule 3.
- A copy with a twin is set aside during grouping, exactly as amendment 2 (a) sets aside
  plumbing.
  - It is in no pool candidate.
  - It is re-attached to its twin's displayed group, so every statement is still in exactly
    one group.
- A copy with no twin, or with two or more equally matching statements, stays in the grouping
  as in `lgref_v23_r2`.
- Copies of threaded helpers (rule 2 views of `_after`-style relations) have twins in the same
  way. Their class under amendment 2 (b) already joins them with the original helper, when
  that original exists.

**Acceptance.** The declared strictly-better rule, against frozen V2.2.

**Measures:**
- consistency under all 11 rewrites (8 dev games, 5 seeds);
- the small-game checks;
- consistency under the five **blind rewordings** of PR #537 (`rewrites.BLIND_REWRITES`), for
  V2.2 and V2.3. They were written by an agent that never saw V2.3. They are read only to run
  them; V2.3 is not tuned to them in this round, and a failure on one is reported, not fixed;
- one removal check on homestead for the final version;
- Experiment 1 (pool metrics) for homestead.

**Tests added:**
- form B on a hand-built game, where every copy finds its twin and the groups equal the
  original's;
- a copy with two equal candidate twins stays in the grouping;
- a twin found through a relation class (an `_after` helper);
- switching the rule off brings back `lgref_v23_r2`'s grouping.

---

## Note (2026-12-08): the first blind set is now development data

The five blind rewordings of PR #537 (`rewrites.BLIND_REWRITES`: `case_split`,
`unfold_cases`, `implied_legal`, `keyword_reads`, `share_condition`) were written by an agent
that never saw V2.3.

**What they were used for.** They were measured once on `lgref_v23_r3`, and on V1–V2.2, as a
held-out check. The result:
- V2.3 r3 equals V2.2 on four of them.
- It is clearly worse on `share_condition`.
- Every version is below 1.0 on them; V2.0 holds up best.

**The user's decision (2026-12-08).** These five are now treated as **development data**.
From now on their code may be read, and the V2.3 design may study why they move the groups.
So they no longer count as a blind check.

**The final blind check.** It will use a **second blind set**, written later by a new, fresh
agent that has seen neither V2.3 nor these five. A fix should therefore make the reading depend
on meaning (behaviour and data flow), not on the shapes of these five forms.

---

## Amendment 4 (2026-12-08): one-condition aliases, and implied `legal`

Declared after the round-4 study (`plan-3b-round4.md`; the ablation ladder on the development
rewordings) and before any code of this amendment. These are the user's decisions of
2026-12-08.

**Methods:**
- **`lgref_v23_r4`** = `lgref_v23_r3` plus (A, full) and (B).
- **`lgref_v23_r4n`** = `lgref_v23_r3` plus (A, narrow) and (B). This is the declared
  fallback, if `lgref_v23_r4` fails the strictly-better rule.

**Why.** The ablation ladder (7 small dev games, the five development rewordings) showed:
- The loss is mainly in the consensus communities. Kept whole, they cost 0.056 against V2.0's
  name-token split.
- Under `keyword_reads` and `share_condition`, one-line helpers that only name a single
  condition link otherwise unrelated rules.
- Under `implied_legal`, a redundant `legal(R, M)` beside `does(R, M)` links every
  transition to the legality rules.

**(A) One-condition aliases are read as their condition.**
- **What an alias is.** A relation is an alias when all of these hold:
  - it is defined by exactly one statement, a rule;
  - the rule's body is exactly one positive literal that is not a connective, not `distinct`,
    and not a call to the relation itself;
  - the head's arguments are distinct variables, and they are exactly that literal's
    variables.
- **Full A:** any such literal.
- **Narrow A:** only a literal with no constants.
- **How it is read.** In every statement's view, a positive top-level call to an alias is
  replaced by the alias's literal, under the call's substitution. This is one exact step of
  resolution. Calls under `not` / `or` are unfolded the same way, because the literal has no
  variables of its own. Chains of aliases are followed.
- **The alias's statement is plumbing.**
  - It is set aside during grouping and re-attached to the displayed group holding the most
    of its callers. Ties go to the lowest-positioned caller.
  - It is in no pool candidate.
- **The alias is chosen by its shape only:** one rule, one literal, variables passed through.
  Never by its name.

**(B) An implied `legal` is not read.** In every statement's view, a literal `legal(R, M)`
whose arguments are exactly those of a positive `does(R, M)` in the same body is dropped,
because `does` implies it.

**On the original development games** (the rules above, checked before code):
- (A, full) applies to nim (`empty_pile`), corridor (`home`) and othello4 (`discs`).
- (A, narrow) applies to none.
- (B) applies to none.
- The groups of those three games may change. Each change is reported with its reason, and
  their removal checks are re-run.

**Acceptance.**
- The declared strictly-better rule against frozen V2.2, on the 8 dev games, with all
  measures, now including the five development rewordings.
- If `lgref_v23_r4` fails, `lgref_v23_r4n` is measured the same way.
- Option C (reading a statement's subject from its move) is not part of this amendment. It is
  asked for separately if `case_split` / `unfold_cases` stay clearly behind.

**Tests:**
- an alias with and without constants (full vs narrow);
- an alias called under `not`;
- a recursive one-literal definition, which is not an alias;
- an alias with a repeated or extra variable, which is not an alias;
- a chain of two aliases;
- an implied `legal` dropped, and a `legal` without its `does` kept;
- each of (A) and (B) switched off gives `lgref_v23_r3`'s reading;
- the three original games' aliases are listed in a test.

---

## Amendment 5 (2026-12-09): full A with a safeguard against leaving a caller alone

Declared after amendment 4's measurements, and before any code of this amendment. This is the
user's decision of 2026-12-09.

**Methods:**
- **`lgref_v23_r5`** = `lgref_v23_r4` (full A + B) plus the safeguard below.
- **`lgref_v23_r4n`** (narrow A + B) is the declared fallback, if `lgref_v23_r5` fails the
  strictly-better rule.

**Why.** Full A (`lgref_v23_r4`) is the strongest on the development rewordings: 0.975 against
V2.2's 0.890. But on two original games it set aside an alias whose caller was then left in a
group of its own:
- nim: `empty_pile`, which left `goal#19` alone;
- corridor: `home`, which left `goal#38` alone.

**The safeguard.** An alias, as defined in amendment 4, is read as its condition and set aside
ONLY if doing so leaves none of its callers in a one-statement displayed group. It is
computed by a fixed point:
1. Group with every alias read through and set aside, exactly as `lgref_v23_r4`.
2. Find every alias with a caller in a one-statement group of that grouping. A caller is a
   statement whose original form calls the alias.
3. Mark all of those aliases as **kept**. A kept alias is neither read through (its callers
   call it as written) nor set aside (it is grouped like any other statement).
4. Regroup, and repeat from step 2 until no read-through alias has a caller alone. Each round
   only keeps more aliases, so this ends after at most as many rounds as there are aliases.

The safeguard reads only group sizes and the call structure, never a name.

**Expected on the original dev games.** On nim and corridor, `empty_pile` and `home` would be
kept, giving V2.2's groups. On othello4, `discs` would be read through as in `lgref_v23_r4`,
unless a caller is left alone. This is to be measured.

**Acceptance.** The declared strictly-better rule against frozen V2.2, on the 8 dev games:
all 16 rewrites and rewordings, plus the removal check for every original game whose groups
change. If `lgref_v23_r5` fails, `lgref_v23_r4n` is the declared fallback, as measured.

**Tests:**
- a hand-built game where reading an alias through leaves its caller alone: it is kept, and
  the grouping equals the one with the alias kept;
- a game where it does not: it is read through;
- the fixed point ends;
- switching the safeguard off gives `lgref_v23_r4`.

---

## Amendment 6 (2026-12-09): keyword-only aliases

Declared after amendment 5's measurements, and before any code of this amendment. This is the
user's decision of 2026-12-09.

**Method.** **`lgref_v23_r6k`** = `lgref_v23_r3` plus:
- **(A, keyword-only).** An alias, as defined in amendment 4, is read through only when its
  single body literal is a keyword read: `true(...)`, `does(...)` or `legal(...)`.
  - It is then set aside as plumbing and re-attached to the group holding most of its
    callers.
  - Aliases of any other literal are kept as written.
- **(B).** An implied `legal(R, M)` beside the same `does(R, M)` is not read, as in
  `lgref_v23_r4n`.

**Why.**
- The keyword-only reading covers `keyword_reads` fully (its helpers read `true` and `does`).
- It covers `share_condition` wherever the shared condition is a keyword read.
- It does not reinterpret aliases of ordinary relations (othello4's `discs` over `tally`).
  That was the change that cost othello4 its removal check under `lgref_v23_r4` / `r5`.

**On the original dev games** (checked against amendment 4's list): nim `empty_pile` and
corridor `home` are keyword-read aliases, so they are read through. othello4's `discs` is not.

**Acceptance.** The declared strictly-better rule against frozen V2.2, measured exactly like
`lgref_v23_r4`, `r4n` and `r5`.

**The comparison.** The four candidates, compared side by side against V2.2 on every measure:
- `lgref_v23_r4` (full A);
- `lgref_v23_r5` (full A + safeguard);
- `lgref_v23_r4n` (narrow A);
- `lgref_v23_r6k` (keyword-only A).

The measures are:
- consistency per rewrite family and per game;
- whether each original game's groups change;
- purity, BCubed, one-statement groups, ungrouped statements, merged rules;
- the removal check against V2.2 and V2.1 wherever the groups change;
- the strictly-better verdict.

The comparison is committed as `docs/paper-a/results-v23-alias-variants.md`, generated from the
run files and pinned by a test. **The user chooses.**

**Tests:**
- keyword-only aliases on a hand-built game: an alias of `true` is read through, and an
  alias of a relation is kept;
- the original games' keyword-only aliases are listed;
- switching (A) off gives `lgref_v23_r3` plus (B).

---

## Amendment 7 (2026-12-09): the fluent-flow reading, and the guarded successor relation

Declared after the Royal Chess inspection of 2026-12-09 (inspection only, diagnosis below) and
before any code of this amendment. This is the user's decision of 2026-12-09.

**The diagnosis (general, not specific to Royal Chess).** On the complete Royal Chess
description (main, #533), every transition is written once as `after(F, ROLE, MOVE)`, and
none of the V2.3 candidates reads these rules as transitions. Two shapes block it:
1. The bridge carries a turn guard:
   `next(F) :- true(control(R)) & does(R, M) & after(F, R, M)`.
   So it is not a pure pass-through (rule 1).
2. `after/3` is also called by identity machinery:
   `holds(after_turn(R, M), F) :- after(F, R, M)`.
   So rule 1's every-occurrence guard fails.

The 119 rules then share one head predicate, which links them all by "same definition", and
read no action. They form one 150-statement group with the repetition machinery. The dev
form-A rewrite has neither shape, which is why it reached 1.000 on the dev games. Any
description written this way would show the same failure.

**(7) The fluent-flow reading.** It is applied before rules 1–3, and it reads only `next`,
`does` and the flow of variables.
- **Variable fluent.** If a rule headed `next(F)`, with `F` a variable, passes `F` whole as
  argument i of a positive call `p(...)` to a defined relation, then `p` is a transition
  relation. Each of its rules is read as `next(t_i) :- does(t_r, t_m) & body`, where:
  - r and m are the positions of the call that receive the role and move variables of a
    positive `does(R, M)` in the bridge;
  - the `does` is omitted when there are none, and omitted when it says only "some role
    moves" (amendment 2's rule for free move variables);
  - an implied `legal(t_r, t_m)` is dropped.
- **Fixed fluent.** If a rule headed `next(c)`, with `c` ground, calls a defined relation
  `q(...)` whose arguments are all variables taken from the bridge's `does` literals, each
  rule of `q` is read as `next(c) :- does(...) & body` in the same way.
- **What it ignores.** Other conditions in the bridge (guards) are not copied into the
  transitions. Other callers of `p` / `q` do not block the reading: because the whole fluent
  flows into the relation, its meaning ("F holds after R makes M") does not depend on who
  else asks.
- **The bridge is plumbing.** It is set aside and re-attached to the group holding most of
  the relation's rules, as in amendment 2 (a).

**On the original dev games.** No original dev game has a `next(F)` rule with a bare variable
`F`. Fixed-fluent bridges calling a relation of move variables only are to be checked. The
expectation is that no original dev game changes, and a test pins it.

**Methods.** Amendment 7 on top of each alias candidate:
- `lgref_v23_r7a` = r4 (full A) + 7;
- `lgref_v23_r7b` = r5 (full A + safeguard) + 7;
- `lgref_v23_r7c` = r4n (narrow A) + 7;
- `lgref_v23_r7d` = r6k (keyword-only A) + 7.

**The new dev rewrite `guarded_successor`.** Kept in its own list; the five representation
rewrites stay as they are. It is form A, plus:
- an exact guard in every bridge, `role(R)` (every moving role is a role);
- one unused extra caller of the transition relation, `observed(after_turn(R, M), F) :-
  after(F, R, M)`, with a fresh name.

Both are plumbing (empty provenance). `rewrites.verify` checks the rewrite exact.

**Measures.**
- Consistency of V2.2 and of the eight candidates (r4, r5, r4n, r6k, r7a–d) under 17 rewrites
  on the 8 dev games, 5 seeds.
- Whether any original dev game changes.
- The comparison document is regenerated with the new rows.
- Royal Chess (inspection only) on the 597- and 669-statement descriptions.
- Homestead's removal check stays held until the design is final.

**Tests:**
- form A with a guarded bridge and an extra caller is read as transitions;
- a fixed-fluent bridge;
- a bridge whose `F` is not passed whole is not read this way;
- switching (7) off gives the base candidate;
- `guarded_successor` is exact on the dev games, and `verify` catches a broken version;
- no original dev game changes under r7a–d (against their base candidates).

---

## Amendment 8 (2026-12-11): a combined alias rule, P1 and P2

Declared after the diagnosis of Full A's costs, and before any code of this amendment. This is
the user's decision of 2026-12-11 ("look for a combined rule").

**The diagnosis.** Full A's costs come from three original aliases:
- `empty_pile` and `home` were the only link between their `terminal` and `goal` callers. Read
  through, the callers read infrastructure fluents whose links the graph cuts, which leaves a
  one-statement group.
- `discs` reads a derived relation (`tally`) that other statements also call. Read through, it
  merges the scoring rule into the counting group, and the removal check loses.

Constants, keyword versus derived literal, and the number of callers do not separate these from
the helpful read-throughs.

**The two properties.** Both are read from keywords and call structure only, never from names.
- **(P1) Ending-condition aliases.** An alias, as defined in amendment 4, whose callers are all
  statements with a `terminal` or `goal` head is kept as written: not read through, not set
  aside.
- **(P2) Shared-helper aliases.** An alias whose literal calls a derived relation that is also
  called, positively or under a connective, by some statement other than this alias's own
  definition is kept as written. A derived relation here is one defined by a rule, not only by
  facts, and not a keyword.

**Methods.** Each is Full A, with B and amendment 7:
- **`lgref_v23_c1`** = with P1;
- **`lgref_v23_c2`** = with P2;
- **`lgref_v23_c3`** = with P1 and P2.

**Acceptance.** The declared strictly-better rule against frozen V2.2, measured as before:
- 17 rewrites on the 8 dev games;
- the removal check on every changed small original game;
- Royal Chess on the 597-, 669- and 772-statement descriptions (inspection only);
- the comparison document regenerated with every row.

**Nothing is adopted.** The user chooses.

**Tests:**
- P1 keeps an alias called only by `terminal` / `goal`, and reads through one that also has
  another caller;
- P2 keeps an alias of a relation with another caller, and reads through one whose relation has
  no other caller;
- P1 and P2 decide identically on each original dev game and on every one of its 17 rewritten
  forms, wherever an alias survives the rewrite;
- switching P1 or P2 off gives `lgref_v23_r7a`.

**Clarification of P1 (2026-12-11), declared before its code.**

The declared test (P1 and P2 decide alike on the original and every rewording) failed on nim
under `share_condition`:
- the rewording names the shared call `empty_pile` as `cond_K :- empty_pile`;
- so `empty_pile`'s only caller is now an alias, and P1 no longer recognised it.

Since an alias is a name for its literal, **P1 looks through aliases**. An alias's callers are
the statements that call it directly or through a chain of aliases, with the intermediate
aliases left out. P1 keeps an alias when all of those callers have a `terminal` or `goal` head.
Nothing else changes.

---

## Adoption (2026-12-12): C3 is V2.3's design

**The user's decision of 2026-12-12.** `lgref_v23_c3` (amendment 8) is V2.3's design: r7a (full
A + B + amendment 7) plus P1 and P2. It was chosen by the strictly-better rule, on the evidence
in `results-v23-alias-variants.md` (1280f70).

**C3's evidence on the development games:**
- It is at least as good as frozen V2.2 on every measure, and clearly better on 61 cells.
- It groups all 7 small original dev games exactly as V2.2 does.
- Consistency, mean over the 8 dev games:

| rewrite family | V2.2 | C3 |
|---|---|---|
| old six | 0.964 | 0.965 |
| new five | 0.921 | 0.999 |
| development rewordings | 0.890 | 0.965 |
| guarded successor | 0.837 | 0.999 |

- Royal Chess, inspection only, approximate alignment:

| description | V2.2 | C3 |
|---|---|---|
| 597 statements | 0.881 | 0.883 |
| 669 statements | 0.746 | 0.816 |
| 772 statements | 0.767 | 0.851 |

**The other two combined candidates failed:**
- **`lgref_v23_c1`** (P1 only): othello4's removal check against V2.2 is 0/0/6, because
  `discs` is read through.
- **`lgref_v23_c2`** (P2 only): nim `inline` is clearly worse (0.957 → 0.951), and nim and
  corridor each get a one-statement group, because `empty_pile` and `home` are read through.

**Still to come before any freeze:**
1. Homestead's removal check on C3. Homestead's groups differ from V2.2's under every V2.3
   candidate (amendment 1), so its removal check enters the verdict.
2. Experiment 1 (pool metrics) on C3 for homestead.
3. A NEW blind rewording set, written by a fresh agent that has never seen groupings or V2.3's
   code, as the final check.

**Freezing V2.3 needs the user's separate approval.** There is no freeze, held-out run or
test-set run before it.

---

## Amendment 9 (2026-12-13): connected no-action pieces (F1), and an action-naming stub is not plumbing (F2)

Declared after the homestead diagnosis (`v23-homestead-diagnosis.md`, d4eebed) and before any
code of this amendment. This is the user's decision of 2026-12-13. Method:
**`lgref_v23_c3f`** = `lgref_v23_c3` plus F1 and F2. C3 stays runnable.

**(F1) No-action statements in a group must be connected.**
- After C12, each community's statements that read no action (its unkeyed remainder,
  `v2.key_level`) form one part. Under F1 that part is split into its **connected pieces** in
  the statement graph, where two statements are linked when the typed graph
  (`v2.ClauseGraph`) has any edge between them, of any type.
- Each piece is its own part of the level, and the rest of V2.2's pipeline runs unchanged
  (C13, C11′, the later rounds). That makes the re-attachment rule V2.2's own:
  - a one-statement piece is a fragment, and C11′ attaches it to the group of 2+ with the
    highest mean C7 weight;
  - ties go by V2.2's tie keys (total weight, group size, structural hash);
  - a piece of 2+ stays a group.
- V2.2 itself is unchanged: F1 is an option of `v2.identify`, off by default.

**(F2) A stub whose move is an action term is not plumbing.**
- A pass-through stub (rule 1) is set aside as plumbing only if every one of its `does`
  literals has a bare variable as its move.
- A stub whose `does` names an action (a non-variable move term) stays in the grouping as an
  ordinary statement. Its callee's view is unchanged.

**The hand-chosen choices, and the alternatives varied on dev data.**

| choice | as declared | alternatives to vary |
|---|---|---|
| connectivity | any edge of the typed graph | only edges with positive V2.2 weight (C7) |
| which parts F1 splits | the unkeyed remainder of each community | every group of the final level (after C11′) |
| what happens to a piece of 2+ | stays a group | is also re-attached through C11′ as a unit |
| re-attachment | C11′ as in V2.2 (highest mean C7 weight; V2.2's tie keys) | the group of the piece's strongest single edge |
| F2's test | every `does` move is a variable | a stub is not plumbing if ANY `does` move is a term |
| plumbing re-attachment (amendment 2 (a)), unchanged | most callee rules; tie to the lowest position | tie: keep the stub in the grouping instead |

The declared settings are measured first. The alternatives are varied on dev data in the
sweep (finish plan 3c), not chosen here.

**The removal check's coverage correction (a measure, not the method).** This is finish plan
1.3, revised; old numbers are kept beside it. For each reference rule, the two methods'
closest valid removals are compared first by **coverage**: the share of the rule's statements
(its reference sheet) that the removed group contains. Higher wins. Equal coverage falls back
to D(b)'s exactness comparison. Both the plain and the corrected tallies are reported.

**Measures.** One job at a time, through memguard and `isolated.sh`:
1. consistency of `lgref_v23_c3f` under the 17 rewrites (old six, new five, the five
   development rewordings, guarded successor) on the 8 dev games, 5 seeds;
2. the 7 small dev games' groups;
3. Royal Chess 597 / 669 / 772 (inspection only);
4. homestead's removal check re-scored from the cached references, for C3+F1+F2, V2.2 and
   V2.1, plain and with the coverage correction;
5. Experiment 1 on homestead, only if C3+F1+F2's homestead groups differ from C3's.

**Acceptance.** The strictly-better rule against frozen V2.2. Nothing is adopted without the
user. No freeze, blind set, held-out run or test-set run.

**Tests:**
- F1 on a hand-built game, where two unconnected no-action statements of one community end up
  in separate groups, each with its own rule;
- F2 on a hand-built game, where a stub naming an action stays in the grouping while a
  variable-move bridge is set aside;
- each fix mutated back (switched off) makes its test fail;
- V2.2's groups unchanged on every dev game, the option being off.

---

## Adoption (2026-12-14): C3F is V2.3

**The user's decision of 2026-12-14.** `lgref_v23_c3f` (C3 plus amendment 9's F1 and F2;
measured at 84388cc) is V2.3. The two remaining losses are disclosed. A further attempt to fix
them follows as amendment 10. C3F is kept unless that attempt is at least as good on every
measure and better on one.

**C3F's measured standing against frozen V2.2** (`results-v23-alias-variants.md`):
- **Consistency**, mean over the 8 dev games, 5 seeds:

  | | old six | new five | development rewordings | guarded successor |
  |---|---|---|---|---|
  | C3F | 0.965 | 0.999 | 0.966 | 0.999 |
  | V2.2 | 0.964 | 0.921 | 0.890 | 0.837 |

  No cell is clearly worse, and 62 are clearly better.
- **The 7 small dev games:** groups equal V2.2's.
- **Homestead:**
  - no one-statement group, no ungrouped statement, no merged rule;
  - BCubed 0.499 (V2.2 0.495).
- **Royal Chess**, inspection only, approximate alignment:

  | | 597 | 669 | 772 |
  |---|---|---|---|
  | C3F | 0.879 | 0.816 | 0.851 |
  | V2.2 | 0.881 | 0.746 | 0.767 |

- **Homestead removal check, ownership:**

  | against | plain | coverage-corrected |
  |---|---|---|
  | V2.2 | 0 / 43 / 2 | 0 / 43 / 2 |
  | V2.1 | 41 / 3 / 1 | 42 / 2 / 1 |

- **Experiment 1 on homestead:** closest interventions equal frozen V2.2's on all 4 targeted
  rules (drought 106, heating 60, raid 0, wolves 0; pool and pool + displayed groups alike).
  *Corrected 2026-12-16:* as first written, the V2.2 side was iteration 1's record
  (`runs/v22c_exp1_homestead_dev.json`). Frozen V2.2's own record now exists
  (`.agents/v23/out14/exp1_lgref_v22_homestead.json`, 927 rows, at 4ded6e7) and gives the
  same four numbers, so the statement holds for frozen V2.2.

**The disclosed losses**, both on homestead's removal check against V2.2:
- **fish:** the fish rule's `legal` statement shares the voyage group in both versions. C3F
  also puts voyage's persistence statement there, as the reference sheet does, so removing the
  group costs more collateral.
- **loan:** C3F's loan group gains the loan rule's persistence statement, again as the sheet
  does. That removal is valid but less exact than an unrelated removal, so C3F's closest
  removal for loan covers none of the loan rule.

The coverage correction as declared does not settle either.

---

## Amendment 10 (2026-12-14): an action's own statements are not all taken by families (K)

Declared after diagnosing C3F's two homestead losses, and before any code of this amendment.
This is the user's decision of 2026-12-14: attempt a design improvement, and keep C3F unless
the attempt is strictly better.

**Diagnosis of fish.** These are the fish rule's statements:
- `legal(P,fish) :- …` (#79);
- `alters(P,grain) :- does(P,fish)` (#80);
- `next(has(P,grain,M)) :- does(P,fish) & …` (#81).

All three carry the rule key (fish). But round 5's action families (amendment 6, change 1)
take #80 and #81 into cross-action families: the same canonical rule, written for several
actions. That leaves fish's key group with its `legal` alone. C11′ then attaches that single
statement to the group it shares most weight with, voyage's, through the shared conditions
`true(control(P))` and `true(built(P,boat))`. So two different actions' `legal` statements
share one group, in V2.2 and in C3F alike.

The blind reference for fish removes only `legal(P,fish)`. The group's removal therefore also
removes voyage: collateral that C3F pays more of, because it also holds voyage's persistence
statement.

**The general cause.** Family extraction can strip an action down to its `legal` alone, and
the lone `legal` is then attached to another action's group.

**Diagnosis of loan.**
- The loan rule's reference covers two actions, `borrow` and `repay`, and removes both `legal`
  statements.
- C3F's borrow group is `legal(P,borrow)`, `next(borrowed(P)) :- does(P,borrow)`, and the
  persistence statement `next(borrowed(P)) :- true(borrowed(P))` that F1 placed there, as the
  reference sheet has it. Removing it is valid, but less exact than an unrelated one-statement
  removal, so C3F's closest removal for loan covers none of the rule.
- V2.2's borrow group lacks the persistence statement. Its removal leaves borrowed's
  persistence in place, exactly as the blind reference does, so it is more exact.

This is not a misreading: the grouping is what the sheet says. The cost comes from the
measure, which charges a group for statements the blind references never remove. Per the
user's instruction, it is reported as a separate finding, not changed here.

**(K) The candidate.**
- If, after action families are taken, an action's own key group would be left with **k or
  fewer** statements while some of its statements went to families, those statements are
  withheld from their families and stay with their action. The declared value is k = 1.
- It reads only rule keys and family classes: keywords and rule shapes, no names. It is
  invariant to renaming and reordering. A family still forms if two or more members remain.

**The alternatives considered:**
- **(K, k = 2).** Varied on dev data alongside k = 1.
- **(K2) Keyed-fragment attachment.** A one-statement keyed group attaches only to a group that
  reads the same action. Not built: for fish, the groups that read `fish` are the grain
  families, so it would again merge fish into a cross-action group.
- **(K3) Enabling chains.** An action whose `legal` reads a fluent set only by another action
  joins that action's group. Not built: by the same shape it would merge fish into the
  building rule (`built(P,boat)`), contrary to every sheet with such chains.
- **Measure change for persistence statements.** Not adopted. It is reported to the user as a
  finding.

**Method.** `lgref_v23_c3fk` = C3F + K (k = 1), plus `lgref_v23_c3fk2` (k = 2) for the
variation. Both are off-by-default options of the V2.3 pipeline. C3F stays runnable.

**Acceptance.** A candidate replaces C3F only if it is at least as good as C3F on every measure
and better on one. Any trade-off goes to the user. The measures, the same battery as C3F's,
against V2.2 and against C3F:
- consistency (old six, new five, the five development rewordings, guarded successor);
- the 7 small dev games' groups;
- Royal Chess 597 / 669 / 772 (inspection only);
- homestead's removal check, plain and coverage-corrected;
- Experiment 1 on homestead, if its groups change.

**Tests:**
- a hand-built game where families would strip an action to its `legal`: the action's
  statements stay with it, with k = 1;
- with two or more statements left, families form as before;
- switching K off gives C3F's groups, as a mutation check;
- k = 2 differs from k = 1 exactly where an action keeps two statements.

### Amendment 10a (2026-12-14): corrections and decisions, recorded before the battery

The coordinator's decisions of 2026-12-14 change amendment 10 as follows:

- **Loan is not settled as "the measure".** Amendment 10 said it was. The new diagnosis (see
  the correction in `v23-homestead-diagnosis.md`):
  - borrow and repay are split at the action-key level, not by family extraction, so K
    cannot reunite them;
  - the enabling-chain shape (K3) does reunite them, exactly as the sheet's loan rule (dry
    run below).
  - Loan stays a measure finding only if no general, shape-based fix survives the checks.
- **k is varied: 1, 2 and 3.** In the grouping-only dry run, k = 3 gives the same groups as
  k = 2 on all 8 dev games, so it needs no battery of its own. k = 1 and k = 2 each get the
  full battery, and the coordinator chooses k.
- **K2 and K3 are measured, not reasoned away.** Each was built as a scratch, grouping-only
  emulation applied to C3F's groups, and dry-run on the 8 dev games:
  - **K2:** fish's `legal` joins a cross-action grain family, as predicted. Other lone
    `legal` statements are reshuffled in homestead. The 7 small games are unchanged.
  - **K3:** fish is **not** merged into the building rule, contrary to the prediction:
    `built` is set under several action keys. Loan is reunited.
  - K3 also merges othello4's passing and alternation `legal` statements into placement,
    montyhall's hiding and opening, and homestead's dog into the buying, hunt and turns
    `legal` group. Each of these is against the sheets.
  - Both go to the coordinator before anything more is run.
- **Corridor.** K (any k) changes corridor's groups: corridor's tempo family `fresh` is
  split back into its actions. Its groups and removal check go to the coordinator before any
  verdict. K cannot replace C3F if corridor gets worse on any measure.
- **The measure question** (blind references remove only `legal` statements, so a group pays
  for persistence statements the sheet assigns to the same rule) is a separate finding for
  the user. It is not changed.
- **The C3F adoption record stands.** C3F is V2.3 until something strictly better replaces
  it.

### Amendment 10b (2026-12-14): coordinator decisions on 10a, before anything new is run

- **K2 is dropped.** The dry-run evidence is in 10a: fish's `legal` joins a cross-action
  grain family, and homestead's other lone `legal` statements are reshuffled.
- **K3 is dropped as it stands.** It merges othello4's passing and alternation into
  placement, montyhall's hiding and opening, and homestead's dog into the buying, hunt and
  turns group, all against their sheets. Two small games would no longer equal V2.2, so it
  cannot pass strictly-better. It gets no battery.
- **K3t (toggle pair), declared before its dry run.** Action B's `legal` is merged with
  action A's `legal` group when all three hold:
  1. B's `legal` requires a condition C positively. C is a `true(F)` read, or a rule-defined
     relation read through its definitions, any depth, with the polarity tracked.
  2. C depends positively on a fluent F whose action-keyed `next` statements all carry the
     single key A, and A is not B.
  3. B's own effect ends C: either B sets a fluent G that C reads negatively, or F's
     persistence statement is blocked by `~does(_,B)`.

  In homestead, borrow sets `borrowed`; repay's `legal` needs `indebt` = `borrowed` and not
  `repaid`, and repay sets `repaid`.
  - It is dry-run on all 8 dev games. If it merges anything against a sheet, it is dropped,
    and loan stays a measure finding with all this evidence.
  - If it reunites loan and changes nothing else, it goes to the coordinator before any
    battery.
- **K4, declared before its dry run.** An action-keyed statement left alone in its key group
  by family extraction stays its own group: completion never attaches it to a group holding
  another action's keyed statements. Family statements are not pulled back.
  - The aim is to fix fish without touching corridor, whose tempo family is a genuine
    cross-action family that K scatters.
  - It is dry-run on all 8 dev games next to K. It gets the battery if the 7 small games stay
    equal to V2.2.
- **The battery for K (k = 1, k = 2), and for K4 if it qualifies.**
  - Corridor's removal check runs first for K.
  - If K makes corridor worse on any measure, homestead's removal check still runs, to show
    whether K fixes fish. Then the battery pauses and the trade-off is reported.
  - A K variant that makes corridor worse cannot replace C3F on its own; the user decides any
    trade-off.
  - k = 3 needs no battery, because it equals k = 2 on all 8 dev games.
- **Scratch dry runs** of K3t and K4 are post-hoc emulations applied to C3F's groups (for K4:
  the lone statement is moved out to its own group). They decide only whether a candidate is
  built properly.

### Amendment 10c (2026-12-14): coordinator decisions on 10b, before anything is run

- **K3t is built as an off-by-default option** (rule tag `toggle_pair`; method `lgref_v23_c3ft`
  = C3F + K3t). It is applied as the last step, after completion, exactly as declared in 10b
  and dry-run: B's `legal` group and A's `legal` group are merged.
- **K3t's tests:**
  - the homestead loan toggle merges;
  - a hand-built toggle merges;
  - a hand-built non-toggle (B needs F set only by A, but nothing of B ends F) must not merge;
  - a one-sided case (A sets F and B reads it, but B never clears F) must not merge;
  - a mutation check (condition 3 removed) must fail a test.
- **The full battery runs on C3F + K3t alone**, against V2.2 and C3F, so its effect can be
  attributed to it.
- **Fish variants get only corridor's and homestead's removal checks**, from the cache:
  - K at k = 1, K at k = 2, and K4;
  - each of the three combined with K3t.

  K4 is applied as declared in 10b: a lone action-keyed statement is moved out of a group
  holding another action's keyed statements, after completion. No full battery runs for any
  fish variant until the user has decided the corridor-versus-fish trade-off.

### Amendment 10d (2026-12-14): two clarifications of K3t found while writing its tests (pending the coordinator's confirmation)

10b's wording of K3t is internally inconsistent for its "blocked persistence" branch:
- `rule_keys` gives a persistence statement `next(F) :- true(F) & ~does(P,b)` the key b.
- Condition 2 ("F's action-keyed next statements all carry the single key A") then never
  holds when the blocked branch would apply.

These two clarifications resolve it:
1. **A statement sets F only if it reads an action positively.** In condition 2, a next
   statement "sets F" only when it has a `does` that is not under a negation. A statement
   that reads an action only as `~does` is a (blocked) persistence statement.
2. **The block matches B's full action term**, not only its name. "Blocked by
   `~does(_,B)`" means the negated `does` term matches B's `legal` action term (a variable
   matches anything). Without this, homestead's `next(houses(P,N)) :- … & ~does(P,build(house))`
   would count as blocked by `build(chapel)`, and chapel would be merged into house building.

With both clarifications the dry-run result is unchanged: the only merge on the 8 dev games is
repay into borrow. A hand-built test of the blocked branch now merges. These are corrections
to make the declared shape coherent, not new choices. They are flagged to the coordinator,
and K3t is measured with them.

### Amendment 10d confirmed (2026-12-15)

The coordinator confirmed both K3t clarifications of 10d. They were found by tests before any
measurement, and the dry run is unchanged by them:
- a setter must read an action positively;
- a block must match B's full action term.

### Amendment 10e (2026-12-15): loan recorded as a measure finding (coordinator's decision)

No grouping change in amendment 10's candidate set fixes loan under the current removal
measure.

The loan exactness of the closest valid removal, with the share of it that is collateral, on
homestead's removal check:

| method | removal | loan exactness | collateral |
|---|---|---|---|
| C3F + K3t | the merged loan group: borrow, repay, `indebt`, both persistence statements | 515,194 | 515,194 |
| C3F | borrow's group: its `legal`, its transition, `borrowed`'s persistence | 521,438 | 517,303 |
| V2.2 | borrow's `legal` and its transition only | 7,984 | 0 |

- **The mechanism.** The blind reference removes only the two `legal` statements (borrow
  and repay). Any group that also holds a persistence statement, such as
  `next(borrowed(P)) :- true(borrowed(P))` or `repaid`'s, changes the next state wherever
  that fluent already holds.
- **Where the collateral comes from.** It comes from the sampled states in which `borrowed`
  already holds. The reference variant, where borrowing is impossible, can never reach them.
- **Effect on the comparison.** A group that matches the sheet's loan rule (persistence
  included) therefore loses loan's comparison to a group that leaves persistence out. K3t
  reunites loan exactly as the sheet has it, and still ties C3F (0/45/0).
- **The measure question.** Whether the removal check should compare only on states the
  variant can reach is a possible measure change. It goes to the user as its own question
  (`v23-removal-measure-note.md`). It is not part of amendment 10, and nothing is changed.

### Amendment 10f (2026-12-15): K4 applies only to statements that read their action positively (coordinator's decision)

This is consistent with 10d.
- **What counts as reading the action positively.** A statement reads its action positively
  when it is a `legal` statement for it, or has a `does` for it that is not under a negation.
- **The rule.** K4 moves only such a statement. A blocked persistence statement, like
  homestead's `flock#124` (`… & ~does(P,buy(sheep)) & …`), is not moved.
- **The method.** `lgref_v23_c3f4p` (C3F + K4 as clarified), with `lgref_v23_c3f4pt` adding
  K3t. Both are off by default.
- **The check.** A dry run on homestead and corridor, and their removal checks re-scored from
  the cache. No full battery on K or K4 (the coordinator's decision).

---

## Amendment 11 (2026-12-15): a fish fix without a trade-off (the user's request), declared before code

**The user's request (2026-12-15).** Find a fix that doesn't cause a trade-off; if none is
found, leave things as they are. The target is a general, shape-based change that:
- fixes fish, and hunt and stone buying, which have the same mechanism (amendment 10a);
- loses nothing anywhere: corridor and the other small games unchanged or better, no new
  one-statement groups, no merges against a sheet.

At most about 4 candidates are tried. If none passes cleanly, C3F stays, and fish, hunt and
buying are reported as findings. A win made by a group consisting only of a `legal` statement
does not count (the shape caveat; the singleton rule stands).

**The structural difference found** (a dry-run listing of every action family on the 8 dev
games):
- Corridor's families:
  - `next(fresh(P)) :- does(P,a)`, the tempo flag: its body reads only the action;
  - `next(at(P,A)) :- does(P,a) & true(at(P,A))`: it reads the current value of its own head
    fluent.
- K withholds both of them from hold. The sheet puts the `at` family in hold's own rule
  (movement) and the `fresh` family in a cross-action rule (tempo).
- In homestead, the effect statements the sheet gives to fish, hunt and stone buying are the
  `next(has(P,R,M)) :- does(P,a) & true(has(P,R,N)) & …` families, which read their own head
  fluent's current value. The `alters(P,R) :- does(P,a)` families read only the action.

**The candidates** (each an off-by-default option on C3F):
- **11a: no cross-action attachment.** In C11′, a fragment carrying an action key (C12's key,
  before families) does not join a group of 2+ whose action-keyed statements all carry one
  single *different* action key. It joins its best remaining group by the same rule. If there
  is none with positive weight, it is an orphan as today.
- **11b: K, restricted to updates of the action's own state.** K (k = 1) withholds a family
  member from its family only if the member is a `next` statement that reads its own head
  fluent's current value: a positive `true(h(…))` with h the fluent its head sets. A family
  left with fewer than 2 members dissolves, as families always do.
- **11b′: the variation.** 11b with "reads any fluent through `true`" in place of "reads its own
  head fluent".
- **11c: 11a and 11b together**, measured only if both pass their dry runs and neither already
  passes alone.

**Checks, in order, for each candidate:**
1. A grouping-only dry run on all 8 original dev games: which groups change, against the
   sheets, and the one-statement groups.
2. Corridor's and homestead's removal checks from the cache, plain and coverage-corrected,
   against C3F and V2.2.
3. A full battery only if the candidate passes cleanly and the coordinator agrees.

---

## Amendment 12 (2026-12-15): fish, hunt and stone buying without a trade-off, declared before code

**Why.** Amendment 11's candidate 11b (K limited to own-state updates) passed its battery but
is not strictly better. Counted as statement pairs on the reference sheets (a pair is right
when the two statements share a sheet rule), it adds wrong pairs and loses right ones:
- homestead: 13 new wrong pairs, 5 right pairs lost (C3F 449 right / 542 wrong; 11b 464 / 525);
- corridor: 2 new wrong pairs, 2 right pairs lost (C3F 45 / 16; 11b 45 / 18). This was not
  seen before: corridor's removal check tied.

The user's target stands: no new wrong pair and no lost right pair on any development game
with a sheet, no loss in the removal checks, invariance within noise, Experiment 1 and Royal
Chess not worse, no new one-statement groups, no win made by a `legal`-only group.

**Diagnosis** (traced step by step through `v2.identify` on C3F and 11b). The consensus
communities are identical: K changes only the rule keys. The damage comes from three
places, none of them the targeted step itself:

1. **Homestead's stock statements follow a tie-break.** `gain` (#24), the `has` frame (#40),
   orchard's fruit update (#220) and heating's wood update (#224) are fragments for C11′:
   they have no key and no community piece. Each is tied, at its highest mean C7 weight
   (2.0; 1.0 for #24), between four or five groups of 2+: the `has`-update families. The
   secondary key (most total weight, then the largest group) sends them to the largest
   family, the grain family (#81 fish, #84 hunt, #179 raid). K dissolves that family, so the
   tie-break sends them to the next family, the coin family (#75 voyage, #197 loan): 8 new
   wrong pairs. Their weight to each other (2.0) equals their weight to those groups.
2. **K fires on a key group that holds only a blocked persistence statement.** The key
   (buy, no subject) holds `alters` (#111, in a family), the coin payment (#112, in a family
   with festival's #185) and the flock frame #124 (`… & ~does(P,buy(sheep)) & …`), which is
   keyed only through a negated `does`. With #124 the only statement left, K withholds
   #112, so #112 and #124 form a 2-statement group. C13 then moves the `wolves` and `lambs`
   helpers (#120, #122) to their one keyed caller, #124: 5 new wrong pairs, 5 right pairs
   lost. In C3F, #124 is a one-statement key group that C11′ attaches to the sheep group,
   as the sheet has it.
3. **Corridor: K splits a family that C3F already places right.** Hold's key group is left
   with `legal(P,hold)` (#12) alone, so K withholds `next(at(P,A)) :- does(P,hold) &
   true(at(P,A))` (#31). The `at` family dissolves and wait's member (#32) joins wait's
   tempo statements. In C3F, C11′ already attaches #12 to the `at` family, which reads
   `hold`: hold's lone statement was not misplaced.

Fish, hunt and stone buying differ from corridor's hold in exactly this: in C3F their lone
`legal` statement lands in a group where no statement reads that action (voyage's group;
the turns-and-`legal` group).

**The candidates** (each an off-by-default option on C3F; tags in `v23.py`):

- **12a, checked K (`k_checked`).** 11b's K, applied only to an action key that needs it.
  First C3F's grouping is computed. For each key that K would act on (some of its statements
  went to families and 1 to k are left), K applies only if one of the statements left is,
  in C3F's grouping, in a group where no other statement reads that action (a `legal`
  statement for it, or a `does` of it). Then the grouping is recomputed with K (11b's
  own-state form) for those keys only. The consensus communities are reused, not rerun.
- **12b, unkeyed fragment pooling (`pool_unkeyed`).** A C11′ step before attachment. An
  unkeyed fragment (no C12 key and no family) whose highest mean C7 weight to another
  unkeyed fragment is positive and at least its highest weight to any group of 2+ is
  pooled. Each pooled fragment joins the pooled fragments at its highest positive weight,
  and the connected components become groups. A pooled fragment with no positive pooled
  partner is attached as before. Every decision is made at once, so no order matters. This
  generalises C11′'s orphan step: today fragments join each other only when they have
  weight 0 to every group.
- **12c, both (`k_checked` + `pool_unkeyed`).** The main candidate.

**Variations** (all dry-run on the 8 dev games, grouping and pairs):
- K's floor k = 1 and k = 2;
- own-state updates only (11b) and any fluent read (11b′);
- K's floor counting only statements that read the action positively (as 10d and 10f do);
- 12a's "reads the action" counting positive reads only;
- K without the own-state restriction (amendment 10's K) under 12a + 12b;
- 12b's threshold "at least" against "strictly more";
- 12b over all fragments, keyed ones included, against unkeyed ones only.

**Scratch dry runs made during the diagnosis.** As in 10a, the diagnosis used scratch
emulations (monkeypatched `v2` steps; `.agents/v23/diag12/try12.py`), on the 8 dev games,
grouping and pairs only. New wrong pairs / right pairs lost against C3F, summed over the 8
games (homestead and corridor are the only games with any):

| candidate | corridor | homestead | total |
|---|---|---|---|
| 11b | 2 / 2 | 13 / 5 | 15 / 7 |
| 12a alone | 0 / 0 | 8 / 0 | 8 / 0 |
| 12b alone | 0 / 0 | 0 / 0 (12 wrong pairs removed) | 0 / 0 |
| **12c** | 0 / 0 | **0 / 0** (12 right pairs gained, 24 wrong removed) | **0 / 0** |
| 12c, k = 2; 11b′; positive-only floor; positive-only reads | equal to 12c | equal to 12c | 0 / 0 |
| 12c without the own-state restriction | 0 / 0 | 4 / 0 | 4 / 0 |
| 12c with 12b over all fragments | 0 / 0 | 0 / 0 | 0 / 0 |
| 12b over all fragments, alone | 0 / 0 | 4 / 3 | 4 / 3 |
| 12c with 12b "strictly more" | 0 / 0 | 8 / 0 | 8 / 0 |
| 11b + positive-only floor + 12b (no check) | 2 / 2 | 0 / 0 | 2 / 2 |

- 12c's homestead groups: fish (#79, #81), hunt (#82, #84) and stone buying (#107, #114)
  each become a `legal` with its effect; raid gets its grain gain back (#179); voyage gets
  its stone gain back (#76); the stock statements (#24, #40, #220, #224) become their own
  group; the two `noop` legal statements (#39, #211) stay together without the stray `legal`
  statements. No one-statement group anywhere. 12a's K fires only on homestead, for fish,
  hunt and (buy, stone).
- 12c changes exactly one other game: nim, where 12b pools the five `succ` facts (no sheet
  rule) into their own group instead of the taking group. No sheet pair changes.
- The variations that equal 12c are not separate candidates: the simplest form (k = 1,
  own-state, no positive-only refinements) is declared. 12b is kept to unkeyed fragments,
  which is clean alone; over all fragments it pools stray `legal` statements.

**Checks, in order** (the dry runs are repeated with the real code first and must equal the
scratch ones):
1. Grouping-only dry run and pair counts on the 8 dev games, for 12a, 12b and 12c.
2. Cached removal checks, plain and coverage-corrected, against C3F and V2.2: corridor,
   othello4 and nim (12b changes nim's groups), then homestead. 12c and 12b are run, so 12c's
   effect can be split.
3. The full battery (invariance on the 8 dev games, Royal Chess 597 / 669 / 772, Experiment 1
   on homestead) for 12c only if it passes 1 and 2 cleanly, and only after the main session
   agrees.

**Tests:** a hand-built game where K fires only when the lone `legal` sits with no reader of
its action; one where it does not fire (corridor's shape); a hand-built pool of unkeyed
fragments tied with groups; a keyed fragment never pooled; homestead's groups as above;
corridor equal to C3F; the other small games equal to C3F (nim: equal except the `succ`
group); mutation checks (the reader check off, the pool off) fail tests.

### Amendment 12, results of checks 1 and 2 (2026-12-15)

**Check 1, with the real code** (commit 92879ee; `.agents/v23/diag12/pairs_real.py`): equal to
the scratch dry runs above. Sheet pairs, right / wrong, and against C3F new wrong / right lost:

| game | C3F | 12a | 12b | 12c |
|---|---|---|---|---|
| homestead | 449 / 542 | 461 / 523; 8 / 0 | 449 / 530; 0 / 0 | **461 / 518; 0 / 0** |
| corridor | 45 / 16 | same groups | same groups | same groups |
| nim | 7 / 1 | same groups | 7 / 1; 0 / 0 (`succ` facts apart) | 7 / 1; 0 / 0 (`succ` facts apart) |
| tictactoe, breakthrough5, othello4, dropthree, montyhall | — | same groups | same groups | same groups |

No one-statement group is added anywhere (homestead 0, montyhall keeps its 1).

**Check 2, cached removal checks** (`.agents/v23/out15/a12_<game>.json`), wins / ties / losses,
plain and coverage-corrected, with the validity of the displayed-group removals:

| game | 12c vs C3F | 12c vs V2.2 | 12b vs C3F | validity 12c / 12b / C3F |
|---|---|---|---|---|
| corridor | 0/6/0, 0/6/0 | 0/6/0, 0/6/0 | 0/6/0 | 4/10, 4/10, 4/10 |
| othello4 | 0/6/0, 0/6/0 | 0/6/0, 0/6/0 | 0/6/0 | 3/9, 3/9, 3/9 |
| nim | 0/3/0, 0/3/0 | 0/3/0, 0/3/0 | 0/3/0 | **1/7**, 1/7, 1/6 |
| homestead | **3/42/0, 4/41/0** | 3/41/1, 4/40/1 | 0/45/0 | 37/57, 35/56, 35/55 |

- Homestead's wins against C3F: buying (closest exactness 29,007 → 0), fish (14,942 → 0) and
  hunt (1,795 → 0); with the coverage correction also raid (its grain gain is back).
- Against V2.2, 12c wins buying, fish and hunt and still loses loan (7,984 against 29,576):
  amendment 10e's measure finding, unchanged from C3F (C3F against V2.2: 0/43/2, losing fish
  and loan).
- No win is made by a `legal`-only group: the winning groups are `legal` + effect pairs.
- **Nim's validity rate** goes from 1 of 6 to 1 of 7: the `succ` facts' own group is a new
  displayed group whose removal leaves an invalid game. The number of valid removals is the
  same and no comparison changes. Flagged to the coordinator as the one possible cost.

Check 3 (the full battery) waits for the coordinator.

### Amendment 12a′ (2026-12-15): removing nim's validity cost, declared before code (coordinator's request)

**Diagnosis.** 12b forms a pooled group on exactly two dev games:
- homestead: {#24 `gain`, #40, #220, #224}. Invalid when removed ("red has no legal move"),
  exactly like C3F's group that held them (with the grain family), so homestead's validity
  is not hurt (35/55 → 37/57).
- nim: the five `succ` facts. Its removal is **empty**: every `succ` fact is called by
  statements outside the group (`positive`, the pile update), so the ownership split protects
  all of them and removes nothing. An empty removal counts as invalid. So the cost is not
  that the game breaks; the group owns nothing.

The coordinator's idea, "never pool a fragment that is a bare fact", is tested but has to pass
the equivalent rewrite in which every non-keyword ground fact is written as a rule with a
trivially true body. Three forms of it, each on all dev games: `p(…) :- t_k` with a fresh fact
`t_k` per fact; `p(…) :- distinct(a_k, b_k)` with fresh constants; and one shared fact
`p(…) :- t` (`.agents/v23/diag12/try12b.py`, `nimrw.py`).

**The variations of 12b** (each with 12a, i.e. variations of 12c):
- **12d: a pooled group must own something (`pool_owns`).** A pooled component is dropped,
  and its fragments attached as before, when every member is called from outside the
  component, directly or through another member (the dependency closure the ownership split
  uses to protect statements). Such a group can only give an empty removal.
- **12e: static table entries are never pooled (`pool_static`).** A fragment whose head is
  ground and whose predicate is static (no definition reads a fluent or an action, at any
  depth) is not pooled.
- **12c with "bare facts are never pooled"** (the coordinator's idea, as stated).

**Scratch dry runs** (diagnosis; the real code must repeat them):
- All three give nim exactly C3F's groups and leave every other dev game's groups equal to
  12c's: 0 new wrong / 0 right lost everywhere, no one-statement group added.
- Under the facts-as-rules rewrite (all three forms), 12d and 12e still give nim C3F's
  groups. **"Bare facts" does not:** written as rules, the `succ` table is pooled again. It is
  therefore not invariant and is dropped.
- Homestead under the rewrite: 12c, 12d and 12e all keep 12c's improvement over C3F
  (+12 right, −24 wrong pairs against C3F rewritten the same way).

**Declared choice.** 12d is the primary candidate: it states the reason a group is
unremovable (it owns nothing) without reading the statement's form. 12e is its alternative.
Both are implemented and tested. Each goes through check 2 (cached removal checks on
corridor, othello4, nim and homestead). The full battery runs on one final method (the
coordinator's go): 12d if it equals 12c except on nim and loses nothing, otherwise 12c.

### Amendment 12a′, results of checks 1 and 2 (2026-12-15)

**Check 1, real code** (commit 7f475e5): equal to the scratch runs. 12d and 12e give nim
exactly C3F's groups and every other dev game exactly 12c's groups. Against C3F: 0 new wrong
pairs and 0 right pairs lost on all 8 dev games; homestead 461 right / 518 wrong (C3F
449 / 542); no one-statement group added. Under the facts-as-rules rewrite (three forms),
nim stays equal to C3F for both (tests pin it).

**Check 2, cached removal checks** (`.agents/v23/out15/a12d_<game>.json`), plain and
coverage-corrected; 12d and 12e are identical:

| game | vs C3F | vs V2.2 | validity (C3F) |
|---|---|---|---|
| corridor | 0/6/0, 0/6/0 | 0/6/0, 0/6/0 | 4/10 (4/10) |
| othello4 | 0/6/0, 0/6/0 | 0/6/0, 0/6/0 | 3/9 (3/9) |
| nim | 0/3/0, 0/3/0 | 0/3/0, 0/3/0 | **1/6 (1/6)** |
| homestead | 3/42/0, 4/41/0 | 3/41/1, 4/40/1 | 37/57 (35/55) |

The other four small games have C3F's groups, so their removals are C3F's. Nim's validity
cost is gone. **Final candidate: 12d** (`lgref_v23_c3f12d`), the declared primary. Its full
battery runs with the coordinator's go (`.agents/v23/run12d_battery.sh`, `out16`).

### Amendment 12a″ (2026-12-16): 12d's one invariance loss, declared before code

**The finding.** 12d's battery (`out16`): invariance against C3F is 3 clearly better / 132
within noise / **1 clearly worse**: corridor under `case_split` (consistency 0.8825 → 0.8778).
Against V2.2: 63 better / 72 noise / 1 worse (the same cell). Royal Chess 597 / 669 / 772:
equal to 11b's, with one more one-category group on 597.

**Diagnosis.** On the rewritten corridor, C3F's completion puts `legal(P,hold)` in the big
group of step `legal` statements instead of with the `at` family. 12a's check sees no reader of
`hold` there, so K fires, and it does on the rewrite exactly what 11b does on the original:
it splits the `at` family and sends wait's `at` statement to the tempo statements. On the
sheet this is a wash on the rewrite (47 right / 19 wrong for both C3F and 12d, 3 right pairs
traded), but the grouping is less consistent with the original. 12a's check depends on
C3F's grouping, which a rewrite can move.

The `at` family members are not state updates: `next(at(P,A)) :- does(P,hold) &
true(at(P,A))` keeps `at` as it is under the action. Its head is exactly a `true(…)` term it
reads. Homestead's withheld statements (fish's, hunt's and stone buying's gains) change the
value they read.

**Candidates** (variations of 12d; pooling as in 12d):
- **12f: K withholds only statements that change their own state.** 11b's condition ("a
  `next` with a positive `true(h(…))` of its own head fluent h") plus: the head term is not
  identical to any `true(…)` term the statement reads. Persistence under an action is never
  withheld. 12a's check is kept.
- **12g: 12f without 12a's check, with K's floor counting only statements that read the
  action positively** (a `legal` for it, or a `does` not under a negation; 10d and 10f's
  notion). Point 2 of the amendment 12 diagnosis (the blocked flock frame #124) is then
  handled by the floor instead of by the check. A single pass: no dependence on another
  grouping.

**Scratch dry runs** (diagnosis; `.agents/v23/diag12/try12g.py`, `try12h.py`, `h_check.py`,
`h_same.py`):
- both give exactly 12d's groups on all 8 dev games (homestead included), so the pair table,
  removal checks and Experiment 1 are 12d's;
- on corridor rewritten by `case_split`, `unfold_cases`, `implied_legal`, `keyword_reads`
  and `share_condition`, both give exactly C3F's groups (12d differs on `case_split`);
- 12f's refinement alone on 11b removes 11b's corridor loss, but not its homestead losses.

**Checks:** real-code dry run equal to the above; the invariance battery for both (8 dev
games, the 17 rewrites, 5 seeds, against C3F and V2.2) after Experiment 1 ends; Royal Chess
for the chosen one. The final method is the one with no invariance loss; if both have none,
12g (simpler: one pass).

### Amendment 12, final results (2026-12-16)

**Batteries** (`.agents/v23/out16`, run in `.agents/v23/try12m` = the measurement tree with
this branch merged, so the blind rewrites of #535 are present; scorers `compare_c3f12d.py`,
`compare_c3f12fg.py`, `exp1_c3f12d.py`, `royal_c3f12d.py`, `royal_c3f12fg.py`):

| | 12d | 12f | 12g |
|---|---|---|---|
| invariance vs C3F (worse / better / noise) | 1 / 3 / 132 (corridor `case_split`) | **0 / 3 / 133** | 0 / 4 / 132 |
| invariance vs V2.2 | 1 / 63 / 72 | **0 / 63 / 73** | 0 / 63 / 73 |
| Royal 597 alignment, one-category, groups | 0.879, 51, 75 | **0.879, 51, 75** | 0.876, 51, 75 |
| Royal 669 | 0.816, 37, 64 | **0.816, 37, 64** | 0.813, 37, 64 |
| Royal 772 | 0.851, 41, 68 | **0.851, 41, 68** | 0.848, 41, 68 |

C3F on Royal: 0.879 / 50 / 74, 0.816 / 37 / 64, 0.851 / 41 / 68; no one-statement group for
any method. 12g, without the reader check, fires K on Royal Chess's queen statements (the
`queen_form` and `queen_royal` updates move): its alignment is 0.003 lower on all three
descriptions. **12f is the final candidate** (a departure from the declared tie-break "12g if
both have no invariance loss", forced by the Royal check of the brief).

**Experiment 1 on homestead** (12d's run; 12f and 12d have identical homestead groups, a
test pins it): identical to C3F on every targeted change, both scopes (pool, pool + groups).

12f's pair table, removal checks and validity are 12d's (identical groups on all 8 dev games):
0 new wrong / 0 right lost everywhere; homestead removal check 3/42/0 (4/41/0) against C3F
(buying, fish, hunt; raid with the coverage correction), against V2.2 3/41/1 (4/40/1, loan);
validity nim 1/6, homestead 37/57 (C3F 35/55), the other games as C3F.

### Amendment 12, Royal Chess by category pairs (2026-12-16; inspection only, never tuning)

The Royal scorer now also counts statement pairs against the page categories
(`.agents/v23/royal_pairs.py`; right / wrong):

| description | C3F | 12b alone | 12f |
|---|---|---|---|
| 597 | 3356 / 573 | 3343 / 570 | 3349 / 573 |
| 669 | 4576 / 1907 | 4516 / 1907 | 4576 / 1907 |
| 772 | 7048 / 1555 | 7048 / 1555 | 7048 / 1555 |

**The 597 difference (12f: 7 right pairs fewer, no wrong pair more) comes from pooling (12b)
alone.** K's check fires on no Royal key; 12a alone gives C3F's groups. The ownership check
(12d) already removes 12b's other Royal pool (the `enemy_can_reach` clauses, which own
nothing), which is why 12f loses less than 12b alone. The remaining pool is
`next(boulder_at(intersection)) :- true(boulder_at(intersection)) & ~…` with
`center_crossing_blocked(…) :- true(boulder_at(intersection)) & …`. Their mutual weight is 4.0,
against 1.0 to their best groups: `next(boulder_at(…))` has one best group (the two
`boulder_moved_this_turn` rules), and `center_crossing_blocked` is tied between the king group
and the four `center_diag_pair` facts. C3F put each into a different Boulder group, so pooling
them makes a right pair but splits two 5-statement Boulder groups into 4 + 4 + 2.

**Not a general flaw:** this is 12b's declared behaviour (fragments clearly closer to each
other than to any group form their own group), on a pair the categories call right. The
group owns something (the `next` statement is called by nothing), so it is not nim's pattern.
The rules that would leave it alone without reading Royal were already measured on the dev
games and fail there:
- "strictly closer" is not enough, since the weight here is strictly higher;
- "pool only fragments tied between groups" loses homestead's `gain` (#24), which has a single
  best group at the same weight as its fragment partner (2 new wrong pairs, 1 right lost);
- "a component joins its best group as a whole" sends homestead's stock statements back to a
  `has` family: measured, their component's best group is the coin family (#75, #197)
  (`.agents/v23/diag12/comp_join.py`).

It is reported as the remaining trade-off: Royal 597, 7 right pairs fewer (0.2 % of 3356),
with no wrong pair more; 669 and 772 identical.

### Amendment 12a‴ (2026-12-16): Royal 597 without its trade-off, declared before code (user's decision: a quick attempt, otherwise adopt 12f)

**12h (the coordinator's first idea): frame statements are never pooled.** A frame statement is
a `next` whose head equals a `true(…)` term it reads (12f's test). Scratch dry run
(`.agents/v23/diag12/try12h_frame.py`): it fails on homestead. The `has` frame (#40,
`next(has(P,R,N)) :- true(has(P,R,N)) & ~alters(P,R)`) is a frame statement in the stock pool.
Taken out, it follows the tie-break into the coin family: 2 new wrong pairs (#40–#75,
#40–#197) and 1 right pair lost (#24–#40). Dropped.

**12i (the one alternative): a frame statement stays with what ends it.** A frame fragment is
not pooled when everything that ends or rewrites its fluent lies in one group of 2+. That means
the definitions of the relations it reads under negation, and the other (non-frame) `next`
statements writing its fluent. It is then attached as before; a pool left without partners
dissolves, as in 12b. This is the reading of 10d / K3t: a blocked persistence statement
belongs with its blocker.
- Royal 597's `next(boulder_at(intersection)) :- … & ~boulder_moved_this_turn` is ended only by
  the two `boulder_moved_this_turn` rules, which share one group. It stays out of the pool, so
  `center_crossing_blocked` has no partner, and both are placed as in C3F.
- Homestead's #40 is ended by `alters` clauses in many groups, so it is pooled as in 12f.

Scratch dry runs (`try12i.py`, `i_check.py`, `i_rw.py`, `royal_12i.py`):
- 12i gives exactly 12f's groups on all 8 dev games, and under all three facts-as-rules forms;
- on Royal Chess, 12i equals C3F by category pairs: 597 3356 / 573, 669 4576 / 1907,
  772 7048 / 1555.

**Method:** `lgref_v23_c3f12i` = 12f + `pool_frame_ender`. Then the real-code dry run, tests
with a mutation check, the 4 test files, then the battery (invariance vs C3F and V2.2, Royal by
alignment and pairs, Experiment 1, reused only if homestead's groups are identical to 12f's).

### Amendment 12a‴, results (2026-12-16): 12i is the final candidate

- **Real-code dry run:** 12i gives exactly 12f's groups on all 8 dev games, and under the
  three facts-as-rules forms (tests pin both). So 12f's pair table, removal checks, validity
  and Experiment 1 apply unchanged: 0 new wrong / 0 right lost against C3F everywhere;
  homestead 3/42/0 (4/41/0) against C3F; nim validity 1/6.
- **Tests:** test_lgref_v23, _v22, _v2 and test_paper_a_methods: 468 passed. Mutation (the
  stay set off) fails the hand-built pool test.
- **Invariance** (`.agents/v23/out16/c3f12i_*.json`): against C3F 0 clearly worse / 3 clearly
  better / 133 within noise; against V2.2 0 / 63 / 73. Identical to 12f.
- **Royal Chess** (`out16/royal_i.log`), alignment / one-category / groups / category pairs:
  597 0.879 / 50 / 74 / 3356 right, 573 wrong; 669 0.816 / 37 / 64 / 4576, 1907; 772 0.851 /
  41 / 68 / 7048, 1555. These equal C3F exactly, so 12f's 597 trade-off is gone.
- **Experiment 1:** 12d's run applies, since homestead's groups are identical (tests pin
  12d = 12f = 12i on homestead). It is identical to C3F on every targeted change.

**12i (`lgref_v23_c3f12i`) is the final candidate:** no new wrong pair and no lost right
pair on any dev game, no removal-check loss against C3F, invariance within noise or better,
Royal and Experiment 1 equal to C3F. It also wins buying, fish and hunt on homestead (raid
with the coverage correction). Against V2.2 it keeps only loan's loss, amendment 10e's
measure finding.

---

## Adoption record (2026-12-16): 12i is V2.3, replacing C3F — SUPERSEDED by 12j (user decision 2026-12-19, after the 18-game final run; see "Adoption record (2026-12-19)" at the end)

**The user's instructions:**
- standing: "if strictly better, adopt ... as V2.3";
- 2026-12-16, after 12f's Royal 597 trade-off was reported: "If you can make a variant of 12f
  that doesn't cause that tradeoff, do so quickly. If you think time constraints are too
  tight, you can adopt it."

**The evidence**, verified by the coordinator against the scored records:
- Royal Chess 597, 669 and 772: identical to C3F by category pairs (597 3356 right / 573 wrong;
  669 4576 / 1907; 772 7048 / 1555) and by alignment.
- All 8 development games: 0 new wrong pairs and 0 right pairs lost against C3F on the reference
  sheets; homestead 461 right / 518 wrong (C3F 449 / 542).
- Invariance (8 dev games, 17 rewrites, 5 seeds): against C3F 0 clearly worse / 3 clearly
  better / 133 within noise; against V2.2 0 / 63 / 73.
- Homestead's removal check against C3F: 3 wins / 42 ties / 0 losses (4 / 41 / 0 with the
  coverage correction): buying, fish and hunt, plus raid with the correction. No win is made
  by a `legal`-only group, and no one-statement group is added.
- Experiment 1 on homestead: identical to C3F on every targeted change. The run is 12d's,
  reused because homestead's groups are identical under 12d, 12f and 12i (pinned by
  `test_12fg_equal_12d_on_the_dev_games` and `test_12i_equals_12f_on_the_dev_games`).

**C3F is superseded.** V2.3 is `lgref_v23_c3f12i` (`v23.RULES_C3F12I`): C3F + 12a (checked K)
+ 12b (unkeyed fragment pooling) + 12d (a pooled group must own something) + 12f (only state
changes are withheld) + 12i (a frame statement whose enders share one group stays out of the
pool). C3F stays runnable for the record.

**The disclosed remaining loss against V2.2:** loan, in homestead's removal check (V2.2's
closest exactness 7,984 against 29,576). This is amendment 10e's measure finding, unchanged
from C3F: the blind references remove only `legal` statements, so a group that also holds
loan's persistence statements is charged for them. C3F's other loss against V2.2, fish, is
gone.

**Follow-ons, run with `lgref_v23_c3f12i`:** the second removal analysis on reachable
positions (`.agents/v23/out13`), then the primary Experiment 1 on the 8 dev games
(`.agents/v23/out14`).

### V2.3 (12i) follow-ons, results (2026-12-16)

**Second removal analysis, on positions the reference variant can reach**
(`.agents/v23/out13/reach12i_<game>.json`; scorer `.agents/v23/score_reach12i.py`):
- Every unrestricted recomputation equals its stored exactness: 0 mismatches on all 8 games.
- Rows are cached by removal text, so only 9 new homestead removals were evaluated (399
  reused), in 20 minutes.
- On the seven small games, 12i ties C3F and frozen V2.2 everywhere, in both analyses (static
  and sampled).
- Homestead, wins / ties / losses of 12i, plain then coverage-corrected:

| against | primary analysis (full positions) | second analysis, static | second analysis, sampled |
|---|---|---|---|
| C3F | 3/42/0, 4/41/0 | 4/41/0, 5/40/0 | 4/41/0, 5/40/0 |
| V2.2 | 3/41/1, 4/40/1 | 4/41/0, 6/39/0 | 4/41/0, 6/39/0 |
| V2.1 | 41/3/1, 42/2/1 | 41/4/0, 42/2/1 | 41/4/0, 42/2/1 |
| V0 | 44/0/1, 43/0/2 | 44/1/0, 43/1/1 | 44/1/0, 43/1/1 |

- On reachable positions, loan's loss to V2.2 disappears (tie), as amendment 10e predicted.
- Voyage becomes a win: closest exactness 0 against 755 for both C3F and V2.2.
- Buying, fish and hunt stay wins.

**Primary Experiment 1 on the 8 dev games** (`.agents/v23/out14/exp1_lgref_v23_c3f12i_<game>.json`;
scorer `.agents/v23/score_exp1_12i.py`):
- Per targeted change, the closest valid intervention compared by exactness, wins / ties /
  losses of 12i, pool only and pool + displayed groups, over the 17 targeted changes:
  - against V0, 17/0/0 both scopes;
  - against V2.1, 0/17/0;
  - against V2.2, 0/17/0;
  - against C3F (homestead only, out10), 0/4/0.
- Dropthree and montyhall have no reference variants (no rows), as for every version.
- V2.2's breakthrough5 run was redone: the first attempt (2026-12-15 22:57) was stopped by the
  memory watchdog (a pool worker, swap growth), not a bug. Its log is kept as
  `exp1_lgref_v22_breakthrough5.failed_watchdog_2026-12-15.log`.

### V2.3 (12i): Experiment 1's second analysis, the 10-closest window (2026-12-16)

**Amendment (one line):** for each version and targeted change, the 10 interventions closest
under the primary measure (by exactness, all valid non-empty rows of the version's primary
Experiment 1 record) are re-scored on reachable positions with `lgref.bench.exp1_reach`; the
best of the 10 is reported, and a change whose best is the 10th is widened to 20.

- **Records:**
  - V0 (`random_matched`), V2.1, frozen V2.2 and V2.3 = 12i: from `.agents/v23/out14`, on the
    6 dev games with targeted changes (dropthree and montyhall have none);
  - C3F: homestead only, from `.agents/v23/out10`;
  - output in `.agents/v23/out17/win_<method>_<game>.json`; scorer `.agents/v23/score_window.py`.
- **Checks:** every rebuilt intervention's unrestricted comparison equals its stored exactness
  (0 mismatches). No change was widened: the best was rank 1 for every version and change, in
  both reachable analyses.
- **Results, wins / ties / losses of 12i over the 17 targeted changes** (identical for the
  static-or-exact reachable analysis and the sampled one):

| 12i against | result |
|---|---|
| V0 | 17 / 0 / 0 |
| V2.1 | 0 / 17 / 0 |
| frozen V2.2 | 0 / 17 / 0 |
| C3F (homestead) | 0 / 4 / 0 |

- **Homestead's best values on reachable positions:**
  - exact or static: drought 106, heating 60, raid 0, wolves 0;
  - sampled: drought 26, heating 8, raid 0, wolves 0;
  - the same for V2.1, V2.2, C3F and 12i. V0 is higher on every change.

---

## Note (2026-12-19): montyhall's numbers in this document predate #565

Every montyhall number above was measured before #565 made percepts (`sees`) part of
behaviour. They are left as written. On the final measurement code (3c0d3f6), montyhall's
removal-check exactness includes percept atoms. The difference was proven to be the percept
atoms alone: re-evaluated with percepts removed, all 22 shared rows match the old rows
(`tools/codecheck/README.md`). Montyhall's final numbers are those of `final-run-results.md`.

## Departure (2026-12-19, #615): the removal check's main measure is "touching"

The strictly-better rule's removal-check part changed at the user's decision. Per rule, only
removals that touch the rule count; a version with a match beats one with none; two matches
compare by exactness.
- **Variations:** touching_cov replaces coverage-corrected D(b) as the variation; D(b) is
  reported for reference.
- **When:** chosen after the V2.3 dev results, before the freeze, and before any held-out or
  test grouping. See protocol.md, Departures, and #613 for the reason.
- **Earlier records:** every D(b) number in this declaration stays as written and is D(b).
  Margins quoted from D(b) are not margins under the main measure.

## Amendment 12a⁗ (2026-12-19, #612): 12j, a pooled component needs a tie-placed member

**The loss.** The final run showed V2.3 (12i) losing to C3F on light_cycles_3p: 6 lost right
pairs and 4 invariance cells. The cause is pooling (12b), which pools
`crash(P) :- target(P,X,Y) & target(Q,X,Y) & distinct(P,Q)` with
`next(at(P,X,Y)) :- target(P,X,Y) & ~crash(P)` and so takes them out of C3F's crashing and
moving groups.

**The rule (12j).** A pooled component is kept only if at least one member's placement is a
tie. Otherwise its members are attached by C11′, exactly as without pooling.
- *Tie:* the relative gap between the member's best and runner-up mean C7 weight to the groups
  of 2+ is at most ε.
- *Why it is general:* 12b exists to rescue fragments whose placement a tie-break decides
  (amendment 12). A component with no tie-placed member is not that case. The rule reads only
  weights and ties on the statement graph, never names, and is not written around any game.

**The proof, declared before code:**
- (i) The guard only removes components; it never creates one.
- (ii) A removed component's members get the same attachment as without pooling.
- (iii) On the 18 dev games and Royal (597, 669, 772, 776), it removes exactly one
  original-description component, light_cycles_3p's {#33, #34}. 12j's groups there equal C3F's,
  asserted by a test.
- (iv) Every other dev game keeps 12i's groups (tested).

**ε.** The static listing (`.agents/i612`) covered the 18 dev games and Royal 776, the original
and 17 rewrites, 5 seeds each: 66 distinct components.
- Every guard decision is the same for any ε in [0, 0.0625).
- The first flip is at 0.0625 (race_dice, case_split and duplicate).
- light_cycles_3p's component needs ε < 0.40.
- **ε = 0.03**, the middle of the constant interval, so a tie still means a tie under rounding.
  Its decisions equal ε = 0's on all 66 components.
- "A majority of members tied" differs from "at least one" on a single component (homestead
  duplicate, seed 3). "At least one" is kept.

**Rewrites.** Besides light_cycles_3p, the guard blocks components that exist only under
rewrites, never on the original description:
- homestead, duplicate (seeds 0, 1, 2, 4);
- race_dice, 5 rewrites;
- Royal 776, case_split (seeds 0–1) and keyword_reads.

The invariance rerun is the test (coordinator's condition): no invariance cell of 12j may be
clearly worse than 12i's.

**Not addressed.** kriegtictactoe's unfold_cases pools are tied, so 12j keeps them. That
cell (0.8190 against C3F's 0.8211) goes to the user as a trade-off.

**Experiment 1 for 12j (coordinator's decision, 2026-12-19).** 12j's groupings equal 12i's on
all 7 games with targeted variants. This is asserted when the records are assembled and tested
by `test_12j_equals_12i_on_every_other_dev_game`. So 12i's Experiment 1 records from the final
run are reused under 12j's name instead of being rerun.

**12j against 12i: a disclosed development observation (2026-12-19).** The coordinator chose 12j
as the candidate (option (a)). The goal was strictly better than C3F and V2.2 on light_cycles_3p.
12j meets it: there it equals C3F in every invariance cell and every pair, and against V2.2 it has
7 cells better, 10 in noise and 0 worse.
Against 12i, 12j is a trade on light_cycles_3p, and only there (the other 17 dev games give the
same groups). Removal check under touching (#615): 0/4/2.

| part | 12j vs 12i on light_cycles_3p |
|---|---|
| invariance, better (4) | case_split 0.7160 vs 0.6894; inline 0.9322 vs 0.9119; share_condition 0.9631 vs 0.9413; unfold_cases 0.9181 vs 0.8741 |
| invariance, worse (2) | duplicate 0.8493 vs 0.8564; successor_block 0.9353 vs 0.9433 (identical over the 5 seeds) |
| pairs | 6 right gained, 1 right lost, 2 new wrong |
| removal, touching | crashing and moving lost, 4 rules tied |

Why the two rules are lost: 12i's pool {#33, #34} is a small group that touches both rules.

Elsewhere 12j is unchanged from 12i:
- homestead: only its duplicate cell changes, and it is noise;
- race_dice: 5 cells change, all noise.

Scores: `runs/final_12j/`, the official touching scorer on the final run's records plus 12j's runs
(`.agents/final12j`).

## Adoption record (2026-12-19): 12j is V2.3, replacing 12i

**User decision, 2026-12-19, after the 18-game final run.** 12j (`lgref_v23_c3f12j`,
`v23.RULES_C3F12J`, amendment 12a⁗) is V2.3. It is the version frozen for the held-out and test
runs, and it supersedes 12i's adoption record of 2026-12-16. Scores are in `runs/final_12j/`,
from the official touching scorer.

**Verdict on the 18 dev games:**
- **Against frozen V2.2:** strictly better on 14 games; loses on homestead, kriegtictactoe,
  kriegmnk_5_5_4 and race_dice.
- **Against C3F:** strictly better on homestead, equal on 16, loses on kriegtictactoe.
- **Removal totals under touching** (wins/ties/losses): against V2.2 5/146/2, against C3F
  4/149/0.

**Disclosed trade against 12i, on light_cycles_3p only** (the other 17 games give identical
groups):
- invariance: 4 cells better, 2 worse;
  - better: case_split 0.7160 vs 0.6894, inline 0.9322 vs 0.9119, share_condition 0.9631 vs
    0.9413, unfold_cases 0.9181 vs 0.8741;
  - worse: duplicate 0.8493 vs 0.8564, successor_block 0.9353 vs 0.9433, identical over the 5
    seeds;
- pairs: 6 right gained, 1 right lost, 2 new wrong;
- removal under touching: 0/4/2, with crashing and moving lost to 12i's small pool {#33, #34}.

On light_cycles_3p, 12j equals C3F in every cell and pair. Against V2.2 there it has 7 cells
better, 10 in noise and 0 worse.

**Disclosed losses that date from C3F (amendment 9).** None has a general fix free of losses
elsewhere: a time box ending 2026-12-20 found none.
- **kriegtictactoe and kriegmnk_5_5_4 (F1, the connected-pieces split).**
  - *What moves.* In C3, the frame `next(tried(P,M,N)) :- true(tried(P,M,N))` shares a
    community core with the two `symbol` facts, which have no rule labels. F1 splits it off, and
    C11′ attaches it to the group of its producer,
    `next(tried(P,M,N)) :- does(P,mark(M,N)) & ~true(cell(M,N,b))`.
  - *Cost.* That producer has been in the marking/seeing group since V2.2. The move gives 4 new
    wrong pairs and 2 gained right pairs on each game. On kriegtictactoe it also loses the
    no_retry rule under touching. The invariance cells are disclosed with the verdict.
  - *Why no fix.* The frame can avoid the wrong pairs only by staying alone or by joining
    unlabelled statements. Splitting the `tried` writers out of the mark action's group would
    change keying for every action that writes several fluents.
- **homestead, the loan rule (F2, `plumb_action`).**
  - *What moves.* The frames `next(borrowed(P)) :- true(borrowed(P))` and
    `next(repaid(P)) :- true(repaid(P))` leave their two-frame group for the borrow and repay
    groups.
  - *Cost.* Every new pair is right: 6 gained, 1 lost (#199/#205). Against V2.2 it costs that
    lost pair and the loan rule under touching (4/40/1).
- **kriegtictactoe, unfold_cases, against C3F** (0.8190 vs 0.8211). The pooled goal
  statements are exactly tied (gap 0), the case amendment 12 pools for, so no tie guard
  separates them.

## Amendment 12a⁗′ (2026-12-20): no 12k can remove the light_cycles_3p trade (a null result, declared before any code)

**The request.** A successor 12k that is equal to or better than both 12i and 12j on
light_cycles_3p in every invariance cell, every pair and every touching removal rule, and gives
12j's groups on the other 17 dev games.

**The pair part cannot be met by any grouping.** The pair check is strict (`final_verdict.pair_check`
and `score_game`): any new wrong pair or lost right pair is a loss. Displayed groups are a partition.
So 12k must keep every right pair of 12i and of 12j, and add no wrong pair that either lacks.
- 12i has the right pair #33–#34 (`crash(P) :- target(P,X,Y) & target(Q,X,Y) & distinct(P,Q)`,
  crashing; `next(at(P,X,Y)) :- target(P,X,Y) & ~crash(P)`, crashing and moving).
- 12j has the right pair #34–#26 (`alive(P) :- true(at(P,X,Y))`, elimination and moving).
- In a partition, #33 is then grouped with #26. Their rules share nothing (crashing against
  elimination and moving), so #33–#26 is a wrong pair. Neither 12i nor 12j has it.

So every grouping loses a pair to 12i or to 12j. This holds whatever the method is, so no rule
on GDL shapes can avoid it. The invariance and removal parts were not measured: they cannot
undo a pair loss.

**The closest groupings, for the record** (`.agents/lc-fix-diag/lcenum.py`; every placement of
#33 and #34, the other groups fixed, which 12i and 12j share):

| placement | right / wrong | vs 12i (new wrong + lost right) | vs 12j |
|---|---|---|---|
| 12i: {#33, #34} | 24 / 21 | 0 | 6 |
| 12j: #34 with #26–#31, #33 with #32, #35, #36 | 29 / 23 | 3 | 0 |
| #34 as 12j, #33 alone | 28 / 21 | 1 (#33–#34) | 1 (#32–#33) |
| #33 and #34 both with #26–#31 | 31 / 24 | 3 | 4 |

None is at 0 against both. "#33 alone" is the only one with one loss each side. It also adds a
one-statement group, a loss in the singletons part against both. It is not proposed.

**Decision.** None needed from this amendment: 12j stays V2.3. The trade against 12i on
light_cycles_3p remains disclosed as in the adoption record of 2026-12-19.

## Amendment 12k (2026-12-21, #634): statements left alone in a group, declared before scoring

**The weakness.** V2.3 (12j) leaves two statements in groups of their own on the 18 development
games:
- montyhall's "the game ends at step 4" (`terminal :- true(step(4))`). The reference sheet puts it
  with the step counter.
- peg solitaire's "there is one player" (`role(player)`). The sheet gives it no rule.

V2.1 and V2.2 have the same two. The statement graph has no edge from either one to any group, so
attachment has nothing to go on. Found by the equal-count investigation
(`eqcount-validity-results.md`, section 3.2). Measured as a post-processing step there
(`eqcount-fix-candidates.md`, draft F1′s).

**The rule (12k = 12j, then this step).** For each statement in a group of its own:
1. If other statements use it (it is a helper) and all of those users sit in one group, it joins
   that group.
2. If nothing uses it (it states an ending, a score, a legal move or what a player sees), it joins
   the group that changes a fluent it reads, if exactly one group does.
3. A lone role fact joins the setup group (the starting description, never removed). With no setup
   group it stays.
4. Otherwise it stays alone. It never joins another statement that is alone.

"Reads" and "changes" are traced through helpers. So `holds(step(4))` with
`holds(X) :- true(X)` reads `step`, and `after(step(4), R, M)` used by a generic `next` changes it.
Every decision is made from 12j's grouping as given, so the order in which lone groups are visited
cannot change the result. Code: `lgref/identify/v23_lone.py`, method `lgref_v23_c3f12k`. 12j is
unchanged and stays registered.

**Differences from the measured draft F1′s** (stated so the rerun can check them):
- the draft visited lone groups one after another; 12k decides them all from 12j's grouping;
- 12k never moves a statement into another lone statement's group;
- a lone role fact with no setup group stays (the draft fell through to the users step).
None of these arises on the 18 original descriptions (12k's groups equal the draft's there). The
invariance rerun checks the rewrites.

**The proof, declared before scoring:**
- (i) montyhall: `terminal :- true(step(4))` joins {next(step(2)), next(step(3)), next(step(4))};
  peg solitaire: `role(player)` joins the setup group. No one-statement group is left on a dev game.
- (ii) the other 16 dev games: groups identical to 12j's (tested).
- (iii) invariance: no cell worse than 12j's on the 18 dev games × 17 rewrites × 5 seeds. The
  battery is rerun for 12k on all 18 games, because rewritten descriptions can differ even where
  the original does not (the draft changed homestead's duplicate cell).
- (iv) removal check (touching), pairs (overlap-aware, #633) and the equal-count records: 12k is
  scored on montyhall and peg solitaire from new records. The other 16 games reuse 12j's records
  (identical groups, asserted when assembling).
- (v) the verdict tables against every version are regenerated with `lgref.bench.final_verdict`
  from main plus #633.

**Tests.** `lgref/tests/test_v23_lone.py`:
- hand-built cases: users in one group; users in two groups (stays); no users and one writer
  group; two writer groups (stays); a fluent reached through helpers; decisions read the grouping
  as given; never joining a lone statement; a lone role fact into setup; no setup group (stays);
  nothing alone (no change);
- order independence over every permutation of the groups;
- 12k against 12j on the 18 dev games.
Mutation: putting the writers step before the users step fails 2 tests.

## Adoption record (2026-12-21, #634): 12k is V2.3, replacing 12j

**User decision, 2026-12-21**, after the equal-count investigation's report: the one-statement-group
fix is adopted into V2.3 before the freeze. 12k (`lgref_v23_c3f12k`, `v23.RULES_C3F12K`) is V2.3, the
version to freeze for the held-out and test runs. It replaces 12j's adoption record of 2026-12-19,
subject to the proof above. Its scores go in `runs/final_12k/`.

## Amendment 12l (2026-12-22 to 12-26, #653): no decision by order, name or arbitrary pick

**User decision, 2026-12-22:** decisions that depend on the order of the statements are an unresolved
V2.3 defect; the best alternative is adopted as part of V2.3, not as V2.4. V2.3 had been frozen as
12k at e3e9d35 the same day. **This departs from the freeze rule** ("if a bug is found, it is fixed as
V2.4"). No test-set or held-out result of the runs at e3e9d35 had been read by anyone, only step names,
times and row counts. 12k's runs are kept, and 12k is reported beside the final V2.3.

**What changes.** 12l is 12k run inside `lgref.identify.v23_order.scope()`. Older methods never enter the scope.
The method code was 4706df0 at the second freeze (2026-12-26); it is 67218d74 now (the amendments of 2026-12-29, 2026-12-30 and 2027-01-01 at the end); nothing is frozen. "Three repairs", "A statement's own move comes first" and "The last day" below
say what changed since 12l was first put forward at b44e2e7.

| decision | 12k | 12l |
|---|---|---|
| how the file is written | read as it stands | first put in one standard form: statements, conditions, names and variables ordered by content |
| statement ids and comparisons | file position | rank of a content label, refined until stable |
| start order of each Louvain run | seeded shuffle of the file order | seeded hash of each statement's local content |
| interchangeable statements | whichever comes first | co-assignment averaged over the pairs that are alike as pairs |
| groups that are mirror images (rows and columns) | may come out separate or joined | one group |
| consensus | 16 runs, share 0.9 | 32 runs, share 0.95 |
| comparing rules (families, variants, twins) | conditions in the order written or sorted by shape | exact, up to the order of conditions and variable names |
| cases of one action that read alike | a family | no family if a condition uses a variable of the move |
| rules of different moves that read alike | taken out of their moves into one group (V2.2's amendment 6) | each stays with its own move, unless at least 3 moves and more than half of all share a whole `next` rule for one fluent |
| what a statement about a move is about | the one subject it mentions anywhere | the subject its move names; a rule that reads a move naming none has none |
| a permission is linked to | every statement that reads its move | the statements that carry the move out |
| a helper with one line per subject | split by subject | whole, if it is used and the subjects' own move does not use it |
| a left-over permission nobody's effect answers (`noop`) | the closest group | the group that changes what it reads |
| a lone ending statement | the group that changes what it reads | the other endings, if they read the same fluent |
| a yes-or-no fact about the whole game that alone reads a record (`repeated`) | with the rules that use it | with the rules that keep the record |
| when the game ends and who wins | where the consensus puts them | one group if they use the same helper (user decision, against the blind reviewers) |
| what stays unless a move or something else happens | with that move | with the rules that set the same state fact |
| helpers their own group has nothing to do with | left there | with the one group that uses them |
| a condition written `p` instead of `(p)` | not seen as a use of the helper | read alike |
| a group of 30 or more statements about no move | kept | divided by the same consensus, run on it alone |
| a statement that passes on a helper | the group with most of its rules | the same, if it has more than half; else alone |
| exact tie at completion (C11') | fixed pick by a hash of the text | the group whose rules conclude something of the most similar form; every group still tied |
| a definition tied between groups | fixed pick by a hash | its own group |
| a statement its callers read differently | the first caller's reading | as written, with the features of all |
| other ties (callee, base, bridge, generic) | first found or alphabetical | most rules or strongest link; on a tie, none |
| a move's argument names a subject | from 2 constants | from 4 |
| a helper is split by subject | from 2 subjects | from 3 |
| a helper split between groups | to the group whose rules name the most actions through it | to the group holding most of it |
| names | a fluent and a relation sharing a name could be confused; a variable could count as a name | read in their GDL category; a variable is never a name |
| old bugs #11, #76 | present | corrected |

**Three repairs (2026-12-24 and 12-25), before the freeze and with no test or held-out result read:**
- *Averaging.* Co-assignment was averaged over single statements that are alike, which mixed pairs that are not: with a
  renamed copy of `index` in the file, `index(1)` with `index(2)` counted half. It is now averaged over pairs that are
  alike as pairs. This was the cause of the light_cycles_3p `duplicate` loss.
- *Mirror images.* The correction alone separated the rows' rules from the columns' under `unfold_cases` in tictactoe and
  kriegtictactoe. Consensus groups whose statements have the same content labels now become one group.
- *Aliases.* A renamed helper that fits its base in two ways (two arguments could be the added one) was left without a
  base. It now keeps it; only a fit to two different bases gives none. **This was found by repeating the new-games
  check**, where heralds_and_lancers had lost 0.0107, so that game no longer counts as untouched evidence.
All 18 development originals and Royal Chess (seeds 0-2) keep the groups they had at b44e2e7.

**A statement's own move comes first (2026-12-25).** V2.2's amendment 6 took rules that read alike under different moves
out of their moves' groups: "the old square empties" for an advance and for a capture were one group, and neither move
was whole. Now a family forms only among statements about no single move. It was found when 186 older alternatives were
screened on the final version. Its rule of adoption was written before its new-games scores and its blind review
(`runs/final_screen/own_move_first/RULE.md`), but after its rewording and removal scores and after the author had read
its groups. It passed:
- against the version just before it: rewording 9 better / 291 no difference / 6 worse, mean +0.0002; removal 2 rules won,
  0 lost; property test 0 of 900; no one-statement group on any original or on Royal Chess;
- eight new games against the authors' keys: 2 better / 5 same / 1 worse;
- three blind reviewers preferred it in 24 of 24 comparisons: the 7 development games it changes, and Royal Chess.

Seven development games and Royal Chess got new groups.

**The last day (2026-12-25).** After that change the user asked for every remaining weakness and loss to be tried once more
before the freeze. What was tried, adopted and refused is in `runs/final_screen/README.md`, with the rules written before
the results and the reviewers' answers. In short:
- *Rules most moves share* are whole again (3 of 3 blind reviewers, no development game has one).
- *Fixes from reading Royal Chess*: the rows above from "what a statement about a move is about" on. 3 of 3 reviewers for them.
- *Going through every loss*: nim's two rewording losses against 12k became gains, and the repetition rule of both shogis is
  now removed more exactly than by V2.1, V2.0 and V1 (played on the final groups).
- *Two faults of the new dividing step* were found after it was committed: it dropped statements (8 of 776 in Royal Chess) and cut a
  definition into pairs (kriegmnk_5_5_4 `extract` -0.200). Both are repaired and tested.
- *An independent review of all code since e3e9d35* found that `knows(...)` was misread. No development game uses it; three test
  games do. It was found by reading code, not from any result.

**How the alternatives were judged.** The rule was fixed on 2026-12-23, after the first scores of subject value 3
and before those of 4 and 5 and of every later alternative:
no removal loss, more rewording cells better than worse at 5 seeds with a mean of at least 0, no new one-statement
group, no order effect. It was applied both ways. It accepted two changes with very thin evidence (helpers from 3
subjects: one input, +0.0017; split helpers: two inputs), and refused two that looked good: role facts in the
setup group (5 removal rules won, 2 lost) and a family needing two actions (mean -0.00005). The rule for cases of
one action is a third version, chosen after the second missed the mean by 0.000003; its reason did not change.
Records: `runs/sweep_3c/extra/`.

**Evidence on the development games (method code 4706df0):**

| rewordings, 18 games x 17, five seeds, against | better | no difference | worse | mean |
|---|---|---|---|---|
| V2.2 | 182 | 123 | 1 | +0.0677 |
| C3F | 63 | 241 | 2 | +0.0174 |
| 12k, the first frozen version | 62 | 240 | 4 | +0.0173 |

| deletion test, 153 rules, seed 0, against | won | tied | lost |
|---|---|---|---|
| V2.2 | 16 | 134 | 3 |
| C3F | 16 | 136 | 1 |
| 12k | 13 | 139 | 1 |
| V2.1 | 48 | 101 | 4 |
| V2.0 | 55 | 76 | 22 |
| V1 | 61 | 84 | 8 |
| V0, random groups | 68 | 69 | 16 |

- Order and renaming: 0 of 900 cases change. No one-statement group on any development original.
- Eight new games against 12k, five seeds: 6 better, 2 worse (glasshouse and kilnyard, -0.006 each), mean +0.032. Several of them led to repairs, so they
  are not fully independent evidence.
- Blind reviewers, three AI models: final candidate of 16:05 against 12k, nine games, 21 for it, 1 tie, 5 against; helpers with their users, six games, 16, 1, 1;
  all endings in one group, three games, 0 for it and 9 against. The user decided for the last one all the same (`runs/final_screen/README.md`, 7e).
- Older versions' groups are unchanged: V2.3's steps act only inside its own scope.
- **The same game written with every shared helper twice, or with the whole file twice, gives the same groups and the same experiments** in all 18 games
  (`tools/plan/v23audit/copies_check.py`).

**What speaks against it, disclosed:**
- **It is better on average, not strictly better.** Four rewordings are worse than under 12k: race_dice `extract` -0.051, homestead `extract` -0.013 and
  `unfold_cases` -0.002, breakthrough `successor_block` -0.0003. The first is worse than under C3F and V2.2 too, the last than under C3F.
  Seven more have a lower mean than under 12k, though not at every seed, and count as "no difference": race_dice `successor_block` -0.026 and `guarded_successor` -0.008, corridor
  `share_condition` -0.024, light_cycles_3p `case_split` -0.011, homestead `inline` -0.005, tricks_mini `share_condition` -0.004, drop_shogi_mini `successor_relation` -0.003. A fix of the two `extract` losses was found and refused, since
  blind reviewers preferred Royal Chess and both shogis without it (`runs/final_screen/within_their_user`).
- **The agreement score matters little.** At seed 0 on 17 games, better to worse against 12k: pair F1 62 to 17, adjusted Rand 61 to 19, NMI 62 to 18, overlapping NMI 61 to 20
  (measured on 66e8539, before the last repairs).
- **The deletion test loses a rule to 12k and C3F** (othello4 `scoring`) and three to V2.2 (also homestead `loan` and kriegtictactoe `no_retry`).
- **The deletion test uses one grouping seed, 0.** V2.3's own groups are the same at seeds 0 to 4 on 17 of the 18 games (homestead differs at seed 1; its seed-0 removals are used
  there). The older versions' groups change with the seed on 3 to 9 games. Rules won and lost by V2.3:

  | seed | V2.2 | C3F | 12k |
  |---|---|---|---|
  | 0 | 16, 3 | 16, 1 | 13, 1 |
  | 1 | 16, 5 | 15, 3 | 12, 3 |
  | 2 | 16, 4 | 16, 2 | 13, 2 |
  | 3 | 16, 4 | 15, 3 | 12, 3 |
  | 4 | 15, 4 | 15, 3 | 12, 3 |

  The rules lost at other seeds only are dropthree `lines`, where V2.3's group is exactly the sheet's rule, and race_dice `both_dice`.
- **The recorded verdict is harsh: one lost rule or rewording loses the game.** Under it V2.3 has 14 games better, 0 equal, 4 lost against V2.2; 15, 0, 3 against C3F; 14, 0, 4
  against 12k. Counting wins minus losses, it is ahead on all 18 games against each of the three.
- **A unanimous blind review was overruled** by the user on whether when the game ends and who wins are one rule. The reason is in `runs/final_screen/README.md`, 7e.
- **race_dice has a group of 43 statements**, everything about using the dice.
- **Two of its late steps were developed on the games that show their gain**, over about 25 trial forms in one day.
- **Large tables were divided on purpose.** On Royal Chess, pairs of two categories in one group fell from 2,584 (6a4ee6d) to
  1,040 (4706df0), and pairs of one category fell too, from 7,448 to 6,254.
- **Royal Chess shaped the last changes.** The case-study game was read group by group on 2026-12-25; two rules (shared rules and how their
  fluent stays) act on no development game. It is in no result of the paper.
- **Homestead, nim, the shogis and the new games shaped them too**, so they are not independent evidence of them.
- The own-move change is one of 186 alternatives tried on the same games, so part of its score may be chance. The blind
  review and the new games are the evidence that is not.
- **Blind reviewers were divided on the version before the own-move change.** Against 12k: Royal Chess 3 to 0 and nim 3 to 0 for 12l; homestead 3 to 0,
  drop_shogi_mini 3 to 0 and corridor 2 to 1 for 12k. An earlier review of the first order-free version went 13 to 2 to 12k.
  The reviewers are AI models of the author's family, and parts of the discussion were in their context.
- **The reviewers found what the development games could not:** an exact comparison added on 12-23 scattered Royal
  Chess's jump-capture cases over three groups. It was repaired before the freeze.
- homestead's price reset is better placed by 12k, but only because it confuses the fluent `price` with an unrelated
  relation `price`; with that relation renamed, 12k gives 12l's placement.
- The settings were chosen on development games, partly after reading the reviews and Royal Chess.
- Six measurement settings were first varied on 2026-12-25, on development games only (`runs/measurement_variations`); one item was never varied, the reference sheets. The two choices inside the ownership split were varied on 17 of the 18
  games (`runs/final_screen/split/`): V2.3 stays ahead of V2.2, V2.1 and random groups under each, but its lead over
  V2.2 is small, 8 rules to 2, and 7 to 3 under one of them (measured at 6a4ee6d; the final version wins 20 and loses 2 on 18 games).
- On 2026-12-26, 12:07 to 12:17, while the second freeze stood, a trial step was run on the test and held-out games to ask one thing: do the groups change, yes or no. No sheet and no result was opened, and nothing was chosen by it.
- The older decisions were first varied on 12k at one seed. All were screened again on the final version, at one seed,
  and those still ahead at five (`runs/final_screen/README.md`). With this many alternatives on the same games, some
  come out ahead by chance. About 60 prototypes were tried on the last day alone.
- **One rule of the deletion test was corrected for every version on 2026-12-26**, before any test result was read. Lifting two tests that only bind each other's variable left a
  statement without conditions (`cluster.sound_guards`). On the development games it changes five scored experiments, all of older versions (breakthrough5: V2.2, C3F, 12k; othello4: V1, V2.1),
  and no rule won or lost. On test and held-out games, stored experiments that it changes are played again after the freeze.
- Grouping takes about twice as long. The new games are small and written by AI.

## Amendment 12l, second part (2026-12-26, #660): what had been left alone

The freeze of 06:20 (ad43cf8, method 4706df0) was lifted by the user at 12:23, before any test or held-out result was read, because two mixed
Royal Chess groups and several losses had been noted without looking for their cause. Everything of that kind was listed and examined.
Evidence, refused forms, corrections and reviews: `runs/unexamined/README.md`.

**What changed** (pieces 12, 14 to 23 of `lgref/identify/v23_order.py`; none acts in an older version):
- 14: values of an action that are one choice written out are no subjects;
- 15: the list of the players goes with the starting position, as this paper's definition of setup already said;
- 16: a helper that its group neither uses nor serves goes to the group with more than half of its users, or to its own table;
- 17: a near-copy, and a helper that one other relation only denies, go to the rule they serve;
- 18: conditions pulled out of the rules under names of their own are read inside them, if they are 6% of the rules or more (counted
  before equal ones are merged) or one of them was taken from its rule. Where there are that many, equal ones are not taken for copies;
- 19: helpers that are copies or near-copies are found whatever order each lists its arguments in (`ArgumentOrders`);
- 16 also makes a table that another group needs more than its own a group of its own;
- 20: cases written out for every row of a table of three rows or more are read as one rule (`fold_cases`), if they are 3% or more of the
  rules with a condition;
- 16 counts each definition that uses a table once, however many cases it is written in (2026-12-27);
- 12 (`join_endings`) keeps the definition of the helper that joined endings share apart, however many endings it stood with (2026-12-27);
- 21: helpers that only name one condition are read as that condition (`read_names`), if they are 20% or more of the rules with a
  condition;
- 22: rules that are exactly one rule with a helper written out are read with the helper (`fold_helpers`), if it is still defined and this is so for two
  sets of rules or more, 3% or more of the rules with a condition (2026-12-27);
- 23: statements that nothing uses and that only repeat others are put beside what they repeat after the grouping (`unused_copies`, 2026-12-27);
- 24: moves that are listed before some are forbidden are read as `legal` rules (`permissions`, 2026-12-27, #663);
- 13, 16, 17, 20 to 22: what valid GDL asks of a description (a condition for the range of each variable) does not decide where a statement belongs; a group of
  only tables is one group for each (2026-12-27, #663; `runs/unexamined/README.md`, "Valid GDL");
- 16: a helper is held in its group by a helper it uses only if that is a part of it alone or something else there needs it (2026-12-27);
- 12: of two groups with endings that are both mostly other statements, the one with the definition the endings of both rest on takes them (2026-12-27).

**Result at 5f116e0 (2026-12-28), 306 rewordings, five seeds, on the texts repaired by #663:** against V2.2 192 better, 114 the same, 0 worse (+.0768); against C3F and 12k 87, 219, 0 (+.0267, +.0266; race_dice `successor_relation` is .0025 lower than both and homestead `inline` .0014 lower than C3F, not clearly). Rules won and lost at seed 0: V2.2 20/3, C3F 20/1, 12k 17/1; at seeds 1 to 4 up to 4 are lost to V2.2 and 2 to C3F and 12k. If one lost rule or rewording loses the game, V2.3 is better than C3F and 12k on 17 games and loses race_dice at seed 0, and dropthree too at other seeds; against V2.2 it loses homestead, race_dice and kriegtictactoe. Order and renaming: 0 of 900, and 0 of 288 where the reading steps act. The second freeze was not measured on the repaired texts; on the old ones it was 43, 263, 0 (+.0083). The largest loss
of the second freeze, race_dice `extract`, is gone (1.0). Royal Chess: no group is mixed for two of three blind readers at any of seeds 0, 1, 2.

**Corrections of the text above.** The deletion numbers above were played on the positions of the old 200-move sampler on 11 games, for every version alike;
`runs/unexamined/README.md` has them under the declared sampler. race_dice still has one large group (44 statements): all conditions on making a move.

**What speaks against it:** the 6% is fitted to the development games and has a narrow window (5.3% to 6.3%); it was 8% until the way of counting changed; piece 17's near-copies occur in Royal Chess
only, and pieces 16 and 17 were found there; about 40 trial forms were tried in one day on the same games. The rewordings that pieces 20 and 21 undo are among those they are scored on. The two
changes of 12-27 were found on connect_four `unfold_cases` and kriegtictactoe `inline`, which are scored too, and gain almost only there. Pieces 22 and 23 and the two later changes were found the same way on 12-27, by asking why the weakest rewordings are below 1.
**The rewording test had a fault in V2.3's favour until 12-27** (`runs/unexamined/README.md`): the tables above this amendment were not corrected.

## Adoption record (2026-12-23 and 12-25, #653): 12l is V2.3, replacing 12k

12l (`lgref_v23_c3f12l`, `v23.RULES_C3F12L`) is V2.3. The user approved the plan on 2026-12-23 and asked for
the new-games check before the freeze; its pass rule was written before any game existed, and it passed. The
test games were not used to choose. On the morning of 2026-12-25 the user approved the merge and the freeze of the
then current version, on condition that every check and the full test run pass. The same day the user asked to go through every remaining loss and
weakness first, decided that when the game ends and who wins are one rule, and asked to be asked again. The method code of that freeze was 4706df0.
**The freeze of this version rests on the user's message of 2026-12-26**: freeze once all final checks have been run, unless there is a good reason not to, after the open questions (what is left to improve, the weaknesses, the
trade-offs, what was varied, the time left) are answered; its date and words are recorded in the pull request that merges it.
**That freeze was lifted by the user on 2026-12-26 at 12:23.** The next one needs the user's explicit yes.

## Amendment of 2026-12-29: descriptions that mean the same (#648, #653)

On 2026-12-28 the user refused the freeze and asked for two things: that the rewording test hold as many ways as possible of saying the
same, and that Royal Chess be less fragile. Seventeen rewordings by meaning were added and pieces 27 to 34 of `v23_order.py` were made or changed.
What each does, what was tried and refused, the readers, the reviews and the known limits: `runs/equivalent/README.md`; the reasons: M157 to M175 of
`decisions-and-reasons.md`.

| step | until 2026-12-28 | now |
|---|---|---|
| consensus of the 32 runs | chains of pairs together in .95 of them | average agreement of two groups, .85 or more |
| rules that provably say the same | read as written | read as one, if this touches 2.5% of the rules or more |
| what most moves record about the last turn | with each move | one rule of the game, under narrow conditions |
| what decides a fact that only holds until the next turn and only forbids something | with each move, its tests elsewhere | one rule with its tests |
| that the turn passes, and nothing to do meanwhile | together if written for each of two players | together in every wording, for any number of players |
| "it is not P's turn"; a turn rule written for each player | read as written | read as the other player's turn, if exactly one of two has it; in a large game as one rule |
| an effect no move makes; what simply stays | where the consensus has it | with its cause; with what makes it true |
| what the endings rest on | apart where the consensus had it apart | always apart |
| when the game ends and who wins, left in two groups | two groups | one, if they share a helper only they use or one is a single ending |

**Result at the code of that day, 8b2ef3b1, five seeds.** The 306 rewordings declared for the experiments: against V2.2 192 better, 114 the same, 0 worse (+.0771); against C3F and 12k 85, 221, 0 (+.0270, +.0269);
against 5f116e0 6, 292, 8 (+.0003), so **no gain there**. The gain is in descriptions that mean the same: 157 reworded games, seed 0, V2.3 .9889, V2.2 .9520, V2.1 .9364, V2.0 .9881.
Rules won and lost at the removal, seed 0: 5f116e0 6/0, V2.2 26/3, C3F 26/1, 12k 23/1, V2.1 58/3, V2.0 60/16, V1 69/8, V0 77/12. Order and names: 0 of 900 changed.

**What speaks against it:** the method was improved on the same development games and rewordings it is scored on here; .85 was taken
over .7 because of three groups of Royal Chess, not because of the development games; `turn_records`, `one_state` and `fitting` touch no development original, `join_turns` changes only othello4;
17 of 360 reworded games are lower than before, by .031 at most; the 8% limit that made Royal Chess fragile
is still there, only its best-known effect is met by reading the turn rules alike (M175).

## Amendment of 2026-12-30: what a game remembers, whose turn it is, and Royal Chess's mixed groups (#648, #653)

The user asked why the boulder's memories were one group, asked for every known weakness to be tried again, named three ways to write a turn (from the action, with an
auxiliary proposition, every case written out), and asked for Royal Chess's mixed groups to be fixed. Steps, reasons, refused trials and limits: `runs/equivalent/README.md`; M176 to M190 of `decisions-and-reasons.md`.

| step | until 2026-12-29 | now |
|---|---|---|
| what the game remembers | one group for all that is remembered about a piece | one rule for each fact (`one_per_memory`, `records_home`) |
| what may not be done again, noted only in some case | with the move | a rule of its own (`bans_apart`) |
| a definition split between groups; one that two groups use equally | where it stands | where all its users are; a group of its own, or with the smaller (`definition_home`, `shared_by_two`) |
| whose turn it is, where the move or the position decides | where the consensus has it | one rule with "nothing to do" (`turns_apart`) |
| "who made a move" in plain alternation | read as written | read as whose turn it was (`moves_as_turn`) |
| a rule about a move written for each value | one rule only if the game lists the values | also if they are proved from the rules (`values_of`) |
| copies of a widely used definition; a rule that two bans need | beside the original; in both groups | with the one group that asks the copy; alone (`settled`) |

**Result at 0c664446, five seeds.** The final code, 71190b0d, differs from 0c664446 in one condition, whose outcome is the same on all 2,355 texts of this round. The 306 rewordings declared for the experiments: against V2.2 193 better, 113 the same, 0 worse (+.0773); against C3F 86, 220, 0 (+.0272); against 12k 87, 219, 0 (+.0270);
against 5f116e0 10, 289, 7 (+.0005). By meaning, seed 0, 223 reworded games: V2.3 .9925, V2.2 .9449, V2.1 .9328, V2.0 .9860; without the five rewordings added this day (157) .9893, .9520, .9364, .9881.
Rules won and lost at the removal, seed 0: 5f116e0 8/0, V2.2 28/2, C3F 28/1, 12k 25/1, V2.1 60/3, V2.0 62/14, V1 71/8, V0 78/11. Order and names: 0 of 900 changed.
Royal Chess: 82 groups, none mixed for two of three blind readers (marks 8, 8, 7).

**The final run** also plays the rewordings by meaning on the test and held-out games (seed 0; V2.3, V2.2, V2.1, V2.0), after everything the verdict needs. They are described and do not enter the verdict.

**What speaks against it:** eleven steps were added in one day, on the same development games and rewordings they are scored on, and three independent reviews found faults in them (all repaired; two steps were taken out again).
Five of the 18 development games have changed groups since 12-29 (homestead, tricks_mini, race_dice, kriegtictactoe, kriegmnk_5_5_4); most of the evidence is
hand-made games and Royal Chess. The mixed groups of Royal Chess
were repaired after readers had named them. 15 of 360 reworded games are lower than at 5f116e0, by .031 at most. V2.0 stays better at `fold_table`.

## Amendment of 2026-12-31 and 2027-01-01: endings, turns in ordinary games, and fourteen reviews (#648, #653, #663)

After the freeze was asked for and withdrawn on 2026-12-30, every weakness was tried again, and each new candidate went to an independent reviewer who wrote games of kinds not tried before.
Steps, reasons, refused trials and limits: `runs/equivalent/README.md`; M191 to M205 of `decisions-and-reasons.md`.

| step | until 2026-12-30 | now |
|---|---|---|
| when the game ends and who wins | joined where they stood together | joined also where an ending stood with what it asks; the ending that a clock brings stays with the clock (`endings_meet`, `lone_reason`) |
| whose turn it is | seen if it passes, or if the move decides, from the first move on | also after a deal, a toss or a phase; of a side; with a second value; going round once; in stages that name the player; told by one fact for each player |
| a rule left alone when the turn and "nothing to do" are gathered | the turn stayed apart | the rule goes to what it is about; the turn stays apart only if it has no such place |
| two facts that only stay | one group | each with what sets it, unless one condition keeps both (`keeps_home`, `lone_keeps`) |
| a definition and its copies | beside the original | a group for each name (`settled`) |
| a rule that asks two moves | where the consensus has it | with the move that the rest of its fact goes with (`two_moves`) |
| "when may a player do this", left with a move that has nothing to do with it | where the consensus has it | with what the move brings, if that group allows nothing itself (`permissions_home`) |
| a fact asked only as a reason for the end | with the move it measures | with the endings (`reasons_join`, `endings_leave`) |
| names told by terms, `role(p(ann))`, `control(player(1))` | read as terms | read as names (`without_wrappers`) |

**Result at 67218d74, five seeds.** The 306 rewordings declared for the experiments: against V2.2 193 better, 113 the same, 0 worse (+.0775); against C3F 86, 220, 0 (+.0274); against 12k 87, 219, 0 (+.0273);
against 5f116e0 12, 288, 6 (+.0007). Against the version of 2026-12-30 (0c664446) no reworded game is lower by form; by meaning one of 223 is (race_dice `value_facts`, -.0073). By meaning, seed 0, 223 reworded games: V2.3 .9928, V2.2 .9449,
V2.1 .9328, V2.0 .9860; without the five of 2026-12-30 (157) .9899, .9520, .9364, .9881. Order and names: 0 of 900 changed.
Rules won and lost at the removal, seed 0: 5f116e0 9/1, V2.2 28/3, C3F 28/2, 12k 25/2, V2.1 61/3, V2.0 63/14, V1 72/8, V0 78/11. The lost rule against every version is corridor `tempo`.

**Reviews.** Fourteen, 38 to 51, each of the code as it stood, by a reviewer who wrote new games. Undisclosed serious or moderate faults in ordinary hand-written games, in the last six: 4 of 64, 4 of 60, 4 of 60, 5 of 45, 2 of 36, 3 of 24. Review 51, of 67218d74 itself, found no crash, no lost statement,
no dependence on order or names and no serious or moderate fault that the last repairs had brought; the three older faults it found are not repaired but listed (`runs/equivalent/README.md`, "Known limits").

**What speaks against it:** these steps answer faults that reviewers found in games written to find them, so the same reviews cannot confirm them; only games written afterwards can, and in the last such review one ordinary game in eight still had a fault that had not been listed.
The method has grown by many special cases about turns and endings, each of which acts on few games: the repairs after reviews 41 to 50 changed the groups of no development original and of no rule of Royal Chess, so neither can show what they cost or bring. The rule corridor `tempo` was lost by joining "nothing to do" with the turn, as the user had decided.

**This version is saved as a milestone and not frozen.** No test or held-out result has been opened for it. The user's decisions of 2027-01-01 (finer rules, helpers with the one rule they serve, corrected answer sheets, rewordings by redundancy) change the method and the sheets in a further round.
