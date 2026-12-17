# Note: should the removal check compare only on states the variant can reach? (2026-12-15)

A possible **measure** change, raised by V2.3's homestead diagnosis. It goes to the user as
its own question. It is **not** part of amendment 10, and nothing has been changed.

## Today's definition

The displayed-group removal check scores a removal by its exactness against a blind reference
variant:

- **Collateral:** next/legal/goal/terminal atoms changed that the reference does not change.
- **Shortfall:** atoms the reference changes that the removal does not.

Both are counted on one shared state set S, made of:
- the probes;
- 200 random games of the base game;
- 50 random games of each variant.

## The proposed change

Count a removal's differences for a reference variant only on the states of S that **the
variant itself can reach**. Those are its own sampled play-outs and probes, or more
strictly, states reachable under its rules. Everything else is unchanged.

## What it would fix

- **loan.** The blind loan reference makes borrowing impossible, so no reachable state of
  that variant has `borrowed`.
  - Today a group holding `borrowed`'s persistence statement pays about 515,000 in
  collateral on base-game states where `borrowed` already holds.
  - Restricted to reachable states, that collateral would vanish. The sheet's loan grouping
  (C3F, and C3F + K3t) would then no longer lose to V2.2's partial group.
- **In general:** persistence statements of fluents that only the removed rule can set.

## What it would not fix

- **fish.** The fish variant removes only `legal(P,fish)`. Voyage still exists in it, so
  states with `sailed` remain reachable.
- So the collateral that C3F's fish group pays for voyage's `legal` and `sailed` statements
  stays. Fish's loss is a grouping question (amendment 10: K or K4), not this measure.
- Correction: an earlier framing suggested the change would also fix "fish's persistence
  part". It would not, because `sailed` stays reachable in the fish variant.

## What it could break or distort

- **Groups could grow at no cost.** A group could take in extra statements that matter only
  on states the variant cannot reach, and pay nothing for them. That would reward
  over-merging toward a rule's downstream consequences.
- **Sampling dependence.** "Reachable" from 50 sampled games depends on the sample. A rare
  reachable state that was never sampled would be scored as unreachable. The strict version
  (reachability under the variant's rules) avoids this, but costs more.
- **Comparability with frozen results.** Every frozen and reported removal number would move:
  V2.1 and V2.2's freeze results, round 6, the test-set run, and C3/C3F's dev tables.
  Adopting the change means re-scoring all of them, and declaring it before any rerun.
- **Experiment 1** uses the same exactness machinery, so the same question applies there.

## Status

Open, for the user. The V2.3 verdicts are given on today's measure.
