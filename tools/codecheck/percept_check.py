"""Prove that montyhall-style differences between 94e5500 and 3c0d3f6 are the percept atoms (#565) and nothing
else: re-evaluate every shared removal text on 3c0d3f6 with the percept atoms dropped (runtime patch:
behaviour.has_percepts -> False, so no 'sees' is collected for the base, the references or any candidate),
then compare each row with the old (94e5500) cached row on every evaluated field. Positive control: the
same texts evaluated unpatched must reproduce the differences. Throwaway cache: none (cache=None).
usage (from the 3c0d3f6 scratch clone): percept_check.py GAME OUT.json"""
import sys, json, glob, hashlib, time
sys.path[:0] = ['.', 'src']
from lgref.bench import experiments as ex, v22_display as vd, catalog, behaviour, equal_count as ec
from lgref.identify import v2
game, out = sys.argv[1], sys.argv[2]
OLD = '/Users/ag/Code/python-chess-ai-yt/.agents/v23/cache'
old = {}
for f in glob.glob('%s/rows_%s_*.jsonl' % (OLD, game)):
    if '_reach_' in f: continue
    for line in open(f):
        e = json.loads(line); old[e['text']] = e['row']
M = ['random_matched', 'lgref', 'lgref_v2', 'lgref_v21_ra', 'lgref_v22', 'lgref_v23_c3f', 'lgref_v23_c3f12i']
nodes = ex._nodes(game)
g = ec._graph(nodes); keys = v2.structural_keys(nodes)
base = {m: ex.grouping_for(m, nodes, 0) for m in M}
groupings = dict(base)
for o in M:
    if o != 'lgref_v23_c3f12i':
        groupings.update(ec.pairwise(base, 'lgref_v23_c3f12i', o, nodes, g, keys)[1])
groupings.update(ec.smallest(base, nodes, g, keys)[1])
jobs = {}
for m, gr in groupings.items():
    for proc in vd.PROCEDURES:
        for k, item, err in vd.display_interventions(nodes, gr, proc):
            if item is None: continue
            d = hashlib.sha256(item.text.encode('utf-8')).hexdigest()
            if d in old and d not in jobs:
                touched = {int(n.split('#')[1]) for n in item.removed} | {int(n.split('#')[1]) for n in item.relaxed}
                jobs[d] = (game, m, proc, k, item.text, touched, item.empty,
                           sum(len(p) for p in item.relaxed.values()), len(item.protected), None)
print(game, 'old rows', len(old), 'shared texts found', len(jobs), flush=True)
base_text = open(catalog.game_path(game)).read()
LABELS = {'game', 'method', 'procedure', 'group', 'touched', 'empty', 'n_relaxed', 'n_protected'}
def norm(x):
    if isinstance(x, dict):
        return {k: norm(v) for k, v in x.items() if not (k == 'sees' and v == 0)}
    if isinstance(x, list): return [norm(v) for v in x]
    return x
def diffs(a, b):
    """Fields that differ (labels excluded; scatter.entropy within 1e-12 accepted)."""
    a = {k: v for k, v in norm(a).items() if k not in LABELS}
    b = {k: v for k, v in norm(b).items() if k not in LABELS}
    if isinstance(a.get('scatter'), dict) and isinstance(b.get('scatter'), dict):
        ea, eb = a['scatter'].get('entropy'), b['scatter'].get('entropy')
        if isinstance(ea, float) and isinstance(eb, float) and abs(ea - eb) < 1e-12:
            a['scatter'] = dict(a['scatter'], entropy=eb)
    out = []
    for k in sorted(set(a) | set(b)):
        if a.get(k) == b.get(k): continue
        if k == 'changes_by_ref':
            for cid in sorted(set(a[k] or {}) | set(b[k] or {})):
                if (a[k] or {}).get(cid) != (b[k] or {}).get(cid):
                    out.append('changes_by_ref.' + cid)
        else:
            out.append(k)
    return out
res = {'game': game, 'old_rows': len(old), 'shared': len(jobs)}
orig = behaviour.has_percepts
for mode in ('unpatched', 'patched'):
    behaviour.has_percepts = orig if mode == 'unpatched' else (lambda text: False)
    t = time.time()
    states, how, refs, _s, _c = vd._load_refs(game, base_text, None)
    n_diff_rows = 0; n_items = 0; first = None; per_field = {}
    for i, (d, job) in enumerate(sorted(jobs.items())):
        row = vd.evaluate(refs, job)
        ds = diffs(old[d], row)
        if ds:
            n_diff_rows += 1; n_items += len(ds); first = first or (d, ds)
            for f in ds: per_field[f.split('.')[0]] = per_field.get(f.split('.')[0], 0) + 1
        if (i + 1) % 5 == 0:
            print(game, mode, '%d/%d %.0fs' % (i + 1, len(jobs), time.time() - t), flush=True)
    res[mode] = {'rows_differing': n_diff_rows, 'field_differences': n_items, 'by_field': per_field,
                 'first': first, 'seconds': round(time.time() - t, 1), 'sees_atoms_in_refs': sum(1 for a in refs.base_atoms if a[0] == 'sees') if hasattr(refs, 'base_atoms') and refs.base_atoms else None}
    print(game, mode, json.dumps(res[mode]), flush=True)
behaviour.has_percepts = orig
json.dump(res, open(out, 'w'), indent=1, default=list)
