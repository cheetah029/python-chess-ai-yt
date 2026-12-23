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
the game, each to its natural end, and `behaviour.VARIANT_GAMES` of each
full variant, each stopped after `VARIANT_STOP` x the longest base game
(#627; `full_state_set`). The reference side and every removal are
evaluated chunk by chunk of states from disk (`_StreamRefs`,
`evaluate_stream`), so memory does not grow with the state set.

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
# cache-neutral:begin
from lgref.bench import sampler_order as _sampler  # noqa: E402  (#654)


class _NeutralFile(object):
    """A source read for the cache key without its cache-neutral blocks (#654)."""

    def __init__(self, path, mode='r'):
        self._path, self._mode = path, mode

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def read(self):
        with open(self._path, 'rb') as handle:
            return _sampler.neutral(handle.read())


def _neutral_open(path, mode='r', *a, **k):
    return _NeutralFile(path, mode) if 'b' in mode else open(path, mode, *a, **k)
# cache-neutral:end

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


#: The stop of a full variant's random games, as a multiple of L, the
#: longest of the base description's random games played to their natural
#: end (#627; the value and its evidence: protocol.md, Departures, and
#: docs/paper-a/issue-627-sampler-streaming.md).
VARIANT_STOP = behaviour.VARIANT_STOP

#: The stage under which `full_state_set` uses the sampler of every record
#: made before #627: every random game stopped at 200 plies.
OLD_SAMPLER_STAGE = 'before627'

#: Games that have no removal check at all (#644; user decision
#: 2026-12-21, "Do other tests only"): Monopoly's would take about 100
#: hours at 25 base games (#631). The removal-record builder refuses them,
#: so do the #551 equal-count records (built from the same rows), and the
#: scorer reads no removal record for them (`final_verdict`).
NO_REMOVAL_GAMES = ('monopoly',)


def require_removal_check(game):
    """Raise ValueError if `game` has no removal check (#644)."""
    if game in NO_REMOVAL_GAMES:
        raise ValueError(
            '%s has no removal check (#644, user decision 2026-12-21: '
            'other tests only); its removal and #551 records are never '
            'built' % game)


def full_state_set(game, base_text):
    """(states, how) for the full-coverage references of `game`.

    For a game with more than `behaviour.EXHAUSTIVE_LIMIT` reachable
    states (#627): `behaviour.BASE_GAMES` random games of the base
    description (seed 0), each to its natural end, and
    `behaviour.VARIANT_GAMES` of each full variant (seed 1), each
    stopped after `VARIANT_STOP` x L moves, L the longest base game. A
    variant game that ends by then ends naturally. Under
    `catalog.as_of('before627')` every random game stops at 200 plies,
    as in every record made before then. `full_state_chunks` writes the
    same states, in the same order, to disk without holding them."""
    states = set()
    how = _sample(game, base_text, states.add)
    return sorted(states, key=state_order), how


def state_order(state):
    """The order of S: a state's sorted fact reprs."""
    return sorted(map(repr, state))


def _sample(game, base_text, add):
    """Call `add` on every state of S (repeats included); return `how`.
    Random games keep no state of their own (`walk(keep=False)`), so the
    caller decides what is held."""
    from lgref.bench import catalog
    _meta, changes = probes.load_full_variants(game)
    for change in changes:
        for probe in change.probes:
            add(frozenset(probes._state(probe['state'])))
    found, mode = wellformed.walk(base_text, exhaustive=True,
                                  limit=behaviour.EXHAUSTIVE_LIMIT)
    if mode == 'exhaustive':
        for state in found:
            add(state)
        return 'full probes + all {} reachable states'.format(len(found))
    del found

    def visit(_i, _ply, state):
        add(state)

    if catalog.stage_in_force(OLD_SAMPLER_STAGE):
        wellformed.walk(base_text, games=behaviour.BASE_GAMES, seed=0,
                        keep=False, on_state=visit)
        for change in changes:
            wellformed.walk(probes.variant_text(base_text, change),
                            games=behaviour.VARIANT_GAMES, seed=1,
                            keep=False, on_state=visit)
        return 'full probes + {} base games + {} per full variant'.format(
            behaviour.BASE_GAMES, behaviour.VARIANT_GAMES)
    base_games, variant_games = game_counts(game)
    lengths = []
    wellformed.walk(base_text, games=base_games, seed=0,
                    max_plies=None, keep=False, on_state=visit,
                    on_game=lambda _i, _end, moves: lengths.append(moves))
    longest = max(lengths)
    behaviour._LONGEST[(wellformed.description_id(base_text),
                        behaviour.BASE_GAMES)] = longest
    stop = VARIANT_STOP * longest
    ended = [0, 0]

    def count(_i, end, _moves):
        ended[0] += end != 'max_plies'
        ended[1] += 1

    for change in changes:
        # stop + 1 visited states: plies 0 to stop, so a game whose
        # terminal state is at ply `stop` ends naturally
        wellformed.walk(probes.variant_text(base_text, change),
                        games=variant_games, seed=1,
                        max_plies=stop + 1, keep=False, on_state=visit,
                        on_game=count)
    return ('full probes + {} base games to their natural end (longest '
            '{} moves) + {} per full variant, stopped after {} x {} = '
            '{} moves ({} of {} ended){}'.format(
                base_games, longest, variant_games,
                VARIANT_STOP, longest, stop, ended[0], ended[1],
                '; fewer games (#631)' if game in FEWER_GAMES else ''))


#: Games whose removal check is too costly at `behaviour.BASE_GAMES` and
#: `VARIANT_GAMES` (#631): they use `FEWER_COUNTS` instead, the first
#: games of the same seeded games, each played as the sampler plays it.
#: Listed by the declared cost bound (protocol.md, Departures, #631): a
#: full removal check estimated over 24 hours. Monopoly is over it too,
#: but has no removal check at all (`NO_REMOVAL_GAMES`, #644).
FEWER_GAMES = ('property_mini', 'gardner_minichess', 'yahtzee')

#: (base games, games per full variant) for `FEWER_GAMES`: 25 base games
#: and 1 per full variant (user decision 2026-12-22, to finish by the
#: 23rd). At 25/1 no touching verdict moved on any of the nine development
#: games tried (docs/paper-a/issue-631-fewer-games.md); 25/6 was the
#: setting first chosen.
FEWER_COUNTS = (25, 1)


def game_counts(game):
    """(base games, games per full variant) of `game`'s state set."""
    if game in FEWER_GAMES:
        return FEWER_COUNTS
    return behaviour.BASE_GAMES, behaviour.VARIANT_GAMES


#: States per sorted run when S is built on disk (`full_state_chunks`).
#: Changes memory and time only, never S or its order.
RUN = 5000


def full_state_chunks(game, base_text, path, chunk=None, run=None):
    """Write S to `path` as `_StreamRefs` reads it (one pickled list of
    states per chunk of `chunk` states, in `full_state_set`'s order)
    without holding S: a state is kept as a 128-bit digest to drop
    repeats (#589's `successor_key`), and the states themselves go to
    sorted runs on disk, merged at the end. Returns (number of states,
    how)."""
    import heapq
    import pickle  # nosec B403: our own files, written here
    import tempfile
    chunk = chunk or CHUNK
    run = run or RUN
    seen, buffer, runs = set(), [], []
    spill = tempfile.mkdtemp(prefix='lgref_runs_',
                             dir=os.path.dirname(os.path.abspath(path)))

    def flush():
        if not buffer:
            return
        buffer.sort(key=lambda pair: pair[0])
        name = os.path.join(spill, 'run_{}.pkl'.format(len(runs)))
        with open(name, 'wb') as handle:
            for pair in buffer:
                pickle.dump(pair, handle, protocol=4)
        runs.append(name)
        del buffer[:]

    def add(state):
        key = behaviour.successor_key(state)
        if key in seen:
            return
        seen.add(key)
        buffer.append((state_order(state), state))
        if len(buffer) >= run:
            flush()

    how = _sample(game, base_text, add)
    flush()
    n = len(seen)
    seen.clear()
    merged = heapq.merge(*[_read_stream(r) for r in runs],
                         key=lambda pair: pair[0])

    def parts():
        part = []
        for _key, state in merged:
            part.append(state)
            if len(part) == chunk:
                yield part
                part = []
        if part:
            yield part

    try:
        _dump_stream(path, parts())
    finally:
        import shutil
        shutil.rmtree(spill, ignore_errors=True)
    return n, how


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
        self.base.own_stop = behaviour.own_play_stop(base_text)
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

    def sizes(self):
        """{change id: number of changed atoms}, None where the reference
        does not load (#638: removing nothing scores exactly this)."""
        return {cid: (None if c is None else len(c))
                for cid, c in self.changed.items()}


def reference_sizes(refs):
    """{change id: |reference change|} for `_Refs` or `_StreamRefs`."""
    return refs.sizes()


def evaluate(refs, job):
    """One removal's row, as `experiments._evaluate` measures it, minus
    the behavioural agreement (precision and recall against each
    reference), which no declared metric reads and which needs the
    whole reference behaviours. Never raises. With a `_StreamRefs`, the
    row is built chunk by chunk of states (#627), with the same values."""
    if isinstance(refs, _StreamRefs):
        return evaluate_stream(refs, job)
    from lgref.bench import ablation_metrics as am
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
            row['changes_by_ref'][cid] = {
                'probes_passed': passed, 'n_probes': len(results),
                'all_probes': len(passed) == len(results),
                'edit_jaccard': (len(set(touched) & ref_touched)
                                 / float(len(union)) if union else None),
                'ablation': (compare_changed(ca, cr, refs.owners, cid)
                             if ca is not None and cr is not None
                             else None)}
        return row
    except Exception as error:                    # noqa: BLE001
        return failed_row(game, method, procedure, index,
                          '{}: {}'.format(type(error).__name__, error))


# ---- the streamed reference side (#627) ------------------------------------
#
# Every atom of a behaviour is keyed by its state's index, and everything
# a removal's row reports is a count, a union or a first element over
# atoms: the changed atoms, their kinds, collateral and shortfall against
# each reference, the rules they hit, the first caused defect, whether
# anything changed. So all of it adds up exactly over chunks of S. The
# reference side is written to disk chunk by chunk (the states, the base
# behaviour, each full reference's changed atoms) and every removal is
# evaluated by reading those files in step, so memory holds one chunk of
# each, whatever the number of states.

#: States per chunk. Changes memory and time only, never a result.
CHUNK = 2000


def _chunks(items, size):
    for start in range(0, len(items), size):
        yield start, items[start:start + size]


def _dump_stream(path, parts):
    import pickle  # nosec B403: our own files, written here
    with open(path, 'wb') as handle:
        for part in parts:
            pickle.dump(part, handle, protocol=4)


def _read_stream(path):
    import pickle  # nosec B403: our own files, written by _dump_stream
    with open(path, 'rb') as handle:
        while True:
            try:
                yield pickle.load(handle)  # nosec B301
            except EOFError:
                return


class _StreamRefs(object):
    """The reference side of `_Refs`, kept on disk in chunks of states.

    In memory: the number of states, the chunk bounds, the base roles,
    the full references (changes, touched statements) and which of them
    load. On disk, in `directory`: `states.pkl` (the states, one list
    per chunk), `base.pkl` (the base description's Behaviour of each
    chunk) and `ref_<k>.pkl` (each loading reference's changed atoms
    r ^ base of each chunk)."""

    FIELDS = ('n_states', 'chunk', 'starts', 'base_roles', 'cids',
              'changes', 'touched', 'loads', 'own_stop')

    def __init__(self, game, base_text, states, directory, chunk=CHUNK,
                 progress=None):
        """`states`: the list S, or None when `full_state_chunks` has
        already written `states.pkl` in `directory` with this `chunk`.
        `progress(text)`, if given, is told when each part is done."""
        from lgref.bench import ablation_metrics as am
        os.makedirs(directory, exist_ok=True)
        self.directory = directory
        self.chunk = chunk
        if states is not None:
            _dump_stream(self._path('states'),
                         (part for _s, part in _chunks(states, chunk)))
        sizes = [len(part) for part in _read_stream(self._path('states'))]
        self.starts = [sum(sizes[:k]) for k in range(len(sizes))]
        self.n_states = sum(sizes)
        say = progress or (lambda text: None)
        game_b, base = behaviour.open_for_behaviour(base_text)
        self.base_roles = base.roles
        self.own_stop = behaviour.own_play_stop(base_text)

        def state_parts():
            return zip(self.starts, _read_stream(self._path('states')))

        def base_parts():
            for start, part in state_parts():
                out = _fresh(base)
                if game_b is not None:
                    behaviour.behaviour_at(game_b, base_text, part, out,
                                           start)
                yield out

        _dump_stream(self._path('base'), base_parts())
        say('base behaviour done')
        self.changes, self.touched, self.loads = {}, {}, {}
        self.cids = []
        full = probes.load_full_variants(game)[1]
        for change in full:
            text = probes.variant_text(base_text, change)
            self.changes[change.id] = change
            self.touched[change.id] = ex.edited_statements(base_text, text)
            game_r, ref = behaviour.open_for_behaviour(text)
            self.loads[change.id] = ref.loads
            if not ref.loads:
                continue
            k = len(self.cids)
            self.cids.append(change.id)

            def ref_parts(game_r=game_r, ref=ref, text=text):
                for (start, part), base_c in zip(
                        state_parts(), _read_stream(self._path('base'))):
                    out = _fresh(ref)
                    behaviour.behaviour_at(game_r, text, part, out, start)
                    yield am.changed(am.atoms(out), am.atoms(base_c))

            _dump_stream(self._path('ref_{}'.format(k)), ref_parts())
            say('reference {} of {} done'.format(len(self.changes),
                                                 len(full)))

    def _path(self, name):
        return os.path.join(self.directory, name + '.pkl')

    def sizes(self):
        """{change id: number of changed atoms}, None where the reference
        does not load; summed over the chunks, whose atoms are disjoint
        because each names its state (#638)."""
        out = {cid: None for cid in self.changes}
        for k, cid in enumerate(self.cids):
            out[cid] = sum(len(c) for c in
                           _read_stream(self._path('ref_{}'.format(k))))
        return out

    def parts(self):
        """(start, states, base Behaviour, {cid: changed atoms}) per
        chunk, in order of S; the owners are the loading references, in
        the order `_Refs.owners` has them."""
        streams = [_read_stream(self._path('ref_{}'.format(k)))
                   for k in range(len(self.cids))]
        for start, states, base_c, *crs in zip(
                self.starts, _read_stream(self._path('states')),
                _read_stream(self._path('base')), *streams):
            yield start, states, base_c, dict(zip(self.cids, crs))

    def fields(self):
        return {name: getattr(self, name) for name in self.FIELDS}

    @classmethod
    def opened(cls, directory, fields):
        self = cls.__new__(cls)
        self.directory = directory
        self.__dict__.update(fields)
        return self


def _fresh(like):
    """An empty Behaviour with the loading status and roles of `like`."""
    out = behaviour.Behaviour()
    out.loads, out.error, out.roles = like.loads, like.error, like.roles
    return out


def evaluate_stream(refs, job):
    """`evaluate` over a `_StreamRefs`: the same row, chunk by chunk."""
    from lgref.bench import ablation_metrics as am
    (game, method, procedure, index, text, touched, empty, n_relaxed,
     n_protected, draw) = job
    try:
        kinds = ('exactness', 'collateral', 'shortfall')
        game_c, cand = behaviour.open_for_behaviour(text)
        error, caused, changes = cand.error, None, False
        n_changed, by_type, hit = 0, {}, set()
        per_ref = {cid: {'n': dict.fromkeys(kinds, 0),
                         'kind': {k: am.kind_counts(()) for k in kinds},
                         'damaged': {}, 'unowned': 0}
                   for cid in refs.cids}
        if game_c is None:
            changes = True
        for start, states, base_c, crs in (refs.parts() if game_c
                                           is not None else ()):
            part = _fresh(cand)
            behaviour.behaviour_at(game_c, text, states, part, start)
            if part.error:
                error = part.error
            first = behaviour.first_caused(behaviour._defects(part)
                                           - behaviour._defects(base_c))
            if first is not None and caused is None:
                caused = first
            changes = changes or behaviour.changes_anything(base_c, part)
            ca = am.changed(am.atoms(part), am.atoms(base_c))
            del part
            n_changed += len(ca)
            types, rules = am.scatter_parts(ca, crs)
            for t, n in types.items():
                by_type[t] = by_type.get(t, 0) + n
            hit |= rules
            for cid, cr in crs.items():
                got = per_ref[cid]
                collateral = ca - cr
                for name, atoms_ in (('exactness', ca ^ cr),
                                     ('collateral', collateral),
                                     ('shortfall', cr - ca)):
                    got['n'][name] += len(atoms_)
                    for k, n in am.kind_counts(atoms_).items():
                        got['kind'][name][k] += n
                for atom in collateral:
                    owners = [o for o, atoms_o in crs.items()
                              if o != cid and atom in atoms_o]
                    if not owners:
                        got['unowned'] += 1
                    for o in owners:
                        got['damaged'][o] = got['damaged'].get(o, 0) + 1
        if empty:
            valid, reason = False, 'empty'
        else:
            valid, reason = behaviour.validity_from(
                text, cand.loads, error, caused, refs.base_roles,
                own_stop=getattr(refs, 'own_stop', None))
        row = {'game': game, 'method': method, 'procedure': procedure,
               'draw': draw, 'group': index, 'empty': empty,
               'valid': valid, 'invalid_reason': None if valid else reason,
               'changes': (not empty) and changes,
               'touched': sorted(touched), 'n_relaxed': n_relaxed,
               'n_protected': n_protected, 'changes_by_ref': {}}
        row['scatter'] = (am.scatter_from(by_type, hit) if cand.loads
                          else None)
        row['n_changed_atoms'] = n_changed if cand.loads else None
        for cid, change in refs.changes.items():
            results = probes.run_probes(text, change)
            passed = sorted(p for p, (ok, _r) in results.items() if ok)
            ref_touched = refs.touched[cid]
            union = set(touched) | ref_touched
            ablation = None
            if cand.loads and cid in per_ref:
                got = per_ref[cid]
                ablation = {
                    'exactness': got['n']['exactness'],
                    'collateral': got['n']['collateral'],
                    'shortfall': got['n']['shortfall'],
                    'exactness_by_kind': got['kind']['exactness'],
                    'collateral_by_kind': got['kind']['collateral'],
                    'shortfall_by_kind': got['kind']['shortfall'],
                    'rules_broken': sorted(got['damaged']),
                    'damage_by_rule': dict(sorted(got['damaged'].items())),
                    'collateral_unowned': got['unowned']}
            row['changes_by_ref'][cid] = {
                'probes_passed': passed, 'n_probes': len(results),
                'all_probes': len(passed) == len(results),
                'edit_jaccard': (len(set(touched) & ref_touched)
                                 / float(len(union)) if union else None),
                'ablation': ablation}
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
                  'ablation_metrics.py', 'v22_display.py')


def cache_key(game, base_text):
    """SHA-256 of everything the reference side depends on, the sampler
    in force included (#627)."""
    # cache-neutral:begin
    open = _neutral_open  # noqa: A001  (the sources are hashed without their cache-neutral blocks, #654)
    # cache-neutral:end
    import hashlib
    from lgref.bench import catalog
    h = hashlib.sha256(base_text.encode('utf-8'))
    if catalog.stage_in_force(OLD_SAMPLER_STAGE):
        h.update(OLD_SAMPLER_STAGE.encode('ascii'))
    if catalog.stage_in_force('before630'):
        h.update(b'before630')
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


def _load_stream_refs(game, base_text, cache):
    """(how, `_StreamRefs`, seconds, from cache, temporary directory or
    None). Without `cache` the chunks go to a temporary directory, which
    the caller removes (`shutil.rmtree`) when the game is done."""
    import pickle  # nosec B403: our own cache files, written below
    import shutil
    import tempfile
    started = time.time()
    if cache:
        os.makedirs(cache, exist_ok=True)
        directory = os.path.join(cache, 'stream_{}_{}'.format(
            game, cache_key(game, base_text)))
        meta = os.path.join(directory, 'meta.pkl')
        if os.path.exists(meta):
            with open(meta, 'rb') as handle:
                how, fields = pickle.load(handle)  # nosec B301
            return (how, _StreamRefs.opened(directory, fields),
                    time.time() - started, True, None)
        building = directory + '.tmp'
        shutil.rmtree(building, ignore_errors=True)
        temporary = None
    else:
        building = temporary = tempfile.mkdtemp(prefix='lgref_refs_')
    os.makedirs(building, exist_ok=True)
    _n, how = full_state_chunks(game, base_text,
                                os.path.join(building, 'states.pkl'))
    refs = _StreamRefs(game, base_text, None, building)
    if cache:
        with open(os.path.join(building, 'meta.pkl'), 'wb') as handle:
            pickle.dump((how, refs.fields()), handle, protocol=4)
        os.replace(building, directory)
        refs = _StreamRefs.opened(directory, refs.fields())
    return how, refs, time.time() - started, False, temporary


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
    require_removal_check(game)
    started = time.time()
    with open(catalog.game_path(game)) as handle:
        base_text = handle.read()
    nodes = ex._nodes(game)
    # cache-neutral:begin
    _key = cache_key(game, base_text)
    _order = _sampler.order_for(game, _key, cache)
    _sampler.use(_order)
    # cache-neutral:end
    how, refs, ref_seconds, cached, temporary = _load_stream_refs(
        game, base_text, cache)
    # cache-neutral:begin
    _sampler.remember(cache, game, _key, _order)
    how = {'how': how, 'sampler_order': _order}
    # cache-neutral:end
    try:
        return _game_rows(game, groupings, cache, base_text, nodes, how,
                          refs, ref_seconds, cached, started)
    finally:
        if temporary:
            import shutil
            shutil.rmtree(temporary, ignore_errors=True)


def _game_rows(game, groupings, cache, base_text, nodes, how, refs,
               ref_seconds, cached, started):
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
    sizes = reference_sizes(refs)
    setup = {'state_set': how, 'n_states': refs.n_states,
             'changes': {cid: {'kind': c.kind, 'rule': c.rule,
                               'touched': sorted(refs.touched[cid]),
                               'n_atoms': sizes[cid]}
                         for cid, c in refs.changes.items()},
             'seconds': round(time.time() - started, 1),
             'reference_seconds': round(ref_seconds, 1),
             'references_cached': cached,
             'removals_evaluated': evaluated, 'removals_reused': reused}
    # cache-neutral:begin
    if isinstance(how, dict):
        setup['state_set'], setup['sampler_order'] = how['how'], how['sampler_order']
    # cache-neutral:end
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
        require_removal_check(game)                 # before any grouping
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
