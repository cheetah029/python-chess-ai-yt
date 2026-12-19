# DRAFT declaration: a second removal analysis on states the variant can reach

Status: **approved with the coordinator's changes** (2026-12-15, section 6). Nothing is implemented or computed yet. This follows
the user's decision of 2026-12-15 to add it as a second analysis. Today's measure stays
**primary**. The second analysis is reported next to it, for every version.

## 1. Today's measure (unchanged, primary)

A removal A is compared with a reference variant R through atoms evaluated at every state of
one fixed set S:
- legal(s, role, move);
- next(s, joint);
- terminal(s);
- goal(s, role).

The measures are:
- **collateral:** atoms A changes and R does not;
- **shortfall:** atoms R changes and A does not;
- **exactness:** collateral + shortfall.

S is built differently by game size:
- **Small games:** every state reachable in the base game, by an exhaustive walk with a limit
  of 10,000 states, plus the reference probes.
- **Larger games** (homestead): the reference probes, plus 200 random games of the base game
  (seed 0), plus 50 random games of each reference variant (seed 1).

The same construction serves the displayed-group removal check (`v22_display.full_state_set`)
and Experiment 1 (`behaviour.state_set`, over that experiment's own reference variants).

## 2. The second analysis: S_R, the states reference R can reach

For each reference variant R, the atoms are counted only at the states s in S_R ⊆ S:

- **(a) Small games** (S is exhaustive): S_R = S ∩ reach(R). reach(R) comes from an
  exhaustive walk of R's own description with the same 10,000-state limit. This is exact
  reachability.
  - If R's walk passes the limit, R falls back to rule (b), and that is recorded.
- **(b) Larger games** (S is sampled): S_R = S ∩ the states of R's own 50 random games (the
  seed-1 games already used to build S), plus R's initial state.
  - Each of these states is reachable in R, but S_R is a sample, so it is a subset of R's
    reachable states.
  - The same seed is reused, so S_R is fixed in advance and identical for every version
    measured.
- **Probes** are hand-built states. **Proposed:** a probe counts only if it lies in S_R by
  (a) or (b); otherwise it is dropped from the second analysis. (Alternative, for review:
  always keep the probes.)

**Which atoms count.**
- The atoms are restricted by the state they are evaluated at: legal, terminal and goal at s,
  and next(s, joint) for s in S_R. The successor state itself need not be in S_R.
- Collateral and shortfall are both restricted in the same way. Exactness stays their sum.
- The "owned by rule r′" breakdown of collateral uses the same restriction.

**What is unchanged.**
- **Validity:** whether a removal is a valid game is judged exactly as today, on the full S.
  The second analysis changes only how a valid removal is scored.
- **Removal procedures:** ownership and whole-group deletion, the choice of the closest valid
  removal per reference rule, D(b)'s win/tie/loss comparison and the coverage correction are
  all as today. Only the exactness numbers come from S_R.
- **Experiment 1:** the same restriction, per targeted change R, with S_R built from that
  experiment's own state set by (a) or (b). The closest-intervention tables are reported for
  both analyses.

## 3. What it is expected to do, and its known risks

- **Expected to remove:** collateral that a removal causes only on states R can never reach.
  Loan is the known case: the persistence of `borrowed`, at states where `borrowed` holds.
- **Expected not to change:** fish. `sailed` stays reachable in the fish variant.
- **Risk 1: over-large groups cost less.** Statements that matter only on unreachable states
  become free to include. For this reason it is a second analysis, and no verdict rests on it
  alone.
- **Risk 2: sampling.** For larger games, a reachable state not sampled counts as
  unreachable. Rule (b) makes that a fixed, declared subset, not a hidden one.
- **Risk 3: S_R can be empty or tiny.** If R's own games end at once, S_R has few states and
  exactness is near zero for every candidate. Each S_R's size is reported, and any rule
  whose S_R has fewer than a declared minimum of states is flagged. **Proposed minimum: 20;
  to be varied: 10 / 20 / 50.**

## 4. Reporting

- Every version is reported: V0 (random_matched), V2.1, V2.2, C3F, and any candidate. Every
  game of the current dev set is included, labelled with the dev set used.
- Both analyses appear side by side: D(b) win/tie/loss plain and coverage-corrected, valid
  counts (identical in both), and the size of each S_R.
- **Cost:** the stored rows hold only totals, not per-state atoms, so every removal must be
  re-evaluated. That costs about one uncached removal run per game. The cost is measured on
  one game first, before the rest are scheduled.

## 5. Open choices for review

1. Probes: kept only when reachable (proposed), or always kept.
2. Larger games: rule (b), sampled reach (proposed), or a larger dedicated walk of each R.
3. The minimum-size flag for S_R: 20 (proposed), varied over 10 / 20 / 50.

## 6. Review (coordinator, 2026-12-15): approved with these changes

**Larger games: two definitions, both declared as varied alternatives.** Small games keep
exact reachability, rule (a).

- **static(R), reported as the second analysis.** A state of S, probes included, is dropped
  for R if it holds a fact R can never produce. It is computed once per R as a fixed point
  over R's description:
  - An action term is **unplayable** if no `legal` rule of R has a head that can match it.
  - A `next` rule is **disabled** if it has a positive `does(_, a)` with a unplayable, or a
    positive `true(g)` with g unproducible.
  - A fact f is **producible** if it matches R's `init` or the head of an enabled `next` rule
    ("matches" means unifies, with variables matching anything).
  - The fixed point is iterated until nothing changes.
  - Loan's `borrowed` facts are unproducible in the no-borrowing variant. Probes stay unless
    they hold an unproducible fact, so hand-built probes such as hotel states are kept.
- **sampled(R), the variation.** S ∩ R's own 50 seed-1 games, plus R's initial state, as in
  section 2 (b). How much static and sampled differ is reported per rule.

**The minimum-size flag** is 20 states, varied over 10 / 20 / 50.

Everything else above is approved as written. It is implemented after the fish search (B),
or interleaved while B waits on jobs. The cost is measured on one game first.

## 7. Clarification (2026-12-15, before any computation): the fixed point is the least one

static(R)'s fixed point is the **least** one, grown from R's `init`:
- start from the `init` facts;
- repeatedly add the head of every `next` rule that no unplayable `does` disables and whose
  positive `true(g)` conditions all match facts already added;
- stop when nothing is added.

The greatest fixed point (start with every rule enabled and remove rules) would let a
persistence rule `next(f) :- true(f)` keep f producible on its own. Then loan's `borrowed`
would count as producible in the no-borrowing variant, against the definition's intent ("a
fact R can never produce").

The draft code (`lgref/bench/reachable.py`) gives, for homestead:
- the loan variant cannot produce `borrowed` or `repaid`;
- the voyage variant cannot produce `sailed`;
- the base game can produce all three.

## 8. Amendment (2026-12-15, coordinator's decision): Experiment 1's scope in the second analysis

For each version and targeted change, the 10 interventions closest under the **primary**
measure (by exactness) are re-scored under the second analysis, and the best of those 10 is
reported. If that best is the 10th (the edge of the window), the change is widened to the 20
closest and reported again.

**Reason:** cost. The full set is about 942 interventions per version, at about 110 s each on
homestead, so about 29 hours per version. The window is needed because the primary-closest
intervention need not be the closest under the second analysis.

**Versions:** V0, V2.1, V2.2 and C3F. 11b is added only if its verdict adopts it.
