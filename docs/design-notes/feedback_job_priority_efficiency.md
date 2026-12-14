---
name: feedback-job-priority-efficiency
description: "No background priority (taskpolicy -b) for heavy jobs; more than 3 heavy jobs is fine while memory is safe (user, 2026-12-05); memory safety comes from memguard"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 252cea8a-14f9-463b-9e1e-3eb11c31618d
  modified: 2026-12-04T15:48:22.640Z
---

Do not start races, training or other heavy jobs under macOS background priority (`taskpolicy -b`) or anything else that noticeably slows them. Plain `nice` is fine.

**Why:** on 2026-12-04 the user declined background priority. They said efficiency matters more, as long as the memory guard catches memory pressure. The idea came from the #466 copy-lag investigation, and #469/#471 already fixed the window freezes it was meant to prevent.

**How to apply:** keep memguard (job limit, watchdog) as the protection. Don't add CPU or QoS throttling to memguard or job scripts unless the user asks.

**Update 2026-12-05:** the user said "Running more than 3 heavy jobs is fine as long as memory is safe." This relaxes CLAUDE.md's "at most 2-3 heavy jobs". The memory rules still hold: memguard's `--min-free-gb 6` gate, the watchdog (stops jobs below 2 GB free or above 8 GB swap), and stopping everything on memory pressure. **How to apply:** start heavy jobs with `memguard.py run --max-jobs 6 -- ...` so the job count no longer blocks them while the free-memory gate still does. Watch `memguard.py status` before adding more.

**Leave room for the user's own apps (user, 2026-12-05: "make sure my computer memory usage doesn't crash" with other apps open):** start heavy jobs with `memguard.py run --max-jobs 6 --min-free-gb 8 -- ...` (8 GB must be free first). Run the watchdog as `python3 ~/.local/memguard/memguard.py watch --critical-gb 4 --poll 10 --log ~/memguard.log`, which stops the newest heavy job below 4 GB free or above 8 GB swap and checks every 10 s. Restart it with those flags in every new session.

Related: [[feedback-no-long-lived-scratchpad]], [[feedback-never-touch-user-clipboard]].
