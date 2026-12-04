---
name: feedback-job-priority-efficiency
description: "Don't run heavy jobs under macOS background priority (taskpolicy -b); job speed matters more, memory safety comes from memguard"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 252cea8a-14f9-463b-9e1e-3eb11c31618d
  modified: 2026-12-04T15:48:22.640Z
---

Do not start races, training or other heavy jobs under macOS background priority (`taskpolicy -b`) or anything else that noticeably slows them. Plain `nice` is fine.

**Why:** on 2026-12-04 the user declined background priority. They said efficiency matters more, as long as the memory guard catches memory pressure. The idea came from the #466 copy-lag investigation, and #469/#471 already fixed the window freezes it was meant to prevent.

**How to apply:** keep memguard (job limit, watchdog) as the protection. Don't add CPU or QoS throttling to memguard or job scripts unless the user asks.

Related: [[feedback-no-long-lived-scratchpad]], [[feedback-never-touch-user-clipboard]].
