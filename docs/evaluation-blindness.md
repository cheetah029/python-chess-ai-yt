# The evaluation must see every part of every game (#397)

Three times, a part of Royal Chess that the evaluation could not see
cost games before anyone noticed: the boulder, the Tiny Endgame Rule and
the repetition rule. A blind spot can't be seen in play. The player just
treats two different positions as the same. So it is caught by a test,
`lgref/tests/test_evaluation_blindness.py`, and the test covers games
nobody has written yet.

## What "sees" means

The parts of a game's state are its game description's own fluents.
The list comes from the GDL, not from anyone's memory of the game. For
every game the test:

1. **Coverage.** Every fluent relation the description declares (the
   head of a `next` rule, or an `init` fact) must turn up in states
   reached by seeded random play. A relation that is never reached
   can't be checked, so it must be listed in `NOT_REACHED` with a
   reason.
2. **Sensitivity, per relation.** Removing one of the relation's
   fluents from a state, or changing one of its non-role arguments to
   another value the relation takes, must change the features on at
   least one sampled state.
3. **Sensitivity, per fluent.** On the first sampled states, removing
   any single fluent must change the features. This catches an
   extractor that sees a relation but ignores some of its fluents.

A changed state is read with the mover of the state it came from, so a
change can't look "seen" only because the mover changed too. (The first
version of the test made exactly that mistake, and a mutant caught it.)

A relation that fails any check is a **blind spot**, and the test fails
and names it. `KNOWN_BLIND` lists blind spots that are known and not
yet fixed, each with its reason. The test also fails if a listed one is
no longer blind, so the list can only shrink. Today it is empty.

## The games

- Every development and test game in Paper A's catalog that has no
  hidden information: 16 of the 22. The 6 GDL-II/III games
  (cherylsbirthday, kuhnpoker, leducholdem, montyhall, muddychildren,
  russiancards) are not audited here. Since #447 no player may build
  their true state as a game it searches, and this test may not ask for
  the host's view either. Auditing what a player's evaluation sees of
  its own sampled states is separate work. A test checks that the
  unaudited games are exactly the hidden-information ones.
- **Royal Chess**, whose positions are read as the description's state
  through the engine-to-GDL converter
  (`lgref/experiments/gdl_engine.py`). Since #421/#422 the description
  states no repetition rule: the host (`GGPGame`) counts states and
  filters third occurrences. So the audit no longer asks for
  repetition counts, and `ROYAL_NOT_STATE` (which used to exempt
  `next_state_hash`, a relation of the removed sketch) is empty. A test
  fails if it ever names a relation the description does not declare.
  `gdl_engine` still adds the host's counts as `state_repetition_count`
  facts, and a separate test checks the features change when they are
  removed.

## Result (2026-11-27, rerun 2026-12-01 on the 597-statement GDL)

| Evaluation | Blind spots |
|---|---|
| GDL features (`lgref.experiments.gdl.features`), on the 16 audited GDL games | **none** |
| GDL features on Royal Chess, through `gdl_engine` | **none**: all 16 declared state fluents seen, plus the host's repetition counts |
| The shipped hand-written Royal Chess evaluation (19 features) | **8 of 12** state parts |

The shipped evaluation's blind spots are recorded in the test
(`HAND_WRITTEN_BLIND`) as a measurement, not an endorsement:

- the boulder's cooldown and no-return memory;
- the manipulation freeze;
- knight invulnerability;
- which piece moved last turn;
- bishop reactive arming;
- the Tiny Endgame distance counts;
- the repetition counts.

It sees piece positions only through attack and cover terms whose
learned weights are close to zero. Replacing it with an evaluation
built on the GDL features is the next step of #397.

## What the audit does not claim

"Sees" means the features change. It does not mean the evaluation
weighs the change correctly: that is what training and measured play
decide. It is the minimum: a part the features never change on can't be
weighed at all.

## Mutation check

Each of these mutants of the extractor fails the test:

- skip `boulder_cooldown`;
- skip `invulnerable`;
- skip `distance_count`;
- skip the repetition counts;
- skip only the `cell` fluents in one column (caught only by check 3).

## Every extractor a player can be built with (#481)

User rule (2026-12-05): never leave the evaluation blind to anything.
The audit above covered only the plain `gdl_engine` features. A player
could still be blind in three other ways, and each is now tested:

1. **An extractor nobody audited.** `features.EXTRACTOR_NAMES` lists
   every name a weights payload may give. Each one must either pass the
   full fluent audit (`gdl_engine`, and `gdl_engine+frame`, the
   colour-fixed features of #474) or have its blind spots recorded. The
   hand-written names are recorded:

   | extractor | blind to |
   |---|---|
   | `legacy` (shipped V7) | boulder cooldown, boulder no-return memory, manipulation freeze, invulnerable, moved last turn, reactive armed, tiny endgame distance counts, repetition counts |
   | `royal_chess`, `with_threshold(royal_chess)`, `with_presence(royal_chess)` | boulder cooldown, boulder no-return memory, tiny endgame distance counts, repetition counts |

2. **A decorrelation drop that throws information away.** Training drops
   one column of each pair that is exactly affinely dependent on its
   sample (25 columns for both GDL extractors). On positions that
   decorrelation never saw, every dropped column must still be an exact
   affine function of a kept column. The per-fluent audit can't judge a
   drop, because removing one fluent can make a state no game reaches.
   `boulder_at` is the case: alone it looks unseen after the drops, but
   in real play it only ever changes together with a kept column.
   Checked by hand on 2,429 held-out positions: every dropped column of
   frame_w71 is recovered to about 1e-13.
3. **A deliberate ablation.** `drop_prefixes` (the trainer's `--lean`)
   removes whole feature families. The loader refuses it for the GDL
   extractors, and the trainer refuses `--lean --gdl` before training.

Mutation checks, each done in a scratch clone and reverted:

- a colour-fixed extractor that skips `queen_form` fails its fluent
  audit;
- a new extractor name that is neither audited nor recorded fails the
  registry test;
- decorrelation on too small a sample (4 games of up to 60 plies) drops
  columns that the held-out check reports as lost, for both
  extractors;
- removing the loader's ablation refusal fails its test.

An in-file test also drops the pawn count on purpose and checks that it
is reported.

## Whose piece a fluent describes (#483)

The fluent audit asks whether each fluent is *seen*. It could not ask whether a fluent is
seen as the right side's.

A fluent that names no role is credited to the side to move. That suits a shared quantity
such as `pile(5)`. It is wrong for a property of one side's piece:
- `queen_form(b,1,rook)` names a square, and the queen on that square belongs to someone.
- Credited to the mover, "my queen is in rook form" and "the opponent's queen is in rook
  form" gave **identical** features.
- The same held for `queen_royal`, `invulnerable`, `manipulation_freeze`, `reactive_armed`,
  `spatial_move_last_turn` and `boulder_last`.

**The fix is general** (`gdl.located_owners`). An owned fluent whose role argument has
arguments before it keys that place to the role: `cell(b,1,white,queen)` keys `(b,1)` to
white. A role-less fluent that contains a keyed place gets a copy of its columns under that
owner, named `Of:<relation>^<offset>`. One copy is made per place it names. A place held by
both roles credits nobody. No relation, piece or square is named.

**Additions only.**
- The shared columns are unchanged: checked on 1,689 Royal Chess positions.
- Every other perfect-information game in the repository gets no `Of:` column, with or
  without inferred ownership.
- Saved players have no weights on the new columns, so they evaluate exactly as before.
- Decorrelation never drops an `Of:` column, nor its partner (`NEVER_DROPPED_PREFIXES`).
  The 25 recorded drops are unchanged.

Why decorrelation must not drop them: their dependencies on other columns follow the rules'
shape but are not exact. An armed bishop belongs to the side to move in 94 of 97 sampled
positions, not in all of them. A 16-game sample finds dependencies that a 48-game sample
breaks.

**The test** (`test_royal_chess_features_see_whose_piece_a_fluent_describes`, both GDL
extractors):
- For every role-less fluent that names a square holding a role's piece, swap that
  piece's owner and change nothing else.
- The change in the features must differ between the state with the fluent and the state
  without it.
- On the code before #483, all seven relations came out BLIND TO OWNER.
- `test_the_ownership_audit_catches_an_owner_blind_extractor` keeps that mutation check in
  the suite.

**Not blind before, and still not:** in reachable play, an invulnerable piece always
belongs to the side that just moved, and a frozen one to the side to move. So the shared
columns already carried those two by rule. The queen's form and royal status had no such
link: about half of the sampled cases fell each way. Those were the real gap.

## A GDL extractor keeps every column (#490)

Item 2 above checked decorrelation's drops on a 16-game held-out sample. Larger samples
from the same sampler refute some of the drops:
- **32 games:** `captured_friendly@0=bishop` is lost. This is the flag that unlocks the
  queen's bishop form.
- **64 games:** `queen_form` and three of its position columns are lost, even when the
  drops are chosen on 96 games. A promoted queen is rare in random play, and it breaks
  the dependency whenever it appears.

No finite sample can promise that a rare position never separates two columns. So the
trainer now drops **nothing** from a GDL extractor (`features.training_columns`).

Keeping a true duplicate costs only interpretation: two weights share one signal. Removal
prices are unaffected, because they do not depend on how a signal is split.

The hand-written vocabularies keep decorrelation, since their drops are structural
reparameterisations.

Old payloads still replay the drops they record. That leaves gdl_w71 and frame_w71
partly blind to these rare positions, and only a retrain fixes it.
`test_sample_drops_are_refuted_by_a_larger_sample` keeps the measurement in the suite.
