---
name: feedback-work-while-waiting
description: "While a question to the user is pending, keep working on every task that does not depend on the answer."
metadata:
  node_type: memory
  type: feedback
  originSessionId: 252cea8a-14f9-463b-9e1e-3eb11c31618d
  modified: 2026-12-19T19:54:35.247Z
---

When I ask the user a question and wait, I keep working in parallel on all tasks that don't depend on their answer (merges, tests, docs, independent agent work), within the memory limits.

**Why:** the user said so on 2026-12-19, under deadline pressure (Paper A experimentation had to finish within 3-4 days). Idle waiting wastes time.

**How to apply:** before or right after an AskUserQuestion, start or continue independent work: queue suites, merge green PRs, update drafts, and brief agents on unaffected tracks. Only the steps that need the answer wait. Related: [[feedback-plan-and-validate-everything]].
