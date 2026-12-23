"""#644: time one invariance cell (the original and one rewrite, seed 0) for one method on a stand-in description.
usage (from the tree root): python tools/plan/time_inv_644.py DESCRIPTION.gdl METHOD REWRITE
Run on docs/gdl/integrated.gdl (Royal Chess, 776 statements) for random_matched, lgref, lgref_v2 and lgref_v21_ra
with the duplicate rewrite: docs/paper-a/runs/inv644_timing_royal776.jsonl."""
import json, resource, sys, time
sys.path[:0] = ['.', 'src']
from ggp.infix import parse_infix
from lgref.bench import rewrites, methods as M
from lgref.bench.experiments import grouping_for
from lgref.identify.clauses import normalize
path, method, rw = sys.argv[1], sys.argv[2], sys.argv[3]
forms = parse_infix(open(path).read())
nodes = normalize(forms)
t0 = time.time(); grouping_for(method, nodes, 0); t1 = time.time()
new_forms, _p = rewrites.rewrite(rw, forms, seed=0)
new_nodes = normalize(new_forms)
t2 = time.time(); grouping_for(method, new_nodes, 0); t3 = time.time()
rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**30   # macOS: bytes
print(json.dumps({'method': method, 'rewrite': rw, 'statements': len(nodes), 'original_s': round(t1 - t0, 1),
                  'rewrite_s': round(t3 - t2, 1), 'seeded': method in M.SEEDED, 'peak_gb': round(rss, 2)}))
