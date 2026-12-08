"""Royal Chess inspection under the representation rewrites (original, A, B): groupings of V1, V2.0,
V2.1, V2.2; counts, approximate page alignment through provenance, consistency against the original
grouping. Inspection only (never tuning). Run from the repo root."""
import sys, json, time, collections
sys.path[:0] = ['.', 'src']
from ggp.infix import parse_infix
from lgref.identify.clauses import normalize
from lgref.bench import rewrites as R, metrics, wellformed
from lgref.bench.experiments import grouping_for, project, _with_singletons
GDL = 'docs/gdl/integrated.gdl'
PAGE = '/Users/ag/Code/python-chess-ai-yt/.agents/royal-groupings/page/data.json'
text = open(GDL).read()
forms = parse_infix(text)
nodes = normalize(forms)
page = json.load(open(PAGE))
assert len(page['statements']) == len(nodes), (len(page['statements']), len(nodes))
cat = [s['cat'] for s in page['statements']]
verify = '--verify' in sys.argv
out = {}
for name in ('original', 'successor_relation', 'successor_block'):
    if name == 'original':
        new_forms, prov = forms, {i: {i} for i in range(len(forms))}
    else:
        new_forms, prov = R.rewrite(name, forms)
    new_nodes = normalize(new_forms)
    entry = {'statements': len(new_forms)}
    if verify and name != 'original':
        t = time.time()
        states, _ = wellformed.walk(text, games=2, seed=3, max_plies=12)
        entry['verify'] = R.verify(name, text, states)[:3]
        entry['verify_states'] = len(states); entry['verify_s'] = round(time.time() - t, 1)
    for method in ('lgref', 'lgref_v2', 'lgref_v21_ra', 'lgref_v22'):
        t = time.time()
        g = grouping_for(method, new_nodes, 0)
        sec = time.time() - t
        groups = [list(x) for x in g.groups]
        index = {n.node_id: i for i, n in enumerate(new_nodes)}
        tot = pure = one = 0
        for x in groups:
            cats = [cat[o] for s in x for o in prov.get(index[s], ())]
            if not cats:
                continue
            tot += len(cats)
            c = collections.Counter(cats)
            pure += c.most_common(1)[0][1]
            one += len(c) == 1
        row = {'groups': len(groups), 'largest': max(map(len, groups)), 'one_statement': sum(len(x) == 1 for x in groups),
               'alignment_approx': round(pure / tot, 3), 'one_category': one, 'seconds': round(sec, 1)}
        if name != 'original':
            before = grouping_for(method, nodes, 0)
            ref = _with_singletons({i: {('g', k) for k in grp} for i, grp in enumerate(before.membership()[n.node_id] for n in nodes)})
            got = _with_singletons(project(g, prov, len(nodes)))
            row['consistency'] = round(metrics.bcubed(got, ref, list(range(len(nodes))))['f1'], 4)
        entry[method] = row
        print(name, method, json.dumps(row), flush=True)
    out[name] = entry
json.dump(out, open(sys.argv[1], 'w'), indent=1)
