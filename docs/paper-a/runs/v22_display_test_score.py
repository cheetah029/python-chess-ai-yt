"""Score frozen V2.2's test-set displayed-group removals against V2.0 and
V2.1 and the V0 control (item 8's records, the same measuring code). Run
from the repository root:

    python docs/paper-a/runs/v22_display_test_score.py \\
        > docs/paper-a/runs/v22_display_test_scored.json

Rows are matched across records by (game, procedure, touched statements,
protected and relaxed counts) to check that identical interventions give
identical rows."""
import gzip
import json
import sys

sys.path[:0] = ['.']
from lgref.bench import v22_display as vd  # noqa: E402

RUNS = 'docs/paper-a/runs/'


def _read(name):
    opener = gzip.open if name.endswith('.gz') else open
    with opener(RUNS + name, 'rt') as handle:
        return json.load(handle)


mine = _read('v22_display_test.json')
item8 = _read('disp_test.json.gz')
control = _read('disp_ctl_test.json.gz')
games = mine['games']
theirs = [r for r in item8['rows'] if r['game'] in games
          and r['method'] in ('lgref_v2', 'lgref_v21_ra')]
setup_diff = [g for g in games
              if item8['setup'][g]['changes'] != mine['setup'][g]['changes']
              or item8['setup'][g]['n_states'] != mine['setup'][g]['n_states']]


def key(r):
    return (r['game'], r['procedure'], tuple(sorted(r['touched'] or ())),
            r['n_protected'], r['n_relaxed'])


fields = ('changes', 'valid', 'invalid_reason', 'n_changed_atoms', 'empty',
          'changes_by_ref')
th = {key(r): r for r in theirs}
same = diff = 0
for r in mine['rows']:
    o = th.get(key(r))
    if o is None:
        continue
    if all(r.get(f) == o.get(f) for f in fields):
        same += 1
    else:
        diff += 1
combined = dict(mine, rows=mine['rows'] + theirs)
out = {'games': games, 'setup_differs': setup_diff,
       'identical_removals_equal': same, 'identical_removals_differ': diff,
       'verdicts': {}}
for proc in ('ownership', 'delete_group'):
    for other in ('lgref_v21_ra', 'lgref_v2'):
        for c in (None, control):
            got = vd.d_b(combined, 'lgref_v22', other, proc, control=c)
            out['verdicts']['%s vs %s%s' % (
                proc, other, ' +neither' if c else '')] = {
                'w/t/l': '%d / %d / %d' % (got['wins'], got['ties'],
                                           got['losses']),
                'both_valid': sum(got['both'].values()),
                'neither': sum(got['no_match'].values()),
                'per_game_both': got['both']}
    for m in ('lgref_v22', 'lgref_v21_ra', 'lgref_v2'):
        out['valid_%s_%s' % (proc, m)] = vd.validity_by_game(combined, m,
                                                             proc)
print(json.dumps(out, indent=1, default=str))
