"""Step 3a's baseline (#526): how consistent V1, V2.0, V2.1 and V2.2 are
under the six Experiment 4 rewrites and the five representation rewrites,
on the 8 development games, and Royal Chess inspection numbers. A
development measurement for V2.3; it changes no frozen result.

    python -m lgref.bench.invariance_baseline \\
        > docs/paper-a/results-invariance-baseline.md
"""

import collections
import gzip
import json
import os
import statistics
import sys

from lgref.bench import rewrites

RUNS = os.path.join(os.path.dirname(__file__), '..', '..', 'docs',
                    'paper-a', 'runs')
METHODS = (('lgref', 'V1'), ('lgref_v2', 'V2.0'), ('lgref_v21_ra', 'V2.1'),
           ('lgref_v22', 'V2.2'))
SHORT = {'scramble': 'scr', 'reorder': 'ord', 'extract': 'ext',
         'inline': 'inl', 'duplicate': 'dup', 'permute': 'perm',
         'successor_relation': 'A', 'successor_block': 'B',
         'next_helper': 'next-h', 'legal_helper': 'legal-h',
         'permute_does': 'perm-does'}


def load(runs=RUNS):
    with gzip.open(os.path.join(runs, 'inv3a_baseline_dev.json.gz'),
                   'rt') as handle:
        return json.load(handle)


def means(record, games):
    """{(method, rewrite): mean over games of the mean over seeds}."""
    per = collections.defaultdict(list)
    for row in record['rows']:
        if row['game'] in games:
            per[(row['method'], row['rewrite'], row['game'])].append(
                row['f1'])
    out = {}
    for method, _l in METHODS:
        for name in rewrites.REWRITES + rewrites.REPRESENTATION_REWRITES:
            got = [statistics.mean(per[(method, name, g)]) for g in games
                   if per[(method, name, g)]]
            out[(method, name)] = statistics.mean(got)
    return out


def table(record, games):
    names = rewrites.REWRITES + rewrites.REPRESENTATION_REWRITES
    lines = ['| version | ' + ' | '.join(SHORT[n] for n in names)
             + ' | old six | new five |',
             '|---' * (len(names) + 3) + '|']
    got = means(record, games)
    for method, label in METHODS:
        cells = [got[(method, n)] for n in names]
        old = statistics.mean(cells[:len(rewrites.REWRITES)])
        new = statistics.mean(cells[len(rewrites.REWRITES):])
        lines.append('| {} | '.format(label)
                     + ' | '.join('{:.3f}'.format(c) for c in cells)
                     + ' | {:.4f} | {:.4f} |'.format(old, new))
    return '\n'.join(lines)


def royal_table(runs=RUNS):
    with open(os.path.join(runs, 'inv3a_royal_inspection.json')) as h:
        data = json.load(h)
    lines = ['| version | form | groups | largest | one-statement | '
             'one-category | approximate alignment | consistency |',
             '|---|---|---|---|---|---|---|---|']
    forms = (('original', 'original'), ('successor_relation', 'A'),
             ('successor_block', 'B'))
    for method, label in METHODS:
        for key, name in forms:
            row = data[key][method]
            lines.append('| {} | {} | {} | {} | {} | {} | {:.3f} | {} |'
                         .format(label, name, row['groups'], row['largest'],
                                 row['one_statement'], row['one_category'],
                                 row['alignment_approx'],
                                 '{:.3f}'.format(row['consistency'])
                                 if 'consistency' in row else ''))
    return '\n'.join(lines)


HEADER = """# Representation invariance: the baseline (step 3a, #526)

A development measurement for V2.3 (finish plan 2026-12-08, step 3a). It
changes no frozen result: Experiment 4's six rewrites are unchanged, and
their columns below reproduce the recorded consistency of every version
on the 7 frozen games (V1 0.9564, V2.0 0.9791, V2.1 0.9597, V2.2
0.9672).

**The rewrites.** Old six: scramble (scr), reorder (ord), extract (ext),
inline (inl), duplicate (dup), permute (perm). New five
(`rewrites.REPRESENTATION_REWRITES`), each verified exact:
- **A**, the successor-relation form: every transition as
  `after(F, ROLE, MOVE)`, with `next` bridged;
- **B**, a duplicated successor block: the rules as written plus an
  unused candidate-turn copy;
- **next-h** / **legal-h**: each `next` / `legal` rule's body moved into
  a helper;
- **perm-does**: the arguments of move-reading helpers reversed.

**The measure.** Consistency (Experiment 4): the BCubed F1 between the
grouping of the rewritten description, read back through the rewrite's
provenance, and the grouping of the original; the mean over 5 seeds
(seeded methods) and then over games. Run at a6e9de0, one game at a
time (`runs/inv3a_baseline_dev.json.gz`).
"""


def build(runs=RUNS):
    record = load(runs)
    frozen = ['tictactoe', 'nim', 'corridor', 'breakthrough5', 'othello4',
              'dropthree', 'montyhall']
    return '\n'.join([
        HEADER,
        '## The 8 development games\n',
        table(record, frozen + ['homestead']) + '\n',
        '## The 7 frozen development games\n',
        table(record, frozen) + '\n',
        '## Homestead\n',
        table(record, ['homestead']) + '\n',
        '## Royal Chess (inspection only, never tuning)\n',
        'Groups of each version on the original description and on forms '
        'A and B. The approximate alignment gives each rewritten '
        'statement the inspection page\'s category of the statement it '
        'came from (plumbing excluded); consistency is against the same '
        'version\'s grouping of the original '
        '(`runs/inv3a_royal_inspection.json`).\n',
        royal_table(runs) + '\n'])


def main():
    sys.stdout.write(build())


if __name__ == '__main__':
    main()
