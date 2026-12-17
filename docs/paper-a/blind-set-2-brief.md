# Brief: the second blind rewording set (#547)

Prepared 2026-12-14 by the V2.3 agent. **Not yet run.** This brief is for a fresh agent.

## When it may run

This set is V2.3's final invariance check, so V2.3 must not have seen it.

- It is generated **only after the final V2.3 is settled**: amendment 10 decided, and the
  coordinator's explicit go given.
- Otherwise it must at least be **kept unseen by V2.3's design**:
  - it is written on its own branch, which the V2.3 agent never checks out, reads or merges;
  - it is merged only after V2.3 is frozen.
- If any V2.3 change is made after the set has been read by anyone working on V2.3, the set
  becomes development data, as the first set (#535 / PR #537) did on 2026-12-08, and a third
  set is needed.

## Who writes it

A new agent that has **never seen**:
- any grouping output;
- V2.3's code (`lgref/identify/v2.py`, `lgref/identify/v23.py`, `lgref/bench/methods.py`);
- the declarations (`docs/paper-a/lgref-v2*-declaration.md`), results docs, diagnoses or run
  files.

It may read `lgref/bench/rewrites.py` only for the interface: the `(forms, provenance)`
return, `verify`, and the provenance conventions. It must not read the comments describing
earlier families beyond their names.

## What to write

- **3 to 5 new behaviour-preserving rewrite families** in `lgref/bench/rewrites.py`, in a new
  list `BLIND2_REWRITES`. Existing lists stay unchanged.
- **General:** each family reads GDL keywords and rule shapes only, never game-specific names.
- **Each one:**
  - returns `(forms, provenance)`;
  - gives every new statement its source statements as provenance, and pure plumbing an
    EMPTY provenance (as in #526);
  - is shown exact by `rewrites.verify` on every development game;
  - has a deliberately broken twin that `verify` must reject.
- **Not a restatement of an existing family.** These are already used, and are development
  data:
  - `scramble`, `reorder`, `extract`, `inline`, `duplicate`, `permute`;
  - `successor_relation`, `successor_block`, `next_helper`, `legal_helper`, `permute_does`;
  - `guarded_successor`;
  - `case_split`, `unfold_cases`, `implied_legal`, `keyword_reads`, `share_condition`.
- **Ideas the writer may consider** (it chooses freely; none is required):
  - De Morgan / negation-as-helper forms;
  - splitting a conjunction across chained helpers;
  - merging two rules with the same head into a disjunctive helper;
  - renaming fluents through a bijective wrapper;
  - moving a ground condition into a fact table;
  - reordering arguments behind an argument-permuting relation.
- **Tests:** a test file that checks every family, and its broken twin, on all dev games.
- **No grouping method is run** by the writer. Someone else measures, after the go.

## Measurement (after the go, not by the writer)

- Experiment 4 consistency (projected BCubed) of the final V2.3 and of V2.2 under each new
  family.
- The games, seeds and split are as the coordinator sets them at that time.
- It is reported as the final blind check, without any further design change.
