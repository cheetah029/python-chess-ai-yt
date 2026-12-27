---
name: handoff-realtime-and-read-after-compaction
description: Keep .agents/handoff_live.md current in real time with an explicit open list, and read it first after every compaction; never forget either
metadata:
  type: feedback
---

The user, 2026-12-26: "When context compacts the session handoff should have been updated in real time and you must also read the session handoff right after the compaction, make sure you never forget to do both of these things." And: "you must not forget about everything that is still open."

**Why:** compaction can come at any moment, and open items were dropped or left half done.

**How to apply:** after every result or decision, append to `.agents/handoff_live.md` (time from `date`). Its last section holds the OPEN LIST; strike an item only when closed under [[nothing-left-unexamined]]. The first action after a compaction is to read the end of that file, before anything else, also when the summary looks complete.
