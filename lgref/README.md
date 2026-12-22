# LGREF — Logic-Based Game Rule Evaluation Framework

Identifies gameplay **rules** from the formal clauses of a GDL game
description, hypothesises their **strategic functions**, measures their
**contributions** by ablation, and turns the result into
objective-conditioned recommendations.

Target: IEEE CoG 2027 full paper (results complete by mid-December 2026).

## Vocabulary

**formal clause → rule → strategic function → measured contribution**

| Term | Meaning |
|---|---|
| Formal clause | One statement in the formal representation (a GDL fact or implication). |
| Rule | A gameplay provision implemented by one or more formal clauses. |
| Strategic function | The strategic role a rule may serve. |
| Contribution | Its measured effect under a stated comparison. |

Rules are grouped by the behaviour their clauses jointly implement, **not**
by shared strategic function. See `docs/lgref-experiments.md`.

## Trust order for the game's rules

1. `RULEBOOK.md` — authoritative
2. the playable implementation (`main.py` → `game.py` → `board.py`)
3. the GDL (`docs/gdl/`)
4. the GGP (`src/ggp/`)

`GameEngine` is not a fourth thing: `AIController` points it at the live
`Game` board, so the harness and the playable game share one move-generation
path. Phase 3 measures exactly the rules `main.py` enforces.

## Layout

```
config/      YAML experiment configs (base.yaml + per-experiment)
core/        manifests, cost accounting, Parquet storage, release integrity
identify/    Phase 1 — clause dependency graph, rule identification
functions/   Phase 2 — function ontology, frozen predictions
experiments/ Phase 3 — agents, matched training, metric collection
analysis/    Phase 4 — effect sizes, variance decomposition, RCI
recommend/   Phase 5 — objective-conditioned recommendations
explain/     Phase 6 — evidence records → constrained prose
report/      Phase 7 — figures, tables, reproduction
reference/   HELD-OUT seed labels — not a package, cannot be imported
```

## Accepted input: GDL in several syntaxes, mixed wherever unambiguous (#637)

LGREF reads a game description written in any of these GDL syntaxes, or in a mix of them, even
within one statement. It groups the description exactly as it groups the same game in the
project's official infix form.

**Statements.**
- A statement that starts with `(` is prefix KIF: `(<= h b1 b2)`, `(not p)`, `(or a b)`,
  `(and a b)`, `?x` variables. KIF is case-insensitive, so its names are folded to lowercase.
- Any other statement is infix or Prolog style, and their operators may be mixed freely:

| meaning | accepted forms |
|---|---|
| rule | `h :- body`, `h <= body` |
| and | `&`, `,` |
| not | `~p`, `not p`, `not(p)`, `\+ p` |
| or | `\|`, `;`, `or`, `or(a, b)` |

**Mixing within a statement.**
- An infix or Prolog body may hold prefix pieces: `(true (control P))`, `(does ?p (mark M))`,
  `(not (q X))`, or a prefix list as an argument, `does(P, (mark M))`.
- A prefix statement may hold infix-style terms: `(<= (legal ?p noop) true(control(?p)))`.
- A prefix head may take an infix body: `(legal ?p noop) :- true(control(?p))`.
- A bracket of space-separated items with no infix operator is a prefix piece. A bracket with one
  item, or with operators, is grouping: `(a)`, `(a & b)`.

**Variables.** `X` and `?x` may appear side by side; they are different variables. `_` names are
variables too.

**Other rules.**
- `X = c` is resolved by substitution, and `X \= Y` means distinct.
- A statement may end with `.` and may span several lines.
- Comments: `%` and `/* */` everywhere. `;` means "or" inside an infix or Prolog-style statement,
  and a comment at the start of a line or after a prefix statement.
- An "or" body becomes one rule per branch, in the order `docs/gdl/build_integrated.py` writes.
- GDL-II (`sees`, `random`) and GDL-III (`knows`) keywords are ordinary names in every syntax.

**Refused, with the line and the reason:**
- a `;` line directly after a statement that ended without `.` (comment, or "or" continuing it?);
- a bracket that holds both space-separated items and an infix operator;
- an uppercase name inside an infix-style term of a prefix statement (variable or constant?);
- two variables that differ only by case (`Pile`, `PILE`);
- a name spelled two ways that differ only by case;
- quoted names, "not" over a conjunction, unbalanced brackets.

**Entry points.** `lgref.gdl_syntax.load(path_or_text)` gives the normalised statements, and
`lgref.gdl_syntax.to_canonical(text)` gives the canonical infix text. `lgref.identify.load` is
unchanged: it reads the official infix form only.

**Proof.** Every dev game loads to the official statements and the official V2.3 grouping when it
is written:
- in five single-syntax variants;
- in five variants mixed per statement;
- in five variants mixed within statements (per literal and per term);
- by hand, for nim, tictactoe and montyhall.

See `tools/gdl_syntax/verify.py` and `lgref/tests/test_gdl_syntax.py`. The plan and the full
mapping are in `docs/paper-a/issue-637-gdl-syntaxes.md`.

## Storage

Raw per-game and per-position records are Parquet, written
**accumulate-only**: every flush is a new part file, nothing is
overwritten, and a re-run adds parts rather than replacing them.

Measured compression on real game records: **92×** (645 B/ply as JSON →
7.0 B/ply as Parquet). The full 24-run sweep is ~46,000 games ≈ **15.3 GB
as JSON, 0.17 GB as Parquet**.

Raw bundles are published as **GitHub Release assets**, and a small
`release_index.json` carrying a **SHA-256 and the run's provenance per
bundle is committed to git**. That checksum is the point: the reproduction
script can prove it is analysing the same bytes the published figures came
from. `verify_bundle` fails loudly on any mismatch.

Uploading is deliberately a human step — `release.upload_command()` prints
the `gh` command rather than running it, because publishing data outside the
machine should not be a side effect of a training run.

## Reproducing a run

Every run is reproducible from one config file plus a seed:

```bash
python -m lgref.run --config lgref/config/pilot.yaml --seed 0
```

Each run writes a `manifest.json` recording git SHA (and whether the tree
was dirty), config hash, seed, wall-clock, machine, engine fingerprint, and
measured cost in core-hours and dollars. The manifest is written at start
with status `running`, so a killed run still leaves evidence it was
attempted.

## Playing the agent by hand

The generality claim should not rest only on benchmark numbers I
produced. The same TD + alpha-beta stack that plays the case study also
plays m,n,k, and on a board that small **exact minimax is computable**,
so every agent move can be graded as it is played:

```bash
python3 lgref/play_mnk.py --m 4 --n 4 --k 3 --depth 3
python3 lgref/play_mnk.py --m 3 --n 3 --k 3 --text
```

Weights are trained from exactly zero at startup, which takes about a
tenth of a second on these boards -- the same learner that needs 800
games on an 8x8 variant needs a handful here, and nothing told it the
difference. Each agent move is annotated `(optimal)` or `(NOT optimal)`
against exact play. `R` restarts, `Q` quits.

The case study itself is played from the game's own entry point:

```bash
python3 src/main.py --ai black --ai-agent td
```

## Cost

This workload is **CPU-bound**: Apple MPS measured at 21.0 vs 21.6 plies/s
on CPU — no GPU benefit. The unit that matters is the **core-hour**, not the
GPU-hour. `CostTracker` records wall-clock and core-hours, converts via an
explicitly recorded rate, and `project()` extrapolates a pilot's measured
rate to the full sweep — which is how the Phase 3 pilot reports a projected
overrun before the sweep starts.

## Held-out labels

`lgref/reference/seed_labels.yaml` holds the designer's **intended**
functions. An intended function is an annotation, a Phase 2 output is a
hypothesis, and only a measured one is supported — these are never
interchangeable, and scoring predictions against labels the pipeline could
see would be circular.

Enforcement is structural: `reference/` has no `__init__.py`, and
`lgref/tests/test_label_isolation.py` walks the AST of every module under
`identify/` and `functions/`, failing the build on any import **or string
literal** naming it. All three leak routes are mutation-tested.
