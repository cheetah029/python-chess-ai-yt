"""The strictly-better verdict of a V2.3 version against V0, V1, V2.0, V2.1, frozen V2.2 and C3F (and any
other version given), the official scorer for the dev, held-out and test runs.

Since 2026-12-21 (#638, the user's decisions) the verdict has three parts: the removal check scored by
"working_first" (lgref.bench.removal_touching), invariance, and one-statement groups. Experiment 1 (agreement
with the reference sheet), the pair check (net totals against V0, V1 and V2.0, the strict rule against later
versions) and #551's equal-count check are reported beside it as side results, and the verdict as scored
before #638 (`verdict_615`) is kept too. Removal records made before #638 carry no reference sizes; pass them
with --sizes FILE ({game: {change id: size}}).

From 2026-12-19 (#615) to #638 the removal-check part was "touching" (lgref.bench.removal_touching); touching_cov is
the variation, D(b) is reported for reference, and #551's equal-count check (K1 main, K2 variation) is scored
with touching too.

Since 2026-12-20 (#632) the pair check counts every pair of statements that share a group, so the overlapping
groupings of V0 and V1 keep all their pairs; the count before #632 (each statement in its last group only) is
kept beside it as `pairs_last_group`.

Inputs:
- the run's records in OUT (`.agents/final/out`): disp_<game>_<method>.json (removal check),
  egc_<game>.json (#551), inv_<game>.json (invariance), exp1_<game>_<method>.json (Experiment 1);
- the run's code, i.e. this tree (3c0d3f6 for the dev final run), for the groupings (pair check, singletons,
  pool size).

Outputs: final_scores.json and final_tables.md in the output directory.

usage (from the tree's root):
    python -m lgref.bench.final_verdict OUT_DIR RESULT_DIR [games] [--version METHOD] [--split dev|test|heldout]
                                               [--sizes FILE] [--unchecked] [--pending]

Before a game is scored its records are checked (lgref.bench.run_check, 2026-12-28): of this text, this method and these
groups, complete, and without failed removals. `--unchecked` is for making old results again; `--pending` leaves out a
game that only lacks records, and names it in the tables and in pending.json.

`--split dev` (the default) is the dev final run exactly as scored on 2026-12-19: its 18 games in GAMES' order,
Experiment 1 on EXP1_GAMES, and the earlier V2.3 versions added as comparisons: none for 12i, 12i ('V2.3 (12i)')
for 12j and any other version, 12i and 12j ('V2.3 (12j)') for 12k, and 12k ('V2.3 (12k)') for the final one (`lgref_v23`, 12l).
`--split test` and `--split heldout` (the V2.3 freeze's runs, v23-heldout-and-test-run-plan.md) score the
split's games from the catalog, Experiment 1 on the split's games that have targeted variants (none on the
held-out games), V2.3 by default `lgref_v23` (the final 12l) with 12k, the first freeze, beside it as declared (#653): 12i and
12j are not run there. The held-out games are grouped only inside the declared final run (lgref.identify.heldout_guard refuses them otherwise).

The pure functions below (classify_cell, pair_check, singletons, closest, compare_closest, verdict) carry the
rules and are tested on hand-built cases in lgref/tests/test_final_verdict.py."""

import collections
import itertools
import json
import math
import os
import statistics as st
import sys

A = 'lgref_v23_c3f12i'
SIZES = {}                                                   # {game: {change id: |reference change|}}, --sizes
NET_PAIR_VERSIONS = ('V0', 'V1', 'V2.0')                     # pairs read by net totals (#638)
VERSIONS = collections.OrderedDict([
    ('V0', 'random_matched'), ('V1', 'lgref'), ('V2.0', 'lgref_v2'), ('V2.1', 'lgref_v21_ra'),
    ('V2.2', 'lgref_v22'), ('C3F', 'lgref_v23_c3f')])
GAMES = ('tictactoe', 'nim', 'corridor', 'breakthrough5', 'othello4', 'dropthree', 'montyhall', 'homestead',
         'breakthrough', 'kriegtictactoe', 'kriegmnk_5_5_4', 'connect_four', 'dobutsu_shogi', 'drop_shogi_mini',
         'light_cycles_3p', 'peg_solitaire', 'race_dice', 'tricks_mini')
EXP1_GAMES = ('tictactoe', 'nim', 'corridor', 'breakthrough5', 'othello4', 'breakthrough', 'homestead')
EXP1_VERSIONS = ('V0', 'V1', 'V2.1', 'V2.2', 'C3F')          # V2.0 was not in the decided Experiment 1 set
INV_VERSIONS = ('V2.2', 'C3F')                               # the invariance battery's comparisons
# A game with no removal check (v22_display.NO_REMOVAL_GAMES, #644) is also compared by invariance against these,
# so its verdict against them is not one-statement groups alone (user decision 2026-12-22, "Add the rewording
# test"). Every other game keeps INV_VERSIONS.
INV_EXTRA_NO_REMOVAL = ('V0', 'V1', 'V2.0', 'V2.1')
FAMILIES = collections.OrderedDict([
    ('old6', ('scramble', 'reorder', 'extract', 'inline', 'duplicate', 'permute')),
    ('new5', ('successor_relation', 'successor_block', 'next_helper', 'legal_helper', 'permute_does')),
    ('dev5', ('case_split', 'unfold_cases', 'implied_legal', 'keyword_reads', 'share_condition')),
    ('guarded', ('guarded_successor',))])


# The settings as declared, kept apart: main() rebinds the names above for one run (score_game reads them).
_VERSIONS, _INV, _EXP1, _EXP1_GAMES = collections.OrderedDict(VERSIONS), INV_VERSIONS, EXP1_VERSIONS, EXP1_GAMES
SPLITS = ('dev', 'test', 'heldout')
V23 = 'lgref_v23'                                            # frozen V2.3 (12k) on test and held-out
V23_12I = 'lgref_v23_c3f12i'
V23_12J = 'lgref_v23_c3f12j'
V23_12K = 'lgref_v23_c3f12k'
V23_12L = 'lgref_v23_c3f12l'
K12 = 'V2.3 (12k)'                            # the first freeze, reported beside the final V2.3 on every split (#653)
# The earlier V2.3 versions each dev run was scored against, by the run's V2.3 (dev only): 12j's final run
# against 12i (runs/final_12j), 12k's against 12i and 12j (runs/final_12k, runs/final_12k_verdict638), any
# other version against 12i as before. None of them is run on the test or held-out games.
_DEV_EARLIER = {V23_12I: (), V23_12J: (('V2.3 (12i)', V23_12I),),
                V23_12K: (('V2.3 (12i)', V23_12I), ('V2.3 (12j)', V23_12J)),
                V23: ((K12, V23_12K),), V23_12L: ((K12, V23_12K),)}


def exp1_games(split):
    """Experiment 1's games of a split: dev, the dev final run's EXP1_GAMES; test and held-out, the split's games
    that have targeted reference variants (lgref/bench/variants/<game>.yaml)."""
    if split == 'dev':
        return _EXP1_GAMES
    from lgref.bench import catalog, probes
    return tuple(g for g in catalog.in_split(split)
                 if os.path.exists(os.path.join(probes.VARIANT_DIR, g + '.yaml')))


def inv_versions(game):
    """The versions V2.3's invariance is compared with on `game`, in VERSIONS' order."""
    from lgref.bench import v22_display as vd
    if game in vd.NO_REMOVAL_GAMES:
        extra = [n for n in INV_EXTRA_NO_REMOVAL if n in VERSIONS and n not in INV_VERSIONS]
        return tuple(n for n in VERSIONS if n in INV_VERSIONS or n in extra)
    return tuple(INV_VERSIONS)


def configure(split='dev', version=None):
    """The scorer's settings for one run: (V2.3's method, VERSIONS, INV_VERSIONS, EXP1_VERSIONS, games,
    Experiment 1 games). Never changes the module's own tuples."""
    if split not in SPLITS:
        raise ValueError('split must be one of %s, not %r' % (', '.join(SPLITS), split))
    versions = collections.OrderedDict(_VERSIONS)
    inv, exp1 = _INV, _EXP1
    if split == 'dev':
        a = version or V23_12I
        games = GAMES
        for name, method in _DEV_EARLIER.get(a, (('V2.3 (12i)', V23_12I),)):
            versions[name] = method
            inv, exp1 = inv + (name,), exp1 + (name,)
    else:
        from lgref.bench import catalog
        a = version or V23
        if a in (V23_12I, V23_12J):
            raise ValueError('%s is not run on the %s games: V2.3 is 12l (lgref-v23-freeze.md)' % (a, split))
        if a in (V23, V23_12L):
            versions[K12] = V23_12K
            inv, exp1 = inv + (K12,), exp1 + (K12,)
        games = tuple(catalog.in_split(split))
    return a, versions, inv, exp1, games, exp1_games(split)


# ---- pure rules (tested) ---------------------------------------------------

def classify_cell(ours, theirs):
    """Invariance cell, as for every V2.3 battery: 'better' if every seed of ours is above every seed of theirs,
    'worse' if every seed of ours is below every seed of theirs, else 'noise' (seed ranges overlap)."""
    ours, theirs = [round(x, 9) for x in ours], [round(x, 9) for x in theirs]    # equal scores can differ in the last bit
    if min(ours) > max(theirs):
        return 'better'
    if max(ours) < min(theirs):
        return 'worse'
    return 'noise'


def pair_check(ours, theirs, labels):
    """Sheet pairs. `ours`/`theirs`: the groupings, each either a list of groups (iterables of statement
    indices; groups may overlap) or, the form used before 2026-12-20 (#632), a {statement index: group id} map.
    `labels`: {statement index: set of sheet rules} (only labelled statements count). A pair is right if the two
    statements share a sheet rule. With a list of groups, a pair counts once if the two statements share at least
    one group, so overlapping groupings (V0, V1) keep every co-grouped pair. The map form gives each statement
    one group only (#632: it lost the pairs of overlapping groupings) and is kept for the older records.
    Returns right/wrong counts of ours and theirs, and ours' new wrong pairs and lost right pairs against theirs."""
    def pairs(grouping):
        if isinstance(grouping, dict):
            by = collections.defaultdict(list)
            for i, k in grouping.items():
                by[k].append(i)
            grouping = by.values()
        return {tuple(sorted(p)) for g in grouping
                for p in itertools.combinations(sorted({i for i in g if i in labels}), 2)}
    ok = lambda p: bool(labels[p[0]] & labels[p[1]])
    po, pt = pairs(ours), pairs(theirs)
    return {'right': sum(map(ok, po)), 'wrong': sum(not ok(p) for p in po),
            'their_right': sum(map(ok, pt)), 'their_wrong': sum(not ok(p) for p in pt),
            'new_wrong': sum(not ok(p) for p in po - pt), 'lost_right': sum(ok(p) for p in pt - po),
            'gained_right': sum(ok(p) for p in po - pt), 'removed_wrong': sum(not ok(p) for p in pt - po)}


def singletons(groups, setup=frozenset()):
    """One-statement displayed groups (the setup group excluded)."""
    return sum(1 for g in groups if len(g) == 1 and frozenset(g) != setup)


def closest(rows, n_pool, scope):
    """Experiment 1: per targeted change, the closest valid intervention (smallest exactness, then collateral).
    scope 'pool' keeps rows with group < n_pool; 'pool+groups' keeps all."""
    best = {}
    for r in rows:
        if not r['valid'] or r['empty'] or not r['changes']:
            continue
        if scope == 'pool' and r['group'] >= n_pool:
            continue
        for cid, agree in r['changes_by_ref'].items():
            ab = (agree or {}).get('ablation')
            if ab is None:
                continue
            key = (ab['exactness'], ab['collateral'])
            if cid not in best or key < best[cid]:
                best[cid] = key
    return best


def compare_closest(ours, theirs):
    """Wins/ties/losses of ours by exactness, a missing valid intervention being worse than any value."""
    w = t = l = 0
    for c in sorted(set(ours) | set(theirs)):
        a = (1, 0) if c not in ours else (0, ours[c][0])
        b = (1, 0) if c not in theirs else (0, theirs[c][0])
        w += a < b
        l += a > b
        t += a == b
    return w, t, l


def verdict(parts):
    """`parts`: {part name: (wins, losses)} for one game and one opponent (absent parts omitted).
    'strictly better' if no part loses and one wins; 'equal' if none wins or loses; 'loses' if any part loses."""
    losses = {k: v[1] for k, v in parts.items() if v[1]}
    wins = {k: v[0] for k, v in parts.items() if v[0]}
    if losses:
        return 'loses', losses, wins
    return ('strictly better' if wins else 'equal'), losses, wins


def pair_net(pc):
    """The pair check by net totals: (1, 0) if V2.3 has at least as many right pairs and at most as many wrong
    pairs (and is not identical), (0, 1) for the reverse, else (0, 0)."""
    same = (pc['right'], pc['wrong']) == (pc['their_right'], pc['their_wrong'])
    win = pc['right'] >= pc['their_right'] and pc['wrong'] <= pc['their_wrong'] and not same
    loss = pc['right'] <= pc['their_right'] and pc['wrong'] >= pc['their_wrong'] and not same
    return (int(win), int(loss))


# ---- reading the run --------------------------------------------------------

def _load(path):
    with open(path) as handle:
        return json.load(handle)


def removal_versions(game):
    """The versions with a removal check of `game`: all but the one whose removals never ended there (run_check.NEVER_ENDED)."""
    from lgref.bench import run_check
    return collections.OrderedDict((n, m) for n, m in VERSIONS.items() if m != run_check.NEVER_ENDED.get(game))


def display_record(out, game):
    """One removal-check record for the game: the rows of its versions' records; their setups must agree."""
    rows, setup = [], None
    for m in [A] + list(removal_versions(game).values()):
        r = _load(os.path.join(out, 'disp_%s_%s.json' % (game, m)))
        s = r['setup'][game]
        if setup is None:
            setup = s
        elif s['changes'] != setup['changes']:
            raise ValueError('reference changes differ between records of %s' % game)
        rows += [x for x in r['rows'] if x['game'] == game]
    return {'rows': rows, 'setup': {game: setup}}


def score_game(out, game, groupings, labels, setup_ids):
    from lgref.bench import v22_display as vd
    from lgref.bench import removal_touching as rt
    res = {'game': game, 'version': A}
    measured = game not in vd.NO_REMOVAL_GAMES
    if not measured:
        # #644: no removal check, so no removal, #551 or validity record is read. The verdict's parts are
        # invariance (against every version: inv_versions) and one-statement groups; the removal part neither
        # wins nor loses.
        res.update(removal_measured=False, n_rules=None, validity=None, removal=None, egc=None)
    else:
        _removal_scores(res, out, game, rt, vd)
    _other_scores(res, out, game, groupings, labels, setup_ids)
    return res


def _removal_scores(res, out, game, rt, vd):
    """The removal check's rows, validity and #551 records of a game that has a removal check."""
    statements, versions = rt.rule_statements(game), removal_versions(game)
    rec = display_record(out, game)
    res['n_rules'] = len(vd.rules_of(rec, [game]))
    res['validity'] = {name: vd.validity_by_game(rec, m, 'ownership')[0].get(game)
                       for name, m in [('V2.3', A)] + list(versions.items())}
    res['removal'] = {}
    for name, m in versions.items():
        res['removal'][name] = {}
        for meas in ('touching', 'touching_cov', 'jaccard', 'edit_jaccard', 'db'):
            d = rt.score(rec, A, m, game, meas, statements)
            res['removal'][name][meas] = (d['wins'], d['ties'], d['losses'], d['none'])
        d = rt.score(rec, A, m, game, 'working_first', statements, sizes=SIZES.get(game))
        res['removal'][name]['working_first'] = (d['wins'], d['ties'], d['losses'], d['none'])
    if len(versions) < len(VERSIONS):                       # the equal-count check needs every version
        res['egc'] = None
        return
    egc = _load(os.path.join(out, 'egc_%s.json' % game))
    res['egc'] = {'k': egc['setup'][game]['k'], 'counts': egc['setup'][game].get('counts'), 'scores': {}}
    for name, m in VERSIONS.items():
        res['egc']['scores'][name] = {}
        for label, a, b in (('K1', '%s|%s' % (A, m), '%s|%s' % (m, A)), ('K2', A + '@min', m + '@min')):
            for meas in ('working_first', 'touching', 'touching_cov', 'db'):
                d = rt.score(egc, a, b, game, meas, statements, sizes=SIZES.get(game))
                res['egc']['scores'][name][label + ' ' + meas] = (d['wins'], d['ties'], d['losses'], d['none'])


def _other_scores(res, out, game, groupings, labels, setup_ids):
    """Invariance, pairs, one-statement groups, Experiment 1 and the verdict."""
    measured = res.get('removal_measured', True)
    # invariance
    inv = _load(os.path.join(out, 'inv_%s.json' % game))['rows']
    per = collections.defaultdict(list)
    for r in inv:
        if r.get('game', game) != game:
            continue
        per[(r['method'], r['rewrite'])].append(r['f1'])
    res['invariance'] = {}
    rewrites = sorted({rw for (_m, rw) in per})
    compared = inv_versions(game)
    for name in compared:
        m = VERSIONS[name]
        missing = [rw for rw in rewrites if (m, rw) not in per or (A, rw) not in per]
        if not rewrites or missing:                   # a missing record is refused, never read as noise
            raise ValueError('invariance record of %s lacks rows of %s (%s) or V2.3 on: %s'
                             % (game, name, m, ', '.join(missing) or 'every rewrite'))
        cells = {rw: classify_cell(per[(A, rw)], per[(m, rw)]) for rw in rewrites}
        res['invariance'][name] = {
            'better': sum(v == 'better' for v in cells.values()), 'worse': sum(v == 'worse' for v in cells.values()),
            'noise': sum(v == 'noise' for v in cells.values()),
            'worse_cells': {rw: (round(st.mean(per[(A, rw)]), 4), round(st.mean(per[(m, rw)]), 4))
                            for rw, v in cells.items() if v == 'worse'}}
    res['invariance_means'] = {
        fam: {name: round(st.mean(st.mean(per[(m, rw)]) for rw in rws if (m, rw) in per), 4)
              for name, m in [('V2.3', A)] + [(n, VERSIONS[n]) for n in compared]}
        for fam, rws in FAMILIES.items()}
    # pair check and singletons
    idx = lambda s: int(s.split('#')[1])
    groups = {m: [[idx(s) for s in g] for g in groupings[m].groups] for m in groupings}
    res['pairs'] = {name: pair_check(groups[A], groups[m], labels) for name, m in VERSIONS.items()}
    # The count before #632 (each statement in its last group only), kept beside the corrected one.
    assign = {m: {idx(s): k for k, g in enumerate(groupings[m].groups) for s in g} for m in groupings}
    res['pairs_last_group'] = {name: pair_check(assign[A], assign[m], labels) for name, m in VERSIONS.items()}
    res['singletons'] = {name: singletons(groupings[m].groups, setup_ids.get(m, frozenset()))
                         for name, m in [('V2.3', A)] + list(VERSIONS.items())}
    # Experiment 1
    if game in EXP1_GAMES:
        res['exp1'] = {}
        mine = {}
        for name, m in [('V2.3', A)] + [(n, VERSIONS[n]) for n in EXP1_VERSIONS]:
            r = _load(os.path.join(out, 'exp1_%s_%s.json' % (game, m)))
            rows = [x for x in r['rows'] if x['game'] == game and x['method'] == m]
            n_pool = (getattr(groupings[m], 'info', None) or {}).get('n_pool', math.inf)
            mine[name] = {sc_: closest(rows, n_pool, sc_) for sc_ in ('pool', 'pool+groups')}
        res['exp1_closest'] = {n: {s: {c: v for c, v in sorted(d.items())} for s, d in v.items()}
                               for n, v in mine.items()}
        for name in EXP1_VERSIONS:
            res['exp1'][name] = {s: compare_closest(mine['V2.3'][s], mine[name][s]) for s in ('pool', 'pool+groups')}
    # verdict per opponent
    res['verdict'] = {}
    for name in VERSIONS:
        parts = {}
        waits = measured and name not in res['removal']     # its removals never ended: no verdict against it
        if measured and not waits:
            p = res['removal'][name]['working_first']
            parts['removal (working_first)'] = (p[0], p[2])
        if name in res['invariance']:
            parts['invariance'] = (res['invariance'][name]['better'], res['invariance'][name]['worse'])
        s_ours, s_them = res['singletons']['V2.3'], res['singletons'][name]
        parts['singletons'] = (int(s_ours < s_them), max(0, s_ours - s_them))
        v, losses, wins = verdict(parts) if not waits else ('pending', {}, {})
        # Side results (#638): not part of the verdict.
        pc = res['pairs'][name]
        strict = (int(pc['gained_right'] + pc['removed_wrong'] > 0), pc['new_wrong'] + pc['lost_right'])
        net = pair_net(pc)
        side = {'pairs': net if name in NET_PAIR_VERSIONS else strict,
                'pairs_reading': 'net' if name in NET_PAIR_VERSIONS else 'strict',
                'pairs strict': strict, 'pairs net': net}
        if 'exp1' in res and name in res['exp1']:
            e = res['exp1'][name]
            side['Experiment 1'] = (e['pool'][0] + e['pool+groups'][0], e['pool'][2] + e['pool+groups'][2])
        # The verdict as scored before #638 (touching, pairs strict, Experiment 1 in the verdict) and its
        # net-pairs variation, kept for comparison.
        old = {'pairs': strict, 'singletons': parts['singletons']}
        if measured and not waits:
            old['removal (touching)'] = (res['removal'][name]['touching'][0], res['removal'][name]['touching'][2])
        if 'invariance' in parts:
            old['invariance'] = parts['invariance']
        if 'Experiment 1' in side:
            old['Experiment 1'] = side['Experiment 1']
        v615, losses615, _w = verdict(old) if not waits else ('pending', {}, {})
        v615n, losses615n, _w = verdict(dict(old, pairs=net)) if not waits else ('pending', {}, {})
        res['verdict'][name] = {'verdict': v, 'losses': losses, 'wins': wins, 'parts': parts, 'side': side,
                                'verdict_615': v615, 'losses_615': losses615,
                                'net_pairs_verdict_615': v615n, 'net_pairs_losses_615': losses615n}


def _option(argv, name):
    if name not in argv:
        return None, argv
    i = argv.index(name)
    return argv[i + 1], argv[:i] + argv[i + 2:]


def main(argv=None):
    global A, VERSIONS, INV_VERSIONS, EXP1_VERSIONS, EXP1_GAMES
    argv = sys.argv[1:] if argv is None else argv
    version, argv = _option(argv, '--version')
    split, argv = _option(argv, '--split')
    A, VERSIONS, INV_VERSIONS, EXP1_VERSIONS, games, EXP1_GAMES = configure(split or 'dev', version)
    sizes, argv = _option(argv, '--sizes')
    if sizes:
        SIZES.update(_load(sizes))
    check = '--unchecked' not in argv         # only to make again what was scored before the check existed
    pending, waiting = '--pending' in argv, {}    # a game whose only fault is missing records is left out and named
    argv = [a for a in argv if a not in ('--unchecked', '--pending')]
    out, result = argv[0], argv[1]
    games = argv[2].split(',') if len(argv) > 2 else games
    sys.path[:0] = ['.', 'src']
    from lgref.bench import annotation, run_check
    from lgref.bench import experiments as ex
    os.makedirs(result, exist_ok=True)
    scores = {}
    for game in games:
        nodes = ex._nodes(game)
        groupings = {m: ex.grouping_for(m, nodes, 0) for m in [A] + list(VERSIONS.values())}
        setup_ids = {m: frozenset((getattr(g, 'info', None) or {}).get('setup') or ()) for m, g in groupings.items()}
        labels = {r['index']: set(r['rules']) for r in annotation.reference(game).rows if r['rules']}
        if check:
            wrong = run_check.problems(
                out, game, A, tuple(VERSIONS.values()), [VERSIONS[n] for n in inv_versions(game)], groupings, nodes,
                [r for names in FAMILIES.values() for r in names],
                [A] + [VERSIONS[n] for n in EXP1_VERSIONS] if game in EXP1_GAMES else ())
            if pending and wrong and all(w.endswith(': no record') for w in wrong):
                waiting[game] = wrong
                sys.stdout.write('%s: PENDING (%d records missing)\n' % (game, len(wrong)))
                continue
            if wrong:
                raise SystemExit('%s is not scored:\n  %s' % (game, '\n  '.join(wrong)))
        scores[game] = score_game(out, game, groupings, labels, setup_ids)
        sys.stdout.write('%s: %s\n' % (game, {n: v['verdict'] for n, v in scores[game]['verdict'].items()}))
        sys.stdout.flush()
    with open(os.path.join(result, 'final_scores.json'), 'w') as handle:
        json.dump(scores, handle, indent=1, sort_keys=True, default=list)
    with open(os.path.join(result, 'final_tables.md'), 'w') as handle:
        handle.write(tables(scores, list(VERSIONS)))
        for game, wrong in waiting.items():
            handle.write('\nPENDING, not scored: %s (%s)\n' % (game, '; '.join(wrong)))
    with open(os.path.join(result, 'pending.json'), 'w') as handle:
        json.dump(waiting, handle, indent=1, sort_keys=True)
    return 0


def _wtl(x):
    return '%d/%d/%d' % tuple(x[:3])


NOT_MEASURED = 'not measured'
PENDING = 'pending'
WORDS = {'strictly better': 'better', 'equal': 'equal', 'loses': 'LOSES', 'pending': PENDING}


def _measured(score):
    return score.get('removal_measured', True)


def _unmeasured_note(games, s):
    """The footnote under a removal, #551 or validity table when a game has no removal check (#644); none
    otherwise, so tables of runs where every game has one are unchanged."""
    late = [g for g in games if _measured(s[g]) and set(s[g]['removal']) < set(s[g]['verdict'])]
    late = ['\n%s: %s. The removals of %s never ended there; its cells and the #551 check of the game are left out of the totals.' % (
        PENDING, g, ', '.join(n for n in s[g]['verdict'] if n not in s[g]['removal'])) for g in late]
    none = [g for g in games if not _measured(s[g])]
    if not none:
        return late
    return late + ['\n%s: %s, no removal check (#644, user decision 2026-12-21), so no removal, #551 or validity '
            'record; left out of the totals.' % (NOT_MEASURED, ', '.join(none))]


def tables(s, names):
    """Markdown tables of a final_scores dict (the verdict, every removal measure, #551, invariance, pairs,
    one-statement groups, validity, Experiment 1). A game with no removal check (#644) shows 'not measured' in
    the removal, #551 and validity cells, is left out of their totals, and has a line under the verdict."""
    games = list(s)
    counted = [g for g in games if _measured(s[g])]
    out = ['## Verdict per game (parts: removal check by working_first, invariance, one-statement groups)\n',
           '| game | ' + ' | '.join(names) + ' |', '|---|' + '---|' * len(names)]
    for g in games:
        cells = []
        for n in names:
            v = s[g]['verdict'][n]
            c = WORDS[v['verdict']]
            if v['losses']:
                c += ' (' + ', '.join('%s %d' % kv for kv in sorted(v['losses'].items())) + ')'
            cells.append(c)
        out.append('| %s | %s |' % (g, ' | '.join(cells)))
    for g in games:
        if not _measured(s[g]):
            out.append('\n%s: removal check not measured (#644); its verdict is decided by invariance (against %s) '
                       'and one-statement groups only, and the removal part neither wins nor loses.'
                       % (g, ', '.join(s[g]['invariance']) or 'no version'))
    if all('verdict_615' in s[g]['verdict'][n] for g in games for n in names):
        out += ['\n## Verdict as scored before #638 (touching, strict pairs, Experiment 1 in the verdict)\n',
                '| game | ' + ' | '.join(names) + ' |', '|---|' + '---|' * len(names)]
        for g in games:
            out.append('| %s | %s |' % (g, ' | '.join(
                WORDS[s[g]['verdict'][n]['verdict_615']]
                for n in names)))
    for meas, title in (('working_first', 'working_first (main)'), ('touching', 'touching (variation; main before #638)'),
                        ('touching_cov', 'touching_cov (variation)'),
                        ('db', 'D(b) (reference)'), ('jaccard', 'jaccard'), ('edit_jaccard', 'edit_jaccard')):
        out += ['\n## Removal check, %s: W/T/L (rules with no match on either side)\n' % title,
                '| game | ' + ' | '.join(names) + ' |', '|---|' + '---|' * len(names)]
        for g in games:
            if not _measured(s[g]):
                out.append('| %s | %s |' % (g, ' | '.join([NOT_MEASURED] * len(names))))
                continue
            out.append('| %s | %s |' % (g, ' | '.join('%s (%d)' % (_wtl(s[g]['removal'][n][meas]), s[g]['removal'][n][meas][3]) if n in s[g]['removal'] else PENDING
                                                    for n in names)))
        tot = [[sum(s[g]['removal'][n][meas][i] for g in counted if n in s[g]['removal']) for i in range(4)] for n in names]
        out.append('| **total** | %s |' % ' | '.join('%s (%d)' % (_wtl(t), t[3]) for t in tot))
        out += _unmeasured_note(games, s)
    for key, title in (('K1 working_first', '#551 K1 pairwise, working_first (side result)'),
                       ('K1 touching', '#551 K1 pairwise, touching'), ('K2 touching', '#551 K2 smallest, touching'),
                       ('K1 touching_cov', '#551 K1, touching_cov'), ('K1 db', '#551 K1, D(b) (reference)')):
        out += ['\n## %s: W/T/L (no match on either side)\n' % title,
                '| game | ' + ' | '.join(names) + ' |', '|---|' + '---|' * len(names)]
        for g in games:
            if not _measured(s[g]):
                out.append('| %s | %s |' % (g, ' | '.join([NOT_MEASURED] * len(names))))
                continue
            if not s[g]['egc']:
                out.append('| %s | %s |' % (g, ' | '.join([PENDING] * len(names))))
                continue
            out.append('| %s | %s |' % (g, ' | '.join('%s (%d)' % (_wtl(s[g]['egc']['scores'][n][key]), s[g]['egc']['scores'][n][key][3])
                                                    for n in names)))
        tot = [[sum(s[g]['egc']['scores'][n][key][i] for g in counted if s[g]['egc']) for i in range(4)] for n in names]
        out.append('| **total** | %s |' % ' | '.join('%s (%d)' % (_wtl(t), t[3]) for t in tot))
        out += _unmeasured_note(games, s)
    seen = {n for g in games for n in s[g]['invariance']}
    inv_names = [n for n in names if n in seen] + sorted(seen - set(names))
    out += ['\n## Invariance (17 rewrites, 5 seeds): better / noise / worse cells, and the worse cells\n',
            '| game | ' + ' | '.join('vs ' + n for n in inv_names) + ' | worse cells |', '|---|' + '---|' * (len(inv_names) + 1)]
    for g in games:
        i = s[g]['invariance']
        worse = '; '.join('%s: %s' % (n, ', '.join('%s %.4f vs %.4f' % (rw, a, b) for rw, (a, b) in sorted(i[n]['worse_cells'].items())))
                          for n in inv_names if n in i and i[n]['worse_cells'])
        out.append('| %s | %s | %s |' % (g, ' | '.join('%d/%d/%d' % (i[n]['better'], i[n]['noise'], i[n]['worse']) if n in i else '-'
                                                     for n in inv_names), worse or '-'))
    extra = [g for g in games if not _measured(s[g]) and set(s[g]['invariance']) & set(INV_EXTRA_NO_REMOVAL)]
    if extra:
        out.append('\n%s: no removal check (#644), so V2.3 is also compared by invariance with %s (user decision '
                   '2026-12-22); without it, its verdict against them would rest on one-statement groups alone. '
                   '"-": not compared.' % (', '.join(extra), ', '.join(
                       n for n in INV_EXTRA_NO_REMOVAL if any(n in s[g]['invariance'] for g in extra))))
    out += ['\n## Pair check: new wrong / lost right (their right/wrong); V2.3 right/wrong in the second column\n',
            '| game | V2.3 | ' + ' | '.join(names) + ' |', '|---|---|' + '---|' * len(names)]
    for g in games:
        p = s[g]['pairs']
        any_ = p[names[0]]
        out.append('| %s | %d/%d | %s |' % (g, any_['right'], any_['wrong'], ' | '.join(
            '%d/%d (%d/%d)' % (p[n]['new_wrong'], p[n]['lost_right'], p[n]['their_right'], p[n]['their_wrong']) for n in names)))
    if all('pairs_last_group' in s[g] for g in games):
        out += ['\n## Pair check as counted before #632 (each statement in its last group only; V0 and V1 overlap)\n',
                '| game | V2.3 | ' + ' | '.join(names) + ' |', '|---|---|' + '---|' * len(names)]
        for g in games:
            p = s[g]['pairs_last_group']
            any_ = p[names[0]]
            out.append('| %s | %d/%d | %s |' % (g, any_['right'], any_['wrong'], ' | '.join(
                '%d/%d (%d/%d)' % (p[n]['new_wrong'], p[n]['lost_right'], p[n]['their_right'], p[n]['their_wrong'])
                for n in names)))
    out += ['\n## One-statement groups and validity (valid / displayed groups)\n',
            '| game | ' + ' | '.join(['V2.3'] + names) + ' |', '|---|' + '---|' * (len(names) + 1)]
    for g in games:
        if not _measured(s[g]):
            out.append('| %s | %s |' % (g, ' | '.join('%d; %s' % (s[g]['singletons'][n], NOT_MEASURED)
                                                    for n in ['V2.3'] + names)))
            continue
        out.append('| %s | %s |' % (g, ' | '.join('%d; %s' % (s[g]['singletons'][n], '%d/%d' % tuple(s[g]['validity'][n]) if s[g]['validity'].get(n) else '-')
                                                for n in ['V2.3'] + names)))
    out += _unmeasured_note(games, s)
    exp = [n for n in names if any(n in s[g].get('exp1', {}) for g in games)]
    out += ['\n## Experiment 1 primary: W/T/L by exactness, pool | pool + displayed groups\n',
            '| game | ' + ' | '.join(exp) + ' |', '|---|' + '---|' * len(exp)]
    for g in games:
        if 'exp1' in s[g]:
            out.append('| %s | %s |' % (g, ' | '.join('%s \\| %s' % (_wtl(s[g]['exp1'][n]['pool']), _wtl(s[g]['exp1'][n]['pool+groups']))
                                                    for n in exp)))
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    sys.exit(main())
