"""Are the records of a run those of this game, this method and these groups? Asked before anything is scored (2026-12-28).

A record is a file named after a game and a method, and a name can outlive what it names: `lgref_v23` was round 12k at the
first freeze and is 12l since; eleven game files were repaired after the first runs. The review before the last freeze showed that the scorer
took such a record without a word. `problems` returns what is wrong, as text, and the scorer refuses to go on if there is anything:

- the game text and the list of reference removals were the same at the record's commit as now, and so was the method if it is V2.3's;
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
            (('inline',), ('muddychildren', 'cherylsbirthday', 'russiancards'), 'e0f03d5aa5337419cea8536376a23c7a520db1ed'),
            (('permute',), ('cherylsbirthday', 'russiancards'), 'e0f03d5aa5337419cea8536376a23c7a520db1ed'),
            (('extract',), ('go_5x5', 'yahtzee'), 'e0f03d5aa5337419cea8536376a23c7a520db1ed')]
METHOD = ('lgref/identify', 'lgref/bench/methods.py')       # what decides V2.3's groups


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
def commit_problems(game, commit, ours):
    """What differs between the record's commit and now that the record depends on."""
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
    return out


def removal_problems(record, game, method, nodes, grouping):
    """The rows of one method against the groups it gives now."""
    from lgref.bench import v22_display as vd
    rows = [r for r in record['rows'] if r['game'] == game and r['method'] == method]
    failed = [r for r in rows if str(r.get('invalid_reason') or '').startswith('build failed')]
    out = ['%d removals failed to build (%s)' % (len(failed), failed[0]['invalid_reason'][:80])] if failed else []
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
        if r['game'] == game and r['method'] in methods:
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
                say(stem, commit_problems(game, load[stem]['commit'], m == ours))
                say(stem, removal_problems(load[stem], game, m, nodes, groupings[m]))
        stem = 'egc_%s' % game
        if record(stem):
            say(stem, commit_problems(game, load[stem]['commit'], True))
            if any(str(r.get('invalid_reason') or '').startswith('build failed') for r in load[stem]['rows']):
                say(stem, ['a removal failed to build'])
    for m in exp1:
        stem = 'exp1_%s_%s' % (game, m)
        if record(stem):
            say(stem, commit_problems(game, load[stem]['commit'], m == ours))
    stem = 'inv_%s' % game
    if record(stem):
        with open(catalog.game_path(game)) as handle:
            forms = parse_infix(handle.read())
        sizes = {name: (len(forms), len(rewrites.rewrite(name, forms, seed=0)[0])) for name in names}
        say(stem, rewording_problems(load[stem], game, {ours, *compared}, names, sizes))
        for commit, m in sorted({(r.get('commit') or load[stem].get('commit') or '', r['method'] == ours) for r in load[stem]['rows']}):
            say(stem, commit_problems(game, commit, m))
    return found
