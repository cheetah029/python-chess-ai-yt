"""What the sweep measured for the registry's decisions (#645, #648, 2026-12-23).

EVIDENCE: registry key -> the variants of runs/sweep_3c/extra/audit_variants.json that change it.
Such an entry is 'varied': its result line is read from that file when the registry is built, so the
words cannot drift from the numbers. The variants were run on 12k, the version before the
order-free amendment, unless the file says otherwise; each entry says so.
Keys of literals are 'file:line:kind:value' (moved to new code by remap.py).
"""
_MIN = ('min3_all', 'min3_detect')
_OV = ('overlap_0.1', 'overlap_0.5', 'overlap_0.75', 'overlap2_0.1', 'overlap2_0.5', 'overlap2_0.75')

#: alternatives with more better than worse invariance cells at one seed and no recorded decision
#: (2026-12-23): variant -> registry entry. The coordinator decides; each entry says so until then.
PENDING = {}
#: better-scoring alternatives with a decision: variant -> (registry entry, the decision); all in DECISIONS
DECISIONS = 'docs/paper-a/runs/sweep_3c/extra/decisions.md'
DECIDED = {
    'i52_setup_role': (
        'choice:ind_052',
        'not adopted: 5 removal rules won, 2 lost (roles_setup/README.md)'),
    'i36_same_head_always': (
        'choice:ind_036',
        'not adopted: worse homestead groups, more wrong pairs on Royal Chess, removal check not finished'),
    'subjparts_3': (
        'choice:ind_056',
        'measured on slot value 4: 3 passes the rule on one input (parts_floor/README.md)'),
    'slotclass_3': (
        'choice:ind_006',
        'measured again at 3, 4 and 5 on the final method: 4 adopted (choice:o_subject_floor)'),
    'i6_slot_positions': (
        'choice:ind_006',
        'tested, not adopted: loses 12 homestead rules in the removal check (0/33/12), with or without slotclass_3'),
    'hubfloor_5': (
        'lgref/identify/graph.py:207:literal:3',
        'tested, not adopted: loses 2 montyhall rules in the removal check (0/3/2)'),
    'bisect_arith': (
        'lgref/identify/cluster.py:355:literal:0.5',
        'tested, not adopted: mixed at 5 seeds (6 better, 3 worse)'),
    'opt_majority_all': (
        "lgref/bench/methods.py:890:literal:'alone'",
        'tested, not adopted: mixed at 5 seeds (6 better, 5 worse)'),
    'opt_round6_False': (
        'lgref/bench/methods.py:900:literal:True',
        'tested, not adopted: mixed at 5 seeds (5 better, 3 worse)'),
    'i10_pieces_positive': ('choice:ind_010', 'tested, not adopted: no effect at 5 seeds'),
    'i48_coassign_shared': ('choice:ind_048', 'tested, not adopted: large losses (31 worse cells, the worst -0.18)'),
    'i24_rule1_any_occurrence': ('choice:ind_024', 'tested, not adopted: mixed (16 better, 12 worse)'),
    'min3_detect': ('choice:min_group_size', 'tested, not adopted: large losses (21 worse cells, the worst -0.11)'),
    'opt_secondary_False': ('choice:secondary_tie_total_then_size', 'tested, not adopted: mixed, mean change below 0'),
    'heads_max': (
        'choice:o_closest_heads_mean',
        'tested, no effect: 0 of 324 inputs change, 0 cells better, 0 worse at one seed'),
    'heads_min': (
        'choice:o_closest_heads_mean',
        'tested, not adopted: 2 of 324 inputs change, 0 cells better, 0 worse at one seed'),
    'heads_sum': (
        'choice:o_closest_heads_mean',
        'tested, no effect: 0 of 324 inputs change, 0 cells better, 0 worse at one seed'),
    'heads_no_variables': (
        'choice:o_agreement',
        'tested, not adopted: 19 of 324 inputs change, 0 cells better, 0 worse at one seed'),
    'heads_name_only': (
        'choice:o_agreement',
        'tested, not adopted: 19 of 324 inputs change, 0 cells better, 0 worse at one seed'),
    'representative_first': (
        'choice:o_representative',
        'tested, no effect: 0 of 324 inputs change, 0 cells better, 0 worse at one seed'),
    'pool_tie_to_group': (
        'choice:pool_ties_go_to_pool',
        'tested, not adopted: 18 of 324 inputs change, 0 cells better, 1 worse at one seed'),
    'strays_tie_stay': (
        'choice:strays_count_then_size',
        'tested, no effect: 0 of 324 inputs change, 0 cells better, 0 worse at one seed'),
    'definitions_tie_hash': (
        'choice:definitions_whole_order',
        'tested, no effect: 0 of 324 inputs change, 0 cells better, 0 worse at one seed'),
    'round6_no_exclusions': (
        'lgref/identify/v2.py:944:literal:True',
        'tested, no effect: 0 of 324 inputs change, 0 cells better, 0 worse at one seed'),
    'round6_no_parts': (
        'lgref/identify/v2.py:944:literal:True',
        'tested, no effect: 0 of 324 inputs change, 0 cells better, 0 worse at one seed'),
    'subject_all_mentioned': (
        'choice:ind_055',
        'tested, not adopted: 2 of 324 inputs change, 0 cells better, 1 worse at one seed'),
    'opt_majority_None': ('choice:ind_076', 'tested, no effect at 5 seeds'),
}
EVIDENCE = {
    'lgref/bench/methods.py:150:default:True': ('v1overlap_off',),
    'lgref/bench/methods.py:152:default:2': _MIN,
    "lgref/bench/methods.py:656:default:'structure'": ('opt_tie_keys_text',),
    'lgref/bench/methods.py:657:default:True': ('opt_secondary_False',),
    'lgref/bench/methods.py:659:default:False': ('opt_round7_True',),
    'lgref/bench/methods.py:681:literal:True': ('opt_keyed_False',),
    'lgref/bench/methods.py:682:literal:False': ('opt_overlap_True',),
    'lgref/bench/methods.py:682:literal:True': ('opt_consumer_False',),
    "lgref/bench/methods.py:890:literal:'alone'": ('opt_majority_None', 'opt_majority_all'),
    "lgref/bench/methods.py:899:literal:'alone'": ('opt_majority_None', 'opt_majority_all'),
    'lgref/bench/methods.py:891:literal:True': ('opt_round5_False', 'opt_pure_only_False', 'opt_round6_False'),
    'lgref/bench/methods.py:899:literal:True': ('opt_round5_False', 'opt_pure_only_False'),
    'lgref/bench/methods.py:900:literal:True': ('opt_round6_False',),
    'lgref/identify/clauses.py:656:literal:2': ('slotclass_3',),
    'lgref/identify/clauses.py:779:default:1': ('termdepth_0', 'termdepth_2'),
    'lgref/identify/cluster.py:125:constant:0.25': _OV,
    'lgref/identify/cluster.py:355:literal:0.5': ('bisect_arith',),
    'lgref/identify/cluster.py:364:default:2': _MIN,
    'lgref/identify/cluster.py:365:default:True': ('holdout_off',),
    'lgref/identify/graph.py:65:constant:20': ('ubiq_min_10', 'ubiq_min_30', 'ubiq_min_40'),
    'lgref/identify/graph.py:207:literal:3': ('hubfloor_2', 'hubfloor_4', 'hubfloor_5'),
    "lgref/identify/v2.py:74:constant:'components'": ('split_largest',),
    'lgref/identify/v2.py:79:constant:12': ('digits_6', 'digits_9'),
    'lgref/identify/v2.py:182:literal:2': _MIN,
    'lgref/identify/v2.py:257:literal:2': ('token_gt1', 'token_gt3'),
    'lgref/identify/v2.py:501:literal:1': _MIN,
    'lgref/identify/v2.py:571:literal:1': _MIN,
    'lgref/identify/v2.py:654:literal:2': ('i56_subjparts_1', 'subjparts_3'),
    'lgref/identify/v2.py:765:literal:2': ('majority_ge_half',),
    'lgref/identify/v2.py:774:literal:1': _MIN,
    'lgref/identify/v2.py:800:literal:1': _MIN,
    'lgref/identify/v2.py:864:literal:1': _MIN,
    'lgref/identify/v2.py:1194:literal:1': _MIN,
    'lgref/identify/v2.py:1195:literal:1': _MIN,
    "lgref/identify/v2.py:1548:default:'share_weight'": ('opt_affinity_name_weight',),
    'lgref/identify/v2.py:1548:default:False': ('opt_completion_True',),
    'lgref/identify/v2.py:1549:default:True': ('opt_token_split_False', 'opt_bridge_False'),
    'lgref/identify/v23_lone.py:148:literal:1': _MIN,
    'lgref/identify/v23_lone.py:163:literal:1': ('lone_majority',),
    'lgref/identify/v23_lone.py:165:literal:2': _MIN,
    'lgref/identify/v23_lone.py:173:literal:2': _MIN,
    'choice:12k_role_to_setup': ('lone_role_off',),
    'choice:12k_step_order': ('lone_writers_first',),
    'choice:12k_users_all_one_group': ('lone_majority',),
    'choice:a2_plumbing_tie': ('a2_plumb_tie_keep',),
    'choice:a9_connectivity': ('a9_f1_positive',),
    'choice:a9_f2_test': ('a9_f2_all',),
    'choice:a9_piece_2plus': ('a9_f1_piece_unit',),
    'choice:a9_reattach': ('a9_f1_strongest',),
    'choice:a9_split_scope': ('a9_f1_final',),
    'choice:consumer_keyed_wins': ('opt_consumer_False',),
    'choice:linkage': ('link_c2_single', 'link_c2_complete', 'link_c11p_single', 'link_c11p_complete'),
    'choice:louvain_threshold': ('louvain_thr_1e-4', 'louvain_thr_1e-10'),
    'choice:min_group_size': _MIN,
    'choice:name_sorted_rewriting': ('i23_rule1_all_at_once',),
    'choice:plumbing_count_aggregation': ('att_weight', 'att_larger'),
    'choice:secondary_tie_total_then_size': ('opt_secondary_False',),
    'choice:alias_first_base': ('alias_none',),
    'choice:first_group_found': ('gg_unique', 'r32h_no_ggab'),
    'choice:consensus_shuffle_from_input_order': ('co_content_order', 'r32h_no_local'),
    'choice:tie_plumbing_lowest_callee': ('att_weight', 'att_weight_alone', 'att_hash', 'r32h_no_att'),
    'choice:tie_structural_hash': ('c11p_tie_alone', 'c11p_tie_both', 'r32a'),
    'choice:ind_001': ('i1_id_padded', 'i1b_id_position_only', 'pa_slots'),
    'choice:ind_004': ('i4_next_head', 'r32h_no_bug11ns'),
    'choice:ind_005': ('i5_subject_all',),
    'choice:ind_006': ('i6_slot_positions', 'slotclass_3'),
    'choice:ind_007': ('i7_generic_all',),
    'choice:ind_008': ('i8_or_branches_conditional',),
    'choice:ind_009': ('i9_negated_only_if_never_positive',),
    'choice:ind_010': ('i10_pieces_positive',),
    'choice:ind_011': ('termdepth_0', 'termdepth_2', 'bug11_no_fluent_names'),
    'choice:ind_012': ('i12_rule3_in_loop',),
    'choice:ind_015': ('i15_alias_top_only', 'i15b_alias_no_chain'),
    'choice:ind_018': ('i18_ff_in_loop', 'i18b_ff_after_loop'),
    'choice:ind_019': ('i19_bridge_any_shared_var',),
    'choice:ind_020': ('i20_bridge_copy_guards',),
    'choice:ind_021': ('bridge_most_rules', 'bridge_keep', 'bridge_most_rules_keep'),
    'choice:ind_022': ('compose_canon',),
    'choice:ind_024': ('i24_rule1_any_occurrence',),
    'choice:ind_025': ('i25_stub_guards',),
    'choice:ind_026': ('i26_keep_free_moves',),
    'choice:ind_027': ('i27_rule2_majority', 'i27b_rule2_does_last'),
    'choice:ind_028': ('i28_rule3_role_first',),
    'choice:ind_029': ('i29_reach_more_heads',),
    'choice:ind_030': ('i30_twins_majority',),
    'choice:ind_033': ('i33_vocab_from_originals',),
    'choice:ind_035': ('i35_edge_max',),
    'choice:ind_036': ('i36_same_head_always',),
    'choice:ind_037': ('i37_temporal_keep_hubs',),
    'choice:ind_039': ('i39_shared_all_readers',),
    'choice:ind_040': ('i40_legality_next_only',),
    'choice:ind_048': ('i48_coassign_shared',),
    'choice:ind_049': ('i49_consensus_strict',),
    'choice:ind_051': ('i51_generic_strongest',),
    'choice:ind_052': ('i52_setup_role',),
    'choice:ind_054': ('i54_k_needed_all',),
    'choice:ind_056': ('i56_subjparts_1', 'subjparts_3'),
    'choice:ind_057': ('fam_body_sorted', 'r32h_no_fam'),
    'choice:ind_058': ('i58_family_no_override',),
    'choice:ind_060': ('i60_merge_action_keys',),
    'choice:ind_067': ('i67_orphans_alone',),
    'choice:ind_068': ('i68_pool_after_attach',),
    'choice:ind_071': ('i71_enders_positive_guards',),
    'choice:ind_072': ('i72_pool_unique_best',),
    'choice:ind_075': ('i75_gap_no_group',),
    'choice:ind_076': ('bug76_alone_only', 'r32h_no_bug76', 'opt_majority_None'),
    'choice:ind_079': ('i79_defs_no_role_sees',),
    'choice:ind_080': ('opt_pure_only_False',),
    'choice:ind_086': ('i86_defs_before_attach',),
    'choice:ind_088': ('i88_plumb_before_defs',),
    'choice:ind_092': ('i92_setaside_to_setup',),
    'choice:ind_095': ('i95_users_via_aliases',),
    'choice:ind_096': ('i96_ignore_setup_users',),
    'choice:ind_098': ('i98_most_writers',),
    'choice:ind_099': ('i99_flow_positive_reads', 'i99b_flow_flatten_and'),
    'choice:ind_101': ('i101_lone_reads_view',),
    'choice:ind_102': ('i102_lone_chain',),
    # varied on the final method itself (new_choices.json, 2026-12-23)
    'lgref/identify/v2.py:944:literal:True': ('round6_no_exclusions', 'round6_no_parts'),
    'choice:definitions_whole_order': ('definitions_count_only', 'definitions_tie_hash'),
    'choice:pool_ties_go_to_pool': ('pool_tie_to_group',),
    'choice:strays_count_then_size': ('strays_tie_stay',),
    'choice:ind_055': ('subject_all_mentioned',),
}
