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

#: The method each run stem measured (its rows' method name). Rows
#: labelled 'lgref_v22' before the freeze (v22c, v22i2, v22i3) were made
#: by the development rounds of that time (iteration 1, iteration 2,
#: round 3); since the freeze (2026-12-07) the name is round 6.
STEM_METHODS = {'v22c': 'lgref_v22', 'v22i2': 'lgref_v22',
                'v22i3': 'lgref_v22', 'v22r4i': 'lgref_v22_maj_all',
                'v22r4iii': 'lgref_v22_maj_alone', 'v22r5': 'lgref_v22_r5',
                'v22r5b': 'lgref_v22_r5b', 'v22r6': 'lgref_v22_r6'}

#: amendment 4's switch for each method (identify's `majority`).
MAJORITY = {'lgref_v22': 'alone', 'lgref_v22_r3': None,
            'lgref_v22_maj_all': 'all', 'lgref_v22_maj_alone': 'alone',
            'lgref_v22_r5': 'alone', 'lgref_v22_r5b': 'alone',
            'lgref_v22_r6': 'alone'}

#: amendment 6's switch for each method (identify's `round5`).
ROUND5 = {'lgref_v22': True, 'lgref_v22_r5': True, 'lgref_v22_r5b': True,
          'lgref_v22_r6': True}
PURE_ONLY = {'lgref_v22': True, 'lgref_v22_r5b': True, 'lgref_v22_r6': True}
ROUND6 = {'lgref_v22': True, 'lgref_v22_r6': True}


def method_for(stem):
    return STEM_METHODS.get(stem, 'lgref_v22')


#: The tie keys of the current development iteration (amendment 2); the
#: snapshot of `lgref_v22` uses them. Iteration 1's snapshot
#: (`v22c_rule_level_dev.json`) was made with 'text'.
TIE_KEYS = 'structure'
#: Round 3's secondary tie key (amendment 3). Iteration 2's snapshot was
#: made without it.
SECONDARY = True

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


def invariants(result, nodes, level=None, exempt=()):
    """(I1, I3, I4) of a V2.2 `v2.Result`, recomputed from its parts.
    `level` is the level C11' received (default: the keyed level, as in
    the withdrawn draft, which had no C13). `exempt` statements (plain
    helper definitions moved whole, amendment 8: they win over the
    no-fusing safeguard) are left out of I3 and I4."""
    from lgref.identify import v2
    keys = result.keyed
    if level is None:
        level = v2.key_level(result.communities, result.setup, keys)
    groups = [set(g) for g in result.rule_level]
    ids = [n.node_id for n in nodes]
    i1 = all(any(n in g for g in groups) for n in ids)
    exempt = set(exempt)
    # parts of 2+ of the level, each without its exempt statements
    big = [set(u) - exempt for u in level
           if len(u) > 1 and set(u) - exempt]
    i3 = (all(sum(1 for b in big if b <= g) <= 1 for g in groups)
          and all(sum(1 for g in groups if b <= g) == 1 for b in big))
    # I4: a group with no part of 2+ in it (fragments only) is made of
    # orphans only: statements with weight 0 to every group of 2+.
    g7 = v2._cluster.weighted_graph(v2.ClauseGraph(nodes), v2.WEIGHTS)
    setup = set(result.setup)
    i4 = True
    for g in groups:
        rest = g - exempt
        if g == setup or any(b <= g for b in big) or len(g) < 2 \
                or not rest:
            continue
        for n in rest:
            if any(v2.affinity_weight(frozenset([n]), frozenset(b), None,
                                      g7) > (0.0,) for b in big):
                i4 = False
    return i1, i3, i4


def patterns(nodes, groups, pre_level, member):
    """(pattern A statements, pattern B statements), sorted, for the
    displayed `groups` (setup group excluded by the caller), against the
    reference sheet's `member` ({index: rules}). Definitions as declared
    (lgref-v22-declaration.md, amendment 1, item 6):

    A  a derived statement d with a reference rule, whose group holds a
       statement defining a predicate d calls, shares no rule with any
       other member of its group, and shares a rule with a caller of d;
    B  a statement with a reference rule, added to a group of 2+ beyond
       the group's part(s) of `pre_level` (the level before completion
       and consumer placement), sharing no rule with that part."""
    from lgref.identify import v2
    pos = {n.node_id: i for i, n in enumerate(nodes)}

    def rules(s):
        return set(member.get(pos[s], ()))
    defines = {}
    for n in nodes:
        if n.head_kind in ('derived', 'fact') and n.head_predicate:
            defines.setdefault(n.head_predicate, set()).add(n.node_id)
    callers = v2.callers_of(nodes)
    groups = [set(g) for g in groups]
    a = set()
    for n in nodes:
        d = n.node_id
        if n.head_kind != 'derived' or not rules(d):
            continue
        producers = set()
        for predicate in n.body_predicates:
            producers |= defines.get(predicate, set())
        producers.discard(d)
        for g in groups:
            if d not in g:
                continue
            rest = g - {d}
            if not rest & producers:
                continue
            if rules(d) & set().union(*(rules(s) for s in rest)):
                continue
            if any(rules(d) & rules(c) for c in callers.get(d, ())):
                a.add(d)
    pre = [set(u) for u in pre_level if len(u) > 1]
    b = set()
    for g in groups:
        if len(g) < 2:
            continue
        core = [u for u in pre if u <= g]
        if not core:
            continue
        inside = set().union(*core)
        base = set().union(*(rules(s) for s in inside))
        for s in g - inside:
            if rules(s) and not rules(s) & base:
                b.add(s)
    return sorted(a), sorted(b)


def corrected_snapshot(game, nodes, together, old, v21, sheet,
                       method='lgref_v22'):
    """One game's snapshot of a development round of V2.2 (`method`:
    'lgref_v22', or amendment 4's 'lgref_v22_maj_all' /
    'lgref_v22_maj_alone')."""
    from lgref.bench import methods as _m
    from lgref.bench import metrics
    from lgref.identify import v2
    ids = [n.node_id for n in nodes]
    member = sheet.membership()
    majority = MAJORITY[method]
    new = _m.run(method, nodes, seed=0, together=together)
    result = v2.identify(nodes, seed=0, together=together, keyed=True,
                         overlap=False, consumer=True, tie_keys=TIE_KEYS,
                         secondary=SECONDARY, majority=majority,
                         round5=ROUND5.get(method, False),
                         pure_only=PURE_ONLY.get(method, False),
                         round6=ROUND6.get(method, False))
    plain = v2.identify(nodes, seed=0, together=together, keyed=True,
                        overlap=False, tie_keys=TIE_KEYS,
                        secondary=SECONDARY,
                        majority='alone' if majority == 'alone' else None,
                        round5=ROUND5.get(method, False),
                        pure_only=PURE_ONLY.get(method, False),
                        round6=ROUND6.get(method, False))
    keyed = v2.key_level(result.communities, result.setup, result.keyed)
    placed, moves = v2.consumer_place(keyed, result.setup, result.keyed,
                                      nodes, majority=majority == 'all')
    exempt = ()
    if PURE_ONLY.get(method, False):            # amendment 8
        linked = v2.action_linked(nodes)
        exempt = {n.node_id for n in nodes
                  if n.head_kind not in v2._NOT_DEFINITIONS
                  and n.head_predicate and n.head_predicate not in linked}
    i1, i3, i4 = invariants(result, nodes, placed, exempt)
    setup = frozenset(result.setup)
    mem = new.membership()

    def shown(groups):
        return [set(g) for g in groups if frozenset(g) != setup]
    pa, pb = patterns(nodes, shown(new.groups), keyed, member)
    qa, qb = patterns(nodes, shown(plain.rule_level), keyed, member)
    ra, rb = patterns(nodes, shown(v21.groups),
                      [set(c) - setup for c, _s in result.communities],
                      member)
    return {'v22': sorted(sorted(g) for g in new.groups),
            'v22_counts': counts(new), 'v21_counts': counts(v21),
            'v22_purity': purity(new, sheet), 'v21_purity': purity(v21, sheet),
            'v22_bcubed': metrics.score_grouping(new, sheet, ids)['f1'],
            'v21_bcubed': metrics.score_grouping(v21, sheet, ids)['f1'],
            'keyed': new.info['keyed'], 'ties': new.info['ties'],
            'orphans': new.info['orphans'], 'moves': sorted(moves),
            'exactly_one': all(len(mem[n]) == 1 for n in ids),
            'i1': i1, 'i3': i3, 'i4': i4,
            'pattern_a': pa, 'pattern_b': pb,
            'pattern_a_without_c13': qa, 'pattern_b_without_c13': qb,
            'pattern_a_v21': ra, 'pattern_b_v21': rb,
            'n_pool': new.info['n_pool'],
            'n_display_candidates': len(new.candidates) - new.info['n_pool'],
            'candidates_equal': _fingerprint(old) == _pool_fingerprint(new),
            'fingerprint': _pool_fingerprint(new),
            'also_used_by': new.info['also_used_by']}


def _pool_fingerprint(grouping):
    """The fingerprint of a corrected V2.2 grouping's ablation pool: its
    first `n_pool` candidates and `n_pool_contexts` contexts."""
    class Pool(object):
        pass
    pool = Pool()
    pool.candidates = grouping.candidates[:grouping.info['n_pool']]
    pool.contexts = grouping.contexts[:grouping.info['n_pool_contexts']]
    return _fingerprint(pool)


def snapshot_game(game, first=False, method='lgref_v22'):
    """One game's snapshot. `first` is V2.2's withdrawn draft
    (`lgref_v22_f1`, its saved runs `v22_*`); otherwise V2.2 as
    corrected before its test run (`lgref_v22`, runs `v22c_*`).
    V2.2's runs were made before #575 changed five games and #579 four
    more: the games are read as they were then
    (`catalog.as_of(*catalog.ALL_STAGES)`)."""
    from lgref.bench import catalog
    with catalog.as_of(*catalog.ALL_STAGES):
        return _snapshot_game(game, first, method)


def _snapshot_game(game, first=False, method='lgref_v22'):
    from lgref.bench import annotation, catalog, methods, metrics
    from lgref.identify import v2
    from lgref.identify.clauses import load
    nodes = load(catalog.game_path(game))
    ids = [n.node_id for n in nodes]
    together = v2.co_assignment(nodes, seed=0)
    old = methods.lgref_v2(nodes, together=together)
    v21 = methods.lgref_v21_ra(nodes, together=together)
    sheet = annotation.reference(game)
    if first:
        new = methods.lgref_v22_f1(nodes, together=together)
        result = v2.identify(nodes, seed=0, together=together, keyed=True)
        i1, i3, i4 = invariants(result, nodes)
        return {'v22': sorted(sorted(g) for g in new.groups),
                'v22_counts': counts(new), 'v21_counts': counts(v21),
                'v22_purity': purity(new, sheet),
                'v21_purity': purity(v21, sheet),
                'v22_bcubed': metrics.score_grouping(new, sheet, ids)['f1'],
                'v21_bcubed': metrics.score_grouping(v21, sheet, ids)['f1'],
                'keyed': new.info['keyed'],
                'attach_shared': new.info['attach_shared'],
                'orphans': new.info['orphans'],
                'i1': i1, 'i3': i3, 'i4': i4,
                'candidates_equal': _fingerprint(old) == _fingerprint(new),
                'fingerprint': _fingerprint(new)}
    return corrected_snapshot(game, nodes, together, old, v21, sheet,
                              method)


def snapshot(split, first=False, method='lgref_v22'):
    from lgref.bench import catalog
    from lgref.bench import experiments as ex
    games = catalog.in_split(split)
    return {'commit': ex.commit(), 'split': split,
            'frozen': catalog.frozen_split(split),
            'version': 'withdrawn draft' if first else 'all decisions',
            'method': method,
            'games': {g: snapshot_game(g, first, method) for g in games}}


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


#: Development rounds whose homestead displayed-group removals were
#: measured in one separate run (`v22r4_display_homestead_<split>.json`,
#: amendment 5's documented reuse), merged into their 7-game records.
HOMESTEAD_RUN_STEMS = {
    'v22i3': 'v22r4_display_homestead_{}.json',
    'v22r4i': 'v22r4_display_homestead_{}.json',
    'v22r4iii': 'v22r4_display_homestead_{}.json',
    'v22r6': 'v22r6_display_homestead_{}.json'}


def load_display(stem, split='dev', runs=RUNS, games=None):
    """A round's displayed-group record, with homestead's rows merged in
    when they were measured separately; `games` keeps only those games
    (the 7-game view)."""
    import os
    record = _read('{}_display_{}.json'.format(stem, split), runs)
    extra = os.path.join(runs, HOMESTEAD_RUN_STEMS.get(
        stem, 'none_{}.json').format(split))
    if stem in HOMESTEAD_RUN_STEMS and os.path.exists(extra) \
            and 'homestead' not in record['setup']:
        more = _read(os.path.basename(extra), runs)
        keep = {method_for(stem), 'lgref_v21_ra'}
        rows = [r for r in more['rows'] if r['method'] in keep]
        record = dict(record, games=record['games'] + ['homestead'],
                      rows=record['rows'] + rows,
                      setup=dict(record['setup'],
                                 homestead=more['setup']['homestead']))
    if games is not None:
        record = dict(record, games=[g for g in record['games']
                                     if g in games],
                      rows=[r for r in record['rows'] if r['game'] in games],
                      setup={g: v for g, v in record['setup'].items()
                             if g in games})
    return record


def load_control(split='dev', runs=RUNS):
    """The V0 control's displayed-group record (amendment 5), or None."""
    import os
    path = os.path.join(runs, 'v22ctl_display_{}.json'.format(split))
    return _read(os.path.basename(path), runs) if os.path.exists(path) \
        else None


def criteria_all(split='dev', runs=RUNS, stem='v22c'):
    """[(name, holds, value, bar)] for V2.2 with every decision built in
    (amendment 1), in the declared order: displayed-group removals
    first, then Metric 11, then Metric 12 and purity, then the pool, the
    completeness and the patterns. Runs: `v22c_display_<split>.json`,
    `v22c_exp4_<split>.json`, `v22c_rule_level_<split>.json`."""
    from lgref.bench import v22_display as vd
    display = load_display(stem, split, runs)
    snap = _read('{}_rule_level_{}.json'.format(stem, split), runs)
    games = snap['games']
    frozen_games = snap['frozen']
    large = [g for g in games if g not in frozen_games]
    out = []
    got = vd.d_b(display, method_for(stem), 'lgref_v21_ra', 'ownership',
                 control=load_control(split, runs))
    w, t, lost = got['wins'], got['ties'], got['losses']
    out.append(('D(b) displayed-group removals, Metric 1, ownership, '
                'both-valid rules only: V2.2 against V2.1 (wins / ties / '
                'losses; {} both-valid rules of {} dev games; {} neither '
                'matches)'.format(sum(got['both'].values()),
                                  len(display['games']),
                                  sum(got['no_match'].values())),
                lost <= w, '{} / {} / {}'.format(w, t, lost),
                'losses <= wins'))
    cons = per_game(_read('{}_exp4_{}.json'.format(stem, split),
                          runs)['rows'], method_for(stem))
    c22 = _mean({g: cons[g] for g in frozen_games})
    c1 = _mean({g: v for g, v in v1_consistency(split, runs).items()
                if g in frozen_games})
    out.append(("R1' consistency, 7 frozen mean (at least V1)",
                c22 >= c1 - 1e-12, c22, c1))
    for g in large:
        p = games[g]['v22_purity']
        out.append(('P1 purity, {} (at most {})'.format(g, PURITY_BAR),
                    p <= PURITY_BAR, p, PURITY_BAR))
    p22 = _mean({g: games[g]['v22_purity'] for g in frozen_games})
    p21 = _mean({g: games[g]['v21_purity'] for g in frozen_games})
    out.append(('P2 purity, 7 frozen mean (no higher than V2.1)',
                p22 <= p21 + 1e-12, p22, p21))
    v21_b = per_game_bcubed(split, runs, stem)
    b22 = _mean({g: games[g]['v22_bcubed'] for g in frozen_games})
    b21 = _mean({g: v21_b[g] for g in frozen_games})
    out.append(('B BCubed, 7 frozen mean (no lower than V2.1)',
                b22 >= b21 - 1e-12, b22, b21))
    for g in large:
        out.append(('B BCubed, {} (no lower than V2.1)'.format(g),
                    games[g]['v22_bcubed'] >= games[g]['v21_bcubed'] - 1e-12,
                    games[g]['v22_bcubed'], games[g]['v21_bcubed']))
    equal = sum(1 for g in games.values() if g['candidates_equal'])
    out.append(('M pool-only candidates and contexts equal V2.0 (games)',
                equal == len(games), equal, len(games)))
    inv = sum(1 for g in games.values() if g['exactly_one'] and g['i3']
              and g['i4'])
    out.append(('C exactly one group each, no fusing, I4 (games)',
                inv == len(games), inv, len(games)))
    for label, names in (('7 frozen', frozen_games), ('large', large)):
        a = sum(games[g]['v22_counts']['singletons'] for g in names)
        b = sum(games[g]['v21_counts']['singletons'] for g in names)
        out.append(('C one-statement groups, {} (no more than V2.1)'.format(
            label), a <= b, a, b))
    pa = sum(len(g['pattern_a']) for g in games.values())
    qa = sum(len(g['pattern_a_without_c13']) for g in games.values())
    out.append(('A pattern A, 8 dev games (fewer than without C13)',
                pa < qa, pa, qa))
    pb = sum(len(g['pattern_b']) for g in games.values())
    rb = sum(len(g['pattern_b_v21']) for g in games.values())
    out.append(('B pattern B, 8 dev games (no more than V2.1)', pb <= rb,
                pb, rb))
    return out


def per_game_bcubed(split, runs=RUNS, stem='v22'):
    """V2.1's seed-0 BCubed per game: its frozen Experiment 2 run on the
    games it covers, the snapshot's recomputation on the others."""
    rows = _read('v21r_exp2_{}.json'.format(split), runs)['rows']
    out = {r['game']: r['f1'] for r in rows
           if r['method'] == 'lgref_v21_ra' and r['seed'] == 0
           and r.get('variant', 'default') == 'default'}
    snap = _read('{}_rule_level_{}.json'.format(stem, split),
                 runs)['games']
    for g, row in snap.items():
        out.setdefault(g, row['v21_bcubed'])
    return out


def criteria_table(split='dev', runs=RUNS, rows=None):
    lines = ['| criterion | V2.2 | bar | holds |', '|---|---|---|---|']
    for name, holds, value, bar in (rows if rows is not None
                                    else criteria(split, runs)):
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


def display_table(split='dev', runs=RUNS, stem='v22c'):
    """The displayed-group removals (reported first): per procedure and
    metric, V2.2 against V2.1 over the covered rules of the 8 dev games;
    exact rules; valid removals."""
    from lgref.bench import v22_display as vd
    rec = load_display(stem, split, runs)
    lines = ['| procedure | ' + ' | '.join(m[1] for m in vd.METRICS)
             + ' | exact rules V2.2 / V2.1 | valid removals V2.2 / V2.1 |',
             '|---' * (len(vd.METRICS) + 3) + '|']
    for procedure in vd.PROCEDURES:
        cells = ['{} / {} / {}'.format(*vd.wins_ties_losses(
            rec, method_for(stem), 'lgref_v21_ra', procedure, key))
            for key, _label, _f in vd.METRICS]
        va = vd.validity(rec, method_for(stem), procedure)
        vb = vd.validity(rec, 'lgref_v21_ra', procedure)
        lines.append('| {} | {} | {} / {} | {}/{} / {}/{} |'.format(
            procedure, ' | '.join(cells),
            vd.exact_rules(rec, method_for(stem), procedure),
            vd.exact_rules(rec, 'lgref_v21_ra', procedure),
            va[0], va[1], vb[0], vb[1]))
    lines.append('')
    lines.append('Cells: V2.2 wins / ties / losses against V2.1, over {} '
                 'covered rules of {} games.'.format(
                     len(vd.rules_of(rec)), len(rec['games'])))
    return '\n'.join(lines)


def games_table_all(split='dev', runs=RUNS, stem='v22c'):
    snap = _read('{}_rule_level_{}.json'.format(stem, split),
                 runs)['games']
    cons = per_game(_read('{}_exp4_{}.json'.format(stem, split),
                          runs)['rows'],
                    method_for(stem))
    lines = ['| game | statements | purity V2.1 -> V2.2 | largest group | '
             'groups | one-statement groups | BCubed V2.1 -> V2.2 | '
             'consistency V2.2 | pattern A V2.1 / without C13 / V2.2 | '
             'pattern B V2.1 / V2.2 | C13 moves | ties | displayed '
             'candidates |', '|---' * 13 + '|']
    for g, row in snap.items():
        a, b = row['v21_counts'], row['v22_counts']
        lines.append('| {} | {} | {:.3f} -> {:.3f} | {} -> {} | {} -> {} | '
                     '{} -> {} | {:.3f} -> {:.3f} | {} | {} / {} / {} | '
                     '{} / {} | {} | {} | {} |'.format(
                         g, b['statements'], row['v21_purity'],
                         row['v22_purity'], a['largest'], b['largest'],
                         a['groups'], b['groups'], a['singletons'],
                         b['singletons'], row['v21_bcubed'],
                         row['v22_bcubed'],
                         '{:.4f}'.format(cons[g]) if g in cons
                         else 'not run',
                         len(row['pattern_a_v21']),
                         len(row['pattern_a_without_c13']),
                         len(row['pattern_a']), len(row['pattern_b_v21']),
                         len(row['pattern_b']), len(row['moves']),
                         len(row['ties']), row['n_display_candidates']))
    return '\n'.join(lines)


def pool_records(split='dev', runs=RUNS):
    """(pool only, pool plus groups) Experiment 1 records of V2.2 on the
    dev games with targeted reference variants: `v22c_exp1_<split>.json`
    (the 5 frozen games) and, when present,
    `v22c_exp1_homestead_<split>.json`. Pool only keeps the rows of
    candidates before the displayed groups (`n_pool` of the snapshot)."""
    import os
    snap = _read('v22c_rule_level_{}.json'.format(split), runs)['games']
    record = _read('v22c_exp1_{}.json'.format(split), runs)
    extra = os.path.join(runs, 'v22c_exp1_homestead_{}.json'.format(split))
    if os.path.exists(extra):
        more = _read(os.path.basename(extra), runs)
        record = dict(record, games=record['games'] + more['games'],
                      rows=record['rows'] + more['rows'],
                      setup=dict(record['setup'], **more['setup']))
    pool = dict(record, rows=[r for r in record['rows']
                              if r['group'] < snap[r['game']]['n_pool']])
    return pool, record


def pool_table(split='dev', runs=RUNS):
    """Metrics 1-8 at the closest ablation of each targeted rule (the
    baseline: ablation capability), pool only and pool plus groups,
    against V1's frozen run: wins / ties / losses; and the rules where
    the displayed groups improve the closest ablation (what the groups
    ADD to ablation). Not a measure of grouping effectiveness."""
    from lgref.bench import report
    from lgref.bench import v2_results as v2r
    pool, both = pool_records(split, runs)
    v1 = _read('exp1_{}.json'.format(split), runs)
    lines = ['| procedure | metric | pool only vs V1 | pool + groups vs V1 '
             '| rules improved by the groups |', '|---|---|---|---|---|']
    for procedure in ('ownership', 'delete_group'):
        cp = report.closest_ablation(pool, procedure)
        cb = report.closest_ablation(both, procedure)
        c1 = report.closest_ablation(v1, procedure)
        targeted = report._targeted(both)
        for key, label, value in v2r.METRICS:
            def val(closest, method, rule):
                found = closest.get((rule[0], method, rule[1]))
                return None if found is None else value(found[1])
            cells = []
            for closest in (cp, cb):
                got = [v2r.outcome(val(closest, 'lgref_v22', r),
                                   val(c1, 'lgref', r)) for r in targeted
                       if r[0] in v1['setup']]
                cells.append('{} / {} / {}'.format(
                    got.count(1), got.count(0), got.count(-1)))
            better = sum(1 for r in targeted if v2r.outcome(
                val(cb, 'lgref_v22', r), val(cp, 'lgref_v22', r)) == 1)
            lines.append('| {} | {} | {} | {} | {} of {} |'.format(
                procedure, label, cells[0], cells[1], better,
                len(targeted)))
    return '\n'.join(lines)


#: Below this many valid displayed-group removals for EITHER method, a
#: game's part of criterion D rests on one or two groups; it is flagged
#: as weak in the support table (a reading aid, not part of D).
WEAK_SUPPORT = 2


def support_table(split='dev', runs=RUNS, procedure='ownership',
                  stem='v22c'):
    """Criterion D's support per game: displayed groups (the setup group
    excepted), valid removals and why the others are invalid
    (`report.rejection`), for V2.2 and V2.1."""
    import collections
    from lgref.bench import report
    rec = load_display(stem, split, runs)
    lines = ['| game | V2.2 groups | V2.2 valid | V2.2 invalid: why | '
             'V2.1 groups | V2.1 valid | V2.1 invalid: why | D here |',
             '|---' * 8 + '|']
    for game in rec['games']:
        cells = []
        valid_counts = []
        for method in (method_for(stem), 'lgref_v21_ra'):
            rows = [r for r in rec['rows'] if r['game'] == game
                    and r['method'] == method
                    and r['procedure'] == procedure]
            valid = sum(1 for r in rows if r['valid'] and not r['empty'])
            why = collections.Counter(report.rejection(r) for r in rows
                                      if not r['valid'] or r['empty'])
            valid_counts.append(valid)
            cells += [str(len(rows)), str(valid),
                      ', '.join('{} {}'.format(k, n)
                                for k, n in sorted(why.items()))]
        weak = min(valid_counts) < WEAK_SUPPORT
        lines.append('| {} | {} | {} |'.format(
            game, ' | '.join(cells),
            'weak: one method has {} valid'.format(min(valid_counts))
            if weak else 'supported'))
    return '\n'.join(lines)


def d_b_table(split='dev', runs=RUNS, stem='v22c', games=None):
    """D(b) (amendments 3 and 5) beside its support: per game, the
    covered rules, the both-valid rules D(b) compares, the "neither
    matches" ties against the V0 control, each method's validity rate,
    and D(b) there; each procedure's total. `games` restricts the view
    (the 7 frozen games)."""
    from lgref.bench import v22_display as vd
    rec = load_display(stem, split, runs, games)
    control = load_control(split, runs)
    m = method_for(stem)
    lines = ['| procedure | game | covered rules | both-valid rules | '
             'neither matches | V2.2 valid / groups | V2.1 valid / groups '
             '| D(b) V2.2 vs V2.1 |', '|---' * 8 + '|']
    covered = {}
    for game, _rule in vd.rules_of(rec):
        covered[game] = covered.get(game, 0) + 1
    for procedure in vd.PROCEDURES:
        va, ta = vd.validity_by_game(rec, m, procedure)
        vb, tb = vd.validity_by_game(rec, 'lgref_v21_ra', procedure)
        for game in rec['games']:
            got = vd.d_b(rec, m, 'lgref_v21_ra', procedure,
                         control=control, games=[game])
            both = got['both'].get(game, 0)
            lines.append('| {} | {} | {} | {} | {} | {}/{} | {}/{} | {} |'
                         .format(procedure, game, covered.get(game, 0),
                                 both, got['no_match'].get(game, 0),
                                 va.get(game, (0, 0))[0],
                                 va.get(game, (0, 0))[1],
                                 vb.get(game, (0, 0))[0],
                                 vb.get(game, (0, 0))[1],
                                 '{} / {} / {}'.format(
                                     got['wins'], got['ties'],
                                     got['losses'])
                                 if both else 'nothing to compare'))
        got = vd.d_b(rec, m, 'lgref_v21_ra', procedure, control=control)
        lines.append('| {} | **total** | {} | {} | {} | {}/{} ({:.0%}) | '
                     '{}/{} ({:.0%}) | **{} / {} / {}** |'.format(
                         procedure, sum(covered.values()),
                         sum(got['both'].values()),
                         sum(got['no_match'].values()), ta[0], ta[1],
                         ta[0] / float(ta[1] or 1), tb[0], tb[1],
                         tb[0] / float(tb[1] or 1), got['wins'],
                         got['ties'], got['losses']))
    lines.append('')
    lines.append('Control for "neither matches": {}.'.format(
        'V0 (random_matched, seed 0), one draw' if control
        else 'not run'))
    return '\n'.join(lines)


def all_decisions_hold(split='dev', runs=RUNS, stem='v22c'):
    return all(holds for _n, holds, _v, _b in criteria_all(split, runs,
                                                           stem))


#: The withdrawn draft's blocks (its saved runs, `v22_*`).
BLOCKS = {'criteria': criteria_table, 'games': games_table}

#: Development iteration 2 (amendment 2; runs `v22i2_*`). Its pool is
#: iteration 1's (the same candidates), so the pool block is not rerun.
BLOCKS_I2 = {
    'd_b': lambda: d_b_table(stem='v22i2'),
    'display': lambda: display_table(stem='v22i2'),
    'criteria_all': lambda: criteria_table(
        rows=criteria_all(stem='v22i2')),
    'games_all': lambda: games_table_all(stem='v22i2'),
    'support': lambda: support_table(stem='v22i2')}


def _blocks(stem):
    return {'d_b': lambda: d_b_table(stem=stem),
            'display': lambda: display_table(stem=stem),
            'criteria_all': lambda: criteria_table(
                rows=criteria_all(stem=stem)),
            'games_all': lambda: games_table_all(stem=stem),
            'support': lambda: support_table(stem=stem)}


#: Round 4, amendment 4's alternatives (i) and (iii).
BLOCKS_R4I = _blocks('v22r4i')
BLOCKS_R4III = _blocks('v22r4iii')
BLOCKS_R5 = _blocks('v22r5')
BLOCKS_R5B = _blocks('v22r5b')
BLOCKS_R6 = _blocks('v22r6')

#: Round 3 (amendment 3; runs `v22i3_*`).
BLOCKS_I3 = {
    'd_b': lambda: d_b_table(stem='v22i3'),
    'display': lambda: display_table(stem='v22i3'),
    'criteria_all': lambda: criteria_table(
        rows=criteria_all(stem='v22i3')),
    'games_all': lambda: games_table_all(stem='v22i3'),
    'support': lambda: support_table(stem='v22i3')}

#: V2.2 with every decision built in (amendment 1; runs `v22c_*`).
BLOCKS_ALL = {
    'd_b': d_b_table,
    'display': display_table,
    'criteria_all': lambda: criteria_table(rows=criteria_all()),
    'games_all': games_table_all,
    'support': support_table,
    'pool': pool_table}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = parser.add_subparsers(dest='what', required=True)
    snap_p = sub.add_parser('snapshot')
    snap_p.add_argument('--split', required=True)
    snap_p.add_argument('--out', required=True)
    snap_p.add_argument('--draft', action='store_true',
                        help='the withdrawn draft (lgref_v22_f1)')
    snap_p.add_argument('--method', default='lgref_v22')
    print_p = sub.add_parser('print')
    print_p.add_argument('--draft', action='store_true')
    print_p.add_argument('--iteration', type=int, default=1)
    args = parser.parse_args(argv)
    if args.what == 'snapshot':
        record = snapshot(args.split, first=args.draft,
                          method=args.method)
        record['command'] = ' '.join(sys.argv)
        with open(args.out, 'w') as handle:
            json.dump(record, handle, indent=1, sort_keys=True)
        return
    blocks = BLOCKS if args.draft else {
        1: BLOCKS_ALL, 2: BLOCKS_I2, 3: BLOCKS_I3, 41: BLOCKS_R4I,
        43: BLOCKS_R4III, 5: BLOCKS_R5, 52: BLOCKS_R5B,
        6: BLOCKS_R6}[args.iteration]
    for name, block in blocks.items():
        print('<!-- {}:begin -->'.format(name))
        print(block())
        print('<!-- {}:end -->'.format(name))


if __name__ == '__main__':
    main()
