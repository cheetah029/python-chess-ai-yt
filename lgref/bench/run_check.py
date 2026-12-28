"""Are the records of a run those of this game, this method and these groups? Asked before anything is scored (2026-12-28).

A record is a file named after a game and a method, and a name can outlive what it names: `lgref_v23` was round 12k at the
first freeze and is 12l since; eleven game files were repaired after the first runs. The review before the last freeze showed that the scorer
took such a record without a word. `problems` returns what is wrong, as text, and the scorer refuses to go on if there is anything:

- the game text and the list of reference removals were the same at the record's commit as now, and so was the method if it is V2.3's;
- the reasoner and the measuring code were the same, or are known to give the same rows (`SAME_ROWS`);
- the removal check has one row for every group shown now and every procedure, removing the same statements; none failed to build;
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
#: what decides the rows of a removal besides the groups: the reasoner and the measuring modules (v22_display's cache key)
MEASURE = ('src/ggp', 'lgref/bench/behaviour.py', 'lgref/bench/probes.py', 'lgref/bench/wellformed.py', 'lgref/bench/ablation_metrics.py',
           'lgref/bench/v22_display.py')
#: commits whose measuring code differs from now but gives the same rows, and how that was found out
SAME_ROWS = {}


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
    if os.path.exists(os.path.join(REPO, full)) and _then(commit, full) != _now(full):
        out.append('the reference removals were others at %s' % commit[:7])
    if ours and not _same_method(commit):
        out.append('V2.3 was another method at %s' % commit[:7])
    if played and commit[:7] not in SAME_ROWS and _git('diff', '--quiet', commit, '--', *MEASURE) is None:
        out.append('removals were measured with other code at %s' % commit[:7])
    targeted = os.path.relpath(os.path.join(probes.VARIANT_DIR, game + '.yaml'), REPO)
    if played and os.path.exists(os.path.join(REPO, targeted)) and _then(commit, targeted) != _now(targeted):
        out.append('the targeted changes were others at %s' % commit[:7])
    return out


def row_problems(record, game, methods):
    """Rows that are of no use or not of this record: of another game or method, not built, or without a measurement."""
    rows, out = record['rows'], []
    changes = set(((record.get('setup') or {}).get(game) or {}).get('changes') or ())
    other = [r for r in rows if r['game'] != game or r['method'] not in methods]
    failed = [r for r in rows if str(r.get('invalid_reason') or '').startswith('build failed')]
    if other:
        out.append('%d rows are of another game or method' % len(other))
    if failed:
        out.append('%d removals failed to build (%s)' % (len(failed), failed[0]['invalid_reason'][:80]))
    if not changes:
        out.append('it names no reference removal')
    if any(set(r.get('changes_by_ref') or ()) != changes for r in rows if r not in failed):
        out.append('some removals were not compared with every reference removal')
    missing = sorted(set(methods) - {r['method'] for r in rows})
    if missing:
        out.append('no row of %s' % ', '.join(missing))
    return out


def removal_problems(record, game, method, nodes, grouping):
    """The rows of one method against the groups it gives now."""
    from lgref.bench import v22_display as vd
    rows = [r for r in record['rows'] if r['game'] == game and r['method'] == method]
    out = row_problems(record, game, {method})
    failed = any('failed to build' in x for x in out)
    want = collections.Counter()
    for procedure in vd.PROCEDURES:
        for k, item, _error in vd.display_interventions(nodes, grouping, procedure):
            want[procedure, k, _touched(nodes, item)] += 1
    have = collections.Counter((r['procedure'], r['group'], tuple(sorted(r['touched']))) for r in rows)
    if not failed and want != have:
        out.append('its %d removals are not those of the groups of now (%d; %d differ)' % (
            sum(have.values()), sum(want.values()), sum(((want - have) + (have - want)).values())))
    return out


def _touched(nodes, item):
    index = {n.node_id: n.index for n in nodes}
    return tuple(sorted({index[s] for s in set(item.removed) | set(item.relaxed or ())})) if item is not None else ()


def rewording_problems(record, game, methods, names, sizes=None):
    """The rows of the rewording test. `sizes`: {rewording: (statements before, after)} as of now."""
    out, seen = [], collections.Counter()
    for r in record['rows']:
        if r['game'] != game:
            out.append('it has rows of another game')
        elif r['method'] in methods:
            if not 0 <= r['f1'] <= 1:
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
                with open(path) as handle:
                    load[stem] = json.load(handle)
        return load[stem]

    def say(stem, what):
        found.extend('%s: %s' % (stem, x) for x in what)
    if game not in vd.NO_REMOVAL_GAMES:
        for m in (ours,) + tuple(versions):
            stem = 'disp_%s_%s' % (game, m)
            if record(stem):
                say(stem, commit_problems(game, load[stem]['commit'], m == ours, True))
                say(stem, removal_problems(load[stem], game, m, nodes, groupings[m]))
        stem = 'egc_%s' % game
        if record(stem):
            say(stem, commit_problems(game, load[stem]['commit'], True, True))
            say(stem, row_problems(load[stem], game, {'%s|%s' % p for m in versions for p in ((ours, m), (m, ours))}
                                   | {m + '@min' for m in (ours,) + tuple(versions)}))
    for m in exp1:
        stem = 'exp1_%s_%s' % (game, m)
        if record(stem):
            say(stem, commit_problems(game, load[stem]['commit'], m == ours, True))
            say(stem, row_problems(load[stem], game, {m}))
    stem = 'inv_%s' % game
    if record(stem):
        with open(catalog.game_path(game)) as handle:
            forms = parse_infix(handle.read())
        sizes = {name: (len(forms), len(rewrites.rewrite(name, forms, seed=0)[0])) for name in names}
        say(stem, rewording_problems(load[stem], game, {ours, *compared}, names, sizes))
        for commit, m in sorted({(r.get('commit') or load[stem].get('commit') or '', r['method'] == ours) for r in load[stem]['rows']}):
            say(stem, commit_problems(game, commit, m))
    return found
