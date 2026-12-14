---
name: feedback-never-cap-games
description: NEVER use a move/turn/ply cap or truncate any game (training, races, data collection) without asking the user first; only memory-overload prevention may pause/stop work without asking.
metadata:
  type: feedback
---

User rule (2026-12-05), said with emphasis after finding the 250-ply cap in Royal Chess TD training
(it discarded 206 of frame_w71's 360 training games): "you should NEVER USE A CAP without asking me
first ... Just stop using move caps altogether; never truncate a game unless I say so." No Royal
Chess game run so far has exceeded about 2,000 turns, and every game is finite by the rules.

Pausing or stopping is allowed WITHOUT asking only to prevent memory overload (crashing the user's
computer is the first priority). For any other reason, ask first.

**Why:** caps silently censor data (capped games were thrown away or scored as draws), which corrupted
training and earlier measurements (#204, the 2026-11-27 depth race). See also
[[feedback-offline-accuracy-over-speed]], which already banned caps in strength measurements; this
extends it to EVERYTHING, training included.

**How to apply:** every engine/game created for training, races, measurement or LGREF experiments runs
uncapped (engine max_turns=10**9 or None). Never add max_turns, ply limits, rollout caps on whole
games, or watchdogs that stop games. Tests must fail if a Royal Chess training or measurement path can
cut a game short. If some algorithm seems to need a cap, ask the user first.
