# Alternatives that scored better on rewording: decisions (#648, 2026-12-23)

The 2026-12-22 screen left 15 alternatives with more better than worse invariance cells and no
recorded decision. Cells are better / no difference / worse over 306 (18 games × 17 rewrites).
"Order-free core" is `combo_local2_both` (16 runs, share 0.9); "32 runs" is `cg_r32_t0.95`. Removal is
wins / ties / losses in rules, working first. Records: `audit_variants.json`, `r32/`, `removal/`.

| alternative | what it changes | against 12k, 1 seed (better / worse) | follow-up | decision |
|---|---|---|---|---|
| i6_slot_positions | how the subject slot is chosen | 12 / 2 | order-free core, 5 seeds: 13/292/1. 32 runs, removal: homestead 0/33/12 (11 of the 12 new against V2.2), nim 1/2/0, corridor 1/5/0 | tested, not adopted |
| i6 + slotclass_3 | both | - | the same removal result | tested, not adopted |
| slotclass_3 | a subject slot needs 3 places, not 2 | 7 / 2 | order-free core, 5 seeds: 8/297/1. Removal against the final method (5e2a425): nim 1/2/0, corridor 1/5/0, homestead 0/45/0, no new loss to V2.2 | decision pending |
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
| i36_same_head_always | rules with one head are linked even when their subjects differ | 9 / 0 | being measured on the final code | decision pending |
| i52_setup_role | role facts belong to the setup group | 10 / 3 | being measured on the final code | decision pending |
| subjparts_3 | subject parts need 3 subjects, not 2 | 1 / 0 | being measured on the final code | decision pending |

The decisions are the main session's, of 2026-12-23. The numbers were recomputed from the records.
