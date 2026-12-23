"""Which development records does #630 change?

#630 changes two things:
- the targeted experiments' state set (`behaviour.state_set`): compared
  here old (catalog.as_of('before630')) against new, per game;
- the stop of `validity`'s 40 own-play games (seed 7) of a candidate:
  200 plies before, VARIANT_STOP x L moves now. Only rows whose
  candidate reached the own-play step can change: valid rows and rows
  invalid by 'own play'. For each such row of the V2.3 final run's
  records (removal check `disp_*`, #551 `egc_*`, Experiment 1 `exp1_*`),
  the candidate text is rebuilt from the same grouping, its own-play
  games are played once to the longer of the two stops, and the
  verdict is computed at each stop from the same games (a stop only cuts
  each game's prefix; the first-visit order is rebuilt per stop).

Development games only (it groups). Prints a line per game and writes
JSON.

    python -u tools/plan/records_630.py OUT_DIR RESULT.json [games]
"""

import hashlib
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from lgref.bench import behaviour, catalog, equal_count  # noqa: E402
from lgref.bench import experiments as ex  # noqa: E402
from lgref.bench import interventions as iv  # noqa: E402
from lgref.bench import v22_display as vd  # noqa: E402
from lgref.bench import wellformed  # noqa: E402


def own_play_verdicts(text, stops):
    """{stop: (valid, reason)} of the own-play step at each stop (in
    visited plies; 200 = the old limit), from one set of games; None
    when every game ends before the shorter stop (the same games, so
    the same verdict)."""
    events = []
    try:
        wellformed.walk(text, games=behaviour.VALIDITY_GAMES, seed=7,
                        max_plies=max(stops), keep=False,
                        on_state=lambda i, p, s: events.append((p, s)))
    except Exception as exc:                       # noqa: BLE001
        bad = (False, 'own play fails: {}: {}'.format(
            type(exc).__name__, exc))
        return {stop: bad for stop in stops}
    # A game that ends before the shorter stop is played the same under
    # both stops; if every game does, both walks visit the same states
    # in the same order and the verdicts are equal without a check.
    if all(ply < min(stops) - 1 for ply, _s in events):
        return None
    out = {}
    for stop in stops:
        seen, order = set(), []
        for ply, state in events:
            if ply < stop and state not in seen:
                seen.add(state)
                order.append(state)
        try:
            problems = wellformed.check(text, order)
        except Exception as exc:                   # noqa: BLE001
            out[stop] = (False, 'own play fails: {}: {}'.format(
                type(exc).__name__, exc))
            continue
        out[stop] = ((False, 'own play: ' + problems[0]) if problems
                     else (True, 'ok'))
    return out


def _drop_programs():
    import ggp.game
    ggp.game._PROGRAMS.clear()


def reached_own_play(row):
    return (not row.get('empty')) and (
        row['valid'] or str(row.get('invalid_reason') or '').startswith(
            'own play'))


def texts_of(game, nodes, groupings, builder):
    """{(label, procedure, group): text}."""
    out = {}
    for label, grouping in groupings.items():
        for procedure in vd.PROCEDURES:
            if builder == 'display':
                for k, item, _e in vd.display_interventions(
                        nodes, grouping, procedure):
                    if item is not None:
                        out[(label, procedure, k)] = item.text
            else:
                for item in iv.build(nodes, grouping, procedure):
                    out[(label, procedure, item.group)] = item.text
    return out


def main(out_dir, result_path, games):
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
        new_stop = behaviour.own_play_stop(base_text) + 1
        stops = sorted({200, new_stop})
        info = {'L': behaviour.longest_base_game(base_text),
                'own_play_plies': {'old': 200, 'new': new_stop}}
        # the targeted state set
        from lgref.bench import probes
        if game in probes.games_with_variants():
            new, how_new = behaviour.state_set(game, base_text)
            with catalog.as_of('before630'):
                old, how_old = behaviour.state_set(game, base_text)
            info['targeted_state_set'] = {
                'old': len(old), 'new': len(new),
                'same': old == new, 'how_new': how_new}
        nodes = ex._nodes(game)
        methods = [fv.A] + list(fv.VERSIONS.values())
        base_groupings = {m: ex.grouping_for(m, nodes, 0) for m in methods}
        kinds = {}
        for m in methods:
            path = os.path.join(out_dir, 'disp_{}_{}.json'.format(game, m))
            if os.path.exists(path):
                kinds.setdefault('disp', []).append(path)
        egc = os.path.join(out_dir, 'egc_{}.json'.format(game))
        exp1 = [os.path.join(out_dir, 'exp1_{}_{}.json'.format(game, m))
                for m in methods]
        exp1 = [p for p in exp1 if os.path.exists(p)]
        texts = {}
        texts['disp'] = texts_of(game, nodes, base_groupings, 'display')
        if os.path.exists(egc):
            from lgref.identify import v2
            g = equal_count._graph(nodes)
            keys = v2.structural_keys(nodes)
            groupings = {}
            for other in methods:
                if other != fv.A:
                    groupings.update(equal_count.pairwise(
                        base_groupings, fv.A, other, nodes, g, keys)[1])
            groupings.update(equal_count.smallest(base_groupings, nodes, g,
                                                  keys)[1])
            texts['egc'] = texts_of(game, nodes, groupings, 'display')
            kinds['egc'] = [egc]
        if exp1:
            texts['exp1'] = texts_of(game, nodes, base_groupings, 'build')
            kinds['exp1'] = exp1
        verdict_cache, changed, checked, missing = {}, [], 0, 0
        unreproduced, same = [], 0
        for kind, paths in kinds.items():
            for path in paths:
                with open(path) as handle:
                    record = json.load(handle)
                for row in record['rows']:
                    if row.get('game', game) != game or not reached_own_play(
                            row) or row.get('draw') is not None:
                        continue
                    key = (row['method'], row['procedure'], row['group'])
                    text = texts[kind].get(key)
                    if text is None:
                        missing += 1
                        continue
                    digest = hashlib.sha256(text.encode('utf-8')).hexdigest()
                    if digest not in verdict_cache:
                        verdict_cache[digest] = own_play_verdicts(text, stops)
                        # each text compiles its own program, which the
                        # engine keeps (with up to 256 models) for the
                        # whole process: drop them, or memory grows
                        # with every text (5 GB on drop_shogi_mini)
                        _drop_programs()
                    got = verdict_cache[digest]
                    checked += 1
                    if checked % 50 == 0:
                        print('  {} {} rows, {} texts, {:.0f}s'.format(
                            game, checked, len(verdict_cache),
                            time.time() - started), flush=True)
                    if got is None:
                        same += 1
                        continue
                    recorded = (bool(row['valid']),
                                row.get('invalid_reason') or 'ok')
                    old, new = got[200], got[new_stop]
                    if old != new:
                        changed.append({'kind': kind, 'key': list(key),
                                        'old': old, 'new': new})
                    if old[0] != recorded[0]:
                        unreproduced.append({'kind': kind, 'key': list(key),
                                             'recorded': recorded,
                                             'old': old})
        info.update(rows_checked=checked, texts=len(verdict_cache),
                    rows_missing_text=missing, rows_changed=changed,
                    rows_not_reproduced=unreproduced,
                    rows_same_games=same,
                    seconds=round(time.time() - started, 1))
        result[game] = info
        print('{}: L {}, own play {} -> {} plies, {} rows checked ({} '
              'texts, {} missing), {} changed, {} not reproduced{}, '
              '{:.0f}s'.format(
                  game, info['L'], 200, new_stop, checked,
                  len(verdict_cache), missing, len(changed),
                  len(unreproduced),
                  ', targeted S {}'.format(info['targeted_state_set'])
                  if 'targeted_state_set' in info else '',
                  time.time() - started), flush=True)
        with open(result_path, 'w') as handle:
            json.dump(result, handle, indent=1, sort_keys=True, default=list)


if __name__ == '__main__':
    games = sys.argv[3].split(',') if len(sys.argv) > 3 else \
        catalog.in_split('dev')
    main(sys.argv[1], sys.argv[2], games)
