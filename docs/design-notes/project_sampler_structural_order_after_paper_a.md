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

Possible later upgrade (noted 2026-12-23): individualization-refinement (as in nauty/bliss) would
remove refinement's rare blind spot, so that only true symmetries tie. Adopt it only if a time bound
holds: worst-case time is exponential, so it needs a measured cap on its overhead (a few minutes per
game at most) and a fallback to the plain converged order if the cap is hit. Not needed for any
verdict.
