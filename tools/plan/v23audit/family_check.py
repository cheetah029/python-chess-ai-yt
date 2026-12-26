"""What action families, twins and same-up-to-name classes does each version find? (#648, #653)

    python tools/plan/v23audit/family_check.py OUT.json [--royal]

No grouping: only the steps that read the rules run. On the 324 development inputs (or Royal Chess), for
V2.3 and 12k:
- `one_action`: families whose statements all read one and the same action. A family is meant to be one
  rule shared by several actions, so such a family is an over-match;
- `twins`, `classes`: the copies set aside with a live twin and the relations that are the same up to name,
  with V2.3's exact comparison and with 12k's (conditions sorted by shape).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path[:0] = [REPO, os.path.join(REPO, 'src'), HERE]


def moves(form, out):
    """The action names in every does(R, M) of `form`; '?' for a move that is only a variable."""
    if isinstance(form, tuple):
        if form and form[0] == 'does' and len(form) == 3:
            m = form[2]
            name = m[0] if isinstance(m, tuple) else m
            out.add('?' if name.startswith('?') else name)
        for t in form:
            moves(t, out)
    return out


def families(view):
    """[(sorted positions, sorted action names)] of the families `v2.action_families` finds."""
    from lgref.identify import v2
    by = {}
    for s, key in v2.action_families(view).items():
        by.setdefault(key, []).append(s)
    node = {n.node_id: n for n in view}
    return sorted((sorted(node[s].index for s in m), sorted(set().union(*(moves(node[s].raw, set()) for s in m))))
                  for m in by.values())


def read(forms, final):
    """(the statements V2.3 or 12k groups, their number in the caller's file, twins, classes)."""
    from lgref.identify import clauses, v23, v23_order as o
    seen = {}
    plain_t, plain_c = v23.twins, v23.same_up_to_name

    def twins(*a, **k):
        seen['twins'] = plain_t(*a, **k)
        return seen['twins']

    def same(fs):
        got = plain_c(fs)
        seen['classes'] = {n: c for n, c in got.items() if len(c) > 1}
        return got
    v23.twins, v23.same_up_to_name = twins, same
    try:
        if final:
            with o.scope():
                new, order = o.standard_form(o.category_names(forms))
                view, _v, aside = v23.analyse(o.ranked_nodes(new), v23.RULES_C3F12L, with_twins=True)
                fam = families([n for n in view if n.index not in aside])
        else:
            order = list(range(len(forms)))
            view, _v, aside = v23.analyse(clauses.normalize(forms), v23.RULES_C3F12K, with_twins=True)
            fam = families([n for n in view if n.index not in aside])
    finally:
        v23.twins, v23.same_up_to_name = plain_t, plain_c
    back = order.__getitem__
    return ([(sorted(map(back, m)), a) for m, a in fam],
            sorted((back(i), back(j)) for i, j in seen.get('twins', {}).items()),
            sorted({len(c) for c in seen.get('classes', {}).values()}), len(seen.get('classes', {})))


def main(argv):
    import invariance_property as ip
    import slot_floor
    if '--royal' in argv:
        from ggp.infix import parse_infix
        inputs = [('royal', parse_infix(open(os.path.join(REPO, 'docs/gdl/integrated.gdl'), encoding='utf-8').read()))]
    else:
        inputs = [('%s|%s' % (g, rw), slot_floor.forms_of(g, rw)) for g in ip.DEV for rw in slot_floor.rewrite_names()]
    out = {}
    for name, forms in inputs:
        out[name] = {}
        for label, final in (('V2.3', True), ('12k', False)):
            fam, tw, sizes, n = read(forms, final)
            out[name][label] = {'families': len(fam), 'one_action': [f for f in fam if len(f[1]) == 1], 'twins': tw,
                                'classes': n}
    json.dump(out, open(argv[0], 'w'))
    for label in ('V2.3', '12k'):
        bad = {k: v[label]['one_action'] for k, v in out.items() if v[label]['one_action']}
        print(label, 'families', sum(v[label]['families'] for v in out.values()), '| inputs with a one-action family',
              len(bad), '| such families', sum(map(len, bad.values())))
        for k, f in bad.items():
            print('   ', k, f[:4])
    print('twins differ on', [k for k, v in out.items() if v['V2.3']['twins'] != v['12k']['twins']])
    print('number of relations in a same-up-to-name class differs on',
          [(k, v['12k']['classes'], v['V2.3']['classes']) for k, v in out.items()
           if v['V2.3']['classes'] != v['12k']['classes']])


if __name__ == '__main__':
    main(sys.argv[1:])
