"""Find and mark Royal Chess game records saved before the #406 fix.

THE FIX. Commit 05b9347 (PR #407, merged 2026-11-27 15:18:46 PST) made a
king capturing the boulder RESET the Tiny Endgame distance counts, as
RULEBOOK.md says. Before it, `GameEngine` INCREMENTED them on that turn.
The window (main.py), AIController, the notation replay and the GDL
already reset, so only records made by `GameEngine` (searcher, self-play,
races, version tables, endgame studies) are concerned.

WHAT DIFFERS IN AN OLD RECORD. Only the turn records after a king took
the boulder while the Tiny Endgame was already active: their stored
`distance_counts` are higher than the rule gives. Every move in an old
record stays legal on replay, because the old counts were only MORE
restrictive. A record in which no king took the boulder inside an active
Tiny Endgame stores exactly the counts the fixed engine would.

HOW A RECORD IS DATED, best evidence first:

  1. `engine.fixes` (GameRecord.to_dict, added with this tool): it lists
     '406-king-boulder-resets-counts' in every record made after the fix.
  2. The record's own counts, when a king took the boulder inside an
     active Tiny Endgame: reset means the fixed engine, incremented means
     the old one. This is exact, and these are the only records whose
     counts differ.
  3. A version-table game (`lgref.experiments.versions`: the document
     carries `root_a`, `root_b` and `engine_record`). Its counts come from
     the HOST's engine, the referee, and docs/experiments/
     version-win-rates.md pins the referee for every level at 591414c;
     the Royal Chess jobs ran it from `version-table/main`, a tree at
     591414c and later 14fb281. Both predate 05b9347, so every such
     record is pre-fix whenever it was saved. (Only the corridor jobs
     ran from a post-fix tree, main448 at e6fe712, and corridor has no
     Tiny Endgame records.)
  4. Otherwise when the file was saved: the commit time for a file
     tracked by git (a clone's checkout time says nothing), else its
     modification time, against the fix time.

FINDING THE BOULDER CAPTURE needs no replay. The boulder starts on the
central intersection, moves only by 'boulder' turns, and only a king may
take it (RULEBOOK.md, The Boulder), so following the boulder turns and
asking whether a king's move lands on the boulder's square is exact.

MARKING NEVER TOUCHES A RECORD (user rule: never delete or overwrite
research data). Each folder holding pre-fix records gets a sidecar,
`RECORDS-BEFORE-406-FIX.md`, listing them; this tool owns that file and
rewrites only it.

    python3 tools/records_before_406.py scan ROOT... [--mark] [--json]
"""

import argparse
import gzip
import json
import os
import sys

FIX_COMMIT = '05b9347'
#: 2026-11-27 15:18:46 -0800, the commit time of 05b9347.
FIX_EPOCH = 1795821526
FIX_ID = '406-king-boulder-resets-counts'
SIDECAR = 'RECORDS-BEFORE-406-FIX.md'
SUFFIXES = ('.json', '.json.gz', '.jsonl', '.jsonl.gz')
#: Folders never walked: git clones' internals and test-suite scratch.
SKIP_DIRS = ('.git', 'chainclone', '.venv', 'node_modules', '__pycache__')


def _open(path):
    if path.endswith('.gz'):
        return gzip.open(path, 'rt')
    return open(path)


def _documents(path):
    """Every JSON document in a file (one, or one per line)."""
    try:
        with _open(path) as handle:
            text = handle.read()
    except (OSError, EOFError, UnicodeDecodeError):
        return
    if path.endswith(('.jsonl', '.jsonl.gz')):
        for line in text.splitlines():
            line = line.strip()
            if line:
                try:
                    yield json.loads(line)
                except ValueError:
                    continue
        return
    try:
        yield json.loads(text)
    except ValueError:
        return


def engine_records(document):
    """Every GameEngine game record inside a JSON document: a dict with a
    'turns' list whose turn records carry 'distance_counts'. Yields
    (record, holder): the dict directly holding it, or the record itself
    at top level."""
    stack = [(document, document)]
    while stack:
        node, holder = stack.pop()
        if isinstance(node, dict):
            turns = node.get('turns')
            if (isinstance(turns, list) and turns
                    and isinstance(turns[0], dict)
                    and 'distance_counts' in turns[0]):
                yield node, holder
                continue
            stack.extend((value, node) for value in node.values())
        elif isinstance(node, list):
            stack.extend((value, holder) for value in node)


def is_version_table_game(holder):
    """A full record written by lgref.experiments.versions."""
    return (isinstance(holder, dict) and 'engine_record' in holder
            and 'root_a' in holder and 'root_b' in holder)


REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_TRACKED_BLOBS = {}


def _git(args, cwd):
    import subprocess

    return subprocess.run(['git', '-C', cwd] + args,  # nosec B603 B607
                          capture_output=True, text=True, check=False)


def copy_of_tracked(path, repo=REPO):
    """(commit time, tracked path) when the file's bytes are a file this
    repository tracks -- a copy made into a scratch folder keeps the
    content but not the date -- else None."""
    if not _TRACKED_BLOBS.get(repo):
        blobs = {}
        for line in _git(['ls-files', '-s'], repo).stdout.splitlines():
            meta, _, name = line.partition('\t')
            if name.endswith(SUFFIXES):
                blobs[meta.split()[1]] = name
        _TRACKED_BLOBS[repo] = blobs
    blob = _git(['hash-object', os.path.abspath(path)], repo).stdout.strip()
    name = _TRACKED_BLOBS[repo].get(blob)
    if not name:
        return None
    out = _git(['log', '-1', '--format=%ct', '--', name], repo).stdout.strip()
    return (float(out), name) if out else None


def saved_time(path):
    """When the record was saved: the commit time of a file git tracks
    unchanged (or of the tracked file this one is a byte copy of), else
    its modification time."""
    import subprocess

    folder, name = os.path.split(os.path.abspath(path))
    try:
        tracked = subprocess.run(  # nosec B603 B607
            ['git', '-C', folder, 'ls-files', '--error-unmatch', name],
            capture_output=True, check=False).returncode == 0
        changed = subprocess.run(  # nosec B603 B607
            ['git', '-C', folder, 'diff', '--quiet', 'HEAD', '--', name],
            capture_output=True, check=False).returncode != 0
        if tracked and not changed:
            out = subprocess.run(  # nosec B603 B607
                ['git', '-C', folder, 'log', '-1', '--format=%ct', '--',
                 name], capture_output=True, text=True,
                check=False).stdout.strip()
            if out:
                return float(out), 'commit time'
    except OSError:
        pass
    copied = copy_of_tracked(path)
    if copied:
        return copied[0], 'commit time of {0}'.format(copied[1])
    return os.path.getmtime(path), 'file time'


def boulder_captures(turns):
    """[(index, active_before)] for every turn in which a king took the
    boulder. `active_before`: the Tiny Endgame was active before the turn
    (each turn record stores the state AFTER its turn)."""
    boulder = 'intersection'
    out = []
    for index, turn in enumerate(turns):
        kind = turn.get('turn_type')
        to_sq = tuple(turn['to_sq']) if turn.get('to_sq') else None
        if kind == 'boulder':
            boulder = to_sq
        elif (kind == 'move' and turn.get('piece_type') == 'king'
              and boulder not in (None, 'intersection')
              and to_sq == boulder):
            before = bool(index and turns[index - 1].get(
                'tiny_endgame_active'))
            out.append((index, before))
            boulder = None
    return out


def counts_after_capture(turns, index):
    """'reset', 'incremented' or 'unclear' for a boulder capture at
    `index` made inside an active Tiny Endgame."""
    before = list(turns[index - 1]['distance_counts'])
    after = list(turns[index]['distance_counts'])
    distance = turns[index].get('royal_distance')
    if distance is None or not 0 <= distance < len(after):
        return 'unclear'
    reset = [0] * len(after)
    reset[distance] = 1
    incremented = list(before)
    incremented[distance] += 1
    if after == reset and after != incremented:
        return 'reset'
    if after == incremented and after != reset:
        return 'incremented'
    return 'unclear'


def classify(record, mtime, holder=None, time_basis='file time'):
    """{'pre_fix', 'basis', 'affected'} for one engine record.

    `affected` counts the boulder captures made inside an active Tiny
    Endgame whose stored counts are the old, incremented ones -- the only
    turns where an old record's counts differ from the rule."""
    turns = record['turns']
    inside = [i for i, active in boulder_captures(turns) if active]
    shown = [counts_after_capture(turns, i) for i in inside]
    affected = shown.count('incremented')
    stamp = record.get('engine')
    if isinstance(stamp, dict) and 'fixes' in stamp:
        pre = FIX_ID not in (stamp.get('fixes') or ())
        basis = 'engine stamp'
    elif 'incremented' in shown:
        pre, basis = True, 'counts (incremented after a boulder capture)'
    elif 'reset' in shown:
        pre, basis = False, 'counts (reset after a boulder capture)'
    elif is_version_table_game(holder):
        pre, basis = True, 'version-table referee (591414c / 14fb281)'
    else:
        pre = mtime < FIX_EPOCH
        basis = time_basis
    return {'pre_fix': pre, 'basis': basis, 'affected': affected,
            'boulder_captures_in_tiny_endgame': len(inside)}


def record_files(roots):
    for root in roots:
        if os.path.isfile(root):
            yield root
            continue
        for folder, dirs, files in os.walk(root):
            dirs[:] = sorted(d for d in dirs
                             if not any(s in d for s in SKIP_DIRS))
            for name in sorted(files):
                if name.endswith(SUFFIXES):
                    yield os.path.join(folder, name)


def scan(roots):
    """[{path, mtime, records: [classification]}] for files holding at
    least one engine record."""
    out = []
    for path in record_files(roots):
        pairs = [pair for document in _documents(path)
                 for pair in engine_records(document)]
        if not pairs:
            continue
        mtime, basis = saved_time(path)
        found = [classify(record, mtime, holder, basis)
                 for record, holder in pairs]
        if found:
            out.append({'path': path, 'mtime': mtime, 'records': found})
    return out


def summary(files):
    records = [r for f in files for r in f['records']]
    pre = [r for r in records if r['pre_fix']]
    return {
        'files': len(files),
        'records': len(records),
        'pre_fix_records': len(pre),
        'pre_fix_files': sum(1 for f in files
                             if any(r['pre_fix'] for r in f['records'])),
        'boulder_captures_in_tiny_endgame': sum(
            r['boulder_captures_in_tiny_endgame'] for r in records),
        'pre_fix_records_with_differing_counts': sum(
            1 for r in pre if r['affected']),
    }


def sidecar_text(folder, entries):
    """The note for one folder: its pre-fix record files."""
    import time

    def when(epoch):
        return time.strftime('%Y-%m-%d %H:%M', time.localtime(epoch))

    lines = [
        '# Records saved before the #406 fix',
        '',
        'Written by `tools/records_before_406.py`; the records themselves '
        'are unchanged.',
        '',
        'Commit {0} (PR #407, merged 2026-11-27 15:18 PST) made a king '
        'capturing the boulder reset the Tiny Endgame distance counts. '
        'Before it the engine incremented them, so the turn records after '
        'such a capture, inside an active Tiny Endgame, store higher '
        'counts than the rule gives. Every move stays legal on replay: '
        'the old counts were only more restrictive. Records with no such '
        'capture store the same counts the fixed engine would.'.format(
            FIX_COMMIT),
        '',
        '| file | saved | dated by | engine records | with differing '
        'counts |',
        '|---|---|---|---|---|',
    ]
    for entry in entries:
        pre = [r for r in entry['records'] if r['pre_fix']]
        lines.append('| {0} | {1} | {2} | {3} | {4} |'.format(
            os.path.relpath(entry['path'], folder), when(entry['mtime']),
            ', '.join(sorted(set(r['basis'] for r in pre))), len(pre),
            sum(1 for r in pre if r['affected'])))
    total = sum(1 for e in entries for r in e['records'] if r['pre_fix'])
    differing = sum(1 for e in entries for r in e['records']
                    if r['pre_fix'] and r['affected'])
    lines += ['', '{0} pre-fix engine records in {1} files; {2} of them '
              'contain a king capturing the boulder inside an active Tiny '
              'Endgame, the only case whose stored counts differ.'.format(
                  total, len(entries), differing), '']
    return '\n'.join(lines)


def mark(files):
    """Write one sidecar per folder that holds pre-fix records. Returns
    the sidecar paths written."""
    by_folder = {}
    for entry in files:
        if any(r['pre_fix'] for r in entry['records']):
            by_folder.setdefault(os.path.dirname(entry['path']),
                                 []).append(entry)
    written = []
    for folder, entries in sorted(by_folder.items()):
        path = os.path.join(folder, SIDECAR)
        with open(path, 'w') as handle:
            handle.write(sidecar_text(folder, entries))
        written.append(path)
    return written


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('mode', choices=['scan'])
    parser.add_argument('roots', nargs='+')
    parser.add_argument('--mark', action='store_true',
                        help='write a sidecar note in each folder')
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args(argv)
    files = scan(args.roots)
    result = summary(files)
    if args.mark:
        result['sidecars'] = mark(files)
    if args.json:
        result['files_detail'] = files
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == '__main__':
    sys.exit(main())
