"""The displayed-group removal measure (#499, V2.2's pre-test
corrections; lgref-v22-declaration.md, amendment 1).

The evidence of how well a method's DISPLAYED rule groups work as rules:
each displayed group (the setup group excepted) is removed with the
existing machinery, by ownership against the rule level and by
deletion, and the removal is scored against the blind full-coverage
reference removals (`probes.load_full_variants`, #505): validity,
exactness (Metric 1 and its kinds), collateral and breakage, fragility,
shortfall, and play-outs.

Rule by rule, the CLOSEST displayed-group removal is the valid,
non-empty, changing one with the smallest exactness against ANY
admissible reading of the rule (its coverage variant, its predeclared
alternatives, or its no-effect variant), ties broken by smaller
collateral, then by group order: `report.closest_ablation`'s rule over
one method's displayed groups only. A removal that cannot be built, or
whose evaluation raises, is recorded as invalid ('build failed: ...')
and skipped; it never stops the run.

The state set is the full-coverage set's own: the probes of every full
variant, plus every reachable state when there are at most
`behaviour.EXHAUSTIVE_LIMIT`, else `behaviour.BASE_GAMES` random games of
the game and `behaviour.VARIANT_GAMES` of each full variant.

    python -m lgref.bench.v22_display run --split dev \\
        --methods lgref_v21_ra,lgref_v22 --out RUN.json
"""

import argparse
import json
import os
import sys
import time

from lgref.bench import behaviour, probes, wellformed
from lgref.bench import experiments as ex
from lgref.bench.interventions import Intervention, to_text
from lgref.identify.intervention import ablate_forms, removed_by_ablation

PROCEDURES = ('ownership', 'delete_group')

#: (key, label, value of an ablation's metrics); lower is better. The
#: names follow `v2_results.METRICS`.
METRICS = (
    ('exact', 'rule changes (Metric 1)', lambda ab: ab['exactness']),
    ('legal', 'in legal moves (Metric 2)',
     lambda ab: ab['exactness_by_kind']['legal']),
    ('terminal', 'in endings (Metric 3)',
     lambda ab: ab['exactness_by_kind']['terminal']),
    ('goal', 'in payoffs (Metric 4)',
     lambda ab: ab['exactness_by_kind']['goal']),
    ('breakage', 'breakage (Metric 6)',
     lambda ab: int(ab['collateral'] > 0)),
    ('fragility', 'fragility (Metric 7)',
     lambda ab: len(ab.get('rules_broken', ()))),
    ('shortfall', 'shortfall (Metric 8)', lambda ab: ab['shortfall']),
)


def full_state_set(game, base_text):
    """(states, how) for the full-coverage references of `game`."""
    states = set()
    _meta, changes = probes.load_full_variants(game)
    for change in changes:
        for probe in change.probes:
            states.add(frozenset(probes._state(probe['state'])))
    found, mode = wellformed.walk(base_text, exhaustive=True,
                                  limit=behaviour.EXHAUSTIVE_LIMIT)
    if mode == 'exhaustive':
        states.update(found)
        how = 'full probes + all {} reachable states'.format(len(found))
    else:
        found, _m = wellformed.walk(base_text, games=behaviour.BASE_GAMES,
                                    seed=0)
        states.update(found)
        for change in changes:
            more, _m = wellformed.walk(
                probes.variant_text(base_text, change),
                games=behaviour.VARIANT_GAMES, seed=1)
            states.update(more)
        how = 'full probes + {} base games + {} per full variant'.format(
            behaviour.BASE_GAMES, behaviour.VARIANT_GAMES)
    return sorted(states, key=lambda s: sorted(map(repr, s))), how


def display_interventions(nodes, grouping, procedure):
    """[(group index, Intervention or None, error or None)] for every
    displayed group of `grouping` except its setup group. Ownership is
    split against the rule level (every displayed group a unit). Never
    raises: a failure is returned as its error text."""
    from lgref.identify.v2 import OwnershipIndex
    setup = frozenset(grouping.info.get('setup') or ())
    context = [(frozenset(g), frozenset()) for g in grouping.groups]
    index = None
    out = []
    for k, group in enumerate(grouping.groups):
        if setup and frozenset(group) == setup:
            continue
        try:
            protected = ()
            if procedure == 'delete_group':
                removed, relaxed = set(group), {}
            else:
                if index is None:
                    index = OwnershipIndex(nodes)
                rule = index.split(frozenset(group), frozenset(), context)
                removed, relaxed = removed_by_ablation(rule)
                protected = rule.protected_clause_ids
            forms = ablate_forms(nodes, set(removed), relaxed or None)
            out.append((k, Intervention(k, removed, relaxed,
                                        to_text(forms), procedure,
                                        protected), None))
        except Exception as error:                # noqa: BLE001
            out.append((k, None, '{}: {}'.format(type(error).__name__,
                                                 error)))
    return out


def failed_row(game, method, procedure, group, reason):
    """The row of a removal that could not be built or evaluated."""
    return {'game': game, 'method': method, 'procedure': procedure,
            'draw': None, 'group': group, 'empty': False, 'valid': False,
            'invalid_reason': 'build failed: ' + reason, 'changes': False,
            'touched': [], 'n_relaxed': 0, 'n_protected': 0,
            'changes_by_ref': {}, 'scatter': None, 'n_changed_atoms': None}


def compare_changed(ca, cr, owners=None, rule=None):
    """`ablation_metrics.compare` from CHANGED sets only: with a and r
    the atoms of the candidate and of the reference, and ca = a ^ base,
    cr = r ^ base, a ^ r = ca ^ cr, so the same numbers come from the
    small changed sets, without keeping any whole behaviour."""
    from lgref.bench import ablation_metrics as am
    collateral = ca - cr
    shortfall = cr - ca
    diff = ca ^ cr
    out = {'exactness': len(diff), 'collateral': len(collateral),
           'shortfall': len(shortfall),
           'exactness_by_kind': am.kind_counts(diff),
           'collateral_by_kind': am.kind_counts(collateral),
           'shortfall_by_kind': am.kind_counts(shortfall)}
    if owners is not None:
        damaged, unowned = {}, 0
        for atom in collateral:
            hit = [o for o, atoms_o in owners.items()
                   if o != rule and atom in atoms_o]
            if not hit:
                unowned += 1
            for o in hit:
                damaged[o] = damaged.get(o, 0) + 1
        out['rules_broken'] = sorted(damaged)
        out['damage_by_rule'] = damaged
        out['collateral_unowned'] = unowned
    return out


class _Refs(object):
    """What the measure keeps of one game's references: each reference
    removal's CHANGED atoms (r ^ base) and its change, and the base
    behaviour and atoms. The whole reference behaviours are dropped as
    soon as their changed atoms are known (homestead's 50 references
    held whole took over 7 GB, 2026-12-06)."""

    def __init__(self, game, base_text, states):
        from lgref.bench import ablation_metrics as am
        self.states = states
        self.base = behaviour.behaviour(base_text, states)
        self.base_atoms = am.atoms(self.base)
        self.changes, self.changed, self.touched = {}, {}, {}
        for change in probes.load_full_variants(game)[1]:
            text = probes.variant_text(base_text, change)
            atoms = am.atoms(behaviour.behaviour(text, states))
            self.changes[change.id] = change
            self.changed[change.id] = (None if atoms is None else
                                       am.changed(atoms, self.base_atoms))
            self.touched[change.id] = ex.edited_statements(base_text, text)
            del atoms
        self.owners = {cid: c for cid, c in self.changed.items()
                       if c is not None}
        # the second analysis (removal-measure-reachable-declaration.md):
        # the states of S each reference variant can reach
        from lgref.bench import reachable
        exhaustive = len(states) and self._exhaustive(game, base_text)
        self.reach = {}
        for change in probes.load_full_variants(game)[1]:
            self.reach[change.id] = reachable.reach_sets(
                states, probes.variant_text(base_text, change), exhaustive,
                behaviour.EXHAUSTIVE_LIMIT, behaviour.VARIANT_GAMES)

    @staticmethod
    def _exhaustive(game, base_text):
        _found, mode = wellformed.walk(base_text, exhaustive=True,
                                       limit=behaviour.EXHAUSTIVE_LIMIT)
        return mode == 'exhaustive'


def evaluate(refs, job):
    """One removal's row, as `experiments._evaluate` measures it, minus
    the behavioural agreement (precision and recall against each
    reference), which no declared metric reads and which needs the
    whole reference behaviours. Never raises."""
    from lgref.bench import ablation_metrics as am
    from lgref.bench import reachable
    (game, method, procedure, index, text, touched, empty, n_relaxed,
     n_protected, draw) = job
    try:
        cand = behaviour.behaviour(text, refs.states)
        valid, reason = (False, 'empty') if empty else behaviour.validity(
            text, refs.states, cand, base=refs.base)
        row = {'game': game, 'method': method, 'procedure': procedure,
               'draw': draw, 'group': index, 'empty': empty,
               'valid': valid, 'invalid_reason': None if valid else reason,
               'changes': (not empty) and behaviour.changes_anything(
                   refs.base, cand),
               'touched': sorted(touched), 'n_relaxed': n_relaxed,
               'n_protected': n_protected, 'changes_by_ref': {}}
        cand_atoms = am.atoms(cand)
        del cand
        ca = (am.changed(cand_atoms, refs.base_atoms)
              if cand_atoms is not None else None)
        row['scatter'] = (am.scatter(ca, refs.owners)
                          if ca is not None else None)
        row['n_changed_atoms'] = len(ca) if ca is not None else None
        for cid, change in refs.changes.items():
            results = probes.run_probes(text, change)
            passed = sorted(p for p, (ok, _r) in results.items() if ok)
            ref_touched = refs.touched[cid]
            union = set(touched) | ref_touched
            cr = refs.changed[cid]
            entry = row['changes_by_ref'][cid] = {
                'probes_passed': passed, 'n_probes': len(results),
                'all_probes': len(passed) == len(results),
                'edit_jaccard': (len(set(touched) & ref_touched)
                                 / float(len(union)) if union else None),
                'ablation': (compare_changed(ca, cr, refs.owners, cid)
                             if ca is not None and cr is not None
                             else None)}
            reach = getattr(refs, 'reach', {}).get(cid)
            if reach is not None and ca is not None and cr is not None:
                for name in ('primary', 'sampled'):   # second analysis
                    keep = reach[name]
                    entry['ablation_reach_' + name] = compare_changed(
                        reachable.restrict(ca, keep),
                        reachable.restrict(cr, keep), refs.owners, cid)
        return row
    except Exception as error:                    # noqa: BLE001
        return failed_row(game, method, procedure, index,
                          '{}: {}'.format(type(error).__name__, error))


# ---- the cache of the reference side (#499, round time) --------------------
#
# The state set, the base behaviour and each full reference's changed
# atoms depend only on the game's description, its full references and
# the measuring code, never on the method measured. They are stored once
# per KEY and reused; so is each removal's row, by its text. A changed
# description, reference file or measuring module gives a new key, so a
# stale entry is never read.

_KEYED_SOURCES = ('behaviour.py', 'probes.py', 'wellformed.py',
                  'ablation_metrics.py', 'v22_display.py', 'reachable.py')


def cache_key(game, base_text):
    """SHA-256 of everything the reference side depends on."""
    import hashlib
    h = hashlib.sha256(base_text.encode('utf-8'))
    with open(os.path.join(probes.FULL_VARIANT_DIR, game + '.yaml'),
              'rb') as handle:
        h.update(handle.read())
    here = os.path.dirname(os.path.abspath(__file__))
    for name in _KEYED_SOURCES:
        with open(os.path.join(here, name), 'rb') as handle:
            h.update(handle.read())
    return h.hexdigest()[:16]


def _load_refs(game, base_text, cache):
    """(states, how, refs, seconds, from cache)."""
    import gzip
    import pickle  # nosec B403: our own cache files, written below
    started = time.time()
    path = None
    if cache:
        os.makedirs(cache, exist_ok=True)
        path = os.path.join(cache, 'refs_{}_{}.pkl.gz'.format(
            game, cache_key(game, base_text)))
        if os.path.exists(path):
            with gzip.open(path, 'rb') as handle:
                states, how, fields = pickle.load(handle)  # nosec B301
            refs = _Refs.__new__(_Refs)
            refs.__dict__.update(fields)
            return states, how, refs, time.time() - started, True
    states, how = full_state_set(game, base_text)
    refs = _Refs(game, base_text, states)
    if path:
        # Plain data only: an instance pickled while this module runs as
        # __main__ (python -m) could not be read back from an import.
        with gzip.open(path + '.tmp', 'wb') as handle:
            pickle.dump((states, how, dict(refs.__dict__)), handle,
                        protocol=4)
        os.replace(path + '.tmp', path)
    return states, how, refs, time.time() - started, False


class _RowCache(object):
    """Rows by removal text, kept in a JSON-lines file per game and key."""

    def __init__(self, cache, game, key):
        import hashlib
        self._hash = lambda text: hashlib.sha256(
            text.encode('utf-8')).hexdigest()
        self.rows, self.path = {}, None
        if cache:
            self.path = os.path.join(cache, 'rows_{}_{}.jsonl'.format(
                game, key))
            if os.path.exists(self.path):
                with open(self.path) as handle:
                    for line in handle:
                        entry = json.loads(line)
                        self.rows[entry['text']] = entry['row']

    def get(self, text):
        return self.rows.get(self._hash(text))

    def put(self, text, row):
        digest = self._hash(text)
        self.rows[digest] = row
        failed = str(row.get('invalid_reason') or '').startswith(
            'build failed')
        if self.path and not failed:
            with open(self.path, 'a') as handle:
                handle.write(json.dumps({'text': digest, 'row': row},
                                        default=list) + '\n')


def game_rows(game, groupings, cache=None):
    """(rows, setup) for one game; `groupings` is {method: Grouping}.
    Identical removal texts are evaluated once. With `cache` (a
    directory), the reference side and every removal's row are read
    from it when present and stored otherwise; the rows are the same
    either way (tested)."""
    from lgref.bench import catalog
    started = time.time()
    with open(catalog.game_path(game)) as handle:
        base_text = handle.read()
    nodes = ex._nodes(game)
    states, how, refs, ref_seconds, cached = _load_refs(game, base_text,
                                                        cache)
    store = _RowCache(cache, game, cache_key(game, base_text)
                      if cache else None)
    rows, evaluated, reused = [], 0, 0
    for method, grouping in groupings.items():
        for procedure in PROCEDURES:
            for k, item, error in display_interventions(nodes, grouping,
                                                        procedure):
                if item is None:
                    rows.append(failed_row(game, method, procedure, k,
                                           error))
                    continue
                touched = {int(n.split('#')[1]) for n in item.removed}
                touched |= {int(n.split('#')[1]) for n in item.relaxed}
                job = (game, method, procedure, k, item.text, touched,
                       item.empty,
                       sum(len(p) for p in item.relaxed.values()),
                       len(item.protected), None)
                found = store.get(item.text)
                if found is None:
                    found = evaluate(refs, job)
                    store.put(item.text, found)
                    evaluated += 1
                else:
                    reused += 1
                row = dict(found)
                row.update(game=game, method=method, procedure=procedure,
                           group=k, touched=sorted(touched),
                           empty=item.empty,
                           n_relaxed=job[7], n_protected=job[8])
                if item.empty:
                    row.update(valid=False, invalid_reason='empty',
                               changes=False)
                rows.append(row)
    setup = {'state_set': how, 'n_states': len(states),
             'changes': {cid: {'kind': c.kind, 'rule': c.rule,
                               'touched': sorted(refs.touched[cid])}
                         for cid, c in refs.changes.items()},
             'reach': {cid: {'mode': r['mode'],
                             'n_primary': len(r['primary']),
                             'n_sampled': len(r['sampled'])}
                       for cid, r in getattr(refs, 'reach', {}).items()},
             'seconds': round(time.time() - started, 1),
             'reference_seconds': round(ref_seconds, 1),
             'references_cached': cached,
             'removals_evaluated': evaluated, 'removals_reused': reused}
    return rows, setup


def run(games, methods, seed=0, out=None, cache=None):
    """The record for `games`. With `out`, the record is written after
    every game, and games already in an existing `out` (same methods)
    are kept, not run again, so a stopped run resumes."""
    from lgref.bench.experiments import grouping_for
    record = {'commit': ex.commit(), 'games': [], 'methods': list(methods),
              'seed': seed, 'rows': [], 'setup': {}}
    if out and os.path.exists(out):
        with open(out) as handle:
            old = json.load(handle)
        if old.get('methods') == list(methods) and old.get('seed') == seed:
            record = old
            record.setdefault('resumed_at', []).append(ex.commit())
    for game in games:
        if game in record['setup']:
            continue
        started = time.time()
        nodes = ex._nodes(game)
        groupings = {m: grouping_for(m, nodes, seed) for m in methods}
        rows, setup = game_rows(game, groupings, cache)
        record['rows'].extend(rows)
        record['setup'][game] = setup
        record['games'].append(game)
        ex._progress('{}: {} removals, {:.0f}s'.format(
            game, len(rows), time.time() - started))
        if out:
            with open(out, 'w') as handle:
                json.dump(record, handle, indent=1, sort_keys=True,
                          default=list)
    return record


def merge(parts):
    """One record from per-game records of the same methods and seed
    (games run in parallel), in the order of `catalog`'s games."""
    from lgref.bench import catalog
    first = parts[0]
    for part in parts[1:]:
        if (part['methods'], part['seed']) != (first['methods'],
                                               first['seed']):
            raise ValueError('parts measure different methods or seeds')
    order = [g for g in catalog.existing()
             if any(g in p['setup'] for p in parts)]
    out = {'commit': ','.join(sorted({p['commit'] for p in parts})),
           'methods': first['methods'], 'seed': first['seed'],
           'games': order, 'rows': [], 'setup': {}}
    for game in order:
        part = next(p for p in parts if game in p['setup'])
        out['rows'].extend(r for r in part['rows'] if r['game'] == game)
        out['setup'][game] = part['setup'][game]
    return out


# ---- scoring ----------------------------------------------------------------

def rules_of(record, games=None):
    """[(game, rule)] with at least one full reference variant."""
    return sorted({(g, c['rule']) for g, s in record['setup'].items()
                   for c in s['changes'].values()
                   if games is None or g in games})


def closest_by_rule(record, method, procedure):
    """{(game, rule): (row, ablation metrics, change id)}."""
    best = {}
    for row in record['rows']:
        if row['method'] != method or row['procedure'] != procedure \
                or not row['valid'] or row['empty'] or not row['changes']:
            continue
        changes = record['setup'][row['game']]['changes']
        for cid, agree in row['changes_by_ref'].items():
            ablation = agree.get('ablation')
            if ablation is None:
                continue
            key = (row['game'], changes[cid]['rule'])
            rank = (ablation['exactness'], ablation['collateral'],
                    row['group'])
            if key not in best or rank < best[key][0]:
                best[key] = (rank, row, ablation, cid)
    return {k: v[1:] for k, v in best.items()}


def outcome(a, b):
    """+1 if a is better (smaller) than b, 0 a tie, -1 worse; a missing
    value (no valid removal) is worse than any value."""
    ra = (1, 0) if a is None else (0, a)
    rb = (1, 0) if b is None else (0, b)
    return (ra < rb) - (ra > rb)


def wins_ties_losses(record, a, b, procedure, key, games=None):
    value = dict((m[0], m[2]) for m in METRICS)[key]
    ca = closest_by_rule(record, a, procedure)
    cb = closest_by_rule(record, b, procedure)
    got = []
    for rule in rules_of(record, games):
        va = value(ca[rule][1]) if rule in ca else None
        vb = value(cb[rule][1]) if rule in cb else None
        got.append(outcome(va, vb))
    return got.count(1), got.count(0), got.count(-1)


def wins_ties_losses_both_valid(record, a, b, procedure, key, games=None):
    """D(b) (amendment 3): (wins, ties, losses, {game: both-valid rules})
    of method `a` against `b`, counted ONLY on the covered rules where
    both methods have a valid closest displayed-group removal."""
    value = dict((m[0], m[2]) for m in METRICS)[key]
    ca = closest_by_rule(record, a, procedure)
    cb = closest_by_rule(record, b, procedure)
    got, per_game = [], {}
    for rule in rules_of(record, games):
        per_game.setdefault(rule[0], 0)
        if rule not in ca or rule not in cb:
            continue
        per_game[rule[0]] += 1
        got.append(outcome(value(ca[rule][1]), value(cb[rule][1])))
    return got.count(1), got.count(0), got.count(-1), per_game


#: The random-grouping control of "neither matches" (amendment 5).
CONTROL = 'random_matched'


def d_b(record, a, b, procedure, key='exact', control=None, games=None):
    """D(b) with "neither matches" (amendments 3 and 5): over the rules
    where both methods have a valid closest displayed-group removal; a
    rule where neither method's value is smaller than the control's
    closest valid removal (a record of `CONTROL`'s displayed-group
    removals) is a tie and counted as "neither matches". Without a
    control record it is amendment 3's D(b). Returns {'wins', 'ties',
    'losses', 'both': {game: n}, 'no_match': {game: n}}."""
    value = dict((m[0], m[2]) for m in METRICS)[key]
    ca = closest_by_rule(record, a, procedure)
    cb = closest_by_rule(record, b, procedure)
    cc = closest_by_rule(control, CONTROL, procedure) if control else {}
    out = {'wins': 0, 'ties': 0, 'losses': 0, 'both': {}, 'no_match': {}}
    for rule in rules_of(record, games):
        out['both'].setdefault(rule[0], 0)
        out['no_match'].setdefault(rule[0], 0)
        if rule not in ca or rule not in cb:
            continue
        out['both'][rule[0]] += 1
        va, vb = value(ca[rule][1]), value(cb[rule][1])
        if rule in cc:
            vc = value(cc[rule][1])
            if not (va < vc or vb < vc):
                out['no_match'][rule[0]] += 1
                out['ties'] += 1
                continue
        o = outcome(va, vb)
        out['wins' if o == 1 else 'ties' if o == 0 else 'losses'] += 1
    return out


def validity_by_game(record, method, procedure):
    """{game: (valid removals, displayed groups)} and the total, the
    validity rate reported beside D(b). A removal is valid when the game
    it leaves is valid and something was removed."""
    out = {}
    for row in record['rows']:
        if row['method'] != method or row['procedure'] != procedure:
            continue
        valid, total = out.get(row['game'], (0, 0))
        out[row['game']] = (valid + int(bool(row['valid'])
                                        and not row['empty']), total + 1)
    total = (sum(v for v, _n in out.values()),
             sum(n for _v, n in out.values()))
    return out, total


def exact_rules(record, method, procedure, games=None):
    """Rules whose closest displayed-group removal is exact."""
    c = closest_by_rule(record, method, procedure)
    return sum(1 for r in rules_of(record, games)
               if r in c and c[r][1]['exactness'] == 0)


def validity(record, method, procedure, games=None):
    """(valid removals, removals)."""
    rows = [r for r in record['rows'] if r['method'] == method
            and r['procedure'] == procedure
            and (games is None or r['game'] in games)]
    return sum(1 for r in rows if r['valid']), len(rows)


def playout_rows(record, games=20, max_plies=60):
    """Play-outs (Metric 9) of every method's closest displayed-group
    removal of each rule against that rule's reference removal (the
    reading it was closest to), as `experiments.trace_rows` does for
    the targeted rules. No-effect readings are not played."""
    from lgref.bench import catalog, traces
    from lgref.bench.experiments import grouping_for
    rows, built = [], {}
    seed = record.get('seed', 0)
    for method in record['methods']:
        for procedure in PROCEDURES:
            closest = closest_by_rule(record, method, procedure)
            for (game, rule), (row, _ab, cid) in sorted(closest.items()):
                kinds = record['setup'][game]['changes']
                if kinds[cid]['kind'] == 'no_effect':
                    continue
                key = (game, method, procedure)
                if key not in built:
                    nodes = ex._nodes(game)
                    built[key] = {k: item for k, item, _e in
                                  display_interventions(
                                      nodes, grouping_for(method, nodes,
                                                          seed),
                                      procedure) if item is not None}
                with open(catalog.game_path(game)) as handle:
                    base_text = handle.read()
                change = {c.id: c for c in
                          probes.load_full_variants(game)[1]}[cid]
                got = traces.play_out(probes.variant_text(base_text,
                                                          change),
                                      built[key][row['group']].text,
                                      games=games, max_plies=max_plies)
                got.update(game=game, method=method, procedure=procedure,
                           rule=rule, change=cid, group=row['group'],
                           exact=traces.exact(got))
                rows.append(got)
    return rows


def main(argv=None):
    from lgref.bench import catalog
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = parser.add_subparsers(dest='what', required=True)
    run_p = sub.add_parser('run')
    run_p.add_argument('--split', default='dev')
    run_p.add_argument('--games', default='')
    run_p.add_argument('--methods', required=True)
    run_p.add_argument('--out', required=True)
    run_p.add_argument('--cache', default=None,
                       help='directory caching the reference side and rows')
    merge_p = sub.add_parser('merge')
    merge_p.add_argument('--out', required=True)
    merge_p.add_argument('parts', nargs='+')
    play_p = sub.add_parser('playouts')
    play_p.add_argument('--record', required=True)
    play_p.add_argument('--out', required=True)
    args = parser.parse_args(argv)
    if args.what == 'playouts':
        with open(args.record) as handle:
            record = json.load(handle)
        out = {'commit': ex.commit(), 'source': args.record,
               'rows': playout_rows(record),
               'command': ' '.join(sys.argv)}
        with open(args.out, 'w') as handle:
            json.dump(out, handle, indent=1, sort_keys=True, default=list)
        return
    if args.what == 'merge':
        with open(args.out, 'w') as handle:
            json.dump(merge([json.load(open(p)) for p in args.parts]),
                      handle, indent=1, sort_keys=True, default=list)
        return
    games = args.games.split(',') if args.games else \
        catalog.in_split(args.split)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    record = run(games, args.methods.split(','), out=args.out,
                 cache=args.cache)
    record['command'] = ' '.join(sys.argv)
    with open(args.out, 'w') as handle:
        json.dump(record, handle, indent=1, sort_keys=True, default=list)


if __name__ == '__main__':
    main()
