"""Which own-play stop do the validity verdicts settle at? (#630 follow-up)

For each development game, every removal-check row of the V2.3 final
run's records (`disp_<game>_<method>.json`, the candidate and the six
versions) whose candidate reached the own-play step (valid, or invalid
by own play) is judged again at several own-play stops:
m x L moves for each multiplier m, and max(200, 2 x L) (an old-style
floor), L the longest of the base game's 200 random games. The 40
own-play games (seed 7) are played once, to the longest stop, and every
stop's verdict is read from the same games: each distinct state is
checked once, and a stop's verdict is the first problem in its own
first-visit order, as `wellformed.check` reports it. The old 200-ply
verdict is computed the same way and must equal the recorded one.

Then the rows are rescored with each stop's validity
(`removal_touching.score`, touching and D(b), the candidate against each
version) and compared with the largest stop, per rule.

Development games only (it groups). One line per game.

    python -u tools/plan/own_play_stop.py OUT_DIR RESULT.json montyhall
"""

import collections
import copy
import hashlib
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from lgref.bench import behaviour, catalog, removal_touching  # noqa: E402
from lgref.bench import experiments as ex  # noqa: E402
from lgref.bench import v22_display as vd  # noqa: E402
from lgref.bench import wellformed  # noqa: E402

MULTIPLIERS = (2, 4, 8, 32)
MEASURES = ('touching', 'db')


def _drop_programs():
    import ggp.game
    ggp.game._PROGRAMS.clear()


def verdicts(text, plies_by_name):
    """{name: (valid, reason)} for each stop (in visited plies)."""
    top = max(plies_by_name.values())
    events, failed = [], None
    try:
        wellformed.walk(text, games=behaviour.VALIDITY_GAMES, seed=7,
                        max_plies=top, keep=False,
                        on_state=lambda i, p, s: events.append((p, s)))
    except Exception as exc:                       # noqa: BLE001
        failed = 'own play fails: {}: {}'.format(type(exc).__name__, exc)
    problems = {}

    def problem(state):
        if state not in problems:
            try:
                got = wellformed.check(text, [state])
                problems[state] = ('own play: ' + got[0]) if got else None
            except Exception as exc:               # noqa: BLE001
                problems[state] = 'own play fails: {}: {}'.format(
                    type(exc).__name__, exc)
        return problems[state]

    out = {}
    for name, plies in plies_by_name.items():
        if failed is not None and plies > max([p for p, _s in events],
                                              default=-1):
            # the walk raised before this stop was reached
            out[name] = (False, failed)
            continue
        seen, first = set(), None
        for ply, state in events:
            if ply >= plies or state in seen:
                continue
            seen.add(state)
            found = problem(state)
            if found:
                first = found
                break
        out[name] = (False, first) if first else (True, 'ok')
    return out


def reached_own_play(row):
    return (not row.get('empty')) and (
        row['valid'] or str(row.get('invalid_reason') or '').startswith(
            'own play'))


def main(out_dir, result_path, games, multipliers=MULTIPLIERS):
    from lgref.bench import final_verdict as fv
    result = {}
    if os.path.exists(result_path):
        with open(result_path) as handle:
            result = json.load(handle)
    for game in games:
        if game in result:
            continue
        if catalog.game(game).split != 'dev':
            raise SystemExit('{} is not a development game'.format(game))
        started = time.time()
        base_text = open(catalog.game_path(game)).read()
        behaviour._LONGEST.clear()
        L = behaviour.longest_base_game(base_text)
        stops = collections.OrderedDict(
            [('old 200', 200)]
            + [('{}x'.format(m), m * L + 1) for m in multipliers]
            + [('max(200, 2x)', max(200, 2 * L + 1))])
        nodes = ex._nodes(game)
        methods = [fv.A] + list(fv.VERSIONS.values())
        rows = []
        for m in methods:
            path = os.path.join(out_dir, 'disp_{}_{}.json'.format(game, m))
            with open(path) as handle:
                rows.extend(r for r in json.load(handle)['rows']
                            if r.get('draw') is None)
        texts = {}
        for m in methods:
            grouping = ex.grouping_for(m, nodes, 0)
            for procedure in vd.PROCEDURES:
                for k, item, _e in vd.display_interventions(
                        nodes, grouping, procedure):
                    if item is not None:
                        texts[(m, procedure, k)] = item.text
        cache, judged = {}, {}
        for i, row in enumerate(rows):
            if not reached_own_play(row):
                continue
            text = texts[(row['method'], row['procedure'], row['group'])]
            digest = hashlib.sha256(text.encode('utf-8')).hexdigest()
            if digest not in cache:
                cache[digest] = verdicts(text, stops)
                _drop_programs()
                if len(cache) % 25 == 0:
                    print('  {} {} texts, {:.0f}s'.format(
                        game, len(cache), time.time() - started),
                        flush=True)
            judged[i] = cache[digest]
        ref = '{}x'.format(max(multipliers))
        bad = sum(1 for i, v in judged.items()
                  if v['old 200'][0] != bool(rows[i]['valid']))
        changes = {name: sum(1 for v in judged.values()
                             if v[name][0] != v[ref][0])
                   for name in stops}
        vs_old = {name: sum(1 for v in judged.values()
                            if v[name][0] != v['old 200'][0])
                  for name in stops}
        setup = {game: {'changes': {}}}
        for m in methods:
            path = os.path.join(out_dir, 'disp_{}_{}.json'.format(game, m))
            with open(path) as handle:
                setup[game]['changes'].update(
                    json.load(handle)['setup'][game]['changes'])
        scores = {}
        for name in stops:
            these = copy.deepcopy(rows)
            for i, v in judged.items():
                these[i]['valid'] = v[name][0]
                these[i]['invalid_reason'] = None if v[name][0] else \
                    v[name][1]
            record = {'rows': these, 'setup': setup}
            scores[name] = {
                '{} {}'.format(label, measure): removal_touching.score(
                    record, fv.A, method, game, measure)
                for label, method in fv.VERSIONS.items()
                for measure in MEASURES}
        moved = {}
        for name in stops:
            moved[name] = sorted(
                '{}: {}'.format(key, rule)
                for key, got in scores[name].items()
                for rule, o in got['rules'].items()
                if scores[ref][key]['rules'].get(rule) != o)
        result[game] = {
            'L': L, 'stops': stops, 'rows_judged': len(judged),
            'texts': len(cache), 'old_not_reproduced': bad,
            'reference_stop': ref,
            'validity_changes_vs_ref': changes,
            'validity_changes_vs_old': vs_old,
            'rule_outcomes_moved_vs_ref': moved,
            'wtl': {name: {k: (s['wins'], s['ties'], s['losses'])
                           for k, s in sc.items()}
                    for name, sc in scores.items()},
            'seconds': round(time.time() - started, 1)}
        print('{}: L {}, {} rows ({} texts), old reproduced {}, validity '
              'changes vs {} {}, rule outcomes moved vs it {}, {:.0f}s'
              .format(game, L, len(judged), len(cache), bad == 0, ref,
                      changes,
                      {k: len(v) for k, v in moved.items()},
                      time.time() - started), flush=True)
        with open(result_path, 'w') as handle:
            json.dump(result, handle, indent=1, sort_keys=True)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3].split(','),
         tuple(int(m) for m in sys.argv[4].split(',')) if len(sys.argv) > 4
         else MULTIPLIERS)
