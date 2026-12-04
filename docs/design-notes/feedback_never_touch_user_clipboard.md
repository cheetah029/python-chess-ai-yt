---
name: feedback-never-touch-user-clipboard
description: Never write to the user's clipboard, play sound or open windows, even to verify isolation; verify read-only.
metadata:
  type: feedback
---

Never write to the user's real clipboard (no `pbcopy` of markers), never play sounds and never
open windows on their machine, not even to check that the tests are isolated. On 2026-11-28 I
pbcopy'd "BEFORE", "MARKER-BEFORE" and "MARK2" to verify the clipboard fix, and the user saw them
in their clipboard history.

**Why:** the user's clipboard, speakers and screen are theirs. Test runs had already overwritten
the clipboard and played move sounds, and the verification repeated the harm.

**How to apply:** to check, READ only: compare `pbpaste` before and after a run, or test inside
`$HOME/.local/memguard/isolated.sh` (fake pbcopy/pbpaste, dummy SDL audio/video). Run every test
or experiment through isolated.sh. Related: [[feedback-direct-checkout-editing]].
