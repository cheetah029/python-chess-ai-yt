"""Grouping-version tables (#410; layout #446): one table per metric,
generated from the saved Paper A runs and never by hand.

    python -m lgref.bench.version_tables > \\
        docs/paper-a/grouping-version-tables.md

LAYOUT (the user's decision, 2026-11-28):

- one table per metric; rows are games, the development set and the test
  set apart, each with a total row;
- columns: LGREF's identification versions (`docs/lgref-versions.md`) by
  their representatives, with V2's budget-matched result and V0 re-drawn
  to V2's shapes beside them; then, separated, the labelled post-freeze
  variant and the comparison methods;
- superseded builds of a version (V2.0, superseded by V2.1; the user's
  decision, 2026-12-05, #485) are not in the main tables: the last
  appendix, "Superseded versions", gives their columns and comparison
  lines for each metric;
- each cell is that column's OWN value on that game;
- under each table, one comparison line per set: V2 - V1, as per-rule
  wins / ties / losses (count metrics) or a difference with a 95%
  interval (continuous metrics).

Ownership (the primary procedure) gives the main tables; delete-group
follows in one appendix with the same tables. A column whose runs do not
exist yet is shown as "pending", never left blank.
"""

import collections
import gzip
import json
import os
import sys

from lgref.bench import metrics, report

RUNS = os.path.join(os.path.dirname(__file__), '..', '..', 'docs',
                    'paper-a', 'runs')

#: (major version, representative sub-version, method name, SHA). The
#: doc test checks these against docs/lgref-versions.md.
VERSIONS = (('V0', 'V0.0', 'random_matched', '8d8a0ed'),
            ('V1', 'V1.8', 'lgref', 'ab7b33b'),
            ('V2', 'V2.2', 'lgref_v22', '99d89c4'))

#: Columns that belong with the versions but are not versions:
#: (method, label, note).
VERSION_EXTRAS = (
    ('lgref_v2_top_k', 'V2 top-k',
     "V2's top k interventions by focus, k = V1's intervention count on "
     'the game (C6, `lgref/bench/v2_budget.py`); the same for V2.0, V2.1 '
     'and V2.2 (the same candidate pool)'),
    ('random_matched_v2', 'V0 (V2 shapes)',
     "V0 re-drawn to V2's shapes: V2's candidates, ownership contexts and "
     'rule level under a random permutation, 30 draws; with V2.0\'s rule '
     'level'),
    ('random_matched_v22', 'V0 (V2.2 shapes)',
     "the same with V2.2's rule level; its interventions are V0 (V2 "
     "shapes)'s, so it is measured on Metrics 11-12 only"),
)

#: V2.1 shares V2.0's interventions (its candidates and contexts equal
#: V2.0's on every game, `lgref.bench.v21_results`): the representative
#: column takes V2.0's intervention rows (relabelled) when the saved
#: snapshot confirms that, and V2.1's null shows this instead.
SAME_INTERVENTIONS = {'random_matched_v21_ra':
                      'same interventions as V0 (V2 shapes)',
                      'random_matched_v22':
                      'same interventions as V0 (V2 shapes)'}

#: V2's representative (V2.2, the user's decision 2026-12-07) and the
#: two builds it superseded.
REP, V21, V20 = 'lgref_v22', 'lgref_v21_ra', 'lgref_v2'

#: Each superseded build's own null (V0 re-drawn to its shapes) for the
#: grouping metrics.
NULLS = {V20: 'random_matched_v2', V21: 'random_matched_v21_ra',
         REP: 'random_matched_v22'}

#: Superseded builds of a version (#485): (method, label, note). They are
#: never columns of the main tables; the appendix "Superseded versions"
#: gives their columns beside V1 and their version's representative.
SUPERSEDED = (
    (V20, 'V2.0',
     "V2's first frozen build (`lgref-v2-freeze.md`), superseded by V2.1 "
     '(the user\'s decision, 2026-12-01, #456)'),
    (V21, 'V2.1',
     "V2's representative from 2026-12-01, superseded by V2.2 (the "
     "user's decision, 2026-12-07, #499: its 169-statement catch-all "
     'group on Royal Chess)'),)

#: What the superseded builds share with the representative.
SUPERSEDED_SHARED = (
    'V2.0, V2.1 and V2.2 have the same candidates and interventions, so '
    'their cells on Metrics 1-10 are identical by construction (checked '
    'on every game); they differ on Metrics 11-12, the displayed rule '
    'level')

#: The heading of the appendix that holds the superseded builds.
SUPERSEDED_HEADING = '## Appendix: Superseded versions'

#: The suffix of each of that appendix's metric headings.
SUPERSEDED_SUFFIX = ' · superseded'

#: Labelled post-freeze variants: columns, never versions.
VARIANTS = (('lgref_postfreeze_noterminal',
             'V1.8 with the terminal edge off (#394), post-freeze, not '
             'adopted'),)

BASELINES = ('singletons', 'name_tokens', 'link_communities',
             'louvain_hard', 'leiden', 'leiden_hard', 'dependency_louvain',
             'components', 'one_group')

DRAWN = ('random_matched', 'random_matched_v2')

#: Drawn methods whose BCubed is pooled over draws (exp2 only).
POOLED = DRAWN + ('random_matched_v21_ra', 'random_matched_v22')

PROCEDURES = (('ownership', 'ownership (primary)'),
              ('delete_group', 'delete-group'))

SPLITS = ('dev', 'test')

MISSING = None
PENDING = 'pending'


def _kind(name):
    return lambda ab, _trace: ab['exactness_by_kind'].get(name, 0)


#: (key, title, definition, value(ablation, trace row) -> number, cell).
#: Each value is one number per targeted rule; lower is better. `cell`
#: says what a game's cell shows: 'zero' = rules whose value is 0, of the
#: game's targeted rules; 'positive' = rules whose value is above 0, of
#: the rules with a valid ablation; 'mean' = the mean value over the
#: rules with a valid ablation.
COUNT_METRICS = (
    ('exact', 'Rule changes (exactness), primary',
     'Functional differences in game rules: |atoms(A) Δ atoms(R)| over '
     'every kind of atom on the state set S (legal moves, endings, '
     'payoffs, successors, and since #565 percepts), for the method\'s '
     'closest ablation A of a rule and the reference ablation R. '
     '0 means functionally exact.',
     lambda ab, _t: ab['exactness'], 'zero'),
    ('legal', 'Rule changes in legal moves',
     'The legal-move part of exactness: (state, role, move) triples '
     'legal in exactly one of A and R.', _kind('legal'), 'zero'),
    ('terminal', 'Rule changes in endings',
     'The terminal part of exactness: states that end the game in '
     'exactly one of A and R.', _kind('terminal'), 'zero'),
    ('goal', 'Rule changes in payoffs',
     'The goal part of exactness: (state, role, value) payoffs present '
     'in exactly one of A and R.', _kind('goal'), 'zero'),
    ('next', 'Rule changes in successors (representation-dependent)',
     'The successor part of exactness: (state, joint move, next state) '
     'triples present in exactly one of A and R. Sensitive to state no '
     'rule reads (`results-logic.md`), so it can overstate a difference.',
     _kind('next'), 'zero'),
    ('sees', 'Rule changes in percepts',
     'The percept part of exactness (#565, #594): (state, joint move, '
     'role, percept) facts a role is told in exactly one of A and R. '
     'Zero on games without percepts: records made before #565 hold no '
     'percept part, and no game with targeted changes in them has '
     'percepts (a test checks this). Numbered 5b so that every metric '
     'number cited before it was added stays the same.',
     _kind('sees'), 'zero'),
    ('breakage', 'Breakage (collateral > 0)',
     '1 if the closest ablation changes any atom the reference ablation '
     'does not (collateral > 0), else 0.',
     lambda ab, _t: int(ab['collateral'] > 0), 'positive'),
    ('fragility', 'Fragility (other rules broken)',
     'The number of other rules whose reference-owned atoms the closest '
     'ablation changes.',
     lambda ab, _t: len(ab.get('rules_broken', ())), 'mean'),
    ('shortfall', 'Shortfall (atoms of the rule not removed)',
     '|changed(R) − changed(A)|: the part of the rule the closest '
     'ablation failed to remove.',
     lambda ab, _t: ab['shortfall'], 'positive'),
    ('playout', 'Play-out differences',
     'In 20 seeded play-outs of up to 60 plies in which A and R play the '
     'same joint moves (`lgref.bench.traces`): legal-move differences + '
     'terminal disagreements + payoff disagreements. States are never '
     'compared.',
     lambda _ab, t: None if t is None else (
         t['legal_differences'] + t['terminal_differences']
         + t['goal_differences']), 'zero'),
)

#: Metrics added after the numbering was cited, numbered after the one
#: before them so that no cited number moves (#594).
SUB_NUMBERED = {'sees': 'b'}

CELLS = {
    'zero': 'rules with 0 / n, n = the game\'s targeted rules',
    'positive': 'rules with a value above 0 / m, m = the rules with a '
                'valid ablation',
    'mean': 'the mean over the rules with a valid ablation (m in '
            'brackets)',
}

CONTINUOUS_METRICS = (
    ('valid', 'Valid intervention rate',
     'valid / attempted interventions of the method on the game, under '
     'the procedure (`report.intervention_summary`). Higher is better.'),
    ('consistency', 'Consistency across equivalent encodings',
     'Extended BCubed F1 between the method\'s grouping of the original '
     'and of each behaviour-preserving rewrite (Experiment 4: scramble, '
     'reorder, extract, inline, duplicate, permute), averaged over '
     'rewrites and seeds. Higher is better. V0 and the seeded methods '
     'have 5 seeds per rewrite here, not 30 draws. For V2 it is the rule '
     'level, the grouping V2 shows.'),
)

SUBJECTIVE_METRICS = (
    ('bcubed', 'BCubed F1 against the provisional reference sheets '
     '(SUBJECTIVE, kind a)',
     'Extended BCubed F1 of the method\'s grouping against the reference '
     'sheet written by the method\'s author (Experiment 2; seed 0 for '
     'seeded methods, the mean over draws for V0). Many groupings of a '
     'game are valid and the sheet is one of them, so this is weak '
     'evidence. Higher is better. For V2 it is the rule level.'),
)


# ---- loading -------------------------------------------------------------

def _read(path):
    if path.endswith('.gz'):
        with gzip.open(path, 'rt') as handle:
            return json.load(handle)
    with open(path) as handle:
        return json.load(handle)


def _maybe(path):
    return _read(path) if os.path.exists(path) else None


def _v21_shares_v20(runs, split):
    """Whether the saved V2.1 snapshot shows V2.1's candidates and
    contexts equal to V2.0's on every game of the split."""
    snap = _maybe(os.path.join(runs, 'v21_rule_level_{}.json'.format(split)))
    return bool(snap) and all(g['r_candidates_equal']
                              for g in snap['games'].values())


#: V2.2's snapshot of its frozen build per split (development round 6 on
#: the development set, the frozen run on the test set): each game
#: records whether V2.2's candidates and contexts equal V2.0's.
V22_SNAPSHOTS = {'dev': 'v22r6_rule_level_dev.json',
                 'test': 'v22_rule_level_test.json'}

#: V2.2's grouping runs (frozen build). The development files named
#: `v22_*_dev.json` are the WITHDRAWN draft's, so the frozen build's
#: development runs have their own names (#517).
V22_GROUPING_RUNS = {
    'exp4': {'dev': 'v22f_exp4_dev.json', 'test': 'v22_exp4_test.json'},
    'exp2': {'dev': 'v22f_exp2_dev.json', 'test': 'v22_exp2_test.json'}}


def _v22_shares_v20(runs, split):
    """Whether V2.2's saved snapshot shows its candidates and contexts
    equal to V2.0's on every game of the split."""
    snap = _maybe(os.path.join(runs, V22_SNAPSHOTS[split]))
    return bool(snap) and all(g['candidates_equal']
                              for g in snap['games'].values())


def load(runs=RUNS, split='dev'):
    """Everything one split's tables need, from the saved runs:
    {'games', 'setup', 'exp1': {method: [rows per draw]},
     'exp4': {method: rows}, 'exp2': {method: rows},
     'traces': {(method, draw): rows}}. V2's files are optional; a
    method without rows is a pending column."""
    from lgref.bench import v2_budget

    def path(name):
        return os.path.join(runs, name.format(split))

    exp1 = _read(path('exp1_{}.json'))
    by_method = collections.defaultdict(list)
    for name in ('exp1_{}.json', 'pf_exp1_{}.json', 'v2_exp1_{}.json'):
        got = exp1 if name == 'exp1_{}.json' else _maybe(path(name))
        if got is None:
            continue
        if got['setup'] != exp1['setup']:
            raise ValueError('{} was measured on other state sets than '
                             'exp1_{}.json'.format(name.format(split),
                                                   split))
        for row in got['rows']:
            if row['method'] not in DRAWN:
                by_method[row['method']].append(row)
    if by_method.get('lgref_v2'):
        by_method['lgref_v2_top_k'] = v2_budget.top_k_rows(
            {'rows': by_method['lgref'] + by_method['lgref_v2']})
    exp1_rows = {m: [rows] for m, rows in by_method.items()}
    aliases = [m for m, shares in (
        (V21, _v21_shares_v20(runs, split)),
        (REP, _v22_shares_v20(runs, split)))
        if shares and by_method.get(V20)]
    for method in aliases:
        exp1_rows[method] = [[dict(r, method=method)
                              for r in by_method[V20]]]
    n_draws = {}
    for method, name in (('random_matched', 'draws_exp1_{}.json.gz'),
                         ('random_matched_v2', 'v2_draws_exp1_{}.json.gz')):
        got = _maybe(path(name))
        if got is None:
            continue
        per_draw = collections.defaultdict(list)
        for row in got['rows']:
            per_draw[row['draw']].append(row)
        exp1_rows[method] = [per_draw[d] for d in sorted(per_draw)]
        n_draws[method] = len(per_draw)

    exp4 = collections.defaultdict(list)
    for name in ('exp4_{}.json', 'pf_exp4_{}.json', 'v2_exp4_{}.json',
                 'v21r_exp4_{}.json', V22_GROUPING_RUNS['exp4'][split]):
        got = _maybe(path(name))
        for row in (got or {}).get('rows', ()):
            exp4[row['method']].append(row)

    exp2 = collections.defaultdict(list)
    for name in ('exp2_{}.json', 'pf_exp2_{}.json', 'v2_exp2_{}.json',
                 'v21r_exp2_{}.json', V22_GROUPING_RUNS['exp2'][split]):
        got = _maybe(path(name))
        for row in (got or {}).get('rows', ()):
            exp2[row['method']].append(row)

    traces = collections.defaultdict(list)
    for name in ('traces_{}.json', 'pf_traces_{}.json',
                 'v2_traces_{}.json'):
        got = _maybe(path(name))
        for row in (got or {}).get('rows', ()):
            if row['method'] not in DRAWN:
                traces[(row['method'], None)].append(row)
    for method, name in (('random_matched', 'traces_draws_{}.json.gz'),
                         ('random_matched_v2',
                          'v2_traces_draws_{}.json.gz')):
        got = _maybe(path(name))
        for row in (got or {}).get('rows', ()):
            traces[(method, row['draw'])].append(row)
    for method in aliases:
        traces[(method, None)] = [
            dict(r, method=method)
            for r in traces.get((V20, None), ())]
    return {'games': exp1['games'], 'setup': exp1['setup'],
            'exp1': exp1_rows, 'exp4': dict(exp4), 'exp2': dict(exp2),
            'traces': dict(traces), 'n_draws': n_draws.get(
                'random_matched', 0), 'draws': n_draws}


def targeted(data):
    """[(game, change)] for every targeted rule, in record order."""
    return report._targeted({'games': data['games'],
                             'setup': data['setup']})


def has(data, method, metric):
    """Whether the runs hold `method` for `metric`."""
    if metric == 'valid' or metric in dict(
            (m[0], m) for m in COUNT_METRICS):
        # A method with no valid ablation has no play-outs to run, and
        # is measured (every rule MISSING), not pending; a play-out
        # missing for a rule that has an ablation raises in rule_values.
        return bool(data['exp1'].get(method))
    if metric == 'consistency':
        return bool(data['exp4'].get(method))
    return bool(data['exp2'].get(method))


# ---- per-rule values -------------------------------------------------------

def rule_values(data, method, procedure, metric):
    """[{(game, change): value or MISSING}], one dict per draw (one dict
    for a method with no draws), at the method's closest ablation."""
    value = dict((m[0], m[3]) for m in COUNT_METRICS)[metric]
    rules = targeted(data)
    out = []
    for index, rows in enumerate(data['exp1'].get(method, [])):
        record = {'rows': rows, 'games': data['games'],
                  'setup': data['setup']}
        closest = report.closest_ablation(record, procedure)
        draw = index if method in DRAWN else None
        trace = {(r['game'], r['change']): r
                 for r in data['traces'].get((method, draw), ())
                 if r['procedure'] == procedure}
        cell = {}
        for game, change in rules:
            found = closest.get((game, method, change))
            if found is None:
                cell[(game, change)] = MISSING
                continue
            if metric == 'playout' and (game, change) not in trace:
                raise ValueError(
                    'no play-out of {} {} {} under {}: a missing trace must '
                    'not score as a loss'.format(method, game, change,
                                                 procedure))
            cell[(game, change)] = value(found[1],
                                         trace.get((game, change)))
        out.append(cell)
    return out


def _rank(value):
    return (1, 0) if value is MISSING else (0, value)


def outcome(column, baseline):
    """+1 if the column's value is better (smaller), 0 a tie, -1 worse.
    A missing value is worse than any value; two missing values tie."""
    a, b = _rank(column), _rank(baseline)
    return (a < b) - (a > b)


def wins_ties_losses(columns, baselines, rules):
    """Mean (wins, ties, losses) over the rules given, averaged over
    every (column draw, baseline draw) pair."""
    totals = [0.0, 0.0, 0.0]
    pairs = 0
    for col in columns:
        for base in baselines:
            pairs += 1
            for rule in rules:
                o = outcome(col[rule], base[rule])
                totals[0 if o > 0 else 1 if o == 0 else 2] += 1
    if not pairs:
        return None
    return tuple(t / pairs for t in totals)


def own_value(values, rules, cell):
    """A column's own value over `rules` from one draw's per-rule values:
    (k, n) for 'zero' and 'positive', (mean, m) for 'mean'."""
    found = [values[r] for r in rules if values[r] is not MISSING]
    if cell == 'zero':
        return sum(1 for v in found if v == 0), len(rules)
    if cell == 'positive':
        return sum(1 for v in found if v > 0), len(found)
    return (sum(found) / float(len(found)) if found else None), len(found)


# ---- continuous units ------------------------------------------------------

def units(data, method, metric, procedure, game):
    """The per-unit values whose mean is the game's rate or score,
    pooled over draws (V0) or seeds."""
    if metric == 'valid':
        return [int(row['valid']) for rows in data['exp1'].get(method, [])
                for row in rows
                if row['game'] == game and row['procedure'] == procedure]
    source = data['exp4'] if metric == 'consistency' else data['exp2']
    return [row['f1'] for row in source.get(method, ())
            if row['game'] == game and row['f1'] is not None
            and (metric != 'bcubed' or method in POOLED
                 or row.get('seed', 0) == 0)]


def difference_interval(column, baseline, n_resamples=2000, seed=0,
                        level=0.95):
    """(mean(column) - mean(baseline), low, high): a percentile bootstrap
    with the two samples resampled independently. (None, None, None) if
    either is empty; no interval if both have one unit."""
    import numpy as np
    if not column or not baseline:
        return None, None, None
    a = np.asarray(column, dtype=float)
    b = np.asarray(baseline, dtype=float)
    diff = a.mean() - b.mean()
    if len(a) == 1 and len(b) == 1:
        return float(diff), None, None
    rng = np.random.default_rng(seed)
    resampled = (a[rng.integers(0, len(a), (n_resamples, len(a)))]
                 .mean(axis=1)
                 - b[rng.integers(0, len(b), (n_resamples, len(b)))]
                 .mean(axis=1))
    tail = (1.0 - level) / 2.0
    low, high = np.quantile(resampled, [tail, 1.0 - tail])
    return float(diff), float(low), float(high)


def continuous_games(data, metric):
    if metric == 'valid':
        return [g for g in data['games'] if g in data['setup']]
    return list(data['games'])


# ---- tables --------------------------------------------------------------

def columns(superseded=False):
    """[(label, method, group)]: the versions with their extras, then the
    variants and the comparison methods. With `superseded`, the columns of
    the appendix "Superseded versions": V1, V2's representative and the
    superseded V2.0 and V2.1 (#485, #517)."""
    by = dict((v[2], v) for v in VERSIONS)
    if superseded:
        return ([('V1 ({})'.format(by['lgref'][1]), 'lgref', 'version'),
                 ('V2 ({})'.format(by[REP][1]), REP, 'version')]
                + [(label, method, 'version')
                   for method, label, _n in SUPERSEDED])
    cols = [('V0 ({})'.format(by['random_matched'][1]), 'random_matched',
             'version'),
            ('V1 ({})'.format(by['lgref'][1]), 'lgref', 'version'),
            ('V2 ({})'.format(by[REP][1]), REP, 'version')]
    cols += [(label, method, 'version') for method, label, _n in
             VERSION_EXTRAS]
    cols += [('{} †'.format(m), m, 'other') for m, _label in VARIANTS]
    cols += [(m, m, 'other') for m in BASELINES]
    return cols


SEPARATOR = '‖'

#: The labels of V2's two nulls in comparison lines.
NULL_LABELS = {'random_matched_v2': 'V0 (V2 shapes)',
               'random_matched_v21_ra': 'V0 (V2.1 shapes)',
               'random_matched_v22': 'V0 (V2.2 shapes)'}

#: Each superseded build's label.
LABELS = dict((m, label) for m, label, _n in SUPERSEDED)

#: The budget-matched column is a choice of V2's interventions, not a
#: grouping: grouping metrics have nothing of its own to show.
NOT_A_GROUPING = 'not a grouping'

#: The heading row above each set's games.
SET_HEADINGS = {'dev': 'Development games', 'test': 'Test games'}


def _set_heading(split, cols):
    return ('| **{}** | '.format(SET_HEADINGS[split])
            + ' | '.join([''] * len(_header(cols))) + ' |')


def _header(cols):
    labels = []
    for index, (label, _m, group) in enumerate(cols):
        if group == 'other' and cols[index - 1][2] == 'version':
            labels.append(SEPARATOR)
        labels.append(label)
    return labels


def _row(cells, cols):
    out = []
    for index, cell in enumerate(cells):
        if cols[index][2] == 'other' and cols[index - 1][2] == 'version':
            out.append('')
        out.append(cell)
    return out


def _fmt_count(got, cell, draws=None):
    """`got`: [(k, n)] per draw (one item for an undrawn method)."""
    if not got:
        return PENDING
    if len(got) == 1:
        k, n = got[0]
        if cell == 'mean':
            return 'n/a (0)' if k is None else '{:.2f} ({})'.format(k, n)
        return '{}/{}'.format(k, n)
    ks = [k for k, _n in got if k is not None]
    mean, low, high = metrics.bootstrap_interval(ks, n_resamples=2000)
    ns = [n for _k, n in got]
    if mean is None:
        return 'n/a'
    interval = '' if low is None else ' [{:.2f}, {:.2f}]'.format(low, high)
    if cell == 'zero':
        return '{:.2f}{}/{}'.format(mean, interval, ns[0])
    if cell == 'positive':
        return '{:.2f}{}/{:.1f}'.format(mean, interval,
                                        sum(ns) / float(len(ns)))
    return '{:.2f}{} ({:.1f})'.format(mean, interval,
                                      sum(ns) / float(len(ns)))


def _fmt_wtl(cell):
    if cell is None:
        return 'pending'
    return '{:.0f} / {:.0f} / {:.0f}'.format(*cell)


def _fmt_diff(mean, low, high, digits=3):
    if mean is None:
        return 'pending'
    if low is None:
        return '{:+.{d}f}'.format(mean, d=digits)
    return '{:+.{d}f} [{:+.{d}f}, {:+.{d}f}]'.format(mean, low, high,
                                                     d=digits)


def _count_lines(values, rules, split):
    """The main comparison lines of a rule metric."""
    wtl = (wins_ties_losses(values[REP], values['lgref'], rules)
           if values[REP] else None)
    null = (wins_ties_losses(values[REP], values['random_matched_v2'], rules)
            if values[REP] and values['random_matched_v2'] else None)
    return ['- **V2 − V1, {}**: wins / ties / losses over the {} '
            'targeted rules: {}'.format(split, len(rules), _fmt_wtl(wtl)),
            '- V2 − V0 (V2 shapes), {}: mean wins / ties / losses '
            'over draws: {}'.format(
                split, 'pending' if null is None else
                '{:.1f} / {:.1f} / {:.1f}'.format(*null))]


def _superseded_count_lines(values, rules, split):
    """Each superseded build's comparison lines of a rule metric
    (appendix, #485, #517): against V1, against V0 re-drawn to V2's
    shapes (its interventions' null), and V2 against it."""
    def wtl(a, b):
        return (wins_ties_losses(values[a], values[b], rules)
                if values[a] and values[b] else None)
    out = []
    for method, label, _n in SUPERSEDED:
        null = wtl(method, 'random_matched_v2')
        out += ['- **{} − V1, {}**: wins / ties / losses over the {} '
                'targeted rules: {}'.format(label, split, len(rules),
                                            _fmt_wtl(wtl(method, 'lgref'))),
                '- {} − V0 (V2 shapes), {}: mean wins / ties / losses '
                'over draws: {}'.format(
                    label, split, 'pending' if null is None else
                    '{:.1f} / {:.1f} / {:.1f}'.format(*null)),
                '- V2 − {}, {}: wins / ties / losses over the {} targeted '
                'rules: {}'.format(label, split, len(rules),
                                   _fmt_wtl(wtl(REP, method)))]
        out += ['- {} − {}, {}: wins / ties / losses over the {} '
                'targeted rules: {}'.format(label, LABELS[earlier], split,
                                            len(rules),
                                            _fmt_wtl(wtl(method, earlier)))
                for earlier in _earlier(method)]
    return out


def _earlier(method):
    """The superseded builds before `method` (V2.1 was compared with
    V2.0 when it represented V2; that line is kept)."""
    order = [m for m, _l, _n in SUPERSEDED]
    return order[:order.index(method)]


#: The methods every comparison line may read, whether or not a column.
COMPARED = ('lgref', REP, V20, V21, 'random_matched_v2')


def count_table(datasets, metric, procedure, superseded=False):
    cell = dict((m[0], m[4]) for m in COUNT_METRICS)[metric]
    cols = columns(superseded)
    lines = ['| game | ' + ' | '.join(_header(cols)) + ' |',
             '|---' * (len(_header(cols)) + 1) + '|']
    compare = []
    for split in SPLITS:
        data = datasets[split]
        values = {m: (rule_values(data, m, procedure, metric)
                      if has(data, m, metric) else [])
                  for m in dict.fromkeys([m for _l, m, _g in cols]
                                         + list(COMPARED))
                  if m not in SAME_INTERVENTIONS}
        rules = targeted(data)
        games = list(dict.fromkeys(g for g, _c in rules))
        lines.append(_set_heading(split, cols))
        for game in games + [None]:
            subset = ([r for r in rules if r[0] == game] if game
                      else rules)
            cells = []
            for _l, m, _g in cols:
                if m in SAME_INTERVENTIONS:
                    cells.append(SAME_INTERVENTIONS[m])
                    continue
                got = [own_value(v, subset, cell) for v in values[m]]
                cells.append(_fmt_count(got, cell))
            label = game or '**{} total**'.format(split)
            lines.append('| {} | '.format(label)
                         + ' | '.join(_row(cells, cols)) + ' |')
        compare += (_superseded_count_lines if superseded
                    else _count_lines)(values, rules, split)
    return '\n'.join(lines) + '\n\n' + '\n'.join(compare)


def continuous_table(datasets, metric, procedure, superseded=False):
    cols = columns(superseded)
    lines = ['| game | ' + ' | '.join(_header(cols)) + ' |',
             '|---' * (len(_header(cols)) + 1) + '|']
    compare = []
    for split in SPLITS:
        data = datasets[split]
        games = continuous_games(data, metric)
        per_game = collections.defaultdict(dict)
        lines.append(_set_heading(split, cols))
        for game in games:
            for m in COMPARED + ('random_matched_v21_ra',
                                 'random_matched_v22'):
                got = (units(data, m, metric, procedure, game)
                       if has(data, m, metric) else [])
                if got:
                    per_game[m][game] = sum(got) / float(len(got))
            cells = []
            for _l, m, _g in cols:
                got = (units(data, m, metric, procedure, game)
                       if has(data, m, metric) else [])
                if got:
                    per_game[m][game] = sum(got) / float(len(got))
                if m == 'lgref_v2_top_k' and metric != 'valid':
                    cells.append(NOT_A_GROUPING)
                    continue
                if m in SAME_INTERVENTIONS and metric == 'valid':
                    cells.append(SAME_INTERVENTIONS[m])
                    continue
                cells.append('{:.3f}'.format(per_game[m][game])
                             if got else (PENDING if not has(
                                 data, m, metric) else 'n/a'))
            lines.append('| {} | '.format(game)
                         + ' | '.join(_row(cells, cols)) + ' |')
        cells = []
        for _l, m, _g in cols:
            if m == 'lgref_v2_top_k' and metric != 'valid':
                cells.append(NOT_A_GROUPING)
                continue
            if m in SAME_INTERVENTIONS and metric == 'valid':
                cells.append(SAME_INTERVENTIONS[m])
                continue
            if not per_game[m]:
                cells.append(PENDING if not has(data, m, metric)
                             else 'n/a')
                continue
            vals = list(per_game[m].values())
            cells.append('{:.3f}'.format(sum(vals) / len(vals)))
        lines.append('| **{} total** | '.format(split)
                     + ' | '.join(_row(cells, cols)) + ' |')

        def line(a, b):
            diffs = metrics.paired(per_game[a], per_game[b])
            return _fmt_diff(*(metrics.bootstrap_interval(
                list(diffs.values())) if diffs else (None, None, None)))

        if superseded:
            for method, label, _n in SUPERSEDED:
                null = 'random_matched_v2' if metric == 'valid' \
                    else NULLS[method]
                compare.append('- **{} − V1, {}**: the mean over games of '
                               'the per-game difference, with a 95% '
                               'bootstrap interval over games: {}'.format(
                                   label, split, line(method, 'lgref')))
                compare.append('- {} − {}, {}: the same, against the '
                               'pooled draws: {}'.format(
                                   label, NULL_LABELS[null], split,
                                   line(method, null)))
                compare.append('- V2 − {}, {}: the same: {}'.format(
                    label, split, line(REP, method)))
                for earlier in _earlier(method):
                    compare.append('- {} − {}, {}: the same: {}'.format(
                        label, LABELS[earlier], split,
                        line(method, earlier)))
            continue
        null = 'random_matched_v2' if metric == 'valid' \
            else NULLS[REP]
        compare.append('- **V2 − V1, {}**: the mean over games of the '
                       'per-game difference, with a 95% bootstrap interval '
                       'over games: {}'.format(split, line(REP, 'lgref')))
        compare.append('- V2 − {}, {}: the same, against the pooled draws: '
                       '{}'.format(NULL_LABELS[null], split,
                                   line(REP, null)))
    return '\n'.join(lines) + '\n\n' + '\n'.join(compare)


HEADER = """# Paper A: grouping-version tables

Issues #410, #446, #485 and #517. **Generated by
`python -m lgref.bench.version_tables` from the saved runs in
`docs/paper-a/runs/`. Do not edit by hand**:
`lgref/tests/test_paper_a_version_tables.py` regenerates this file and
fails if it differs.

LGREF's identification versions (`docs/lgref-versions.md`) side by side,
one table per metric.

- **Rows** are games: a **Development games** heading row, the
  development games and their total, then a **Test games** heading row,
  the test games and their total. Rule metrics have a row per game
  with targeted rules (5 dev, 10 test); rates and scores a row per game
  measured.
- **Columns**: the versions V0, V1 and V2 by their representatives
  (V2's is V2.2, chosen by the user on 2026-12-07; `results-v22.md`),
  with {extras}; then, after **‖**, the labelled post-freeze variant (†)
  and the comparison methods (`docs/lgref-versions.md`, "Baselines are
  not versions"). A column whose runs do not exist yet says "pending".
- **Superseded builds are not in the main tables** (#485, #517). V2.0
  and V2.1 are in the last appendix, "Superseded versions": for each
  metric, their columns beside V1 and V2 (V2.2), and their comparison
  lines.
- **These tables measure ablation capability, not grouping
  effectiveness** (the user's framing): Metrics 1-10 score each
  method's candidate pool. The primary evidence of grouping
  effectiveness is the removal of the DISPLAYED groups
  (`results-displayed-removals.md`, `results-v22.md`); Metrics 11-12
  (consistency, BCubed) are supporting evidence.
- **Cells are the column's own value**, at each method's closest
  ablation of each rule (the valid, non-empty, changing intervention
  with the smallest exactness; ties by smaller collateral, then group
  order). What a cell counts:
  - rule changes, each kind, play-outs: **k/n = rules with 0
    differences, n = the game's targeted rules** (in a total row, the
    set's targeted rules);
  - breakage, shortfall: **k/m = rules whose value is above 0, m = the
    rules with a valid ablation** (lower is better);
  - fragility: **the mean number of other rules broken, over the m rules
    with a valid ablation** (m in brackets);
  - valid rate, consistency, BCubed: the mean over units (a total row:
    the mean over games).
- **V0 is measured over its 30 draws** (#396): a cell is the mean over
  draws, with a 95% bootstrap interval over draws in brackets; m is then
  the mean over draws. Consistency is the exception: its Experiment 4
  runs have 5 seeds, not 30 draws, and its cell is the pooled mean.
- **Under each table, one comparison line per set: V2 − V1**, then a
  second against the null for V2, V0 re-drawn to V2's shapes (against
  draws, the mean over draws; on Metrics 11-12, V0 re-drawn to V2.2's
  shapes). For rule
  metrics, wins / ties / losses over the targeted rules on the metric's
  per-rule value (a win is a smaller value; a rule with no valid
  ablation is worse than any value, and two such rules tie). For rates
  and scores, the mean over games of the per-game difference, with a 95%
  bootstrap interval over games. The comparison that decides V2 is
  declared in `lgref-v2-declaration.md` (Metrics 1-4, ownership, test
  set).
- **Ownership** (the primary procedure) gives the main tables;
  **delete-group** follows in the first appendix, and **superseded
  versions** (V2.0, V2.1) in the second.
- Objective metrics first. The subjective ones (BCubed; the blind
  ratings in `results-v2.md`) are labelled SUBJECTIVE.
- † `lgref_postfreeze_noterminal`: {variant}.
"""


def build(runs=RUNS):
    datasets = {split: load(runs, split) for split in SPLITS}
    extras = '; '.join('{} ({})'.format(label, note)
                       for _m, label, note in VERSION_EXTRAS)
    out = [HEADER.format(variant=VARIANTS[0][1], extras=extras)]
    sections = []
    n = 0
    for key, title, definition, _fn, cell in COUNT_METRICS:
        if key in SUB_NUMBERED:
            sections.append(('{}{}'.format(n, SUB_NUMBERED[key]), key,
                             title, definition, 'count', cell))
            continue
        n += 1
        sections.append((n, key, title, definition, 'count', cell))
    for key, title, definition in CONTINUOUS_METRICS:
        n += 1
        sections.append((n, key, title, definition, 'continuous', None))
    for key, title, definition in SUBJECTIVE_METRICS:
        n += 1
        sections.append((n, key, title, definition, 'subjective', None))
    out += _body(datasets, sections, superseded=False)
    out.append(SUPERSEDED_HEADING + '\n\n' + SUPERSEDED_INTRO)
    out += _body(datasets, sections, superseded=True)
    return '\n'.join(out)


SUPERSEDED_INTRO = (
    '\n'.join('- {}: {}.'.format(label, note)
              for _m, label, note in SUPERSEDED) + '\n\n'
    + SUPERSEDED_SHARED + '.\n\n'
    'Every metric of the main tables and of the delete-group appendix, '
    'with four columns: V1 (V1.8), V2 (V2.2), V2.0 and V2.1, each cell as '
    'in the main tables. Under each table, per set and per superseded '
    'build: its difference from V1, from its null (on Metrics 1-10, V0 '
    're-drawn to V2\'s shapes; on Metrics 11-12, V0 re-drawn to its own '
    'rule level\'s shapes), and V2 − that build, computed as in the main '
    'tables. On Metrics 1-10 the three builds have the same '
    'interventions, so these lines repeat V2\'s.\n')


def _body(datasets, sections, superseded):
    """The metric sections under both procedures: the main tables and
    the delete-group appendix, or (`superseded`) the same sections for
    the superseded builds, under the appendix "Superseded versions"."""
    out = []
    for procedure, label in PROCEDURES:
        if procedure == 'delete_group' and not superseded:
            out.append('## Appendix: the delete-group procedure\n\n'
                       'The same tables, with every intervention built by '
                       'deleting the whole group (`interventions.py`). '
                       'Metrics that do not depend on the procedure are '
                       'not repeated.\n')
        for number, key, title, definition, kind, cell in sections:
            if procedure == 'delete_group' and kind != 'count' \
                    and key != 'valid':
                continue
            level = ('##' if procedure == 'ownership' and not superseded
                     else '###')
            out.append('{} Metric {}: {}{}{}\n\n{}{}\n'.format(
                level, number, title,
                '' if procedure == 'ownership' else ' · delete-group',
                SUPERSEDED_SUFFIX if superseded else '',
                ('Defined under Metric {} of the main tables.'.format(number)
                 if superseded else definition),
                '' if cell is None else ' Cell: {}.'.format(CELLS[cell])))
            if kind == 'count':
                out.append(count_table(datasets, key, procedure,
                                       superseded) + '\n')
            else:
                out.append(continuous_table(datasets, key, procedure,
                                            superseded) + '\n')
    return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    sys.stdout.write(build(argv[0] if argv else RUNS))


if __name__ == '__main__':
    main()
