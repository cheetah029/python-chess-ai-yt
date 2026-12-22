"""Assemble 12k's scoring directory (#634) from the 12j run (.agents/final12j/out) and 12k's own records.

- disp_<game>_<method>.json: links to the 12j directory for the 8 earlier versions, 12k's own record;
- egc_<game>.json: 12k-focus #551 records (12k's own);
- inv_<game>.json: the 12j directory's rows plus 12k's rows;
- exp1_<game>_<method>.json: links, and for 12k the 12j records relabelled -- valid only because 12k's groupings
  equal 12j's on every Experiment 1 game (asserted here).

usage (from the tree's root): python tools/final12k/assemble.py RUN12K_DIR"""
import json
import os
import sys

sys.path[:0] = ['.', 'src']
J = '/Users/ag/Code/python-chess-ai-yt/.agents/final12j/out'
GAMES = ['tictactoe', 'nim', 'corridor', 'breakthrough5', 'othello4', 'dropthree', 'montyhall', 'homestead',
         'breakthrough', 'kriegtictactoe', 'kriegmnk_5_5_4', 'connect_four', 'dobutsu_shogi', 'drop_shogi_mini',
         'light_cycles_3p', 'peg_solitaire', 'race_dice', 'tricks_mini']
V = ['random_matched', 'lgref', 'lgref_v2', 'lgref_v21_ra', 'lgref_v22', 'lgref_v23_c3f', 'lgref_v23_c3f12i',
     'lgref_v23_c3f12j']
EXP1 = ['tictactoe', 'nim', 'corridor', 'breakthrough5', 'othello4', 'breakthrough', 'homestead']
K, JJ = 'lgref_v23_c3f12k', 'lgref_v23_c3f12j'


def link(src, dst):
    if os.path.lexists(dst):
        os.remove(dst)
    os.symlink(os.path.realpath(src), dst)


def main(run):
    from lgref.bench import experiments as ex
    out = os.path.join(run, 'out')
    os.makedirs(out, exist_ok=True)
    for g in GAMES:
        for m in V:
            link(os.path.join(J, 'disp_%s_%s.json' % (g, m)), os.path.join(out, 'disp_%s_%s.json' % (g, m)))
        link(os.path.join(run, 'disp_%s_%s.json' % (g, K)), os.path.join(out, 'disp_%s_%s.json' % (g, K)))
        link(os.path.join(run, 'egc_%s.json' % g), os.path.join(out, 'egc_%s.json' % g))
        inv = json.load(open(os.path.join(J, 'inv_%s.json' % g)))
        inv['rows'] += json.load(open(os.path.join(run, 'inv12k_%s.json' % g)))['rows']
        json.dump(inv, open(os.path.join(out, 'inv_%s.json' % g), 'w'))
        if g in EXP1:
            nodes = ex._nodes(g)
            a = {frozenset(x) for x in ex.grouping_for(K, nodes, 0).groups}
            b = {frozenset(x) for x in ex.grouping_for(JJ, nodes, 0).groups}
            assert a == b, g
            for m in V:
                link(os.path.join(J, 'exp1_%s_%s.json' % (g, m)), os.path.join(out, 'exp1_%s_%s.json' % (g, m)))
            r = json.load(open(os.path.join(J, 'exp1_%s_%s.json' % (g, JJ))))
            for row in r['rows']:
                if row.get('method') == JJ:
                    row['method'] = K
            json.dump(r, open(os.path.join(out, 'exp1_%s_%s.json' % (g, K)), 'w'))
        print(g, 'assembled')


if __name__ == '__main__':
    main(sys.argv[1])
