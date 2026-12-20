"""Markdown tables of the final run from final_scores.json (written by score_final.py).
usage: python tools/final/tables_final.py RESULT_DIR   -> RESULT_DIR/final_tables.md"""

import json
import os
import sys

NAMES = ('V0', 'V1', 'V2.0', 'V2.1', 'V2.2', 'C3F')


def wtl(x):
    return '%d/%d/%d' % tuple(x)


def tables(s):
    out = []
    games = list(s)
    out.append('## Verdict per game (V2.3 against each version)\n')
    out.append('| game | ' + ' | '.join(NAMES) + ' |')
    out.append('|---|' + '---|' * len(NAMES))
    for g in games:
        cells = []
        for n in NAMES:
            v = s[g]['verdict'][n]
            short = {'strictly better': 'better', 'equal': 'equal', 'loses': 'LOSES'}[v['verdict']]
            if v['losses']:
                short += ' (' + ', '.join('%s %d' % (k, c) for k, c in sorted(v['losses'].items())) + ')'
            cells.append(short)
        out.append('| %s | %s |' % (g, ' | '.join(cells)))
    out.append('\n## Variation: the same verdict with the pair part as a net count (more right and fewer wrong wins; fewer right and more wrong loses)\n')
    out.append('| game | ' + ' | '.join(NAMES) + ' |')
    out.append('|---|' + '---|' * len(NAMES))
    for g in games:
        cells = []
        for n in NAMES:
            v = s[g]['verdict'][n]
            short = {'strictly better': 'better', 'equal': 'equal', 'loses': 'LOSES'}[v['net_pairs_verdict']]
            if v['net_pairs_losses']:
                short += ' (' + ', '.join('%s %d' % (k, c) for k, c in sorted(v['net_pairs_losses'].items())) + ')'
            cells.append(short)
        out.append('| %s | %s |' % (g, ' | '.join(cells)))
    out.append('\n## Removal check: wins/ties/losses of V2.3, plain | coverage-corrected; rules compared\n')
    out.append('| game | rules | ' + ' | '.join(NAMES) + ' |')
    out.append('|---|---|' + '---|' * len(NAMES))
    for g in games:
        r = s[g]['removal']
        out.append('| %s | %d | %s |' % (g, s[g]['n_rules'], ' | '.join(
            '%s \\| %s' % (wtl(r[n]['plain']), wtl(r[n]['coverage'])) for n in NAMES)))
    out.append('\n## Validity: valid displayed-group removals / displayed groups (ownership)\n')
    out.append('| game | V2.3 | ' + ' | '.join(NAMES) + ' |')
    out.append('|---|---|' + '---|' * len(NAMES))
    for g in games:
        v = s[g]['validity']
        out.append('| %s | %s |' % (g, ' | '.join('%d/%d' % tuple(v[n]) if v[n] else '-' for n in ('V2.3',) + NAMES)))
    out.append('\n## #551 equal group count: K1 pairwise (main) and K2 smallest; plain | coverage\n')
    out.append('| game | K2 k | ' + ' | '.join(NAMES) + ' |')
    out.append('|---|---|' + '---|' * len(NAMES))
    for g in games:
        e = s[g]['egc']
        out.append('| %s | %d | %s |' % (g, e['k']['smallest'], ' | '.join(
            'K1 %s \\| %s; K2 %s \\| %s' % (wtl(e['scores'][n]['pairwise'][0]), wtl(e['scores'][n]['pairwise'][1]),
                                            wtl(e['scores'][n]['smallest'][0]), wtl(e['scores'][n]['smallest'][1]))
            for n in NAMES)))
    out.append('\n## Invariance (17 rewrites, 5 seeds): clearly better / within noise / clearly worse cells\n')
    out.append('| game | vs V2.2 | vs C3F | worse cells (V2.3 mean vs theirs) |')
    out.append('|---|---|---|---|')
    for g in games:
        i = s[g]['invariance']
        worse = '; '.join('%s: %s' % (n, ', '.join('%s %.4f vs %.4f' % (rw, a, b) for rw, (a, b) in sorted(i[n]['worse_cells'].items())))
                          for n in ('V2.2', 'C3F') if i[n]['worse_cells'])
        out.append('| %s | %d/%d/%d | %d/%d/%d | %s |' % (g, i['V2.2']['better'], i['V2.2']['noise'], i['V2.2']['worse'],
                                                       i['C3F']['better'], i['C3F']['noise'], i['C3F']['worse'], worse or '-'))
    out.append('\n## Pair check against the reference sheets: V2.3 right/wrong pairs; against each version new wrong / lost right\n')
    out.append('| game | V2.3 right/wrong | ' + ' | '.join(NAMES) + ' |')
    out.append('|---|---|' + '---|' * len(NAMES))
    for g in games:
        p = s[g]['pairs']
        out.append('| %s | %d/%d | %s |' % (g, p['V2.2']['right'], p['V2.2']['wrong'], ' | '.join(
            '%d/%d (theirs %d/%d)' % (p[n]['new_wrong'], p[n]['lost_right'], p[n]['their_right'], p[n]['their_wrong'])
            for n in NAMES)))
    out.append('\n## One-statement groups\n')
    out.append('| game | V2.3 | ' + ' | '.join(NAMES) + ' |')
    out.append('|---|---|' + '---|' * len(NAMES))
    for g in games:
        out.append('| %s | %s |' % (g, ' | '.join(str(s[g]['singletons'][n]) for n in ('V2.3',) + NAMES)))
    out.append('\n## Experiment 1 primary: wins/ties/losses of V2.3 by exactness, pool | pool + displayed groups\n')
    exp_names = ('V0', 'V1', 'V2.1', 'V2.2', 'C3F')
    out.append('| game | ' + ' | '.join(exp_names) + ' |')
    out.append('|---|' + '---|' * len(exp_names))
    for g in games:
        if 'exp1' not in s[g]:
            continue
        e = s[g]['exp1']
        out.append('| %s | %s |' % (g, ' | '.join('%s \\| %s' % (wtl(e[n]['pool']), wtl(e[n]['pool+groups'])) for n in exp_names)))
    return '\n'.join(out) + '\n'


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    with open(os.path.join(argv[0], 'final_scores.json')) as handle:
        s = json.load(handle)
    with open(os.path.join(argv[0], 'final_tables.md'), 'w') as handle:
        handle.write(tables(s))
    return 0


if __name__ == '__main__':
    sys.exit(main())
