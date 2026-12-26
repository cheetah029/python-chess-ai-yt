# New-games check (2026-12-23): frozen V2.3 (12k) against the order-free version (12l at 39a8778)

Eight original games written after both versions were fixed, each with its author's answer key. The rules of the
test (DECLARATION.md) were written before any game existed; the files were hashed before any grouping (HASHES.txt).

- Seed 0: the same groups in all 8 games, so there was nothing for blind reviewers to compare.
- BCubed F1 against the keys, seeds 0-4: 0 better / 8 no difference / 0 worse, mean +0.0011. **Not worse.**
- Reordering: 12l identical in 40 of 40 runs; 12k in 35 of 40 (wellbeds 1 of 5, shrineraid 4 of 5).
- Limits: small games (49 to 77 statements), written by AI. The authors opened no method file, but the project's
  notes load into every session's context automatically; they mention grouping in general terms.

## Repeated on 2026-12-25

The check was repeated because the method had changed since 39a8778.
- At 0d94a12: heralds_and_lancers lost 0.0107 (a renamed helper that fits its base in two ways had no base). The cause
  was a rule added on 12-23. The method was repaired, so this game is no longer untouched evidence.
- At a12a69c: 0 better / 8 no difference / 0 worse, mean +0.0011, and the same groups at seed 0 in all 8 games.
- At 18456c0: against 12k, 5 better / 2 no difference / 1 worse, mean +0.0056.
- **At 3d447f5, the final method** (`final/`): against 12k, 6 better / 0 no difference / 2 worse, mean +0.0323.

| game | difference |
|---|---|
| pearl_divers | +0.0648 |
| wellbeds | +0.0583 |
| shrineraid | +0.0485 |
| spice_stalls | +0.0432 |
| springdash | +0.0335 |
| heralds_and_lancers | +0.0223 |
| glasshouse | -0.0062 |
| kilnyard | -0.0063 |

- The losses: in glasshouse the counter of moves left goes with the ending rules that read it, and the author's key separates endings from scoring. In kilnyard the cart's table goes to
  gathering and the number comparison to winning; the key files both under more rules than one group can show.
- Writing order (`scramble`, `reorder`, 80 runs): 0 change for the final version, 5 for 12k.
- **These games are no longer independent evidence for all of V2.3.** Between 12-23 and 12-25 the scores of heralds_and_lancers,
  kilnyard, springdash, wellbeds, spice_stalls and glasshouse led to a repair, a refusal or a narrower rule, and the last step was adopted
  after its scores on all eight were seen. Only the first check above,
  at 39a8778, was made on games nobody had looked at.
