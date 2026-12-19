"""Planning measurement for one game (run from the plan18 clone): distinct removal texts (plain check, 7 versions,
and equal-count K1 focus 12i + K2), the reference-side build time and peak memory (fresh, no cache), and the
time of 3 removal evaluations. Prints a progress line per stage."""
import sys, time, json, resource, random
sys.path[:0] = ['.', 'src']
from lgref.bench import experiments as ex, v22_display as vd, equal_count as ec, catalog
from lgref.identify import v2
game, out = sys.argv[1], sys.argv[2]
M = ['random_matched', 'lgref', 'lgref_v2', 'lgref_v21_ra', 'lgref_v22', 'lgref_v23_c3f', 'lgref_v23_c3f12i']
def rss(): return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9   # bytes on macOS
res = {'game': game}
t = time.time()
nodes = ex._nodes(game); res['statements'] = len(nodes)
g = ec._graph(nodes); keys = v2.structural_keys(nodes)
base = {m: ex.grouping_for(m, nodes, 0) for m in M}
res['counts'] = {m: len(ec.displayed(x)) for m, x in base.items()}
items = {}
def add(gr):
    for proc in vd.PROCEDURES:
        for k, item, err in vd.display_interventions(nodes, gr, proc):
            if item is not None and not item.empty:
                items.setdefault(item.text, (gr, proc, k, item))
for m in M: add(base[m])
n_plain = len(items)
for o in M:
    if o != 'lgref_v23_c3f12i':
        for gr in ec.pairwise(base, 'lgref_v23_c3f12i', o, nodes, g, keys)[1].values(): add(gr)
for gr in ec.smallest(base, nodes, g, keys)[1].values(): add(gr)
res.update(texts_plain=n_plain, texts_union=len(items), groupings_seconds=round(time.time() - t, 1))
print(game, 'texts plain %d union %d, groupings %.0fs, maxrss %.2f GB' % (n_plain, len(items), time.time() - t, rss()), flush=True)
if len(sys.argv) > 3:
    json.dump(res, open(out, 'w'), indent=1, default=list); print(game, 'counts only'); sys.exit(0)
t = time.time()
base_text = open(catalog.game_path(game)).read()
states, how, refs, ref_seconds, cached = vd._load_refs(game, base_text, None)
res.update(reference_seconds=round(time.time() - t, 1), n_states=len(states), state_set=how, n_changes=len(refs.changes),
           maxrss_after_refs_gb=round(rss(), 2))
print(game, 'reference side %.0fs, %d states (%s), %d changes, maxrss %.2f GB' % (time.time() - t, len(states), how, len(refs.changes), rss()), flush=True)
sample = random.Random(20261217).sample(sorted(items), min(3, len(items)))
times = []
for text in sample:
    gr, proc, k, item = items[text]
    touched = {int(n.split('#')[1]) for n in item.removed} | {int(n.split('#')[1]) for n in item.relaxed}
    job = (game, gr.method, proc, k, text, touched, item.empty, sum(len(p) for p in item.relaxed.values()), len(item.protected), None)
    t1 = time.time(); vd.evaluate(refs, job); times.append(time.time() - t1)
    print(game, 'removal %.1fs' % times[-1], flush=True)
res.update(removal_seconds=[round(x, 1) for x in times], maxrss_gb=round(rss(), 2))
json.dump(res, open(out, 'w'), indent=1, default=list)
print(game, 'done', json.dumps(res), flush=True)
