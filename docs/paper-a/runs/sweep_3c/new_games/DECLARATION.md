# New-games check of frozen V2.3 (12k) against the order-free version (12l at 39a8778)
Written 2026-12-23 10:50, before any game existed. Time box: 60 minutes, then score whatever is ready.

- 8 original games by two authors who are told nothing about the methods, their difference, or any grouping.
- Each author writes the answer key (which statements make up each rule; a statement may be in several) before anything is grouped.
- No game is dropped or edited after grouping. A game that fails check.py by the time limit is left out, and that is reported.
- Main measure: BCubed F1 against the key, mean over games, seeds 0-4. Also per game: better / same / worse, using the study's cell rule
  (every seed of one version above every seed of the other).
- Second: rewording consistency on `scramble` and `reorder` (5 seeds).
- Third: three blind reviewers (Sonnet, Opus, Haiku) on the games whose seed-0 groups differ, with the same packets as before.
- **"Not worse"**: mean F1 difference (12l - 12k) at least -0.01, AND no more games worse than better by the cell rule.
- The blind votes are reported whatever they say; they do not decide alone, because few games will differ.
