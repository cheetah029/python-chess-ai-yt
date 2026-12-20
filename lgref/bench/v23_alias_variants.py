"""The V2.3 alias candidates against frozen V2.2 (#532, amendments
4-6 of lgref-v23-declaration.md): the evidence the user chooses on.

    python -m lgref.bench.v23_alias_variants structure      # run files
    python -m lgref.bench.v23_alias_variants print \\
        > docs/paper-a/results-v23-alias-variants.md

Run files (docs/paper-a/runs/):
  v23_alias_consistency_dev.json.gz  Experiment 4 rows: V2.2 and every
                                     candidate, 16 rewrites, 8 dev games
  v23_alias_structure_dev.json       each method's groups and counts on
                                     the ORIGINAL dev games
  v23_alias_removal_dev.json.gz      displayed-group removals of the
                                     candidates' changed games
"""

import collections
import gzip
import json
import os
import statistics
import sys

from lgref.bench import removal_touching
from lgref.bench import rewrites

RUNS = os.path.join(os.path.dirname(__file__), '..', '..', 'docs',
                    'paper-a', 'runs')
BASE = 'lgref_v22'
CANDIDATES = (('lgref_v23_r4', 'r4, full A'),
              ('lgref_v23_r5', 'r5, full A + safeguard'),
              ('lgref_v23_r4n', 'r4n, narrow A'),
              ('lgref_v23_r6k', 'r6k, keyword-only A'),
              ('lgref_v23_r7a', 'r7a, r4 + fluent flow'),
              ('lgref_v23_r7b', 'r7b, r5 + fluent flow'),
              ('lgref_v23_r7c', 'r7c, r4n + fluent flow'),
              ('lgref_v23_r7d', 'r7d, r6k + fluent flow'),
              ('lgref_v23_c1', 'c1, r7a + ending-condition aliases kept'),
              ('lgref_v23_c2', 'c2, r7a + shared-helper aliases kept'),
              ('lgref_v23_c3', 'c3, r7a + both kept'),
              ('lgref_v23_c3f', 'c3f, c3 + F1 + F2'))
LABEL = dict(CANDIDATES + ((BASE, 'V2.2'),))
GAMES = ('tictactoe', 'nim', 'corridor', 'breakthrough5', 'othello4',
         'dropthree', 'montyhall', 'homestead')
FAMILIES = (('old six', rewrites.REWRITES),
            ('new five', rewrites.REPRESENTATION_REWRITES),
            ('development rewordings', ('case_split', 'unfold_cases',
                                        'implied_legal', 'keyword_reads',
                                        'share_condition')),
            ('guarded successor', rewrites.GUARDED_REWRITES))


def _read(name, runs=RUNS):
    path = os.path.join(runs, name)
    opener = gzip.open if name.endswith('.gz') else open
    with opener(path, 'rt') as handle:
        return json.load(handle)


# ---- run files --------------------------------------------------------------

def structure_record():
    """Each method's grouping of every ORIGINAL dev game, with the counts
    and the invariants the strictly-better rule reads."""
    from lgref.bench import annotation, catalog, methods, metrics
    from lgref.bench import v22_results as vr
    from lgref.bench.experiments import commit
    from lgref.bench.v21_results import counts
    from lgref.identify.clauses import load
    out = {'commit': commit(), 'games': {}}
    for game in GAMES:
        nodes = load(catalog.game_path(game))
        ids = [n.node_id for n in nodes]
        sheet = annotation.reference(game)
        row = {}
        for method in (BASE,) + tuple(m for m, _l in CANDIDATES):
            grouping = methods.run(method, nodes, seed=0)
            member = grouping.membership()
            i1, i3, i4 = _invariants(method, nodes)
            row[method] = {
                'groups': sorted(sorted(g) for g in grouping.groups),
                'counts': counts(grouping),
                'exactly_one': all(len(member[n]) == 1 for n in ids),
                'purity': vr.purity(grouping, sheet),
                'bcubed': metrics.score_grouping(grouping, sheet, ids)['f1'],
                'i1': i1, 'i3': i3, 'i4': i4,
                'kept_aliases': grouping.info.get('kept_aliases'),
                'set_aside': grouping.info.get('set_aside', [])}
        out['games'][game] = row
    return out


def _invariants(method, nodes):
    """(I1, I3, I4) of the rule level as V2.2's snapshot computes them,
    on the statements the method actually groups (view, set-asides
    left out)."""
    from lgref.bench import v22_results as vr
    from lgref.identify import v2, v23
    rules = {'lgref_v22': None, 'lgref_v23_r4': v23.RULES_R4,
             'lgref_v23_r5': v23.RULES_R4, 'lgref_v23_r4n': v23.RULES_R4N,
             'lgref_v23_r6k': v23.RULES_R6K, 'lgref_v23_r7a': v23.RULES_R7A,
             'lgref_v23_r7b': v23.RULES_R7A, 'lgref_v23_r7c': v23.RULES_R7C,
             'lgref_v23_r7d': v23.RULES_R7D, 'lgref_v23_c1': v23.RULES_C1,
             'lgref_v23_c2': v23.RULES_C2,
             'lgref_v23_c3': v23.RULES_C3,
             'lgref_v23_c3f': v23.RULES_C3F}[method]
    keep = nodes
    if rules is not None:
        kept = ()
        if method in ('lgref_v23_r5', 'lgref_v23_r7b'):
            from lgref.bench import methods
            kept = methods.run(method, nodes,
                               seed=0).info.get('kept_aliases') or ()
        view, _views, aside = v23.analyse(nodes, rules, with_twins=True,
                                          keep_aliases=kept)
        keep = [n for n in view if n.index not in aside]
    result = v2.identify(keep, seed=0, keyed=True, overlap=False,
                         consumer=True, tie_keys='structure',
                         secondary=True, majority='alone', round5=True,
                         pure_only=True, round6=True,
                         connected=bool(rules and 'connected' in rules))
    adjacency = None
    if rules and 'connected' in rules:       # amendment 9 (F1): the level
        graph = v2.ClauseGraph(keep)         # C11' received was split
        adjacency = {n.node_id: set(graph.neighbours(n.node_id))
                     for n in keep}
    keyed = v2.key_level(result.communities, result.setup, result.keyed,
                         adjacency)
    placed, _moves = v2.consumer_place(keyed, result.setup, result.keyed,
                                       keep, majority=False)
    linked = v2.action_linked(keep)
    exempt = {n.node_id for n in keep
              if n.head_kind not in v2._NOT_DEFINITIONS
              and n.head_predicate and n.head_predicate not in linked}
    return vr.invariants(result, keep, placed, exempt)


# ---- the comparison ---------------------------------------------------

def _consistency(runs=RUNS):
    per = collections.defaultdict(list)
    for row in _read('v23_alias_consistency_dev.json.gz', runs)['rows']:
        per[(row['method'], row['game'], row['rewrite'])].append(row['f1'])
    return per


def _mean(xs):
    return statistics.mean(xs) if xs else float('nan')


def consistency_table(per):
    lines = ['| method | ' + ' | '.join(f for f, _n in FAMILIES) + ' |',
             '|---|' + '---|' * len(FAMILIES)]
    for method in (BASE,) + tuple(m for m, _l in CANDIDATES):
        cells = []
        for _f, names in FAMILIES:
            cells.append(_mean([_mean([_mean(per[(method, g, n)])
                                       for g in GAMES]) for n in names]))
        lines.append('| {} | '.format(LABEL[method])
                     + ' | '.join('{:.3f}'.format(c) for c in cells) + ' |')
    return '\n'.join(lines)


def per_rewrite_table(per):
    names = [n for _f, ns in FAMILIES for n in ns]
    lines = ['| method | ' + ' | '.join(names) + ' |',
             '|---|' + '---|' * len(names)]
    for method in (BASE,) + tuple(m for m, _l in CANDIDATES):
        lines.append('| {} | '.format(LABEL[method]) + ' | '.join(
            '{:.3f}'.format(_mean([_mean(per[(method, g, n)])
                                   for g in GAMES])) for n in names) + ' |')
    return '\n'.join(lines)


def clearly_worse(per, method):
    """[(game, rewrite, base mean, method mean)] where the method's best
    seed is below V2.2's worst seed (outside V2.2's seed range)."""
    out = []
    for game in GAMES:
        for _f, names in FAMILIES:
            for name in names:
                a, b = per[(BASE, game, name)], per[(method, game, name)]
                if a and b and max(b) < min(a) - 1e-12:
                    out.append((game, name, _mean(a), _mean(b)))
    return out


def clearly_better(per, method):
    out = []
    for game in GAMES:
        for _f, names in FAMILIES:
            for name in names:
                a, b = per[(BASE, game, name)], per[(method, game, name)]
                if a and b and min(b) > max(a) + 1e-12:
                    out.append((game, name))
    return out


def coverage_d(record, a, b, game):
    """The removal check's coverage correction (amendment 9; finish plan
    1.3 revised): per reference rule, the two methods' closest valid
    removals (D(b)'s) are compared first by the share of the rule's
    statements (its reference sheet) the removal touches, higher wins;
    equal coverage falls back to D(b)'s exactness comparison.
    (wins, ties, losses) of `a`."""
    import collections as _c
    from lgref.bench import annotation
    from lgref.bench import v22_display as vd
    rules = _c.defaultdict(set)
    for index, names in annotation.reference(game).membership().items():
        for name in names:
            rules[name].add(index)
    value = dict((m[0], m[2]) for m in vd.METRICS)['exact']
    ca = vd.closest_by_rule(record, a, 'ownership')
    cb = vd.closest_by_rule(record, b, 'ownership')
    wins = ties = losses = 0
    for key in sorted(set(ca) & set(cb)):
        if key[0] != game:
            continue
        st = rules[key[1]]
        xa = len(set(ca[key][0]['touched'] or ()) & st) / float(len(st))
        xb = len(set(cb[key][0]['touched'] or ()) & st) / float(len(st))
        o = (1 if xa > xb else -1) if xa != xb else vd.outcome(
            value(ca[key][1]), value(cb[key][1]))
        wins += o == 1
        ties += o == 0
        losses += o == -1
    return wins, ties, losses


def removal(structure, runs=RUNS):
    """{(method, game): (vs V2.2 w/t/l, vs V2.1 w/t/l, valid V2.3, valid
    V2.2)} for the games whose groups differ from V2.2's. A candidate
    whose groups equal another method's in the removal record is scored
    on that method's rows."""
    from lgref.bench import v22_display as vd
    record = _read('v23_alias_removal_dev.json.gz', runs)
    measured = sorted({r['method'] for r in record['rows']})
    out = {}
    for method, _l in CANDIDATES:
        for game in GAMES:
            row = structure['games'][game]
            if row[method]['groups'] == row[BASE]['groups']:
                continue
            have = {r['method'] for r in record['rows'] if r['game'] == game}
            source = next((m for m in measured if m in row and m in have
                           and row[m]['groups'] == row[method]['groups']),
                          None)
            if source is None:
                out[(method, game)] = None
                continue
            sub = dict(record, rows=[r for r in record['rows']
                                     if r['game'] == game])
            a = vd.d_b(sub, source, BASE, 'ownership', games=[game])
            b = vd.d_b(sub, source, 'lgref_v21_ra', 'ownership',
                       games=[game])
            out[(method, game)] = (
                (a['wins'], a['ties'], a['losses']),
                (b['wins'], b['ties'], b['losses']),
                vd.validity_by_game(sub, source, 'ownership')[0].get(game),
                vd.validity_by_game(sub, BASE, 'ownership')[0].get(game),
                coverage_d(sub, source, BASE, game),
                coverage_d(sub, source, 'lgref_v21_ra', game))
    return out


def structure_table(structure):
    lines = ['| game | method | groups changed | groups | one-statement '
             '| ungrouped | merged rules (I3 and I4 fail) | purity | BCubed |',
             '|---|---|---|---|---|---|---|---|---|']
    for game in GAMES:
        row = structure['games'][game]
        for method in (BASE,) + tuple(m for m, _l in CANDIDATES):
            r = row[method]
            changed = '' if method == BASE else (
                'yes' if r['groups'] != row[BASE]['groups'] else 'no')
            lines.append('| {} | {} | {} | {} | {} | {} | {} | {:.3f} | '
                         '{:.3f} |'.format(
                             game, LABEL[method], changed,
                             r['counts']['groups'],
                             r['counts']['singletons'],
                             r['counts']['in_no_group'],
                             'no' if r['i3'] and r['i4'] else 'yes',
                             r['purity'] if r['purity'] is not None else 0,
                             r['bcubed']))
    return '\n'.join(lines)


def verdicts(per, structure, rem):
    """{method: (passes, [reasons])} by the strictly-better rule."""
    out = {}
    for method, _l in CANDIDATES:
        reasons = []
        for game, name, a, b in clearly_worse(per, method):
            reasons.append('consistency clearly worse: {} {} {:.3f} -> '
                           '{:.3f}'.format(game, name, a, b))
        for game in GAMES:
            base = structure['games'][game][BASE]
            got = structure['games'][game][method]
            if got['counts']['singletons'] > base['counts']['singletons']:
                reasons.append('{}: one-statement groups {} -> {}'.format(
                    game, base['counts']['singletons'],
                    got['counts']['singletons']))
            if got['counts']['in_no_group'] > base['counts']['in_no_group']:
                reasons.append('{}: ungrouped statements'.format(game))
            if (base['i3'] and base['i4']) and not (got['i3'] and got['i4']):
                reasons.append('{}: merged rules (I3/I4)'.format(game))
            r = rem.get((method, game))
            if r is not None and r[0][2] > r[0][0]:
                reasons.append('{}: removal check vs V2.2 {}/{}/{}'.format(
                    game, *r[0]))
        better = clearly_better(per, method)
        out[method] = (not reasons and bool(better), reasons, len(better))
    return out


HEADER = """# V2.3: the alias candidates against frozen V2.2 (#532)

The evidence the user chooses on. Each candidate is V2.3 amendments 1-3
(the value-flow reading, plumbing and copies set aside) plus one way of
reading one-condition aliases, and B (an implied `legal(R, M)` beside
the same `does(R, M)` not read): `lgref-v23-declaration.md`, amendments
4-6. The r7 rows add amendment 7 (the fluent-flow reading of a relation
`next(F)` passes the whole fluent into); the c rows are r7a plus
amendment 8, which keeps two kinds of alias as written: P1, an alias
whose callers (through chains of aliases) are all `terminal` or `goal`
statements; P2, an alias of a rule-defined relation another statement
also calls.

| candidate | aliases read through |
|---|---|
| r4, full A | every one-condition alias |
| r5, full A + safeguard | as r4, except an alias whose read-through \
leaves a caller alone in its group |
| r4n, narrow A | only aliases whose condition has no constant |
| r6k, keyword-only A | only aliases of `true`, `does` or `legal` |
| r7a-d | as r4, r5, r4n, r6k, with amendment 7 |
| c1 | as r7a, except P1 aliases |
| c2 | as r7a, except P2 aliases |
| c3 | as r7a, except P1 and P2 aliases |

**Measures (development games only).**
- Consistency (Experiment 4): 5 seeds, the six old rewrites, the five
  representation rewrites (#526) and the five development rewordings
  (PR #537's set, development data since 2026-12-08).
- Each original game's groups, one-statement groups, ungrouped
  statements, merged rules (V2.2's no-fusing invariants I3/I4), purity
  and BCubed (reference sheets: tie-break only).
- The removal check (ownership, both-valid rules) against V2.2 and V2.1
  on every original game whose groups change.

**Strictly better** (finish plan 1.3, revised): at least as good as
V2.2 on every measure and clearly better on one. Here "clearly worse" on
consistency means the candidate's best seed is below V2.2's worst seed
for that game and rewrite; on the removal check, more losses than wins
against V2.2.
"""


def royal_table(runs=RUNS):
    data = _read('v23_alias_royal_inspection.json', runs)
    lines = ['| description | method | approximate alignment | one-category '
             'groups | groups | largest | one-statement |',
             '|---|---|---|---|---|---|---|']
    for key in sorted(k for k in data if k != 'notes'):
        for method in (BASE,) + tuple(m for m, _l in CANDIDATES):
            r = data[key][method]
            lines.append('| {} statements | {} | {:.3f} | {} | {} | {} | {} |'
                         .format(key, LABEL[method], r['alignment'],
                                 r['one_category'], r['groups'],
                                 r['largest'], r['one_statement']))
    return '\n'.join(lines)


def exp1_table(runs=RUNS):
    """Experiment 1 on homestead: per targeted rule, the closest valid
    intervention (smallest exactness) for C3 and for V2.2's only homestead
    run (iteration 1, whose pool is V2.0's), pool-only and pool +
    displayed groups."""
    data = _read('v23_c3_exp1_summary_dev.json', runs)
    lines = ['| targeted rule | scope | C3 exactness / collateral / F1 | '
             'C3F | V2.2 (iteration 1) |',
             '|---|---|---|---|---|']

    def cell(x):
        if x is None:
            return 'no valid intervention'
        f1 = '-' if x['f1'] is None else '{:.3f}'.format(x['f1'])
        return '{} / {} / {}'.format(x['exactness'], x['collateral'], f1)
    for scope in ('pool', 'pool+groups'):
        a = data['c3']['closest'][scope]
        f = data['c3f']['closest'][scope]
        b = data['v22_i1']['closest'][scope]
        for rule in sorted(set(a) | set(b) | set(f)):
            lines.append('| {} | {} | {} | {} | {} |'.format(
                rule, scope, cell(a.get(rule)), cell(f.get(rule)),
                cell(b.get(rule))))
    return '\n'.join(lines)


def build(runs=RUNS):
    per = _consistency(runs)
    structure = _read('v23_alias_structure_dev.json', runs)
    rem = removal(structure, runs)
    verdict = verdicts(per, structure, rem)
    lines = [HEADER,
             '## Consistency, mean over the 8 development games\n',
             consistency_table(per) + '\n',
             '## Consistency per rewrite\n',
             per_rewrite_table(per) + '\n',
             '## The original development games\n',
             structure_table(structure) + '\n',
             '## Removal check where the groups change\n',
             '| candidate | game | vs V2.2 (w/t/l) | vs V2.1 (w/t/l) | '
             'valid removals / groups, candidate | V2.2 | coverage-corrected '
             'vs V2.2 | coverage-corrected vs V2.1 |',
             '|---|---|---|---|---|---|---|---|']
    for (method, game), r in sorted(rem.items()):
        if r is None:
            lines.append('| {} | {} | not measured (only C3 and C3F were '
                         'run on homestead) | | | | | |'.format(
                             LABEL[method], game))
            continue
        lines.append('| {} | {} | {} | {} | {} | {} | {} | {} |'.format(
            LABEL[method], game, '{} / {} / {}'.format(*r[0]),
            '{} / {} / {}'.format(*r[1]),
            '{} / {}'.format(*r[2]), '{} / {}'.format(*r[3]),
            '{} / {} / {}'.format(*r[4]), '{} / {} / {}'.format(*r[5])))
    lines += ['', '## Experiment 1 on homestead (pool metrics), C3\n',
              'C3\'s and C3F\'s pools differ from V2.0\'s on homestead, '
              'so their pool metrics are recomputed (C3F: '
              '`runs/v23_c3f_exp1_homestead_dev.json.gz`, at 85fc2f0). C3: '
              '(`runs/v23_c3_exp1_homestead_dev.json.gz`, 944 rows, at '
              '296d1ec; summary '
              '`runs/v23_c3_exp1_summary_dev.json`). Beside it, V2.2\'s only '
              'homestead Experiment 1 (`runs/v22c_exp1_homestead_dev.json`, '
              'iteration 1, pool = V2.0\'s). The removal check and '
              'Experiment 1 on homestead ran 56,321 s and 4,140 s of wall '
              'time, including about 5 h with the machine asleep; they are '
              'not compute times.\n',
              exp1_table(runs) + '\n']
    lines += ['', '## Royal Chess (inspection only, never a target)\n',
              'Three descriptions: 597 statements (dbdc238); the complete '
              '669 (5c75fbb, #533: every transition stated once as '
              '`after(F, ROLE, MOVE)`, and the repetition rule); 772 with '
              'the Tiny Endgame activation (#539 branch, caaec57, not '
              'merged). Scored against the inspection pages\' rough '
              'categories (`categorise_669.py`; on 772, a statement whose '
              'head relation is first defined in step 11 (10) is "Tiny '
              'endgame rule" ("Repetition rule"), whatever arguments the '
              'build threaded onto it; no statement is left '
              'uncategorised). The five `capture_turn(...)` facts are '
              'defined in step 11 and used by both the Tiny Endgame and the '
              'repetition rule (`irreversible`), so their category is a '
              'convention; their effect on alignment is at most 5 / 772. '
              '`runs/v23_alias_royal_inspection.json`.\n',
              royal_table(runs) + '\n']
    lines += ['', '## The strictly-better verdict\n',
              '| candidate | passes | clearly better cells | why not |',
              '|---|---|---|---|']
    for method, label in CANDIDATES:
        ok, reasons, better = verdict[method]
        lines.append('| {} | {} | {} | {} |'.format(
            label, 'yes' if ok else 'no', better,
            '; '.join(reasons) or '-'))
    return '\n'.join(lines) + '\n' + removal_touching.DB_NOTE


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] == 'structure':
        with open(os.path.join(RUNS, 'v23_alias_structure_dev.json'),
                  'w') as handle:
            json.dump(structure_record(), handle, indent=1, sort_keys=True)
        return
    sys.stdout.write(build())


if __name__ == '__main__':
    main()
