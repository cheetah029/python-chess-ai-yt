"""Sweep variants for the audit's multi-line alternatives (#648/#645), registered by variants.build().
Each is the simplest faithful version of the first content-based alternative in the value registry
(docs/paper-a/v23-value-registry.json, choice:ind_NNN); what a version leaves out is noted.
"""
I = 'lgref.identify.'


def _p_pool_after_attach():
    """#68: pooling (12b) AFTER ordinary attachment instead of before: attach runs without pooling,
    then the fragments still alone are pooled by the same rule against the groups of 2+."""
    from lgref.identify import v2
    att = v2.attach

    def attach(rule_level, setup, node_ids, g, **kw):
        pu = kw.get('pool_unkeyed')
        if pu is None:
            return att(rule_level, setup, node_ids, g, **kw)
        res = att(rule_level, setup, node_ids, g, **dict(kw, pool_unkeyed=None))
        attached = [set(x) for x in res[0]]
        setup_f = frozenset(setup)
        big = [frozenset(x) for x in attached if len(x) > 1 and frozenset(x) != setup_f]
        frags = sorted(next(iter(x)) for x in attached if len(x) == 1 and frozenset(x) != setup_f)
        pooled = v2.pool_fragments(frags, big, g, pu, mode=kw.get('pool_mode'), nodes=kw.get('pool_nodes'))
        joined = set().union(*pooled) if pooled else set()
        attached = [x for x in attached if not (len(x) == 1 and x <= joined)] + [set(c) for c in pooled]
        return (attached,) + tuple(res[1:])
    v2.attach = attach


def _p_lone_chain():
    """#102: 12k's lone placement repeated to a fixed point, so a lone statement can join a group that an
    earlier placement made (12k decides all from the input grouping, once). Still never joins another
    lone statement directly."""
    from lgref.identify import v23_lone
    once = v23_lone.place_lone

    def place(nodes, groups, setup):
        moves = []
        for _ in range(len(nodes) + 1):
            groups, setup, m = once(nodes, groups, setup)
            if not m:
                break
            moves += m
        return groups, setup, moves
    v23_lone.place_lone = place


def _to_setup(groups, node_id, by_index):
    """#92: a set-aside statement with no member in any group joins the setup group (the group holding
    the `init` statements); with no setup group it stays a group of its own, as in 12k."""
    init = {n.node_id for n in by_index.values() if getattr(n, 'head_kind', None) == 'fluent_init'}
    for g in groups:
        if g & init:
            g.add(node_id)
            return
    groups.append({node_id})


ALL_LEFT = ('for s in ([] if not all(not any(_reads_action(by_id[o], key[0]) for o in set(where.get(x, ())) - {x}) '
            'for x in left) else list(left)[:1]):')


def add(out, late):
    late['pool_after_attach'] = _p_pool_after_attach
    late['lone_chain'] = _p_lone_chain
    # #54: a key is needed only if ALL left statements sit where no other statement reads the action
    out['i54_k_needed_all'] = [('src', I + 'v2:570', ('for s in left:', ALL_LEFT))]
    # #55: with several subject constants the key carries all of them (12k: no subject)
    out['i55_subject_all_mentioned'] = [('src', I + 'v2:656', (
        'if len(mentioned) == 1 else None)', 'if len(mentioned) == 1 else (tuple(sorted(mentioned)) or None))'))]
    # #58: family keys only for statements without an action key (12k: families override)
    out['i58_family_no_override'] = [('src', I + 'v2:1590', (
        'keys.update(families)', 'keys.update({k_: v_ for k_, v_ in families.items() if k_ not in keys})'))]
    # #68: pooling after attachment
    out['i68_pool_after_attach'] = [('patch', 'pool_after_attach', '')]
    # #71: frame enders also include relations the frame reads positively
    out['i71_enders_positive_guards'] = [
        ('src', I + 'v2:1259', ("if isinstance(g, tuple) and g[0] == 'not':",
                                "if isinstance(g, tuple) and (g[0] == 'not' or _name_of(g) not in ('true', 'does', 'distinct')):")),
        ('src', I + 'v2:1260', ('inner = g[1]', "inner = g[1] if g[0] == 'not' else g"))]
    # #75: a fragment with no positive group weight is not counted as tie-placed (gap 1, not 0)
    out['i75_gap_no_group'] = [('src', I + 'v2:1305', (
        'if not ws or ws[0] <= 0 or (len(ws) > 1 and ws[1] == ws[0]):',
        'if not ws or ws[0] <= 0:\n        return 1.0\n    if len(ws) > 1 and ws[1] == ws[0]:'))]
    # #92: an unplaceable set-aside statement joins the setup group
    out['i92_setaside_to_setup'] = [('setattr', I + 'v23:_sweep_to_setup', _to_setup),
                                    ('src', I + 'v23:1010', ('groups.append({node_id})',
                                                             '_sweep_to_setup(groups, node_id, by_index)'))]
    # #102: 12k's lone placement chained to a fixed point
    out['i102_lone_chain'] = [('patch', 'lone_chain', '')]
    # #63 is not built: letting fragments join fragments before groups is 12b pooling, which 12k already
    # runs (and #68, #69, #72 vary its order, tie rule and partners).
