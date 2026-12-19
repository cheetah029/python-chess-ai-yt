"""Evaluate given removal texts under THIS tree's code, reference side built fresh (no cache).
usage: eval_texts.py texts.json out.json"""
import sys, json, time; sys.path[:0]=['.','src']
from lgref.bench import v22_display as vd, catalog
spec = json.load(open(sys.argv[1])); game = spec['game']
base_text = open(catalog.game_path(game)).read()
t = time.time()
states, how, refs, ref_seconds, cached = vd._load_refs(game, base_text, None)
t_ref = time.time() - t
rows = []
for i, j in enumerate(spec['jobs']):
    if 'text' not in j:
        rows.append({'job': j, 'row': None}); continue
    job = (game, j['method'], j['procedure'], j['group'], j['text'], set(j['touched']), j['empty'],
           j['n_relaxed'], j['n_protected'], None)
    t1 = time.time()
    rows.append({'job': {k: v for k, v in j.items() if k != 'text'}, 'row': vd.evaluate(refs, job), 'seconds': time.time() - t1})
    if (i + 1) % 5 == 0:
        print('%s %d/%d %.0fs' % (game, i + 1, len(spec['jobs']), time.time() - t), flush=True)
json.dump({'game': game, 'reference_seconds': t_ref, 'state_set': how, 'n_states': len(states), 'rows': rows,
           'total_seconds': time.time() - t}, open(sys.argv[2], 'w'), default=list)
print(game, 'reference side %.0fs' % t_ref, 'total %.0fs' % (time.time() - t))
