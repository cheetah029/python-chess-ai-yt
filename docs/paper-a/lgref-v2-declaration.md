# LGREF V2.0: declaration before building (#423)

**Status (2026-12-01).** V2.0, declared here, was frozen (`lgref-v2-freeze.md`) and run (`results-v2.md`). **V2.1 represents V2 in Paper A** (the user's decision, 2026-12-01, #456). V2.1 keeps V2.0's candidates and changes only the rule level (`lgref-v21-declaration.md`). V2.0 is reported as superseded, in the appendix "Superseded versions" of `grouping-version-tables.md` (#485).


Written **before any V2 code exists and before any V2 run**, as
`docs/strictly-better-method.md` asks: what V2 is, which of its
settings are still open, how each open setting will be fixed (on the
development set only), and the comparison that will decide V2 on the
test set. The design itself is the proposal,
`docs/paper-a/lgref-v2-proposal.md` (#411), components C1 to C10 as
written there. This document adds nothing to the design except where the
proposal leaves a choice open; every such choice is listed under "Open
settings" with the rule that will fix it.

Numbering (`docs/lgref-versions.md`): V2 is a new major version, because
it changes what decides which statements go together. The frozen build
will be **V2.0**. A fix after the test run is V2.1, run on both sets and
reported beside V2.0, never in its place.

## Disclosure: test-set numbers already seen

While reading the code that V2 must plug into, the author of this
declaration saw published test-set tables (`results-test-tables.md`
and the #410 grouping-version tables, which include the test rows for
V0, V1 and the baselines). No V2 result exists, so none was seen.
Nothing below is chosen because of a test number: every open setting is
either fixed here a priori, with its reason, or fixed later by a rule
stated here that reads development runs only. The test set stays
unspent in the sense of the proposal (a game is spent only when LGREF
is tuned on it).

## What V2 is

V2 has two outputs for each game.

- **Ablation candidates** (C1 to C4): the groups that become
  interventions and are scored by the objective metrics.
- **The rule level** (C8 to C10): one grouping shown as the game's
  rules. It is what consistency, BCubed (subjective) and the blind
  ratings (subjective) see. It does not change the ablation candidates.

### The community level (C5, C7)

The top of the hierarchy is a **consensus** of V1's community detection
on V1's graph **with the terminal edge weight set to 0** (C7, supported
by subjective evidence only).

1. R = 16 runs. Run i uses Louvain seed `16 * seed + i` and a statement
   order drawn by `random.Random(16 * seed + i)` (a permutation of the
   description's statements). Each run builds the typed graph on the
   permuted statements, calibrates its own resolution with V1's coverage
   rule (tolerance 0.03), and partitions the non-generic statements
   (V1's hold-out). Communities of one statement count as unclustered.
2. For every pair of statements, the share of the 16 runs that put them
   in the same community.
3. Two statements are linked when that share is at least the consensus
   threshold t (open, below). The consensus communities are the
   connected components of the links with two or more statements.
4. On these communities, V1's own steps, unchanged: the overlap step (a
   statement also joins a community holding at least 25% of its edge
   weight) and the reattachment of generic board updates to every
   community they serve. Those two steps have no tie-breaks.

R = 16 is fixed a priori (not tuned): it gives shares in steps of
1/16, fine enough to separate every threshold of the grid below.

### The candidates (C1 to C4)

- **C1, leaves.** Every statement is a candidate of its own.
- **C2, the hierarchy.** Inside each consensus community, the community's
  own statements (its core, not its shared members) are merged
  agglomeratively on the C7 graph by **average linkage**: the
  similarity of two clusters is the total edge weight between them
  divided by the product of their sizes. Each step merges the pairs at
  the highest positive similarity; **pairs tied at that similarity are
  merged in the same step** (as link communities do), so no tie-break
  depends on statement order. Every cluster formed is a candidate. The
  community itself, with its shared members, is the top candidate.
- **C3, name-token groups.** The `name_tokens` baseline's groups,
  unchanged, are candidates beside the hierarchy.
- **C4, procedures.** A one-statement candidate is ablated by deletion.
  A candidate of two or more statements is ablated by the ownership
  split and by whole-group deletion, and both are reported.

Duplicates: within a procedure, an intervention identical to an earlier
one (same removed statements, same relaxations) is dropped. Candidate
order (it breaks the last tie in `report.closest_ablation`): leaves in
description order, then each community's merges in the order they were
formed, then the communities, then the name-token groups.

### The rule level (C8, C9, C10), all supported by subjective evidence only

- **C8, setup.** All initial-state statements (`init`) form one setup
  group, taken out of whatever community held them.
- **C9, finer groups.** Every other consensus community is split along
  name tokens, by the rule fixed below (open).
- **C10, no extra overlap.** Each statement is shown in one group only,
  its core group. Shared members (V1's overlap step and generic board
  updates) are listed apart, not as members, so the rule level has no
  overlap of its own.

### The ranking and the budget (C6)

V2 ranks its interventions **without any reference**: valid interventions
that change something first (validity and change are measured against
the unmodified game only), ordered by **focus**, the largest share of the
intervention's changed atoms that fall in one action type
(`ablation_metrics.scatter`, the `concentration` field). Invalid, empty
and inert interventions come last. The tie-break among equal focus is
open (below).

**Budget-matched V2** (`lgref_v2_top_k`): per game and procedure, V2's
top k interventions, where k is the number of V1's interventions on that
game under that procedure (V1's group count). It is scored exactly like
any method, from the same rows.

## How the procedures pair up in the tables

The tables of `grouping-version-tables.md` are per procedure. V2's
**ownership** column is C4's procedure: leaves deleted, groups split by
ownership. Its **delete-group** column deletes every candidate. Against
V1, V2's ownership column is compared with V1's ownership column (the
primary table) and V2's delete-group column with V1's delete-group
column.

**How ownership is computed for an overlapping candidate.** The
ownership split asks whether exactly one other *unit* consults a guard,
so it depends on the other groups present. The proposal does not say
which other groups a V2 candidate is split against. It is fixed here, a
priori, so that V2 reproduces the development evidence it rests on:
**each candidate is split against the level it comes from.** A
name-token candidate against the name-token grouping (as the
`name_tokens` method; E3's Corridor `no_blocking`), a community against
the consensus communities (as V1), and a merge against the consensus
communities with its own community replaced by the clusters present
when the merge was made. Statements in no group are units of their own,
as in V1. A validation test checks that the name-token and community
candidates reproduce the interventions of the `name_tokens` method and
of V1 with these communities.

## V0 re-drawn to V2's shapes

`random_matched_v2`: V2's whole output under a seeded random permutation
of the statements: every candidate, every ownership context and the rule
level are mapped through the same permutation, so the number, sizes,
nesting and overlap of V2's candidates are kept and which statements go
together is lost. 30 draws (seeds 0 to 29), each permuting V2 at seed 0,
as V0 is drawn for V1 (#396).

One consequence, stated now: the leaves are every statement, so they are
the same under any permutation, and V0-for-V2 gets every exact rule a
leaf gets. The V0 comparison therefore measures only what V2's
multi-statement candidates add over random ones of the same shapes.

## Open settings, and how each is fixed (development set only)

Development games: tic-tac-toe, Nim, Corridor, 5x5 Breakthrough, 4x4
Othello, drop-three, Monty Hall. No test-set run of V2 is made until
every setting below is fixed and V2 is frozen.

| setting | component | grid | fixed by (development only) | ties |
|---|---|---|---|---|
| consensus threshold t | C5 | 0.5, 0.6, 0.7, 0.8, 0.9 | the highest mean consistency (Experiment 4's measure: 6 rewrites, 5 seeds, mean over the 7 games) of the **community level** | within 0.001, the lowest t |
| C9 split rule | C9 | (a), (b) below | the blind per-pair rating, (a) against (b), one fresh reviewer per development game where they differ; more games won | (a) |
| focus tie-break | C6 | fewer changed atoms first; more changed atoms first; candidate order | the budget-matched development result against V1, ownership, Metric 1: wins minus losses over the 12 targeted rules | fewer changed atoms first |

C9's two rules, within one consensus community (setup statements already
removed); a statement's tokens are the parts, longer than 2 characters,
of its head predicate's name, as in `name_tokens`:

- **(a) token components.** Two statements go together when they share
  a token; the groups are the connected components. A statement with no
  token is a group of its own.
- **(b) largest token.** Each statement takes the token that most
  statements of the community carry; when several tie, the statement
  joins all of them, and groups that share a statement are merged. A
  statement with no token is a group of its own.

Neither rule depends on statement order, and neither has a tie-break.

**Fixed a priori, not tuned**, with the reason:

- **R = 16 consensus runs**: see above.
- **Average linkage for C2**: the development set cannot inform it. Its
  targeted rules span 1 to 3 statements (E2), which the leaves and the
  first merges already cover; the upper levels are untested by design.
  Average linkage is the standard default, and merging ties together
  removes its only order dependence.
- **The ownership context** and **the duplicate rule**: above.
- **C8 takes every `init` statement** into one setup group, including
  ones in no community: the proposal names the group, not a part of it.

The value each setting is given, and the development numbers that gave
it, will be recorded in the freeze document,
`docs/paper-a/lgref-v2-freeze.md`, with the frozen commit.

## What decides V2 on the test set (declared now)

Run once, with the frozen V2.0, on the current test set (15 games, 10
with reference variants, 20 targeted rules), with the same runners and
state sets as V1's test run.

**The claim (the proposal's, step 2): V2 beats V1 on rule changes.** On
the test set's targeted rules, at each method's closest ablation:

1. **Metric 1 (rule changes, all kinds), ownership:** V2 has **more wins
   than losses** against V1 (wins / ties / losses over the 20 rules, as
   the #410 tables count them: a smaller value wins; no valid ablation
   is worse than any value; two missing tie).
2. **Metrics 2, 3, 4 (legal moves, endings, payoffs), ownership:** in
   **none** of the three does V2 have more losses than wins against V1.

The claim holds only if both hold. Reported beside it, with its own
verdict under the same two conditions, never in place of it:

- the same claim under **delete-group**;
- **budget-matched V2** (`lgref_v2_top_k`) against V1, both procedures;
- **V2 against V0 re-drawn to V2's shapes** (30 draws), every metric.

### Every metric reported (objective first)

Objective, in the #410 tables with V2 as a column against V0 and in a
**baseline-V1 table** that gets its first column, V2 (and
`lgref_v2_top_k`):

1. rule changes (exactness), 2 legal moves, 3 endings, 4 payoffs,
   5 successors (representation-dependent), 6 breakage, 7 fragility,
   8 shortfall, 9 play-out differences (20 seeded play-outs of up to 60
   plies), 10 valid intervention rate, 11 consistency across equivalent
   encodings (of the rule level; the community level reported too).

Each metric's definition is the one in `grouping-version-tables.md`;
the V2 runs use the same code.

Subjective, labelled as such, after the objective ones:

- BCubed F1 against the provisional reference sheets (kind a);
- **the blind per-pair rating, V2 against V1**, on the development set
  and on the test set (kind b), by S3's protocol: for each game, V2's
  rule level and V1's grouping shown as A and B, the side drawn per
  pair from a seeded generator, method names hidden, shared groups
  listed once; **one fresh reviewer agent per pair**, which sees only
  its packet. Identical groupings are counted apart, never as ties. The
  tally is V2 better / tie / V1 better per set. The reviewers are Claude
  agents, the same model family as the method's author.

The development rating is made after the freeze, so it cannot shape V2;
C9's (a)-against-(b) rating, made before the freeze, is the only rating
that fixes anything.

### Rules for the run

- Every number in a doc is recomputed by a test from the saved runs.
- Every random game the measurement plays is saved (#374).
- If the test run shows a bug, the fix is V2.1, run on both sets and
  reported beside V2.0.
- If any V2 choice is ever made because of a test result, the test set
  is spent, and the proposal's step 7 applies (a fresh set, including
  rules that span four or more statements).
