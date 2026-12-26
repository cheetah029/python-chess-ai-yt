---
name: project-sampler-structural-order-after-paper-a
description: "After Paper A, switch the sampler to the name-free structural move order (branch claude/sampler-name-free, issue #654); Paper A keeps alphabetical"
metadata:
  node_type: memory
  type: project
  originSessionId: 252cea8a-14f9-463b-9e1e-3eb11c31618d
  modified: 2026-12-23T09:08:05.798Z
---

User decision 2026-12-23. The removal check's sampler orders legal moves alphabetically before the
seeded random draw. A name-free structural order is implemented on branch
`claude/sampler-name-free` (56c4809, issue #654 reopened), but it is NOT merged.

**Why:** Paper A keeps alphabetical order for all its runs, so the paper explains one method end to
end. The structural order changes no verdict (measured on connect_four and kriegtictactoe); its value
is exact renaming tests on sampled games.

**How to apply:**
- After Paper A's runs and export are done, merge #654 so future work uses the structural order.
- No hand-chosen depth: labels refine until they stop splitting (4bb3171, 2026-12-23; convergence in 2-6 rounds on 6 games incl. 2 word-coordinate test games; 0 ties; identical renamed samples; record docs/paper-a/runs/sampler_rounds.json). Rerun the 141 affected tests at merge time.
- On that branch new games default to 'structural' (`sampler_order.CURRENT`).

Related: [[feedback-plan-and-validate-everything]]

Upgrade DONE (9400ba1, 2026-12-23): individualization-refinement after convergence, with a 60 s
cap per game and a fallback to the plain refined order. Names now decide only between constants a
symmetry of the game swaps. 25 tests, including a hexagon-plus-two-triangles case that plain
refinement cannot split. No effect on the 6 test games (0 ties already).
