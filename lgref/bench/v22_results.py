"""LGREF V2.2 beside V2.1 (#499), from saved runs.

`docs/paper-a/lgref-v22-declaration.md` declares the development
criteria that can refuse V2.2:

  P1  purity on homestead at most PURITY_BAR (seed 0)
  P2  mean purity on the 7 frozen dev games no higher than V2.1's
  R1' mean rule-level consistency on the 7 frozen dev games at least
      V1's (Experiment 4)
  M   candidates and ownership contexts equal V2.0's on all 8 dev games
  C   I1, I3, I4 on all 8 dev games; one-statement groups no more than
      V2.1's (on the 7 frozen games, and on the large ones)
  B   BCubed F1 (Metric 12) no lower than V2.1's: the 7-game mean, and
      on the large games

PURITY (subjective: it reads the provisional sheets): for every
displayed group of 2+ statements, the number of distinct reference
rules among its statements; the mean weighted by group size.

The snapshot (`v22_rule_level_<split>.json`) holds, per game, V2.2's
and V2.1's rule levels, counts, purity, BCubed, the invariants and the
candidate check, made once by `snapshot`; consistency is the
experiments runner's `v22_exp4_<split>.json`.

    python -m lgref.bench.v22_results snapshot --split dev --out RUN.json
    python -m lgref.bench.v22_results print
"""

import argparse
import json
import sys

from lgref.bench.v21_results import (RUNS, _fingerprint, _mean, _read,
                                     counts, per_game, v1_consistency)

#: P1, declared before the official run (lgref-v22-declaration.md).
PURITY_BAR = 5.0


def purity(grouping, sheet):
    """Size-weighted distinct reference rules per displayed group of 2+
    (None when there is no such group)."""
    index = {n: i for i, n in enumerate(grouping.node_ids)}
    member = sheet.membership()
    weighted = total = 0
    for group in grouping.groups:
        if len(group) < 2:
            continue
        rules = set()
        for n in group:
            rules |= set(member.get(index[n], ()))
        weighted += len(group) * len(rules)
        total += len(group)
    return weighted / float(total) if total else None


def invariants(result, nodes):
    """(I1, I3, I4) of a V2.2 `v2.Result`, recomputed from its parts."""
    from lgref.identify import v2
    keys = result.keyed
    level = v2.key_level(result.communities, result.setup, keys)
    groups = [set(g) for g in result.rule_level]
    ids = [n.node_id for n in nodes]
    i1 = all(any(n in g for g in groups) for n in ids)
    big = [set(u) for u in level if len(u) > 1]
    i3 = (all(sum(1 for b in big if b <= g) <= 1 for g in groups)
          and all(sum(1 for g in groups if b <= g) == 1 for b in big))
    # I4: a group with no part of 2+ in it (fragments only) is made of
    # orphans only: statements with weight 0 to every group of 2+.
    g7 = v2._cluster.weighted_graph(v2.ClauseGraph(nodes), v2.WEIGHTS)
    setup = set(result.setup)
    i4 = True
    for g in groups:
        if g == setup or any(b <= g for b in big) or len(g) < 2:
            continue
        for n in g:
            if any(v2.affinity_weight(frozenset([n]), frozenset(b), None,
                                      g7) > (0.0,) for b in big):
                i4 = False
    return i1, i3, i4


def snapshot_game(game):
    from lgref.bench import annotation, catalog, methods, metrics
    from lgref.identify import v2
    from lgref.identify.clauses import load
    nodes = load(catalog.game_path(game))
    ids = [n.node_id for n in nodes]
    together = v2.co_assignment(nodes, seed=0)
    old = methods.lgref_v2(nodes, together=together)
    v21 = methods.lgref_v21_ra(nodes, together=together)
    new = methods.lgref_v22(nodes, together=together)
    result = v2.identify(nodes, seed=0, together=together, keyed=True)
    sheet = annotation.reference(game)
    i1, i3, i4 = invariants(result, nodes)
    return {'v22': sorted(sorted(g) for g in new.groups),
            'v22_counts': counts(new), 'v21_counts': counts(v21),
            'v22_purity': purity(new, sheet), 'v21_purity': purity(v21, sheet),
            'v22_bcubed': metrics.score_grouping(new, sheet, ids)['f1'],
            'v21_bcubed': metrics.score_grouping(v21, sheet, ids)['f1'],
            'keyed': new.info['keyed'],
            'attach_shared': new.info['attach_shared'],
            'orphans': new.info['orphans'],
            'i1': i1, 'i3': i3, 'i4': i4,
            'candidates_equal': _fingerprint(old) == _fingerprint(new),
            'fingerprint': _fingerprint(new)}


def snapshot(split):
    from lgref.bench import catalog
    from lgref.bench import experiments as ex
    games = catalog.in_split(split)
    return {'commit': ex.commit(), 'split': split,
            'frozen': catalog.frozen_split(split),
            'games': {g: snapshot_game(g) for g in games}}


# ---- the verdicts -----------------------------------------------------------

def criteria(split='dev', runs=RUNS):
    """[(name, holds, value, bar)] for the declared development criteria,
    from the saved snapshot and runs."""
    snap = _read('v22_rule_level_{}.json'.format(split), runs)
    games = snap['games']
    frozen = snap['frozen']
    large = [g for g in games if g not in frozen]
    out = []
    for g in large:
        p = games[g]['v22_purity']
        out.append(('P1 purity, {} (at most {})'.format(g, PURITY_BAR),
                    p <= PURITY_BAR, p, PURITY_BAR))
    p22 = _mean({g: games[g]['v22_purity'] for g in frozen})
    p21 = _mean({g: games[g]['v21_purity'] for g in frozen})
    out.append(('P2 purity, 7 frozen mean (no higher than V2.1)',
                p22 <= p21 + 1e-12, p22, p21))
    cons = per_game(_read('v22_exp4_{}.json'.format(split), runs)['rows'],
                    'lgref_v22')
    c22 = _mean({g: cons[g] for g in frozen})
    c1 = _mean({g: v for g, v in v1_consistency(split, runs).items()
                if g in frozen})
    out.append(("R1' consistency, 7 frozen mean (at least V1)",
                c22 >= c1 - 1e-12, c22, c1))
    equal = sum(1 for g in games.values() if g['candidates_equal'])
    out.append(('M candidates and contexts equal V2.0 (games)',
                equal == len(games), equal, len(games)))
    inv = sum(1 for g in games.values() if g['i1'] and g['i3'] and g['i4'])
    out.append(('C invariants I1, I3, I4 (games)', inv == len(games), inv,
                len(games)))
    for label, names in (('7 frozen', frozen), ('large', large)):
        a = sum(games[g]['v22_counts']['singletons'] for g in names)
        b = sum(games[g]['v21_counts']['singletons'] for g in names)
        out.append(('C one-statement groups, {} (no more than V2.1)'.format(
            label), a <= b, a, b))
    v21_b = per_game_bcubed(split, runs)
    b22 = _mean({g: games[g]['v22_bcubed'] for g in frozen})
    b21 = _mean({g: v21_b[g] for g in frozen})
    out.append(('B BCubed, 7 frozen mean (no lower than V2.1)',
                b22 >= b21 - 1e-12, b22, b21))
    for g in large:
        out.append(('B BCubed, {} (no lower than V2.1)'.format(g),
                    games[g]['v22_bcubed'] >= games[g]['v21_bcubed'] - 1e-12,
                    games[g]['v22_bcubed'], games[g]['v21_bcubed']))
    return out


def per_game_bcubed(split, runs=RUNS):
    """V2.1's seed-0 BCubed per game: its frozen Experiment 2 run on the
    games it covers, the snapshot's recomputation on the others."""
    rows = _read('v21r_exp2_{}.json'.format(split), runs)['rows']
    out = {r['game']: r['f1'] for r in rows
           if r['method'] == 'lgref_v21_ra' and r['seed'] == 0
           and r.get('variant', 'default') == 'default'}
    snap = _read('v22_rule_level_{}.json'.format(split), runs)['games']
    for g, row in snap.items():
        out.setdefault(g, row['v21_bcubed'])
    return out


def criteria_table(split='dev', runs=RUNS):
    lines = ['| criterion | V2.2 | bar | holds |', '|---|---|---|---|']
    for name, holds, value, bar in criteria(split, runs):
        fmt = '{:.4f}' if isinstance(value, float) else '{}'
        lines.append('| {} | {} | {} | {} |'.format(
            name, fmt.format(value), fmt.format(bar) if isinstance(
                bar, float) else bar, 'yes' if holds else '**no**'))
    return '\n'.join(lines)


def games_table(split='dev', runs=RUNS):
    snap = _read('v22_rule_level_{}.json'.format(split), runs)['games']
    cons = per_game(_read('v22_exp4_{}.json'.format(split), runs)['rows'],
                    'lgref_v22')
    lines = ['| game | statements | purity V2.1 -> V2.2 | largest group | '
             'groups | one-statement groups | in no group | BCubed V2.1 '
             '-> V2.2 | consistency V2.2 | keyed statements | tie-shared '
             '| orphans |', '|---' * 12 + '|']
    for g, row in snap.items():
        a, b = row['v21_counts'], row['v22_counts']
        lines.append('| {} | {} | {:.3f} -> {:.3f} | {} -> {} | {} -> {} | '
                     '{} -> {} | {} -> {} | {:.3f} -> {:.3f} | {:.4f} | {} | '
                     '{} | {} |'.format(
                         g, b['statements'], row['v21_purity'],
                         row['v22_purity'], a['largest'], b['largest'],
                         a['groups'], b['groups'], a['singletons'],
                         b['singletons'], a['in_no_group'], b['in_no_group'],
                         row['v21_bcubed'], row['v22_bcubed'], cons[g],
                         row['keyed'], len(row['attach_shared']),
                         row['orphans']))
    return '\n'.join(lines)


def frozen(split='dev', runs=RUNS):
    """True when every declared development criterion holds."""
    return all(holds for _n, holds, _v, _b in criteria(split, runs))


BLOCKS = {'criteria': criteria_table, 'games': games_table}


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
