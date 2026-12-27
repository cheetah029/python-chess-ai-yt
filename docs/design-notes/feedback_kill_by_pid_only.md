---
name: kill-by-pid-only
description: Stop programs only by PID after checking they are mine; never pkill by pattern (a stray -x on 2026-12-26 matched every command line)
metadata:
  type: feedback
---

Stop only programs I started, by PID, after checking the working directory (`lsof -a -p PID -d cwd`). Never `pkill -f PATTERN`.

**Why:** on 2026-12-26 `pkill -f 'PATTERN' -x` treated `-x` as a second pattern and signalled every process of the user with "-x" in its command line. Only my own waiting scripts died, by luck.

**How to apply:** `for p in $(pgrep -f X)`, check the cwd or the command, then `kill $p`. Preview the matches with `pgrep -fl` first. See `feedback_never_touch_user_clipboard.md`.
