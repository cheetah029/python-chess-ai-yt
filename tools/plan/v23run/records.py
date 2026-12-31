"""The older versions' kept records on the test and held-out games, and what is reported beside the verdict (review 39, 2026-12-31).

    python tools/plan/v23run/records.py older OUT PLAYED EXTRA FIRST    # before the streams, with FROZEN set: copies what the older versions need into OUT
    python tools/plan/v23run/records.py beside OUT RESULT               # after scoring: Experiment 2 as RESULT/exp2_<split>.md; every missing record is named

PLAYED: .agents/v23final/run/out (removal checks and Experiment 1 with the present game files), EXTRA: .agents/final_check/run/out (repaired cells,
Experiment 2 on the repaired games), FIRST: .agents/v23run/out (the first freeze: rewordings and Experiment 2; `lgref_v23` there is round 12k).
Nothing is overwritten, no record of V2.3 is taken, and no score is printed. Run from the root of the clone."""
import collections
import glob
import json
import os
import re
import shutil
import sys

sys.path[:0] = ['.', 'src']
OURS, K12, RANDOM = 'lgref_v23', 'lgref_v23_c3f12k', 'random_matched_v23'
OLDER = ('random_matched', 'lgref', 'lgref_v2', 'lgref_v21_ra', 'lgref_v22', 'lgref_v23_c3f', K12)


def _games():
    from lgref.bench import catalog
    return {split: list(catalog.in_split(split)) for split in ('test', 'heldout')}


def wanted(played, extra, first, games, no_removal, never_ended, exp1):
    """[(source, name in OUT)] of the older versions' records that there should be, whether the source exists or not."""
    out = []
    for g in games:
        out += [(os.path.join(played, 'disp_%s_%s.json' % (g, m)),) * 2 for m in OLDER if g not in no_removal and never_ended.get(g) != m]
        out += [(os.path.join(extra if m == K12 else played, 'exp1_%s_%s.json' % (g, m)),) * 2 for m in OLDER if g in exp1 and m != 'lgref_v2']
        for stem in ('inv_older_%s_*', 'inv4_%s_*', 'invfix_%s_*', 'invfix2_%s_*'):
            for d in (played, extra):
                found = [p for p in sorted(glob.glob(os.path.join(d, stem % g + '.json'))) if any(p.endswith('_%s_%s.json' % (g, m)) for m in OLDER)]
                out += [(p, p) for p in found]
        again = os.path.join(extra, 'exp2o_%s.json' % g)
        out.append((again if os.path.exists(again) else os.path.join(first, 'exp2_%s.json' % g), 'exp2older_%s.json' % g))
    return [(a, os.path.basename(b)) for a, b in out]


def claim(out, frozen):
    """Mark OUT as the folder of this frozen commit, as `check_start` in common.sh does, which refuses a filled folder without the mark (review 41)."""
    mark = os.path.join(out, 'FROZEN')
    if not re.fullmatch('[0-9a-f]{40}', frozen):
        raise SystemExit('set FROZEN to the frozen commit SHA')
    if not os.path.exists(mark):
        if os.listdir(out):
            raise SystemExit('%s holds records of nobody knows which commit' % out)
        with open(mark, 'w') as handle:
            handle.write(frozen + '\n')
    with open(mark) as handle:
        if handle.read().strip() != frozen:
            raise SystemExit('%s belongs to another frozen commit' % out)


def older(out, played, extra, first):
    from lgref.bench import final_verdict, run_check, v22_display
    games = [g for of in _games().values() for g in of]
    exp1 = [g for split in ('test', 'heldout') for g in final_verdict.exp1_games(split)]
    os.makedirs(out, exist_ok=True)
    claim(out, os.environ.get('FROZEN', ''))
    copied, lacking = collections.Counter(), []
    for source, name in wanted(played, extra, first, games, v22_display.NO_REMOVAL_GAMES, run_check.NEVER_ENDED, exp1):
        to = os.path.join(out, name)
        if not os.path.exists(source):
            lacking.append(name)
        elif os.path.exists(to):
            with open(source, 'rb') as a, open(to, 'rb') as b:
                if a.read() != b.read():
                    raise SystemExit('%s is there already, with other content' % to)
        else:
            shutil.copyfile(source, to + '.part')
            os.replace(to + '.part', to)
        copied[name.split('_')[0]] += os.path.exists(to)
    print('older records:', dict(copied))
    print('lacking: %s' % (', '.join(lacking) or 'none'))
    return 0


def experiment2(out, game):
    """The rows of one game: V2.3's own, and the older versions' with the first freeze's `lgref_v23` under its name of now; or None."""
    own, old = [os.path.join(out, '%s_%s.json' % (stem, game)) for stem in ('exp2n', 'exp2older')]
    whole = os.path.join(out, 'exp2_%s.json' % game)        # a run of stream.sh with every version
    if os.path.exists(whole):
        with open(whole) as handle:
            return json.load(handle)['rows']
    if not os.path.exists(own) or not os.path.exists(old):
        return None
    with open(own) as a, open(old) as b:
        ours, theirs = json.load(a)['rows'], json.load(b)['rows']
    renamed = [dict(r, method=K12 if r['method'] == OURS else r['method']) for r in theirs if r['method'] != RANDOM]
    ours = [r for r in ours if r['method'] in (OURS, RANDOM)]
    there = {r['method'] for r in renamed}
    if there != set(OLDER):
        raise SystemExit('exp2older_%s.json has %s' % (game, sorted(there)))
    return ours + renamed


def beside(out, result):
    from lgref.bench import report
    lacking = []
    for split, games in _games().items():
        rows = []
        for g in games:
            got = experiment2(out, g)
            rows += got or []
            lacking += ['Experiment 2 of %s' % g] if got is None else []
            lacking += ['%s of %s' % (what, g) for stem, what in (('snap', 'the snapshot'), ('mean', 'the rewordings by meaning'))
                        if not os.path.exists(os.path.join(out, '%s_%s.json' % (stem, g)))]
        with open(os.path.join(result, 'exp2_%s.md' % split), 'w') as handle:
            for key in ('f1', 'precision', 'recall', 'ari') if rows else ():
                handle.write('### %s\n\n%s\n\n' % (key, report.grouping_table(rows, key)))
            handle.write('Games: %d of %d.\n' % (len({r['game'] for r in rows}), len(games)))
    print('\n'.join('PENDING beside the verdict: %s' % x for x in lacking) or 'Experiment 2, snapshots and rewordings by meaning are complete.')
    return 0


if __name__ == '__main__':
    sys.exit({'older': older, 'beside': beside}[sys.argv[1]](*sys.argv[2:]))
