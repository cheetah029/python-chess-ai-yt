---
name: feedback-plan-and-validate-everything
description: "User rules of 2026-12-08 (after many oversights): plan every decision/implementation comprehensively BEFORE doing it; vary and test EVERY hand-chosen value and alternative algorithm; method must be invariant to equivalent GDL representations; check long jobs; explain methodology proactively; no inflated time estimates."
metadata:
  node_type: memory
  type: feedback
  originSessionId: 252cea8a-14f9-463b-9e1e-3eb11c31618d
  modified: 2026-12-08T05:30:55.906Z
---

On 2026-12-08 the user was very frustrated by repeated large oversights (dropped #450 repetition work,
wrong "host-only" claim, GDL-III history bug, V2.2 collapsing on an equivalent GDL, "weights are
human choices" with no sweep, Leiden wrongly called untested). Their rules, to apply to ALL future
decisions and implementations:

1. **Plan first, comprehensively.** Before any decision or implementation: list every factor and
   trade-off, everything it touches (code, GDL, tests, docs, results, export, other agents' work),
   and all tests needed; write the plan down; then implement. No "see a problem, fix it" loops.
   Check the whole plan for oversights before starting, and the whole result after finishing.
2. **Every hand-chosen value must be varied and tested** (weights, thresholds, tolerances, run
   counts, consensus share, resolution bounds, cut fractions, tie rules ...), and every reasonable
   alternative algorithm compared (e.g. Louvain vs Leiden vs Infomap vs others). Choose the final
   values/methods FROM the experimental results, iterate, and report the evidence in the paper.
   Never leave a value justified only as "a design choice". Tune on development data only.
3. **Representation invariance is a requirement of the grouping method.** Logically equivalent GDL
   descriptions must not degrade grouping quality. Never write the GDL to suit the method; fix the
   method. (User chose option B for the repetition encoding on 2026-12-08 for readability, but V2.2
   failing on option A is a method defect to fix.)
4. **Long jobs (> 20 min) must be checked frequently** that they progress as expected (heartbeat /
   progress counts vs a measured rate); never let a buggy job run over time or forever.
5. **Explain proactively.** Report what is happening in the research methodology, in plain terms,
   at each step and before running anything that changes a claim — so the user never discovers a
   problem at the last moment.
6. **Time budgets: measured, not inflated;** test only what a change can affect (targeted tests for
   small changes; full suites only before merge).
7. These rules must survive context resets: kept here and in the repo's CLAUDE.md.

**How to apply:** start every task by writing a plan with factors, trade-offs, touched areas,
tests and measured time; get user approval for decisions; run sweeps/ablations for any constant;
add equivalent-representation rewrites to the invariance tests; monitor long runs.
Related: [[feedback-design-strictly-better]], [[feedback-measurement-discipline]],
[[feedback-plain-language-questions]], [[feedback-develop-until-approved]].
