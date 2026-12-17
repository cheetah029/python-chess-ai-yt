# Second blind rewording set (#547)

Date: 2026-12-16.

This is the second set of behaviour-preserving rewrites written blind, for
the final invariance check of the grouping method. The agent that wrote it
**never saw the grouping method, its code, or any of its outputs**: it did
not open `lgref/identify/` (apart from the development games' GDL files,
which live in its `testgames/` folder), `lgref/bench/methods.py`, any
declaration, results or diagnosis document, any run directory, or any
grouping. It read `lgref/bench/rewrites.py` only for its interface (the
`(forms, provenance)` return, `verify`, the lists, and the names of the
existing families), plus the catalog, the parser and reasoner, and the
development games.

The four families live in their own list, `rewrites.BLIND2_REWRITES`, and
their own table, `BLIND2_FUNCTIONS`. Every earlier list is unchanged;
`rewrite` and `verify` find the new families by name. The set stays out of
`main` until the method is frozen.

Each family reads GDL keywords and rule shapes only, never a game's own
names. New names are neutral and numbered (`link7_2`, `table7`, `anyof6_1`,
`tup`), and always fresh: a name already used in the game gets underscores
added.

## The families

### chain_body: a conjunction split into a chain of helpers

A rule whose body has three or more literals, `h :- L1 & L2 & ... & Ln`,
becomes a chain:

```
link_1(V1) :- L1
link_2(V2) :- link_1(V1) & L2
...
h :- link_n-1(Vn-1) & Ln
```

Each link passes on exactly the variables of its prefix that the head or a
later literal still reads.

*Why it preserves behaviour.* Each link holds for exactly the variable
values for which its prefix of the body holds, restricted to the variables
the rest of the rule needs. So the last rule holds exactly when the whole
original body holds. A rule is chained only if every prefix is itself a
safe rule body: each `not` or `distinct` must read only variables bound by
the positive literals before it. Rules that break this (two on the
development games, where a check reads a variable bound only by the
caller) are left as they are, and so are rules containing `or`, `and` or
`knows`.

### constant_table: constants moved into a one-fact table

In every rule, each distinct constant argument, in the head or the body
(also under `not` and in `distinct`), becomes a fresh variable. A one-fact
table written for that rule holds the constants, and the rule reads the
table first:

```
next(cell(M,N,x)) :- does(xplayer,mark(M,N))
```

becomes

```
table5(x,xplayer)
next(cell(M,N,K1)) :- table5(K1,K2) & does(K2,mark(M,N))
```

*Why it preserves behaviour.* The table has one fact, so each new variable
can only take the constant it replaced, and it is bound before any literal
reads it. Function symbols and predicate names are never touched, and
plain facts are not rewritten.

### negation_union: De Morgan through a helper

In a rule, two or more negated literals over exactly the same variables,
`~A & ~B`, become one negated call to a new helper that holds when either
holds:

```
terminal :- ~canplace(black) & ~canplace(white)
```

becomes

```
terminal :- ~anyof_1
anyof_1 :- canplace(black)
anyof_1 :- canplace(white)
```

The call goes where the last of the grouped literals stood.

*Why it preserves behaviour.* "Not A and not B" is "not (A or B)", and the
helper's two definitions are that "or". Grouping only literals over the
same variables keeps the helper a safe rule: every variable in its head
appears in each of its bodies. The helper depends on the same predicates
as the literals did, under the same single negation, so the layering of
negation does not change. This family applies only where a rule has such a
pair: on 5 of the 11 development games. The other six have none and are
left unchanged (pinned in the tests).

### pack_args: helper arguments packed into one term

Every helper (a predicate that is neither a GDL keyword nor state) that
always has two or more arguments takes them packed into one compound term,
in every definition and at every call:

```
row(M,W) :- ...           becomes   row(tup(M,W)) :- ...
line(W) :- row(M,W)       becomes   line(W) :- row(tup(M,W))
```

*Why it preserves behaviour.* Packing is a one-to-one map on argument
tuples, applied at every place the helper is defined or read, so the
helper holds for a packed tuple exactly when it held for the tuple. A
helper whose name also appears inside a term (for example in a move) is
skipped, because packing that term would change a move or a state.
Montyhall has no helper with two or more arguments and is unchanged.

## Provenance

No family writes pure plumbing: every new statement (a link, a table fact,
a union helper definition) holds content of exactly one original rule, and
that rule is its provenance. Unchanged statements map to themselves.

## Checks

`lgref/tests/test_paper_a_blind2_rewrites.py`:

- `verify` finds no difference on every development game: on every
  reachable state of tictactoe, nim, corridor, dropthree, montyhall and
  breakthrough (3x4), and on the states of eight played games (seed 9) of
  breakthrough5, othello4, homestead, kriegtictactoe and kriegmnk_5_5_4
  (each has more than 10,000 reachable states).
  `verify` compares roles, the initial state, legal moves, successors,
  endings, payoffs and GDL-II percepts.
- provenance covers every statement, each with exactly one source;
- each family changes every development game except the pinned cases
  above; the output is deterministic and reads back from infix unchanged;
- hand-built games with known exact output for each family, including the
  cases each family must leave alone;
- a deliberately broken twin of each family is rejected by `verify`:
  a chain that loses one check, tables with their values rotated, a union
  helper that loses one case, and definitions packed in the reverse order
  of their calls.

`knows` (GDL-III) is never moved or rewritten by any family: no
development game uses it, so `verify` could not check such a change.
