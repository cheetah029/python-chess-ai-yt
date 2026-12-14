---
name: project-priority-and-holds
description: User's task priority order (2026-11-28) and tasks put on hold that must be resumed.
metadata:
  type: project
---

Priority (user, 2026-11-28):
1. LGREF V2 implementation.
2. Fill the rule-grouping tables with V2.
3. The GDL evaluation race.
4. The player version tables.

One-time tasks fit in between, case by case.

HELD and MUST be resumed after V2's heavy runs:
- the version-table scheduler, paused with `echo 0 > <scratchpad>/version-table/slots`; resume with `echo 1`;
- the GDL race queue, killed before game 0; resume with `gdl_race_queue.sh $(seq 0 19)`.

ALL remaining tasks (2026-12-13): `REMAINING-TASKS.md` at the checkout root (untracked; update it in real time, every task has an issue); resume commands in `.agents/deferred-queue.md` — paused jobs (version tables, GDL race, tie-break races, #510 seed 601) and deferred issues. Update it whenever something is paused or resumed.

**Why:** the user said forgetting held tasks is important to avoid.

**How to apply:** check this list whenever a heavy job finishes; details are in
`.agents/resume-2026-11-27/HANDOFF-2026-11-28.md`. Related: [[feedback-never-touch-user-clipboard]].
