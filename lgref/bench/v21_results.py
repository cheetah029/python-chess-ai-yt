"""LGREF V2.1 beside V2.0 (#453), from saved runs.

`docs/paper-a/lgref-v21-declaration.md` declares what decides V2.1:

  objective  (a) V2.1's candidates and ownership contexts equal V2.0's
             on every game (so Metrics 1-10 are V2.0's), and (b) the
             set's mean rule-level consistency (Experiment 4) is no
             lower than V2.0's;
  display    the blind per-pair rating (subjective): V2.1 better than
             V2.0 on more games than V2.0 is better than V2.1; and V2.1
             better than V1 on more games than V2.0 was.

The snapshot (`v21_rule_level_<split>.json`) holds both rule levels, the
C11 counts and a fingerprint of the candidates and contexts of every
game, made once by `snapshot`; the tests recompute it.

    python -m lgref.bench.v21_results snapshot --split dev --out RUN.json
    python -m lgref.bench.v21_results print       # every block
"""

import argparse
import collections
import hashlib
import json
import os
import sys

from lgref.bench import metrics

RUNS = os.path.join(os.path.dirname(__file__), '..', '..', 'docs',
                    'paper-a', 'runs')

#: V2.0's rating against V1 (results-v2.md): V2 better, per set. The
#: display claim against V1 must beat these.
V20_AGAINST_V1 = {'dev': (3, 7), 'test': (4, 15)}  # results-v2.md


def _read(name, runs=RUNS):
    with open(os.path.join(runs, name)) as handle:
        return json.load(handle)


def _fingerprint(grouping):
    text = json.dumps(
        [[sorted(c.core), sorted(c.shared), c.level, c.context]
         for c in grouping.candidates]
        + [[[sorted(c), sorted(s)] for c, s in ctx]
           for ctx in grouping.contexts], sort_keys=True)
    return hashlib.sha256(text.encode()).hexdigest()


def counts(grouping):
    """What a blind packet shows (`v2_review.canon`): statements, groups,
    one-statement groups, statements in no group, the largest group."""
    from lgref.bench import v2_review
    groups, free, shared = v2_review.canon(grouping)
    grouped = {i for g in groups for i in g}
    return {'statements': len(grouping.node_ids), 'groups': len(groups),
            'singletons': sum(1 for g in groups if len(g) == 1),
            'in_no_group': len(free) + sum(1 for s in shared
                                           if s not in grouped),
            'largest': max(len(g) for g in groups) if groups else 0}


def snapshot_game(game):
    """One game's V2.1 snapshot. V2.1 was frozen, and its runs were
    made, before #575 changed five games and #579 four more; the games
    are read as they were then (`catalog.as_of(*catalog.ALL_STAGES)`),
    so the snapshot stays reproducible."""
    from lgref.bench import catalog
    with catalog.as_of(*catalog.ALL_STAGES):
        return _snapshot_game(game)


def _snapshot_game(game):
    from lgref.bench import catalog, methods
    from lgref.identify.clauses import load
    nodes = load(catalog.game_path(game))
    old, new = methods.lgref_v2(nodes), methods.lgref_v21(nodes)
    a1 = methods.lgref_v21_a1(nodes)
    retry = methods.lgref_v21_ra(nodes)
    return {'r': sorted(sorted(g) for g in retry.groups),
            'r_counts': counts(retry),
            'r_ties': retry.info['completion_ties'],
            'r_bridges': retry.info['completion_bridges'],
            'r_candidates_equal': _fingerprint(old) == _fingerprint(retry),
            'a1': sorted(sorted(g) for g in a1.groups),
            'a1_counts': counts(a1), 'a1_ties': a1.info['completion_ties'],
            'a1_bridges': a1.info['completion_bridges'],
            'a1_candidates_equal': _fingerprint(old) == _fingerprint(a1),
            'v20': sorted(sorted(g) for g in old.groups),
            'v21': sorted(sorted(g) for g in new.groups),
            'v20_counts': counts(old), 'v21_counts': counts(new),
            'ties': new.info['completion_ties'],
            'bridges': new.info['completion_bridges'],
            'candidates_equal': _fingerprint(old) == _fingerprint(new),
            'fingerprint': _fingerprint(new)}


def snapshot(split):
    from lgref.bench import catalog
    from lgref.bench import experiments as ex
    return {'commit': ex.commit(), 'split': split,
            'games': {g: snapshot_game(g)
                      for g in catalog.frozen_split(split)}}


# ---- the blocks -------------------------------------------------------------

def defect_table(runs=RUNS):
    """Per game and set: V2.0 -> V2.1 counts, and C11's ties and
    bridges."""
    lines = ['| set | game | statements | groups | one-statement groups | '
             'in no group | largest group | C11 ties | of which bridges |',
             '|---' * 9 + '|']
    for split in ('dev', 'test'):
        name = 'v21_rule_level_{}.json'.format(split)
        if not os.path.exists(os.path.join(runs, name)):
            lines.append('| {} | pending | | | | | | | |'.format(split))
            continue
        from lgref.bench import catalog
        games = _read(name, runs)['games']
        total = collections.Counter()
        for game in catalog.frozen_split(split):
            g = games[game]
            a, b = g['v20_counts'], g['v21_counts']
            lines.append('| {} | {} | {} | {} -> {} | {} -> {} | {} -> {} | '
                         '{} -> {} | {} | {} |'.format(
                             split, game, a['statements'], a['groups'],
                             b['groups'], a['singletons'], b['singletons'],
                             a['in_no_group'], b['in_no_group'],
                             a['largest'], b['largest'], g['ties'],
                             g['bridges']))
            for key in ('statements', 'groups', 'singletons', 'in_no_group'):
                total['a_' + key] += a[key]
                total['b_' + key] += b[key]
            total['ties'] += g['ties']
            total['bridges'] += g['bridges']
        lines.append('| {} | **total** | {} | {} -> {} | {} -> {} | {} -> {} '
                     '| | {} | {} |'.format(
                         split, total['a_statements'], total['a_groups'],
                         total['b_groups'], total['a_singletons'],
                         total['b_singletons'], total['a_in_no_group'],
                         total['b_in_no_group'], total['ties'],
                         total['bridges']))
    return '\n'.join(lines)


def per_game(rows, method):
    """{game: mean f1} over a method's rows (rewrites and seeds pooled)."""
    out = collections.defaultdict(list)
    for row in rows:
        if row['method'] == method:
            out[row['game']].append(row['f1'])
    return {g: sum(v) / float(len(v)) for g, v in out.items()}


def _mean(d):
    return sum(d.values()) / float(len(d))


#: The designs, in the order they were declared: (label, run file stem,
#: method, null method, snapshot key prefix, consistency floor). The
#: first two were held to V2.0's consistency; the retry, declared after
#: both were refused, to V1's (lgref-v21-declaration.md, "V2.1 retry").
DESIGNS = (('first design', 'v21', 'lgref_v21', 'random_matched_v21', '',
            'v20'),
           ('amendment 1', 'v21a1', 'lgref_v21_a1', 'random_matched_v21_a1',
            'a1_', 'v20'),
           ('retry', 'v21r', 'lgref_v21_ra', 'random_matched_v21_ra', 'r_',
            'v1'))
RETRY = DESIGNS[2]


def v1_consistency(split, runs=RUNS):
    """V1's per-game consistency from its frozen Experiment 4 run."""
    return per_game(_read('exp4_{}.json'.format(split), runs)['rows'],
                    'lgref')


def consistency(split, runs=RUNS, design=DESIGNS[0]):
    """(V2.0 per game, V2.1 per game, V2.1 null per game)."""
    _label, stem, method, null, _key, _floor = design
    v2 = _read('v2_exp4_{}.json'.format(split), runs)['rows']
    v21 = _read('{}_exp4_{}.json'.format(stem, split), runs)['rows']
    return (per_game(v2, 'lgref_v2'), per_game(v21, method),
            per_game(v21, null))


def bcubed(split, runs=RUNS, design=RETRY):
    """(V1, V2.0, V2.1, V2.1 null) per game: Experiment 2's F1, seed 0
    for the methods, the mean over draws for the null."""
    v1 = _read('exp2_{}.json'.format(split), runs)['rows']
    v2 = _read('v2_exp2_{}.json'.format(split), runs)['rows']
    v21 = _read('{}_exp2_{}.json'.format(design[1], split), runs)['rows']

    def seed0(rows, method):
        return {r['game']: r['f1'] for r in rows
                if r['method'] == method and r['seed'] == 0
                and r.get('variant', 'default') == 'default'}

    def drawn(rows, method):
        return per_game([r for r in rows
                         if r.get('variant', 'default') == 'default'],
                        method)
    return (seed0(v1, 'lgref'), seed0(v2, 'lgref_v2'),
            seed0(v21, design[2]), drawn(v21, design[3]))


def _diff(a, b):
    diffs = metrics.paired(a, b)
    mean, low, high = metrics.bootstrap_interval(list(diffs.values()))
    return '{:+.3f} [{:+.3f}, {:+.3f}]'.format(mean, low, high)


def objective_verdict(split, runs=RUNS, design=DESIGNS[0]):
    """(holds, candidates equal on k of n games, floor, V2.1 mean): the
    floor is V2.0's mean for the first two designs, V1's for the
    retry."""
    games = _read('v21_rule_level_{}.json'.format(split), runs)['games']
    key = design[4] + 'candidates_equal'
    equal = sum(1 for g in games.values() if g[key])
    old, new, _null = consistency(split, runs, design)
    floor = _mean(old) if design[5] == 'v20' else _mean(
        v1_consistency(split, runs))
    b = _mean(new)
    return (equal == len(games) and b >= floor - 1e-12, equal, len(games),
            floor, b)


def objective_table(runs=RUNS):
    lines = ['| design | set | candidates and contexts equal to V2.0 | '
             'floor | consistency: V2.0 | V2.1 | V2.1 − V2.0 (95% interval '
             'over games) | V0 (V2.1 shapes) | claim |', '|---' * 9 + '|']
    for design in DESIGNS:
        for split in ('dev', 'test'):
            if not os.path.exists(os.path.join(
                    runs, '{}_exp4_{}.json'.format(design[1], split))):
                continue
            holds, equal, n, floor, b = objective_verdict(split, runs,
                                                          design)
            old, new, null = consistency(split, runs, design)
            lines.append('| {} | {} | {} of {} games | {} {:.4f} | {:.3f} | '
                         '{:.3f} | {} | {:.3f} | {} |'.format(
                             design[0], split, equal, n,
                             'V2.0' if design[5] == 'v20' else 'V1', floor,
                             _mean(old), b, _diff(new, old), _mean(null),
                             'holds' if holds else 'fails'))
    return '\n'.join(lines)


def consistency_games_table(runs=RUNS):
    labels = [d[0] for d in DESIGNS]
    lines = ['| set | game | V2.0 | ' + ' | '.join(
        'V2.1, ' + x for x in labels) + ' |',
        '|---' * (3 + len(labels)) + '|']
    for split in ('dev', 'test'):
        got = [consistency(split, runs, d) if os.path.exists(os.path.join(
            runs, '{}_exp4_{}.json'.format(d[1], split))) else None
            for d in DESIGNS]
        if not any(got):
            continue
        first = [c for c in got if c][0]
        for game in first[0]:
            lines.append('| {} | {} | {:.3f} | {} |'.format(
                split, game, first[0][game],
                ' | '.join('{:.3f}'.format(c[1][game]) if c else 'not run'
                           for c in got)))
    return '\n'.join(lines)


def a1_defect_table(runs=RUNS):
    """Amendment 1's display counts beside the first design's (totals
    per set)."""
    from lgref.bench import catalog
    lines = ['| set | design | groups | one-statement groups | in no group '
             '| C11 ties | of which bridges |', '|---' * 7 + '|']
    for split in ('dev', 'test'):
        name = 'v21_rule_level_{}.json'.format(split)
        if not os.path.exists(os.path.join(runs, name)):
            continue
        games = _read(name, runs)['games']
        rows = [('V2.0', 'v20_counts', None, None),
                ('V2.1, first design', 'v21_counts', 'ties', 'bridges'),
                ('V2.1, amendment 1', 'a1_counts', 'a1_ties',
                 'a1_bridges'),
                ('V2.1, retry', 'r_counts', 'r_ties', 'r_bridges')]
        for label, key, ties, bridges in rows:
            tot = collections.Counter()
            for game in catalog.frozen_split(split):
                for k in ('groups', 'singletons', 'in_no_group'):
                    tot[k] += games[game][key][k]
                if ties:
                    tot['ties'] += games[game][ties]
                    tot['bridges'] += games[game][bridges]
            lines.append('| {} | {} | {} | {} | {} | {} | {} |'.format(
                split, label, tot['groups'], tot['singletons'],
                tot['in_no_group'], tot['ties'] if ties else '',
                tot['bridges'] if ties else ''))
    return '\n'.join(lines)


def bcubed_table(runs=RUNS):
    lines = ['| set | V1 (V1.8) | V2 (V2.0) | V2.1 | V2.1 − V2.0 | '
             'V2.1 − V1 | V0 (V2.1 shapes) |', '|---' * 7 + '|']
    for split in ('dev', 'test'):
        if not os.path.exists(os.path.join(
                runs, 'v21r_exp2_{}.json'.format(split))):
            lines.append('| {} | pending | | | | | |'.format(split))
            continue
        v1, v2, v21, null = bcubed(split, runs)
        lines.append('| {} | {:.3f} | {:.3f} | {:.3f} | {} | {} | {:.3f} '
                     '|'.format(split, _mean(v1), _mean(v2), _mean(v21),
                                _diff(v21, v2), _diff(v21, v1),
                                _mean(null)))
    return '\n'.join(lines)


SHORT = {'lgref_v21_ra': 'V2.1', 'lgref_v2': 'V2.0', 'lgref': 'V1',
         'tie': 'tie', 'identical': '='}

#: The retry's ratings: (study, set, other method's label). The
#: development studies chose the design (a design signal); the test
#: studies are the independent check.
RETRY_STUDIES = (('r21a_v1', 'dev', 'V1'), ('r21a_v2', 'dev', 'V2.0'),
                 ('r21_v1', 'test', 'V1'), ('r21_v2', 'test', 'V2.0'))


def rating_verdict(study, split, counts_):
    """The retry's declared display criteria. Development: better than
    V1 on a majority of the games, and no worse than V2.0 (not more
    games worse than better). Test: more games better than worse,
    against each."""
    better, _tie, worse, same = counts_
    games = better + _tie + worse + same
    if split == 'dev' and study.endswith('_v1'):
        return better * 2 > games
    if split == 'dev':
        return better >= worse
    return better > worse


def rating_table(review_dir=None):
    from lgref.bench import catalog
    from lgref.bench import v2_review
    lines = ['| V2.1 retry against | set | games | V2.1 better | tie | '
             'other better | identical | criterion | per game |',
             '|---' * 9 + '|']
    for study, split, other in RETRY_STUDIES:
        games = catalog.frozen_split(split)
        try:
            cells, got = v2_review.tally(study, games, review_dir)
        except (OSError, KeyError):
            lines.append('| {} | {} | {} | pending | | | | | |'.format(
                other, split, len(games)))
            continue
        lines.append('| {} | {} | {} | {} | {} | {} | {} | {} | {} |'.format(
            other, split, len(games), got[0], got[1], got[2], got[3],
            'met' if rating_verdict(study, split, got) else 'not met',
            ', '.join('{} {}'.format(g, SHORT[cells[g]]) for g in games)))
    return '\n'.join(lines)


BLOCKS = {'defect': defect_table, 'objective': objective_table,
          'consistency_games': consistency_games_table,
          'a1_defect': a1_defect_table,
          'bcubed': bcubed_table, 'rating': rating_table}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = parser.add_subparsers(dest='what', required=True)
    p = sub.add_parser('snapshot')
    p.add_argument('--split', required=True)
    p.add_argument('--out', required=True)
    sub.add_parser('print')
    args = parser.parse_args(argv)
    if args.what == 'snapshot':
        record = snapshot(args.split)
        record['command'] = ' '.join(sys.argv)
        with open(args.out, 'w') as handle:
            json.dump(record, handle, indent=1, sort_keys=True)
        return
    for name, block in BLOCKS.items():
        print('<!-- {}:begin -->'.format(name))
        print(block())
        print('<!-- {}:end -->'.format(name))


if __name__ == '__main__':
    main()
