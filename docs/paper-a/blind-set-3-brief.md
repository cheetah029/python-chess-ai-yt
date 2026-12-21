# Brief: the third blind rewording set

Prepared 2026-12-19 by the coordinator. This brief is for a fresh agent.

## Why a third set

The second set (#547, branch `claude/blind-rewording-set-2-547`) became development data on
2026-12-19. The coordinator had read its family summary, and V2.3 is changing again (#612:
the pooling guard, 12j). Its families are now development data, like the first set's.

## Blindness, in both directions

- **The writer has never seen:**
  - any grouping output;
  - V2.3's code (`lgref/identify/v2.py`, `lgref/identify/v23.py`, `lgref/bench/methods.py`);
  - the declarations (`docs/paper-a/lgref-v2*-declaration.md`), results docs, diagnoses or run
    files;
  - the second set's code or tests.
- **It may read `lgref/bench/rewrites.py` only for the interface:** the `(forms, provenance)`
  return, `verify`, and the provenance conventions. It must not read the comments describing
  existing families beyond their names.
- **Nobody working on V2.3 sees the set until the freeze.** This includes the coordinator and
  the V2.3 agent. The writer works in `.agents/blind3/` on the branch
  `claude/blind-rewording-set-3`, pushes that branch, and never opens a PR.
- **The writer's final report says only:**
  - branch and commit;
  - the number of families;
  - whether every family and every broken twin passed or failed `verify` on all dev games;
  - the test counts.
  It never names or describes a family, an idea or a rewritten statement.

## What to write

- **3 to 5 new behaviour-preserving rewrite families** in `lgref/bench/rewrites.py`, in a new
  list `BLIND3_REWRITES`. Existing lists stay unchanged.
- **General:** each family reads GDL keywords and rule shapes only, never game-specific names.
- **Each one:**
  - returns `(forms, provenance)`;
  - gives every new statement its source statements as provenance, and pure plumbing an
    EMPTY provenance (as in #526);
  - is shown exact by `rewrites.verify` on **every development game** (the 18 in the current
    dev split);
  - has a deliberately broken twin that `verify` must reject.
- **Not a restatement of an existing family.** These are already used, and are development
  data:
  - `scramble`, `reorder`, `extract`, `inline`, `duplicate`, `permute`;
  - `successor_relation`, `successor_block`, `next_helper`, `legal_helper`, `permute_does`;
  - `guarded_successor`;
  - `case_split`, `unfold_cases`, `implied_legal`, `keyword_reads`, `share_condition`;
  - the second set's `chain_body`, `constant_table`, `negation_union` and `pack_args`.
- **Tests:** a test file that checks every family, and its broken twin, on all dev games.
- **No grouping method is run by the writer.** Someone else measures, after the freeze.

## Measurement (after the freeze, not by the writer)

- Experiment 4 consistency (projected BCubed) of the frozen V2.3 and of V2.2 under each new
  family.
- The games, seeds and split are as the coordinator sets them at that time.
- It is reported as the final blind check, without any further design change.
