# V2.3 C3 on homestead: why it loses the removal check to V2.2 (diagnosis, 2026-12-13)

Diagnosis only. No method code changed, nothing frozen, no new official runs. The fixes below
were tried in a scratch module (`.agents/v23/diag/variants.py`, by monkeypatching). They are
candidates for the user's choice, not adopted.

## The result being diagnosed

Homestead's removal check, ownership, both-valid rules
(`runs/v23_c3_display_homestead_dev.json.gz`):

| comparison | wins / ties / losses | with "neither matches" |
|---|---|---|
| C3 vs V2.2 | 1 / 41 / 3 | 1 / 41 / 3 |
| C3 vs V2.1 | 41 / 2 / 2 | 40 / 4 / 1 |

V2.2's rows in this run reproduce its recorded round-6 result against V2.1 (41 / 3 / 1).

**Where the change comes from (checked, not assumed).** Switching off one part of C3 at a time:
- **With amendment 1's rule 1 off** (the pass-through stubs), homestead's grouping equals
  V2.2's exactly.
- **With rule 1 on but nothing set aside as plumbing**, every move below remains except
  well's.

So the cause is amendment 1's reading of homestead's one stub:

```
next(built(P,B)) :- does(P,build(B)) & once(B)
```

`once` is called nowhere else, so its six facts `once(well) … once(chapel)` are read as the
build transitions they define, and the stub is set aside as plumbing. That changes the graph,
the 16-run consensus communities shift, and the moves below follow. The alias rules
(amendments 4–8) do not touch homestead.

## Each rule

### dog: lost (a misreading)

| statement | reference rule | V2.2 group | C3 group |
|---|---|---|---|
| `legal(P,buy(dog)) :- true(control(P)) & purse(P) & ~true(guarded(P))` (legal#110) | buying, dog | with 117, 118 | with 117 |
| `next(guarded(P)) :- does(P,buy(dog))` (guarded#117) | dog | with 110, 118 | with 110 |
| `next(guarded(P)) :- true(guarded(P))` (guarded#118) | dog | with 110, 117 | **with gifted#194 only** |

`gifted#194` is `next(gifted(P)) :- true(gifted(P))`, the gift rule's persistence statement.

**Mechanism.**
- In C3's consensus, guarded#118 and gifted#194 fall in the same community 15 times in 16
  (3 in 16 under V2.2), together with the dog and gift statements.
- The rule keys (C12) then pull out every statement that reads an action. The community's
  unkeyed remainder stays together as one group, and here that remainder is exactly the two
  persistence statements.
- They share no edge in the statement graph: one carries `guarded`, the other `gifted`.

**Judgement: a misreading.** A statement that carries `guarded` forward belongs to the rule
that sets `guarded` (dog), and the sheet agrees. Grouping two unrelated persistence statements
because they were left over from one community is wrong.

### gift: won (an accident of the same misreading)

gift's group in C3 lacks `gifted#194` (moved, above), and that removal happens to match the
blind gift reference exactly. When the dog fix puts `gifted#194` back, gift ties.

### fish: lost (C3's grouping is defensible; the loss is the measure's)

| statement | reference rule | V2.2 group | C3 group |
|---|---|---|---|
| `legal(P,voyage) :- … & ~true(sailed(P))` (legal#72) | voyage | 72, 77, 79 | 72, 77, 78, 79 |
| `next(sailed(P)) :- does(P,voyage)` (sailed#77) | voyage | 72, 77, 79 | 72, 77, 78, 79 |
| `next(sailed(P)) :- true(sailed(P))` (sailed#78) | voyage | a mixed group (built#171, ripe#214–216, wellbonus#62–63) | 72, 77, 78, 79 |
| `legal(P,fish) :- true(control(P)) & true(built(P,boat)) & ~now(winter)` (legal#79) | fish | 72, 77, 79 | 72, 77, 78, 79 |

**Judgement: C3 is right, V2.2 misread it.** C3 puts voyage's persistence statement with the
voyage rule, where the sheet has it. V2.2 had it in an unrelated mixed group.

The fish rule shares the voyage group in both versions. Removing C3's group also removes
`sailed`'s persistence, and that is extra collateral (14,942 changed atoms against V2.2's 704).
So the loss comes from C3 being more correct about a neighbouring rule.

### well: lost (a misreading, from where plumbing is re-attached)

| statement | reference rule | V2.2 group | C3 group |
|---|---|---|---|
| `legal(P,build(well)) :- true(control(P)) & ~short(P,well) & ~true(built(P,well))` (legal#152) | building, well | with once#164, renown#239 | with once#164, renown#239, **built#170** |
| `next(built(P,B)) :- does(P,build(B)) & once(B)` (built#170) | building | the building group (alters#158, has#159, farms#161, houses#163, fame#250) | **the well group** |

**Mechanism.** built#170 is plumbing under amendment 2 (a), and plumbing joins "the group
holding most of its callee's rules". The six `once` facts sit in six building groups, one
each, so the tie goes to the lowest position, which is well. Removing the well group then also
removes the transition for every one-time building, so the removal is no longer valid. The
closest valid one is now the chapel's (`legal#157`).

**Judgement: a misreading.**
- The stub is not pure plumbing: it names the action `build` and states the building
  transition (sheet: building).
- With its callee spread evenly over six groups, "most callee rules" picks an arbitrary group.

## Candidate fixes (general, keyword- and shape-based, not homestead-specific)

### F1: an unkeyed remainder is split into connected pieces

- **The rule.** After C12, a community's statements that read no action are not kept
  together if they share no edge in the statement graph. Each connected piece is a separate
  unit, and C11′ then attaches each to the group it is most strongly tied to (for a persistence
  statement, the group of the rule it carries forward).
- **Why it is general.** A group must be connected. This reads only the graph, never a name,
  and is unaffected by renaming or reordering.
- **Effect on homestead:**
  - dog is fixed (guarded#118 goes back to dog).
  - gift becomes a tie (gifted#194 goes back to gift).
  - The removal check against V2.2 becomes 0 / 43 / 2 (fish, well).
- **Elsewhere:**
  - The 7 small dev games are unchanged (groups equal V2.2's, measured).
  - Royal Chess (inspection) moves a little: 597 statements 0.883 → 0.879; 669 unchanged at
    0.816; 772 unchanged at 0.851, with one more one-category group.
  - Consistency under the 17 rewrites and the 5 development rewordings is NOT yet measured.
    The rewritten forms can have different remainders.

### F2: a stub that names an action is not plumbing

- **The rule.** A pass-through stub whose `does` literal has a non-variable move (an action
  term) states that action. It stays in the grouping like any statement. Only stubs whose move
  is a bare variable, such as the form-A bridge `next(F) :- does(R,M) & after(F,R,M)`, are set
  aside.
- **Why it is general.** It reads keywords only: is the move a variable or a term?
- **Effect on homestead:**
  - well is fixed: built#170 goes back to the building group.
  - On its own, the dog misreading remains (1 / 41 / 3, with loan lost instead of well).
- **Together with F1:** 0 / 43 / 2, the losses being fish and loan.
  - loan: the loan rule's persistence statement `next(borrowed(P)) :- true(borrowed(P))`
    joins the loan group, as the sheet has it. Like fish, removing it adds collateral.
- **Elsewhere:**
  - The 7 small dev games are unchanged (measured).
  - Royal Chess is unchanged by F2 alone (0.883 / 0.816 / 0.851).
  - It could change any rewording whose bridge carries an action term. The dev form-A bridge
    does not. Consistency is not yet measured.

### Not a method fix: the removal check and persistence statements (fish, loan)

The two losses left after F1 + F2 are rules whose persistence statement V2.3 groups correctly,
as the sheets have them, while V2.2 does not. The blind reference removal for such a rule
leaves the persistence statement in place, so the better-grouped removal pays extra
collateral.

That is a property of the measure, not a misreading. The finish plan already provides for
"how much of each rule its closest group covers" as a removal-check correction. Whether to
apply it, or to accept the two losses, is the user's decision. No fix to the grouping is
proposed for it.

## Measured costs

| check | time |
|---|---|
| homestead removal check for three variants, cached references | 600 s |
| Royal Chess inspection, per method, per description | 15–22 s |
| consistency re-check, 17 rewrites × 8 dev games, per variant | about 15 min (C3's share of the C1–C3 run) |

Per variant, the full set to settle the strictly-better verdict is that consistency re-check
plus the homestead re-score (about 4 min). Nothing else needs a long run: the small dev
games' groups are unchanged by both fixes.

## Summary for the decision

| variant | homestead vs V2.2 | what is left |
|---|---|---|
| C3 | 1 / 41 / 3 | dog (misread), fish (measure), well (misread); gift won by accident |
| C3 + F1 | 0 / 43 / 2 | fish (measure), well (misread) |
| C3 + F2 | 1 / 41 / 3 | dog (misread), fish (measure), loan (measure) |
| C3 + F1 + F2 | 0 / 43 / 2 | fish, loan: both persistence statements grouped as the sheets have them; the removal check penalises it |

None passes strictly-better on homestead as the removal check stands. F1 + F2 removes both
misreadings. What remains is the measure's treatment of persistence statements.

---

## Correction (2026-12-14)

The text above is left as it was written. These points supersede it where they conflict:

- **fish.** "C3 is right, the loss is the measure's" was incomplete. The deeper cause is
  that fish's `legal` is merged into voyage's group in **both** V2.2 and C3F.
  - Round 5's action families take fish's other two statements (`alters(P,grain)` and the
    grain-gain transition) into cross-action families.
  - That leaves fish's own group with its `legal` alone, and the completion step attaches it
    to voyage's group through shared conditions.
  - C3F only makes the cost visible, by adding voyage's persistence statement.
- **"No grouping fix proposed"** is superseded by amendment 10 of the V2.3 declaration, a
  fix attempt the user asked for on 2026-12-14.
- **loan.** The sheet makes borrow and repay one rule. C3F, like V2.2, keeps them in
  separate groups:
  - borrow: `legal`, its `borrowed` transition, and the persistence statement;
  - repay: `legal`, `indebt`, its coin transition, and its `repaid` statements;
  - their `alters(P,coin)` statements and borrow's coin gain go to cross-action families.
  - The split is the action-key level (one group per action), not family extraction. So K
    cannot reunite them.
  - A shape-based link does exist: repay's `legal` reads `indebt`, which reads `borrowed`,
    set only by borrow. The "enabling chain" alternative (K3) reads that link.
  - Loan's status (a grouping cause, or a measure finding) is **open**, pending the
    coordinator's decision on K3. See amendment 10a.
