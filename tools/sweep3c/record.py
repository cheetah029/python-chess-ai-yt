"""One committed record per sweep variant (#645, user 2026-12-22: save every V2.3 round):
its exact configuration and its results so far. usage: record.py OUT_DIR"""
import glob, json, os, sys
sys.path[:0] = ['.', 'src']
from tools.sweep3c import variants
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
base = json.load(open('.out/s1_base.json'))['games']
for name, spec in variants.build().items():
    rec = {'variant': name, 'method': 'lgref_v23_c3f12k with one change', 'config': spec,
           'commit_tree': 'claude/v23-sweep-3c', 'stage1': None, 'stage2': None, 'stage3': {}, 'stage3b': None}
    p = '.out/s1_%s.json' % name
    if os.path.exists(p):
        g = json.load(open(p))['games']
        rec['stage1'] = {k: {'hash': v['hash'], 'equal_to_12k': v['hash'] == base[k]['hash'],
                             'singletons': v['singletons'], 'groups': v['groups']} for k, v in g.items()}
    for tag, key in (('s2', 'stage2'), ('s3b', 'stage3b')):
        p = '.out/%s_%s.json' % (tag, name)
        if os.path.exists(p):
            rec[key] = [{k: r[k] for k in ('game', 'rewrite', 'seed', 'f1')} for r in json.load(open(p))['rows']]
    for p in glob.glob('.out/s3_%s_*.json' % name):
        game = p[len('.out/s3_%s_' % name):-5]
        rec['stage3'][game] = [{k: r[k] for k in ('group', 'procedure', 'valid', 'empty', 'touched', 'invalid_reason')}
                               for r in json.load(open(p))['rows'] if r['game'] == game]
    json.dump(rec, open(os.path.join(out, name + '.json'), 'w'), indent=0, sort_keys=True)
json.dump({'variant': 'base (12k)', 'stage1': base}, open(os.path.join(out, '_base_12k.json'), 'w'), indent=0)
print('wrote', len(variants.build()) + 1)
