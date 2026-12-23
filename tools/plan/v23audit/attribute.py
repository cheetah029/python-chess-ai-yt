"""Attribute each invariance-property difference (#648) to a registry decision, by switching the
suspected decision to an order-free version IN THIS PROCESS ONLY (monkeypatches, nothing in lgref/
changes) and checking whether the difference disappears.

    python tools/plan/v23audit/attribute.py IP.json OUT.json

Probes, tried in turn on each changed case:
- consensus: is the consensus partition already different? -> choice:consensus_shuffle_from_input_order
  (#47, with Louvain's order dependence #42);
- families: v2._canonical_rule with the body sorted by shape -> choice:ind_057 (#57);
- otherwise: UNATTRIBUTED (a missed decision).
"""
import json
import random
import sys

sys.path[:0] = ['.', 'src', 'tools/plan/v23audit']
import invariance_property as ip  # noqa: E402


def _canonical_sorted(raw):
    from lgref.identify import v2
    if isinstance(raw, tuple) and raw and raw[0] == '<=':
        body = sorted(raw[2:], key=lambda g: v2._canonical_rule(g))
        raw = raw[:2] + tuple(body)
    return ORIG_CANON(raw)


def _sorted_raw(raw):
    if isinstance(raw, tuple) and raw and raw[0] == '<=':
        return raw[:2] + tuple(sorted(raw[2:], key=repr))
    return raw


def _content_key(n):
    from lgref.identify import v2
    raw = n.raw
    if isinstance(raw, tuple) and raw and raw[0] == '<=':
        raw = raw[:2] + tuple(sorted(raw[2:], key=repr))
    return (v2.structural_signature(n), ORIG_CANON(raw))


def case(forms, game, kind, trial, patch=None):
    from lgref.identify import v2
    rec = []
    orig_co = v2.co_assignment
    if patch in ('consensus', 'both'):
        def co(nodes, *a, **k):
            return orig_co(sorted(nodes, key=_content_key), *a, **k)
        v2.co_assignment = co
    orig_cp = v2.consensus_partition

    def cp(nodes, together, *a, **k):
        out = orig_cp(nodes, together, *a, **k)
        rec.append((nodes, out))
        return out
    v2.consensus_partition = cp
    if patch in ('families', 'both', 'all'):
        v2._canonical_rule = _canonical_sorted
    from lgref.identify import clauses
    orig_id = clauses.ClauseNode.node_id
    orig_norm = clauses.normalize
    if patch == 'all':
        # name- and order-free ids and consensus order: a Weisfeiler-Lehman label of each statement over
        # the statement graph and the atoms it shares, with no argument paths (the screen's
        # _content_order_total(paths=False)); statements equal under it are interchangeable
        sys.path.insert(0, '/Users/ag/Code/python-chess-ai-yt/.agents/sweep3c')
        from tools.sweep3c import variants as sv

        def norm(forms, *a, **k):
            nodes = orig_norm(forms, *a, **k)
            ordered = sv._content_order_total(nodes, paths=False)
            AUDIT_IDS.clear()
            for rank, n in enumerate(ordered):
                AUDIT_IDS[id(n)] = 'n%04d' % rank
            return nodes

        def content_id(self):
            return AUDIT_IDS.get(id(self)) or orig_id.fget(self)
        clauses.ClauseNode.node_id = property(content_id)
        clauses.normalize = norm

        def co2(nodes, *a, **k):
            return orig_co(sorted(nodes, key=lambda n: n.node_id), *a, **k)
        v2.co_assignment = co2
    try:
        def run(fs, back):
            rec.clear()
            part = ip.partition(fs, back)
            from lgref.identify.clauses import normalize
            idx = {n.node_id: back[n.index] for n in normalize(fs)}
            cons = [frozenset(frozenset(idx.get(s, s) for s in p) for p in out) for _n, out in rec]
            return part, cons
        b, bc = run(forms, list(range(len(forms))))
        rng = random.Random('%s|%s|%d' % (game, kind, trial))  # nosec B311
        new, back = ip.TRANSFORMS[kind](forms, rng)
        t, tc = run(new, back)
    finally:
        v2.consensus_partition = orig_cp
        v2._canonical_rule = ORIG_CANON
        v2.co_assignment = orig_co
        clauses.ClauseNode.node_id = orig_id
        clauses.normalize = orig_norm
    return ip.differences(b, t), bc == tc


def main(src, out):
    from ggp.infix import parse_infix
    from lgref.bench import catalog
    from lgref.identify import v2
    global ORIG_CANON
    ORIG_CANON = v2._canonical_rule
    rows = [r for r in json.load(open(src))['rows'] if r['n_changed']]
    res = []
    for r in rows:
        forms = parse_infix(open(catalog.game_path(r['game'])).read())
        diff, cons_same = case(forms, r['game'], r['kind'], r['trial'])
        got = {'game': r['game'], 'kind': r['kind'], 'trial': r['trial'], 'n_changed': len(diff)}
        causes = []
        if not cons_same:
            causes.append('choice:consensus_shuffle_from_input_order (#47, #42)')
        d_cons, _ = case(forms, r['game'], r['kind'], r['trial'], patch='consensus')
        d_fam, _ = case(forms, r['game'], r['kind'], r['trial'], patch='families')
        d_both, _ = case(forms, r['game'], r['kind'], r['trial'], patch='both')
        if cons_same or d_fam != diff:
            if len(d_fam) < len(diff):
                causes.append('choice:ind_057 (#57)')
        got.update(after_consensus_fix=len(d_cons), after_family_fix=len(d_fam), after_both=len(d_both))
        got['cause'] = ' + '.join(causes) if causes else 'none of the two probes'
        if d_both:
            d_all, _ = case(forms, r['game'], r['kind'], r['trial'], patch='all')
            got['after_all'] = len(d_all)
            if len(d_all) < len(d_both):
                got['cause'] += ' + choice:ind_001 (#1, node ids carry the statement position)'
            if d_all:
                got['cause'] += '; UNATTRIBUTED: %d statements still differ with all three fixed' % len(d_all)
                got['residual'] = d_all
        print(json.dumps(got), flush=True)
        res.append(got)
    json.dump(res, open(out, 'w'), indent=0)


ORIG_CANON = None
AUDIT_IDS = {}

if __name__ == '__main__':
    main(*sys.argv[1:3])
