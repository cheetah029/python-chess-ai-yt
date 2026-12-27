---
name: correct-at-writing-time
description: User 2026-12-27 - make code and GDL correct WHILE writing it; reviewers and later tests are no substitute; the user found 245 unsafe GDL rules no check of mine had looked for
metadata:
  type: feedback
---

Errors must be prevented when the text is written, not only detected afterwards. If the user is the one who notices, I have failed.

**Why:** on 2026-12-27 the user saw one unsafe rule in integrated.gdl. 245 of 776 statements were unsafe, plus 13 in nine experiment games. Every check ran on our own tolerant reasoner; none compared the files with the GDL specification. The commit that added the rule had itself just repaired an unbound variable.

**How to apply:**
- Before writing anything in a language, format, statistic or method defined elsewhere, open that definition and list its conditions; write each line to meet them. For GDL: name the positive condition that binds every variable of the head, of `~` and of `distinct`.
- Builders and loaders refuse invalid output, so it cannot be saved or used.
- When one error is found or repaired, search every file for the same kind before finishing.
- "It works in our program" is never evidence that it is valid. Never write "valid", "complete" or "exact" without naming the standard and what was checked.
- Do not promise zero errors; say what was checked and what was not.

Related: [[feedback_plan_and_validate_everything]], [[feedback_nothing_left_unexamined]]
