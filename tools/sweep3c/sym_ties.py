"""How often a SYMMETRIC tie remains after the qualitative keys (#645 batch 3), on the 18 dev
originals and their 17 rewrites at seed 0:
- attacher: ties at the top callee count that the total link weight does not break
  (att_weight_alone's counter);
- C11': fragments whose tie survives the secondary key (total weight, then group size), so that
  12k's hash decides (the line `if strict and ranked[0][0] == ranked[1][0]` is reached with 2+
  tied groups);
- C11' strict-alone: the hash ties too, so the fragment is left alone."""
import collections
import sys

sys.path[:0] = ['.', 'src']
from tools.sweep3c import variants  # noqa: E402
from tools.sweep3c.stage1 import DEV, METHOD  # noqa: E402
from tools.sweep3c.stage1r import ALL  # noqa: E402


def main():
    variants.apply(variants.get('att_weight_alone'))
    from lgref.identify import v2
    path = v2.__file__
    hits = collections.Counter()
    cells = collections.defaultdict(set)
    cur = ['']
    LINES = {1174: 'c11p_hash_decides', 1177: 'c11p_strict_alone'}

    def local(frame, event, arg):
        if event == 'line' and frame.f_lineno in LINES:
            hits[LINES[frame.f_lineno]] += 1
            cells[LINES[frame.f_lineno]].add(cur[0])
        return local

    def glob_(frame, event, arg):
        return local if frame.f_code.co_filename == path and frame.f_code.co_name == 'attach' else None
    from ggp.infix import parse_infix
    from lgref.bench import catalog, experiments as ex, rewrites
    from lgref.identify.clauses import normalize
    sys.settrace(glob_)
    try:
        for game in DEV:
            forms = parse_infix(open(catalog.game_path(game)).read())
            for rw in [None] + ALL:
                f = forms if rw is None else rewrites.rewrite(rw, forms, seed=0)[0]
                cur[0] = '%s:%s' % (game, rw or 'original')
                before = variants._TIES['attacher_symmetric']
                ex.grouping_for(METHOD, normalize(f), 0)
                if variants._TIES['attacher_symmetric'] > before:
                    cells['attacher_symmetric'].add(cur[0])
    finally:
        sys.settrace(None)
    hits['attacher_symmetric'] = variants._TIES['attacher_symmetric']
    print(dict(hits))
    for k, v in sorted(cells.items()):
        print(k, len(v), ' '.join(sorted(v)[:15]))


if __name__ == '__main__':
    main()
