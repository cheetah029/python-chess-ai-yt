"""#613: how often is a version's closest valid removal for a rule one that touches none of the rule's statements
(coverage 0)? From the final run's records only. usage: coverage0.py OUT game"""
import sys, json, collections
sys.path[:0] = ['.', 'src', 'tools/final']
from lgref.bench import v22_display as vd, annotation
import score_final as sf
out, game = sys.argv[1], sys.argv[2]
rules = collections.defaultdict(set)
for i, names in annotation.reference(game).membership().items():
    for n in names: rules[n].add(i)
rec = sf.display_record(out, game)
egc = json.load(open('%s/egc_%s.json' % (out, game)))
def stat(r, m):
    c = vd.closest_by_rule(r, m, 'ownership'); zero = 0; ex = []
    for key, (row, ab, cid) in c.items():
        if not (set(row['touched'] or ()) & rules[key[1]]): zero += 1
        ex.append(ab['exactness'])
    return '%d/%d rules closest-by-a-removal-touching-none-of-the-rule' % (zero, len(c))
for label, r, m in [('plain V2.3', rec, sf.A), ('plain V0', rec, 'random_matched'), ('plain V2.1', rec, 'lgref_v21_ra'),
                    ('K1 V2.3|V0', egc, sf.A + '|random_matched'), ('K1 V0|V2.3', egc, 'random_matched|' + sf.A),
                    ('K1 V2.3|V2.1', egc, sf.A + '|lgref_v21_ra'), ('K1 V2.1|V2.3', egc, 'lgref_v21_ra|' + sf.A)]:
    print(game, label, stat(r, m))
