"""Are the records of a run those of this game, this method and these groups? Asked before anything is scored (2026-12-28).

A record is a file named after a game and a method, and a name can outlive what it names: `lgref_v23` was round 12k at the
first freeze and is 12l since; eleven game files were repaired after the first runs. The review before the last freeze showed that the scorer
took such a record without a word. `problems` returns what is wrong, as text, and the scorer refuses to go on if there is anything:

- the game text and the list of reference removals were the same at the record's commit as now, and so was the method if it is V2.3's;
- the reasoner and the measuring code were the same, or are known to give the same rows (`SAME_ROWS`);
- the removal check has one row for every group shown now and every procedure, removing the same statements; none failed to build;
- the older versions' rewording rows were made with this grouping code, or their groups were compared with those of now (`older_problems`);
- the rewording test has exactly the 17 rewordings and all seeds, each once, made with the text that the rewording gives now.
"""
import collections
import functools
import os
import subprocess  # nosec B404: git on this repository

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
SEEDS = (0, 1, 2, 3, 4)
#: rewordings whose text was repaired, and the commit since when it is right: for every game, or for the games named
REPAIRED = [(('extract', 'next_helper', 'legal_helper', 'share_condition'), None, 'ac50986'),
            (('successor_relation', 'successor_block', 'keyword_reads', 'guarded_successor'),
             ('kuhnpoker', 'leducholdem', 'holdem_mini', 'go_5x5'), 'ac50986'),
            (('inline',), ('muddychildren', 'cherylsbirthday', 'russiancards'), 'e0f03d5aa5337419cea8536376a23c7a520db1ed'),
            (('permute',), ('cherylsbirthday', 'russiancards'), 'e0f03d5aa5337419cea8536376a23c7a520db1ed'),
            (('extract',), ('go_5x5', 'yahtzee'), 'e0f03d5aa5337419cea8536376a23c7a520db1ed')]
METHOD = ('lgref/identify', 'lgref/bench/methods.py')       # what decides V2.3's groups
#: what decides the rows of a removal besides the groups: the reasoner and the measuring modules
MEASURE = ('src/ggp', 'lgref/bench/behaviour.py', 'lgref/bench/probes.py', 'lgref/bench/wellformed.py', 'lgref/bench/ablation_metrics.py',
           'lgref/bench/v22_display.py', 'lgref/bench/interventions.py', 'lgref/bench/experiments.py', 'lgref/bench/equal_count.py')
#: commits whose measuring code (for one game: whose reference removals) differs from now but gives the same rows, and how that is known
_PLAYED = ('the older versions played again on 2026-12-28 at 28766b2, every row identical, but for yahtzee, gardner_minichess and checkers_8x8, which were '
           'not played again: there it rests on the other games and on the change itself (runs/unexamined, "Older records played again")')
SAME_ROWS = {'1fbe3ec': _PLAYED, '54f70bc': _PLAYED, 'c9fc9fc': _PLAYED, '8ffde86': _PLAYED,
             '923d581': 'only `experiments.commit` changed since: it looks at src/ too', ('battleship_mini', '1fbe3ec'): _PLAYED + ', with the range that one removal got in #663'}
#: {game: a version whose removals did not end there}, known since 2026-12-23, before any result was opened (decisions, E115). That version's removal
#: check and the equal-count check, which needs it, are named as pending; every other comparison of the game is scored (review 39, 2026-12-31).
NEVER_ENDED = {'yahtzee': 'lgref', 'checkers_8x8': 'lgref'}


def _git(*args):
    got = subprocess.run(('git',) + args, cwd=REPO, capture_output=True, text=True)  # nosec B603 B607: fixed program
    return got.stdout if got.returncode == 0 else None


@functools.lru_cache(maxsize=None)
def _then(commit, path):
    return _git('show', '%s:%s' % (commit, path))


@functools.lru_cache(maxsize=None)
def _since(first, commit):
    return subprocess.run(('git', 'merge-base', '--is-ancestor', first, commit), cwd=REPO,  # nosec B603 B607
                          capture_output=True).returncode == 0


@functools.lru_cache(maxsize=None)
def _same_method(commit):
    return _git('diff', '--quiet', commit, '--', *METHOD) is not None


def _now(path):
    with open(os.path.join(REPO, path), encoding='utf-8') as handle:
        return handle.read()


@functools.lru_cache(maxsize=None)
def commit_problems(game, commit, ours, played=False):
    """What differs between the record's commit and now that the record depends on. `played`: it holds removals."""
    from ggp.infix import parse_infix
    from lgref.bench import catalog, probes
    if not commit or not set(commit) <= set('0123456789abcdef') or _git('cat-file', '-e', commit + '^{commit}') is None:
        return ['made at %r, which is no commit of this repository without edits' % (commit,)]
    out, text = [], os.path.relpath(catalog.game_path(game), REPO)
    full = os.path.relpath(os.path.join(probes.FULL_VARIANT_DIR, game + '.yaml'), REPO)
    old = _then(commit, text)
    if old is None or parse_infix(old) != parse_infix(_now(text)):
        out.append('the game text was another one at %s' % commit[:7])
    if played and os.path.exists(os.path.join(REPO, full)) and _then(commit, full) != _now(full) and (game, commit[:7]) not in SAME_ROWS:
        out.append('the reference removals were others at %s' % commit[:7])
    if ours and not _same_method(commit):
        out.append('V2.3 was another method at %s' % commit[:7])
    if played and commit[:7] not in SAME_ROWS and _git('diff', '--quiet', commit, '--', *MEASURE) is None:
        out.append('removals were measured with other code at %s' % commit[:7])
    targeted = os.path.relpath(os.path.join(probes.VARIANT_DIR, game + '.yaml'), REPO)
    if played and os.path.exists(os.path.join(REPO, targeted)) and _then(commit, targeted) != _now(targeted):
        out.append('the targeted changes were others at %s' % commit[:7])
    return out


def reference_changes(game, targeted=False):
    """The ids of the reference removals (or of Experiment 1's targeted changes) as the files have them now."""
    from lgref.bench import probes
    _meta, changes = (probes.load_variants if targeted else probes.load_full_variants)(game)
    return {c.id for c in changes}


def row_problems(record, game, methods, want=None, changes=None):
    """Rows that are of no use or not of this record: of another game or method, not built, or without a measurement.
    `want`: Counter of (method, procedure, group, statements touched, conditions lifted), what the groups of now give; `changes`: the reference
    removals of now."""
    rows, out = record['rows'], []
    listed = set(((record.get('setup') or {}).get(game) or {}).get('changes') or ())
    changes = listed if changes is None else changes
    if listed != changes:
        out.append('its reference removals are not those of now')
    other = [r for r in rows if r['game'] != game or r['method'] not in methods]
    failed = [r for r in rows if str(r.get('invalid_reason') or '').startswith('build failed')]
    if other:
        out.append('%d rows are of another game or method' % len(other))
    if failed:
        out.append('%d removals failed to build (%s)' % (len(failed), failed[0]['invalid_reason'][:80]))
    if not changes:
        out.append('it names no reference removal')
    if any(set(r.get('changes_by_ref') or ()) != changes or not all((x or {}).get('ablation') for x in r['changes_by_ref'].values())
           for r in rows if r not in failed):
        out.append('some removals were not compared with every reference removal')
    missing = sorted(set(methods) - {r['method'] for r in rows})
    if missing:
        out.append('no row of %s' % ', '.join(missing))
    have = collections.Counter((r['method'], r['procedure'], r['group'], tuple(sorted(r['touched'])), r.get('n_relaxed')) for r in rows)
    if want is not None and not failed and want != have:
        out.append('its %d removals are not those of the groups of now (%d; %d differ)' % (
            sum(have.values()), sum(want.values()), sum(((want - have) + (have - want)).values())))
    return out


def shown(nodes, method, grouping):
    """What `row_problems` wants of one method's groups in the removal check."""
    from lgref.bench import v22_display as vd
    return collections.Counter((method, procedure, k, _touched(nodes, item), _lifted(item)) for procedure in vd.PROCEDURES
                               for k, item, _error in vd.display_interventions(nodes, grouping, procedure))


def tried(nodes, method, grouping):
    """The same for Experiment 1: every candidate, not only the groups shown."""
    from lgref.bench import interventions as iv
    return collections.Counter((method, procedure, item.group, _touched(nodes, item), _lifted(item)) for procedure in iv.PROCEDURES
                               for item in iv.build(nodes, grouping, procedure))


def merged(nodes, ours, versions, groupings):
    """(the same for the equal-count check, the numbers of groups it is to compare)."""
    from lgref.bench import equal_count as ec
    from lgref.identify import v2
    g, keys, want, ks = ec._graph(nodes), v2.structural_keys(nodes), collections.Counter(), {'pairwise': {}}
    for m in versions:
        ks['pairwise'][m], pair = ec.pairwise(groupings, ours, m, nodes, g, keys)
        for label, x in pair.items():
            want += shown(nodes, label, x)
    ks['smallest'], least = ec.smallest({m: groupings[m] for m in (ours,) + tuple(versions)}, nodes, g, keys)
    for label, x in least.items():
        want += shown(nodes, label, x)
    return want, ks


def removal_problems(record, game, method, nodes, grouping):
    """The rows of one method against the groups it gives now."""
    return row_problems(record, game, {method}, shown(nodes, method, grouping), reference_changes(game))


def _touched(nodes, item):
    index = {n.node_id: n.index for n in nodes}
    return tuple(sorted({index[s] for s in set(item.removed) | set(item.relaxed or ())})) if item is not None else ()


def _lifted(item):
    """How many conditions of kept statements the removal lifts: with the same statements touched it can still be another removal (review 39)."""
    return sum(len(x) for x in (item.relaxed or {}).values()) if item is not None else 0


def rewording_problems(record, game, methods, names, sizes=None):
    """The rows of the rewording test. `sizes`: {rewording: (statements before, after)} as of now."""
    out, seen = [], collections.Counter()
    for r in record['rows']:
        if r['game'] != game:
            out.append('it has rows of another game')
        elif r['method'] not in methods and not isinstance(r['f1'], (int, float)):
            out.append('%s %s has no score' % (r['method'], r['rewrite']))
        elif r['method'] in methods:
            if not isinstance(r['f1'], (int, float)) or not 0 <= r['f1'] <= 1:
                out.append('%s %s has no score' % (r['method'], r['rewrite']))
            seen[r['method'], r['rewrite'], r['seed']] += 1
            if sizes and (r['n_before'], r['n_after']) != sizes[r['rewrite']]:
                out.append('%s %s was made with another text' % (r['method'], r['rewrite']))
            commit = r.get('commit') or record.get('commit')
            for which, games, since in REPAIRED:
                if r['rewrite'] in which and (games is None or game in games) and not _since(since, commit):
                    out.append('%s %s is from before its text was repaired' % (r['method'], r['rewrite']))
    want = {(m, name, s) for m in methods for name in names for s in SEEDS}
    if set(seen) - want or want - set(seen):
        out.append('%d of %d scores are missing and %d are extra' % (len(want - set(seen)), len(want), len(set(seen) - want)))
    if any(n > 1 for n in seen.values()):
        out.append('%d scores are there more than once' % sum(n > 1 for n in seen.values()))
    return sorted(set(out))


def older_problems(out, game, made):
    """Rewording rows of older versions made with other grouping code, `made`: {(commit, version)}, count only if tools/plan/v23run/older_groups.py
    found the version's groups unchanged on every text of the game (older_GAME.json). Not asked for the development games, whose
    older groups are pinned by tests."""
    import json
    from lgref.bench import catalog
    other = sorted({m for commit, m in made if commit and not _same_method(commit)})
    if not other or game in catalog.in_split('dev'):
        return []
    path = os.path.join(out, 'older_%s.json' % game)
    if not os.path.exists(path):
        return ['the groups of %s were not compared with those of now' % ', '.join(other)]
    with open(path) as handle:
        got = json.load(handle)
    stale = [] if _same_method(got['commit']) else ['older_%s.json compares with other code than that of now' % game]
    return stale + ['the groups of %s are not those of now' % m for m in other if m not in got['versions'] or any(m == d[1] for d in got['differ'])]


def problems(out, game, ours, versions, compared, groupings, nodes, names, exp1=()):
    """Everything wrong with the records in `out` of one game: [text]. `ours`: V2.3's method; `versions`: the other methods;
    `compared`: those with a rewording test; `names`: the rewordings; `exp1`: the methods with an Experiment 1 record."""
    import json
    from ggp.infix import parse_infix
    from lgref.bench import catalog, rewrites, v22_display as vd
    found, load = [], {}

    def record(stem):
        if stem not in load:
            path = os.path.join(out, stem + '.json')
            if not os.path.exists(path):
                found.append('%s: no record' % stem)
                load[stem] = None
            else:
                try:
                    with open(path) as handle:
                        load[stem] = json.load(handle)
                    if not isinstance(load[stem]['commit'], (str, type(None))) or not isinstance(load[stem]['rows'], list):
                        raise ValueError
                except (ValueError, KeyError, TypeError):
                    found.append('%s: unreadable, or without its commit or rows' % stem)
                    load[stem] = None
        return load[stem]

    def say(stem, what):
        found.extend('%s: %s' % (stem, x) for x in what)
    if game not in vd.NO_REMOVAL_GAMES:
        for m in (ours,) + tuple(versions):
            if m == NEVER_ENDED.get(game):
                continue
            stem = 'disp_%s_%s' % (game, m)
            if record(stem):
                say(stem, commit_problems(game, load[stem]['commit'], m == ours, True))
                say(stem, removal_problems(load[stem], game, m, nodes, groupings[m]))
        stem = 'egc_%s' % game
        if game not in NEVER_ENDED and record(stem):
            say(stem, commit_problems(game, load[stem]['commit'], True, True))
            want, ks = merged(nodes, ours, versions, groupings)
            say(stem, row_problems(load[stem], game, {k[0] for k in want}, want, reference_changes(game)))
            if ((load[stem].get('setup') or {}).get(game) or {}).get('k') != ks:
                say(stem, ['it compares other numbers of groups'])
    for m in exp1:
        stem = 'exp1_%s_%s' % (game, m)
        if record(stem):
            say(stem, commit_problems(game, load[stem]['commit'], m == ours, True))
            say(stem, row_problems(load[stem], game, {m}, tried(nodes, m, groupings[m]), reference_changes(game, True)))
    stem = 'inv_%s' % game
    if record(stem):
        with open(catalog.game_path(game)) as handle:
            forms = parse_infix(handle.read())
        sizes = {name: (len(forms), len(rewrites.rewrite(name, forms, seed=0)[0])) for name in names}
        say(stem, rewording_problems(load[stem], game, {ours, *compared}, names, sizes))
        for commit, m in sorted({(r.get('commit') or load[stem].get('commit') or '', r['method'] == ours) for r in load[stem]['rows']}):
            say(stem, commit_problems(game, commit, m))
        say(stem, older_problems(out, game, {(r.get('commit') or load[stem].get('commit') or '', r['method'])
                                             for r in load[stem]['rows'] if r['method'] in compared}))
    return found
