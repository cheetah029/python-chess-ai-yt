"""From try12m (94e5500): the displayed-group removal texts of lgref_v23_c3f12i, lgref_v22 and random_matched.
usage: make_texts.py game out.json [sample_n seed]"""
import sys, json, random; sys.path[:0]=['.','src']
from lgref.bench import experiments as ex, v22_display as vd
game, out = sys.argv[1], sys.argv[2]
nodes = ex._nodes(game); jobs = []
for m in ('lgref_v23_c3f12i', 'lgref_v22', 'random_matched'):
    gr = ex.grouping_for(m, nodes, 0)
    for proc in vd.PROCEDURES:
        for k, item, err in vd.display_interventions(nodes, gr, proc):
            if item is None:
                jobs.append({'method': m, 'procedure': proc, 'group': k, 'error': err}); continue
            touched = sorted({int(n.split('#')[1]) for n in item.removed} | {int(n.split('#')[1]) for n in item.relaxed})
            jobs.append({'method': m, 'procedure': proc, 'group': k, 'text': item.text, 'touched': touched,
                         'empty': item.empty, 'n_relaxed': sum(len(p) for p in item.relaxed.values()),
                         'n_protected': len(item.protected)})
if len(sys.argv) > 3:
    n, seed = int(sys.argv[3]), int(sys.argv[4])
    pool = [j for j in jobs if 'text' in j and not j['empty'] and j['method'] != 'random_matched']
    jobs = random.Random(seed).sample(pool, n)
json.dump({'game': game, 'jobs': jobs}, open(out, 'w'))
print(game, len(jobs), 'jobs')
