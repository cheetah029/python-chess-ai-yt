"""Displayed-group removals for the frozen builds V1, V2.0 and V2.1: a
POST-FREEZE ANALYSIS (item 8; the user's decision, 2026-12-05/06). It
changes no frozen result.

Every group a method DISPLAYS as one of the game's rules is removed
(`lgref.bench.v22_display`, the memory-light runner) and scored against
the closest rule of the blind full-coverage references. The comparison
is D(b) (amendment 3 of `lgref-v22-declaration.md`, decided by the user
after the V2.2 development results were seen): two methods are compared
only on the covered rules where BOTH have a valid closest removal, on
Metric 1 (rule changes) at that removal; each method's validity rate
(valid removals / displayed groups) and the number of both-valid rules
per game are reported beside it.

    python -m lgref.bench.displayed_removals \\
        > docs/paper-a/results-displayed-removals.md

The runs are `docs/paper-a/runs/disp_<method>_<split>.json`, one method
per file (they share the state sets and references, so their rows merge
into one record).
"""

import gzip
import json
import os
import sys

from lgref.bench import removal_touching
from lgref.bench import v22_display as vd

RUNS = os.path.join(os.path.dirname(__file__), '..', '..', 'docs',
                    'paper-a', 'runs')

METHODS = (('lgref', 'V1 (V1.8)'), ('lgref_v2', 'V2.0'),
           ('lgref_v21_ra', 'V2.1'))
PAIRS = (('lgref_v21_ra', 'lgref'), ('lgref_v21_ra', 'lgref_v2'),
         ('lgref_v2', 'lgref'))
SPLITS = ('dev', 'test')
PROCEDURES = (('ownership', 'ownership'), ('delete_group', 'deletion'))
PENDING = 'pending'

#: Games held out of the tables, or shown as provisional, with the issue
#: that holds them. Issue #513 (GDL-III knowledge read against the wrong
#: play history) held muddychildren and made cherylsbirthday and
#: russiancards provisional; it was fixed by #516 and the three games
#: were rerun for every version (#518), so nothing is held now.
HELD = {}
PROVISIONAL = {}


def _read(path):
    """A run file, plain or gzipped (`.json.gz`), or None if absent."""
    for name in (path, path + '.gz'):
        if os.path.exists(name):
            opener = gzip.open if name.endswith('.gz') else open
            with opener(name, 'rt') as handle:
                return json.load(handle)
    return None


def load(split, runs=RUNS):
    """One record for the split with every method's rows, and the methods
    present. The runs are `disp_<split>.json` (all methods, merged from
    one run per game) and/or `disp_<method>_<split>.json`; a (game,
    method) pair found in two files is taken once, from the first."""
    record = {'rows': [], 'setup': {}, 'games': [], 'commits': {}}
    seen = set()
    names = ['disp_{}.json'.format(split)] + [
        'disp_{}_{}.json'.format(m, split) for m, _l in METHODS]
    for name in names:
        got = _read(os.path.join(runs, name))
        if got is None:
            continue
        here = set()
        for row in got['rows']:
            key = (row['game'], row['method'])
            if key in seen:
                continue
            here.add(key)
            record['rows'].append(row)
        seen |= here
        record['commits'][name] = got.get('commit')
        for game in got['games']:
            if game not in record['setup']:
                record['setup'][game] = got['setup'][game]
                record['games'].append(game)
    present = [m for m, _l in METHODS
               if any(r['method'] == m for r in record['rows'])]
    return record, present


def _label(method):
    return dict(METHODS)[method]


def validity_table(runs=RUNS):
    lines = ['| set | game | ' + ' | '.join(
        '{} valid / groups, {}'.format(_label(m), p_label)
        for m, _l in METHODS for _p, p_label in PROCEDURES) + ' |']
    lines.append('|---' * (2 + len(METHODS) * len(PROCEDURES)) + '|')
    for split in SPLITS:
        record, present = load(split, runs)
        per = {}
        for method, _l in METHODS:
            for procedure, _pl in PROCEDURES:
                per[(method, procedure)] = (
                    vd.validity_by_game(record, method, procedure)
                    if method in present else None)
        for game in record['games'] + [None]:
            cells = []
            for method, _l in METHODS:
                for procedure, _pl in PROCEDURES:
                    got = per[(method, procedure)]
                    if got is None:
                        cells.append(PENDING)
                        continue
                    by_game, total = got
                    v, n = total if game is None else by_game.get(game,
                                                                  (0, 0))
                    cells.append('{} / {}'.format(v, n))
            name = game or '**total**'
            if game in PROVISIONAL:
                name += ' (provisional, {})'.format(PROVISIONAL[game])
            lines.append('| {} | {} | '.format(split, name)
                         + ' | '.join(cells) + ' |')
    return '\n'.join(lines)


def control(split, runs=RUNS):
    """The V0 control's displayed-group removals for the split (one draw,
    `random_matched` at seed 0, the same for every version: amendment 5),
    or None if not yet run."""
    for name in ('v22ctl_display_{}.json', 'disp_ctl_{}.json'):
        got = _read(os.path.join(runs, name.format(split)))
        if got is not None:
            return got
    return None


def _cell(got):
    return '{} / {} / {}'.format(got['wins'], got['ties'], got['losses'])


def db_table(runs=RUNS):
    lines = ['| set | procedure | comparison | both-valid rules (of '
             'covered) | D(b): wins / ties / losses | D(b) with "neither '
             'matches": wins / ties / losses (neither) | games with no '
             'both-valid rule |', '|---|---|---|---|---|---|---|']
    for split in SPLITS:
        record, present = load(split, runs)
        ctl = control(split, runs)
        covered = len(vd.rules_of(record))
        for procedure, p_label in PROCEDURES:
            for a, b in PAIRS:
                name = '{} vs {}'.format(_label(a), _label(b))
                if a not in present or b not in present:
                    lines.append('| {} | {} | {} |{}'.format(
                        split, p_label, name, ' {} |'.format(PENDING) * 4))
                    continue
                plain = vd.d_b(record, a, b, procedure)
                both = sum(plain['both'].values())
                none = sorted(g for g, n in plain['both'].items() if n == 0)
                if ctl is None:
                    nm = PENDING
                else:
                    got = vd.d_b(record, a, b, procedure, control=ctl)
                    nm = '{} ({})'.format(_cell(got),
                                          sum(got['no_match'].values()))
                lines.append('| {} | {} | {} | {} of {} | {} | {} | {} |'
                             .format(split, p_label, name, both, covered,
                                     _cell(plain), nm,
                                     ', '.join(none) or 'none'))
    return '\n'.join(lines)


def sensitivity_table(runs=RUNS):
    """Amendment 5's reported sensitivity: D(b) with "neither matches"
    under control draws 0-4 on the 7 frozen development games."""
    from lgref.bench import catalog
    got = _read(os.path.join(runs, 'disp_ctl_draws_dev.json'))
    record, present = load('dev', runs)
    ctl0 = control('dev', runs)
    if got is None or ctl0 is None:
        return PENDING
    draws = got['draws']
    controls = [ctl0] + [draws[str(d)] for d in range(1, 5)]
    games = list(catalog.FROZEN_DEV)
    lines = ['| procedure | comparison | ' + ' | '.join(
        'draw {}'.format(d) for d in range(5)) + ' |',
        '|---' * 7 + '|']
    for procedure, p_label in PROCEDURES:
        for a, b in PAIRS:
            if a not in present or b not in present:
                continue
            cells = []
            for ctl in controls:
                got = vd.d_b(record, a, b, procedure, control=ctl,
                             games=games)
                cells.append('{} ({})'.format(
                    _cell(got), sum(got['no_match'].values())))
            lines.append('| {} | {} vs {} | '.format(
                p_label, _label(a), _label(b)) + ' | '.join(cells) + ' |')
    return '\n'.join(lines)


TITLE = ('# Paper A: displayed-group removals of V1, V2.0 and V2.1 '
         '(POST-FREEZE ANALYSIS)')

HEADER = TITLE + """

Generated by `python -m lgref.bench.displayed_removals` from
`docs/paper-a/runs/disp_<method>_<split>.json`; do not edit by hand
(`lgref/tests/test_displayed_removals.py`). The three builds were frozen
before this measure existed, so this is a post-freeze analysis that
changes no frozen result.

**This is the primary measure of rule-grouping effectiveness** (the
user's framing): each group a method DISPLAYS is removed with the
existing machinery (ownership split against the displayed rule level,
and whole-group deletion) and scored against the closest rule of the
blind full-coverage references (`reference-coverage.md`). The
comparison is **D(b)**: two methods are compared only on the covered
rules where both have a valid closest removal, by Metric 1 (rule
changes) at that removal; a rule is won by the closer removal. D(b) was
chosen by the user after the V2.2 development results were seen
(amendment 3, `lgref-v22-declaration.md`), and is applied to every
version. Each method's validity rate and the count of both-valid rules
are reported beside it, so a thin comparison is visible.

**The runs.** V1's 7 frozen development games and its chomp test game
ran first at 8f4b11d (`disp_lgref_*.json.gz`); every other game ran one
process per game at 48ee0f0 with a shared reference cache
(`disp_dev.json.gz`, `disp_test.json.gz`); homestead ran at 5b4312f,
reusing V2.2's homestead reference cache. The measuring code
(`lgref/bench/v22_display.py`) is the same throughout, and the rows were
checked to be identical across those commits (on nim and corridor, and
cached against fresh). V2.1's development validity reproduces V2.2's
own run of it (15 / 55 and 16 / 55 on the 7 frozen games). The V0
control is `random_matched` at seed 0 (`v22ctl_display_dev.json`,
`disp_ctl_test.json.gz`); draws 1-4 are in `disp_ctl_draws_dev.json.gz`.
"pending" marks a method whose run is missing.

**Issue #513 (a pre-existing measurement bug, found 2026-12-07, fixed
by #516).** For the three GDL-III games (knowledge), the benchmark did
not set or reset the play history that knowledge is evaluated against,
so knowledge could be read against the wrong history, for every
version alike. After the fix, Cheryl's birthday, Russian cards and
Muddy children were rerun for every version and the V0 control at
10028fe with a fresh reference cache (#518); their rows replace the
earlier ones, and Muddy children, held until then, is included.
"""


def build(runs=RUNS):
    return '\n'.join([
        HEADER,
        '## Validity of the displayed-group removals\n',
        'Valid removals / displayed groups (setup group excluded), per '
        'game and in total.\n',
        validity_table(runs) + '\n',
        '## D(b): pairwise comparisons\n',
        'Wins / ties / losses of the first method against the second, '
        'over the covered rules where both have a valid closest removal. '
        'With "neither matches" (amendment 5), a rule where neither '
        'method beats the V0 control\'s closest valid removal (one draw, '
        'seed 0) is a tie; their number is in brackets.\n',
        db_table(runs) + '\n',
        '## Sensitivity to the control draw (7 frozen development games)'
        '\n',
        'Reported only, as for V2.2: D(b) with "neither matches" under '
        'control draws 0-4 (permutation seeds 0-4 of V1\'s seed-0 '
        'grouping); homestead is not included.\n',
        sensitivity_table(runs) + '\n']) + removal_touching.DB_NOTE


def main():
    sys.stdout.write(build())


if __name__ == '__main__':
    main()
