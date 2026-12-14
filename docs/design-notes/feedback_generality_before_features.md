---
name: feedback-generality-before-features
description: A new evaluation feature is general only as visibility (preventing blindness); any payoff it carries must be learned, never hand-set, because a fixed payoff may be wrong on an unseen game. Generality first.
metadata:
  type: feedback
---

On PR #461 (the "armed"/pin features), the user said (2026-12-05): a feature like "pin" is not general
unless it is just there to prevent blindness. If it adds any positive or negative payoff to the
evaluation, that payoff is subjective and could be wrong on a new, unseen game with different rules.
"Preserve generality first before applying something like that." The user agreed to keep #461 as a
draft until the colour bias is fixed for it and training is reliable.

**Why:** the project's evaluation must transfer to unseen GDL games; hand-set signs or values encode
one game's strategy.

**How to apply:** a feature derived from the rules may only add VISIBILITY (counts the learner can
weigh). Its weight, sign included, comes from learning on the game at hand, never from a prior,
initial value, bonus or penalty chosen by hand. Check a new feature on a second game and a modified
rule. Related: [[feedback-general-evaluation]], [[feedback-never-blind-evaluation]].
