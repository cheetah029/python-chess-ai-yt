---
name: feedback-semantic-rewordings
description: "User 2026-12-28 — the rewording test must include as many semantically equivalent ways of writing a game as possible (general rule vs written-out cases, split vs merged persistence rules, ...), in both directions"
metadata:
  type: feedback
---

The rewording test must cover as many semantically equivalent representations as possible, not only syntactic ones. The user's two examples: `control` alternation written as two rules or as one rule with an `opponent` table; persistence written as two rules (one for `distinct(V,b)`, one for `b`) or as one rule with `~marked`.

**Why:** the user asked on 2026-12-28 and the check showed real gaps: the direction cases -> general rule and merged/split persistence were in no rewording, and V2.3 groups the two persistence forms differently.

**How to apply:** when adding or claiming a rewording test, list the equivalences by meaning, test both directions, prove the same play with `rewrites.verify`, and report where V2.3 is worse than older versions. Never say "done" while such a type is untested. Related: [[feedback-plan-and-validate-everything]], [[feedback-nothing-left-unexamined]].
