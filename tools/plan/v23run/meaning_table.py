"""The rewordings by meaning of the final run as one table for each split (#648, declared 2026-12-30).

    python tools/plan/v23run/meaning_table.py OUT > meaning.md

OUT holds one mean_GAME.json for each game (lgref.bench.meaning_rewrites, seed 0). Games without a file, games that failed and
rewordings a game does not allow are named, never left out in silence. It describes; the verdict does not use it.
"""
import glob
import importlib.util
import json
import os
import sys

SHORT = {'lgref_v23': 'v23', 'lgref_v22': 'v22', 'lgref_v21_ra': 'v21_ra', 'lgref_v2': 'v2'}


def _table():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'equivalent', 'table.py')
    spec = importlib.util.spec_from_file_location('equivalent_table', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def cells(records):
    """One row for each reworded game with every version's score; a cell that lacks a version is an error."""
    out = {}
    for record in records:
        for r in record['rows']:
            if 'f1' in r and r['seed'] == 0:
                out.setdefault((r['rewrite'], r['game']), {})[SHORT[r['method']]] = r['f1']
    lacking = [k for k, v in out.items() if set(v) != set(SHORT.values())]
    if lacking:
        raise ValueError('scores missing for %s' % sorted(lacking))
    return [dict(v, rewrite=w, game=g) for (w, g), v in sorted(out.items())]


def report(records, expected):
    """Markdown lines for one split."""
    done = {g for r in records for g in r['seconds']}
    failed = {g: why for r in records for g, why in r['failed'].items()}
    rows = cells(records)
    lines = _table().by_meaning(rows) if rows else ['No reworded game.']
    lines += ['', 'Games: %d of %d.' % (len(done), len(expected))]
    commits = sorted({r.get('commits', {}).get(g, 'unknown') for r in records for g in r['seconds']})
    lines += ['Commit: %s' % ', '.join(commits)] if commits else []
    lines += ['Pending: %s' % ', '.join(sorted(set(expected) - done - set(failed)))] if set(expected) - done - set(failed) else []
    none = [(r['rewrite'], r['game']) for x in records for r in x['rows'] if 'why' in r]
    by = {w: sorted(g for v, g in none if v == w) for w in sorted({w for w, _g in none})}
    lines += ['Not possible: %s' % '; '.join('%s in %s' % (w, ', '.join(gs)) for w, gs in by.items())] if by else []
    return lines + ['Failed: %s (%s)' % (g, why) for g, why in sorted(failed.items())]


def main(out):
    from lgref.bench import catalog
    records = [json.load(open(p, encoding='utf-8')) for p in sorted(glob.glob(os.path.join(out, 'mean_*.json')))]
    for split in ('test', 'heldout'):
        print('\n'.join(['## %s games' % split, ''] + report([r for r in records if r['split'] == split], catalog.in_split(split)) + ['']))


if __name__ == '__main__':
    sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), 'src')]
    main(sys.argv[1])
