# Alternatives that scored better on rewording: decisions (#648, 2026-12-23)

The 2026-12-22 screen left 15 alternatives with more better than worse invariance cells and no
recorded decision. Cells are better / no difference / worse over 306 (18 games × 17 rewrites).
"Order-free core" is `combo_local2_both` (16 runs, share 0.9); "32 runs" is `cg_r32_t0.95`. Removal is
wins / ties / losses in rules, working first. Records: `audit_variants.json`, `r32/`, `removal/`.

| alternative | what it changes | against 12k, 1 seed (better / worse) | follow-up | decision |
|---|---|---|---|---|
| i6_slot_positions | how the subject slot is chosen | 12 / 2 | order-free core, 5 seeds: 13/292/1. 32 runs, removal: homestead 0/33/12 (11 of the 12 new against V2.2), nim 1/2/0, corridor 1/5/0 | tested, not adopted |
| i6 + slotclass_3 | both | - | the same removal result | tested, not adopted |
| slotclass_3 | a subject slot needs 3 places, not 2 | 7 / 2 | measured on the final method at 3, 4 and 5: `slot_floor/README.md` | 4 passes the adoption rule and beats 3; 5 loses three rules |
| hubfloor_5 | the hub cut's floor is 5 readers, not 3 | 1 / 0 | order-free core, 5 seeds: 2/304/0. 32 runs, 1 seed: 1 better, 1 worse; removal on montyhall against 12k: 0/3/2 | tested, not adopted |
| bisect_arith | linear, not logarithmic, bisection | 10 / 5 | order-free core, 5 seeds: 6/297/3 | tested, not adopted (mixed; homestead worse) |
| opt_majority_all | majority placement for every helper | 9 / 5 | order-free core, 5 seeds: 6/295/5 | tested, not adopted (mixed; all 5 worse cells are homestead) |
| opt_round6_False | V2.2's round 6 off | 4 / 2 | order-free core, 5 seeds: 5/298/3 | tested, not adopted (mixed; all 3 worse cells are homestead) |
| opt_majority_None | V2.2's majority placement off | 2 / 0 | order-free core, 5 seeds: 0/306/0 | tested, no effect |
| i10_pieces_positive | subjects named under "not" are not read | 0 / 0 | order-free core, 5 seeds: 0/306/0 | tested, no effect |
| i48_coassign_shared | shared members count as together | 52 / 31 | none; worst cell −0.18 | tested, not adopted (large losses) |
| i24_rule1_any_occurrence | a pass-through relation may have other uses | 16 / 12 | none | tested, not adopted (mixed) |
| min3_detect | communities of 3 or more | 24 / 21 | none; worst cell −0.11 | tested, not adopted (large losses) |
| opt_secondary_False | no second tie key | 4 / 2 | none; mean −0.0001 | tested, not adopted |
| i36_same_head_always | rules with one head are linked even when their subjects differ | 9 / 0 | on slot value 4, one seed, 253 cells: 2 better, 0 worse, mean +0.0003. homestead gets worse groups: the legality of buying stone is copied into the sheep, dog and woodcutter groups and its effect is split off; voyage loses its cost. Royal Chess (slot value 2, seed 0): 2256 wrong pairs against 2003. The homestead removal check did not finish (one removal ran 2 h), so "no removal loss" is not shown (main session) | not adopted |
| i52_setup_role | role facts belong to the setup group | 10 / 3 | on slot value 4 and subject parts 3: loses two removal rules (5 won, 2 lost); three versions compared (`roles_setup/README.md`) | not adopted |
| subjparts_3 | subject parts need 3 subjects, not 2 | 1 / 0 | on top of slot value 4: one input can change, +0.0017 at 5 seeds, no order effect, no removal evidence (`parts_floor/README.md`) | passes the rule; to be committed by the main session |

The decisions are the main session's, of 2026-12-23. The numbers were recomputed from the records.

## Decisions nothing had varied before 2026-12-23

Run on the method at 5e2a425 (subject slot value 2), one seed, the 18 originals and their 17 rewrites
(`new_choices.json`, `tools/plan/v23audit/new_choices.py`). Cells count as better or worse beyond 0.01.

| alternative | what it changes | inputs that change, of 324 | better / worse | mean | decision |
|---|---|---|---|---|---|
| heads_max | similar conclusions by the best statement | 0 | 0 / 0 | +0.00000 | tested, no effect |
| heads_min | by the worst statement | 2 | 0 / 0 | -0.00001 | tested, not adopted |
| heads_sum | by the sum | 0 | 0 / 0 | +0.00000 | tested, no effect |
| heads_no_variables | variables do not count as agreeing | 19 | 0 / 0 | -0.00001 | tested, not adopted |
| heads_name_only | only the name concluded about counts | 19 | 0 / 0 | -0.00001 | tested, not adopted |
| representative_first | a statement read differently keeps the smallest reading | 0 | 0 / 0 | +0.00000 | tested, no effect |
| pool_tie_to_group | pooling: the group wins a tie | 18 | 0 / 1 | -0.00008 | tested, not adopted |
| strays_tie_stay | a stray tied on callers stays put | 0 | 0 / 0 | +0.00000 | tested, no effect |
| definitions_tie_hash | a definition tie goes by hash | 0 | 0 / 0 | +0.00000 | tested, no effect |
| round6_no_exclusions | round 6 without exclusions | 0 | 0 / 0 | +0.00000 | tested, no effect |
| round6_no_parts | round 6 without parts | 0 | 0 / 0 | +0.00000 | tested, no effect |
| subject_all_mentioned | a key names every subject mentioned | 2 | 0 / 1 | -0.00034 | tested, not adopted |
| definitions_count_only | a helper's definitions by count only, not by their users' actions | 3 | 1 / 0 | +0.00007 | 5 seeds on slot value 4: 2 better, 0 worse, no original changes, no order effect (`definitions_count/README.md`): passes the rule |
| standard_reversed, standard_opposite, ranks_reversed, start_reversed | the direction of the content orders | running | | | shows whether any step still picks by that order |
