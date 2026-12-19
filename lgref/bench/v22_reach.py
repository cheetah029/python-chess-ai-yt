"""The second removal analysis (removal-measure-reachable-declaration.md),
reported NEXT TO the displayed-group removal check (`v22_display`), which
stays primary and unchanged.

For every displayed-group removal of every method, each reference R's
comparison is recomputed with the atoms restricted to S_R, the states of
S that R can reach (`reachable`): 'primary' (exact for small games,
static for larger ones) and 'sampled' (the variation). The full,
unrestricted comparison is recomputed too, and must equal the primary
measure's stored row (a check on every removal).

The reference side is `v22_display`'s own cached one (same key), so it
is not rebuilt; the S_R sets are cached apart, keyed by this module and
`reachable`. Rows are cached by removal text."""

import argparse
import gzip
import hashlib
import json
import os
import pickle  # nosec B403: our own cache files
import sys
import time

from lgref.bench import experiments as ex
from lgref.bench import probes, reachable
from lgref.bench import v22_display as vd

ANALYSES = ('primary', 'sampled')


def _key(game, base_text, names=('reachable.py', 'v22_reach.py')):
    """The cache key: the reference side's key plus these sources (the
    S_R sets depend on `reachable` only; rows also on this module)."""
    h = hashlib.sha256()
    h.update(vd.cache_key(game, base_text).encode('utf-8'))
    here = os.path.dirname(os.path.abspath(__file__))
    for name in names:
        with open(os.path.join(here, name), 'rb') as handle:
            h.update(handle.read())
    return h.hexdigest()[:16]


def reach_of(game, base_text, states, how, cache):
    """{reference id: reach_sets(...)}, cached."""
    path = None
    if cache:
        path = os.path.join(cache, 'reach_{}_{}.pkl.gz'.format(
            game, _key(game, base_text, ('reachable.py',))))
        if os.path.exists(path):
            with gzip.open(path, 'rb') as handle:
                return pickle.load(handle)  # nosec B301
    from lgref.bench import behaviour
    exhaustive = how.startswith('full probes + all')
    out = {}
    for change in probes.load_full_variants(game)[1]:
        out[change.id] = reachable.reach_sets(
            states, probes.variant_text(base_text, change), exhaustive,
            behaviour.EXHAUSTIVE_LIMIT, behaviour.VARIANT_GAMES)
        ex._progress('{}: S_R of {} ({}): {} primary, {} sampled'.format(
            game, change.id, out[change.id]['mode'],
            len(out[change.id]['primary']), len(out[change.id]['sampled'])))
    if path:
        with gzip.open(path + '.tmp', 'wb') as handle:
            pickle.dump(out, handle, protocol=4)
        os.replace(path + '.tmp', path)
    return out


def compare(ca, cr, owners, rule):
    """`v22_display.compare_changed`, the same dict, with the owner
    breakdown by set intersection (one per owner) in place of a loop over
    every collateral atom and owner (too slow on homestead: tested
    equal)."""
    from lgref.bench import ablation_metrics as am
    collateral = ca - cr
    shortfall = cr - ca
    diff = ca ^ cr
    out = {'exactness': len(diff), 'collateral': len(collateral),
           'shortfall': len(shortfall),
           'exactness_by_kind': am.kind_counts(diff),
           'collateral_by_kind': am.kind_counts(collateral),
           'shortfall_by_kind': am.kind_counts(shortfall)}
    damaged, rest = {}, set(collateral)
    for o, atoms_o in owners.items():
        if o == rule:
            continue
        hit = len(collateral & atoms_o)
        if hit:
            damaged[o] = hit
            rest -= atoms_o
    out['rules_broken'] = sorted(damaged)
    out['damage_by_rule'] = damaged
    out['collateral_unowned'] = len(rest)
    return out


def evaluate(refs, reach, reach_changed, text):
    """{reference id: {'full': ..., 'primary': ..., 'sampled': ...}} for
    one removal (comparisons as `v22_display.compare_changed`), or None
    if the removal does not load."""
    from lgref.bench import ablation_metrics as am
    from lgref.bench import behaviour
    cand = behaviour.behaviour(text, refs.states)
    atoms = am.atoms(cand)
    del cand
    if atoms is None:
        return None
    ca = am.changed(atoms, refs.base_atoms)
    del atoms
    index = reachable.by_state(ca)
    n = len(refs.states)
    out = {}
    for cid in refs.changes:
        cr = refs.changed[cid]
        if cr is None:
            continue
        entry = {'full': compare(ca, cr, refs.owners, cid)}
        for name in ANALYSES:
            entry[name] = compare(
                reachable.restrict(ca, reach[cid][name], n, index),
                reach_changed[cid][name], refs.owners, cid)
        out[cid] = entry
    return out


def game_rows(game, groupings, cache=None):
    from lgref.bench import catalog
    started = time.time()
    with open(catalog.game_path(game)) as handle:
        base_text = handle.read()
    nodes = ex._nodes(game)
    states, how, refs, _sec, cached = vd._load_refs(game, base_text, cache)
    reach = reach_of(game, base_text, states, how, cache)
    n = len(states)
    reach_changed = {
        cid: {name: reachable.restrict(cr, reach[cid][name], n)
              for name in ANALYSES}
        for cid, cr in refs.changed.items() if cr is not None}
    store = vd._RowCache(cache, game, 'reach_' + _key(game, base_text)
                         if cache else None)
    rows, evaluated, reused = [], 0, 0
    for method, grouping in groupings.items():
        for procedure in vd.PROCEDURES:
            for k, item, _error in vd.display_interventions(
                    nodes, grouping, procedure):
                if item is None or item.empty:
                    continue
                found = store.get(item.text)
                if found is None:
                    found = {'by_ref': evaluate(refs, reach, reach_changed,
                                                item.text)}
                    store.put(item.text, found)
                    evaluated += 1
                    if evaluated % 10 == 0:
                        ex._progress('{}: {} removals evaluated, {:.0f}s'
                                     .format(game, evaluated,
                                             time.time() - started))
                else:
                    reused += 1
                rows.append({'game': game, 'method': method,
                             'procedure': procedure, 'group': k,
                             'by_ref': found['by_ref']})
    setup = {'references_cached': cached, 'n_states': n,
             'reach': {cid: {'mode': r['mode'],
                             'n_primary': len(r['primary']),
                             'n_sampled': len(r['sampled'])}
                       for cid, r in reach.items()},
             'removals_evaluated': evaluated, 'removals_reused': reused,
             'seconds': round(time.time() - started, 1)}
    return rows, setup


def run(games, methods, seed=0, out=None, cache=None):
    from lgref.bench.experiments import grouping_for
    record = {'commit': ex.commit(), 'games': [], 'methods': list(methods),
              'seed': seed, 'rows': [], 'setup': {}}
    if out and os.path.exists(out):
        with open(out) as handle:
            old = json.load(handle)
        if old.get('methods') == list(methods) and old.get('seed') == seed:
            record = old
    for game in games:
        if game in record['setup']:
            continue
        nodes = ex._nodes(game)
        groupings = {m: grouping_for(m, nodes, seed) for m in methods}
        rows, setup = game_rows(game, groupings, cache)
        record['rows'].extend(rows)
        record['setup'][game] = setup
        record['games'].append(game)
        ex._progress('{}: {} rows, {:.0f}s'.format(
            game, len(rows), setup['seconds']))
        if out:
            with open(out, 'w') as handle:
                json.dump(record, handle, indent=1, sort_keys=True,
                          default=list)
    return record


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--games', required=True)
    parser.add_argument('--methods', required=True)
    parser.add_argument('--seed', type=int, default=0)
    parser.add_argument('--cache')
    parser.add_argument('--out')
    args = parser.parse_args(argv)
    run(args.games.split(','), args.methods.split(','), args.seed,
        args.out, args.cache)


if __name__ == '__main__':
    sys.exit(main())
