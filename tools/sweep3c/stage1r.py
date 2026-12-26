"""Stage 1R (#645 extra screen): grouping hashes of the 18 dev originals AND their 17 rewrites at
seed 0 under a variant ('base' = 12k). No F1. A variant whose every hash equals 12k's groups
every input V2.3's verdict reads exactly as 12k does at seed 0.
    python tools/sweep3c/stage1r.py VARIANT OUT.json"""
import hashlib
import json
import sys
import time

sys.path[:0] = ['.', 'src']
from tools.sweep3c import variants  # noqa: E402
from tools.sweep3c.stage1 import DEV, METHOD  # noqa: E402

ALL = ('scramble,reorder,extract,inline,duplicate,permute,successor_relation,successor_block,'
       'next_helper,legal_helper,permute_does,case_split,unfold_cases,implied_legal,keyword_reads,'
       'share_condition,guarded_successor').split(',')


def main(name, out, games=DEV):
    note = 'base' if name == 'base' else variants.apply(variants.get(name))
    from ggp.infix import parse_infix
    from lgref.bench import catalog, experiments as ex, rewrites
    from lgref.identify.clauses import normalize
    rec = {'variant': name, 'applied': note, 'hashes': {}}
    t0 = time.time()
    for game in games:
        forms = parse_infix(open(catalog.game_path(game)).read())
        for rw in [None] + ALL:
            f = forms if rw is None else rewrites.rewrite(rw, forms, seed=0)[0]
            nodes = normalize(f)
            pos = {n.node_id: i for i, n in enumerate(nodes)}
            g = ex.grouping_for(METHOD, nodes, 0)
            groups = sorted(sorted(pos[s] for s in grp) for grp in g.groups)
            rec['hashes']['%s:%s' % (game, rw or 'original')] = \
                hashlib.sha256(json.dumps(groups).encode()).hexdigest()[:16]
        sys.stdout.write('%s %s %.0fs\n' % (name, game, time.time() - t0))
        sys.stdout.flush()
    json.dump(rec, open(out, 'w'))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], tuple(sys.argv[3:]) or DEV)
