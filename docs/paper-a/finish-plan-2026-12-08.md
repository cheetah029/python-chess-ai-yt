# Paper A: the plan to finish (2026-12-08)

Written before any further implementation, at the user's request. It covers every open item,
the decisions needed, the tests, the measured time, and how long jobs are watched. Nothing
below starts until the user approves the decisions in section 1.

## 0. Where things stand (facts, checked today)

- **Merged:** V2.2 frozen (round 6) with its one test-set run (#502); item 8, the displayed-group
  removals of V1/V2.0/V2.1 (#515); the human-check items from V2.2 (#508); the export (#512);
  the GDL-III history fix (#516).
- **In suites now:** #519 (V2.2 as V2's representative in the tables), #522 (the three knowledge
  games rerun). Both `lgref/tests` suites are running at once (~7 GB); next time they run one
  after the other.
- **Open, not merged:** #521 (human-check analysis script); #450 (repetition rule in the GDL,
  uncommitted fixes in `.agents/gdl-history`).
- **Never done, required by the user on 2026-11-28:**
  1. the Tiny Endgame activation in the GDL;
  2. statement coverage of the engine-vs-GDL lockstep check;
  3. mutation testing of that check (does it catch a broken rule?).
- **Found today:** frozen V2.2 degrades on logically equivalent ways of writing the same game
  (Royal Chess, approximate alignment 0.86 → 0.63 with every transition written as "after this
  move"). The user rules this a defect of the grouping method, to be fixed.
- **Found today:** the sensitivity evidence is partial. Experiment 3 varied V1's edge weights
  (×0.5, ×2, off), the hub cut, the resolution, the coverage tolerance and the overlap
  threshold, one at a time, on the development games, scored by BCubed only. The consensus
  threshold was chosen from 0.5–0.9 by consistency. Leiden was run as a whole-method baseline.
  NOT done:
  - Infomap or any other algorithm;
  - the 16-run count and the search bounds;
  - any V2.2 setting;
  - any combination of settings;
  - any check on consistency or the removal check.
- **The human check must wait.** Its items are V2.2's groups. If the method changes (section 3),
  the items change, so the user and mentor should NOT answer the current page.

## 1. Decisions needed from the user (before anything starts)

**DECIDED by the user, 2026-12-08:** 1.1 the new method is **V2.3** (V2.2 stays as recorded);
1.2 **(b)**: add 4-6 new held-out games as a clean final test, and disclose that the 15 test
games were seen; 1.3 **consistency first** (including the new representation rewrites), then the
removal check, never worse on reference agreement, singletons or merged rules.

**REVISED by the user, 2026-12-08 (later):** 1.3 is replaced by **strictly better, no weights,
no priority order**: a change to V2.2 is adopted into V2.3 only if it is at least as good on every
measure (consistency under every rewrite including the new representations; the removal check;
no one-statement groups, no ungrouped statements, no merged rules), within seed noise, and clearly
better on at least one. The reference sheets break ties only. Candidates that trade off are shown
to the user to decide. **V2.3 is V2.2 plus the changes that pass this rule:** settings are varied
around V2.2's values and algorithms are swapped one at a time inside V2.2's pipeline; nothing is
rebuilt. **The removal check gains two corrections** (computed from existing records, the old
numbers kept beside them): how much of each rule its closest group covers, and a version where
every method is held to the same number of groups, so cutting rules into pieces cannot win it alone.

1. **Version name for the method after these changes.**
   - V2.2's freeze record says a change after the test run is V2.3.
   - The user prefers not to add version numbers for minor changes. But these changes are not
     minor: a representation-invariance fix plus re-tuned settings.
   - Recommendation: call it **V2.3**, keep V2.2 as recorded, and report both.
2. **The test set has been seen.** Every V2.x result on the 15 test games is now known. Tuning
   on development games only and then running once on the test set is still the right
   protocol, but the paper must disclose that the test games were seen before.
   - Option (a): disclose only.
   - Option (b): also add 4–6 NEW held-out games, never looked at, as a clean final test
     (about half a day to write and verify).
   - Recommendation: (b) if time allows by mid-December, else (a).
3. **What the sweep may optimise** (development games only), and in what order:
   1. consistency under every behaviour-preserving rewrite, including the new
      representation rewrites;
   2. the removal check against the reference rule changes;
   3. agreement with the reference sheets (BCubed, purity);
   4. no one-statement groups and no merged rules.

   A setting is adopted only if it is better on 1–2 and not worse on 3–4, with intervals
   over seeds.
4. **Royal Chess stays inspection-only**, never a tuning target (as now).

## 2. GDL: option B for the repetition rule, the Tiny Endgame activation, and the 2026-11-28 checks

One issue each, one branch each, merged in this order: 2a, then 2b. Each step is written as a
short design note in the PR before code.

### 2a. Repetition rule, option B (#450)

**Design**
- **Every step-file rule stays exactly as written.** That includes the ordinary
  `next(F) :- ... does(...)` transitions.
- **A generated block states the same transitions for a candidate turn:**
  `after(F, ROLE, MOVE)`, plus the move-threaded helpers they need. The generated helpers get
  DISTINCT names (suffix `_after`), so no name is used at two arities.
- **The block is produced by `build_integrated_prefix.py` from the same step files.** It is
  never hand-edited, and it is used only by the repetition rule and the Tiny Endgame filter.
- **Kept from today's fixes:**
  - `after_turn(ROLE, MOVE)` as the name of a candidate state;
  - `id_file` / `id_rank` (each coordinate exactly once; the resolver blow-up 65,536 → 8);
  - the converter exemption for `state_repetition_count`;
  - the diagonal-guard allow-list.

**Factors and trade-offs checked**
- **Readability:** all rules stay readable as authored, and the generated block is labelled.
- **Duplication risk:** the two copies of the transitions could drift. A sync test (below)
  regenerates the block and compares it.
- **Size:** about 820 statements, against 597 now.
- **Reasoner cost:** measured per ply for the fast reasoner and the resolver, before and after.
- **LGREF reading:** handled by section 3, not by the GDL.
- **Correctness:** exact, verified by the lockstep check.

**Tests (all targeted; full suites only before merge)**
1. **Lockstep, engine vs GDL, every ply:** random games run to the end; repetition-seeking
   scenarios (at least 50 forbidden moves); promotion, manipulation, bishop and knight
   scenarios.
2. **Sync:** the generated block equals a fresh generation from the step files.
3. **Dialects:** prefix and infix give the same legal moves.
4. **Reasoners:** fast = resolver on Royal Chess. Per-ply time is reported: resolver ≤ 2 s,
   fast ≤ 0.05 s.
5. **Arity:** no predicate is called at an arity nothing defines.
6. **Statement coverage of the lockstep check (2026-11-28 requirement):** every repetition and
   Tiny Endgame statement fires at least once in the lockstep games.
7. **Mutation testing of the lockstep check (2026-11-28 requirement):** for each repetition and
   Tiny Endgame statement, delete it or negate one condition, and require the lockstep check
   to catch the change.
   - Kill rate reported per area.
   - Every surviving mutant is explained or turned into a new scenario.
   - Run one mutant per fresh worker, with a 3.5 GB cap per worker, through memguard. The
     earlier single-process run reached 10 GB.
8. **The 27 failing LGREF tests and 3 failing GDL text tests:** classified one by one as
   (i) a pinned count or fingerprint that legitimately changes, updated with the reason;
   (ii) a test that assumed the old form, updated; or (iii) a real regression, fixed.
   The classification goes in the PR.

**Measured time:**
- implementation: about 1 h;
- targeted tests: lockstep 1 min, GDL-related files about 2 min (`tests`) and 18 min
  (`lgref/tests`);
- mutation run: to be measured on the first 10 mutants before committing to the whole run
  (about 50–80 statements);
- full suites: 75 min.

### 2b. Tiny Endgame activation (new issue)

- **Rule work first:** read `RULEBOOK.md` and `docs/key-rule-differences.md` in full; state the
  activation rule and its differences from standard chess at the top of the design note; ask
  the user about anything ambiguous.
- **Encoding:** written in the same option-B style, using the generated candidate-turn block.
- **Tests:**
  - lockstep scenarios that switch the rule on, keep it on, reset it and switch it off, with
    the engine's Tiny Endgame enabled (it is disabled in the lockstep today, because the GDL
    lacks the activation);
  - coverage and mutation testing as in 2a;
  - the existing Tiny Endgame filter tests.
- **Measured time:** about 1–2 h, plus targeted tests and full suites (75 min).

### 2c. After 2a and 2b merge
- **Royal Chess page:** rebuilt with categories for the repetition rule and the Tiny Endgame
  activation.
- **The faithfulness audit** (`docs/gdl/faithfulness-audit.md`) is updated rule by rule.

## 3. The grouping method: representation invariance and a complete sweep (V2.3)

### 3a. Make invariance measurable first (before changing the method)

**New behaviour-preserving rewrites,** added to the six that exist and verified exactly as they
are (same roles, initial state, legal moves, successors, endings and payoffs on the state set):

| new rewrite | what it does |
|---|---|
| successor-relation form (option A) | every transition as "F holds after ROLE makes MOVE", with `next` bridged |
| duplicated successor block (option B) | the transitions stated twice: as written, plus a candidate-turn copy |
| `next` through a helper | a transition's body moved into a helper predicate that `next` calls |
| `legal` through a helper | the same for legality rules |
| argument order of `does`-reading helpers | permuted |

- **Measure frozen V2.2 (and V1, V2.0, V2.1)** on all rewrites, on the 8 development games and
  on Royal Chess (inspection), with the consistency measure: groupings compared through each
  rewrite's provenance map.
- **This gives the baseline.** It shows how badly each version fails on which representation.
- **Time:** writing and verifying the rewrites about 2 h; measuring about 30 min.

### 3b. Fix the method for invariance (declared before code)

- **Likely direction:** read the action a statement is about from where the move term actually
  flows, not from the literal keywords `does` and `next`.
  - A predicate whose argument is always bound to the move of `does` (directly or through a
    bridge rule) counts as reading that action.
  - A relation that `next` is defined through counts as a transition relation.
  - Generated duplicate blocks are grouped with what they duplicate, by provenance-free
    structural matching.
- **The exact rule** is written in a dated declaration before code.
- **Acceptance (development games):**
  - consistency under the new rewrites at least the six old rewrites' level, minus 0.01;
  - no development criterion worse than V2.2's.

### 3c. The sweep: every hand-chosen value, and the alternative algorithms (development only)

**Values varied** (each one at a time over a range; then a small grid of the 3 most
influential):

| setting | now | values tried |
|---|---|---|
| edge weights: legality, shared state, same definition, across a turn, direct use | 3 / 2.5 / 2 / 1.5 / 1 | each ×0, ×0.5, ×2; plus all equal |
| ending edge | off | 0.25, 0.5 |
| co-activation, co-use edges | off | 0.5, 1 |
| hub cut (share of statements reading a fact) | 8% | 4, 6, 10, 12, 16% |
| coverage tolerance for the resolution | 3% | 0, 1, 2, 5, 10% |
| resolution search bounds / steps | 0.5–64 / 10 | 0.25–128; 6, 14 steps |
| consensus runs | 16 | 4, 8, 32, 64 |
| consensus share to keep a pair together | 0.9 | 0.5, 0.6, 0.7, 0.8, 0.95, 1.0 |
| V2.2 rule-level options (keys, helper placement, completion ties) | as frozen | each switched off; alternatives from rounds 3–7 |

**Algorithms compared inside the same pipeline** (same graph, same consensus, same rule level):

| algorithm | how it works | expected strengths / weaknesses |
|---|---|---|
| Louvain (now) | greedy modularity, then aggregation | fast; order-dependent; can give badly connected communities |
| Leiden | Louvain plus a refinement step guaranteeing connected communities | fixes disconnected communities; slightly slower; same modularity objective and resolution limit |
| Infomap | compresses the description of a random walk; groups where the walk stays | no resolution parameter; different objective; can lump or shred on dense graphs |
| Walktrap, fast-greedy, label propagation, leading eigenvector | random walks / greedy agglomeration / label spreading / spectral | standard comparators |

All of these are in igraph, which is already installed: no download needed. Leiden was only
ever run as a whole-method baseline (V1-level), never inside V2.x's pipeline. Why it showed no
gain there is part of what this answers.

**Scoring:** every variant on the 7 small development games with consistency (6+5 rewrites,
5 seeds), BCubed (30 seeds), purity and singletons. The removal check on the 7 small games for
the top 5 variants. Homestead's removal check (about 4 h warm cache) only for the final 1–2.

**Selection:** by the rule in section 1.3, with seed intervals; iterate at most twice (sweep →
adopt → re-sweep the neighbourhood).

**Time:** to be measured on the first variant before the full run.
- Estimate: about 15–20 min of compute per variant (consistency dominates), about 60 variants.
- At 3 jobs in parallel that is about 6 h of machine time, done in batches with results saved
  per variant (resumable).
- If the first measurement is much slower, I report it and propose a cheaper metric order
  before spending the time.

### 3d. Freeze V2.3 and run once
- **User approval first** (Royal Chess page with V2.3).
- **Then freeze:** test-set run once (about 45 min plus the three knowledge games about
  11 min); new held-out games if decision 1.2(b); final Royal Chess page; tables; then the
  human check is rebuilt from V2.3 and answered; then the export.

## 4. How long jobs are watched (every job over 20 minutes)

- **Every long job writes a progress line per unit** (per game, variant, mutant or test file)
  with a timestamp, to a log in `.agents/`.
- **Before launch** I write down the expected rate, measured on the first unit.
- **I check at the expected milestones.** A job more than 2× behind its measured rate, or with
  no new progress line for 2× the slowest unit seen, is inspected at once, with a stack dump.
  It is stopped if it is stuck, never left running.
- **No more than 3 heavy jobs, through memguard;** the two suites of one project never run at
  once.

## 5. How the user is kept informed

- **Before each step:** what it changes in the method or the claims, in plain terms.
- **After each step:** the result, what it means for the paper, and anything that went
  differently from the plan.
- **Any finding that could change a reported number** is reported the moment it is found, with
  its effect, not at the end.

## 6. Order and calendar (measured estimates; elapsed time, jobs in parallel where safe)

| day | work |
|---|---|
| 1 | merge #519, #522, #521; 2a design + implementation + targeted tests; 3a rewrites + baseline measurement in parallel |
| 2 | 2a mutation run + full suites + merge; 2b; 3b declaration + implementation |
| 3 | 3c sweep (machine time about 6 h) + selection; homestead check for finalists |
| 4 | user approval of V2.3; freeze; test-set run; Royal Chess page; tables; human check rebuilt |
| 5 | human check answered (user + mentor about 18 min each); analysis; export |

Mid-December remains reachable if decisions 1.1–1.3 are made today.
