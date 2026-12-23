---
name: feedback-plain-language-questions
description: "Decision questions to the user must be self-explanatory in plain words — no internal labels (DC1, criterion D, R1′, C13, M, pattern B) unless defined right there."
metadata:
  node_type: memory
  type: feedback
  originSessionId: 252cea8a-14f9-463b-9e1e-3eb11c31618d
  modified: 2026-12-07T00:45:59.507Z
---

On 2026-12-06 the user said my AskUserQuestion descriptions used "very vague and niche terms,
acronyms, or abbreviations like DC1 or criterion D that I don't know the meaning of at all", so
they chose my recommendation with only a vague understanding; asking for clarification costs them
an "Other" round-trip and delays the decision.

**Why:** the user makes the design decisions for Paper A; an unclear question makes their choice
meaningless and slows the work.

**How to apply:** in every question to the user (AskUserQuestion and plain text):
- Name things by what they are ("the check that removes each displayed group and compares the
  game to the reference rule change"), not by agent labels (criterion D, DC1, R1′, C12/C13, M,
  amendment N, (i)/(iii)).
- Say what each option changes in practice and what it costs, with a concrete example.
- Keep it short but self-contained: someone who missed the agent reports must understand it.
Related: [[feedback-develop-until-approved]].

**Repeated 2026-12-21, more strongly:** the user could not answer two questions and wrote that
"C3F", "peg_solitaire", "strict pair rule", "touching" / "any useful" are cryptic, code-like
jargon. So game IDs, version codes and measure names need explaining too, not only agent labels:
- versions: say "the version before the last fix" or "random grouping (V0)" with a one-line
  meaning, never a bare code;
- games: "Peg Solitaire (a one-player jumping puzzle)", not `peg_solitaire`;
- measures: describe what is computed ("remove each group and see whether the game changes the
  way removing the real rule does"), never just its name;
- before any decision, explain each concept from scratch with a small example.
