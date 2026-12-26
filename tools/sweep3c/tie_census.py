"""How often each order-dependent tie actually occurs (#645 batch 3), on the 18 dev originals and
their 17 rewrites, seed 0: (1) the plumbing attacher's count tie, (3) C13/place_alone's
generic_group with 2+ candidate groups, (2) a predicate variant matching 2+ bases."""
import collections
import itertools
import sys

sys.path[:0] = ['.', 'src']
from tools.sweep3c.stage1 import DEV, METHOD  # noqa: E402
from lgref.identify import clauses as C, v2, v23  # noqa: E402

hits = collections.Counter()
where = collections.defaultdict(set)
CUR = ['']

# (3) generic_group: count calls with 2+ candidates
orig_gg = v2.generic_group


def gg(level, keys, action):
    n = sum(1 for u in level if len(u) > 1 and any(keys.get(s) == (action, None) for s in u))
    if n > 1:
        hits['generic_group'] += 1
        where['generic_group'].add(CUR[0])
    return orig_gg(level, keys, action)


v2.generic_group = gg

# (1) attacher: count ties at the top count
orig_att = v23.attacher


def attacher(view, plumbing):
    inner = orig_att(view, plumbing)
    by_index = {n.index: n for n in view}
    defined = {}
    for n in view:
        head = v23._name(v23._head(getattr(n, 'original_raw', n.raw)))
        if head:
            defined.setdefault(head, []).append(n.index)

    def attach(groups):
        gs = [set(g) for g in groups]
        for stub_index in sorted(plumbing):
            callee = plumbing[stub_index]
            if isinstance(callee, int):
                members = [by_index[callee].node_id]
            elif isinstance(callee, tuple):
                members = [by_index[i].node_id for i in callee[1] if i not in plumbing]
            else:
                members = [by_index[i].node_id for i in sorted(defined.get(callee, [])) if i not in plumbing]
            counts = [sum(1 for m in members if m in g) for g in gs]
            top = max(counts) if counts else 0
            if top and counts.count(top) > 1:
                hits['attacher'] += 1
                where['attacher'].add(CUR[0])
        return inner(groups)
    return attach


v23.attacher = attacher

# (2) aliases: a variant with 2+ bases that pass in the same pass
orig_alias = C.detect_predicate_aliases


def aliases(forms):
    out = orig_alias(forms)
    # re-run the search recording every base that would pass for each found variant
    clauses = collections.OrderedDict()
    for form in forms:
        if not (isinstance(form, tuple) and len(form) > 2 and form[0] == '<='):
            continue
        head = form[1]
        pred = C.head_predicate(head)
        if not pred or pred in C.CONTROL_FORMS or pred in C.ROLE_FORMS:
            continue
        args = tuple(head[1:]) if isinstance(head, tuple) else ()
        clauses.setdefault(pred, []).append((args, tuple(form[2:])))
    arity = {}
    for pred, cs in list(clauses.items()):
        sizes = {len(a) for a, _b in cs}
        if len(sizes) != 1:
            del clauses[pred]
        else:
            arity[pred] = sizes.pop()
    canon = {p: {C._canonical_clause(a, b) for a, b in cs} for p, cs in clauses.items()}
    final = {v: (b, None) for v, b in out.items()}
    for variant in out:
        bases = set()
        for base in clauses:
            if base == variant:
                continue
            k = arity[variant] - arity[base]
            if k <= 0:
                continue
            for extra in itertools.combinations(range(arity[variant]), k):
                trial = {x: y for x, y in final.items() if x != variant}
                trial = {x: (y[0], None) for x, y in trial.items()}
                try:
                    ok = C._is_variant(clauses[variant], extra, canon[base], {**{}, **{}})
                except Exception:
                    ok = False
                if ok:
                    bases.add(base)
        if len(bases) > 1:
            hits['alias'] += 1
            where['alias'].add(CUR[0])
    return out


C.detect_predicate_aliases = aliases


def main():
    from ggp.infix import parse_infix
    from lgref.bench import catalog, experiments as ex, rewrites
    from lgref.identify.clauses import normalize
    names = sys.argv[1].split(',') if len(sys.argv) > 1 else list(rewrites.REWRITES)
    for game in DEV:
        forms = parse_infix(open(catalog.game_path(game)).read())
        CUR[0] = game + ':original'
        ex.grouping_for(METHOD, normalize(forms), 0)
        for name in names:
            new_forms, _p = rewrites.rewrite(name, forms, seed=0)
            CUR[0] = game + ':' + name
            ex.grouping_for(METHOD, normalize(new_forms), 0)
    print(dict(hits))
    for k, v in where.items():
        print(k, len(v), sorted(v))


if __name__ == '__main__':
    main()
