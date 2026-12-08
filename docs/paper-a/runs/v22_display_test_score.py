"""(Kept for traceability; run from the repo root with the item-8 parts at ITEM8.) Score V2.2's test-set displayed-group removals against V2.0 and V2.1 (item-8 rows, 48ee0f0,
same measuring code) and the V0 control (item-8 ctl rows). Run from repo/."""
import json, glob, os, sys
sys.path[:0] = ['.']
from lgref.bench import v22_display as vd
ITEM8 = '../../paper-a-export/disp2/out'
mine = [json.load(open(p)) for p in sorted(glob.glob('../amend/test/parts/*.json'))]
games = set(g for p in mine for g in p['setup'])
rec = vd.merge(mine)
theirs, ctl_parts, setup_diff, missing = [], [], [], []
for g in rec['games']:
    p = os.path.join(ITEM8, 'part_%s.json' % g)
    if not os.path.exists(p) or os.path.getsize(p) == 0:
        missing.append(g); continue
    t = json.load(open(p))
    if t['setup'][g]['changes'] != rec['setup'][g]['changes'] or t['setup'][g]['n_states'] != rec['setup'][g]['n_states']:
        setup_diff.append(g)
    theirs += [r for r in t['rows'] if r['game'] == g and r['method'] in ('lgref_v2', 'lgref_v21_ra')]
    ctl_parts.append(json.load(open(os.path.join(ITEM8, 'ctl_%s.json' % g))))
key = lambda r: (r['game'], r['procedure'], tuple(sorted(r['touched'] or ())), r['n_protected'], r['n_relaxed'])
fields = ('changes', 'valid', 'invalid_reason', 'n_changed_atoms', 'empty', 'changes_by_ref')
th = {key(r): r for r in theirs}
same = diff = 0
for r in rec['rows']:
    o = th.get(key(r))
    if o is None: continue
    if all(r.get(f) == o.get(f) for f in fields): same += 1
    else: diff += 1
ok = [g for g in rec['games'] if g not in missing]
combined = dict(rec, rows=[r for r in rec['rows'] if r['game'] in ok] + theirs, games=ok)
control = vd.merge(ctl_parts) if ctl_parts else None
out = {'games': ok, 'missing_item8': missing, 'setup_differs': setup_diff,
       'identical_removals_equal': same, 'identical_removals_differ': diff, 'verdicts': {}}
for proc in ('ownership', 'delete_group'):
    for other in ('lgref_v21_ra', 'lgref_v2'):
        for c in (None, control):
            got = vd.d_b(combined, 'lgref_v22', other, proc, control=c)
            out['verdicts']['%s vs %s%s' % (proc, other, ' +neither' if c else '')] = {
                'w/t/l': '%d / %d / %d' % (got['wins'], got['ties'], got['losses']),
                'both_valid': sum(got['both'].values()), 'neither': sum(got['no_match'].values()),
                'per_game_both': got['both']}
    for m in ('lgref_v22', 'lgref_v21_ra', 'lgref_v2'):
        v = vd.validity_by_game(combined, m, proc)
        out['valid_%s_%s' % (proc, m)] = v
print(json.dumps(out, indent=1, default=str))
if '--diffs' in sys.argv:
    for r in rec['rows']:
        o = th.get(key(r))
        if o is not None and not all(r.get(f) == o.get(f) for f in fields):
            print('DIFF', key(r), o['method'], [(f, str(r.get(f))[:80], str(o.get(f))[:80]) for f in fields if r.get(f) != o.get(f)])
