"""Accepted comparison (coordinator 2026-12-17): ignore zero 'sees' entries and scatter.entropy differences < 1e-12;
any nonzero 'sees' or any other differing field is reported."""
import json, sys
TIMING = {'seconds', 'elapsed', 'time', 'wall', 'reference_seconds'}
def norm(x, path=()):
    if isinstance(x, dict):
        return {k: norm(v, path + (k,)) for k, v in x.items()
                if k not in TIMING and not k.endswith('_seconds') and not (k == 'sees' and v == 0)}
    if isinstance(x, list): return [norm(v, path) for v in x]
    return x
def nonzero_sees(x):
    if isinstance(x, dict):
        return any((k == 'sees' and v not in (0,)) or nonzero_sees(v) for k, v in x.items())
    if isinstance(x, list): return any(nonzero_sees(v) for v in x)
    return False
a, b = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
assert [r['job'] for r in a['rows']] == [r['job'] for r in b['rows']]
bad = 0; ent = 0
for ra, rb in zip(a['rows'], b['rows']):
    x, y = norm(ra['row']), norm(rb['row'])
    if nonzero_sees(rb['row']):
        bad += 1; print('NONZERO sees', ra['job']); continue
    if x is not None and y is not None and 'scatter' in x and 'scatter' in y:
        ea, eb = x['scatter'].get('entropy'), y['scatter'].get('entropy')
        if isinstance(ea, float) and isinstance(eb, float) and ea != eb and abs(ea - eb) < 1e-12:
            ent += 1; x['scatter']['entropy'] = eb
    if x != y:
        bad += 1
        if bad == 1:
            keys = [k for k in sorted(set(x or {}) | set(y or {})) if (x or {}).get(k) != (y or {}).get(k)]
            print('FIRST DIFFERENT ROW', ra['job'], keys)
print(a['game'], 'rows', len(a['rows']), 'differing', bad, '| entropy last-digit cases', ent,
      '| n_states', a['n_states'], b['n_states'], '| reference side s: 94e5500 %.1f, main %.1f' % (a['reference_seconds'], b['reference_seconds']))
sys.exit(1 if bad else 0)
