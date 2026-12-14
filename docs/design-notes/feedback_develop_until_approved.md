---
name: feedback-develop-until-approved
description: "Paper A's method is never settled by a dev criterion alone; it keeps being developed until the user approves it (e.g. V2.1's 169-statement catch-all is unacceptable). Dev iterations keep the same version number; new numbers only at freezes."
metadata:
  node_type: memory
  type: feedback
  originSessionId: 252cea8a-14f9-463b-9e1e-3eb11c31618d
  modified: 2026-12-06T22:52:12.938Z
---

On 2026-12-06, after V2.2 missed its dev consistency bar (0.9559 < 0.9564), I offered "keep V2.1
as the representative" as an option. The user: "you can't let V2.1 stay the method if it still has
that 169-statement rule, that's just unacceptable. You at least need to continue developing until I
approve of it first."

**Why:** the user judges the method by whether its rule groups match the rulebook's rules; a
known-bad grouping is not an acceptable fallback just because a pre-declared gate refused the fix.

**How to apply:**
- A dev refusal means "keep developing", not "fall back to the previous version". Never propose
  shipping a version with a defect the user called unacceptable.
- Dev iterations of an unfrozen version keep its number (V2.2 stays V2.2); each iteration gets a
  dated amendment before code and its dev results committed, so git keeps the history.
- 2026-12-07 user: keep EVERY round of a version saved and runnable (e.g. V2.2 rounds 4, 5b, 6 as
  separate methods + commits), but do not extend the number beyond V2.2 for these minor improvements;
  label them "round N" (or sub-numbers if wanted).
- A version number is fixed only at a freeze, which comes only after the user approves the design
  and before any test-set or held-out run. Changes after test data has been seen need a new number.
- Criteria are dev design targets; if one looks ill-posed, show the user the evidence, never edit it
  silently.

Related: [[feedback-freeze-only-when-final]], [[feedback-design-strictly-better]].
