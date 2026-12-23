---
name: feedback-adopt-considerably-better
description: "User 2026-12-22 — I may adopt a sweep variant that is not strictly better but considerably better more often than not, without asking; back it with my own and blind reviewers' judgement of groupings"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 252cea8a-14f9-463b-9e1e-3eb11c31618d
  modified: 2026-12-22T17:20:03.173Z
---

On 2026-12-22, during the V2.3 sweep, the user said:

- If a variant is not fully strictly better but is better significantly more often than not, I can likely choose it.
- When I judge that the evidence shows it is considerably better, I may adopt it without asking, to save time.
- I must also judge grouping quality myself and with blind evaluators and reviewers, so the decision has subjective evidence behind it.

**Why:** the deadline is short (Dec 23), and the user trusts my judgement on trade-offs.

**How to apply:**
- Strictly better remains the default.
- A non-strict adoption needs both of these:
  1. a clear majority of wins over losses on the measured parts, with the losses small;
  2. a blind pairwise review that agrees. The packets come from `lgref/bench/v2_review.py`: reviewers see A/B groupings and never key.json.
- Record the evidence and the reasoning in the declaration, and tell the user afterwards.
- Never adopt on one measure alone.

Related: [[feedback-prefreeze-checklist-deadline]], [[feedback-design-strictly-better]].

**User additions (2026-12-22):**
- Keep the blind reviews quick: a few short packets per finalist, one reviewer each.
- Save every current, past and future version or round of V2.3, so we know what changed before the freeze.
  - Each variant's configuration and results go in a committed record.
  - An adopted variant gets its own registered method name, and the old versions stay runnable.
  - Records are never overwritten.
