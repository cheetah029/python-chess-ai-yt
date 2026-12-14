---
name: feedback-never-blind-evaluation
description: Never fix an evaluation problem by removing features (e.g. ranks/files); the evaluation must see everything and learn by itself when material matters. Enforced by the blindness test.
metadata:
  node_type: memory
  type: feedback
  originSessionId: 252cea8a-14f9-463b-9e1e-3eb11c31618d
  modified: 2026-12-06T01:30:05.486Z
---

Never propose making the evaluation blind to any part of the state (e.g. dropping rank/file
features so material gets more credit). The evaluation should LEARN by itself when material
matters and when it matters less. "Don't ever leave the evaluation blind to something. That
should be covered in the blindness test." (user, 2026-12-05)

**Why:** blind spots are invisible in play and have cost games before (boulder, tiny endgame,
repetition — see lgref/tests/test_evaluation_blindness.py). A fix that removes information
trades one defect for a hidden one.

**How to apply:** fixes for mis-weighted learning go into the learning (data, training, feature
interactions the learner can use), never into removing features. Any extractor a player can be
built with, including after decorrelation drops, must pass the blindness audit. Related:
[[feedback-general-evaluation]], [[feedback-design-strictly-better]].
