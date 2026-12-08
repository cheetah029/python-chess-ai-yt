---
name: feedback-no-long-lived-scratchpad
description: "macOS deletes /private/tmp files unmodified for 3 days; long-running jobs, checkouts, scripts and results must live in the repo's .agents/, never only in the scratchpad"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 252cea8a-14f9-463b-9e1e-3eb11c31618d
  modified: 2026-12-04T04:33:06.573Z
---

The session scratchpad is under /private/tmp. macOS's daily cleanup deletes files there that have not been modified for 3 days. On 2026-12-02 it wiped the version-table checkouts and scripts, and the table scheduler then failed in a loop for about 44 hours.

**Why:** multi-day jobs (version tables, races, suite chains, sync loop) outlive 3 days. Reading a file does not protect it, because only modification counts.

**How to apply:**
- Put anything that must survive more than a day in `.agents/` inside the repo: checkouts, scripts, logs, weights and results.
  - Version tables: `.agents/version-table/`.
  - Tools: `.agents/tools/` (suitechain.sh, sync_main.sh, sync_detached.sh, gitlock.sh).
  - Handoff: `.agents/handoff_live.md`.
- Use the scratchpad only for throwaway files.
- Give every long-running loop a failure stop, so it pauses instead of retrying forever. sched2.py pauses after 3 failed jobs in a row.

Related: [[feedback-direct-checkout-editing]], [[project-priority-and-holds]].
